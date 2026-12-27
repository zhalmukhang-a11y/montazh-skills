import json,numpy as np,onnx_asr,onnxruntime as ort
from asr import audio
from concurrent.futures import ThreadPoolExecutor
x=audio('src30.mp4').copy();W=json.load(open('words.json'))
so=ort.SessionOptions();so.intra_op_num_threads=4
m=onnx_asr.load_model('gigaam-multilingual-v2-e2e-rnnt','gigm',sess_options=so)
def seg(a,b):
    s=x[int(a*16000):int(b*16000)].copy();P=[]
    for k in range(0,len(s)-800,160):
        q=s[k:k+800]-s[k:k+800].mean();
        if q.std()<.0012: continue
        r=np.correlate(q,q,'full')[799:];r=r/(r[0]+1e-9);l=np.argmax(r[45:230])+45
        if r[l]>.6:P.append(round(k/16000+a+.025,2)*1000+0*l if 0 else (round(k/16000+a+.025,2),int(16000/l)))
    return s,P
G=[(8.9,12.1),(13.6,14.3),(15.4,16.4),(22.6,23.5),(28.8,29.5),(32.9,34.3),(38.1,39.8),(41.0,42.3),(44.6,46.1),(47.1,47.7),(48.9,49.8),(56.2,57.6),(58.9,60.1),(65.7,66.4),(67.5,69.4),(72.0,73.5),(77.4,79.8),(81.6,84.1),(85.8,87.1),(91.1,92.0),(95.3,97.3),(97.5,98.5),(98.8,99.5),(99.8,102.5),(103.9,105.3),(111.2,114.5)]
for a,b in G:
    s,P=seg(a,b);pk=np.abs(s).max();t=m.recognize(np.concatenate([np.zeros(3200,np.float32),s*min(20,.5/pk),np.zeros(3200,np.float32)]).astype(np.float32),sample_rate=16000,language='ru')
    lv=[int(20*np.log10(s[int(i*1600):int(i*1600)+1600].std()+1e-6)) for i in range(int((b-a)*10))]
    print(f'{a}-{b} pk{pk:.3f} «{t}» lv{lv}\n   low:',[p for p in P if p[1]<165][::4])
