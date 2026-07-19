#!/bin/bash
cd ~/ai-character/services/gptsovits
PY=~/ai-character/services/gptsovits/.venv/bin/python
export PYTHONPATH="$PWD:$PWD/GPT_SoVITS:$PWD/tools"
export CUDA_VISIBLE_DEVICES=0
LOG=~/work/rem_bd1v2/train.log
: > $LOG
echo "===== S2 (SoVITS) TRAIN start [v2 base] $(date) =====" >>$LOG
$PY GPT_SoVITS/s2_train.py --config logs/rem_bd1v2/config.json >>$LOG 2>&1
echo "S2_EXIT=$?" >>$LOG
echo "===== S1 (GPT) TRAIN start [v2 base] $(date) =====" >>$LOG
$PY GPT_SoVITS/s1_train.py --config_file logs/rem_bd1v2/tmp_s1.yaml >>$LOG 2>&1
echo "S1_EXIT=$?" >>$LOG
echo "===== TRAIN ALL DONE $(date) =====" >>$LOG
