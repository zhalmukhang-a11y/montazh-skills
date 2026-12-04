# Ищет «ааа/ммм/эээ», спрятанные внутри слишком длинных слов (whisper их не пишет, а растягивает соседнее слово).
# usage: python3 scripts/long_words.py media/src.mp4 work/words.json [--keep 0-149]
# Печатает: слово, его время и что там слышно на самом деле. Потом поправь "s"/"e" слова в words.json и поставь "hs": true / "he": true.
import sys, json, subprocess, numpy as np
from faster_whisper import WhisperModel
src, wf = sys.argv[1], sys.argv[2]
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
for w in json.load(open(wf))["words"]:
    L = len(w["w"].replace(" ", "")); d = w["e"] - w["s"]
    if d - (0.07 * L + 0.12) > 0.3:
        seg = x[int(w["s"] * 16000):int(w["e"] * 16000)]
        s, _ = m.transcribe(seg, language="ru", word_timestamps=True, condition_on_previous_text=False, initial_prompt="Эээ, ммм, ааа, ыыы, ну...")
        print(w["i"], w["w"], w["s"], w["e"], [(t.word.strip(), round(t.start + w["s"], 2), round(t.end + w["s"], 2)) for g in s for t in g.words])
