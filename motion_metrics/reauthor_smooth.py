#!/usr/bin/env python3
"""Re-author Rem gesture .motion3.json curves: replace stepped/linear/bezier
segments on CONTINUOUS GEOMETRY params with monotone (Fritsch-Carlson) cubic
Bezier segments => bell-shaped velocity, NO mid-gesture snap, NO overshoot,
full original amplitude preserved. Discrete facial toggle params (blink, brow
form, teeth/sweat/shadow on-off, eyeball saccade) are left UNTOUCHED by design.

Modes:
  oneshot : Loop=False, keep anchors as-is (gesture ends displaced; engine
            fade-out cross-fades back to idle = smooth return). fades fi/fo.
  loop    : Loop=True, close end!=start gap on smoothed params so the wrap is
            seamless (multi-anchor: force last=first; pure one-way 2-anchor:
            insert a mid peak so it becomes out-and-back, preserving amplitude),
            periodic C1 tangents.

Usage:
  python3 reauthor_smooth.py --file <path> --mode oneshot|loop \
      --fade-in 0.2 --fade-out 0.45 [--in-suffix .bak.v2-...] [--out <path>]
Reads SOURCE curves from --src (default: the file itself) and writes --out
(default: the file itself).
"""
import json, sys, os, argparse, copy

# Smooth ALL continuous-geometry params; leave only DISCRETE/TOGGLE facial params
# (blink, brow/mouth form presets, teeth/sweat/shadow on-off, eyeball saccade,
# cheek/blush, expression-select toggles) untouched -- fast by design.
DENY = ['eye', 'brow', 'mouth', 'teeth', 'kaokage', 'ase', 'cheek', 'tere',
        '_ex', '_onoff', 'option', 'select', 'talk', 'zaiaku', 'form']

def is_smooth(cid):
    l = cid.lower()
    return not any(d in l for d in DENY)

def get_anchors(seg):
    a = [(float(seg[0]), float(seg[1]))]
    i = 2
    while i < len(seg):
        t = int(seg[i])
        if t == 1:
            a.append((float(seg[i+5]), float(seg[i+6]))); i += 7
        else:
            a.append((float(seg[i+1]), float(seg[i+2]))); i += 3
    return a

def dedup(anchors):
    out = [list(anchors[0])]
    for t, v in anchors[1:]:
        if t - out[-1][0] < 1e-6:
            out[-1][1] = v          # collapse same-time, keep later value
        else:
            out.append([t, v])
    return [(t, v) for t, v in out]

def fc_tangents(ts, vs, periodic):
    """Fritsch-Carlson monotone tangents (no overshoot)."""
    n = len(ts)
    m = [0.0]*n
    if n == 1:
        return m
    h = [ts[k+1]-ts[k] for k in range(n-1)]
    d = [(vs[k+1]-vs[k])/h[k] if h[k] > 0 else 0.0 for k in range(n-1)]
    if n == 2:
        m[0] = m[1] = d[0]
        return m
    for k in range(1, n-1):
        if d[k-1] == 0 or d[k] == 0 or (d[k-1]*d[k] < 0):
            m[k] = 0.0
        else:
            w1 = 2*h[k] + h[k-1]; w2 = h[k] + 2*h[k-1]
            m[k] = (w1+w2) / (w1/d[k-1] + w2/d[k])
    if periodic and vs[-1] == vs[0]:
        din, dout = d[-1], d[0]
        if din == 0 or dout == 0 or (din*dout < 0):
            mw = 0.0
        else:
            w1 = 2*h[0] + h[-1]; w2 = h[0] + 2*h[-1]
            mw = (w1+w2) / (w1/din + w2/dout)
        m[0] = m[-1] = mw
    else:
        # one-sided ends, clamped to keep monotone (<=3x adjacent secant)
        def clamp_end(me, de):
            if de == 0:
                return 0.0
            if me*de <= 0:
                return 0.0
            return max(min(me, 3*de), 3*de) if de < 0 else min(max(me, 0.0), 3*de)
        m[0] = clamp_end(d[0], d[0])
        m[-1] = clamp_end(d[-1], d[-1])
        m[0] = d[0]; m[-1] = d[-1]
    return m

def build_segments(anchors, periodic):
    anchors = dedup(anchors)
    ts = [a[0] for a in anchors]; vs = [a[1] for a in anchors]
    m = fc_tangents(ts, vs, periodic)
    seg = [round(ts[0], 6), round(vs[0], 6)]
    for k in range(len(anchors)-1):
        t0, v0 = ts[k], vs[k]; t1, v1 = ts[k+1], vs[k+1]
        h = t1 - t0
        c1t = t0 + h/3.0; c1v = v0 + m[k]*h/3.0
        c2t = t1 - h/3.0; c2v = v1 - m[k+1]*h/3.0
        seg += [1, round(c1t,6), round(c1v,6), round(c2t,6), round(c2v,6),
                round(t1,6), round(v1,6)]
    return seg

def close_loop_anchors(anchors, dur):
    """Make a smoothed param loop seamlessly while preserving amplitude."""
    anchors = dedup(anchors)
    if len(anchors) <= 1:
        return anchors
    v0 = anchors[0][1]; vend = anchors[-1][1]
    if abs(vend - v0) < 0.5:
        anchors[-1] = (anchors[-1][0], v0)   # snap-close tiny gap
        return anchors
    if len(anchors) == 2:
        # pure one-way -> out-and-back: peak at mid, return to start at end
        tmid = anchors[0][0] + (dur - anchors[0][0]) * 0.5
        return [anchors[0], (tmid, vend), (anchors[-1][0], v0)]
    # multi-anchor: existing interior anchors carry the excursion; just return end->start
    anchors[-1] = (anchors[-1][0], v0)
    return anchors

def reauthor(src_path, out_path, mode, fi, fo):
    d = json.load(open(src_path))
    dur = float(d['Meta']['Duration'])
    periodic = (mode == 'loop')
    n_smoothed = 0
    seg_total = 0; pt_total = 0
    for cv in d['Curves']:
        if cv.get('Target') == 'Parameter' and is_smooth(cv['Id']):
            anchors = get_anchors(cv['Segments'])
            if mode == 'loop':
                anchors = close_loop_anchors(anchors, dur)
            cv['Segments'] = build_segments(anchors, periodic)
            n_smoothed += 1
        # tally
        s = cv['Segments']; i = 2; nseg = 0; npt = 1
        while i < len(s):
            t = int(s[i]); nseg += 1
            if t == 1: npt += 1; i += 7
            else: npt += 1; i += 3
        seg_total += nseg; pt_total += npt
    M = d['Meta']
    M['Loop'] = (mode == 'loop')
    M['FadeInTime'] = fi
    M['FadeOutTime'] = fo
    M['CurveCount'] = len(d['Curves'])
    M['TotalSegmentCount'] = seg_total
    M['TotalPointCount'] = pt_total
    json.dump(d, open(out_path, 'w'), separators=(',', ':'))
    return n_smoothed

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file', required=True)
    ap.add_argument('--src', default=None, help='source to read curves from (default: --file)')
    ap.add_argument('--out', default=None, help='output (default: --file)')
    ap.add_argument('--mode', choices=['oneshot','loop'], default='oneshot')
    ap.add_argument('--fade-in', type=float, default=0.2)
    ap.add_argument('--fade-out', type=float, default=0.45)
    args = ap.parse_args()
    src = args.src or args.file
    out = args.out or args.file
    n = reauthor(src, out, args.mode, args.fade_in, args.fade_out)
    print(f"{os.path.basename(out)}: mode={args.mode} fi={args.fade_in} fo={args.fade_out} smoothed_params={n}")

if __name__ == '__main__':
    main()
