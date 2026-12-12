#!/usr/bin/env python3
"""Deedee Registered Nut keyframe prep for four moves in one pass: asw, ccm, wbt, tmb (card c-deedeekf1, 2026-12-11).
Free, no fal spend. Same method as dmb_prep.py (one scale per move, then a pure shift) with each move kept apart:
every move reads only its own zip folder and writes only its own files.

  python3 -I tools/polish/rn4_prep.py <move code> <dir with that move's Gemini jpegs> <out dir> [--report <json>]

File maps were found by eye (every picture looked at, never from the Gemini names); they are the MAPS table below.

Steps per move:
1. 720x1280 box resize; border-connected grey within 14 levels of #808080 snapped to exact #808080.
2. ONE scale for the move's figure frames (anchor height over the median height of the move's upright closed-mouth
   frames), about each frame's own feet, INTER_AREA. Gemini was handed the raw nurse picture, whose figure is about
   1,008 px tall at 720x1280, against the prepped anchor's 761 px; dmb took the same step (0.7542, approved by Tom 12-11).
3. Pure shift: feet row to 1097; feet x-centre to the anchor's for frames in XALIGN, the move's first frame's dx for
   frames aligned on the feet row only (the leaning asw-B and asw-B2). Any post-scale shift over 6 px is FLAGGED.
4. Each *open twin: same scale and shift as its closed frame, registered on the upper face (forehead and eyes, +/-12 px),
   then only the mouth and jaw pasted onto the closed frame (hard outer edge, 4 px inner feather); every pixel outside
   the mask asserted identical to the closed frame.
5. Props: resize and snap only.
The anchor is read, never rewritten."""
import sys, os, json, shutil
import numpy as np, cv2
from PIL import Image, ImageDraw

ANCHOR = 'art/raw/stage/studio-deedee-nurse-idle-grey.png'
FEET, LIM = 1097, 6
G = 'Gemini_Generated_Image_'
MAPS = {
    'asw': {'asw-A': G + 'dimdeodimdeodimd.jpeg', 'asw-Aopen': G + 'beu1l7beu1l7beu1.jpeg',
            'asw-B': G + 'dimdeodimdeodimd(1).jpeg', 'asw-B2': G + 'dimdeodimdeodimd(2).jpeg',
            'asw-prop-swipe': G + 'beu1l7beu1l7beu1(1).jpeg'},
    'ccm': {'ccm-A': G + '5d7y85d7y85d7y85.jpeg', 'ccm-Aopen': G + 'lxpmuclxpmuclxpm.jpeg',
            'ccm-B': G + '5d7y85d7y85d7y85(1).jpeg', 'ccm-prop-cup': G + 'lxpmuclxpmuclxpm(1).jpeg'},
    'wbt': {'wbt-A': G + '6ivspr6ivspr6ivs.jpeg', 'wbt-Aopen': G + '95en0995en0995en.jpeg',
            'wbt-B': G + '6ivspr6ivspr6ivs(1).jpeg', 'wbt-prop-folded': G + '95en0995en0995en(1).jpeg',
            'wbt-prop-wrap': G + '95en0995en0995en(2).jpeg'},
    'tmb': {'tmb-A': G + 'h0kc2h0kc2h0kc2h.jpeg', 'tmb-Aopen': G + 'umkx04umkx04umkx.jpeg',
            'tmb-B': G + 'h0kc2h0kc2h0kc2h(1).jpeg', 'tmb-Bopen': G + 'umkx04umkx04umkx(1).jpeg',
            'tmb-C': G + 'h0kc2h0kc2h0kc2h(2).jpeg', 'tmb-prop-moon': G + 'i9dcv7i9dcv7i9dc.jpeg',
            'tmb-prop-wave': G + 'i9dcv7i9dcv7i9dc(1).jpeg', 'tmb-prop-beam': G + 'i9dcv7i9dcv7i9dc(2).jpeg'},
}
ROWONLY = {'asw-B', 'asw-B2'}  # brief: feet row only for the leaning frames

code, Z, OUT = sys.argv[1], sys.argv[2].rstrip('/') + '/', sys.argv[3]
REPORT = sys.argv[sys.argv.index('--report') + 1] if '--report' in sys.argv else f'/tmp/{code}-report.json'
MAP = MAPS[code]
os.makedirs(OUT, exist_ok=True)


def load(p):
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


def rescale(a, s, piv):
    h, w = a.shape[:2]
    r = cv2.resize(a, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)
    ox = int(round(piv[0] - piv[0] * s)); oy = int(round(piv[1] - piv[1] * s))
    out = np.full_like(a, 128)
    ys0, xs0 = max(0, oy), max(0, ox); ys1, xs1 = min(h, oy + r.shape[0]), min(w, ox + r.shape[1])
    out[ys0:ys1, xs0:xs1] = r[ys0 - oy:ys1 - oy, xs0 - ox:xs1 - ox]
    return out


rep = {'move': code, 'file_map': MAP, 'flags': []}
idle = load(ANCHOR); it, ib, ix = feet(idle); ih = ib - it + 1
rep['anchor'] = dict(path=ANCHOR, top=it, feet=ib, h=ih, fx=ix)
names = list(MAP)
props = [n for n in names if '-prop-' in n]
opens = [n for n in names if n.endswith('open')]
closed = [n for n in names if n not in props and n not in opens]
raw = {n: snap(load(Z + MAP[n])) for n in names}
before = {n: feet(raw[n]) for n in closed + opens}
for n in closed:
    t, b, x = before[n]
    rep.setdefault('raw_offsets_before_scale', {})[n] = dict(top=t, feet=b, h=b - t + 1, fx=x, dx=round(ix - x, 1), dy=ib - b)
S = ih / float(np.median([before[n][1] - before[n][0] + 1 for n in closed]))
rep['scale'] = round(S, 4)
first = closed[0]
done, tf = {}, {}
for n in closed:
    t, b, x = before[n]
    a = snap(rescale(raw[n], S, (x, b)))
    t1, b1, x1 = feet(a)
    dy = int(ib - b1)
    dx = done[first + '_dx'] if n in ROWONLY else int(round(ix - x1))
    if n == first: done[first + '_dx'] = dx
    a = shift(a, dx, dy); t2, b2, x2 = feet(a)
    done[n] = a; tf[n] = (x, b, dx, dy)
    rep[n] = dict(after_scale_before_shift=dict(top=t1, feet=b1, h=b1 - t1 + 1, fx=x1), shift_after_scale=dict(dx=dx, dy=dy),
                  after=dict(top=t2, feet=b2, h=b2 - t2 + 1, fx=x2), aligned='feet row only (first frame dx)' if n in ROWONLY else 'feet row and feet x-centre')
    if abs(dx) > LIM or abs(dy) > LIM:
        rep['flags'].append(f'{n}: post-scale shift dx {dx}, dy {dy} (over {LIM} px)')

zooms = []
for o in opens:
    c = o[:-4]
    A = done[c]
    x, b, dx, dy = tf[c]
    O = shift(snap(rescale(raw[o], S, (x, b))), dx, dy)  # the closed frame's exact transform
    top = rep[c]['after']['top']
    rows = slice(top + 15, top + 150)  # forehead and eyes, above the mouth
    best = None
    for ddy in range(-12, 13):
        for ddx in range(-12, 13):
            d = np.abs(shift(O, ddx, ddy)[rows].astype(int) - A[rows].astype(int)).mean()
            if best is None or d < best[0]: best = (d, ddx, ddy)
    d0, odx, ody = best; O = shift(O, odx, ody)
    D = np.abs(O.astype(int) - A.astype(int)).max(axis=2).astype(np.float32)
    Dm = cv2.GaussianBlur(D, (0, 0), 2.0)
    fx = rep[c]['after']['fx']
    y0, y1 = top + 170, top + 265           # mouth, smile lines and jaw (face box, below the nose)
    x0, x1 = int(fx - 110), int(fx + 75)
    roi = np.zeros(D.shape, bool); roi[y0:y1, x0:x1] = True
    m0 = ((Dm > 18) & roi).astype(np.uint8)
    n_, lab, st, _ = cv2.connectedComponentsWithStats(m0, connectivity=8)
    keep = [k for k in range(1, n_) if st[k, cv2.CC_STAT_AREA] >= 20]
    assert keep, f'{o}: no mouth change found'
    pts = np.column_stack(np.where(np.isin(lab, keep)))[:, ::-1].astype(np.int32)
    M = np.zeros(D.shape, np.uint8); cv2.fillConvexPoly(M, cv2.convexHull(pts), 1)
    M = cv2.dilate(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))); M[~roi] = 0
    ys, xs = np.where(M > 0)
    dist = cv2.distanceTransform(M, cv2.DIST_L2, 3); alpha = np.clip(dist / 4.0, 0, 1)[..., None]
    comp = (A * (1 - alpha) + O * alpha).round().astype(np.uint8)
    outside = M == 0
    assert (comp[outside] == A[outside]).all()
    resid = np.abs(O.astype(int) - comp.astype(int)).max(axis=2)
    rep[o] = dict(source=MAP[o], registration=dict(extra_dx=odx, extra_dy=ody, upper_face_mean_abs_diff=round(float(d0), 3)),
                  face_box=[x0, y0, x1, y1], mouth_mask=dict(px=int(M.sum()), bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())]),
                  outside_mask_identical_to_closed=True, outside_px=int(outside.sum()),
                  open_vs_closed_change_over_18_outside_face_box_px=int(((Dm > 18) & ~roi).sum()),
                  residual_vs_open_inside_mask_over_25_px=int(((resid > 25) & (M > 0)).sum()))
    if d0 > 6: rep['flags'].append(f'{o}: upper face registers poorly (mean abs diff {d0:.2f})')
    done[o] = comp
    zx0, zx1, zy0, zy1 = int(fx - 150), int(fx + 110), top + 120, top + 300
    cols = [Image.fromarray(arr[zy0:zy1, zx0:zx1]).resize(((zx1 - zx0) * 2, (zy1 - zy0) * 2), Image.LANCZOS) for arr in (A, O, comp)]
    cols.append(Image.fromarray((np.dstack([M * 255] * 3)).astype(np.uint8)[zy0:zy1, zx0:zx1]).resize(((zx1 - zx0) * 2, (zy1 - zy0) * 2), Image.NEAREST))
    z = Image.new('RGB', (sum(cc.width for cc in cols) + 18, cols[0].height), (255, 0, 255)); xx = 0
    for cc in cols: z.paste(cc, (xx, 0)); xx += cc.width + 6
    zooms.append(z)
for p in props:
    P = raw[p]; done[p] = P
    fg = (np.abs(P.astype(int) - 128).max(axis=2) > 14); ys2, xs2 = np.where(fg)
    rep[p] = dict(source=MAP[p], bbox=[int(xs2.min()), int(ys2.min()), int(xs2.max()), int(ys2.max())], resized_and_snapped_only=True)

for n in names:
    arr = done[n]
    cc = [tuple(int(v) for v in arr[y, x]) for y, x in ((0, 0), (0, 719), (1279, 0), (1279, 719))]
    assert all(v == (128, 128, 128) for v in cc), (n, cc)
    Image.fromarray(arr).save(f'{OUT}/{n}.png')
    shutil.copyfile(Z + MAP[n], f'{OUT}/{n}-raw.jpeg')
# sheet: anchor then every file; red = feet row, cyan = anchor feet centre, yellow = anchor head top
order = closed + opens + props
sh = Image.new('RGB', ((len(order) + 1) * 366, 640 + 24), (255, 255, 255)); dsh = ImageDraw.Draw(sh)
for i, (nm, arr) in enumerate([('anchor', idle)] + [(n, done[n]) for n in order]):
    t = Image.fromarray(arr); d = ImageDraw.Draw(t)
    d.line([(0, FEET), (719, FEET)], fill=(255, 0, 0), width=2); d.line([(ix, 0), (ix, 1279)], fill=(0, 255, 255), width=1)
    d.line([(0, it), (719, it)], fill=(255, 255, 0), width=1)
    sh.paste(t.resize((360, 640), Image.LANCZOS), (i * 366, 24)); dsh.text((i * 366 + 4, 6), nm, fill=(0, 0, 0))
sh.save(f'/tmp/{code}-keyframes-sheet.jpg', quality=88)
if zooms:
    zh = sum(z.height for z in zooms) + 6 * len(zooms); zw = max(z.width for z in zooms)
    Z2 = Image.new('RGB', (zw, zh), (255, 0, 255)); yy = 0
    for z in zooms: Z2.paste(z, (0, yy)); yy += z.height + 6
    Z2.save(f'/tmp/{code}-mouth-zoom.jpg', quality=88)
json.dump(rep, open(REPORT, 'w'), indent=1); print(json.dumps(rep, indent=1))
