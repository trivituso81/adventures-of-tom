#!/usr/bin/env python3
"""tools/clip-bake/hip_bake.py (hipkf3, card c-hipkf3, 2026-12-11): bake Grace's Hip-Hop Isolation Pop (hip, live id hip_hop_isolation_pop, Stage Performer Skill 2, 5.0 s) from the four H3 Max bridges Tom passed
(bridge 2 is the t2 pass). Pattern: tools/clip-bake/fse_bake.py.
Source: art/raw/keyframes/grace-stage-performer/bridges/hip<n>-<from>-<to>.mp4 (the free trim) and -matte.webm (Bria v3 cut-out of that trim), repaired and keyed by studio_matte.py.
Trims (frames of the raw t1/t2 clips, counted from 0 at 24 a second): hip1 3 to 13 (11 pictures), hip2 (t2) 1 to 19 (19), hip3 0 to 19 (20), hip4 3 to 17 (15).
Picks (picture numbers inside each trim, from 0):
  lead    hip1 0 held       (standing, the 0.2 s before the pop)
  stand   hip1 0 to 10      (standing to A, the chest pops and the fists settle at hip height)
  holda   hip1 10 held      (A, mouth open: "Pop!" lands at 0.6 s)
  wave    hip2 0 to 18      (A to B, the arms sweep out to shoulder height)
  holdb   hip2 18 held      (B, arms out, mouth open)
  stomp   hip3 0 to 9       (B to the landing: the far knee lifts, she hops)
  settle  hip3 10 to 19     (the far foot lands on picture 10 = original frame 10, the first picture of this part, so the part boundary is the beat at 2.2 s and the hit stop falls inside a part; the far arm points ahead, the bangle hand goes to the hip; static from original frame 19)
  settleo the same nine pictures with the open mouth of hip-Copen pasted on where the match is good (the STOMP! mouth)
  holdc   hip3 19 held      (C: far arm pointing ahead, bangle hand on the hip)
  holdco  the same picture with the open mouth of hip-Copen pasted on
  land    hip4 0 to 14      (C to standing)
  holdi   hip4 14 held      (standing, settled)
No stills were cut out: every hold is a picture of its bridge.
Usage (repo root): python3 -I tools/clip-bake/hip_bake.py <work dir>"""
import sys, os, subprocess, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
from mouthpaste import paste_mouth
BR = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-stage-performer', 'bridges')
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-stage-performer')
TAG = 'hipkf3'; MAG = np.array([255, 0, 255])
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
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/hip_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

COPEN_MIN = 0.9   # match score under which a frame keeps its own mouth

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'hip')
    d1, d2, d3, d4 = (decode(work, n) for n in ('hip1-stand-A', 'hip2-A-B', 'hip3-B-C', 'hip4-C-stand'))
    fr = lambda d, i: biggest(load(f'{d}/k{i + 1:04d}.png'))
    Co, Cc = os.path.join(KF, 'hip-Copen.png'), os.path.join(KF, 'hip-C.png')
    stand = [fr(d1, i) for i in range(11)]; wave = [fr(d2, i) for i in range(19)]; b3 = [fr(d3, i) for i in range(20)]; land = [fr(d4, i) for i in range(15)]
    stomp = b3[0:10]; settle = b3[10:20]
    so, scores = [], []
    for f in settle:
        g, sc, mv = paste_mouth(f, Co, Cc); scores.append(round(float(mv), 3)); so.append(g if mv >= COPEN_MIN else f)
    print('settleo mouth match scores', scores)
    put(out, 'lead', [stand[0]] * 3); put(out, 'stand', stand); put(out, 'holda', [stand[10]] * 3)
    put(out, 'wave', wave); put(out, 'holdb', [wave[18]] * 3)
    put(out, 'stomp', stomp); put(out, 'settle', settle); put(out, 'settleo', so); put(out, 'holdc', [b3[19]] * 8); put(out, 'holdco', [so[9]] * 8)
    put(out, 'land', land); put(out, 'holdi', [land[14]] * 8)
    st = f'{out}/stand/k%04d.png:0'
    for part, cid, what in (('lead', 'grace_hip_lead', 'hip1 trim picture 0 held (3 copies): standing, before the pop'),
                            ('stand', 'grace_hip_stand', 'hip1 video frames 3 to 13: standing to A, the chest pops'),
                            ('holda', 'grace_hip_holda', 'hip1 video frame 13 held (3 copies): A, mouth open'),
                            ('wave', 'grace_hip_wave', 'hip2 (t2) video frames 1 to 19: A to B, the arms sweep out'),
                            ('holdb', 'grace_hip_holdb', 'hip2 (t2) video frame 19 held (3 copies): B, arms out'),
                            ('stomp', 'grace_hip_stomp', 'hip3 video frames 0 to 9: B to the landing, the far knee lifts and the foot comes down'),
                            ('settle', 'grace_hip_settle', 'hip3 video frames 10 to 19: the landing (the far foot lands on 10), the far arm points ahead, the bangle hand to the hip'),
                            ('settleo', 'grace_hip_settleo', 'hip3 video frames 10 to 19 with the open mouth of hip-Copen pasted on where the match is good (the STOMP! mouth)'),
                            ('holdc', 'grace_hip_holdc', 'hip3 video frame 19 held (8 copies): C, far arm pointing, bangle hand on the hip'),
                            ('holdco', 'grace_hip_holdco', 'hip3 video frame 19 held (8 copies) with the open mouth of hip-Copen pasted on (STOMP!, match 0.976)'),
                            ('land', 'grace_hip_land', 'hip4 video frames 3 to 17: C to standing'),
                            ('holdi', 'grace_hip_holdi', 'hip4 video frame 17 held (8 copies): standing, settled')):
        bake(out, part, cid, st, what)
