import json,sys
from faster_whisper import WhisperModel
m=WhisperModel("large-v3",device="cpu",compute_type="int8",cpu_threads=4)
import wave,numpy as np
wf=wave.open(sys.argv[1]);A=np.frombuffer(wf.readframes(wf.getnframes()),np.int16).astype(np.float32)/32768
segs,info=m.transcribe(A,word_timestamps=True,vad_filter=False,beam_size=5,condition_on_previous_text=False,initial_prompt="Ээ, ммм, ну, вот. Психолог, подсознание.")
print(info.language,info.language_probability,flush=True)
out=[]
for s in segs:
    out.append({"s":s.start,"e":s.end,"t":s.text,"w":[[w.start,w.end,w.word,round(w.probability,2)] for w in s.words]})
    print(f"{s.start:.1f}-{s.end:.1f} {s.text}",flush=True)
json.dump(out,open(sys.argv[2],"w"),ensure_ascii=False)
