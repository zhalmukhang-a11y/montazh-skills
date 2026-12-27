import cv2,numpy as np
# Gentle pore/shine softening on skin only: eyes, brows, lips and hair are left alone
def fine(im,box,k):
    y0,y1,x0,x1=box; p=im[y0:y1,x0:x1]; Y=cv2.cvtColor(p,cv2.COLOR_BGR2YCrCb).astype(np.float32); y,cr,cb=Y[...,0],Y[...,1],Y[...,2]
    m=((y>95)&(cr>138)&(cr<168)&(cb<128)).astype(np.float32); m=cv2.erode(m,np.ones((5,5))); m=cv2.GaussianBlur(m,(0,0),4)
    h=y-cv2.GaussianBlur(y,(0,0),2.6); h=np.clip(h,-14,14); Y[...,0]=y-k*m*h
    o=im.copy(); o[y0:y1,x0:x1]=cv2.cvtColor(np.clip(Y+.5,0,255).astype(np.uint8),cv2.COLOR_YCrCb2BGR); return o
