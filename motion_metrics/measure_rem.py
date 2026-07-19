#!/usr/bin/env python3
"""Measure Rem's arm-motion smoothness analytically from .motion3.json curves.
READ-ONLY on the model. Samples Bezier/linear/stepped curves at FS and computes
per-param + aggregate smoothness metrics per gesture.

Usage: python3 measure_rem.py [--fs 60] [--tag baseline] [--motions-glob 'act_*']
Outputs: out/rem_<tag>.json  and out/rem_<tag>_scorecard.csv
"""
import sys, os, glob, json, hashlib, datetime, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import motion3_parser as mp
import smoothness as sm

MOTIONS_DIR = "/home/redzeplin/ai-character/avatar/Open-LLM-VTuber/live2d-models/rem/motions"
ARM_PARAMS = ["ParamArmL","ParamArmR","ParamForeArmL","ParamForeArmR",
              "ParamUpperArmL","ParamUpperArmR","ParamHandL","ParamHandR"]
BODY_PARAMS = ["ParamBodyAngleX","ParamBodyAngleY","ParamBodyAngleZ"]
MOVE_THRESH = 0.5   # param range below this = considered static, skipped


def file_sig(path):
    h = hashlib.sha1(open(path,'rb').read()).hexdigest()[:12]
    mt = datetime.datetime.fromtimestamp(os.path.getmtime(path)).isoformat(timespec='seconds')
    return h, mt


def measure_motion(path, fs):
    only = set(ARM_PARAMS + BODY_PARAMS)
    d = mp.sample_motion(path, fs=fs, only_ids=only)
    per_param = {}
    for pid in ARM_PARAMS + BODY_PARAMS:
        if pid not in d["series"]:
            continue
        v = d["series"][pid]
        if np.ptp(v) < MOVE_THRESH:
            continue
        per_param[pid] = sm.position_metrics(v, fs)
    h, mt = file_sig(path)
    arm_moving = {k:v for k,v in per_param.items() if k in ARM_PARAMS}
    agg = aggregate(arm_moving)
    agg_body = aggregate({k:v for k,v in per_param.items() if k in BODY_PARAMS})
    return {
        "motion": os.path.basename(path),
        "sha1": h, "mtime": mt,
        "dur_s": d["dur"], "native_fps": d["native_fps"], "fs": fs,
        "n_arm_moving": len(arm_moving),
        "arm_agg": agg, "body_agg": agg_body,
        "per_param": per_param,
    }


def aggregate(pp):
    if not pp:
        return {}
    def col(key):
        return np.array([m[key] for m in pp.values() if m.get(key) is not None
                         and not (isinstance(m[key],float) and np.isnan(m[key]))])
    def safemean(a): return float(np.mean(a)) if a.size else float('nan')
    def safemax(a): return float(np.max(a)) if a.size else float('nan')
    def safesum(a): return float(np.sum(a)) if a.size else float('nan')
    return {
        "sparc_mean": safemean(col("sparc")),
        "sparc_worst": float(np.min(col("sparc"))) if col("sparc").size else float('nan'),  # most negative
        "ldlj_v_mean": safemean(col("ldlj_v")),
        "ldlj_v_worst": float(np.min(col("ldlj_v"))) if col("ldlj_v").size else float('nan'),
        "jerk_rms_mean": safemean(col("jerk_rms")),
        "jerk_rms_max": safemax(col("jerk_rms")),
        "max_framedelta_max": safemax(col("max_framedelta")),
        "int_sq_jerk_sum": safesum(col("int_sq_jerk")),
        "vel_peak_max": safemax(col("vel_peak")),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fs", type=float, default=60.0)
    ap.add_argument("--tag", default="baseline")
    ap.add_argument("--motions-glob", default="act_*.motion3.json")
    ap.add_argument("--outdir", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),"out"))
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    paths = sorted(glob.glob(os.path.join(MOTIONS_DIR, args.motions_glob)))
    results = []
    for p in paths:
        try:
            r = measure_motion(p, args.fs)
            if r["n_arm_moving"] > 0:
                results.append(r)
        except Exception as e:
            print("ERR", os.path.basename(p), e, file=sys.stderr)
    meta = {
        "measured_at": datetime.datetime.now().isoformat(timespec='seconds'),
        "fs": args.fs, "tag": args.tag, "motions_dir": MOTIONS_DIR,
        "glob": args.motions_glob, "n_motions": len(results),
        "arm_params": ARM_PARAMS, "move_thresh": MOVE_THRESH,
    }
    blob = {"meta": meta, "results": results}
    jpath = os.path.join(args.outdir, f"rem_{args.tag}.json")
    json.dump(blob, open(jpath,"w"), indent=1)
    # scorecard CSV (arm aggregate per gesture)
    cpath = os.path.join(args.outdir, f"rem_{args.tag}_scorecard.csv")
    cols = ["motion","dur_s","n_arm_moving","sparc_mean","sparc_worst",
            "ldlj_v_mean","ldlj_v_worst","jerk_rms_max","max_framedelta_max",
            "int_sq_jerk_sum","mtime","sha1"]
    with open(cpath,"w") as fh:
        fh.write(",".join(cols)+"\n")
        for r in results:
            a=r["arm_agg"]
            row=[r["motion"], f"{r['dur_s']:.3f}", r["n_arm_moving"],
                 f"{a.get('sparc_mean',float('nan')):.4f}",
                 f"{a.get('sparc_worst',float('nan')):.4f}",
                 f"{a.get('ldlj_v_mean',float('nan')):.4f}",
                 f"{a.get('ldlj_v_worst',float('nan')):.4f}",
                 f"{a.get('jerk_rms_max',float('nan')):.2f}",
                 f"{a.get('max_framedelta_max',float('nan')):.4f}",
                 f"{a.get('int_sq_jerk_sum',float('nan')):.2f}",
                 r["mtime"], r["sha1"]]
            fh.write(",".join(str(x) for x in row)+"\n")
    # overall corpus summary
    def gather(key):
        return np.array([r["arm_agg"].get(key) for r in results
                         if r["arm_agg"].get(key) is not None
                         and not np.isnan(r["arm_agg"].get(key))])
    summary = {k: (float(np.mean(gather(k))), float(np.median(gather(k))))
               for k in ["sparc_mean","ldlj_v_mean","jerk_rms_max","max_framedelta_max"]}
    print("== Rem", args.tag, "==", len(results),"gestures, fs",args.fs)
    print("corpus (mean, median):")
    for k,v in summary.items(): print(f"  {k:20s} mean={v[0]:.4f} median={v[1]:.4f}")
    print("json:",jpath,"\ncsv:",cpath)

if __name__ == "__main__":
    main()
