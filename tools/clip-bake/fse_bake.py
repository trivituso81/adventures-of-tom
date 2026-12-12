#!/usr/bin/env python3
"""tools/clip-bake/fse_bake.py (fsekf3, card c-fsekf3, 2026-12-11): bake Grace's Five-Six-Seven-Eight! (fse, live id five_six_seven_eight, Stage Performer Skill 1, 5.0 s) from the four H3 Max bridges Tom passed.
Source: art/raw/keyframes/grace-stage-performer/bridges/fse<n>-<from>-<to>.mp4 (the trimmed clip) and -matte.webm (Bria v3 cut-out of that trim), repaired and keyed by studio_matte.py.
Picks (Tom 12-11 10:40; frames count from 0 at 24 a second; the trim is already cut to his ranges):
  stand   fse1 0 to 10   (standing to A, the arms swing up and the hands meet)
  clap    fse2 0 to 5    (one clap, A to B; the engine plays it forward and back five times)
  clapo   the same six pictures with the open mouth of fse-Bopen pasted on (tools/clip-bake/mouthpaste.py): the mouth swap for the count words
  holdb   fse2 picture 5 held 3 times, holdbo the same with the open mouth
  kick    fse3 0 to 13   (B to C, the knee dip and the kick; the eyes pop open)
  kicko   (fsekf4) the same 14 pictures, the open mouth of fse-Bopen pasted on pictures 0 to 9 (10 to 13 already show the kick's own open grin): EIGHT opens at 1.95 s
  holdc   fse3 picture 13 held 8 times (C, the leg out and the mouth open)
  land    fse4 0 to 14   (C to standing, the leg comes down, the settled picture is the last)
  holdi   fse4 picture 14 held 5 times (standing, settled)
No stills were cut out: every hold is a picture of its bridge.
Usage (repo root): python3 -I tools/clip-bake/fse_bake.py <work dir>"""
import sys, os, subprocess, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
from mouthpaste import paste_mouth
BR = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-stage-performer', 'bridges')
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-stage-performer')
TAG = 'fsekf3'; MAG = np.array([255, 0, 255])   # fsekf4: a clip added later is baked alone with `--only <part> --tag <tag>`, so the nine fsekf3 clips are not rebaked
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
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'grace', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/fse_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    args = [a for a in sys.argv[1:]]; only = None
    if '--only' in args: i = args.index('--only'); only = args[i + 1]; del args[i:i + 2]
    if '--tag' in args: i = args.index('--tag'); TAG = args[i + 1]; del args[i:i + 2]
    work = os.path.abspath(args[0]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'fse')
    d1, d2, d3, d4 = (decode(work, n) for n in ('fse1-stand-A', 'fse2-A-B', 'fse3-B-C', 'fse4-C-stand'))
    fr = lambda d, i: biggest(load(f'{d}/k{i + 1:04d}.png'))
    Bo, Bc = os.path.join(KF, 'fse-Bopen.png'), os.path.join(KF, 'fse-B.png')
    mo = lambda f: paste_mouth(f, Bo, Bc)[0]
    stand = [fr(d1, i) for i in range(11)]; clap = [fr(d2, i) for i in range(6)]; kick = [fr(d3, i) for i in range(14)]; land = [fr(d4, i) for i in range(15)]
    if only == 'kicko':
        put(out, 'stand', stand); put(out, 'kicko', [mo(f) if i < 10 else f for i, f in enumerate(kick)])
        bake(out, 'kicko', 'grace_fse_kicko', f'{out}/stand/k%04d.png:0', 'fse3 video frames 0 to 13 with the open mouth of fse-Bopen pasted on pictures 0 to 9 (EIGHT opens at 1.95 s)'); sys.exit(0)
    put(out, 'stand', stand); put(out, 'clap', clap); put(out, 'clapo', [mo(f) for f in clap])
    put(out, 'holdb', [clap[5]] * 3); put(out, 'holdbo', [mo(clap[5])] * 3)
    put(out, 'kick', kick); put(out, 'holdc', [kick[13]] * 8)
    put(out, 'land', land); put(out, 'holdi', [land[14]] * 5)
    st = f'{out}/stand/k%04d.png:0'
    for part, cid, what in (('stand', 'grace_fse_stand', 'fse1 video frames 0 to 10: standing, the arms swing up and the hands meet (A)'),
                            ('clap', 'grace_fse_clap', 'fse2 video frames 0 to 5: one clap, A to B, mouth closed'),
                            ('clapo', 'grace_fse_clapo', 'fse2 video frames 0 to 5 with the open mouth of fse-Bopen pasted on (the count-word mouth swap)'),
                            ('holdb', 'grace_fse_holdb', 'fse2 video frame 5 held (3 copies): B, hands together'),
                            ('holdbo', 'grace_fse_holdbo', 'fse2 video frame 5 held (3 copies) with the open mouth'),
                            ('kick', 'grace_fse_kick', 'fse3 video frames 0 to 13: B to C, the knee dip and the kick'),
                            ('holdc', 'grace_fse_holdc', 'fse3 video frame 13 held (8 copies): C, the leg out, arms wide'),
                            ('land', 'grace_fse_land', 'fse4 video frames 0 to 14: C to standing, the leg comes down'),
                            ('holdi', 'grace_fse_holdi', 'fse4 video frame 14 held (5 copies): standing, settled')):
        bake(out, part, cid, st, what)
