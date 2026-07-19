#!/bin/bash
set -u
P=/home/redzeplin/ai-character/services/gptsovits/.venv/bin/python
DL=/home/redzeplin/work/rem_pass4/dl
cd "$DL"
YT="$P -m yt_dlp"

# Combined download archive = ALL 52 previously-used video IDs (pass1 22 + pass2 12 + pass3 18).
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
# pass3 (18)
for id in AySzL12m35w BQrwAJ0O_dg BwNdbG3Q_cE DSTtb149Xiw Fiutyx3YBJQ T_R-o16Qkr8 \
          U49R3Gqx8lw U7POagbB0D0 Z9LDImfYY44 aVN8nOsRZdo apGqAAUH2aU bdPUNfDfd44 \
          fV3Fu5csdcA fVzQTNXTcpk hdL2HjCNsc4 od-e1Z3sPCE ogI3EyXclzk x2TkEePukIQ; do
  echo "youtube $id" >> "$ARCHIVE"
done
echo "Combined archive seeded with $(sort -u "$ARCHIVE" | wc -l) unique banned IDs"
sort -u "$ARCHIVE" -o "$ARCHIVE"

# PASS-4 queries: FULL EPISODES / OVA / MOVIE / Director's Cut English dub rips.
# Short-clip space is exhausted; mine long-form multi-speaker sources (demucs + strict
# 0.82 speaker match will isolate Rem). Duration cap raised to ~70 min (4200s).
declare -a QUERIES=(
  "ytsearch6:Re:Zero full episode English dub"
  "ytsearch5:Re:Zero Starting Life in Another World English dub full episode"
  "ytsearch5:Re:Zero Director's Cut English dub full episode"
  "ytsearch5:Re:Zero season 2 full episode English dub"
  "ytsearch4:Re:Zero OVA Memory Snow English dub full"
  "ytsearch4:Re:Zero Bond of Ice movie English dub full"
  "ytsearch5:Re:Zero episode 18 English dub"
  "ytsearch5:Re:Zero episode 21 English dub full"
  "ytsearch4:Re:Zero Rem arc full episode English dub"
  "ytsearch4:Re:Zero blu ray English dub episode"
  "ytsearch4:Re:Zero white whale arc English dub full episode"
  "ytsearch4:Re:Zero sloth witch cult arc English dub full episode"
)

i=0
for q in "${QUERIES[@]}"; do
  echo "=== QUERY: $q ==="
  $YT -x --audio-format wav --audio-quality 0 \
      --no-playlist --match-filter "duration < 4200 & duration > 300" \
      --download-archive "$ARCHIVE" \
      --retries 3 --ignore-errors --no-warnings \
      -o "$DL/src_${i}_%(id)s.%(ext)s" \
      "$q" 2>&1 | grep -Ei "destination|already|has already|download|error|ERROR|skip" | head -60
  i=$((i+1))
done
echo "=== DONE DL ==="
ls -la "$DL"/*.wav 2>/dev/null | wc -l
du -sh "$DL"
