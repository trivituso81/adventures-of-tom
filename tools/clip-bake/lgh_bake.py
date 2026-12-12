#!/usr/bin/env python3
"""tools/clip-bake/lgh_bake.py (lghmatte2, card c-lgh4, 2026-12-11): bake Rose's Lamby Group Hug (lgh, move id kingdom_of_ten_thousand_blankets, 10.0 s after the 1.5 s banner) body clips
from Tom's keyframe bridges. Input: the three Bria-matted bridges after tools/polish/lgh_fit.py (keyed 720 x 1280 frames, all six endpoints within 1 px of their keyframes), in
<fit dir>/b1 b2 b3 (k0001.png ...), plus the keyframe pictures lgh-Aopen.png and lgh-Copen.png (the open mouths are pasted onto the matted hold stills in a feathered box).
  b1    rose_lgh_b1    22 pictures: standing to A (Lamby comes round, she lifts it)
  b2    rose_lgh_b2    22 pictures: A to B (up on her toes)
  b3    rose_lgh_b3    22 pictures: B to C (tiptoes, Lamby forward)
  holda rose_lgh_holda A (last picture of b1), two copies at 1 picture a second
  helda rose_lgh_helda A and A with the open mouth (lip sync of the line)
  holdb rose_lgh_holdb B (last picture of b2)
  holdc rose_lgh_holdc C (last picture of b3)
  heldc rose_lgh_heldc C and C with the open mouth
The giant Lamby stage object is baked from lgh-prop-giantlamby-cut.png (tools/polish/lgh_prop_cut.py, local, $0) as rose/lghlamby.
Usage (repo root): python3 -I tools/clip-bake/lgh_bake.py <fit dir> <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.ndimage import gaussian_filter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-lamby-lover')
TAG = 'rosesize1'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))
BOX = {'A': (250, 525, 420, 645), 'C': (240, 545, 375, 620)}   # the mouth boxes in the 720 x 1280 picture (A: rows 543 to 633 differ; C: the ellipse of lgh_prep)

def talk(still, pic, box):
    """still: keyed RGB 720 x 1280 (magenta behind the figure). Returns the still with the open mouth of pic (flat #808080 behind its figure) pasted in a feathered box."""
    base = still.astype(float); hard = (np.abs(still - MAG).sum(axis=2) > 6)
    t = np.array(Image.open(pic).convert('RGB')).astype(float)
    x0, y0, x1, y1 = box; m = np.zeros(hard.shape); m[y0:y1, x0:x1] = 1; w2 = gaussian_filter(m, 4)
    tfig = nd.binary_opening((np.abs(t - 128) > 10).any(axis=2), iterations=2)
    hl, hk = nd.label(nd.binary_fill_holes(tfig) & ~tfig)
    for h in range(1, hk + 1):
        if (hl == h).sum() < 80: tfig = tfig | (hl == h)
    inside = w2 > 0.5; ring = (w2 > 0) & ~inside
    new = hard.copy(); new[inside] = tfig[inside]; new[ring] = hard[ring] | (tfig[ring] & (w2[ring] > 0.25))
    w = (w2 * (hard | new))[..., None]
    res = base * (1 - w) + t * w
    added = new & ~hard; res[added] = t[added]; res[hard & ~new] = MAG
    res[~(hard | new)] = MAG
    return res.round().astype(np.uint8)

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what, fps=24):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'rose', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', str(fps),
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/lgh_bake.py; Tom's keyframes, Bria matte)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    fit = os.path.abspath(sys.argv[1]); work = os.path.abspath(sys.argv[2]); out = os.path.join(work, 'lgh'); os.makedirs(out, exist_ok=True)
    fr = {b: [load(p) for p in sorted(glob.glob(f'{fit}/{b}/k*.png'))] for b in ('b1', 'b2', 'b3')}
    assert all(len(v) == 22 for v in fr.values()), {k: len(v) for k, v in fr.items()}
    A, B, C = fr['b1'][-1], fr['b2'][-1], fr['b3'][-1]
    Ao = talk(A, f'{KF}/lgh-Aopen.png', BOX['A']); Co = talk(C, f'{KF}/lgh-Copen.png', BOX['C'])
    for nm, im in (('A', A), ('Aopen', Ao), ('C', C), ('Copen', Co)):
        print(nm, 'figure px', int((np.abs(im - MAG).sum(axis=2) > 6).sum()))
    put(out, 'b1', fr['b1']); put(out, 'b2', fr['b2']); put(out, 'b3', fr['b3'])
    put(out, 'holda', [A] * 2); put(out, 'helda', [A, Ao]); put(out, 'holdb', [B] * 2); put(out, 'holdc', [C] * 2); put(out, 'heldc', [C, Co])
    stand = f'{out}/b1/k0001.png:0'
    for part, cid, what, fps in (('b1', 'rose_lgh_b1', 'lgh bridge 1, 22 pictures: standing to A', 24), ('b2', 'rose_lgh_b2', 'lgh bridge 2, 22 pictures: A to B', 24),
                                  ('b3', 'rose_lgh_b3', 'lgh bridge 3, 22 pictures: B to C', 24), ('holda', 'rose_lgh_holda', 'A held (two copies, 1 picture a second)', 1),
                                  ('helda', 'rose_lgh_helda', 'A and A with the open mouth (lip sync)', 24), ('holdb', 'rose_lgh_holdb', 'B held (two copies, 1 picture a second)', 1),
                                  ('holdc', 'rose_lgh_holdc', 'C held (two copies, 1 picture a second)', 1), ('heldc', 'rose_lgh_heldc', 'C and C with the open mouth (lip sync)', 24)):
        bake(out, part, cid, stand, what, fps)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), f'{KF}/lgh-prop-giantlamby-cut.png', 'rose/lghlamby', '--kind', 'prop', '--bg', 'alpha', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)
    print('baked')
