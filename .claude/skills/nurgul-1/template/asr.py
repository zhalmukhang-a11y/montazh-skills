import onnx_asr,numpy as np,onnxruntime as ort,subprocess
def audio(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
def words(x,lang='kk-ru',step=15):
    so=ort.SessionOptions(); so.intra_op_num_threads=4
    m=onnx_asr.load_model('gigaam-multilingual-v2-e2e-rnnt','gigm',sess_options=so).with_timestamps()
    D=len(x)/16000; b=[0.]
    while D-b[-1]>step+4:   # режем в самом тихом месте
        b.append(min((float(np.abs(x[int((t-.1)*16000):int((t+.1)*16000)]).mean()),float(t)) for t in np.arange(b[-1]+step-3,b[-1]+step+3,.05))[1])
    b.append(D); W=[]
    for a,e in zip(b,b[1:]):
        r=m.recognize(x[int(a*16000):int(e*16000)],sample_rate=16000,language=lang); print(f'[{a:.1f}-{e:.1f}] {r.text}',flush=True); new=True
        for t,ts in zip(r.tokens,r.timestamps):
            if new or t.startswith((' ','▁')): W.append([round(a+ts,2),round(a+ts+.1,2),t.strip(' ▁')]); new=False
            else: W[-1][2]+=t; W[-1][1]=round(a+ts+.1,2)
    return W
def tail(x):   # конец ролика: одно короткое окно может скрыть обрывок следующего слова, поэтому четыре
    so=ort.SessionOptions(); so.intra_op_num_threads=4
    m=onnx_asr.load_model('gigaam-multilingual-v2-e2e-rnnt','gigm',sess_options=so); D=len(x)/16000
    for w in (2,2.6,3.5,5): print('  КОНЕЦ:',m.recognize(x[int(max(0,D-w)*16000):].copy(),sample_rate=16000,language='ru'))
