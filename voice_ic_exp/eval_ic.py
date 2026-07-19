import glob, os, json, re
from pathlib import Path
import numpy as np, parselmouth
from resemblyzer import VoiceEncoder, preprocess_wav

REAL="/home/redzeplin/rezero_sub/clips_clean_soft"
MEKA="/home/redzeplin/mekahime/audio"
N=50
LINES=json.load(open("/home/redzeplin/work/voice_ic_exp/testlines.json"))
TEXTS={k:v["text"] for k,v in LINES.items()}
EMOS=list(LINES.keys())
STRONG=[k for k,v in LINES.items() if v["strong"]]
E="/home/redzeplin/work/voice_ic_exp/out"
VOICES={
 "IndexTTS2":     {l:f"{E}/indextts2/{l}.wav" for l in EMOS},
 "Chatterbox_med":{l:f"{E}/chatterbox/med/{l}.wav" for l in EMOS},
 "Chatterbox_hi": {l:f"{E}/chatterbox/hi/{l}.wav" for l in STRONG},
}
enc=VoiceEncoder("cpu")
def emb(w): return enc.embed_utterance(preprocess_wav(Path(w)))
def cos(a,b): return float(np.dot(a,b))
def prosody(w):
    snd=parselmouth.Sound(w); p=snd.to_pitch(time_step=0.01,pitch_floor=75,pitch_ceiling=600)
    f0=p.selected_array['frequency']; f0=f0[f0>0]
    if len(f0)<8: return None,None
    p5,p95=np.percentile(f0,5),np.percentile(f0,95)
    return float(12*np.log2(p95/p5)), float(np.std(f0)/np.mean(f0))
def dur(w):
    return parselmouth.Sound(w).get_total_duration()
# centroid (same construction as prior eval_all.py)
real=sorted(set(glob.glob(os.path.join(REAL,"*.wav")))); step=len(real)/N
cent=[real[int(i*step)] for i in range(N)]; cset=set(cent)
centroid=np.mean([emb(w) for w in cent],axis=0); centroid/=np.linalg.norm(centroid)
held=[w for w in real if w not in cset]
if len(held)>25: s=len(held)/25; held=[held[int(i*s)] for i in range(25)]
same=[cos(emb(w),centroid) for w in held]
meka=sorted(glob.glob(os.path.join(MEKA,"*.wav")))[:15]
diff=[cos(emb(w),centroid) for w in meka] if meka else []
from faster_whisper import WhisperModel
W=WhisperModel("base",device="cpu",compute_type="int8")
def tx(w):
    segs,_=W.transcribe(w,language="en",beam_size=5)
    return " ".join(s.text for s in segs).strip()
def norm(t): t=re.sub(r"[^a-z0-9' ]"," ",t.lower()); return [x for x in t.split() if x]
def wer(ref,hyp):
    r,h=norm(ref),norm(hyp); n,m=len(r),len(h)
    if n==0: return 0.0
    d=list(range(m+1))
    for i in range(1,n+1):
        prev=d[0]; d[0]=i
        for j in range(1,m+1):
            cur=d[j]; d[j]=min(d[j]+1,d[j-1]+1,prev+(r[i-1]!=h[j-1])); prev=cur
    return d[m]/n
res={"baselines":{"same_speaker_ceiling":round(float(np.mean(same)),4),
                  "diff_speaker_floor":round(float(np.mean(diff)),4) if diff else None,
                  "centroid_n":N},"ref":"emotion_bank_bd/neutral.wav","voices":{}}
for name,lines in VOICES.items():
    fids=[];sts=[];cvs=[];wers=[];per={}
    for l,w in lines.items():
        if not os.path.exists(w): per[l]={"MISSING":True}; continue
        f=cos(emb(w),centroid); st,cv=prosody(w); hyp=tx(w); wr=wer(TEXTS[l],hyp)
        per[l]={"fid":round(f,4),"st":round(st,2) if st else None,
                "cv":round(cv,3) if cv else None,"wer":round(wr,3),
                "dur":round(dur(w),2),"tx":hyp}
        fids.append(f); 
        if st: sts.append(st); cvs.append(cv)
        wers.append(wr)
    res["voices"][name]={
        "fid_mean":round(float(np.mean(fids)),4) if fids else None,
        "st_mean":round(float(np.mean(sts)),2) if sts else None,
        "cv_mean":round(float(np.mean(cvs)),3) if cvs else None,
        "wer_mean":round(float(np.mean(wers)),3) if wers else None,
        "per_line":per}
print(json.dumps(res,indent=2))
json.dump(res,open("/home/redzeplin/work/voice_ic_exp/eval_ic_results.json","w"),indent=2)
