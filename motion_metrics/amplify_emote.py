#!/usr/bin/env python3
"""Polish: AMPLIFY each emotion gesture's in-orientation continuous expression so
it READS clearly, using the full in-bounds range. Scales amplitude about each
curve's mean (affine -> preserves monotone-Bezier smoothness + loop), per-param
capped so the peak reaches (not exceeds) the param's rig bound -> max in-bounds
expression without tripping into another orientation. Selectors stay single-held.
"""
import sys, os, json, glob, re
sys.path.insert(0,'/home/redzeplin/work/motion_metrics')
import numpy as np, motion3_parser as mp
MD="/home/redzeplin/ai-character/avatar/Open-LLM-VTuber/live2d-models/rem/motions"
# continuous deformers to amplify (exclude held selectors + sprite/discrete)
EXCLUDE=re.compile(r'(ParamArmL$|ParamArmR$|ParamHandL$|ParamHandR$|LL345|RR345|Change|_EX)')
ARM=re.compile(r'(Arm|Shoulder|Hand|Elbow)')
BOUND={"ParamForeArmL":30,"ParamForeArmR":30,"ParamForeArmL2":60,"ParamForeArmR2":60,
 "ParamForeArmL3":60,"ParamForeArmR3":60,"ParamShoulder":10,"ParamShoulderL":10,"ParamShoulderR":10,
 "ParamUpperArmBL":11,"ParamUpperArmBR":13,"ParamUpperArmLLong":8,"ParamUpperArmRLong":8,
 "ParamHandL2":14,"ParamHandR2":18,
 "ParamAngleX":30,"ParamAngleY":30,"ParamAngleZ":30,
 "ParamBodyAngleX":10,"ParamBodyAngleY":10,"ParamBodyAngleZ":10}
HEAD=re.compile(r'ParamAngle[XYZ]$'); BODY=re.compile(r'ParamBodyAngle[XYZ]$')
# per-emotion desired amplification (arm, head, body)
FACTOR={"act_egao":2.2,"act_egao02":2.0,"act_hohoemu":1.8,"act_bikkuri":1.3,
 "act_ikaru":1.3,"act_punpun":1.7,"act_uru":1.8,"act_tameiki":1.5,"act_tameiki02":1.5,
 "act_nayamu":1.6,"act_kurushimu":1.3,"act_suneru":1.6,"act_odoroku":1.4,"act_unazuku":1.4,
 "act_unazuku02":1.4,"act_kangaeru":1.4,"act_shinken":1.4,"act_shinken02":1.4,"act_zerokara":1.4}
def scale_vals(seg,mean,k):
    out=[seg[0],round(mean+k*(seg[1]-mean),4)];i=2
    while i<len(seg):
        t=int(seg[i])
        if t==1: out+=[1,seg[i+1],round(mean+k*(seg[i+2]-mean),4),seg[i+3],round(mean+k*(seg[i+4]-mean),4),seg[i+5],round(mean+k*(seg[i+6]-mean),4)];i+=7
        else: out+=[t,seg[i+1],round(mean+k*(seg[i+2]-mean),4)];i+=3
    return out
def main():
    for f in sorted(glob.glob(MD+"/act_*.motion3.json")):
        if ".bak." in f: continue
        name=os.path.basename(f).split(".motion3")[0]
        des=FACTOR.get(name, FACTOR.get(name.replace("_w",""),1.4))
        samp=mp.sample_motion(f,fs=120.0); s=samp['series']
        d=json.load(open(f)); n=0
        for c in d['Curves']:
            if c.get('Target')!='Parameter': continue
            cid=c['Id']
            if EXCLUDE.search(cid): continue
            is_arm=ARM.search(cid); is_head=HEAD.search(cid); is_body=BODY.search(cid)
            if not(is_arm or is_head or is_body): continue
            v=s.get(cid)
            if v is None: continue
            mean=float(np.mean(v)); peak=float(np.max(np.abs(v-mean)))
            if peak<0.5: continue
            bnd=BOUND.get(cid, peak*des)  # unknown param: just use desired
            k=min(des, bnd/peak) if peak>0 else 1.0
            if k<=1.001: continue
            c['Segments']=scale_vals(c['Segments'],mean,k); n+=1
        json.dump(d,open(f,'w'),separators=(',',':'))
    print("amplified emotion gestures")
if __name__=='__main__': main()
