#!/usr/bin/env python3
"""tools/clip-bake/wct_bake.py (wctmatte2, card c-wctmatte2, 2026-12-11): bake Rose's Mega Whoopee-Cushion Trap (Prankster Capstone, move id mega_whoopee_cushion_trap) body clips from Tom's five
H3 Max bridges (art/raw/clips/wct1-stand-A-t2, wct2-A-B-t1, wct3-B-C-t1, wct4-C-D-t1, wct5-D-stand-t2, each 22 pictures at 24 fps) with their Bria v3 mattes (-matte.webm; studio_matte.py repairs and keys them)
and the Bria cut-outs of the stills (art/raw/keyframes/rose-prankster/wct-<A|Aopen|B|C|D>-cut.png, 720 x 1280, mapped into the clip frame: scaled to 768 wide, centre-cropped to 1344 high). Nothing is regenerated.
  b1 rose_wct_b1   stand to A: hands behind her back, the pink cushion comes round, she ends crouched holding it
  b2 rose_wct_b2   A to B: the cushion leaves her hands at picture 8 and slides away. From picture 8 the cushion is painted out (--erase pink:8, bake_clip.py erase_thing) because the game draws the slide
  b3 rose_wct_b3   B to C      b4 rose_wct_b4   C to D      b5 rose_wct_b5   D to standing
  helda  flb-style mouth swap: wct-A and wct-Aopen (Aopen takes A's outline), the line Everybody sit down!
  heldb, heldc, heldd   the cut-outs of B, C, D, two copies at 1 picture a second
The small cushion prop is baked separately: bake_stage.py wct-prop-smallcushion-cut.png rose/wct_smallcushion --bg alpha.
Usage (repo root): python3 -I tools/clip-bake/wct_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-prankster'); CL = os.path.join(ROOT, 'art', 'raw', 'clips')
TAG = 'rosesize1'; MAG = np.array([255, 0, 255])
BR = ['wct1-stand-A-t2', 'wct2-A-B-t1', 'wct3-B-C-t1', 'wct4-C-D-t1', 'wct5-D-stand-t2']
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{CL}/{name}-matte.webm', f'{CL}/{name}.mp4', d], check=True)
    return d

def cut_frame(name):
    a = Image.open(f'{KF}/{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); a = np.array(a)
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def solid(a): return ~((a[..., 0] > 200) & (a[..., 2] > 200) & (a[..., 1] < 90))
def iou(a, b): m1, m2 = solid(a), b; return (m1 & m2).sum() / max(1, (m1 | m2).sum())

def bake(out, part, cid, stand, what, fps=24, extra=()):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'rose', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', str(fps),
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/wct_bake.py; Tom's keyframes, Bria mattes and cut-outs)", *extra], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'wct')
    ds = [decode(work, n) for n in BR]; fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    ns = [len(glob.glob(d + '/k*.png')) for d in ds]; assert ns == [22] * 5, ns
    st = {k: cut_frame('wct-' + k) for k in ('A', 'Aopen', 'B', 'C', 'D')}
    print('held: A alpha %d px, Aopen alpha %d px, differ %d px (Aopen takes A\'s outline)' % (st['A'][1].sum(), st['Aopen'][1].sum(), (st['A'][1] ^ st['Aopen'][1]).sum()))
    for k, (d, first, still) in {'b1 last vs A': (ds[0], 21, 'A'), 'b2 first vs A': (ds[1], 0, 'A'), 'b2 last vs B': (ds[1], 21, 'B'), 'b3 first vs B': (ds[2], 0, 'B'), 'b3 last vs C': (ds[2], 21, 'C'),
                                 'b4 first vs C': (ds[3], 0, 'C'), 'b4 last vs D': (ds[3], 21, 'D'), 'b5 first vs D': (ds[4], 0, 'D')}.items():
        print('join %-14s outline overlap %.3f' % (k, iou(fr(d, first), st[still][1])))
    for i, d in enumerate(ds): put(out, f'b{i + 1}', [fr(d, j) for j in range(22)])
    put(out, 'helda', [keyed(st['A'][0], st['A'][1]), keyed(st['Aopen'][0], st['A'][1])])
    for k in 'BCD': put(out, 'held' + k.lower(), [keyed(*st[k][:1], st[k][1])] * 2)
    stand = f'{ds[0]}/k0001.png:0'
    jobs = [('b1', 'rose_wct_b1', 'wct1-stand-A-t2 video pictures 1 to 22: standing to A, the cushion comes round from behind her back, she crouches holding it', 24, ()),
            ('b2', 'rose_wct_b2', 'wct2-A-B-t1 video pictures 1 to 22: A to B, the cushion leaves her hands and slides away (painted out from picture 8, the game draws the slide)', 24, ('--erase', 'pink:8')),
            ('b3', 'rose_wct_b3', 'wct3-B-C-t1 video pictures 1 to 22: B to C', 24, ()), ('b4', 'rose_wct_b4', 'wct4-C-D-t1 video pictures 1 to 22: C to D', 24, ()),
            ('b5', 'rose_wct_b5', 'wct5-D-stand-t2 video pictures 1 to 22: D to standing', 24, ()),
            ('helda', 'rose_wct_helda', 'wct-A and wct-Aopen cut-outs (mouth closed, mouth open; two pictures for the lip sync of the line)', 24, ()),
            ('heldb', 'rose_wct_heldb', 'wct-B cut-out (two copies, 1 picture a second)', 1, ()), ('heldc', 'rose_wct_heldc', 'wct-C cut-out (two copies, 1 picture a second)', 1, ()),
            ('heldd', 'rose_wct_heldd', 'wct-D cut-out (two copies, 1 picture a second)', 1, ())]
    for part, cid, what, fps, extra in jobs: bake(out, part, cid, stand, what, fps, extra)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), f'{KF}/wct-prop-smallcushion-cut.png', 'rose/wct_smallcushion', '--kind', 'prop', '--bg', 'alpha', '--px', '256', '--tag', TAG], check=True, cwd=ROOT)
