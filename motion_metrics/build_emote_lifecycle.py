#!/usr/bin/env python3
"""Per-emotion LIFECYCLE (v2, in-band): sweep in -> LONGER active hold -> revert.
Reads a STABLE seed (newest .bak.life-* = amplified pre-lifecycle gesture) so it's
idempotent/re-tunable. Selectors held; expressive arm+head+body do a sustained
in-bounds oscillation enveloped 0->1->0. LOW freqs + dense sampling + conservative
jerk/framedelta caps keep it in the gold band. Head oscillates slower than arms.
"""
import sys, os, json, glob, re, math
sys.path.insert(0,'/home/redzeplin/work/motion_metrics')
import numpy as np, motion3_parser as mp, reauthor_smooth as R
MD="/home/redzeplin/ai-character/avatar/Open-LLM-VTuber/live2d-models/rem/motions"
SELQ=["ParamArmL","ParamArmR","ParamHandL","ParamHandR"]
EXCL=re.compile(r'(LL345|RR345|Change|_EX)')
ARM=re.compile(r'(Arm|Shoulder|Hand|Elbow)'); HEAD=re.compile(r'ParamAngle[XYZ]$'); BODY=re.compile(r'ParamBodyAngle[XYZ]$')
RIGB={"ParamForeArmL":30,"ParamForeArmR":30,"ParamForeArmL2":60,"ParamForeArmR2":60,"ParamForeArmL3":60,"ParamForeArmR3":60,
 "ParamShoulder":10,"ParamShoulderL":10,"ParamShoulderR":10,"ParamUpperArmBL":11,"ParamUpperArmBR":13,
 "ParamUpperArmLLong":8,"ParamUpperArmRLong":8,"ParamHandL2":14,"ParamHandR2":18,
 "ParamAngleX":30,"ParamAngleY":30,"ParamAngleZ":30,"ParamBodyAngleX":10,"ParamBodyAngleY":10,"ParamBodyAngleZ":10}
# emotion -> (hold_s, arm_freq_hz)   head freq = arm*0.6
EMO={"act_egao":(3.6,0.55),"act_egao02":(3.6,0.55),"act_hohoemu":(3.6,0.45),
 "act_bikkuri":(2.8,0.6),"act_odoroku":(2.8,0.6),"act_ikaru":(3.4,0.8),"act_punpun":(3.8,0.42),
 "act_uru":(3.8,1.3),"act_tameiki":(4.4,0.28),"act_tameiki02":(4.4,0.28),"act_nayamu":(3.4,0.5),
 "act_kurushimu":(3.2,0.62),"act_suneru":(3.8,0.42),"act_unazuku":(2.8,0.6),"act_unazuku02":(2.8,0.6),
 "act_kangaeru":(3.4,0.35),"act_shinken":(3.4,0.35),"act_shinken02":(3.4,0.35),"act_zerokara":(3.2,0.55)}
EASE_IN=0.6; EASE_OUT=0.8
# conservative analytic caps (measured ~1.8x analytic via bezier; bounds ARM9000/HEAD15000)
JERK_ARM=4800.0; JERK_HEAD=7500.0; FD_ARM=2.3; FD_HEAD=3.0
def env(t,D):
    def ss(x):
        x=min(1,max(0,x)); return x*x*x*(x*(x*6-15)+10)
    return min(ss(t/EASE_IN), ss((D-t)/EASE_OUT))
def hold_seg(D,v): return [0.0,v,0,round(D,6),v]
def seed_path(f):
    b=sorted(glob.glob(f+".bak.life-*"))
    return b[-1] if b else f
def main():
    for f in sorted(glob.glob(MD+"/act_*.motion3.json")):
        if ".bak." in f: continue
        name=os.path.basename(f).split(".motion3")[0]
        key=name if name in EMO else name.replace("_w","")
        if key not in EMO: continue
        hold,afreq=EMO[key]; hfreq=afreq*0.6; D=EASE_IN+hold+EASE_OUT
        seed=seed_path(f); samp=mp.sample_motion(seed,fs=120.0); s=samp['series']
        d=json.load(open(seed)); byid={c['Id']:c for c in d['Curves'] if c.get('Target')=='Parameter'}
        NA=max(60,int(D*afreq*22)); tk=np.linspace(0,D,NA); envk=np.array([env(t,D) for t in tk])
        pi=0
        for cid,c in byid.items():
            if cid in SELQ:
                c['Segments']=hold_seg(D, float(np.mean(s.get(cid,[0])))); continue
            if EXCL.search(cid): continue
            is_arm=ARM.search(cid) and cid not in SELQ; is_head=HEAD.search(cid); is_body=BODY.search(cid)
            if not(is_arm or is_head or is_body): continue
            v=s.get(cid)
            if v is None: continue
            center=float(np.mean(v)); amp=float(np.max(np.abs(v-center)))
            if amp<1.0 and not is_head: continue
            freq=hfreq if (is_head or is_body) else afreq; w=2*math.pi*freq
            jb=JERK_HEAD if (is_head or is_body) else JERK_ARM; fb=FD_HEAD if (is_head or is_body) else FD_ARM
            bnd=RIGB.get(cid, amp)
            a_fd=fb*60.0/w; a_jk=jb*math.sqrt(2)/(w**3); a_bnd=max(0.0,bnd-abs(center))
            A=min(amp,a_fd,a_jk,a_bnd)
            if A<0.3 and not is_head: A=0.0
            ph=pi*0.7; pi+=1
            if is_arm and cid.endswith('R'): ph+=math.pi
            vals=envk*(center + A*np.sin(w*tk+ph))
            anchors=list(zip([round(x,5) for x in tk],[round(x,4) for x in vals]))
            c['Segments']=R.build_segments(anchors, periodic=False)
        sg=pt=0
        for c in d['Curves']:
            seg=c['Segments']; i=2; k=1
            while i<len(seg):
                t=int(seg[i]); sg+=1; k+=1; i+=7 if t==1 else 3
            pt+=k
        M=d['Meta']; M['Duration']=round(D,4); M['Loop']=False; M['FadeInTime']=0.35; M['FadeOutTime']=0.6
        M['CurveCount']=len(d['Curves']); M['TotalSegmentCount']=sg; M['TotalPointCount']=pt
        json.dump(d,open(f,'w'),separators=(',',':'))
    print("rebuilt emote lifecycles (v2, in-band)")
if __name__=='__main__': main()
