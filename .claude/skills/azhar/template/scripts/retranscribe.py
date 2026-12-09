# usage: python3 scripts/retranscribe.py media/src.mp4 A B [A B ...]
# Перераспознаёт куски (сек) моделью large-v3 сразу на kk и ru с точным поиском (beam 5) и словами со временем.
# Нужно, когда: смешанная речь (казахский + русский), whisper пропустил кусок, слово непонятно.
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
src, xs = sys.argv[1], list(map(float, sys.argv[2:]))
m = WhisperModel("large-v3", device="cpu", compute_type="int8")
for a, b in zip(xs[::2], xs[1::2]):
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a), "-t", str(b - a), "-i", src, "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    for lang in ("kk", "ru"):
        segs, _ = m.transcribe(x, language=lang, beam_size=5, word_timestamps=True)
        print(f"{a}-{b} {lang}:", " ".join(f"{w.word.strip()}@{a + w.start:.2f}" for s in segs for w in s.words))
