"""tools/clip-bake/cb_frames.py: the frame sets of Cartridge Blow's body clips (polishloop6h, card c-polishloop6), from the Bria cut-outs (batch-03 jobs 61, 73, 62, 63).
  up:     cb-up video frames 11 to 38 (the cartridge rises to his chest; the white flash at 0.0 s covers the cut from his standing pose, rule E58);
  blow:   cb-blow frames 0 to 38 as made: the cut-out removed the faint grey puff the video drew (frames 15 to 28), so the whole clip is clean (looked at);
  lower:  cb-lower frames 0 to 38;
  cough:  two pictures for the line's lip sync: cb-lower's last frame (studio-tom-cb-D.png, mouth closed) and the same frame with studio-tom-cb-Dtalk.png's open
          mouth pasted where the two pictures differ (tools/clip-bake/mouthpaste.py, pixel-locked, rule E55);
  settle: cb-down frames 0 to 38, and settle_talk: the same frames with studio-tom-cb-Dtalk.png's open mouth pasted on each (mouthpaste.py finds the face in every
          frame), so he finishes the line while the cartridge comes down (critic round 2: one frozen chest hold for 4 s).
Usage: python3 -I tools/clip-bake/cb_frames.py <dir with keyed cb-up, cb-blow, cb-lower, cb-down> <out dir>   (keyed dirs from studio_matte.py frames)"""
import sys, os, shutil
import numpy as np
from PIL import Image
src, out = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import mouthpaste
R = os.path.join(HERE, '..', '..', 'art', 'raw', 'stage')
def take(clip, part, frames):
    os.makedirs(os.path.join(out, part), exist_ok=True)
    for k, f in enumerate(frames): shutil.copy(f'{src}/{clip}/k{f + 1:04d}.png', f'{out}/{part}/k{k + 1:04d}.png')
    print(part, len(frames), 'pictures')
take('cb-up', 'up', range(11, 39)); take('cb-blow', 'blow', range(0, 39)); take('cb-lower', 'lower', range(0, 39)); take('cb-down', 'settle', range(0, 39))
os.makedirs(os.path.join(out, 'cough'), exist_ok=True)
closed = np.array(Image.open(f'{src}/cb-lower/k0039.png').convert('RGB'))
op, s, mv = mouthpaste.paste_mouth(closed, os.path.join(R, 'studio-tom-cb-Dtalk.png'), os.path.join(R, 'studio-tom-cb-D.png'))
print('cough: face found at scale %.3f, score %.3f' % (s, mv))
Image.fromarray(closed).save(f'{out}/cough/k0001.png'); Image.fromarray(op).save(f'{out}/cough/k0002.png')
os.makedirs(os.path.join(out, 'settle_talk'), exist_ok=True); worst = 1
for f in range(39):
    fr = np.array(Image.open(f'{src}/cb-down/k{f + 1:04d}.png').convert('RGB'))
    op, s2, mv2 = mouthpaste.paste_mouth(fr, os.path.join(R, 'studio-tom-cb-Dtalk.png'), os.path.join(R, 'studio-tom-cb-D.png')); worst = min(worst, mv2)
    Image.fromarray(op).save(f'{out}/settle_talk/k{f + 1:04d}.png')
print('settle_talk 39 pictures, worst face match %.3f' % worst)
