#!/bin/bash
# Ретушь (4 части параллельно) и дорожка спикера: spk_X.mp4 + маска msk_X.mp4
set -e
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 src30.mp4); C=$(python3 -c "import math;print(math.ceil($D*30/4))")
if [ "$(cat chunk.txt 2>/dev/null)" != "$C" ]; then
 rm -f chunk.txt; pids=
 for i in 0 1 2 3; do SS=$(python3 -c "print($i*$C/30)") TT=$(python3 -c "print($C/30)") python3 retouch.py src30.mp4 r$i.mp4 face_landmarker.task > r$i.log 2>&1 & pids="$pids $!"; done
 for p in $pids; do wait $p; done; echo $C > chunk.txt
fi
for k in "$@"; do python3 speaker.py $k 2>&1 | grep -v -E "^(INFO|WARNING|W0|I0)"; done
