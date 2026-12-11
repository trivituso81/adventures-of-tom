#!/usr/bin/env python3
"""tools/clip-bake/pmu_bake.py (pmu1d, card c-pickmeup1, 2026-12-10): bake Tom's Pick-Me-Up body clips from his own keyframe bridge (sibling of ptb_bake.py).
Source: art/raw/clips/pmu-bridge-t1 (.mp4 + -matte.webm): H3 Max first-and-last-frame clip, studio-tom-idle-grey.png to pmu-A.png (3.0 s asked, 73 pictures), Bria cut-out; studio_matte.py repairs and keys it.
Frame pick (measured on the cut-out, outline overlap with the picture the clip ends on; frames count from 0): the pose pmu-A is reached by picture 37 (overlap .99), the rest is a still hold and is cut.
  reach  pictures 0 to 37 (38 pictures = 1583 ms): the hand comes up from his side, palm up (every later part is a still or this clip played backward)
  held   picture 37 (A, mouth closed) and the same picture with pmu-Aopen's mouth pasted (mouthpaste.py, rule E55): the two pictures of the lip sync
Every clip is cut with --key exact and --stand from the reach clip, picture 0. Usage (repo root): python3 -I tools/clip-bake/pmu_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import mouthpaste
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'tom-shared'); CL = os.path.join(ROOT, 'art', 'raw', 'clips')
TAG = 'pmubake1'; LAST = 37
load = lambda p: np.array(Image.open(p).convert('RGB'))

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'tom', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/pmu_bake.py; Tom's keyframes, Bria cut-out)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'pmu')
    d = os.path.join(work, 'pmu-frames')
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{CL}/pmu-bridge-t1-matte.webm', f'{CL}/pmu-bridge-t1.mp4', d], check=True)
    fr = lambda i: load(f'{d}/k{i + 1:04d}.png')
    put(out, 'reach', [fr(i) for i in range(0, LAST + 1)])
    closed = fr(LAST); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/pmu-Aopen.png', f'{KF}/pmu-A.png'); print('pmu held: face at scale %.3f, score %.3f' % (s, mv))
    put(out, 'held', [closed, op])
    stand = f'{out}/reach/k%04d.png:0'
    bake(out, 'reach', 'tom_pmu_reach', stand, 'pmu-bridge-t1 pictures 0 to 37: the hand comes up from his side, palm up (pmu-A reached by 37)')
    bake(out, 'held', 'tom_pmu_held', stand, "pmu-bridge-t1 picture 37 (A, mouth closed) and pmu-Aopen's mouth pasted (two pictures for the lip sync)")
