#!/usr/bin/env python3
"""Multi-point motion tracking for reference avatar/VTuber clips (CPU only).

Anime faces routinely defeat facial-landmark estimators (MediaPipe FaceMesh /
dlib are trained on photoreal human faces), so the robust, model-agnostic
method used here is a DENSE OPTICAL-FLOW GRID:
  - dense Farneback flow per frame (OpenCV),
  - the flow field is partitioned into a GxG grid of cells (default 8x8 = 64),
  - each cell yields per-frame (vx, vy, speed) -> dozens of motion signals,
    exactly the "multi-value tracking overlay" idea, without tracker drift.

Outputs (per clip tag):
  - <tag>_grid.json       per-cell stats + global signature
  - <tag>_overlay.png     representative frame + mean per-cell flow arrows + speed heat
  - <tag>_tracks.png      small-multiples of every cell's speed signal
Reuses smoothness.py (SPARC / LDLJ-V / velocity stats).

Optionally attempts MediaPipe FaceMesh first (--try-mediapipe); reports whether
it found a face. Defaults to grid (recommended for anime).
"""
import os, sys, json, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import smoothness as sm

def grid_flow_series(path, fps=20.0, width=320, G=8):
    cap = cv2.VideoCapture(path)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(src_fps / fps)))
    prev = None; fidx = 0
    vx = []; vy = []; sp = []           # each: list of GxG arrays over time
    rep_frame = None; flow_accum = None
    while True:
        ok, frame = cap.read()
        if not ok: break
        if fidx % step != 0:
            fidx += 1; continue
        fidx += 1
        h, w = frame.shape[:2]
        scale = width / float(w)
        small = cv2.resize(frame, (width, int(h * scale)), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        if prev is None:
            prev = gray; rep_frame = small.copy(); continue
        flow = cv2.calcOpticalFlowFarneback(prev, gray, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        H, W = gray.shape
        cvx = np.zeros((G, G)); cvy = np.zeros((G, G)); csp = np.zeros((G, G))
        ys = np.linspace(0, H, G + 1).astype(int); xs = np.linspace(0, W, G + 1).astype(int)
        for gy in range(G):
            for gx in range(G):
                cell = flow[ys[gy]:ys[gy+1], xs[gx]:xs[gx+1]]
                cvx[gy, gx] = float(np.mean(cell[..., 0]))
                cvy[gy, gx] = float(np.mean(cell[..., 1]))
                csp[gy, gx] = float(np.mean(np.sqrt(cell[..., 0]**2 + cell[..., 1]**2)))
        vx.append(cvx); vy.append(cvy); sp.append(csp)
        mag = np.sqrt(flow[..., 0]**2 + flow[..., 1]**2)
        flow_accum = mag if flow_accum is None else flow_accum + mag
        prev = gray
    cap.release()
    eff = src_fps / step
    return (np.array(vx), np.array(vy), np.array(sp), eff,
            rep_frame, (flow_accum / max(1, len(sp))) if flow_accum is not None else None,
            (ys, xs) if 'ys' in dir() else None)

def dom_freq(x, fs):
    x = np.asarray(x, float); x = x - np.mean(x)
    if x.size < 8 or np.allclose(x, 0): return 0.0
    n = int(2 ** np.ceil(np.log2(x.size)))
    f = np.fft.rfftfreq(n, 1 / fs); P = np.abs(np.fft.rfft(x * np.hanning(x.size), n)); P[0] = 0
    return float(f[np.argmax(P)])

def best_lag(a, b, fs, maxlag_s=0.6):
    a = np.asarray(a, float) - np.mean(a); b = np.asarray(b, float) - np.mean(b)
    if np.allclose(a, 0) or np.allclose(b, 0): return None, 0.0
    ml = int(maxlag_s * fs); na = np.linalg.norm(a); nb = np.linalg.norm(b); best = (0, -2.0)
    for L in range(-ml, ml + 1):
        if L >= 0: aa = a[L:]; bb = b[:len(b) - L] if L > 0 else b
        else: aa = a[:len(a) + L]; bb = b[-L:]
        m = min(len(aa), len(bb))
        if m < 8: continue
        c = float(np.dot(aa[:m], bb[:m]) / (na * nb + 1e-9))
        if c > best[1]: best = (L, c)
    return best[0] / fs * 1000.0, best[1]

def analyze(path, tag, outdir, fps=20.0, width=320, G=8):
    vx, vy, sp, eff, rep, heat, _ = grid_flow_series(path, fps, width, G)
    if sp.shape[0] < 8:
        return {"tag": tag, "error": "too few frames", "n": int(sp.shape[0])}
    T = sp.shape[0]
    cells = []
    for gy in range(G):
        for gx in range(G):
            s = sp[:, gy, gx]
            m = sm.speed_metrics(s, eff)
            cells.append({"row": gy, "col": gx, "rms_speed": float(np.sqrt(np.mean(s**2))),
                "mean_speed": float(np.mean(s)), "peak_speed": float(np.max(s)),
                "dom_freq_hz": dom_freq(s, eff), "sparc": m["sparc"], "ldlj_v": m["ldlj_v"]})
    cells.sort(key=lambda c: -c["rms_speed"])
    glob_speed = sp.reshape(T, -1).mean(axis=1)
    gm = sm.speed_metrics(glob_speed, eff)
    # 3x3 coarse region energy share
    energy = sp.mean(axis=0)              # GxG mean speed
    def band(r0, r1, c0, c1): return float(energy[r0:r1, c0:c1].sum())
    third = G // 3 if G >= 3 else 1
    tot = float(energy.sum()) + 1e-9
    regions = {
        "top":    band(0, G//3, 0, G) / tot,
        "mid":    band(G//3, 2*G//3, 0, G) / tot,
        "bottom": band(2*G//3, G, 0, G) / tot,
        "left":   band(0, G, 0, G//3) / tot,
        "center": band(0, G, G//3, 2*G//3) / tot,
        "right":  band(0, G, 2*G//3, G) / tot,
    }
    # co-movement: head cell (top-center, highest-energy in top-center block) horiz vel
    tc_r, tc_c = max(1, G//6), G // 2
    head_h = vx[:, tc_r, tc_c]
    lags = []
    for c in cells[:20]:
        if c["row"] <= G//3: continue           # skip head band itself
        lag, corr = best_lag(head_h, vx[:, c["row"], c["col"]], eff)
        if lag is not None and abs(corr) > 0.35:
            lags.append({"row": c["row"], "col": c["col"], "lag_ms": lag, "corr": corr})
    sig = {"tag": tag, "src": os.path.basename(path), "eff_fps": float(eff),
           "n_frames": int(T), "dur_s": float(T / eff), "grid": G,
           "global": {"rms_speed": float(np.sqrt(np.mean(glob_speed**2))),
                      "mean_speed": gm["vel_mean"], "peak_speed": gm["vel_peak"],
                      "dom_freq_hz": dom_freq(glob_speed, eff),
                      "sparc": gm["sparc"], "ldlj_v": gm["ldlj_v"]},
           "region_energy_share": regions, "top_cells": cells[:12],
           "headlag": lags[:12]}
    os.makedirs(outdir, exist_ok=True)
    json.dump({"signature": sig, "cells": cells}, open(os.path.join(outdir, f"{tag}_grid.json"), "w"), indent=1)
    _overlay(rep, vx, vy, heat, G, os.path.join(outdir, f"{tag}_overlay.png"), tag)
    _tracks(sp, eff, G, os.path.join(outdir, f"{tag}_tracks.png"), tag)
    return sig

def _overlay(rep, vx, vy, heat, G, outpath, tag):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    if rep is None: return
    H, W = rep.shape[:2]
    fig, ax = plt.subplots(1, 2, figsize=(13, 6))
    ax[0].imshow(cv2.cvtColor(rep, cv2.COLOR_BGR2RGB))
    ys = np.linspace(0, H, G + 1).astype(int); xs = np.linspace(0, W, G + 1).astype(int)
    mvx = vx.mean(axis=0) * 6; mvy = vy.mean(axis=0) * 6
    amp = np.sqrt(vx**2 + vy**2).mean(axis=0)
    amp_n = amp / (amp.max() + 1e-9)
    for gy in range(G):
        for gx in range(G):
            cy = (ys[gy] + ys[gy+1]) / 2; cx = (xs[gx] + xs[gx+1]) / 2
            ax[0].plot(cx, cy, 'o', color='cyan', ms=2 + 8*amp_n[gy, gx], alpha=0.5)
            ax[0].arrow(cx, cy, mvx[gy, gx], mvy[gy, gx], color='yellow', width=0.4,
                        head_width=2.5, length_includes_head=True)
    ax[0].set_title(f"{tag}: mean per-cell flow ({G}x{G}={G*G} points)", fontsize=10)
    ax[0].axis("off")
    im = ax[1].imshow(amp, cmap="magma"); ax[1].set_title("per-cell mean flow amplitude", fontsize=10)
    fig.colorbar(im, ax=ax[1], fraction=0.046); ax[1].set_xticks(range(G)); ax[1].set_yticks(range(G))
    fig.tight_layout(); fig.savefig(outpath, dpi=110); plt.close(fig)

def _tracks(sp, eff, G, outpath, tag):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    T = sp.shape[0]; ts = np.arange(T) / eff
    fig, ax = plt.subplots(G, G, figsize=(G*1.7, G*1.1), squeeze=False)
    vmax = np.percentile(sp, 99)
    for gy in range(G):
        for gx in range(G):
            a = ax[gy][gx]; a.plot(ts, sp[:, gy, gx], lw=0.7, color="#1f77b4")
            a.set_ylim(0, vmax * 1.1); a.set_xticks([]); a.set_yticks([])
    fig.suptitle(f"{tag}: per-cell speed signals ({G}x{G} grid, rows=top->bottom)", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, 0.97]); fig.savefig(outpath, dpi=100); plt.close(fig)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--fps", type=float, default=20.0)
    ap.add_argument("--width", type=int, default=320)
    ap.add_argument("--grid", type=int, default=8)
    ap.add_argument("--outdir", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "reftrack"))
    a = ap.parse_args()
    sig = analyze(a.video, a.tag, a.outdir, a.fps, a.width, a.grid)
    print(json.dumps(sig, indent=1))

if __name__ == "__main__":
    main()
