"""tools/clip-bake/sg_frames.py: the frame sets of Strategy-Guide Bookmark's body clips (polishloop6h, card c-polishloop6), from the Bria cut-outs
(batch-03 jobs 64, 74, 75).
  up:    sg-up video frames 0 to 38 (the guide comes up and snaps open at his chest; the opening white flash puts it in his hand, rule E58);
  read:  lip sync pair on A: sg-up's last frame (studio-tom-sg-A.png, closed) and the same frame with studio-tom-sg-Atalk.png's open mouth (mouthpaste.py);
  pivot: sg-pivot frames 1 to 38 (his head snaps to the monster; Tom's answer on t-polish6-pivot keeps the reveal in the reading pose);
  this:  lip sync pair on B: sg-pivot's last frame (studio-tom-sg-B.png, closed) and the same frame with studio-tom-sg-Bopen.png's open grin;
  stow:  sg-stow frames 0 to 38 (the guide shuts and comes down; the closing white flash takes it away).
Usage: python3 -I tools/clip-bake/sg_frames.py <dir with keyed sg-up, sg-pivot, sg-stow> <out dir>"""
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
def pair(part, clip, frame, open_png, closed_png):
    os.makedirs(os.path.join(out, part), exist_ok=True)
    closed = np.array(Image.open(f'{src}/{clip}/k{frame + 1:04d}.png').convert('RGB'))
    op, s, mv = mouthpaste.paste_mouth(closed, os.path.join(R, open_png), os.path.join(R, closed_png))
    print('%s: face found at scale %.3f, score %.3f' % (part, s, mv))
    Image.fromarray(closed).save(f'{out}/{part}/k0001.png'); Image.fromarray(op).save(f'{out}/{part}/k0002.png')
take('sg-up', 'up', range(0, 39)); pair('read', 'sg-up', 38, 'studio-tom-sg-Atalk.png', 'studio-tom-sg-A.png')
take('sg-pivot', 'pivot', range(1, 39)); pair('this', 'sg-pivot', 38, 'studio-tom-sg-Bopen.png', 'studio-tom-sg-B.png'); take('sg-stow', 'stow', range(0, 39))
