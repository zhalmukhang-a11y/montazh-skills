# Проверка нарезки на слух «глазами»: распознаёт work/cut.mp4 и печатает слова со временем.
# Ищи: повтор слога/слова на стыке, обрывки («да», «ғы», «анда»), съеденные концы слов («кере» вместо «керек»).
# usage: python3 scripts/check_cut.py [work/cut.mp4] [kk]
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
f = sys.argv[1] if len(sys.argv) > 1 else "work/cut.mp4"; lang = sys.argv[2] if len(sys.argv) > 2 else "kk"
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
m = WhisperModel("large-v3", device="cpu", compute_type="int8")
s, _ = m.transcribe(x, language=lang, beam_size=5, condition_on_previous_text=False, word_timestamps=True)
print(" ".join(f"{w.word.strip()}@{w.start:.1f}" for g in s for w in g.words))
