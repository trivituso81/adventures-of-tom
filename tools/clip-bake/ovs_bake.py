#!/usr/bin/env python3
"""tools/clip-bake/ovs_bake.py (ovskf3, card c-ovskf3, 2026-12-11): bake Grace's Open-String Violin Screech (ovs, live id open_string_violin_screech, Craft Artist Skill 2, 5.0 s) body clips from
Tom's keyframe bridges (sibling of sst_bake.py). Source: art/raw/keyframes/grace-craft-artist/bridges/ovs<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips: ovs1, ovs2, ovs4 are
the t1 passes, ovs3 is the t3 retry (seed 2); Bria v3 cut-outs; studio_matte.py repairs and keys them) and the Bria cut-outs of the stills ovs-B, ovs-C and ovs-Copen (<name>-cut.png, 720 x 1280,
mapped into the clip frame: scaled to 768 wide, centre-cropped to 1344 high). The whole 768 x 1344 frame is kept. Tom QA 12-11: bridges 1, 2, 4 (t1) and 3 (t3) pass.
  reach  ovs1-stand-A 0 to 21   (standing to A, the violin and bow come out, 0.0 to 0.7 s)
  draw   ovs2-A-B 0 to 21       (A to B, the long draw, shoulders up, 0.7 to 1.2 s)
  holdb  ovs-B cut-out x12      (B held, 1.2 to 2.2 s; the part plays at 0.5x)
  close  ovs3-B-C 0 to 21       (B to C, the bow and violin come down, 2.2 to 2.7 s)
  held   ovs-C cut-out and ovs-Copen cut-out (mouth closed, mouth open; Copen takes C's outline), 2.7 to 4.4 s
  lower  ovs4-C-stand 0 to 21   (C to standing, 4.4 to 5.0 s)
The sound-wave prop (grace/ovs_wave) is Tom's Gemini ovs-prop-screech.png keyed off its flat #808080 (bake_stage --bg flatkey).
Usage (repo root): python3 -I tools/clip-bake/ovs_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-craft-artist'); BR = os.path.join(KF, 'bridges')
TAG = 'ovskf3'; MAG = np.array([255, 0, 255])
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
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/ovs_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

PROP = os.path.join(KF, 'ovs-prop-screech.png')

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'ovs')
    d1, d2, d3, d4 = (decode(work, n) for n in ('ovs1-stand-A', 'ovs2-A-B', 'ovs3-B-C', 'ovs4-C-stand')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    reach = [fr(d1, i) for i in range(22)]; draw = [fr(d2, i) for i in range(22)]; close = [fr(d3, i) for i in range(22)]; lower = [fr(d4, i) for i in range(22)]
    b, mb = cut_frame('ovs-B'); c, mc = cut_frame('ovs-C'); co, mco = cut_frame('ovs-Copen')
    print('held: C alpha %d px, Copen alpha %d px, differ %d px (Copen takes C\'s outline)' % (mc.sum(), mco.sum(), (mc ^ mco).sum()))
    put(out, 'reach', reach); put(out, 'draw', draw); put(out, 'holdb', [keyed(b, mb)] * 12); put(out, 'close', close); put(out, 'held', [keyed(c, mc), keyed(co, mc)]); put(out, 'lower', lower)
    stand = f'{out}/reach/k%04d.png:0'
    for part, cid, what in (('reach', 'grace_ovs_reach', 'ovs1-stand-A video frames 0 to 21: standing to A, the violin and the bow come out from behind her back'),
                            ('draw', 'grace_ovs_draw', 'ovs2-A-B video frames 0 to 21: the long draw of the bow, shoulders up (B)'),
                            ('holdb', 'grace_ovs_holdb', 'ovs-B cut-out (twelve identical pictures, played at 0.5x for 1.0 s): the screech held'),
                            ('close', 'grace_ovs_close', 'ovs3-B-C video frames 0 to 21 (the t3 retry): the bow and violin come down, shoulders drop (C)'),
                            ('held', 'grace_ovs_held', 'ovs-C cut-out and ovs-Copen cut-out (mouth closed, mouth open; two pictures for the lip sync)'),
                            ('lower', 'grace_ovs_lower', 'ovs4-C-stand video frames 0 to 21: the violin and bow go behind her back and she stands')):
        bake(out, part, cid, stand, what)
    # ovskf4 (Tom 12-11 09:17): the thin strokes read pale on the grass. Boost saturation 1.7x and darken the purple a little on a copy; the grey #808080 around them (saturation 0) is untouched, so the key is the same. Tom's own PNG is never changed.
    from PIL import Image
    import colorsys
    im = Image.open(PROP).convert('RGB'); px = im.load()
    for yy in range(im.size[1]):
        for xx in range(im.size[0]):
            r, g, bl = px[xx, yy]
            if abs(r - 128) + abs(g - 128) + abs(bl - 128) < 6: continue
            h, sat, v = colorsys.rgb_to_hsv(r / 255, g / 255, bl / 255)
            sat = min(1.0, sat * 1.7); v = min(1.0, v * (0.8 if 0.7 < h < 0.85 else 1.08))
            px[xx, yy] = tuple(int(round(c * 255)) for c in colorsys.hsv_to_rgb(h, sat, v))
    BOOST = os.path.join(os.path.dirname(PROP), 'ovs-prop-screech-boost.png'); im.save(BOOST)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), BOOST, 'grace/ovs_wave', '--kind', 'prop', '--bg', 'flatkey', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)
