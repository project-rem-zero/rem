#!/usr/bin/env python3
# CPU-only builder for clips_v2_aligned. READ-ONLY on clips_clean_soft; writes ONLY to clips_v2_aligned.
import os, re, csv, math, json
import numpy as np, soundfile as sf
from scipy.signal import lfilter

SRC   = os.path.expanduser("~/rezero_sub/clips_clean_soft")
OUT   = os.path.expanduser("~/rezero_sub/clips_v2_aligned")
MSUB  = os.path.expanduser("~/rezero_sub/manifest_sub.csv")
MFIN  = os.path.expanduser("~/rezero_sub/manifest_final.csv")
FEDL  = os.path.expanduser("~/ai-character/data/voice_refs/rem_bd1.list")
os.makedirs(OUT, exist_ok=True)

MERGE_GAP = 0.6      # merge neighbors whose real gap <= this
TARGET_MAX = 12.0    # don't let a merged unit exceed this
JOIN_SIL = 0.18      # silence inserted between merged components
LEAD_KEEP = 0.10; TRAIL_KEEP = 0.20
TARGET_LUFS = -16.0
PEAK_CEIL_DB = -1.0

def lufs(x, sr):
    f0=1681.974450955533;G=3.999843853973347;Q=0.7071752369554196
    K=math.tan(math.pi*f0/sr);Vh=10**(G/20);Vb=Vh**0.4996667741545416;a0=1+K/Q+K*K
    b=[(Vh+Vb*K/Q+K*K)/a0,2*(K*K-Vh)/a0,(Vh-Vb*K/Q+K*K)/a0];a=[1,2*(K*K-1)/a0,(1-K/Q+K*K)/a0]
    y=lfilter(b,a,x)
    f0=38.13547087602444;Q=0.5003270373238773;K=math.tan(math.pi*f0/sr);a0=1+K/Q+K*K
    y=lfilter([1/a0,-2/a0,1/a0],[1,2*(K*K-1)/a0,(1-K/Q+K*K)/a0],y)
    blk=int(sr*0.4);step=max(1,int(sr*0.1))
    if len(y)<blk: return -23.0
    z=np.array([np.mean(y[i:i+blk]**2) for i in range(0,len(y)-blk+1,step)])
    lk=-0.691+10*np.log10(z+1e-12); g1=z[lk>-70]
    if len(g1)==0: return -23.0
    l1=-0.691+10*np.log10(np.mean(g1)+1e-12); g2=z[lk>(l1-10)]
    if len(g2)==0: return -23.0
    return -0.691+10*np.log10(np.mean(g2)+1e-12)

def trim(x, sr, thr_db=-40):
    fl=int(0.02*sr);hop=int(0.01*sr)
    if len(x)<fl: return x
    fr=np.array([np.sqrt(np.mean(x[i:i+fl]**2)+1e-12) for i in range(0,len(x)-fl+1,hop)])
    db=20*np.log10(fr/(fr.max()+1e-12)); ab=np.where(db>thr_db)[0]
    if len(ab)==0: return x
    s=max(0, ab[0]*hop-int(LEAD_KEEP*sr)); e=min(len(x), ab[-1]*hop+fl+int(TRAIL_KEEP*sr))
    return x[s:e]

# ---- load metadata ----
ms={}
for r in csv.DictReader(open(MSUB)):
    ms[os.path.basename(r['clip'])]={'start':float(r['start_s']),'end':float(r['end_s']),
        'sim':float(r['sim'] or 0),'whi':(r['whisper_text'] or '').strip()}
mf={}
for r in csv.DictReader(open(MFIN)):
    mf[os.path.basename(r['clip'])]={'textmatch':float(r['textmatch'] or 0),'source':r['source']}
fed=set(os.path.basename(l.split('|')[0]) for l in open(FEDL))

files=sorted(f for f in os.listdir(SRC) if f.endswith('.wav'))
idx_re=re.compile(r'_(\d{4})_')
def gkey(fn):
    m=idx_re.search(fn); return fn[:m.start()] if m else fn

# group + sort by start
groups={}
for f in files:
    if f not in ms: continue
    groups.setdefault(gkey(f),[]).append(f)
for k in groups: groups[k].sort(key=lambda f: ms[f]['start'])

# ---- merge into units ----
units=[]  # each: list of component filenames
for k,fs in groups.items():
    cur=[]; cur_end=None; cur_dur=0.0
    for f in fs:
        d=ms[f]; dur=d['end']-d['start']
        gap=(d['start']-cur_end) if cur_end is not None else None
        if cur and gap is not None and gap<=MERGE_GAP and (cur_dur+JOIN_SIL+dur)<=TARGET_MAX:
            cur.append(f); cur_end=d['end']; cur_dur+=JOIN_SIL+dur
        else:
            if cur: units.append(cur)
            cur=[f]; cur_end=d['end']; cur_dur=dur
    if cur: units.append(cur)

# ---- render ----
rows=[]; listlines=[]; strictlines=[]
SR=32000
for i,comp in enumerate(sorted(units,key=lambda c:c[0])):
    segs=[]; texts=[]; sims=[]; tms=[]; emo=False
    for f in comp:
        x,sr=sf.read(os.path.join(SRC,f))
        if x.ndim>1: x=x.mean(axis=1)
        x=trim(x.astype(np.float64),sr)
        segs.append(x)
        t=ms[f]['whi'];
        if t: texts.append(t)
        sims.append(ms[f]['sim']);
        tms.append(mf.get(f,{}).get('textmatch', -1))
        if 'emotional' in f: emo=True
    gap=np.zeros(int(JOIN_SIL*SR))
    audio=segs[0]
    for s in segs[1:]: audio=np.concatenate([audio,gap,s])
    L=lufs(audio,SR); audio=audio*(10**((TARGET_LUFS-L)/20))
    pk=np.max(np.abs(audio))+1e-12; ceil=10**(PEAK_CEIL_DB/20)
    if pk>ceil: audio=audio*(ceil/pk)
    dur=len(audio)/SR
    text=' '.join(texts).strip()
    minsim=min(sims); validtm=[t for t in tms if t>=0]; mintm=min(validtm) if validtm else -1
    src=mf.get(comp[0],{}).get('source','?')
    name=f"rem_v2_{i:04d}_{re.sub(r'[^A-Za-z0-9]+','',gkey(comp[0]))}_{dur:.1f}s.wav"
    sf.write(os.path.join(OUT,name),audio.astype(np.float32),SR)
    flags=[]
    if minsim<0.55: flags.append('lowspk')
    if 0<=mintm<0.5: flags.append('lowtext')
    if dur<1.5: flags.append('fragment')
    if emo: flags.append('emotional')
    if not text: flags.append('notext')
    rows.append({'out':name,'n_merged':len(comp),'dur':round(dur,2),'lufs_in':round(L,2),
        'min_sim':round(minsim,3),'min_textmatch':round(mintm,3) if mintm>=0 else '',
        'source':src,'flags':'|'.join(flags),'components':';'.join(comp),'text':text})
    p=os.path.join(OUT,name)
    if text:
        listlines.append(f"{p}|Rem|en|{text}")
        if 'lowspk' not in flags and 'fragment' not in flags:
            strictlines.append(f"{p}|Rem|en|{text}")

with open(os.path.join(OUT,'manifest_v2.csv'),'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); [w.writerow(r) for r in rows]
open(os.path.join(OUT,'rem_v2.list'),'w').write('\n'.join(listlines)+'\n')
open(os.path.join(OUT,'rem_v2_strict.list'),'w').write('\n'.join(strictlines)+'\n')

# ---- summary ----
durs=[r['dur'] for r in rows]
def hist(ds):
    b={"<2":0,"2-3":0,"3-4":0,"4-6":0,"6-8":0,"8-10":0,"10-12":0,">12":0}
    for d in ds:
        k=("<2" if d<2 else "2-3" if d<3 else "3-4" if d<4 else "4-6" if d<6 else "6-8" if d<8 else "8-10" if d<10 else "10-12" if d<12 else ">12"); b[k]+=1
    return b
print("UNITS:",len(rows)," from 657 source clips")
print("merged(>1 comp):",sum(1 for r in rows if r['n_merged']>1),"  singletons:",sum(1 for r in rows if r['n_merged']==1))
print("total min:",round(sum(durs)/60,1))
print("length hist:",hist(durs))
print("median dur:",round(sorted(durs)[len(durs)//2],2),"mean:",round(sum(durs)/len(durs),2))
print("<4s:",sum(1 for d in durs if d<4),f"({100*sum(1 for d in durs if d<4)/len(durs):.1f}%)")
print("8-12s:",sum(1 for d in durs if 8<=d<=12),f"({100*sum(1 for d in durs if 8<=d<=12)/len(durs):.1f}%)")
print("3-10s:",sum(1 for d in durs if 3<=d<=10),f"({100*sum(1 for d in durs if 3<=d<=10)/len(durs):.1f}%)")
print("flags: lowspk",sum('lowspk' in r['flags'] for r in rows),
      " lowtext",sum('lowtext' in r['flags'] for r in rows),
      " fragment",sum('fragment' in r['flags'] for r in rows),
      " emotional",sum('emotional' in r['flags'] for r in rows),
      " notext",sum('notext' in r['flags'] for r in rows))
print("rem_v2.list lines:",len(listlines)," strict lines:",len(strictlines))
print("OUT:",OUT)
