#!/usr/bin/env python3
"""panel_judge.py JUDGE_MODEL A.txt B.txt OUT.json -- head-to-head persona A/B with a
chosen judge model (position-swapped, gold audit). Wrapper over persona_eval_v2 that swaps
the judge so we can run BOTH the gemma2 (Google) and a 3rd-family (Mistral) frontier judge."""
import sys, persona_eval_v2 as P
judge = sys.argv[1]; A = sys.argv[2]; B = sys.argv[3]; OUT = sys.argv[4]
P.JUDGE_MODEL = judge
print(f"[panel] judge overridden -> {P.JUDGE_MODEL}")
sys.argv = ["persona_eval_v2","ab",A,B,"--k","12","--seeds","42,1234","--run-seed","20260705","--gold","--out",OUT]
P.main()
