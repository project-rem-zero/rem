#!/usr/bin/env bash
set -e
cd ~/work/voice_expr_exp/montage
CUR=/home/redzeplin/work/voice_expr_exp/out/current
IDX=/home/redzeplin/work/voice_expr_exp/out/indextts2
CB=/home/redzeplin/work/voice_expr_exp/out/chatterbox/med
norm(){ ffmpeg -y -i "$1" -t 8 -ac 1 -ar 24000 -af "loudnorm=I=-16:TP=-1.5:LRA=11" "$2" 2>/dev/null; }
rm -f seg_*.wav list.txt sil.wav
ffmpeg -y -f lavfi -i anullsrc=r=24000:cl=mono -t 0.4 sil.wav 2>/dev/null
i=0
for line in fixed roast soft; do
  for src in "$CUR/$line.wav" "$IDX/$line.wav" "$CB/$line.wav"; do
    p=$(printf "seg_%02d.wav" "$i")
    norm "$src" "$p"
    printf "file '%s/%s'\n" "$PWD" "$p" >> list.txt
    printf "file '%s/sil.wav'\n" "$PWD" >> list.txt
    i=$((i+1))
  done
done
ffmpeg -y -f concat -safe 0 -i list.txt -ac 1 -ar 24000 -b:a 48k rem_expressive_models.mp3 2>/dev/null
