"""tools/clip-bake/ct_frames.py: the frame sets of Controller Toss's three body clips (polishloop6h, card c-polishloop6), from the Bria cut-outs.
  windup: ct-slip video frames 0 to 8 (the controller drawn back by his head);
  slip:  ct-slip video frames 8 to 24, the whole swing on screen and the arm settled at full reach (critic round 1: "no swing is ever on screen"); release at video frame 17 (picture 9);
         from frame 17 on only the figure is kept (the bits of the flying controller at the frame's edge are dropped: the game draws the controller from the release).
  hold:  two pictures for the line's lip sync: ct-slip's last frame (mouth closed, the clip ends on studio-tom-ct-Bclosed.png) and the same frame with the open
         mouth of studio-tom-ct-B.png pasted where the two pictures differ (the mouth only), found by matching the closed picture to the frame (pixel-locked, rule E55).
  settle: ct-down video frames 0 to 38 as made, and settle_talk: the same frames with the open mouth of studio-tom-ct-B.png pasted on each (mouthpaste.py finds the face
          in every frame), so the last words of the line can be said while the arm comes down (critic round 2: the empty arm held too long).
Usage: python3 -I tools/clip-bake/ct_frames.py <keyed ct-slip dir> <keyed ct-down dir> <out dir>   (keyed dirs from studio_matte.py frames; writes out/windup, out/slip, out/hold, out/settle)"""
import sys, os, shutil
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
slip, down, out = sys.argv[1:4]
MAG = np.array([255, 0, 255])
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'art', 'raw', 'stage')
load = lambda p: np.array(Image.open(p).convert('RGB'))
for d in ('windup', 'slip', 'hold', 'settle'): os.makedirs(os.path.join(out, d), exist_ok=True)

def figure_only(a):
    """keep the largest piece of the figure (and anything touching it); drop loose bits."""
    fig = ~np.all(a == MAG, axis=2); lab, n = ndi.label(fig)
    if n <= 1: return a
    sizes = ndi.sum(fig, lab, range(1, n + 1)); keep = 1 + int(np.argmax(sizes))
    b = a.copy(); b[(lab != keep) & fig] = MAG; return b

for k, f in enumerate(range(0, 9)): Image.fromarray(load(f'{slip}/k{f + 1:04d}.png')).save(f'{out}/windup/k{k + 1:04d}.png')
PICK = list(range(8, 25))
for k, f in enumerate(PICK):
    a = load(f'{slip}/k{f + 1:04d}.png')
    if f >= 17: a = figure_only(a)
    Image.fromarray(a).save(f'{out}/slip/k{k + 1:04d}.png')
print('windup 9 pictures; slip', len(PICK), 'pictures, release at picture', PICK.index(17))

# hold: closed = ct-slip's last frame; open = its mouth from studio-tom-ct-B.png (tools/clip-bake/mouthpaste.py)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mouthpaste
closed = load(f'{slip}/k0039.png')
op, s, mv = mouthpaste.paste_mouth(closed, os.path.join(R, 'studio-tom-ct-B.png'), os.path.join(R, 'studio-tom-ct-Bclosed.png'))
print('face found at scale %.3f, score %.3f' % (s, mv))
Image.fromarray(closed).save(f'{out}/hold/k0001.png'); Image.fromarray(op).save(f'{out}/hold/k0002.png')
os.makedirs(os.path.join(out, 'settle_talk'), exist_ok=True); worst = 1
for f in range(39):
    shutil.copy(f'{down}/k{f + 1:04d}.png', f'{out}/settle/k{f + 1:04d}.png')
    fr = load(f'{down}/k{f + 1:04d}.png'); op, s2, mv2 = mouthpaste.paste_mouth(fr, os.path.join(R, 'studio-tom-ct-B.png'), os.path.join(R, 'studio-tom-ct-Bclosed.png')); worst = min(worst, mv2)
    Image.fromarray(op).save(f'{out}/settle_talk/k{f + 1:04d}.png')
print('settle_talk 39 pictures, worst face match %.3f' % worst)
print('hold 2 pictures (closed, open); settle 39')
