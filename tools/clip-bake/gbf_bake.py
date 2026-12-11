#!/usr/bin/env python3
"""tools/clip-bake/gbf_bake.py (gracekf4f, card c-gracekf4, 2026-12-11): bake Grace's Glitter-Brush Flick (gbf, live id glitter_brush_flick, Craft Artist Basic, 4.0 s) body clips from Tom's own
keyframe bridges (sibling of csp_bake.py). Source: art/raw/keyframes/grace-craft-artist/bridges/gbf<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips, Bria cut-outs, bridges 1 and
3 are the t2 retries, bridge 2 is t1; studio_matte.py repairs and keys them) and the Bria cut-outs of the stills gbf-B and gbf-Bopen (<name>-cut.png, 720 x 1280, mapped into the clip frame the
way studio_matte.py maps a talk picture: scaled to 768 wide, centre-cropped to 1344 high). The whole 768 x 1344 frame is kept, so the brush tip 29 px from the picture edge is never cropped.
Frame picks (all pictures of each bridge, Tom 12-10 23:44 "matte the current bridges as-is"; outline overlap with the keyframe each ends on is .988 to .989):
  reach  gbf1-stand-A 0 to 21  (standing to A, 0.0 to 0.6 s)
  flick  gbf2-A-B 0 to 21      (A to B, 0.6 to 0.9 s)
  held   gbf-B cut-out and gbf-Bopen cut-out (mouth closed, mouth open; the open picture takes B's outline), 0.9 to 3.1 s
  lower  gbf3-B-stand 0 to 21  (B to standing, 3.1 to 4.0 s)
Eyes and the brush leaving the video's left edge in bridge 1 picture 9 are the video's own and are kept (Tom's call).
The splat prop (grace/gbf_splat) is Tom's gbf-prop-splat.png keyed off its flat #808080 (bake_stage --bg flatkey).
Usage (repo root): python3 -I tools/clip-bake/gbf_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-craft-artist'); BR = os.path.join(KF, 'bridges')
TAG = 'gracekf4f'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def cut_frame(name):
    a = Image.open(f'{BR}/{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); a = np.array(a)
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'grace', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/gbf_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

PROP = os.path.join(KF, 'gbf-prop-splat.png')

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'gbf')
    d1, d2, d3 = (decode(work, n) for n in ('gbf1-stand-A', 'gbf2-A-B', 'gbf3-B-stand')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    reach = [fr(d1, i) for i in range(22)]; flick = [fr(d2, i) for i in range(22)]; lower = [fr(d3, i) for i in range(22)]
    b, mb = cut_frame('gbf-B'); bo, mbo = cut_frame('gbf-Bopen')
    print('held: B alpha %d px, Bopen alpha %d px, differ %d px (Bopen takes B\'s outline)' % (mb.sum(), mbo.sum(), (mb ^ mbo).sum()))
    put(out, 'reach', reach); put(out, 'flick', flick); put(out, 'held', [keyed(b, mb), keyed(bo, mb)]); put(out, 'lower', lower)
    stand = f'{out}/reach/k%04d.png:0'
    for part, cid, what in (('reach', 'grace_gbf_reach', 'gbf1-stand-A video frames 0 to 21 (the t2 retry): standing to the wind-up, brush up beside her shoulder (A)'),
                            ('flick', 'grace_gbf_flick', 'gbf2-A-B video frames 0 to 21: the flick, the far arm out in front with the brush (B)'),
                            ('held', 'grace_gbf_held', 'gbf-B cut-out and gbf-Bopen cut-out (mouth closed, mouth open; two pictures for the lip sync)'),
                            ('lower', 'grace_gbf_lower', 'gbf3-B-stand video frames 0 to 21 (the t2 retry): the brush goes behind her waist, the arms come down and she stands')):
        bake(out, part, cid, stand, what)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), PROP, 'grace/gbf_splat', '--kind', 'prop', '--bg', 'flatkey', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)
