import json,wave,numpy as np,subprocess,os
START,ENDW={},{}
exec(open('plan.py').read())
L=[l.split('|') for l in open('wl.txt').read().split('\n')]
wf=wave.open('audio16.wav');sr=16000;A=np.frombuffer(wf.readframes(wf.getnframes()),np.int16).astype(np.float32)/32768
def tighten(s,e):
    fr=int(0.02*sr);x=A[int(s*sr):int(e*sr)]
    en=np.array([np.sqrt((x[i:i+fr]**2).mean()) for i in range(0,max(1,len(x)-fr),fr)])
    if len(en)<3: return s,e
    th=max(0.012,en.max()*0.08);on=np.where(en>th)[0]
    if len(on)==0: return s,e
    return s+on[0]*0.02, s+(on[-1]+1)*0.02
words=[]
for a,b in KEEP:
    for i in range(a,b+1):
        s,e,w=float(L[i][1]),float(L[i][2]),L[i][3]
        if i in START: s=START[i]
        s,e=tighten(s,e)
        if i in ENDW: e=ENDW[i]
        exp=0.09*len(w)+0.25
        if e-s>exp*2.5: e=s+exp*2.0
        if i in FIX:
            if FIX[i] is None: continue
            w=FIX[i]
        words.append([i,s,e,w,(a,b)])
def contig(a,b): return all(float(L[j][2])-float(L[j][1])<0.05 for j in range(a+1,b))
# group into clips
PADS,PADE,MAXGAP=0.08,0.14,0.2
clips=[]
for k,(i,s,e,w,r) in enumerate(words):
    s0,e0=s-PADS,e+PADE
    if clips and s0-clips[-1]['e']<MAXGAP and contig(words[k-1][0],i):
        clips[-1]['e']=max(clips[-1]['e'],e0);clips[-1]['w'].append([s,e,w])
    else:
        if clips and clips[-1]['e']>s0 and contig(words[k-1][0],i): clips[-1]['e']=s0=(clips[-1]['e']+s0)/2
        clips.append({'s':s0,'e':e0,'r':r,'w':[[s,e,w]]})
t=0;out=[]
for c in clips:
    c['s']=round(c['s']*30)/30;c['e']=round(c['e']*30)/30
    c['o']=t;d=c['e']-c['s']
    for w in c['w']: out.append([round(t+w[0]-c['s'],3),round(t+w[1]-c['s'],3),w[2]])
    t+=d
json.dump({'clips':[{k:c[k] for k in ('s','e','o')} for c in clips],'words':out,'dur':t},open('edl.json','w'),ensure_ascii=False)
print(len(clips),'clips, dur',round(t,2))
print(' '.join(w[2] for w in out))
