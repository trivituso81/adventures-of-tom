"""partsflow3: the checks of tools/guidegen/partcheck.py on stored takes. Run: python3 -I tools/guidegen/join_test.py
Tom's three Just One Lick videos (art/raw/clips/own-rose-jol-*-t1.mp4, made by him on fal and baked by hand in ownclips1) run through the checks as uploads, with the
pictures of the plan (data/guide-plans.json): Rose's standard picture and the lollipop picture. The lollipop picture is not in the repo, so the first picture of the lick
video stands in for it (that picture IS the lollipop picture's pose). Plan section 9, proof row of phase 3: size and join pass, `stand` where one part ends on the next part's
picture and `hidden` where the plan puts a run between them, and the same answers are what ownclips1 baked by hand."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
import partcheck as P
FAILS = []
def check(n, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '  ' + str(info)[:400]))
    if not ok: FAILS.append(n)
V = {k: os.path.join(ROOT, 'art', 'raw', 'clips', 'own-rose-jol-%s-t1.mp4' % k) for k in ('pull', 'lick', 'whack')}
if not all(os.path.exists(v) for v in V.values()):
    print('SKIP the three stored videos are not in this checkout'); sys.exit(0)
hero = open(os.path.join(ROOT, 'art', 'clips', 'start', 'rose-hero.png'), 'rb').read()
import io
from PIL import Image
_h = Image.open(io.BytesIO(hero))
_b = io.BytesIO(); Image.open(io.BytesIO(P.frame_png(V['lick'], 0.0))).convert('RGB').resize(_h.size, Image.LANCZOS).save(_b, 'PNG'); loll = _b.getvalue()   # set on the standard picture's size as one piece, the way the Pictures step keeps every picture
plan = json.load(open(os.path.join(ROOT, 'data', 'guide-plans.json'), encoding='utf-8'))['plans']['move:lamb_tuck_ankle_tackle']['plan']['parts']
pic = {'hero': hero, 'lollipop': loll}
by = {q['id']: q for q in plan}
out = {}
for i, (pid, q) in enumerate([(x['id'], x) for x in plan[:3]]):
    nx = plan[i + 1]
    r = P.run(V[pid], pic[q['first']], pic[q['last']], next_first_png=pic[nx['first']], same_next=nx['first'] == q['last'], hidden=(nx.get('at') or 'home') != (q.get('at') or 'home'), last_part=False)
    out[pid] = r
    ids = {c['id']: c for c in r['checks']}
    check('%s: the five checks ran' % pid, {'first', 'last', 'size', 'background', 'length', 'join'} <= set(ids), list(ids))
    check('%s: the background stays magenta and the size holds' % pid, ids['background']['ok'] and ids['size']['ok'] is not False, [ids['background'], ids['size']])
    check('%s: the length is read from the file' % pid, 'long' in ids['length']['say'], ids['length'])
check('pull to lick: the same picture, so the join stands', out['pull']['join'] and out['pull']['join']['to_next'] in ('stand',), out['pull']['join'])
check('lick to whack: the whack is at the target, so the join is hidden behind the run', out['lick']['join'] == {'to_next': 'hidden', 'px': 0, 'checked': True}, out['lick']['join'])
check('whack to the unpull: the unpull is at home again, so the join is hidden', out['whack']['join'] == {'to_next': 'hidden', 'px': 0, 'checked': True}, out['whack']['join'])
# what ownclips1 baked by hand: the three clips play one after the other, and the file has no join mark (a hand-made move); the checks agree that nothing is wrong at a join
check('no join of the three is a jump', all((r['join'] or {}).get('to_next') != 'jump' for r in out.values()), {k: r['join'] for k, r in out.items()})
# a wrong answer is caught: the lick video against the standard picture as its last picture
bad = P.run(V['lick'], pic['lollipop'], pic['hero'], next_first_png=pic['lollipop'], same_next=True, hidden=False)
ids = {c['id']: c for c in bad['checks']}
check('a take that does not end on its last picture is told so', ids['last']['ok'] is not True, ids['last'])
print('FAILS:', FAILS); sys.exit(1 if FAILS else 0)
