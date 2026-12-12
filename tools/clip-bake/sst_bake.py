#!/usr/bin/env python3
"""tools/clip-bake/sst_bake.py (sstmatte1, card c-sstmatte1, 2026-12-11): bake Grace's Safety-Scissor Trim (sst, live id safety_scissor_trim, Craft Artist Skill 1, 5.0 s) body clips from Tom's
keyframe bridges (sibling of gbf_bake.py). Source: art/raw/keyframes/grace-craft-artist/bridges/sst<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips: sst1, sst2, sst4 are the t1
passes, sst3 is the t2 retry; Bria v3 cut-outs; studio_matte.py repairs and keys them) and the Bria cut-outs of the stills sst-C and sst-Copen (<name>-cut.png, 720 x 1280, mapped into the clip frame:
scaled to 768 wide, centre-cropped to 1344 high). The whole 768 x 1344 frame is kept. Tom QA 12-11: bridges 1, 2, 4 (t1) and 3 (t2) pass.
Frame picks (all pictures of every bridge are used; the snip part is a path through bridge 2's pictures, the blades being open in pictures 0 to 6 and shut by 8):
  reach  sst1-stand-A 0 to 21     (standing to A, 0.0 to 0.5 s)
  snip   sst2-A-B: 52 pictures played at 40 a second (1.3 s, 0.5 to 1.8 s): A held 4 pictures, then picture 0 to 8 (blades shut at the 13th picture, 0.8 s), back 7 to 0, forward 1 to 8 (shut at
         the 29th, 1.2 s), back 7 to 0, forward 1 to 8 (shut at the 45th, 1.6 s), then 11, 16, 21 and B held 4 more pictures (1.7 to 1.8 s)
  close  sst3-B-C 0 to 21         (B to C, 1.8 to 2.2 s)
  held   sst-C cut-out and sst-Copen cut-out (mouth closed, mouth open; Copen takes C's outline), 2.2 to 4.0 s
  lower  sst4-C-stand 0 to 21     (C to standing, 4.0 to 5.0 s)
The snip prop (grace/sst_snip) is Tom's Gemini sst-prop-snip.png keyed off its flat #808080 (bake_stage --bg flatkey).
Usage (repo root): python3 -I tools/clip-bake/sst_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-craft-artist'); BR = os.path.join(KF, 'bridges')
TAG = 'sstmatte1'; MAG = np.array([255, 0, 255])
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
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/sst_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

def snip_path():
    """picture numbers of bridge 2 for the snip part (52 pictures at 40 a second; the blades are shut at picture 8)."""
    p = [0, 0, 0, 0] + list(range(0, 9))              # pictures 0 to 12: A held, then the blades close (shut at the 13th picture, 12 / 40 = 0.3 s)
    for _ in range(2): p += list(range(7, 0, -1)) + [0] + list(range(1, 9))   # back to A (8 pictures: 7..0) and shut again 16 pictures later
    p += [11, 16, 21, 21, 21, 21, 21]
    return p

PROP = os.path.join(KF, 'sst-prop-snip.png')

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'sst')
    d1, d2, d3, d4 = (decode(work, n) for n in ('sst1-stand-A', 'sst2-A-B', 'sst3-B-C', 'sst4-C-stand')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    reach = [fr(d1, i) for i in range(22)]; close = [fr(d3, i) for i in range(22)]; lower = [fr(d4, i) for i in range(22)]
    sp = snip_path(); assert len(sp) == 52, len(sp)
    snip = [fr(d2, i) for i in sp]
    c, mc = cut_frame('sst-C'); co, mco = cut_frame('sst-Copen')
    print('held: C alpha %d px, Copen alpha %d px, differ %d px (Copen takes C\'s outline)' % (mc.sum(), mco.sum(), (mc ^ mco).sum()))
    put(out, 'reach', reach); put(out, 'snip', snip); put(out, 'close', close); put(out, 'held', [keyed(c, mc), keyed(co, mc)]); put(out, 'lower', lower)
    stand = f'{out}/reach/k%04d.png:0'
    for part, cid, what in (('reach', 'grace_sst_reach', 'sst1-stand-A video frames 0 to 21: standing to A, the open scissors come up from behind her waist'),
                            ('snip', 'grace_sst_snip', 'sst2-A-B video, a path of 52 pictures: three snips (the blades shut at pictures 13, 29 and 45), the third ends on B'),
                            ('close', 'grace_sst_close', 'sst3-B-C video frames 0 to 21 (the t2 retry): the closed scissors come up beside her cheek'),
                            ('held', 'grace_sst_held', 'sst-C cut-out and sst-Copen cut-out (mouth closed, mouth open; two pictures for the lip sync)'),
                            ('lower', 'grace_sst_lower', 'sst4-C-stand video frames 0 to 21: the scissors go behind her waist, the arms come down and she stands')):
        bake(out, part, cid, stand, what)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), PROP, 'grace/sst_snip', '--kind', 'prop', '--bg', 'flatkey', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)
