# in.mp4 -> src.mp4: у кадров с цветной вспышкой цвет берём у соседей, яркость своя
import subprocess,numpy as np
from chroma import bad
S=1080*1920*3//2;Y=1080*1920;N,B=bad('in.mp4')
# вспышка брака повторяется через равное число кадров; одиночные всплески — это жесты и склейки, их не трогаем
g=np.diff(B) if len(B)>2 else [];ok=len(g) and np.mean(np.abs(g-np.median(g))<=1)>.7;B=set(B) if ok else set()
r=subprocess.Popen(['ffmpeg','-v','error','-i','in.mp4','-pix_fmt','yuv420p','-f','rawvideo','-'],stdout=subprocess.PIPE)
w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1080x1920','-r','30','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-i','-','-i','in.mp4','-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','9','-g','30','-pix_fmt','yuv420p','-c:a','copy','src.mp4'],stdin=subprocess.PIPE)
def rd():
    b=r.stdout.read(S);return np.frombuffer(b,np.uint8).copy() if len(b)==S else None
n=0;pv=None;cur=rd()
while cur is not None:
    nx=rd()
    if n in B: a=[x[Y:].astype(np.uint16) for x in(pv,nx) if x is not None];cur[Y:]=(sum(a)//len(a)).astype(np.uint8)
    w.stdin.write(cur.tobytes());pv,cur=cur,nx;n+=1
w.stdin.close();assert w.wait()==0;print('кадров',n,'исправлено вспышек',len(B))
