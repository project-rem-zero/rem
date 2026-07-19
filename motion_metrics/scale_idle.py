#!/usr/bin/env python3
"""Scale idle motion AMPLITUDE up about each curve's mean (affine on value axis).
Affine value scaling preserves: monotone-Bezier shape (no overshoot reintroduced),
loop closure (endpoints scale equally so seam stays matched), and frequency (time
untouched). Per-category factors. Discrete/face toggles untouched.
"""
import sys, os, json, argparse, re
sys.path.insert(0,'/home/redzeplin/work/motion_metrics')
import numpy as np, motion3_parser as mp

DENY=re.compile(r'(eye|brow|mouth|teeth|kaokage|ase|cheek|tere|_ex|_onoff|option|select|talk|zaiaku|form|blink|Breath|change)',re.I)
def category(cid):
    if DENY.search(cid): return None
    if re.match(r'ParamAngle[XYZ]$',cid): return 'head'
    if re.match(r'ParamBodyAngle[XYZ]$',cid): return 'body'
    if re.search(r'(Arm|Shoulder|Hand)',cid): return 'arm'
    if cid=='ParamBreast': return 'breast'
    if re.search(r'(Hair|Bx|Ribon|Ribbon|Skirt|Neck|Chest|Stomach|Outerwear|Frill|Sode|Sleeve)',cid): return 'sec'
    return None

def scale_seg_values(seg, mean, k):
    out=[seg[0], round(mean+k*(seg[1]-mean),6)]; i=2
    while i<len(seg):
        t=int(seg[i])
        if t==1:
            out+=[1, seg[i+1], round(mean+k*(seg[i+2]-mean),6),
                     seg[i+3], round(mean+k*(seg[i+4]-mean),6),
                     seg[i+5], round(mean+k*(seg[i+6]-mean),6)]; i+=7
        else:
            out+=[t, seg[i+1], round(mean+k*(seg[i+2]-mean),6)]; i+=3
    return out

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--file',required=True)
    ap.add_argument('--head',type=float,default=2.3)
    ap.add_argument('--body',type=float,default=2.2)
    ap.add_argument('--arm',type=float,default=2.6)
    ap.add_argument('--sec',type=float,default=2.4)
    ap.add_argument('--breast',type=float,default=1.9)
    args=ap.parse_args()
    K={'head':args.head,'body':args.body,'arm':args.arm,'sec':args.sec,'breast':args.breast}
    f=args.file
    samp=mp.sample_motion(f,fs=120.0)
    means={cid:float(np.mean(v)) for cid,v in samp['series'].items()}
    d=json.load(open(f)); nsc={}
    for c in d['Curves']:
        if c.get('Target')!='Parameter': continue
        cid=c['Id']; cat=category(cid)
        if cat is None: continue
        k=K[cat]; mean=means.get(cid,0.0)
        c['Segments']=scale_seg_values(c['Segments'],mean,k)
        nsc[cat]=nsc.get(cat,0)+1
    json.dump(d,open(f,'w'),separators=(',',':'))
    print(f"{os.path.basename(f)}: scaled {nsc}")

if __name__=='__main__': main()
