#!/usr/bin/env python3
"""tools/clip-bake/talk_strip.py (animpace1d, card c-animpace1): the picture that is looked at before a talk copy ships.
For each pair <clip>:<its open-mouth copy> every picture of the two baked clips, heads only, at 4x game size (for a clip baked at k 4 that is the baked pixels themselves,
nothing resampled): the closed picture on top, its open copy under it, the picture number between. A seam, a slipped mouth or a cut edge shows here or nowhere.
Also prints, per pair, how many pictures differ at all and the largest box of changed pixels (in game pixels): the copy must differ from its clip only at the mouth.
Usage (repo root): python3 -I tools/clip-bake/talk_strip.py <out.jpg> <clip>:<talk clip> [...] [--rows 46]   (rows: game rows of the head to show, from the top of the figure)"""
import sys, os, re, json
import numpy as np
from PIL import Image, ImageDraw
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def clip(cid):
    t = open(os.path.join(ROOT, 'data', 'clips', cid + '.js'), encoding='utf-8').read()
    D = json.loads(t[t.index('{', t.index('bclipDefine(')):t.rindex('}') + 1]); D['atlas'] = Image.open(os.path.join(ROOT, D['src'].split('?')[0])).convert('RGBA'); return D

def frame(D, i):
    k = D['k']; sx, sy, sw, sh, ox, oy = D['rects'][i][:6]; f = Image.new('RGBA', (D['w'] * k, D['h'] * k), (0, 0, 0, 0)); f.paste(D['atlas'].crop((sx, sy, sx + sw, sy + sh)), (ox, oy)); return f

def main():
    a = sys.argv[1:]; rows = int(a[a.index('--rows') + 1]) if '--rows' in a else 46; out = a[0]; pairs = [x.split(':') for x in a[1:] if ':' in x]
    bands = []; report = {}
    for base, talk in pairs:
        A, B = clip(base), clip(talk)
        if A['n'] != B['n'] or (A['w'], A['h'], A['k']) != (B['w'], B['h'], B['k']): raise SystemExit('%s and %s do not match: %s pictures %sx%s, %s pictures %sx%s' % (base, talk, A['n'], A['w'], A['h'], B['n'], B['w'], B['h']))
        k = A['k']; z = max(1, 4 // k) if k <= 4 else 1; tiles = []; changed = 0; box = None
        for i in range(A['n']):
            fa, fb = frame(A, i), frame(B, i); na, nb = np.asarray(fa).astype(int), np.asarray(fb).astype(int)
            d = np.abs(na - nb).max(2) > 40; ys, xs = np.where(d)   # over 40 of 255: a real change (the two sheets are lossy pictures, so every pixel differs a little)
            if len(xs):
                changed += 1; b = (xs.min() / k, ys.min() / k, xs.max() / k, ys.max() / k); box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
            top = int(np.where((na[:, :, 3] > 0).any(1))[0].min()) if (na[:, :, 3] > 0).any() else 0
            crop = (0, top, A['w'] * k, min(A['h'] * k, top + rows * k))
            def grey(f):
                g = Image.new('RGB', f.size, (128, 128, 128)); g.paste(f, (0, 0), f); g = g.crop(crop); return g.resize((g.width * z, g.height * z), Image.NEAREST) if z > 1 else g
            tiles.append((i, grey(fa), grey(fb)))
        w, h = tiles[0][1].size; band = Image.new('RGB', (w * len(tiles), h * 2 + 16), (40, 40, 40)); dr = ImageDraw.Draw(band)
        for n, (i, ta, tb) in enumerate(tiles): band.paste(ta, (n * w, 0)); band.paste(tb, (n * w, h + 16)); dr.text((n * w + 4, h + 2), '%s %d' % (base, i), fill=(255, 255, 255))
        bands.append(band); report[talk] = {'pictures': A['n'], 'changed': changed, 'box_game_px': [round(v, 1) for v in box] if box else None}
    W = max(b.width for b in bands); S = Image.new('RGB', (W, sum(b.height for b in bands) + 8 * (len(bands) - 1)), (20, 20, 20)); y = 0
    for b in bands: S.paste(b, (0, y)); y += b.height + 8
    S.save(out, quality=92); print(json.dumps({'strip': out, 'size': S.size, 'pairs': report}))

if __name__ == '__main__':
    main()
