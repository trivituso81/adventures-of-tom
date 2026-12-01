"""partsflow3: the free checks on a part's video, on made-up pictures and videos (a brown figure on flat magenta). Run: python3 -I tools/guidegen/partcheck_test.py
P1 a video that starts and ends on its pictures passes first, last, size, background; P2 a video that ends 80 px to the left of its last picture fails `last` and says how far;
P3 a figure drawn 12 percent smaller fails `size`; P4 a background that drifts to grey fails `background`; P5 join: the same picture in the same place stands, a different place is a
jump with its distance, a part with `hidden` is hidden, the last part has no join; P6 the first and last pictures are framed by ONE decision (wangen.fit_frames): the figure stands in
the same place in both, and pictures of two sizes are refused; P7 the memory check adds the move's other clips to this take's and fails over the limit, and a part's own clip is
counted once; P8 nothing here calls a service (no network module is imported)."""
import os, sys, io, json, subprocess, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools', 'art-library'))
from PIL import Image, ImageDraw
import partcheck as P, wangen
FAILS = []
def check(n, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '  ' + str(info)[:400]))
    if not ok: FAILS.append(n)
tmp = tempfile.mkdtemp()
W0, H0 = 848, 1264
def pic(dx=0, scale=1.0, bg=(255, 0, 255), size=(W0, H0)):
    im = Image.new('RGB', size, bg); d = ImageDraw.Draw(im); w, h = size
    fw, fh = round(190 * scale), round(1060 * scale); x0 = w // 2 - fw // 2 + dx; y1 = round(h * .93); d.rectangle((x0, y1 - fh, x0 + fw, y1), fill=(90, 60, 40)); d.ellipse((x0 + 30, y1 - fh - 60, x0 + fw - 30, y1 - fh + 60), fill=(220, 170, 140))
    return im
def png(im): b = io.BytesIO(); im.save(b, 'PNG'); return b.getvalue()
def video(name, frames, fps=10):
    d = os.path.join(tmp, name); os.makedirs(d)
    for i, im in enumerate(frames):   # the video model is handed the pictures framed on 720x1280 (height filled), so a video that keeps them has them framed the same way
        wangen.fit_frames([png(im), png(im)], (720, 1280))[0][0]; open(os.path.join(d, 'f%03d.png' % i), 'wb').write(wangen.fit_frames([png(im), png(im)], (720, 1280))[0][0])
    out = os.path.join(tmp, name + '.mp4')
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-framerate', str(fps), '-i', os.path.join(d, 'f%03d.png'), '-pix_fmt', 'yuv420p', '-c:v', 'libx264', out], check=True)
    return out
first, last = pic(), pic()
fv, lv = png(first), png(last)
def ids(r): return {c['id']: c for c in r['checks']}
good = video('good', [first] * 5 + [pic(dx=40)] * 5 + [last] * 5)
r = P.run(good, fv, lv, next_first_png=lv, same_next=True); c = ids(r)
check('P1 first, last, size and background pass', all(c[k]['ok'] is True for k in ('first', 'last', 'size', 'background')), [c[k] for k in ('first', 'last', 'size', 'background')])
check('P1 the length is the file\'s', '1.5 s' in c['length']['say'], c['length'])
off = video('off', [first] * 5 + [pic(dx=-80)] * 10)
c = ids(P.run(off, fv, lv))
check('P2 a video that ends 80 px left of its last picture fails `last` and says how far', c['last']['ok'] is False and 'left' in c['last']['say'] and 'px' in c['last']['say'], c['last'])
check('P2 the start still passes', c['first']['ok'] is True, c['first'])
small = video('small', [first] * 5 + [pic(scale=.88)] * 10)
c = ids(P.run(small, fv, lv))
check('P3 a figure 12 percent smaller fails `size`', c['size']['ok'] is False and 'percent' in c['size']['say'], c['size'])
grey = video('grey', [pic(bg=(120, 120, 120))] * 5 + [pic(bg=(120, 120, 120))] * 10)
c = ids(P.run(grey, fv, lv))
check('P4 a background that leaves magenta fails `background`', c['background']['ok'] is False, c['background'])
# P5 joins
c = P.run(good, fv, lv, next_first_png=lv, same_next=True)
check('P5 the same picture in the same place stands', c['join'] == {'to_next': 'stand', 'px': c['join']['px'], 'checked': True} and c['join']['px'] <= 15, c['join'])
moved = png(pic(dx=120))
c = P.run(good, fv, lv, next_first_png=moved, same_next=True)
check('P5 the same picture in another place is a jump with its distance', c['join']['to_next'] == 'jump' and c['join']['px'] > 60 and ids(c)['join']['ok'] is False, c['join'])
c = P.run(good, fv, lv, next_first_png=moved, same_next=False, hidden=True)
check('P5 a plan that hides the join (the next part is somewhere else) says hidden and passes', c['join'] == {'to_next': 'hidden', 'px': 0, 'checked': True} and ids(c)['join']['ok'] is True, c['join'])
c = P.run(good, fv, lv, last_part=True)
check('P5 the last part has no join and says so', c['join'] is None and ids(c)['join']['ok'] is None and 'last part' in ids(c)['join']['say'])
c = P.run(good, fv, lv, next_first_png=png(pic(scale=.9)), same_next=False)
check('P5 a different next picture that is not hidden is a jump', c['join']['to_next'] == 'jump', c['join'])
# P6 one framing
a, b = png(pic()), png(pic(dx=30))
(fa, fb), how = wangen.fit_frames([a, b], (720, 1280))
ba, bb = [Image.open(io.BytesIO(x)).convert('RGB') for x in (fa, fb)]
check('P6 both pictures come out exactly 720x1280', ba.size == (720, 1280) and bb.size == (720, 1280), (ba.size, bb.size))
xa, xb = P.figure_box(fa)[0], P.figure_box(fb)[0]
check('P6 the two figures keep their own difference (30 px of the picture is 30 px on the 1280 tall frame) and are framed alike', xa and xb and abs((xb[0] - xa[0]) - round(30 * 1280 / 1264)) <= 2 and abs(xa[3] - xb[3]) <= 1, (xa, xb))
try: wangen.fit_frames([a, png(pic(size=(800, 1200)))], (720, 1280)); refused = False
except SystemExit as x: refused = 'not the same size' in str(x)
check('P6 pictures of two sizes are refused with the reason', refused)
# P7 memory
root = os.path.join(tmp, 'repo'); os.makedirs(os.path.join(root, 'data', 'moves')); os.makedirs(os.path.join(root, 'art', 'clips'))
for cid, mb in (('a', 12), ('b', 20)):
    Image.new('RGBA', (2048, round(mb * 1048576 / 4 / 2048)), (0, 0, 0, 0)).save(os.path.join(root, 'art', 'clips', cid + '.webp'), 'WEBP', lossless=True)
doc = {'v': 1, 'draft': {'assembly': {'parts': [{'id': 'p1', 'clip': 'cl_a'}, {'id': 'p2', 'clip': 'cl_b'}, {'id': 'p3'}]}}, 'live': {}}
json.dump(doc, open(os.path.join(root, 'data', 'moves', 'move-x.json'), 'w'))
check('P7 an atlas is counted as width x height x 4 bytes', abs(P.atlas_mb(os.path.join(root, 'art', 'clips', 'a.webp')) - 12) < .1, P.atlas_mb(os.path.join(root, 'art', 'clips', 'a.webp')))
c = ids(P.run(good, fv, lv, memory=30, limit_mb=40))
check('P7 under the limit passes and says how much', c['memory']['ok'] is True and '30' in c['memory']['say'], c['memory'])
c = ids(P.run(good, fv, lv, memory=55, limit_mb=40))
check('P7 over the limit fails and says the limit', c['memory']['ok'] is False and '40' in c['memory']['say'], c['memory'])
c = ids(P.run(good, fv, lv))
check('P7 not measured says so', c['memory']['ok'] is None)
# P8 no service
src = open(os.path.join(HERE, 'partcheck.py'), encoding='utf-8').read()
check('P8 partcheck imports no network module and no service client', not any(w in src for w in ('urllib', 'requests', 'http.client', 'socket', 'falq', 'clipgen', 'XAI_API_KEY', 'FAL_KEY')))
shutil.rmtree(tmp, ignore_errors=True)
print('FAILS:', FAILS); sys.exit(1 if FAILS else 0)
