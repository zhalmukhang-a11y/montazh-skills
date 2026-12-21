import wave,json,sys,numpy as np
wf=wave.open(sys.argv[1]);sr=wf.getframerate();A=np.frombuffer(wf.readframes(wf.getnframes()),np.int16).astype(np.float32)/32768
def f0(seg):
    fr=int(0.04*sr);hop=int(0.01*sr);vals=[]
    for i in range(0,len(seg)-fr,hop):
        x=seg[i:i+fr];x=x-x.mean()
        if np.sqrt((x**2).mean())<0.01: continue
        c=np.correlate(x,x,'full')[fr-1:];lo=sr//400;hi=sr//70
        k=lo+np.argmax(c[lo:hi])
        if c[k]>0.4*c[0]: vals.append(sr/k)
    return np.median(vals) if len(vals)>3 else 0
W=json.load(open(sys.argv[2]))
for s in W:
    p=f0(A[int(s['s']*sr):int(s['e']*sr)])
    print(f"{s['s']:6.1f}-{s['e']:6.1f} {p:5.0f}Hz {s['t'][:90]}")
