# usage: python3 scripts/find_host.py media/src.mp4
# Ищет мужской голос (ведущий) по высоте тона: у ведущего ~85–130 Гц, у Ажары ~180–230 Гц.
# Печатает отрезки (сек), где звучит низкий голос дольше 0,2 с. Это кандидаты на вырезку.
import sys, subprocess, numpy as np, librosa
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                     capture_output=True).stdout
x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
f0, v, _ = librosa.pyin(x, fmin=70, fmax=350, sr=16000, frame_length=1024, hop_length=320)
t = np.arange(len(f0)) * 0.02
runs = []
for a in t[v & (f0 < 135)]:
    if runs and a - runs[-1][1] < 0.3: runs[-1][1] = a
    else: runs.append([a, a])
print("мужской голос:", ", ".join(f"{a:.1f}–{b:.1f}" for a, b in runs if b - a >= 0.2) or "нет")
