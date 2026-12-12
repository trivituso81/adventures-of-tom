#!/usr/bin/env python3
"""wct micro prep (2026-12-11): wct-Aopen (mouth only onto wct-A) and wct-prop-smallcushion. Free, no fal spend.
  python3 -I tools/polish/wct_micro_prep.py <Rose open-mouth jpeg> <cushion jpeg> <out dir>
Both files: resize to 720x1280 (box filter), border-connected grey within 14 levels of #808080 snapped to exact #808080.
wct-Aopen: the open picture is registered to wct-A on the hair and forehead rows (no face), then only the mouth and jaw are pasted
onto wct-A (convex hull of the changed region below the nose, dilated 9 px, 4 px inner feather); every pixel outside the mask is asserted
identical to wct-A. The cushion picture is only resized and snapped; its bounding box is reported."""
import sys, os, json
import numpy as np, cv2
from PIL import Image
OPEN, CUSH, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
KF = 'art/raw/keyframes/rose-prankster/'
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
def shift(a, dx, dy):
    out = np.full_like(a, 128); h, w = a.shape[:2]
    ys = slice(max(0, dy), min(h, h + dy)); yd = slice(max(0, -dy), min(h, h - dy))
    xs = slice(max(0, dx), min(w, w + dx)); xd = slice(max(0, -dx), min(w, w - dx))
    out[ys, xs] = a[yd, xd]; return out
rep = {}
A = np.asarray(Image.open(KF + 'wct-A.png').convert('RGB')).copy()
O = snap(load(OPEN))
fg = np.abs(A.astype(int) - 128).max(axis=2) > 14
top = int(np.where(fg.sum(1) > 3)[0].min())
rr = slice(top + 5, top + 130); best = None
for dy in range(-25, 26):
    for dx in range(-25, 26):
        d = np.abs(shift(O, dx, dy)[rr].astype(int) - A[rr].astype(int)).mean()
        if best is None or d < best[0]: best = (d, dx, dy)
O = shift(O, best[1], best[2])
rep['registration'] = dict(dx=best[1], dy=best[2], hair_rows_mean_abs_diff=round(float(best[0]), 3))
D = np.abs(O.astype(int) - A.astype(int)).max(axis=2).astype(np.float32); Dm = cv2.GaussianBlur(D, (0, 0), 2.0)
roi = np.zeros(D.shape, bool); roi[top + 165:top + 300, 200:390] = True   # below the nose: mouth, smile line, chin and jaw
m0 = ((Dm > 18) & roi).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m0, connectivity=8)
keep = [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 20]; assert keep
pts = np.column_stack(np.where(np.isin(lab, keep)))[:, ::-1].astype(np.int32)
M = np.zeros(D.shape, np.uint8); cv2.fillConvexPoly(M, cv2.convexHull(pts), 1)
M = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
ys, xs = np.where(M > 0)
rep['mouth_mask'] = dict(px=int(M.sum()), bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])
out_diff = (Dm > 18) & (M == 0); rep['open_vs_closed_diff_outside_mask_over_18_px'] = int(out_diff.sum())
dist = cv2.distanceTransform(M, cv2.DIST_L2, 3); alpha = np.clip(dist / 4.0, 0, 1)[..., None]
comp = (A * (1 - alpha) + O * alpha).round().astype(np.uint8)
outside = M == 0
assert (comp[outside] == A[outside]).all(); rep['outside_mask_identical_to_A'] = True; rep['outside_px'] = int(outside.sum())
resid = np.abs(O.astype(int) - comp.astype(int)).max(axis=2); rep['residual_vs_open_inside_mask_over_25'] = int(((resid > 25) & (M > 0)).sum())
Image.fromarray((M * 255).astype(np.uint8)).save('/tmp/wct-Aopen-mask.png')
C = snap(load(CUSH)); f = np.abs(C.astype(int) - 128).max(axis=2) > 14
r, c = np.where(f); rep['cushion'] = dict(bbox=[int(c.min()), int(r.min()), int(c.max()), int(r.max())], cx=float((c.min() + c.max()) / 2), cy=float((r.min() + r.max()) / 2), fg_px=int(f.sum()))
os.makedirs(OUT, exist_ok=True)
for name, arr in (('wct-Aopen', comp), ('wct-prop-smallcushion', C)):
    Image.fromarray(arr).save(f'{OUT}/{name}.png')
    corners = [tuple(int(v) for v in arr[y, x]) for y, x in ((0, 0), (0, 719), (1279, 0), (1279, 719))]
    assert all(v == (128, 128, 128) for v in corners), (name, corners)
print(json.dumps(rep, indent=1))
