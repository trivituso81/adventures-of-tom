#!/usr/bin/env python3
"""Backup-Lamby Bait & Switch (turn 1) keyframe prep (2026-12-11). Free, no fal spend. Same method as rst_prep.py.

  python3 -I tools/polish/bas_prep.py <anchor png> <dir with the six Gemini files> <out dir>

1. Resize each file to 720x1280 (box filter); snap border-connected grey within 14 levels of #808080 to exact #808080.
2. bas-A and bas-B (standing and lob follow-through): each shifted (dx on the feet x-centre, dy on the feet row) to the
   anchor, at most 6 px; further off stops the script. bas-C (the low crouch): only the feet row is aligned (dy only,
   at most 6 px).
3. bas-Aopen: registered to bas-A on the hair and bow rows (no face), then only mouth and jaw pasted onto bas-A (hard
   outer edge, 4 px inner feather); every pixel outside the mask asserted identical to bas-A.
The anchor is read, never rewritten. File mapping (Gemini name to keyframe) is MAP, chosen by eye 2026-12-11.
Two of the six files are not used: jenezsjene (a second closed-mouth A, lips slightly parted and lopsided) and
mv1sntmv1s (a duplicate of the open-mouth picture, no pixel differs by more than JPEG noise)."""
import sys, os, json
import numpy as np, cv2
from PIL import Image

ANCHOR, Z, OUT = sys.argv[1], sys.argv[2].rstrip('/') + '/', sys.argv[3]
FEET = 1097
LIM = 6
MAP = {'bas-A': 'Gemini_Generated_Image_uo37qjuo37qjuo37.jpeg',
       'bas-Aopen': 'Gemini_Generated_Image_2z8y3n2z8y3n2z8y.jpeg',
       'bas-B': 'Gemini_Generated_Image_uo37qjuo37qjuo37(1).jpeg',
       'bas-C': 'Gemini_Generated_Image_uo37qjuo37qjuo37(2).jpeg'}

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
anchor = np.asarray(Image.open(ANCHOR).convert('RGB')).copy()
assert anchor.shape == (1280, 720, 3)
it, ib, ix = feet(anchor)
rep['anchor(read only)'] = dict(top=it, feet=ib, h=ib - it + 1, fx=ix)
imgs = {}
for k in ('bas-A', 'bas-B', 'bas-C'):
    a = snap(load(Z + MAP[k])); t, b, x = feet(a)
    dy = FEET - b; dx = int(round(ix - x)) if k != 'bas-C' else 0
    rep[k] = dict(before=dict(top=t, feet=b, h=b - t + 1, fx=x), want_shift=dict(dx=dx, dy=dy))
    if abs(dx) > LIM or abs(dy) > LIM:
        print(json.dumps(rep, indent=1)); sys.exit('STOP: %s is more than %d px off (dx %d, dy %d)' % (k, LIM, dx, dy))
    a = shift(a, dx, dy); t2, b2, x2 = feet(a); imgs[k] = a
    rep[k].update(shift=dict(dx=dx, dy=dy), after=dict(top=t2, feet=b2, h=b2 - t2 + 1, fx=x2))
# mouth only onto A
A = imgs['bas-A']; top = rep['bas-A']['after']['top']
O = snap(load(Z + MAP['bas-Aopen']))
reg_rows = slice(top + 5, top + 130)   # bow, hair and forehead rows: above the brows, so the expression does not move them
best = None
for dy in range(-20, 21):
    for dx in range(-20, 21):
        S = shift(O, dx, dy); d = np.abs(S[reg_rows].astype(int) - A[reg_rows].astype(int)).mean()
        if best is None or d < best[0]: best = (d, dx, dy)
d0, odx, ody = best
O = shift(O, odx, ody)
rep['bas-Aopen-registration'] = dict(dx=odx, dy=ody, hair_rows_mean_abs_diff=round(float(d0), 3))
D = np.abs(O.astype(int) - A.astype(int)).max(axis=2).astype(np.float32)
Dm = cv2.GaussianBlur(D, (0, 0), 2.0)
rep['diff_extent_over_18'] = dict((nm, [int(v) for v in (np.where((Dm > 18).any(a_))[0][[0, -1]] if (Dm > 18).any() else [])]) for nm, a_ in (('rows', 1), ('cols', 0)))
roi = np.zeros(D.shape, bool); roi[568:636, 262:382] = True   # below the nose: mouth, smile line, chin and jaw edge only. The open picture's brows and eyes differ from bas-A (rows 480 to 530) and are NOT taken.
m0 = ((Dm > 18) & roi).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m0, connectivity=8)
keep = [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 20]
assert keep, 'no mouth difference found'
pts = np.column_stack(np.where(np.isin(lab, keep)))[:, ::-1].astype(np.int32)
M = np.zeros(D.shape, np.uint8); cv2.fillConvexPoly(M, cv2.convexHull(pts), 1)
M = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
cnts, _ = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); M2 = np.zeros_like(M); cv2.drawContours(M2, cnts, -1, 1, -1); M = M2
ys, xs = np.where(M > 0)
rep['mouth_mask'] = dict(px=int(M.sum()), bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])
outside_diff = (Dm > 18) & (M == 0)
rep['open_vs_closed_diff_outside_mask_over_18_px'] = int(outside_diff.sum())
if outside_diff.any():
    yy, xx = np.where(outside_diff); rep['outside_diff_bbox'] = [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())]
dist = cv2.distanceTransform(M, cv2.DIST_L2, 3); alpha = np.clip(dist / 4.0, 0, 1)[..., None]
comp = (A * (1 - alpha) + O * alpha).round().astype(np.uint8)
outside = M == 0
assert (comp[outside] == A[outside]).all(); rep['outside_mask_identical_to_A'] = True; rep['outside_px'] = int(outside.sum())
resid = np.abs(O.astype(int) - comp.astype(int)).max(axis=2)
rep['residual_vs_open_inside_mask_over_25'] = int(((resid > 25) & (M > 0)).sum())
Image.fromarray((M * 255).astype(np.uint8)).save('/tmp/bas-mouth-mask.png')
for name, arr in [('bas-A', imgs['bas-A']), ('bas-Aopen', comp), ('bas-B', imgs['bas-B']), ('bas-C', imgs['bas-C'])]:
    Image.fromarray(arr).save(f'{OUT}/{name}.png')
    c = [tuple(int(v) for v in arr[y, x]) for y, x in ((0, 0), (0, 719), (1279, 0), (1279, 719))]
    assert all(v == (128, 128, 128) for v in c), (name, c)
json.dump(rep, open('/tmp/bas-report.json', 'w'), indent=1); print(json.dumps(rep, indent=1))
