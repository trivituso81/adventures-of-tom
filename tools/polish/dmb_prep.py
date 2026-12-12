#!/usr/bin/env python3
"""Deedee Makes It Better (dmb, Registered Nut Skill 1) keyframe prep (card c-deedeekf1, 2026-12-11). Free, no fal spend.
Same method as nsp_prep.py, with the one-scale step of the standard nurse set (std-deedee-nurse-keyframes-prep.md).

  python3 -I tools/polish/dmb_prep.py <dir with the 5 Gemini jpegs> <out dir> [--report <json>]

File map (found by eye, every picture looked at):
  dmb-A          Gemini_Generated_Image_4lvfqw4lvfqw4lvf.jpeg       both hands on hips, closed smile
  dmb-Aopen      Gemini_Generated_Image_hyq6e6hyq6e6hyq6(1).jpeg   same pose, mouth open
  dmb-B          Gemini_Generated_Image_hyq6e6hyq6e6hyq6.jpeg      near palm under chin, far hand on hip, puckered lips
  dmb-prop-bandage Gemini_Generated_Image_hyq6e6hyq6e6hyq6(2).jpeg  the bandage
  (Gemini_Generated_Image_4lvfqw4lvfqw4lvf(1).jpeg is a sixth, unrequested pose: far palm out; not used.)

Steps: 720x1280 box resize, border grey snapped to #808080, ONE scale for the three figures (anchor height over their
measured height, about the feet), then a pure shift to the nurse anchor's feet row and feet centre. dmb-Aopen gets the
same transform, is registered to dmb-A on the upper face, and only its mouth and jaw are pasted onto dmb-A (every pixel
outside the mask is asserted byte-identical). The bandage is resized and background-snapped only."""
import sys, os, json, shutil
import numpy as np, cv2
from PIL import Image

ANCHOR = 'art/raw/stage/studio-deedee-nurse-idle-grey.png'
MAP = {'dmb-A': 'Gemini_Generated_Image_4lvfqw4lvfqw4lvf.jpeg',
       'dmb-Aopen': 'Gemini_Generated_Image_hyq6e6hyq6e6hyq6(1).jpeg',
       'dmb-B': 'Gemini_Generated_Image_hyq6e6hyq6e6hyq6.jpeg',
       'dmb-prop-bandage': 'Gemini_Generated_Image_hyq6e6hyq6e6hyq6(2).jpeg'}
Z = sys.argv[1].rstrip('/') + '/'
OUT = sys.argv[2]
REPORT = sys.argv[sys.argv.index('--report') + 1] if '--report' in sys.argv else '/tmp/dmb-report.json'
os.makedirs(OUT, exist_ok=True)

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
    rows = np.where(fg.sum(1) > 3)[0]; t, b = rows.min(), rows.max()
    cols = np.where(fg[b - band:b + 1].sum(0) > 0)[0]
    return int(t), int(b), float((cols.min() + cols.max()) / 2)

def shift(a, dx, dy):
    out = np.full_like(a, 128); h, w = a.shape[:2]
    out[max(0, dy):min(h, h + dy), max(0, dx):min(w, w + dx)] = a[max(0, -dy):min(h, h - dy), max(0, -dx):min(w, w - dx)]
    return out

def rescale(a, s, piv):
    """Scale the whole picture by s about the pivot (x, y), box-style (INTER_AREA), grey padded."""
    h, w = a.shape[:2]
    r = cv2.resize(a, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
    ox = int(round(piv[0] - piv[0] * s)); oy = int(round(piv[1] - piv[1] * s))
    out = np.full_like(a, 128)
    ys0, xs0 = max(0, oy), max(0, ox)
    ys1, xs1 = min(h, oy + r.shape[0]), min(w, ox + r.shape[1])
    out[ys0:ys1, xs0:xs1] = r[ys0 - oy:ys1 - oy, xs0 - ox:xs1 - ox]
    return out

rep = {'file_map': MAP}
idle = snap(load(ANCHOR)); it, ib, ix = feet(idle)
rep['anchor'] = dict(path=ANCHOR, top=it, feet=ib, h=ib - it + 1, fx=ix)

raw = {n: snap(load(Z + f)) for n, f in MAP.items()}
figs = ['dmb-A', 'dmb-Aopen', 'dmb-B']
before = {n: feet(raw[n]) for n in figs}
# ONE factor for all three: anchor height over the median measured figure height (same rule as the standard nurse set)
S = (ib - it + 1) / float(np.median([b - t + 1 for t, b, x in before.values()]))
rep['scale'] = round(S, 4)
done = {}
for n in figs:
    t, b, x = before[n]
    a = snap(rescale(raw[n], S, (x, b)))
    t1, b1, x1 = feet(a)
    dy = int(ib - b1); dx = int(round(ix - x1))
    a = shift(a, dx, dy); t2, b2, x2 = feet(a)
    done[n] = a
    rep[n] = dict(before=dict(top=t, feet=b, h=b - t + 1, fx=x), shift_after_scale=dict(dx=dx, dy=dy),
                  after=dict(top=t2, feet=b2, h=b2 - t2 + 1, fx=x2),
                  offset_before_scale=dict(dx=round(ix - x, 1), dy=ib - b))
A = done['dmb-A']; O = done['dmb-Aopen']
# register Aopen to A on the upper face (forehead and eyes), above the mouth
best = None
for dy in range(-3, 4):
    for dx in range(-3, 4):
        d = np.abs(shift(O, dx, dy)[330:440].astype(int) - A[330:440].astype(int)).mean()
        if best is None or d < best[0]: best = (d, dx, dy)
_, odx, ody = best; O = shift(O, odx, ody)
rep['dmb-Aopen-registration'] = dict(dx=odx, dy=ody, upper_face_mean_diff=round(float(best[0]), 3))
D = np.abs(O.astype(int) - A.astype(int)).max(axis=2).astype(np.float32)
Dm = cv2.GaussianBlur(D, (0, 0), 2.0)
roi = np.zeros(D.shape, bool); roi[430:610, 230:440] = True
m0 = ((Dm > 18) & roi).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m0, connectivity=8)
keep = [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 20]
assert keep, 'no mouth change found'
pts = np.column_stack(np.where(np.isin(lab, keep)))[:, ::-1].astype(np.int32)
M = np.zeros(D.shape, np.uint8); cv2.fillConvexPoly(M, cv2.convexHull(pts), 1)
M = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
cnts, _ = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); M2 = np.zeros_like(M); cv2.drawContours(M2, cnts, -1, 1, -1); M = M2
ys, xs = np.where(M > 0)
rep['mouth_mask'] = dict(px=int(M.sum()), bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])
# any change of 18+ outside the face box means more than the mouth moved
outside_roi_change = int(((Dm > 18) & ~roi).sum()); rep['changes_over_18_outside_face_box_px'] = outside_roi_change
dist = cv2.distanceTransform(M, cv2.DIST_L2, 3); alpha = np.clip(dist / 4.0, 0, 1)[..., None]
comp = (A * (1 - alpha) + O * alpha).round().astype(np.uint8)
outside = M == 0
assert (comp[outside] == A[outside]).all(); rep['outside_mask_identical_to_A'] = True; rep['outside_px'] = int(outside.sum())

for name, arr in [('dmb-A', A), ('dmb-Aopen', comp), ('dmb-B', done['dmb-B'])]:
    Image.fromarray(arr).save(f'{OUT}/{name}.png')
P = raw['dmb-prop-bandage']; Image.fromarray(P).save(f'{OUT}/dmb-prop-bandage.png')
fg = (np.abs(P.astype(int) - 128).max(axis=2) > 14); rows = np.where(fg.sum(1) > 3)[0]; cols = np.where(fg.sum(0) > 3)[0]
rep['dmb-prop-bandage'] = dict(top=int(rows.min()), bottom=int(rows.max()), x=[int(cols.min()), int(cols.max())], size=[720, 1280], resized_only=True)
for nme, f in MAP.items():  # the originals stay next to the prepped pictures (the scale is recorded, nothing redrawn)
    shutil.copyfile(Z + f, f'{OUT}/{nme}-raw.jpeg')
json.dump(rep, open(REPORT, 'w'), indent=1); print(json.dumps(rep, indent=1))
