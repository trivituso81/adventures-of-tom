"""tools/clip-bake/cc_frames.py: the frame sets of Four-Player Couch Co-Op's body clips (polishloop6h, card c-polishloop6), from the Bria cut-outs
(batch-03 jobs 65, 66, 76, 78, 77).
  in:    cc-up video frames 13 to 38 (the controller comes up; the opening white flash covers the cut from his standing pose, rule E58);
  hype:  lip sync pair on A: cc-up's last frame (studio-tom-cc-A.png, mouth closed) and the same frame with studio-tom-cc-Atalk.png's open mouth (mouthpaste.py);
  drop:  cc-drop frames 0 to 38 (A to the hunch B);
  mash:  cc-mash frames 0 to 38 (B to B2, played forward then backward by the game);
  pop:   cc-pop frames 0 to 12 only (made in reverse from C; the game plays them backward, the arms finishing their rise into the V). The clip's frames 13 to 15 turn
         the controller see-through (critic, rev 3, third fail), so the jump from the hunch is hidden behind the game's white flash at 3.40 s;
  star:  lip sync pair on C: cc-pop's first frame (studio-tom-cc-C.png, closed) and the same frame with studio-tom-cc-Ctalk.png's open mouth;
  out:   cc-down frames 0 to 38 (C to his standing pose holding the controller low; the closing white flash takes it away).
Usage: python3 -I tools/clip-bake/cc_frames.py <dir with keyed cc-up, cc-drop, cc-mash, cc-pop, cc-down> <out dir>"""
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
take('cc-up', 'in', range(13, 39)); pair('hype', 'cc-up', 38, 'studio-tom-cc-Atalk.png', 'studio-tom-cc-A.png')
take('cc-drop', 'drop', range(0, 39)); take('cc-mash', 'mash', range(0, 39)); take('cc-pop', 'pop', range(0, 13))
pair('star', 'cc-pop', 0, 'studio-tom-cc-Ctalk.png', 'studio-tom-cc-C.png'); take('cc-down', 'out', range(0, 39))
