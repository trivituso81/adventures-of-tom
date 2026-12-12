#!/usr/bin/env python3
"""Lamby Group Hug (Rose, Lamby Lover Capstone, move kingdom_of_ten_thousand_blankets, 12-11 remake) keyframe prep (2026-12-11).
Free, no fal spend. Same method as bas_prep.py.

  python3 -I tools/polish/lgh_prep.py <anchor png> <dir with the Gemini files> <out dir> [report json]

Anchor: art/raw/stage/studio-rose-cozy-idle-grey.png (pink bunny-and-lamb hoodie), read only, feet row 1097.
1. Resize each file to 720x1280 (box filter); snap border-connected grey within 14 levels of #808080 to exact #808080.
2. lgh-A and lgh-B: shifted up to +/- 6 px each way (dx on the feet x-centre, dy on the feet row) to the anchor.
   lgh-C: dy only so its lowest tiptoe shoe tip sits on row 1097 (no limit was set for C; the shift is reported).
3. lgh-Aopen (onto lgh-A) and lgh-Copen (onto lgh-C): only mouth and jaw taken from the open picture (hard outer edge,
   4 px inner feather); every pixel outside the mask is asserted identical to the closed picture. The open picture is
   first registered to the closed one on the hair rows; if the head is posed differently (Copen), the mouth patch is
   registered again on the nose and cheek just above it, so the mouth lands where the closed face's mouth is.
MAP (Gemini file to keyframe) was chosen by eye 2026-12-11. The zip held 7 files: three closed-eye B candidates,
(1), (3) and (5); (5) is used (chin on Lamby's head, Lamby's face unchanged); (1) has Lamby's eyes shut and (3) has her chin
beside, not on, Lamby's head."""
import sys, os, json
import numpy as np, cv2
from PIL import Image

ANCHOR, Z, OUT = sys.argv[1], sys.argv[2].rstrip('/') + '/', sys.argv[3]
REPORT = sys.argv[4] if len(sys.argv) > 4 else '/tmp/lgh-report.json'
FEET, LIM = 1097, 6
NOLIM = ('lgh-A',)   # 12-11 17:55 (Tom): lgh-A takes its full shift, no clamp, so its feet sit exactly on the anchor's x-centre; lgh-Aopen follows it by registration
G = 'Gemini_Generated_Image_6bbp9z6bbp9z6bbp'
MAP = {'lgh-A': G + '(4).jpeg', 'lgh-B': G + '(5).jpeg', 'lgh-C': G + '(2).jpeg',
       'lgh-Aopen': G + '.jpeg',
       'lgh-Copen': 'lgh-Copen-v2.jpg',            # Tom's second attachment of 12-11 17:55 (Gemini_Generated_Image_yzyjkbyzyjkbyzyj.jpeg), replaces the zip's (6)
       'lgh-prop-giantlamby': 'lgh-giantlamby-raw.jpg'}   # Tom's first attachment of 12-11 17:55 (..yzyj1.jpeg): standalone worn grey-beige Lamby, arms open
# mouth window below the nose, in 720x1280 coordinates (y0, y1, x0, x1)
ROI = {'A': dict(roi=(560, 645, 250, 410), ell=None),
       # lgh-Copen is NOT a clean twin of lgh-C (its head is turned and tilted down: eyes, jaw line, lamb and body all differ), so a
       # hull of the differences would drag in the jaw. Instead one ellipse around the closed smile and the open mouth, chosen by
       # eye 2026-12-11: open picture shifted (dx, dy) so its mouth sits on the closed mouth, centre (cx, cy), semi-axes (ax, ay),
       # kept 10 px inside the closed figure's silhouette so the face outline is never touched.
       'C': dict(roi=None, ell=dict(dx=5, dy=-5, cx=306, cy=581, ax=50, ay=19, inset=10))}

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
def best_shift(O, A, rows, cols, r):
    best = None
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d = np.abs(shift(O, dx, dy)[rows, cols].astype(int) - A[rows, cols].astype(int)).mean()
            if best is None or d < best[0]: best = (d, dx, dy)
    return best

os.makedirs(OUT, exist_ok=True)
rep = {}
anchor = np.asarray(Image.open(ANCHOR).convert('RGB')).copy()
assert anchor.shape == (1280, 720, 3)
it, ib, ix = feet(anchor)
rep['anchor(read only)'] = dict(top=it, feet=ib, h=ib - it + 1, fx=ix)
imgs = {}
for k in ('lgh-A', 'lgh-B', 'lgh-C'):
    a = snap(load(Z + MAP[k])); t, b, x = feet(a)
    dy = FEET - b
    dx = int(round(ix - x)) if k in ('lgh-A', 'lgh-B') else 0
    if k == 'lgh-C': cdx, cdy = 0, dy
    elif k in NOLIM: cdx, cdy = dx, dy
    else: cdx, cdy = max(-LIM, min(LIM, dx)), max(-LIM, min(LIM, dy))
    rep[k] = dict(before=dict(top=t, feet=b, h=b - t + 1, fx=x), want_shift=dict(dx=dx, dy=dy), applied=dict(dx=cdx, dy=cdy))
    a = shift(a, cdx, cdy); t2, b2, x2 = feet(a); imgs[k] = a
    rep[k].update(after=dict(top=t2, feet=b2, h=b2 - t2 + 1, fx=x2), feet_off_by=b2 - FEET, fx_off_by=round(x2 - ix, 1))

def mouth_only(closed_key, open_key, tag):
    A = imgs[closed_key]; top = rep[closed_key]['after']['top']
    O = snap(load(Z + MAP[open_key]))
    d0, odx, ody = best_shift(O, A, slice(top + 5, top + 130), slice(None), 25)   # bow, hair and forehead rows
    O = shift(O, odx, ody)
    r = dict(registration=dict(dx=odx, dy=ody, hair_rows_mean_abs_diff=round(float(d0), 3)))
    ell = ROI[tag]['ell']
    if ell:
        O = shift(O, ell['dx'], ell['dy']); r['mouth_patch_shift'] = dict(dx=ell['dx'], dy=ell['dy'])
        D = np.abs(O.astype(int) - A.astype(int)).max(axis=2).astype(np.float32); Dm = cv2.GaussianBlur(D, (0, 0), 2.0)
        M = np.zeros(D.shape, np.uint8); cv2.ellipse(M, (ell['cx'], ell['cy']), (ell['ax'], ell['ay']), 0, 0, 360, 1, -1)
        fig = (np.abs(A.astype(int) - 128).max(axis=2) > 14).astype(np.uint8)
        fig = cv2.erode(fig, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ell['inset'] + 1, 2 * ell['inset'] + 1)))
        M = (M & fig).astype(np.uint8)
    else:
        D = np.abs(O.astype(int) - A.astype(int)).max(axis=2).astype(np.float32)
        Dm = cv2.GaussianBlur(D, (0, 0), 2.0)
        y0, y1, x0, x1 = ROI[tag]['roi']
        roi = np.zeros(D.shape, bool); roi[y0:y1, x0:x1] = True   # below the nose: mouth, smile line, chin and jaw only; the open picture's eyes and brows are NOT taken
        m0 = ((Dm > 18) & roi).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(m0, connectivity=8)
        keep = [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 20]
        assert keep, 'no mouth difference found'
        pts = np.column_stack(np.where(np.isin(lab, keep)))[:, ::-1].astype(np.int32)
        M = np.zeros(D.shape, np.uint8); cv2.fillConvexPoly(M, cv2.convexHull(pts), 1)
        M = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
        cnts, _ = cv2.findContours(M, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE); M2 = np.zeros_like(M); cv2.drawContours(M2, cnts, -1, 1, -1); M = M2
    ys, xs = np.where(M > 0)
    r['mouth_mask'] = dict(px=int(M.sum()), bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])
    r['open_vs_closed_diff_outside_mask_over_18_in_head_rows'] = int(((Dm > 18) & (M == 0))[top:top + 330].sum())
    dist = cv2.distanceTransform(M, cv2.DIST_L2, 3); alpha = np.clip(dist / 4.0, 0, 1)[..., None]
    comp = (A * (1 - alpha) + O * alpha).round().astype(np.uint8)
    outside = M == 0
    assert (comp[outside] == A[outside]).all(); r['outside_mask_identical_to_closed'] = True; r['outside_px'] = int(outside.sum())
    resid = np.abs(O.astype(int) - comp.astype(int)).max(axis=2)
    r['residual_vs_open_inside_mask_over_25'] = int(((resid > 25) & (M > 0)).sum())
    Image.fromarray((M * 255).astype(np.uint8)).save(f'/tmp/lgh-{tag}-mouth-mask.png')
    np.save(f'/tmp/lgh-{tag}-open-registered.npy', O)
    return comp, r
imgs['lgh-Aopen'], rep['lgh-Aopen'] = mouth_only('lgh-A', 'lgh-Aopen', 'A')
imgs['lgh-Copen'], rep['lgh-Copen'] = mouth_only('lgh-C', 'lgh-Copen', 'C')
g = snap(load(Z + MAP['lgh-prop-giantlamby'])); imgs['lgh-prop-giantlamby'] = g   # prop: resized and grey-snapped only, no shift
t, b, x = feet(g); rep['lgh-prop-giantlamby'] = dict(top=t, bottom=b, h=b - t + 1, note='resize 720x1280 (box), border grey within 14 levels snapped to exact 808080; not aligned to the anchor')
for name in ('lgh-A', 'lgh-B', 'lgh-C', 'lgh-Aopen', 'lgh-Copen', 'lgh-prop-giantlamby'):
    arr = imgs[name]; Image.fromarray(arr).save(f'{OUT}/{name}.png')
    c = [tuple(int(v) for v in arr[y, x]) for y, x in ((0, 0), (0, 719), (1279, 0), (1279, 719))]
    assert all(v == (128, 128, 128) for v in c), (name, c)
json.dump(rep, open(REPORT, 'w'), indent=1); print(json.dumps(rep, indent=1))
