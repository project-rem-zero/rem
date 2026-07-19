#!/usr/bin/env python3
"""3-way GE2E fidelity vs ONE deterministic real-BD-Rem centroid (clips_clean_soft, n=50).
Identical centroid + baselines for all three voices -> apples-to-apples."""
import glob, json, os, sys
from pathlib import Path
import numpy as np
from resemblyzer import VoiceEncoder, preprocess_wav

REAL="/home/redzeplin/rezero_sub/clips_clean_soft"
MEKA="/home/redzeplin/mekahime/audio"
N=50
VOICES = {
 "current_rem_enp3_v2":      sys.argv[1],
 "rem_bd1_v2ProPlus":        sys.argv[2],
 "rem_bd1v2_v2":             sys.argv[3],
}
enc=VoiceEncoder("cpu")
def emb(w): return enc.embed_utterance(preprocess_wav(Path(w)))
def cos(a,b): return float(np.dot(a,b))

real=sorted(set(glob.glob(os.path.join(REAL,"*.wav"))))
step=len(real)/N
cent_sample=[real[int(i*step)] for i in range(N)]
cset=set(cent_sample)
centroid=np.mean([emb(w) for w in cent_sample],axis=0); centroid/=np.linalg.norm(centroid)
held=[w for w in real if w not in cset]
if len(held)>25:
    s=len(held)/25; held=[held[int(i*s)] for i in range(25)]
same=[cos(emb(w),centroid) for w in held]
meka=sorted(glob.glob(os.path.join(MEKA,"*.wav")))[:15]
diff=[cos(emb(w),centroid) for w in meka] if meka else []

def vfid(d):
    d=Path(d)
    fid={k:cos(emb(str(d/f"fid_{k}.wav")),centroid) for k in ("fid1","fid2","fid3") if (d/f"fid_{k}.wav").exists()}
    allw=list(fid.values())
    for e in ("happy","soft","roast","neutral"):
        p=d/f"emo_{e}.wav"
        if p.exists(): allw.append(cos(emb(str(p)),centroid))
    return {"per_fid":{k:round(v,4) for k,v in fid.items()},
            "fid_mean":round(float(np.mean(list(fid.values()))),4) if fid else None,
            "all_synth_mean":round(float(np.mean(allw)),4) if allw else None}

out={"centroid_n":len(cent_sample),
     "same_speaker_baseline":{"mean":round(float(np.mean(same)),4),"min":round(float(np.min(same)),4),"max":round(float(np.max(same)),4),"n":len(same)},
     "diff_speaker_baseline":({"mean":round(float(np.mean(diff)),4),"n":len(diff)} if diff else None),
     "voices":{name:vfid(d) for name,d in VOICES.items()}}
print(json.dumps(out,indent=2))
json.dump(out,open("/home/redzeplin/work/voice_eval/fid_3way_results.json","w"),indent=2)
