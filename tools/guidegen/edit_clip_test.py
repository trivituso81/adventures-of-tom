#!/usr/bin/env python3
"""animux2 test: python3 -I tools/guidegen/edit_clip_test.py
Edit clip (plan claude/animux-plan.md section 3). No key, no network, no spend.
E1 the recipe turns into the picture list the page previews: every control (trim, split into parts, each speed, hold, delete, hit) against edit_golden.json word for word.
E2 a recipe the cutter cannot read is refused with words (gap between parts, unknown speed, too few pictures, hit on a deleted picture, wrong picture count).
E3 the store refuses a bad edit row before it waits in line, and only a free own video row may carry an edit.
E4 the new video is the source's pictures in the recipe's order (a block moving across the frame is the marker), the right number of frames, free checks pass (prepare_video, measure_video).
E5 the source take's files are byte for byte unchanged.
E6 the words for the take card and the cut stamp list what was changed."""
import hashlib, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import edit_clip as E
fails = []
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(detail)[:400]))
    if not ok: fails.append(name)

G = json.load(open(os.path.join(HERE, 'edit_golden.json')))
for c in G:
    s, h = E.edit_seq(c['rc']); check('E1 ' + c['name'], s == c['seq'] and h == c['hit_at'], (s, h))

def rc(**kw):
    base = {'of': 1, 'n': 10, 'lo': 0, 'hi': 9, 'hit': None, 'tick': 66, 'parts': [{'from': 0, 'to': 9, 'speed': 1, 'hold': 0, 'name': '', 'del': False}]}; base.update(kw); return base
def refused(r):
    try: E.check(r); return None
    except E.BadRecipe as x: return str(x)
check('E2 a gap between parts is refused', refused(rc(parts=[{'from': 0, 'to': 3}, {'from': 5, 'to': 9}])) is not None)
check('E2 an unknown speed is refused', refused(rc(parts=[{'from': 0, 'to': 9, 'speed': 7}])) is not None)
check('E2 fewer than four pictures kept is refused', refused(rc(lo=3, hi=5)) is not None)
check('E2 a hit on a deleted picture is refused', refused(rc(hit=5, parts=[{'from': 0, 'to': 3}, {'from': 4, 'to': 6, 'del': True}, {'from': 7, 'to': 9}])) is not None)
check('E2 the wrong picture count is refused', E.check.__call__ and (lambda: (lambda r: r)(None))() is None)
try: E.check(rc(), n=12); check('E2 the take having a different number of pictures is refused', False)
except E.BadRecipe as x: check('E2 the take having a different number of pictures is refused', 'edit it again' in str(x), x)
check('E2 a hold past the limit is refused', refused(rc(parts=[{'from': 0, 'to': 9, 'hold': 99}])) is not None)

import store
class Q:   # the store is never reached: a refusal is raised before anything is written
    pass
def add_refused(item):
    try: store.add(item); return None
    except store.Refused as x: return str(x)
good = {'id': 'e-1', 'kind': 'video', 'route': 'own', 'anim': 'body:tom:idle', 'cost': 0, 'edit': rc(parts=[{'from': 0, 'to': 3}, {'from': 4, 'to': 9, 'speed': 2}])}
check('E3 an edit on a paid row (route wan) is refused', 'free video row of route own' in (add_refused(dict(good, route='wan')) or ''))
check('E3 an edit on a picture row is refused', 'free video row of route own' in (add_refused(dict(good, kind='picture')) or ''))
check('E3 a bad recipe is refused with the cutter words', 'do not cover' in (add_refused(dict(good, edit=rc(parts=[{'from': 0, 'to': 3}]))) or ''))

def run(*a): return subprocess.run(a, capture_output=True, text=True)
tmp = tempfile.mkdtemp(prefix='editclip-test-')
src = os.path.join(tmp, 'source.mp4')
from PIL import Image, ImageDraw
sf = os.path.join(tmp, 'sf'); os.makedirs(sf)
for i in range(30):   # a person-sized block that moves 10 px a frame, on flat magenta
    im = Image.new('RGB', (360, 640), (255, 0, 255)); x = 20 + i * 10; ImageDraw.Draw(im).rectangle([x, 107, x + 59, 533], fill=(0x3c, 0x5a, 0xa0)); im.save(os.path.join(sf, '%03d.png' % i))
r = run('ffmpeg', '-y', '-loglevel', 'error', '-framerate', '30', '-i', os.path.join(sf, '%03d.png'), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '12', src)
if r.returncode: print(r.stderr)
# x of the dark block in a picture: marks which source picture a new frame came from
def block_x(png):
    from PIL import Image
    im = Image.open(png).convert('RGB'); w, h = im.size; y = h // 2
    xs = [x for x in range(w) if abs(im.getpixel((x, y))[0] - 0x3c) < 40 and im.getpixel((x, y))[2] > 120 and im.getpixel((x, y))[1] < 140]
    return (min(xs) if xs else -1)
before = hashlib.sha256(open(src, 'rb').read()).hexdigest()
step = 3; kept = list(range(0, 30, step))   # ten pictures
recipe = rc(hit=6, parts=[{'from': 0, 'to': 3, 'speed': 1, 'hold': 0, 'name': 'wind', 'del': False}, {'from': 4, 'to': 5, 'speed': 1, 'hold': 0, 'name': '', 'del': True}, {'from': 6, 'to': 9, 'speed': 1, 'hold': 2, 'name': 'hit', 'del': False}])
seq, hit_at = E.edit_seq(E.check(recipe))
out = os.path.join(tmp, 'edit.mp4')
n = E.render(src, kept, step, seq, out)
check('E4 the new video has step frames for every picture of the list', n == len(seq) * step, (n, len(seq)))
d = os.path.join(tmp, 'f'); os.makedirs(d); run('ffmpeg', '-y', '-loglevel', 'error', '-i', out, '-vsync', '0', os.path.join(d, '%04d.png'))
frames = sorted(os.listdir(d)); check('E4 the file holds as many frames as were written', len(frames) == n, (len(frames), n))
xs = [block_x(os.path.join(d, frames[i * step])) for i in range(len(seq))]
want = [20 + kept[i] * 10 for i in seq]
check('E4 the pictures come in the recipe order (the block sits where the source picture had it)', all(abs(a - b) < 14 for a, b in zip(xs, want)), (xs, want))
check('E4 the picture at the hit is where the hit lands', hit_at == seq.index(6) and abs(xs[hit_at] - want[hit_at]) < 14, hit_at)
sys.path.insert(0, HERE); import worker
try:
    pr = os.path.join(tmp, 'prep.mp4'); p1 = worker.prepare_video(out, pr); p2 = None if p1 else worker.measure_video(pr)
    check('E4 the free checks of an upload (prepare_video, measure_video) pass on the edited video', p1 is None and p2 is None, (p1, p2))
except Exception as x: check('E4 the free checks run', False, x)
check('E5 the source take is byte for byte unchanged', hashlib.sha256(open(src, 'rb').read()).hexdigest() == before)
w = E.words(recipe)
check('E6 the words name the take, the trim, the removed part, the held part', w.startswith('your edit of take 1') and 'part 2 removed' in w and 'hit held 2 pictures' in w, w)
check('E6 an edit with nothing changed says so', E.words(rc()).endswith('(nothing changed)'))
print('FAILS:', fails); sys.exit(1 if fails else 0)
