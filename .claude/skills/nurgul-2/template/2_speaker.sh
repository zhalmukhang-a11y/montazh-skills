#!/bin/bash
# В фоне: bash 2_speaker.sh > prep.log 2>&1 — ретушь r0–r3, маска a0–a3, чистый передний план g0–g3
rm -f chunk.txt mchunk.txt; python3 face.py 2>/dev/null; [ -s face.json ] || { echo "FAIL face"; exit 1; }
N=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 src.mp4); C=$(( (N+3)/4 ))
run(){ local p= i; for i in 0 1 2 3; do "$1" $i & p="$p $!"; done; for i in $p; do wait $i || { echo "FAIL $1"; exit 1; }; done; }
ret(){ SS=$(python3 -c "print($1*$C/30)") TT=$(python3 -c "print($C/30)") python3 retouch.py src.mp4 r$1.mp4 face_landmarker.task > r$1.log 2>&1; }
mat(){ python3 matte.py $1 4 > m$1.log 2>&1; }
run ret; echo $C > chunk.txt; run mat; echo $C > mchunk.txt
S=0; for f in r a g; do T=0; for i in 0 1 2 3; do T=$((T+$(ffprobe -v error -show_entries stream=nb_frames -select_streams v -of csv=p=0 $f$i.mp4))); done; echo "$f: $T из $N"; [ $T = $N ] || echo "FAIL кадры $f"; done; echo SPEAKERDONE
