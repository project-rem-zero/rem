#!/usr/bin/env python3
"""Pass-2 extended corpus measurement. Adds HaruGreeter(clean), Wanko(clean,non-humanoid),
Senko(research-only) to the clean 7-pro set. Tags license class. READ-ONLY."""
import sys, os, glob, csv, datetime
sys.path.insert(0,"/home/redzeplin/work/motion_metrics")
import numpy as np, motion3_parser as mp, smoothness as sm
MOVE=0.5
def group_of(p):
    if p in ("ParamAngleX","ParamAngleY","ParamAngleZ"): return "HEAD"
    if p in ("ParamBodyAngleX","ParamBodyAngleY","ParamBodyAngleZ"): return "BODY"
    if p.startswith("ParamEyeBall"): return "EYE"
    if any(k in p for k in ("Arm","Hand","Shoulder","Elbow","ForeArm","UpperArm")): return "ARM"
    if any(k in p for k in ("Eye","Brow","Mouth","Cheek","Tere","Mayu")): return "FACE"
    if "Breath" in p: return "BREATH"
    if any(k in p.lower() for k in ("hair","skirt","bust","sode","tail","ear","cloth","ribbon","mune","breast")): return "PHYS"
    return "OTHER"
def measure_file(path,model,kind,lic,fs=60.0):
    rows=[]
    try: d=mp.sample_motion(path,fs=fs)
    except Exception as e: print("ERR",path,e,file=sys.stderr); return rows
    for pid,v in d["series"].items():
        rng=float(np.ptp(v))
        if rng<MOVE: continue
        m=sm.position_metrics(v,fs)
        rows.append(dict(kind=kind,license=lic,model=model,motion=os.path.basename(path),
            param=pid,group=group_of(pid),dur_s=round(d["dur"],3),range=round(rng,4),
            jerk_rms=m["jerk_rms"],max_framedelta=m["max_framedelta"],sparc=m["sparc"],
            ldlj_v=m["ldlj_v"],vel_peak=m["vel_peak"],acc_peak=m["acc_peak"],n=m["n"]))
    return rows
rows=[]
base="/home/redzeplin/work/motion_transplant/downloads/CubismWebSamples/Samples/Resources"
for m in ["Haru","Hiyori","Mao","Mark","Natori","Ren","Rice"]:
    for f in sorted(glob.glob(f"{base}/{m}/motions/*.motion3.json")):
        rows+=measure_file(f,m,"pro","live2d-sample")
# Wanko (clean, non-humanoid)
for f in sorted(glob.glob(f"{base}/Wanko/motions/*.motion3.json")):
    rows+=measure_file(f,"Wanko","pro_nonhuman","live2d-sample")
# extra_models: HaruGreeter (clean), Senko (research-only)
lic_map={"HaruGreeter":("pro","live2d-free-material"),"Senko":("pro","community-research-only")}
for f in sorted(glob.glob("/home/redzeplin/work/snappiness/extra_models/*/motions/*.motion3.json")):
    model=f.split("/extra_models/")[1].split("/")[0]
    k,l=lic_map.get(model,("pro","unknown"))
    rows+=measure_file(f,model,k,l)
out="/home/redzeplin/work/snappiness/data/corpus_v2.csv"
cols=["kind","license","model","motion","param","group","dur_s","range","jerk_rms","max_framedelta","sparc","ldlj_v","vel_peak","acc_peak","n"]
with open(out,"w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=cols); w.writeheader(); [w.writerow(r) for r in rows]
print("wrote",out,"rows",len(rows))
import collections
c=collections.Counter((r["model"],r["group"]) for r in rows)
for k in sorted(c): print(f"  {k[0]:12s} {k[1]:7s} {c[k]}")
