#!/bin/bash
set -u
P=/home/redzeplin/ai-character/services/gptsovits/.venv/bin/python
DL=/home/redzeplin/work/rem_pass5/dl
WAV=/home/redzeplin/work/rem_pass5/wav
VOC=/home/redzeplin/work/rem_pass5/vocals
mkdir -p "$WAV" "$VOC"

# Step 1: ffmpeg MP4 -> 16k mono wav
for f in "$DL"/*.mp4; do
  [ -e "$f" ] || continue
  b=$(basename "$f" .mp4)
  out="$WAV/$b.wav"
  if [ -f "$out" ]; then echo "SKIP wav exists $b"; continue; fi
  echo "=== FFMPEG $b ==="
  ffmpeg -y -i "$f" -ac 1 -ar 16000 -vn "$out" 2>&1 | tail -1
done
echo "=== WAVS ==="; ls -la "$WAV"/*.wav 2>/dev/null

# Step 2: demucs two-stems vocals. GPU only if free VRAM > 6GB (live 14B LLM resident).
FREE=$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1 | tr -d ' ')
if [ "$FREE" -gt 6144 ]; then DEV=cuda; else DEV=cpu; fi
echo "Free VRAM=${FREE}MiB -> demucs device=$DEV"

cd /home/redzeplin/work/rem_pass5
n=0
for f in "$WAV"/*.wav; do
  [ -e "$f" ] || continue
  n=$((n+1))
  echo "=== [$n] DEMUCS: $(basename "$f") ==="
  $P -m demucs --two-stems=vocals -d "$DEV" --out "$VOC/sep" "$f" 2>&1 | tail -2
done
echo "=== DONE DEMUCS ==="
find "$VOC/sep" -name vocals.wav | wc -l
find "$VOC/sep" -name vocals.wav
