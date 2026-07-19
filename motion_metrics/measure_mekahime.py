#!/usr/bin/env python3
"""Measure MekaHime (Amika) arm/body motion smoothness from video clips.

Method: dense optical flow (Farneback) on a BODY ROI (excludes head band &
bottom captions). Per-frame mean flow magnitude = a SPEED signal. From that we
compute the SAME cross-comparable smoothness metrics (SPARC, LDLJ-V) used for
Rem, plus accel/jerk of the speed signal. This is the TARGET ("natural"/smooth).

Usage: python3 measure_mekahime.py [--fps 30] [--width 240] [--limit N]
Outputs: out/mekahime.json, out/mekahime_scorecard.csv
"""
import sys, os, glob, json, argparse, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import cv2
import smoothness as sm

CLIPS_DIR = "/home/redzeplin/mekahime/drive/mekahime clips"
# Body ROI as fraction of height: top excludes head, bottom excludes captions.
ROI_TOP, ROI_BOT = 0.28, 0.90


def flow_speed_series(path, fps, width):
    cap = cv2.VideoCapture(path)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(src_fps / fps)))
    prev = None
    speeds = []
    fidx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if fidx % step != 0:
            fidx += 1; continue
        fidx += 1
        h, w = frame.shape[:2]
        scale = width / float(w)
        small = cv2.resize(frame, (width, int(h*scale)), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        H = gray.shape[0]
        roi = gray[int(H*ROI_TOP):int(H*ROI_BOT), :]
        if prev is None:
            prev = roi; continue
        flow = cv2.calcOpticalFlowFarneback(prev, roi, None,
                    0.5, 3, 15, 3, 5, 1.2, 0)
        mag = np.sqrt(flow[...,0]**2 + flow[...,1]**2)
        speeds.append(float(np.mean(mag)))
        prev = roi
    cap.release()
    eff_fps = src_fps / step
    return np.array(speeds, dtype=float), eff_fps, src_fps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--width", type=int, default=240)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--outdir", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),"out"))
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    paths = sorted(glob.glob(os.path.join(CLIPS_DIR, "*.mp4")))
    if args.limit: paths = paths[:args.limit]
    results = []
    for i,p in enumerate(paths):
        try:
            speed, eff_fps, src_fps = flow_speed_series(p, args.fps, args.width)
            if speed.size < 8:
                continue
            m = sm.speed_metrics(speed, eff_fps)
            m["clip"] = os.path.basename(p)
            m["eff_fps"] = eff_fps
            results.append(m)
            print(f"[{i+1}/{len(paths)}] {os.path.basename(p)} n={m['n']} "
                  f"sparc={m['sparc']:.3f} ldlj={m['ldlj_v']:.3f} "
                  f"velmean={m['vel_mean']:.3f}", flush=True)
        except Exception as e:
            print("ERR", os.path.basename(p), e, file=sys.stderr, flush=True)
    # aggregate
    def col(k):
        return np.array([r[k] for r in results if r.get(k) is not None
                         and not (isinstance(r[k],float) and np.isnan(r[k]))])
    summary = {}
    for k in ["sparc","ldlj_v","jerk_rms","vel_mean","vel_peak","max_framedelta"]:
        c = col(k)
        summary[k] = {"mean": float(np.mean(c)), "median": float(np.median(c)),
                      "p25": float(np.percentile(c,25)), "p75": float(np.percentile(c,75)),
                      "n": int(c.size)}
    meta = {"measured_at": datetime.datetime.now().isoformat(timespec='seconds'),
            "fps": args.fps, "width": args.width, "roi": [ROI_TOP, ROI_BOT],
            "clips_dir": CLIPS_DIR, "n_clips": len(results)}
    blob = {"meta": meta, "summary": summary, "results": results}
    jpath = os.path.join(args.outdir, "mekahime.json")
    json.dump(blob, open(jpath,"w"), indent=1)
    cpath = os.path.join(args.outdir, "mekahime_scorecard.csv")
    cols = ["clip","n","dur_s","eff_fps","vel_mean","vel_peak","jerk_rms","max_framedelta","sparc","ldlj_v"]
    with open(cpath,"w") as fh:
        fh.write(",".join(cols)+"\n")
        for r in results:
            fh.write(",".join(str(r.get(c)) for c in cols)+"\n")
    print("\n== MekaHime summary (n=%d clips) ==" % len(results))
    for k,v in summary.items():
        print(f"  {k:16s} mean={v['mean']:.4f} median={v['median']:.4f} "
              f"IQR[{v['p25']:.4f},{v['p75']:.4f}]")
    print("json:",jpath,"\ncsv:",cpath)

if __name__ == "__main__":
    main()
