#!/usr/bin/env python3
"""tools/clip-bake/lps_bake.py (deedeekf5, card c-deedeekf5, 2026-12-11): bake Deedee's "Little Pinch!" Syringe Poke (Registered Nut Basic, ledger id little_pinch_syringe_poke, 4.0 s) body clips from
Tom's locked bridge 2 (art/raw/clips/lps-bridge2-A-B-t1.mp4, the whole 22 pictures, A to B) with its Bria v3 matte (lps-bridge2-A-B-t1-matte.webm; studio_matte.py repairs and keys it) and the Bria cut-outs of
the stills (art/raw/keyframes/deedee-registered-nut/lps-A-cut.png, lps-B-cut.png, 720 x 1280, mapped into the clip frame: scaled to 768 wide, centre-cropped to 1344 high). Bridge 1 was dropped (Tom 12-11 18:55).
  poke    deedee_lps_poke    bridge 2, 22 pictures: lps-A to lps-B, the wide lunge and the thrust; played backward for the way back
  helda   deedee_lps_helda   lps-A and lps-Aopen (Aopen takes A's alpha, Tom 19:03: every pixel outside the mouth and jaw is A's), two pictures for the lip sync of the line
  holda   deedee_lps_holda   lps-A cut-out, two copies at 1 picture a second (A held with no line)
  heldb   deedee_lps_heldb   lps-B cut-out, two copies at 1 picture a second (B held)
The burst (lps-prop-pinch-cut.png) is a stage object baked by bake_stage.py in the wiring step.
Usage (repo root): python3 -I tools/clip-bake/lps_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'deedee-registered-nut'); CL = os.path.join(ROOT, 'art', 'raw', 'clips')
TAG = 'deedeekf5'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{CL}/{name}-matte.webm', f'{CL}/{name}.mp4', d], check=True)
    return d

def cut_frame(name):
    a = Image.open(f'{KF}/{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); a = np.array(a)
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what, fps=24):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'deedee', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', str(fps),
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/lps_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'lps')
    d2 = decode(work, 'lps-bridge2-A-B-t1'); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    n2 = len(glob.glob(d2 + '/k*.png')); assert n2 == 22, n2
    a, ma = cut_frame('lps-A'); b, mb = cut_frame('lps-B'); ao = np.array(Image.open(f'{KF}/lps-Aopen.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)))
    print('held: A alpha %d px; Aopen takes A alpha, so every pixel outside the mouth is A\'s' % ma.sum())
    put(out, 'poke', [fr(d2, i) for i in range(n2)])
    put(out, 'helda', [keyed(a, ma), keyed(ao, ma)]); put(out, 'holda', [keyed(a, ma)] * 2); put(out, 'heldb', [keyed(b, mb)] * 2)
    stand = f'{d2}/k0001.png:0'
    for part, cid, what in (('poke', 'deedee_lps_poke', 'lps-bridge2-A-B video pictures 1 to 22 (t1, Tom QA pass): lps-A to lps-B, the lunge and the thrust'),
                            ('helda', 'deedee_lps_helda', 'lps-A and lps-Aopen cut-outs (mouth closed, mouth open; two pictures for the lip sync of the line)'),
                            ('holda', 'deedee_lps_holda', 'lps-A cut-out (two copies, 1 picture a second): A held, no line'),
                            ('heldb', 'deedee_lps_heldb', 'lps-B cut-out (two copies, 1 picture a second): B held')):
        bake(out, part, cid, stand, what, 20 if part == 'heldb' else (1 if part == 'holda' else 24))
