import json,sys
from faster_whisper import WhisperModel
import soundfile as sf
aud,_=sf.read(sys.argv[1],dtype="float32")
m=WhisperModel(sys.argv[2],device="cpu",compute_type="int8",cpu_threads=4)
segs,info=m.transcribe(aud,language="kk",word_timestamps=True,vad_filter=True,vad_parameters=dict(min_silence_duration_ms=300),beam_size=5,condition_on_previous_text=False)
out=[]
for s in segs:
    out.append({"s":s.start,"e":s.end,"t":s.text,"w":[[w.start,w.end,w.word,round(w.probability,2)] for w in s.words]})
json.dump(out,open(sys.argv[3],"w"),ensure_ascii=False,indent=0)
print("done",info.language)
