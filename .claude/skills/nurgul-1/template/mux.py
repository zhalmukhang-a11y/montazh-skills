import json,subprocess,sys
k,out=sys.argv[1:]; S=json.load(open(f'sfx_{k}.json')); d=json.load(open('cuts.json'))[k]['dur']+3.6
inp=['-i',f'vid_{k}.mp4','-i',f'voice_{k}.wav','-i',f'bgm_{k}.wav']; f=[];m=''
for i,(t,n,v) in enumerate(S):
    inp+=['-i',f'eng/sfx/{n}.wav']; f.append(f'[{i+3}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={max(0,int(t*1000))}:all=1[x{i}]'); m+=f'[x{i}]'
f.append(f'{m}amix=inputs={len(S)}:normalize=0[fx]')
f.append(f'[1:a]aformat=sample_rates=48000:channel_layouts=stereo,loudnorm=I=-15:TP=-2:LRA=9,aresample=48000,apad=whole_dur={d},asplit=2[v][sc]')
f.append(f'[2:a]aresample=48000,volume=-14dB,afade=t=out:st={d-1.2}:d=1.2[mu];[mu][sc]sidechaincompress=threshold=0.03:ratio=4:attack=80:release=600[md]')
f.append('[v][md][fx]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.84:level=0[a]')
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',';'.join(f),'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-t',str(d),'-movflags','+faststart',f'{out}'],check=True)
