#!/usr/bin/env python3
"""studiomatte1 (card c-studiobatch1, 2026-12-04): turn a Bria matte (WebM VP9 with alpha) of an Animation Studio clip into what the baker takes, and make the hold stills.
Rules are claude/animation-studio.md section 6 (matte) and section 3 (Matte, Hold and mouth, Game format):
  * Repair: an ENCLOSED see-through hole is filled only when the raw clip (the lossless frames of the mp4 the matte was cut from) shows the figure there (fewer than half of the
    hole's pixels are background-like). A real gap (between arm and body, between a fist and the face) is background in the raw clip and is never touched. Nothing that touches the
    outline is touched. The untouched matte stays in art/raw/clips; the counts are printed.
  * Keyed frames: alpha above 127 keeps the figure's own colours, everything else is exact #FF00FF, lossless PNG, for `bake_clip.py --key exact`.
  * Hold stills: the matted clip's own last frame (B) with its alpha, and B_talk = B with only the mouth box of the approved talk picture pasted in (feathered). The talk picture is mapped into
    the clip's frame the way the clip follows its first picture: scaled to 768 wide, centre-cropped to 1344 high.
Usage (repo root): python3 -I tools/clip-bake/studio_matte.py frames <matte.webm> <raw.mp4> <outdir>        -> <outdir>/k0001.png ... (keyed) and a line of repair counts
                   python3 -I tools/clip-bake/studio_matte.py still <matte.webm> <raw.mp4> <frame 1-based> <out.png>
                   python3 -I tools/clip-bake/studio_matte.py talk <still.png> <talk picture.png> x0 y0 x1 y1 <out.png>   (the box is in the 720x1280 picture, as in animation-studio.md; batch 1 used sds 286 496 411 596, fcx 295 502 400 595, mmt 304 503 409 595)"""
import sys, os, subprocess, tempfile, glob
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.ndimage import gaussian_filter

def decode(webm, mp4):
    d = tempfile.mkdtemp(); os.makedirs(d + '/m'); os.makedirs(d + '/r')
    subprocess.run(['ffmpeg', '-v', 'error', '-c:v', 'libvpx-vp9', '-i', webm, '-pix_fmt', 'rgba', d + '/m/f%02d.png'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-i', mp4, d + '/r/f%02d.png'], check=True)
    return [np.array(Image.open(p)) for p in sorted(glob.glob(d + '/m/f*.png'))], [np.array(Image.open(p).convert('RGB')).astype(int) for p in sorted(glob.glob(d + '/r/f*.png'))]

def repair(a, raw):
    """Returns (repaired RGBA, hole pixels filled, gap holes left alone)."""
    a = a.copy(); solid = a[..., 3] > 127
    lab, k = nd.label(~solid); border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    bg = np.median(raw[:60, :60].reshape(-1, 3), axis=0); isbg = np.abs(raw - bg).max(axis=2) <= 22
    filled = left = 0
    for l in range(1, k + 1):
        if l in border: continue
        m = lab == l
        if isbg[m].mean() < 0.5: a[m, :3] = raw[m].astype(np.uint8); a[m, 3] = 255; filled += int(m.sum())
        else: left += 1
    return a, filled, left

def key(a):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = (255, 0, 255); s = a[..., 3] > 127; out[s] = a[s][:, :3]; return out

def talk(still, pic, box, out):
    """B_talk: the still with the open mouth of the talk picture pasted in a feathered box. The jaw drops with the mouth in the approved talk pictures, so inside the box the outline is the
    talk picture's own (flat #808080 behind its figure; studiobatch1 found that gating the box by the still's alpha cut the chin flat); outside the box every pixel stays the still's."""
    base = np.array(Image.open(still).convert('RGBA')).astype(float)
    s = Image.open(pic).convert('RGB').resize((768, 1365), Image.LANCZOS); t = np.array(s.crop((0, 10, 768, 1354))).astype(float)
    x0, y0, x1, y1 = box; X0, X1 = round(x0 * 768 / 720), round(x1 * 768 / 720); Y0, Y1 = round(y0 * 768 / 720) - 10, round(y1 * 768 / 720) - 10
    m = np.zeros(base.shape[:2]); m[Y0:Y1, X0:X1] = 1; w2 = gaussian_filter(m, 4)
    hard = base[..., 3] > 127
    tfig = nd.binary_opening((np.abs(t - 128) > 10).any(axis=2), iterations=2)   # the talk picture's figure; opening drops slivers of half-grey edge
    hl, hk = nd.label(nd.binary_fill_holes(tfig) & ~tfig)                         # grey beard hairs read as background: fill only small holes, never a real gap (arm and face)
    for h in range(1, hk + 1):
        if (hl == h).sum() < 80: tfig = tfig | (hl == h)
    inside = w2 > 0.5; ring = (w2 > 0) & ~inside
    new = hard.copy(); new[inside] = tfig[inside]; new[ring] = hard[ring] | (tfig[ring] & (w2[ring] > 0.25))
    w = (w2 * (hard | new))[..., None]
    res = base.copy(); res[..., :3] = t * w + base[..., :3] * (1 - w)
    added = new & ~hard; res[added, :3] = t[added]; res[added, 3] = 255; res[hard & ~new, 3] = 0
    Image.fromarray(res.round().astype(np.uint8), 'RGBA').save(out)

if __name__ == '__main__':
    c = sys.argv[1]
    if c == 'frames':
        ms, rs = decode(sys.argv[2], sys.argv[3]); os.makedirs(sys.argv[4], exist_ok=True); tf = tl = 0
        for i, (m, r) in enumerate(zip(ms, rs), 1):
            a, f, l = repair(m, r); tf += f; tl += l; Image.fromarray(key(a)).save(sys.argv[4] + '/k%04d.png' % i)
        print('frames %d, hole pixels filled %d, gap holes left alone %d' % (len(ms), tf, tl))
    elif c == 'still':
        ms, rs = decode(sys.argv[2], sys.argv[3]); i = int(sys.argv[4]) - 1; a, f, l = repair(ms[i], rs[i]); Image.fromarray(a, 'RGBA').save(sys.argv[5]); print('hole pixels filled %d, gap holes left alone %d' % (f, l))
    elif c == 'talk':
        talk(sys.argv[2], sys.argv[3], tuple(int(x) for x in sys.argv[4:8]), sys.argv[8])
