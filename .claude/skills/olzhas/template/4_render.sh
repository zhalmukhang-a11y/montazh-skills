#!/bin/bash
# bash 4_render.sh <файл-аты>  -> ../../output/<файл-аты>.mp4   (≈ 2–4 мин, 30–60 с ролик)
set -e
O=../../output/$1.mp4; python3 scenes.py; python3 mix.py
N=$(grep -oE 'data-frames="[0-9]+' video.html | grep -oE '[0-9]+'); rm -f frames/f*.jpg
for k in 0 1 2 3; do node shard.mjs $k 4 $N & done; wait
[ $(ls frames/f*.jpg | wc -l) = $N ] || { echo "Кадр жетіспейді"; exit 1; }
ffmpeg -v error -y -framerate 30 -i frames/f%05d.jpg -i media/mix.wav -af "acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,loudnorm=I=-15:TP=-1.5:LRA=7,aresample=48000" -c:v libx264 -preset fast -crf 19 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest $O
ls -la $O; ffprobe -v error -show_entries format=duration -of csv=p=0 $O; ffmpeg -i $O -af loudnorm=print_format=summary -f null - 2>&1 | grep -E "Input (Int|True)"
