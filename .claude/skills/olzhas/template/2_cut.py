# cuts.json: {"src":"../../input/x.mov","seg":[[0.93,4.42],...],"hold":0}  hold — соңғы кадрды қанша секунд ұстау
import numpy as np,soundfile as sf,subprocess,json,glob,os
c=json.load(open('cuts.json'));x,sr=sf.read('a48.wav')
for f in glob.glob('media/frames/*')+glob.glob('media/mask/*'): os.remove(f)
e=lambda t:np.sqrt((x[max(0,int(t*sr)-240):int(t*sr)+240]**2).mean()+1e-12)
def snap(t,w=.07):
  q=[k/30 for k in range(max(0,round((t-w)*30)),round((t+w)*30)+1)];return min(q,key=lambda z:e(z)*(1+abs(z-t)*3))
out=[];n=1;meta=[]
for a,b in c['seg']:
  f0=round(snap(a)*30);k=round(snap(b)*30)-f0;y=x[f0*1600:(f0+k)*1600].copy();y=np.pad(y,(0,k*1600-len(y)));F=480
  y[:F]*=np.linspace(0,1,F);y[-F:]*=np.linspace(1,0,F);out.append(y)
  subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{max(0,f0/30-.001):.4f}','-i',c['src'],'-vf','fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920','-frames:v',str(k),'-start_number',str(n),'-q:v','2','media/frames/%05d.jpg'],check=True)
  got=len(glob.glob('media/frames/*.jpg'))-n+1
  while got<k: got+=1;subprocess.run(['cp',f'media/frames/{n+got-2:05d}.jpg',f'media/frames/{n+got-1:05d}.jpg'])
  meta.append([n,k,round(f0/30,3),round((n-1)/30,3)]);n+=k
h=round(c.get('hold',0)*30)
for i in range(h): subprocess.run(['cp',f'media/frames/{n-1:05d}.jpg',f'media/frames/{n+i:05d}.jpg'])
if h: meta[-1][1]+=h;n+=h;out.append(np.zeros(h*1600))
sf.write('media/voice.wav',np.concatenate(out),sr);json.dump(meta,open('meta.json','w'))
print('ұзақтығы',round((n-1)/30,2),'с');[print(f'түпнұсқа {m[2]} -> ролик {m[3]}') for m in meta]
