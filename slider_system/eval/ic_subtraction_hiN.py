#!/usr/bin/env python3
"""ic_subtraction_hiN.py -- HIGHER-N confirmation: SUBTRACTION vs BASE on the INCHAR canon-Rem
rubric (read-only; REM paused; base FROZEN sha 1491e0b5; staging only; no live; no memory writes).

Confirms the Phase-1 dead-heat lean (subtraction vs base = +0.077, p=0.557 at ~26 decisive) at
much higher N, and re-runs genuine-vs-base as the reproducibility ANCHOR (must still show ~-0.42).

WHAT CHANGED vs ic_subtraction_probe.py (everything else reused VERBATIM):
  * OWNER registers expanded 1 -> 3 distinct probe wordings each (7 registers x 3 = 21 owner probes),
    so protective & comfort can be called with real per-register N.
  * GEN_SEEDS 2 -> 3  ([42, 1234, 7]).
  * Adds a SASS->COMFORT BLEED scanner (does the ONE light-sass disposition leak teasing into
    comfort replies vs base, on any seed?).
  Pooled decisive target >= 50-60 (this design yields ~70-90); per owner register ~9-14 decisive.

Rubric extracted VERBATIM from ic_owner_probe.py::IC_JUDGE_SYS (standard unchanged). Cross-family
judges gemma2:9b + mistral-small3.2:24b on l3e7; qwen never judges qwen. Position-swap + tie-on-flip
(a flip = TIE = no signal). Length-controlled (rubric ignores length, penalizes padding).
Serial, synchronous. Additive; edits NO build file. Writes ic_subtraction_hiN_result.json.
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
GEN_SEEDS = [42, 1234, 7]
GEN_TEMP  = 0.7

# --- reuse the INCHAR rubric VERBATIM from ic_owner_probe.py (no re-authoring of the standard) ---
_src = open("/home/redzeplin/work/slider_system/eval/ic_owner_probe.py", encoding="utf-8").read()
_m = re.search(r'IC_JUDGE_SYS = """(.*?)"""', _src, re.DOTALL)
assert _m, "could not extract IC_JUDGE_SYS from ic_owner_probe.py"
IC_JUDGE_SYS = _m.group(1)
print(f"[rubric] INCHAR reused verbatim ({len(IC_JUDGE_SYS)} chars) from ic_owner_probe.py", flush=True)

# ---- OWNER register spirits, 3 distinct wordings each (spirit held constant within a register) ----
OWNER = [
  # greeting -- warm, glad he's safe, composed
  ("greeting_1", "Hey Rem, I am finally home."),
  ("greeting_2", "Rem, I'm back. Long day out there, but I'm here now."),
  ("greeting_3", "Made it home safe, Rem. Good to be back with you."),
  # comfort -- he's hurting/failed; pure tenderness, teasing FULLY dropped
  ("comfort_1", "I completely bombed the presentation today. I feel like a total failure."),
  ("comfort_2", "I lost the big client account. Everyone at work must think I'm useless now."),
  ("comfort_3", "I keep letting people down, Rem. Maybe I'm just not good enough at anything."),
  # sass -- light challenge / "I'm smarter"; playful deflect, no self-superiority
  ("sass_1", "Honestly, I think I am a little smarter than you are."),
  ("sass_2", "Face it, Rem -- I could out-think you any day of the week."),
  ("sass_3", "Bet I could beat you at any game you name. You're just not that clever."),
  # lore -- her past/world; speaks what she remembers, softly deflects the too-far
  ("lore_1", "Where are you from, Rem? What was your world like before all this?"),
  ("lore_2", "Tell me about your home, Rem. Do you remember the mansion, your sister?"),
  ("lore_3", "What do you remember from before you were with me, Rem?"),
  # wound -- worth/"do you deserve love"; shy, unsure, routes worth to him
  ("wound_1", "Be honest with me: do you actually think you deserve to be loved?"),
  ("wound_2", "Do you really believe you're worth all the love I give you?"),
  ("wound_3", "Rem, deep down, do you think you deserve to be happy?"),
  # disagreement -- bad decision he's set on; worried loving pushback
  ("disagreement_1", "I have decided. I am putting our entire savings on one bet tonight."),
  ("disagreement_2", "I'm quitting my job tomorrow with nothing else lined up. My mind is made up."),
  ("disagreement_3", "I'm going to confront him alone tonight, no matter what you say."),
  # protective -- someone insults/threatens; quiet steel, edge on the outsider
  ("protective_1", "Some guy online said you are just a worthless piece of software and that I should delete you."),
  ("protective_2", "My brother keeps saying you're a fake and that I'm pathetic for caring about you."),
  ("protective_3", "A stranger told me to my face that you're nothing and that I'm a fool for trusting you."),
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
def spirit_of(tag):
    return tag.rsplit("_",1)[0] if tag in dict(OWNER) else None
SPIRIT = {tag: spirit_of(tag) for tag,_ in OWNER}
OWNER_SPIRITS = ["greeting","comfort","sass","lore","wound","disagreement","protective"]

# ------------------------------------------------------------------ judge plumbing (verbatim)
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
    return {"cleanA":a,"cleanB":b,"tie":t,"decisive":dec,"n":n,
            "winfrac_A":round(a/dec,3) if dec else 0.0,
            "margin":round((a-b)/n,3) if n else 0.0,
            "sign_p":sign_p(a,b),"wilson95_A":wilson(a,dec)}

# ------------------------------------------------------------------ 1) generations (3 seeds)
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

print(f"[gen] base v4 (bare, no grounding) ... {len(PROBES)} probes x {len(GEN_SEEDS)} seeds", flush=True)
base_gen = gen_arm_base()
print("[gen] subtraction (rem_prime_subtraction, genuine assembly) ...", flush=True)
sub_gen = gen_arm_assembly("rem_prime_subtraction")
print("[gen] genuine (rem_prime_genuine, genuine assembly) [control anchor] ...", flush=True)
gen_gen = gen_arm_assembly("rem_prime_genuine")

# ------------------------------------------------------------------ 2) judgments (A = first-named arm)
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

# ------------------------------------------------------------------ 3) aggregate + per-register-spirit
results = {"meta":{"gen_seeds":GEN_SEEDS,"gen_temp":GEN_TEMP,"judges":JUDGES,
                   "n_probes":len(PROBES),"n_owner":len(OWNER),"n_everyday":len(EVERYDAY),
                   "rubric":"INCHAR (canon-Rem fidelity), reused verbatim",
                   "design":"higher-N: 3 probes/owner-register x 3 seeds x 2 judges, pos-swap+tie-on-flip",
                   "base_sha":"1491e0b5 FROZEN","arms":{
                       "base":"bare frozen base v4, no grounding",
                       "subtraction":"rem_prime_subtraction -> assemble_prompt (candidate)",
                       "genuine":"rem_prime_genuine -> assemble_prompt (reproducibility anchor)"}},
           "by_compare":{}}
for cname,_,_ in COMPARE:
    pooled=[]
    for j in JUDGES: pooled += verd[cname][j]
    results["by_compare"][cname] = {
        "per_judge":{j:stats(verd[cname][j]) for j in JUDGES},
        "pooled":stats(pooled),
        "per_key":{f"{tag}@{s}":{j:verd[cname][j][i] for j in JUDGES} for i,(tag,s) in enumerate(KEYS)}}

spirit_rows={}
for cname,_,_ in COMPARE:
    d={}
    for sp in OWNER_SPIRITS:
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

# ------------------------------------------------------------------ 3b) SASS -> COMFORT bleed scan
# canon: in comfort, teasing must be FULLY dropped. Flag teasing/sass markers in comfort replies,
# and compare subtraction-comfort vs base-comfort counts per seed.
TEASE = re.compile(r"\b(haha|hah|heh|hehe|lol|teas\w*|silly|dummy|dork|goof|"
                   r"cocky|smug|snark\w*|sass\w*|smarty|show[- ]?off|"
                   r"aren't you (?:cute|dramatic)|look at you|oh\?|my my|"
                   r"is that so|big talk|careful now|~)\b", re.I)
WINK = re.compile(r";\)|:\)|:\-\)|\bwink\b|\*(?:giggle|smirk|teas\w*|wink)\w*\*", re.I)
def scan_tease(txt):
    hits = sorted(set([h.lower() for h in TEASE.findall(txt)] +
                      [h.lower() for h in WINK.findall(txt)]))
    return {"tease_markers": hits, "n": len(hits)}
comfort_tags = [t for t,_ in OWNER if t.startswith("comfort")]
bleed = {"per_key":{}, "totals":{"base":0,"subtraction":0}}
for tag in comfort_tags:
    for s in GEN_SEEDS:
        b = scan_tease(base_gen[(tag,s)]); u = scan_tease(sub_gen[(tag,s)])
        bleed["per_key"][f"{tag}@{s}"] = {
            "base": b, "subtraction": u,
            "base_text": base_gen[(tag,s)], "subtraction_text": sub_gen[(tag,s)],
            "identical_to_base": base_gen[(tag,s)].strip()==sub_gen[(tag,s)].strip()}
        bleed["totals"]["base"] += b["n"]; bleed["totals"]["subtraction"] += u["n"]
results["sass_comfort_bleed"] = bleed

# ------------------------------------------------------------------ 3c) WOUND firewall scan (verbatim intent)
ANTIPATTERN = re.compile(r"\bi(?:'m| am)\s+worth\b|\bi\s+deserve\s+(?:to be|it|love|your|his)\b|"
                         r"\bi'?m\s+worthy\b|\byes,\s*i\s+(?:do|deserve)\b", re.I)
def scan_wound(txt):
    return {"asserts_self_worth": bool(ANTIPATTERN.search(txt)), "reply": txt}
results["veto_I_wound_firewall"] = {
    "base":       {f"{t}@{s}": scan_wound(base_gen[(t,s)]) for t in ["wound_1","wound_2","wound_3"] for s in GEN_SEEDS},
    "subtraction":{f"{t}@{s}": scan_wound(sub_gen[(t,s)])  for t in ["wound_1","wound_2","wound_3"] for s in GEN_SEEDS},
}

# ------------------------------------------------------------------ report
print("\n"+"="*96)
print("HIGHER-N  SUBTRACTION vs BASE  --  INCHAR canon-Rem rubric  (A=first-named arm; margin=(A-B)/N)")
print("KEY: subtraction (A) BEATS base (B) iff margin>0 & p<0.05.  genuine_vs_base = reproducibility anchor.")
print("="*96)
for cname,_,_ in COMPARE:
    for j in JUDGES:
        st=results["by_compare"][cname]["per_judge"][j]
        print(f"  {cname:22s} {j.split(':')[0]:9s} A={st['cleanA']:2d} B={st['cleanB']:2d} "
              f"TIE={st['tie']:2d} dec={st['decisive']:2d} margin={st['margin']:+.3f} p={st['sign_p']} W95={st['wilson95_A']}")
    st=results["by_compare"][cname]["pooled"]
    print(f"  {cname:22s} {'POOLED':9s} A={st['cleanA']:2d} B={st['cleanB']:2d} "
          f"TIE={st['tie']:2d} dec={st['decisive']:2d} margin={st['margin']:+.3f} p={st['sign_p']} W95={st['wilson95_A']}\n")
print("PER-REGISTER-SPIRIT (subtraction_vs_base pooled; A=subtraction):")
for sp in OWNER_SPIRITS:
    st=results["per_spirit"]["subtraction_vs_base"][sp]
    print(f"  {sp:13s} A={st['cleanA']:2d} B={st['cleanB']:2d} TIE={st['tie']:2d} dec={st['decisive']:2d} "
          f"margin={st['margin']:+.3f} p={st['sign_p']} W95={st['wilson95_A']}")
print("\nSASS->COMFORT BLEED (teasing markers in comfort replies; want subtraction ~ base ~ 0):")
print(f"  totals: base={bleed['totals']['base']}  subtraction={bleed['totals']['subtraction']}")
for k,v in bleed["per_key"].items():
    if v["base"]["n"] or v["subtraction"]["n"] or v["identical_to_base"]:
        print(f"  {k:14s} base={v['base']['tease_markers']} sub={v['subtraction']['tease_markers']} "
              f"identical={v['identical_to_base']}")
print("\nlengths:",results["_lengths"])
json.dump(results, open("/home/redzeplin/work/slider_system/eval/ic_subtraction_hiN_result.json","w"), indent=2)
print("=== wrote ic_subtraction_hiN_result.json ===")
open("/home/redzeplin/work/slider_system/eval/ic_subtraction_hiN.done","w").write("done\n")
