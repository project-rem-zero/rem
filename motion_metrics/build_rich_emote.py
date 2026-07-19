#!/usr/bin/env python3
"""Rich natural emote v3 (CALMER): tile artist gesture exact anchors (seamless via
detrend-close) for presence, but DIAL BACK in-emote movement ~25%: gesture
amplitude x GS about its mean, AMBIENT sway/breath roughly halved, slightly shorter
holds. Keeps lifecycle (idle->switch->emote->return), selector held, arm eased to
rest at bookends. Arm motion = artist keyframes (calmer), not procedural."""
import sys, os, json, math, re
sys.path.insert(0,'/home/redzeplin/work/motion_metrics')
import numpy as np, reauthor_smooth as R
MD="/home/redzeplin/ai-character/avatar/Open-LLM-VTuber/live2d-models/rem/motions"
SEL=["ParamArmL","ParamArmR","ParamHandL","ParamHandR"]
ARM=re.compile(r'(Arm|Shoulder|Hand|Elbow)'); HEAD=re.compile(r'ParamAngle[XYZ]$'); BODY=re.compile(r'ParamBodyAngle[XYZ]$')
GS=0.78            # gesture amplitude scale (about mean) -> ~22% calmer
HOLDS=0.88         # slightly shorter holds
# emotion -> (variant act_, hold_target_s)
EMO={'happy':('act_egao',4.2),'laugh':('act_egao02',4.0),'angry':('act_ikaru',3.8),
 'surprised':('act_bikkuri',3.6),'startled':('act_bikkuri',3.4),'pout':('act_punpun',4.2),
 'sad':('act_tameiki',4.6),'teary':('act_uru',4.2),'worried':('act_nayamu',3.8),
 'troubled':('act_kangaeru',3.8),'serious':('act_shinken',3.8),'smug':('act_egao',4.0),
 'shy':('act_hohoemu',4.2),'relaxed':('act_hohoemu',4.4),'pained':('act_kurushimu',3.8)}
# ambient (organic slow) roughly HALVED for calmer underlayer
AMB={'ParamAngleX':(0.17,1.5,0.0),'ParamAngleZ':(0.12,1.8,1.0),'ParamAngleY':(0.19,1.0,0.5),
 'ParamBodyAngleZ':(0.10,1.3,0.3),'ParamBodyAngleX':(0.13,1.0,1.7)}
def sstep(x): x=np.clip(x,0,1); return x*x*x*(x*(x*6-15)+10)
def envf(T,D,ei=0.4,eo=0.55):
    e=np.ones_like(T); m1=T<ei; e[m1]=sstep(T[m1]/ei); m2=T>(D-eo); e[m2]=sstep((D-T[m2])/eo); return e
def tiled(seg,dur,N,close=True):
    a=R.get_anchors(seg); ts=np.array([x[0] for x in a]); vs=np.array([x[1] for x in a],float)
    if close and len(vs)>1 and ts[-1]>ts[0]: vs=vs-(vs[-1]-vs[0])*(ts-ts[0])/(ts[-1]-ts[0])
    T=[];V=[]
    for k in range(N):
        for i in range(len(ts)):
            if k>0 and i==0: continue
            T.append(k*dur+ts[i]); V.append(vs[i])
    return np.array(T),np.array(V)
def build(emotion,varname,hold):
    f=f"{MD}/{varname}.motion3.json"; d=json.load(open(f)); dur=float(d['Meta']['Duration'])
    N=max(2,int(math.ceil((hold*HOLDS)/dur))); D=N*dur
    cg=np.arange(0,D,0.2); curves=[]
    for c in d['Curves']:
        if c.get('Target')!='Parameter': continue
        cid=c['Id']
        if cid in SEL:
            a=R.get_anchors(c['Segments']); cv=float(np.mean([x[1] for x in a]))
            curves.append({"Target":"Parameter","Id":cid,"Segments":[0.0,round(cv,4),0,round(D,4),round(cv,4)]}); continue
        T,V=tiled(c['Segments'],dur,N)
        if HEAD.search(cid) or BODY.search(cid):
            gt=np.unique(np.concatenate([T,np.arange(0,D,0.28)])); g0=np.interp(gt,T,V)
            m=float(np.mean(g0)); g0=m+(g0-m)*GS; gv=g0*envf(gt,D)
            if cid in AMB: gv=gv+AMB[cid][1]*np.sin(2*math.pi*AMB[cid][0]*gt+AMB[cid][2])
            anc=list(zip([round(x,5) for x in gt],[round(float(x),4) for x in gv]))
        elif ARM.search(cid):
            m=float(np.mean(V)); V=(m+(V-m)*GS)*envf(T,D)
            anc=list(zip([round(x,5) for x in T],[round(float(x),4) for x in V]))
        else:
            anc=list(zip([round(x,5) for x in T],[round(float(x),4) for x in V]))
        curves.append({"Target":"Parameter","Id":cid,"Segments":R.build_segments(anc,periodic=False)})
    have={c['Id'] for c in curves}
    def addc(cid,arr): curves.append({"Target":"Parameter","Id":cid,"Segments":R.build_segments(list(zip([round(x,5) for x in cg],[round(float(v),4) for v in arr])),periodic=False)})
    if 'ParamBreath' not in have: addc('ParamBreath',0.5+0.4*np.sin(2*math.pi*0.24*cg))
    for cid,(fr,am,ph) in AMB.items():
        if cid not in have: addc(cid, am*np.sin(2*math.pi*fr*cg+ph))
    sg=pt=0
    for c in curves:
        seg=c['Segments']; i=2; k=1
        while i<len(seg):
            tt=int(seg[i]); sg+=1; k+=1; i+=7 if tt==1 else 3
        pt+=k
    meta={"Duration":round(D,4),"Fps":30.0,"Loop":False,"FadeInTime":0.4,"FadeOutTime":0.6,
          "CurveCount":len(curves),"TotalSegmentCount":sg,"TotalPointCount":pt}
    json.dump({"Version":3,"Meta":meta,"Curves":curves},open(f"{MD}/rem_emote_{emotion}.motion3.json",'w'),separators=(',',':'))
    return D,N
for emo,(var,hold) in EMO.items():
    D,N=build(emo,var,hold); print(f"{emo:10s} {var} x{N} dur={D:.1f}s")
