#!/usr/bin/env python3
"""Masterpiece Portrait Makeover keyframe prep (mpm, Grace Craft Artist Capstone; mpmkf1, 2026-12-11). Free, no fal spend.
  python3 -I tools/polish/mpm_prep.py --A a.jpeg --Aopen aopen.jpeg --B b.jpeg --C c.jpeg --easel e.jpeg --portrait p.jpeg --glitter g.jpeg --out <dir> [--report r.json]
Tom's files come from Gemini as JPEGs (9:16, 1440x2560 or 1530x2720). Per picture:
  1. box-filter resize to 720x1280 (PIL BOX), saved as PNG;
  2. every grey pixel within 14 levels of #808080 that touches the border (4-connected) becomes exactly #808080;
  3. A, B, C only: shifted (no resize) so the lowest foot row is 1095 and the feet x-centre (lowest 40 rows) is 369.5, as gca-idle.png;
     a frame more than 6 px off in either axis is NOT shifted and the script exits 3 with the measurements;
  4. Aopen: registered on the aligned A over the eyes and nose (rows 440 to 535, no mouth in view), then ONLY the mouth and jaw (a convex hull of
     the changes inside a box) is pasted onto A. Outside the hull alpha is exactly 0 (hard outer edge); inside it ramps over 4 px. Asserts every
     pixel outside the hull is byte-identical to A;
  5. the three props (easel, portrait, glitterblast): steps 1 and 2 only (no shift, no paste).
Prints a JSON report."""
import sys, os, json, argparse
import numpy as np, cv2
from PIL import Image

ap = argparse.ArgumentParser()
for k in ('A', 'Aopen', 'B', 'C', 'easel', 'portrait', 'glitter', 'out'): ap.add_argument('--' + k, required=True)
ap.add_argument('--report', default=None)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
FEET_ROW, FEET_X, TOL = 1095, 369.5, 6

def load(p):
    im = Image.open(p).convert('RGB'); assert abs(im.size[0] / im.size[1] - 720 / 1280) < 1e-3, im.size
    return np.asarray(im.resize((720, 1280), Image.BOX)).copy(), im.size

def snap(x, tol=14):
    near = (np.abs(x.astype(int) - 128).max(axis=2) <= tol).astype(np.uint8)
    n, lab = cv2.connectedComponents(near, connectivity=4)
    b = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    m = np.isin(lab, list(b)); o = x.copy(); o[m] = 128
    return o, int(m.sum())

def fg(x): return np.abs(x.astype(int) - 128).max(axis=2) > 14

def feet(x, band=40):
    f = fg(x); r = np.where(f.sum(1) > 3)[0]; t, b = int(r.min()), int(r.max())
    c = np.where(f[b - band:b + 1].sum(0) > 0)[0]; return t, b, float((c.min() + c.max()) / 2)

def shift(x, dx, dy):
    o = np.full_like(x, 128); h, w = x.shape[:2]
    o[max(0, dy):min(h, h + dy), max(0, dx):min(w, w + dx)] = x[max(0, -dy):min(h, h - dy), max(0, -dx):min(w, w - dx)]; return o

rep = {}; P = {}; bad = False
for n in ('A', 'B', 'C'):
    x, src = load(getattr(a, n)); x, snapped = snap(x); t, b, fx = feet(x)
    dy = FEET_ROW - b; dx = int(np.floor(FEET_X - fx + 0.5))
    note = None
    if abs(dy) > TOL or abs(dx) > TOL: note = 'MORE THAN %d px OFF, not shifted' % TOL; bad = True
    else: x = shift(x, dx, dy)
    t2, b2, fx2 = feet(x); P[n] = x
    rep['mpm-' + n] = dict(source_size=src, border_grey_snapped_px=snapped, before=dict(top=t, feet_row=b, height=b - t + 1, feet_x=fx),
                           needed=dict(dx=FEET_X - fx, dy=dy), shift=dict(dx=dx, dy=dy), after=dict(top=t2, feet_row=b2, height=b2 - t2 + 1, feet_x=fx2), note=note)
if bad:
    print(json.dumps(rep, indent=1)); sys.exit(3)

A = P['A']; O, src = load(a.Aopen); O, snapped = snap(O)
# register Aopen on the aligned A over the eyes and nose (no mouth in view), +-14 px
best = None
for dy in range(-14, 15):
    for dx in range(-14, 15):
        s = np.abs(shift(O, dx, dy)[440:535, 290:420].astype(int) - A[440:535, 290:420].astype(int)).mean()
        if best is None or s < best[0]: best = (s, dx, dy)
Os = shift(O, best[1], best[2])
BX0, BX1, BY0, BY1 = 296, 366, 535, 592
box = np.zeros(A.shape[:2], bool); box[BY0:BY1 + 1, BX0:BX1 + 1] = True
d = (np.abs(Os.astype(int) - A.astype(int)).sum(2) > 110) & box
m = cv2.dilate(d.astype(np.uint8), np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
keep = np.zeros_like(m)
for i in range(1, n):
    if st[i, 4] > 60: keep[lab == i] = 1
hull = np.zeros_like(keep); cv2.fillConvexPoly(hull, cv2.convexHull(cv2.findNonZero(keep)), 1); hull &= box.astype(np.uint8)
alpha = np.clip(cv2.distanceTransform(hull, cv2.DIST_L2, 3) / 4.0, 0, 1)[..., None]
out = (A * (1 - alpha) + Os * alpha).round().astype(np.uint8)
outside = hull == 0
assert (out[outside] == A[outside]).all(), 'a pixel outside the mouth and jaw changed'
ys, xs = np.where(hull > 0); chg = np.abs(out.astype(int) - A.astype(int)).sum(2) > 0
rep['mpm-Aopen'] = dict(source_size=src, border_grey_snapped_px=snapped, register_on_A=dict(dx=best[1], dy=best[2], eyes_nose_mean_diff=float(best[0])),
    mouth_hull=dict(x0=int(xs.min()), x1=int(xs.max()), y0=int(ys.min()), y1=int(ys.max()), px=int(hull.sum())), box=dict(x0=BX0, x1=BX1, y0=BY0, y1=BY1),
    changed_px=int(chg.sum()), changed_px_outside_hull=int((chg & outside).sum()), byte_identical_outside_hull=True,
    rows_touched_by_changes=[int(np.where(chg)[0].min()), int(np.where(chg)[0].max())])
PR = {}
for key, path, name in (('easel', a.easel, 'mpm-prop-easel'), ('portrait', a.portrait, 'mpm-prop-portrait'), ('glitter', a.glitter, 'mpm-prop-glitterblast')):
    Pp, src = load(path); Pp, snapped = snap(Pp); f = fg(Pp); ys2, xs2 = np.where(f); PR[name] = Pp
    rep[name] = dict(source_size=src, border_grey_snapped_px=snapped, bbox=dict(x0=int(xs2.min()), x1=int(xs2.max()), y0=int(ys2.min()), y1=int(ys2.max())),
        margins=dict(left=int(xs2.min()), right=int(719 - xs2.max()), top=int(ys2.min()), bottom=int(1279 - ys2.max())), centre=[float((xs2.min() + xs2.max()) / 2), float((ys2.min() + ys2.max()) / 2)])
for n_, x in (('mpm-A', P['A']), ('mpm-B', P['B']), ('mpm-C', P['C']), ('mpm-Aopen', out)) + tuple(PR.items()):
    Image.fromarray(x).save(f'{a.out}/{n_}.png')
if a.report: json.dump(rep, open(a.report, 'w'), indent=1)
print(json.dumps(rep, indent=1))
