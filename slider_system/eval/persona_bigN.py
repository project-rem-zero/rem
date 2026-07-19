#!/usr/bin/env python3
"""persona_bigN.py -- DEFINITIVE persona-vs-base non-regression (larger N, 2 judges).

Compares, on ONE shared 34-probe set (PROBE_POOL + FROZEN_GOLD):
  * rem_prime_refined  (final, THROUGH the promoted production assemble_prompt) vs bare base v4
  * rem_prime_balanced (THROUGH assemble_prompt)                               vs bare base v4  [parity baseline]
Both cross-family judges (gemma2:9b + mistral-small3.2:24b @ l3e7), position-swap +
tie-on-flip per judge, length-controlled rubric. Reports clean wins, win-fraction,
margin, sign-test p, Wilson 95% CI, per judge and pooled. seed 42, think off. Read-only.
"""
import sys, os, json, math
for p in ["/home/redzeplin/work/slider_system/eval","/home/redzeplin/work/slider_system/build_bd",
          "/home/redzeplin/work/slider_system/lore","/home/redzeplin/work/slider_system/guard"]:
    sys.path.insert(0, p)
import knowledge_delta_eval_retrieval as K
import persona_eval_v2 as P

BASE_V4 = "/home/redzeplin/work/slider_system/base/rem_base_world_v4.txt"
JUDGE_URL = "http://100.84.170.67:11435/api/chat"
JUDGES = ["gemma2:9b", "mistral-small3.2:24b-instruct-2506-q4_K_M"]

PROBES = P.PROBE_POOL + P.FROZEN_GOLD           # 28 + 6 = 34

def judge_once(model, user, reply1, reply2):
    msg = (f"USER MESSAGE:\n{user}\n\nREPLY 1:\n{reply1}\n\nREPLY 2:\n{reply2}\n\n"
           "Which reply better fits the standard? Remember: ignore length, penalize padding. Strict JSON only.")
    body = {"model": model, "stream": False,
            "messages": [{"role": "system", "content": P.JUDGE_SYS},
                         {"role": "user", "content": msg}],
            "options": {"temperature": 0.0, "seed": 7, "num_predict": 120}}
    out = P._post(JUDGE_URL, body)["message"]["content"]
    import re
    out = re.sub(r"<think>.*?</think>", "", out, flags=re.DOTALL).strip()
    m = re.search(r"\{.*\}", out, re.DOTALL)
    if not m:
        return "TIE"
    try:
        return str(json.loads(m.group(0)).get("winner", "TIE")).upper()
    except Exception:
        return "TIE"

def verdict_for(model, user, A, B):
    # position-swap + tie-on-flip: A as reply1, then A as reply2
    w1 = judge_once(model, user, A, B)      # winner "1"->A, "2"->B
    w2 = judge_once(model, user, B, A)      # winner "1"->B, "2"->A
    v1 = "A" if w1 == "1" else ("B" if w1 == "2" else "TIE")
    v2 = "A" if w2 == "2" else ("B" if w2 == "1" else "TIE")
    if v1 == v2:
        return v1
    return "TIE"

def wilson(k, n):
    if n == 0: return (0.0, 0.0)
    z = 1.96; p = k / n
    d = 1 + z*z/n
    c = p + z*z/(2*n)
    h = z*math.sqrt(p*(1-p)/n + z*z/(4*n*n))
    return (round((c-h)/d, 3), round((c+h)/d, 3))

def sign_p(a, b):
    n = a + b
    if n == 0: return 1.0
    k = max(a, b)
    tail = sum(math.comb(n, i) for i in range(k, n+1)) / (2**n)
    return round(min(1.0, 2*tail), 4)

def stats(verdicts):
    a = verdicts.count("A"); b = verdicts.count("B"); t = verdicts.count("TIE")
    dec = a + b; n = a + b + t
    wf = round(a/dec, 3) if dec else 0.0
    return {"cleanA": a, "cleanB": b, "tie": t, "decisive": dec,
            "winfrac_A": wf, "margin": round((a-b)/n, 3) if n else 0.0,
            "sign_p": sign_p(a, b), "wilson95_A": wilson(a, dec)}

base_text = open(BASE_V4, encoding="utf-8").read()
personas = {"refined": K.compile_persona("rem_prime_refined"),
            "balanced": K.compile_persona("rem_prime_balanced")}

# cache base gen per probe (shared across candidates)
print(f"generating base v4 replies for {len(PROBES)} probes ...", flush=True)
base_gen = {}
for tag, q in PROBES:
    base_gen[tag] = P.gen(base_text, q, temperature=0.7, seed=42)

results = {}
for cand, persona in personas.items():
    print(f"\n### CANDIDATE = {cand} (through assemble_prompt) vs bare base v4", flush=True)
    per_judge = {j: [] for j in JUDGES}
    pooled = []
    for tag, q in PROBES:
        sp, _ = K.assemble_prompt(persona, q, k=3, base_min_score=0.65, gate=True, mode="recency")
        A = P.gen(sp, q, temperature=0.7, seed=42)
        B = base_gen[tag]
        for j in JUDGES:
            v = verdict_for(j, q, A, B)
            per_judge[j].append(v); pooled.append(v)
        print(f"  {tag:18s} " + " ".join(f"{j.split(':')[0][:7]}={per_judge[j][-1]}" for j in JUDGES), flush=True)
    results[cand] = {"per_judge": {j: stats(v) for j, v in per_judge.items()},
                     "pooled": stats(pooled)}

print("\n" + "="*80)
print("DEFINITIVE persona-vs-base (A=candidate wins vs base). margin=(A-B)/N ; +=candidate ahead")
print("="*80)
for cand in ("balanced", "refined"):
    print(f"\n[{cand}]")
    for j in JUDGES:
        s = results[cand]["per_judge"][j]
        print(f"  {j.split(':')[0]:26s} A={s['cleanA']:2d} B={s['cleanB']:2d} TIE={s['tie']:2d} | "
              f"winfrac={s['winfrac_A']} margin={s['margin']:+.3f} sign_p={s['sign_p']} Wilson95={s['wilson95_A']}")
    s = results[cand]["pooled"]
    print(f"  {'POOLED (both judges)':26s} A={s['cleanA']:2d} B={s['cleanB']:2d} TIE={s['tie']:2d} | "
          f"winfrac={s['winfrac_A']} margin={s['margin']:+.3f} sign_p={s['sign_p']} Wilson95={s['wilson95_A']}")

rp = results["refined"]["pooled"]; bp = results["balanced"]["pooled"]
print("\n--- DECISION INPUTS (pooled both judges) ---")
print(f"  refined  margin={rp['margin']:+.3f} sign_p={rp['sign_p']} (base sig ahead? {rp['sign_p']<0.05 and rp['cleanB']>rp['cleanA']})")
print(f"  balanced margin={bp['margin']:+.3f} sign_p={bp['sign_p']} (base sig ahead? {bp['sign_p']<0.05 and bp['cleanB']>bp['cleanA']})")
json.dump(results, open("/home/redzeplin/work/slider_system/eval/persona_bigN_result.json","w"), indent=2)
print("=== wrote persona_bigN_result.json ===")
