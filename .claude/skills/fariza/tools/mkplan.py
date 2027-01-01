import json,sys
d=sys.argv[1];spec=json.load(open(sys.argv[2]))
S=json.load(open(d+'/work/subs.json'));D=S['duration'];W=[(x['words'][0][0],x['words'][0][1]) for x in S['subs']]
def t(word,n=1):
    c=0
    for w,s in W:
        if w.lower().strip('«»,.:?!—') == word.lower():
            c+=1
            if c==n: return round(s,2)
    raise SystemExit('no '+word)
def T(x): 
    if x=='END': return round(D,2)
    if isinstance(x,(int,float)): return x
    w,_,n=x.partition('#'); return t(w,int(n or 1))
p=json.load(open(d+'/plan.example.json'))
p['head']=spec['head'];p['nick']="FARIZA__MARATKYZY";p['keys']=spec['keys']
p['nums']=[{"a":T(a),"b":T(b),"t":x} for a,b,x in spec.get('nums',[])]
p['zooms']=[[T(a),T(b),z] for a,b,z in spec['zooms']]
p['bw']=[[T(a),T(b)] for a,b in spec['bw']]
p['ins']=[{"a":T(x[0]),"b":round(T(x[1])-0.05,2),"f":x[2],"x":(x[3] if len(x)>3 else 0.5),"o":(x[4] if len(x)>4 else 0)} for x in spec.get('ins',[])]
p['stickers']=[{"a":T(a),"b":round(T(b)-0.05,2),"f":f,"side":s} for a,b,f,s in spec.get('st',[])]
for k in ('z0','face_x','face_y','floor'):
    if k in spec: p[k]=spec[k]
json.dump(p,open(d+'/work/plan.json','w'),ensure_ascii=False,indent=1)
print(p['stickers'],p['ins'])
