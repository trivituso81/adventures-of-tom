#!/usr/bin/env python3
"""tools/clip-bake/bbu_bake.py (gracekf1aa, card c-gracekf1, 2026-12-10): bake Grace's Mystery Blind-Box Unbox (bbu, live id mystery_blind_box_unbox, Skill 4, 7.0 s)
body clips from Tom's own keyframe bridges (sibling of bbp_bake.py).
Source: art/raw/keyframes/grace-squishy-collector/bridges/bbu<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips of Tom's keyframes, Bria cut-outs;
studio_matte.py repairs and keys them). Every clip is cut with --key exact, Grace's 90 figure rows, and --stand from the first clip, frame 0.
Frame picks (measured on the cut-outs by outline overlap between neighbouring pictures; frames count from 0 at 24 a second; Tom's trims of 12-10 21:14 and 21:31):
  lift   bbu1-idle-A 0 to 12   (the box comes up beside her cheek and the far hand waves; the motion ends at 12, the still tail 13 to 21 is cut; 13 pictures in 0.0 to 0.6 s)
  held   bbu1-idle-A frame 21 (A, mouth closed) and the same frame with bbu-Aopen's mouth pasted (two pictures for the lip sync)
  rip    bbu2-A-B 0 to 5 and 12 to 15 (the box comes down to her chest, the closed-box hold 6 to 11 is cut, the chest drop and the tear 12 to 15; 10 pictures in 2.0 to 2.4 s)
  open   bbu2-A-B 16 to 21     (the flaps are fully open at 16, the picture on screen at the 2.4 s burst; then the settle; the clip holds its last picture)
  lower  bbu3-B-idle 0 to 28   (the box goes down along her leg behind her hip and the arms come down empty; the standing hold 29 to 38 is cut)
Eyes: the video's own blinks are kept. The card (grace/bbu_holocard) is bbu-prop-holocard.png on its flat grey, keyed by bake_stage.py (--bg flatkey).
Usage (repo root): python3 -I tools/clip-bake/bbu_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import mouthpaste
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-squishy-collector'); BR = os.path.join(KF, 'bridges')
IDLE = os.path.join(ROOT, 'art', 'raw', 'stage', 'studio-grace-idle-grey.png')
TAG = 'gracekf1aa'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'grace', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/bbu_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'bbu')
    d1, d2, d3 = (decode(work, n) for n in ('bbu1-idle-A', 'bbu2-A-B', 'bbu3-B-idle')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    lift = [fr(d1, i) for i in range(0, 13)]
    closed = fr(d1, 21); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/bbu-Aopen.png', f'{KF}/bbu-A.png'); print('bbu held: face at scale %.3f, score %.3f' % (s, mv))
    rip = [fr(d2, i) for i in list(range(0, 6)) + list(range(12, 16))]
    opened = [fr(d2, i) for i in range(16, 22)]
    lower = [fr(d3, i) for i in range(0, 29)]
    settled = fr(d2, 21); standing = fr(d3, 28)
    put(out, 'lift', lift); put(out, 'held', [closed, op]); put(out, 'rip', rip); put(out, 'open', opened); put(out, 'hold', [settled, settled]); put(out, 'settle', [standing, standing]); put(out, 'lower', lower)
    stand = f'{out}/lift/k%04d.png:0'
    for part, cid, what in (('lift', 'grace_bbu_lift', 'bbu1-idle-A video frames 0 to 12: the blind box comes up beside her cheek and the far hand waves (A); the still tail is cut'),
                            ('held', 'grace_bbu_held', "bbu1-idle-A frame 21 (A, mouth closed) and bbu-Aopen's mouth pasted (two pictures for the lip sync)"),
                            ('rip', 'grace_bbu_rip', 'bbu2-A-B video frames 0 to 5 and 12 to 15: the box comes to her chest and the top is torn open; the closed-box hold 6 to 11 is cut'),
                            ('open', 'grace_bbu_open', 'bbu2-A-B video frames 16 to 21: the flaps are fully open at 16 and she settles on B; the clip holds its last picture'),
                            ('hold', 'grace_bbu_hold', 'bbu2-A-B video frame 21 twice: she stands on B with the box open while the cards fly (a still the engine holds, no video)'),
                            ('settle', 'grace_bbu_settle', 'bbu3-B-idle video frame 28 twice: she stands empty-handed on her idle pose (a still the engine holds, no video)'),
                            ('lower', 'grace_bbu_lower', 'bbu3-B-idle video frames 0 to 28: the box goes down behind her hip and the arms come down empty; the standing hold is cut')):
        bake(out, part, cid, stand, what)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), f'{KF}/bbu-prop-holocard.png', 'grace/bbu_holocard', '--kind', 'prop', '--bg', 'flatkey', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)
