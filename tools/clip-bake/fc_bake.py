#!/usr/bin/env python3
"""tools/clip-bake/fc_bake.py (fcmic1, card t-polish5-fix, 2026-12-10): bake Flight Canceled's microphone (Tom, Gate Podium Mic Change) from the passed mic clip (batch-02 job 16) and its Bria cut-out ($0.23 booked).
Source: art/raw/clips/tom-fc-micup.mp4 and tom-fc-micup-matte.webm. --key exact, --stand from frame 0 of the up part.
  up    frames 0 to 14: idle to the microphone at the mouth (outline overlap .991 with the last frame)
  hold  the last frame (closed mouth) and the same frame with studio-tom-fc-mictalk mouth pasted (two pictures for the lip sync)
Usage (repo root): python3 -I tools/clip-bake/fc_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import mouthpaste
RAW = os.path.join(ROOT, 'art', 'raw'); TAG = 'fcmic1'
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work):
    d = os.path.join(work, 'mic')
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{RAW}/clips/tom-fc-micup-matte.webm', f'{RAW}/clips/tom-fc-micup.mp4', d], check=True)
    return d

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'tom', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/fc_bake.py; the passed mic clip, Bria cut-out)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'fc')
    d = decode(work); fr = lambda i: load(f'{d}/k{i + 1:04d}.png')
    put(out, 'up', [fr(i) for i in range(0, 15)])
    closed = fr(38); op, s, mv = mouthpaste.paste_mouth(closed, f'{RAW}/stage/studio-tom-fc-mictalk.png', f'{RAW}/stage/studio-tom-fc-mic.png'); print('fc mic: face at scale %.3f, score %.3f' % (s, mv))
    put(out, 'hold', [closed, op])
    stand = f'{out}/up/k%04d.png:0'
    for part, cid, what in (('up', 'tom_fc_micup', 'mic clip frames 0 to 14: idle to the microphone at the mouth'),
                            ('hold', 'tom_fc_mic', "mic clip last frame (mouth closed) and studio-tom-fc-mictalk's mouth pasted (two pictures for the lip sync)")):
        bake(out, part, cid, stand, what)
