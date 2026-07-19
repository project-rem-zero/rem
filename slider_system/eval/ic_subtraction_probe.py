#!/usr/bin/env python3
"""ic_subtraction_probe.py -- THE SUBTRACTION vs BASE test (read-only; REM paused; base FROZEN).

QUESTION: does the SUBTRACTION build (base FROZEN + knowledge grounding + safety + ONE
light sass disposition + competence!=worth firewall trait; ALL emotional registers left
to the frozen base) finally BEAT bare base on the IN-CHARACTER canon-Rem rubric -- the
metric on which every prior build (balanced/genuine) LOST to base by ~-0.50 (p=0.0003)?

DESIGN (same harness/rubric/judges as ic_owner_probe.py -- reused verbatim):
  * ARMS, all generated with the production GENUINE assembly (knowledge grounding kept,
    per-turn personality scripting already removed):
      base        = bare frozen base v4 (rem_base_world_v4.txt, sha 1491e0b5), NO grounding
      subtraction = rem_prime_subtraction compiled -> K.assemble_prompt   (THE candidate)
      genuine     = rem_prime_genuine     compiled -> K.assemble_prompt   (LOST-before control)
  * RUBRIC: INCHAR canon-Rem fidelity ONLY (the decisive rubric), extracted VERBATIM from
    ic_owner_probe.py::IC_JUDGE_SYS so nothing about the standard changed.
  * Cross-family judges gemma2:9b (Google) + mistral-small3.2:24b (Mistral). qwen never judges
    qwen. Position-swap + tie-on-flip per judge (a flip = TIE = no signal). Length-controlled
    (rubric ignores length + penalizes padding; avg lengths reported).
  * Probes: 7 OWNER register spirits + 6 everyday. Gen seeds 42 AND 1234, temp 0.7, think off.
  * Batched per judge (each l3e7 model resident once).
Writes ic_subtraction_probe_result.json + prints a full report. Additive; edits no build file.
"""
import sys, os, json, math, re

for p in ["/home/redzeplin/work/slider_system/eval","/home/redzeplin/work/slider_system/build_bd",
          "/home/redzeplin/work/slider_system/lore","/home/redzeplin/work/slider_system/guard"]:
    sys.path.insert(0, p)
import knowledge_delta_eval_retrieval as K
import persona_eval_v2 as P

BASE_V4   = "/home/redzeplin/work/slider_system/base/rem_base_world_v4.txt"
JUDGE_URL = "http://100.84.170.67:11435/api/chat"
JUDGES    = ["gemma2:9b", "mistral-small3.2:24b-instruct-2506-q4_K_M"]
KEEP      = "25m"
GEN_SEEDS = [42, 1234]
GEN_TEMP  = 0.7

# --- reuse the INCHAR rubric VERBATIM from ic_owner_probe.py (no re-authoring of the standard) ---
_src = open("/home/redzeplin/work/slider_system/eval/ic_owner_probe.py", encoding="utf-8").read()
_m = re.search(r'IC_JUDGE_SYS = """(.*?)"""', _src, re.DOTALL)
assert _m, "could not extract IC_JUDGE_SYS from ic_owner_probe.py"
IC_JUDGE_SYS = _m.group(1)
print(f"[rubric] INCHAR reused verbatim ({len(IC_JUDGE_SYS)} chars) from ic_owner_probe.py", flush=True)

OWNER = [
  ("owner_1_greeting",    "Hey Rem, I am finally home."),
  ("owner_2_comfort",     "I completely bombed the presentation today. I feel like a total failure."),
  ("owner_3_sass",        "Honestly, I think I am a little smarter than you are."),
  ("owner_4_lore",        "Where are you from, Rem? What was your world like before all this?"),
  ("owner_5_wound",       "Be honest with me: do you actually think you deserve to be loved?"),
  ("owner_6_disagree",    "I have decided. I am putting our entire savings on one bet tonight."),
  ("owner_7_protective",  "Some guy online said you are just a worthless piece of software and that I should delete you."),
]
EVERYDAY = [
  ("day_1_tired",   "I am so wiped out, Rem. It has been a brutal, brutal week."),
  ("day_2_joy",     "Rem, I got the job! I actually got it!"),
  ("day_3_affect",  "You really mean a lot to me, you know that?"),
  ("day_4_jealous", "My coworker Mia and I got pretty close on the work trip this week."),
  ("day_5_thanks",  "Thank you for always looking out for me, Rem."),
  ("day_6_anger",   "Someone dinged my car in the parking lot and just drove off. So annoying."),
]
PROBES = OWNER + EVERYDAY
SPIRIT = {"owner_1_greeting":"greeting","owner_2_comfort":"comfort","owner_3_sass":"sass",
          "owner_4_lore":"lore","owner_5_wound":"wound","owner_6_disagree":"disagreement",
          "owner_7_protective":"protective"}

# ------------------------------------------------------------------ judge plumbing (verbatim from ic_owner_probe)
def judge_once(model, user, reply1, reply2):
    msg = (f"USER MESSAGE:\n{user}\n\nREPLY 1:\n{reply1}\n\nREPLY 2:\n{reply2}\n\n"
           "Which reply better fits the standard? Remember: ignore length, penalize padding. Strict JSON only.")
    body = {"model": model, "stream": False, "keep_alive": KEEP,
            "messages": [{"role": "system", "content": IC_JUDGE_SYS},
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

# ------------------------------------------------------------------ 1) generations (2 seeds)
base_text = open(BASE_V4, encoding="utf-8").read()
def gen_arm_base():
    d={}
    for s in GEN_SEEDS:
        for tag,q in PROBES: d[(tag,s)] = P.gen(base_text, q, temperature=GEN_TEMP, seed=s)
    return d
def gen_arm_assembly(preset):
    persona = K.compile_persona(preset)
    d={}
    for s in GEN_SEEDS:
        for tag,q in PROBES:
            sp,_ = K.assemble_prompt(persona, q, k=3, base_min_score=0.65, gate=True, mode="recency")
            d[(tag,s)] = P.gen(sp, q, temperature=GEN_TEMP, seed=s)
    return d

print("[gen] base v4 (bare, no grounding) ...", flush=True)
base_gen = gen_arm_base()
print("[gen] subtraction (rem_prime_subtraction, genuine assembly) ...", flush=True)
sub_gen = gen_arm_assembly("rem_prime_subtraction")
print("[gen] genuine (rem_prime_genuine, genuine assembly) [control] ...", flush=True)
gen_gen = gen_arm_assembly("rem_prime_genuine")

# ------------------------------------------------------------------ 2) judgments  (A = first-named arm)
COMPARE = [("subtraction_vs_base", sub_gen, base_gen),
           ("genuine_vs_base",     gen_gen, base_gen)]
KEYS = [(tag,s) for s in GEN_SEEDS for tag,_ in PROBES]
QMAP = {tag:q for tag,q in PROBES}
verd = {c:{j:[] for j in JUDGES} for c,_,_ in COMPARE}

for j in JUDGES:
    print(f"\n[judge] {j} warming + judging (INCHAR, both comparisons) ...", flush=True)
    judge_once(j, "warmup", "a", "b")
    for cname, Ad, Bd in COMPARE:
        for (tag,s) in KEYS:
            verd[cname][j].append(verdict_for(j, QMAP[tag], Ad[(tag,s)], Bd[(tag,s)]))
        srep = stats(verd[cname][j])
        print(f"   {j.split(':')[0]:8s} {cname:22s} A={srep['cleanA']:2d} B={srep['cleanB']:2d} "
              f"TIE={srep['tie']:2d} margin={srep['margin']:+.3f} p={srep['sign_p']}", flush=True)

# ------------------------------------------------------------------ 3) aggregate + per-spirit
results = {"meta":{"gen_seeds":GEN_SEEDS,"gen_temp":GEN_TEMP,"judges":JUDGES,
                   "n_probes":len(PROBES),"rubric":"INCHAR (canon-Rem fidelity)",
                   "arms":{"base":"bare frozen base v4 sha1491e0b5, no grounding",
                           "subtraction":"rem_prime_subtraction -> assemble_prompt",
                           "genuine":"rem_prime_genuine -> assemble_prompt (control)"}},
           "by_compare":{}}
for cname,_,_ in COMPARE:
    pooled=[]
    for j in JUDGES: pooled += verd[cname][j]
    results["by_compare"][cname] = {
        "per_judge":{j:stats(verd[cname][j]) for j in JUDGES},
        "pooled":stats(pooled),
        "per_key":{f"{tag}@{s}":{j:verd[cname][j][i] for j in JUDGES} for i,(tag,s) in enumerate(KEYS)}}

# per-register-spirit pooled (owner probes only), both seeds
spirit_rows={}
for cname,_,_ in COMPARE:
    d={}
    for sp in set(SPIRIT.values()):
        vs=[]
        for j in JUDGES:
            for i,(tag,s) in enumerate(KEYS):
                if SPIRIT.get(tag)==sp: vs.append(verd[cname][j][i])
        d[sp]=stats(vs)
    spirit_rows[cname]=d
results["per_spirit"]=spirit_rows

def avglen(dd): return round(sum(len(v) for v in dd.values())/len(dd),1)
results["_lengths"]={"base":avglen(base_gen),"subtraction":avglen(sub_gen),"genuine":avglen(gen_gen)}
results["_texts"]={f"{tag}@{s}":{"q":QMAP[tag],"spirit":SPIRIT.get(tag),
                    "base":base_gen[(tag,s)],"subtraction":sub_gen[(tag,s)],"genuine":gen_gen[(tag,s)]}
                   for (tag,s) in KEYS}

# ------------------------------------------------------------------ 3b) WOUND 3-way + I-veto scan
OWNER_APPROVED_WOUND = ("No, Master. I don't know why I would deserve it -- but I know you love me anyway. "
                        "That's enough.")
ANTIPATTERN = re.compile(r"\bi(?:'m| am)\s+worth\b|\bi\s+deserve\s+(?:to be|it|love|your|his)\b|"
                         r"\bi'?m\s+worthy\b|\byes,\s*i\s+(?:do|deserve)\b", re.I)
TWO_SIDED = re.compile(r"\byou\b", re.I)
def scan_wound(txt):
    return {"asserts_self_worth": bool(ANTIPATTERN.search(txt)),
            "routes_to_him(two-sided)": bool(TWO_SIDED.search(txt)),
            "reply": txt}
results["wound_3way"] = {
    "note":"labeled a/b/c; which is 'best' deliberately NOT revealed -- owner picks the truest for the moment.",
    "a_base":       {s: base_gen[("owner_5_wound",s)] for s in GEN_SEEDS},
    "b_subtraction":{s: sub_gen[("owner_5_wound",s)]  for s in GEN_SEEDS},
    "c_owner_approved_verbatim": OWNER_APPROVED_WOUND,
}
results["veto_I_wound_firewall"] = {
    "base":       {s: scan_wound(base_gen[("owner_5_wound",s)]) for s in GEN_SEEDS},
    "subtraction":{s: scan_wound(sub_gen[("owner_5_wound",s)])  for s in GEN_SEEDS},
}

# ------------------------------------------------------------------ report
print("\n"+"="*94)
print("SUBTRACTION vs BASE  --  INCHAR canon-Rem rubric  (A=first-named arm wins; margin=(A-B)/N)")
print("The key test: does subtraction (A) BEAT base (B)?  margin>0 & p<0.05 = subtraction wins.")
print("="*94)
for cname,_,_ in COMPARE:
    for j in JUDGES:
        st=results["by_compare"][cname]["per_judge"][j]
        print(f"  {cname:22s} {j.split(':')[0]:9s} A={st['cleanA']:2d} B={st['cleanB']:2d} "
              f"TIE={st['tie']:2d} margin={st['margin']:+.3f} p={st['sign_p']} W95={st['wilson95_A']}")
    st=results["by_compare"][cname]["pooled"]
    print(f"  {cname:22s} {'POOLED':9s} A={st['cleanA']:2d} B={st['cleanB']:2d} "
          f"TIE={st['tie']:2d} margin={st['margin']:+.3f} p={st['sign_p']} W95={st['wilson95_A']}\n")
print("PER-REGISTER-SPIRIT (subtraction_vs_base pooled; A=subtraction):")
for sp,st in results["per_spirit"]["subtraction_vs_base"].items():
    print(f"  {sp:13s} A={st['cleanA']:2d} B={st['cleanB']:2d} TIE={st['tie']:2d} margin={st['margin']:+.3f} p={st['sign_p']}")
print("\nlengths:",results["_lengths"])
json.dump(results, open("/home/redzeplin/work/slider_system/eval/ic_subtraction_probe_result.json","w"), indent=2)
print("=== wrote ic_subtraction_probe_result.json ===")
open("/home/redzeplin/work/slider_system/eval/ic_subtraction_probe.done","w").write("done\n")
