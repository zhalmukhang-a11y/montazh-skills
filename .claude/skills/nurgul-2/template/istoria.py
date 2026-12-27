# «Нургуль 2», история с карточками: python3 istoria.py audio | stills t1 t2.. | part i n | join
import cv2,json,sys,subprocess,numpy as np,math
from PIL import Image,ImageDraw,ImageFont
from soft import soft
from fine import fine
cv2.setNumThreads(1)
import os;RAW=os.environ.get('RAW');S=json.load(open('scene.json'));W,H=1080,1920;FPS=30
R=[[round(a*30)/30,round(b*30)/30] for a,b in json.load(open('ranges.json'))['A']]
segs=[];o=0
for i,(a,b) in enumerate(R):
    if i==len(R)-1: TAB=o; o+=S['table']['dur']
    segs.append([a,b,o]); o+=b-a
CTA=segs[-1][2]; VEND=o; DUR=round((o+S['tail'])*30)/30; N=round(DUR*30)
def T(s):
    for a,b,q in segs:
        if s<b: return q+max(0,s-a)
    return VEND
G,CR,BR,DK=(27,92,68),(246,242,234),(176,110,60),(52,42,38);Q=2
def F(w,z):
    f=ImageFont.truetype('Oswald.ttf',round(z*Q));f.set_variation_by_axes([w]);return f
def tw(s,f): return f.getlength(s)/Q
def rr(d,b,r,**k): d.rounded_rectangle([v*Q for v in b],r*Q,**{**k,'width':round(k.get('width',0)*Q)})
def new(w,h): im=Image.new('RGBA',(math.ceil(w)*Q,math.ceil(h)*Q),(0,0,0,0));return im,ImageDraw.Draw(im)
def shadow(im,r=7,a=.35):
    al=np.array(im)[...,3].astype(np.float32);s=cv2.GaussianBlur(np.roll(al,4*Q,0),(0,0),r)*a;b=np.zeros((*al.shape,4),np.uint8);b[...,3]=s.clip(0,255);return Image.alpha_composite(Image.fromarray(b),im)
def tx(d,x,y,s,f,c): d.text((x*Q,y*Q),s,font=f,fill=c,anchor='ms')
P=18
def card(en,ru,w,h,z1,z2,q1=False,q2=False):
    im,d=new(w+2*P,h+2*P);rr(d,(P,P,P+w,P+h),13,fill=(*CR,246),outline=G,width=2.5);x=P+w/2
    tx(d,x,P+h*.50,'?' if q1 else en,F(640,z1),BR if q1 else G);tx(d,x,P+h*.86,'?' if q2 else ru,F(640 if q2 else 420,z2),BR if q2 else DK);return shadow(im)
def pill(s,z):
    f=F(500,z);w=tw(s,f)+52;h=z*1.72;im,d=new(w+2*P,h+2*P);rr(d,(P,P,P+w,P+h),h/2.6,fill=(*G,248));tx(d,P+w/2,P+h*.71,s,f,(255,255,255));return shadow(im)
def tick(d,cx,cy,r,bg,fg):
    p=[((cx+math.cos(a)*r*(1+.09*math.cos(8*a)))*Q,(cy+math.sin(a)*r*(1+.09*math.cos(8*a)))*Q) for a in np.linspace(0,2*math.pi,160)];d.polygon(p,fill=bg)
    d.line([((cx+u*r)*Q,(cy+v*r)*Q) for u,v in((-.42,.02),(-.1,.34),(.45,-.3))],fill=fg,width=round(r*.24*Q),joint='curve')
def handle():
    f=F(500,34);s='@nurgul.magic';w=tw(s,f);im,d=new(w+50+2*P,60+2*P);d.text((P*Q,(P+44)*Q),s,font=f,fill=(255,255,255),anchor='ls');tick(d,P+w+28,P+32,15,(255,255,255),(60,40,40));return shadow(im,6,.75)
def ctac():
    c=S['cta'];w,h=780,236;im,d=new(w+2*P,h+2*P);rr(d,(P,P,P+w,P+h),20,fill=(*CR,250),outline=G,width=3)
    a=Image.open('ava.png').convert('RGB');m=min(a.size);a=a.crop(((a.width-m)//2,(a.height-m)//2,(a.width+m)//2,(a.height+m)//2)).resize((164*Q,164*Q),Image.LANCZOS);mk=Image.new('L',(164*Q*2,)*2,0);ImageDraw.Draw(mk).ellipse((0,0,164*4-1,164*4-1),fill=255);im.paste(a,((P+34)*Q,(P+36)*Q),mk.resize(a.size,Image.LANCZOS));d.ellipse([(P+31)*Q,(P+33)*Q,(P+201)*Q,(P+203)*Q],outline=G,width=3*Q)
    x=P+488;tx(d,x,P+62,c[0],F(400,34),DK);tx(d,x,P+138,c[1],F(640,72),G);f=F(500,36);w2=tw(c[2],f);tx(d,x-20,P+200,c[2],f,DK);tick(d,x+w2/2+8,P+187,16,G,(255,255,255));return shadow(im)
eo=lambda x:1-(1-min(1,max(0,x)))**3
def big(e,q2):
    w,h=e['w'],240;im,d=new(w+2*P,h+2*P);rr(d,(P,P,P+w,P+h),18,fill=(*CR,246),outline=G,width=3);x=P+w/2
    tx(d,x,P+128,e['en'],F(640,116),G);tx(d,x,P+204,'?' if q2 else e['ru'],F(640 if q2 else 420,52),BR if q2 else DK);return shadow(im)
def line(s,w,q1):
    h=84;im,d=new(w+2*P,h+2*P);rr(d,(P,P,P+w,P+h),13,fill=(*CR,246),outline=G,width=2.5)
    if q1: tx(d,P+w/2,P+60,'?',F(640,50),BR)
    else: d.line([((P+22+u)*Q,(P+42+v)*Q) for u,v in((0,2),(10,13),(30,-12))],fill=BR,width=6*Q,joint='curve');d.text(((P+66)*Q,(P+60)*Q),s,font=F(560,46),fill=G,anchor='ls')
    return shadow(im)
CH_=97;EV=[];rows={}
for e in S['ev']:
    if e['k']=='card': e['w']=max(tw(e['en'],F(640,53)),tw(e['ru'],F(420,30)))+34
    if e['k']=='line': e['w']=tw(e['en'],F(560,46))+92
    if 'row' in e: rows.setdefault(e['row'],[]).append(e)
for L in rows.values():
    x=490-(sum(e['w'] for e in L)+14*(len(L)-1))/2
    for e in L: e['x']=x+e['w']/2;x+=e['w']+14
    assert x-14<975,x
for e in S['ev']:
    k=e['k'];r=T(e['hit']) if 'hit' in e else None
    if k=='pill': q=f=pill(e['x'],e['z']);assert e['cx']+q.width/Q/2-P<985,e['x']
    elif k=='big': q,f=big(e,True),big(e,False)
    elif k=='line': q,f=line(e['en'],e['w'],True),line(e['en'],e['w'],False)
    else: q,f=card(e['en'],e['ru'],e['w'],CH_,53,30,q1=True),card(e['en'],e['ru'],e['w'],CH_,53,30)
    EV.append(dict(x=e['cx'] if k=='pill' else e['x'],y=e['y'],a=T(e['t']) if e['t'] else -1,r=r,e=T(e['e']-.02)+.02,q=q,f=f))
c=ctac();EV.append(dict(x=W/2,y=S['ctay'],a=T(S['ctat']),r=None,e=99,q=c,f=c))
def title(t):
    q=3;f=ImageFont.truetype('Druk.ttf',400*q);b=f.getbbox(t['x']);tw_=b[2]-b[0];th=b[3]-b[1];f=ImageFont.truetype('Druk.ttf',round(400*q*t['w']*q/tw_));b=f.getbbox(t['x']);m=40*q
    tr=round(t.get('tr',0)*q);w,h=b[2]-b[0]+2*m+tr*(len(t['x'])-1),b[3]-b[1]+2*m;A=Image.new('L',(w,h),0);D_=ImageDraw.Draw(A)
    for j,ch in enumerate(t['x']): D_.text((m-b[0]+f.getlength(t['x'][:j])+j*tr,m-b[1]-(.30*(h-2*m) if ch=='=' else 0)),ch,font=f,fill=255);a=np.array(A).astype(np.float32)/255
    ty=t['h']*q/(h-2*m);nh=round(h*ty) ;a=cv2.resize(a,(w,nh));mm=round(m*ty);e=1-cv2.erode(a,cv2.getStructuringElement(2,(2*q+3,2*q+3)));e*=a
    H_=np.linspace(0,1,nh)[:,None,None];c=np.array([206,38,66],np.float32)*(1-H_)+np.array([138,20,42],np.float32)*H_;c=c+34*np.exp(-((H_-.38)/.12)**2);c=np.broadcast_to(c,(nh,w,3)).copy();c=c*(1-e[...,None]*.75)+np.array([255,190,190])*e[...,None]*.75
    o=np.zeros((nh,w,4),np.float32);sh=cv2.GaussianBlur(np.roll(np.roll(a,12*q,0),6*q,1),(0,0),11*q)*.7;o[...,3]=sh
    for j in range(9*q,0,-1):
        z=np.roll(np.roll(a,j,0),round(j*.7),1)[...,None];o=o*(1-z)+np.concatenate([np.broadcast_to(np.array([70,8,20],np.float32)/255,(nh,w,3)),np.ones((nh,w,1))],2)*z
    z=a[...,None];o=o*(1-z)+np.concatenate([c/255,np.ones((nh,w,1),np.float32)],2)*z
    o=cv2.resize(o,None,fx=1/q,fy=1/q,interpolation=cv2.INTER_AREA);return o[...,[2,1,0,3]]
for k_ in S['titles']: k_['im']=title(k_)
def back(fr,t):
    k=next((k for k in S['titles'] if (T(k['t']) if k['t'] else 0)<=t<T(k['e']-.02)+.02),None)
    if k is None: return fr
    TI=k['im'];t0=T(k['t']) if k['t'] else 0;v=(t-T(k['hit']))/.4;s=(1+.05*math.sin(math.pi*min(1,max(0,v))))*(1.05-.05*eo((t-t0)/.5))
    h,w=TI.shape[:2];B=cv2.warpAffine(TI,np.float32([[s,0,W/2-w*s/2+3],[0,s,k['y']-h*s/2]]),(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC);al=B[...,3:].clip(0,1);return fr*(1-al)+B[...,:3]*255
HA=handle()
def put(fr,im,x,y,s,al):
    w,h=im.width/Q*s,im.height/Q*s;M=np.float32([[s/Q,0,x-w/2],[0,s/Q,y-h/2]]);x0,y0=max(0,int(x-w/2)-1),max(0,int(y-h/2)-1);x1,y1=min(W,int(x+w/2)+2),min(H,int(y+h/2)+2)
    A=np.array(im).astype(np.float32);A[...,:3]*=A[...,3:]/255;A=cv2.GaussianBlur(A,(0,0),.55);M[0,2]-=x0;M[1,2]-=y0
    B=cv2.warpAffine(A,M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR);k=B[...,3:]/255*al;p=fr[y0:y1,x0:x1];p[:]=np.clip(p*(1-k)+B[...,[2,1,0]]*al+.5,0,255).astype(np.uint8)
cache={}
def overlay(fr,t):
    ha=.95*(1-min(1,max(0,(t-T(S['ctat']))/.2)))
    if ha>0: put(fr,HA,W/2,S['hy'],1,ha)
    for e in EV:
        if not e['a']<=t<e['e']+.12: continue
        u=eo((t-e['a'])/.2);s=.88+.12*u;al=u
        if t>e['e']: al=max(0,1-(t-e['e'])/.12)
        op=e['r'] is not None and t>=e['r']
        if op: v=(t-e['r'])/.36; s*=1+.13*math.sin(math.pi*min(1,v))
        put(fr,e['f'] if op or e['r'] is None else e['q'],e['x'],e['y'],s,al)
# спикер
B=json.load(open('face.json'));fx,fy,fw=B['f'];box=tuple(B['box'])
vg=np.linspace(0,1,H)[:,None,None];DS=((np.arange(H,dtype=np.float32)-1050)/450).clip(0,1)[:,None,None];SH=1-.42*np.clip((vg-.5)/.3,0,1)**1.3
GAM=np.clip(255*(np.arange(256)/255)**S['gamma'],0,255).astype(np.uint8)
class Rd:
    def __init__(s): s.c={}
    def g(s,f,n):
        c,p=s.c.get(f,(None,-9))
        if c is None: c=cv2.VideoCapture(f)
        if p!=n: c.set(1,n)
        ok,im=c.read();assert ok,(f,n);s.c[f]=(c,n+1);return im
rd=Rd()
def speaker(n):
    t=n/30+1e-4
    i=max(j for j,s in enumerate(segs) if s[2]<=t+1e-3);a,b,q=segs[i];f=round(a*30)+n-round(q*30);C=1 if RAW else int(open('chunk.txt').read())
    im=rd.g('src.mp4',f) if RAW else fine(soft(rd.g('src.mp4',f),rd.g(f'r{f//C}.mp4',f%C),S['retouch'],box),box,S['fine'])
    MC=int(open('mchunk.txt').read());al=rd.g(f'a{f//MC}.mp4',f%MC)[...,0];fg=rd.g(f'g{f//MC}.mp4',f%MC)
    z=S['zcta'] if i==len(segs)-1 else S['z'][i%2];z*=1+.03*min(1,(n/30-q)/5);w,h=W/z,H/z
    x0=min(max(fx+S['dx']-w/2,0),W-w);y0=min(max(fy-S['fy']*h,0),H-h)
    M=np.float32([[z,0,-x0*z],[0,z,-y0*z]]);al=cv2.warpAffine(al,M,(W,H),flags=cv2.INTER_CUBIC).astype(np.float32)[...,None]/255;fg=cv2.warpAffine(fg,M,(W,H),flags=cv2.INTER_CUBIC).astype(np.float32)
    fr=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LANCZOS4);fr=cv2.addWeighted(fr,1.12,cv2.GaussianBlur(fr,(0,0),1.6),-.12,0)
    if S['gamma']!=1: Y=cv2.cvtColor(fr,cv2.COLOR_BGR2YCrCb);Y[...,0]=cv2.LUT(Y[...,0],GAM);fr=cv2.cvtColor(Y,cv2.COLOR_YCrCb2BGR)
    p=fr.astype(np.float32);g=p@np.array([.114,.587,.299],np.float32);bg=(p*(1-S['gray'])+g[...,None]*S['gray']*np.array([.98,.97,1.04],np.float32))*S['dim'];bg=p*DS+bg*(1-DS)
    if i<len(segs)-1: bg=back(bg,t)
    e=((al-.85)/.13).clip(0,1);F_=fg*(1-e)+p*e;return ((F_*al+bg*(1-al))*SH).clip(0,255).astype(np.uint8)
def frame(n): fr=speaker(n);overlay(fr,n/30);return fr
m=sys.argv[1]
if m=='audio':
    f='';L=[]
    for i,(a,b,q) in enumerate(segs): f+=f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aformat=channel_layouts=mono,aresample=48000,afade=t=in:d=0.012,afade=t=out:st={b-a-.02:.4f}:d=0.02,adelay={round(q*48000)}S:all=1[s{i}];';L.append(f'[s{i}]')
    f+=''.join(L)+f'amix=inputs={len(L)}:normalize=0,apad=whole_dur={DUR}[o]';subprocess.run(['ffmpeg','-v','error','-y','-i','src.mp4','-filter_complex',f,'-map','[o]','-t',str(DUR),'voice.wav'],check=True)
    from asr import audio,words,tail
    x=audio('voice.wav');words(x,'ru');tail(x[:int(VEND*16000)]);print('длина',DUR,'кадров',N,'таблица',TAB,'cta',CTA)
elif m=='stills':
    ims=[cv2.resize(frame(round(float(t)*30)),(360,640),interpolation=cv2.INTER_AREA) for t in sys.argv[2:]]
    while len(ims)%6: ims.append(ims[0]*0)
    cv2.imwrite('look.jpg',np.vstack([np.hstack(ims[i:i+6]) for i in range(0,len(ims),6)]),[1,90])
elif m=='one': cv2.imwrite(sys.argv[3],frame(round(float(sys.argv[2])*30)))
elif m=='part':
    i,k=int(sys.argv[2]),int(sys.argv[3]);p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','16','-maxrate','14M','-bufsize','22M','-threads','2','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',f'p{i}.mp4'],stdin=subprocess.PIPE)
    for n in (range(int(sys.argv[4]),N) if len(sys.argv)>4 else range(N*i//k,N*(i+1)//k)): p.stdin.write(frame(n).tobytes())
    p.stdin.close();assert p.wait()==0
elif m=='join':
    k=int(sys.argv[2]);open('l.txt','w').write(''.join(f'file p{i}.mp4\n' for i in range(k)));X=[(TAB,'whoosh',.10),(T(S['ctat']),'pop',.14)]
    for e in EV[:-1]: X+=([(e['a'],'pop',.09)] if e['a']>0 else [])+([(e['r'],'click',.16)] if e['r'] else [])
    inp=[];f=''
    for i,(t,s,v) in enumerate(X): inp+=['-i',f'sfx/{s}.wav'];f+=f'[{i+2}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={int(t*1000)}:all=1[x{i}];'
    f+=f'[1:a]loudnorm=I=-15:TP=-2:LRA=9,aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={DUR}[v];[v]'+''.join(f'[x{i}]' for i in range(len(X)))+f'amix=inputs={len(X)+1}:duration=first:normalize=0,alimiter=limit=0.84:level=0[a]'
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','l.txt','-i','voice.wav',*inp,'-filter_complex',f,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-t',str(DUR),'-movflags','+faststart',sys.argv[3]],check=True)
