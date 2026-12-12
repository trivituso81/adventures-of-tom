#!/usr/bin/env python3
"""tools/clip-bake/srb_bake.py (srbkf3, card c-srbkf3, 2026-12-11): bake Grace's Showstopper Ringmaster Belt (srb, live id showstopper_ringmaster_belt, Stage Performer Skill 3, 7.0 s) body clips from
Tom's keyframe bridges (sibling of ovs_bake.py and fse_bake.py). Source: art/raw/keyframes/grace-stage-performer/bridges/srb<n>-<from>-<to>-<a>-<b>.mp4 and -matte.webm. They are TRIMS of the three
raw H3 Max bridges (srbkf2: art/raw/clips/srb-bridge*-t1.mp4), cut for free so Bria billed only the kept seconds (fsekf3 precedent); Bria v3 cut-outs, repaired and keyed by studio_matte.py.
The whole 768 x 1344 frame is kept (rule: the model scales the 720 x 1280 picture to 768 wide and crops 10 rows top and bottom, so feet stay on row 1095 when mapped back).
  intro  srb1-stand-A  pictures 0 to 14 (15)   standing to A, the brush appears and the arm sweeps out (0.0 to 0.6 s, 1.0417x)
  holda  A held: the last picture of bridge 1 (mouth closed) and an open-mouth copy pasted from Tom's srb-Aopen.png / srb-A.png (mouthpaste.py), two stills for the lip sync (0.6 to 2.8 s)
  turn   srb2-A-B      pictures 0 to 11 (12)   A to B, the fling, the mouth opens (2.8 to 3.3 s, 1.0x)
  holdb  B held: the last picture of bridge 2 (mouth open, belting) x14, played at 0.2535x (3.3 to 5.6 s)
  lower  srb3-B-stand  source pictures 13 to 38 (26; the first 13 of the raw bridge, a 0.54 s hold of B, are dropped) plus the last picture x8 (34): B to standing, the brush goes behind her hip (5.6 to 7.0 s, 1.0121x)
The spotlight (grace/srb_spot) is Tom's soft-faded srb-prop-spotlight.png turned into a light: a copy whose alpha is the cone's brightness over the flat #808080 and whose colour is the light itself, so
the game's additive blend adds exactly the cone and the soft edge survives (the original is never changed).
Usage (repo root): python3 -I tools/clip-bake/srb_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import mouthpaste
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-stage-performer'); BR = os.path.join(KF, 'bridges')
TAG = 'srbkf3'; MAG = np.array([255, 0, 255])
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
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'grace', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/srb_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

def light(src, dst, floor=0.16, k=0.55):
    """The soft spotlight as an additive light: alpha = the cone's brightness over the flat grey, colour = the light itself, so colour x alpha is what the picture adds to #808080.
    The faintest 16 percent is taken off (the cone fades to nothing a little sooner, so the baked crop has no visible edge), and the light is 0.55 of the picture's (two cones, the monster's glow and the
    dim stack on a big monster; srbkf3: at full strength a light monster burned out to white and lost the cone)."""
    a = np.array(Image.open(src).convert('RGB')).astype(float); dev = np.clip(a - 128, 0, None); pk = dev.max()
    L = np.clip(dev - floor * pk, 0, None) / (1 - floor) * k; mx = L.max(2); al = mx / mx.max()
    col = np.where(al[..., None] > 1 / 255, L / np.maximum(al[..., None], 1e-6), 0).clip(0, 255)
    out = np.dstack([col, al * 255]).round().astype(np.uint8); Image.fromarray(out, 'RGBA').save(dst)
    print('spotlight light copy: max alpha %.0f, alpha>40 px %d, peak light %.0f' % (out[..., 3].max(), (out[..., 3] > 40).sum(), (L.max(2)).max()))

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'srb')
    d1, d2, d3 = (decode(work, n) for n in ('srb1-stand-A-0-14', 'srb2-A-B-0-11', 'srb3-B-stand-13-38'))
    fr = lambda d, n: [load(f'{d}/k{i + 1:04d}.png') for i in range(n)]
    intro, turn, lower = fr(d1, 15), fr(d2, 12), fr(d3, 26)
    A = intro[-1]; Aopen, s, mv = mouthpaste.paste_mouth(A, os.path.join(KF, 'srb-Aopen.png'), os.path.join(KF, 'srb-A.png'))
    print('mouth paste: scale %.3f, match %.3f, differing px %d' % (s, mv, (np.abs(Aopen.astype(int) - A.astype(int)).sum(2) > 0).sum()))
    put(out, 'intro', intro); put(out, 'holda', [A, Aopen]); put(out, 'turn', turn); put(out, 'holdb', [turn[-1]] * 14); put(out, 'lower', lower + [lower[-1]] * 8)
    stand = f'{out}/intro/k%04d.png:0'
    for part, cid, what in (('intro', 'grace_srb_intro', 'srb1-stand-A video frames 0 to 14: standing to A, the brush appears and the arm sweeps out'),
                            ('holda', 'grace_srb_holda', 'the last picture of srb1 (A, mouth closed) and its open-mouth copy from srb-Aopen.png (two pictures for the lip sync)'),
                            ('turn', 'grace_srb_turn', 'srb2-A-B video frames 0 to 11: A to B, the fling and the mouth opens'),
                            ('holdb', 'grace_srb_holdb', 'the last picture of srb2 (B, mouth open) x14, played at 0.2535x for 2.3 s: the belted note held'),
                            ('lower', 'grace_srb_lower', 'srb3-B-stand source frames 13 to 38 (the 0.54 s hold of B dropped) plus the standing picture x8: B to standing, the brush goes behind her hip')):
        bake(out, part, cid, stand, what)
    LIGHT = os.path.join(KF, 'srb-prop-spotlight-light.png'); light(os.path.join(KF, 'srb-prop-spotlight.png'), LIGHT)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), LIGHT, 'grace/srb_spot', '--kind', 'prop', '--bg', 'alpha', '--px', '640', '--tag', TAG], check=True, cwd=ROOT)
