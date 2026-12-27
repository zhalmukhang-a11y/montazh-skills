#!/bin/bash
# Один раз в папке проекта: bash setup.sh
set -e
SK=$(cd "$(dirname "$0")" && git rev-parse --show-toplevel)/.claude/skills
ldconfig -p | grep -q libEGL.so.1 || { apt-get update -q >/dev/null; apt-get install -y -q libegl1 libgles2 >/dev/null; }
python3 -c "import onnx_asr,scipy,soundfile,matplotlib" 2>/dev/null || pip install -q --root-user-action=ignore "onnx-asr[cpu,hub]" scipy soundfile matplotlib
[ -f face_landmarker.task ] || curl -sSfL -o face_landmarker.task https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task
mkdir -p mat sfx
[ -f mat/rvm_mobilenetv3_fp32.onnx ] || curl -sSfL -o mat/rvm_mobilenetv3_fp32.onnx https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
cp "$SK"/nurs-shym-trip/template/a/{Druk,Oswald}.ttf .
cp "$SK"/nurserik-studio-hook/template/a/sfx/{pop,click,whoosh}.wav sfx/
cp "$SK/nurgul-1/template/eng/ava.png" .
[ -f gigm/config.json ] || python3 - <<'P'
from huggingface_hub import snapshot_download
snapshot_download('istupakov/gigaam-multilingual-v2-onnx',local_dir='gigm',allow_patterns=['config.json','*rnnt_e2e*','*rnnt_encoder*'],ignore_patterns=['*int8*','*fp16*'])
P
echo "Готово"
