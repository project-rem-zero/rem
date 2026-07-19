#!/bin/bash
set -u
BASE="https://archive.org/download/re-zero-english-dub-season-1-all-episodes"
DL=/home/redzeplin/work/rem_pass5/dl
cd "$DL"
for ep in 4 5 6 7 8 9 10 11; do
  fn="ReZeroEnglishDubSeason1Episode${ep}.mp4"
  if [ -f "$fn" ]; then echo "SKIP exists $fn"; continue; fi
  echo "=== DL ep$ep ==="
  wget -q --show-progress -U "Mozilla/5.0" -O "$fn" "$BASE/$fn" 2>&1 | tail -1
  ls -la "$fn" 2>/dev/null
done
echo "=== DONE DL ==="
ls -la "$DL"/*.mp4 2>/dev/null
du -sh "$DL"
