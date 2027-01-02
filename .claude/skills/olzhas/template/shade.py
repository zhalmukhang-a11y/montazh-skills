# Баланың бетіне жеңіл көлеңке: from shade import shade;  shade(кадр_BGR, cx, cy, r)  r — бет радиусы, px
# DK — қараңғылығы: .62 бекітілген («слегка ғана»). .5 тым қара, .74 бет танылып қалады.
import cv2,numpy as np
def shade(g,cx,cy,r):
  # жұмсақ көлеңке: бет бұлыңғыр + сәл қараңғы, ескі қара дақ ағартылады
  H,W=g.shape[:2];R=int(r*2.2);x0,x1,y0,y1=max(0,cx-R),min(W,cx+R),max(0,cy-R),min(H,cy+R)
  z=g[y0:y1,x0:x1];h,w=z.shape[:2];yy,xx=np.mgrid[0:h,0:w].astype(np.float32);d=np.hypot((xx+x0-cx)/1.05,yy+y0-cy)/r
  k=4;sm=cv2.resize(z,(w//k,h//k),interpolation=cv2.INTER_AREA);m=(cv2.resize(d,(w//k,h//k))<1.0).astype(np.uint8)*255
  lum=cv2.cvtColor(sm,cv2.COLOR_BGR2GRAY);blob=((lum<48)&(m>0)).astype(np.uint8)*255;blob=cv2.dilate(blob,np.ones((7,7),np.uint8))&m
  if (blob>0).sum()>.02*(m>0).sum(): sm=cv2.inpaint(sm,m,9,cv2.INPAINT_TELEA)
  b=cv2.GaussianBlur(sm,(0,0),r/k*.3);b=cv2.resize(b,(w,h),interpolation=cv2.INTER_CUBIC).astype(np.float32)
  L=b.mean(2,keepdims=True);b=(b*.55+np.float32([128,140,158])*.45)*DK
  a=np.clip((1.3-d)/.68,0,1);a=(a*a*(3-2*a))[...,None]
  z[:]=np.clip(z*(1-a)+b*a,0,255).astype(np.uint8)
DK=.62
