import wave,json,sys,numpy as np
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pitch.py')).read().split('W=json')[0].replace('sys.argv[1]','"audio16.wav"'))
W=json.load(open('words.json'));i=0;out=[]
for s in W:
    for w in s['w']:
        p=f0(A[int(w[0]*sr):int(w[1]*sr)])
        flag='M' if 0<p<150 else ''
        out.append(f"{i}|{w[0]:.2f}|{w[1]:.2f}|{w[2].strip()}|{int(p)}{flag}");i+=1
open('wl.txt','w').write('\n'.join(out))
