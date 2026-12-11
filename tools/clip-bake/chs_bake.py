#!/usr/bin/env python3
"""tools/clip-bake/chs_bake.py (rosekf1i, card c-rosekf1, 2026-12-11): bake Rose's Chocolate Sharesies (chs, live id giddyup_tata_launch, Candy Crusher Skill 4, 7.0 s) body clips from Tom's
keyframe bridges (sibling of gbp_bake.py). Source: art/raw/keyframes/rose-candy-crusher/bridges/chs<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips, Bria v3 cut-outs;
studio_matte.py repairs and keys them) and the Bria cut-outs of the stills chs-A and chs-Aopen (chs-<name>-cut.png, 720 x 1280, mapped into the clip frame: scaled to 768 wide, centre-cropped
to 1344 high). The still tail of each bridge is cut, picked from the outline overlap with the picture the clip ends on (measured, frames count from 0 at 24 a second):
  b1    chs1-stand-A 0 to 14   (standing to A: the far hand brings the half-unwrapped red bar out to chest height; .983 against A at 14, the still tail 15 to 21 is cut; 15 pictures)
  held  chs-A cut-out and chs-Aopen cut-out (mouth closed, mouth open; two pictures for the lip sync; the open picture takes A's outline)
  b2    chs2-A-B 0 to 14       (A to B: the lean into the lunge, the far arm swings forward, the near hand to her hip; .996 against B at 14, the tail is cut; 15 pictures)
  holdb chs2-A-B frame 14 repeated 10 times (B held 1.15 s while the game freezes, shakes and splats; 10 pictures at 0.363x so it shows 8.7 a second, over the 8 a second floor; rosekf1j: was 4 copies)
The game plays b1 and b2 backwards for the free returns (parts[].reverse). Usage (repo root): python3 -I tools/clip-bake/chs_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-candy-crusher'); BR = os.path.join(KF, 'bridges')
TAG = 'candyfix1'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def cut_frame(name):
    a = Image.open(f'{BR}/chs-{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); a = np.array(a)
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'rose', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/chs_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'chs')
    d1, d2 = (decode(work, n) for n in ('chs1-stand-A', 'chs2-A-B')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    a, ma = cut_frame('A'); ao, mao = cut_frame('Aopen')
    print('held: A alpha %d px, Aopen alpha %d px, differ %d px (Aopen takes A\'s outline)' % (ma.sum(), mao.sum(), (ma ^ mao).sum()))
    put(out, 'b1', [fr(d1, i) for i in range(0, 15)]); put(out, 'held', [keyed(a, ma), keyed(ao, ma)])
    put(out, 'b2', [fr(d2, i) for i in range(0, 15)]); put(out, 'holdb', [fr(d2, 14)] * 10)
    stand = f'{out}/b1/k%04d.png:0'
    for part, cid, what in (('b1', 'rose_chs_b1', 'chs1-stand-A video frames 0 to 14: standing to A, the far hand brings the half-unwrapped red chocolate bar out to chest height; the still tail is cut'),
                            ('held', 'rose_chs_held', 'chs-A cut-out and chs-Aopen cut-out (mouth closed, mouth open; two pictures for the lip sync)'),
                            ('b2', 'rose_chs_b2', 'chs2-A-B video frames 0 to 14: A to B, the lean into the lunge, the far arm swings forward with the bar, the near hand to her hip; the still tail is cut'),
                            ('holdb', 'rose_chs_holdb', 'chs2-A-B video frame 14 held (10 copies): B, the lunge, while the game freezes, shakes and splats')):
        bake(out, part, cid, stand, what)
