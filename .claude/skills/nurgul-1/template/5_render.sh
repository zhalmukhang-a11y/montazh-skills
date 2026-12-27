#!/bin/bash
# bash 5_render.sh A [B C] — ролики строго по очереди, каждый в 4 части; результат в <репозиторий>/output/
set -e
OUT=$(git rev-parse --show-toplevel)/output; mkdir -p "$OUT"
for k in "$@"; do
 name=$(python3 -c "import json;print(json.load(open('plan.json'))['reels']['$k']['name'])")
 n=$(python3 -c "import json;print(round((json.load(open('cuts.json'))['$k']['dur']+3.6)*30))"); q=$(( (n+3)/4 ))
 (cd eng && node render.mjs $k sfx); : > l_$k.txt; pids=
 for i in 0 1 2 3; do a=$((i*q)); b=$(( (i+1)*q < n ? (i+1)*q : n )); (cd eng && exec node render.mjs $k full $a $b) > rp_${k}_$a.log 2>&1 & pids="$pids $!"; echo "file vid_${k}_$a.mp4" >> l_$k.txt; done
 for p in $pids; do wait $p; done
 ffmpeg -v error -y -f concat -safe 0 -i l_$k.txt -c copy vid_$k.mp4
 [ "$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 vid_$k.mp4)" = "$n" ] || { echo "Кадров не $n — смотри rp_$k_*.log"; exit 1; }
 python3 mux.py $k master_$k.mp4   # 4K-мастер
 ffmpeg -v error -y -i master_$k.mp4 -vf scale=1080:1920:flags=lanczos -c:v libx264 -preset medium -crf 16 -maxrate 13M -bufsize 20M -pix_fmt yuv420p -c:a copy -movflags +faststart "$OUT/$name.mp4"
 [ -z "$UHD" ] || ffmpeg -v error -y -i master_$k.mp4 -vf scale=4320:7680:flags=lanczos -c:v libx265 -preset veryfast -crf 20 -maxrate 13500k -bufsize 27000k -tag:v hvc1 -pix_fmt yuv420p -x265-params log-level=error -c:a copy -movflags +faststart "$OUT/${name}_8K.mp4"
 echo "OK $k $OUT/$name.mp4 $(du -h "$OUT/$name.mp4" | cut -f1)"
done
