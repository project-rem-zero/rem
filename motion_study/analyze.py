import json, sys, math

def eval_curve(seg, t):
    # seg: flat list. [t0,v0, type, pts..., type, pts...]
    t0=seg[0]; v0=seg[1]; i=2
    pt=t0; pv=v0
    if t<=t0: return v0
    while i < len(seg):
        typ=int(seg[i]); i+=1
        if typ==0: # linear
            nt,nv=seg[i],seg[i+1]; i+=2
            if t<=nt:
                if nt==pt: return nv
                r=(t-pt)/(nt-pt); return pv+(nv-pv)*r
            pt,pv=nt,nv
        elif typ==1: # bezier
            t1,v1,t2,v2,t3,v3=seg[i:i+6]; i+=6
            if t<=t3:
                # solve bezier param by t (approx via subdivision on x)
                lo,hi=0.0,1.0
                for _ in range(20):
                    m=(lo+hi)/2
                    x=(1-m)**3*pt+3*(1-m)**2*m*t1+3*(1-m)*m*m*t2+m**3*t3
                    if x<t: lo=m
                    else: hi=m
                m=(lo+hi)/2
                return (1-m)**3*pv+3*(1-m)**2*m*v1+3*(1-m)*m*m*v2+m**3*v3
            pt,pv=t3,v3
        elif typ in (2,3): # stepped / inverse stepped
            nt,nv=seg[i],seg[i+1]; i+=2
            if t<=nt:
                return pv if typ==2 else nv
            pt,pv=nt,nv
        else:
            break
    return pv

def analyze(path, focus=None):
    d=json.load(open(path))
    dur=d["Meta"]["Duration"]; loop=d["Meta"].get("Loop",False)
    res={"_dur":round(dur,2),"_loop":loop,"_ncurves":len(d["Curves"])}
    N=max(60,int(dur*60))
    for c in d["Curves"]:
        if c["Target"]!="Parameter": continue
        pid=c["Id"]
        if focus and pid not in focus: continue
        vals=[eval_curve(c["Segments"], dur*k/N) for k in range(N+1)]
        rng=max(vals)-min(vals)
        if rng<0.001: continue
        # dominant freq via zero-crossings of (v-mean)
        mean=sum(vals)/len(vals)
        cz=0
        for k in range(1,len(vals)):
            if (vals[k-1]-mean)<=0<(vals[k]-mean) or (vals[k-1]-mean)>=0>(vals[k]-mean): cz+=1
        freq = (cz/2)/dur if dur>0 else 0
        res[pid]={"range":round(rng,3),"freq_hz":round(freq,3)}
    return res

if __name__=="__main__":
    focus=set(["ParamAngleX","ParamAngleY","ParamAngleZ","ParamBodyAngleX","ParamBodyAngleY","ParamBodyAngleZ","ParamBreath","ParamArmL","ParamArmR"])
    for p in sys.argv[1:]:
        try:
            r=analyze(p, focus)
            name=p.split("/")[-1]
            print(f"\n### {name}  dur={r['_dur']}s loop={r['_loop']} curves={r['_ncurves']}")
            for k,v in r.items():
                if k.startswith("_"): continue
                print(f"   {k:18s} range={v['range']:6.3f}  freq={v['freq_hz']:.3f}Hz")
        except Exception as e:
            print(p, "ERR", e)
