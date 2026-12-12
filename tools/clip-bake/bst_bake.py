#!/usr/bin/env python3
"""tools/clip-bake/bst_bake.py (rosekf13, card c-rosekf13, 2026-12-11): bake Rose's Backup-Lamby Snuggle Tuck (bst, live id backup_lamby_snuggle_tuck, Lamby Lover Skill 2, 5.0 s) from Tom's keyframes.
Source: art/raw/keyframes/rose-lamby-lover/bridges/ (the three raw bridges are art/raw/clips/bst-bridge<n>-*-t1.mp4, the Bria v3 mattes are bst<n>-*-matte.webm, B3 is the trimmed copy
bst3-B-stand-trim15.mp4, Tom 12-11 11:14: frames 0 to 14) and the Bria cut-outs art/raw/keyframes/rose-lamby-lover/matted/bst-<A|Aopen|B>.png.
Picks (frames count from 0 at 24 a second; a bridge's still tail is cut where its outline overlaps the held still by 0.975 or more):
  b1     bst1-stand-A 0 to 18   (standing to A, the lamb from behind her back into both arms)
  b2     bst2-A-B 0 to 18       (A to B; the lamb is let go and pops up, it is in her hands until picture 10 and the video lamb plays unchanged through picture 10; from picture 11 on it is
                                 erased and the game draws it)
  b3     bst3-B-stand 0 to 14   (B back to standing, the 15 pictures of the trim; the static hold after it is gone)
  stand  bst3-B-stand 14 repeated 13 times
  holdA  bst-A cut-out and bst-Aopen cut-out (mouth closed, mouth open: the lip sync of the draft line)
  holdB  bst-B cut-out x 13
The lamb in this video is shaded cream wool (median of the lowest channel 188), so the white rule of bake_clip.py --erase does not hold it. It is taken out by geometry: pictures 13 to 17 it is a
separate piece (only the biggest piece stays); in pictures 11 and 12 it still touches her bow, so what the next picture's head (lined up by its own overlap, rows below the lamb) does not contain is
removed, and the part of her head the lamb covered (the left tail of the bow, the ruffle) is laid back from the next picture. Her hands, which differ from picture 13, are below row 540 and never touched.
Usage (repo root): python3 -I tools/clip-bake/bst_bake.py <work dir>"""
import sys, os, subprocess, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
BR = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-lamby-lover', 'bridges')
MT = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'rose-lamby-lover', 'matted')
RAW = {1: os.path.join(ROOT, 'art', 'raw', 'clips', 'bst-bridge1-stand-A-t1.mp4'), 2: os.path.join(ROOT, 'art', 'raw', 'clips', 'bst-bridge2-A-B-t1.mp4'), 3: os.path.join(BR, 'bst3-B-stand-trim15.mp4')}
MATTE = {1: 'bst1-stand-A-matte.webm', 2: 'bst2-A-B-matte.webm', 3: 'bst3-B-stand-trim15-matte.webm'}
TAG = 'rosesize1'; MAG = np.array([255, 0, 255]); RELEASE = 11; ROWS = 540
load = lambda p: np.array(Image.open(p).convert('RGB'))
ismag = lambda f: (f[..., 0] == 255) & (f[..., 1] == 0) & (f[..., 2] == 255)

def decode(work, n):
    d = os.path.join(work, 'k%d' % n)
    if not os.path.isdir(d):
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'studio_matte.py'), 'frames', os.path.join(BR, MATTE[n]), RAW[n], d], check=True)
    return d

def biggest(f):
    m = ~ismag(f); lab, k = nd.label(m)
    if k < 2: return f, 0
    big = 1 + int(np.argmax([(lab == l).sum() for l in range(1, k + 1)])); g = f.copy(); rem = m & (lab != big); g[rem] = MAG; return g, int(rem.sum())

def figmask(f):
    m = ~ismag(f); lab, k = nd.label(m); return lab == 1 + int(np.argmax([(lab == l).sum() for l in range(1, k + 1)]))

def shift(m, dy, dx):
    o = np.zeros_like(m); H, W = m.shape
    ys = slice(max(dy, 0), H + min(dy, 0)); yd = slice(max(-dy, 0), H + min(-dy, 0)); xs = slice(max(dx, 0), W + min(dx, 0)); xd = slice(max(-dx, 0), W + min(-dx, 0))
    o[ys, xs] = m[yd, xd]; return o

def best_shift(ref, cur, rows=520):
    """the translation of the next picture's head that best covers this picture's, over the rows below the lamb"""
    best = (-1, 0, 0)
    for dy in range(-30, 31, 2):
        for dx in range(-30, 31, 2):
            s = shift(ref, dy, dx)[rows:]; c = cur[rows:]; v = (s & c).sum() / max(1, (s | c).sum())
            if v > best[0]: best = (v, dy, dx)
    return best

def cream(f):
    r, g, b = [f[..., i].astype(int) for i in range(3)]
    mn = np.minimum(np.minimum(r, g), b); mx = np.maximum(np.maximum(r, g), b)
    return (mn > 175) & ((mx - mn) < 50) & ~ismag(f)

def erase_touching(f, ref_f, fill_px=45):
    """the lamb still touches her head: remove what is not in her head of the next picture (lined up), then lay that head's pixels over the part the lamb covered"""
    ref = figmask(ref_f); cur = ~ismag(f); iou, dy, dx = best_shift(ref, cur)
    figA = shift(ref, dy, dx); creamA = shift(cream(ref_f), dy, dx); refRGB = np.roll(np.roll(ref_f, dy, 0), dx, 1)
    a = cur & ~nd.binary_dilation(figA, iterations=3); lab, k = nd.label(a); big = np.zeros_like(a)
    for l in range(1, k + 1):
        if (lab == l).sum() >= 60: big |= (lab == l)
    b = cream(f) & ~nd.binary_dilation(creamA, iterations=6)
    rem = nd.binary_dilation(big | b, iterations=2) & cur & ~figA; rem[ROWS:] = False
    out = f.copy(); out[rem] = MAG
    zone = nd.binary_dilation(rem, iterations=fill_px) & nd.binary_erosion(figA, iterations=1); zone[ROWS:] = False
    out[zone] = refRGB[zone]
    return out, int(rem.sum()), int(zone.sum()), (round(float(iou), 3), dy, dx)

def cut_frame(name):
    a = np.array(Image.open(os.path.join(MT, f'bst-{name}.png')).convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)))
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len([f for f in os.listdir(f'{out}/{part}') if f.startswith('k')])
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'rose', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/bst_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'bst')
    K = {i: decode(work, i) for i in (1, 2, 3)}
    kf = lambda i, j: load(f'{K[i]}/k{j + 1:04d}.png')
    b2 = [kf(2, j) for j in range(19)]
    # pictures 13 to 18: the lamb is a separate piece
    gone = {}
    for j in range(13, 19): b2[j], gone[j] = biggest(b2[j])
    # pictures 12 then 11: the lamb touches the bow; each is lined up to the one after it
    b2[12], n12, z12, i12 = erase_touching(b2[12], b2[13]); b2[11], n11, z11, i11 = erase_touching(b2[11], b2[12])
    print('b2 lamb pixels erased: picture 11 %d (head repainted %d px, overlap %s), 12 %d (repainted %d px, overlap %s), 13 to 18 %s' % (n11, z11, i11, n12, z12, i12, gone))
    for j in range(RELEASE, 19):   # nothing of the lamb is left: one piece only, and no cream piece anywhere above the hands
        assert nd.label(~ismag(b2[j]))[1] == 1, 'picture %d has a second piece' % j
    s = {n: cut_frame(n) for n in ('A', 'Aopen', 'B')}
    print('held: A %d px, Aopen %d, differ %d; B %d' % (s['A'][1].sum(), s['Aopen'][1].sum(), (s['A'][1] ^ s['Aopen'][1]).sum(), s['B'][1].sum()))
    put(out, 'b1', [kf(1, j) for j in range(19)]); put(out, 'b2', b2); put(out, 'b3', [kf(3, j) for j in range(15)]); put(out, 'stand', [kf(3, 14)] * 13)
    put(out, 'holdA', [keyed(s['A'][0], s['A'][1]), keyed(s['Aopen'][0], s['A'][1])]); put(out, 'holdB', [keyed(s['B'][0], s['B'][1])] * 13)
    stand = f'{out}/b1/k%04d.png:0'
    for part, cid, what in (('b1', 'rose_bst_b1', 'bst1-stand-A video frames 0 to 18: standing to A, the lamb brought from behind her back into both arms'),
                            ('b2', 'rose_bst_b2', 'bst2-A-B video frames 0 to 18: A to B, the lamb is popped up; the video lamb plays through picture 10 and is erased from picture 11 on (the game draws it)'),
                            ('b3', 'rose_bst_b3', 'bst3-B-stand video frames 0 to 14: B back to standing (the trimmed bridge, the static hold cut)'),
                            ('stand', 'rose_bst_stand', 'bst3-B-stand video frame 14 held (13 copies): standing'),
                            ('holdA', 'rose_bst_holda', 'bst-A cut-out and bst-Aopen cut-out (mouth closed, mouth open; two pictures for the lip sync of the draft line)'),
                            ('holdB', 'rose_bst_holdb', 'bst-B cut-out held (13 copies): both hands open and empty, looking up')):
        bake(out, part, cid, stand, what)
