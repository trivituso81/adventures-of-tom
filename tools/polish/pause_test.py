#!/usr/bin/env python3
"""tools/polish/pause_test.py (pausehold1, card c-pausehold1): the stage step `pause` of engine/b3-stage.js (engine/b3-vfx.js b3vPause).
Plays Overweight Bag Bash in the Move Workbench's stub fight (clock stepped by hand) with a pause step added in memory and reads the engine each step: the monster the move is aimed at is drawn at one
fixed moment for the whole pause and at the clock before and after; the family is not held; a move without the step has no hold of that kind; a pause over 6 s is cut to 6 s; the schema accepts the step.
Run (repo root): python3 -I tools/polish/pause_test.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, os.path.join(ROOT, 'tools', 'movebench'))
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(n, ok, d=''):
    print(('ok   ' if ok else 'FAIL ') + n + ('' if ok else '  ' + str(d)[:400]), flush=True)
    if not ok: fails.append(n)
MOVE = 'move:overhead_bin_bag_bash'
PROBE = """async ([id,kit])=>{
  const P=bnParse(id); clearTimeout(BN.timer); BN.gen++; BN.on=true; BN.id=id; BN.P=P; BN.kind=P.kind; BN.answer=false; BN.loop=false; BN.ended=false; BN.playing=false; BN.hold=false;
  if(typeof B3C!=='undefined') B3C.need.clear();
  msReset(); if(kit) { const L=JSON.parse(JSON.stringify(msLive(id))); L.assembly.stage.steps=L.assembly.stage.steps.concat(kit); msSet(id,L); }
  Math.random=BN.upd=bnRng(BN_SEED); bnFight(P); await bngWait(P,20000);
  BN.rec=bnRecNew(); if(!bnBegin(P)) return {error:BN.why};
  const foe=B3.F.foes[0].key,me=B3.F.party.find(u=>u.id==='tom').key,rows=[]; let n=0;
  for(let i=0;i<700&&!BN.fin;i++){ n++; bnStepTo(n); const t=B3P.t; const f=b3vTimeOf(foe,t),m=b3vTimeOf(me,t);
    rows.push({t:Math.round((t-BN.t0)*10000)/10000,foeHeld:!!f.h,foeT:Math.round((f.t-BN.t0)*10000)/10000,meHeld:!!m.h,holds:B3V.holds.map(h=>[h.src,h.dur])}); }
  try{ bnStop(); }catch(e){} msReset(); return {rows}; }"""
with sync_playwright() as pw:
    srv = golden.serve(); base = 'http://127.0.0.1:%d' % srv.server_address[1]
    br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, base)
    plain = pg.evaluate(PROBE, [MOVE, None])
    check('without the step the monster is never held by a pause', not any(s.startswith('pause:') for r in plain['rows'] for s, d in r['holds']), plain['rows'][:1])
    check('the schema accepts a pause step', 'pause' in schema.STAGE_DO)
    for dur in (3.0, 9.0):
        r = pg.evaluate(PROBE, [MOVE, [{'at': 1.30, 'do': 'pause', 'on': 'target', 'dur': dur}]])
        rows = r['rows']; want = min(dur, 6.0)
        held = [x for x in rows if x['foeHeld'] and any(s.startswith('pause:') for s, d in x['holds'])]
        check('%.0f s: the monster is held for a stretch' % dur, len(held) > 30, len(held))
        if not held: continue
        t0, t1 = held[0]['t'], held[-1]['t']
        check('%.0f s: the hold lasts %.1f s (to a step of the clock)' % (dur, want), abs((t1 - t0) - want) < .05, (t0, t1))
        check('%.0f s: held from the step (1.30 s)' % dur, abs(t0 - 1.30) < .05, t0)
        check('%.0f s: one fixed picture moment the whole hold' % dur, len({x['foeT'] for x in held}) == 1, sorted({x['foeT'] for x in held})[:5])
        check('%.0f s: the family member is not held by it (after the 0.08 s hit stop of the move)' % dur, all(not x['meHeld'] for x in held if x['t'] > t0 + .2), [x for x in held if x['meHeld'] and x['t'] > t0 + .2][:2])
        before = [x for x in rows if x['t'] < t0 - .05]; after = [x for x in rows if x['t'] > t1 + .05]
        check('%.0f s: before the hold the monster shows the clock' % dur, all(abs(x['foeT'] - x['t']) < 1e-6 for x in before))
        check('%.0f s: after the hold the monster shows the clock again' % dur, bool(after) and all(abs(x['foeT'] - x['t']) < 1e-6 for x in after) or not after, after[:1])
    br.close()
print('FAILED: %s' % fails if fails else 'all ok'); sys.exit(1 if fails else 0)
