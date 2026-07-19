#!/usr/bin/env python3
"""Eliminate ORIENTATION-CHANGE snap: discrete selectors (ParamArmL/R) and the
palm orientation (ParamHandL/R) CANNOT be faded smoothly. So HOLD them constant
at the idle orientation (0) in EVERY body gesture. Emotion/expressiveness then
comes from face expressions + CONTINUOUS arm params (Shoulder/ForeArm/UpperArmB,
already animated in the gestures) + head/body/hair + bouncy physics.
Result: zero orientation switches across idle<->gesture = zero snap.
"""
import sys, os, json, glob
MD="/home/redzeplin/ai-character/avatar/Open-LLM-VTuber/live2d-models/rem/motions"
SELECTORS=["ParamArmL","ParamArmR","ParamHandL","ParamHandR"]
def hold_seg(D,val=0.0): return [0.0,val,0,round(D,6),val]
def main():
    files=[f for f in glob.glob(MD+"/act_*.motion3.json") if ".bak." not in f]
    for f in files:
        d=json.load(open(f)); D=float(d['Meta']['Duration'])
        byid={c['Id']:c for c in d['Curves'] if c.get('Target')=='Parameter'}
        n=0
        for cid in SELECTORS:
            if cid in byid:
                byid[cid]['Segments']=hold_seg(D,0.0); n+=1
            else:
                d['Curves'].append({"Target":"Parameter","Id":cid,"Segments":hold_seg(D,0.0)}); n+=1
        # recount meta
        sg=pt=0
        for c in d['Curves']:
            s=c['Segments']; i=2; k=1
            while i<len(s):
                t=int(s[i]); sg+=1; k+=1; i+=7 if t==1 else 3
            pt+=k
        d['Meta']['CurveCount']=len(d['Curves']); d['Meta']['TotalSegmentCount']=sg; d['Meta']['TotalPointCount']=pt
        json.dump(d,open(f,'w'),separators=(',',':'))
    print(f"clamped selectors->0 in {len(files)} act_ gestures")
if __name__=='__main__': main()
