import json,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as p
from asr import audio,words
x=audio('src.mp4');W=words(x,'ru');json.dump(W,open('words.json','w'),ensure_ascii=False)
print(' '.join(f'{a}|{t}' for a,b,t in W))
n=int(np.ceil(len(x)/160000));f,a=p.subplots(n,1,figsize=(26,3*n))
for i,q in enumerate(np.atleast_1d(a)):
    s=i*10;q.specgram(x[s*16000:min(len(x),(s+10)*16000)]+1e-6,NFFT=512,noverlap=384,Fs=16000,vmin=-130,vmax=-50,cmap='magma');q.set_ylim(0,4500);q.set_xlim(0,10);q.set_xticks(np.arange(0,10,.25),[f'{s+t:g}' for t in np.arange(0,10,.25)],fontsize=8)
    for w in W:
        if s<=w[0]<s+10:q.axvline(w[0]-s,color='cyan',lw=.8);q.text(w[0]-s,3900,w[2],color='w',fontsize=11,rotation=35)
p.tight_layout();p.savefig('z.png',dpi=75)
