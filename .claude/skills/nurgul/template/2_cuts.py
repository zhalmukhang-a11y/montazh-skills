# plan.json -> cuts.json, voice_X.wav, w_X.json (слова уже во времени готового ролика), bgm_X.wav
import json,subprocess,sys,numpy as np
from asr import audio,words,tail
P=json.load(open('plan.json')); x=audio('src30.mp4'); out={}
def snap(t,last=False):
    if P.get('exact'): return round(t*30)/30   # границы уже проверены вручную
    c=[u for u in np.arange(t-.03,t+(.005 if last else .03),.01) if u>=.015]
    return round(float(min(c,key=lambda s:np.abs(x[int((s-.015)*16000):int((s+.015)*16000)]).mean()+abs(s-t)*.02))*30)/30
for k,R in P['reels'].items():
    o=0;L=[]
    for i,(a,b) in enumerate(R['ranges']): a,b=snap(a),snap(b,i==len(R['ranges'])-1); L.append([round(a,4),round(b,4),round(o,4)]); o+=b-a
    v=o; o=round((o+.4)*30)/30   # тишина после последнего слова
    out[k]={'segs':L,'dur':round(o,4)}
    f=''.join(f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={b-a-.012:.4f}:d=0.012[s{i}];' for i,(a,b,_) in enumerate(L))+''.join(f'[s{i}]' for i in range(len(L)))+f'concat=n={len(L)}:v=0:a=1,afade=t=out:st={v-.045:.4f}:d=0.045,apad=whole_dur={o:.4f}[o]'
    subprocess.run(['ffmpeg','-v','error','-y','-i','src30.mp4','-filter_complex',f,'-map','[o]','-ar','48000',f'voice_{k}.wav'],check=True)
    print(f'== {k} {R["name"]} {o:.1f} c'); W=words(audio(f'voice_{k}.wav'),P.get('lang','kk-ru')); json.dump(W,open(f'w_{k}.json','w'),ensure_ascii=False)
    print(' '.join(f'{w[0]}|{w[2]}' for w in W)); tail(audio(f'voice_{k}.wav')); subprocess.run([sys.executable,'bgm.py',f'bgm_{k}.wav',str(o+4)],check=True)
json.dump(out,open('cuts.json','w'))
