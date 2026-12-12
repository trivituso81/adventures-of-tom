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
  Konami Code      hopon   kc1-S-A 0 to 25 (S to the one-foot balance A, reached by 24)
                   hop     kc2-A-A2 0 to 27 (one hop, A to A2, reached by 26; the move plays it forward and backward, the foot travels about 76 px in the 720 wide frame) and hop_talk: the same with kc-Aopen's mouth pasted
                   balance kc1-S-A frames 30 and 38 (the A hold, two pictures)
                   victory kc3-A-B 0 to 29 (the spring to the V, reached by 29; the pumps are a cut of it, frames 12 to 26)
                   lives   kc3-A-B frames 34 and 38 (the V hold, two pictures)
                   down    kc4-B-S 0 to 23 (the arms come down, the standing pose reached by 20)
Usage (repo root): python3 -I tools/clip-bake/gg_bake.py <work dir> [ct|cb|sg|cc|ho|kc|ho_talk|all]   (writes art/clips/tom_ct_*.webp, tom_cb_*.webp, tom_sg_*, tom_cc_*, tom_ho_*, tom_kc_* and their data/clips/*.js)"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import mouthpaste, eyepaste
MAG = np.array([255, 0, 255])
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'gamer-geek'); BR = os.path.join(KF, 'bridges')
TAG = 'kfclips1'
if len(sys.argv) > 2 and sys.argv[2] in ('sg', 'cc'): TAG = 'kfsgcc2'
if len(sys.argv) > 2 and sys.argv[2] == 'ho': TAG = 'kfhoh3'
if len(sys.argv) > 2 and sys.argv[2] == 'kc': TAG = 'kfkc2'
if len(sys.argv) > 2 and sys.argv[2] == 'ho_talk': TAG = 'animpace1d'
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

def sg(work):
    d1, d2, d3 = (decode(work, n) for n in ('sg1-S-A', 'sg2-A-B', 'sg3-B-S')); out = os.path.join(work, 'sg'); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    put(out, 'up', [fr(d1, i) for i in range(0, 31)])
    closed = fr(d1, 38); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/sg-Aopen.png', f'{KF}/sg-A.png'); print('sg read: face at scale %.3f, score %.3f' % (s, mv)); put(out, 'read', [closed, op])
    put(out, 'pivot', [fr(d2, i) for i in range(0, 19)])
    closed = fr(d2, 38); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/sg-Bopen.png', f'{KF}/sg-B.png'); print('sg this: face at scale %.3f, score %.3f' % (s, mv)); put(out, 'this', [closed, op])
    put(out, 'stow', [fr(d3, i) for i in range(0, 39)])
    stand = f'{out}/up/k%04d.png:0'
    for part, cid, what in (('up', 'tom_sg_up', 'sg1-S-A video frames 0 to 30: the guide comes up and snaps open (A reached by 28)'),
                            ('read', 'tom_sg_read', 'sg1-S-A last frame (A, mouth closed) and sg-Aopen\'s mouth pasted (two pictures for the lip sync)'),
                            ('pivot', 'tom_sg_pivot', 'sg2-A-B video frames 0 to 18, the active first half of the turn (B reached by 19; the rest of the clip is a hold)'),
                            ('this', 'tom_sg_this', 'sg2-A-B last frame (B, mouth closed) and sg-Bopen\'s mouth pasted (two pictures for the lip sync)'),
                            ('stow', 'tom_sg_stow', 'sg3-B-S video frames 0 to 38: the guide shuts and comes down')):
        bake(out, part, cid, stand, 'kfsgcc2: %s (tools/clip-bake/gg_bake.py; Tom\'s keyframes, Bria cut-outs)' % what)

def cc(work):
    d1, d2, d3, d4, d5 = (decode(work, n) for n in ('cc1-S-A', 'cc2-A-B', 'cc3-B-B2', 'cc4-B2-C', 'cc5-C-S')); out = os.path.join(work, 'cc'); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    put(out, 'in', [fr(d1, i) for i in range(0, 15)])
    closed = fr(d1, 38); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/cc-Aopen.png', f'{KF}/cc-A.png'); print('cc hype: face at scale %.3f, score %.3f' % (s, mv)); put(out, 'hype', [closed, op])
    put(out, 'drop', [fr(d2, i) for i in range(0, 13)])
    put(out, 'mash', [fr(d3, i) for i in range(0, 33)])
    put(out, 'pop', [fr(d4, i) for i in range(0, 27)])
    closed = fr(d4, 38); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/cc-Copen.png', f'{KF}/cc-C.png'); print('cc star: face at scale %.3f, score %.3f' % (s, mv)); put(out, 'star', [closed, op])
    put(out, 'out', [fr(d5, i) for i in range(0, 39)])
    stand = f'{out}/in/k%04d.png:0'
    for part, cid, what in (('in', 'tom_cc_in', 'cc1-S-A video frames 0 to 14: the controller comes up in both hands (A reached by 12)'),
                            ('hype', 'tom_cc_hype', 'cc1-S-A last frame (A, mouth closed) and cc-Aopen\'s mouth pasted (two pictures for the lip sync)'),
                            ('drop', 'tom_cc_drop', 'cc2-A-B video frames 0 to 12: the drop into the hunch (B reached by 12)'),
                            ('mash', 'tom_cc_mash', 'cc3-B-B2 video frames 0 to 32: thumbs mashing B to B2; the move plays it forward, back, forward'),
                            ('pop', 'tom_cc_pop', 'cc4-B2-C video frames 0 to 26: B2 up into the victory V (C reached by 22), behind the flash'),
                            ('star', 'tom_cc_star', 'cc4-B2-C last frame (C, mouth closed) and cc-Copen\'s mouth pasted (two pictures for the lip sync)'),
                            ('out', 'tom_cc_out', 'cc5-C-S video frames 0 to 38: the victory comes down to the standing pose')):
        bake(out, part, cid, stand, 'kfsgcc2: %s (tools/clip-bake/gg_bake.py; Tom\'s keyframes, Bria cut-outs)' % what)

def ho(work):
    d1, d2, d3 = (decode(work, n) for n in ('ho1-S-A', 'ho2-A-B', 'ho3-B-S')); out = os.path.join(work, 'ho'); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    put(out, 'in', [fr(d1, i) for i in range(0, 23)])
    closed = fr(d1, 38); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/ho-Aopen.png', f'{KF}/ho-A.png'); print('ho hold: face at scale %.3f, score %.3f' % (s, mv)); put(out, 'hold', [closed, op])
    put(out, 'slam', [fr(d2, i) for i in (0, 1, 15, 16, 17, 20, 22, 24, 26)])
    closed = fr(d2, 38); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/ho-Bopen.png', f'{KF}/ho-B.png'); print('ho guard: face at scale %.3f, score %.3f' % (s, mv)); put(out, 'guard', [closed, op])
    put(out, 'out', [fr(d3, i) for i in range(0, 39)])
    stand = f'{out}/in/k%04d.png:0'
    for part, cid, what in (('in', 'tom_ho_in', 'ho1-S-A video frames 0 to 22: the handheld comes up, the other hand goes up over START (A reached by 14, 0.997 at 22)'),
                            ('hold', 'tom_ho_hold', 'ho1-S-A last frame (A, mouth closed) and ho-Aopen\'s mouth pasted (two pictures for the lip sync)'),
                            ('slam', 'tom_ho_slam', 'ho2-A-B video frames 0, 1, 15, 16, 17, 20, 22, 24, 26: the hover, then the press on START and the lean into B. Frames 2 to 14 (the raised open palm, a wave) are cut: one sharp slam'),
                            ('guard', 'tom_ho_guard', 'ho2-A-B last frame (B, mouth closed) and ho-Bopen\'s mouth pasted (two pictures for the lip sync)'),
                            ('out', 'tom_ho_out', 'ho3-B-S video frames 0 to 38: the hand lifts off and the handheld comes down to his side')):
        bake(out, part, cid, stand, 'kfhoh3: %s (tools/clip-bake/gg_bake.py; Tom\'s keyframes, Bria cut-outs)' % what)
def ho_talk(work):
    """animpace1d (card c-animpace1, Tom's override O1 of 2026-12-11: the spoken line starts over active action, a static talking hold is at most 0.30 s). The pilot, on
    Hold On, It's Paused!: open-mouth copies of its two MOVING parts, so the line can be said while he moves (parts[].talk in the move file). Free: the same video frames as
    tom_ho_in and tom_ho_slam with a keyframe's open mouth pasted on each (mouthpaste.paste_mouth_locked: placed by the face, checked and corrected by the lips themselves).
      in_talk    ho1-S-A 0 to 22, ho-Aopen's mouth
      slam_talk  ho2-A-B 0, 1, 15, 16, 17, 20, 22, 24, 26: ho-Aopen's mouth where the face is still A's (0, 1), ho-Bopen's from the press on (the surer match is kept)
    Writes the measurements of every picture to claude/studio/animpace-pilot.json (tools/movebench/talkover_test.py holds them to at most 1 game pixel)."""
    import json
    d1, d2 = decode(work, 'ho1-S-A'), decode(work, 'ho2-A-B'); out = os.path.join(work, 'ho'); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    A = (f'{KF}/ho-Aopen.png', f'{KF}/ho-A.png'); B = (f'{KF}/ho-Bopen.png', f'{KF}/ho-B.png'); rep = {}
    put(out, 'in', [fr(d1, i) for i in range(0, 23)])   # the stand picture of every ho clip
    fig = ~np.all(fr(d1, 0) == MAG, axis=2); rows_ = np.where(fig.any(1))[0]; vh = int(rows_.max() - rows_.min() + 1)
    for part, cid, d, idx, pairs, what in (('in_talk', 'tom_ho_in_talk', d1, list(range(0, 23)), [A], 'ho1-S-A video frames 0 to 22 with ho-Aopen\'s mouth pasted on each (the talk copy of tom_ho_in)'),
                                           ('slam_talk', 'tom_ho_slam_talk', d2, [0, 1, 15, 16, 17, 20, 22, 24, 26], [A, B], 'ho2-A-B video frames 0, 1, 15, 16, 17, 20, 22, 24, 26 with ho-Aopen\'s or ho-Bopen\'s mouth pasted on each (the talk copy of tom_ho_slam)')):
        frames = []; rows = []
        for i in idx:
            op, info = mouthpaste.best_of(fr(d, i), pairs); info['frame'] = i; frames.append(op); rows.append(info)
            print('%s frame %2d: %s scale %.3f, face %.3f, lips %.3f, the two matches %.1f px apart, seam %.1f' % (part, i, info['open'], info['scale'], info['score'], info['lock'], info['err'], info['seam']))
        put(out, part, frames); rep[cid] = rows
        bake(out, part, cid, f'{out}/in/k%04d.png:0', 'animpace1d: %s (tools/clip-bake/gg_bake.py ho_talk; Tom\'s keyframes, Bria cut-outs)' % what)
    json.dump({'about': 'tools/clip-bake/gg_bake.py ho_talk (animpace1d): every picture of the two open-mouth copies of Hold On, It\'s Paused! err = video pixels between the face match and the lip match before the paste was moved onto the lips; the figure is video_figure_px tall in the video.',
               'video_figure_px': vh, 'clips': rep}, open(os.path.join(ROOT, 'claude', 'studio', 'animpace-pilot.json'), 'w'), indent=1); open(os.path.join(ROOT, 'claude', 'studio', 'animpace-pilot.json'), 'a').write('\n')

def kc(work):
    d1, d2, d3, d4 = (decode(work, n) for n in ('kc1-S-A', 'kc2-A-A2', 'kc3-A-B', 'kc4-B-S')); out = os.path.join(work, 'kc'); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    put(out, 'hopon', [fr(d1, i) for i in range(0, 26)])
    KA = load(f'{KF}/kc-A.png'); SHUT = set(range(2, 6)) | set(range(18, 24))   # hop frames where the video shuts the eyes (measured, eyepaste.eyes_open under .9); kc1's blink is kept as made
    hop = [eyepaste.paste_eyes(fr(d2, i), KA)[0] if i in SHUT else fr(d2, i) for i in range(0, 28)]
    put(out, 'hop', hop)
    talk, worst = [], 1
    for i in range(0, 28):
        o, s, mv = mouthpaste.paste_mouth(hop[i], f'{KF}/kc-Aopen.png', f'{KF}/kc-A.png'); worst = min(worst, mv); talk.append(o)
    print('kc hop_talk %d pictures, worst face match %.3f' % (len(talk), worst)); put(out, 'hop_talk', talk)
    put(out, 'balance', [fr(d1, 30), fr(d1, 38)])
    put(out, 'victory', [fr(d3, i) for i in range(0, 30)])
    put(out, 'lives', [fr(d3, 34), fr(d3, 38)])
    put(out, 'down', [fr(d4, i) for i in range(0, 24)])
    stand = f'{out}/hopon/k%04d.png:0'
    for part, cid, what in (('hopon', 'tom_kc_hopon', 'kc1-S-A video frames 0 to 25: the hop onto the pad, S to the one-foot balance A (reached by 24)'),
                            ('hop', 'tom_kc_hop', 'kc2-A-A2 video frames 0 to 27: one hop, A to A2 (reached by 26); the open eyes of kc-A pasted on frames 2 to 5 and 18 to 23 where the video shuts them; the move plays it forward and backward'),
                            ('hop_talk', 'tom_kc_hop_talk', 'the mouth-open copy of tom_kc_hop: kc-Aopen\'s mouth pasted on every frame, following the face'),
                            ('balance', 'tom_kc_balance', 'kc1-S-A frames 30 and 38 (the A hold, two pictures)'),
                            ('victory', 'tom_kc_victory', 'kc3-A-B video frames 0 to 29: the spring to the V (reached by 29)'),
                            ('lives', 'tom_kc_lives', 'kc3-A-B frames 34 and 38 (the V hold, two pictures)'),
                            ('down', 'tom_kc_down', 'kc4-B-S video frames 0 to 23: the arms come down to the standing pose (reached by 20)')):
        bake(out, part, cid, stand, 'kfkc2: %s (tools/clip-bake/gg_bake.py; Tom\'s keyframes, Bria cut-outs)' % what)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); which = sys.argv[2] if len(sys.argv) > 2 else 'all'
    os.makedirs(work, exist_ok=True)
    if which in ('ct', 'all'): ct(work)
    if which in ('cb', 'all'): cb(work)
    if which in ('sg', 'all'): sg(work)
    if which in ('cc', 'all'): cc(work)
    if which in ('ho', 'all'): ho(work)
    if which == 'ho_talk': ho_talk(work)
    if which in ('kc', 'all'): kc(work)
