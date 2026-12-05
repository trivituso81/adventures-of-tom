#!/usr/bin/env python3
"""movebench/zoneone_pinhole_test.py (zoneone1, card c-zoneone1): no pinholes in the baked pictures of Zone One Blockade.
Same method as pinhole_test.py (reservecard1): an enclosed transparent hole in a baked picture counts as a PINHOLE when the lossless source there is the figure (three source pixels in
from any edge). Covers all 37 clip pictures (guard 16, palm 21) and the 3 stills (hold closed 03, hold open 04, the roller 05);
the grey jeans (low saturation, below the belt) are counted on their own. The last three palm pictures are a cross-fade with still 03 (bake_clip.py --blend), so there a source pixel
counts as figure only when it is solid in the video frame AND in the still (a pixel solid in one is half see-through by design).
Usage (repo root): python3 -I tools/movebench/zoneone_pinhole_test.py. Prints FAILS: [] when all pass."""
import os, sys, re, json, glob, subprocess, tempfile, importlib.util
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
fails = []
def fail(m): fails.append(m); print('FAIL', m, flush=True)
def ok(m): print('ok  ', m, flush=True)
spec = importlib.util.spec_from_file_location('bake_clip', os.path.join(ROOT, 'tools', 'clip-bake', 'bake_clip.py')); bc = importlib.util.module_from_spec(spec); spec.loader.exec_module(bc)
RAW = os.path.join(ROOT, 'art', 'raw', 'clips')
GUARD, PALM = os.path.join(RAW, 'own-tom-ffs1-guard-t1.mov'), os.path.join(RAW, 'own-tom-ffs1-palm-t1.mov')
CLOSED, OPEN = os.path.join(RAW, 'own-tom-ffs1-hold-t1-closed.png'), os.path.join(RAW, 'own-tom-ffs1-hold-t1-open.png')
for p in (GUARD, PALM, CLOSED, OPEN):
    if not os.path.exists(p): fail('source missing: ' + os.path.relpath(p, ROOT))
if fails: print('FAILS:', fails); sys.exit(1)
def frames(mov):
    d = tempfile.mkdtemp(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mov, d + '/r%04d.png'], check=True); return sorted(glob.glob(d + '/r*.png'))
def rgb(p): return np.asarray(Image.open(p).convert('RGB'))
def exact_magenta(a): return (a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255)
fg, fp = frames(GUARD), frames(PALM)
BLEND = {18: .25, 19: .5, 20: .75}
picks = {'tom_zob_guard': ([('g', i) for i in range(16)], 16), 'tom_zob_palm': ([('p', i) for i in range(21)], 21), 'tom_zob_hold': ([('c', 0), ('o', 0)], 2)}
ref = bc.key_exact(rgb(fg[0])); ys, xs = np.where(ref[..., 3] > 128); top, feet, mid = ys.min(), ys.max() + 1, (xs.min() + xs.max() + 1) / 2
ppr = (feet - top) / 99.0
def source(tag, i):
    return {'g': lambda: rgb(fg[i]), 'p': lambda: rgb(fp[i]), 'c': lambda: rgb(CLOSED), 'o': lambda: rgb(OPEN)}[tag]()
def jeans_zone(a, solid):
    mx, mn = a.max(2).astype(int), a.min(2).astype(int); sat = (mx - mn) / np.maximum(mx, 1)
    z = (sat < .22) & (mx > 55) & (mx < 215) & solid
    rows = np.zeros(solid.shape, bool); rows[int(top + (feet - top) * .55):, :] = True
    return z & rows
total_all = total_j = 0; npics = 0
for cid, (plist, want_n) in picks.items():
    js = open(os.path.join(ROOT, 'data', 'clips', cid + '.js'), encoding='utf-8').read()
    D = json.loads(re.search(r'bclipDefine\("%s",(\{.*\})\);' % cid, js).group(1))
    webp = np.asarray(Image.open(os.path.join(ROOT, 'art', 'clips', cid + '.webp')).convert('RGBA'))
    n, k, W, H = D['n'], D['k'], D['w'], D['h']; fw, fh = W * k, H * k
    if n != want_n or len(D['rects']) != want_n: fail('%s: %d pictures, expected %d' % (cid, n, want_n)); continue
    x0, y0 = mid - W * ppr / 2, feet - H * ppr
    holes_all = holes_jeans = 0; worst = []
    for i, (tag, si) in enumerate(plist):
        npics += 1
        x, y, w, h, ox, oy = D['rects'][i]
        full = np.zeros((fh, fw), np.uint8); full[oy:oy + h, ox:ox + w] = webp[y:y + h, x:x + w, 3]
        baked = full >= 128
        lab, nl = ndi.label(~baked)
        edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])).tolist())
        enc = np.isin(lab, [j for j in range(1, nl + 1) if j not in edge])
        if not enc.any(): continue
        src = source(tag, si); solid_src = ~exact_magenta(src)
        if cid == 'tom_zob_palm' and si in BLEND: solid_src = solid_src & ~exact_magenta(rgb(CLOSED))   # a cross-faded edge pixel solid in only one of the two is half see-through on purpose
        inner = ndi.binary_erosion(solid_src, iterations=3)
        ys_, xs_ = np.where(enc)
        sx = np.clip(np.round(x0 + (xs_ + .5) * ppr / k - .5).astype(int), 0, src.shape[1] - 1); sy = np.clip(np.round(y0 + (ys_ + .5) * ppr / k - .5).astype(int), 0, src.shape[0] - 1)
        pin = inner[sy, sx]
        if not pin.any(): continue
        jz = jeans_zone(src, solid_src)[sy, sx] & pin
        holes_all += int(pin.sum()); holes_jeans += int(jz.sum()); worst.append((i, int(pin.sum()), int(jz.sum())))
    total_all += holes_all; total_j += holes_jeans
    (ok if holes_all == 0 else fail)('%s: %d pictures, %d pinhole pixels (grey jeans on their own: %d)%s' % (cid, n, holes_all, holes_jeans, '' if not worst else '  pictures ' + str(worst[:6])))
# the roller (still 05, stage object tom/carryon): enclosed transparent holes of the baked picture against the source it was cut from
ROLLER = os.path.join(RAW, 'own-tom-ffs1-roller-t1.png')
if not os.path.exists(ROLLER): fail('source missing: ' + os.path.relpath(ROLLER, ROOT))
else:
    rs = rgb(ROLLER); sol = ~exact_magenta(rs); ry, rx = np.where(sol); y0r, y1r, x0r, x1r = ry.min(), ry.max() + 1, rx.min(), rx.max() + 1
    rw = np.asarray(Image.open(os.path.join(ROOT, 'art', 'stage', 'tom-carryon.webp')).convert('RGBA'))[..., 3] >= 128
    lab, nl = ndi.label(~rw); edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])).tolist())
    enc = np.isin(lab, [j for j in range(1, nl + 1) if j not in edge]); inner = ndi.binary_erosion(sol, iterations=3); n_r = 0
    if enc.any():
        yy, xx = np.where(enc); sx = np.clip(np.round(x0r + (xx + .5) * (x1r - x0r) / rw.shape[1]).astype(int), 0, sol.shape[1] - 1); sy = np.clip(np.round(y0r + (yy + .5) * (y1r - y0r) / rw.shape[0]).astype(int), 0, sol.shape[0] - 1); n_r = int(inner[sy, sx].sum())
    npics += 1; total_all += n_r
    (ok if n_r == 0 else fail)('tom/carryon (roller): 1 picture, %d pinhole pixels' % n_r)
print('pictures checked: %d (37 clip pictures of guard and palm, plus the 3 stills: hold closed, hold open, roller)' % npics)
print('pinhole pixels: %d, grey jeans on their own: %d' % (total_all, total_j))
print('FAILS:', fails); sys.exit(1 if fails else 0)
