import sys,json,numpy as np,cv2,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
k=int(sys.argv[1])
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_buffer=open('models/selfie_segmenter.tflite','rb').read()),output_confidence_masks=True))
for j,(n,c,*_) in enumerate(json.load(open('meta.json'))):
  if j%4!=k: continue
  prev=None
  for f in range(n,n+c):
    b=cv2.imread(f'media/frames/{f:05d}.jpg');h,w=b.shape[:2]
    # тек бас-иық аймағы шаршы — дәлірек
    y0,y1=480,1560
    crop=cv2.cvtColor(b[y0:y1],cv2.COLOR_BGR2RGB)
    m=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.resize(crop,(512,512)))).confidence_masks[0].numpy_view().squeeze().copy()
    m=cv2.resize(m,(w,y1-y0),interpolation=cv2.INTER_CUBIC)
    m=cv2.ximgproc.guidedFilter(b[y0:y1],m.astype(np.float32),12,60)
    if prev is not None:m=.65*m+.35*prev
    prev=m
    a=np.zeros((h,w),np.float32);a[y0:y1]=np.clip((m-.35)/.4,0,1)
    a[y1:]=0; a[y1-120:y1]*=np.linspace(1,0,120)[:,None]
    cv2.imwrite(f'media/mask/{f:05d}.png',np.dstack([b,(a*255).astype(np.uint8)]),[cv2.IMWRITE_PNG_COMPRESSION,1])
