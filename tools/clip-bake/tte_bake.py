#!/usr/bin/env python3
"""tools/clip-bake/tte_bake.py (ttewire1, card c-ttewire1, 2026-12-11): bake Grace's Triple-Threat Encore Finale (tte, live id grand_jete_spotlight_finale, Stage Performer Capstone, 10.0 s after the 1.5 s banner) from Tom's keyframe bridges.
Source: art/raw/clips/tte-bridge{1..4}-norm.mov (Bria v3 cut-outs, 768x1344 raw H3 Max bridges normalized to 720x1280, feet row 1095; see claude/studio/tte-keyframes-prep.md and tte-bridges.json).
The pictures are decoded and keyed to exact #FF00FF (alpha 127 and under is magenta), the same convention as studio_matte.py's frames, so bake_clip.py --key exact cuts them.
Clips (ids, all owner grace; the stand is the first picture of bridge 1, gpf-idle):
  grace_tte_stand   gpf-idle held x19 (0.0 to 0.6 s, and 9.2 to 10.0 s)
  grace_tte1        bridge 1 gpf-idle to tte-A (22 pictures, 917 ms)
  grace_tte_holda   tte-A and tte-Aopen (mouth closed and open, two pictures for the lip sync; the prepped keyframes)
  grace_tte2        bridge 2 tte-A to tte-B (22 pictures, 917 ms; the leap, hit at its last picture)
  grace_tte_holdb   bridge 2 last picture (tte-B) x34 (4.2 to 5.6 s)
  grace_tte3        bridge 3 tte-B to tte-C (22 pictures, 917 ms; the retry clip)
  grace_tte_holdc   bridge 3 last picture (tte-C) x48 (6.4 to 8.4 s, roses and applause)
  grace_tte4        bridge 4 tte-C to standing (22 pictures, 917 ms)
Props (flat grey #808080 pictures, keyed by bake_stage.py --bg flatkey): tte-prop-curtain.png (grace/tte_curtain) and tte-prop-rose.png (grace/tte_rose).
The spotlight is reused, not baked again: grace/srb_spot (data/stage/grace-srb_spot.js).
Usage (repo root): python3 -I tools/clip-bake/tte_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
import cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-stage-performer')
NORM = os.path.join(ROOT, 'art', 'raw', 'clips')
TAG = 'gracefix1'
load = lambda p: np.array(Image.open(p).convert('RGB'))


def figure_mask(a):
    """The figure is coloured (hair, skin, leotard, shoes); the snapped #808080 background is not (tools/polish/tte_prep.py, copied here so the bake does not import the prep)."""
    ai = a.astype(int)
    chroma = ai.max(axis=2) - ai.min(axis=2)
    fg = ((chroma >= 22) | (np.abs(ai.mean(axis=2) - 120) > 45)).astype(np.uint8)
    return cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)) > 0


def key_still(path):
    """ttepolish3: a held keyframe on the flat #808080 is keyed to exact magenta outside the figure (with a 4 px margin), so no grey box is baked."""
    a = load(path); fig = figure_mask(a); keep = cv2.dilate(fig.astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
    grey = np.abs(a.astype(int) - 128).max(2) <= 10
    out = a.copy(); out[~keep] = [255, 0, 255]; out[keep & ~fig & grey] = [255, 0, 255]   # the margin keeps only the figure's own pixels
    return out


def decode_bridge(work, n):
    """Bridge n (1..4) as 22 pictures keyed to exact magenta where alpha is 127 or less."""
    d = os.path.join(work, f'tte-b{n}'); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    raw = os.path.join(work, f'tte-b{n}-raw'); shutil.rmtree(raw, ignore_errors=True); os.makedirs(raw)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{NORM}/tte-bridge{n}-norm.mov', '-pix_fmt', 'rgba', f'{raw}/r%04d.png'], check=True)
    frames = sorted(glob.glob(f'{raw}/r*.png'))
    for i, p in enumerate(frames):
        a = np.array(Image.open(p).convert('RGBA')); rgb = a[..., :3].copy(); rgb[a[..., 3] <= 127] = [255, 0, 255]
        Image.fromarray(rgb).save(f'{d}/k{i + 1:04d}.png')
    return d, len(frames)


def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames):
        Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')
    return d


def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'grace', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f'{TAG}: {what} (tools/clip-bake/tte_bake.py; Tom\'s keyframes, Bria cut-outs)'], check=True, cwd=ROOT)


def prop(src, key, px, what):
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), src, key, '--kind', 'prop', '--bg', 'flatkey', '--px', str(px), '--tag', TAG], check=True, cwd=ROOT)
    print('prop', key, what)


if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'tte')
    b = {}
    for n in range(1, 5):
        d, k = decode_bridge(work, n); assert k == 22, (n, k); b[n] = d
    fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    last = lambda d: fr(d, 21)
    stand = fr(b[1], 0)
    put(out, 'stand', [stand] * 19)
    put(out, 'b1', [fr(b[1], i) for i in range(22)])
    put(out, 'holda', [key_still(f'{KF}/tte-A.png'), key_still(f'{KF}/tte-Aopen.png')])
    put(out, 'b2', [fr(b[2], i) for i in range(22)])
    put(out, 'holdb', [last(b[2])] * 34)
    put(out, 'b3', [fr(b[3], i) for i in range(22)])
    put(out, 'holdc', [last(b[3])] * 48)
    put(out, 'b4', [fr(b[4], i) for i in range(22)])
    stand_ref = f'{out}/stand/k%04d.png:0'
    for part, cid, what in (('stand', 'grace_tte_stand', 'gpf-idle held (bridge 1 picture 0) x19: standing before the curtains and after the bow'),
                            ('b1', 'grace_tte1', 'bridge 1 tte1-stand-A pictures 0 to 21: standing to A'),
                            ('holda', 'grace_tte_holda', 'tte-A (mouth closed) and tte-Aopen (mouth open): the lip sync for And now... my FINALE!'),
                            ('b2', 'grace_tte2', 'bridge 2 tte2-A-B pictures 0 to 21: the leap onto the monster, hit on the last picture'),
                            ('holdb', 'grace_tte_holdb', 'bridge 2 last picture (tte-B) x34: the split-leap held'),
                            ('b3', 'grace_tte3', 'bridge 3 tte3-curtsy-C (retry) pictures 0 to 21: the curtsy onto tte-C'),
                            ('holdc', 'grace_tte_holdc', 'bridge 3 last picture (tte-C) x48: the curtsy held while the roses rain'),
                            ('b4', 'grace_tte4', 'bridge 4 tte4-standing pictures 0 to 21: back to standing')):
        bake(out, part, cid, stand_ref, what)
    prop(f'{KF}/tte-prop-curtain.png', 'grace/tte_curtain', 512, 'one red velvet curtain panel with a gold tassel tie (the game mirrors it)')
    prop(f'{KF}/tte-prop-rose.png', 'grace/tte_rose', 256, 'one long-stemmed red rose (the rain)')
    print('tte: 8 clips and 2 props baked; spotlight reused as grace/srb_spot')
