#!/usr/bin/env python3
"""Safety-Scissor Trim keyframe prep (sst, Grace Craft Artist Skill 1; 2026-12-11). Free, no fal spend.
  python3 -I tools/polish/sst_prep.py <dir with A_raw.png B_raw.png C_raw.png (768x1376 fal outputs)> <out dir>
Scales each to 720x1280 (height 1280, grey padded at the sides), snaps border grey to #808080, shifts only (feet row 1095, feet x-centre to 369.5 when within 6 px),
then pastes only the changed hand and scissor region of B (registered on the body) onto the prepared A so every other pixel of B is A's. Prints a JSON report."""
import sys, os, json
import numpy as np, cv2
from PIL import Image
SRC = sys.argv[1].rstrip('/') + '/'; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
def load(n):
    im = Image.open(SRC + n + '_raw.png').convert('RGB'); w = round(768 * 1280 / 1376)
    im = im.resize((w, 1280), Image.LANCZOS); c = Image.new('RGB', (720, 1280), (128, 128, 128)); c.paste(im, ((720 - w) // 2, 0)); return np.asarray(c).copy()
def snap(a, tol=14):
    near = (np.abs(a.astype(int) - 128).max(axis=2) <= tol).astype(np.uint8); n, lab = cv2.connectedComponents(near, connectivity=4)
    b = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}; m = np.isin(lab, list(b)); o = a.copy(); o[m] = 128; return o
def fg(a): return np.abs(a.astype(int) - 128).max(axis=2) > 14
def feet(a, band=40):
    f = fg(a); r = np.where(f.sum(1) > 3)[0]; t, b = r.min(), r.max(); c = np.where(f[b - band:b + 1].sum(0) > 0)[0]; return int(t), int(b), (c.min() + c.max()) / 2
def shift(a, dx, dy):
    o = np.full_like(a, 128); h, w = a.shape[:2]
    o[max(0, dy):min(h, h + dy), max(0, dx):min(w, w + dx)] = a[max(0, -dy):min(h, h - dy), max(0, -dx):min(w, w - dx)]; return o
rep = {}; P = {}
for n in 'ABC':
    a = snap(load(n)); t, b, x = feet(a); dy = 1095 - b; dx = int(round(369.5 - x))
    note = None
    if abs(dy) > 6: note = 'feet row %d px off (more than 6), not shifted' % dy; dy = 0
    if abs(dx) > 6: note = (note or '') + ' feet x-centre %.1f is %d px off, x not shifted' % (x, dx); dx = 0
    a = shift(a, dx, dy); t2, b2, x2 = feet(a); P[n] = a
    rep[n] = dict(before=dict(top=t, feet=b, h=b - t + 1, fx=x), shift=dict(dx=dx, dy=dy), after=dict(top=t2, feet=b2, h=b2 - t2 + 1, fx=x2), note=note)
# B: register on A over the head and torso (above the arms' reach), then paste only what changed
A, B = P['A'], P['B']; best = None
for dy in range(-8, 9):
    for dx in range(-8, 9):
        s = np.abs(shift(B, dx, dy)[330:700, 250:520].astype(int) - A[330:700, 250:520].astype(int)).mean()
        if best is None or s < best[0]: best = (s, dx, dy)
_, rdx, rdy = best; Bs = shift(B, rdx, rdy)
d = (np.abs(Bs.astype(int) - A.astype(int)).sum(2) > 60) & (fg(A) | fg(Bs))
# region: only the far hand and scissors (the viewer's left of the body); body, head, near hand stay A's
reg = np.zeros_like(d); reg[540:760, 70:240] = True   # the scissors and the gripping fingers only; her face, hair and body stay A's
m = (d & reg).astype(np.uint8); m = cv2.dilate(m, np.ones((9, 9), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(m)
keep = np.zeros_like(m)
for i in range(1, n):
    if st[i, 4] > 60: keep[lab == i] = 1
hull = np.zeros_like(keep); pts = cv2.findNonZero(keep)
if pts is not None: cv2.fillConvexPoly(hull, cv2.convexHull(pts), 1)
soft = cv2.GaussianBlur(hull.astype(np.float32), (0, 0), 3)[..., None]; out = (A * (1 - soft) + Bs * soft).round().astype(np.uint8)
rep['B_register'] = dict(dx=rdx, dy=rdy, body_diff=float(best[0])); ys, xs = np.where(hull > 0)
rep['B_paste_box'] = dict(x0=int(xs.min()), x1=int(xs.max()), y0=int(ys.min()), y1=int(ys.max()), px=int(hull.sum())) if len(ys) else None
outside = np.abs(out.astype(int) - A.astype(int)).sum(2) > 0; rep['B_changed_outside_box'] = int((outside & (cv2.dilate(hull, np.ones((13, 13), np.uint8)) == 0)).sum())
for n, a in (('A', A), ('B', out), ('C', P['C'])): Image.fromarray(a).save(f'{OUT}/sst-{n}.png')
print(json.dumps(rep, indent=1))
