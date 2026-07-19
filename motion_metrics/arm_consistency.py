#!/usr/bin/env python3
"""Fix pose-to-pose ARM SNAP between motions:
 1) Make every idle OWN the full arm rest-pose: add ForeArm/UpperArm/Hand curves
    at mean 0 (drawn rest = arms down) with small in-place sway. Now any
    gesture->idle return BLENDS all arm params back to one consistent swaying
    rest pose (over the idle FadeInTime) instead of snapping to model default.
 2) Set generous fade times so arm pose changes cross-fade, never snap.
All added curves are periodic monotone-Bezier (smooth, seamless loop).
"""
import sys, os, json, math, glob
sys.path.insert(0,'/home/redzeplin/work/motion_metrics')
import numpy as np, reauthor_smooth as R

MD="/home/redzeplin/ai-character/avatar/Open-LLM-VTuber/live2d-models/rem/motions"
# extra arm-pose params the idle should hold+sway (mean 0 = drawn rest, arms down)
# (param, amplitude, phase)  -- small = in-place sway, not a new pose
EXTRA=[
  ("ParamForeArmL", 2.4, 0.4),("ParamForeArmR", 2.4, 0.4+math.pi),
  ("ParamUpperArmL",2.0, 0.9),("ParamUpperArmR",2.0, 0.9+math.pi),
  ("ParamHandL",    1.8, 1.5),("ParamHandR",    1.8, 1.5+math.pi),
]
IDLE_FADE_IN=1.0; IDLE_FADE_OUT=0.7

def periodic_curve(cid, amp, ph, D, N=16):
    tk=np.linspace(0,D,N,endpoint=False)
    vk=amp*np.sin(2*math.pi*tk/D+ph)
    ts=list(tk)+[D]; vs=list(vk)+[vk[0]]      # close loop
    seg=R.build_segments(list(zip(ts,vs)), periodic=True)
    return {"Target":"Parameter","Id":cid,"Segments":seg}

def main():
    for f in sorted(glob.glob(MD+"/rem_idle_*.motion3.json")):
        if ".bak." in f: continue
        d=json.load(open(f)); D=float(d['Meta']['Duration'])
        byid={c['Id']:c for c in d['Curves'] if c.get('Target')=='Parameter'}
        nadd=0
        for cid,amp,ph in EXTRA:
            cur=periodic_curve(cid,amp,ph,D)
            if cid in byid: byid[cid]['Segments']=cur['Segments']
            else: d['Curves'].append(cur); byid[cid]=cur
            nadd+=1
        # generous fades for smooth idle entry/blend
        d['Meta']['FadeInTime']=IDLE_FADE_IN
        d['Meta']['FadeOutTime']=IDLE_FADE_OUT
        # recount meta
        seg=pt=0
        for c in d['Curves']:
            s=c['Segments']; i=2; n=1
            while i<len(s):
                t=int(s[i]); seg+=1; n+=1; i+=7 if t==1 else 3
            pt+=n
        d['Meta']['CurveCount']=len(d['Curves']); d['Meta']['TotalSegmentCount']=seg; d['Meta']['TotalPointCount']=pt
        json.dump(d,open(f,'w'),separators=(',',':'))
        print(f"{os.path.basename(f)}: +{nadd} arm-pose params, FadeIn={IDLE_FADE_IN} FadeOut={IDLE_FADE_OUT}")

if __name__=='__main__': main()
