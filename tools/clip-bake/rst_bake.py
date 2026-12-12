#!/usr/bin/env python3
"""tools/clip-bake/rst_bake.py (rosekf10, card c-rosekf10, 2026-12-11): bake Rose's Rubber-Snake Toss (rst, live id rubber_snake_toss, Prankster Skill 3, 7.0 s) from Tom's keyframes.
Source: art/raw/keyframes/rose-prankster/bridges/rst<n>-<from>-<to> (.mp4 and -matte.webm; Bria v3 cut-out, keyed by studio_matte.py) and the Bria cut-outs rst-B-cut.png, rst-Bopen-cut.png.
Picks (frames count from 0 at 24 a second; the still tail of a bridge is cut where its outline overlaps the last picture by 0.99 or more):
  b1     rst1-stand-A 0 to 13   (standing to A)
  b2     rst2-A-A2 0 to 21      (A to A2 and the snake whipping; ALL 22 pictures, Tom: no trimming of the scheduled action)
  b3pre  rst3-A-B 0 to 4        (A to B, the snake still in the hand; pictures 5 on lose the snake from the hand)
  b3post rst3-A-B 5 to 13       (the snake has left the hand: every green pixel is erased, so nothing doubles with the game-drawn snake)
  b4     rst4-B-stand 0 to 11   (B to standing)
  stand  rst4-B-stand 11 repeated 13 times (standing held to the end of the move)
  held   rst-B cut-out and rst-Bopen cut-out (mouth closed, mouth open; the open picture takes B's outline)
The Bria matte trims a few pixels off the green snake's edge; where the raw video has snake-green next to the figure that the matte dropped, it is put back (b2, b3pre).
Usage (repo root): python3 -I tools/clip-bake/rst_bake.py <work dir>"""
import sys, os, subprocess, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
BR = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-prankster', 'bridges')
TAG = 'rosesize1'; MAG = np.array([255, 0, 255])
load = lambda p: np.array(Image.open(p).convert('RGB'))
ismag = lambda f: (f[..., 0] == 255) & (f[..., 1] == 0) & (f[..., 2] == 255)

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def raw_frames(work, name):
    d = os.path.join(work, 'raw_' + name)
    if not os.path.isdir(d):
        os.makedirs(d); subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{BR}/{name}.mp4', f'{d}/f%02d.png'], check=True)
    return d

def lime(a):
    r, g, b = [a[..., i].astype(int) for i in range(3)]; return (g > 110) & (g > r * 1.18) & (g > b * 1.5)

def repair(k, raw):
    """put back snake-green the matte dropped next to the kept figure"""
    th = nd.binary_opening(lime(raw), iterations=1); lab, n = nd.label(th)
    if not n: return k, 0
    big = np.isin(lab, 1 + np.where(nd.sum(th, lab, range(1, n + 1)) >= 150)[0])
    want = nd.binary_dilation(big, iterations=1) & ismag(k)
    # only what touches a kept pixel (the snake is held), so a stray green speck elsewhere is not added
    want = nd.binary_propagation(nd.binary_dilation(~ismag(k), iterations=1) & want, mask=want)
    out = k.copy(); out[want] = raw[want]; return out, int(want.sum())

def erase_green(k):
    r, g_, b = [k[..., i].astype(int) for i in range(3)]
    soft = (g_ > 70) & (g_ > r * 0.9) & (g_ > b * 1.25) & ~ismag(k); soft[int(k.shape[0] * 0.72):] = False; soft[:, int(k.shape[1] * 0.42):] = False   # darker snake edges too, only out at the hand (her shoes are below this line, the green eyes of her shirt's monster are to the right of it)
    g = nd.binary_dilation(lime(k) | soft, iterations=3) & ~ismag(k); g[int(k.shape[0] * 0.72):] &= lime(k)[int(k.shape[0] * 0.72):]
    out = k.copy(); out[g] = MAG; return out, int(g.sum())

def cut_frame(name):
    a = np.array(Image.open(f'{BR}/rst-{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)))
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def biggest(f):
    m = ~ismag(f); lab, k = nd.label(m)
    if k < 2: return f
    big = 1 + int(np.argmax([(lab == l).sum() for l in range(1, k + 1)])); g = f.copy(); g[(lab != big) & m] = MAG; return g

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len([f for f in os.listdir(f'{out}/{part}') if f.startswith('k')])
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'rose', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/rst_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'rst')
    N = {1: 'rst1-stand-A', 2: 'rst2-A-A2', 3: 'rst3-A-B', 4: 'rst4-B-stand'}
    K = {i: decode(work, n) for i, n in N.items()}; R = {i: raw_frames(work, n) for i, n in N.items()}
    kf = lambda i, j: biggest(load(f'{K[i]}/k{j + 1:04d}.png')); rf = lambda i, j: load(f'{R[i]}/f{j + 1:02d}.png')
    def rep(i, j):
        f, n = repair(kf(i, j), rf(i, j)); return biggest(f), n
    b2 = []; added = []
    for j in range(22): f, n = rep(2, j); b2.append(f); added.append(n)
    print('b2 snake pixels put back per picture:', added)
    b3pre = []; added3 = []
    for j in range(5): f, n = rep(3, j); b3pre.append(f); added3.append(n)
    print('b3pre snake pixels put back per picture:', added3)
    b3post = []; gone = []
    for j in range(5, 14): f, n = erase_green(kf(3, j)); b3post.append(biggest(f)); gone.append(n)
    print('b3post green pixels erased per picture:', gone, '; green left:', [int(lime(f).sum()) for f in b3post])
    b, mb = cut_frame('B'); bo, mbo = cut_frame('Bopen')
    print("held: B alpha %d px, Bopen alpha %d px, differ %d px (Bopen takes B's outline)" % (mb.sum(), mbo.sum(), (mb ^ mbo).sum()))
    put(out, 'b1', [kf(1, j) for j in range(14)]); put(out, 'b2', b2); put(out, 'b3pre', b3pre); put(out, 'b3post', b3post)
    put(out, 'b4', [kf(4, j) for j in range(12)]); put(out, 'stand', [kf(4, 11)] * 13); put(out, 'held', [keyed(b, mb), keyed(bo, mb)])
    stand = f'{out}/b1/k%04d.png:0'
    for part, cid, what in (('b1', 'rose_rst_b1', 'rst1-stand-A video frames 0 to 13: standing to A, the snake dangling from the near hand'),
                            ('b2', 'rose_rst_b2', 'rst2-A-A2 video, all 22 frames: the near hand drops and shakes while the snake whips side to side'),
                            ('b3pre', 'rose_rst_b3pre', 'rst3-A-B video frames 0 to 4: A to B, the snake still in the near hand'),
                            ('b3post', 'rose_rst_b3post', 'rst3-A-B video frames 5 to 13: the snake has left the hand (erased), A settling into B'),
                            ('b4', 'rose_rst_b4', 'rst4-B-stand video frames 0 to 11: B back to standing'),
                            ('stand', 'rose_rst_stand', 'rst4-B-stand video frame 11 held (13 copies): standing'),
                            ('held', 'rose_rst_held', 'rst-B cut-out and rst-Bopen cut-out (mouth closed, mouth open; two pictures for the lip sync)')):
        bake(out, part, cid, stand, what)
