#!/bin/bash
set -u
P=/home/redzeplin/ai-character/services/gptsovits/.venv/bin/python
DL=/home/redzeplin/work/rem_pass4/dl
VOC=/home/redzeplin/work/rem_pass4/vocals
mkdir -p "$VOC"

# HEAVY ISOLATION: full episodes are multi-speaker + music. demucs strips music/SFX.
# Forced CPU: live 14B LLM (~17-20GB) is resident on the 4090; must NOT OOM it.
DEV=cpu
echo "demucs device=$DEV (forced CPU to protect resident LLM)"

cd /home/redzeplin/work/rem_pass4
n=0
for f in "$DL"/*.wav; do
  [ -e "$f" ] || continue
  n=$((n+1))
  echo "=== [$n] DEMUCS: $(basename "$f") ($(du -h "$f" | cut -f1)) ==="
  $P -m demucs --two-stems=vocals -d "$DEV" --out "$VOC/sep" "$f" 2>&1 | tail -2
  # Free disk early: delete the source wav once its vocal stem exists.
  base=$(basename "$f" .wav)
  if find "$VOC/sep" -path "*/$base/vocals.wav" | grep -q .; then
    rm -f "$f"
    echo "  removed source $base.wav (stem extracted)"
  fi
done
echo "=== DONE DEMUCS ==="
find "$VOC/sep" -name vocals.wav | wc -l
du -sh "$VOC"
