#!/usr/bin/env python3
"""Backup-Lamby Snuggle Tuck (bst) keyframe and prop prep (2026-12-11). Free, no fal spend. Same method as bas_prep.py.

  python3 -I tools/polish/bst_prep.py <anchor png> <dir with the five Gemini files> <out dir> [--report FILE]

The anchor is art/raw/stage/studio-rose-cozy-idle-grey.png (pink bunny hoodie, feet row 1097). Tom's zip had five Gemini
files (MAP below, chosen by eye 2026-12-11). 1. Resize each to 720x1280 (box filter); snap border-connected grey within 14
levels of #808080 to exact #808080. 2. bst-A and bst-B: shifted (dx on the feet x-centre, dy on the feet row) to the
anchor, each clamped to 6 px; what the clamp leaves over is reported. 3. bst-Aopen: registered to bst-A on the bow, hair
and forehead rows (no face), then only mouth and jaw pasted onto bst-A (hard outer edge, 4 px inner feather); every pixel
outside the mask asserted identical to bst-A. Rose's beauty mark beside the mouth is in bst-A and missing from the open
picture, so it is carved out of the mask and stays bst-A's. 4. The two props are resized and snapped only.
The anchor is read, never rewritten."""
import sys, os, json, argparse
import numpy as np, cv2
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('anchor'); ap.add_argument('raw'); ap.add_argument('out')
ap.add_argument('--report', default='/tmp/bst-report.json')
ap.add_argument('--mask-png', default='/tmp/bst-mouth-mask.png')
a = ap.parse_args()
Z, OUT = a.raw.rstrip('/') + '/', a.out
FEET = 1097
LIM = 6
G = 'Gemini_Generated_Image_'
MAP = {'bst-A': G + '8frzs58frzs58frz.jpeg',
       'bst-Aopen': G + '6cwwil6cwwil6cww.jpeg',
       'bst-B': G + '8frzs58frzs58frz(1).jpeg',
       'bst-prop-blanket': G + '6cwwil6cwwil6cww(1).jpeg',
       'bst-prop-backuplambysit': G + '6cwwil6cwwil6cww(2).jpeg'}

def load(p):
    im = Image.open(p).convert('RGB')
    if im.size != (720, 1280): im = im.resize((720, 1280), Image.BOX)
    return np.asarray(im).copy()
def snap(arr, tol=14):
    near = (np.abs(arr.astype(int) - 128).max(axis=2) <= tol).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    out = arr.copy(); out[np.isin(lab, list(border))] = 128
    return out, int(np.isin(lab, list(border)).sum() - (np.isin(lab, list(border)) & (np.abs(arr.astype(int) - 128).max(axis=2) == 0)).sum())
def feet(arr, band=40):
    fg = (np.abs(arr.astype(int) - 128).max(axis=2) > 14)
    rows = np.where(fg.sum(1) > 3)[0]; t, b = int(rows.min()), int(rows.max())
    cols = np.where(fg[b - band:b + 1].sum(0) > 0)[0]
    return t, b, float((cols.min() + cols.max()) / 2)
def shift(arr, dx, dy):
    out = np.full_like(arr, 128); h, w = arr.shape[:2]
    ys = slice(max(0, dy), min(h, h + dy)); yd = slice(max(0, -dy), min(h, h - dy))
    xs = slice(max(0, dx), min(w, w + dx)); xd = slice(max(0, -dx), min(w, w - dx))
    out[ys, xs] = arr[yd, xd]; return out

os.makedirs(OUT, exist_ok=True)
rep = {'files': MAP}
anchor = np.asarray(Image.open(a.anchor).convert('RGB')).copy()
assert anchor.shape == (1280, 720, 3)
it, ib, ix = feet(anchor)
rep['anchor(read only)'] = dict(top=it, feet=ib, h=ib - it + 1, fx=ix)
imgs = {}
for k in ('bst-A', 'bst-B'):
    raw = load(Z + MAP[k]); s, snapped = snap(raw); t, b, x = feet(s)
    dy = FEET - b; dx = int(round(ix - x))
    cdx, cdy = max(-LIM, min(LIM, dx)), max(-LIM, min(LIM, dy))
    rep[k] = dict(snapped_px=snapped, before=dict(top=t, feet=b, h=b - t + 1, fx=x), want_shift=dict(dx=dx, dy=dy), clamped_to=dict(dx=cdx, dy=cdy))
    s = shift(s, cdx, cdy); t2, b2, x2 = feet(s); imgs[k] = s
    rep[k].update(shift=dict(dx=cdx, dy=cdy), after=dict(top=t2, feet=b2, h=b2 - t2 + 1, fx=x2), feet_off_by=b2 - FEET, fx_off_by=x2 - ix)
# mouth only onto A
A = imgs['bst-A']; top = rep['bst-A']['after']['top']
O0, snapped_o = snap(load(Z + MAP['bst-Aopen']))
rep['bst-Aopen-raw'] = dict(snapped_px=snapped_o, feet=feet(O0))
reg_rows = slice(top + 5, top + 130)   # bow, hair and forehead rows: above the brows, so the expression does not move them
best = None
for dy in range(-20, 21):
    for dx in range(-20, 21):
        S = shift(O0, dx, dy); d = np.abs(S[reg_rows].astype(int) - A[reg_rows].astype(int)).mean()
        if best is None or d < best[0]: best = (d, dx, dy)
d0, odx, ody = best
O = shift(O0, odx, ody)
rep['bst-Aopen-registration'] = dict(dx=odx, dy=ody, hair_rows_mean_abs_diff=round(float(d0), 3))
D = np.abs(O.astype(int) - A.astype(int)).max(axis=2).astype(np.float32)
Dm = cv2.GaussianBlur(D, (0, 0), 2.0)
roi = np.zeros(D.shape, bool); roi[572:626, 270:345] = True   # below the nose: mouth and chin only. Brows, eyes, nose, the hair behind the jaw and the lamb's wool are outside.
m0 = ((Dm > 18) & roi).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m0, connectivity=8)
keep = [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 20]
assert keep, 'no mouth difference found'
pts = np.column_stack(np.where(np.isin(lab, keep)))[:, ::-1].astype(np.int32)
M = np.zeros(D.shape, np.uint8); cv2.fillConvexPoly(M, cv2.convexHull(pts), 1)
M = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
cnts, _ = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); M2 = np.zeros_like(M); cv2.drawContours(M2, cnts, -1, 1, -1); M = M2
# Rose's beauty mark: the darkest small spot of bst-A in the cheek rows beside the mouth. Keep it bst-A's if the mask reaches it.
lum = A.astype(int).sum(2) / 3.0
win = np.zeros(D.shape, bool); win[600:610, 280:291] = True   # cheek skin beside the lower lip: no hair, no wool
lw = np.where(win, lum, 999.0); my, mx = np.unravel_index(int(np.argmin(lw)), lw.shape)
assert lw[my, mx] < 130, 'beauty mark not found'
rep['beauty_mark'] = dict(x=int(mx), y=int(my), luminance=round(float(lw[my, mx]), 1), skin_around=round(float(np.median(lum[596:616, 288:300])), 1), inside_mask_before_carve=bool(M[my, mx]))
if M[my, mx]:
    cv2.circle(M, (int(mx), int(my)), 6, 0, -1)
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
Image.fromarray((M * 255).astype(np.uint8)).save(a.mask_png)
outs = [('bst-A', imgs['bst-A']), ('bst-Aopen', comp), ('bst-B', imgs['bst-B'])]
for k in ('bst-prop-blanket', 'bst-prop-backuplambysit'):
    s, snapped = snap(load(Z + MAP[k])); outs.append((k, s)); rep[k] = dict(snapped_px=snapped, bbox=[int(v) for v in (np.where((np.abs(s.astype(int) - 128).max(2) > 14).any(0))[0][[0, -1]].tolist() + np.where((np.abs(s.astype(int) - 128).max(2) > 14).any(1))[0][[0, -1]].tolist())])
for name, arr in outs:
    Image.fromarray(arr).save(f'{OUT}/{name}.png')
    c = [tuple(int(v) for v in arr[y, x]) for y, x in ((0, 0), (0, 719), (1279, 0), (1279, 719))]
    assert all(v == (128, 128, 128) for v in c), (name, c)
    assert arr.shape == (1280, 720, 3)
json.dump(rep, open(a.report, 'w'), indent=1); print(json.dumps(rep, indent=1))
