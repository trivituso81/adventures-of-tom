#!/usr/bin/env python3
"""tools/clip-bake/snb_bake.py (rosekf6d, card c-rosekf6, 2026-12-11): bake Rose's Sneaky Nose Boop (snb, live id sneaky_nose_boop, Prankster Basic, 4.0 s) from Tom's keyframes.
Source: art/raw/keyframes/rose-prankster/bridges/snb1-stand-A (.mp4 and -matte.webm; Bria v3 cut-out, repaired and keyed by studio_matte.py) and the Bria cut-outs of the stills snb-B and snb-Bopen
(snb-<name>-cut.png, 720 x 1280, mapped into the clip frame). Bridge 2 was dropped (Tom 12-11 08:51: two misses; the A to B change is a free snap cut), so there is no second video.
Picks (frames count from 0 at 24 a second; Tom: trim the tail so the motion fills the window):
  b1    snb1-stand-A 0 to 11   (standing to A; the arm is still arriving at picture 11, step 46,354 px, so the cut is there, not at 10; pictures 12 to 21 only settle, 13,797 px or less from picture 21)
  holda picture 11 repeated 13 times (A held, so the hold has no jump after the clip)
  held  snb-B cut-out and snb-Bopen cut-out (mouth closed, mouth open; the open picture takes B's outline)
Usage (repo root): python3 -I tools/clip-bake/snb_bake.py <work dir>"""
import sys, os, subprocess, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-prankster'); BR = os.path.join(KF, 'bridges')
TAG = 'rosesize1'; MAG = np.array([255, 0, 255]); LAST = 11
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def cut_frame(name):
    a = Image.open(f'{BR}/snb-{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); a = np.array(a)
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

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
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/snb_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'snb')
    d1 = decode(work, 'snb1-stand-A'); fr = lambda i: biggest(load(f'{d1}/k{i + 1:04d}.png'))
    b, mb = cut_frame('B'); bo, mbo = cut_frame('Bopen')
    print("held: B alpha %d px, Bopen alpha %d px, differ %d px (Bopen takes B's outline)" % (mb.sum(), mbo.sum(), (mb ^ mbo).sum()))
    put(out, 'b1', [fr(i) for i in range(0, LAST + 1)]); put(out, 'holda', [fr(LAST)] * 13); put(out, 'held', [keyed(b, mb), keyed(bo, mb)])
    stand = f'{out}/b1/k%04d.png:0'
    for part, cid, what in (('b1', 'rose_snb_b1', 'snb1-stand-A video frames 0 to 11: standing to A, the far hand comes up with one pointing finger'),
                            ('holda', 'rose_snb_holda', 'snb1-stand-A video frame 11 held (13 copies): A, the far arm raised and pointing'),
                            ('held', 'rose_snb_held', 'snb-B cut-out and snb-Bopen cut-out (mouth closed, mouth open; two pictures for the lip sync)')):
        bake(out, part, cid, stand, what)
