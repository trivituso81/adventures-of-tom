#!/usr/bin/env python3
"""Fort Lamby (flb) keyframe prep (2026-12-11). Free, no fal spend. Same method as fil_prep.py and bst_prep.py.

  python3 -I tools/polish/flb_prep.py <anchor png> <dir with the three Gemini files> <out dir> [--report FILE]

The anchor is art/raw/stage/studio-rose-cozy-idle-grey.png (pink bunny hoodie, feet row 1097). The three files, identified by eye
and named by Tom 2026-12-11 (MAP below). 1. Resize each to 720x1280 (box filter, 2.125x exact); snap border-connected grey within 14 levels
of #808080 to exact #808080. 2. flb-A: shifted on the FEET ROW only (dy, no x shift; a limit of 6 px reports and stops). flb-B (seated):
lowest row only, Tom approved a 16 px shift up on 2026-12-11, so its limit is 16. 3. flb-Aopen: registered to flb-A on the bow, hair and forehead rows
(no face), then only mouth and jaw pasted onto flb-A (hard outer edge, 4 px inner feather); every pixel outside the mask asserted identical to flb-A.
Rose's beauty mark beside the mouth is in both pictures and moves with the jaw, so it comes from the open picture; the script asserts one mark in the
composite. The anchor is read, never rewritten."""
import sys, os, json, argparse
import numpy as np, cv2
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument('anchor'); ap.add_argument('raw'); ap.add_argument('out')
ap.add_argument('--report', default='/tmp/flb-report.json')
ap.add_argument('--mask-png', default='/tmp/flb-mouth-mask.png')
a = ap.parse_args()
Z, OUT = a.raw.rstrip('/') + '/', a.out
FEET = 1097
G = 'Gemini_Generated_Image_'
MAP = {'flb-A': G + '3ketry3ketry3ket.jpeg',
       'flb-Aopen': G + '3a489k3a489k3a48.jpeg',
       'flb-B': G + '3a489k3a489k3a48(2).jpeg'}
DX = {'flb-A': 0, 'flb-B': -34}   # Tom 12-11 18:16: flb-B moved left 34 px so Rose's body centre lines up with flb-A (hip/skirt centre -35, whole-figure box centre -33)
LIM = {'flb-A': 6, 'flb-B': 16}   # flb-B: Tom's approval of 12-11 (its lowest row was 16 px below 1097)

def load(p):
    im = Image.open(p).convert('RGB')
    if im.size != (720, 1280): im = im.resize((720, 1280), Image.BOX)
    return np.asarray(im).copy()
def snap(arr, tol=14):
    near = (np.abs(arr.astype(int) - 128).max(axis=2) <= tol).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    m = np.isin(lab, list(border))
    out = arr.copy(); out[m] = 128
    already = (np.abs(arr.astype(int) - 128).max(axis=2) == 0)
    return out, int((m & ~already).sum())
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
assert ib == FEET, ('anchor feet row is not 1097', ib)
rep['anchor(read only)'] = dict(top=it, feet=ib, h=ib - it + 1, fx=ix)
imgs = {}
for k in ('flb-A', 'flb-B'):
    raw = load(Z + MAP[k]); s, snapped = snap(raw); t, b, x = feet(s)
    dy = FEET - b
    if abs(dy) > LIM[k]:
        print(json.dumps({'STOP': k, 'feet_row': b, 'needed_dy': dy, 'limit': LIM[k]})); sys.exit(2)
    rep[k] = dict(snapped_px=snapped, before=dict(top=t, feet=b, h=b - t + 1, fx=x), shift=dict(dx=DX[k], dy=dy), limit=LIM[k],
                  note='dy to the feet row; dx only where Tom asked (flb-B, 12-11 18:16)')
    s = shift(s, DX[k], dy); t2, b2, x2 = feet(s); imgs[k] = s
    assert b2 == FEET, (k, b2)
    rep[k].update(after=dict(top=t2, feet=b2, h=b2 - t2 + 1, fx=x2), feet_off_by=b2 - FEET, fx_off_by_info_only=x2 - ix)
# mouth only onto A
A = imgs['flb-A']; top = rep['flb-A']['after']['top']
O0, snapped_o = snap(load(Z + MAP['flb-Aopen']))
rep['flb-Aopen-raw'] = dict(snapped_px=snapped_o, feet=feet(O0))
reg_rows = slice(top + 5, top + 130)   # bow, hair and forehead rows: above the brows, so the expression does not move them
best = None
for dy in range(-20, 21):
    for dx in range(-20, 21):
        S = shift(O0, dx, dy); d = np.abs(S[reg_rows].astype(int) - A[reg_rows].astype(int)).mean()
        if best is None or d < best[0]: best = (d, dx, dy)
d0, odx, ody = best
O = shift(O0, odx, ody)
rep['flb-Aopen-registration'] = dict(dx=odx, dy=ody, hair_rows_mean_abs_diff=round(float(d0), 3))
D = np.abs(O.astype(int) - A.astype(int)).max(axis=2).astype(np.float32)
Dm = cv2.GaussianBlur(D, (0, 0), 2.0)
roi = np.zeros(D.shape, bool); roi[566:650, 240:400] = True   # starts below the nostril line (rows above are 1 px outline noise): mouth, chin and jaw only
rep['roi'] = [240, 566, 399, 649]
m0 = ((Dm > 18) & roi).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m0, connectivity=8)
keep = [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 20]
assert keep, 'no mouth difference found'
pts = np.column_stack(np.where(np.isin(lab, keep)))[:, ::-1].astype(np.int32)
M = np.zeros(D.shape, np.uint8); cv2.fillConvexPoly(M, cv2.convexHull(pts), 1)
M = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
cnts, _ = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); M2 = np.zeros_like(M); cv2.drawContours(M2, cnts, -1, 1, -1); M = M2
def mark(arr):
    """Dark dots of 1 to 10 px in the cheek and chin window that sit alone in skin: every pixel of the ring 2.5 to 4 px out is bright skin (orange), which
    rules out the lip line, the face outline and the hair."""
    ai = arr.astype(int); lum = ai.sum(2) / 3.0
    win = np.zeros(lum.shape, np.uint8); win[585:645, 255:335] = 1
    n2, lab2, st2, cen2 = cv2.connectedComponentsWithStats(((lum < 110) & (win > 0)).astype(np.uint8), connectivity=8)
    yy, xx = np.mgrid[0:lum.shape[0], 0:lum.shape[1]]
    skin = ((ai[..., 0] - ai[..., 2]) > 60) & (lum > 150)
    out = []
    for k in range(1, n2):
        if st2[k, 4] > 10: continue
        cx, cy = cen2[k]; d = np.hypot(xx - cx, yy - cy); ring = (d >= 2.5) & (d <= 4)
        if skin[ring].all(): out.append((int(st2[k, 4]), float(cx), float(cy)))
    return out
mA, mO = mark(A), mark(O)
assert len(mA) == 1 and len(mO) == 1, ('mark not found once in each', mA, mO)
rep['beauty_mark'] = dict(in_A=dict(x=round(mA[0][1], 1), y=round(mA[0][2], 1), px=mA[0][0]), in_open=dict(x=round(mO[0][1], 1), y=round(mO[0][2], 1), px=mO[0][0]),
                          moves_with_jaw_px=[round(mO[0][1] - mA[0][1], 1), round(mO[0][2] - mA[0][2], 1)])
for nm, m in (('A', mA[0]), ('open', mO[0])):
    assert M[int(round(m[2])), int(round(m[1]))] == 1, ('mark of ' + nm + ' is outside the mask: it would show twice', m)
rep['beauty_mark']['both_inside_mask'] = True
ys, xs = np.where(M > 0)
rep['mouth_mask'] = dict(px=int(M.sum()), bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])
outside_diff = (Dm > 18) & (M == 0)
rep['open_vs_closed_diff_outside_mask_over_18_px'] = int(outside_diff.sum())
if outside_diff.any():
    yy, xx = np.where(outside_diff); rep['outside_diff_bbox'] = [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())]
rep['open_vs_closed_unblurred_diff_outside_mask_over_40_px'] = int(((D > 40) & (M == 0)).sum())
dist = cv2.distanceTransform(M, cv2.DIST_L2, 3); alpha = np.clip(dist / 4.0, 0, 1)[..., None]
comp = (A * (1 - alpha) + O * alpha).round().astype(np.uint8)
outside = M == 0
assert (comp[outside] == A[outside]).all(); rep['outside_mask_identical_to_A'] = True; rep['outside_px'] = int(outside.sum())
mC = mark(comp)
assert len(mC) == 1, ('composite must hold exactly one beauty mark', mC)
rep['beauty_mark']['in_composite'] = dict(x=round(mC[0][1], 1), y=round(mC[0][2], 1), count=len(mC))
resid = np.abs(O.astype(int) - comp.astype(int)).max(axis=2)
rep['residual_vs_open_inside_mask_over_25'] = int(((resid > 25) & (M > 0)).sum())
Image.fromarray((M * 255).astype(np.uint8)).save(a.mask_png)
outs = [('flb-A', imgs['flb-A']), ('flb-Aopen', comp), ('flb-B', imgs['flb-B'])]
for name, arr in outs:
    Image.fromarray(arr).save(f'{OUT}/{name}.png')
    c = [tuple(int(v) for v in arr[y, x]) for y, x in ((0, 0), (0, 719), (1279, 0), (1279, 719))]
    assert all(v == (128, 128, 128) for v in c), (name, c)
    assert arr.shape == (1280, 720, 3)
json.dump(rep, open(a.report, 'w'), indent=1); print(json.dumps(rep, indent=1))
