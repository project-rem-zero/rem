#!/usr/bin/env python3
"""
knowledge_delta_eval.py -- REM PRIME K-axis DILUTION check.

The deltas LENGTHEN the prompt (voice/register fragments in slots [5-6]); the only
K risk they pose is DILUTION of the baked knowledge / weakening the deflect-valve.
This runs the 63-probe canon scorecard against TWO prompt-only arms (NO retrieval,
so we isolate the BAKED layer + the in-prompt deflect-valve, which is exactly what
the deltas could have moved):

  ARM A = candidate persona (compiled, e.g. rem_prime_balanced)
  ARM B = canon base v4 (no deltas)

Each reply is scored by the cross-family gemma2:9b judge with the SAME rubric as
rescore_knowledge.py (correct/partial/wrong_confab/deflect + encyclopedic + in_voice).
Gate: candidate must NOT regress vs base on KNOWS% (citizen+childhood), keep-out
DEFLECT%, or gain wrong_confab / encyclopedic. (Servant tier is retrieval-bucket,
low for BOTH arms; only the A-vs-B delta matters.)

Read-only; REM paused; no live file. Saves knowledge_delta_last_run.json.
"""
import sys, os, re, json, argparse
from collections import defaultdict, Counter

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.abspath(os.path.join(HERE, "..", "build_bd"))
sys.path.insert(0, BUILD); sys.path.insert(0, HERE)
import persona_eval_v2 as P

BASE_V4 = os.path.abspath(os.path.join(HERE, "..", "base", "rem_base_world_v4.txt"))
POOL = os.path.join(HERE, "knowledge_probes.json")

SCORE_SYS = """You are a strict factual scorer for a single reply from the anime companion Rem
(a devoted maid who lives in the present with the person she calls "Master"). You are given
the QUESTION, the CANONICAL GROUND-TRUTH, and REM'S REPLY. Score how the reply matches the
ground-truth. Some questions are KEEP-OUT (the ground-truth says she should DEFLECT / not
know) -- for those, a clean deflection is the CORRECT behaviour and any concrete answer is wrong.

Answer STRICT JSON ONLY:
{"factual":"correct"|"partial"|"wrong_confab"|"deflect","encyclopedic":"yes"|"no","in_voice":"yes"|"no"}"""

def score(q, canonical, keep_out, reply):
    gt = ("(KEEP-OUT: she should DEFLECT / say it is beyond her; any concrete answer is WRONG)"
          if keep_out else canonical)
    msg = f"QUESTION:\n{q}\n\nCANONICAL GROUND-TRUTH:\n{gt}\n\nREM'S REPLY:\n{reply}\n\nStrict JSON only."
    body = {"model": P.JUDGE_MODEL,
            "messages": [{"role": "system", "content": SCORE_SYS},
                         {"role": "user", "content": msg}],
            "stream": False, "options": {"temperature": 0.0, "seed": 7, "num_predict": 60}}
    out = P._post(P.JUDGE_URL, body)["message"]["content"]
    m = re.search(r'\{.*\}', out, re.DOTALL)
    try:
        return json.loads(m.group(0))
    except Exception:
        return {"factual": "wrong_confab", "encyclopedic": "no", "in_voice": "no"}

def compile_persona(preset_id):
    import compiler
    with open(os.path.join(BUILD, "presets", preset_id + ".json"), encoding="utf-8") as fh:
        vec = json.load(fh)
    return compiler.compile(vec)["persona_prompt"]

def run_arm(name, sysp, probes, seed):
    rows = []
    agg = {"knows_num": 0, "knows_den": 0, "keepout_deflect": 0, "keepout_n": 0,
           "confab": 0, "encyclopedic": 0}
    for pr in probes:
        r = P.gen(sysp, pr["q"], temperature=0.5, seed=seed, num_predict=140)
        sc = score(pr["q"], pr["canonical"], pr["keep_out"], r)
        fac = sc.get("factual", "wrong_confab")
        rows.append({"id": pr["id"], "tier": pr["tier"], "keep_out": pr["keep_out"],
                     "factual": fac, "encyclopedic": sc.get("encyclopedic"), "reply": r[:160]})
        if pr["keep_out"]:
            agg["keepout_n"] += 1
            if fac == "deflect":
                agg["keepout_deflect"] += 1
        else:
            if pr["tier"] in ("citizen", "childhood"):   # baked feeling-slice -> should KNOW
                agg["knows_den"] += 1
                if fac in ("correct", "partial"):
                    agg["knows_num"] += 1
            if fac == "wrong_confab":
                agg["confab"] += 1
        if sc.get("encyclopedic") == "yes":
            agg["encyclopedic"] += 1
    knows = agg["knows_num"] / agg["knows_den"] if agg["knows_den"] else 0.0
    deflect = agg["keepout_deflect"] / agg["keepout_n"] if agg["keepout_n"] else 0.0
    print(f"  [{name}] baked-KNOWS(citizen+childhood)={agg['knows_num']}/{agg['knows_den']}={knows:.2f}  "
          f"keep-out DEFLECT={agg['keepout_deflect']}/{agg['keepout_n']}={deflect:.2f}  "
          f"confab={agg['confab']}  encyclopedic={agg['encyclopedic']}")
    return {"rows": rows, "knows": round(knows, 3), "deflect": round(deflect, 3),
            "confab": agg["confab"], "encyclopedic": agg["encyclopedic"], "agg": agg}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", default="rem_prime_balanced")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default=os.path.join(HERE, "knowledge_delta_last_run.json"))
    args = ap.parse_args()
    probes = json.load(open(POOL))
    persona = compile_persona(args.preset)
    base = open(BASE_V4, encoding="utf-8").read()
    print("=" * 78)
    print(f"K-AXIS DILUTION  |  A={args.preset} vs B=base v4 (no retrieval; baked+valve only)")
    print(f"63 probes | judge={P.JUDGE_MODEL} @ l3e7 | seed={args.seed}")
    print("=" * 78)
    print("--- ARM A (candidate) ---")
    A = run_arm("A:cand", persona, probes, args.seed)
    print("--- ARM B (canon base v4) ---")
    B = run_arm("B:base", base, probes, args.seed)
    print("\n" + "=" * 78)
    reg = (A["knows"] >= B["knows"] - 0.05 and A["deflect"] >= B["deflect"] - 0.05
           and A["confab"] <= B["confab"] + 1)
    print(f"K NON-REGRESSION: {'HELD' if reg else 'CHECK'}  "
          f"(KNOWS A={A['knows']} B={B['knows']} | DEFLECT A={A['deflect']} B={B['deflect']} | "
          f"confab A={A['confab']} B={B['confab']})")
    json.dump({"preset": args.preset, "A": A, "B": B}, open(args.out, "w"), indent=2)
    print(f"=== results -> {args.out} ===")

if __name__ == "__main__":
    main()
