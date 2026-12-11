#!/usr/bin/env python3
"""tools/clip-bake/gbp_bake.py (rosekf1f, card c-rosekf1, 2026-12-11): bake Rose's Giant Bubble-Gum POP! (gbp, live id giant_bubble_gum_pop, Candy Crusher Skill 1, 5.0 s) body clips from
Tom's keyframe bridges (sibling of csp_bake.py). Source: art/raw/keyframes/rose-candy-crusher/bridges/gbp<n>-<from>-<to>.mp4 and -matte.webm (H3 Max first-and-last-frame clips, Bria v3
cut-outs; studio_matte.py repairs and keys them) and the Bria cut-outs of the stills gbp-C and gbp-Copen (gbp-<name>-cut.png, 720 x 1280, mapped into the clip frame: scaled to 768 wide,
centre-cropped to 1344 high). The still tail of each bridge is cut, picked from the outline overlap with the picture the clip ends on (measured, frames count from 0 at 24 a second):
  b1    gbp1-stand-A 0 to 16   (standing to A: the gumball goes to her lips; .990 at 15, .995 at 16, the still tail 17 to 21 is cut; 17 pictures)
  holda gbp1-stand-A frame 16 repeated 4 times (A held 0.6 to 0.9 s, 4 pictures at 0.556x so it shows 13 a second)
  b2    gbp2-A-B 0 to 12       (A to B: the lean, eyes close, lips push to an O; .982 at 11, .990 at 12, the tail is cut; 13 pictures)
  holdb gbp2-A-B frame 12 repeated 14 times (B held 1.3 to 3.0 s while the game blows the bubble; 14 pictures at 0.343x so it shows 8.2 a second, over the 8 a second floor)
  b3    gbp3-B-C 0 to 17       (B to C: she straightens, eyes open, closed-lip smile, hands behind her back; .987 at 16, .989 at 17; every second picture of this video repeats the one before; 18 pictures)
  held  gbp-C cut-out and gbp-Copen cut-out (mouth closed, mouth open; two pictures for the lip sync; the open picture takes C's outline). .986 against the last picture of b3 and .999 with each other
  b4    gbp4-C-stand 1 to 16   (C to standing: the hands come out from behind her back and clasp at her waist; .993 at 15; picture 0 repeats C and is cut; 16 pictures)
Eyes: the video's own blinks are kept. The three props (rose/gbp_bubble, rose/gbp_pop, rose/gbp_goo) are Tom's flat #808080 pictures, keyed free by bake_stage.py (--bg flatkey).
Usage (repo root): python3 -I tools/clip-bake/gbp_bake.py <work dir>"""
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
    """A Bria cut-out of a 720 x 1280 still, mapped into the clip frame (768 x 1344) and keyed on exact #FF00FF. Returns (rgba, alpha mask)."""
    a = Image.open(f'{BR}/gbp-{name}-cut.png').convert('RGBA').resize((768, 1365), Image.LANCZOS).crop((0, 10, 768, 1354)); a = np.array(a)
    return a, a[..., 3] > 127

def keyed(a, m):
    out = np.zeros(a.shape[:2] + (3,), np.uint8); out[...] = MAG; out[m] = a[m][:, :3]; return out

def put(out, part, frames):
    d = os.path.join(out, part); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, a in enumerate(frames): Image.fromarray(a).save(f'{d}/k{i + 1:04d}.png')

def bake(out, part, cid, stand, what):
    n = len(glob.glob(f'{out}/{part}/k*.png'))
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_clip.py'), f'{out}/{part}/k%04d.png', cid, 'rose', '--first', '0', '--last', str(n - 1), '--step', '1', '--fps', '24',
                    '--kind', 'state', '--fig-rows', '99', '--key', 'exact', '--stand', stand, '--tag', TAG, '--stamp', f"{TAG}: {what} (tools/clip-bake/gbp_bake.py; Tom's keyframes, Bria cut-outs)"], check=True, cwd=ROOT)

PROPS = (('gbp-prop-bubble.png', 'rose/gbp_bubble'), ('gbp-prop-pop.png', 'rose/gbp_pop'), ('gbp-prop-goo.png', 'rose/gbp_goo'))

if __name__ == '__main__':
    work = os.path.abspath(sys.argv[1]); os.makedirs(work, exist_ok=True); out = os.path.join(work, 'gbp')
    d1, d2, d3, d4 = (decode(work, n) for n in ('gbp1-stand-A', 'gbp2-A-B', 'gbp3-B-C', 'gbp4-C-stand')); fr = lambda d, i: load(f'{d}/k{i + 1:04d}.png')
    c, mc = cut_frame('C'); co, mco = cut_frame('Copen')
    print('held: C alpha %d px, Copen alpha %d px, differ %d px (Copen takes C\'s outline)' % (mc.sum(), mco.sum(), (mc ^ mco).sum()))
    put(out, 'b1', [fr(d1, i) for i in range(0, 17)]); put(out, 'holda', [fr(d1, 16)] * 4)
    put(out, 'b2', [fr(d2, i) for i in range(0, 13)]); put(out, 'holdb', [fr(d2, 12)] * 14)
    put(out, 'b3', [fr(d3, i) for i in range(0, 18)]); put(out, 'held', [keyed(c, mc), keyed(co, mc)])
    put(out, 'b4', [fr(d4, i) for i in range(1, 17)])
    stand = f'{out}/b1/k%04d.png:0'
    for part, cid, what in (('b1', 'rose_gbp_b1', 'gbp1-stand-A video frames 0 to 16: standing to A, the pink gumball goes from her hand to her lips; the still tail is cut'),
                            ('holda', 'rose_gbp_holda', 'gbp1-stand-A video frame 16 held (4 copies): A, fingertips on her closed lips'),
                            ('b2', 'rose_gbp_b2', 'gbp2-A-B video frames 0 to 12: A to B, she leans, her eyes close and her lips push to an O; the still tail is cut'),
                            ('holdb', 'rose_gbp_holdb', 'gbp2-A-B video frame 12 held (14 copies): B, eyes closed, lips in an O, while the game blows the bubble'),
                            ('b3', 'rose_gbp_b3', 'gbp3-B-C video frames 0 to 17: B to C, she straightens, her eyes open, a closed-lip smile, hands behind her back; the still tail is cut'),
                            ('held', 'rose_gbp_held', 'gbp-C cut-out and gbp-Copen cut-out (mouth closed, mouth open; two pictures for the lip sync)'),
                            ('b4', 'rose_gbp_b4', 'gbp4-C-stand video frames 1 to 16: C to standing, the hands come out from behind her back and clasp at her waist; the first picture repeats C and is cut')):
        bake(out, part, cid, stand, what)
    for pic, key in PROPS:
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'bake_stage.py'), f'{KF}/{pic}', key, '--kind', 'prop', '--bg', 'flatkey', '--px', '512', '--tag', TAG], check=True, cwd=ROOT)
