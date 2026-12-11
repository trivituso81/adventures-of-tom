#!/usr/bin/env python3
"""tools/clip-bake/sb_bake.py (ssbake1, card c-polishloop7, 2026-12-10): bake Star Baker's Starter Splash body clips from Tom's own keyframe bridges (sibling of gg_bake.py).
Source: art/raw/keyframes/star-baker/bridges/<bridge>.mp4 and <bridge>-matte.webm (H3 Max first-and-last-frame clips of Tom's keyframes, Bria cut-outs, matte repair and key: tools/clip-bake/studio_matte.py).
Every clip is cut with --key exact and --stand from the move's first clip, frame 0, so a move is one figure size in one place. The mouth-open still is the closed frame with ss-Bopen's mouth pasted (mouthpaste.py, pixel-locked, rule E55).
Frame picks (measured on the cut-outs, outline overlap with the picture the clip ends on; frames count from 0):
  jarout  ss1-S-A 0 to 22 (idle to the jar at his chest, A reached by 22, overlap .983; the last frames only settle)
  fling   ss2-A-B 0 to 15 (the jar swings forward to full reach, B reached by 14, overlap .981 at 14, .982 at 15; the rest of the clip is a hold)
  cringe  ss2-A-B frame 38 (B, mouth closed) and the same frame with ss-Bopen's mouth pasted (two pictures for the lip sync)
The glob prop (tom/starter_glob) is ss-prop-glob.png on its flat grey, keyed by bake_stage.py (--bg flatkey).
Usage (repo root): python3 -I tools/clip-bake/sb_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import mouthpaste
MAG = np.array([255, 0, 255])
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'star-baker'); BR = os.path.join(KF, 'bridges')
TAG = 'ssbake1'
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
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/sb_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'ss')
    d1, d2 = decode(work, 'ss1-S-A'), decode(work, 'ss2-A-B'); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    put(out, 'jarout', [fr(d1, i) for i in range(0, 23)])
    put(out, 'fling', [fr(d2, i) for i in range(0, 16)])
    closed = fr(d2, 38); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/ss-Bopen.png', f'{KF}/ss-B.png'); print('ss cringe: face at scale %.3f, score %.3f' % (s, mv))
    put(out, 'cringe', [closed, op])
    stand = f'{out}/jarout/k%04d.png:0'
    for part, cid, what in (('jarout', 'tom_ss_jarout', 'ss1-S-A video frames 0 to 22: the jar comes out from behind his back to his chest (A reached by 22)'),
                            ('fling', 'tom_ss_fling', 'ss2-A-B video frames 0 to 15: the fling to full reach (B reached by 14)'),
                            ('cringe', 'tom_ss_cringe', "ss2-A-B last frame (B, mouth closed) and ss-Bopen's mouth pasted (two pictures for the lip sync)")):
        bake(out, part, cid, stand, what)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), f'{KF}/ss-prop-glob.png', 'tom/starter_glob', '--kind', 'prop', '--bg', 'flatkey', '--px', '256', '--tag', TAG], check=True, cwd=ROOT)
