#!/usr/bin/env python3
"""tools/clip-bake/gsp_bake.py (gspkf4, card c-gspkf4, 2026-12-11): bake Grace's Good-Scrunchie Pirouette (gsp, live id good_scrunchie_pirouette, Stage Performer Skill 4, 7.0 s) body clips from
Tom's keyframe bridges (sibling of srb_bake.py and fse_bake.py). Source: art/raw/keyframes/grace-stage-performer/bridges/gsp<n>-<from>-<to>-<a>-<b>.mp4 and -matte.webm. They are TRIMS of the three
raw H3 Max bridges (gspkf2: art/raw/clips/gsp-bridge*-t1.mp4), cut for free by stream copy so Bria billed only the kept seconds (gspkf3 quote, gspkf4 matte); Bria v3 cut-outs, repaired and keyed by studio_matte.py.
The whole 768 x 1344 frame is kept (the model scales the 720 x 1280 picture to 768 wide and crops 10 rows top and bottom, so feet stay on row 1095 when mapped back).
Tom 12-11 12:34: keep ALL 33 pictures of gsp2 (the plie prep stays) and ALL 35 of gsp3 (the return to standing has no head pop, the blink stays).
  intro  gsp1-stand-A  pictures 0 to 13 (14)   standing to A, the scrunchie rises from behind her back (0.0 to 0.6 s, 0.9722x)
  holda  A held: the last picture of bridge 1 (mouth closed) and an open-mouth copy pasted from Tom's gsp-Aopen.png / gsp-A.png (mouthpaste.py), two stills for the lip sync (0.6 to 1.75 s)
  turn   gsp2-A-B      pictures 0 to 32 (33)   A to B, one full pirouette, the arms open (1.75 to 2.9 s, 1.1957x)
  holdb  B held: the last picture of bridge 2 (mouth closed) and an open-mouth copy from gsp-Bopen.png / gsp-B.png, two stills for the lip sync (2.9 to 5.6 s)
  lower  gsp3-B-stand  pictures 0 to 34 (35)   B to standing, the scrunchie goes behind her back (5.6 to 7.0 s, 1.0417x)
gspkf5 (Tom 12-11 13:20, t-gspwatch): gsp3 ends with the slow blink still part shut, so Grace finished the move squinting. The last three pictures get the eyes and brows of gsp1 picture 1 (the same matte, the standing
pose she starts in, wide open, head in the same place) laid over them with a feathered edge, fading in over the last three pictures (`open_eyes`); nothing else of any picture changes and nothing is generated or paid for.
Tiny detached specks of the matte (under 80 pixels, not touching the figure) are cleared; the count is printed.
Usage (repo root): python3 -I tools/clip-bake/gsp_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import mouthpaste
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-stage-performer'); BR = os.path.join(KF, 'bridges')
TAG = 'gspkf4'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def clean(f):
    """Clear detached specks under 80 pixels; never the figure or anything big (a scrunchie in a hand is thousands of pixels)."""
    m = ~((f[..., 0] == 255) & (f[..., 1] == 0) & (f[..., 2] == 255)); lab, k = nd.label(m); n = 0
    g = f.copy()
    for l in range(1, k + 1):
        s = lab == l
        if s.sum() < 80: g[s] = MAG; n += 1
    return g, n

EYE_BOX = (295, 470, 455, 580)   # x0, y0, x1, y1 of the eyes and brows in the 768 x 1344 frame (the head sits at the same place in gsp3's last pictures and gsp1 picture 1)
EYE_FADE = {-3: .6, -2: 1.0, -1: 1.0}   # picture (from the end) -> share of gsp1 picture 1's eyes

def open_eyes(frames, ref):
    """gspkf5: lay the open eyes of `ref` (gsp1 picture 1) over the last pictures of the clip; a feathered box, so only the eyes and brows move."""
    x0, y0, x1, y1 = EYE_BOX; H, W = ref.shape[:2]
    m = np.zeros((H, W), float); m[y0:y1, x0:x1] = 1; m = nd.gaussian_filter(m, 5)[..., None]
    out = list(frames)
    for k, w in EYE_FADE.items():
        f = out[k].astype(float); out[k] = np.clip(f * (1 - w * m) + ref.astype(float) * (w * m), 0, 255).astype(np.uint8)
    return out

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'grace', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/gsp_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'gsp')
    d1, d2, d3 = (decode(work, n) for n in ('gsp1-stand-A-0-13', 'gsp2-A-B-0-32', 'gsp3-B-stand-0-34'))
    tot = 0
    def fr(d, n):
        global tot
        res = []
        for i in range(n):
            g, c = clean(load(f'{d}/k{i + 1:04d}.png')); tot += c; res.append(g)
        return res
    intro, turn, lower = fr(d1, 14), fr(d2, 33), fr(d3, 35)
    print('specks cleared:', tot)
    lower = open_eyes(lower, intro[0])
    A = intro[-1]; Aopen, s, mv = mouthpaste.paste_mouth(A, os.path.join(KF, 'gsp-Aopen.png'), os.path.join(KF, 'gsp-A.png'))
    print('A mouth paste: scale %.3f, match %.3f, differing px %d' % (s, mv, (np.abs(Aopen.astype(int) - A.astype(int)).sum(2) > 0).sum()))
    B = turn[-1]; Bopen, s, mv = mouthpaste.paste_mouth(B, os.path.join(KF, 'gsp-Bopen.png'), os.path.join(KF, 'gsp-B.png'))
    print('B mouth paste: scale %.3f, match %.3f, differing px %d' % (s, mv, (np.abs(Bopen.astype(int) - B.astype(int)).sum(2) > 0).sum()))
    put(out, 'intro', intro); put(out, 'holda', [A, Aopen]); put(out, 'turn', turn); put(out, 'holdb', [B, Bopen]); put(out, 'lower', lower)
    stand = f'{out}/intro/k%04d.png:0'
    for part, cid, what in (('intro', 'grace_gsp_intro', 'gsp1-stand-A video frames 0 to 13: standing to A, the scrunchie rises from behind her back'),
                            ('holda', 'grace_gsp_holda', 'the last picture of gsp1 (A, mouth closed) and its open-mouth copy from gsp-Aopen.png (two pictures for the lip sync)'),
                            ('turn', 'grace_gsp_turn', 'gsp2-A-B video frames 0 to 32: A to B, one full pirouette, the arms open'),
                            ('holdb', 'grace_gsp_holdb', 'the last picture of gsp2 (B, mouth closed) and its open-mouth copy from gsp-Bopen.png (two pictures for the lip sync)'),
                            ('lower', 'grace_gsp_lower', 'gsp3-B-stand video frames 0 to 34: B to standing, the scrunchie goes behind her back')):
        bake(out, part, cid, stand, what)
