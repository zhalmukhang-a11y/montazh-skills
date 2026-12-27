import cv2,json,numpy as np,mediapipe as mp
from mediapipe.tasks.python import vision,BaseOptions
fl=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path='face_landmarker.task')));c=cv2.VideoCapture('src.mp4');L=c.get(7)/30;B=[]
for t in np.linspace(.03*L,.95*L,60):
    c.set(1,int(t*30));im=c.read()[1];q=fl.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=cv2.cvtColor(im,cv2.COLOR_BGR2RGB))).face_landmarks
    if q: p=np.array([[l.x*1080,l.y*1920] for l in q[0]]);B.append([*p.min(0),*p.max(0)])
B=np.array(B);m=np.median(B,0);w=m[2]-m[0];k=w*.75
json.dump({'f':[(m[0]+m[2])/2,(m[1]+m[3])/2,w],'box':[int(max(0,B[:,1].min()-k)),int(B[:,3].max()+k),int(max(0,B[:,0].min()-k)),int(min(1080,B[:,2].max()+k))]},open('face.json','w'));print(len(B),open('face.json').read())
