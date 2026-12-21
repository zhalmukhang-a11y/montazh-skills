# python3 assemble.py <папка-шаблона>  (запускать в папке нарезки, где edl.json, clips.txt, src48.wav)
import json,wave,subprocess,sys,numpy as np
T=sys.argv[1]
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i','clips.txt','-map','0:v','-c','copy','cut_v.mov'],check=True)
E=json.load(open('edl.json'));w=wave.open('src48.wav');A=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)
out=[];f=int(0.012*48000)
for c in E['clips']:
    s=round(c['s']*48000);n=round(round((c['e']-c['s'])*30)*1600);x=A[s:s+n].copy()
    if len(x)<n: x=np.vstack([x,np.zeros((n-len(x),2),np.float32)])
    r=np.linspace(0,1,f)[:,None];x[:f]*=r;x[-f:]*=r[::-1];out.append(x)
y=np.vstack(out).astype(np.int16);o=wave.open('cut_a.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(48000);o.writeframes(y.tobytes());o.close()
d=round(E['dur']*30)/30
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i','cut_v.mov','-i','cut_a.wav','-map','0:v','-map','1:a','-t',str(d),'-c:v','libx264','-crf','14','-preset','fast','-pix_fmt','yuv420p','-c:a','aac','-b:a','256k',T+'/work/cut.mp4'],check=True)
subs=[]
for s,e,wd in E['words']:
    if wd.startswith('-') and subs: subs[-1]['words'][0][0]+=wd;subs[-1]['end']=e;continue
    subs.append({'words':[[wd,s]],'end':e})
json.dump({'duration':round(d,2),'subs':subs},open(T+'/work/subs.json','w'),ensure_ascii=False)
print(d);print(' '.join(f"{x['words'][0][0]}({x['words'][0][1]:.1f})" for x in subs))
