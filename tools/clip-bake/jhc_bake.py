#!/usr/bin/env python3
"""tools/clip-bake/jhc_bake.py (jhckf3, card c-jhckf3, 2026-12-11): bake Grace's Jazz-Hands Cartwheel (jhc, live id jazz_hands_cartwheel, Stage Performer Basic, 4.0 s) body clips from Tom's keyframe bridges
(sibling of ovs_bake.py). Source: art/raw/keyframes/grace-stage-performer/bridges/jhc<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips: 1a, 1b, 3 are the t1 passes, 2a and 2b the t2 passes with
Tom's revised jhc-B2; Bria v3 cut-outs; studio_matte.py repairs and keys them) and the Bria cut-outs of the stills jhc-C and jhc-Copen (<name>-cut.png, 720 x 1280, mapped into the clip frame: scaled to 768 wide,
centre-cropped to 1344 high). The whole 768 x 1344 frame is kept. Free trims (still tails and the pictures a join repeats are cut, nothing is regenerated; frame numbers are 1 based):
  launch  jhc1a-stand-A  6 to 22  (the sideways wheel launch; the first five pictures are the run-up the game's run video plays instead)
  apex    jhc1b-A-B      2 to 12  (A to the inverted V; picture 12 is the apex, the hit; the still hold after it is cut)
  exit    jhc2a-B-B2     11 to 22 (the V rotates down sideways; picture 11 still matches the apex at 0.99 outline overlap, the 10 pictures before it are the still hold)
  land    jhc2b-B2-C     2 to 17  (spring upright, jazz hands; from picture 17 it is C)
  held    jhc-C cut-out and jhc-Copen cut-out (mouth closed, mouth open; Copen takes C's outline)
  lower   jhc3-C-stand   2 to 14  (C to standing; the still tail after picture 14 is cut)
Usage (repo root): python3 -I tools/clip-bake/jhc_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-stage-performer'); BR = os.path.join(KF, 'bridges')
TAG = 'jhckf3'; MAG = np.array([255, 0, 255])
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
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/jhc_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)


if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'jhc')
    d1, d2, d3, d4, d5 = (decode(work, n) for n in ('jhc1a-stand-A', 'jhc1b-A-B', 'jhc2a-B-B2', 'jhc2b-B2-C', 'jhc3-C-stand')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    rng = lambda d, a, b: [fr(d, i - 1) for i in range(a, b + 1)]
    launch = rng(d1, 6, 22); apex = rng(d2, 2, 12); exitp = rng(d3, 11, 22); land = rng(d4, 2, 17); lower = rng(d5, 2, 14)
    c, mc = cut_frame('jhc-C'); co, mco = cut_frame('jhc-Copen')
    print('held: C alpha %d px, Copen alpha %d px, differ %d px (Copen takes C\'s outline)' % (mc.sum(), mco.sum(), (mc ^ mco).sum()))
    put(out, 'launch', launch); put(out, 'apex', apex); put(out, 'exit', exitp); put(out, 'land', land); put(out, 'held', [keyed(c, mc), keyed(co, mc)]); put(out, 'lower', lower)
    stand = f'{work}/jhc1a-stand-A/k0001.png:0'
    for part, cid, what in (('launch', 'grace_jhc_launch', 'jhc1a-stand-A video pictures 6 to 22: the sideways wheel launch, hand on the floor, far leg rising'),
                            ('apex', 'grace_jhc_apex', 'jhc1b-A-B video pictures 2 to 12: A to the inverted V (the apex, the hit)'),
                            ('exit', 'grace_jhc_exit', 'jhc2a-B-B2 video pictures 11 to 22 (the t2 pass): the V rotates down sideways'),
                            ('land', 'grace_jhc_land', 'jhc2b-B2-C video pictures 2 to 17 (the t2 pass): spring upright, hands to shoulder height'),
                            ('held', 'grace_jhc_held', 'jhc-C cut-out and jhc-Copen cut-out (mouth closed, mouth open; two pictures for the lip sync)'),
                            ('lower', 'grace_jhc_lower', 'jhc3-C-stand video pictures 2 to 14: hands lower, she stands')):
        bake(out, part, cid, stand, what)
