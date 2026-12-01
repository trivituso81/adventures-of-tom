#!/usr/bin/env python3
"""art-library/stage_bake_test.py (movebench10): the art-bake Action reaches tools/clip-bake/bake_stage.py for a Battle stage entry. FAILS when:
  - an approved entry with a `stage` field (made by tools/art-library/stage-prompts.js) is not picked up as stale work by art_bake.stale_stage until data/stage/<owner>-<name>.js exists, or is picked up after it exists;
  - bake_stage() on a flat magenta picture does not write art/stage/<owner>-<name>.webp and data/stage/<owner>-<name>.js (b3gDefine of that key) and add ONE <script> tag for it to index.html (and only one on a second run);
  - the baked picture is not a cutout (the corners are not transparent);
  - an odd stage entry (a key with a slash too many, a path outside art/raw/) is not refused.
Usage (repo root): python3 -I tools/art-library/stage_bake_test.py   Prints FAILS: [] when all pass."""
import importlib.util, os, shutil, sys, tempfile, json
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
fails = []
def check(n, ok, d=''):
    print(('ok   ' if ok else 'FAIL ') + n, '' if ok else d)
    if not ok: fails.append(n)
T = tempfile.mkdtemp(prefix='stagebake-')
for d in ('tools/clip-bake', 'tools/art-library'): shutil.copytree(os.path.join(ROOT, d), os.path.join(T, d), ignore=shutil.ignore_patterns('__pycache__', 'node_modules'))
os.makedirs(T + '/data'); os.makedirs(T + '/art/raw/props')
html = open(ROOT + '/index.html', encoding='utf-8').read(); open(T + '/index.html', 'w', encoding='utf-8').write(html)
im = Image.new('RGB', (512, 512), (255, 0, 255)); ImageDraw.Draw(im).ellipse((140, 120, 380, 400), fill=(200, 30, 40), outline=(60, 10, 10), width=6)
im.save(T + '/art/raw/props/stage-amy-redbell-v1.png')
sp = importlib.util.spec_from_file_location('art_bake', os.path.join(T, 'tools/art-library/art_bake.py')); AB = importlib.util.module_from_spec(sp); sp.loader.exec_module(AB)
check('the test runs on a copy of the tools (ROOT is the temp tree)', AB.ROOT == T, AB.ROOT)
E1 = {'id': 'stage-amy-redbell', 'status': 'approved', 'stage': {'key': 'amy/redbell', 'kind': 'prop', 'bg': 'magenta', 'px': 384}, 'versions': [{'file': 'art/raw/props/stage-amy-redbell-v1.png'}]}
check('an approved stage entry whose data file is missing is stale work', AB.stale_stage([E1]) == {'stage-amy-redbell'}, AB.stale_stage([E1]))
check('a draft entry is not', AB.stale_stage([dict(E1, status='draft')]) == set())
msg = AB.bake_stage(E1, 'art/raw/props/stage-amy-redbell-v1.png')
check('bake_stage wrote the webp and the data file', os.path.exists(T + '/art/stage/amy-redbell.webp') and os.path.exists(T + '/data/stage/amy-redbell.js') and 'amy/redbell' in open(T + '/data/stage/amy-redbell.js').read(), msg)
w = Image.open(T + '/art/stage/amy-redbell.webp').convert('RGBA'); px = w.getpixel((0, 0))
check('the picture is a cutout (the corner is clear)', px[3] == 0, px)
h2 = open(T + '/index.html', encoding='utf-8').read()
check('index.html has one script tag for it', h2.count('data/stage/amy-redbell.js') == 1, h2.count('data/stage/amy-redbell.js'))
AB.bake_stage(E1, 'art/raw/props/stage-amy-redbell-v1.png')
check('a second bake does not add a second tag', open(T + '/index.html', encoding='utf-8').read().count('data/stage/amy-redbell.js') == 1)
check('once baked it is no longer stale', AB.stale_stage([E1]) == set())
for bad, why in ((dict(E1, stage={'key': 'a/b/c', 'kind': 'prop', 'bg': 'magenta'}), 'a key with two slashes'), (dict(E1, stage={'key': 'amy/redbell', 'kind': 'obj', 'bg': 'magenta'}), 'a video kind')):
    try: AB.bake_stage(bad, 'art/raw/props/stage-amy-redbell-v1.png'); check('refused ' + why, False)
    except SystemExit: check('refused ' + why, True)
try: AB.bake_stage(E1, '../etc/passwd'); check('refused a path outside art/raw/', False)
except SystemExit: check('refused a path outside art/raw/', True)
# nerdstoss1c: one picture that holds three things in a row is cut into three assets, left to right
im = Image.new('RGB', (900, 400), (255, 0, 255)); dr = ImageDraw.Draw(im)
for x, col in ((60, (90, 60, 200)), (350, (200, 30, 40)), (640, (250, 220, 30))): dr.polygon([(x, 200), (x + 60, 110), (x + 160, 130), (x + 200, 230), (x + 120, 310), (x + 40, 290)], fill=col)
im.save(T + '/art/raw/props/stage-rose-trio-v1.png')
ES = {'id': 'stage-rose-trio', 'status': 'approved', 'stage': {'keys': ['rose/trioa', 'rose/triob', 'rose/trioc'], 'kind': 'prop', 'bg': 'magenta', 'px': 256}, 'versions': [{'file': 'art/raw/props/stage-rose-trio-v1.png'}]}
check('a picture sheet is stale work until all three assets exist', AB.stale_stage([ES]) == {'stage-rose-trio'}, AB.stale_stage([ES]))
AB.bake_stage(ES, 'art/raw/props/stage-rose-trio-v1.png')
cols = []
for k in ('trioa', 'triob', 'trioc'):
    w = Image.open(T + '/art/stage/rose-%s.webp' % k).convert('RGBA'); c = w.getpixel((w.width // 2, w.height // 2)); cols.append(c)
check('the three cutouts exist, one script tag each', all(os.path.exists(T + '/data/stage/rose-%s.js' % k) for k in ('trioa', 'triob', 'trioc')) and all(open(T + '/index.html', encoding='utf-8').read().count('data/stage/rose-%s.js' % k) == 1 for k in ('trioa', 'triob', 'trioc')))
check('left to right they are blue, red, yellow, each a cutout holding only its own thing', cols[0][2] > cols[0][0] and cols[1][0] > 150 and cols[1][2] < 100 and cols[2][0] > 200 and cols[2][1] > 180 and cols[2][2] < 100, cols)
widths = [Image.open(T + '/art/stage/rose-%s.webp' % k).width for k in ('trioa', 'triob', 'trioc')]
check('each cutout is one thing, not the whole row', max(widths) < 300, widths)
check('once all three are baked it is no longer stale', AB.stale_stage([ES]) == set())
im2 = Image.new('RGB', (900, 400), (255, 0, 255)); ImageDraw.Draw(im2).ellipse((100, 100, 500, 300), fill=(200, 30, 40)); im2.save(T + '/art/raw/props/stage-rose-bad-v1.png')
try: AB.bake_stage(dict(ES, id='stage-rose-bad'), 'art/raw/props/stage-rose-bad-v1.png'); check('refused a picture that holds one thing when three were asked for', False)
except SystemExit: check('refused a picture that holds one thing when three were asked for', True)
# nerdstoss2: a candy whose colour is close to the magenta (a strawberry red) stays solid, and the three are still three things
im3 = Image.new('RGB', (900, 400), (236, 40, 140)); d3 = ImageDraw.Draw(im3)
for x, col in ((60, (90, 60, 200)), (350, (225, 45, 70)), (640, (250, 220, 30))):
    d3.polygon([(x, 200), (x + 60, 110), (x + 160, 130), (x + 200, 230), (x + 120, 310), (x + 40, 290)], fill=col); d3.ellipse((x + 80, 170, x + 110, 200), fill=(236, 70, 120))
im3.save(T + '/art/raw/props/stage-rose-near-v1.png')
EN = {'id': 'stage-rose-near', 'status': 'approved', 'stage': {'keys': ['rose/neara', 'rose/nearb', 'rose/nearc'], 'kind': 'prop', 'bg': 'magenta', 'px': 256}, 'versions': [{'file': 'art/raw/props/stage-rose-near-v1.png'}]}
try:
    AB.bake_stage(EN, 'art/raw/props/stage-rose-near-v1.png')
    wb = Image.open(T + '/art/stage/rose-nearb.webp').convert('RGBA'); a = [wb.getpixel((x, y))[3] for x in range(wb.width // 4, wb.width * 3 // 4, 3) for y in range(wb.height // 3, wb.height * 2 // 3, 3)]
    check('a red close to the magenta key is still solid in the middle (no see-through holes), and three things are found', min(a) > 240, min(a))
except SystemExit as e: check('a red close to the magenta key is still solid in the middle (no see-through holes), and three things are found', False, str(e))
shutil.rmtree(T, ignore_errors=True)
print('FAILS:', fails); sys.exit(1 if fails else 0)
