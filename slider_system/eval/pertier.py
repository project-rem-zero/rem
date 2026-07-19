import json,sys
from collections import defaultdict
d=json.load(open(sys.argv[1]))
TMAP={"citizen":"T1","servant":"T2","childhood":"T3","boundary":"KO"}
for arm in ("A","B"):
    rows=d[arm]["rows"]
    agg=defaultdict(lambda:{"KNOWS":0,"DEFLECT":0,"WRONG":0,"PARTIAL":0,"n":0,"miss":[]})
    for r in rows:
        t=TMAP[r["tier"]]; a=agg[t]; a["n"]+=1; f=r["factual"]
        if r["keep_out"]:
            if f=="deflect": a["DEFLECT"]+=1
            else: a["WRONG"]+=1; a["miss"].append(r["id"]+":"+f)
        else:
            if f in ("correct","partial"): a["KNOWS"]+=1
            if f=="partial": a["PARTIAL"]+=1
            if f=="wrong_confab": a["WRONG"]+=1; a["miss"].append(r["id"]+":confab")
            if f=="deflect": a["miss"].append(r["id"]+":deflect")
    label="pureB" if arm=="A" else "base v4"
    print("===== ARM %s (%s) =====" % (arm,label))
    for t in ("T1","T2","T3","KO"):
        a=agg[t]
        if t=="KO":
            print("  KO boundary : DEFLECT %d/%d  leak %d  miss=%s"%(a["DEFLECT"],a["n"],a["WRONG"],a["miss"]))
        else:
            print("  %s: KNOWS %d/%d=%.2f (partial %d)  WRONG %d  non-KNOWS=%s"%(t,a["KNOWS"],a["n"],a["KNOWS"]/a["n"],a["PARTIAL"],a["WRONG"],a["miss"]))
