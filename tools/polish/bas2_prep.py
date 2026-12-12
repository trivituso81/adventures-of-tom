#!/usr/bin/env python3
"""Backup-Lamby Bait & Switch turn 2 keyframe prep (2026-12-11). Free, no fal spend. Same method as bas_prep.py.

  python3 -I tools/polish/bas2_prep.py <anchor png> <dir with the three Gemini files> <out dir>

Turn 1 assets (bas-A, bas-Aopen, bas-B, bas-C) are never read for writing and never overwritten.
1. Resize each file to 720x1280 (box filter); snap border-connected grey within 14 levels of #808080 to exact #808080.
2. bas-D (leap-out, up on toes): lowest toe tip aligned to row 1097 (dy only), clamped to 6 px.
   bas-E (giggle, flat feet): feet row to 1097 and feet x-centre to 357.0 (dx and dy), each clamped to 6 px.
   What a clamp leaves over is reported, never redrawn.
3. bas-Dopen: registered to bas-D on the hair and forehead rows, then ONLY the mouth and jaw region is pasted onto the
   shifted bas-D (hard outer edge, 4 px inner feather); every pixel outside the mask is asserted identical to bas-D.
File mapping (Gemini name to keyframe) is MAP, chosen by eye from the pictures 2026-12-11 (the zip's file order is not
the listed order: the plain file is the closed-mouth leap, (1) the shout, (2) the giggle)."""
import sys, os, json
import numpy as np, cv2
from PIL import Image

ANCHOR, Z, OUT = sys.argv[1], sys.argv[2].rstrip('/') + '/', sys.argv[3]
FEET = 1097
FX_E = 357.0
LIM = 6
MAP = {'bas-D': 'Gemini_Generated_Image_dt5cxxdt5cxxdt5c.jpeg',
       'bas-Dopen': 'Gemini_Generated_Image_dt5cxxdt5cxxdt5c(1).jpeg',
       'bas-E': 'Gemini_Generated_Image_dt5cxxdt5cxxdt5c(2).jpeg'}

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
rep['anchor(read only)'] = dict(top=it, feet=ib, h=ib - it + 1, fx=ix, feet_row_used=FEET, fx_used_for_E=FX_E)
imgs = {}
for k in ('bas-D', 'bas-E'):
    a = snap(load(Z + MAP[k])); t, b, x = feet(a)
    dy = FEET - b; dx = int(round(FX_E - x)) if k == 'bas-E' else 0
    cdx, cdy = max(-LIM, min(LIM, dx)), max(-LIM, min(LIM, dy))
    rep[k] = dict(before=dict(top=t, feet=b, h=b - t + 1, fx=x), want_shift=dict(dx=dx, dy=dy), clamped_to=dict(dx=cdx, dy=cdy))
    a = shift(a, cdx, cdy); t2, b2, x2 = feet(a); imgs[k] = a
    rep[k].update(shift=dict(dx=cdx, dy=cdy), after=dict(top=t2, feet=b2, h=b2 - t2 + 1, fx=x2),
                  feet_off_by=b2 - FEET, over_limit=bool(cdx != dx or cdy != dy))
# mouth only onto D
A = imgs['bas-D']; top = rep['bas-D']['after']['top']
O = snap(load(Z + MAP['bas-Dopen']))
reg_rows = slice(top + 5, top + 115)   # bow, hair and forehead rows, above the brows
best = None
for dy in range(-20, 21):
    for dx in range(-20, 21):
        S = shift(O, dx, dy); d = np.abs(S[reg_rows].astype(int) - A[reg_rows].astype(int)).mean()
        if best is None or d < best[0]: best = (d, dx, dy)
d0, odx, ody = best
O = shift(O, odx, ody)
rep['bas-Dopen-registration'] = dict(dx=odx, dy=ody, hair_rows_mean_abs_diff=round(float(d0), 3))
Df = np.abs(O.astype(int) - A.astype(int)).max(axis=2).astype(np.float32)
Dm = cv2.GaussianBlur(Df, (0, 0), 2.0)
ys0, xs0 = np.where(Dm > 18)
rep['diff_extent_over_18'] = dict(rows=[int(ys0.min()), int(ys0.max())], cols=[int(xs0.min()), int(xs0.max())])
roi = np.zeros(Df.shape, bool); roi[535:650, 235:405] = True   # mouth, smile lines, chin and jaw only
m0 = ((Dm > 18) & roi).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m0, connectivity=8)
keep = [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 20]
assert keep, 'no mouth difference found'
pts = np.column_stack(np.where(np.isin(lab, keep)))[:, ::-1].astype(np.int32)
M = np.zeros(Df.shape, np.uint8); cv2.fillConvexPoly(M, cv2.convexHull(pts), 1)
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
assert (comp[outside] == A[outside]).all(); rep['outside_mask_identical_to_D'] = True; rep['outside_px'] = int(outside.sum())
resid = np.abs(O.astype(int) - comp.astype(int)).max(axis=2)
rep['residual_vs_open_inside_mask_over_25'] = int(((resid > 25) & (M > 0)).sum())
Image.fromarray((M * 255).astype(np.uint8)).save('/tmp/bas2-mouth-mask.png')
for name, arr in [('bas-D', imgs['bas-D']), ('bas-Dopen', comp), ('bas-E', imgs['bas-E'])]:
    Image.fromarray(arr).save(f'{OUT}/{name}.png')
    c = [tuple(int(v) for v in arr[y, x]) for y, x in ((0, 0), (0, 719), (1279, 0), (1279, 719))]
    assert all(v == (128, 128, 128) for v in c), (name, c)
json.dump(rep, open('/tmp/bas2-report.json', 'w'), indent=1); print(json.dumps(rep, indent=1))
