"""Parse Cubism .motion3.json curves and sample them to a uniform time grid.

Segment format in "Segments": starts [t0, v0], then repeated blocks:
  type 0 Linear         -> +[t, v]            (step 3)
  type 1 Bezier         -> +[c1t,c1v,c2t,c2v,t,v] (step 7)
  type 2 Stepped        -> +[t, v]            (step 3)
  type 3 InverseStepped -> +[t, v]            (step 3)
"""
import json
import numpy as np


def _bezier(p0, p1, p2, p3, ts):
    # cubic bezier evaluated by solving for parameter u from x(time).
    # We sample in u and interpolate value vs time -> robust + monotone-ish.
    u = np.linspace(0, 1, 64)
    mt = 1 - u
    bx = (mt**3)*p0[0] + 3*(mt**2)*u*p1[0] + 3*mt*(u**2)*p2[0] + (u**3)*p3[0]
    by = (mt**3)*p0[1] + 3*(mt**2)*u*p1[1] + 3*mt*(u**2)*p2[1] + (u**3)*p3[1]
    return np.interp(ts, bx, by)


def sample_curve(segments, ts):
    """Sample one curve's Segments at times ts (sorted). Returns values."""
    s = segments
    out = np.empty_like(ts, dtype=float)
    out[:] = np.nan
    t0, v0 = s[0], s[1]
    i = 2
    cur_t, cur_v = t0, v0
    # before first point -> hold first value
    out[ts <= t0] = v0
    while i < len(s):
        seg = int(s[i])
        if seg == 1:  # bezier
            c1 = (s[i+1], s[i+2]); c2 = (s[i+3], s[i+4]); end = (s[i+5], s[i+6])
            mask = (ts > cur_t) & (ts <= end[0])
            if mask.any():
                out[mask] = _bezier((cur_t, cur_v), c1, c2, end, ts[mask])
            cur_t, cur_v = end; i += 7
        elif seg == 0:  # linear
            end = (s[i+1], s[i+2])
            mask = (ts > cur_t) & (ts <= end[0])
            if mask.any():
                out[mask] = np.interp(ts[mask], [cur_t, end[0]], [cur_v, end[1]])
            cur_t, cur_v = end; i += 3
        elif seg == 2:  # stepped: hold cur_v until end time, then jump
            end = (s[i+1], s[i+2])
            mask = (ts > cur_t) & (ts < end[0])
            out[mask] = cur_v
            out[ts == end[0]] = end[1]
            cur_t, cur_v = end; i += 3
        elif seg == 3:  # inverse stepped: jump to end value immediately
            end = (s[i+1], s[i+2])
            mask = (ts > cur_t) & (ts <= end[0])
            out[mask] = end[1]
            cur_t, cur_v = end; i += 3
        else:
            raise ValueError("unknown segment type %r at %d" % (seg, i))
    # after last point -> hold
    out[ts > cur_t] = cur_v
    # fill any residual nan by forward value
    if np.isnan(out).any():
        idx = np.where(~np.isnan(out))[0]
        if idx.size:
            out = np.interp(np.arange(len(out)),
                            idx, out[idx])
    return out


def load_motion(path):
    with open(path) as fh:
        return json.load(fh)


def sample_motion(path, fs=60.0, only_ids=None):
    """Return dict id -> sampled value array, plus time grid and meta."""
    m = load_motion(path)
    dur = float(m["Meta"]["Duration"])
    n = max(2, int(round(dur * fs)) + 1)
    ts = np.linspace(0, dur, n)
    series = {}
    for c in m["Curves"]:
        if c.get("Target") != "Parameter":
            continue
        cid = c["Id"]
        if only_ids is not None and cid not in only_ids:
            continue
        series[cid] = sample_curve(c["Segments"], ts)
    return {"ts": ts, "fs": fs, "dur": dur, "native_fps": m["Meta"].get("Fps"),
            "series": series}
