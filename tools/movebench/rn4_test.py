#!/usr/bin/env python3
"""movebench/rn4_test.py (deedeekf7, card c-deedeekf7): Deedee's four Registered Nut moves wired on Tom's keyframes (tools/clip-bake/rn4_bake.py, tools/polish/rn4_wire.py):
Alcohol-Swab Wipe (asw), Cherry-Cup Liquid Medicine (ccm), Warm-Blanket Triage Ward (wbt), To the Moon & Back (tmb).
  R1 each assembly passes the move file schema; its parts end inside its length (asw 5.0 with the runs, ccm and wbt 7.0, tmb 10.0); every part within 0.25 to 13x, 8 pictures a second above 4x
  R2 the engine's own play (B3BENCH.golden) of each: no fault; its say step, its hit or landing and its key steps at their seconds
  R3 every clip and prop is loaded; each mouth clip is two pictures; the two canvas transitions (ccm bump, wbt flip) are 6 pictures each; index.html loads them all
  R4 the lines: the three new or changed lines are in data/lines.js word for word; the moon line is baked and its mouth envelope is there
  R5 the joins: a backward part starts on its clip's last picture and ends on its first
Usage (repo root): python3 -I tools/movebench/rn4_test.py. Prints FAILS: [] when all pass."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
TICK = .017
M = {'asw': ('alcohol-swab-wipe', 'alcohol_swab_wipe', 5.0, ['b1', 'helda', 'b2', 'heldb', 'wipe', 'holda']),
     'ccm': ('cherry-cup-liquid-medicine', 'cherry_cup_liquid_medicine', 7.0, ['b1', 'helda', 'bump', 'heldb', 'b3']),
     'wbt': ('bring-a-jacket-ward', 'bring_a_jacket_ward', 7.0, ['b1', 'helda', 'flip', 'heldb', 'b3']),
     'tmb': ('to-the-moon-and-back', 'to_the_moon_and_back', 10.0, ['b1', 'helda', 'b2', 'heldb', 'b3', 'heldc', 'b4'])}
PROPS = ['asw_swipe', 'ccm_cup', 'wbt_folded', 'wbt_wrap', 'tmb_moon', 'tmb_wave', 'tmb_beam']
EXPECT = {'asw': [('say', 1.0), ('pop', 2.8), ('words', 2.8), ('freeze', 2.8), ('foe', 2.8), ('pop', 3.067), ('pop', 3.333)],
          'ccm': [('say', .7), ('fly', 2.93), ('pop', 4.2), ('paint', 4.25), ('status', 4.2)],
          'wbt': [('say', .7), ('fly', 2.67), ('pop', 3.7), ('paint', 3.75), ('status', 3.7)],
          'tmb': [('takeover', 0), ('dim', 0), ('roll', .5), ('say', 1.3), ('flash', 4.6), ('fly', 5.0), ('foe', 5.3), ('slow', 5.3), ('pop', 5.6), ('status', 6.0), ('dim', 8.0), ('takeover', 9.2)]}
specs = {c: json.load(open(os.path.join(ROOT, 'data', 'moves', f'move-{v[0]}.json'), encoding='utf-8')) for c, v in M.items()}
for c, (slug, mid, length, _) in M.items():
    A = specs[c]['live']['assembly']; E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
    check(f'R1 {c} passes the move file schema', not E, E)
JS = """(id)=>{ const R=msStageRow0(id).alt,out=[];
    for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
      if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
      out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,start:p.start||0,n:V.n,pps:V.n/(V.dur/1000),nb:base.n,f0:base.frames.indexOf(V.frames[0]),fl:base.frames.indexOf(V.frames[V.n-1]),rev:!!p.reverse,lip:!!p.lipsync}); }
    return out; }"""
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    G = {c: pg.evaluate('(id)=>B3BENCH.golden(id)', 'move:' + v[1]) for c, v in M.items()}
    P = {c: pg.evaluate(JS, 'move:' + v[1]) for c, v in M.items()}
    clips = {c: pg.evaluate("(a)=>a[1].map(x=>BCLIPS['deedee_'+a[0]+'_'+x]?BCLIPS['deedee_'+a[0]+'_'+x].n:0)", [c, v[3]]) for c, v in M.items()}
    props = [pg.evaluate("(a)=>!!msStageRow0(a[0]).alt.assets['deedee/'+a[1]]", ['move:' + M[p[:3]][1], p]) for p in PROPS]
    lipsec = pg.evaluate("(k)=>typeof B3LIP!=='undefined'&&B3LIP[k]?B3LIP[k].sec:null", 'deedee|I love you to the moon... AND BACK!')
    br.close(); srv.shutdown()
for c, (slug, mid, length, names) in M.items():
    A = specs[c]['live']['assembly']; T = A['timing']; run = (T.get('approachSec', 0) + T.get('returnSec', 0)) if T.get('approach') == 'run' else 0
    t = 0
    for p in P[c]: t = max(t, p['start']) + p['dur'] + p['pad']
    t += run
    check(f'R1 {c} the parts end inside its length ({t:.2f} s of {length} s)', t <= length + .05 and t >= length - 1.0, t)
    for p, q in zip(A['parts'], P[c]):
        if q['lip']: continue
        sp = p.get('speed', 1)
        check(f"R1 {c} {p['id']} at {sp:.2f}x, {q['pps']:.0f} pictures a second", .25 <= sp <= 13 and (sp <= 4 or q['pps'] >= 8), (sp, q['pps']))
        if q['rev']: check(f"R5 {c} {p['id']} plays backward (starts on the last picture, ends on the first)", q['f0'] == q['nb'] - 1 and q['fl'] == 0, q)
    g = G[c]; off = 1.5 if c == 'tmb' else 0   # the engine's Capstone banner (1.5 s) comes first
    SS = [(s['do'], round(s['t'] - TICK - off, 2)) for s in g['stage']]
    check(f'R2 {c} no fault in the play', not g.get('faults'), g.get('faults'))
    for do, at in EXPECT[c]: check(f'R2 {c} {do} at {at} s', any(d == do and abs(b - at) <= .15 for d, b in SS), SS)
    check(f'R3 {c} every clip is loaded ({len(names)})', all(clips[c]), clips[c])
    for n, k in zip(names, clips[c]):
        if n in ('helda',) or (c == 'tmb' and n == 'heldb'): check(f'R3 {c} {n} is two pictures (mouth closed, open)', k == 2, k)
        if n in ('bump', 'flip'): check(f'R3 {c} {n} (free canvas transition) is 6 pictures', k == 6, k)
check('R3 the seven props are loaded', all(props), dict(zip(PROPS, props)))
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('R3 index.html loads every clip and prop', all(f'data/clips/deedee_{c}_{n}.js' in idx for c, v in M.items() for n in v[3]) and all(f'data/stage/deedee-{p}.js' in idx for p in PROPS))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
for k, v in (('bundle_up', 'Bundle up! Warm beats cold.'), ('swab_cold', "Hold still. This'll be cold."), ('cherry_hatch', "Down the hatch, everybody! It's cherry!"), ('moonshot', 'I love you to the moon... AND BACK!')):
    check(f'R4 {k} is "{v}"', json.dumps(k) + ': ' + json.dumps([v]) in lines, '')
check('R4 the moon line is baked and its mouth envelope is there (%.2f s)' % (lipsec or 0), lipsec and 3.5 <= lipsec <= 4.0, lipsec)
print('FAILS:', fails); sys.exit(1 if fails else 0)
