#!/usr/bin/env python3
"""Build the GOLD-STANDARD snappiness band from pro models and VALIDATE Rem.
Reuses corpus.csv (per-(model,motion,param) metrics, same analytic method as
~/work/motion_metrics). Outputs gold_standard.csv/json, rem_validation.csv, and
ranked apply-targets. Re-runnable."""
import csv, json, os, numpy as np, collections, datetime

DATA="/home/redzeplin/work/snappiness/data"
CSV=os.path.join(DATA,"corpus.csv")
def f(r,k):
    try:
        x=float(r[k]); return x if not np.isnan(x) else None
    except: return None

rows=list(csv.DictReader(open(CSV)))
GROUPS=["ARM","BODY","HEAD"]  # gesture-relevant motion groups
METRICS=["jerk_rms","max_framedelta","sparc","ldlj_v"]
# direction: True = higher is SNAPPIER/worse (jerk,framedelta); False = lower(more neg) is worse (sparc,ldlj_v)
SNAP_HIGH={"jerk_rms":True,"max_framedelta":True,"sparc":False,"ldlj_v":False}

def pct(a,p): return float(np.percentile(a,p)) if len(a) else float('nan')

# ---- per-motion worst-param aggregate (matches Rem scorecard semantics) ----
def motion_aggregates(subrows):
    """group rows by (model,motion); per metric return the WORST value across that
    motion's params in the group (worst = snappiest)."""
    by=collections.defaultdict(list)
    for r in subrows: by[(r["model"],r["motion"])].append(r)
    out=[]
    for key,rs in by.items():
        agg={"model":key[0],"motion":key[1],"n_params":len(rs)}
        for m in METRICS:
            vals=[f(r,m) for r in rs]; vals=[v for v in vals if v is not None]
            if not vals: agg[m]=None; continue
            agg[m]= max(vals) if SNAP_HIGH[m] else min(vals)  # worst
        out.append(agg)
    return out

gold={"built_at":datetime.datetime.now().isoformat(timespec='seconds'),
      "method":"position_metrics @60fps (same as motion_metrics/smoothness.py)",
      "pro_models":sorted(set(r["model"] for r in rows if r["kind"]=="pro")),
      "groups":{}}

gold_csv_rows=[]
for g in GROUPS:
    pro_pp=[r for r in rows if r["kind"]=="pro" and r["group"]==g]      # per-param
    pro_ma=motion_aggregates(pro_pp)                                    # per-motion worst
    gentry={"n_pro_params":len(pro_pp),"n_pro_motions":len(pro_ma),"metrics":{}}
    for m in METRICS:
        pp=[f(r,m) for r in pro_pp]; pp=[v for v in pp if v is not None]
        ma=[a[m] for a in pro_ma if a[m] is not None]
        hi=SNAP_HIGH[m]
        # gold smooth band + snap threshold (on per-motion-worst, matches Rem test)
        if hi:
            thr=pct(ma,90); thr_strict=pct(ma,95)
            band=(pct(ma,10),pct(ma,90))
        else:
            thr=pct(ma,10); thr_strict=pct(ma,5)   # below(more neg) = fail
            band=(pct(ma,10),pct(ma,90))
        entry={
          "per_param":{"n":len(pp),"p10":pct(pp,10),"p50":pct(pp,50),"p90":pct(pp,90),"p95":pct(pp,95)},
          "per_motion_worst":{"n":len(ma),"p10":pct(ma,10),"p50":pct(ma,50),"p90":pct(ma,90),"p95":pct(ma,95)},
          "smooth_band":band,
          "snap_threshold":thr,        # primary PASS/FAIL line (p90 of pro per-motion-worst)
          "snap_threshold_strict":thr_strict,
          "direction":"higher=snappier" if hi else "lower(more_negative)=snappier",
        }
        gentry["metrics"][m]=entry
        gold_csv_rows.append({"group":g,"metric":m,**{f"pp_{k}":round(v,3) for k,v in entry["per_param"].items() if k!="n"},
            **{f"mw_{k}":round(v,3) for k,v in entry["per_motion_worst"].items() if k!="n"},
            "snap_threshold":round(thr,3),"snap_threshold_strict":round(thr_strict,3),
            "direction":entry["direction"]})
    gold["groups"][g]=gentry

json.dump(gold,open(os.path.join(DATA,"gold_standard.json"),"w"),indent=1)
with open(os.path.join(DATA,"gold_standard.csv"),"w",newline="") as fh:
    cols=["group","metric","pp_p10","pp_p50","pp_p90","pp_p95","mw_p10","mw_p50","mw_p90","mw_p95","snap_threshold","snap_threshold_strict","direction"]
    w=csv.DictWriter(fh,fieldnames=cols); w.writeheader()
    for r in gold_csv_rows: w.writerow(r)

# ---------------- VALIDATE REM ----------------
rem_pp=[r for r in rows if r["kind"]=="rem"]
val_rows=[]
targets=[]
for g in GROUPS:
    sub=[r for r in rem_pp if r["group"]==g]
    ma=motion_aggregates(sub)
    th={m:gold["groups"][g]["metrics"][m]["snap_threshold"] for m in METRICS}
    for a in ma:
        rec={"group":g,"motion":a["motion"],"n_params":a["n_params"]}
        fails=[]
        for m in METRICS:
            v=a[m]; t=th[m]; hi=SNAP_HIGH[m]
            rec[m]=round(v,3) if v is not None else None
            rec[f"{m}_thr"]=round(t,3)
            if v is None: rec[f"{m}_pass"]=None; continue
            ok = (v<=t) if hi else (v>=t)
            rec[f"{m}_pass"]="PASS" if ok else "FAIL"
            if not ok:
                if hi: ratio=v/t if t else float('inf'); fails.append((m,v,t,ratio))
                else: fails.append((m,v,t,(t-v)))  # deficit in neg metric
        # overall verdict: FAIL if jerk_rms OR max_framedelta OR ldlj_v fails (the snap-relevant trio)
        snap_fail = any(rec.get(f"{m}_pass")=="FAIL" for m in ("jerk_rms","max_framedelta","ldlj_v"))
        rec["VERDICT"]="FAIL" if snap_fail else "PASS"
        val_rows.append(rec)
        if snap_fail and g=="ARM":  # apply targets focus on arm snap
            jr=a["jerk_rms"]; jt=th["jerk_rms"]
            targets.append({"motion":a["motion"],
                "jerk_rms":jr,"jerk_thr":jt,"jerk_ratio":(jr/jt if jt else None),
                "max_framedelta":a["max_framedelta"],"framedelta_thr":th["max_framedelta"],
                "ldlj_v":a["ldlj_v"],"ldlj_thr":th["ldlj_v"]})

# write rem validation csv
allcols=["group","motion","n_params","VERDICT"]
for m in METRICS: allcols+= [m,f"{m}_thr",f"{m}_pass"]
with open(os.path.join(DATA,"rem_validation.csv"),"w",newline="") as fh:
    w=csv.DictWriter(fh,fieldnames=allcols); w.writeheader()
    for r in sorted(val_rows,key=lambda x:(x["group"],x["motion"])): w.writerow(r)

# ranked apply-targets (worst jerk ratio first)
targets.sort(key=lambda t:-(t["jerk_ratio"] or 0))
json.dump({"targets":targets},open(os.path.join(DATA,"apply_targets.json"),"w"),indent=1)

# ---- print summary ----
print("=== GOLD STANDARD (snap thresholds = p90 of pro per-motion-worst) ===")
for g in GROUPS:
    print(f"\n[{g}] pro params={gold['groups'][g]['n_pro_params']} motions={gold['groups'][g]['n_pro_motions']}")
    for m in METRICS:
        e=gold["groups"][g]["metrics"][m]
        print(f"  {m:15s} pro per-motion-worst p50={e['per_motion_worst']['p50']:.3g} p90={e['per_motion_worst']['p90']:.3g} | SNAP_THR={e['snap_threshold']:.3g} ({e['direction']})")
print("\n=== REM VALIDATION (ARM) ===")
arm=[r for r in val_rows if r["group"]=="ARM"]
nf=sum(1 for r in arm if r["VERDICT"]=="FAIL")
print(f"ARM gestures: {len(arm)}  FAIL={nf}  PASS={len(arm)-nf}")
for r in sorted(arm,key=lambda x:-(x['jerk_rms'] or 0)):
    print(f"  {r['motion']:34s} {r['VERDICT']:4s} jerk={r['jerk_rms']:.4g}/{r['jerk_rms_thr']:.4g}[{r['jerk_rms_pass']}] fd={r['max_framedelta']:.3g}/{r['max_framedelta_thr']:.3g}[{r['max_framedelta_pass']}] ldlj={r['ldlj_v']:.3g}/{r['ldlj_v_thr']:.3g}[{r['ldlj_v_pass']}]")
print("\n=== TOP APPLY TARGETS (arm, worst jerk ratio) ===")
for t in targets[:12]:
    print(f"  {t['motion']:34s} jerk {t['jerk_rms']:.5g} -> <{t['jerk_thr']:.4g} ({t['jerk_ratio']:.1f}x over) ; framedelta {t['max_framedelta']:.3g} -> <{t['framedelta_thr']:.3g}")
print("\nwrote: gold_standard.csv/json, rem_validation.csv, apply_targets.json in",DATA)
