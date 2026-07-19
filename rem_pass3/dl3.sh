#!/bin/bash
set -u
P=/home/redzeplin/ai-character/services/gptsovits/.venv/bin/python
DL=/home/redzeplin/work/rem_pass3/dl
cd "$DL"
YT="$P -m yt_dlp"

# Pre-seed download archive with ALL 34 pass-1 + pass-2 used video IDs so yt-dlp skips them.
ARCHIVE="$DL/used_archive.txt"
> "$ARCHIVE"
# pass1 (22)
for id in -0kUiAN1cc0 1g74jMAFrHg 1zVh0p6FEdE 3IpUqy-1em0 9sELPTA9vb8 aXa7sp-b7R8 \
          A-XECcDt8II -AzmBiWwE_o CMXHn0oKQlQ ddxKUEN4gds irOiG61fu9w k5XM5Tkewr4 \
          kHus2RaWNU0 NhjcZRC7q3Q NppcwW7_N-U pAlMcqnscbU pnWq-AkkI-U sjWdjun9hR0 \
          spgI3l2uziA uHGzrP_n8q8 v0nZJepAM70 vvYqq-NYlmM; do
  echo "youtube $id" >> "$ARCHIVE"
done
# pass2 (12)
for id in 52LV7AKJ0o8 5HUrpvQ7qp4 5XjMOv28Xxc CsmOxGi3uXc E_51cahT1NY KGW_jLGOWj8 \
          MuH2F8quU4s Uq190rAnG3Y VofThzTwOcM Y1HI2Mb0RxU iq3O6wOURv8 v0dLqUgvutE; do
  echo "youtube $id" >> "$ARCHIVE"
done
echo "Pre-seeded archive with $(wc -l < "$ARCHIVE") banned IDs"

# NEW pass-3 queries: FRESH material — full-episode rips, S2 Rem scenes, OVA/movie dub,
# longer Rem-focused uploads not yet used.
declare -a QUERIES=(
  "ytsearch8:Re:Zero full episode English dub Rem"
  "ytsearch6:Re:Zero season 2 Rem English dub full scene"
  "ytsearch6:Re:Zero OVA Memory Snow Rem English dub"
  "ytsearch5:Re:Zero movie Bond of Ice Rem English dub"
  "ytsearch6:Rem confession scene English dub Re:Zero"
  "ytsearch6:Rem best moments English dub compilation"
  "ytsearch5:Re:Zero Rem wake up Subaru English dub"
  "ytsearch5:Rem maid scene English dub Re:Zero episode"
  "ytsearch5:Re:Zero Rem and Ram sisters English dub"
  "ytsearch6:Rem English dub all scenes episode"
  "ytsearch5:Re:Zero Director's Cut Rem English dub episode"
  "ytsearch5:Rem English voice lines Re:Zero dub"
)

i=0
for q in "${QUERIES[@]}"; do
  echo "=== QUERY: $q ==="
  $YT -x --audio-format wav --audio-quality 0 \
      --no-playlist --match-filter "duration < 2400 & duration > 20" \
      --download-archive "$ARCHIVE" \
      --retries 3 --ignore-errors --no-warnings \
      -o "$DL/src_${i}_%(id)s.%(ext)s" \
      "$q" 2>&1 | grep -Ei "destination|already|has already|download|error|ERROR|skip" | head -60
  i=$((i+1))
done
echo "=== DONE DL ==="
ls -la "$DL"/*.wav 2>/dev/null | wc -l
du -sh "$DL"
