#!/usr/bin/env python3
"""tools/clip-bake/bgt_bake.py (bgtkf2, card c-bgtkf2, 2026-12-11): bake Grace's Bedazzle-Gun Glue Trap (bgt, live id bedazzle_gun_glue_trap, Craft Artist Skill 4, 7.0 s) body clips from Tom's keyframe bridges (sibling of sst_bake.py). Bridges bgt1 and bgt3 are t1, bgt2 is the t3 retry; Bria v3 mattes; the stills bgt-B and bgt-Bopen are Bria cut-outs. Parts: reach (bgt1, 22 pictures), sweep (bgt2, 39), held (B, Bopen mouth swap), lower (bgt3, 39). Small detached keyed islands (the faint nozzle puff) are erased from the keyed frames. The glue prop (grace/bgt_glue) is bgt-prop-glue.png keyed off its flat #808080.
Usage (repo root): python3 -I tools/clip-bake/bgt_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-craft-artist'); BR = os.path.join(KF, 'bridges')
TAG = 'bgtkf2'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def cut_frame(name):
    a = Image.open(f'{BR}/{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); a = np.array(a)
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'grace', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/bgt_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

def snip_path():
    """picture numbers of bridge 2 for the snip part (52 pictures at 40 a second; the blades are shut at picture 8)."""
    p = [0, 0, 0, 0] + list(range(0, 9))              # pictures 0 to 12: A held, then the blades close (shut at the 13th picture, 12 / 40 = 0.3 s)
    for _ in range(2): p += list(range(7, 0, -1)) + [0] + list(range(1, 9))   # back to A (8 pictures: 7..0) and shut again 16 pictures later
    p += [11, 16, 21, 21, 21, 21, 21]
    return p

PROP = os.path.join(KF, 'bgt-prop-glue.png')

NOZZLE_ERASE = True

def erase_mist(a, tip_y_min=0, thr=15):
    """erase small detached keyed islands (the faint nozzle puff) from a keyed frame; the main figure is the largest component."""
    from scipy import ndimage as nd
    fg = np.abs(a.astype(int) - MAG).max(2) > 0
    lab, k = nd.label(fg, structure=np.ones((3, 3)))
    if k <= 1: return a, 0
    sz = nd.sum(fg, lab, range(1, k + 1)); big = int(np.argmax(sz)) + 1; n = 0
    for j in range(1, k + 1):
        if j != big and sz[j - 1] < 400: a[lab == j] = MAG; n += int(sz[j - 1])
    return a, n

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'bgt')
    d1, d2, d3 = (decode(work, n) for n in ('bgt1-stand-A', 'bgt2-A-B', 'bgt3-B-stand')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    reach = [fr(d1, i) for i in range(22)]; sweep = [fr(d2, i) for i in range(39)]; lower = [fr(d3, i) for i in range(39)]; lower += [lower[-1]] * 28   # the standing pose is held 1.0 s more (67 pictures; the part window is 2.4 s)
    erased = 0
    for nm, L in (('reach', reach), ('sweep', sweep), ('lower', lower)):
        for i in range(len(L)):
            L[i], n = erase_mist(L[i]); erased += n
    print('detached mist pixels erased:', erased)
    c, mc = cut_frame('bgt-B'); co, mco = cut_frame('bgt-Bopen')
    print('held: B alpha %d px, Bopen alpha %d px, differ %d px (Bopen takes B\'s outline)' % (mc.sum(), mco.sum(), (mc ^ mco).sum()))
    put(out, 'reach', reach); put(out, 'sweep', sweep); put(out, 'held', [keyed(c, mc), keyed(co, mc)]); put(out, 'lower', lower)
    stand = f'{out}/reach/k%04d.png:0'
    for part, cid, what in (('reach', 'grace_bgt_reach', 'bgt1-stand-A video, all 22 pictures: standing to A, the pink glue gun comes up from behind her back to her chest'),
                            ('sweep', 'grace_bgt_sweep', 'bgt2-A-B video (t3), all 39 pictures: both hands push the nozzle down and sweep it in one wide arc, ending on B'),
                            ('held', 'grace_bgt_held', 'bgt-B cut-out and bgt-Bopen cut-out (mouth closed, mouth open; two pictures for the lip sync)'),
                            ('lower', 'grace_bgt_lower', 'bgt3-B-stand video, all 39 pictures plus 28 holds of the last one: the gun goes behind her back and she stands with her arms at her sides')):
        bake(out, part, cid, stand, what)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), PROP, 'grace/bgt_glue', '--kind', 'prop', '--bg', 'flatkey', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)
