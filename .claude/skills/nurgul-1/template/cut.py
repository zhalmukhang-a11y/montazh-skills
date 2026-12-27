import json,sys
R=json.load(open('rough.json'))[sys.argv[1]]
f=''.join(f'[0:v]trim=start_frame={round(a*30)}:end_frame={round(b*30)},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={b-a-.01:.4f}:d=0.01[a{i}];' for i,(a,b) in enumerate(R))
print(f+''.join(f'[v{i}][a{i}]' for i in range(len(R)))+f'concat=n={len(R)}:v=1:a=1[v][q];[q]loudnorm=I=-15:TP=-1.5,aresample=48000[a]')
