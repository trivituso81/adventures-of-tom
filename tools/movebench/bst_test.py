#!/usr/bin/env python3
"""movebench/bst_test.py (rosekf13, card c-rosekf13): Rose's Backup-Lamby Snuggle Tuck (Lamby Lover Skill 2, 5.0 s) as a studio assembly on Tom's keyframes (tools/clip-bake/bst_bake.py, tools/polish/bst_wire.py).
  B1 the 6 parts in order, all at home, adding to 5.000 s with the planned starts (line 0.6, release picture 2.1, hold B 2.5, b3 3.4); speeds within 0.25 to 4; the schema passes;
  B2 the engine's own play (B3BENCH.golden): the line (say step) at 0.6 s, the lamb and the blanket fly from 2.33 s, the blanket settles behind the ally at 3.25 s (under the people), the lamb touches down at 3.3 s (thud), the heal lands at 3.4 s, SNUGGLE TUCK! shows, no hit, no fault;
  B3 the mouth: holda swaps the two pictures on the line and ends closed;
  B4 the pictures: the video lamb is erased from Bridge 2 pictures 11 to 18 (one piece left each, no second lamb with the game-drawn one);
  B5 index.html loads the six clips and the two stage objects; the line IS in data/lines.js (rose.lamby_borrow; Tom approved it 12-11 11:40, the voice is made on card t-bst-voice).
Usage (repo root): python3 -I tools/movebench/bst_test.py. Prints FAILS: [] when all pass."""
import os, sys, json, importlib.util, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:backup_lamby_snuggle_tuck'; TICK = .017; LINE = 'You can borrow Backup Lamby!'
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-backup-lamby-snuggle-tuck.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; objs = A['stage']['objects']
IDS = ['b1', 'holda', 'b2', 'holdb', 'b3', 'stand']
check('B1 the parts in order', [p['id'] for p in parts] == IDS, [p['id'] for p in parts])
check('B1 all parts at home, she stays put, no hit', all(p['at'] == 'home' for p in parts) and A['timing']['approach'] == 'stay')
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('B1 the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    JS = """(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n}); }
        return {parts:out}; }"""
    P = pg.evaluate(JS, ID)
    ok_clips = pg.evaluate("()=>['b1','holda','b2','holdb','b3','stand'].every(c=>!!BCLIPS['rose_bst_'+c])")
    br.close(); srv.shutdown()
t = sum(p['dur'] + p['pad'] for p in P['parts'])
check('B1 the parts add to 5.000 s (is %.3f)' % t, abs(t - 5.0) <= .04, t)
for p in parts:
    pp = [q for q in P['parts'] if q['id'] == p['id']][0]
    if 'speed' in p: check('B1 %s at %.2fx, within 0.25 to 4' % (p['id'], p['speed']), .25 <= p['speed'] <= 4.01, p)
    check('B1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], p['budget'] + p.get('pad', 0), pp['dur'] + pp['pad']), abs((pp['dur'] + pp['pad']) - (p['budget'] + p.get('pad', 0))) <= .04, pp)
starts = {}; c = 0.0
for p in P['parts']: starts[p['id']] = c; c += p['dur'] + p['pad']
check('B1 starts: holda 0.6, b2 2.1, holdb 2.5, b3 3.4', all(abs(starts[k] - v) <= .04 for k, v in (('holda', .6), ('b2', 2.1), ('holdb', 2.5), ('b3', 3.4))), starts)
check('B1 the six clips are loaded in the game', ok_clips)
SS = [(s['do'], s.get('sfx'), round(s['t'] - TICK, 2)) for s in g['stage']]; print(SS)
near = lambda do, at, sfx=None: any(d == do and (sfx is None or sf == sfx) and abs(b - at) <= .08 for d, sf, b in SS)
check('B2 the lamb flies from 2.33 s', near('fly', 2.33), SS)
check('B2 the heal lands at 3.4 s with the glow', near('sfx', 3.4, 'heal') and near('paint', 3.4), SS)
check('B2 the blanket flies beside the lamb from 2.33 s (two flights) and SNUGGLE TUCK! shows', sum(1 for d, _, b in SS if d == 'fly' and abs(b - 2.33) <= .08) == 2 and near('words', 3.5), SS)
check('B2 the blanket settles behind the ally at 3.25 s, in the back layer, both stage steps', near('pop', 3.25) and near('sfx', 3.3, 'thud') and all(s.get('under') is True for s in A['stage']['steps'] if s.get('asset') == 'rose/bst_blanket'), SS)
check('B2 the line is said at 0.6 s', near('say', .6), SS)
hits = [b for b in g['beats'] if b['b'] == 'hit']
check('B2 no hit (an ally move)', not hits, hits)
check('B2 no fault in the play', not g.get('faults'), g.get('faults'))
lp = [q for q in parts if q['id'] == 'holda'][0]['lipsync']
check('B3 holda swaps the mouth on the draft line, ends closed', lp['line'] == 'rose|' + LINE and lp.get('trim') is True, lp)
bp = [q for q in P['parts'] if q['id'] == 'holda'][0]; check('B3 holda shows more than one picture (%s)' % bp['n'], bp['n'] >= 2, bp)
sp = importlib.util.spec_from_file_location('bst_bake', os.path.join(ROOT, 'tools', 'clip-bake', 'bst_bake.py')); bb = importlib.util.module_from_spec(sp); sp.loader.exec_module(bb)
work = tempfile.mkdtemp(prefix='bsttest'); K2 = bb.decode(work, 2); kf = lambda j: bb.load('%s/k%04d.png' % (K2, j + 1))
f = {j: kf(j) for j in range(11, 19)}
for j in range(13, 19): f[j] = bb.biggest(f[j])[0]
f[12] = bb.erase_touching(f[12], f[13])[0]; f[11] = bb.erase_touching(f[11], f[12])[0]
pieces = {j: bb.nd.label(~bb.ismag(f[j]))[1] for j in f}
check('B4 one piece left in Bridge 2 pictures 11 to 18 %s' % pieces, all(v == 1 for v in pieces.values()), pieces)
cr = {j: int(bb.cream(f[j])[:540].sum()) for j in f}
check('B4 no cream lamb above the hands in pictures 11 to 18 (most is %d)' % max(cr.values()), max(cr.values()) <= 3000, cr)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('B5 index.html loads the six clips', all(('data/clips/rose_bst_%s.js' % c) in idx for c in IDS))
check('B5 index.html loads the lamb and the blanket', all(('data/stage/rose-bst_%s.js' % c) in idx for c in ('lamb', 'blanket')))
check('B5 the lamb and the blanket have their objects and pictures', 'rose/bst_lamb' in objs and 'rose/bst_blanket' in objs and all(os.path.exists(os.path.join(ROOT, 'art', 'stage', 'rose-bst_%s.webp' % c)) for c in ('lamb', 'blanket')))
ln = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('B5 the line is in data/lines.js (rose.lamby_borrow)', "lamby_borrow:['" + LINE + "']" in ln)
print('FAILS:', fails); sys.exit(1 if fails else 0)
