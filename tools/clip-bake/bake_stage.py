#!/usr/bin/env python3
"""bake_stage.py: bake one stage asset of a staged move (claude/move-staging-plan.md section 5) for engine/b3-stage.js.

  python3 tools/clip-bake/bake_stage.py <picture.png | video.mp4> <asset key, e.g. tom/carryon> --kind prop|obj --bg magenta|black
         [--loop] [--step 3] [--fps 24] [--px 256] [--tag stage0] [--quality 86] [--sheet contact.png] [--feather N]

  prop  one picture on flat magenta: keyed to a cutout, cropped to its pixels, scaled so its long side is --px.
        --bg alpha (studiowire1): the picture is already a transparent cut-out (the HEAVY bag of Overhead-Bin Bag Bash); its own transparency is used.
  obj   an object-only video (Wan 3.0, 480p, 3 s): every --step picture, each cut to the box its pixels fill, packed on one sheet (the way
        tools/clip-bake/bake_clip.py packs a body clip). Background magenta: keyed like a body clip. Background black (glows): the picture is
        kept as drawn with the black crushed to zero, and the game draws it with additive blend ('lighter'), so black adds nothing.
        --loop: the video was made with its first picture as the last one too, so the last picture is dropped (it repeats the first).

Writes art/stage/<key with / as ->.webp and data/stage/<same>.js (b3gDefine(key, {...}), read by engine/b3-stage.js), and copies the
source to art/raw/stage/. Not run by hand: the wan-gen Action runs it through tools/art-library/wanbake.py."""
import argparse, glob, importlib.util, json, os, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CRUSH = 12          # a black-background glow: every channel at or under this becomes 0 (the sensor noise of a video on "pure black")
LIT = 16            # a pixel counts as part of a glow when its brightest channel is over this


def _clip_bake():
    spec = importlib.util.spec_from_file_location('bake_clip', os.path.join(HERE, 'bake_clip.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def file_key(k): return k.replace('/', '-')


def cut_flood(a, near=70):
    """nerdstoss2: a picture that holds several candies on flat magenta. The body-clip key (bake_clip.key) reads distance from magenta, so a red or pink candy goes half see-through. Here only the magenta that touches the picture's edge is background; everything the candies enclose stays solid. Soft 1 px edge, magenta pulled out of the rim."""
    from scipy import ndimage as ndi
    a = a.astype(float)
    corners = np.concatenate([a[:30, :30].reshape(-1, 3), a[:30, -30:].reshape(-1, 3)])
    bg = np.median(corners, 0)
    d = np.sqrt(((a - bg) ** 2).sum(2))
    lab, n = ndi.label(d < near)   # icfcut1: `near` is how close to the background's colour still counts as background (70 on magenta; 30 on a grey or slate picture, where a brown or cream object is nearer to it)
    edge_labs = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    back = np.isin(lab, list(edge_labs))
    fg = ndi.binary_fill_holes(~back)
    lab2, n2 = ndi.label(fg)
    if n2 > 1:
        sizes = ndi.sum(fg, lab2, range(1, n2 + 1)); fg = np.isin(lab2, 1 + np.where(sizes >= max(400, sizes.max() * .02))[0])
    alpha = ndi.grey_erosion(fg.astype(float), size=(3, 3))
    alpha = ndi.gaussian_filter(alpha, .8)
    rgb = a.copy()
    rim = ndi.binary_dilation(alpha < .98, iterations=3) & fg
    spill = np.clip(np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1] - 12, 0, None) * rim * (d < 140)
    rgb[..., 0] -= spill * .9; rgb[..., 2] -= spill * .9
    return np.dstack([np.clip(rgb, 0, 255).astype('uint8'), np.clip(alpha * 255, 0, 255).astype('uint8')])


def cut_key(a):
    """icfcut1: a picture of many loose bits around an empty middle (a splat ring with flying drops) on a flat colour. Everything that is not the colour of the corners stays,
    however small and whether or not it touches anything; the middle of the ring is background too. The background colour is pulled out of the soft edge."""
    from scipy import ndimage as ndi
    a = a.astype(float)
    corners = np.concatenate([a[:30, :30].reshape(-1, 3), a[:30, -30:].reshape(-1, 3), a[-30:, :30].reshape(-1, 3), a[-30:, -30:].reshape(-1, 3)])
    bg = np.median(corners, 0); d = np.sqrt(((a - bg) ** 2).sum(2))
    d = np.minimum(d, ndi.gaussian_filter(d, .7) * 1.6)   # a single noisy pixel of the background does not become a speck
    alpha = np.clip((d - 34) / 30, 0, 1)
    al = alpha[..., None]; rgb = np.where(al > .02, (a - bg * (1 - al)) / np.maximum(al, .02), a)
    return np.dstack([np.clip(rgb, 0, 255).astype('uint8'), np.clip(alpha * 255, 0, 255).astype('uint8')])


def cut_fill(a, bake_clip):
    """milertransfer1: the magenta key (a soft glow on the background goes, like the side picture of the car), then every see-through hole the outline encloses (silver wheels that reflect the
    magenta, purple tinted windows) is filled solid in grey (the magenta between the spokes becomes the dark inside of the wheel), so nothing inside the thing is punched out."""
    from scipy import ndimage as ndi
    m = bake_clip.key(a)
    hole = ndi.binary_fill_holes(m[..., 3] > 127) & (m[..., 3] <= 127)
    g = np.clip(a[..., 1:2].astype(float) * .75, 0, 255).astype('uint8')   # the magenta seen between the spokes becomes the dark inside of the wheel: its green channel, darkened, as grey
    out = m.copy(); out[hole, :3] = np.repeat(g, 3, axis=2)[hole]; out[hole, 3] = 255   # inside the outline nothing is background: solid
    return out


def cut(a, bg, bake_clip):
    """RGBA array from an RGB picture: magenta is keyed (the body-clip key), black is crushed and kept opaque."""
    if bg == 'magenta': return bake_clip.key(a)
    if bg == 'magentaholes':   # polishloop5: the body-clip key, then a small enclosed hole (under 400 pixels) whose picture is far from magenta is made solid again (the red carpet of the airplane staircase; the open gaps between its rails are big and stay open)
        from scipy import ndimage as ndi
        c = bake_clip.key(a); clear = c[..., 3] < 128
        lab, n = ndi.label(clear); edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
        far = np.sqrt(((a.astype(float) - [255, 0, 255]) ** 2).sum(2)) > 60
        sizes = ndi.sum(clear, lab, range(1, n + 1))
        for i in range(1, n + 1):
            if i in edge or sizes[i - 1] >= 400: continue
            m = lab == i
            if far[m].mean() >= .5: c[m, 3] = 255; c[m, :3] = a[m]
        return c
    if bg == 'exact': return bake_clip.key_exact(a)   # zoneone1: Tom's own lossless picture on exactly 255,0,255: the key of the body clips (--key exact), so a prop and the person it stands behind have the same edge
    if bg == 'flat': return cut_flood(a, 30)
    if bg == 'magentafill': return cut_fill(a, bake_clip)
    if bg == 'flatkey': return cut_key(a)   # icfinisher1: a picture on any flat colour (slate blue under a cream scoop, mid grey under a pink one): the colour of its corners that touches the edge is the background
    rgb = a.astype('int16'); rgb[rgb.max(2) <= CRUSH] = 0
    alpha = (rgb.max(2) > 0).astype('uint8') * 255
    return np.dstack([np.clip(rgb, 0, 255).astype('uint8'), alpha])


def lit(c, bg):
    return (c[..., 3] > 40) if bg in ('magenta', 'magentafill', 'magentaholes', 'exact', 'flat', 'flatkey', 'alpha') else (c[..., :3].max(2) > LIT)


def only_part(c, part, of):
    """nerdstoss1c: one keyed picture (RGBA) that holds `of` separate things side by side (three Nerds in a row) -> the same picture with only the `part`-th thing from the left kept (the rest made clear).
    Things are the big separate shapes of the cutout (a gap of 12 pixels or more apart); specks under 2 percent of the biggest are dropped. Stops when the count is not `of`."""
    from scipy import ndimage as ndi
    m = c[..., 3] > 40
    lab, n = ndi.label(ndi.binary_dilation(m, iterations=6))
    if n == 0: sys.exit('nothing is drawn in the picture')
    sizes = ndi.sum(m, lab, range(1, n + 1)); keep = [i + 1 for i in range(n) if sizes[i] >= .02 * sizes.max()]
    if len(keep) != of: sys.exit('the picture holds %d separate things and %d were asked for (they must not touch each other)' % (len(keep), of))
    keep.sort(key=lambda i: ndi.center_of_mass(m, lab, i)[1])
    out = c.copy(); out[..., 3] = np.where(lab == keep[part - 1], c[..., 3], 0)
    return out

def feather(im, n):
    """polishloop6f: the picture's alpha fades from full to clear over the n pixels nearest its edge (distance from the nearest clear pixel), so a big painted thing has no hard cut line."""
    from scipy import ndimage as ndi
    a = np.asarray(im).copy(); m = a[..., 3] > 40
    d = ndi.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]
    a[..., 3] = (a[..., 3].astype(float) * np.clip(d / float(n), 0, 1)).round().astype('uint8')
    return Image.fromarray(a, 'RGBA')

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src'); ap.add_argument('key')
    ap.add_argument('--kind', required=True, choices=['prop', 'obj']); ap.add_argument('--bg', required=True, choices=['magenta', 'magentafill', 'magentaholes', 'exact', 'black', 'flat', 'flatkey', 'alpha'])
    ap.add_argument('--loop', action='store_true'); ap.add_argument('--step', type=int, default=3); ap.add_argument('--fps', type=float, default=24)
    ap.add_argument('--px', type=int, default=0); ap.add_argument('--tag', default='stage0'); ap.add_argument('--quality', type=int, default=86)
    ap.add_argument('--sheet', default=''); ap.add_argument('--root', default=ROOT)
    ap.add_argument('--feather', type=int, default=0)   # polishloop6f: a prop's edge fades to clear over this many pixels of the baked picture (a soft wave instead of a cut-paper edge)
    ap.add_argument('--part', type=int, default=0); ap.add_argument('--of', type=int, default=1)   # nerdstoss1c: one picture holds --of separate things in a row; this bake keeps the --part-th from the left (1 to --of)
    A = ap.parse_args()
    if A.kind == 'prop' and A.bg not in ('magenta', 'magentafill', 'exact', 'flat', 'flatkey', 'alpha'): sys.exit('a prop is on magenta, on a flat colour or already transparent (alpha)')
    if A.bg == 'alpha' and A.kind != 'prop': sys.exit('alpha is for a prop picture that already has its own transparency')
    bc = _clip_bake()
    px = A.px or (384 if A.kind == 'prop' else 256)
    tmp = tempfile.mkdtemp()
    if A.kind == 'prop':
        files = [A.src]; picks = [0]
    else:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', A.src, '%s/r%%04d.png' % tmp], check=True)
        allf = sorted(glob.glob('%s/r*.png' % tmp))
        if not allf: sys.exit('no pictures in %s' % A.src)
        last = len(allf) - (1 if A.loop and len(allf) > 2 else 0)   # a loop's last picture is the first again
        picks = list(range(0, last, max(1, A.step))); files = allf
    if A.bg == 'alpha': keyed = [np.asarray(Image.open(A.src).convert('RGBA'))]   # studiowire1: a picture that is already a cut-out (the HEAVY bag): its own transparency is the cut, nothing is keyed
    else: keyed = [cut_flood(np.asarray(Image.open(files[0]).convert('RGB'))) if A.of > 1 else cut(np.asarray(Image.open(files[i] if A.kind == 'obj' else files[0]).convert('RGB')), A.bg, bc) for i in picks]
    if A.of > 1:
        if A.kind != 'prop' or not 1 <= A.part <= A.of: sys.exit('--part is 1 to --of, and only a prop picture holds several things')
        keyed = [only_part(keyed[0], A.part, A.of)]
    u = np.zeros(keyed[0].shape[:2], bool)
    for c in keyed: u |= lit(c, A.bg)
    ys, xs = np.where(u)
    if not len(ys): sys.exit('nothing is drawn in %s' % A.src)
    x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1      # the box every picture fits in
    scale = min(1.0, px / float(max(x1 - x0, y1 - y0)))
    W, H = max(1, int(round((x1 - x0) * scale))), max(1, int(round((y1 - y0) * scale)))
    cells = []
    for c in keyed:
        im = Image.fromarray(c, 'RGBA').crop((x0, y0, x1, y1)).resize((W, H), Image.LANCZOS)
        if A.feather > 0: im = feather(im, A.feather)
        cells.append(im)
    boxes = [im.getchannel('A').getbbox() or (0, 0, 1, 1) for im in cells]
    sw, sh, at = bc.pack([(b[2] - b[0], b[3] - b[1]) for b in boxes])
    sheet = Image.new('RGBA', (sw, sh), (0, 0, 0, 0))
    for im, b, (x, y) in zip(cells, boxes, at): sheet.paste(im.crop(b), (x, y))
    rects = [[x, y, b[2] - b[0], b[3] - b[1], b[0], b[1]] for b, (x, y) in zip(boxes, at)]
    fk = file_key(A.key)
    os.makedirs('%s/art/stage' % A.root, exist_ok=True); os.makedirs('%s/data/stage' % A.root, exist_ok=True); os.makedirs('%s/art/raw/stage' % A.root, exist_ok=True)
    out = '%s/art/stage/%s.webp' % (A.root, fk)
    sheet.save(out, 'WEBP', quality=A.quality, method=6)
    ext = os.path.splitext(A.src)[1] or ('.png' if A.kind == 'prop' else '.mp4')
    shutil.copyfile(A.src, '%s/art/raw/stage/%s%s' % (A.root, fk, ext))
    n = len(cells); ms = [round(i * A.step / A.fps * 1000) for i in range(n)] if A.kind == 'obj' else [0]
    dur = round(n * A.step / A.fps * 1000) if A.kind == 'obj' else 0
    D = dict(kind=A.kind, bg=A.bg, loop=bool(A.loop), src='art/stage/%s.webp?v=%s' % (fk, A.tag), w=W, h=H, n=n, rects=rects, ms=ms, dur=dur)
    with open('%s/data/stage/%s.js' % (A.root, fk), 'w') as f:
        f.write("'use strict';\n// data/stage/%s.js: GENERATED by tools/clip-bake/bake_stage.py; do not hand-edit. Read by engine/b3-stage.js.\n" % fk)
        f.write('// Source %s: %d picture(s), every %d, %s background%s.\n' % (os.path.basename(A.src), n, A.step, A.bg, ', loop' if A.loop else ''))
        f.write('b3gDefine(%s,%s);\n' % (json.dumps(A.key), json.dumps(D, separators=(',', ':'))))
    print(A.key, A.kind, 'pictures', n, 'box px', W, H, 'sheet', sheet.size, 'in memory mb', round(sw * sh * 4 / 1e6, 2), 'kb', os.path.getsize(out) // 1024)
    if A.sheet:
        cols = min(n, max(1, 2400 // W)); g = Image.new('RGBA', (cols * W, -(-n // cols) * H), (96, 120, 96, 255) if A.bg == 'magenta' else (40, 40, 60, 255))
        for i, im in enumerate(cells): g.alpha_composite(im, ((i % cols) * W, (i // cols) * H))
        g.convert('RGB').save(A.sheet)


if __name__ == '__main__':
    main()
