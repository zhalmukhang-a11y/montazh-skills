import sys,numpy as np,json
from asr import audio
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
x=audio('src30.mp4');W=json.load(open('words.json'));Q=[float(a) for a in sys.argv[2:]]
fig,ax=plt.subplots((len(Q)+1)//2,2,figsize=(26,4.2*((len(Q)+1)//2)));ax=ax.ravel()
for a,t0 in zip(ax,Q):
    s=x[int(t0*16000):int((t0+1.6)*16000)];a.specgram(s,NFFT=400,Fs=16000,noverlap=360,pad_to=1024,cmap='magma',vmin=-120,vmax=-45);a.set_ylim(0,5000);k=np.arange(0,1.6,.1);a.set_xticks(k);a.set_xticklabels([f'{t0+q:.1f}' for q in k],fontsize=13)
    for w in W:
        if t0<=w[0]<t0+1.6:a.axvline(w[0]-t0,color='cyan');a.text(w[0]-t0,4500,w[2],color='w',fontsize=15)
plt.tight_layout();plt.savefig(sys.argv[1],dpi=65)
