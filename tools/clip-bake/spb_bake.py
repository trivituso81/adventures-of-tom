#!/usr/bin/env python3
"""tools/clip-bake/spb_bake.py (kfspb3, card c-polishloop7, 2026-12-10): bake Tom's Sheet-Pan Bribe body clips from Tom's own keyframe bridges.
Source: art/raw/keyframes/star-baker/bridges/spb<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips of Tom's keyframes, Bria cut-outs; the matte
repair and the magenta key are tools/clip-bake/studio_matte.py). Every clip is cut with --key exact and --stand from the move's first clip, frame 0 (gg_bake.py's helpers).
Frame picks (measured on the cut-outs; frames count from 0; Tom 12-10 16:21 and 17:05 gave the trims):
  panout  spb1-idle-A 0 to 14   (the pan comes up to his chest, held from about 11; the static tail after 14 is cut)
  launch  spb2a-A-A2 0 to 14    (the thrust; the roll lifts off at frame 9 and is out of the left edge by frame 14, so the video draws it to the edge and the game takes over; the static tail 15 to 21 is cut)
  toss    spb2b-A2-B 0 to 14    (the pan swings up over his head, leaves the right edge at frame 13 and is gone at 14, his far hand beside his mouth; the tail 15 to 21 is cut)
  hold    spb2b-A2-B frame 21 (B, mouth closed) and the same frame with spb-Bopen's mouth pasted (two pictures for the lip sync)
  stand   spb3-B-idle 0 to 14   (the arms come down and he straightens; the static tail after 14 is cut)
Where the video shuts his eyes (measured, eyepaste.eyes_open under .9) the open eyes of spb-A (before frame 10 of the slide) or spb-B (after) are pasted, so no frame has shut or half-shut eyes (Tom's eye rule).
Usage (repo root): python3 -I tools/clip-bake/spb_bake.py <work dir> [--measure]    (writes art/clips/tom_spb_*.webp and data/clips/tom_spb_*.js)"""
import sys, os, glob
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import gg_bake as G, mouthpaste, eyepaste
MAG = G.MAG
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'star-baker'); G.BR = os.path.join(KF, 'bridges'); G.KF = KF; G.TAG = 'kfspb5'
load = G.load


def fix_eyes(f, K):
    found = eyepaste.find_face(f, K)
    if eyepaste.eyes_open(f, K, found) >= .9: return f, False
    return eyepaste.paste_eyes(f, K, found)[0], True

def run(work):
    d1, d2a, d2b, d3 = (G.decode(work, n) for n in ('spb1-idle-A', 'spb2a-A-A2', 'spb2b-A2-B', 'spb3-B-idle')); out = os.path.join(work, 'spb'); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    A, A2, B, S = load(f'{KF}/spb-A.png'), load(f'{KF}/spb-A2.png'), load(f'{KF}/spb-B.png'), load(f'{KF}/sb-idle.png')
    fixed = []
    def eyes(f, K, tag):
        g, did = fix_eyes(f, K)
        if did: fixed.append(tag)
        return g
    panout = [eyes(fr(d1, i), A, 'panout %d' % i) for i in range(0, 15)]
    launch = [eyes(fr(d2a, i), A if i <= 9 else A2, 'launch %d' % i) for i in range(0, 15)]
    toss = [eyes(fr(d2b, i), A2 if i <= 7 else B, 'toss %d' % i) for i in range(0, 15)]
    closed = fr(d2b, 21); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/spb-Bopen.png', f'{KF}/spb-B.png'); print('spb hold: face at scale %.3f, score %.3f' % (s, mv))
    stand = [eyes(fr(d3, i), S, 'stand %d' % i) for i in range(0, 15)]
    print('eyes pasted on', len(fixed), 'frames:', ', '.join(fixed))
    G.put(out, 'panout', panout); G.put(out, 'launch', launch); G.put(out, 'toss', toss); G.put(out, 'hold', [closed, op]); G.put(out, 'stand', stand)
    st = f'{out}/panout/k%04d.png:0'
    for part, cid, what in (('panout', 'tom_spb_panout', 'spb1-idle-A video frames 0 to 14: the pan comes out to his chest (held from about 11); the static tail is cut'),
                            ('launch', 'tom_spb_launch', 'spb2a-A-A2 video frames 0 to 14: he thrusts the pan forward and the roll leaves it out of the frame (its last piece is gone at frame 14); the static tail is cut'),
                            ('toss', 'tom_spb_toss', 'spb2b-A2-B video frames 0 to 14: the empty pan swings up over his head and out of the frame (gone at frame 14), his far hand goes beside his mouth; the static tail is cut'),
                            ('hold', 'tom_spb_hold', 'spb2b-A2-B last frame (B, mouth closed) and spb-Bopen\'s mouth pasted (two pictures for the lip sync)'),
                            ('stand', 'tom_spb_stand', 'spb3-B-idle video frames 0 to 14: the arms come down and he straightens to the standing pose; the static tail is cut')):
        G.bake(out, part, cid, st, 'kfspb5: %s (tools/clip-bake/spb_bake.py; Tom\'s keyframes, Bria cut-outs)' % what)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); run(work)
