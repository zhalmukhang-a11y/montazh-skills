#!/bin/bash
# Один раз в папке проекта: bash setup.sh
set -e
SK=$(cd "$(dirname "$0")" && git rev-parse --show-toplevel)/.claude/skills
python3 -c "import mediapipe.tasks.python.vision" 2>/dev/null || true
ldconfig -p | grep -q libEGL.so.1 || { apt-get update -q >/dev/null; apt-get install -y -q libegl1 libgles2 >/dev/null; }
python3 -c "import onnx_asr,scipy,brotli,fontTools,soundfile" 2>/dev/null || pip install -q --root-user-action=ignore "onnx-asr[cpu,hub]" scipy brotli fonttools soundfile
[ -f face_landmarker.task ] || curl -sSfL -o face_landmarker.task https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task
mkdir -p eng/fonts eng/sfx
cp "$SK/nurs-shym-trip/template/a/Druk.ttf" eng/fonts/
cp "$SK"/nurserik-studio-hook/template/a/sfx/*.wav eng/sfx/
cp "$SK/nurserik-studio-hook/template/models/selfie_segmenter.tflite" .
cp "$SK/ulbolsyn/template/bgm.py" .
(cd eng && npm i --silent --no-audit --no-fund)
python3 - <<'P'
from fontTools.ttLib import TTFont
for w in (300,700):
    for s in ('cyrillic','latin'):
        f=TTFont(f'eng/node_modules/@fontsource/montserrat/files/montserrat-{s}-{w}-normal.woff2'); f.flavor=None; f.save(f'eng/fonts/M{w}{s}.ttf')
P
# модель речи (казахский + русский); кладём в обычную папку — из кэша HF она не открывается
[ -f gigm/config.json ] || python3 - <<'P'
from huggingface_hub import snapshot_download
snapshot_download('istupakov/gigaam-multilingual-v2-onnx',local_dir='gigm',allow_patterns=['config.json','*rnnt_e2e*','*rnnt_encoder*'],ignore_patterns=['*int8*','*fp16*'])
P
echo "Готово"
