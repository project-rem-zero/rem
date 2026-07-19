#!/usr/bin/env python3
"""
eval_ab_brevity.py -- parametrized, STRICT A/B for the brevity recompiles.
Reuses eval_ab.chat/judge/PROBES verbatim (same qwen3:14b on rick, same judge,
same rubric). Differences vs eval_ab.py:
  * A = an arbitrary candidate staged_out/<name>.txt (not hardcoded rem_prime)
  * 2 generation seeds (position-bias + sampling-noise controlled)
  * STRICT scoring: a probe counts as a CLEAN WIN only if the SAME side wins in
    BOTH orderings AND in BOTH seeds. Any position-bias split or tie => contested
    (NOT a win). This is deliberately harsher than eval_ab.py's aw>bw rule.
Read-only wrt the live stack (only /api/chat). B baseline = rem-persona-LIVE-conf.txt.
"""
import sys, json
sys.path.insert(0, "/home/redzeplin/work/slider_system/go_live")
import eval_ab as E

GEN_SEEDS = [42, 1234]

def norm(j, one_is_A):
    w = str(j.get("winner", "TIE")).upper()
    if w == "1": return "A" if one_is_A else "B"
    if w == "2": return "B" if one_is_A else "A"
    return "TIE"

def run(cand_name):
    CAND = open(f"/home/redzeplin/work/slider_system/build/staged_out/{cand_name}.txt", encoding="utf-8").read()
    print(f"\n########## CANDIDATE A = {cand_name} (brevity)   vs   B = current-live ##########")
    clean_A = clean_B = contested = 0
    transcript = {}
    for name, user in E.PROBES:
        seed_verdicts = []
        for s in GEN_SEEDS:
            ra = E.chat(CAND, user, seed=s)
            rb = E.chat(E.LIVE, user, seed=s)
            j1 = E.judge(user, ra, rb)   # 1=A,2=B
            j2 = E.judge(user, rb, ra)   # 1=B,2=A
            v1 = norm(j1, True); v2 = norm(j2, False)
            if v1 == v2 == "A":   sv = "A"
            elif v1 == v2 == "B": sv = "B"
            else:                 sv = "SPLIT"
            seed_verdicts.append(sv)
            transcript.setdefault(name, {})[s] = {
                "A": ra, "B": rb, "order1": v1, "order2": v2, "seed_verdict": sv,
                "reason1": j1.get("reason","")[:90], "reason2": j2.get("reason","")[:90]}
            print(f"  [{name} seed={s}] order1={v1} order2={v2} -> {sv}")
        if all(v == "A" for v in seed_verdicts):   probe = "A(clean win)"; clean_A += 1
        elif all(v == "B" for v in seed_verdicts): probe = "B(clean win)"; clean_B += 1
        else:                                      probe = "contested";   contested += 1
        print(f"  ### {name:13s} seeds={seed_verdicts} => {probe}")
    print(f"\n  ===== STRICT SCOREBOARD  {cand_name} vs current-live =====")
    print(f"  CLEAN WINS: A({cand_name})={clean_A}  B(live)={clean_B}  contested={contested}  (of {len(E.PROBES)})")
    if clean_A > clean_B: v = f"{cand_name} (A) ahead on clean wins"
    elif clean_B > clean_A: v = "current-live (B) ahead on clean wins"
    else: v = "no clean-win margin"
    print(f"  VERDICT: {v}")
    return {"candidate": cand_name, "clean_A": clean_A, "clean_B": clean_B,
            "contested": contested, "transcript": transcript}

if __name__ == "__main__":
    cands = sys.argv[1:] or ["extra_sassy", "rem_sharp"]
    allres = [run(c) for c in cands]
    with open("/home/redzeplin/work/slider_system/go_live/brevity_ab_results.json", "w") as fh:
        json.dump(allres, fh, indent=2)
    print("\n=== DONE. results -> go_live/brevity_ab_results.json ===")
