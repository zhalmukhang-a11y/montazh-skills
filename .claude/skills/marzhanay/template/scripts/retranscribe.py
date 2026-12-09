# usage: python3 -I scripts/retranscribe.py media/src.mp4 НАЧАЛО КОНЕЦ  > work/cN/rt.txt
# Повторное распознавание куска (сек) со «звуками-паразитами» в подсказке: сверка текста и поиск «ааа/ыыы».
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
src,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
pcm=subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",src,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True,check=True).stdout
x=np.frombuffer(pcm,np.int16).astype(np.float32)/32768
m=WhisperModel("large-v3-turbo",device="cpu",compute_type="int8")
segs,_=m.transcribe(x,language="kk",word_timestamps=True,condition_on_previous_text=False,initial_prompt="Ааа, ммм, ііі, эээ... Ммм, менің ойымша, ааа, ііі.")
for s in segs:
    for w in s.words: print(f"{a+w.start:.2f}-{a+w.end:.2f} {w.word.strip()}")
