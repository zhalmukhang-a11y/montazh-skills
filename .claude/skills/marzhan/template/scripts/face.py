# Находит центр лица (в пикселях исходника). Запуск: python3 scripts/face.py input/видео.mov 30
import cv2,sys,subprocess
t=sys.argv[2] if len(sys.argv)>2 else "5"
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-ss",t,"-i",sys.argv[1],"-frames:v","1","work/face.jpg"],check=True)
im=cv2.imread("work/face.jpg");g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
c=cv2.CascadeClassifier(cv2.data.haarcascades+'haarcascade_frontalface_default.xml')
f=sorted(c.detectMultiScale(g,1.1,5,minSize=(80,80)),key=lambda r:-r[2])
if not f: print("лицо не найдено — посмотри work/face.jpg и задай face вручную");sys.exit(1)
x,y,w,h=f[0];print(f'"face":[{x+w//2},{y+h//2}],  # размер {w}px, кадр {im.shape[1]}x{im.shape[0]}')
