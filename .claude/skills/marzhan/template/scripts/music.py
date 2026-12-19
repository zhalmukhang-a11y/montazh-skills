# Мягкая фоновая музыка: пианино-арпеджио + тихий пэд, Am-F-C-G, 76 bpm → work/sfx/pad.wav
import numpy as np,soundfile as sf
sr=44100;D=120;bpm=76;beat=60/bpm
out=np.zeros(int(sr*(D+20)))
def note(f,t0,dur,amp):
    n=int(sr*dur);t=np.arange(n)/sr
    w=sum(a*np.sin(2*np.pi*f*k*t) for k,a in ((1,1),(2,.35),(3,.12),(4,.05)))
    env=np.exp(-t*3.2)*(1-np.exp(-t*300))
    i=int(sr*t0);out[i:i+n]+=w*env*amp
F=lambda m:440*2**((m-69)/12)
ch=[[57,60,64,69],[53,57,60,65],[48,55,60,64],[55,59,62,67]]
pat=[0,1,2,3,2,1,2,3]
t=0.0;bar=0
while t<D:
    c=ch[bar%4]
    note(F(c[0]-12),t,beat*8,0.22)
    for k,p in enumerate(pat): note(F(c[p]+12 if p==3 else c[p]),t+k*beat,beat*3,0.10)
    # pad
    n=int(sr*beat*8);tt=np.arange(n)/sr;pad=sum(np.sin(2*np.pi*F(m)*tt) for m in c)*0.018*np.sin(np.pi*tt/(beat*8))
    i=int(sr*t);out[i:i+n]+=pad
    t+=beat*8;bar+=1
# простая реверберация
for d,g in ((0.031,.35),(0.047,.3),(0.071,.25),(0.11,.2),(0.17,.15)):
    k=int(sr*d);out[k:]+=out[:-k]*g*0.5
out=out/np.max(np.abs(out))*0.5
sf.write("work/sfx/pad.wav",np.stack([out,out],1)[:sr*D],sr)
print("music ok")
