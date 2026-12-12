"""tools/clip-bake/ssr_bake.py (rosekf25, card c-rosekf25, 2026-12-11): bake Rose's Supersonic Raspberry (Prankster Skill 1, ledger id supersonic_raspberry, 5.0 s) body clips from Tom's keyframe bridges and
stills. Source: art/raw/clips/ssr-bridge1-stand-A-t1.mp4 and ssr-bridge2-A-B-t1.mp4 (22 pictures each, whole clips) with their Bria v3 mattes (-matte.webm; studio_matte.py repairs and keys them), and the Bria
cut-outs of the stills (art/raw/keyframes/rose-prankster/ssr-A-cut.png, ssr-Aopen-cut.png, ssr-B-cut.png, 720 x 1280, mapped into the clip frame). Nothing is regenerated.
  in     rose_ssr_in     Bridge 1, 22 pictures: standing to A (hands up, thumbs at the ears, fingers spread)
  lean   rose_ssr_lean   Bridge 2, 22 pictures: A to B (the lean in, cheeks puffed, tongue out)
  helda  rose_ssr_helda  ssr-A and ssr-Aopen cut-outs (mouth closed, mouth open; Aopen takes A's outline): two pictures for the lip sync of "Nyah nyah!"
  heldb  rose_ssr_heldb  ssr-B cut-out, two copies at 1 picture a second (B held while the blast is drawn by the game)
Usage (repo root): python3 -I tools/clip-bake/ssr_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-prankster'); CL = os.path.join(ROOT, 'art', 'raw', 'clips')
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
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/ssr_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

def stage_prop(png, key):
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), png, key, '--kind', 'prop', '--bg', 'alpha', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'ssr')
    d1, d2 = (decode(work, n) for n in ('ssr-bridge1-stand-A-t1', 'ssr-bridge2-A-B-t1')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    n1 = len(glob.glob(d1 + '/k*.png')); n2 = len(glob.glob(d2 + '/k*.png')); assert (n1, n2) == (22, 22), (n1, n2)
    a, ma = cut_frame('ssr-A'); ao, mao = cut_frame('ssr-Aopen'); b, mb = cut_frame('ssr-B')
    print('held: A alpha %d px, Aopen alpha %d px, differ %d px (Aopen takes A\'s outline)' % (ma.sum(), mao.sum(), (ma ^ mao).sum()))
    put(out, 'in', [fr(d1, i) for i in range(n1)]); put(out, 'lean', [fr(d2, i) for i in range(n2)])
    put(out, 'helda', [keyed(a, ma), keyed(ao, ma)]); put(out, 'heldb', [keyed(b, mb)] * 2)
    stand = f'{d1}/k0001.png:0'
    for part, cid, what in (('in', 'rose_ssr_in', 'ssr-bridge1-stand-A video all 22 pictures (the t1 pass): standing to A, hands up, thumbs at the ears'),
                            ('lean', 'rose_ssr_lean', 'ssr-bridge2-A-B video all 22 pictures (the t1 pass): A to B, the lean in with cheeks puffed and tongue out'),
                            ('helda', 'rose_ssr_helda', 'ssr-A and ssr-Aopen cut-outs (mouth closed, mouth open; two pictures for the lip sync of the line)'),
                            ('heldb', 'rose_ssr_heldb', 'ssr-B cut-out (two copies, 1 picture a second): B held, blowing the raspberry')):
        bake(out, part, cid, stand, what, 1 if part == 'heldb' else 24)
