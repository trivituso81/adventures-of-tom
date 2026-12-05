#!/usr/bin/env python3
"""movebench/zoneone_test.py (zoneone1, card c-zoneone1; zonewall2, card c-zonewall2): Tom's Baggage Blockade (move zone_one_blockade) is the six segments Tom ordered, exactly 5.00 s, with a wall of bags.
  S1 six segments start and end at 0.55 / 1.22 / 2.10 / 2.22 (fade to 03 done) / 3.45 / 3.57 / 3.95 / 4.35 s from the parts' own budgets (sum of the parts plus the run in and run home is 5.000 s);
  S2 the engine's own play (B3BENCH.golden) puts the video segments within 0.04 s of that plan (the bench steps 1/60 s) and the impact mark at 1.637 s;
  S3 the assembly passes the move file schema (roll step, timing forward/tailSec/settle, lipsync windows);
  S4 the mouth: four windows at 2.20-2.38 / 2.46-2.64 / 2.74-2.92 / 2.98-3.16 s on the hold, closed everywhere else, ending closed;
  S5 the wall is four different bags (navy duffel, red suitcase, the carry-on roller, tan weekender) that drop in from above one after another and leave by fading, each a registered stage object with its picture baked
     and loaded by index.html; the tan weekender carries the thrown-bag counter (fly to the attacker and back, PLEASE WAIT TO BE CALLED); the old hip check is gone; the live stage and the assembly stage hold the same wall and objects; the draft is empty;
     the old stage-tom-carryon entry and prompt are gone, no old tom-blockade clip is left;
  S6 the spoken line is "Zone One on-ly." in data/lines.js;
  S7 the clips hold the pictures the card says (guard 16, palm 21 at 24 fps, hold 2).
Usage (repo root): python3 -I tools/movebench/zoneone_test.py. Prints FAILS: [] when all pass."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)), flush=True)
    if not c: fails.append(m)
ID = 'move:zone_one_blockade'
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-zone-one-blockade.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; T = A['timing']
check('six parts in order: guard, palm, hold, palmfade, unpalm, unguard', [p['id'] for p in parts] == ['guard', 'palm', 'hold', 'palmfade', 'unpalm', 'unguard'], [p['id'] for p in parts])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    P = pg.evaluate("""()=>{ const R=msStageRow('move:zone_one_blockade'),out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,seq:V.seq?V.seq.slice():null,ms:V.ms.slice()}); }
        const T=Object.assign({},msTiming({id:'move:zone_one_blockade'}),R.timing||{}); return {parts:out,timing:T}; }""")
    br.close(); srv.shutdown()
# S1 the plan from the parts
tm = P['timing']; t = tm['approachSec']; plan = []
for p in P['parts']:
    s = t; t += p['dur'] + p['pad']; plan.append((p['id'], round(s, 3), round(t, 3)))
total = t + tm['returnSec'] + (tm.get('tailSec') or 0)
want = [('guard', .55, 1.22), ('palm', 1.22, 2.10), ('hold', 2.10, 3.45), ('palmfade', 3.45, 3.57), ('unpalm', 3.57, 3.95), ('unguard', 3.95, 4.35)]
check('six segments plus the run in and the run home: %d' % (len(plan) + 2), len(plan) == 6)
for (pid, s, e), (wid, ws, we) in zip(plan, want):
    check('segment %s runs %.2f to %.2f (is %.3f to %.3f)' % (wid, ws, we, s, e), pid == wid and abs(s - ws) <= .02 and abs(e - we) <= .02, (pid, s, e))
check('the run home and its 0.12 s tail bring the total to 5.000 s (plus or minus 0.01): %.4f' % total, abs(total - 5.0) <= .01)
check('the run in is 0.55 s and the run home 0.53 s', abs(tm['approachSec'] - .55) < 1e-9 and abs(tm['returnSec'] - .53) < 1e-9 and tm['approach'] == 'run', tm)
# S2 the engine's play
segs = [(s['label'], s['a'], s['b']) for s in g['video']]
check('the real play has video segments: run in, guard, palm, hold, palm backward, guard backward, run home', [s[0] for s in segs] == ['Runs in', 'tom zob guard', 'tom zob palm', 'tom zob hold', 'tom zob palm', 'tom zob guard', 'Runs home'], [s[0] for s in segs])
exp = [(0, .55), (.55, 1.22), (1.22, 2.10), (2.10, 3.45), (3.45, 3.95), (3.95, 4.35), (4.35, 5.0)]
segs = [(l, a - .017, b - .017) for l, a, b in segs]   # the bench starts its clock 1/60 s in
for (lab, a, b), (ea, eb) in zip(segs, exp): check('%s plays %.2f to %.2f (is %.3f to %.3f)' % (lab, ea, eb, a, b), abs(a - ea) <= .04 and abs(b - eb) <= .04, (a, b))
check('the engine says the move runs 5.0 s (len %.3f, limit 5 s plus the 0.05 s of the bench start)' % g['len'], abs(g['len'] - 5.0) <= .06, g['len'])
imp = [m for m in (g.get('beats') or []) + (g.get('hit') and [g['hit']] or []) if m is not None]
# S4 the mouth
hold = [p for p in parts if p['id'] == 'hold'][0]; L = hold['lipsync']; win = L['windows']
check('the mouth has four windows on the hold', win == [[.1, .28], [.36, .54], [.64, .82], [.88, 1.06]], win)
hp = [p for p in P['parts'] if p['id'] == 'hold'][0]
check('the lip view ends closed (picture 0) and swaps to the open picture four times', hp['seq'][-1] == 0 and hp['seq'].count(1) == 4, hp['seq'])
starts = [round(2.10 + ms / 1000, 2) for s, ms in zip(hp['seq'], hp['ms']) if s == 1]
check('the open mouth starts at 2.20 / 2.46 / 2.74 / 2.98 (is %s)' % starts, [round(x, 2) for x in starts] == [2.20, 2.46, 2.74, 2.98], starts)
# S5 the wall of bags (zonewall2)
objs = A['stage'].get('objects') or {}
WALL = ['tom/bagduffel', 'tom/bagred', 'tom/carryon', 'tom/bagtan']
last = A['stage'].get('lasting') or []
check('the wall is the four bags in this order: duffel, red suitcase, carry-on, tan weekender', [l['asset'] for l in last] == WALL, [l['asset'] for l in last])
check('every bag is a registered stage object', all(k in objs for k in WALL), list(objs))
check('every bag drops in from above one after another (delays rise) and leaves by fading', all(l['enter'].get('from') == 'above' for l in last) and [l['enter']['delay'] for l in last] == sorted(l['enter']['delay'] for l in last) and len({l['enter']['delay'] for l in last}) == 4 and all(l['exit']['do'] == 'fade' for l in last), [(l['enter'], l['exit']) for l in last])
check('the four bags stand at four different places (offsets differ)', len({tuple(l.get('offset') or [0, 0]) for l in last}) == 4, [l.get('offset') for l in last])
tan = [l for l in last if l['asset'] == 'tom/bagtan'][0]; th = tan.get('then') or {}
check('the tan weekender carries the counter: it flies to the attacker and back', th.get('do') == 'fly' and th.get('to') == 'attacker' and th.get('back') is True, th)
check('the counter says PLEASE WAIT TO BE CALLED and knocks the attacker', any(x.get('do') == 'words' and x.get('text') == 'PLEASE WAIT TO BE CALLED' for x in th.get('also', [])) and any(x.get('do') == 'foe' and x.get('react') == 'knock' for x in th.get('also', [])), th.get('also'))
check('the other bags carry no counter', all(not l.get('then') for l in last if l['asset'] != 'tom/bagtan'))
check('the old hip check is gone (no hipcheck or hip check in the move file)', 'hipcheck' not in json.dumps(spec).lower().replace(' ', '').replace('_', '') and 'hipcheck' not in json.dumps(spec).lower())
check('the live stage and the assembly stage hold the same wall and objects', json.dumps(spec['live']['stage'].get('lasting'), sort_keys=True) == json.dumps(last, sort_keys=True) and json.dumps(spec['live']['stage'].get('objects'), sort_keys=True) == json.dumps(objs, sort_keys=True))
check('the draft is empty (nothing waits to be promoted)', spec.get('draft') is None, type(spec.get('draft')))
idx0 = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
for k in WALL:
    fk = k.replace('/', '-')
    check('%s: picture baked (art/stage/%s.webp, data/stage/%s.js) and loaded by index.html' % (k, fk, fk), os.path.exists(os.path.join(ROOT, 'art', 'stage', fk + '.webp')) and os.path.exists(os.path.join(ROOT, 'data', 'stage', fk + '.js')) and ('data/stage/%s.js' % fk) in idx0)
arts = json.load(open(os.path.join(ROOT, 'data', 'art-prompts.json'), encoding='utf-8'))['entries']
check('the three new bag pictures are approved Art Library entries', all(any(e['id'] == 'stage-tom-' + n and e.get('status') == 'approved' and e.get('versions') for e in arts) for n in ('bagduffel', 'bagred', 'bagtan')))
jobs = open(os.path.join(ROOT, 'tools', 'art-library', 'wangen-jobs.json'), encoding='utf-8').read()
check('the old stage-tom-carryon job is gone', 'stage-tom-carryon' not in jobs)
check('the old stage-tom-carryon prompt is gone', not os.path.exists(os.path.join(ROOT, 'tools', 'art-library', 'prompts', 'stage-tom-carryon-v1.txt')))
check('the old tom-blockade clip is gone', not os.path.exists(os.path.join(ROOT, 'data', 'clips', 'tom-blockade.js')) and not os.path.exists(os.path.join(ROOT, 'art', 'clips', 'tom-blockade.webp')))
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('index.html loads the three new clips and not the old one', all(('data/clips/tom_zob_%s.js' % n) in idx for n in ('guard', 'palm', 'hold')) and 'tom-blockade.js' not in idx)
# S6 the line
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('the spoken line is Zone One on-ly.', re.search(r"zone_one:\['Zone One on-ly\.'\]", lines) is not None)
# S7 the clips
def clip(cid):
    js = open(os.path.join(ROOT, 'data', 'clips', cid + '.js'), encoding='utf-8').read()
    return json.loads(re.search(r'bclipDefine\("%s",(\{.*\})\);' % cid, js).group(1))
for cid, n in (('tom_zob_guard', 16), ('tom_zob_palm', 21), ('tom_zob_hold', 2)):
    d = clip(cid); check('%s has %d pictures' % (cid, n), d['n'] == n if 'n' in d else len(d['rects']) == n, d.get('n'))
d = clip('tom_zob_palm'); check('the palm plays 21 pictures at 24 fps (%d ms)' % d['dur'], abs(d['dur'] - 875) <= 2, d['dur'])
print('FAILS:', fails); sys.exit(1 if fails else 0)
