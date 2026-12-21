# retouch.py IN OUT  -> soft skin on the face only + light lipstick (MediaPipe face landmarks)
import sys, subprocess, cv2, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
IN, OUT = sys.argv[1], sys.argv[2]
W, H, FPS = 1080, 1920, 30
OVAL = [10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
LIPO = [61,146,91,181,84,17,314,405,321,375,291,409,270,269,267,0,37,39,40,185]
LIPI = [78,95,88,178,87,14,317,402,318,324,308,415,310,311,312,13,82,81,80,191]
EYEL = [33,7,163,144,145,153,154,155,133,173,157,158,159,160,161,246]
EYER = [362,382,381,380,374,373,390,249,263,466,388,387,386,385,384,398]
BRL = [70,63,105,66,107,55,65,52,53,46]; BRR = [300,293,334,296,336,285,295,282,283,276]
opt = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'face_landmarker.task')),
                                   running_mode=vision.RunningMode.VIDEO, num_faces=1)
lm = vision.FaceLandmarker.create_from_options(opt)
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', IN, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', IN,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', OUT], stdin=subprocess.PIPE)
prev = None; n = 0; hits = 0
while True:
    buf = dec.stdout.read(W * H * 3)
    if len(buf) < W * H * 3: break
    f = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    small = cv2.resize(f, (W // 2, H // 2))
    r = lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(small, cv2.COLOR_BGR2RGB)), int(n * 1000 / FPS))
    if r.face_landmarks:
        P = np.array([[p.x * W, p.y * H] for p in r.face_landmarks[0]], np.float32)
        prev = P if prev is None or np.abs(prev - P).mean() > 25 else prev * 0.5 + P * 0.5   # light smoothing against jitter
        P = prev.astype(np.int32); hits += 1
        x0, y0 = max(0, P[:, 0].min() - 40), max(0, P[:, 1].min() - 40)
        x1, y1 = min(W, P[:, 0].max() + 40), min(H, P[:, 1].max() + 40)
        roi = f[y0:y1, x0:x1]; o = np.array([x0, y0])
        def poly(idx, val, m):
            cv2.fillPoly(m, [P[idx] - o], val)
        skin = np.zeros(roi.shape[:2], np.uint8); poly(OVAL, 255, skin)
        for idx in (EYEL, EYER, BRL, BRR, LIPO):
            hole = np.zeros_like(skin); poly(idx, 255, hole); hole = cv2.dilate(hole, np.ones((15, 15), np.uint8)); skin[hole > 0] = 0
        skin = cv2.GaussianBlur(skin, (31, 31), 0).astype(np.float32)[..., None] / 255 * 0.8
        sm = cv2.bilateralFilter(roi, 9, 38, 9)
        out = roi.astype(np.float32) * (1 - skin) + sm.astype(np.float32) * skin
        lips = np.zeros(roi.shape[:2], np.uint8); poly(LIPO, 255, lips); poly(LIPI, 0, lips)
        lips = cv2.GaussianBlur(lips, (7, 7), 0).astype(np.float32) / 255 * 0.7
        lab = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
        lab[..., 1] += 24 * lips; lab[..., 2] += 4 * lips; lab[..., 0] -= 10 * lips   # rose lipstick, slightly deeper
        f[y0:y1, x0:x1] = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    enc.stdin.write(f.tobytes()); n += 1
enc.stdin.close(); enc.wait()
print('frames', n, 'face found', hits)
