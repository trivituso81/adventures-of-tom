#!/usr/bin/env python3
"""tools/clip-bake/tts_bake.py (kfttsx3, card c-polishloop7, 2026-12-10): bake Star Baker's Three-Tier Showstopper Cake body clips from Tom's own keyframe bridges (sibling of ptb_bake.py).
Source: art/raw/keyframes/star-baker/bridges/tts1-idle-A and tts2-A-B (.mp4 + -matte.webm): the H3 Max first-and-last-frame bridges trimmed to their active motion (20 and 23 pictures, the dead
holds cut before matting), Bria cut-outs (studio_matte.py repairs and keys them). Every clip is cut with --key exact and --stand from the move's first clip, frame 0.
Frame picks (the pictures of the trimmed bridges, counted from 0; Tom 12-10 17:01: "trim dead holds to the active motion range"):
  reveal   tts1-idle-A 0 to 19 (standing to A, arms wide, palms up; the move plays it forward at 2.2 s and backward at 9.4 s)
  bow      tts2-A-B 0 to 22 (A to the bow with the grin; the move plays it forward at 7.4 s and backward at 8.8 s)
  present  tts1 frame 19 (A, mouth closed) and the same frame with tts-Aopen's mouth pasted (two pictures for the lip sync of "Cake for everyone!")
The cake slice (tom/cake_slice) is tts-prop-slice.png on its flat grey, keyed by bake_stage.py (--bg flatkey).
Usage (repo root): python3 -I tools/clip-bake/tts_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import mouthpaste, eyepaste
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'star-baker'); BR = os.path.join(KF, 'bridges')
TAG = 'kfttsx3'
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
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'tts')
    d1, d2 = decode(work, 'tts1-idle-A'), decode(work, 'tts2-A-B'); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    n1, n2 = len(glob.glob(f'{d1}/k*.png')), len(glob.glob(f'{d2}/k*.png')); print('decoded', n1, n2)
    A = load(f'{KF}/tts-A.png'); S = load(f'{KF}/sb-idle.png'); fixed = []
    def eyes(f, K, tag):   # the bridge blinks once mid-reveal: open eyes of the keyframe pasted where the eyes are shut (measured, eyepaste.eyes_open under .9), Tom's eye rule
        found = eyepaste.find_face(f, K)
        if eyepaste.eyes_open(f, K, found) >= .9: return f
        fixed.append(tag); return eyepaste.paste_eyes(f, K, found)[0]
    put(out, 'reveal', [eyes(fr(d1, i), S if i < 10 else A, 'reveal %d' % i) for i in range(0, 20)]); print('eyes pasted on', fixed)
    put(out, 'bow', [fr(d2, i) for i in range(0, 23)])
    closed = fr(d1, 19); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/tts-Aopen.png', f'{KF}/tts-A.png'); print('tts present: face at scale %.3f, score %.3f' % (s, mv))
    put(out, 'present', [closed, op])
    stand = f'{out}/reveal/k%04d.png:0'
    for part, cid, what in (('reveal', 'tom_tts_reveal', 'tts1-idle-A video frames 0 to 19: the arms swing out wide, palms up (A reached by 19)'),
                            ('bow', 'tom_tts_bow', 'tts2-A-B video frames 0 to 22: the deep bow with the arm sweeping out and the grin (B reached by 22)'),
                            ('present', 'tom_tts_present', "tts1-idle-A frame 19 (A, mouth closed) and tts-Aopen's mouth pasted (two pictures for the lip sync)")):
        bake(out, part, cid, stand, what)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), f'{KF}/tts-prop-slice.png', 'tom/cake_slice', '--kind', 'prop', '--bg', 'flatkey', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)
