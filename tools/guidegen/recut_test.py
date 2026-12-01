#!/usr/bin/env python3
"""partsflow4: tools/guidegen/recut.py on a made-up video in a scratch repo (no paid service, nothing in the real repo changes).
R1 a clip cut every 2nd picture is cut again every picture: about twice the pictures, the same length, same first and last picture and hit
R2 a clip that is already every picture is left alone
R3 a clip that does not come back the same from its own settings is left alone, with the reason
R4 a clip whose video is not in the repo is left alone
R5 --dry-run changes no file
Run: python3 -I tools/guidegen/recut_test.py"""
import json, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import recut
FAILS = []
def check(name, ok, why=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else ': ' + str(why)))
    if not ok: FAILS.append(name)
def video(path):
    from PIL import Image, ImageDraw
    d = tempfile.mkdtemp()
    for i in range(48):
        im = Image.new('RGB', (160, 240), (255, 0, 255)); g = ImageDraw.Draw(im)
        g.rectangle([60, 80, 100, 200], fill=(205, 150, 120))           # the body, standing on row 200
        g.rectangle([100, 100, 100 + min(i, 24) * 2, 112], fill=(205, 150, 120))   # an arm reaching out and holding
        im.save('%s/f%04d.png' % (d, i))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', d + '/f%04d.png', '-c:v', 'libx264', '-crf', '8', '-pix_fmt', 'yuv420p', path], check=True)
    shutil.rmtree(d, ignore_errors=True)
def repo():
    r = tempfile.mkdtemp(prefix='recut-test-')
    for d in ('tools/clip-bake', 'art/raw/clips', 'art/clips', 'data/clips'): os.makedirs(os.path.join(r, d))
    shutil.copy(os.path.join(ROOT, 'tools', 'clip-bake', 'bake_clip.py'), os.path.join(r, 'tools', 'clip-bake', 'bake_clip.py'))
    video(os.path.join(r, 'art/raw/clips/part-test-t1.mp4'))
    json.dump({'anims': {'move:x': {'owner': 'test', 'figRows': 120}}}, open(os.path.join(r, 'data', 'guide-anims.json'), 'w'))
    return r
def bake(r, step, stamp='art/raw/clips/part-test-t1.mp4 (test)'):
    subprocess.run([sys.executable, '-I', os.path.join(r, 'tools', 'clip-bake', 'bake_clip.py'), os.path.join(r, 'art/raw/clips/part-test-t1.mp4'), 'test_part', 'test', '--first', '2', '--last', '44', '--step', str(step), '--kind', 'strike', '--impact', '30',
                    '--fig-rows', '120', '--speed', '1', '--fps', '30', '--k', '4', '--stamp', stamp], check=True, capture_output=True)
r = repo(); bake(r, 2)
js = os.path.join(r, 'data/clips/test_part.js'); before = open(js).read(); D0 = recut.define(before)
dry = recut.recut(r, 'test_part', 1, dry_run=True)
check('R5 a dry run says what it would do and changes no file', dry['done'] and open(js).read() == before, dry)
res = recut.recut(r, 'test_part', 1)
D1 = recut.define(open(js).read()); h1 = recut.header(open(js).read())
check('R1 the clip is cut again', res['done'], res)
check('R1 about twice the pictures', D1['n'] >= 2 * D0['n'] - 2, (D0['n'], D1['n']))
check('R1 the same length (within a picture)', abs(D1['dur'] - D0['dur']) <= 40, (D0['dur'], D1['dur']))
check('R1 same first, last and hit picture', (h1['first'], h1['last'], h1['impact'], h1['step']) == (2, 44, 30, 1), h1)
check('R1 the stamp says it was recut', 'recut at every' in open(js).read())
check('R2 a clip already every picture is left alone', recut.recut(r, 'test_part', 1).get('same') is True)
r2 = repo(); bake(r2, 2, 'art/raw/clips/part-test-t1.mp4 (test)')
t = open(os.path.join(r2, 'data/clips/test_part.js')).read(); open(os.path.join(r2, 'data/clips/test_part.js'), 'w').write(re.sub(r'\[\[(\d+),', lambda m: '[[%d,' % (int(m.group(1)) + 1), t, count=1))
x = recut.recut(r2, 'test_part', 1)
check('R3 a clip that does not come back the same is left alone', not x['done'] and 'cut by hand' in x['why'], x)
r3 = repo(); bake(r3, 2); os.remove(os.path.join(r3, 'art/raw/clips/part-test-t1.mp4'))
x = recut.recut(r3, 'test_part', 1)
check('R4 a clip whose video is gone is left alone', not x['done'] and 'not in the repo' in x['why'], x)
for d in (r, r2, r3): shutil.rmtree(d, ignore_errors=True)
print('recut_test: %s' % ('ALL PASS' if not FAILS else 'FAILS: %s' % FAILS)); sys.exit(1 if FAILS else 0)
