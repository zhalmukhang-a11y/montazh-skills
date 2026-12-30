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
# snap clip edges to the quietest point nearby so words are not clipped
W48=__import__('wave').open('src48.wav');A48=np.frombuffer(W48.readframes(W48.getnframes()),np.int16).reshape(-1,2)[:,0].astype(np.float32)
def rms(t): x=A48[max(0,int(t*48000)):int((t+0.02)*48000)]; return float(np.sqrt((x**2).mean())) if len(x) else 0
def snap(t,lo,hi):
    best=min(np.arange(t+lo,t+hi+1e-6,0.01),key=rms)
    return best if rms(best)<rms(t)*0.6 else t
for k,c in enumerate(clips):
    ns=snap(c['s'],-0.12,0.04); ne=snap(c['e']-0.02,-0.04,0.12)+0.02
    if k>0 and ns<clips[k-1]['e'] and c['s']>=clips[k-1]['e']: ns=c['s']
    c['w']=[[max(w[0],ns),w[1],w[2]] for w in c['w']]; c['s'],c['e']=ns,ne
# squeeze: cut silent gaps >=0.30s inside clips, keeping 0.09s of air on each side
def squeeze(c):
    ts=np.arange(c['s'],c['e'],0.01); en=np.array([rms(t) for t in ts])
    if len(en)<10: return [c]
    thr=max(250,0.07*np.percentile(en,95)); q=en<thr; cuts=[];i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if (j-i)*0.01>=0.30: cuts.append((ts[i]+0.09,ts[i]+(j-i)*0.01-0.09))
            i=j
        else: i+=1
    if not cuts: return [c]
    pieces=[];a=c['s']
    for x,y in cuts: pieces.append([a,x]);a=y
    pieces.append([a,c['e']]);out=[]
    for a,b in pieces: out.append({'s':a,'e':b,'r':c['r'],'w':[]})
    for w in c['w']:
        ov=[min(w[1],b)-max(w[0],a) for a,b in pieces]; k=int(np.argmax(ov)); a,b=pieces[k]
        out[k]['w'].append([min(max(w[0],a),b-0.05),max(min(w[1],b),a+0.05),w[2]])
    for k in range(len(out)):
        if not out[k]['w'] and k>0: pass
    # words fully inside a cut keep their text on the next piece
    seen={id(w) for p_ in out for w in p_['w']}
    return out
nc=[]
for c in clips: nc+=squeeze(c)
clips=nc
t=0;out=[]
for c in clips:
    c['s']=max(0.0,np.floor(c['s']*30)/30);  # не раньше 0, иначе пропадает звук
    c['e']=np.ceil(c['e']*30)/30
    c['o']=t;d=c['e']-c['s']
    for w in c['w']: out.append([round(t+w[0]-c['s'],3),round(t+w[1]-c['s'],3),w[2]])
    t+=d
json.dump({'clips':[{k:c[k] for k in ('s','e','o')} for c in clips],'words':out,'dur':t},open('edl.json','w'),ensure_ascii=False)
print(len(clips),'clips, dur',round(t,2))
print(' '.join(w[2] for w in out))
