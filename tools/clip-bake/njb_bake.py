#!/usr/bin/env python3
"""tools/clip-bake/njb_bake.py (rosekf7e, card c-rosekf7, 2026-12-11): bake Rose's Nana's Joy-Buzzer High-Five (njb, live id nanas_joy_buzzer_high_five, Prankster Skill 2, 5.0 s) from Tom's keyframes.
Source: the three bridges Tom passed (art/raw/keyframes/rose-prankster/bridges/njb1a-stand-mid1, njb1b-mid1-A, njb2b-mid2-B: .mp4 and -matte.webm, Bria v3 cut-outs, repaired and keyed by studio_matte.py).
Bridge 2a (A to mid2) was dropped by Tom (floating buzzer): A to mid2 is not made, A cuts straight to the 2b clip.
Picks (frames count from 0 at 24 a second; the tail is cut where the step between pictures falls under 7,000 changed pixels, measured 12-11):
  b1a    njb1a 0 to 11   (standing to mid1, the arm tucks behind her back; pictures 12 to 21 only settle, 1,424 px or less)
  b1b    njb1b 0 to 18   (mid1 to A, the buzzer comes up in her hands; 19 to 21 settle, 2,389 px or less)
  holda  njb1b picture 18 repeated 13 times (A held, no jump after the clip)
  b2b    njb2b 0 to 14   (mid2 to B, the arm sweeps out and she steps into the lunge; 15 to 21 settle, 294 px or less)
  holdb  njb2b picture 14 repeated 4 times (B held)
The mouth swap (njb-Aopen) is not baked: the lines Up top! and Gotcha! are held until Tom approves them.
Usage (repo root): python3 -I tools/clip-bake/njb_bake.py <work dir>"""
import sys, os, subprocess, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
BR = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-prankster', 'bridges')
TAG = 'rosesize1'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def biggest(f):
    m = ~((f[..., 0] == 255) & (f[..., 1] == 0) & (f[..., 2] == 255)); lab, k = nd.label(m)
    if k < 2: return f
    big = 1 + int(np.argmax([(lab == l).sum() for l in range(1, k + 1)])); g = f.copy(); g[(lab != big) & m] = MAG; return g

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len([f for f in os.listdir(f'{out}/{part}') if f.startswith('k')])
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'rose', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/njb_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'njb')
    f1a = decode(work, 'njb1a-stand-mid1'); f1b = decode(work, 'njb1b-mid1-A'); f2b = decode(work, 'njb2b-mid2-B')
    fr = lambda d, i: biggest(load(f'{d}/k{i + 1:04d}.png'))
    put(out, 'b1a', [fr(f1a, i) for i in range(0, 12)])
    put(out, 'b1b', [fr(f1b, i) for i in range(0, 19)]); put(out, 'holda', [fr(f1b, 18)] * 13)
    put(out, 'b2b', [fr(f2b, i) for i in range(0, 15)]); put(out, 'holdb', [fr(f2b, 14)] * 4)
    stand = f'{out}/b1a/k%04d.png:0'
    for part, cid, what in (('b1a', 'rose_njb_b1a', 'njb1a video frames 0 to 11: standing, then the arm tucks behind her back'),
                            ('b1b', 'rose_njb_b1b', 'njb1b video frames 0 to 18: the arm comes from behind her back and brings the buzzer up in both hands (A)'),
                            ('holda', 'rose_njb_holda', 'njb1b video frame 18 held (13 copies): A, the buzzer in both hands'),
                            ('b2b', 'rose_njb_b2b', 'njb2b video frames 0 to 14: the arm sweeps straight out in a flat open palm and she steps into the lunge (B)'),
                            ('holdb', 'rose_njb_holdb', 'njb2b video frame 14 held (4 copies): B, the high five')):
        bake(out, part, cid, stand, what)
