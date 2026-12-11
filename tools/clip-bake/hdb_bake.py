#!/usr/bin/env python3
"""tools/clip-bake/hdb_bake.py (kfhdb3, card c-polishloop7, 2026-12-10): bake Star Baker's Five-Hundred-Degree Boule body clips from Tom's own keyframe bridges (sibling of sb_bake.py).
Source: art/raw/keyframes/star-baker/bridges/hdb1-S-A and hdb2-A-B (.mp4 + -matte.webm): H3 Max first-and-last-frame clips of Tom's keyframes, Bria cut-outs (studio_matte.py repairs and keys them).
Every clip is cut with --key exact and --stand from the move's first clip, frame 0. The mouth-open still is the closed frame with hdb-Bopen's mouth pasted (mouthpaste.py, rule E55).
Frame picks (measured on the cut-outs, outline overlap with the picture the clip ends on; frames count from 0; Tom 12-10: "trim the dead tail frames"):
  lidout    hdb1-S-A 0 to 14 (standing to A: overlap .978 at 10, .989 at 13, .994 at 14, .997 after; the last 7 frames are a still hold and are cut)
  lidlift   hdb2-A-B 0 to 10 (A to B: overlap .954 at 9, .992 at 10, then a still hold to frame 21, cut)
  lifted    hdb2-A-B frame 10 (B, mouth closed) and the same frame with hdb-Bopen's mouth pasted (two pictures for the lip sync)
The pot (tom/hdb_pot) is hdb-prop-pot.png on its flat grey, keyed by bake_stage.py (--bg flatkey).
Usage (repo root): python3 -I tools/clip-bake/hdb_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import mouthpaste
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'star-baker'); BR = os.path.join(KF, 'bridges')
TAG = 'hdbbake1'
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
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/hdb_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'hdb')
    d1, d2 = decode(work, 'hdb1-S-A'), decode(work, 'hdb2-A-B'); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    put(out, 'lidout', [fr(d1, i) for i in range(0, 15)])
    put(out, 'lidlift', [fr(d2, i) for i in range(0, 11)])
    closed = fr(d2, 10); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/hdb-Bopen.png', f'{KF}/hdb-B.png'); print('hdb lifted: face at scale %.3f, score %.3f' % (s, mv))
    put(out, 'lifted', [closed, op])
    stand = f'{out}/lidout/k%04d.png:0'
    for part, cid, what in (('lidout', 'tom_hdb_lidout', 'hdb1-S-A video frames 0 to 14: the pot lid comes out to a level two-handed hold at his waist (A reached by 14)'),
                            ('lidlift', 'tom_hdb_lidlift', 'hdb2-A-B video frames 0 to 10: he leans back and lifts the lid upright beside his shoulder (B reached by 10)'),
                            ('lifted', 'tom_hdb_lifted', "hdb2-A-B frame 10 (B, mouth closed) and hdb-Bopen's mouth pasted (two pictures for the lip sync)")):
        bake(out, part, cid, stand, what)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), f'{KF}/hdb-prop-pot.png', 'tom/hdb_pot', '--kind', 'prop', '--bg', 'flatkey', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)
