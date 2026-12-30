# bash run.sh <путь к готовому mp4>   (запускать в папке шаблона)
set -e
OUT=$1; TL=$(git rev-parse --show-toplevel)/.claude/skills/fariza/tools
python3 scripts/phrases.py && python3 scripts/base.py && mv work/base.mp4 work/base_raw.mp4
rm -f work/base_rt.mp4; python3 $TL/retouch.py work/base_raw.mp4 work/base.mp4
TL=$TL python3 scripts/broll.py
python3 scripts/sfx.py
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 work/base.mp4)
python3 $TL/music.py work/music_raw.wav $D
ffmpeg -hide_banner -loglevel error -y -i work/music_raw.wav -af "lowpass=f=5000,aecho=0.8:0.6:120|260:0.25|0.15" work/music.wav
ffmpeg -hide_banner -loglevel error -y -i work/mix.wav -i work/music.wav -filter_complex "[0:a]asplit[v][sc];[1:a]volume=-4dB[m];[m][sc]sidechaincompress=threshold=0.03:ratio=2.5:attack=30:release=500[md];[v][md]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 work/mix_m.wav
rm -rf work/frames; node render.mjs
EN=$(python3 -c "import json;print('+'.join(f'between(t,{a},{b})' for a,b in json.load(open('work/plan.json'))['bw']))")
ffmpeg -hide_banner -loglevel error -y -i work/base.mp4 -framerate 30 -i work/frames/f%05d.png -i work/mix_m.wav -filter_complex "[0:v]hue=s=0:enable='$EN'[b];[b][1:v]overlay=eof_action=pass[v]" -map "[v]" -map 2:a -c:v libx264 -crf 21 -preset slow -maxrate 6M -bufsize 12M -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart "$OUT"
echo ALLDONE
