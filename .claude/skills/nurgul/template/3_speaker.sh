#!/bin/bash
# Ретушь (4 части параллельно) и дорожка спикера: spk_X.mp4 + маска msk_X.mp4
set -e
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 src30.mp4); C=$(python3 -c "import math;print(math.ceil($D*30/4))")
if [ "$(cat chunk.txt 2>/dev/null)" != "$C" ]; then
 rm -f chunk.txt; pids=
 for i in 0 1 2 3; do SS=$(python3 -c "print($i*$C/30)") TT=$(python3 -c "print($C/30)") python3 retouch.py src30.mp4 r$i.mp4 face_landmarker.task > r$i.log 2>&1 & pids="$pids $!"; done
 for p in $pids; do wait $p; done; echo $C > chunk.txt
fi
for k in "$@"; do
 p=; for i in 0 1 2 3; do python3 speaker.py $k $i 4 > sp_${k}_$i.log 2>&1 & p="$p $!"; done; for q in $p; do wait $q; done
 for t in spk msk; do for i in 0 1 2 3; do echo "file ${t}_${k}_$i.mp4"; done > l$t.txt; ffmpeg -v error -y -f concat -safe 0 -i l$t.txt -c copy ${t}_$k.mp4; ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets,width,height -of csv=p=0 ${t}_$k.mp4; done
done
