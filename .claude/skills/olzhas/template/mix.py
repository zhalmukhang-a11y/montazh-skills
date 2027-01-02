import re,numpy as np,soundfile as sf,subprocess,glob
h=open('video.html').read();ev=[]
for m in re.finditer(r'<section[^>]*data-s="([\d.]+)".*?</section>',h,re.S):
  s=float(m[1])
  for x in re.finditer(r'class="(yb[^"]*|row abs)"[^>]*?data-in="([\d.]+)"',m[0]): ev.append(s+float(x[2]))
v,sr=sf.read('media/voice.wav');out=v.copy()
def ld(n):
  subprocess.run(['ffmpeg','-v','error','-y','-i',n,'-ac','1','-ar','48000','/tmp/x.wav']);return sf.read('/tmp/x.wav')[0]
vr=np.sqrt((v[np.abs(v)>.02]**2).mean())
def add(a,t,db):
  a=a/np.abs(a).max()*vr*10**(db/20)*3;i=int(t*sr);n=min(len(a),len(out)-i);out[i:i+n]+=a[:n]
w=ld('a/sfx/whoosh.wav');c=[ld(f'a/sfx_pro/crunch{i}.wav') for i in(1,2,3)]
for i,t in enumerate(sorted(ev)): add(c[i%3],t,-19)
pk=np.abs(w).argmax()/48000
for t in [float(z) for z in re.findall(r'class="scene full[^"]*" data-s="([\d.]+)"',h)]: add(w,max(0,t-pk),-17)
sf.write('media/mix.wav',out,sr);print(len(ev))
