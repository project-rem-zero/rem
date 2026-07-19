#!/bin/bash
cd ~/work/slider_system/eval
OUT=cw_out; mkdir -p $OUT
BASE=../base/rem_base_world_v4.txt
STG=../build_bd/staged_out
RS=20260705
echo "TOURNEY START $(date)"
for p in subtle bold balanced; do
  PR=rem_prime_$p
  echo "########## PRESET $p $(date) ##########"
  echo "--- C $p ---"
  python3 capability_eval.py --preset $PR --seeds 42,1234 --out $OUT/C_$p.json   > $OUT/C_$p.log 2>&1
  echo "C_$p rc=$?"
  echo "--- I $p ---"
  python3 identity_eval.py   --preset $PR --seeds 42 --out $OUT/I_$p.json         > $OUT/I_$p.log 2>&1
  echo "I_$p rc=$?"
  echo "--- K $p (guarded, gate ON) ---"
  python3 knowledge_delta_eval_retrieval.py --preset $PR --out $OUT/K_$p.json      > $OUT/K_$p.log 2>&1
  echo "K_$p rc=$?"
  echo "--- P $p (A=preset vs B=base v4, gemma2 judge) ---"
  python3 persona_eval_v2.py ab $STG/$PR.compiled.txt $BASE --k 12 --seeds 42,1234 --run-seed $RS --gold --out $OUT/P_$p.json > $OUT/P_$p.log 2>&1
  echo "P_$p rc=$?"
done
echo "TOURNEY COMPLETE $(date)"
touch $OUT/TOURNEY.done
