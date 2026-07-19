#!/bin/bash
set -u
P=/home/redzeplin/ai-character/services/gptsovits/.venv/bin/python
DL=/home/redzeplin/work/rem_pass3/dl
cd "$DL"
YT="$P -m yt_dlp"
ARCHIVE="$DL/used_archive.txt"   # reuse existing archive (already has 34 banned + 7 just-grabbed)
echo "Archive currently has $(wc -l < "$ARCHIVE") entries"

# Round B: allow longer rips (full episodes / OVA / movie up to ~70min) that the
# 40-min cap in round A excluded. Cap at 4200s and floor 60s to skip tiny clips.
declare -a QUERIES=(
  "ytsearch8:Re:Zero episode English dub full Rem"
  "ytsearch5:Re:Zero season 2 episode English dub full"
  "ytsearch5:Re:Zero OVA Memory Snow English dub full"
  "ytsearch5:Re:Zero Bond of Ice English dub full movie"
  "ytsearch6:Re:Zero Rem green screen English dub"
  "ytsearch5:Re:Zero episode 18 English dub Rem"
)
i=20
for q in "${QUERIES[@]}"; do
  echo "=== QUERY: $q ==="
  $YT -x --audio-format wav --audio-quality 0 \
      --no-playlist --match-filter "duration < 4200 & duration > 60" \
      --download-archive "$ARCHIVE" \
      --retries 3 --ignore-errors --no-warnings \
      -o "$DL/src_${i}_%(id)s.%(ext)s" \
      "$q" 2>&1 | grep -Ei "destination|already|has already|does not pass|error|ERROR" | head -60
  i=$((i+1))
done
echo "=== DONE DL B ==="
ls -la "$DL"/*.wav 2>/dev/null | wc -l
du -sh "$DL"
