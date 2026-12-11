#!/usr/bin/env python3
"""tools/clip-bake/spb_bake.py (kfspb3, card c-polishloop7, 2026-12-10): bake Tom's Sheet-Pan Bribe body clips from Tom's own keyframe bridges.
Source: art/raw/keyframes/star-baker/bridges/spb<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips of Tom's keyframes, Bria cut-outs; the matte
repair and the magenta key are tools/clip-bake/studio_matte.py). Every clip is cut with --key exact and --stand from the move's first clip, frame 0 (gg_bake.py's helpers).
Frame picks (measured on the cut-outs; frames count from 0; Tom 12-10 16:21 gave the trims):
  panout  spb1-idle-A 0 to 14   (the pan comes up to his chest, held from about 11; the static tail after 14 is cut; 15 pictures played in 0.6 s)
  slide   spb2-A-B 0 to 21      (the dip and the push; the pan leaves his hands at frame 12 (the first picture where it is a separate piece): the pan is erased from the clip from frame 12 on and the game draws it from there;
                                 none is cut, because the first pictures move the wide pan fast and any cut from A would jump (outline overlap with A falls to .64 at frame 5); the move plays it at 1.667x so the release lands 0.3 s in)
  hold    spb2-A-B frame 21 (B, mouth closed) and the same frame with spb-Bopen's mouth pasted (two pictures for the lip sync; his far hand beside his mouth)
  stand   spb3-B-idle 0 to 14   (the arms come down and he straightens; the static tail after 14 is cut; 15 pictures played in 0.8 s)
Where the video shuts his eyes (measured, eyepaste.eyes_open under .9) the open eyes of spb-A (before frame 10 of the slide) or spb-B (after) are pasted, so no frame has shut or half-shut eyes (Tom's eye rule).
Usage (repo root): python3 -I tools/clip-bake/spb_bake.py <work dir> [--measure]    (writes art/clips/tom_spb_*.webp and data/clips/tom_spb_*.js; --measure only prints where the pan is)"""
import sys, os, glob
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
import gg_bake as G, mouthpaste, eyepaste
MAG = G.MAG
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'star-baker'); G.BR = os.path.join(KF, 'bridges'); G.KF = KF; G.TAG = 'kfspb3'
load = G.load
RELEASE = 12   # slide-bridge frame where his hands open and the pan is the game's

def pan_out(a):
    """The clip's pan erased from a frame where it is loose or just leaving his hands: the figure kept, the pan (the part that is not him) dropped."""
    fig = ~np.all(a == MAG, axis=2)
    core = ndi.binary_erosion(fig, iterations=5)
    lab, n = ndi.label(core)
    if n > 1: core = lab == (1 + int(np.argmax(ndi.sum(core, lab, range(1, n + 1)))))
    body = ndi.binary_dilation(core, iterations=6) & fig
    lab, n = ndi.label(body)
    if n > 1: body = lab == (1 + int(np.argmax(ndi.sum(body, lab, range(1, n + 1)))))
    b = a.copy(); b[~body] = MAG; return b

def fix_eyes(f, K):
    found = eyepaste.find_face(f, K)
    if eyepaste.eyes_open(f, K, found) >= .9: return f, False
    return eyepaste.paste_eyes(f, K, found)[0], True

def run(work):
    d1, d2, d3 = (G.decode(work, n) for n in ('spb1-idle-A', 'spb2-A-B', 'spb3-B-idle')); out = os.path.join(work, 'spb'); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    A, B, S = load(f'{KF}/spb-A.png'), load(f'{KF}/spb-B.png'), load(f'{KF}/sb-idle.png')
    fixed = []
    def eyes(f, K, tag):
        g, did = fix_eyes(f, K)
        if did: fixed.append(tag)
        return g
    panout = [eyes(fr(d1, i), A, 'panout %d' % i) for i in range(0, 15)]
    slide = []
    for i in range(0, 22):
        f = fr(d2, i)
        if i <= 14: f = eyes(f, A if i <= 9 else B, 'slide %d' % i)
        if i >= RELEASE: f = pan_out(f)
        slide.append(f)
    closed = fr(d2, 21); op, s, mv = mouthpaste.paste_mouth(closed, f'{KF}/spb-Bopen.png', f'{KF}/spb-B.png'); print('spb hold: face at scale %.3f, score %.3f' % (s, mv))
    stand = [eyes(fr(d3, i), S, 'stand %d' % i) for i in range(0, 15)]
    print('eyes pasted on', len(fixed), 'frames:', ', '.join(fixed))
    G.put(out, 'panout', panout); G.put(out, 'slide', slide); G.put(out, 'hold', [closed, op]); G.put(out, 'stand', stand)
    st = f'{out}/panout/k%04d.png:0'
    for part, cid, what in (('panout', 'tom_spb_panout', 'spb1-idle-A video frames 0 to 14: the pan comes out to his chest (held from about 11); the static tail is cut'),
                            ('slide', 'tom_spb_slide', 'spb2-A-B video frames 0 to 21: the dip and the push; the pan leaves his hands at video frame 12 (picture 7) and the clip\'s pan is erased from there, the game draws it'),
                            ('hold', 'tom_spb_hold', 'spb2-A-B last frame (B, mouth closed) and spb-Bopen\'s mouth pasted (two pictures for the lip sync)'),
                            ('stand', 'tom_spb_stand', 'spb3-B-idle video frames 0 to 14: the arms come down and he straightens to the standing pose; the static tail is cut')):
        G.bake(out, part, cid, st, 'kfspb3: %s (tools/clip-bake/spb_bake.py; Tom\'s keyframes, Bria cut-outs)' % what)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); run(work)
