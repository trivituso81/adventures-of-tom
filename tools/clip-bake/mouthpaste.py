"""tools/clip-bake/mouthpaste.py (polishloop6h): the open-mouth copy of a held video frame for lip sync, pixel-locked (rule E55).
paste_mouth(frame, open_png, closed_png): the two studio pictures differ only at the mouth (the closed one is a mouth-only edit of the open one);
the closed picture's lower face is found in the frame (template match over scales 1.00 to 1.12, the video is 768 wide from a 720 wide picture),
and the open picture's pixels are pasted where the two pictures differ, softened at the edge. Returns (open frame, scale, match score).
Used by gg_bake.py (Controller Toss and Cartridge Blow).

animpace1d (card c-animpace1, Tom's override O1: the spoken line starts over active action): paste_mouth_locked(frame, open_png, closed_png) makes the open-mouth copy of a MOVING
picture (a bridge frame), so a moving part can carry the mouth (parts[].talk). It places the mouth like paste_mouth, then checks that place with a second, independent match (the
closed keyframe's own lips and the beard right around them, found by themselves within 26 px) and moves the paste onto it when that lock is sure. It answers the measurements of the
picture with the copy: the distance between the two matches before the correction (the registration error, in video pixels), the two scores, the seam level (how much the copy
differs from the frame in the soft edge of the paste) and how much of the open mouth the frame's own outline cuts off. best_of() tries several keyframe pairs and keeps the surest."""
import os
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


# ---------- animpace1d: the open-mouth copy of a moving picture ----------
LOCK = 0.75   # a lip match at least this sure moves the paste onto it

def _diff(B, Bc): return np.abs(B.astype(int) - Bc.astype(int)).sum(2) > 40

def _place(frame, Bc, diff, pad=40):
    """paste_mouth's own placement: the closed picture's lower face found in the frame over scales 1.00 to 1.12. Answers (scale, score, ox, oy, mouth box)."""
    ys, xs = np.where(diff); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    fy0, fx0 = max(0, y0 - pad * 3), max(0, x0 - pad * 2); face = cv2.cvtColor(Bc[fy0:y1 + pad, fx0:x1 + pad * 2], cv2.COLOR_RGB2GRAY)
    g = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY); best = None
    for s in np.arange(1.0, 1.12, .005):
        t = cv2.resize(face, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        r = cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
        if best is None or mv > best[0]: best = (mv, s, ml)
    mv, s, ml = best
    return float(s), float(mv), ml[0] - int(round(fx0 * s)), ml[1] - int(round(fy0 * s)), (int(x0), int(y0), int(x1), int(y1))

def _lock(frame, Bc, s, ox, oy, box, grow=14, search=26):
    """The second match: the closed keyframe's lips and the beard right around them, found by themselves near where _place put them. Answers (dx, dy, score)."""
    x0, y0, x1, y1 = box; t = cv2.resize(cv2.cvtColor(Bc[y0 - grow:y1 + grow, x0 - grow:x1 + grow], cv2.COLOR_RGB2GRAY), None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    px = ox + int(round((x0 - grow) * s)); py = oy + int(round((y0 - grow) * s)); g = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
    ya, xa = max(0, py - search), max(0, px - search); win = g[ya:py + search + t.shape[0], xa:px + search + t.shape[1]]
    if win.shape[0] < t.shape[0] or win.shape[1] < t.shape[1]: return 0, 0, 0.0
    r = cv2.matchTemplate(win, t, cv2.TM_CCOEFF_NORMED); _, mv, _, ml = cv2.minMaxLoc(r)
    return int(ml[0] + xa - px), int(ml[1] + ya - py), float(mv)

def paste_mouth_locked(frame, open_png, closed_png, pad=40):
    """(open frame, info). info: key pictures, scale, score (the face match), lock (the lip match), err (video pixels between the two matches), dx, dy (the correction made),
    seam (mean change of the frame in the soft edge of the paste, 0 to 255), cut (pixels of the open mouth the frame's own outline cuts off: the outline never changes, rule E55)."""
    B = load(open_png); Bc = load(closed_png); diff = _diff(B, Bc)
    s, mv, ox, oy, box = _place(frame, Bc, diff, pad); dx, dy, lk = _lock(frame, Bc, s, ox, oy, box)
    err = float(np.hypot(dx, dy)); moved = lk >= LOCK
    if moved: ox += dx; oy += dy
    Bs = cv2.resize(B, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); ds = cv2.resize(diff.astype(np.uint8) * 255, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
    m = cv2.GaussianBlur(cv2.dilate(ds, np.ones((7, 7), np.uint8)), (9, 9), 0).astype(float) / 255.0
    H, W = frame.shape[:2]; M = np.zeros((H, W)); S = np.zeros((H, W, 3))
    ya, xa = max(0, oy), max(0, ox); yb, xb = min(H, oy + Bs.shape[0]), min(W, ox + Bs.shape[1])
    M[ya:yb, xa:xb] = m[ya - oy:yb - oy, xa - ox:xb - ox]; S[ya:yb, xa:xb] = Bs[ya - oy:yb - oy, xa - ox:xb - ox]
    bg = np.all(frame == MAG, axis=2)
    op = (frame * (1 - M[..., None]) + S * M[..., None]).round().clip(0, 255).astype(np.uint8); op[bg] = MAG
    band = (M > .02) & (M < .5) & ~bg
    seam = float(np.abs(op.astype(int) - frame.astype(int)).max(2)[band].mean()) if band.any() else 0.0
    cut = int(((M > .5) & bg & (np.abs(S - MAG).sum(2) > 60)).sum())
    return op, {'open': os.path.basename(open_png), 'scale': round(s, 3), 'score': round(mv, 3), 'lock': round(lk, 3), 'err': round(err, 2), 'dx': dx if moved else 0, 'dy': dy if moved else 0,
                'locked': bool(moved), 'seam': round(seam, 2), 'cut': cut}

def best_of(frame, pairs):
    """pairs: [(open_png, closed_png), ...]. The copy from the pair whose closed face is found surest in the frame."""
    out = None
    for o, c in pairs:
        r = paste_mouth_locked(frame, o, c)
        if out is None or r[1]['score'] > out[1]['score']: out = r
    return out
