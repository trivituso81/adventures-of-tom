#!/usr/bin/env python3
"""tools/clip-bake/dmb_bake.py (deedeekf1f, card c-deedeekf1, 2026-12-11): bake Deedee's Registered Nut Skill 1, Deedee Makes It Better (move id deedee_makes_it_better, 5.0 s), body clips from
Tom's keyframe bridges and stills. Sources (all free trims, nothing regenerated): art/raw/clips/dmb1-idle-A-trim16.mp4 (Bridge 1 first 16 pictures), dmb2a-A-M-trim12.mp4 (12), dmb2b-M-B-trim11.mp4 (11),
dmb3-B-idle-trim15.mp4 (15), each with its Bria v3 matte (-matte.webm; studio_matte.py repairs and keys it), and the Bria cut-outs of the stills (art/raw/keyframes/deedee-registered-nut/matted/dmb-A-cut.png,
dmb-Aopen-cut.png, dmb-B-cut.png, 720 x 1280). The videos are 768 x 1344 = the 720 x 1280 keyframe scaled 1.0667x and cropped 10.5 px top and bottom, so a still is put into the clip frame the same way
(scaled to 768 wide, 1365 high, rows 10 to 1354) and the figure keeps one size from video to still.
  b1     deedee_dmb_b1     16 pictures, standing to A (the outline of dmb-A)
  b2a    deedee_dmb_b2a    12 pictures, A to the middle keyframe M (the palm kiss)
  b2b    deedee_dmb_b2b    11 pictures, M to B (hand lowers to palm up under the chin)
  b3     deedee_dmb_b3     15 pictures, B back to standing
  helda  deedee_dmb_helda  dmb-A and dmb-Aopen cut-outs (mouth closed, mouth open; Aopen takes A's outline): two pictures for the lip sync of the line
  heldb  deedee_dmb_heldb  dmb-B cut-out, two copies at 1 picture a second (B held)
Usage (repo root): python3 -I tools/clip-bake/dmb_bake.py <work dir>"""
import sys, os, subprocess, glob, shutil
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
KF = os.path.join(ROOT, 'art', 'raw', 'keyframes', 'deedee-registered-nut', 'matted'); CL = os.path.join(ROOT, 'art', 'raw', 'clips')
TAG = 'deedeekf1f'; MAG = np.array([255, 0, 255]); FIG_ROWS = '99.8'   # Deedee's standing figure in the game's battle idle measures 99 to 100 rows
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
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'deedee', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', str(fps),
                    '--kind', 'state', '--fig-rows', FIG_ROWS, '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/dmb_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'dmb')
    names = ('dmb1-idle-A-trim16', 'dmb2a-A-M-trim12', 'dmb2b-M-B-trim11', 'dmb3-B-idle-trim15'); counts = (16, 12, 11, 15)
    ds = [decode(work, n) for n in names]; fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    for d, c in zip(ds, counts): assert len(glob.glob(d + '/k*.png')) == c, (d, c)
    a, ma = cut_frame('dmb-A'); ao, mao = cut_frame('dmb-Aopen'); b, mb = cut_frame('dmb-B')
    print('held: A alpha %d px, Aopen alpha %d px, differ %d px (Aopen takes A\'s outline)' % (ma.sum(), mao.sum(), (ma ^ mao).sum()))
    for part, d, c in zip(('b1', 'b2a', 'b2b', 'b3'), ds, counts): put(out, part, [fr(d, i) for i in range(c)])
    put(out, 'helda', [keyed(a, ma), keyed(ao, ma)]); put(out, 'heldb', [keyed(b, mb)] * 2)
    stand = f'{ds[0]}/k0001.png:0'
    for part, cid, what in (('b1', 'deedee_dmb_b1', 'dmb1 video pictures 1 to 16 (bridge 1, tail trimmed): standing to A'),
                            ('b2a', 'deedee_dmb_b2a', 'dmb2a video pictures 1 to 12 (bridge 2a, tail trimmed): A to the palm-kiss middle keyframe'),
                            ('b2b', 'deedee_dmb_b2b', 'dmb2b video pictures 1 to 11 (bridge 2b, tail trimmed): the middle keyframe to B, hand palm up under the chin'),
                            ('b3', 'deedee_dmb_b3', 'dmb3 video pictures 1 to 15 (bridge 3, tail trimmed): B back to standing'),
                            ('helda', 'deedee_dmb_helda', 'dmb-A and dmb-Aopen cut-outs (mouth closed, mouth open; two pictures for the lip sync of the line)'),
                            ('heldb', 'deedee_dmb_heldb', 'dmb-B cut-out (two copies, 1 picture a second): B held')):
        bake(out, part, cid, stand, what, 1 if part == 'heldb' else 24)
    # joins: outline overlap (intersection over union of the alpha) of the last picture of one part and the first of the next
    def mask(d, i): return (load(f'{d}/k{i + 1:04d}.png') != MAG).any(2)
    def iou(x, y): return float((x & y).sum() / max(1, (x | y).sum()))
    b1, b2a, b2b, b3 = ds
    J = [('standing(b1 first) to b1', mask(b1, 0), mask(b1, 0)), ('b1 last to A held', mask(b1, 15), ma), ('A held to b2a first', ma, mask(b2a, 0)),
         ('b2a last to b2b first (dmb-M)', mask(b2a, 11), mask(b2b, 0)), ('b2b last to B held', mask(b2b, 10), mb), ('B held to b3 first', mb, mask(b3, 0)),
         ('b3 last to standing(b1 first)', mask(b3, 14), mask(b1, 0))]
    for n, x, y in J: print('JOIN %-34s overlap %.4f %s' % (n, iou(x, y), 'OK' if iou(x, y) >= .95 else 'BELOW 0.95'))
