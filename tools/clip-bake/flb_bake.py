#!/usr/bin/env python3
"""tools/clip-bake/flb_bake.py (rosekf30, card c-rosekf30, 2026-12-11): bake Rose's Fort Lamby (Lamby Lover Skill 4, ledger id sofa_cushion_citadel, move id sofa_cushion_citadel, 7.0 s) body clips from
Tom's keyframe bridges and stills. Source: art/raw/clips/flb-bridge1-stand-A-t1-trim19.mp4 (Bridge 1 cut to its first 19 pictures, 0.792 s, a free trim: the still tail after the settle is dropped) and
flb-bridge2-A-B-t2-trim16.mp4 (Bridge 2, the retry with flb-B lined up, first 16 pictures, 0.667 s, the still tail dropped) with their Bria v3 mattes (-matte.webm; studio_matte.py repairs and keys them), and the Bria
cut-outs of the stills (art/raw/keyframes/rose-lamby-lover/flb-A-cut.png, flb-Aopen-cut.png, flb-B-cut.png, 720 x 1280, mapped into the clip frame: scaled to 768 wide, centre-cropped to 1344 high). Nothing is regenerated.
  in      rose_flb_in      Bridge 1, 19 pictures: standing, Lamby comes round from behind her back, she hugs it and holds the far hand out palm up, ending on A (the outline of flb-A)
  sit     rose_flb_sit     Bridge 2, 16 pictures: A to B, she lowers straight down to sit cross-legged, Lamby hugged, the far hand ends on her knee
  helda   rose_flb_helda   flb-A and flb-Aopen cut-outs (mouth closed, mouth open; Aopen takes A's outline): two pictures for the lip sync of the line
  holda   rose_flb_holda   flb-A cut-out, two copies at 1 picture a second (A held with no line)
  heldb   rose_flb_heldb   flb-B cut-out, two copies at 1 picture a second (B held, seated)
No new props (0): the cushion wall and the lamb pillow are the cozyrosie3 stage objects.
Usage (repo root): python3 -I tools/clip-bake/flb_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-lamby-lover'); CL = os.path.join(ROOT, 'art', 'raw', 'clips')
TAG = 'rosesize1'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{CL}/{name}-matte.webm', f'{CL}/{name}.mp4', d], check=True)
    return d

def cut_frame(name):
    a = Image.open(f'{KF}/{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); a = np.array(a)
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what, fps=24):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'rose', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', str(fps),
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/flb_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'flb')
    d1, d2 = (decode(work, n) for n in ('flb-bridge1-stand-A-t1-trim19', 'flb-bridge2-A-B-t2-trim16')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    n1 = len(glob.glob(d1 + '/k*.png')); n2 = len(glob.glob(d2 + '/k*.png')); assert (n1, n2) == (19, 16), (n1, n2)
    a, ma = cut_frame('flb-A'); ao, mao = cut_frame('flb-Aopen'); b, mb = cut_frame('flb-B')
    print('held: A alpha %d px, Aopen alpha %d px, differ %d px (Aopen takes A\'s outline)' % (ma.sum(), mao.sum(), (ma ^ mao).sum()))
    put(out, 'in', [fr(d1, i) for i in range(n1)]); put(out, 'sit', [fr(d2, i) for i in range(n2)])
    put(out, 'helda', [keyed(a, ma), keyed(ao, ma)]); put(out, 'holda', [keyed(a, ma)] * 2); put(out, 'heldb', [keyed(b, mb)] * 2)
    stand = f'{d1}/k0001.png:0'
    for part, cid, what in (('in', 'rose_flb_in', 'flb-bridge1-stand-A video pictures 1 to 19 (the t1 pass, still tail trimmed): standing to A, Lamby comes round, hugged, far hand out'),
                            ('sit', 'rose_flb_sit', 'flb-bridge2-A-B video pictures 1 to 16 (the t2 retry, flb-B lined up, still tail trimmed): A to B, she sits down cross-legged'),
                            ('helda', 'rose_flb_helda', 'flb-A and flb-Aopen cut-outs (mouth closed, mouth open; two pictures for the lip sync of the line)'),
                            ('holda', 'rose_flb_holda', 'flb-A cut-out (two copies, 1 picture a second): A held, no line'),
                            ('heldb', 'rose_flb_heldb', 'flb-B cut-out (two copies, 1 picture a second): B held, seated')):
        bake(out, part, cid, stand, what, 1 if part in ('holda', 'heldb') else 24)
