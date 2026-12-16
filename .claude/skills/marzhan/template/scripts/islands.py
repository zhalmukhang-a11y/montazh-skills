import json,sys,numpy as np,soundfile as sf
START=float(sys.argv[1]) if len(sys.argv)>1 else 0.0
END=float(sys.argv[2]) if len(sys.argv)>2 else 1e9
from faster_whisper import WhisperModel
P=np.array(json.load(open("work/pitch.json")));t,e,f=P[:,0],P[:,1],P[:,2]
sp=e>0.015
isl=[];cur=None
for i,x in enumerate(sp):
    if t[i]<START or t[i]>END: continue
    if x:
        if cur and t[i]-cur[1]<0.15: cur[1]=t[i]+0.04
        else:
            if cur: isl.append(cur)
            cur=[t[i],t[i]+0.04]
if cur: isl.append(cur)
isl=[i for i in isl if i[1]-i[0]>=0.1]
a,sr=sf.read("work/audio16.wav",dtype="float32")
m=WhisperModel("large-v3",device="cpu",compute_type="int8",cpu_threads=4)
out=[]
for s,e2 in isl:
    seg=a[int(max(0,s-0.12)*sr):int((e2+0.12)*sr)]
    r,_=m.transcribe(seg,language="kk",beam_size=5,condition_on_previous_text=False,word_timestamps=True,suppress_blank=False)
    r=list(r);txt="".join(x.text for x in r).strip()
    mm=(t>=s)&(t<e2)&(f>0);fv=f[mm]
    st=float(np.std(fv)/np.mean(fv)) if len(fv)>3 else -1
    out.append({"s":round(s,2),"e":round(e2,2),"t":txt,"cv":round(st,2),"f0":int(np.median(fv)) if len(fv) else 0,
      "w":[[round(max(0,w.start+s-0.12),2),round(w.end+s-0.12,2),w.word] for x in r for w in x.words]})
    print(f"{s:.2f}-{e2:.2f} f0={out[-1]['f0']} cv={st:.2f} | {txt}",flush=True)
json.dump(out,open("work/islands.json","w"),ensure_ascii=False)
