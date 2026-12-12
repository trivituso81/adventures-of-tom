#!/usr/bin/env python3
"""Sneaky Nose Boop keyframe prep (rosekf1l, 2026-12-11). Free, no fal spend. Same method as bbp_prep.py.

  python3 -I tools/polish/snb_prep.py <anchor image> <dir with the four Gemini files> <out dir>

1. Anchor: resize to 720x1280 (box filter), snap border-connected grey to exact #808080, shift so the lowest sole is row 1097.
2. snb-A and snb-B: same resize and snap, then shifted (dx on the feet x-centre, dy on the feet row) to the anchor, at most 6 px;
   a frame further off stops the script and prints the measurements.
3. snb-Bopen: registered to snb-B on the upper face, only the mouth and jaw pasted onto snb-B (hard outer edge, 4 px inner feather),
   every pixel outside the mask asserted identical to snb-B.
4. snb-prop-speedarrow: resized and snapped only.
The file mapping (Gemini name to keyframe) is MAP below, confirmed by Tom 2026-12-11."""
import sys, os, json
import numpy as np, cv2
from PIL import Image

ANCHOR, Z, OUT = sys.argv[1], sys.argv[2].rstrip('/') + '/', sys.argv[3]
FEET = 1097
MAP = {'snb-A': 'Gemini_Generated_Image_jpf9pjjpf9pjjpf9.jpeg',
       'snb-B': 'Gemini_Generated_Image_jpf9pjjpf9pjjpf9(1).jpeg',
       'snb-Bopen': 'Gemini_Generated_Image_ocftgbocftgbocft.jpeg',
       'snb-prop-speedarrow': 'Gemini_Generated_Image_jpf9pjjpf9pjjpf9(2).jpeg'}

def load(p):
    im = Image.open(p).convert('RGB')
    if im.size != (720, 1280): im = im.resize((720, 1280), Image.BOX)
    return np.asarray(im).copy()
def snap(a, tol=14):
    near = (np.abs(a.astype(int) - 128).max(axis=2) <= tol).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    out = a.copy(); out[np.isin(lab, list(border))] = 128
    return out
def feet(a, band=40):
    fg = (np.abs(a.astype(int) - 128).max(axis=2) > 14)
    rows = np.where(fg.sum(1) > 3)[0]; t, b = int(rows.min()), int(rows.max())
    cols = np.where(fg[b - band:b + 1].sum(0) > 0)[0]
    return t, b, float((cols.min() + cols.max()) / 2)
def shift(a, dx, dy):
    out = np.full_like(a, 128); h, w = a.shape[:2]
    ys = slice(max(0, dy), min(h, h + dy)); yd = slice(max(0, -dy), min(h, h - dy))
    xs = slice(max(0, dx), min(w, w + dx)); xd = slice(max(0, -dx), min(w, w - dx))
    out[ys, xs] = a[yd, xd]; return out

os.makedirs(OUT, exist_ok=True)
rep = {}
# 1. anchor
raw = snap(load(ANCHOR)); t0, b0, x0 = feet(raw)
anchor = shift(raw, 0, FEET - b0); it, ib, ix = feet(anchor)
assert ib == FEET
rep['studio-rose-silly-idle-grey'] = dict(before=dict(top=t0, feet=b0, fx=x0), shift=dict(dx=0, dy=FEET - b0), after=dict(top=it, feet=ib, h=ib - it + 1, fx=ix))
Image.fromarray(anchor).save(OUT + '/studio-rose-silly-idle-grey.png')
# 2. A and B
imgs = {}
for k in ('snb-A', 'snb-B'):
    a = snap(load(Z + MAP[k])); t, b, x = feet(a)
    dy = FEET - b; dx = int(round(ix - x))
    rep[k] = dict(before=dict(top=t, feet=b, h=b - t + 1, fx=x), want_shift=dict(dx=dx, dy=dy))
    if abs(dx) > 6 or abs(dy) > 6:
        print(json.dumps(rep, indent=1)); sys.exit('STOP: %s is more than 6 px off the anchor (dx %d, dy %d)' % (k, dx, dy))
    a = shift(a, dx, dy); t2, b2, x2 = feet(a); imgs[k] = a
    rep[k].update(shift=dict(dx=dx, dy=dy), after=dict(top=t2, feet=b2, h=b2 - t2 + 1, fx=x2))
# 3. mouth only
B = imgs['snb-B']
O = snap(load(Z + MAP['snb-Bopen']))
best = None
for dy in range(-3, 4):
    for dx in range(-3, 4):
        S = shift(O, dx, dy); d = np.abs(S[360:500].astype(int) - B[360:500].astype(int)).mean()
        if best is None or d < best[0]: best = (d, dx, dy)
_, odx, ody = best
O = shift(O, odx, ody)   # registered against the already shifted snb-B, so this is Bopen's whole shift
rep['snb-Bopen-registration'] = dict(dx=odx, dy=ody, snb_B_shift=rep['snb-B']['shift'])
D = np.abs(O.astype(int) - B.astype(int)).max(axis=2).astype(np.float32)
Dm = cv2.GaussianBlur(D, (0, 0), 2.0)
roi = np.zeros(D.shape, bool); roi[540:650, 225:410] = True
m0 = ((Dm > 18) & roi).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m0, connectivity=8)
keep = [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 20]
pts = np.column_stack(np.where(np.isin(lab, keep)))[:, ::-1].astype(np.int32)
M = np.zeros(D.shape, np.uint8); cv2.fillConvexPoly(M, cv2.convexHull(pts), 1)
M = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
cnts, _ = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); M2 = np.zeros_like(M); cv2.drawContours(M2, cnts, -1, 1, -1); M = M2
ys, xs = np.where(M > 0)
rep['mouth_mask'] = dict(px=int(M.sum()), bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])
dist = cv2.distanceTransform(M, cv2.DIST_L2, 3); alpha = np.clip(dist / 4.0, 0, 1)[..., None]
comp = (B * (1 - alpha) + O * alpha).round().astype(np.uint8)
outside = M == 0
assert (comp[outside] == B[outside]).all(); rep['outside_mask_identical_to_B'] = True; rep['outside_px'] = int(outside.sum())
resid = np.abs(O.astype(int) - comp.astype(int)).max(axis=2)
rep['residual_vs_open_inside_mask_over_25'] = int(((resid > 25) & (M > 0)).sum())
# 4. prop
P = snap(load(Z + MAP['snb-prop-speedarrow']))
fg = (np.abs(P.astype(int) - 128).max(axis=2) > 14); rows = np.where(fg.sum(1) > 3)[0]; cols = np.where(fg.sum(0) > 3)[0]
rep['snb-prop-speedarrow'] = dict(top=int(rows.min()), bottom=int(rows.max()), x=[int(cols.min()), int(cols.max())])
for name, arr in [('snb-A', imgs['snb-A']), ('snb-B', B), ('snb-Bopen', comp), ('snb-prop-speedarrow', P)]:
    Image.fromarray(arr).save(f'{OUT}/{name}.png')
    c = [tuple(int(v) for v in arr[y, x]) for y, x in ((0, 0), (0, 719), (1279, 0), (1279, 719))]
    assert all(v == (128, 128, 128) for v in c), (name, c)
json.dump(rep, open('/tmp/snb-report.json', 'w'), indent=1); print(json.dumps(rep, indent=1))
