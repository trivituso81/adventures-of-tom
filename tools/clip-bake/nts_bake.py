#!/usr/bin/env python3
"""tools/clip-bake/nts_bake.py (rosekf5e, card c-rosekf5, 2026-12-11): bake Rose's Nerds Toss (nts, live id the_floor_is_lava, Candy Crusher Skill 2) body clips from Tom's keyframe bridges
(sibling of nts_bake.py). Source: art/raw/keyframes/rose-candy-crusher/bridges/nts1-stand-A and nts2-A-B (.mp4 and -matte.webm; nts2 is the despeckled bridge; Bria v3 cut-outs, repaired and keyed
by studio_matte.py) and the Bria cut-outs of the stills nts-B and nts-Bopen (nts-<name>-cut.png, 720 x 1280, mapped into the clip frame). Every picture then keeps only its biggest connected piece
(erase_detached), so the specks the video leaves near her fingertips (bridge 2, picture 7: 1125 px, the clouds of Nerds) drop to nothing. Picks (frames count from 0 at 24 a second):
  b1    nts1-stand-A 0 to 21   (standing to A: the box comes out from behind her back; picture 21 is A exactly, .991 against bridge 2's first picture)
  b2    nts2-A-B 0 to 14       (A to B: the lean and the toss; the Nerd leaves her fingers at picture 7; .978 against the B cut-out at 14; the still tail 15 to 21 is cut)
  holda nts1-stand-A frame 21 repeated 13 times (A held)
  held  nts-B cut-out and nts-Bopen cut-out (mouth closed, mouth open; the open picture takes B's outline)
Usage (repo root): python3 -I tools/clip-bake/nts_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-candy-crusher'); BR = os.path.join(KF, 'bridges')
TAG = 'candyfix1'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def cut_frame(name):
    a = Image.open(f'{BR}/nts-{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); a = np.array(a)
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def erase_detached(f):
    """The cone has left her hand: keep only the biggest piece (her), paint the rest magenta."""
    m = ~((f[..., 0] == 255) & (f[..., 1] == 0) & (f[..., 2] == 255)); lab, k = nd.label(m)
    if k < 2: return f
    big = 1 + int(np.argmax([(lab == l).sum() for l in range(1, k + 1)])); g = f.copy(); g[(lab != big) & m] = MAG; return g

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'rose', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/nts_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'nts')
    d1, d2 = (decode(work, n) for n in ('nts1-stand-A', 'nts2-A-B')); fr = lambda d, i: erase_detached(load(f'{d}/k{i + 1:04d}.png'))
    b, mb = cut_frame('B'); bo, mbo = cut_frame('Bopen')
    print('held: B alpha %d px, Bopen alpha %d px, differ %d px (Bopen takes B\'s outline)' % (mb.sum(), mbo.sum(), (mb ^ mbo).sum()))
    last = ~((fr(d2, 14)[..., 0] == 255) & (fr(d2, 14)[..., 1] == 0)); print('b2 last picture against the B cut-out: outline overlap %.3f' % ((last & mb).sum() / (last | mb).sum()))
    put(out, 'b1', [fr(d1, i) for i in range(0, 22)]); put(out, 'holda', [fr(d1, 21)] * 13); put(out, 'b2', [fr(d2, i) for i in range(0, 15)])
    put(out, 'held', [keyed(b, mb), keyed(bo, mb)])
    stand = f'{out}/b1/k%04d.png:0'
    for part, cid, what in (('b1', 'rose_nts_b1', 'nts1-stand-A video frames 0 to 21: standing to A, the box of Nerds comes out from behind her back'),
                            ('holda', 'rose_nts_holda', 'nts1-stand-A video frame 21 held (13 copies): A, the open box of Nerds held at her waist'),
                            ('b2', 'rose_nts_b2', 'nts2-A-B video frames 0 to 14 (despeckled): A to B, the lean and the toss; the Nerd leaves her fingers at picture 7 (the game draws it)'),
                            ('held', 'rose_nts_held', 'nts-B cut-out and nts-Bopen cut-out (mouth closed, mouth open; two pictures for the lip sync)')):
        bake(out, part, cid, stand, what)
