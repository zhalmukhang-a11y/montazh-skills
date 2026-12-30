# Вставки за спиной: фон студии выше кресла заменяется видео (plan.json: ins=[{a,b,f,o}])
import json, subprocess, numpy as np, cv2, os, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
P = json.load(open('work/plan.json')); INS = P.get('ins', [])
if not INS: raise SystemExit
W, H, FPS, FADE = 1080, 1920, 30, 0.3
TL = os.environ.get('TL', '.')
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=os.path.join(TL, 'seg.tflite')), output_confidence_masks=True))
def reader(path, vf):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
if not os.path.exists('work/base_rt.mp4'): os.replace('work/base.mp4', 'work/base_rt.mp4')
src = reader('work/base_rt.mp4', 'null')
out = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
    '-i', 'work/base_rt.mp4', '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'copy', 'work/base_b.mp4'], stdin=subprocess.PIPE)
yy = np.linspace(0, 1, H)[:, None]
zone = np.clip((1330 - np.arange(H)) / 220, 0, 1)[:, None].astype(np.float32)  # выше кресла
shade = (1 - 0.75 * np.clip((np.arange(H) - 900) / 400, 0, 1))[:, None, None].astype(np.float32)  # видео темнеет книзу
cur = None; rd = None; prev = None; i = 0
while True:
    buf = src.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3); t = i / FPS; i += 1
    act = next((x for x in INS if x['a'] - FADE <= t < x['b'] + FADE), None)
    if act is None:
        out.stdin.write(fr.tobytes()); prev = None; continue
    if act is not cur:
        if rd: rd.kill()
        cur = act
        rd = reader(act['f'], f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-{W})*{act.get('x',0.5)}:0,eq=brightness=-0.04:saturation=1.05,gblur=sigma=2.5")
        subprocess.run(['true'])
    bb = rd.stdout.read(W * H * 3)
    b = np.frombuffer(bb, np.uint8).reshape(H, W, 3) if len(bb) == W * H * 3 else fr
    r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)))
    bg = r.confidence_masks[0].numpy_view()[..., 0].astype(np.float32)
    bg = cv2.GaussianBlur(np.clip((bg - 0.2) / 0.45, 0, 1), (0, 0), 3)
    if prev is not None: bg = 0.6 * bg + 0.4 * prev
    prev = bg
    k = min(1, (t - act['a'] + FADE) / FADE, (act['b'] + FADE - t) / FADE)
    a = (bg * zone[:, :1] * max(0, k))[..., None]
    o = (fr.astype(np.float32) * (1 - a) + b.astype(np.float32) * shade * a).astype(np.uint8)
    out.stdin.write(o.tobytes())
out.stdin.close(); out.wait(); os.replace('work/base_b.mp4', 'work/base.mp4'); print('broll ok', len(INS))
