#!/bin/bash
# Бір рет: bash setup.sh (жоба папкасының ішінде)
set -e
SK=$(git rev-parse --show-toplevel)/.claude/skills
cp "$SK"/nurs-shym-trip/template/{engine.js,style.css,render.mjs} .
cp -r "$SK"/nurs-shym-trip/template/a .; cp fonts/KZScript.ttf a/
mkdir -p models media/frames media/mask frames out; cp "$SK/nurs-shym-trip/template/models/selfie_segmenter.tflite" models/
ldconfig -p | grep -q libEGL.so.1 || { apt-get update -q >/dev/null; apt-get install -y -q libegl1 libgles2 >/dev/null; }
python3 -c "import mediapipe,faster_whisper,soundfile,cv2;cv2.ximgproc" 2>/dev/null || pip install -q --root-user-action=ignore mediapipe faster-whisper soundfile opencv-contrib-python
npm i --silent --no-audit --no-fund; echo "Дайын"
