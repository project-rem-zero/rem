#!/usr/bin/env python3
"""Phase-1 snap-kill for gestures (already oneshot):
 (a) restore clear DISCRETE sprite-swap params to their ORIGINAL stepped segments
     (intended instant swap, not perceptual motion-snap; stops weird morph ramps)
 (b) time-stretch each gesture so continuous-geometry jerk drops to a smooth target
     -- amplitude PRESERVED (jerk ~ 1/T^3; per min-jerk theory amplitude is just a
     linear scale on a fixed velocity shape, so stretching time = smoother, same size)
"""
import sys, os, json, glob, re, math
sys.path.insert(0,'/home/redzeplin/work/motion_metrics')
import numpy as np, motion3_parser as mp, smoothness as sm

MD="/home/redzeplin/ai-character/avatar/Open-LLM-VTuber/live2d-models/rem/motions"
# clear discrete sprite/pose SELECTOR params -> keep stepped (instant swap)
DISCRETE_RE = re.compile(r'(change|HandLL\d|HandRR\d|LL345|RR345)', re.I)
# params we DON'T count as perceptual continuous-motion snap
def is_discrete(cid): return bool(DISCRETE_RE.search(cid))

TARGET_JERK = 6000.0   # continuous-geometry jerk target
MAXSTRETCH  = 2.0
MINDUR      = 1.4

def find_backup(f):
    # newest .bak.smooth-* (original pre-smoothing rig) for this gesture
    base=f[:-len('.motion3.json')]
    cands=sorted(glob.glob(base+'.motion3.json.bak.smooth-*'))
    return cands[-1] if cands else None

def stretch_time(seg, k):
    """multiply every TIME coord in a Segments list by k (values untouched)."""
    out=[round(seg[0]*k,6), seg[1]]
    i=2
    while i<len(seg):
        t=int(seg[i])
        if t==1:  # bezier: t,1,c1t,c1v,c2t,c2v,et,ev
            out+= [1, round(seg[i+1]*k,6), seg[i+2], round(seg[i+3]*k,6), seg[i+4],
                   round(seg[i+5]*k,6), seg[i+6]]; i+=7
        else:     # linear/stepped/invstep: type, et, ev
            out+= [t, round(seg[i+1]*k,6), seg[i+2]]; i+=3
    return out

def cont_jerk(path):
    d=mp.sample_motion(path,fs=60.0); s=d['series']; wj=0
    for k,v in s.items():
        if is_discrete(k) or np.ptp(v)<1e-6: continue
        m=sm.position_metrics(v,60.0)
        if not np.isnan(m['jerk_rms']): wj=max(wj,m['jerk_rms'])
    return wj, d['dur']

def main():
    files=sorted(glob.glob(MD+"/act_*.motion3.json"))
    files=[f for f in files if ".bak." not in f]
    print(f"{'gesture':22s} {'restored':>8s} {'k':>5s} {'durO':>5s} {'durN':>5s} {'jerkO':>8s} {'jerkN':>8s}")
    for f in files:
        d=json.load(open(f))
        # (a) restore discrete sprite params from original backup
        bk=find_backup(f); nrest=0
        if bk:
            orig=json.load(open(bk))
            obyid={c['Id']:c for c in orig['Curves'] if c.get('Target')=='Parameter'}
            for c in d['Curves']:
                if c.get('Target')=='Parameter' and is_discrete(c['Id']) and c['Id'] in obyid:
                    c['Segments']=obyid[c['Id']]['Segments']; nrest+=1
        json.dump(d,open(f,'w'),separators=(',',':'))
        # (b) decide stretch factor from continuous jerk
        jerkO,durO=cont_jerk(f)
        k=1.0
        if jerkO>TARGET_JERK:
            k=(jerkO/TARGET_JERK)**(1.0/3.0)
        if durO*k < MINDUR:
            k=max(k, MINDUR/durO)
        k=min(k, MAXSTRETCH)
        if k>1.001:
            for c in d['Curves']:
                c['Segments']=stretch_time(c['Segments'], k)
            d['Meta']['Duration']=round(durO*k,6)
            json.dump(d,open(f,'w'),separators=(',',':'))
        jerkN,durN=cont_jerk(f)
        print(f"{os.path.basename(f)[:22]:22s} {nrest:8d} {k:5.2f} {durO:5.2f} {durN:5.2f} {jerkO:8.0f} {jerkN:8.0f}")

if __name__=='__main__': main()
