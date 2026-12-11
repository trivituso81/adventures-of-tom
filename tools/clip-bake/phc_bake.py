#!/usr/bin/env python3
"""tools/clip-bake/phc_bake.py (rosekf3c, card c-rosekf3, 2026-12-10): bake Rose's Piping-Hot Cocoa Splash body clips from Tom's keyframe bridges (sibling of sb_bake.py and ptb_bake.py).
Source: art/raw/keyframes/rose-candy-crusher/bridges/phc<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips of the keyframes, Bria cut-outs, repair and key: tools/clip-bake/studio_matte.py).
Every clip is cut with --key exact and --stand from the move's first clip, frame 0, so the move is one figure size in one place. The mouth-open still is the closed frame with phc-Copen's mouth pasted (mouthpaste.py, rule E55).
Frame picks (measured on the cut-outs, outline overlap with the picture the clip ends on; frames count from 0):
  mugup   phc1-S-A 0 to 11 (standing to A, the mug at her chest: overlap .96 at 11, .97 after)
  sip     phc2-A-B 0 to 10 (A to B, the mug at her lips: .97 at 10)
  jerk    phc3-B-C 0 to 14 (B to C, the push out onto her toes: .95 at 14, .96 after)
  settle  phc4-C-A 0 to 10 (C to A, mug back and heels flat: .96 at 10)
  hot     phc3-B-C frame 14 (C, mouth closed) and the same frame with phc-Copen's mouth pasted (two pictures for the lip sync)
Props (rose/phc_steam, rose/phc_wave, rose/phc_splash) are the three phc-prop pictures on their flat grey, keyed by bake_stage.py (--bg flatkey).
Usage (repo root): python3 -I tools/clip-bake/phc_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import mouthpaste
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-candy-crusher'); BR = os.path.join(KF, 'bridges')
TAG = 'phcbake1'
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
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'rose', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/phc_bake.py; keyframe bridges, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'phc')
    d1, d2, d3, d4 = (decode(work, n) for n in ('phc1-S-A', 'phc2-A-B', 'phc3-B-C', 'phc4-C-A')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    put(out, 'mugup', [fr(d1, i) for i in range(0, 12)])
    put(out, 'sip', [fr(d2, i) for i in range(0, 11)])
    put(out, 'jerk', [fr(d3, i) for i in range(0, 15)])
    put(out, 'settle', [fr(d4, i) for i in range(0, 11)])
    closed = fr(d3, 14); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/phc-Copen.png', f'{KF}/phc-C.png'); print('phc hot: face at scale %.3f, score %.3f' % (s, mv))
    put(out, 'hot', [closed, op])
    stand = f'{out}/mugup/k%04d.png:0'
    for part, cid, what in (('mugup', 'rose_phc_mugup', 'phc1-S-A video frames 0 to 11: the mug comes out from behind her back to her chest (A reached by 11)'),
                            ('sip', 'rose_phc_sip', 'phc2-A-B video frames 0 to 10: the mug goes to her lips (B reached by 10)'),
                            ('jerk', 'rose_phc_jerk', 'phc3-B-C video frames 0 to 14: the mug jerks away and she pushes out onto her toes (C reached by 14)'),
                            ('settle', 'rose_phc_settle', 'phc4-C-A video frames 0 to 10: the mug comes back to her chest and she settles onto flat feet (A reached by 10)'),
                            ('hot', 'rose_phc_hot', "phc3-B-C frame 14 (C, mouth closed) and phc-Copen's mouth pasted (two pictures for the lip sync)")):
        bake(out, part, cid, stand, what)
    for pic, name, px in (('phc-prop-steam', 'rose/phc_steam', '256'), ('phc-prop-wave', 'rose/phc_wave', '512'), ('phc-prop-splash', 'rose/phc_splash', '256')):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), f'{KF}/{pic}.png', name, '--kind', 'prop', '--bg', 'flatkey', '--px', px, '--tag', TAG], check=True, cwd=ROOT)
