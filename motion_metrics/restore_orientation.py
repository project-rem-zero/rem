#!/usr/bin/env python3
"""Per-emotion orientation, single clean change (final spec).
Each gesture gets its ORIGINAL intended arm orientation (ParamArmL/R) + palm
(ParamHandL/R) as a SINGLE HELD constant value (the time-dominant value from the
original rig) -> exactly ONE change idle->gesture on enter, held (no mid-gesture
toggle = no boundary-cross snap), ONE change back on exit. Continuous params
(Shoulder/ForeArm/UpperArmB) keep their smoothed in-bounds motion to express the
emotion WITHIN that orientation.
"""
import sys, os, json, glob
sys.path.insert(0,'/home/redzeplin/work/motion_metrics')
import numpy as np, motion3_parser as mp
MD="/home/redzeplin/ai-character/avatar/Open-LLM-VTuber/live2d-models/rem/motions"
SEL=["ParamArmL","ParamArmR","ParamHandL","ParamHandR"]
def dominant_from_orig(name):
    baks=sorted(glob.glob(f"{MD}/{name}.motion3.json.bak.smooth-*"))
    if not baks: return None
    d=mp.sample_motion(baks[-1],fs=60.0); s=d['series']
    out={}
    for c in SEL:
        v=s.get(c)
        if v is None: out[c]=0.0; continue
        vals,counts=np.unique(np.round(v,0),return_counts=True)
        out[c]=float(vals[np.argmax(counts)])
    return out
def hold(D,val): return [0.0,val,0,round(D,6),val]
def main():
    rows=[]
    for f in sorted(glob.glob(MD+"/act_*.motion3.json")):
        if ".bak." in f: continue
        name=os.path.basename(f).split(".motion3")[0]
        dom=dominant_from_orig(name)
        if dom is None: rows.append((name,"no-orig",{})); continue
        d=json.load(open(f)); D=float(d['Meta']['Duration'])
        byid={c['Id']:c for c in d['Curves'] if c.get('Target')=='Parameter'}
        for cid in SEL:
            seg=hold(D,dom[cid])
            if cid in byid: byid[cid]['Segments']=seg
            else: d['Curves'].append({"Target":"Parameter","Id":cid,"Segments":seg})
        # single clean transition: quickish selector flip + smooth-ish continuous
        d['Meta']['FadeInTime']=0.25; d['Meta']['FadeOutTime']=0.45
        json.dump(d,open(f,'w'),separators=(',',':'))
        rows.append((name,"ok",dom))
    for n,st,dom in rows:
        if st=="ok":
            print(f"{n:18s} ArmL={dom['ParamArmL']:.0f} ArmR={dom['ParamArmR']:.0f} HandL={dom['ParamHandL']:.0f} HandR={dom['ParamHandR']:.0f}")
        else:
            print(f"{n:18s} {st}")
if __name__=='__main__': main()
