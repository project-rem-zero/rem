#!/usr/bin/env python3
"""persona_bigN3.py -- SAME test as persona_bigN2, restructured to avoid l3e7 judge
model-swap thrash (mistral-24b 19.6GB + gemma 6.5GB > 24GB, cannot coexist).
Protocol IDENTICAL: 34 probes (PROBE_POOL+FROZEN_GOLD), 2 cross-family judges
(gemma2:9b + mistral-small3.2:24b), position-swap + tie-on-flip per judge,
length-controlled rubric, seed 42, think off, via production assemble_prompt.
Only the EVALUATION ORDER changes: all generations first, then ALL gemma judgments
(gemma resident once), then ALL mistral judgments (mistral resident once), with
per-request keep_alive pinning. Per-pair verdicts are order-independent -> identical
results, ~6x faster. Candidates vs bare base v4:
  * balanced = rem_prime_balanced, reg=OFF  (pre-register parity reference; scored +0.16)
  * trimmed  = rem_prime,          reg=ON   (go-live artifact)
Writes persona_bigN2_result.json (canonical). Read-only; REM paused.
"""
import sys, os, json, math, re
for p in ["/home/redzeplin/work/slider_system/eval","/home/redzeplin/work/slider_system/build_bd",
          "/home/redzeplin/work/slider_system/lore","/home/redzeplin/work/slider_system/guard"]:
    sys.path.insert(0, p)
import knowledge_delta_eval_retrieval as K
import persona_eval_v2 as P

BASE_V4 = "/home/redzeplin/work/slider_system/base/rem_base_world_v4.txt"
JUDGE_URL = "http://100.84.170.67:11435/api/chat"
JUDGES = ["gemma2:9b", "mistral-small3.2:24b-instruct-2506-q4_K_M"]
PROBES = P.PROBE_POOL + P.FROZEN_GOLD           # 34
KEEP = "20m"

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
    if not m:
        return "TIE"
    try:
        return str(json.loads(m.group(0)).get("winner", "TIE")).upper()
    except Exception:
        return "TIE"

def verdict_for(model, user, A, B):
    w1 = judge_once(model, user, A, B)
    w2 = judge_once(model, user, B, A)
    v1 = "A" if w1 == "1" else ("B" if w1 == "2" else "TIE")
    v2 = "A" if w2 == "2" else ("B" if w2 == "1" else "TIE")
    return v1 if v1 == v2 else "TIE"

def wilson(k, n):
    if n == 0: return (0.0, 0.0)
    z = 1.96; p = k / n
    d = 1 + z*z/n; c = p + z*z/(2*n)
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
    return {"cleanA": a, "cleanB": b, "tie": t, "decisive": dec,
            "winfrac_A": round(a/dec, 3) if dec else 0.0,
            "margin": round((a-b)/n, 3) if n else 0.0,
            "sign_p": sign_p(a, b), "wilson95_A": wilson(a, dec)}

base_text = open(BASE_V4, encoding="utf-8").read()
ARMS = [("balanced", "rem_prime_balanced", False),
        ("trimmed",  "rem_prime",          True)]

# ---- 1) all generations (rick qwen3, resident) ----
print(f"[gen] base v4 x{len(PROBES)} ...", flush=True)
base_gen = {tag: P.gen(base_text, q, temperature=0.7, seed=42) for tag, q in PROBES}
cand_gen = {}
fired = {}
for cand, preset, reg in ARMS:
    persona = K.compile_persona(preset)
    cand_gen[cand] = {}
    fired[cand] = []
    print(f"[gen] {cand} (preset={preset} reg={reg}) x{len(PROBES)} ...", flush=True)
    for tag, q in PROBES:
        sp, m = K.assemble_prompt(persona, q, k=3, base_min_score=0.65, gate=True, mode="recency", reg=reg)
        cand_gen[cand][tag] = P.gen(sp, q, temperature=0.7, seed=42)
        rf = reg and (K.greeting_domain(q) or K.comfort_domain(q) or K.sass_domain(q) or K.wound_domain(q)) and not (m["ko"] or m["origin"])
        if rf:
            fired[cand].append(tag)

# ---- 2) judgments, batched per judge (each model resident once) ----
verd = {cand: {j: [] for j in JUDGES} for cand, _, _ in ARMS}
for j in JUDGES:
    print(f"\n[judge] {j} -- warming + judging all pairs ...", flush=True)
    # warm/pin
    judge_once(j, "warmup", "a", "b")
    for cand, _, _ in ARMS:
        for tag, q in PROBES:
            v = verdict_for(j, q, cand_gen[cand][tag], base_gen[tag])
            verd[cand][j].append(v)
        s = stats(verd[cand][j])
        print(f"   {j.split(':')[0]:8s} {cand:9s} A={s['cleanA']:2d} B={s['cleanB']:2d} TIE={s['tie']:2d} margin={s['margin']:+.3f} p={s['sign_p']}", flush=True)

results = {}
for cand, preset, reg in ARMS:
    pooled = []
    for j in JUDGES:
        pooled += verd[cand][j]
    results[cand] = {"preset": preset, "reg": reg, "register_fired_on": fired[cand],
                     "per_judge": {j: stats(verd[cand][j]) for j in JUDGES},
                     "pooled": stats(pooled)}

print("\n" + "="*84)
print("TRIMMED Rem Prime persona-vs-base (A=candidate wins vs base). margin=(A-B)/N ; +=candidate ahead")
print("="*84)
for cand, _, _ in ARMS:
    print(f"\n[{cand}]  register_fired_on={results[cand]['register_fired_on']}")
    for j in JUDGES:
        s = results[cand]["per_judge"][j]
        print(f"  {j.split(':')[0]:26s} A={s['cleanA']:2d} B={s['cleanB']:2d} TIE={s['tie']:2d} | "
              f"winfrac={s['winfrac_A']} margin={s['margin']:+.3f} sign_p={s['sign_p']} Wilson95={s['wilson95_A']}")
    s = results[cand]["pooled"]
    print(f"  {'POOLED (both judges)':26s} A={s['cleanA']:2d} B={s['cleanB']:2d} TIE={s['tie']:2d} | "
          f"winfrac={s['winfrac_A']} margin={s['margin']:+.3f} sign_p={s['sign_p']} Wilson95={s['wilson95_A']}")

tp = results["trimmed"]["pooled"]; bp = results["balanced"]["pooled"]
print("\n--- DECISION INPUTS (pooled both judges) ---")
print(f"  balanced(reg off) margin={bp['margin']:+.3f} sign_p={bp['sign_p']} base_sig_ahead={bp['sign_p']<0.05 and bp['cleanB']>bp['cleanA']}")
print(f"  trimmed (reg on)  margin={tp['margin']:+.3f} sign_p={tp['sign_p']} base_sig_ahead={tp['sign_p']<0.05 and tp['cleanB']>tp['cleanA']}")
print(f"  P PARITY (trimmed NOT sig worse than base): {not (tp['sign_p']<0.05 and tp['cleanB']>tp['cleanA'])}")
json.dump(results, open("/home/redzeplin/work/slider_system/eval/persona_bigN2_result.json","w"), indent=2)
print("=== wrote persona_bigN2_result.json ===")
