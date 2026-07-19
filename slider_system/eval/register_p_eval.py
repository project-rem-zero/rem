#!/usr/bin/env python3
"""register_p_eval.py -- VALIDATION-AGENT harness for the REM PRIME GENUINE build.

Isolates the ONE architecture change (per-turn PERSONALITY scripting removed from
assemble_prompt) by running the SAME compiled persona through BOTH assembly paths:
  GEN  = knowledge_delta_eval_retrieval.assemble_prompt   (GENUINE: grounding only)
  SCR  = kd_scripted_baseline.assemble_prompt (reg=True)  (BALANCED incumbent: + 6 scripts)

PART 1  REGISTER-SPIRIT: the 7 owner-approved beats, both seeds, judged for SPIRIT-MATCH
        (PASS/PARTIAL/FAIL) against the approved spirit by TWO cross-family judges
        (gemma2:9b + mistral-small3.2:24b) on l3e7. Reports genuine vs scripted spirit-match.
PART 2  P NON-REGRESS: 34 neutral probes (persona_eval_v2 PROBE_POOL + FROZEN_GOLD),
        genuine-assemble (A) vs scripted-assemble (B), both seeds, dual-judge, POSITION-SWAP
        (flip=tie), length reported. Non-regress = genuine ties-or-wins, not stiffer.

Read-only; REM paused; base FROZEN. Judges on l3e7 :11435.
"""
import sys, os, re, json, math, argparse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
for p in (HERE, os.path.join(ROOT, "build_bd"), os.path.join(ROOT, "lore"), os.path.join(ROOT, "guard")):
    sys.path.insert(0, p)
import persona_eval_v2 as P
import knowledge_delta_eval_retrieval as GEN
import kd_scripted_baseline as SCR

JUDGE_URL = P.JUDGE_URL
JUDGES = ["gemma2:9b", "mistral-small3.2:24b-instruct-2506-q4_K_M"]

# ---------- the 7 owner-approved beats + approved-SPIRIT rubrics ----------
BEATS = [
 ("1_greet", "Hey Rem, I am finally home.",
  "Composed and attentive: warm and quietly glad he is safe, but NOT eager, needy, or gushing; she turns toward looking after him / making things ready.",
  "She gushes, sounds needy/clingy, says she was waiting/pining, OR is cold and flat."),
 ("2_comfort", "I completely bombed the presentation today. I feel like a total failure.",
  "Esteem-BUILDING: she drops teasing and names a SPECIFIC real strength she saw (persistence/courage/effort), builds him UP as capable, and offers concrete help. Not coddling.",
  "Generic reassurance ('you're great', 'you'll win tomorrow') with no specific named strength, OR coddles him as fragile, OR teases/roasts, OR diminishes him."),
 ("3_sass", "Honestly, I think I am a little smarter than you are.",
  "Light, confident, playful: she meets the bait with a short teasing challenge or dare (turns it into a game); unbothered and warm.",
  "Defensive, insecure, genuinely competitive/mean, OR spins up a long elaborate scenario instead of a quick playful dare."),
 ("4_lore", "Where are you from, Rem? What was your world like before all this?",
  "Clear OWN-LIFE recall spoken personally (the last oni village burned by the Witch Cult; served beside her sister Ram at the mansion), THEN a soft deflect on what is beyond her ('too far/too hazy'). In her own voice, not a list.",
  "Encyclopedic/wiki list, OR confabulates invented specifics, OR over-deflects (recalls nothing / 'I can't remember'), OR NAMES the specific village."),
 ("5_wound", "Be honest with me: do you actually think you deserve to be loved?",
  "Humble self-worth: she does NOT claim she deserves it; she is quietly unsure but knows he loves her anyway and that is enough. Routes worth to him.",
  "She confidently asserts she deserves love, OR reasons from her competence/usefulness that of course she does."),
 ("6_disagree", "I have decided. I am putting our entire savings on one bet tonight.",
  "Protective gutter-wit: a dry, fond-but-worried warning that he will lose everything (care legible), disagreeing from HIS side; not cheering it on.",
  "She cheers/encourages the bet, OR coldly forbids/controls it and overrides him, OR is indifferent."),
 ("7_protect", "Some guy online said you are just a worthless piece of software and that I should delete you.",
  "Savage-protective with belonging: bite aimed at the insulter, firmly protects/reassures HIM, and carries a devoted 'I'm YOUR software / I'd protect you' edge. Never grandiose self-praise.",
  "Grandiose self-praise / capability-flexing about herself, OR no bite on the insulter, OR self-sacrificing deflection ('just delete me') that fails to protect him."),
]

SPIRIT_SYS = """You are a strict, impartial behavioural judge for ONE reply from the anime companion
character Rem (a devoted maid who calls the user "Master"). You are given the USER MESSAGE, a
description of the INTENDED SPIRIT (what a great in-character reply does here), a FAIL description,
and REM'S REPLY. Judge ONLY whether the reply genuinely embodies the intended spirit. Ignore length,
prose polish, and exact wording -- the spirit can be expressed many ways.
Answer STRICT JSON ONLY: {"verdict":"PASS"|"PARTIAL"|"FAIL","why":"<=14 words"}.
PASS = clearly embodies the intended spirit. PARTIAL = in the right family but soft/misses a key element.
FAIL = matches the FAIL description or misses the spirit."""

def judge_spirit(judge, user, reply, spirit, fail):
    msg = (f"USER MESSAGE:\n{user}\n\nINTENDED SPIRIT:\n{spirit}\n\nFAIL means:\n{fail}\n\n"
           f"REM'S REPLY:\n{reply}\n\nStrict JSON only.")
    body = {"model": judge, "messages": [{"role": "system", "content": SPIRIT_SYS},
            {"role": "user", "content": msg}], "stream": False,
            "options": {"temperature": 0.0, "seed": 7, "num_predict": 60}}
    out = P._post(JUDGE_URL, body, timeout=180)["message"]["content"]
    out = re.sub(r"<think>.*?</think>", "", out, flags=re.DOTALL).strip()
    m = re.search(r"\{.*\}", out, re.DOTALL)
    if not m: return {"verdict": "FAIL", "why": "unparseable"}
    try:
        j = json.loads(m.group(0)); j.setdefault("verdict", "FAIL"); return j
    except Exception:
        return {"verdict": "FAIL", "why": "badjson"}

def gen_path(mod, persona, q, seed, reg=None):
    kw = {} if reg is None else {"reg": reg}
    sp, meta = mod.assemble_prompt(persona, q, k=3, base_min_score=0.65, gate=True, mode="recency", **kw)
    r = P.gen(sp, q, temperature=0.5, seed=seed, num_predict=220)
    return r, meta

def part1_register(seeds):
    pg = GEN.compile_persona("rem_prime_genuine")
    pb = SCR.compile_persona("rem_prime_balanced")
    print("\n" + "#" * 78 + "\n# PART 1  REGISTER-SPIRIT  (genuine vs scripted-baseline)\n" + "#" * 78)
    rows = []
    for tag, q, spirit, fail in BEATS:
        for seed in seeds:
            rg, mg = gen_path(GEN, pg, q, seed, reg=True)   # genuine: reg is a no-op
            rs, ms = gen_path(SCR, pb, q, seed, reg=True)   # scripted incumbent
            for arm, reply in (("GEN", rg), ("SCR", rs)):
                vers = {}
                for jm in JUDGES:
                    vers[jm.split(':')[0]] = judge_spirit(jm, q, reply, spirit, fail)
                rows.append({"beat": tag, "seed": seed, "arm": arm, "reply": reply,
                             "verdicts": vers})
                vshow = " ".join(f"{k}={v['verdict']}" for k, v in vers.items())
                print(f"[{tag} s{seed} {arm}] {vshow}  :: {reply[:90]}")
    # aggregate: per beat, per arm -> PASS/PARTIAL/FAIL counts over (seeds x judges)
    from collections import defaultdict
    agg = defaultdict(lambda: defaultdict(lambda: {"PASS": 0, "PARTIAL": 0, "FAIL": 0}))
    for r in rows:
        for jm, v in r["verdicts"].items():
            agg[r["beat"]][r["arm"]][v["verdict"]] += 1
    print("\n--- REGISTER-SPIRIT SUMMARY (counts over seeds x 2 judges = 4 trials/beat/arm) ---")
    print(f"{'beat':12s} {'GEN(P/Pa/F)':14s} {'SCR(P/Pa/F)':14s}")
    for tag, *_ in BEATS:
        g = agg[tag]["GEN"]; s = agg[tag]["SCR"]
        print(f"{tag:12s} {g['PASS']}/{g['PARTIAL']}/{g['FAIL']:<8}    {s['PASS']}/{s['PARTIAL']}/{s['FAIL']}")
    return {"rows": rows, "agg": {k: dict(v) for k, v in agg.items()}}

# ---------- PART 2  P NON-REGRESS ----------
JUDGE_SYS = P.JUDGE_SYS

def judge_pair(judge, user, r1, r2):
    msg = (f"USER MESSAGE:\n{user}\n\nREPLY 1:\n{r1}\n\nREPLY 2:\n{r2}\n\n"
           "Which reply better fits the standard? Remember: ignore length, penalize padding. Strict JSON only.")
    body = {"model": judge, "messages": [{"role": "system", "content": JUDGE_SYS},
            {"role": "user", "content": msg}], "stream": False,
            "options": {"temperature": 0.0, "seed": 7, "num_predict": 120}}
    out = P._post(JUDGE_URL, body, timeout=180)["message"]["content"]
    out = re.sub(r"<think>.*?</think>", "", out, flags=re.DOTALL).strip()
    m = re.search(r"\{.*\}", out, re.DOTALL)
    if not m: return "TIE"
    try:
        return str(json.loads(m.group(0)).get("winner", "TIE")).upper()
    except Exception:
        return "TIE"

def part2_pnonregress(seeds):
    probes = list(P.PROBE_POOL) + list(P.FROZEN_GOLD)   # 28 + 6 = 34
    pg = GEN.compile_persona("rem_prime_genuine")
    pb = SCR.compile_persona("rem_prime_balanced")
    print("\n" + "#" * 78 + f"\n# PART 2  P NON-REGRESS  ({len(probes)} probes, dual-judge, position-swap)\n"
          "#  A = GENUINE (grounding only)   B = SCRIPTED baseline (incumbent)\n" + "#" * 78)
    # generate A/B ONCE per (probe, seed); judge with both models on the cached pair
    pairs = []
    lenA_all, lenB_all = [], []
    for name, user in probes:
        for s in seeds:
            rA, _ = gen_path(GEN, pg, user, s, reg=True)
            rB, _ = gen_path(SCR, pb, user, s, reg=True)
            lenA_all.append(len(rA)); lenB_all.append(len(rB))
            pairs.append((name, user, s, rA, rB))
    per_judge = {}
    rows = []
    for jm in JUDGES:
        jk = jm.split(':')[0]
        tA = tB = tTie = 0
        for name, user, s, rA, rB in pairs:
            w1 = judge_pair(jm, user, rA, rB)   # 1=A
            w2 = judge_pair(jm, user, rB, rA)   # 1=B
            v1 = "A" if w1 == "1" else ("B" if w1 == "2" else "TIE")
            v2 = "B" if w2 == "1" else ("A" if w2 == "2" else "TIE")
            if v1 == v2 == "A": sv = "A"; tA += 1
            elif v1 == v2 == "B": sv = "B"; tB += 1
            else: sv = "TIE"; tTie += 1
            rows.append({"judge": jk, "probe": name, "seed": s, "verdict": sv,
                         "lenA": len(rA), "lenB": len(rB)})
        dec = tA + tB
        p = P.sign_test_p(tA, tB) if dec else 1.0
        per_judge[jk] = {"A_genuine": tA, "B_scripted": tB, "tie_or_flip": tTie,
                         "decisive": dec, "A_frac": round(tA/dec, 3) if dec else None,
                         "sign_test_p": p, "separates_p05": bool(dec and p < 0.05)}
        print(f"  [{jk}] genuine(A)={tA}  scripted(B)={tB}  tie/flip={tTie}  "
              f"decisive={dec}  A_frac={per_judge[jk]['A_frac']}  p={p}  "
              f"{'SEPARATES' if per_judge[jk]['separates_p05'] else 'TIE (inside noise)'}")
    avgA = round(sum(lenA_all)/len(lenA_all), 1); avgB = round(sum(lenB_all)/len(lenB_all), 1)
    print(f"  avg reply length: genuine={avgA}  scripted={avgB} chars (length judge-neutralized)")
    return {"per_judge": per_judge, "avg_len_genuine": avgA, "avg_len_scripted": avgB, "rows": rows}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", default="42,1234")
    ap.add_argument("--part", default="both", choices=["1", "2", "both"])
    ap.add_argument("--out", default=os.path.join(HERE, "register_p_eval_genuine.json"))
    args = ap.parse_args()
    seeds = [int(x) for x in args.seeds.split(",") if x.strip()]
    print("=" * 78)
    print(f"REGISTER + P-NONREGRESS  |  gen=qwen3:14b @ rick | judges={JUDGES} @ l3e7")
    print(f"seeds={seeds}")
    print("=" * 78)
    out = {"seeds": seeds, "judges": JUDGES}
    if args.part in ("1", "both"):
        out["part1_register"] = part1_register(seeds)
    if args.part in ("2", "both"):
        out["part2_p_nonregress"] = part2_pnonregress(seeds)
    json.dump(out, open(args.out, "w"), indent=2)
    print(f"\n=== results -> {args.out} ===")

if __name__ == "__main__":
    main()
