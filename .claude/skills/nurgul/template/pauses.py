import numpy as np,json
from asr import audio
x=audio('src30.mp4');W=json.load(open('words.json'))
h=160;n=len(x)//h-2
R=np.array([np.sqrt((x[i*h:i*h+320]**2).mean()) for i in range(n)]);db=20*np.log10(R+1e-6)
print('pct',np.percentile(db,[5,20,50,90]))
def f0(i):
    s=x[i*h-320:i*h+640]
    if len(s)<960:return 0
    s=s-s.mean();a=np.correlate(s,s,'full')[959:];a/=a[0]+1e-9;l=np.argmax(a[40:110])+40;return a[l]
V=np.array([f0(i) if i>2 and db[i]>-42 else 0 for i in range(n)])
import scipy.fft as F
# spectral flux: steady voiced sound = hesitation
S=np.array([np.log(np.abs(np.fft.rfft(x[i*h:i*h+512]*np.hanning(512)))[:130]+1e-3) if i*h+512<len(x) else np.zeros(130) for i in range(n)])
fl=np.r_[[0]*6,np.abs(S[6:]-S[:-6]).mean(1)]
act=db>np.percentile(db,90)-26
i=0;print('SIL:')
while i<n:
    if not act[i]:
        j=i
        while j<n and not act[j]:j+=1
        if j-i>=16:print(f'{i/100:.2f}-{j/100:.2f}',end=' ')
        i=j
    else:i+=1
print('\nSTEADY voiced >=0.22s:');i=0
ok=(V>.6)&(np.convolve(fl,np.ones(5)/5,'same')<.75)&act
while i<n:
    if ok[i]:
        j=i
        while j<n and ok[j]:j+=1
        if j-i>=22:
            t=i/100;w=[q for q in W if q[0]<=t+.15];print(f'{t:.2f}-{j/100:.2f} after «{w[-1][2] if w else ""}»@{w[-1][0] if w else 0}',end=' | ')
        i=j
    else:i+=1
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
NR=int(np.ceil(len(x)/128000));fig,ax=plt.subplots(NR,1,figsize=(24,3.25*NR))
for r,a in enumerate(ax):
    t0=r*8;s=x[t0*16000:(t0+8)*16000];a.specgram(s,NFFT=512,Fs=16000,noverlap=400,cmap='magma',vmin=-130,vmax=-50);a.set_ylim(0,4500);a.set_xticks(np.arange(0,8,.5));a.set_xticklabels([f'{t0+q:.1f}' for q in np.arange(0,8,.5)])
    for w in W:
        if t0<=w[0]<t0+8:a.axvline(w[0]-t0,color='cyan',lw=.8);a.text(w[0]-t0,4000,w[2],color='w',fontsize=11)
plt.tight_layout();plt.savefig('spec.png',dpi=75)
