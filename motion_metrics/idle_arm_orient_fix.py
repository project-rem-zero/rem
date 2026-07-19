#!/usr/bin/env python3
"""ROOT-CAUSE fix for arm ORIENTATION snap in idles.
ParamArmL/R (0,1,2) and ParamHandL/R are DISCRETE orientation/palm SELECTORS -
sweeping them teleports the arm orientation. So:
  * HOLD selectors CONSTANT at 0 (arms-down relaxed) in every idle -> one
    orientation, idle never changes it (and blends gestures back to it).
  * Build in-place sway ONLY from CONTINUOUS params (Shoulder/L/R, ForeArmL/R,
    UpperArmBL/BR) at small amplitude -> sway within the orientation.
All sway curves are periodic monotone-Bezier (smooth seamless loop).
"""
import sys, os, json, math, glob
sys.path.insert(0,'/home/redzeplin/work/motion_metrics')
import numpy as np, reauthor_smooth as R

MD="/home/redzeplin/ai-character/avatar/Open-LLM-VTuber/live2d-models/rem/motions"
HOLD0=["ParamArmL","ParamArmR","ParamHandL","ParamHandR","ParamUpperArmL","ParamUpperArmR"]  # selectors/unused -> constant 0
# continuous in-place sway (param, amp, phase) within the arms-down orientation
SWAY=[("ParamShoulder",3.0,0.0),("ParamShoulderL",2.6,0.5),("ParamShoulderR",2.6,0.5+math.pi),
      ("ParamForeArmL",5.0,0.9),("ParamForeArmR",5.0,0.9+math.pi),
      ("ParamUpperArmBL",3.0,1.4),("ParamUpperArmBR",3.0,1.4+math.pi)]

def hold_seg(D,val=0.0): return [0.0,val,0,round(D,6),val]   # linear flat hold
def periodic_curve(amp,ph,D,N=16):
    tk=np.linspace(0,D,N,endpoint=False); vk=amp*np.sin(2*math.pi*tk/D+ph)
    ts=list(tk)+[D]; vs=list(vk)+[vk[0]]
    return R.build_segments(list(zip(ts,vs)),periodic=True)

def main():
    for f in sorted(glob.glob(MD+"/rem_idle_*.motion3.json")):
        if ".bak." in f: continue
        d=json.load(open(f)); D=float(d['Meta']['Duration'])
        byid={c['Id']:c for c in d['Curves'] if c.get('Target')=='Parameter'}
        # 1) hold selectors constant 0
        for cid in HOLD0:
            seg=hold_seg(D,0.0)
            if cid in byid: byid[cid]['Segments']=seg
            else: d['Curves'].append({"Target":"Parameter","Id":cid,"Segments":seg}); byid[cid]={"Segments":seg}
        # 2) continuous in-place sway
        for cid,amp,ph in SWAY:
            seg=periodic_curve(amp,ph,D)
            if cid in byid: byid[cid]['Segments']=seg
            else: d['Curves'].append({"Target":"Parameter","Id":cid,"Segments":seg}); byid[cid]={"Segments":seg}
        # recount meta
        sg=pt=0
        for c in d['Curves']:
            s=c['Segments']; i=2; n=1
            while i<len(s):
                t=int(s[i]); sg+=1; n+=1; i+=7 if t==1 else 3
            pt+=n
        d['Meta']['CurveCount']=len(d['Curves']); d['Meta']['TotalSegmentCount']=sg; d['Meta']['TotalPointCount']=pt
        json.dump(d,open(f,'w'),separators=(',',':'))
        print(f"{os.path.basename(f)}: ArmL/R+HandL/R held=0, sway via {len(SWAY)} continuous params")

if __name__=='__main__': main()
