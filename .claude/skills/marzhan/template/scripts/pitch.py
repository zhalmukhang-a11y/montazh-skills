import numpy as np,soundfile as sf,json
a,sr=sf.read("work/audio16.wav",dtype="float32")
hop=160;win=640;out=[]
for i in range(0,len(a)-win,hop):
    x=a[i:i+win];x=x-x.mean();e=float(np.sqrt((x*x).mean()))
    f0=0
    if e>0.01:
        c=np.correlate(x,x,'full')[win-1:];lo,hi=sr//400,sr//70
        k=lo+int(np.argmax(c[lo:hi]))
        if c[k]>0.45*c[0]: f0=sr/k
    out.append([round(i/sr,2),round(e,4),round(f0,1)])
json.dump(out,open("work/pitch.json","w"))
f=np.array([o[2] for o in out]);t=np.array([o[0] for o in out])
for s in range(0,int(t[-1])+1,2):
    m=(t>=s)&(t<s+2)&(f>0)
    print(s,int(np.median(f[m])) if m.sum()>5 else '-',end=' | ')
