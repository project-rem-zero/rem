#!/usr/bin/env python3
# CPU-only, READ-ONLY audit of Rem's active BD voice set (clips_clean_soft).
import os, csv, json, math, statistics as st
import numpy as np, soundfile as sf
import parselmouth
from parselmouth.praat import call

CLIPDIR = os.path.expanduser("~/rezero_sub/clips_clean_soft")
LIST    = os.path.expanduser("~/ai-character/data/voice_refs/rem_bd1.list")
MANI    = os.path.expanduser("~/rezero_sub/manifest_final.csv")
OUT     = os.path.expanduser("~/work/voice_audit")
os.makedirs(OUT, exist_ok=True)

# --- load training list (what's actually fed) ---
fed = []
with open(LIST) as f:
    for line in f:
        line=line.rstrip("\n")
        if not line: continue
        p=line.split("|")
        fed.append({"path":p[0],"spk":p[1],"lang":p[2],"text":p[3] if len(p)>3 else ""})
fed_names=set(os.path.basename(x["path"]) for x in fed)

# --- folder files ---
folder=sorted(f for f in os.listdir(CLIPDIR) if f.endswith(".wav"))
in_folder_not_fed=[f for f in folder if f not in fed_names]
fed_not_in_folder=[x["path"] for x in fed if os.path.basename(x["path"]) not in set(folder)]

# --- manifest join (textmatch, sim, source) ---
mani={}
with open(MANI) as f:
    for r in csv.DictReader(f):
        mani[os.path.basename(r["clip"])]=r

def lufs_integrated(x, sr):
    # ITU-R BS.1770 K-weighting (mono), gated integrated loudness approx
    from scipy.signal import bilinear, lfilter
    # stage1 high shelf
    f0=1681.974450955533; G=3.999843853973347; Q=0.7071752369554196
    K=math.tan(math.pi*f0/sr); Vh=10**(G/20); Vb=Vh**0.4996667741545416
    a0=1+K/Q+K*K
    b=[(Vh+Vb*K/Q+K*K)/a0,2*(K*K-Vh)/a0,(Vh-Vb*K/Q+K*K)/a0]
    a=[1,2*(K*K-1)/a0,(1-K/Q+K*K)/a0]
    y=lfilter(b,a,x)
    # stage2 high-pass
    f0=38.13547087602444; Q=0.5003270373238773
    K=math.tan(math.pi*f0/sr)
    a0=1+K/Q+K*K
    b2=[1/a0,-2/a0,1/a0]; a2=[1,2*(K*K-1)/a0,(1-K/Q+K*K)/a0]
    y=lfilter(b2,a2,y)
    # 400ms blocks, 75% overlap
    T=0.4; step=int(sr*T*0.25); blk=int(sr*T)
    if len(y)<blk: return None
    z=[]
    for i in range(0,len(y)-blk+1,step):
        z.append(np.mean(y[i:i+blk]**2))
    z=np.array(z);
    lk=-0.691+10*np.log10(z+1e-12)
    # absolute gate -70
    g1=z[lk>-70]
    if len(g1)==0: return None
    l1=-0.691+10*np.log10(np.mean(g1)+1e-12)
    # relative gate
    g2=z[lk>(l1-10)]
    if len(g2)==0: return None
    return -0.691+10*np.log10(np.mean(g2)+1e-12)

def edge_silence(x, sr, thr_db=-40):
    # framewise rms, find first/last frame above thr; return lead/trail silence sec + edge energy
    fl=int(0.02*sr); hop=int(0.01*sr)
    if len(x)<fl: return 0,0,0,0
    frames=[]
    for i in range(0,len(x)-fl+1,hop):
        frames.append(np.sqrt(np.mean(x[i:i+fl]**2)+1e-12))
    frames=np.array(frames)
    peak=frames.max()+1e-12
    db=20*np.log10(frames/peak)
    above=np.where(db>thr_db)[0]
    if len(above)==0: return len(x)/sr,0,0,0
    lead=above[0]*hop/sr
    trail=(len(frames)-1-above[-1])*hop/sr
    # edge energy: rms of first/last 30ms relative to peak (dB) -> high = word likely clipped
    n=int(0.03*sr)
    head_db=20*np.log10(np.sqrt(np.mean(x[:n]**2)+1e-12)/(np.max(np.abs(x))+1e-12))
    tail_db=20*np.log10(np.sqrt(np.mean(x[-n:]**2)+1e-12)/(np.max(np.abs(x))+1e-12))
    return lead,trail,head_db,tail_db

def pitch_range_st(snd):
    try:
        p=snd.to_pitch(time_step=0.01, pitch_floor=120, pitch_ceiling=600)
        v=p.selected_array['frequency']
        v=v[v>0]
        if len(v)<10: return None,None
        p5,p95=np.percentile(v,5),np.percentile(v,95)
        if p5<=0: return None,None
        st_range=12*np.log2(p95/p5)
        med=float(np.median(v))
        return float(st_range),med
    except Exception:
        return None,None

rows=[]
for fn in folder:
    fp=os.path.join(CLIPDIR,fn)
    try:
        x,sr=sf.read(fp)
        if x.ndim>1: x=x.mean(axis=1)
        x=x.astype(np.float64)
    except Exception as e:
        rows.append({"clip":fn,"err":str(e)}); continue
    dur=len(x)/sr
    peak=float(np.max(np.abs(x))+1e-12)
    rms_db=20*math.log10(np.sqrt(np.mean(x**2)+1e-12))
    peak_db=20*math.log10(peak)
    L=lufs_integrated(x,sr)
    lead,trail,head_db,tail_db=edge_silence(x,sr)
    snd=parselmouth.Sound(x,sampling_frequency=sr)
    str_,med=pitch_range_st(snd)
    m=mani.get(fn,{})
    rows.append({"clip":fn,"sr":sr,"dur":round(dur,3),"rms_db":round(rms_db,2),
        "peak_db":round(peak_db,2),"lufs":round(L,2) if L is not None else None,
        "lead_sil":round(lead,3),"trail_sil":round(trail,3),
        "head_edge_db":round(head_db,1),"tail_edge_db":round(tail_db,1),
        "pitch_st":round(str_,2) if str_ else None,"pitch_med":round(med,1) if med else None,
        "fed": fn in fed_names,
        "sim":float(m.get("sim",0) or 0),"textmatch":float(m.get("textmatch",0) or 0),
        "source":m.get("source",""),"ep":m.get("ep","")})

with open(os.path.join(OUT,"audit_rows.json"),"w") as f:
    json.dump(rows,f)

# ---------- SUMMARY ----------
good=[r for r in rows if "dur" in r]
fedrows=[r for r in good if r["fed"]]
def dist(vals):
    vals=[v for v in vals if v is not None]
    vals=sorted(vals)
    n=len(vals)
    q=lambda p: vals[min(n-1,int(p*n))]
    return {"n":n,"min":round(vals[0],2),"p5":round(q(.05),2),"p25":round(q(.25),2),
            "median":round(q(.5),2),"mean":round(sum(vals)/n,2),"p75":round(q(.75),2),
            "p95":round(q(.95),2),"max":round(vals[-1],2)}

print("=== SET COMPOSITION ===")
print("files in clips_clean_soft:",len(folder))
print("clips fed by rem_bd1.list:",len(fed))
print("in folder but NOT fed:",len(in_folder_not_fed))
print("fed but missing from folder:",len(fed_not_in_folder))
print("sample rates:",dict((s,sum(1 for r in good if r['sr']==s)) for s in set(r['sr'] for r in good)))

print("\n=== CLIP LENGTH (FED 600) seconds ===")
print(dist([r["dur"] for r in fedrows]))
durs=[r["dur"] for r in fedrows]
buckets={"<2":0,"2-3":0,"3-4":0,"4-6":0,"6-8":0,"8-10":0,"10-12":0,">12":0}
for d in durs:
    if d<2:buckets["<2"]+=1
    elif d<3:buckets["2-3"]+=1
    elif d<4:buckets["3-4"]+=1
    elif d<6:buckets["4-6"]+=1
    elif d<8:buckets["6-8"]+=1
    elif d<10:buckets["8-10"]+=1
    elif d<12:buckets["10-12"]+=1
    else:buckets[">12"]+=1
print("histogram:",buckets)
tot=len(durs)
print("total duration min:",round(sum(durs)/60,1))
print("<4s:",sum(1 for d in durs if d<4),f"({100*sum(1 for d in durs if d<4)/tot:.1f}%)")
print(">12s:",sum(1 for d in durs if d>12),f"({100*sum(1 for d in durs if d>12)/tot:.1f}%)")
print("in 3-10s sweet:",sum(1 for d in durs if 3<=d<=10),f"({100*sum(1 for d in durs if 3<=d<=10)/tot:.1f}%)")
print("in 8-12s ideal:",sum(1 for d in durs if 8<=d<=12),f"({100*sum(1 for d in durs if 8<=d<=12)/tot:.1f}%)")

print("\n=== BOUNDARY QUALITY (FED) ===")
print("trailing silence sec dist:",dist([r["trail_sil"] for r in fedrows]))
print("leading silence sec dist:",dist([r["lead_sil"] for r in fedrows]))
print("clips trailing_sil>0.5s:",sum(1 for r in fedrows if r["trail_sil"]>0.5))
print("clips leading_sil>0.3s:",sum(1 for r in fedrows if r["lead_sil"]>0.3))
# clipped word: high edge energy (head/tail within 12 dB of peak) AND ~no silence margin
hard_head=[r for r in fedrows if r["head_edge_db"]>-12 and r["lead_sil"]<0.03]
hard_tail=[r for r in fedrows if r["tail_edge_db"]>-12 and r["trail_sil"]<0.03]
print("likely CLIPPED first word (loud head, no lead sil):",len(hard_head))
print("likely CLIPPED last word (loud tail, no trail sil):",len(hard_tail))

print("\n=== LOUDNESS / LEVEL (FED) ===")
print("LUFS dist:",dist([r["lufs"] for r in fedrows]))
print("RMS dBFS dist:",dist([r["rms_db"] for r in fedrows]))
print("peak dBFS dist:",dist([r["peak_db"] for r in fedrows]))
print("clipping (peak>-0.1dB):",sum(1 for r in fedrows if r["peak_db"]>-0.1))
lufs=[r["lufs"] for r in fedrows if r["lufs"] is not None]
print("LUFS spread (p95-p5):",round(np.percentile(lufs,95)-np.percentile(lufs,5),1),"LU")

print("\n=== SPEAKER PURITY / TEXT (FED) ===")
sims=[r["sim"] for r in fedrows if r["sim"]>0]
print("voiceprint sim dist:",dist(sims))
print("sim<0.55 (below threshold):",sum(1 for r in fedrows if 0<r["sim"]<0.55))
tms=[r["textmatch"] for r in fedrows if r["textmatch"]>0]
if tms:
    print("textmatch dist:",dist(tms))
    print("textmatch<0.5 (poor transcript):",sum(1 for r in fedrows if 0<r["textmatch"]<0.5))
from collections import Counter
print("source breakdown:",dict(Counter(r["source"] for r in fedrows)))

print("\n=== EXPRESSIVENESS / EMOTION BALANCE (FED) ===")
prs=[r["pitch_st"] for r in fedrows if r["pitch_st"] is not None]
print("per-clip pitch range ST dist:",dist(prs))
print("clips <8 ST (calm/flat):",sum(1 for p in prs if p<8),f"({100*sum(1 for p in prs if p<8)/len(prs):.1f}%)")
print("clips >=12 ST (expressive):",sum(1 for p in prs if p>=12),f"({100*sum(1 for p in prs if p>=12)/len(prs):.1f}%)")
print("pitch median Hz dist:",dist([r["pitch_med"] for r in fedrows if r["pitch_med"]]))

# text length (words) distribution
wl=[len(r and mani.get(r["clip"],{}).get("whisper_text","").split()) for r in fedrows]
print("\nwords/clip dist:",dist([w for w in wl if w]))
print("\nWROTE",os.path.join(OUT,"audit_rows.json"))
