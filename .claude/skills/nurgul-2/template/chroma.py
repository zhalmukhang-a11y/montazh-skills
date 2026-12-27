# python3 chroma.py видео -> номера кадров с цветной вспышкой (брак экспорта: сиреневые пятна на лице)
import cv2,numpy as np,subprocess,sys
def bad(f):
    p=subprocess.Popen(['ffmpeg','-v','error','-i',f,'-vf','scale=270:480','-pix_fmt','yuv444p','-f','rawvideo','-'],stdout=subprocess.PIPE);D=[]
    while True:
        b=p.stdout.read(270*480*3)
        if len(b)<270*480*3: break
        q=np.frombuffer(b,np.uint8).reshape(3,480,270)[1:,:310].astype(np.float32);D.append(sum(np.abs(c-cv2.GaussianBlur(c,(0,0),6)).mean() for c in q))
    D=np.array(D);n=len(D);m=np.array([np.median(np.r_[D[max(0,i-4):i],D[i+1:i+5]]) for i in range(n)]);return n,np.where(D>m*1.12)[0].tolist()
if __name__=='__main__': n,b=bad(sys.argv[1]);print(sys.argv[1],'кадров',n,'вспышек',len(b),b[:40])
