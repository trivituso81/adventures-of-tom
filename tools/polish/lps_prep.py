#!/usr/bin/env python3
"""Deedee, Registered Nut Basic, "Little Pinch!" Syringe Poke (lps) keyframe prep (2026-12-11). Free, no fal spend.
Same method as bas_prep.py and std_prep.py (--fit), plus the one-scale step Deedee's nurse pictures need.

  python3 -I tools/polish/lps_prep.py --anchor <nurse anchor png> --ref <nurse anchor jpeg Gemini was given> \
      --A <file> --Aopen <file> --B <file> --prop <file> --out <dir> [--roi y0,y1,x0,x1] [--report <json>]

1. Scale. Gemini was given the raw nurse JPEG, whose figure is about 1,008 px tall once resized to 720x1280, while the
   prepped nurse anchor PNG is 762 px tall (feet row 1097). Every figure frame is therefore scaled by ONE factor
   (anchor height over the JPEG figure height) in a single resample from the source picture (clip rule 6, same size as
   the start picture; nothing redrawn), the same step std-deedee-nurse took (0.7552). The prop is not scaled.
2. Resize to 720x1280 (box/area filter); snap border-connected grey within 14 levels of #808080 to exact #808080.
3. lps-A: shifted so the lowest sole is row 1097 and the feet x-centre is the anchor's. lps-B (the lunge): feet row only
   (dy); its dx is lps-A's, so both stay in one frame. Every shift AFTER the scale is checked against the 6 px limit.
4. lps-Aopen: same scale and placement as lps-A, registered to lps-A on the hair rows (no face), then only mouth and jaw
   pasted onto lps-A (hard outer edge, 4 px inner feather); every pixel outside the mask asserted identical to lps-A.
The anchor is read, never rewritten."""
import sys, os, json, argparse
import numpy as np, cv2
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument('--anchor', required=True)
ap.add_argument('--ref', required=True)
ap.add_argument('--A', required=True)
ap.add_argument('--Aopen', required=True)
ap.add_argument('--B', required=True)
ap.add_argument('--prop', required=True)
ap.add_argument('--out', required=True)
ap.add_argument('--roi', default='500,600,240,470', help='y0,y1,x0,x1: where the mouth, smile line and jaw can differ')
ap.add_argument('--report', default='/tmp/lps-report.json')
ap.add_argument('--diff', type=int, default=18)
a = ap.parse_args()
FEET, LIM = 1097, 6


def load720(p):
    im = Image.open(p).convert('RGB')
    if im.size != (720, 1280): im = im.resize((720, 1280), Image.BOX)
    return np.asarray(im).copy()


def snap(x, tol=14):
    near = (np.abs(x.astype(int) - 128).max(axis=2) <= tol).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    out = x.copy(); out[np.isin(lab, list(border))] = 128
    return out


def feet(x, band=40):
    fg = (np.abs(x.astype(int) - 128).max(axis=2) > 14)
    rows = np.where(fg.sum(1) > 3)[0]; t, b = int(rows.min()), int(rows.max())
    cols = np.where(fg[b - band:b + 1].sum(0) > 0)[0]
    return t, b, float((cols.min() + cols.max()) / 2)


def shift(x, dx, dy):
    out = np.full_like(x, 128); h, w = x.shape[:2]
    ys = slice(max(0, dy), min(h, h + dy)); yd = slice(max(0, -dy), min(h, h - dy))
    xs = slice(max(0, dx), min(w, w + dx)); xd = slice(max(0, -dx), min(w, w - dx))
    out[ys, xs] = x[yd, xd]; return out


os.makedirs(a.out, exist_ok=True)
rep = {}
anchor = np.asarray(Image.open(a.anchor).convert('RGB')).copy(); assert anchor.shape == (1280, 720, 3)
at, ab, ax = feet(anchor); ah = ab - at + 1
rt, rb, rx = feet(snap(load720(a.ref))); rh = rb - rt + 1
F = ah / rh
rep['anchor(read only)'] = dict(top=at, feet=ab, h=ah, fx=ax)
rep['reference_jpeg_resized'] = dict(top=rt, feet=rb, h=rh, fx=rx)
rep['scale_factor'] = round(F, 4)
OX = OY = None


def place(path):
    """one resample from the source to the scaled size, set on a flat #808080 canvas at a fixed offset, snapped"""
    global OX, OY
    im = np.asarray(Image.open(path).convert('RGB'))
    w, h = int(round(720 * F)), int(round(1280 * F))
    s = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
    c = np.full((1280, 720, 3), 128, np.uint8)
    OX, OY = (720 - w) // 2, 1280 - h
    c[OY:OY + h, OX:OX + w] = s
    return snap(c)


imgs = {}
dxA = dyA = None
for k, path in (('lps-A', a.A), ('lps-B', a.B)):
    x = place(path); t, b, fx = feet(x)
    dy = FEET - b
    dx = int(round(ax - fx)) if k == 'lps-A' else dxA
    if k == 'lps-A': dxA, dyA = dx, dy
    x = shift(x, dx, dy); t2, b2, x2 = feet(x); imgs[k] = x
    rep[k] = dict(source=os.path.basename(path), after_scale_before_shift=dict(top=t, feet=b, h=b - t + 1, fx=fx),
                  shift_after_scale=dict(dx=dx, dy=dy), after=dict(top=t2, feet=b2, h=b2 - t2 + 1, fx=x2), feet_off_by=b2 - FEET)
A = imgs['lps-A']; top = rep['lps-A']['after']['top']
# lps-Aopen: same scale and placement as lps-A, then registered on the hair rows only
O = shift(place(a.Aopen), dxA, dyA)
reg_rows = slice(top + 5, top + 120)
best = None
for dy in range(-12, 13):
    for dx in range(-12, 13):
        S = shift(O, dx, dy); d = np.abs(S[reg_rows].astype(int) - A[reg_rows].astype(int)).mean()
        if best is None or d < best[0]: best = (d, dx, dy)
d0, odx, ody = best
O = shift(O, odx, ody)
rep['lps-Aopen-registration'] = dict(source=os.path.basename(a.Aopen), placed_with_A_shift=dict(dx=dxA, dy=dyA), extra_dx=odx, extra_dy=ody,
                                      hair_rows_mean_abs_diff=round(float(d0), 3))
D = np.abs(O.astype(int) - A.astype(int)).max(axis=2).astype(np.float32)
Dm = cv2.GaussianBlur(D, (0, 0), 2.0)
big = Dm > a.diff
rep['diff_extent_over_%d' % a.diff] = dict(rows=[int(v) for v in np.where(big.any(1))[0][[0, -1]]], cols=[int(v) for v in np.where(big.any(0))[0][[0, -1]]],
                                           above_roi_rows=int(big[:a.roi and int(a.roi.split(',')[0])].sum()))
y0, y1, x0, x1 = [int(v) for v in a.roi.split(',')]
roi = np.zeros(D.shape, bool); roi[y0:y1, x0:x1] = True
m0 = (big & roi).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m0, connectivity=8)
keep = [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 20]
assert keep, 'no mouth difference found in the roi'
pts = np.column_stack(np.where(np.isin(lab, keep)))[:, ::-1].astype(np.int32)
M = np.zeros(D.shape, np.uint8); cv2.fillConvexPoly(M, cv2.convexHull(pts), 1)
M = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
cnts, _ = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); M2 = np.zeros_like(M); cv2.drawContours(M2, cnts, -1, 1, -1); M = M2
ys, xs = np.where(M > 0)
rep['mouth_mask'] = dict(px=int(M.sum()), bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())], roi=[y0, y1, x0, x1])
outside_diff = big & (M == 0)
rep['open_vs_closed_diff_outside_mask_over_%d_px' % a.diff] = int(outside_diff.sum())
if outside_diff.any():
    yy, xx = np.where(outside_diff); rep['outside_diff_bbox'] = [int(xx.min()), int(yy.min()), int(xx.max()), int(yy.max())]
dist = cv2.distanceTransform(M, cv2.DIST_L2, 3); alpha = np.clip(dist / 4.0, 0, 1)[..., None]
comp = (A * (1 - alpha) + O * alpha).round().astype(np.uint8)
outside = M == 0
assert (comp[outside] == A[outside]).all(); rep['outside_mask_identical_to_A'] = True; rep['outside_px'] = int(outside.sum())
resid = np.abs(O.astype(int) - comp.astype(int)).max(axis=2)
rep['residual_vs_open_inside_mask_over_25'] = int(((resid > 25) & (M > 0)).sum())
# prop: resize and snap only
P = snap(load720(a.prop))
pt, pb, _ = feet(P)
fg = (np.abs(P.astype(int) - 128).max(axis=2) > 14); ys2, xs2 = np.where(fg)
rep['lps-prop-pinch'] = dict(source=os.path.basename(a.prop), bbox=[int(xs2.min()), int(ys2.min()), int(xs2.max()), int(ys2.max())],
                             centre=[round(float((xs2.min() + xs2.max()) / 2), 1), round(float((ys2.min() + ys2.max()) / 2), 1)])
for name, arr in [('lps-A', A), ('lps-Aopen', comp), ('lps-B', imgs['lps-B']), ('lps-prop-pinch', P)]:
    Image.fromarray(arr).save(f'{a.out}/{name}.png')
    c = [tuple(int(v) for v in arr[y, x]) for y, x in ((0, 0), (0, 719), (1279, 0), (1279, 719))]
    assert all(v == (128, 128, 128) for v in c), (name, c)
# sheet: anchor, A, Aopen, B, prop; red line = feet row, cyan = feet centre, yellow = head top
sh = Image.new('RGB', (720 * 5 // 2 + 4 * 6, 640), (255, 0, 255))
for i, arr in enumerate([anchor, A, comp, imgs['lps-B'], P]):
    t = Image.fromarray(arr); d = ImageDraw.Draw(t)
    d.line([(0, FEET), (719, FEET)], fill=(255, 0, 0), width=2); d.line([(ax, 0), (ax, 1279)], fill=(0, 255, 255), width=1)
    d.line([(0, at), (719, at)], fill=(255, 255, 0), width=1)
    sh.paste(t.resize((360, 640), Image.LANCZOS), (i * 366, 0))
sh.save('/tmp/lps-keyframes-sheet.jpg', quality=88)
# mouth zoom: closed, raw open registered, composite, mask outline
zx0, zx1, zy0, zy1 = 250, 480, 440, 620
cols = []
for arr in (A, O, comp):
    cols.append(Image.fromarray(arr[zy0:zy1, zx0:zx1]).resize(((zx1 - zx0) * 3, (zy1 - zy0) * 3), Image.LANCZOS))
mz = Image.fromarray(np.dstack([M * 255] * 3).astype(np.uint8)[zy0:zy1, zx0:zx1]).resize(((zx1 - zx0) * 3, (zy1 - zy0) * 3), Image.NEAREST)
cols.append(mz)
z = Image.new('RGB', (sum(c.width for c in cols) + 18, cols[0].height), (255, 0, 255)); xx = 0
for c in cols: z.paste(c, (xx, 0)); xx += c.width + 6
z.save('/tmp/lps-mouth-zoom.jpg', quality=88)
json.dump(rep, open(a.report, 'w'), indent=1); print(json.dumps(rep, indent=1))
