#!/usr/bin/env python3
"""Jazz-Hands Cartwheel keyframe prep (jhc, Grace Stage Performer Basic; jhckf1, 2026-12-11). Free, no fal spend.
  python3 -I tools/polish/jhc_prep.py --B b.jpeg --C c.jpeg --Copen copen.jpeg --out <dir> [--report r.json]
Tom's files come from Gemini as JPEGs (9:16). Per picture:
  1. box-filter resize to 720x1280 (PIL BOX), PNG;
  2. background: the Gemini grey is about 119, not 128, so the grey is measured as the median of the border; every pixel within 14 levels of THAT
     grey that touches the border (4-connected) becomes exactly #808080, and so does every flat enclosed pocket of it of 150 px or more;
  3. C and Copen: scaled (cv2.INTER_AREA, one uniform factor) so the figure is 752 px tall (top of ponytail to lowest foot row), then shifted so
     the lowest foot row is 1095 and the feet x-centre (lowest 40 rows) is 369.5 (anchor studio-grace-idle-grey.png: 752 px, row 1095, x 369.5);
     B: shifted vertically only so its lowest row (the hands, checked) is 1095; no scale, no horizontal move;
  4. Copen: registered on the aligned C over the forehead and hair, then ONLY the mouth and jaw (a convex hull of the changes inside a box) is pasted
     onto C. Outside the hull alpha is exactly 0; inside it ramps over 4 px. Asserts every pixel outside the hull is byte-identical to C.
Prints a JSON report."""
import sys, os, json, argparse
import numpy as np, cv2
from PIL import Image

ap = argparse.ArgumentParser()
for k in ('B', 'C', 'Copen', 'out'): ap.add_argument('--' + k, required=True)
ap.add_argument('--report', default=None)
ap.add_argument('--idle', default=None, help='optional standing idle (the performer anchor): same background, scale and fit as C; saved as gpf-idle.png')
ap.add_argument('--box', default='290,550,400,626', help='mouth box x0,y0,x1,y1 on the aligned C')
ap.add_argument('--fore', default='290,440,430,500', help='forehead box used to register Copen on C')
ap.add_argument('--thr', type=int, default=110)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
FEET_ROW, FEET_X, HEIGHT = 1095, 369.5, 752

def load(p):
    im = Image.open(p).convert('RGB'); assert abs(im.size[0] / im.size[1] - 720 / 1280) < 1e-3, im.size
    return np.asarray(im.resize((720, 1280), Image.BOX)).copy(), im.size

def snap(x, tol=14):
    bg = np.median(np.concatenate([x[0], x[-1], x[:, 0], x[:, -1]]), axis=0)
    near = (np.abs(x.astype(int) - bg).max(axis=2) <= tol).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    b = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    m = np.isin(lab, list(b)); o = x.copy(); o[m] = 128
    # enclosed pockets of the same grey (between hair, shoulder and a raised arm) do not touch the border: snap flat ones of 150 px or more
    pocket = 0
    for i in range(1, n):
        if i in b: continue
        comp = lab == i
        if comp.sum() >= 150 and x[comp].astype(int).std(0).max() < 6:
            o[comp] = 128; pocket += int(comp.sum())
    return o, int(m.sum()), [float(v) for v in bg], pocket

def fg(x): return np.abs(x.astype(int) - 128).max(axis=2) > 14

def feet(x, band=40):
    f = fg(x); r = np.where(f.sum(1) > 3)[0]; t, b = int(r.min()), int(r.max())
    c = np.where(f[b - band:b + 1].sum(0) > 0)[0]; return t, b, float((c.min() + c.max()) / 2)

def shift(x, dx, dy):
    o = np.full_like(x, 128); h, w = x.shape[:2]
    o[max(0, dy):min(h, h + dy), max(0, dx):min(w, w + dx)] = x[max(0, -dy):min(h, h - dy), max(0, -dx):min(w, w - dx)]; return o

def scale_about(x, s, cx, cy):
    M = np.float32([[s, 0, cx - s * cx], [0, s, cy - s * cy]])
    o = cv2.warpAffine(x, M, (720, 1280), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(128, 128, 128))
    return o

def fit_figure(x):
    """scale to HEIGHT tall, then shift to FEET_ROW / FEET_X. Returns picture and the numbers."""
    t, b, fx = feet(x); h = b - t + 1; s = HEIGHT / h
    y = scale_about(x, s, 360, b)          # scale about the feet row so the feet stay put
    y[np.abs(y.astype(int) - 128).max(axis=2) <= 3] = 128   # resampling leaves 1 to 3 level noise on the flat grey
    t2, b2, fx2 = feet(y); dy = FEET_ROW - b2; dx = int(np.floor(FEET_X - fx2 + 0.5))
    y = shift(y, dx, dy); t3, b3, fx3 = feet(y)
    return y, dict(before=dict(top=t, feet_row=b, height=h, feet_x=fx), scale=s, shift=dict(dx=dx, dy=dy), after=dict(top=t3, feet_row=b3, height=b3 - t3 + 1, feet_x=fx3))

rep = {}; P = {}
x, src = load(a.B); x, snapped, bg, pocket = snap(x); t, b, fx = feet(x)
f = fg(x); lowrows = np.where(f[b - 12:b + 1].sum(0) > 0)[0]
dy = FEET_ROW - b; xs_low = [int(lowrows.min()), int(lowrows.max())]
x = shift(x, 0, dy); t2, b2, _ = feet(x); P['B'] = x
cc = np.where(fg(x).sum(0) > 3)[0]
rep['jhc-B'] = dict(source_size=src, bg_median=bg, border_grey_snapped_px=snapped, enclosed_grey_snapped_px=pocket, before=dict(top=t, lowest_row=b, lowest_row_x_span=xs_low), shift=dict(dx=0, dy=dy),
                    after=dict(top=t2, lowest_row=b2, height=b2 - t2 + 1, x0=int(cc.min()), x1=int(cc.max()), margin_top=t2, margin_left=int(cc.min()), margin_right=int(719 - cc.max())))
for n in ('C', 'Copen'):
    x, src = load(getattr(a, n)); x, snapped, bg, pocket = snap(x); y, num = fit_figure(x); P[n] = y
    rep['jhc-' + n] = dict(source_size=src, bg_median=bg, border_grey_snapped_px=snapped, enclosed_grey_snapped_px=pocket, **num)

if a.idle:
    x, src = load(a.idle); x, snapped, bg, pocket = snap(x); y, num = fit_figure(x)
    rep['gpf-idle'] = dict(source_size=src, bg_median=bg, border_grey_snapped_px=snapped, enclosed_grey_snapped_px=pocket, **num)
    Image.fromarray(y).save(f'{a.out}/gpf-idle.png')
C = P['C']; O = P['Copen']
x0, y0, x1, y1 = [int(v) for v in a.fore.split(',')]
best = None
for dy in range(-14, 15):
    for dx in range(-14, 15):
        s = np.abs(shift(O, dx, dy)[y0:y1, x0:x1].astype(int) - C[y0:y1, x0:x1].astype(int)).mean()
        if best is None or s < best[0]: best = (s, dx, dy)
Os = shift(O, best[1], best[2])
bx0, by0, bx1, by1 = [int(v) for v in a.box.split(',')]
box = np.zeros(C.shape[:2], bool); box[by0:by1, bx0:bx1] = True
d = (np.abs(Os.astype(int) - C.astype(int)).sum(2) > a.thr) & box
m = cv2.dilate(d.astype(np.uint8), np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
keep = np.zeros_like(m)
for i in range(1, n):
    if st[i, 4] > 60: keep[lab == i] = 1
hull = np.zeros_like(keep); cv2.fillConvexPoly(hull, cv2.convexHull(cv2.findNonZero(keep)), 1); hull &= box.astype(np.uint8)
alpha = np.clip(cv2.distanceTransform(hull, cv2.DIST_L2, 3) / 4.0, 0, 1)[..., None]
out = (C * (1 - alpha) + Os * alpha).round().astype(np.uint8)
outside = hull == 0
assert (out[outside] == C[outside]).all(), 'a pixel outside the mouth and jaw changed'
ys, xs = np.where(hull > 0); chg = np.abs(out.astype(int) - C.astype(int)).sum(2) > 0
touches_box_edge = bool(hull[by0, bx0:bx1].any() or hull[by1 - 1, bx0:bx1].any() or hull[by0:by1, bx0].any() or hull[by0:by1, bx1 - 1].any())
rep['jhc-Copen'].update(register_on_C=dict(dx=best[1], dy=best[2], forehead_mean_diff=float(best[0])),
    mouth_hull=dict(x0=int(xs.min()), x1=int(xs.max()), y0=int(ys.min()), y1=int(ys.max()), px=int(hull.sum())), box=dict(x0=bx0, x1=bx1 - 1, y0=by0, y1=by1 - 1), hull_touches_box_edge=touches_box_edge,
    changed_px=int(chg.sum()), changed_px_outside_hull=int((chg & outside).sum()), byte_identical_outside_hull=True,
    rows_touched_by_changes=[int(np.where(chg)[0].min()), int(np.where(chg)[0].max())])
for n_, x in (('B', P['B']), ('C', C), ('Copen', out)):
    Image.fromarray(x).save(f'{a.out}/jhc-{n_}.png')
Image.fromarray(np.where(hull[..., None] > 0, Os, 128).astype(np.uint8)).save(f'{a.out}/_hull_src.png')
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
print(json.dumps(rep, indent=1))
