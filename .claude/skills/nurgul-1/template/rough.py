import json,numpy as np,math,sys
from asr import audio,words,tail
P=json.load(open('ranges.json'));P={k:[[math.ceil(a*30-.3)/30,math.floor(b*30+.3)/30] for a,b in R] for k,R in P.items()};json.dump(P,open('rough.json','w'))
x=audio('src30.mp4')
for k,R in P.items():
    o=[]
    for a,b in R: s=x[int(a*16000):int(b*16000)].copy();s[:160]*=np.linspace(0,1,160);s[-160:]*=np.linspace(1,0,160);o.append(s)
    y=np.concatenate(o);print('==',k,round(len(y)/16000,1));words(np.r_[y,np.zeros(4800,np.float32)],'ru');tail(y)
