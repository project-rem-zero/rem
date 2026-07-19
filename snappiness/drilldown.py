#!/usr/bin/env python3
import csv, json, os, numpy as np, collections
DATA="/home/redzeplin/work/snappiness/data"
rows=list(csv.DictReader(open(os.path.join(DATA,"corpus.csv"))))
def f(r,k):
    try:
        x=float(r[k]); return x if not np.isnan(x) else None
    except: return None
# pro arm per-motion-worst percentiles incl p75
pro_arm=[r for r in rows if r["kind"]=="pro" and r["group"]=="ARM"]
by=collections.defaultdict(list)
for r in pro_arm: by[(r["model"],r["motion"])].append(r)
worst_j=[max(f(r,"jerk_rms") for r in rs if f(r,"jerk_rms") is not None) for rs in by.values()]
worst_fd=[max(f(r,"max_framedelta") for r in rs if f(r,"max_framedelta") is not None) for rs in by.values()]
print("PRO ARM per-motion-worst jerk_rms: p50=%.0f p75=%.0f p90=%.0f p95=%.0f"%(
    np.percentile(worst_j,50),np.percentile(worst_j,75),np.percentile(worst_j,90),np.percentile(worst_j,95)))
print("PRO ARM per-motion-worst framedelta: p50=%.2f p75=%.2f p90=%.2f p95=%.2f"%(
    np.percentile(worst_fd,50),np.percentile(worst_fd,75),np.percentile(worst_fd,90),np.percentile(worst_fd,95)))
# per failing Rem gesture: top arm params by jerk_rms
fails=["act_bikkuri","act_kurushimu","act_ikaru","act_tameiki02","act_unazuku02"]
print("\n=== PER-PARAM DRILLDOWN (failing Rem gestures, top arm params by jerk_rms) ===")
drill={}
for mo in fails:
    rs=[r for r in rows if r["kind"]=="rem" and r["group"]=="ARM" and r["motion"].startswith(mo)]
    rs=[r for r in rs if f(r,"jerk_rms") is not None]
    rs.sort(key=lambda r:-f(r,"jerk_rms"))
    drill[mo]=[]
    print(f"\n{mo}:")
    for r in rs[:4]:
        print("  %-20s jerk_rms=%8.0f framedelta=%5.2f vel_peak=%6.1f range=%5.1f dur=%s"%(
            r["param"],f(r,"jerk_rms"),f(r,"max_framedelta"),f(r,"vel_peak"),f(r,"range"),r["dur_s"]))
        drill[mo].append({"param":r["param"],"jerk_rms":f(r,"jerk_rms"),"framedelta":f(r,"max_framedelta"),
                          "vel_peak":f(r,"vel_peak"),"range":f(r,"range"),"dur":float(r["dur_s"])})
json.dump({"pro_arm_pct":{"jerk":{p:float(np.percentile(worst_j,p)) for p in (50,75,90,95)},
                          "framedelta":{p:float(np.percentile(worst_fd,p)) for p in (50,75,90,95)}},
           "drilldown":drill}, open(os.path.join(DATA,"drilldown.json"),"w"),indent=1)
