#!/usr/bin/env python3
"""Measure per-param smoothness/snappiness across a corpus of .motion3.json,
using the SAME analytic method as ~/work/motion_metrics (position_metrics @ fps).
READ-ONLY. Emits a tidy per-(model,motion,param) CSV + JSON.
"""
import sys, os, glob, json, csv, datetime, argparse
sys.path.insert(0, "/home/redzeplin/work/motion_metrics")
import numpy as np
import motion3_parser as mp
import smoothness as sm

MOVE_THRESH = 0.5  # param peak-to-peak below this = static, skip (same as measure_rem)

def group_of(pid):
    p = pid
    if p in ("ParamAngleX","ParamAngleY","ParamAngleZ"): return "HEAD"
    if p in ("ParamBodyAngleX","ParamBodyAngleY","ParamBodyAngleZ"): return "BODY"
    if p.startswith("ParamEyeBall"): return "EYE"
    if any(k in p for k in ("Arm","Hand","Shoulder","Elbow","ForeArm","UpperArm")): return "ARM"
    if any(k in p for k in ("Eye","Brow","Mouth","Cheek","Tere","MayuL","MayuR","Mayu")): return "FACE"
    if "Breath" in p: return "BREATH"
    if "Hair" in p or "Skirt" in p or "Bust" in p or "Sode" in p: return "PHYS"
    return "OTHER"

def measure_file(path, model, kind, fs):
    rows=[]
    try:
        d = mp.sample_motion(path, fs=fs)
    except Exception as e:
        print("ERR", path, e, file=sys.stderr); return rows
    dur=d["dur"]; native=d["native_fps"]
    mt=datetime.datetime.fromtimestamp(os.path.getmtime(path)).isoformat(timespec='seconds')
    for pid,v in d["series"].items():
        rng=float(np.ptp(v))
        if rng < MOVE_THRESH:   # only moving params
            continue
        m=sm.position_metrics(v, fs)
        rows.append({
            "kind":kind,"model":model,"motion":os.path.basename(path),
            "param":pid,"group":group_of(pid),
            "dur_s":round(dur,3),"native_fps":native,"range":round(rng,4),
            "jerk_rms":m["jerk_rms"],"max_framedelta":m["max_framedelta"],
            "sparc":m["sparc"],"ldlj_v":m["ldlj_v"],
            "vel_peak":m["vel_peak"],"acc_peak":m["acc_peak"],"n":m["n"],
            "mtime":mt,
        })
    return rows

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--fs", type=float, default=60.0)
    ap.add_argument("--out", default="/home/redzeplin/work/snappiness/data/corpus.csv")
    args=ap.parse_args()
    rows=[]
    # PRO models (official Live2D Cubism Web samples; humanoid only)
    base="/home/redzeplin/work/motion_transplant/downloads/CubismWebSamples/Samples/Resources"
    pro=["Haru","Hiyori","Mao","Mark","Natori","Ren","Rice"]  # Wanko excluded (dog, no std params)
    for m in pro:
        for f in sorted(glob.glob(f"{base}/{m}/motions/*.motion3.json")):
            rows += measure_file(f, m, "pro", args.fs)
    # extra downloaded pro models
    for f in sorted(glob.glob("/home/redzeplin/work/snappiness/extra_models/*/motions/*.motion3.json")):
        model=f.split("/extra_models/")[1].split("/")[0]
        rows += measure_file(f, model, "pro", args.fs)
    # REM current live files: act_* (gestures) and rem_idle_* (idles); exclude .bak and _w (wipe/face-only) optionally keep
    remdir="/home/redzeplin/ai-character/avatar/Open-LLM-VTuber/live2d-models/rem/motions"
    rem_files=[]
    for pat in ("act_*.motion3.json","rem_idle_*.motion3.json"):
        for f in sorted(glob.glob(os.path.join(remdir,pat))):
            if f.endswith(".motion3.json") and ".bak" not in f:
                rem_files.append(f)
    for f in rem_files:
        rows += measure_file(f, "Rem", "rem", args.fs)
    # write CSV
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    cols=["kind","model","motion","param","group","dur_s","native_fps","range",
          "jerk_rms","max_framedelta","sparc","ldlj_v","vel_peak","acc_peak","n","mtime"]
    with open(args.out,"w",newline="") as fh:
        w=csv.DictWriter(fh,fieldnames=cols); w.writeheader()
        for r in rows: w.writerow(r)
    print("wrote", args.out, "rows:", len(rows))
    # quick summary by kind/group
    import collections
    c=collections.Counter((r["kind"],r["group"]) for r in rows)
    for k in sorted(c): print(k, c[k])

if __name__=="__main__":
    main()
