#!/usr/bin/env python3
"""cut_icecream.py (candystageb): cut Ice Cream Fling's two flying things out of Tom's own fling video, as pictures on flat magenta
for tools/clip-bake/bake_stage.py (the game draws both; the video shows them only until they leave Rose's hands).

  python3 tools/clip-bake/cut_icecream.py <fling.mp4> --tower 44 --cone 48 [--out art/raw/stage] [--anchors]

  tower  the five-scoop tower, from video frame --tower (the last picture on which it still stands on the cone): the cream scoops
         (low colour, light) with their sprinkles filled in, nothing else.
  cone   the empty waffle cone, from video frame --cone (the picture in which it is alone above her open hands). Her fingers cover the
         cone's tip, so the cone is cut as the shape its two sides make down to a point: the visible rows keep their own pixels and the
         hidden tip rows are filled from the rows above them, squeezed to the cone's width (at game size the cone is about 22 px tall).
Writes <out>/rose-tower.png and <out>/rose-cone.png. With --anchors it prints where each thing's middle sits on Rose in the units of
stage.anchors ([rows left of her middle, rows above her feet]; her standing outline is video frame 0 of --stand VIDEO, 83 rows tall)."""
import argparse, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bake_clip as bc

def frame(video, n):
    d = tempfile.mkdtemp(); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', 'select=eq(n\\,%d)' % n, '-frames:v', '1', d + '/f.png'], check=True)
    return np.asarray(Image.open(d + '/f.png').convert('RGB'))

def tower(a):
    m = bc.key(a)[..., 3] > 128
    f = a.astype(float); mx = f.max(2); sat = (mx - f.min(2)) / (mx + 1e-6)
    cream = m & (sat < .32) & (mx > 185)
    lab, n = ndi.label(ndi.binary_dilation(cream, iterations=2))
    if not n: sys.exit('no cream scoops found')
    sz = ndi.sum(cream, lab, range(1, n + 1))
    t = ndi.binary_fill_holes(ndi.binary_closing(lab == 1 + int(np.argmax(sz)), iterations=6))
    return t

def cone(a, rows=(0, 0)):
    m = bc.key(a)[..., 3] > 128
    ys, xs = np.where(m[:, :380]); top = ys.min()          # the cone is the highest thing, left of her head
    # rows below the rim and above her fingers hold only cone: find its two sides there
    y0, y1 = top + 14, top + 14 + 80
    xx = np.where(m[top + 12, :380])[0]; cx = int((xx.min() + xx.max()) / 2)   # the cone's middle, from a row just under the rim
    def run(y):                                               # the painted stretch of the row that holds the cone's middle (not her hair or thumb)
        r = m[y]; 
        if not r[cx]: return None
        l = cx
        while l > 0 and r[l - 1]: l -= 1
        h = cx
        while h < len(r) - 1 and r[h + 1]: h += 1
        return l, h
    L, R, Y = [], [], []
    for y in range(y0, y1):
        q = run(y)
        if q: L.append(q[0]); R.append(q[1]); Y.append(y)
    aL, bL = np.polyfit(Y, L, 1); aR, bR = np.polyfit(Y, R, 1)
    apex = int(-(bR - bL) / (aR - aL))                       # the row where the two sides meet
    out = np.zeros(a.shape[:2], bool); img = np.zeros_like(a); img[...] = (255, 0, 255)
    ycut = y1
    for y in range(top, apex + 1):
        l, r = int(round(aL * y + bL)), int(round(aR * y + bR))
        if r <= l: continue
        if y <= ycut and y - top < 6:                         # the rim keeps its own rounded edge
            q = run(y)
            if q: l, r = q
        if y <= ycut:
            row = a[y, l:r + 1]; ok = m[y, l:r + 1]
            if ok.any(): img[y, l:r + 1] = row; out[y, l:r + 1] = True
        else:                                                 # hidden tip rows: a row above, mirrored back and squeezed to this width
            sy = ycut - ((y - ycut) % 40); sl, sr = int(round(aL * sy + bL)), int(round(aR * sy + bR))
            src = a[sy, sl:sr + 1].astype(float); w = r - l + 1
            xi = np.linspace(0, len(src) - 1, w); img[y, l:r + 1] = np.stack([np.interp(xi, np.arange(len(src)), src[:, c]) for c in range(3)], 1).round().astype('uint8'); out[y, l:r + 1] = True
    return out, img, (top, apex)

def save(img, mask, path, pad=40):   # a wide margin: the colour key reads the top corners of the picture as the background
    ys, xs = np.where(mask); y0, y1, x0, x1 = ys.min() - pad, ys.max() + pad + 1, xs.min() - pad, xs.max() + pad + 1
    o = np.zeros_like(img); o[...] = (255, 0, 255); o[mask] = img[mask]
    Image.fromarray(o[y0:y1, x0:x1]).save(path); return (xs.min(), ys.min(), xs.max(), ys.max())

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('video'); ap.add_argument('--tower', type=int, required=True); ap.add_argument('--cone', type=int, required=True)
    ap.add_argument('--out', default='art/raw/stage'); ap.add_argument('--stand', default=''); ap.add_argument('--fig-rows', type=float, default=83)
    A = ap.parse_args(); os.makedirs(A.out, exist_ok=True)
    at = frame(A.video, A.tower); t = tower(at); bt = save(at, t, A.out + '/rose-tower.png')
    ac = frame(A.video, A.cone); c, img, (top, apex) = cone(ac); bc_ = save(img, c, A.out + '/rose-cone.png')
    print('tower box', bt, 'cone box', bc_, 'cone rim row', top, 'apex row', apex)
    if A.stand:
        sv, sf = A.stand.rsplit(':', 1); k = bc.key(frame(sv, int(sf))); ys, xs = np.where(k[..., 3] > 128)
        feet, tp, mid = ys.max() + 1, ys.min(), (xs.min() + xs.max() + 1) / 2; ppr = (feet - tp) / A.fig_rows
        for name, b in (('tower', bt), ('cone', bc_)):
            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            print('anchor', name, [round((mid - cx) / ppr, 1), round((feet - cy) / ppr, 1)], 'size in rows', round((b[2] - b[0]) / ppr, 1), 'x', round((b[3] - b[1]) / ppr, 1))
if __name__ == '__main__':
    main()
