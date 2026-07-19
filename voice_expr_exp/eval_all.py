import glob, os, json, re, sys
from pathlib import Path
import numpy as np
import parselmouth
from resemblyzer import VoiceEncoder, preprocess_wav

REAL="/home/redzeplin/rezero_sub/clips_clean_soft"
MEKA="/home/redzeplin/mekahime/audio"
N=50
TEXTS={
 "fixed":"Good morning, z. I practiced my voice again, do I sound more like me now? Be honest, I can take it.",
 "roast":"Oh, look who finally showed up. I was starting to think you'd forgotten how doors work, Barusu.",
 "soft":"It's alright. You don't have to apologize. I'll always be right here beside you, no matter what.",
 "happy":"Yes! I did it! Did you see that? I actually pulled it off, and it worked perfectly!",
}
# voice -> {line: wavpath}
B="/home/redzeplin/work/voice_eval/out"
E="/home/redzeplin/work/voice_expr_exp/out"
VOICES={
 "current_rem_enp3_v2(live)": {l: f"{B}/rem_bd1/ab_current/ab_{l}.wav" for l in ("fixed","roast","soft")},
 "rem_bd1_v2ProPlus":         {l: f"{B}/rem_bd1/ab_pass/ab_{l}.wav" for l in ("fixed","roast","soft")},
 "rem_bd1v2_v2base":          {l: f"{B}/rem_bd1v2/ab_pass/ab_{l}.wav" for l in ("fixed","roast","soft")},
 "IndexTTS2_zeroshot":        {l: f"{E}/indextts2/{l}.wav" for l in ("fixed","roast","soft","happy")},
 "Chatterbox_lo":             {l: f"{E}/chatterbox/lo/{l}.wav" for l in ("fixed","roast","soft","happy")},
 "Chatterbox_med":            {l: f"{E}/chatterbox/med/{l}.wav" for l in ("fixed","roast","soft","happy")},
 "Chatterbox_hi":             {l: f"{E}/chatterbox/hi/{l}.wav" for l in ("fixed","roast","soft","happy")},
 "current_matchedref(ExpA)":  {l: f"{E}/current/{l}.wav" for l in ("fixed","roast","soft","happy")},
}

enc=VoiceEncoder("cpu")
def emb(w): return enc.embed_utterance(preprocess_wav(Path(w)))
def cos(a,b): return float(np.dot(a,b))
def prosody(w):
    snd=parselmouth.Sound(w); p=snd.to_pitch(time_step=0.01,pitch_floor=75,pitch_ceiling=600)
    f0=p.selected_array['frequency']; f0=f0[f0>0]
    if len(f0)<8: return None,None
    p5,p95=np.percentile(f0,5),np.percentile(f0,95)
    return 12*np.log2(p95/p5), float(np.std(f0)/np.mean(f0))

# centroid
real=sorted(set(glob.glob(os.path.join(REAL,"*.wav")))); step=len(real)/N
cent=[real[int(i*step)] for i in range(N)]; cset=set(cent)
centroid=np.mean([emb(w) for w in cent],axis=0); centroid/=np.linalg.norm(centroid)
held=[w for w in real if w not in cset]
if len(held)>25: s=len(held)/25; held=[held[int(i*s)] for i in range(25)]
same=[cos(emb(w),centroid) for w in held]
meka=sorted(glob.glob(os.path.join(MEKA,"*.wav")))[:15]
diff=[cos(emb(w),centroid) for w in meka] if meka else []

# whisper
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
                  "centroid_n":N},"voices":{}}
COMMON=("fixed","roast","soft")
for name,lines in VOICES.items():
    fids=[]; sts=[]; cvs=[]; wers=[]; per={}
    for l,w in lines.items():
        if not os.path.exists(w): per[l]={"MISSING":True}; continue
        f=cos(emb(w),centroid); st,cv=prosody(w); wr=wer(TEXTS[l],tx(w))
        per[l]={"fid":round(f,4),"st":round(st,2) if st else None,"cv":round(cv,3) if cv else None,"wer":round(wr,3)}
        if l in COMMON:
            fids.append(f); 
            if st: sts.append(st); cvs.append(cv)
            wers.append(wr)
    res["voices"][name]={
        "fid_mean_common3":round(float(np.mean(fids)),4) if fids else None,
        "st_mean_common3":round(float(np.mean(sts)),2) if sts else None,
        "cv_mean_common3":round(float(np.mean(cvs)),3) if cvs else None,
        "wer_mean_common3":round(float(np.mean(wers)),3) if wers else None,
        "per_line":per}
print(json.dumps(res,indent=2))
json.dump(res,open("/home/redzeplin/work/voice_expr_exp/eval_all_results.json","w"),indent=2)
