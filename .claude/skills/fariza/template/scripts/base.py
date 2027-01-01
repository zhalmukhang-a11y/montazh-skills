# work/cut.mp4 + work/plan.json -> work/base.mp4: свет, плавные зумы к лицу, ч/б, размытая финальная карточка
import json, subprocess
P = json.load(open('work/plan.json')); D = json.load(open('work/subs.json'))['duration']; END = P.get('end_len', 2.8)
fx, fy = P.get('face_x', 0.55), P.get('face_y', 0.45)
def bump(a, b, A, r=0.35):
    s = f"min(clip((T-{a})/{r},0,1),clip(({b}-T)/{r},0,1))"
    return f"{A}*({s}*{s}*(3-2*{s}))"
Z0 = P.get('z0', 1)  # постоянное приближение: обрезает ноги внизу
z = (f"{Z0}+" + "+".join(bump(*x) for x in P.get('zooms', [])) if P.get('zooms') else f"{Z0}").replace("T", "(in/30)")
bw = "+".join(f"between(t,{a},{b})" for a, b in P.get('bw', [])) or "0"
fc = (f"[0:v]eq=brightness=0.025:contrast=1.05:saturation=1.06:gamma=1.04,"
      f"zoompan=z='{z}':x='iw*{fx}-iw*{fx}/zoom':y='ih*{fy}-ih*{fy}/zoom':d=1:s=1080x1920:fps=30,hue=s=0:enable='{bw}',"
      f"fps=30,trim=0:{D},setpts=PTS-STARTPTS[m];[m]split[m1][m2];[m2]reverse,trim=end_frame=1,setpts=PTS-STARTPTS,"
      f"loop=loop={int(END*30)}:size=1,setpts=N/30/TB,boxblur=40:3,eq=brightness=-0.12[e];[m1][e]concat=n=2:v=1:a=0[v];"
      f"[0:a]atrim=0:{D},apad=pad_dur={END}[a]")
subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", "work/cut.mp4", "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
                "-t", str(D + END), "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "work/base.mp4"], check=True)
print("work/base.mp4 готов")
