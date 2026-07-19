#!/usr/bin/env python3
import csv, os, json, numpy as np, collections
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
DATA="/home/redzeplin/work/snappiness/data"; PLT="/home/redzeplin/work/snappiness/plots"
os.makedirs(PLT,exist_ok=True)
rows=list(csv.DictReader(open(os.path.join(DATA,"corpus.csv"))))
def f(r,k):
    try:
        x=float(r[k]); return x if not np.isnan(x) else None
    except: return None
def worst_by_motion(kind,group,metric):
    sub=[r for r in rows if r["kind"]==kind and r["group"]==group]
    by=collections.defaultdict(list)
    for r in sub: by[(r["model"],r["motion"])].append(r)
    out={}
    for key,rs in by.items():
        vals=[f(r,metric) for r in rs]; vals=[v for v in vals if v is not None]
        if vals: out[key[1]]=max(vals)
    return out

gold=json.load(open(os.path.join(DATA,"gold_standard.json")))
p90=gold["groups"]["ARM"]["metrics"]["jerk_rms"]["snap_threshold"]
proj=list(worst_by_motion("pro","ARM","jerk_rms").values())
p50=np.percentile(proj,50); p75=np.percentile(proj,75)

# Plot 1: pro distribution + Rem overlay
remj=worst_by_motion("rem","ARM","jerk_rms")
remj={k:v for k,v in remj.items() if not k.endswith("_w.motion3.json")}
fig,ax=plt.subplots(figsize=(9,5))
ax.hist(np.clip(proj,0,40000),bins=30,color="#5b9bd5",alpha=0.8,label=f"Pro gestures (n={len(proj)}, per-motion worst arm)")
for x,c,l in [(p50,"#2e7d32","pro p50 (smooth) %.0f"%p50),(p75,"#f9a825","pro p75 %.0f"%p75),(p90,"#c62828","SNAP THRESHOLD p90 %.0f"%p90)]:
    ax.axvline(x,color=c,ls="--",lw=2,label=l)
fails={"act_bikkuri":65661,"act_kurushimu":31696,"act_ikaru":31111,"act_tameiki02":16882,"act_unazuku02":14651}
for i,(m,v) in enumerate(fails.items()):
    ax.scatter(min(v,39000),2+i*1.2,color="red",zorder=5,s=60)
    ax.annotate(m.replace("act_","")+(" %.0f"%v),(min(v,39000),2+i*1.2),fontsize=8,color="red",xytext=(5,0),textcoords="offset points")
ax.set_xlabel("arm jerk_rms (param-units/s^3, worst arm param per motion)"); ax.set_ylabel("# pro gestures")
ax.set_title("Snappiness gold standard: pro arm jerk_rms distribution vs Rem failing gestures")
ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(PLT+"/1_gold_distribution.png",dpi=110); plt.close(fig)

# Plot 2: Rem gestures jerk_rms bar vs thresholds
items=sorted(remj.items(),key=lambda x:-x[1])
names=[k.replace(".motion3.json","").replace("act_","") for k,_ in items]; vals=[v for _,v in items]
fig,ax=plt.subplots(figsize=(11,5))
cols=["#c62828" if v>p90 else "#2e7d32" for v in vals]
ax.bar(range(len(vals)),vals,color=cols)
ax.axhline(p90,color="#c62828",ls="--",label="SNAP fail line p90=%.0f"%p90)
ax.axhline(p75,color="#f9a825",ls="--",label="pro p75=%.0f"%p75)
ax.axhline(p50,color="#2e7d32",ls="--",label="pro p50=%.0f"%p50)
ax.set_xticks(range(len(names))); ax.set_xticklabels(names,rotation=70,ha="right",fontsize=7)
ax.set_ylabel("arm jerk_rms (worst param)"); ax.set_title("Rem gesture arm snappiness vs gold standard (red=FAIL)")
ax.legend(); fig.tight_layout(); fig.savefig(PLT+"/2_rem_jerk_scorecard.png",dpi=110); plt.close(fig)

# Plot 3: Rem max_framedelta
remfd=worst_by_motion("rem","ARM","max_framedelta"); remfd={k:v for k,v in remfd.items() if not k.endswith("_w.motion3.json")}
fdth=gold["groups"]["ARM"]["metrics"]["max_framedelta"]["snap_threshold"]
items=sorted(remfd.items(),key=lambda x:-x[1]); names=[k.replace(".motion3.json","").replace("act_","") for k,_ in items]; vals=[v for _,v in items]
fig,ax=plt.subplots(figsize=(11,5))
ax.bar(range(len(vals)),vals,color=["#c62828" if v>fdth else "#2e7d32" for v in vals])
ax.axhline(fdth,color="#c62828",ls="--",label="SNAP fail line p90=%.2f"%fdth)
ax.set_xticks(range(len(names))); ax.set_xticklabels(names,rotation=70,ha="right",fontsize=7)
ax.set_ylabel("max_framedelta (worst arm param)"); ax.set_title("Rem gesture max single-frame arm jump vs gold standard (red=FAIL)")
ax.legend(); fig.tight_layout(); fig.savefig(PLT+"/3_rem_framedelta_scorecard.png",dpi=110); plt.close(fig)
print("plots written to",PLT); print(os.listdir(PLT))
