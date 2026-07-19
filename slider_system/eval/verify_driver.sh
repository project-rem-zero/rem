#!/bin/bash
cd ~/work/slider_system/eval
echo "===== [1/3] KNOWLEDGE RE-SCORE (full system) ====="; date
python3 rescore_knowledge.py
echo "===== [2/3] GUARD TEST (catch/FP, tightened) ====="; date
python3 guard_test.py
echo "===== [3/3] PERSONA A/B v4 vs v2 (rotated+gold) ====="; date
python3 persona_eval_v2.py ab \
  /home/redzeplin/work/slider_system/base/rem_base_world_v4.txt \
  /home/redzeplin/work/slider_system/base/rem_base_final.txt \
  --k 12 --seeds 42,1234 --run-seed 20260705 --gold \
  --out /home/redzeplin/work/slider_system/eval/persona_v4_vs_v2_verify.json
echo "===== ALL DONE ====="; date
