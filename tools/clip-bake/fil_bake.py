#!/usr/bin/env python3
"""tools/clip-bake/fil_bake.py (rosekf16, card c-rosekf16, 2026-12-11): bake Rose's The Floor Is Lava! (Lamby Lover Skill 3, ledger id lamby_floor_is_lava, move id lamby_floor_is_lava, 7.0 s) body clips from
Tom's keyframe bridges and stills. Source: art/raw/clips/fil-bridge1-stand-A-t1-trim19.mp4 (Bridge 1 cut to its first 19 pictures, 0.792 s, a free trim: the still tail after the settle is dropped) and
fil-bridge2-A-B-t1.mp4 (Bridge 2, all 22 pictures, 0.917 s) with their Bria v3 mattes (-matte.webm; studio_matte.py repairs and keys them), and the Bria cut-outs of the stills (art/raw/keyframes/rose-lamby-lover/
fil-A-cut.png, fil-Aopen-cut.png, fil-B-cut.png, 720 x 1280, mapped into the clip frame: scaled to 768 wide, centre-cropped to 1344 high). Nothing is regenerated.
  in     rose_fil_in     Bridge 1, 19 pictures: standing, eyes close, Lamby comes round from behind her back, she holds it up and points ahead, ending on A (the outline of fil-A)
  hop    rose_fil_hop    Bridge 2, 22 pictures: A to B, a hop (about 10 pictures in the air) landing on B
  helda  rose_fil_helda  fil-A and fil-Aopen cut-outs (mouth closed, mouth open; Aopen takes A's outline): two pictures for the lip sync of the line
  holda  rose_fil_holda  fil-A cut-out, two copies at 1 picture a second (A held with no line: the game plays the part at 0.25x or more to fill its time, a held picture needs no more)
  heldb  rose_fil_heldb  fil-B cut-out, two copies at 1 picture a second (B held on the cushion, no line)
The stage objects (the lava floor, the cushion, the lava splash) are baked from fil-prop-*-cut.png with bake_stage.py (--bg alpha).
Usage (repo root): python3 -I tools/clip-bake/fil_bake.py <work dir>"""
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
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/fil_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

def stage_prop(png, key):
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), png, key, '--kind', 'prop', '--bg', 'alpha', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'fil')
    d1, d2 = (decode(work, n) for n in ('fil-bridge1-stand-A-t1-trim19', 'fil-bridge2-A-B-t1')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    n1 = len(glob.glob(d1 + '/k*.png')); n2 = len(glob.glob(d2 + '/k*.png')); assert (n1, n2) == (19, 22), (n1, n2)
    a, ma = cut_frame('fil-A'); ao, mao = cut_frame('fil-Aopen'); b, mb = cut_frame('fil-B')
    print('held: A alpha %d px, Aopen alpha %d px, differ %d px (Aopen takes A\'s outline)' % (ma.sum(), mao.sum(), (ma ^ mao).sum()))
    put(out, 'in', [fr(d1, i) for i in range(n1)]); put(out, 'hop', [fr(d2, i) for i in range(n2)])
    put(out, 'helda', [keyed(a, ma), keyed(ao, ma)]); put(out, 'holda', [keyed(a, ma)] * 2); put(out, 'heldb', [keyed(b, mb)] * 2)
    stand = f'{d1}/k0001.png:0'
    for part, cid, what in (('in', 'rose_fil_in', 'fil-bridge1-stand-A video pictures 1 to 19 (the t1 pass, still tail trimmed): standing to A, Lamby comes round, she points ahead'),
                            ('hop', 'rose_fil_hop', 'fil-bridge2-A-B video, all 22 pictures (the t1 pass): A to B, the hop onto the cushion'),
                            ('helda', 'rose_fil_helda', 'fil-A and fil-Aopen cut-outs (mouth closed, mouth open; two pictures for the lip sync of the line)'),
                            ('holda', 'rose_fil_holda', 'fil-A cut-out (two copies, 1 picture a second): A held after the hop back, no line'),
                            ('heldb', 'rose_fil_heldb', 'fil-B cut-out (two copies, 1 picture a second): B held, on the cushion')):
        bake(out, part, cid, stand, what, 1 if part in ('holda', 'heldb') else 24)
    for n, key in (('fil-prop-cushion', 'rose/floorlava-cushion'), ('fil-prop-lava', 'rose/floorlava-lava'), ('fil-prop-lavasplash', 'rose/floorlava-splash')):
        stage_prop(f'{KF}/{n}-cut.png', key)
