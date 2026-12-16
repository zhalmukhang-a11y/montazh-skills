# Кадрирование 9:16 с плавными зумами, размытые фоны под вставки, вспышка-глитч → work/base.mp4
import cv2,json,subprocess,numpy as np
E=json.load(open("work/edl.json"));D=json.load(open("work/data.json"));P=D["plan"];sp=E["dur"]
N=int(round(D["dur"]*30));fx,fy=E["face"]
BASE=1.22;FACE_Y=800   # масштаб и высота лица в кадре
def sm(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def Z(t):
    z=BASE+0.06*min(t,sp)/sp+0.15*(1-sm(t/0.45))
    for a in P["zoom"]: z+=0.12*sm((t-a+0.05)/0.25)*(1-sm((t-a-1.6)/0.6))
    return z
cap=cv2.VideoCapture("work/cut.mov");cap2=cv2.VideoCapture("work/tail.mov")
W,H=1080,1920
p=subprocess.Popen(["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","14","-preset","fast","-pix_fmt","yuv420p","work/base.mp4"],stdin=subprocess.PIPE)
last=None
for i in range(N):
    ok,fr=cap.read()
    if not ok:
        ok2,f2=cap2.read(); fr=f2 if ok2 else last
    last=fr;t=i/30;z=Z(t)
    M=np.float32([[z,0,W/2-fx*z],[0,z,FACE_Y-fy*z]])
    out=cv2.warpAffine(fr,M,(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
    if any(b["t0"]<=t<b["t1"] for b in P["blur"]):
        s=cv2.GaussianBlur(cv2.resize(out,(270,480)),(0,0),9)
        out=(cv2.resize(s,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32)*0.5).astype(np.uint8)
    for g in P["glitch"]:
        k=int(round((t-g)*30))
        if 0<=k<3:
            sh=[14,8,4][k];o=out.copy();o[:,sh:,2]=out[:,:-sh,2];o[:,:-sh,0]=out[:,sh:,0]
            out=cv2.addWeighted(o,1.0,np.full_like(o,255),[0.25,0.12,0.05][k],0)
    p.stdin.write(out.tobytes())
p.stdin.close();p.wait();print("ok",N,"кадров")
