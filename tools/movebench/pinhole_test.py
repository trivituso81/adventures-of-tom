#!/usr/bin/env python3
"""movebench/pinhole_test.py (reservecard1, card c-reservecard1): no pinholes in the baked pictures of Reserve Card Flex.
Tom's order: decode every baked picture of the four new assets (the pocket draw, the snooty shoo and the two mouth stills) and fail on any ENCLOSED transparent hole inside the
body silhouette. An enclosed gap is not always a fault (the space between a thumb and a finger, or between an arm and the body, is real), so each hole is checked against the
lossless source: the baked picture is mapped back to its source frame by the inverse of the bake's own transform (px_per_row = (feet - top) / 99 from the standing frame of the
draw video, x0 = middle - W * px_per_row / 2, y0 = feet - H * px_per_row), and a hole counts as a PINHOLE when the source there is the figure (solid, three source pixels away from
any edge) and the baked picture is see-through. The grey jeans (low saturation, below the belt) are counted on their own, because that is where the old soft key (the "darker
magenta is a shadow" rule) punched holes. The test also writes a contact sheet of the jeans at 1x on grey (tools/shots/movebench/reservecard-jeans.png) for looking at.
FAILS when: a source or baked file is missing; a picture count differs from the bake (27, 37, 2); any pinhole is found in any picture (jeans reported on their own, both must be 0).
Usage (repo root): python3 -I tools/movebench/pinhole_test.py [outdir]. Prints FAILS: [] when all pass."""
import os, sys, re, json, glob, subprocess, tempfile, importlib.util
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tools', 'shots', 'movebench'); os.makedirs(OUT, exist_ok=True)
fails = []
def fail(m): fails.append(m); print('FAIL', m, flush=True)
def ok(m): print('ok  ', m, flush=True)
spec = importlib.util.spec_from_file_location('bake_clip', os.path.join(ROOT, 'tools', 'clip-bake', 'bake_clip.py')); bc = importlib.util.module_from_spec(spec); spec.loader.exec_module(bc)
RAW = os.path.join(ROOT, 'art', 'raw', 'clips')
DRAW, SHOO = os.path.join(RAW, 'own-tom-ffb-draw-t1.mov'), os.path.join(RAW, 'own-tom-ffb-shoo-t1.mov')
STILLS = [os.path.join(RAW, 'own-tom-ffb-cardtalk-closed.png'), os.path.join(RAW, 'own-tom-ffb-cardtalk-open.png')]   # polishloop3a: the card-up mouth pair (shoo frame 6 and its mouth opened by tools/clip-bake/mouth_open.py)
for p in (DRAW, SHOO, *STILLS):
    if not os.path.exists(p): fail('source missing: ' + os.path.relpath(p, ROOT))
if fails: print('FAILS:', fails); sys.exit(1)
def frames(mov):
    d = tempfile.mkdtemp(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mov, d + '/r%04d.png'], check=True); return sorted(glob.glob(d + '/r*.png'))
def rgb(p): return np.asarray(Image.open(p).convert('RGB'))
def exact_magenta(a): return (a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255)
fd, fs = frames(DRAW), frames(SHOO)
# the picks of each bake (the commands in docs/CHANGES.md reservecard1): draw 0 to 76 every 3 and the last two every picture; shoo 0 to 72 every 2; the two stills
picks = {'tom_ffb_draw': ([('d', i) for i in list(range(0, 75, 3)) + [75, 76]], 27), 'tom_ffb_shoo': ([('s', i) for i in range(0, 73, 2)], 37), 'tom_ffb_cardtalk': ([('t', 0), ('t', 1)], 2)}
ref = bc.key_exact(rgb(fd[0]))                      # the standing frame all three bakes take the figure's position from (--stand ...:0)
ys, xs = np.where(ref[..., 3] > 128); top, feet, mid = ys.min(), ys.max() + 1, (xs.min() + xs.max() + 1) / 2
ppr = (feet - top) / 99.0
def source(tag, i):
    if tag == 'd': return rgb(fd[i])
    if tag == 's': return rgb(fs[i])
    return rgb(STILLS[i])
def jeans_zone(a, solid):
    """below the belt (the lower 45 percent of the figure's rows) and grey: low saturation, mid brightness"""
    mx, mn = a.max(2).astype(int), a.min(2).astype(int); sat = (mx - mn) / np.maximum(mx, 1)
    z = (sat < .22) & (mx > 55) & (mx < 215) & solid
    rows = np.zeros(solid.shape, bool); rows[int(top + (feet - top) * .55):, :] = True
    return z & rows
totals = {}; sheet = []
for cid, (plist, want_n) in picks.items():
    js = open(os.path.join(ROOT, 'data', 'clips', cid + '.js'), encoding='utf-8').read()
    D = json.loads(re.search(r'bclipDefine\("%s",(\{.*\})\);' % cid, js).group(1))
    webp = np.asarray(Image.open(os.path.join(ROOT, 'art', 'clips', cid + '.webp')).convert('RGBA'))
    n, k, W, H = D['n'], D['k'], D['w'], D['h']; fw, fh = W * k, H * k
    if n != want_n or len(D['rects']) != want_n: fail('%s: %d pictures, the bake made %d' % (cid, n, want_n)); continue
    x0, y0 = mid - W * ppr / 2, feet - H * ppr
    holes_all = holes_jeans = 0; worst = []
    for i, (tag, si) in enumerate(plist):
        x, y, w, h, ox, oy = D['rects'][i]
        full = np.zeros((fh, fw), np.uint8); full[oy:oy + h, ox:ox + w] = webp[y:y + h, x:x + w, 3]    # the picture put back in its full frame
        baked = full >= 128
        lab, nl = ndi.label(~baked)
        edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])).tolist())
        enc = np.isin(lab, [j for j in range(1, nl + 1) if j not in edge])          # transparent and enclosed by the picture's own pixels
        if not enc.any(): continue
        src = source(tag, si); solid_src = ~exact_magenta(src)
        inner = ndi.binary_erosion(solid_src, iterations=3)                         # the figure, three source pixels in from any edge
        ys_, xs_ = np.where(enc)
        sx = np.clip(np.round(x0 + (xs_ + .5) * ppr / k - .5).astype(int), 0, src.shape[1] - 1); sy = np.clip(np.round(y0 + (ys_ + .5) * ppr / k - .5).astype(int), 0, src.shape[0] - 1)
        pin = inner[sy, sx]
        if not pin.any(): continue
        jz = jeans_zone(src, solid_src)[sy, sx] & pin
        holes_all += int(pin.sum()); holes_jeans += int(jz.sum()); worst.append((i, int(pin.sum()), int(jz.sum())))
    totals[cid] = (holes_all, holes_jeans, worst)
    (ok if holes_all == 0 else fail)('%s: %d pictures, %d pinhole pixels (grey jeans on their own: %d)%s' % (cid, n, holes_all, holes_jeans, '' if not worst else '  pictures ' + str(worst[:6])))
    # the jeans at 1x on grey: the lower half of a few pictures, as the game draws them (k source rows per picture row is the bake's own scale)
    for i in sorted({0, n // 3, 2 * n // 3, n - 1}):
        x, y, w, h, ox, oy = D['rects'][i]; cell = Image.new('RGBA', (fw, fh), (0, 0, 0, 0)); cell.paste(Image.fromarray(webp[y:y + h, x:x + w]), (ox, oy))
        sheet.append(cell.crop((0, fh // 2, fw, fh)))
if sheet:
    cw, ch = sheet[0].size; cols = min(len(sheet), 6); rows = -(-len(sheet) // cols)
    S = Image.new('RGBA', (cols * cw, rows * ch), (96, 120, 96, 255))
    for j, c in enumerate(sheet): S.alpha_composite(c, ((j % cols) * cw, (j // cols) * ch))
    p = os.path.join(OUT, 'reservecard-jeans.png'); S.convert('RGB').save(p); print('contact sheet of the jeans at 1x:', p)
print('pinhole pixels (all, grey jeans):', {c: v[:2] for c, v in totals.items()})
print('FAILS:', fails); sys.exit(1 if fails else 0)
