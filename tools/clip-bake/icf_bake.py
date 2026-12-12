#!/usr/bin/env python3
"""tools/clip-bake/icf_bake.py (icfwire1, card c-rosekf1, 2026-12-11): bake Rose's Ice Cream Fling (icf, live id double_lamby_return_cart_blitz, Candy Crusher Capstone) body clips from Tom's
keyframe bridges (sibling of gbp_bake.py). Source: art/raw/keyframes/rose-candy-crusher/bridges/icf<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips, Bria v3 cut-outs;
studio_matte.py repairs and keys them) and the Bria cut-outs of the stills icf-B and icf-Bopen (icf-<name>-cut.png, 720 x 1280, mapped into the clip frame). Picks (measured outline overlap,
frames count from 0 at 24 a second):
  b1    icf1-stand-A 0 to 12   (standing to A: the cone comes out from behind her back; .974 at 12)
  holda icf1-stand-A frame 12 repeated 13 times (A held)
  b2a   icf2-A-B 0 to 9        (the lean and the wind-up)
  b2b   icf2-A-B 10 to 20      (the toss; the cone leaves her hand at picture 14, so from 14 the detached cone is ERASED and the game draws the scoops and the cone from there; .963 at 20)
  held  icf-B cut-out and icf-Bopen cut-out (mouth closed, mouth open; the open picture takes B's outline)
  b3    icf3-B-stand 0 to 12   (B to standing, hands together in front of her waist; .974 at 12)
Usage (repo root): python3 -I tools/clip-bake/icf_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-candy-crusher'); BR = os.path.join(KF, 'bridges')
TAG = 'candyfix1'; MAG = np.array([255, 0, 255]); RELEASE = 14
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def cut_frame(name):
    a = Image.open(f'{BR}/icf-{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); a = np.array(a)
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
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/icf_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'icf')
    d1, d2, d3 = (decode(work, n) for n in ('icf1-stand-A', 'icf2-A-B', 'icf3-B-stand')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    b, mb = cut_frame('B'); bo, mbo = cut_frame('Bopen')
    print('held: B alpha %d px, Bopen alpha %d px, differ %d px (Bopen takes B\'s outline)' % (mb.sum(), mbo.sum(), (mb ^ mbo).sum()))
    last = ~((fr(d2, 20)[..., 0] == 255) & (fr(d2, 20)[..., 1] == 0)); print('b2b last picture against the B cut-out: outline overlap %.3f' % ((last & mb).sum() / (last | mb).sum()))
    put(out, 'b1', [fr(d1, i) for i in range(0, 13)]); put(out, 'holda', [fr(d1, 12)] * 13)
    put(out, 'b2a', [fr(d2, i) for i in range(0, 10)])
    put(out, 'b2b', [fr(d2, i) if i < RELEASE else erase_detached(fr(d2, i)) for i in range(10, 21)])
    put(out, 'held', [keyed(b, mb), keyed(bo, mb)])
    put(out, 'b3', [fr(d3, i) for i in range(0, 13)])
    stand = f'{out}/b1/k%04d.png:0'
    for part, cid, what in (('b1', 'rose_icf_b1', 'icf1-stand-A video frames 0 to 12: standing to A, the cone comes out from behind her back'),
                            ('holda', 'rose_icf_holda', 'icf1-stand-A video frame 12 held (13 copies): A, the cone up at her chest'),
                            ('b2a', 'rose_icf_b2a', 'icf2-A-B video frames 0 to 9: A to B, the lean and the wind-up'),
                            ('b2b', 'rose_icf_b2b', 'icf2-A-B video frames 10 to 20: the toss; the cone leaves her hand at frame 14 and is erased from there (the game draws it)'),
                            ('held', 'rose_icf_held', 'icf-B cut-out and icf-Bopen cut-out (mouth closed, mouth open; two pictures for the lip sync)'),
                            ('b3', 'rose_icf_b3', 'icf3-B-stand video frames 0 to 12: B to standing, hands together in front of her waist')):
        bake(out, part, cid, stand, what)
