#!/usr/bin/env python3
"""tools/clip-bake/nsp_bake.py (gracekf1o, card c-gracekf1, 2026-12-10): bake Grace's NeeDoh Stretch Pass (nsp, live id needoh_stretch_pass) body clips from Tom's own
keyframe bridges (sibling of bbp_bake.py). Source: art/raw/keyframes/grace-squishy-collector/bridges/nsp<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips, Bria
cut-outs; studio_matte.py repairs and keys them) and the Bria cut-outs of the three stills nsp-B2, nsp-C, nsp-Copen (nsp-<name>-cut.png, 720 x 1280, mapped into the clip frame the way
studio_matte.py maps a talk picture: scaled to 768 wide, centre-cropped to 1344 high). Frame picks (outline overlap with the keyframe the clip ends on, measured):
  reach    nsp1a-idle-A0 0 to 10   (the arms bend, the hands tuck behind her waist; .986 at 10, the still tail is cut)
  stretch  nsp2-A-B 0 to 21        (the ball is held, the palms pull it wide; B (.981) at 14, the rest is the held stretch)
  gather   nsp3a-B-B1 0 to 20      (the stretch is gathered back into a ball and floats up, hands below the chin; B1 .980 at 20; 21 pictures so the 0.22 s part plays at under 4x)
  beat     nsp-B2 cut-out          (hands halfway out, open, no ball: the 0.09 s after the release; no video)
  held     nsp-C cut-out and nsp-Copen cut-out (mouth closed, mouth open; two pictures for the lip sync; the open picture takes C's outline)
  lower    nsp4-C-idle 0 to 21     (the hands come down and she stands)
Bridges 1b, 3, 3b are evidence only and never baked. Eyes: the video's own blinks are kept. The ball (grace/nsp_ball) is nsp-prop-needoh.png on its flat grey, keyed by bake_stage.py.
Usage (repo root): python3 -I tools/clip-bake/nsp_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-squishy-collector'); BR = os.path.join(KF, 'bridges')
TAG = 'gracekf1o'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def cut_frame(name):
    """A Bria cut-out of a 720 x 1280 still, mapped into the clip frame (768 x 1344) and keyed on exact #FF00FF. Returns (rgb, alpha mask)."""
    a = Image.open(f'{BR}/nsp-{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); a = np.array(a)
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'grace', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/nsp_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'nsp')
    d1, d2, d3, d4 = (decode(work, n) for n in ('nsp1a-idle-A0', 'nsp2-A-B', 'nsp3a-B-B1', 'nsp4-C-idle')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    reach = [fr(d1, i) for i in range(0, 11)]; stretch = [fr(d2, i) for i in range(0, 22)]; gather = [fr(d3, i) for i in range(0, 21)]; lower = [fr(d4, i) for i in range(0, 22)]
    b2, mb2 = cut_frame('B2'); c, mc = cut_frame('C'); co, mco = cut_frame('Copen')
    print('held: C alpha %d px, Copen alpha %d px, differ %d px (Copen takes C\'s outline)' % (mc.sum(), mco.sum(), (mc ^ mco).sum()))
    put(out, 'reach', reach); put(out, 'stretch', stretch); put(out, 'gather', gather); put(out, 'beat', [keyed(b2, mb2)]); put(out, 'held', [keyed(c, mc), keyed(co, mc)]); put(out, 'lower', lower)
    stand = f'{out}/reach/k%04d.png:0'
    for part, cid, what in (('reach', 'grace_nsp_reach', 'nsp1a-idle-A0 video frames 0 to 10: the hands tuck behind her waist (A0); the still tail is cut'),
                            ('stretch', 'grace_nsp_stretch', 'nsp2-A-B video frames 0 to 21: she holds the ball at her chest and pulls it wide (B)'),
                            ('gather', 'grace_nsp_gather', 'nsp3a-B-B1 video frames 0 to 20: the stretch is gathered into a ball that floats up, hands below her chin (B1)'),
                            ('beat', 'grace_nsp_beat', 'nsp-B2 cut-out: hands halfway out, open, empty (the 0.09 s after the release)'),
                            ('held', 'grace_nsp_held', "nsp-C cut-out and nsp-Copen cut-out (mouth closed, mouth open; two pictures for the lip sync)"),
                            ('lower', 'grace_nsp_lower', 'nsp4-C-idle video frames 0 to 21: the hands come down and she stands')):
        bake(out, part, cid, stand, what)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), f'{KF}/nsp-prop-needoh.png', 'grace/nsp_ball', '--kind', 'prop', '--bg', 'flatkey', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)
