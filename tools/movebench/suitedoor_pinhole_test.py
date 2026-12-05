#!/usr/bin/env python3
"""movebench/suitedoor_pinhole_test.py (suitedoor1, card c-suitedoor1): no pinholes in the baked pictures of Suite Door Slide.
Same idea as pinhole_test.py (reservecard1) and zoneone_pinhole_test.py: an enclosed transparent hole in a baked picture counts as a PINHOLE when the lossless source there is the figure
(three source pixels in from any edge). This move was baked from keyed frames (tools/clip-bake/studio_matte.py frames: matte plus repair of enclosed holes), so the source is the raw
mp4 frame: a pixel is figure when it is not background-like (within 22 of the clip's corner colour, the rule studio_matte.repair uses). A real gap (between the arm and the body) is
background in the raw clip and never counts; a hole counts only when at least half of it is figure (eight-way connected holes, so the cut off tip of a gap is the gap). Each baked picture is placed on its source frame by cross-correlating its outline with the repaired outline (the baker's own placement
is not copied here); a match below 0.9 overlap fails the test, so a wrong frame can never pass quietly.
Covers all 63 pictures: open 30 (source frames 0 to 25, then 26/30/34/38), slide 30 (the same), the two talk pictures (hold A closed, hold A open mouth) and hold B.
The grey jeans (low saturation, below the belt) are counted on their own.
Usage (repo root): python3 -I tools/movebench/suitedoor_pinhole_test.py. Prints FAILS: [] when all pass."""
import os, sys, re, json, importlib.util
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.signal import fftconvolve
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
fails = []
def fail(m): fails.append(m); print('FAIL', m, flush=True)
def ok(m): print('ok  ', m, flush=True)
def load(name, path):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path)); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
sm = load('studio_matte', 'tools/clip-bake/studio_matte.py')
RAW = os.path.join(ROOT, 'art', 'raw', 'clips')
SRC = {k: (os.path.join(RAW, 'studio-tom-sds-%s-t1-matte.webm' % k), os.path.join(RAW, 'studio-tom-sds-%s-t1.mp4' % k)) for k in ('open', 'slide')}
STILL = {'holdA': 'studio-tom-sds-holdA-t1.png', 'holdAtalk': 'studio-tom-sds-holdAtalk-t1.png', 'holdB': 'studio-tom-sds-holdB-t1.png'}
for p in [x for pr in SRC.values() for x in pr] + [os.path.join(RAW, f) for f in STILL.values()]:
    if not os.path.exists(p): fail('source missing: ' + os.path.relpath(p, ROOT))
if fails: print('FAILS:', fails); sys.exit(1)
FRAMES = list(range(26)) + [26, 30, 34, 38]            # the pace line of the bake: 26:4:1,38:1:1
def bake(cid):
    js = open(os.path.join(ROOT, 'data', 'clips', cid + '.js'), encoding='utf-8').read()
    D = json.loads(re.search(r'bclipDefine\("%s",(\{.*\})\);' % cid, js).group(1))
    webp = np.asarray(Image.open(os.path.join(ROOT, 'art', 'clips', cid + '.webp')).convert('RGBA'))
    return D, webp
def full_mask(D, webp, i):
    k, W, H = D['k'], D['w'], D['h']; fw, fh = W * k, H * k
    x, y, w, h, ox, oy = D['rects'][i]; f = np.zeros((fh, fw), np.uint8); f[oy:oy + h, ox:ox + w] = webp[y:y + h, x:x + w, 3]; return f >= 128
def jeans_zone(a, top, feet):
    mx, mn = a.max(2).astype(int), a.min(2).astype(int); sat = (mx - mn) / np.maximum(mx, 1)
    z = (sat < .22) & (mx > 55) & (mx < 215); rows = np.zeros(z.shape, bool); rows[int(top + (feet - top) * .55):, :] = True; return z & rows
def place(baked, solid, s):
    """Offset (x0, y0) of the baked mask, resampled by s source pixels per baked pixel, on the source outline; returns x0, y0, overlap."""
    bw, bh = baked.shape[1], baked.shape[0]; nw, nh = max(1, int(round(bw * s))), max(1, int(round(bh * s)))
    bm = np.asarray(Image.fromarray(baked.astype(np.uint8) * 255).resize((nw, nh), Image.BILINEAR)) >= 128
    c = fftconvolve(solid.astype(float), bm[::-1, ::-1].astype(float), mode='full')
    iy, ix = np.unravel_index(np.argmax(c), c.shape); y0, x0 = iy - (nh - 1), ix - (nw - 1)
    ov = np.zeros_like(solid); ys0, xs0 = max(y0, 0), max(x0, 0); ys1, xs1 = min(y0 + nh, solid.shape[0]), min(x0 + nw, solid.shape[1])
    ov[ys0:ys1, xs0:xs1] = bm[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
    iou = (ov & solid).sum() / max(1, (ov | solid).sum()); return x0, y0, nw, nh, iou
def check_picture(baked, solid_src, figure_src, rgb, s, tag):
    """Returns (pinhole pixels, grey jeans among them) for one baked picture."""
    lab, nl = ndi.label(~baked, structure=np.ones((3, 3))); edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])).tolist())   # eight-way: a gap's cut off tip is still the gap
    enc = np.isin(lab, [j for j in range(1, nl + 1) if j not in edge])
    x0, y0, nw, nh, iou = place(baked, solid_src, s)
    if iou < .9: fail('%s: the baked outline matches its source frame only %.3f' % (tag, iou)); return 0, 0
    if not enc.any(): return 0, 0
    inner = ndi.binary_erosion(figure_src, iterations=3)
    ys_, xs_ = np.where(enc)
    sx = np.clip(np.round(x0 + (xs_ + .5) * nw / baked.shape[1] - .5).astype(int), 0, figure_src.shape[1] - 1)
    sy = np.clip(np.round(y0 + (ys_ + .5) * nh / baked.shape[0] - .5).astype(int), 0, figure_src.shape[0] - 1)
    pin = inner[sy, sx]
    comp = lab[ys_, xs_]
    for j in np.unique(comp):   # a hole is a pinhole only when most of it is figure in the source (the rule of studio_matte.repair); the sliver of a real gap's edge is not
        if pin[comp == j].mean() < .5: pin[comp == j] = False
    if not pin.any(): return 0, 0
    ys = np.where(solid_src.any(1))[0]; jz = jeans_zone(rgb, ys.min(), ys.max() + 1)[sy, sx] & pin
    return int(pin.sum()), int(jz.sum())
# the scale: the stand picture (open, frame 0) is 99 figure rows (bake_clip.py --fig-rows 99)
mats, raws = {}, {}
for k, (w, m) in SRC.items(): mats[k], raws[k] = sm.decode(w, m)
def keyed(k, i):
    a, hole, gap = sm.repair(mats[k][i], raws[k][i]); return a[..., 3] > 127
solid0 = keyed('open', 0); ys, xs = np.where(solid0); top, feet = ys.min(), ys.max() + 1
ppr = (feet - top) / 99.0
total = total_j = npics = 0
for cid, key in (('tom_sds_open', 'open'), ('tom_sds_slide', 'slide')):
    D, webp = bake(cid); s = ppr / D['k']
    if D['n'] != 30 or len(D['rects']) != 30: fail('%s: %d pictures, expected 30' % (cid, D['n'])); continue
    h_all = h_j = 0; worst = []
    for i, fi in enumerate(FRAMES):
        npics += 1
        raw = raws[key][fi]; bg = np.median(raw[:60, :60].reshape(-1, 3), axis=0); figure = np.abs(raw - bg).max(axis=2) > 22
        a, b = check_picture(full_mask(D, webp, i), keyed(key, fi), figure, raw.astype(np.uint8), s, '%s picture %d (frame %d)' % (cid, i, fi))
        h_all += a; h_j += b
        if a: worst.append((i, a, b))
    total += h_all; total_j += h_j
    (ok if h_all == 0 else fail)('%s: 30 pictures, %d pinhole pixels (grey jeans on their own: %d)%s' % (cid, h_all, h_j, '' if not worst else '  pictures ' + str(worst[:6])))
for cid, names in (('tom_sds_talk', ['holdA', 'holdAtalk']), ('tom_sds_holdb', ['holdB'])):
    D, webp = bake(cid); s = ppr / D['k']
    if D['n'] != len(names): fail('%s: %d pictures, expected %d' % (cid, D['n'], len(names))); continue
    h_all = h_j = 0
    for i, nm in enumerate(names):
        npics += 1
        im = np.asarray(Image.open(os.path.join(RAW, STILL[nm])).convert('RGBA')); solid = im[..., 3] > 127
        a, b = check_picture(full_mask(D, webp, i), solid, solid, im[..., :3], s, '%s picture %d (%s)' % (cid, i, nm)); h_all += a; h_j += b
    total += h_all; total_j += h_j
    (ok if h_all == 0 else fail)('%s: %d pictures, %d pinhole pixels (grey jeans on their own: %d)' % (cid, len(names), h_all, h_j))
print('pictures checked: %d (open 30, slide 30, hold A closed and open, hold B)' % npics)
print('pinhole pixels: %d, grey jeans on their own: %d' % (total, total_j))
print('FAILS:', fails); sys.exit(1 if fails else 0)
