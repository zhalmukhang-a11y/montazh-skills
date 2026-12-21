import numpy as np,wave,sys
D=float(sys.argv[2]);sr=48000;bpm=72;beat=60/bpm
n=lambda m:440*2**((m-69)/12)
prog=[[57,60,64],[53,57,60],[48,52,55],[55,59,62]]  # Am F C G
N=int((D+3)*sr);L=np.zeros(N);R=np.zeros(N)
def tone(f,dur,amp,att=0.01,dec=2.5,h=(1,.35,.12,.05)):
    t=np.arange(int(dur*sr))/sr
    x=sum(a*np.sin(2*np.pi*f*(k+1)*t*(1+0.0008*k)) for k,a in enumerate(h))
    env=np.minimum(t/att,1)*np.exp(-t/dec); return amp*x*env
def pad(f,dur,amp):
    t=np.arange(int(dur*sr))/sr
    x=np.sin(2*np.pi*f*t)+np.sin(2*np.pi*f*1.003*t)+0.3*np.sin(2*np.pi*f*2*t)
    env=np.minimum(t/1.2,1)*np.minimum((dur-t)/1.2,1); return amp*x*np.clip(env,0,1)
def add(x,t0,pan=0.5):
    i=int(t0*sr);x=x[:max(0,N-i)];L[i:i+len(x)]+=x*(1-pan);R[i:i+len(x)]+=x*pan
bar=4*beat;t=0;b=0
rng=np.random.default_rng(3)
while t<D+3:
    ch=prog[b%4]
    for m in ch: add(pad(n(m),bar+0.6,0.05),t,0.3+0.4*rng.random())
    add(tone(n(ch[0]-12),bar,0.12,dec=3),t)
    arp=[ch[0]+12,ch[1]+12,ch[2]+12,ch[1]+12,ch[2]+12,ch[0]+24,ch[2]+12,ch[1]+12]
    for k,m in enumerate(arp): add(tone(n(m),1.6,0.07,dec=0.9),t+k*beat/2,0.25+0.5*(k%2))
    t+=bar;b+=1
x=np.stack([L,R],1)
fade=int(2*sr);x[-fade:]*=np.linspace(1,0,fade)[:,None];x[:int(1*sr)]*=np.linspace(0,1,int(1*sr))[:,None]
x=x[:int(D*sr)];x/=np.abs(x).max()*1.1
o=wave.open(sys.argv[1],'wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(sr);o.writeframes((x*32767).astype(np.int16).tobytes());o.close()
