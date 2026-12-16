# Режет исходник по work/edl.json → work/cut.mov (+ цвет, чистка звука), work/tail.mov (спокойный кадр под CTA)
import json,subprocess
E=json.load(open("work/edl.json"));sp=E["spans"]
COL="eq=brightness=0.035:contrast=1.05:saturation=1.07:gamma=1.07,colorbalance=rs=0.02:bs=-0.02:rm=0.02:bm=-0.015,unsharp=5:5:0.4"
fc="";cat=""
for i,(s,e) in enumerate(sp):
    d=e-s
    fc+=f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS,fps=30[v{i}];[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-0.015:.3f}:d=0.015[a{i}];"
    cat+=f"[v{i}][a{i}]"
fc+=f"{cat}concat=n={len(sp)}:v=1:a=1[cv][ca];[cv]{COL}[vo];[ca]highpass=f=80,afftdn=nf=-25,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,aresample=48000[ao]"
F=["ffmpeg","-hide_banner","-loglevel","error","-y"]
subprocess.run(F+["-i",E["src"],"-filter_complex",fc,"-map","[vo]","-map","[ao]","-c:v","libx264","-crf","14","-preset","fast","-pix_fmt","yuv420p","-c:a","pcm_s16le","work/cut.mov"],check=True)
subprocess.run(F+["-ss",str(E["tail_from"]),"-t",str(E["tail_sec"]+0.2),"-i",E["src"],"-vf","fps=30,"+COL,"-an","-c:v","libx264","-crf","14","-preset","fast","work/tail.mov"],check=True)
print("ok")
