# python3 1_speech.py ../../input/x.mov   -> сөздер мен уақыты (words_src.txt), үзілістер, кадрлар (sheet.jpg)
# python3 1_speech.py cut                 -> дайын дауыстағы сөздер (words_cut.txt): титр уақыты осыдан
import sys,json,subprocess,numpy as np,soundfile as sf
from faster_whisper import WhisperModel
S=sys.argv[1];cut=S=='cut';src='media/voice.wav' if cut else S
subprocess.run(['ffmpeg','-v','error','-y','-i',src,'-ac','1','-ar','16000','/tmp/olz16.wav'],check=True)
if not cut:
  subprocess.run(['ffmpeg','-v','error','-y','-i',S,'-ac','1','-ar','48000','a48.wav'],check=True)
  subprocess.run(['ffmpeg','-v','error','-y','-i',S,'-vf','fps=1/3,scale=225:-2,tile=8x4','-frames:v','1','sheet.jpg'])
a,sr=sf.read('/tmp/olz16.wav',dtype='float32');n=len(a)//160
r=np.sqrt((a[:n*160].reshape(-1,160)**2).mean(1));r=np.convolve(r,np.ones(5)/5,'same');th=max(.004,np.percentile(r,90)*.16);q=r<th
gaps=[];i=0
while i<n:
  if q[i]:
    j=i
    while j<n and q[j]: j+=1
    if j-i>=20: gaps.append((i/100,j/100))
    i=j
  else: i+=1
# сөйлем бөліктері: үзіліс бойынша, 7,5 секундтан аспайды
P=[];s=0
for g0,g1 in gaps+[(n/100,n/100)]:
  if g0-s>.25: P.append([s,g0])
  s=g1
Q=[]
for p in P:
  if Q and p[1]-Q[-1][0]<6.5 and p[0]-Q[-1][1]<.6: Q[-1][1]=p[1]
  else: Q.append(p)
if cut: Q=[[m[3],m[3]+m[1]/30] for m in json.load(open('meta.json'))]  # кесілген бөліктер бойынша
Z=[]
for s,e in Q:
  while e-s>7.5: m=int((s+3.5)*100)+int(np.argmin(r[int((s+3.5)*100):int((s+6.5)*100)]));Z.append([s,m/100]);s=m/100
  Z.append([s,e])
m=WhisperModel('Bushmangreen/faster-whisper-turbo-ksc2',device='cpu',compute_type='int8',cpu_threads=4)
f=open('words_cut.txt' if cut else 'words_src.txt','w')
def o(*z): print(*z,flush=True);print(*z,file=f,flush=True)
if not cut: o('ҮЗІЛІСТЕР:',' '.join(f'{x:.2f}-{y:.2f}' for x,y in gaps))
for s,e in Z:
  x=a[max(0,int((s-.08)*16000)):int((e+.1)*16000)];x=x/max(.05,np.abs(x).max())*.9;x=np.pad(x,(4000,6000));d=max(0,s-.08)-.25
  t,_=m.transcribe(x,language='kk',beam_size=3,temperature=0,word_timestamps=True,condition_on_previous_text=False,max_new_tokens=int((e-s)*16)+20)
  o(f'[{s:.2f}-{e:.2f}]',' '.join(f'{w.word.strip()}@{max(s,w.start+d):.2f}' for u in t for w in u.words if w.start+d<e+.15))
