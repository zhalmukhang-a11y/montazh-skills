# python3 matte.py часть всего -> a{i}.mp4 (маска), g{i}.mp4 (чистый передний план)
import cv2,sys,subprocess,numpy as np,onnxruntime as ort
i,k=int(sys.argv[1]),int(sys.argv[2]);c=cv2.VideoCapture('src.mp4');N=int(c.get(7));lim=int(sys.argv[3]) if len(sys.argv)>3 else None
so=ort.SessionOptions();so.intra_op_num_threads=1;s=ort.InferenceSession('mat/rvm_mobilenetv3_fp32.onnx',so)
q=(N+k-1)//k;a,b=i*q,min(N,(i+1)*q)
if lim: a+=lim;b=a+8
st=max(0,a-10);c.set(1,st);r=[np.zeros((1,1,1,1),np.float32)]*4
E=lambda f,p,crf:subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt',p,'-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf',crf,'-threads','1','-pix_fmt','yuv420p',f],stdin=subprocess.PIPE)
A,G=E(f'a{i}.mp4','gray','10'),E(f'g{i}.mp4','bgr24','14')
for n in range(st,b):
    ok,im=c.read()
    if not ok: print('стоп',n);break
    x=(im[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None]
    f,p,*r=s.run(None,{'src':x,'r1i':r[0],'r2i':r[1],'r3i':r[2],'r4i':r[3],'downsample_ratio':np.array([.3],np.float32)})
    if n>=a: A.stdin.write((p[0,0]*255+.5).astype(np.uint8).tobytes());G.stdin.write((f[0].transpose(1,2,0)[...,::-1]*255+.5).clip(0,255).astype(np.uint8).tobytes())
for p in(A,G): p.stdin.close();assert p.wait()==0
print('готово',a,b)
