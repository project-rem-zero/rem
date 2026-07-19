#!/usr/bin/env python3
"""Rem rich multi-param motion fingerprint (READ-ONLY on motion files).

For a .motion3.json file: sample EVERY animated Parameter curve over time,
rank params by activity, compute per-param smoothness/velocity/frequency,
detect head->hair co-movement lag, and emit:
  - <tag>_params.csv      per-param stats (one row per param)
  - <tag>_timeseries.csv  wide table ts + every active param value
  - <tag>_tracks.png      small-multiples line plot of top-N most-active params
  - <tag>_corr.png        co-movement (lagged-corr to head) + correlation heatmap
Reuses motion3_parser + smoothness. CPU only.
"""
import os, sys, json, argparse, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import motion3_parser as mp
import smoothness as sm

REGION = [
 ("head",  ("ParamAngleX", "ParamAngleY", "ParamAngleZ")),
 ("body",  ("ParamBodyAngleX", "ParamBodyAngleY", "ParamBodyAngleZ", "ParamBreath")),
 ("arm",   ("ParamArm", "ParamShoulder", "ParamUpperArm", "ParamForeArm", "ParamHand")),
 ("hair",  ("ParamHair",)),
 ("ribbon",("ParamBxRibon", "ParamBxhairornament", "ParamBxSode", "ParamBx")),
 ("eye",   ("ParamEye", "ParamCrossEyed", "ParamBxEyeBall")),
 ("brow",  ("ParamBrow",)),
 ("mouth", ("ParamMouth", "ParamBxMouth")),
]

def region_of(pid):
    for name, pre in REGION:
        for p in pre:
            if pid.startswith(p):
                return name
    return "other"

def dom_freq(x, fs):
    x = np.asarray(x, float); x = x - np.mean(x)
    if np.allclose(x, 0) or x.size < 8:
        return 0.0
    n = int(2 ** np.ceil(np.log2(x.size)))
    f = np.fft.rfftfreq(n, 1 / fs)
    P = np.abs(np.fft.rfft(x * np.hanning(x.size), n))
    P[0] = 0
    return float(f[np.argmax(P)])

def best_lag(a, b, fs, maxlag_s=0.6):
    """lag (ms) at which b best matches a (positive => b lags a)."""
    a = np.asarray(a, float) - np.mean(a)
    b = np.asarray(b, float) - np.mean(b)
    if np.allclose(a, 0) or np.allclose(b, 0):
        return None, 0.0
    ml = int(maxlag_s * fs); best = (0, -2.0)
    na = np.linalg.norm(a); nb = np.linalg.norm(b)
    for L in range(-ml, ml + 1):
        if L >= 0:
            aa = a[L:]; bb = b[:len(b) - L] if L > 0 else b
        else:
            aa = a[:len(a) + L]; bb = b[-L:]
        m = min(len(aa), len(bb))
        if m < 8:
            continue
        c = float(np.dot(aa[:m], bb[:m]) / (na * nb + 1e-9))
        if c > best[1]:
            best = (L, c)
    return best[0] / fs * 1000.0, best[1]

def analyze(path, fs=60.0):
    s = mp.sample_motion(path, fs=fs)
    ts = s["ts"]; series = s["series"]; rows = []
    for pid, val in series.items():
        rng = float(np.ptp(val))
        m = sm.position_metrics(val, fs)
        rows.append({"param": pid, "region": region_of(pid), "range": rng,
            "std": float(np.std(val)), "vel_mean": m["vel_mean"], "vel_peak": m["vel_peak"],
            "acc_peak": m["acc_peak"], "sparc": m["sparc"], "ldlj_v": m["ldlj_v"],
            "dom_freq_hz": dom_freq(val, fs), "max_framedelta": m["max_framedelta"]})
    rows.sort(key=lambda r: -r["range"])
    return {"meta": s, "ts": ts, "series": series, "rows": rows,
            "active": [r for r in rows if r["range"] > 1e-4]}

def write_csvs(res, outdir, tag):
    pcsv = os.path.join(outdir, f"{tag}_params.csv")
    with open(pcsv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["param", "region", "range", "std", "vel_mean",
            "vel_peak", "acc_peak", "sparc", "ldlj_v", "dom_freq_hz", "max_framedelta"])
        w.writeheader()
        for r in res["rows"]:
            w.writerow({k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items()})
    tcsv = os.path.join(outdir, f"{tag}_timeseries.csv")
    ids = [r["param"] for r in res["active"]]
    with open(tcsv, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["t"] + ids)
        ts = res["ts"]
        for i, t in enumerate(ts):
            w.writerow([round(float(t), 4)] + [round(float(res["series"][p][i]), 5) for p in ids])
    return pcsv, tcsv

def plot_tracks(res, outpath, tag, topn=42):
    rows = res["active"][:topn]; ts = res["ts"]
    n = len(rows); ncol = 6; nrow = int(np.ceil(max(1, n) / ncol))
    fig, ax = plt.subplots(nrow, ncol, figsize=(ncol * 2.6, nrow * 1.7), squeeze=False)
    cmap = {"head": "#d62728", "body": "#1f77b4", "arm": "#2ca02c", "hair": "#9467bd",
          "ribbon": "#8c564b", "eye": "#ff7f0e", "brow": "#e377c2", "mouth": "#17becf", "other": "#7f7f7f"}
    for k, r in enumerate(rows):
        a = ax[k // ncol][k % ncol]; v = res["series"][r["param"]]
        a.plot(ts, v, color=cmap.get(r["region"], "#333"), lw=1.1)
        a.set_title(f"{r['param']}\nrng={r['range']:.2f} {r['dom_freq_hz']:.2f}Hz", fontsize=6)
        a.tick_params(labelsize=5); a.margins(x=0)
    for k in range(n, nrow * ncol):
        ax[k // ncol][k % ncol].axis("off")
    fig.suptitle(f"Rem motion fingerprint: {tag}  ({len(res['active'])} active params, top {n} shown)", fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.98]); fig.savefig(outpath, dpi=110); plt.close(fig)

def plot_corr(res, outpath, tag, topn=24):
    rows = res["active"][:topn]; ids = [r["param"] for r in rows]
    if len(ids) < 2:
        return None, []
    M = np.vstack([res["series"][p] for p in ids])
    C = np.corrcoef(M)
    fig, ax = plt.subplots(1, 2, figsize=(15, 6.5), gridspec_kw={"width_ratios": [1.1, 1]})
    im = ax[0].imshow(C, cmap="RdBu_r", vmin=-1, vmax=1)
    ax[0].set_xticks(range(len(ids))); ax[0].set_yticks(range(len(ids)))
    ax[0].set_xticklabels(ids, rotation=90, fontsize=5); ax[0].set_yticklabels(ids, fontsize=5)
    ax[0].set_title(f"{tag}: param co-movement correlation (top {topn})", fontsize=9)
    fig.colorbar(im, ax=ax[0], fraction=0.046)
    fs = res["meta"]["fs"]; head = None
    for cand in ("ParamAngleX", "ParamAngleZ", "ParamBodyAngleZ"):
        if cand in res["series"] and np.ptp(res["series"][cand]) > 1e-3:
            head = cand; break
    txt = []
    if head:
        hv = res["series"][head]
        for p in ids:
            if p == head:
                continue
            lag, c = best_lag(hv, res["series"][p], fs)
            if lag is not None and abs(c) > 0.4:
                txt.append((region_of(p), p, lag, c))
        txt.sort(key=lambda x: (x[0], -abs(x[3])))
    ax[1].axis("off")
    lines = [f"Driver param: {head}" if head else "No head driver", ""]
    lines.append(f"{'region':7s}{'param':24s}{'lag(ms)':>9s}{'corr':>7s}")
    for reg, p, lag, c in txt[:26]:
        lines.append(f"{reg:7s}{p:24s}{lag:9.0f}{c:7.2f}")
    ax[1].text(0.0, 1.0, "\n".join(lines), va="top", ha="left", family="monospace",
               fontsize=7, transform=ax[1].transAxes)
    ax[1].set_title("Co-movement lag vs head driver (+lag => param lags head)", fontsize=9)
    fig.tight_layout(); fig.savefig(outpath, dpi=110); plt.close(fig)
    return head, txt

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--motion", required=True)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--fs", type=float, default=60.0)
    ap.add_argument("--topn", type=int, default=42)
    ap.add_argument("--outdir", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "fingerprint"))
    a = ap.parse_args(); os.makedirs(a.outdir, exist_ok=True)
    res = analyze(a.motion, a.fs)
    pcsv, tcsv = write_csvs(res, a.outdir, a.tag)
    plot_tracks(res, os.path.join(a.outdir, f"{a.tag}_tracks.png"), a.tag, a.topn)
    head, lag = plot_corr(res, os.path.join(a.outdir, f"{a.tag}_corr.png"), a.tag)
    from collections import defaultdict
    reg = defaultdict(lambda: [0, 0.0])
    for r in res["active"]:
        reg[r["region"]][0] += 1; reg[r["region"]][1] += r["range"]
    print(f"== {a.tag} :: {os.path.basename(a.motion)} dur={res['meta']['dur']:.2f}s "
          f"nParamCurves={len(res['rows'])} active(>1e-4)={len(res['active'])}")
    for k in sorted(reg, key=lambda k: -reg[k][1]):
        print(f"   {k:7s} n={reg[k][0]:3d} sum_range={reg[k][1]:.2f}")
    print("   top params:", ", ".join(f"{r['param']}({r['range']:.2f})" for r in res["active"][:10]))
    if head:
        print(f"   head driver={head}; strong lags:", [(p, round(l), round(c, 2)) for _, p, l, c in lag[:6]])
    print("   files:", pcsv, tcsv)

if __name__ == "__main__":
    main()
