#!/usr/bin/env python3
"""Safety-Scissor Trim Part 2 prep (sstkf2, 2026-12-11). Free, no fal spend.
  python3 -I tools/polish/sst_part2.py <dir with C2_raw.png Copen_raw.png prop_raw.png (768x1376 fal outputs)> <out dir>
sst-C: the redo, prepped like sst_prep.py (720x1280, grey padded, shifted to feet row 1095 and feet x-centre 369.5).
sst-Copen: registered on sst-C over the eyes, then ONLY the mouth and jaw (a convex outline of the changes inside a box around them, 4 px feathered) is pasted onto sst-C.
sst-prop-snip: scaled to 720x1280 and the border grey snapped to #808080; margins are reported."""
import sys, os, json
import numpy as np, cv2
from PIL import Image
SRC = sys.argv[1].rstrip('/') + '/'; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
def load(n):
    im = Image.open(SRC + n + '.png').convert('RGB'); w = round(768 * 1280 / 1376); im = im.resize((w, 1280), Image.LANCZOS)
    c = Image.new('RGB', (720, 1280), (128, 128, 128)); c.paste(im, ((720 - w) // 2, 0)); return np.asarray(c).copy()
def snap(a, tol=14):
    near = (np.abs(a.astype(int) - 128).max(axis=2) <= tol).astype(np.uint8); n, lab = cv2.connectedComponents(near, connectivity=4)
    b = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}; m = np.isin(lab, list(b)); o = a.copy(); o[m] = 128; return o
def fg(a): return np.abs(a.astype(int) - 128).max(axis=2) > 14
def feet(a, band=40):
    f = fg(a); r = np.where(f.sum(1) > 3)[0]; t, b = r.min(), r.max(); c = np.where(f[b - band:b + 1].sum(0) > 0)[0]; return int(t), int(b), (c.min() + c.max()) / 2
def shift(a, dx, dy):
    o = np.full_like(a, 128); h, w = a.shape[:2]
    o[max(0, dy):min(h, h + dy), max(0, dx):min(w, w + dx)] = a[max(0, -dy):min(h, h - dy), max(0, -dx):min(w, w - dx)]; return o
rep = {}
C = snap(load('C2_raw')); t, b, x = feet(C); dy = 1095 - b; dx = int(round(369.5 - x)); assert abs(dy) <= 6 and abs(dx) <= 6, (dx, dy)
C = shift(C, dx, dy); rep['C'] = dict(shift=(dx, dy), feet=feet(C), h=feet(C)[1] - feet(C)[0] + 1)
O = snap(load('Copen_raw')); best = None
for dy in range(-8, 9):
    for dx in range(-8, 9):
        s = np.abs(shift(O, dx, dy)[400:500, 230:430].astype(int) - C[400:500, 230:430].astype(int)).mean()
        if best is None or s < best[0]: best = (s, dx, dy)
Os = shift(O, best[1], best[2]); rep['register'] = dict(dx=best[1], dy=best[2], eye_diff=float(best[0]))
box = np.zeros(C.shape[:2], bool); box[515:650, 265:410] = True
d = (np.abs(Os.astype(int) - C.astype(int)).sum(2) > 110) & box
m = cv2.dilate(d.astype(np.uint8), np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m); keep = np.zeros_like(m)
for i in range(1, n):
    if st[i, 4] > 60: keep[lab == i] = 1
pts = cv2.findNonZero(keep); hull = np.zeros_like(keep); cv2.fillConvexPoly(hull, cv2.convexHull(pts), 1)
soft = cv2.GaussianBlur(hull.astype(np.float32), (0, 0), 2)[..., None] * (box[..., None])
out = (C * (1 - soft) + Os * soft).round().astype(np.uint8); ys, xs = np.where(hull > 0)
rep['mouth_box'] = dict(x0=int(xs.min()), x1=int(xs.max()), y0=int(ys.min()), y1=int(ys.max()), px=int(hull.sum()))
chg = np.abs(out.astype(int) - C.astype(int)).sum(2) > 0; cy, cx = np.where(chg)
rep['changed_px'] = int(chg.sum()); rep['changed_box'] = dict(x0=int(cx.min()), x1=int(cx.max()), y0=int(cy.min()), y1=int(cy.max()))
P = snap(load('prop_raw')); f = fg(P); ys2, xs2 = np.where(f)
rep['prop'] = dict(x0=int(xs2.min()), x1=int(xs2.max()), y0=int(ys2.min()), y1=int(ys2.max()), margins=dict(left=int(xs2.min()), right=int(719 - xs2.max()), top=int(ys2.min()), bottom=int(1279 - ys2.max())), centre=((xs2.min() + xs2.max()) / 2, (ys2.min() + ys2.max()) / 2))
for n_, a in (('C', C), ('Copen', out), ('prop-snip', P)): Image.fromarray(a).save(f'{OUT}/sst-{n_}.png')
print(json.dumps(rep, indent=1))
