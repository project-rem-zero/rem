#!/bin/bash
set -u
P=/home/redzeplin/ai-character/services/gptsovits/.venv/bin/python
DL=/home/redzeplin/work/rem_pass3/dl
VOC=/home/redzeplin/work/rem_pass3/vocals
mkdir -p "$VOC"

# Live 14B LLM ~17GB resident. demucs on GPU only if free > 6GB, else CPU.
FREE=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1 | tr -d ' ')
if [ "$FREE" -gt 6144 ]; then DEV=cuda; else DEV=cpu; fi
echo "Free VRAM=${FREE}MiB -> demucs device=$DEV"

cd /home/redzeplin/work/rem_pass3
n=0
for f in "$DL"/*.wav; do
  [ -e "$f" ] || continue
  n=$((n+1))
  echo "=== [$n] DEMUCS: $(basename "$f") ==="
  $P -m demucs --two-stems=vocals -d "$DEV" --out "$VOC/sep" "$f" 2>&1 | tail -2
done
echo "=== DONE DEMUCS ==="
find "$VOC/sep" -name vocals.wav | wc -l
