#!/usr/bin/env python3
"""tools/clip-bake/bas_bake.py (rosekf11, card c-rosekf11, 2026-12-11): bake Rose's Backup-Lamby Bait & Switch, turn 1 (bas, live id backup_lamby_bait_and_switch, Prankster Skill 4, 7.0 s) from Tom's keyframes.
Source: art/raw/keyframes/rose-prankster/bridges/bas<n>-<from>-<to> (.mp4 and -matte.webm; Bria v3 cut-out, keyed by studio_matte.py) and the Bria cut-outs bas-<A|Aopen|B|C>-cut.png.
Picks (frames count from 0 at 24 a second; the still tail of a bridge is cut where its outline overlaps the held still by 0.975 or more):
  b1     bas1-stand-A 0 to 19   (standing to A, the lamb pulled from behind her back into both arms)
  b2     bas2-A-B 0 to 18       (A to B; the lamb leaves both hands at picture 12 and every picture from 12 on has the lamb erased, the game flies it)
  b3     bas3-B-C 0 to 12       (B to C, the squat with a finger at her lips)
  b4     bas4-C-stand 0 to 12   (C back to standing)
  stand  bas4-C-stand 12 repeated 13 times
  holdA  bas-A cut-out and bas-Aopen cut-out (mouth closed, mouth open: the lip sync of the spoken line)
  holdB  bas-B cut-out x 13     holdC  bas-C cut-out x 13
Usage (repo root): python3 -I tools/clip-bake/bas_bake.py <work dir>"""
import sys, os, subprocess, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
BR = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-prankster', 'bridges')
TAG = 'rosesize1'; MAG = np.array([255, 0, 255]); RELEASE = 12
load = lambda p: np.array(Image.open(p).convert('RGB'))
ismag = lambda f: (f[..., 0] == 255) & (f[..., 1] == 0) & (f[..., 2] == 255)

def decode(work, name):
    d = os.path.join(work, name)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', f'{BR}/{name}-matte.webm', f'{BR}/{name}.mp4', d], check=True)
    return d

def biggest(f):
    m = ~ismag(f); lab, k = nd.label(m)
    if k < 2: return f
    big = 1 + int(np.argmax([(lab == l).sum() for l in range(1, k + 1)])); g = f.copy(); g[(lab != big) & m] = MAG; return g

def cream(f):
    r, g, b = [f[..., i].astype(int) for i in range(3)]
    return (np.minimum(np.minimum(r, g), b) > 175) & ((np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)) < 40) & ~ismag(f)

def erase_lamb(k):
    """the lamb has left her hands: remove every cream blob far out at the left of her torso (her shirt print, teeth and eyes are at the torso, the lamb is 120 pixels or more out to the left)"""
    r, g, b = [k[..., i].astype(int) for i in range(3)]
    blue = (b > r + 40) & (b > g + 10) & ~ismag(k); tx = np.where(blue)[1].mean()
    m = cream(k); lab, n = nd.label(nd.binary_closing(m, iterations=2)); out = k.copy(); cnt = 0
    for l in range(1, n + 1):
        c = lab == l
        if int(c.sum()) < 40: continue
        cy, cx = np.where(c)
        if cy.mean() > k.shape[0] * 0.6 or cx.mean() > tx - 120: continue
        gm = nd.binary_dilation(c, iterations=3) & ~ismag(k); out[gm] = MAG; cnt += int(gm.sum())
    r, g, b = [out[..., i].astype(int) for i in range(3)]
    grey = (np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b) < 55) & (np.minimum(np.minimum(r, g), b) > 90) & ~ismag(out)   # the lamb's grey shading and fringe
    grey[:, int(tx - 100):] = False; grey[int(k.shape[0] * 0.6):] = False
    gm = nd.binary_dilation(grey, iterations=2) & ~ismag(out); gm[:, int(tx - 100):] = False; out[gm] = MAG; cnt += int(gm.sum())
    return biggest(out), cnt

def cut_frame(name):
    a = np.array(Image.open(f'{BR}/bas-{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)))
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len([f for f in os.listdir(f'{out}/{part}') if f.startswith('k')])
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'rose', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/bas_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'bas')
    N = {1: 'bas1-stand-A', 2: 'bas2-A-B', 3: 'bas3-B-C', 4: 'bas4-C-stand'}
    K = {i: decode(work, n) for i, n in N.items()}
    kf = lambda i, j: biggest(load(f'{K[i]}/k{j + 1:04d}.png'))
    b2 = []; gone = []
    for j in range(19):
        f = kf(2, j)
        if j >= RELEASE: f, n = erase_lamb(f); gone.append(n)
        b2.append(f)
    print('b2 lamb pixels erased per picture from', RELEASE, ':', gone)
    s = {n: cut_frame(n) for n in ('A', 'Aopen', 'B', 'C')}
    print('held: A %d px, Aopen %d, differ %d; B %d; C %d' % (s['A'][1].sum(), s['Aopen'][1].sum(), (s['A'][1] ^ s['Aopen'][1]).sum(), s['B'][1].sum(), s['C'][1].sum()))
    put(out, 'b1', [kf(1, j) for j in range(20)]); put(out, 'b2', b2); put(out, 'b3', [kf(3, j) for j in range(13)]); put(out, 'b4', [kf(4, j) for j in range(13)])
    put(out, 'stand', [kf(4, 12)] * 13)
    put(out, 'holdA', [keyed(s['A'][0], s['A'][1]), keyed(s['Aopen'][0], s['A'][1])])
    put(out, 'holdB', [keyed(s['B'][0], s['B'][1])] * 13); put(out, 'holdC', [keyed(s['C'][0], s['C'][1])] * 13)
    stand = f'{out}/b1/k%04d.png:0'
    for part, cid, what in (('b1', 'rose_bas_b1', 'bas1-stand-A video frames 0 to 19: standing to A, the lamb pulled from behind her back into both arms'),
                            ('b2', 'rose_bas_b2', 'bas2-A-B video frames 0 to 18: A to B, the lamb leaves her hands at picture 12 (erased from 12 on, the game flies it)'),
                            ('b3', 'rose_bas_b3', 'bas3-B-C video frames 0 to 12: B to C, the squat with a finger at her lips'),
                            ('b4', 'rose_bas_b4', 'bas4-C-stand video frames 0 to 12: C back to standing'),
                            ('stand', 'rose_bas_stand', 'bas4-C-stand video frame 12 held (13 copies): standing'),
                            ('holdA', 'rose_bas_holda', 'bas-A cut-out and bas-Aopen cut-out (mouth closed, mouth open; two pictures for the lip sync of Shh, stay put, Lamby!)'),
                            ('holdB', 'rose_bas_holdb', 'bas-B cut-out held (13 copies): arms out, empty'),
                            ('holdC', 'rose_bas_holdc', 'bas-C cut-out held (13 copies): the squat, a finger at her lips')):
        bake(out, part, cid, stand, what)
