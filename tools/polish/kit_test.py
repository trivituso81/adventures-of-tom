#!/usr/bin/env python3
"""tools/polish/kit_test.py (polishloop1): the polish kit of engine/b3-stage.js (punch, impact, beat, slow, takeover, paint, a shake's curve and freq, storybook words).
Part 1 plays Overweight Bag Bash in the Move Workbench's stub fight (clock stepped by hand, 1/60 s) with kit steps added to its move file in memory, and reads the engine every step.
Part 2 plays the same patched move in a real Battle Lab fight at 951 x 648 (the Duo unfolded sideways, the one size the loop works at for now) and checks the takeover on the real screen (panels gone, two bars, all back after).
Nothing is written to the repo but pictures in tools/shots/polish-kit/. Run (repo root): python3 -I tools/polish/kit_test.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'tools', 'movebench'))
import golden, schema
from playwright.sync_api import sync_playwright
OUT = os.path.join(ROOT, 'tools', 'shots', 'polish-kit'); os.makedirs(OUT, exist_ok=True)
fails = []
def check(n, ok, d=''):
    print(('ok   ' if ok else 'FAIL ') + n + ('' if ok else '  ' + str(d)[:400]), flush=True)
    if not ok: fails.append(n)
MOVE = 'move:overhead_bin_bag_bash'
KIT = [
    {'at': 1.30, 'do': 'punch', 'zoom': 1.3, 'on': 'target', 'in': .08, 'hold': .2, 'out': .3},
    {'at': 1.30, 'do': 'impact', 'frames': 2},
    {'at': 1.30, 'do': 'paint', 'fx': 'clobber-impact', 'on': 'target', 'h': 1.4, 'dur': .5},
    {'at': 1.30, 'do': 'beat', 'sec': .2},
    {'at': 2.00, 'do': 'slow', 'rate': .25, 'sec': .4},
    {'at': 2.60, 'do': 'takeover', 'bars': .1, 'in': .2},
    {'at': 3.00, 'do': 'words', 'text': 'OVERWEIGHT', 'where': 'target', 'size': 3, 'style': 'story', 'hold': .8},
    {'at': 3.40, 'do': 'takeover', 'end': True, 'out': .2},
    {'at': 3.60, 'do': 'shake', 'amp': 6, 'dur': .4, 'curve': 'jolt', 'freq': 18},
]
PROBE = """async ([id,kit,frames])=>{
  const P=bnParse(id); clearTimeout(BN.timer); BN.gen++; BN.on=true; BN.id=id; BN.P=P; BN.kind=P.kind; BN.answer=false; BN.loop=false; BN.ended=false; BN.playing=false; BN.hold=false;
  if(typeof B3C!=='undefined') B3C.need.clear();
  msReset(); if(kit) { const L=JSON.parse(JSON.stringify(msLive(id))); L.assembly.stage.steps=L.assembly.stage.steps.concat(kit); msSet(id,L); }
  if(typeof vpPreload==='function') { vpPreload(['clobber-impact']); for(let i=0;i<100&&!vpLoad('clobber-impact');i++) await new Promise(r=>setTimeout(r,50)); }
  Math.random=BN.upd=bnRng(BN_SEED); bnFight(P); await bngWait(P,20000);
  BN.rec=bnRecNew(); if(!bnBegin(P)) return {error:BN.why};
  const rows=[],pix={},grab=(x,y)=>Array.from(fightCtx.getImageData(Math.round(x*BS),Math.round(y*BS),1,1).data).slice(0,3); let n=0,fired=[];
  const d0=window.b3gDo; window.b3gDo=function(a){ fired.push([a.do,Math.round((B3P.t-BN.t0)*1000)/1000]); return d0.apply(this,arguments); };
  const tgt=()=>{ const k=B3.F.foes[0].key,s=b3Spot(k); return {x:s.x,y:s.y}; };
  for(let i=0;i<460&&!BN.fin;i++){ n++; bnStepTo(n); const t=B3P.t,c=b3xCam(t),s=B3G.shake?b3gShakeAt(t):null;
    rows.push({t:Math.round((t-BN.t0)*10000)/10000,w:B3X.wall,z:c?c.z:1,fx:c?c.fx:null,rate:B3X.rate?B3X.rate.k:null,take:!!B3X.take,extra:B3X.extra,paints:B3X.paints.length,imp:!!B3X.impact,sx:s?s.x:0,sy:s?s.y:0,words:B3G.words.filter(w=>w.style==='story').length});
    if(frames&&frames.includes(n)) { b3Draw(); pix[n]={at:grab(40,40),imp:!!B3X.impact,paint:B3X.paints.length}; } }
  const run=B3G.run,R=msStageRow(id),out={rows,fired,pix,len:run?run.len:null,end:run?run.end:null,extraRun:run?run.extra:null,extraOf:b3xExtraOf(R),tomH:b3gH(B3.F.party.find(u=>u.id==='tom').key),tgt:tgt(),done:BN.fin,doneAt:BN.doneAt,takeAfter:!!B3X.take,rateAfter:!!B3X.rate,faults:window.__faults.slice()};
  window.b3gDo=d0; try{ bnStop(); }catch(e){} msReset(); return out; }"""
REAL = """([move,kit])=>{ const id='move:'+move,L=JSON.parse(JSON.stringify(msLive(id))); L.assembly.stage.steps=L.assembly.stage.steps.concat(kit); msSet(id,L);
  b3LabGo(0,Object.assign({party:['grace','tom','rose','deedee'],formation:null,foes:[{id:'bigone',row:'front'}],level:2,bg:'pond',award:null},b3LabFirstOpt({move}))); }"""
STATE = """()=>{ const app=document.getElementById('b3-app'),st=document.querySelector('#b3-app .battle-stage'),r=e=>{ if(!e) return null; const b=e.getBoundingClientRect(); return [Math.round(b.x),Math.round(b.y),Math.round(b.width),Math.round(b.height)]; },op=id=>{ const e=document.getElementById(id); return e?Number(getComputedStyle(e).opacity):null; },bars=[...document.querySelectorAll('#b3x-take>i')].map(r);
  const run=B3G.run; return {word:B3X.word||null,cls:app.className,stage:r(st),plate:op('b3-plate'),cards:op('b3-cards'),turns:op('b3-turns'),side:op('b3-side'),fx:op('b3-fx'),bars,take:!!B3X.take,mt:run?B3P.t-run.t0:null,end:run?run.end:null,vh:innerHeight}; }"""
with sync_playwright() as pw:
    srv = golden.serve(); base = 'http://127.0.0.1:%d' % srv.server_address[1]
    br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, base)
    plain = pg.evaluate(PROBE, [MOVE, None, None])
    # the frames to draw and read: just before the hit, on the impact frame, after it
    hitN = next(i + 1 for i, r in enumerate(plain['rows']) if r['t'] >= 1.30)
    kit = pg.evaluate(PROBE, [MOVE, KIT, [hitN - 3, hitN + 2, hitN + 30]])
    kit2 = pg.evaluate(PROBE, [MOVE, KIT, None])
    noend = pg.evaluate(PROBE, [MOVE, [s for s in KIT if not s.get('end')], None])
    pg.close()
    # ---- part 2: the takeover on the real screen
    real = {}
    for (W, H, tag) in ((951, 648, 'duo'),):
        p2 = br.new_page(viewport={'width': W, 'height': H}); errs = []
        p2.on('pageerror', lambda e: errs.append(str(e)))
        p2.goto(base + '/index.html'); p2.wait_for_function("()=>typeof B3_LAB!=='undefined'&&typeof b3LabGo==='function'&&typeof msSet==='function'", timeout=120000); p2.wait_for_timeout(1200)
        p2.evaluate(REAL, ['overhead_bin_bag_bash', KIT])
        p2.wait_for_function("()=>typeof B3G!=='undefined'&&B3G.run&&B3G.run.id==='overhead_bin_bag_bash'", timeout=60000)
        before = p2.evaluate(STATE); seen = {'before': before}
        p2.wait_for_function("()=>B3P.t-B3G.run.t0>=3.05", timeout=30000); seen['during'] = p2.evaluate(STATE); p2.screenshot(path=os.path.join(OUT, 'takeover-%s.png' % tag))
        p2.wait_for_function("()=>B3G.run.end!=null", timeout=30000); p2.wait_for_timeout(1500); seen['after'] = p2.evaluate(STATE); p2.screenshot(path=os.path.join(OUT, 'after-%s.png' % tag))
        seen['errs'] = errs; real[tag] = seen; p2.close()
    br.close(); srv.shutdown()
R0, R1 = plain['rows'], kit['rows']
def at(rows, t): return min(rows, key=lambda r: abs(r['t'] - t))
check('the plain move and the move with the kit both play to the end with no game fault', plain.get('done') and kit.get('done') and not plain.get('faults') and not kit.get('faults'), (plain.get('error'), kit.get('error'), kit.get('faults')))
check('K0 a move with no kit step is untouched: no extra seconds, the clock never held (every step moves it 1/60 s)', plain['extraRun'] == 0 and all(abs((b['t'] - a['t']) - 1 / 60) < 2e-4 for a, b in zip(R0, R0[1:])), plain['extraRun'])
# the clock: one row per real 1/60 s; the beat holds it, the slow runs it at a quarter
held = [b for a, b in zip(R1, R1[1:]) if abs(b['t'] - a['t']) < 1e-6]; slow = [b for a, b in zip(R1, R1[1:]) if 1e-6 < (b['t'] - a['t']) < .9 / 60]
check('K2 beat: the battle clock stands still for 0.2 real seconds (%d steps of 1/60 s) at the hit' % len(held), 11 <= len(held) <= 13 and all(abs(r['t'] - 1.30) < .03 for r in held), (len(held), held[:1]))
check('K3 slow: the clock runs at a quarter speed for 0.4 real seconds (%d steps) from 2.0 s' % len(slow), 23 <= len(slow) <= 25 and all(1.98 <= r['t'] <= 2.15 for r in slow), (len(slow), slow[:1], slow[-1:]))
want = .2 + .4 * .75
check('K2 K3 the run notes %.3f extra real seconds (beat 0.2 + slow 0.4 x 0.75) and b3xExtraOf gives the same from the move file' % want, abs(kit['extraRun'] - want) < .02 and abs(kit['extraOf'] - want) < 1e-6, (kit['extraRun'], kit['extraOf']))
check('K2 K3 the move is as long on the clock as without the kit (%.3f against %.3f); the kit steps fire at their own clock moments' % (kit['end'], plain['end']), abs(kit['end'] - plain['end']) < .02 and all(any(d == s['do'] and abs(t - s['at'] - .017) < .03 for d, t in kit['fired']) for s in KIT), kit['fired'])
# the punch
zs = [r for r in R1 if r['z'] > 1.0005]; zmax = max(r['z'] for r in R1)
check('K1 punch: the camera is at rest before the hit and zooms from it', all(r['z'] == 1 for r in R1 if r['t'] < 1.29) and zs and abs(zs[0]['t'] - 1.30) < .04, zs[:1])
check('K1 punch: it passes 1.3 by a little (most %.3f) and never more than a tenth of the push' % zmax, 1.3 < zmax <= 1.3 + .3 * .12, zmax)
check('K1 punch: about the monster hit (x %.0f, the target stands at %.0f)' % (zs[0]['fx'], kit['tgt']['x']), abs(zs[0]['fx'] - kit['tgt']['x']) < 2, (zs[0]['fx'], kit['tgt']))
back = [r for r in R1 if r['t'] > 1.30 + .08 + .2 + .3 + .04]
check('K1 punch: back at rest 0.58 s of clock after it began, and it stays there', all(r['z'] == 1 for r in back), [r for r in back if r['z'] != 1][:2])
# the impact frame (drawn frames read from the field's own picture)
px = kit['pix']; a, b, c = [px[str(k)] if str(k) in px else px[k] for k in sorted(int(x) for x in px)]
check('K4 impact: the frame at the hit is the negative of the field (a sky pixel %s became %s) and the next read is normal again (%s)' % (a['at'], b['at'], c['at']), b['imp'] and not a['imp'] and not c['imp'] and all(abs((255 - a['at'][i]) - b['at'][i]) <= 40 for i in range(3)) and all(abs(a['at'][i] - c['at'][i]) <= 40 for i in range(3)), (a, b, c))
check('K4 impact: it is timed on real seconds, so it ends inside the 0.2 s beat (2 pictures at 24 a second)', any(r['imp'] for r in held[:2]) and not any(r['imp'] for r in held[6:]) and not any(r['imp'] for r in R1 if r['t'] > 1.35), [(r['t'], r['imp']) for r in held])
# paint
pr = [r for r in R1 if r['paints']]
check('K6 paint: the painted clobber-impact is on the field for 0.5 s of clock from the hit (with the painted burst Overweight Bag Bash has of its own, polishloop4, two paint steps fire)', pr and abs(pr[0]['t'] - 1.30) < .04 and abs(pr[-1]['t'] - 1.80) < .05 and b['paint'] == 2, (pr[:1], pr[-1:], b))
# takeover
tk = [r for r in R1 if r['take']]
check('K5 takeover: on from 2.6 s to 3.4 s of clock, off after, and not left on when the move ends', tk and abs(tk[0]['t'] - 2.60) < .04 and abs(tk[-1]['t'] - 3.40) < .04 and not kit['takeAfter'] and not kit['rateAfter'], (tk[:1], tk[-1:], kit['takeAfter']))
check('K5 takeover: a move that never ends its takeover has it ended by the engine with the move', not noend['takeAfter'] and any(r['take'] for r in noend['rows']), noend['takeAfter'])
# words and shake
sw = [r for r in R1 if r['words']]
check('K8 storybook words: on the field from 3.0 s for its hold', sw and abs(sw[0]['t'] - 3.0) < .04 and sw[-1]['t'] - sw[0]['t'] > .7, (sw[:1], sw[-1:]))
sh = [r for r in R1 if 3.6 <= r['t'] <= 4.02]; amp = lambda r: max(abs(r['sx']), abs(r['sy']))
late = [amp(r) for r in sh if r['t'] > 3.6 + .2]
check('K7 shake: a jolt at 18 shakes a second is never over 6 px, is nearly gone by half its time (most %s px), and plays the same twice' % (max(late) if late else None), sh and max(amp(r) for r in sh) <= 6 and max(late) <= 1 and [(r['sx'], r['sy']) for r in sh] == [(r['sx'], r['sy']) for r in kit2['rows'] if 3.6 <= r['t'] <= 4.02], [(r['t'], r['sx'], r['sy']) for r in sh][:6])
# the schema
C = schema.ctx()
def errs(steps):
    E, W = [], []; schema.check_stage({'steps': steps, 'objects': {}}, 'stage', C, E, W); return E
check('K9 the move file schema takes every kit step of this test', errs(KIT) == [], errs(KIT))
bad = [{'at': 1, 'do': 'punch', 'zoom': 2}, {'at': 1, 'do': 'beat', 'sec': 3}, {'at': 1, 'do': 'slow', 'rate': 1, 'sec': .4}, {'at': 1, 'do': 'takeover', 'bars': .5}, {'at': 1, 'do': 'paint'}, {'at': 1, 'do': 'impact', 'frames': 9}, {'at': 1, 'do': 'shake', 'amp': 4, 'curve': 'wobble'}, {'at': 1, 'do': 'words', 'text': 'X', 'style': 'pixel'}]
check('K9 and refuses each of eight out-of-range ones', all(len(errs([s])) >= 1 for s in bad), [s for s in bad if not errs([s])])
# ---- part 2
for tag, S in real.items():
    b4, du, af = S['before'], S['during'], S['after']
    check('T1 %s: no page error' % tag, not S['errs'], S['errs'][:2])
    check('T2 %s: before the takeover the panels show and the field is where it always is' % tag, 'b3x-take' not in b4['cls'] and b4['plate'] == 1 and b4['cards'] == 1, b4)
    check('T3 %s: during it (3.05 s) the monster plate, the family cards, the turn bar and the side panel are gone and the damage layer is not' % tag, du['take'] and 'b3x-take' in du['cls'] and du['plate'] == 0 and du['cards'] == 0 and du['turns'] == 0 and du['side'] == 0 and du['fx'] == 1, du)
    if tag == 'port':
        mid = du['stage'][1] + du['stage'][3] / 2
        check('T4 port: the field stands in the middle of the screen (its middle at %.0f of %d) with no bars' % (mid, du['vh']), abs(mid - du['vh'] / 2) <= 3 and all(x[3] == 0 for x in du['bars']), du)
    else:
        check('T4 %s: the field stays put' % tag if False else 'T4 duo: the field stays put and two bars of a tenth of its height (%s px) close it in at top and bottom' % [x[3] for x in du['bars']], du['stage'] == b4['stage'] and len(du['bars']) == 2 and all(abs(x[3] - round(du['stage'][3] * .1)) <= 1 for x in du['bars']) and du['bars'][0][1] == du['stage'][1] and abs(du['bars'][1][1] + du['bars'][1][3] - (du['stage'][1] + du['stage'][3])) <= 1, du)
    W_ = du.get('word') or {}
    check('T6 %s: the storybook word is whole inside what the screen shows (the field is cut %.0f units each side here; the word spans %.0f to %.0f of %.0f to %.0f)' % (tag, W_.get('l', -1), W_.get('x', 0) - W_.get('half', 0), W_.get('x', 0) + W_.get('half', 0), W_.get('l', 0), W_.get('r', 0)), bool(W_) and W_['l'] > 5 and W_['x'] - W_['half'] >= W_['l'] - .5 and W_['x'] + W_['half'] <= W_['r'] + .5, W_)
    check('T5 %s: after the move everything is back (panels shown, field in place, no class left)' % tag, 'b3x-take' not in af['cls'] and 'b3x-out' not in af['cls'] and af['plate'] == 1 and af['cards'] == 1 and af['stage'] == b4['stage'] and not af['take'], af)
print('pictures:', OUT)
print('FAILS:', fails); sys.exit(1 if fails else 0)
