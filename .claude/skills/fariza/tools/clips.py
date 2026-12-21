import json,subprocess,os
E=json.load(open('edl.json'));os.makedirs('clips',exist_ok=True)
Z=[1.0,1.12,1.04,1.16];zi=0;z=1.0;lst=[]
for k,c in enumerate(E['clips']):
    d=c['e']-c['s']
    if k>0 and d>=1.0: zi+=1;z=Z[zi%4]
    if k==0: zex=f"(1.03+0.15*pow(max(0\\,1-t/0.7)\\,2))"
    else: zex=f"({z}+0.03*t/{d:.3f})"
    vf=(f"crop=1080:1760:0:0,scale=w='trunc(1178*{zex}/2)*2':h=-2:eval=frame:flags=bicubic,crop=1080:1920:(iw-1080)/2:(ih-1920)*0.4,"
        "eq=contrast=1.05:brightness=0.025:saturation=1.07,curves=all='0/0 0.5/0.55 1/1',unsharp=5:5:0.35,fps=30,format=yuv420p")
    af=f"aresample=48000,afade=t=in:d=0.012,afade=t=out:st={d-0.015:.4f}:d=0.015,apad=whole_dur={d:.4f}"
    out=f"clips/c{k:03d}.mp4";lst.append(f"file '{out}'")
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',f"{c['s']:.3f}",'-t',f"{d+0.2:.4f}",'-i',__import__('sys').argv[1],'-frames:v',str(round(d*30)),'-t',f"{d:.4f}",
      '-vf',vf,'-af',af,'-c:v','libx264','-crf','15','-preset','veryfast','-c:a','pcm_s16le','-ar','48000','-ac','2',out.replace('.mp4','.mov')],check=True)
    lst[-1]=f"file '{out.replace('.mp4','.mov')}'"
open('clips.txt','w').write('\n'.join(lst))
print('done',len(lst))
