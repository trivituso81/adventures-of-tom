#!/usr/bin/env python3
"""movebench/milertransfer_pinhole_test.py (milertransfer1, card c-milertransfer1): no pinholes in the baked pictures of Million-Miler Transfer.
Same rule as flightcancel_pinhole_test.py (studio clips baked from keyed frames of tools/clip-bake/studio_matte.py frames): an enclosed transparent hole in a baked picture counts as a PINHOLE when
the lossless source there is the figure (three source pixels in from any edge) for at least half of the hole (eight-way connected holes, so the cut off tip of a real gap is the gap).
Each baked picture is placed on its source by outline correlation; below 0.9 overlap it fails.
Covers the 60 body pictures: out 29 and lower 29 (source frames 0 to 23, then 24/28/32/36/38) and the two talk pictures (hold B closed, hold B open mouth); the grey jeans (low saturation,
below the belt) are counted on their own. Also the stage pictures the game draws (the red carpet, and every picture of the two object clips: the car and the staircase, polishloop5): a hole counts when the
Art Library picture there is far from its background colour (more than 60 levels, the flat-colour key's solid line).
Usage (repo root): python3 -I tools/movebench/milertransfer_pinhole_test.py. Prints FAILS: [] when all pass."""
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
SRC = {k: (os.path.join(RAW, 'studio-tom-mmt-%s-t1-matte.webm' % k), os.path.join(RAW, 'studio-tom-mmt-%s-t1.mp4' % k)) for k in ('out', 'lower')}
STILL = {'holdB': 'studio-tom-mmt-holdB-t1.png', 'holdBtalk': 'studio-tom-mmt-holdBtalk-t1.png'}
for p in [x for pr in SRC.values() for x in pr] + [os.path.join(RAW, f) for f in STILL.values()]:
    if not os.path.exists(p): fail('source missing: ' + os.path.relpath(p, ROOT))
if fails: print('FAILS:', fails); sys.exit(1)
FRAMES = list(range(24)) + [24, 28, 32, 36, 38]        # the pace line of the bake: 24:4:1,36:2:1,38:1:1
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
# the scale: the stand picture (out, frame 0) is 99 figure rows (bake_clip.py --fig-rows 99)
mats, raws = {}, {}
for k, (w, m) in SRC.items(): mats[k], raws[k] = sm.decode(w, m)
def keyed(k, i):
    a, hole, gap = sm.repair(mats[k][i], raws[k][i]); return a[..., 3] > 127
solid0 = keyed('out', 0); ys, xs = np.where(solid0); top, feet = ys.min(), ys.max() + 1
ppr = (feet - top) / 99.0
total = total_j = npics = 0
for cid, key in (('tom_mmt_out', 'out'), ('tom_mmt_lower', 'lower')):
    D, webp = bake(cid); s = ppr / D['k']
    if D['n'] != 29 or len(D['rects']) != 29: fail('%s: %d pictures, expected 29' % (cid, D['n'])); continue
    h_all = h_j = 0; worst = []
    for i, fi in enumerate(FRAMES):
        npics += 1
        raw = raws[key][fi]; bg = np.median(raw[:60, :60].reshape(-1, 3), axis=0); figure = np.abs(raw - bg).max(axis=2) > 22
        a, b = check_picture(full_mask(D, webp, i), keyed(key, fi), figure, raw.astype(np.uint8), s, '%s picture %d (frame %d)' % (cid, i, fi))
        h_all += a; h_j += b
        if a: worst.append((i, a, b))
    total += h_all; total_j += h_j
    (ok if h_all == 0 else fail)('%s: 29 pictures, %d pinhole pixels (grey jeans on their own: %d)%s' % (cid, h_all, h_j, '' if not worst else '  pictures ' + str(worst[:6])))
for cid, names in (('tom_mmt_talk', ['holdB', 'holdBtalk']),):
    D, webp = bake(cid); s = ppr / D['k']
    if D['n'] != len(names): fail('%s: %d pictures, expected %d' % (cid, D['n'], len(names))); continue
    h_all = h_j = 0
    for i, nm in enumerate(names):
        npics += 1
        im = np.asarray(Image.open(os.path.join(RAW, STILL[nm])).convert('RGBA')); solid = im[..., 3] > 127
        a, b = check_picture(full_mask(D, webp, i), solid, solid, im[..., :3], s, '%s picture %d (%s)' % (cid, i, nm)); h_all += a; h_j += b
    total += h_all; total_j += h_j
    (ok if h_all == 0 else fail)('%s: %d pictures, %d pinhole pixels (grey jeans on their own: %d)' % (cid, len(names), h_all, h_j))
print('body pictures checked: %d (out 29, lower 29, hold B closed and open)' % npics)
# the stage pictures
STAGE = {'tom/redcarpet': 'art/raw/props/stage-tom-redcarpet-v1.png'}   # polishloop5: the still car and stair pictures are purged; the car and the staircase are object clips (below)
for key, src in STAGE.items():
    js = open(os.path.join(ROOT, 'data', 'stage', key.replace('/', '-') + '.js'), encoding='utf-8').read()
    D = json.loads(re.search(r'b3gDefine\("%s",(\{.*\})\);' % re.escape(key), js).group(1))
    pic = np.asarray(Image.open(os.path.join(ROOT, D['src'].split('?')[0])).convert('RGBA'))
    x, y, w, h = D['rects'][0][:4]; baked = pic[y:y + h, x:x + w, 3] >= 128
    a = np.asarray(Image.open(os.path.join(ROOT, src)).convert('RGB')).astype(float)
    bgc = np.median(np.concatenate([a[:30, :30].reshape(-1, 3), a[:30, -30:].reshape(-1, 3), a[-30:, :30].reshape(-1, 3), a[-30:, -30:].reshape(-1, 3)]), 0)
    fig = np.sqrt(((a - bgc) ** 2).sum(2)) > 60
    ys, xs = np.where(fig); crop = fig[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    sc = crop.shape[1] / float(w)
    a_all, a_j = check_picture(baked, crop, crop, a[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8), sc, 'stage %s' % key)
    (ok if a_all == 0 else fail)('stage picture %s: %d pinhole pixels' % (key, a_all)); total += a_all
# polishloop5: the two object clips (bake_stage.py --kind obj): every baked picture against its own frame of the source video
import subprocess, tempfile, glob
for key, src in (('tom/carclip', 'art/raw/stage/tom-carclip.mp4'), ('tom/stairsclip', 'art/raw/stage/tom-stairsclip.mp4')):
    js = open(os.path.join(ROOT, 'data', 'stage', key.replace('/', '-') + '.js'), encoding='utf-8').read()
    D = json.loads(re.search(r'b3gDefine\("%s",(\{.*\})\);' % re.escape(key), js).group(1))
    pic = np.asarray(Image.open(os.path.join(ROOT, D['src'].split('?')[0])).convert('RGBA'))
    tmp = tempfile.mkdtemp(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(ROOT, src), tmp + '/f%04d.png'], check=True)
    srcs = sorted(glob.glob(tmp + '/f*.png'))
    if len(srcs) != D['n']: fail('%s: %d baked pictures, %d source frames' % (key, D['n'], len(srcs))); continue
    figs = []
    for f in srcs:
        a = np.asarray(Image.open(f).convert('RGB')).astype(float)
        figs.append((a, ~((a[..., 0] > 180) & (a[..., 1] < 90) & (a[..., 2] > 180)) & (np.sqrt(((a - [255, 0, 255]) ** 2).sum(2)) > 60)))
    u = np.zeros(figs[0][1].shape, bool)
    for _, m in figs: u |= m
    ys, xs = np.where(u); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    sc = (x1 - x0) / float(D['w']); n_all = 0
    for i, (a, m) in enumerate(figs):
        x, y, w, h, ox, oy = D['rects'][i]; full = np.zeros((D['h'], D['w']), bool); full[oy:oy + h, ox:ox + w] = pic[y:y + h, x:x + w, 3] >= 128
        crop = m[y0:y1, x0:x1]
        a_all, _ = check_picture(full, crop, crop, a[y0:y1, x0:x1].astype(np.uint8), sc, '%s picture %d' % (key, i)); n_all += a_all
    (ok if n_all == 0 else fail)('object clip %s: %d pictures, %d pinhole pixels' % (key, D['n'], n_all)); total += n_all
print('pinhole pixels: %d, grey jeans on their own: %d' % (total, total_j))
print('FAILS:', fails); sys.exit(1 if fails else 0)
