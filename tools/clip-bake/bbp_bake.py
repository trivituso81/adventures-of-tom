#!/usr/bin/env python3
"""tools/clip-bake/bbp_bake.py (gracekf1c, card c-gracekf1, 2026-12-10): bake Grace's Bao-Bun Squishy Pop (bbp, live id soup_dumpling_squeeze) body clips
from Tom's own keyframe bridges (sibling of hdb_bake.py and spb_bake.py).
Source: art/raw/keyframes/grace-squishy-collector/bridges/bbp<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips of Tom's keyframes,
Bria cut-outs; studio_matte.py repairs and keys them). Every clip is cut with --key exact, Grace's 90 figure rows, and --stand from the first clip, frame 0.
Frame picks (measured on the cut-outs: outline overlap with the picture the clip ends on; frames count from 0):
  lift     bbp1-idle-A 0 to 10    (the bun comes up from her waist and is cupped at her chest; .998 at 10, the still tail is cut)
  squeeze  bbp2-A-B 3 to 13       (the palms press the bun flat; frames 0 to 2 are a near-still of A, the still tail after 13 is cut)
  fling    bbp3-B-C 0 to 19       (the far hand swings the bun down and up and opens at shoulder height; .994 at 19). The bun is a loose
                                  piece from frame 15 (the frame her hand opens) on: from frame 15 every loose piece that lies wholly outside her bbp-C outline is cleared, and
                                  the script asserts every cleared pixel lies outside her bbp-C outline (the clip's last picture, grown 6 px). The game draws
                                  the bun from there (grace/bbp_bun).
  held     bbp3-B-C frame 21 (C, mouth closed) and the same frame with bbp-Copen's mouth pasted (two pictures for the lip sync)
  lower    bbp4-C-idle 0 to 14    (the far arm comes down and she stands; .991 at 15, the still tail is cut)
Eyes: the video's own blinks are kept (PASTE_EYES False; eyepaste doubled her lashes, see the note at PASTE_EYES).
The bun (grace/bbp_bun) is bbp-prop-bun.png on its flat grey, keyed by bake_stage.py (--bg flatkey).
Usage (repo root): python3 -I tools/clip-bake/bbp_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import mouthpaste, eyepaste
# Grace's boxes in her 720 x 1280 keyframes (eyepaste's defaults are Tom's, from kc-A): face template (forehead, nose, cheeks), brows-and-eyes patch, iris rows
eyepaste.FACE = (262, 380, 420, 560); eyepaste.EYE = (268, 452, 418, 528); eyepaste.IRIS_Y = (484, 524)
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-squishy-collector'); BR = os.path.join(KF, 'bridges')
IDLE = os.path.join(ROOT, 'art', 'raw', 'stage', 'studio-grace-idle-grey.png')
PASTE_EYES = False   # gracekf1c: off. On Grace the paste doubled the lashes (lift 6 to 8, squeeze 6, fling 13, 14) and missed blinks (fling 15, lower 5, 9) with Tom's boxes and with hers; two misses, stop-loss: her own blinks are kept
TAG = 'gracekf1c'; MAG = np.array([255, 0, 255]); RELEASE = 15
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
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/bbp_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

def fig(a): return ~np.all(a == MAG, axis=2)

def only_grace(a, outline):
    """Keep Grace's own piece; clear the loose bun. Returns the new frame and how many pixels were cleared (all must be outside her bbp-C outline)."""
    f = fig(a); lab, n = ndi.label(f)
    if n <= 1: return a, 0
    keep = 1 + int(np.argmax(ndi.sum(f, lab, range(1, n + 1)))); gone = np.zeros_like(f)
    for k in range(1, n + 1):   # a loose piece is cleared only when it lies wholly outside her outline (a matte speck inside it stays)
        g = lab == k
        if k != keep and not (g & outline).any(): gone |= g
    assert not (gone & outline).any(), 'a cleared pixel is inside her bbp-C outline'
    b = a.copy(); b[gone] = MAG; return b, int(gone.sum())

fixed = []
def eyes(f, K, tag):
    if not PASTE_EYES: return f
    found = eyepaste.find_face(f, K)
    if eyepaste.eyes_open(f, K, found) >= .9: return f
    fixed.append(tag); return eyepaste.paste_eyes(f, K, found)[0]

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'bbp')
    d1, d2, d3, d4 = (decode(work, n) for n in ('bbp1-idle-A', 'bbp2-A-B', 'bbp3-B-C', 'bbp4-C-idle')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    A, B, C, S = load(f'{KF}/bbp-A.png'), load(f'{KF}/bbp-B.png'), load(f'{KF}/bbp-C.png'), load(IDLE)
    lift = [eyes(fr(d1, i), A, 'lift %d' % i) for i in range(0, 11)]
    squeeze = [eyes(fr(d2, i), B, 'squeeze %d' % i) for i in range(3, 14)]
    outline = ndi.binary_dilation(fig(fr(d3, 21)), iterations=6); fling = []; cleared = []
    for i in range(0, 20):
        f = fr(d3, i)
        if i >= RELEASE: f, c = only_grace(f, outline); cleared.append((i, c))
        fling.append(eyes(f, B if i < 10 else C, 'fling %d' % i))
    print('bun cleared (frame, pixels):', cleared)
    closed = fr(d3, 21); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/bbp-Copen.png', f'{KF}/bbp-C.png'); print('bbp held: face at scale %.3f, score %.3f' % (s, mv))
    lower = [eyes(fr(d4, i), S, 'lower %d' % i) for i in range(0, 15)]
    print('eyes pasted on', len(fixed), 'frames:', ', '.join(fixed))
    put(out, 'lift', lift); put(out, 'squeeze', squeeze); put(out, 'fling', fling); put(out, 'held', [closed, op]); put(out, 'lower', lower)
    stand = f'{out}/lift/k%04d.png:0'
    for part, cid, what in (('lift', 'grace_bbp_lift', 'bbp1-idle-A video frames 0 to 10: the bao-bun squishy comes up from her waist and is cupped at her chest (A); the still tail is cut'),
                            ('squeeze', 'grace_bbp_squeeze', 'bbp2-A-B video frames 3 to 13: both palms press the squishy flat (B); played forward, back, forward for two squeezes'),
                            ('fling', 'grace_bbp_fling', 'bbp3-B-C video frames 0 to 19: the far hand flings the squishy underhand and opens at shoulder height (C); the loose bun cleared from frame 15'),
                            ('held', 'grace_bbp_held', "bbp3-B-C frame 21 (C, mouth closed) and bbp-Copen's mouth pasted (two pictures for the lip sync)"),
                            ('lower', 'grace_bbp_lower', 'bbp4-C-idle video frames 0 to 14: the far arm comes down and she stands; the still tail is cut')):
        bake(out, part, cid, stand, what)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), f'{KF}/bbp-prop-bun.png', 'grace/bbp_bun', '--kind', 'prop', '--bg', 'flatkey', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)
