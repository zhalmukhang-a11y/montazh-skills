# Режим «естественный макияж» (основной, одобрен): морщины убраны, складки смягчены (объём лица сохранён), тон выровнен, лоб гладкий до волос и под прядями (по цвету кожи), межбровье, глаза защищены целиком, текстура и резкость сохранены, лёгкий лифтинг, помада. Музыка: bgm тихо (-13 dB + sidechain).
# Ретушь «Улболсын»: тегіс тері + табиғи қызыл ерін. Запуск: python3 retouch.py in.mp4 out.mp4 face_landmarker.task [секунд_для_превью]
import sys, subprocess, numpy as np, cv2
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

SRC, DST, MODEL = sys.argv[1], sys.argv[2], sys.argv[3]
LIMIT = float(sys.argv[4]) if len(sys.argv) > 4 else None  # seconds for preview
_pr = subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate','-of','csv=p=0',SRC],capture_output=True,text=True).stdout.strip().split(',')
W, H = int(_pr[0]), int(_pr[1]); _n, _d = _pr[2].split('/'); FPS = round(int(_n) / int(_d), 3)

OVAL = [10,338,297,332,284,251,389,356,454,323,361,288,397,365,379,378,400,377,152,148,176,149,150,136,172,58,132,93,234,127,162,21,54,103,67,109]
L_EYE = [33,246,161,160,159,158,157,173,133,155,154,153,145,144,163,7]
R_EYE = [263,466,388,387,386,385,384,398,362,382,381,380,374,373,390,249]
L_BROW = [70,63,105,66,107,55,65,52,53,46]
R_BROW = [300,293,334,296,336,285,295,282,283,276]
LIPS = [61,185,40,39,37,0,267,269,270,409,291,375,321,405,314,17,84,181,91,146]
INNER = [78,191,80,81,82,13,312,311,310,415,308,324,318,402,317,14,87,178,88,95]
LIPK = 0.7
STRENGTH = 0.9
TEXTURE = 1.0
BRIGHT = 0.05
MID_KEEP = 0.5
EVEN = 0.6
SHARP = 0.45
NECK = 0.4
EYE_TEX = 0.7
LIFT = 0.025
JAW = [132,58,172,136,150,149,176,148,152,377,400,378,379,365,397,288,361]
NOSTR = [98, 97, 2, 326, 327, 294, 278, 48, 64]

lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=MODEL), running_mode=vision.RunningMode.VIDEO, num_faces=1))

dec = ['ffmpeg','-v','error','-i',SRC] + (['-t',str(LIMIT)] if LIMIT else []) + ['-f','rawvideo','-pix_fmt','bgr24','-']
enc = ['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
       '-i',SRC,'-map','0:v','-map','1:a?','-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p',
       '-c:a','copy','-shortest','-movflags','+faststart',DST]
pin = subprocess.Popen(dec, stdout=subprocess.PIPE)
pout = subprocess.Popen(enc, stdin=subprocess.PIPE)

prev_pts = None
i = 0
fs = W * H * 3
while True:
    buf = pin.stdout.read(fs)
    if len(buf) < fs: break
    img = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
    rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    res = lm.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), int(i * 1000 / FPS))
    if res.face_landmarks:
        pts = np.array([[p.x * W, p.y * H] for p in res.face_landmarks[0]], np.float32)
        if prev_pts is not None and np.abs(pts - prev_pts).mean() < 25:
            pts = 0.5 * pts + 0.5 * prev_pts  # temporal smoothing of mask
        prev_pts = pts
        P = lambda idx: pts[idx].astype(np.int32)
        fw = np.linalg.norm(pts[454] - pts[234])
        x0, y0 = pts[:, 0].min(), pts[:, 1].min()
        x1, y1 = pts[:, 0].max(), pts[:, 1].max()
        pad = int(fw * 0.35)
        cx0, cy0 = max(0, int(x0) - pad), max(0, int(y0) - pad)
        cx1, cy1 = min(W, int(x1) + pad), min(H, int(y1 + fw * 0.75))
        off = np.array([cx0, cy0])
        if LIFT > 0:
            cr8 = img[cy0:cy1, cx0:cx1]
            hh_, ww_ = cr8.shape[:2]
            gy, gx = np.mgrid[0:hh_, 0:ww_].astype(np.float32)
            dxm = np.zeros_like(gx); dym = np.zeros_like(gy)
            ctr = pts[1] - off; sg2 = 2 * (fw * 0.11) ** 2
            for j in JAW:
                pj = pts[j] - off
                d = (ctr - pj); d = d / (np.linalg.norm(d) + 1e-6)
                mv = d * fw * LIFT + np.array([0, -fw * LIFT * 0.5])
                tgt = pj + mv
                wgt = np.exp(-((gx - tgt[0]) ** 2 + (gy - tgt[1]) ** 2) / sg2)
                dxm += wgt * mv[0]; dym += wgt * mv[1]
            nrm = np.maximum(1.0, np.sqrt(dxm ** 2 + dym ** 2) / (fw * LIFT * 1.2))
            dxm /= nrm; dym /= nrm
            lg = np.zeros((hh_, ww_), np.float32)
            cv2.fillPoly(lg, [cv2.convexHull((pts[LIPS] - off).astype(np.int32))], 1.0)
            lg = cv2.dilate(lg, None, iterations=max(1, int(fw * 0.06)))
            lg = cv2.GaussianBlur(lg, (0, 0), fw * 0.04)
            dxm *= (1 - lg); dym *= (1 - lg)
            img[cy0:cy1, cx0:cx1] = cv2.remap(cr8, gx - dxm, gy - dym, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        crop = img[cy0:cy1, cx0:cx1].astype(np.float32) / 255.0
        Q = lambda idx: (pts[idx] - off).astype(np.int32)
        h, w = crop.shape[:2]
        m = np.zeros((h, w), np.float32)
        cv2.fillPoly(m, [Q(OVAL)], 1.0)
        # neck area under the chin, restricted by skin colour
        chin = pts[152] - off
        neck = np.zeros_like(m)
        nw = fw * 0.42
        cv2.fillPoly(neck, [np.array([[chin[0]-nw, chin[1]-fw*0.25],[chin[0]+nw, chin[1]-fw*0.25],
                                      [chin[0]+nw*1.1, chin[1]+fw*0.5],[chin[0]-nw*1.1, chin[1]+fw*0.5]], np.int32)], 1.0)
        ycc = cv2.cvtColor((crop * 255).astype(np.uint8), cv2.COLOR_BGR2YCrCb)
        skin = cv2.inRange(ycc, (40, 141, 85), (255, 178, 125)).astype(np.float32) / 255
        skin = cv2.GaussianBlur(skin, (0, 0), 3)
        neck_m = neck * skin * (1 - m)
        hole = np.zeros_like(m)
        for poly, dil in ((L_BROW, .05), (R_BROW, .05), (LIPS, .0), (NOSTR, .0)):
            q = Q(poly)
            c = q.mean(0)
            q2 = (c + (q - c) * (1 + dil * 4)).astype(np.int32)
            cv2.fillPoly(hole, [cv2.convexHull(q2)] if poly in (L_BROW, R_BROW) else [q2], 1.0)
        hole = cv2.dilate(hole, None, iterations=max(1, int(fw * 0.012)))
        # eyes: protect only the eye itself (lashes/lid line), so wrinkles around it get smoothed
        eye = np.zeros_like(m)
        for poly in (L_EYE, R_EYE): cv2.fillPoly(eye, [Q(poly)], 1.0)
        # protect the whole eye with lashes and lid line (bigger upward), so eyes stay crisp and the same size
        eye_hole = np.zeros_like(m)
        for poly in (L_EYE, R_EYE):
            q = Q(poly).astype(np.float32); c = q.mean(0)
            q2 = c + (q - c) * np.array([1.18, 1.6], np.float32) + np.array([0, -fw * 0.008], np.float32)
            cv2.fillPoly(eye_hole, [q2.astype(np.int32)], 1.0)
        eye_hole = cv2.dilate(eye_hole, None, iterations=max(1, int(fw * 0.012)))
        hole = np.maximum(hole, eye_hole)
        ring = cv2.dilate(eye, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(fw*0.40)|1, int(fw*0.32)|1)))
        ring = np.clip(ring - eye_hole, 0, 1)
        ring = ring * (1 - cv2.dilate(hole - eye_hole, None, iterations=2).clip(0, 1))
        oval_soft = cv2.GaussianBlur(cv2.erode(m, None, iterations=max(1, int(fw * 0.02))), (0, 0), fw * 0.03)
        hole_soft = cv2.GaussianBlur(hole, (0, 0), fw * 0.01)
        m = np.clip(oval_soft * (1 - hole_soft), 0, 1)
        neck_m = cv2.GaussianBlur(neck_m, (0, 0), fw * 0.03)
        lip_hard = np.zeros_like(m); cv2.fillPoly(lip_hard, [Q(LIPS)], 1.0)
        lip_guard = cv2.GaussianBlur(cv2.dilate(lip_hard, None, iterations=max(1, int(fw*0.02))), (0, 0), fw*0.01)
        m = m * (1 - lip_guard)
        m = m * skin.clip(0.35, 1) if False else m
        # natural retouch: remove wrinkles (mid frequencies), keep real skin texture (fine detail) almost fully
        fine = crop - cv2.GaussianBlur(crop, (0, 0), 1.5)
        r = max(4, int(fw * 0.03))
        base = cv2.ximgproc.guidedFilter(crop, crop, r, 0.004)
        # flatten deep folds (nasolabial, marionette, under-eye shadow): reduce mid-scale shading inside skin only
        hm = (m > 0.5).astype(np.float32)
        sg = fw * 0.045
        large = cv2.GaussianBlur(base * hm[..., None], (0, 0), sg) / (cv2.GaussianBlur(hm, (0, 0), sg)[..., None] + 1e-4)
        large = np.where(hm[..., None] > 0, large, base)
        base = large + MID_KEEP * (base - large)
        smooth = base + TEXTURE * fine
        smooth = smooth + BRIGHT * (1 - smooth) * 1.4 * smooth
        # foundation effect: even out skin colour (redness, blotches) without touching light/shade detail
        lab = cv2.cvtColor(np.clip(smooth, 0, 1), cv2.COLOR_BGR2LAB)
        hm2 = (m > 0.5).astype(np.float32); sgc = fw * 0.05
        for ch in (1, 2):
            avg = cv2.GaussianBlur(lab[..., ch] * hm2, (0, 0), sgc) / (cv2.GaussianBlur(hm2, (0, 0), sgc) + 1e-4)
            lab[..., ch] = np.where(hm2 > 0, lab[..., ch] * (1 - EVEN) + avg * EVEN, lab[..., ch])
        smooth = cv2.cvtColor(lab, cv2.COLOR_LAB2BGR)
        a = (m * STRENGTH + neck_m * NECK)[..., None]
        out = crop * (1 - a) + smooth * a
        # crow's feet / under-eye: stronger wrinkle removal, texture still kept
        r2 = max(4, int(fw * 0.035))
        sm2 = cv2.ximgproc.guidedFilter(crop, crop, r2, 0.03)
        sm2 = cv2.ximgproc.guidedFilter(sm2, sm2, r2, 0.03) + EYE_TEX * fine
        sm2 = sm2 + BRIGHT * (1 - sm2) * 1.6 * sm2
        rg = (cv2.GaussianBlur(ring, (0, 0), fw * 0.012) * (1 - cv2.GaussianBlur(eye_hole, (0, 0), fw * 0.003)) * 1.0)[..., None]
        out = out * (1 - rg) + sm2 * rg
        # forehead: fully smooth (like the 'beauty' version) — strong wrinkle removal, texture kept
        by = min(pts[L_BROW][:, 1].min(), pts[R_BROW][:, 1].min()) - off[1] - fw * 0.025
        fh = np.zeros_like(m); cv2.fillPoly(fh, [Q(OVAL)], 1.0)
        fh[int(max(0, by)):, :] = 0
        # glabella (vertical lines between the brows) down to the nose bridge
        gl = Q([107, 55, 193, 168, 417, 285, 336, 9])
        cv2.fillPoly(fh, [cv2.convexHull(gl)], 1.0)
        fh = cv2.erode(fh, None, iterations=max(1, int(fw * 0.015)))
        # extend forehead up to the hairline: area above the landmark oval, skin-coloured pixels only (hair excluded)
        top_idx = [127, 162, 21, 54, 103, 67, 109, 10, 338, 297, 332, 284, 251, 389, 356]
        tp = (pts[top_idx] - off).astype(np.float32)
        cxy = (pts[1] - off).astype(np.float32)
        up = tp + (tp - cxy) * np.array([0.15, 0.7], np.float32)
        ext = np.zeros_like(fh)
        cv2.fillPoly(ext, [np.vstack([tp, up[::-1]]).astype(np.int32)], 1.0)
        ext[int(max(0, by)):, :] = 0
        ycc2 = cv2.cvtColor((np.clip(crop, 0, 1) * 255).astype(np.uint8), cv2.COLOR_BGR2YCrCb)
        sk = cv2.inRange(ycc2, (70, 136, 78), (255, 184, 130)).astype(np.float32) / 255
        sk = cv2.morphologyEx(sk, cv2.MORPH_OPEN, None, iterations=2)
        sk = cv2.erode(sk, None, iterations=max(1, int(fw * 0.004)))
        fh = np.maximum(fh, ext * sk)
        fh = cv2.GaussianBlur(fh, (0, 0), fw * 0.02)
        bf = cv2.ximgproc.guidedFilter(crop, crop, max(4, int(fw * 0.04)), 0.02)
        hmf = (fh > 0.3).astype(np.float32); sgf = fw * 0.06
        lf = cv2.GaussianBlur(bf * hmf[..., None], (0, 0), sgf) / (cv2.GaussianBlur(hmf, (0, 0), sgf)[..., None] + 1e-4)
        lf = np.where(hmf[..., None] > 0, lf, bf)
        bf = lf + 0.2 * (bf - lf) + 0.75 * fine
        bf = bf + BRIGHT * (1 - bf) * 1.4 * bf
        fa = (fh * 0.97)[..., None]
        out = out * (1 - fa) + bf * fa
        # clarity: unsharp mask over the face (eyes, brows, lips, skin texture) so it looks crisp, not blurred
        face_all = np.zeros_like(m); cv2.fillPoly(face_all, [Q(OVAL)], 1.0)
        face_all = cv2.GaussianBlur(cv2.dilate(face_all, None, iterations=max(1, int(fw*0.02))), (0, 0), fw * 0.03)[..., None]
        usm = out + SHARP * (out - cv2.GaussianBlur(out, (0, 0), 1.3))
        out = out * (1 - face_all) + usm * face_all
        # lip colour: outer lips minus inner mouth -> richer red
        inner = np.zeros_like(m); cv2.fillPoly(inner, [Q(INNER)], 1.0)
        lm_ = np.clip(lip_hard - cv2.dilate(inner, None, iterations=2), 0, 1)
        lm_ = cv2.GaussianBlur(lm_, (0, 0), max(1.5, fw * 0.006))[..., None]
        o8 = np.clip(out * 255, 0, 255).astype(np.uint8)
        hsv = cv2.cvtColor(o8, cv2.COLOR_BGR2HSV).astype(np.float32)
        hh = hsv[..., 0]; hh = np.where(hh > 90, hh - 180, hh)
        hsv[..., 0] = (hh * 0.4 + (-2) * 0.6) % 180
        hsv[..., 1] = np.clip(hsv[..., 1] * 1.65 + 18, 0, 255)
        hsv[..., 2] = hsv[..., 2] * 0.88
        red = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32) / 255
        out = out * (1 - lm_ * LIPK) + red * (lm_ * LIPK)
        img[cy0:cy1, cx0:cx1] = np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)
    pout.stdin.write(img.tobytes())
    i += 1
    if i % 300 == 0: print(i, flush=True)
pout.stdin.close(); pout.wait(); print('done', i)
