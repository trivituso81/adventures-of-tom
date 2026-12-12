#!/usr/bin/env python3
"""tools/clip-bake/bb_bake.py (bbshrug1, card t-polish5-fix, 2026-12-10): bake Baggage Blockade's shrug (Tom, Skill 1) from the passed shrug clip (batch-02 job 15) and its Bria cut-out.
Source: art/raw/clips/tom-bb-shrugup.mp4 and tom-bb-shrugup-matte.webm (H3 Max first-and-last-frame clip, 1.625 s, 39 pictures; Bria cut-out booked $0.23 in claude/studio/fal-spend.json; repair and key: studio_matte.py).
Every clip is cut with --key exact and --stand from the move's first clip, frame 0.
Frame picks (outline overlap measured on the cut-outs; frames count from 0):
  up    frames 0 to 14: idle to the shrug (15 pictures = 0.625 s; the shrug is up by frame 14, the clip then only holds it)
  hold  frame 38 (the clip's last frame, mouth closed; overlap .977 with frame 14) and the same frame with studio-tom-bb-shrugtalk's mouth pasted (two pictures for the lip sync)
Usage (repo root): python3 -I tools/clip-bake/bb_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import mouthpaste
RAW = os.path.join(ROOT, 'art', 'raw'); TAG = 'bbshrug1'
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work):
    d = os.path.join(work, 'shrug')
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{RAW}/clips/tom-bb-shrugup-matte.webm', f'{RAW}/clips/tom-bb-shrugup.mp4', d], check=True)
    return d

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'tom', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/bb_bake.py; the passed shrug clip, Bria cut-out)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'bb')
    d = decode(work); fr = lambda i: load(f'{d}/k{i + 1:04d}.png')
    put(out, 'up', [fr(i) for i in range(0, 15)])
    closed = fr(38); op, s, mv = mouthpaste.paste_mouth(closed, f'{RAW}/stage/studio-tom-bb-shrugtalk.png', f'{RAW}/stage/studio-tom-bb-shrug.png'); print('bb shrug: face at scale %.3f, score %.3f' % (s, mv))
    put(out, 'hold', [closed, op])
    stand = f'{out}/up/k%04d.png:0'
    for part, cid, what in (('up', 'tom_bb_shrugup', 'shrug clip frames 0 to 14: idle to the sheepish shrug'),
                            ('hold', 'tom_bb_shrug', "shrug clip last frame (mouth closed) and studio-tom-bb-shrugtalk's mouth pasted (two pictures for the lip sync)")):
        bake(out, part, cid, stand, what)
