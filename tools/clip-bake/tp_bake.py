#!/usr/bin/env python3
"""tools/clip-bake/tp_bake.py (tpcar1, card t-polish5-fix, 2026-12-10): rebake tom/carclip (Tarmac Porsche Transfer, Tom Capstone) from the three passed rev 2 H3 Max clips
(batch-02 jobs 17 arrives, 18 door opens (take B, the retry), 20 Tom gets out; art/raw/clips/tom-car-*.mp4) with the same picture plan as the first bake, so the ms keys of the move stay right:
  pictures 0 to 16   clip 17, 17 pictures spread over its 56 frames (the arrival; the car stops on the last)
  pictures 17 to 26  clip 18, frames 8, 10 ... 26 (the closed car, the rear door swings open; 10 pictures)
  pictures 27 to 41  clip 20, frames 6, 8 ... 30, 34, 38 (Tom steps out; 15 pictures)
  picture 42         the empty open car (the hand-off picture; see empty_car)
Free keying before the bake: every frame keeps only its real figure (the car and Tom): pixels far from magenta, parts under 400 pixels dropped, 3 px dilation; the faint pinkish glow of the headlights and the pink edge fringe become exact #FF00FF, and magenta spill inside the figure (the glass, thin edges) is darkened to smoked grey-brown.
The composite (24 fps, lossless) is cut by bake_stage.py, which keeps it as art/raw/stage/tom-carclip.mp4 (--bg magentafill --px 448 --step 1).
Usage (repo root): python3 -I tools/clip-bake/tp_bake.py"""
import os, sys, subprocess, tempfile, glob
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); RAW = os.path.join(ROOT, 'art', 'raw')
def frames(mp4, d):
    os.makedirs(d, exist_ok=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp4, d + '/f%02d.png'], check=True)
    return [np.array(Image.open(p).convert('RGB')) for p in sorted(glob.glob(d + '/f*.png'))]
def clean(a):
    far = np.abs(a.astype(int) - (255, 0, 255)).sum(2) > 180      # the figure: well away from magenta (a pink glow is only slightly away)
    lab, k = nd.label(far); keep = np.zeros_like(far)
    for l in range(1, k + 1):
        m = lab == l
        if m.sum() >= 400: keep |= m
    keep = cv2.dilate(keep.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2).astype(bool)
    keep = nd.binary_fill_holes(keep) & (nd.binary_fill_holes(keep) | keep)
    a = a.copy(); ai = a.astype(int); mag = keep & ((np.minimum(ai[..., 0], ai[..., 2]) - ai[..., 1]) > 40)   # magenta spill on the glass and at the edges: darkened to a smoked grey-brown
    v = (ai[..., 1] * 0.9 + 14)[mag]; a[mag] = np.stack([v * 1.05, v * 0.95, v * 0.9], 1).clip(0, 255).astype(np.uint8)
    out = np.empty_like(a); out[...] = (255, 0, 255); out[keep] = a[keep]; return out
def empty_car(ref):
    """The empty open car: picture 27 of the first bake (art/raw/stage/tom-carclip-empty-r1.png, the same car, a clean render with nobody in the doorway) laid on the new car by the car body (a scale and shift found by ORB features left of Tom; it came out 1.002 and 2 px)."""
    old = np.array(Image.open(f'{RAW}/stage/tom-carclip-empty-r1.png').convert('RGB'))
    car = lambda a: np.abs(a.astype(int) - (255, 0, 255)).sum(2) > 180
    left = np.arange(ref.shape[1])[None, :] < 640
    orb = cv2.ORB_create(4000)
    k1, d1 = orb.detectAndCompute(cv2.cvtColor(old, cv2.COLOR_RGB2GRAY), (car(old) & left).astype(np.uint8) * 255)
    k2, d2 = orb.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_RGB2GRAY), (car(ref) & left).astype(np.uint8) * 255)
    ms = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2), key=lambda x: x.distance)[:300]
    M, inl = cv2.estimateAffinePartial2D(np.float32([k1[x.queryIdx].pt for x in ms]), np.float32([k2[x.trainIdx].pt for x in ms]), method=cv2.RANSAC, ransacReprojThreshold=3)
    assert inl.sum() > 100 and abs(M[0, 0] - 1) < 0.02, (M, inl.sum())
    return cv2.warpAffine(old, M, (ref.shape[1], ref.shape[0]), flags=cv2.INTER_LANCZOS4, borderValue=(255, 0, 255))
if __name__ == '__main__':
    t = tempfile.mkdtemp()
    c17 = frames(f'{RAW}/clips/tom-car-arrive.mp4', t + '/a'); c18 = frames(f'{RAW}/clips/tom-car-dooropen.mp4', t + '/b'); c20 = frames(f'{RAW}/clips/tom-car-tomout.mp4', t + '/c')
    p17 = [int(round(x)) for x in np.linspace(0, len(c17) - 1, 17)]
    seq = [c17[i] for i in p17] + [c18[i] for i in range(8, 27, 2)] + [c20[i] for i in list(range(6, 31, 2)) + [34, 38]]
    seq.append(empty_car(seq[-1]))   # picture 42: the empty open car (the hand-off: Tom's own clip is drawn over his place at the same moment)
    assert len(seq) == 43, len(seq)
    d = t + '/seq'; os.makedirs(d)
    for i, a in enumerate(seq): Image.fromarray(clean(a)).save(f'{d}/p{i + 1:03d}.png')
    out = '/tmp/tom-carclip.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', d + '/p%03d.png', '-c:v', 'libx264', '-crf', '0', '-pix_fmt', 'yuv444p', out], check=True)
    os.makedirs('/tmp/tpseq', exist_ok=True)
    for i in range(43): os.replace(f'{d}/p{i + 1:03d}.png', f'/tmp/tpseq/p{i + 1:03d}.png')
    print('composite', out)
