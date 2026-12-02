#!/usr/bin/env python3
"""tools/clip-bake/tint_scoops.py (icfinisher1): where the five white scoops are in every picture of Rose's Ice Cream Fling videos, so the game can colour them
(engine/b3-sundae.js b3sdTint). It reads the baked clips (data/clips/rose-ic-take.js, rose-ic-fling.js and their pictures); it changes no video and no clip picture.
Per picture it finds the cream stack (the biggest bright, unsaturated blob that sits on the golden cone), its long axis, the end on the cone and its half width.
The seams between the scoops are the brightness dips along that axis, one set for all pictures (the stack is one stiff thing). A picture where the stack is still
half hidden behind her gets the full stack's length from the cone end, so each scoop keeps its colour as it comes out.
  python3 -I tools/clip-bake/tint_scoops.py            writes data/clips/rose-ic-tint.js
  python3 -I tools/clip-bake/tint_scoops.py --strip F  also saves a check strip (six pictures, tinted the way the game tints them) to F
  python3 -I tools/clip-bake/tint_scoops.py --off      writes the file with enableHeldScoopTint false"""
import json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
COLORS = [(0xFF, 0xF3, 0xC4), (0xFF, 0xB7, 0xC8), (0xA6, 0x74, 0x58), (0xAD, 0xE8, 0xCC), (0xFF, 0xD6, 0xEC)]   # bottom (on the cone) to top: vanilla, strawberry, Dutch chocolate, mint chip, birthday cake
CLIPS = {'rose_ic_take': 'rose-ic-take', 'rose_ic_fling': 'rose-ic-fling'}
FE = .022

def load(n):
    s = open(os.path.join(ROOT, 'data', 'clips', n + '.js'), encoding='utf-8').read(); d = json.loads(s[s.index('{'):s.rindex('}') + 1])
    return d, Image.open(os.path.join(ROOT, d['src'].split('?')[0])).convert('RGBA')
def frame(d, A, i):
    x, y, w, h = d['rects'][i][:4]; return A.crop((x, y, x + w, y + h))

def geom(im):
    a = np.asarray(im).astype(int); r, g, b, al = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    mx = a[..., :3].max(2); mn = a[..., :3].min(2)
    cream = ndi.binary_opening((al > 200) & (mn > 165) & (mx - mn < 62) & (r >= b), iterations=1)
    lab, n = ndi.label(ndi.binary_dilation(cream, iterations=2))
    if not n: return None
    sizes = ndi.sum(cream, lab, range(1, n + 1)); k = 1 + int(np.argmax(sizes))
    if sizes[k - 1] < 1500: return None
    m = (lab == k) & cream; ys, xs = np.nonzero(m); c = np.array([xs.mean(), ys.mean()])
    P = np.stack([xs, ys], 1) - c; w, v = np.linalg.eigh(np.cov(P.T)); ax = v[:, 1]; t = P @ ax; s = P @ v[:, 0]
    lo, hi = np.percentile(t, 1), np.percentile(t, 99); hw = float(np.percentile(np.abs(s), 98)) + 3
    e0 = c + ax * lo; e1 = c + ax * hi
    cone = (al > 200) & (r > 170) & (g > 110) & (g < 200) & (b < 130) & (r - b > 70); cy, cx = np.nonzero(cone)
    if len(cx) < 50: return None
    near = lambda e: np.sort(np.hypot(cx - e[0], cy - e[1]))[:200].mean()
    base, top = (e0, e1) if near(e0) < near(e1) else (e1, e0)
    if near(base) > hw * 1.6: return None   # the stack is not on a cone (it has left it)
    L = float(np.hypot(*(top - base))); u = (top - base) / L; al2 = ((xs - base[0]) * u[0] + (ys - base[1]) * u[1]) / L
    lum = a[ys, xs, :3].mean(1); bins = np.clip((al2 * 100).astype(int), 0, 99)
    prof = ndi.gaussian_filter1d(np.array([lum[bins == i].mean() if (bins == i).any() else 255. for i in range(100)]), 1.2)
    seams = [(kq - 8 + int(np.argmin(prof[kq - 8:kq + 8]))) / 100 + .005 for kq in (20, 40, 60, 80)]
    return dict(base=base, u=u, L=L, hw=hw, seams=seams, area=float(sizes[k - 1]))

def tint(im, F, seams):
    """The same arithmetic as b3sdTint, for the check strip."""
    a = np.asarray(im).astype(float).copy(); H, W = a.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]
    bx, by, tx, ty, hw = F[:5]; L = float(np.hypot(tx - bx, ty - by)); ux, uy = (tx - bx) / L, (ty - by) / L
    al0 = ((xx - bx) * ux + (yy - by) * uy) / L; sd = np.abs(-(xx - bx) * uy + (yy - by) * ux)
    rgb = a[..., :3]; mx = rgb.max(2); mn = rgb.min(2)
    w = np.clip((mn - 95) / 45, 0, 1) * np.clip((85 - (mx - mn)) / 30, 0, 1) * ((al0 > -.04) & (al0 < 1.05) & (sd < hw) & (a[..., 3] > 0))
    al = al0 + .03 * np.clip(sd / hw, 0, 1) ** 2; E = [0] + list(seams) + [1.0001]; col = np.zeros(a.shape[:2] + (3,)); tw = np.zeros(a.shape[:2])
    for k in range(5):
        wb = (np.clip((al - E[k]) / FE + .5, 0, 1) if k else 1) * (np.clip((E[k + 1] - al) / FE + .5, 0, 1) if k < 4 else 1)
        col += wb[..., None] * np.array(COLORS[k], float); tw += wb
    col /= np.maximum(tw, 1e-6)[..., None]
    a[..., :3] = rgb + (rgb * col / 255. - rgb) * w[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype('uint8'), 'RGBA')

def main():
    on = '--off' not in sys.argv; out = {}; allse = []; G = {}
    for cid, fn in CLIPS.items():
        d, A = load(fn); g = {}
        for i in range(d['n']):
            q = geom(frame(d, A, i))
            if q: g[i] = q
        G[cid] = (d, A, g)
    for cid, (d, A, g) in G.items():
        med = float(np.median([q['area'] for q in g.values()])); Lf = float(np.median([q['L'] for q in g.values() if q['area'] > .9 * med]))
        allse += [q['seams'] for q in g.values() if q['area'] > .9 * med]
        F = {}
        for i, q in g.items():
            if q['area'] < .45 * med: continue   # hardly out from behind her yet: left white for that picture
            L = q['L'] if q['area'] > .9 * med else max(q['L'], Lf)   # half hidden: the whole stack's length from the cone end
            top = q['base'] + q['u'] * L
            F[i] = [round(float(q['base'][0]), 1), round(float(q['base'][1]), 1), round(float(top[0]), 1), round(float(top[1]), 1), round(q['hw'], 1)]
        ks = sorted(F)
        for i in range(ks[0], ks[-1]):   # a picture the finder missed between two it found: halfway between them
            if i not in F:
                lo = max(k for k in ks if k < i); hi = min(k for k in ks if k > i); f = (i - lo) / (hi - lo); F[i] = [round(F[lo][j] + (F[hi][j] - F[lo][j]) * f, 1) for j in range(5)]
        out[cid] = {str(i): F[i] for i in sorted(F)}
        print(cid, 'pictures tinted:', min(F), 'to', max(F), 'of', d['n'])
    seams = [round(float(x), 3) for x in np.median(np.array(allse), 0)]
    doc = dict(enableHeldScoopTint=on, colors=[list(c) for c in COLORS], seams=seams, clips=out)
    p = os.path.join(ROOT, 'data', 'clips', 'rose-ic-tint.js')
    with open(p, 'w', encoding='utf-8') as f:
        f.write("'use strict';\n// data/clips/rose-ic-tint.js: GENERATED by tools/clip-bake/tint_scoops.py; do not hand-edit. Read by engine/b3-sundae.js (b3sdTint).\n")
        f.write('// Where the five held scoops are in each picture of the two clips: [foot x, foot y, top x, top y, half width] inside the trimmed picture; the seams between the scoops; the five colours.\n')
        f.write('const B3SD_TINT=' + json.dumps(doc, separators=(',', ':')) + ';\n')
    print('seams', seams, 'wrote', os.path.relpath(p, ROOT))
    if '--strip' in sys.argv:
        dst = sys.argv[sys.argv.index('--strip') + 1]; pick = [('rose_ic_take', 27), ('rose_ic_take', 36), ('rose_ic_take', 46), ('rose_ic_fling', 6), ('rose_ic_fling', 14), ('rose_ic_fling', 21)]
        fr = [tint(frame(G[c][0], G[c][1], i), out[c][str(i)], seams) for c, i in pick]
        H = max(f.size[1] for f in fr); W = sum(f.size[0] for f in fr) + 12 * len(fr); S = Image.new('RGB', (W, H), (70, 90, 70)); x = 0
        for f in fr: S.paste(f, (x, H - f.size[1]), f); x += f.size[0] + 12
        S.save(dst); print('strip', dst, S.size)
if __name__ == '__main__': main()
