# Extract v2Pro/v2ProPlus SV embeddings -> <opt_dir>/7-sv_cn/<wavbasename>.pt
# Fills the prep gap: this GPT-SoVITS checkout's step2 does NOT emit 7-sv_cn,
# but module/data_utils.py asserts it exists for v2Pro/v2ProPlus training.
import os, sys, traceback
os.environ.setdefault("CUDA_VISIBLE_DEVICES", os.environ.get("_CUDA_VISIBLE_DEVICES",""))
import torch, librosa, numpy as np
now=os.getcwd(); sys.path.append(now)
from GPT_SoVITS.sv import SV

INP = os.environ["inp_text"]
OPT = os.environ["opt_dir"]
OUTD = os.path.join(OPT, "7-sv_cn")
os.makedirs(OUTD, exist_ok=True)
is_half = eval(os.environ.get("is_half","False")) and torch.cuda.is_available()
device = "cuda" if torch.cuda.is_available() else "cpu"
LIMIT = int(os.environ.get("SV_LIMIT","0"))  # 0 = all

sv = SV(device, is_half)
lines=[l.rstrip("\n") for l in open(INP, encoding="utf8") if l.strip()]
if LIMIT: lines=lines[:LIMIT]
done=0; skip=0; fail=0
for ln in lines:
    p=ln.split("|")[0]; name=os.path.basename(p)
    outp=os.path.join(OUTD, name+".pt")
    if os.path.exists(outp): skip+=1; continue
    try:
        wav,_=librosa.load(p, sr=16000, mono=True)
        wt=torch.from_numpy(wav).float().to(device).unsqueeze(0)  # [1,T]
        emb=sv.compute_embedding3(wt).detach().cpu().float()       # expect [1,20480]
        torch.save(emb, outp)
        if done==0: print("first emb shape:", tuple(emb.shape), "dtype", emb.dtype, flush=True)
        done+=1
    except Exception:
        fail+=1; print("SVFAIL", name, traceback.format_exc(), flush=True)
print(f"SV done={done} skip={skip} fail={fail} -> {OUTD}", flush=True)
