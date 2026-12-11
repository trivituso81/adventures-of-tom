#!/usr/bin/env python3
"""movebench/revcache_test.py (revbug1, card c-revbug1, 2026-12-11): every move file part with reverse:true plays its clip backward, and every forward part forward, in the engine's own
b3cCut / b3cRev / b3cSpeed, with the parts of every move asked for in play order and the clip caches shared across all moves (as in a real session). Before revbug1 a backward view kept its
clip's speed cache, so a backward part at exactly a forward part's speed played forward (Konami Code, Rubber Snake Toss, Five Six Seven Eight and six others).
  R1 a backward part's first picture is after its last; a forward part's first is before its last (parts with a cut are checked against the cut's own forward order)
  R2 the engine: a backward view and a cut view each start with empty _sp, _rev and _tr caches
Usage (repo root): python3 -I tools/movebench/revcache_test.py. Prints FAILS: [] when all pass."""
import os, sys, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
def walk(o):
    if isinstance(o, dict):
        if isinstance(o.get('parts'), list): yield o
        for v in o.values(): yield from walk(v)
    elif isinstance(o, list):
        for v in o: yield from walk(v)
moves = []
for f in sorted(glob.glob(os.path.join(ROOT, 'data', 'moves', '*.json'))):
    live = json.load(open(f, encoding='utf-8')).get('live') or {}
    for a in walk(live.get('assembly') or {}):
        ps = [{k: p.get(k) for k in ('id', 'clip', 'cut', 'reverse', 'speed')} for p in a['parts'] if p.get('clip') and not p.get('lipsync')]
        if any(p['reverse'] for p in ps): moves.append((os.path.basename(f), ps))
JS = """(moves)=>{ for(const k in BCLIPS){const C=BCLIPS[k]; if(C){C._sp=null;C._rev=null;C._tr=null;}}
  const out=[]; for(const [name,ps] of moves) for(const p of ps){ const base=BCLIPS[p.clip]; if(!base){ out.push({name,id:p.id,missing:true}); continue; }
    const cv=b3cCut(base,p.cut||null),fw=cv.frames.map(f=>base.frames.indexOf(f)),V=b3cSpeed(p.reverse?b3cRev(cv):cv,p.speed),fr=V.frames.map(f=>base.frames.indexOf(f));
    out.push({name,id:p.id,rev:!!p.reverse,fr,fw}); }
  const C=BCLIPS[moves[0][1][0].clip]; b3cSpeed(C,2); const R=b3cRev(C),K=b3cCut(C,{n:C.n,lo:1,hi:C.n-1,parts:[{from:0,to:C.n-1,speed:1,hold:0}]});
  return {out,views:[R._sp,R._rev,R._tr,K._sp,K._rev,K._tr]}; }"""
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    r = pg.evaluate(JS, moves); br.close(); srv.shutdown()
print('%d moves with backward parts, %d parts' % (len(moves), len(r['out'])))
for p in r['out']:
    if p.get('missing'): check('R1 %s %s: clip loaded' % (p['name'], p['id']), False); continue
    want = list(reversed(p['fw'])) if p['rev'] else p['fw']
    ok = p['fr'][0] == want[0] and p['fr'][-1] == want[-1]
    check('R1 %s %s plays %s' % (p['name'], p['id'], 'backward' if p['rev'] else 'forward'), ok, (p['fr'][:3], p['fr'][-3:], want[0], want[-1]))
check('R2 a backward view and a cut view start with empty caches of their own', all(v is None for v in r['views']), r['views'])
print('FAILS:', fails); sys.exit(1 if fails else 0)
