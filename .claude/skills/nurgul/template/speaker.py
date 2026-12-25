import cv2,json,sys,subprocess,numpy as np,mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
from soft import soft
from fine import fine
k=sys.argv[1]; C=json.load(open('cuts.json'))[k]['segs']; SOFT=json.load(open('plan.json')).get('retouch',.6);PL=json.load(open('plan.json')); FINE=PL.get('fine',.2); GAM=np.clip(255*(np.arange(256)/255)**PL.get('gamma',1.),0,255).astype(np.uint8); CH=int(open('chunk.txt').read()); W,H=1080,1920; K=2; PT,NP=(int(v) for v in sys.argv[2:4])
enc=lambda fn,pf,crf:subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt',pf,'-s',f'{W*K}x{H*K}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf',crf,'-pix_fmt','yuv420p',fn],stdin=subprocess.PIPE)
sc=cv2.VideoCapture('src30.mp4')
# лицо: медиана по кадрам -> кадрирование и зона ретуши
fl=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='face_landmarker.task')))
B=[]
for a,b,_ in C:
    for t in np.linspace(a+.1,b-.1,4):
        sc.set(1,int(t*30)); ok,im=sc.read(); q=fl.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB))).face_landmarks if ok else None
        if q: p=np.array([[l.x*W,l.y*H] for l in q[0]]); B.append([*p.min(0),*p.max(0)])
assert B,'лицо не найдено'
B=np.array(B); x0_,y0_,x1_,y1_=np.median(B,0); fw,fx,fy=x1_-x0_,(x0_+x1_)/2,(y0_+y1_)/2
m=fw*.75; box=(int(max(0,B[:,1].min()-m)),int(min(H,B[:,3].max()+m)),int(max(0,B[:,0].min()-m)),int(min(W,B[:,2].max()+m)))
FACE=341; Z=[max(1.,min(1.9,v/fw)) for v in (FACE,FACE*.907)]
o=enc(f'spk_{k}_{PT}.mp4','bgr24','14'); om=enc(f'msk_{k}_{PT}.mp4','gray','24'); n=0
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='selfie_segmenter.tflite'),output_confidence_masks=True))
print(k,'лицо',int(fx),int(fy),'ширина',int(fw),'зум',[round(z,2) for z in Z],'зона',box)
TOT=sum(round(b*30)-round(a*30) for a,b,_ in C); acc=0
for i,(a,b,_) in enumerate(C):
    f0,f1=round(a*30),round(b*30); mine=acc*NP//TOT==PT; acc+=f1-f0
    if not mine: continue
    if i==len(C)-1: f1+=12
    f=f0; sc.set(1,f0)
    while f<f1:
        c=f//CH; cap=cv2.VideoCapture(f'r{c}.mp4'); cap.set(1,f-c*CH)
        while f<f1 and f//CH==c:
            ok,im=cap.read(); assert ok,f
            ok,sr=sc.read(); assert ok,f
            im=fine(soft(sr,im,SOFT,box),box,FINE)
            z=Z[i%2]*(1+.045*(f-f0)/max(150,f1-f0)); w,h=W/z,H/z
            cx,cy=fx-.13*fw,fy+.17*h; x0=min(max(cx-w/2,0),W-w); y0=min(max(cy-h/2,0),H-h)
            fr=cv2.warpAffine(im,np.float32([[z*K,0,-x0*z*K],[0,z*K,-y0*z*K]]),(W*K,H*K),flags=cv2.INTER_LANCZOS4)
            fr=cv2.addWeighted(fr,1.12,cv2.GaussianBlur(fr,(0,0),3.2),-.12,0); Y=cv2.cvtColor(fr,cv2.COLOR_BGR2YCrCb); Y[...,0]=cv2.LUT(Y[...,0],GAM); fr=cv2.cvtColor(Y,cv2.COLOR_YCrCb2BGR)
            s=cv2.cvtColor(cv2.resize(fr,(432,768),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)
            mk=np.squeeze(seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=s)).confidence_masks[0].numpy_view())
            mk=cv2.resize(cv2.GaussianBlur(np.clip((cv2.resize(mk,(W,H))-.4)/.3,0,1),(0,0),2),(W*K,H*K))
            o.stdin.write(fr.tobytes()); mb=(mk*255).astype(np.uint8).tobytes(); om.stdin.write(mb); f+=1; n+=1
        cap.release()
for p in (o,om): p.stdin.close(); assert p.wait()==0
print(k,'кадров',n)
