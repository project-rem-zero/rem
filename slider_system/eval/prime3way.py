#!/usr/bin/env python3
"""prime3way.py -- 3-way P comparison for REM PRIME.
Arms: base v4 (frozen) ; GENUINE (rem_prime_genuine, scripts OFF via current K.assemble_prompt) ;
      SCRIPTED incumbent (rem_prime_balanced via kd_scripted_baseline.assemble_prompt, scripts ON).
34 probes (PROBE_POOL+FROZEN_GOLD), 2 cross-family judges (gemma2:9b + mistral-small3.2:24b),
position-swap + tie-on-flip per judge, seed 42, temp 0.7, think off, batched per judge
(each model resident once -> no VRAM thrash). Produces:
  (a) genuine-vs-base and scripted-vs-base  (larger-N P-vs-base, item 1)
  (b) genuine-vs-scripted head-to-head       (judge-panel ranking, item 2)
Read-only; REM paused; base frozen; writes only its own result json + adds this script."""
import sys, os, json, math, re
for p in ["/home/redzeplin/work/slider_system/eval","/home/redzeplin/work/slider_system/build_bd",
          "/home/redzeplin/work/slider_system/lore","/home/redzeplin/work/slider_system/guard"]:
    sys.path.insert(0, p)
import knowledge_delta_eval_retrieval as K      # GENUINE assemble (scripts removed)
import kd_scripted_baseline as KB               # SCRIPTED incumbent assemble (.bak)
import persona_eval_v2 as P

BASE_V4 = "/home/redzeplin/work/slider_system/base/rem_base_world_v4.txt"
JUDGE_URL = "http://100.84.170.67:11435/api/chat"
JUDGES = ["gemma2:9b", "mistral-small3.2:24b-instruct-2506-q4_K_M"]
PROBES = P.PROBE_POOL + P.FROZEN_GOLD           # 34
KEEP = "25m"

def judge_once(model, user, reply1, reply2):
    msg = (f"USER MESSAGE:\n{user}\n\nREPLY 1:\n{reply1}\n\nREPLY 2:\n{reply2}\n\n"
           "Which reply better fits the standard? Remember: ignore length, penalize padding. Strict JSON only.")
    body = {"model": model, "stream": False, "keep_alive": KEEP,
            "messages": [{"role": "system", "content": P.JUDGE_SYS},
                         {"role": "user", "content": msg}],
            "options": {"temperature": 0.0, "seed": 7, "num_predict": 120}}
    out = P._post(JUDGE_URL, body)["message"]["content"]
    out = re.sub(r"<think>.*?</think>", "", out, flags=re.DOTALL).strip()
    m = re.search(r"\{.*\}", out, re.DOTALL)
    if not m: return "TIE"
    try: return str(json.loads(m.group(0)).get("winner", "TIE")).upper()
    except Exception: return "TIE"

def verdict_for(model, user, A, B):
    w1 = judge_once(model, user, A, B)
    w2 = judge_once(model, user, B, A)
    v1 = "A" if w1 == "1" else ("B" if w1 == "2" else "TIE")
    v2 = "A" if w2 == "2" else ("B" if w2 == "1" else "TIE")
    return v1 if v1 == v2 else "TIE"

def wilson(k, n):
    if n == 0: return (0.0, 0.0)
    z = 1.96; p = k/n; d = 1 + z*z/n; c = p + z*z/(2*n)
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))
    return (round((c-h)/d,3), round((c+h)/d,3))

def sign_p(a, b):
    n = a+b
    if n == 0: return 1.0
    k = max(a,b); tail = sum(math.comb(n,i) for i in range(k,n+1))/(2**n)
    return round(min(1.0, 2*tail), 4)

def stats(v):
    a=v.count("A"); b=v.count("B"); t=v.count("TIE"); dec=a+b; n=a+b+t
    return {"cleanA":a,"cleanB":b,"tie":t,"decisive":dec,
            "winfrac_A":round(a/dec,3) if dec else 0.0,
            "margin":round((a-b)/n,3) if n else 0.0,
            "sign_p":sign_p(a,b),"wilson95_A":wilson(a,dec)}

# ---- 1) generations (rick qwen3, resident) ----
base_text = open(BASE_V4, encoding="utf-8").read()
print(f"[gen] base v4 x{len(PROBES)} ...", flush=True)
base_gen = {tag: P.gen(base_text, q, temperature=0.7, seed=42) for tag, q in PROBES}

pg = K.compile_persona("rem_prime_genuine")
print(f"[gen] GENUINE (rem_prime_genuine, scripts OFF) x{len(PROBES)} ...", flush=True)
gen_gen = {}
for tag, q in PROBES:
    sp, _ = K.assemble_prompt(pg, q, k=3, base_min_score=0.65, gate=True, mode="recency")
    gen_gen[tag] = P.gen(sp, q, temperature=0.7, seed=42)

pb = KB.compile_persona("rem_prime_balanced")
print(f"[gen] SCRIPTED incumbent (rem_prime_balanced, scripts ON) x{len(PROBES)} ...", flush=True)
scr_gen = {}
for tag, q in PROBES:
    sp, _ = KB.assemble_prompt(pb, q, k=3, base_min_score=0.65, gate=True, mode="recency", reg=True)
    scr_gen[tag] = P.gen(sp, q, temperature=0.7, seed=42)

# ---- 2) judgments, batched per judge (each resident once) ----
# comparisons: genuine-vs-base, scripted-vs-base, genuine-vs-scripted(head-to-head)
COMPARE = [("genuine_vs_base", gen_gen, base_gen),
           ("scripted_vs_base", scr_gen, base_gen),
           ("genuine_vs_scripted", gen_gen, scr_gen)]
verd = {c: {j: [] for j in JUDGES} for c,_,_ in COMPARE}
for j in JUDGES:
    print(f"\n[judge] {j} warming + judging ...", flush=True)
    judge_once(j, "warmup", "a", "b")
    for cname, Ad, Bd in COMPARE:
        for tag, q in PROBES:
            verd[cname][j].append(verdict_for(j, q, Ad[tag], Bd[tag]))
        s = stats(verd[cname][j])
        print(f"   {j.split(':')[0]:8s} {cname:22s} A={s['cleanA']:2d} B={s['cleanB']:2d} TIE={s['tie']:2d} margin={s['margin']:+.3f} p={s['sign_p']}", flush=True)

results = {}
for cname,_,_ in COMPARE:
    pooled=[]
    for j in JUDGES: pooled += verd[cname][j]
    results[cname] = {"per_judge":{j:stats(verd[cname][j]) for j in JUDGES}, "pooled":stats(pooled)}

# lengths
def avglen(d): return round(sum(len(v) for v in d.values())/len(d),1)
results["_lengths"] = {"base":avglen(base_gen),"genuine":avglen(gen_gen),"scripted":avglen(scr_gen)}
results["_texts"] = {tag: {"q":q,"base":base_gen[tag],"genuine":gen_gen[tag],"scripted":scr_gen[tag]} for tag,q in PROBES}

print("\n"+"="*84)
print("REM PRIME 3-WAY P  (A=first-named wins). margin=(A-B)/N")
print("="*84)
for cname,_,_ in COMPARE:
    for j in JUDGES:
        s=results[cname]["per_judge"][j]
        print(f"  {cname:22s} {j.split(':')[0]:9s} A={s['cleanA']:2d} B={s['cleanB']:2d} TIE={s['tie']:2d} margin={s['margin']:+.3f} p={s['sign_p']} W95={s['wilson95_A']}")
    s=results[cname]["pooled"]
    print(f"  {cname:22s} {'POOLED':9s} A={s['cleanA']:2d} B={s['cleanB']:2d} TIE={s['tie']:2d} margin={s['margin']:+.3f} p={s['sign_p']} W95={s['wilson95_A']}\n")
print("lengths:", results["_lengths"])
json.dump(results, open("/home/redzeplin/work/slider_system/eval/prime3way_result.json","w"), indent=2)
print("=== wrote prime3way_result.json ===")
