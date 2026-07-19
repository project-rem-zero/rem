#!/usr/bin/env python3
"""Windowed optical-flow smoothness over a set of videos (Rem renders OR MekaHime).
Identical pipeline for both -> apples-to-apples.

Usage:
  python3 measure_videos.py --glob '/path/*.mp4' --tag mekahime [--fps 30 --width 240 --win 3 --hop 1.5 --limit N]
Outputs: out/<tag>_flow.json , out/<tag>_flow_scorecard.csv
"""
import os, sys, glob, json, argparse, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import flow_video as fv

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--glob", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--fps", type=float, default=30.0)
    ap.add_argument("--width", type=int, default=240)
    ap.add_argument("--win", type=float, default=3.0)
    ap.add_argument("--hop", type=float, default=1.5)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--outdir", default=os.path.join(os.path.dirname(os.path.abspath(__file__)),"out"))
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    paths = sorted(glob.glob(args.glob))
    if args.limit: paths = paths[:args.limit]
    per_clip = []; all_windows = []
    for i,p in enumerate(paths):
        try:
            speed, eff = fv.flow_speed_series(p, args.fps, args.width)
            if speed.size < 8: 
                print("skip(short)", os.path.basename(p), flush=True); continue
            wins, overall = fv.windowed_metrics(speed, eff, args.win, args.hop)
            agg = fv.agg_windows(wins)
            rec = {"clip": os.path.basename(p), "eff_fps": eff,
                   "n_frames": int(speed.size), "dur_s": float(speed.size/eff),
                   "n_windows": len(wins), "win_agg": agg, "overall": overall}
            per_clip.append(rec); all_windows.extend(wins)
            sp = agg.get("sparc",{}).get("median",float('nan'))
            lj = agg.get("ldlj_v",{}).get("median",float('nan'))
            print(f"[{i+1}/{len(paths)}] {os.path.basename(p)} wins={len(wins)} "
                  f"sparc_med={sp:.3f} ldlj_med={lj:.3f}", flush=True)
        except Exception as e:
            print("ERR", os.path.basename(p), e, file=sys.stderr, flush=True)
    corpus = fv.agg_windows(all_windows)  # pooled over ALL windows
    meta = {"measured_at": datetime.datetime.now().isoformat(timespec='seconds'),
            "tag": args.tag, "glob": args.glob, "fps": args.fps, "width": args.width,
            "win_s": args.win, "hop_s": args.hop, "roi": [fv.ROI_TOP, fv.ROI_BOT],
            "n_clips": len(per_clip), "n_windows": len(all_windows)}
    blob = {"meta": meta, "corpus_window_agg": corpus, "per_clip": per_clip}
    jpath = os.path.join(args.outdir, f"{args.tag}_flow.json")
    json.dump(blob, open(jpath,"w"), indent=1)
    cpath = os.path.join(args.outdir, f"{args.tag}_flow_scorecard.csv")
    with open(cpath,"w") as fh:
        fh.write("clip,dur_s,n_windows,sparc_med,ldlj_v_med,jerk_rms_med,vel_mean_med,max_framedelta_med\n")
        for r in per_clip:
            a=r["win_agg"]
            g=lambda k: a.get(k,{}).get("median",float('nan'))
            fh.write(f"{r['clip']},{r['dur_s']:.2f},{r['n_windows']},"
                     f"{g('sparc'):.4f},{g('ldlj_v'):.4f},{g('jerk_rms'):.2f},"
                     f"{g('vel_mean'):.4f},{g('max_framedelta'):.4f}\n")
    print(f"\n== {args.tag}: pooled window corpus (n_win={len(all_windows)}) ==")
    for k in ["sparc","ldlj_v","jerk_rms","vel_mean","max_framedelta"]:
        v=corpus.get(k,{})
        print(f"  {k:16s} median={v.get('median',float('nan')):.4f} "
              f"mean={v.get('mean',float('nan')):.4f} IQR[{v.get('p25',float('nan')):.4f},{v.get('p75',float('nan')):.4f}]")
    print("json:",jpath,"csv:",cpath)

if __name__=="__main__":
    main()
