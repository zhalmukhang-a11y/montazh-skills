# Голос + тихий пэд (приглушается под речь) + звуки на вставках → work/mix.wav, −14 LUFS
import json,subprocess
D=json.load(open("work/data.json"));P=D["plan"]
ev=[(0.05,"whoosh",0.7),(0.55,"pop",0.35),(0.85,"boom",0.6)]
for b in P["blur"]: ev+=[(b["t0"]-0.12,"whoosh",0.9),(b["t0"]+0.45,"boom",0.6),(b["t0"]+0.4,"pop",0.3)]
if P["crowd"]["t0"]>0: ev+=[(P["crowd"]["t0"]-0.12,"whoosh",0.9),(P["crowd"]["t0"],"boom",0.7),(P["crowd"]["t0"]+0.3,"ding",0.3)]
if P["coins"]["t0"]>0:
    ev+=[(P["coins"]["t0"]+d,"pop",0.5) for d in (0,0.15,0.3,0.45)]+[(P["coins"]["t0"]+0.1,"ding",0.4)]
ev+=[(z-0.05,"whoosh",0.3) for z in P["zoom"]]
ct=D["cta"]["t0"];ev+=[(ct-0.1,"whoosh",0.8),(ct+0.6,"pop",0.35),(ct+0.9,"boom",0.5),(ct+1.4,"click",0.9),(ct+1.45,"ding",0.6)]
ins=["-i","work/cut.mov","-i","work/sfx/pad.wav"];fc=[];lab=[]
for i,(t,n,v) in enumerate(ev):
    ins+=["-i",f"work/sfx/{n}.wav"];ms=int(max(0,t)*1000)
    fc.append(f"[{i+2}:a]volume={v},adelay={ms}|{ms},aformat=channel_layouts=stereo[s{i}]");lab.append(f"[s{i}]")
dur=D["dur"]
fc+=[f"[0:a]aformat=channel_layouts=stereo,apad=whole_dur={dur},asplit[v1][v2]",
 f"[1:a]atrim=0:{dur},volume=0.22,afade=t=in:d=1,afade=t=out:st={dur-1.2}:d=1.2,aformat=channel_layouts=stereo[m]",
 "[m][v2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md]",
 f"[v1][md]{''.join(lab)}amix=inputs={len(ev)+2}:normalize=0,atrim=0:{dur},loudnorm=I=-14:TP=-1.5:LRA=9[out]"]
subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y",*ins,"-filter_complex",";".join(fc),"-map","[out]","-ar","48000","-c:a","pcm_s16le","work/mix.wav"],check=True);print("ok")
