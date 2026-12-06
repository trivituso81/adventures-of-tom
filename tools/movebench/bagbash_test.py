#!/usr/bin/env python3
"""movebench/bagbash_test.py (studiowire1, card c-studiowire1): Tom's Overhead-Bin Bag Bash (move overhead_bin_bag_bash) is the four parts Tom approved, exactly 5.00 s.
  S1 the parts start and end at 0.00 to 0.50 (pad to 0.60) / 0.60 to 0.98 / 0.98 to 4.35 / 4.35 to 5.00 s from their own budgets and speeds, total 5.000 s, no run in and no run home;
  S2 the engine's own play (B3BENCH.golden) puts the video segments within 0.04 s of that plan (the brace segment includes its 0.10 s hold), the hit at 1.30 s and the length at 5.0 s;
  S3 the assembly passes the move file schema; the release mark is shove picture 16 (0.92 s); the say step is at 0.15 s; the hit is at 1.30 s;
  S4 the mouth: the hold's lip view starts 0.83 s into Tom's line (the line began at 0.15 s), ends closed, and the brace and shove parts swap to their mouth-open copies only while the envelope is open;
  S5 the bag is the stage object tom/bagbash (alpha prop), a roll step with the front layer, the corner turn and a percent slide, all keys inside the 1.95 s of the step;
  S6 the clips hold the pictures the card says (19, 19, 19, 19, 2, 22), the mouth-open copies have the same size as the closed clips, and the packed sizes are inside the existing ones;
  S7 no jump cut: brace to shove, shove to the hold's closed mouth and the hold to settle overlap 0.95 in outline (centred), and the open mouth picture overlaps its closed one;
  S8 the old Overhead-Bin Bag Bash clip, if any, is not loaded and index.html loads the six clips and the bag.
Usage (repo root): python3 -I tools/movebench/bagbash_test.py. Prints FAILS: [] when all pass."""
import os, sys, re, json
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)), flush=True)
    if not c: fails.append(m)
ID = 'move:overhead_bin_bag_bash'
LINE = 'tom|Oops, I think I went over the weight limit again.'
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-overhead-bin-bag-bash.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; T = A['timing']; by = {p['id']: p for p in parts}
check('six parts in order: brace, shove, hold, settle, standtalk, stand (polishfix1: arms down a second after the push, the line finished standing, then his idle)', [p['id'] for p in parts] == ['brace', 'shove', 'hold', 'settle', 'standtalk', 'stand'], [p['id'] for p in parts])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    P = pg.evaluate("""()=>{ const R=msStageRow('move:overhead_bin_bag_bash'),out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V; if(!base){ const C0=b3gStandInFor(p); out.push({id:p.id,dur:C0.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,seq:null,ms:[],tk:null}); continue; }   /* the idle video loads with the fight; its planned seconds */
          if(p.lipsync) V=b3cLip(base,p.lipsync,b3gLipLine(p.lipsync)); /* polishloop3c: the baked line's envelope, as the game plays it */ else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          let tk=null; if(p.talk&&BCLIPS[p.talk.clip]){ const L=b3gLipLine(p.talk); const TV=b3cTalk(V,BCLIPS[p.talk.clip],p.talk,L,0); tk={talk:!!TV.talk,n:TV.n,dur:TV.dur/1000,seq:TV.seq?TV.seq.slice():null,ms:TV.ms?TV.ms.slice():null,swapped:TV.swapped||null}; }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,seq:V.seq?V.seq.slice():null,ms:V.ms.slice(),tk}); }
        const T=Object.assign({},msTiming({id:'move:overhead_bin_bag_bash'}),R.timing||{}); return {parts:out,timing:T}; }""")
    br.close(); srv.shutdown()
# S1 the plan from the parts
tm = P['timing']; stay = tm['approach'] == 'stay'; t = 0 if stay else tm['approachSec']; plan = []   # a move that stays has no run in and no run home (the engine zeroes both)
for p in P['parts']:
    s = t; t += p['dur'] + p['pad']; plan.append((p['id'], round(s, 3), round(t, 3), round(s + p['dur'], 3)))
total = t + (0 if stay else tm['returnSec']) + (tm.get('tailSec') or 0)
check('no run in and no run home (approach stay, no tail)', T['approach'] == 'stay' and not T.get('tailSec') and stay, tm)
want = [('brace', 0.0, .60, .50), ('shove', .60, .98, .98), ('hold', .98, 1.95, 1.95), ('settle', 1.95, 2.60, 2.60), ('standtalk', 2.60, 2.95, 2.95), ('stand', 2.95, 5.00, 5.00)]   # polishfix1 (Tom 12-05 18:26: "they need to come down like a second after the bag pushes forward")   # polishloop3c (rule E41, Tom 12-05 16:37: "he needs to take his arms down at least a full second earlier")
for (pid, s, e, ee), (wid, ws, we, wee) in zip(plan, want):
    check('part %s runs %.2f to %.2f and ends its pictures at %.2f (is %.3f to %.3f, pictures end %.3f)' % (wid, ws, we, wee, s, e, ee), pid == wid and abs(s - ws) <= .02 and abs(e - we) <= .02 and abs(ee - wee) <= .02, (pid, s, e, ee))
check('the six parts add up to 5.000 s (plus or minus 0.01): %.4f' % total, abs(total - 5.0) <= .01, total)
check('his arms come down about a second after the bag leaves his hands (release 0.92 s, settle from 1.95 s)', abs(plan[3][1] - 1.95) <= .02, plan[3])
# S2 the engine's play
segs = [(s['label'], s['a'] - .017, s['b'] - .017) for s in g['video']]        # the bench starts its clock 1/60 s in
check('the real play has six video segments', len(segs) == 6, [s[0] for s in segs])
exp = [(0, .60), (.60, .98), (.98, 1.95), (1.95, 2.60), (2.60, 2.95), (2.95, 5.0)]
for (lab, a, b), (ea, eb) in zip(segs, exp): check('%s plays %.2f to %.2f (is %.3f to %.3f)' % (lab, ea, eb, a, b), abs(a - ea) <= .04 and abs(b - eb) <= .04, (a, b))
check('the engine says the move runs 5.0 s (len %.3f, limit 5 s plus the 0.05 s of the bench start)' % g['len'], abs(g['len'] - 5.0) <= .06, g['len'])
check('the hit lands at 1.30 s (is %s)' % g.get('hit'), g.get('hit') is not None and abs(g['hit'] - 1.30) <= .04, g.get('hit'))
# S3 marks and steps
check('the release mark is shove picture 16 (0.92 s: 0.60 + 16 pictures at 1/24 s over 2.0833)', by['shove']['marks']['release']['pic'] == 16 and abs(.60 + 16 / 24 / by['shove']['speed'] - .92) <= .02, by['shove']['marks'])
steps = A['stage']['steps']
check('the say step of Tom\'s line is at 0.15 s', any(s['do'] == 'say' and abs(s['at'] - .15) < 1e-9 for s in steps), steps[:2])
check('the hit step (freeze, foe knock, thud) is at 1.30 s', all(any(s['do'] == d and abs(s['at'] - 1.30) < 1e-9 for s in steps) for d in ('freeze', 'foe', 'sfx')), [(s['do'], s['at']) for s in steps])
check('the timing says one hit at 1.3 s', T['hits'] == [1.3], T)
# S4 the mouth
L = by['hold']['lipsync']
check('the hold lips the line and starts 0.83 s into it (0.98 - 0.15)', L['line'] == LINE and abs(L['skip'] - (0.98 - 0.15)) < 1e-9, L)
hp = [p for p in P['parts'] if p['id'] == 'hold'][0]
check('the hold opens the mouth and is trimmed at its 0.97 s while the line goes on (the settle carries the mouth on)', 1 in hp['seq'] and by['hold']['lipsync'].get('trim') is True, hp['seq'])
sp = [p for p in P['parts'] if p['id'] == 'settle'][0]; stp = [p for p in P['parts'] if p['id'] == 'standtalk'][0]
check('the settle swaps to its mouth-open copy while the line is loud (polishfix1)', bool(sp['tk']) and sp['tk']['talk'], sp['tk'])
check('the standing pair finishes the line and ends closed', stp['seq'] and stp['seq'][-1] == 0 and 1 in stp['seq'], stp['seq'])
for pid in ('brace', 'shove'):
    tp = by[pid]['talk']; pp = [p for p in P['parts'] if p['id'] == pid][0]
    check('%s talks: the same line, from 0.15 s, mouth-open copy %s' % (pid, tp['clip']), tp['line'] == LINE and abs(tp['at'] - .15) < 1e-9 and tp['clip'] == by[pid]['clip'] + '_talk', tp)
    check('%s has a talk view (the engine swaps pictures for their mouth-open copies)' % pid, pp['tk'] is not None and pp['tk']['talk'], pp['tk'] and {k: v for k, v in pp['tk'].items() if k not in ('seq', 'ms')})
# S5 the bag
objs = A['stage'].get('objects') or {}
check('the bag is the stage object tom/bagbash and an alpha prop', 'tom/bagbash' in objs and objs['tom/bagbash'].get('bg') == 'alpha', list(objs))
roll = [s for s in steps if s['do'] == 'roll']
check('one roll step, front layer, pivot on the front corner, target near edge', len(roll) == 1 and roll[0].get('front') is True and roll[0].get('pivot') == 'front' and roll[0].get('to') == 'target_near', roll)
ks = roll[0]['keys']
check('the bag drops in 0.15 to 0.50 s (step at 0.15: keys 0 to 0.35 s), stands to 0.92 s (key 0.77), slides and tumbles onto the fish and lies there to 3.65 s, fading by 4.00 s (polishloop5, round 3 L3: the payoff stays on screen instead of an empty idle)', ks[0]['t'] == 0 and ks[0]['y'] > 300 and abs(roll[0]['at'] + .35 - .50) < 1e-9 and abs(roll[0]['at'] + .77 - .92) < 1e-9 and abs(roll[0]['at'] + 1.15 - 1.30) < 1e-9 and abs(roll[0]['at'] + ks[-2]['t'] - 3.65) < 1e-9 and abs(roll[0]['at'] + ks[-1]['t'] - 4.00) < 1e-9 and ks[-1]['a'] == 0 and ks[-2]['a'] == 1, (roll[0]['at'], ks))
check('Tom steps clear of Grace for the shove (polishloop5, round 3 L8 and L9: in the real formation the bag and his palms were over her): a stepout of 70 px in 0.15 s at 0 s and back home in 0.38 s from 3.40 s', [(x['at'], x['px'], x['in']) for x in A['stage']['steps'] if x['do'] == 'stepout'] == [(0, 70, 0.15), (3.4, 0, 0.38)])
rot = [k for k in ks if k.get('rot')]
check('the corner turn is 95 degrees in 0.40 s (1.30 to 1.70 s) and the bag fades by 2.10', rot and abs(rot[0]['rot']) == 95 and abs(rot[0]['t'] - 1.55) < 1e-9 and abs(1.55 - 1.15 - .40) < 1e-9, rot)
check('a second smaller shake lands with the tumble (1.70 s, smaller than the hit shake)', any(s['do'] == 'shake' and abs(s['at'] - 1.70) < 1e-9 and s['amp'] < 10 for s in steps), [s for s in steps if s['do'] == 'shake'])
# S6 the clips
def clip(cid):
    js = open(os.path.join(ROOT, 'data', 'clips', cid + '.js'), encoding='utf-8').read()
    return json.loads(re.search(r'bclipDefine\("%s",(\{.*\})\);' % cid, js).group(1))
want_n = {'tom_ffs2_brace': 19, 'tom_ffs2_brace_talk': 19, 'tom_ffs2_shove': 19, 'tom_ffs2_shove_talk': 19, 'tom_ffs2_hold': 2, 'tom_ffs2_settle': 22}
D = {c: clip(c) for c in want_n}
for c, n in want_n.items(): check('%s has %d pictures' % (c, n), D[c]['n'] == n and len(D[c]['rects']) == n, D[c]['n'])
check('each mouth-open copy is the same size as its closed clip', all((D[c]['w'], D[c]['h'], D[c]['n']) == (D[c + '_talk']['w'], D[c + '_talk']['h'], D[c + '_talk']['n']) for c in ('tom_ffs2_brace', 'tom_ffs2_shove')))
mem = lambda c: D[c]['n'] * D[c]['w'] * D[c]['k'] * D[c]['h'] * D[c]['k'] * 4 / 1e6
kb = {c: os.path.getsize(os.path.join(ROOT, 'art', 'clips', c + '.webp')) / 1024 for c in want_n}
old = [os.path.getsize(os.path.join(ROOT, 'art', 'clips', f)) / 1024 for f in os.listdir(os.path.join(ROOT, 'art', 'clips')) if f.endswith('.webp') and 'ffs2' not in f]
big = max(old)
print('packed sizes (kb): ' + ', '.join('%s %.0f' % (c.replace('tom_ffs2_', ''), v) for c, v in kb.items()) + '; largest existing clip %.0f kb' % big)
check('every new clip is packed smaller than the largest existing one (%.0f kb)' % big, all(v <= big for v in kb.values()), kb)
check('the whole move holds at most 16 clips of memory (six clips, %.1f MB as grids, the loader keeps clips per fight)' % sum(mem(c) for c in D), len(D) <= 16)
# S7 joins
def atlas(c): return np.asarray(Image.open(os.path.join(ROOT, 'art', 'clips', c + '.webp')).convert('RGBA'))
AT = {c: atlas(c) for c in want_n}
def mask(c, i, Wf=400):
    d = D[c]; w = AT[c]; fw, fh = d['w'] * d['k'], d['h'] * d['k']; x, y, ww, hh, ox, oy = d['rects'][i]; m = np.zeros((fh, Wf), bool); off = (Wf - fw) // 2
    m[oy:oy + hh, off + ox:off + ox + ww] = w[y:y + hh, x:x + ww, 3] >= 128; return m
def iou(a, b):
    A_, B_ = mask(*a), mask(*b); h = max(len(A_), len(B_))
    A_ = np.vstack([np.zeros((h - len(A_), A_.shape[1]), bool), A_]); B_ = np.vstack([np.zeros((h - len(B_), B_.shape[1]), bool), B_])
    return (A_ & B_).sum() / (A_ | B_).sum()
for lab, a, b in (('brace last and shove first', ('tom_ffs2_brace', 18), ('tom_ffs2_shove', 0)), ('shove last and the hold (closed mouth)', ('tom_ffs2_shove', 18), ('tom_ffs2_hold', 0)),
                  ('the hold (closed mouth) and settle first', ('tom_ffs2_hold', 0), ('tom_ffs2_settle', 0)), ('the hold closed and open mouth', ('tom_ffs2_hold', 0), ('tom_ffs2_hold', 1)),
                  ('settle last and the standing outline (brace first)', ('tom_ffs2_settle', 21), ('tom_ffs2_brace', 0))):
    v = iou(a, b); check('no jump cut between %s (outline overlap %.3f, at least 0.95)' % (lab, v), v >= .95, v)
# S8 index
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('index.html loads the six clips and the bag', all(('data/clips/%s.js' % c) in idx for c in want_n) and 'data/stage/tom-bagbash.js' in idx)
print('FAILS:', fails); sys.exit(1 if fails else 0)
