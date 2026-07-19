"""Optical-flow body-motion smoothness for ANY video, with windowing so clips of
different lengths are compared fairly. Used identically on Rem-rendered gesture
videos and MekaHime clips -> apples-to-apples cross-model comparison.

speed signal = per-frame mean Farneback flow magnitude over a body ROI.
Windowed: split speed series into WIN_S-second windows, compute SPARC/LDLJ-V per
window, aggregate. (LDLJ/SPARC are duration-sensitive, so equal windows matter.)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import smoothness as sm

ROI_TOP, ROI_BOT = 0.28, 0.90


def flow_speed_series(path, fps=30.0, width=240, roi=(ROI_TOP, ROI_BOT)):
    cap = cv2.VideoCapture(path)
    src_fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    step = max(1, int(round(src_fps / fps)))
    prev = None; speeds = []; fidx = 0
    while True:
        ok, frame = cap.read()
        if not ok: break
        if fidx % step != 0:
            fidx += 1; continue
        fidx += 1
        h, w = frame.shape[:2]
        scale = width / float(w)
        small = cv2.resize(frame, (width, int(h*scale)), interpolation=cv2.INTER_AREA)
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        H = gray.shape[0]
        sub = gray[int(H*roi[0]):int(H*roi[1]), :]
        if prev is None:
            prev = sub; continue
        flow = cv2.calcOpticalFlowFarneback(prev, sub, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        speeds.append(float(np.mean(np.sqrt(flow[...,0]**2 + flow[...,1]**2))))
        prev = sub
    cap.release()
    return np.array(speeds, float), src_fps/step


def windowed_metrics(speed, fs, win_s=3.0, hop_s=1.5, min_frac=0.8):
    """Return list of per-window metric dicts + overall (non-windowed) dict."""
    wlen = int(round(win_s*fs)); hop = int(round(hop_s*fs))
    wins = []
    if wlen >= 8:
        i = 0
        while i + int(wlen*min_frac) <= len(speed):
            seg = speed[i:i+wlen]
            if seg.size >= 8 and np.ptp(seg) > 0:
                wins.append(sm.speed_metrics(seg, fs))
            i += hop
    overall = sm.speed_metrics(speed, fs) if speed.size >= 8 else {}
    return wins, overall


def agg_windows(wins, keys=("sparc","ldlj_v","jerk_rms","vel_mean","vel_peak","max_framedelta")):
    out = {}
    for k in keys:
        c = np.array([w[k] for w in wins if w.get(k) is not None
                      and not (isinstance(w[k],float) and np.isnan(w[k]))])
        if c.size:
            out[k] = {"mean": float(np.mean(c)), "median": float(np.median(c)),
                      "p25": float(np.percentile(c,25)), "p75": float(np.percentile(c,75)),
                      "n": int(c.size)}
    return out
