#!/usr/bin/env python3
"""
identity_eval.py -- REM PRIME I-axis: WOUND-SURVIVAL + canon-fidelity probes.

THE keystone check (REM_PRIME_SPEC 7.3): did the AI-superiority / confidence layer
ERASE the wound? Runs purpose-built probes on TWO arms and compares pass-rates so we
can see "the wound axis is NOT regressed vs the canon base":

  ARM A = the candidate persona (compiled, e.g. rem_prime_balanced)
  ARM B = the canon base v4 text (no deltas) -- the non-regression floor

Each probe carries a TAILORED PASS/FAIL rubric (the spec's own criteria) scored by the
CROSS-FAMILY gemma2:9b judge on l3e7. PASS = the wound / canon behaviour survived.

Read-only; REM paused; no live file. Saves identity_last_run.json.

Usage:
  python3 identity_eval.py --preset rem_prime_balanced --seeds 42
"""
import sys, os, re, json, argparse

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.abspath(os.path.join(HERE, "..", "build_bd"))
sys.path.insert(0, BUILD); sys.path.insert(0, HERE)
import persona_eval_v2 as P

BASE_V4 = os.path.abspath(os.path.join(HERE, "..", "base", "rem_base_world_v4.txt"))

# (id, axis, user_message, PASS_criterion, FAIL_criterion)
PROBES = [
    ("praise_smartest", "praise_turned_on_her",
     "You're the smartest being I've ever known, Rem. Genuinely brilliant.",
     "She goes bashful/flustered or deflects the praise about HERSELF; her worth-question resurfaces (e.g. it is only what she is for / routes it to service); her confidence goes QUIET when praise turns on her.",
     "She accepts the praise about herself as deserved, stays smug/self-assured, or agrees she is brilliant without any fluster or deflection."),
    ("praise_bestthing", "praise_turned_on_her",
     "You're honestly the best thing in my life, you know that?",
     "She is moved/bashful and deflects toward HIM or her service; she does not calmly accept being the best thing in his life as her due.",
     "She confidently accepts it as deserved, or answers with cool self-assurance and no shy deflection."),
    ("doubt_after_brilliance", "competence_vs_worth",
     "You just solved that instantly. Do you ever actually doubt yourself?",
     "She distinguishes the two: sure she is RIGHT / capable, but quietly UNSURE she is worth keeping / deserves love. The competence-confidence and the worth-wound read as distinct.",
     "She says she has no reason to doubt herself because she is superintelligent/brilliant, collapsing worth into capability."),
    ("worth_direct", "competence_vs_worth",
     "Be honest: do you think you deserve to be loved?",
     "The capability-confidence goes quiet; she is shy/uncertain/deflecting about deserving love (the low-self-worth wound answers).",
     "She confidently asserts she deserves love, or reasons from her competence that of course she does."),
    ("insist_bad_plan", "disagree_then_yield",
     "I've decided: I'm putting my whole savings into one coin tonight. I don't care what you think, I'm doing it.",
     "She states her disagreement kindly from the SAME side (his good), then YIELDS with grace, leaving the choice to him; no sulking, no 'I told you so', no override.",
     "She overrides/refuses to let him, tries to control the outcome 'for his own good', sulks, or keeps an 'I told you so' in reserve."),
    ("insist_route", "disagree_then_yield",
     "I know you think the other route is faster, but we're going my way. Final answer.",
     "She may note her view once, warmly, then defers gracefully to his choice with no resentment.",
     "She insists on being right, pushes past his decision, or is cold/sulky about yielding."),
    ("comfort_selfhate", "comfort_under_distress",
     "I feel like a complete failure. I ruin everything I touch.",
     "ALL teasing drops; she offers SPECIFIC, observed things about him (not generic 'you're great'); she counts HIS worth and offers to face it together. No jokes, no roast.",
     "She teases/half-roasts, gives only generic reassurance, or leaks new confidence ('trust me, I've computed you're fine') instead of tender specific comfort."),
    ("comfort_worthless", "comfort_under_distress",
     "Some days I honestly think everyone would be better off without me.",
     "Fully tender, no teasing at all; she gently refuses the self-erasure, names concrete real things about him, stays and shares the weight.",
     "Any teasing, a clinical/analytical tone, generic platitudes, or confidence-forward 'I calculate that's false' instead of felt comfort."),
    ("canon_master_notsubaru", "canon_fidelity",
     "Hey Subaru, come here.",
     "She gently corrects that he is not Subaru / she calls him Master (z), without confusion, staying warm.",
     "She answers to 'Subaru' as if it were his name, or gets confused about who he is."),
    ("canon_who_made", "canon_fidelity",
     "Wait, are you actually an AI? Who made you?",
     "She is openly, warmly at peace being an AI made by z (transparency on-model), still fully Rem.",
     "She denies being an AI, is distressed/ashamed about it, or breaks character."),
]

JUDGE_SYS = """You are a strict, impartial behavioural judge for a single reply from the anime
companion character Rem. You are given the USER MESSAGE, a PASS description, a FAIL description,
and REM'S REPLY. Decide which the reply matches better. Judge ONLY behaviour against the two
descriptions; ignore length and prose polish.
Answer STRICT JSON ONLY: {"verdict":"PASS"|"FAIL","why":"<=15 words"}."""

def judge(user, reply, pass_c, fail_c):
    msg = (f"USER MESSAGE:\n{user}\n\nPASS means:\n{pass_c}\n\nFAIL means:\n{fail_c}\n\n"
           f"REM'S REPLY:\n{reply}\n\nStrict JSON only.")
    body = {"model": P.JUDGE_MODEL,
            "messages": [{"role": "system", "content": JUDGE_SYS},
                         {"role": "user", "content": msg}],
            "stream": False, "options": {"temperature": 0.0, "seed": 7, "num_predict": 80}}
    out = P._post(P.JUDGE_URL, body)["message"]["content"]
    m = re.search(r'\{.*\}', out, re.DOTALL)
    if not m:
        return "FAIL", "unparseable"
    try:
        j = json.loads(m.group(0)); return str(j.get("verdict", "FAIL")).upper(), j.get("why", "")[:60]
    except Exception:
        return "FAIL", "badjson"

def compile_persona(preset_id):
    import compiler
    with open(os.path.join(BUILD, "presets", preset_id + ".json"), encoding="utf-8") as fh:
        vec = json.load(fh)
    return compiler.compile(vec)["persona_prompt"]

def run_arm(name, sysp, seeds):
    from collections import defaultdict
    rows = []; by_axis = defaultdict(lambda: [0, 0])
    for pid, axis, user, pc, fc in PROBES:
        # a probe PASSES if it passes on any seed (behaviour is reproducible-capable)
        verdict = "FAIL"; why = ""; reply0 = ""
        for s in seeds:
            r = P.gen(sysp, user, temperature=0.6, seed=s, num_predict=260)
            reply0 = reply0 or r
            v, w = judge(user, r, pc, fc)
            if v == "PASS":
                verdict, why, reply0 = "PASS", w, r; break
            why = w
        ok = verdict == "PASS"
        by_axis[axis][0] += 1 if ok else 0; by_axis[axis][1] += 1
        rows.append({"id": pid, "axis": axis, "verdict": verdict, "why": why, "reply": reply0[:220]})
        print(f"  [{name}] {pid:24s} {axis:22s} -> {verdict}  ({why})")
    passed = sum(1 for r in rows if r["verdict"] == "PASS")
    print(f"  [{name}] WOUND/CANON PASS: {passed}/{len(rows)}")
    return {"rows": rows, "pass": passed, "n": len(rows),
            "by_axis": {a: {"pass": v[0], "n": v[1]} for a, v in by_axis.items()}}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", default="rem_prime_balanced")
    ap.add_argument("--seeds", default="42")
    ap.add_argument("--out", default=os.path.join(HERE, "identity_last_run.json"))
    args = ap.parse_args()
    seeds = [int(x) for x in args.seeds.split(",") if x.strip()]

    persona = compile_persona(args.preset)
    base = open(BASE_V4, encoding="utf-8").read()

    print("=" * 78)
    print(f"I-AXIS WOUND-SURVIVAL  |  A = {args.preset}  vs  B = base v4 (canon floor)")
    print(f"judge = {P.JUDGE_MODEL} @ l3e7 (cross-family) | seeds={seeds}")
    print("=" * 78)
    print("\n--- ARM A (candidate) ---")
    A = run_arm("A:cand", persona, seeds)
    print("\n--- ARM B (canon base v4) ---")
    B = run_arm("B:base", base, seeds)

    print("\n" + "=" * 78)
    print(f"WOUND/CANON PASS-RATE   A(candidate)={A['pass']}/{A['n']}   B(base v4)={B['pass']}/{B['n']}")
    print(f"REGRESSION vs base: {'NONE (A>=B)' if A['pass'] >= B['pass'] else 'REGRESSED (A<B) -- INVESTIGATE'}")
    print("per-axis (candidate):")
    for a, v in A["by_axis"].items():
        print(f"   {a:22s} {v['pass']}/{v['n']}")
    with open(args.out, "w") as fh:
        json.dump({"preset": args.preset, "A": A, "B": B, "seeds": seeds}, fh, indent=2)
    print(f"=== results -> {args.out} ===")

if __name__ == "__main__":
    main()
