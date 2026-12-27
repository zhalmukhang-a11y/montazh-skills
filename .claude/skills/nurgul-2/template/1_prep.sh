#!/bin/bash
# bash 1_prep.sh ../../input/<имя>/src.mp4 -> src.mp4 (1080x1920, 30 к/с, без цветных вспышек), words.json, z.png, sheet.jpg
set -e
I=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of csv=p=0 "$1"); echo "исходник $I"
if [ "$I" = "1080,1920,30/1" ]; then ln -sfn "$(readlink -f "$1")" in.mp4
else ffmpeg -v error -y -i "$1" -vf "fps=30,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920" -c:v libx264 -preset veryfast -crf 9 -pix_fmt yuv420p -c:a aac -b:a 256k in.mp4; fi
python3 fixsrc.py
ffmpeg -v error -y -i src.mp4 -vf "fps=1/5,scale=200:-2,tile=10x3" -frames:v 1 sheet.jpg & python3 spec.py 2>/dev/null; wait
