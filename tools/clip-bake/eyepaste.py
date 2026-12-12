"""tools/clip-bake/eyepaste.py (kfkc2): open eyes and brows of a keyframe pasted on the frames of a clip where the video shuts them, following the face (free; the same idea as mouthpaste.py).
find_face(frame, kf): where the keyframe's forehead, nose and cheeks are in the frame (template match over scales 1.00 to 1.12) -> (scale, offset, score).
eyes_open(frame, kf, find): the share of the keyframe's dark eye pixels (iris and pupil, below the brow line) that the frame has at its matched place; low means shut.
paste_eyes(frame, kf): the keyframe's brows and eyes pasted in a soft ellipse where the frame's eyes are. Returns (frame, scale, score).
Boxes are in kc-A's 720 x 1280 picture: face template x 270 to 420, y 360 to 545; eye patch x 268 to 402, y 428 to 503."""
import numpy as np, cv2
from PIL import Image
MAG = np.array([255, 0, 255])
FACE = (270, 360, 420, 545); EYE = (268, 428, 402, 503); IRIS_Y = (458, 500)
load = lambda p: np.array(Image.open(p).convert('RGB'))

def find_face(frame, K):
    g = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY); kg = cv2.cvtColor(K, cv2.COLOR_RGB2GRAY)
    t0 = kg[FACE[1]:FACE[3], FACE[0]:FACE[2]]; best = None
    for s in np.arange(1.0, 1.12, .01):
        t = cv2.resize(t0, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        r = cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
        if best is None or mv > best[0]: best = (mv, s, ml)
    mv, s, ml = best
    return s, (ml[0] - FACE[0] * s, ml[1] - FACE[1] * s), mv

def _dark(img, s, off):
    x0, y0 = int(round(off[0] + EYE[0] * s)), int(round(off[1] + IRIS_Y[0] * s)); x1, y1 = int(round(off[0] + EYE[2] * s)), int(round(off[1] + IRIS_Y[1] * s))
    z = img[y0:y1, x0:x1].astype(int); fig = ~np.all(z == MAG, axis=2)
    return float(((z.sum(2) < 230) & fig).sum())

def eyes_open(frame, K, found):
    s, off, mv = found; a = _dark(K, 1.0, (0, 0)); b = _dark(frame, s, off)
    return b / max(1.0, a)

def paste_eyes(frame, K, found=None):
    s, off, mv = found or find_face(frame, K)
    ex0, ey0, ex1, ey1 = EYE; patch = K[ey0:ey1, ex0:ex1]
    pw, ph = patch.shape[1], patch.shape[0]
    yy, xx = np.mgrid[0:ph, 0:pw]; m = np.clip((1 - (((xx - pw / 2) / (pw / 2 * .94)) ** 2 + ((yy - ph / 2) / (ph / 2 * .9)) ** 2)) / .3, 0, 1)
    ps = cv2.resize(patch, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); ms = cv2.resize(m, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)[..., None]
    ox, oy = int(round(off[0] + ex0 * s)), int(round(off[1] + ey0 * s)); H, W = frame.shape[:2]
    out = frame.astype(float).copy(); fig = ~np.all(frame == MAG, axis=2)[..., None]
    ya, xa = max(0, oy), max(0, ox); yb, xb = min(H, oy + ps.shape[0]), min(W, ox + ps.shape[1])
    src = ps[ya - oy:yb - oy, xa - ox:xb - ox].astype(float); mm = ms[ya - oy:yb - oy, xa - ox:xb - ox] * fig[ya:yb, xa:xb]
    out[ya:yb, xa:xb] = out[ya:yb, xa:xb] * (1 - mm) + src * mm
    return out.round().clip(0, 255).astype(np.uint8), s, mv
