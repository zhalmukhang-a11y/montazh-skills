# Вставки за спиной: фон студии выше кресла заменяется видео (plan.json: ins=[{a,b,f,x}])
# Маска сглаживается по времени окном ±R кадров (без запаздывания) — края не мерцают.
import json, subprocess, numpy as np, cv2, os, collections, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
P = json.load(open('work/plan.json')); INS = P.get('ins', [])
if not INS: raise SystemExit
W, H, FPS, FADE, R = 1080, 1920, 30, 0.35, 4
SW, SH = 540, 960
ZH = 1380  # высота зоны видео (выше кресла): ролик вписывается целиком по высоте
TL = os.environ.get('TL', '.')
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=os.path.join(TL, 'seg.tflite')), output_confidence_masks=True))
def reader(path, vf, ss=0):
    return subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', path, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
if not os.path.exists('work/base_rt.mp4'): os.replace('work/base.mp4', 'work/base_rt.mp4')
src = reader('work/base_rt.mp4', 'null')
out = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
    '-i', 'work/base_rt.mp4', '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', '-c:a', 'copy', 'work/base_b.mp4'], stdin=subprocess.PIPE)
zone = np.clip((1330 - np.arange(H)) / 220, 0, 1)[:, None].astype(np.float32)
shade = (1 - 0.75 * np.clip((np.arange(H) - 900) / 400, 0, 1))[:, None, None].astype(np.float32)
wts = np.array([R + 1 - abs(k) for k in range(-R, R + 1)], np.float32)
def act_at(t): return next((x for x in INS if x['a'] - FADE <= t < x['b'] + FADE), None)
def mask(fr):
    r = seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)))
    bg = r.confidence_masks[0].numpy_view()[..., 0].astype(np.float32)
    return cv2.resize(bg, (SW, SH), interpolation=cv2.INTER_AREA)
buf = collections.deque()   # (i, frame, mask|None)
cur = None; rd = None; i = 0; done = False
def emit(j):
    global cur, rd
    idx, fr, _ = buf[j]; t = idx / FPS; act = act_at(t)
    if act is None: out.stdin.write(fr.tobytes()); return
    if act is not cur:
        if rd: rd.kill()
        cur = act
        rd = reader(act['f'], f"fps={FPS},scale={W}:{ZH}:force_original_aspect_ratio=increase,crop={W}:{ZH}:(iw-{W})*{act.get('x',0.5)}:(ih-{ZH})/2,pad={W}:{H}:0:0:black,eq=brightness=-0.04:saturation=1.05,gblur=sigma=2.5", act.get('o', 0))
    bb = rd.stdout.read(W * H * 3)
    b = np.frombuffer(bb, np.uint8).reshape(H, W, 3) if len(bb) == W * H * 3 else fr
    ms, ws = [], []
    for k in range(-R, R + 1):
        if 0 <= j + k < len(buf) and buf[j + k][2] is not None: ms.append(buf[j + k][2]); ws.append(wts[k + R])
    bg = np.average(np.stack(ms), axis=0, weights=ws)
    bg = cv2.morphologyEx(bg, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    bg = np.clip((bg - 0.25) / 0.45, 0, 1); bg = cv2.GaussianBlur(bg, (0, 0), 2.5)
    bg = cv2.resize(bg, (W, H), interpolation=cv2.INTER_LINEAR)
    k = min(1, (t - act['a'] + FADE) / FADE, (act['b'] + FADE - t) / FADE)
    a = (bg * zone[:, :1] * max(0, k))[..., None]
    out.stdin.write((fr.astype(np.float32) * (1 - a) + b.astype(np.float32) * shade * a).astype(np.uint8).tobytes())
nemit = 0
while True:
    raw = src.stdout.read(W * H * 3)
    if len(raw) < W * H * 3: break
    fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3); t = i / FPS
    need = any(x['a'] - FADE - 0.3 <= t < x['b'] + FADE + 0.3 for x in INS)
    buf.append((i, fr, mask(fr) if need else None)); i += 1
    while nemit <= i - 1 - R:
        emit(nemit - buf[0][0]); nemit += 1
    while len(buf) > 2 * R + 1 and buf[0][0] < nemit - R: buf.popleft()
while nemit < i:
    emit(nemit - buf[0][0]); nemit += 1
out.stdin.close(); out.wait(); os.replace('work/base_b.mp4', 'work/base.mp4'); print('broll ok', len(INS), i)
