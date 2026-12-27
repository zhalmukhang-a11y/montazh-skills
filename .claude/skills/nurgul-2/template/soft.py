import cv2,numpy as np
# Light retouch: only fine/mid wrinkle shading in luminance; skin colour and face relief stay original
def soft(src,ret,a,box,sg=9):
    A=cv2.cvtColor(src,cv2.COLOR_BGR2YCrCb).astype(np.float32); B=cv2.cvtColor(ret,cv2.COLOR_BGR2GRAY).astype(np.float32)
    y0,y1,x0,x1=box
    d=(B-A[...,0])[y0:y1,x0:x1]; d=d-cv2.GaussianBlur(d,(0,0),sg)
    e=np.zeros_like(d); e[40:-40,40:-40]=1; e=cv2.GaussianBlur(e,(0,0),14)
    A[y0:y1,x0:x1,0]+=a*d*e
    return cv2.cvtColor(np.clip(A+.5,0,255).astype(np.uint8),cv2.COLOR_YCrCb2BGR)
