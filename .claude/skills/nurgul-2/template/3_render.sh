#!/bin/bash
# В фоне: bash 3_render.sh slova|istoria ../../output/<имя>.mp4
K=$1; O=$2; python3 $K.py audio 2>/dev/null; p=; for i in 0 1 2 3; do python3 $K.py part $i 4 2>pt$i.log & p="$p $!"; done
for i in $p; do wait $i || { echo "FAIL, смотри pt*.log"; exit 1; }; done
python3 $K.py join 4 "$O" || exit 1
ffprobe -v error -show_entries format=duration,size:stream=codec_name,nb_frames -of compact "$O"
(ffmpeg -hide_banner -i "$O" -vn -af ebur128=peak=true -f null - 2>&1 | grep -E "I: |Peak:" | tail -2) & python3 chroma.py "$O" &
ffmpeg -v error -y -i "$O" -vf "fps=1,scale=150:-1,tile=13x5" -frames:v 1 fin.jpg &
python3 -c "
from asr import audio,words,tail
x=audio('$O');words(x,'ru');tail(x)" 2>/dev/null; wait; echo RENDERDONE
