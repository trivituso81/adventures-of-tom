#!/usr/bin/env python3
"""tools/clip-bake/csp_bake.py (gracekf3a, card c-gracekf3, 2026-12-10): bake Grace's Crunchy Sugar-Cube Pop (csp, live id crunchy_sugar_cube_pop) body clips from Tom's own
keyframe bridges (sibling of nsp_bake.py). Source: art/raw/keyframes/grace-squishy-collector/bridges/csp<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips, Bria
cut-outs; studio_matte.py repairs and keys them) and the Bria cut-outs of the stills csp-C and csp-Copen (csp-<name>-cut.png, 720 x 1280, mapped into the clip frame the way
studio_matte.py maps a talk picture: scaled to 768 wide, centre-cropped to 1344 high). Frame picks (outline overlap with the keyframe the clip ends on, measured):
  lift     csp1-idle-A 0 to 13   (the cube comes up to her chest; .999 at 12, the still tail after 13 is cut)
  punch    csp2-A-B 0 to 10      (from the 12-picture trim Tom approved 12-10 20:49: lunge, wind-up, punch; picture 10 is the first at full reach, so it now lands on the 1.1 s crunch
                                  (round 1 critic: the burst came after the fist was already out); played forward, its last picture held 1.1 to 2.2 s, then played backward)
  hit      csp2-A-B frame 10 repeated 9 times (375 ms, played at 0.34x so it shows 8 pictures a second): the punch's last picture held 1.1 to 2.2 s (a part's pad stops at 0.5 s)
  held     csp-C cut-out and csp-Copen cut-out (mouth closed, mouth open; two pictures for the lip sync; the open picture takes C's outline). .991 against csp2 frame 0 and csp3 frame 0
  lower    csp3-C-idle 8 to 38   (the cube goes behind her hip, the arms come down, she stands; pictures 0 to 7 are a still C, cut so the put-away moves from 5.4 s (round 1 critic))
Eyes: the video's own blinks are kept. The crunch burst (grace/csp_crunch) is Tom's csp-prop-crunch.png, baked from its Bria cut-out with --bg alpha (see PROP_CUT).
Usage (repo root): python3 -I tools/clip-bake/csp_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'grace-squishy-collector'); BR = os.path.join(KF, 'bridges')
TAG = 'gracekf3c'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def cut_frame(name):
    """A Bria cut-out of a 720 x 1280 still, mapped into the clip frame (768 x 1344) and keyed on exact #FF00FF. Returns (rgb, alpha mask)."""
    a = Image.open(f'{BR}/csp-{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); a = np.array(a)
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'grace', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '90', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/csp_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

PROP = os.path.join(KF, 'csp-prop-crunch.png')   # gracekf3c: Tom's picture, 720 x 1280 on #808080 (kept as the source)
PROP_CUT = os.path.join(BR, 'csp-prop-crunch-cut.png')   # its Bria cut-out ($0.018): the soft sugar dust left grey rays on a flat key, the cut-out keeps them as partial alpha

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'csp')
    d1, d2, d3 = (decode(work, n) for n in ('csp1-idle-A', 'csp2-A-B', 'csp3-C-idle')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    lift = [fr(d1, i) for i in range(0, 14)]; punch = [fr(d2, i) for i in range(0, 11)]; lower = [fr(d3, i) for i in range(8, 39)]
    c, mc = cut_frame('C'); co, mco = cut_frame('Copen')
    print('held: C alpha %d px, Copen alpha %d px, differ %d px (Copen takes C\'s outline)' % (mc.sum(), mco.sum(), (mc ^ mco).sum()))
    put(out, 'lift', lift); put(out, 'punch', punch); put(out, 'hit', [punch[-1]] * 9); put(out, 'held', [keyed(c, mc), keyed(co, mc)]); put(out, 'lower', lower)
    stand = f'{out}/lift/k%04d.png:0'
    for part, cid, what in (('lift', 'grace_csp_lift', 'csp1-idle-A video frames 0 to 13: the tangerine sugar cube comes up to her chest in both hands (A); the still tail is cut'),
                            ('punch', 'grace_csp_punch', 'csp2-A-B video frames 0 to 10 (the approved trim, full reach on its last picture): lunge, wind-up and punch, the cube crushed in her far fist (B); also played backward'),
                            ('hit', 'grace_csp_hit', 'csp2-A-B video frame 10 held (9 copies): the punch at full reach, the crushed cube in her fist'),
                            ('held', 'grace_csp_held', "csp-C cut-out and csp-Copen cut-out (mouth closed, mouth open; two pictures for the lip sync)"),
                            ('lower', 'grace_csp_lower', 'csp3-C-idle video frames 8 to 38: the cube goes behind her hip, the arms come down and she stands')):
        bake(out, part, cid, stand, what)
    if os.path.exists(PROP_CUT):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), PROP_CUT, 'grace/csp_crunch', '--kind', 'prop', '--bg', 'alpha', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)
    else: print('csp-prop-crunch.png not in the repo yet: the crunch burst is not baked')
