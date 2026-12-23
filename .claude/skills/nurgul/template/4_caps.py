# Субтитры: plan.json reels.X.caps = "первая строка / вторая | следующий титр | ..." -> caps_X.json. Время берётся из w_X.json.
import json,re
from difflib import SequenceMatcher
N=lambda w:re.sub(r'[^\wәіңғүұқөһ]','',w.lower().replace('ё','е'))
D=json.load(open('cuts.json'))
for k,R in json.load(open('plan.json'))['reels'].items():
    W=json.load(open(f'w_{k}.json')); caps=[[l.split() for l in c.split('/')] for c in R['caps'].replace('\n',' ').split('|') if c.strip()]
    T=[w for c in caps for l in c for w in l]; t=[None]*len(T)
    for a,b,n in SequenceMatcher(None,[N(w[2]) for w in W],[N(w) for w in T],autojunk=False).get_matching_blocks():
        for i in range(n): t[b+i]=W[a+i][0]
    miss=[T[i] for i in range(len(T)) if t[i] is None]
    for i in range(len(T)):   # исправленные вручную слова — между соседями
        if t[i] is None:
            j=next((j for j in range(i,len(T)) if t[j] is not None),None); p=t[i-1] if i else 0.
            t[i]=round(p+((t[j]-p)/(j-i+1) if j is not None else .3),2)
    out=[];n=0
    for c in caps:
        ls=[]
        for l in c: ls.append([[t[n+j],w.replace('~',' ')] for j,w in enumerate(l)]); n+=len(l)
        out.append({'s':ls[0][0][0],'lines':ls})
    for a,b in zip(out,out[1:]+[{'s':D[k]['dur']+.06}]): a['e']=min(b['s']-.06,a['lines'][-1][-1][0]+1.3)
    json.dump(out,open(f'caps_{k}.json','w'),ensure_ascii=False); print(k,'титров',len(out),'| время по соседям:',' '.join(miss) or '—')
