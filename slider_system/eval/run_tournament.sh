#!/bin/bash
cd ~/work/slider_system/eval
OUT=tournament_out
RS=20260705
echo "TOURNAMENT START $(date)"
for pair in "A_incumbent C_corpus AvC" "A_incumbent B_base_v2 AvB" "B_base_v2 C_corpus BvC"; do
  set -- $pair
  X=$1; Y=$2; TAG=$3
  echo "===== $TAG : $X vs $Y ====="
  python3 persona_eval_v2.py ab ../base/candidates/$X.txt ../base/candidates/$Y.txt \
      --k 12 --seeds 42,1234 --run-seed $RS --gold \
      --out $OUT/$TAG.json 2>&1
  echo "===== DONE $TAG $(date) ====="
done
echo "TOURNAMENT COMPLETE $(date)"
