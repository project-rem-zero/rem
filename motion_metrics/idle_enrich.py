#!/usr/bin/env python3
"""Enrich Rem's idle motions with low-amplitude sympathetic secondary motion so
many params co-move (like her original rig) while staying smooth. Adds:
  - hair: lagged & scaled copy of head ParamAngleZ (follow-through)
  - ribbon/ornament: lagged & scaled copy of head/body drivers
  - chest ParamBreast: synced to breath
  - micro arm/shoulder: slow 1-cycle-per-loop sines, phase-offset
All new curves are periodic monotone-Bezier (bell velocity, seamless wrap).
Existing driver curves (head/body/breath) are left untouched.
"""
import sys, os, json, argparse, math
sys.path.insert(0, '/home/redzeplin/work/motion_metrics')
import numpy as np
import motion3_parser as mp
import reauthor_smooth as R

FS = 240.0

def sample_periodic(series_arr, ts_grid, D, tq):
    """value of a periodic series at query times tq (wrapped into [0,D))."""
    tqw = np.mod(tq, D)
    return np.interp(tqw, ts_grid, series_arr, period=D)

def build_curve(cid, ts_key, vs_key, D):
    # close loop: last == first value
    ts = list(ts_key) + [D]
    vs = list(vs_key) + [vs_key[0]]
    anchors = list(zip(ts, vs))
    seg = R.build_segments(anchors, periodic=True)
    return {"Target": "Parameter", "Id": cid, "Segments": seg}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file', required=True)
    ap.add_argument('--src', default=None)
    ap.add_argument('--out', default=None)
    ap.add_argument('--nkeys', type=int, default=16)
    args = ap.parse_args()
    src = args.src or args.file
    out = args.out or args.file
    d = json.load(open(src))
    D = float(d['Meta']['Duration'])
    existing = {cv['Id'] for cv in d['Curves'] if cv.get('Target') == 'Parameter'}

    samp = mp.sample_motion(src, fs=FS)
    tg = samp['ts']
    def drv(cid):
        if cid in samp['series']:
            a = samp['series'][cid]
            return a - float(np.mean(a))
        return np.zeros_like(tg)
    drZ = drv('ParamAngleZ')      # head tilt (primary sway)
    drX = drv('ParamAngleX')      # head nod
    drBZ = drv('ParamBodyAngleZ') # body sway
    brth = drv('ParamBreath')

    N = args.nkeys
    tk = np.linspace(0, D, N, endpoint=False)

    # (param, driver, lag_seconds, scale)  -- hair & accessories follow drivers
    follow = [
        ('ParamHairSide',    drZ, 0.10, 0.38),
        ('ParamHairSide02',  drZ, 0.14, 0.32),
        ('ParamHairFront',   drZ, 0.10, 0.22),
        ('ParamHairFront03', drZ, 0.13, 0.20),
        ('ParamHairFront04', drZ, 0.13, 0.18),
        ('ParamHairBack',    drZ, 0.11, 0.34),
        ('ParamHairBack02',  drZ, 0.14, 0.30),
        ('ParamHairBack03',  drZ, 0.15, 0.26),
        ('ParamHairBack04',  drZ, 0.16, 0.24),
        ('ParamBxRibon01',     drZ, 0.13, 0.30),
        ('ParamBxRibon02',     drZ, 0.15, 0.28),
        ('ParamBxRibonhang02', drZ, 0.16, 0.26),
        ('ParamBxhairornament',drZ, 0.12, 0.28),
        ('ParamNeckribbon',    drBZ, 0.10, 0.30),
        ('ParamChestribbon',   drBZ, 0.12, 0.18),
        ('ParamStomachribbon', drBZ, 0.14, 0.16),
    ]
    byid = {cv['Id']: cv for cv in d['Curves'] if cv.get('Target')=='Parameter'}
    added = []
    def put(cid, vk):
        cur = build_curve(cid, tk, vk, D)
        if cid in byid:
            byid[cid]['Segments'] = cur['Segments']
        else:
            d['Curves'].append(cur); byid[cid] = cur
        added.append(cid)
    for cid, driver, lag, scale in follow:
        vk = scale * sample_periodic(driver, tg, D, tk - lag)
        put(cid, vk)

    # chest breast synced to breath (small)
    rng = float(np.ptp(brth)) or 1.0
    vk = (2.0/ max(rng,1e-6)) * sample_periodic(brth, tg, D, tk - 0.05)
    put('ParamBreast', vk)

    # micro arm/shoulder: slow 1-cycle-per-loop sines, phase-offset, low amp
    sines = [
        ('ParamShoulder',  1.6, 0.0),
        ('ParamShoulderL', 1.3, 0.6),
        ('ParamShoulderR', 1.3, -0.6),
        ('ParamArmL',      1.7, 1.1),
        ('ParamArmR',      1.7, 1.1 + math.pi),
    ]
    for cid, amp, ph in sines:
        vk = amp * np.sin(2*math.pi*tk/D + ph)
        put(cid, vk)

    # recount meta
    seg_total = pt_total = 0
    for cv in d['Curves']:
        s = cv['Segments']; i = 2; npt = 1
        while i < len(s):
            t = int(s[i]); seg_total += 1; npt += 1
            i += 7 if t == 1 else 3
        pt_total += npt
    M = d['Meta']
    M['CurveCount'] = len(d['Curves'])
    M['TotalSegmentCount'] = seg_total
    M['TotalPointCount'] = pt_total
    json.dump(d, open(out, 'w'), separators=(',', ':'))
    print(f"{os.path.basename(out)}: added {len(added)} sympathetic params -> total moving ~{6+len(added)}")

if __name__ == '__main__':
    main()
