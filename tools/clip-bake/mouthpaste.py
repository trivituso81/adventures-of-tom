"""tools/clip-bake/mouthpaste.py (polishloop6h): the open-mouth copy of a held video frame for lip sync, pixel-locked (rule E55).
paste_mouth(frame, open_png, closed_png): the two studio pictures differ only at the mouth (the closed one is a mouth-only edit of the open one);
the closed picture's lower face is found in the frame (template match over scales 1.00 to 1.12, the video is 768 wide from a 720 wide picture),
and the open picture's pixels are pasted where the two pictures differ, softened at the edge. Returns (open frame, scale, match score).
Used by ct_frames.py (Controller Toss) and cb_frames.py (Cartridge Blow)."""
import numpy as np, cv2
from PIL import Image
MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))

def paste_mouth(frame, open_png, closed_png, pad=40):
    B = load(open_png); Bc = load(closed_png)
    diff = np.abs(B.astype(int) - Bc.astype(int)).sum(2) > 40
    ys, xs = np.where(diff); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    fy0, fx0 = max(0, y0 - pad * 3), max(0, x0 - pad * 2)
    face = Bc[fy0:y1 + pad, fx0:x1 + pad * 2]
    g = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY); best = None
    for s in np.arange(1.0, 1.12, .005):
        t = cv2.resize(cv2.cvtColor(face, cv2.COLOR_RGB2GRAY), None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        r = cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
        if best is None or mv > best[0]: best = (mv, s, ml)
    mv, s, ml = best
    Bs = cv2.resize(B, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    ds = cv2.resize(diff.astype(np.uint8) * 255, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
    ox = ml[0] - int(round(fx0 * s)); oy = ml[1] - int(round(fy0 * s))
    m = cv2.GaussianBlur(cv2.dilate(ds, np.ones((7, 7), np.uint8)), (9, 9), 0).astype(float)[..., None] / 255.0
    H, W = frame.shape[:2]; op = frame.astype(float).copy()
    ya, xa = max(0, oy), max(0, ox); yb, xb = min(H, oy + Bs.shape[0]), min(W, ox + Bs.shape[1])
    src = Bs[ya - oy:yb - oy, xa - ox:xb - ox].astype(float); mm = m[ya - oy:yb - oy, xa - ox:xb - ox]
    op[ya:yb, xa:xb] = op[ya:yb, xa:xb] * (1 - mm) + src * mm
    op = op.round().clip(0, 255).astype(np.uint8); op[np.all(frame == MAG, axis=2)] = MAG
    return op, s, mv
