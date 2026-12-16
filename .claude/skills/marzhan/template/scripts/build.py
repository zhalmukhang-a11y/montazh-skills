# Читает work/edit.json → work/edl.json (куски), work/data.json (графика). Запуск: python3 scripts/build.py
import json,re
E=json.load(open("work/edit.json"))
I=E["islands"]
spans=[]
for s,e,_ in I:
    if spans and s-spans[-1][1]<0.35: spans[-1][1]=e
    else: spans.append([s,e])
off=[];o=0
for s,e in spans: off.append((s,e,o)); o+=e-s
DUR=o
def m(t):
    for s,e,oo in off:
        if s-1e-6<=t<=e+1e-6: return round(oo+t-s,3)
    raise Exception(t)
KEY=set(w.lower() for w in E["keywords"])
clean=lambda w:re.sub(r'[^\wәғқңөұүһі]','',w.lower())
words=[]
for s,e,txt in I:
    ws=txt.split();L=sum(len(w)+1.5 for w in ws);t=s+0.06;D=e-s-0.1
    for w in ws:
        d=D*(len(w)+1.5)/L
        words.append({"w":w,"t0":m(t),"t1":m(min(t+d,e)),"key":clean(w) in KEY});t+=d
subs=[];g=[]
for w in words:
    g.append(w)
    if len(g)>=3 or sum(len(x["w"]) for x in g)>=14 or w["w"][-1] in ",.?!":
        subs.append(g);g=[]
if g: subs.append(g)
S=[]
for i,g in enumerate(subs):
    t1=subs[i+1][0]["t0"] if i+1<len(subs) and subs[i+1][0]["t0"]-g[-1]["t1"]<0.4 else g[-1]["t1"]+0.25
    S.append({"t0":g[0]["t0"],"t1":t1,"words":g})
def at(word,n=1):
    k=0
    for w in words:
        if clean(w["w"]).startswith(clean(word)):
            k+=1
            if k==n: return w["t0"]
    raise Exception("нет слова: "+word)
def T(v):  # время: число или ["слово", номер_вхождения, сдвиг]
    if isinstance(v,(int,float)): return v
    return round(at(v[0],v[1] if len(v)>1 else 1)+(v[2] if len(v)>2 else 0),2)
tail=E.get("tail_sec",3.6)
plan={"blur":[dict(t0=T(b["from"]),t1=T(b["to"]),kind=b["kind"],sc=b["script"],pill=b.get("pill",""),box=b["box"]) for b in E.get("inserts",[])],
      "crowd":{"t0":T(E["crowd"]["from"]),"t1":T(E["crowd"]["to"])} if E.get("crowd") else {"t0":-9,"t1":-9},
      "coins":{"t0":T(E["coins"]["from"]),"t1":T(E["coins"]["to"])} if E.get("coins") else {"t0":-9,"t1":-9},
      "zoom":[T(z) for z in E.get("zoom",[])]}
plan["glitch"]=sorted([x for b in plan["blur"] for x in (b["t0"],b["t1"])]+([plan["crowd"]["t0"],plan["crowd"]["t1"]] if E.get("crowd") else [])+[round(DUR,2)])
D={"dur":round(DUR+tail,2),"hook":E["hook"],"subs":S,"cta":dict(E["cta"],t0=round(DUR,2)),"plan":plan,"handle":E["handle"]}
json.dump(D,open("work/data.json","w"),ensure_ascii=False)
json.dump({"spans":spans,"dur":DUR,"face":E["face"],"src":E["src"],"tail_from":E.get("tail_from",0),"tail_sec":tail},open("work/edl.json","w"))
print("речь",round(DUR,1),"с, итого",D["dur"],"с, кусков",len(spans))
