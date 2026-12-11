#!/usr/bin/env python3
"""tools/clip-bake/ptb_bake.py (kfptb3, card c-polishloop7, 2026-12-10): bake Star Baker's Pastry-Torch Creme Brulee body clips from Tom's own keyframe bridges (sibling of sb_bake.py).
Source: art/raw/keyframes/star-baker/bridges/ptb1-S-A and ptb2-A-B (.mp4 + -matte.webm): H3 Max first-and-last-frame clips of Tom's keyframes, Bria cut-outs (studio_matte.py repairs and keys them).
Every clip is cut with --key exact and --stand from the move's first clip, frame 0. The mouth-open still is the closed frame with ptb-Bopen's mouth pasted (mouthpaste.py, rule E55).
Frame picks (measured on the cut-outs, outline overlap with the picture the clip ends on; frames count from 0; Tom 12-10: "trim the dead tail frames"):
  torchout  ptb1-S-A 0 to 15 (standing to A: overlap .933 at 14, .993 at 15, .99 to 1.0 after; the last 6 frames are a still hold and are cut)
  squeeze   ptb2-A-B 0 to 9  (A to B: overlap .926 at 8, .986 at 9, then a still hold to frame 21, cut)
  braced    ptb2-A-B frame 9 (B, mouth closed) and the same frame with ptb-Bopen's mouth pasted (two pictures for the lip sync)
The flame (tom/ptb_flame) is ptb-prop-flame.png on its flat grey, keyed by bake_stage.py (--bg flatkey).
Usage (repo root): python3 -I tools/clip-bake/ptb_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import mouthpaste
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'star-baker'); BR = os.path.join(KF, 'bridges')
TAG = 'ptbbake1'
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
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'tom', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/ptb_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'ptb')
    d1, d2 = decode(work, 'ptb1-S-A'), decode(work, 'ptb2-A-B'); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    put(out, 'torchout', [fr(d1, i) for i in range(0, 16)])
    put(out, 'squeeze', [fr(d2, i) for i in range(0, 10)])
    closed = fr(d2, 9); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/ptb-Bopen.png', f'{KF}/ptb-B.png'); print('ptb braced: face at scale %.3f, score %.3f' % (s, mv))
    put(out, 'braced', [closed, op])
    stand = f'{out}/torchout/k%04d.png:0'
    for part, cid, what in (('torchout', 'tom_ptb_torchout', 'ptb1-S-A video frames 0 to 15: the torch swings out from his side to his chest (A reached by 15)'),
                            ('squeeze', 'tom_ptb_squeeze', 'ptb2-A-B video frames 0 to 9: he squeezes the trigger, widens his stance and leans back (B reached by 9)'),
                            ('braced', 'tom_ptb_braced', "ptb2-A-B frame 9 (B, mouth closed) and ptb-Bopen's mouth pasted (two pictures for the lip sync)")):
        bake(out, part, cid, stand, what)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), f'{KF}/ptb-prop-flame.png', 'tom/ptb_flame', '--kind', 'prop', '--bg', 'flatkey', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)
