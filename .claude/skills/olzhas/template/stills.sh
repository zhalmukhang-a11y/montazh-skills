#!/bin/bash
# bash stills.sh 0.9 2.4 4.5 …  -> sheet.jpg (сол секундтардың кадрлары)
python3 scenes.py && rm -f frames/still_* && node render.mjs stills "$@"
montage $(ls -v frames/still_*.jpg) -resize 360x -tile 6x -geometry +4+4 sheet.jpg && echo sheet.jpg
