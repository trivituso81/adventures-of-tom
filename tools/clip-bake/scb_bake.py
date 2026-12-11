#!/usr/bin/env python3
"""tools/clip-bake/scb_bake.py (scbkf3, card c-scbkf3, 2026-12-11): bake Grace's Sticker-Book Collage Bomb (scb, live id sticker_book_collage_bomb) body clips from Tom's own
keyframe bridges (sibling of csp_bake.py). Source: art/raw/keyframes/grace-craft-artist/bridges/scb<n>-<from>-<to>.mp4 (the trimmed H3 Max bridge) and -matte.webm (Bria,
Transparent; studio_matte.py repairs enclosed holes and keys them on #FF00FF), and the Bria cut-outs of the stills scb-C and scb-Copen (scb-<name>-cut.png, 720 x 1280, mapped
into the clip frame (768 x 1344) by scaling to 768 wide and cropping rows 10 to 1354). Full 768 x 1344 bounds are kept through the matte, so scb-B's book (x 45 of 768) is never cut.
scb-Copen-cut.png is scb-C's cut-out with ONLY the mouth hull (x 299 to 369, y 534 to 567 of 720 x 1280) taken from Copen: same outline, 0 pixels differ outside the hull.
  lift   scb1-stand-A  all 17 pictures  (the book comes out from behind her back and opens at her chest)
  shake  scb2-A-B      all 14 pictures  (both arms thrust the open book out; picture 14 is the last, held as scb-B)
  held_b the last picture of scb2 repeated 13 times (542 ms played at 0.339x = 8 pictures a second: the hold on B, 1.0 to 2.6 s; a part's pad stops at 0.5 s)
  snap   scb3-B-C      all 17 pictures  (the book comes back to her chest and snaps shut)
  held   scb-C and scb-Copen cut-outs (mouth closed, open; two pictures for the lip sync)
  lower  scb4-C-stand  all 28 pictures  (the closed book goes behind her back, the arms come down)
Props: scb-prop-googly-cut.png and scb-prop-star-cut.png baked with bake_stage.py --bg alpha (grace/scb_googly, grace/scb_star).
Usage (repo root): python3 -I tools/clip-bake/scb_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-craft-artist'); BR = os.path.join(KF, 'bridges')
TAG = 'scbkf3'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def cut_frame(name):
    a = Image.open(f'{BR}/scb-{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); a = np.array(a)
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'grace', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/scb_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'scb')
    ds = [decode(work, n) for n in ('scb1-stand-A', 'scb2-A-B', 'scb3-B-C', 'scb4-C-stand')]
    cnt = (17, 14, 17, 28); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    p = [[fr(d, i) for i in range(n)] for d, n in zip(ds, cnt)]
    c, mc = cut_frame('C'); co, mco = cut_frame('Copen')
    print('held: C alpha %d px, Copen alpha %d px, differ %d px (Copen takes C\'s outline)' % (mc.sum(), mco.sum(), (mc ^ mco).sum()))
    put(out, 'lift', p[0]); put(out, 'shake', p[1]); put(out, 'heldb', [p[1][-1]] * 13); put(out, 'snap', p[2]); put(out, 'held', [keyed(c, mc), keyed(co, mc)]); put(out, 'lower', p[3])
    stand = f'{out}/lift/k%04d.png:0'
    for part, cid, what in (('lift', 'grace_scb_lift', 'scb1 video, all 17 pictures: the sticker book comes out from behind her back and opens at her chest (A)'),
                            ('shake', 'grace_scb_shake', 'scb2 video, all 14 pictures: both arms thrust the open book out in one hard shake (B)'),
                            ('heldb', 'grace_scb_heldb', 'scb2 video last picture held (13 copies): the open book thrust out (B)'),
                            ('snap', 'grace_scb_snap', 'scb3 video, all 17 pictures: the book comes back to her chest and snaps shut (C)'),
                            ('held', 'grace_scb_held', 'scb-C and scb-Copen cut-outs (mouth closed, mouth open; two pictures for the lip sync)'),
                            ('lower', 'grace_scb_lower', 'scb4 video, all 28 pictures: the closed book goes behind her back and the arms come down')):
        bake(out, part, cid, stand, what)
    for name, ent in (('googly', 'grace/scb_googly'), ('star', 'grace/scb_star')):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), f'{BR}/scb-prop-{name}-cut.png', ent, '--kind', 'prop', '--bg', 'alpha', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)
