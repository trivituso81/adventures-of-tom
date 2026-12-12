#!/usr/bin/env python3
"""tools/clip-bake/lwh_bake.py (rosekf4c, card c-rosekf4, 2026-12-11): bake Rose's Lollipop Whack body clips from Tom's keyframe bridges (sibling of phc_bake.py).
Source: art/raw/keyframes/rose-candy-crusher/bridges/lwh<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips, Bria v3 cut-outs, repair and key: tools/clip-bake/studio_matte.py).
Frame picks (outline overlap with the keyframe the clip ends on, measured on the cut-outs; frames count from 0):
  pull  lwh1-S-A 0 to 15 (standing to A, the lollipop at her chest: overlap .959 at 15)
  lick  lwh2-A-B 0 to 9 (A to B, the swirl at her lips: .965 at 9)
  whack lwh3-A-C 0 to 13 (A to C, the lunge with the arm out: .969 at 13)
  hot   lwh3-A-C frame 13 (C, mouth closed) and the same frame with lwh-Copen's mouth pasted (two pictures for the lip sync)
Usage (repo root): python3 -I tools/clip-bake/lwh_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import mouthpaste
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-candy-crusher'); BR = os.path.join(KF, 'bridges')
TAG = 'lwhbake1'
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
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'lwh')
    d1, d2, d3 = (decode(work, n) for n in ('lwh1-S-A', 'lwh2-A-B', 'lwh3-A-C')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    put(out, 'pull', [fr(d1, i) for i in range(0, 16)])
    put(out, 'lick', [fr(d2, i) for i in range(0, 10)])
    put(out, 'whack', [fr(d3, i) for i in range(0, 14)])
    closed = fr(d3, 13); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/lwh-Copen.png', f'{KF}/lwh-C.png'); print('lwh hot: face at scale %.3f, score %.3f' % (s, mv))
    put(out, 'hot', [closed, op])
    stand = f'{out}/pull/k%04d.png:0'
    for part, cid, what in (('pull', 'rose_lwh_pull', 'lwh1-S-A video frames 0 to 15: the lollipop comes out from behind her back to her chest (A reached by 15)'),
                            ('lick', 'rose_lwh_lick', 'lwh2-A-B video frames 0 to 9: the lollipop goes to her mouth and she licks it (B reached by 9)'),
                            ('whack', 'rose_lwh_whack', 'lwh3-A-C video frames 0 to 13: she leans into the lunge and thrusts the lollipop out (C reached by 13)'),
                            ('hot', 'rose_lwh_hot', "lwh3-A-C frame 13 (C, mouth closed) and lwh-Copen's mouth pasted (two pictures for the lip sync)")):
        bake(out, part, cid, stand, what)
