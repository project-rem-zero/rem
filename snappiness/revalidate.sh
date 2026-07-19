#!/usr/bin/env bash
# Re-run the full snappiness validation after the motion agent applies edits.
# READ-ONLY on Rem live files. Run: bash ~/work/snappiness/revalidate.sh
set -e
PY=~/pw/bin/python3
cd ~/work/snappiness
$PY measure_corpus.py
$PY analyze.py
$PY drilldown.py
$PY plots.py
echo "Re-validation complete. See data/rem_validation.csv (VERDICT column)."
