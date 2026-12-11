#!/usr/bin/env python3
"""tools/clip-bake/pdw_bake.py (pdwbake1, card c-polishloop7, 2026-12-10): bake Star Baker's Proofing-Drawer Warmth (Star Baker Skill 2) body clips from Tom's own keyframe bridges (sibling of gg_bake.py).
Source: art/raw/keyframes/star-baker/bridges/pdw1-S-A and pdw2-A-B (.mp4 and -matte.webm; H3 Max first-and-last-frame clips, Bria cut-outs, repair and key: studio_matte.py).
Every clip is cut with --key exact and --stand from the move's first clip, frame 0. Static hold tails are trimmed (Tom 12-10: bridge 1 after about 0.45 s, bridge 2 after about 0.50 s).
Frame picks (outline overlap with the picture the clip ends on, measured on the cut-outs; frames count from 0):
  hook   pdw1-S-A 0 to 11 (idle to A, overlap .984 at 11; 12 pictures = 0.5 s)
  tug    pdw2-A-B 0 to 12 (A to B, overlap .973 at 12; 13 pictures = 0.54 s)
  sigh   pdw2-A-B frame 21 (B, mouth closed) and the same frame with pdw-Bopen's mouth pasted (two pictures for the lip sync)
The four props are cut by bake_stage.py (--bg flatkey) from their grey pictures.
Usage (repo root): python3 -I tools/clip-bake/sb_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import mouthpaste
MAG = np.array([255, 0, 255])
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'star-baker'); BR = os.path.join(KF, 'bridges')
TAG = 'pdwbake1'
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
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'pdw')
    d1, d2 = decode(work, 'pdw1-S-A'), decode(work, 'pdw2-A-B'); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    put(out, 'hook', [fr(d1, i) for i in range(0, 12)])
    put(out, 'tug', [fr(d2, i) for i in range(0, 13)])
    closed = fr(d2, 21); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/pdw-Bopen.png', f'{KF}/pdw-B.png'); print('pdw sigh: face at scale %.3f, score %.3f' % (s, mv))
    put(out, 'sigh', [closed, op])
    stand = f'{out}/hook/k%04d.png:0'
    for part, cid, what in (('hook', 'tom_pdw_hook', 'pdw1-S-A video frames 0 to 11: idle to A, the near hand hooks the drawer latch'),
                            ('tug', 'tom_pdw_tug', 'pdw2-A-B video frames 0 to 12: the tug, rocking back to B'),
                            ('sigh', 'tom_pdw_sigh', "pdw2-A-B last frame (B, mouth closed) and pdw-Bopen's mouth pasted (two pictures for the lip sync)")):
        bake(out, part, cid, stand, what)
    for pic, sid in (('drawer-shut', 'proof_drawer'), ('drawer-open', 'proof_drawer_open'), ('dough', 'dough_balls'), ('steam', 'proof_steam')):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), f'{KF}/pdw-prop-{pic}.png', f'tom/{sid}', '--kind', 'prop', '--bg', 'flatkey', '--px', '256', '--tag', TAG], check=True, cwd=ROOT)
