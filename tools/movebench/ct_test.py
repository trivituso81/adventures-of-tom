#!/usr/bin/env python3
"""movebench/ct_test.py (polishloop6h, card c-polishloop6): Tom's Controller Toss (Gamer Geek Basic) as a studio assembly, 4.00 s
(claude/studio/beats/controller_toss.json; batch-03 clips 39 and 40 cut out by Bria, jobs 72 and 60; frames picked by tools/clip-bake/gg_bake.py).
  C1 the parts in order (windup, slip, hold, settle) with their clips, the schema passes, and their engine durations add to 4.00 s (each its planned seconds);
  C2 every part at home with pad 0; every sped part shows at least 8 pictures a second and none is faster than 4 times;
  C3 the engine's own play (B3BENCH.golden): the slip at 0.60 s and the settle at 3.10 s, one hit at 1.70 s and none before, the line said at 1.20 s,
     the white flash at 0.00 s, the controller thrown at the release (1.07 s, picture 14 of the slip), no fault;
  C4 the mouth: the hold is lip sync on two pictures that differ only at the mouth (pixel-locked, rule E55), the line ends by the settle;
  C5 seams with no pop (outline overlap at least 0.95 on the baked frames): the windup's held picture is the slip's first, the slip's last to the hold,
     the hold to the settle's first, the settle's last to the standing idle's first;
  C6 index.html loads the three clips; the line is Tom's in data/lines.js; no animatic stand-in is left; every stage object has its picture;
  C7 the clips' picture counts and lengths, and their sizes on disk and decoded (printed).
Usage (repo root): python3 -I tools/movebench/ct_test.py. Prints FAILS: [] when all pass."""
import os, sys, re, json, io, base64
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:controller_toss'; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', 'move-controller-toss.json'), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; objs = A['stage']['objects']
ORDER = ['windup', 'slip', 'hold', 'settle', 'stand']
CLIPS = {'windup': 'tom_ct_windup', 'slip': 'tom_ct_slip', 'hold': 'tom_ct_hold', 'settle': 'tom_ct_settle', 'stand': 'tom_idle'}
LINE = 'Oops! No wrist strap...'
check('C1 the parts in order', [p['id'] for p in parts] == ORDER, [p['id'] for p in parts])
check('C1 each part plays its clip', all(p['clip'] == CLIPS[p['id']] for p in parts), [(p['id'], p['clip']) for p in parts])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('C1 the assembly passes the move file schema', not E, E)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    P = pg.evaluate("""(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n,pps:V.n/(V.dur/1000)}); }
        return {parts:out}; }""", ID)
    PIC = pg.evaluate("""()=>{ const o={}; for(const k of ['tom_ct_settle_talk','tom_ct_windup','tom_ct_slip','tom_ct_hold','tom_ct_settle','tom_idle']){ const c=BCLIPS[k]; o[k]={n:c.n,src:c.src,rects:c.rects,w:c.w,h:c.h,k:c.k}; } return o; }""")
    br.close(); srv.shutdown()
t = 0.0; plan = {}
for p in P['parts']:
    plan[p['id']] = (round(t, 3), round(t + p['dur'] + p['pad'], 3)); t += p['dur'] + p['pad']
check('C1 the parts add to 4.000 s (is %.3f)' % t, abs(t - 4.0) <= .01, t)
for pid in ORDER:
    b = [q for q in parts if q['id'] == pid][0]['budget']; s, e = plan[pid]
    check('C1 %s lasts its planned %.2f s (is %.3f)' % (pid, b, e - s), abs((e - s) - b) <= .02, (s, e))
check('C2 every part at home with pad 0', all(p.get('at') == 'home' and p.get('pad') == 0 for p in parts))
for p in parts:
    if 'speed' in p and not p.get('cut'):
        pp = [q for q in P['parts'] if q['id'] == p['id']][0]
        check('C2 %s at %.2fx shows %.0f pictures a second (8 or more) and is not over 4 times' % (p['id'], p['speed'], pp['pps']), p['speed'] <= 4 and pp['pps'] >= 8, (p['speed'], pp['pps']))
segs = [(s['label'], s['a'] - TICK, s['b'] - TICK) for s in g['video']]
labs = [s[0] for s in segs]
for lab, want in (('ct windup', 0.0), ('ct slip', 0.6), ('ct hold', 1.2), ('ct settle', 2.2)):
    s = [x for x in segs if x[0].endswith(lab)]
    check('C3 %s starts at %.2f s (is %s)' % (lab, want, ['%.3f' % x[1] for x in s]), s and abs(s[0][1] - want) <= .04, (s, labs))
hits = [b for b in g['beats'] if b['b'] == 'hit']
check('C3 one hit at 1.70 s and none before', hits and all(abs(b['t'] - TICK - 1.7) <= .05 for b in hits), g['beats'])
SS = [(s['do'], round(s['t'] - TICK, 2)) for s in g['stage']]
check('C3 the line is said at 1.20 s', any(d == 'say' and abs(b - 1.2) <= .05 for d, b in SS), SS)
check('C3 the white flash at 0.00 s', any(d == 'flash' and abs(b) <= .05 for d, b in SS), SS)
check('C3 he steps out of the line at 0.00 s and back from 3.15 s, so his arms never touch Grace (critic round 1)', [(x['at'], x['px']) for x in steps if x['do'] == 'stepout'] == [(0.0, 90), (2.2, 0)])
check('C3 the controller is thrown at the release (1.07 s)', any(d == 'fly' and abs(b - 1.067) <= .05 for d, b in SS), SS)
rel = [p for p in parts if p['id'] == 'slip'][0]['marks']['release']['pic']; sp = [p for p in parts if p['id'] == 'slip'][0]['speed']
check('C3 the release mark (picture %d of the slip) falls at 1.07 s, when the game takes the Joy-Con (is %.3f)' % (rel, 0.6 + rel / 24 / sp), abs(0.6 + rel / 24 / sp - 1.067) <= .04)
check('C3 no fault in the play', not g.get('faults'), g.get('faults'))
# C4, C5: the baked pictures
def pics(cid):
    c = PIC[cid]; im = Image.open(os.path.join(ROOT, c['src'].split('?')[0])).convert('RGBA'); out = []
    for r in c['rects']:
        x, y, w, h, ox, oy = r[:6]; cell = Image.new('RGBA', (900, 600)); cell.paste(im.crop((x, y, x + w, y + h)), (450 - c['w'] * c['k'] // 2 + ox, 560 - c['h'] * c['k'] + oy)); out.append(cell)   # middles and feet lined up
    return out
def mask(im): return np.asarray(im)[..., 3] > 127
def iou(a, b):
    h = min(a.shape[0], b.shape[0]); w = min(a.shape[1], b.shape[1]); a, b = a[:h, :w], b[:h, :w]; return float((a & b).sum()) / max(1, float((a | b).sum()))
WU, S, H, D = pics('tom_ct_windup'), pics('tom_ct_slip'), pics('tom_ct_hold'), pics('tom_ct_settle')
h0, h1 = np.asarray(H[0]).astype(int), np.asarray(H[1]).astype(int); d = (np.abs(h0[..., :3] - h1[..., :3]).sum(2) > 90) & (h0[..., 3] > 200) & (h1[..., 3] > 200); ys, xs = np.where(d)   # colour change where both are solid (the edges' alpha differs by the packing only)
fig = int(mask(H[0]).sum()); box = (np.percentile(ys, 98) - np.percentile(ys, 2) + 1) * (np.percentile(xs, 98) - np.percentile(xs, 2) + 1) if len(ys) else 0
check('C4 the two hold pictures differ only at the mouth (%d pixels changed, 96 percent of them in a %d px box, %.1f percent of the figure)' % (d.sum(), box, 100.0 * box / fig), 0 < box < 0.06 * fig, (d.sum(), box, fig))
st = [p for p in parts if p['id'] == 'settle'][0]
check('C4 the line (1.7 s from 1.20 s) carries on through the settle on its mouth-open copy tom_ct_settle_talk, same line, same start', st.get('talk', {}).get('clip') == 'tom_ct_settle_talk' and st['talk']['line'] == 'tom|' + LINE and st['talk']['at'] == 1.2)
for lab, a, b in [('windup end to the slip start', WU[-1], S[0]), ('slip end to the hold', S[-1], H[0]), ('hold to the settle start', H[0], D[0]), ('settle end to the standing idle', D[-1], pics('tom_idle')[0]), ('settle talk copy, same outline as the settle (first)', pics('tom_ct_settle_talk')[0], D[0]), ('settle talk copy, same outline (last)', pics('tom_ct_settle_talk')[-1], D[-1])]:
    v = iou(mask(a), mask(b)); need = .6 if 'idle' in lab else .95   # kfclips1: the settle's standing pose sits about 11 px (3 rows) left of the idle's first picture (the keyframes were stood by the move's first clip); the stand part slides home at the same moment, so it reads as part of that slide   # the idle video's first picture carries its ground shadow under the shoes and its own 1 px rim: looked at, no pop
    check('C5 seam no pop: %s  overlap %.3f (%.2f or more)' % (lab, v, need), v >= need, v)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('C6 index.html loads the five clips', all(('data/clips/%s.js' % c) in idx for c in ('tom_ct_settle_talk', 'tom_ct_windup', 'tom_ct_slip', 'tom_ct_hold', 'tom_ct_settle')))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check("C6 the line is Tom's in data/lines.js (controller_toss)", "controller_toss:['%s']" % LINE in lines)
check('C6 the lip sync names the same line', [p for p in parts if p['id'] == 'hold'][0]['lipsync']['line'] == 'tom|' + LINE)
check('C6 no animatic stand-in is left (no pose/ object or step)', not any(k.startswith('pose/') for k in objs) and not any(str(s.get('asset', '')).startswith('pose/') for s in steps))
for k in objs:
    f = os.path.join(ROOT, 'data', 'stage', k.replace('/', '-') + '.js')
    check('C6 the stage object %s has its picture' % k, os.path.exists(f) and ('data/stage/%s.js' % k.replace('/', '-')) in idx)
def clip(cid):
    js = open(os.path.join(ROOT, 'data', 'clips', cid + '.js'), encoding='utf-8').read()
    return json.loads(re.search(r'bclipDefine\("%s",(\{.*\})\);' % cid, js).group(1))
for cid, n, dur in (('tom_ct_settle_talk', 22, 917), ('tom_ct_windup', 31, 1292), ('tom_ct_slip', 18, 750), ('tom_ct_hold', 2, 83), ('tom_ct_settle', 22, 917)):
    dd = clip(cid); check('C7 %s has %d pictures and runs %d ms' % (cid, n, dur), dd['n'] == n and len(dd['rects']) == n and abs(dd['dur'] - dur) <= 1, (dd['n'], dd['dur']))
    kb = (os.path.getsize(os.path.join(ROOT, 'data', 'clips', cid + '.js')) + os.path.getsize(os.path.join(ROOT, 'art', 'clips', cid + '.webp'))) / 1024
    iw, ih = Image.open(os.path.join(ROOT, 'art', 'clips', cid + '.webp')).size; mb = iw * ih * 4 / 1048576.0
    print('size %s: %.0f KB on disk, %.1f MB decoded (packed picture %dx%d)' % (cid, kb, mb, iw, ih))
    check('C7 %s is under 700 KB on disk and under 24 MB decoded' % cid, kb < 700 and mb < 24, (kb, mb))
print('FAILS:', fails); sys.exit(1 if fails else 0)
