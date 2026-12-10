#!/usr/bin/env python3
"""tools/clip-bake/gg_bake.py (kfclips1, card t-keyframes-tom, 2026-12-10): bake Tom's Controller Toss and Cartridge Blow body clips from Tom's own keyframe bridges.
Replaces ct_frames.py and cb_frames.py (their clips were cut from the old studio videos and are gone).
Source: art/raw/keyframes/gamer-geek/bridges/<bridge>.mp4 and <bridge>-matte.webm (H3 Max first-and-last-frame clips of Tom's keyframes, Bria cut-outs; the matte
repair and the magenta key are tools/clip-bake/studio_matte.py). Every clip is cut with --key exact and --stand from the move's first clip, frame 0, so a move is one
figure size in one place. A mouth-open copy is the closed frame with the open keyframe's mouth pasted where the two keyframes differ (mouthpaste.py, pixel-locked, rule E55).
Frame picks (measured on the cut-outs, outline overlap against the picture the next part starts on; frames count from 0):
  Controller Toss  windup  ct1-S-A 0 to 30 (S to the sword pull-back A, then held 7 frames; the pull-back is reached by frame 28, overlap .977 with A)
                   slip    ct2-A-B 3 to 17, then 22 to 24 (the swing; frames 0 to 2 repeat A. The controller is last whole in the hand at frame 17 = picture 14, the release. Frames 18 to 21
                           are the video's motion blur of it flying off (a dark smear over the arm and a black ghost of the controller): they are dropped, a cut hidden in the snap of the
                           throw, and the game draws the controller from the release. The arm is at full reach by 22, overlap .993 with B at 24.)
                   hold    ct2-A-B frame 38 (B, mouth closed) and the same frame with ct-Bopen's mouth pasted
                   settle  ct3-C-idle 3 to 24 (C, the arm comes down, the standing pose reached by 18 and held to 24) and settle_talk: the same with ct-Copen's mouth pasted
  Cartridge Blow   up      cb1-S-R 0 to 22 (to the cartridge at his chest, reached by 21)
                   blow    cb2-R-P 0 to 38 (as made; the move file cuts it into the blow and the puff)
                   lower   cb3-P-D 0 to 28 (to the squint under his chin, reached by 27)
                   cough   cb3-P-D frame 38 (D, mouth closed) and the same frame with cb-Dopen's mouth pasted
                   settle  cb4-D-S 0 to 24 (the cartridge comes down, reached by 21) and settle_talk: the same with cb-Dopen's mouth pasted
Usage (repo root): python3 -I tools/clip-bake/gg_bake.py <work dir> [ct|cb|all]   (writes art/clips/tom_ct_*.webp, tom_cb_*.webp and their data/clips/*.js)"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import mouthpaste
MAG = np.array([255, 0, 255])
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'gamer-geek'); BR = os.path.join(KF, 'bridges')
TAG = 'kfclips1'
load = lambda p: np.array(Image.open(p).convert('RGB'))

def figure_only(a):
    fig = ~np.all(a == MAG, axis=2); lab, n = ndi.label(fig)
    if n <= 1: return a
    keep = 1 + int(np.argmax(ndi.sum(fig, lab, range(1, n + 1)))); b = a.copy(); b[(lab != keep) & fig] = MAG; return b

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')
    return d

def bake(out, part, cid, stand, stamp):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'tom', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', stamp], check=True, cwd=ROOT)

def ct(work):
    d1, d2, d3 = decode(work, 'ct1-S-A'), decode(work, 'ct2-A-B'), decode(work, 'ct3-C-idle'); out = os.path.join(work, 'ct'); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    put(out, 'windup', [fr(d1, i) for i in range(0, 31)])
    put(out, 'slip', [fr(d2, i) if i <= 17 else figure_only(fr(d2, i)) for i in list(range(3, 18)) + [22, 23, 24]])
    closed = fr(d2, 38); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/ct-Bopen.png', f'{KF}/ct-B.png'); print('ct hold: face at scale %.3f, score %.3f' % (s, mv))
    put(out, 'hold', [closed, op])
    put(out, 'settle', [fr(d3, i) for i in range(3, 25)])
    talk, worst = [], 1
    for i in range(3, 25):
        o, s, mv = mouthpaste.paste_mouth(fr(d3, i), f'{KF}/ct-Copen.png', f'{KF}/ct-C.png'); worst = min(worst, mv); talk.append(o)
    print('ct settle_talk %d pictures, worst face match %.3f' % (len(talk), worst)); put(out, 'settle_talk', talk)
    stand = f'{out}/windup/k%04d.png:0'
    for part, cid, what in (('windup', 'tom_ct_windup', 'ct1-S-A video frames 0 to 30: S to the sword pull-back'),
                            ('slip', 'tom_ct_slip', 'ct2-A-B video frames 3 to 17 and 22 to 24, the swing; release at video frame 17 (picture 14); the blur of the flying controller (frames 18 to 21) cut out'),
                            ('hold', 'tom_ct_hold', 'ct2-A-B last frame (B, mouth closed) and ct-Bopen\'s mouth pasted (two pictures for the lip sync)'),
                            ('settle', 'tom_ct_settle', 'ct3-C-idle video frames 3 to 24, the empty arm comes down to the standing pose'),
                            ('settle_talk', 'tom_ct_settle_talk', 'the mouth-open copy of tom_ct_settle: ct-Copen\'s mouth pasted on every frame, following the face')):
        bake(out, part, cid, stand, 'kfclips1: %s (tools/clip-bake/gg_bake.py; Tom\'s keyframes, Bria cut-outs)' % what)

def cb(work):
    d1, d2, d3, d4 = (decode(work, n) for n in ('cb1-S-R', 'cb2-R-P', 'cb3-P-D', 'cb4-D-S')); out = os.path.join(work, 'cb'); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    put(out, 'up', [fr(d1, i) for i in range(0, 23)])
    put(out, 'blow', [fr(d2, i) for i in range(0, 39)])
    put(out, 'lower', [fr(d3, i) for i in range(0, 29)])
    closed = fr(d3, 38); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/cb-Dopen.png', f'{KF}/cb-D.png'); print('cb cough: face at scale %.3f, score %.3f' % (s, mv))
    put(out, 'cough', [closed, op])
    put(out, 'settle', [fr(d4, i) for i in range(0, 25)])
    talk, worst = [], 1
    for i in range(0, 25):
        o, s, mv = mouthpaste.paste_mouth(fr(d4, i), f'{KF}/cb-Dopen.png', f'{KF}/cb-D.png'); worst = min(worst, mv); talk.append(o)
    print('cb settle_talk %d pictures, worst face match %.3f' % (len(talk), worst)); put(out, 'settle_talk', talk)
    stand = f'{out}/up/k%04d.png:0'
    for part, cid, what in (('up', 'tom_cb_up', 'cb1-S-R video frames 0 to 22: the cartridge comes up to his chest'),
                            ('blow', 'tom_cb_blow', 'cb2-R-P video frames 0 to 38: the cartridge to his lips and one big blow'),
                            ('lower', 'tom_cb_lower', 'cb3-P-D video frames 0 to 28: cheeks deflate, the cartridge comes down under his chin, the squint'),
                            ('cough', 'tom_cb_cough', 'cb3-P-D last frame (D, mouth closed) and cb-Dopen\'s mouth pasted (two pictures for the lip sync)'),
                            ('settle', 'tom_cb_settle', 'cb4-D-S video frames 0 to 24: the cartridge comes down low'),
                            ('settle_talk', 'tom_cb_settle_talk', 'the mouth-open copy of tom_cb_settle: cb-Dopen\'s mouth pasted on every frame, following the face')):
        bake(out, part, cid, stand, 'kfclips1: %s (tools/clip-bake/gg_bake.py; Tom\'s keyframes, Bria cut-outs)' % what)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); which = sys.argv[2] if len(sys.argv) > 2 else 'all'
    os.makedirs(work, exist_ok=True)
    if which in ('ct', 'all'): ct(work)
    if which in ('cb', 'all'): cb(work)
