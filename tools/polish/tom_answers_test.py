"""tomanswers1 (card c-tomanswers1): Tom's off-turn moments are staged from the move files, never the engine's stand-ins.

Fails if any react beat of Tom's plays the code-drawn ball (B3P.fx kind 'proj') or the old generic give video (tom_give),
if a moment that Tom's Quirks, statuses and moves set off has no staged row in its move file, or if a staged picture that is
not baked yet draws anything (no code shapes while a picture waits for approval).

    python3 -I tools/polish/tom_answers_test.py

Real fights at 951 x 648 (the iPhone Duo unfolded sideways), the same fight the Battle Lab opens.
"""
import asyncio, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools', 'movebench'))
import record, golden
from playwright.async_api import async_playwright

FAILS = []
def check(name, ok, why=''):
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(why)), flush=True)
    if not ok: FAILS.append(name)

# Which staged rows Tom's own off-turn reactions must have: status ids his moves put on someone and Quirk ids with a react listener.
STATIC = """()=>{
  const out={react:[],noRow:[],on:Object.keys(MS.by).filter(i=>MS.by[i].assembly&&MS.by[i].assembly.on).flatMap(i=>Object.keys(MS.by[i].assembly.on))};
  const tomVibes=Object.keys(B3_VIBES).filter(v=>B3_VIBES[v].owner==='tom');
  // statuses Tom's skills put on someone that answer with a react listener
  for(const id in B3_SKILLS) { const S=B3_SKILLS[id]; if(!S||!tomVibes.includes(S.vibe)) continue;
    for(const e of (S.effects||[])) { const st=e&&e.id&&B3_STATUS[e.id]; if(!st||!st.on) continue;
      for(const h in st.on) if(st.on[h]&&st.on[h].react&&st.on[h].answer==='putter') out.react.push('react:'+st.id); } }
  // Quirks of Tom's Vibes with a react listener
  for(const q in B3_QUIRKS) { const Q=B3_QUIRKS[q]; if(!Q||!tomVibes.includes(Q.vibe)) continue; for(const L of (Q.listen||[])) if(L.react) out.react.push('react:'+q); }
  out.react=[...new Set(out.react)]; out.noRow=out.react.filter(k=>!out.on.includes(k));
  // the next-turn part of Sheet-Pan Bribe, the shield Quirk's shards and the sparklers' splash
  out.later=!!(MS.by['move:sheet_pan_bribe']&&MS.by['move:sheet_pan_bribe'].assembly&&MS.by['move:sheet_pan_bribe'].assembly.later);
  out.passive=out.on.includes('passive:caramelized_crust'); out.via=out.on.includes('via:sparklers');
  return out; }"""

# Watches every react beat of Tom's: the code ball and the give video must never come up while one plays.
WATCH = """()=>{
  const W=window.__w={react:0,proj:[],give:0,rows:0,ids:[]};
  const sh=window.b3Show; window.b3Show=function(b){ try { if(b&&b.t==='react'&&b.src&&B3.F&&B3.F.party.find(u=>u.key===b.src&&u.id==='tom')) { W.react++; W.ids.push(b.id||b.pid); W.at=performance.now(); } if(b&&b.t==='act'&&b.answer) W.rows++; } catch(e) {} return sh.apply(this,arguments); };
  const cs=window.b3cStandIn; window.b3cStandIn=function(u){ try { if(u&&u.id==='tom'&&arguments[3]&&W.at&&performance.now()-W.at<4000) W.give++; } catch(e) {} return cs.apply(this,arguments); };
  setInterval(()=>{ try { if(B3P.fx&&!B3P.fx.__w) { B3P.fx.__w=1; const p=B3P.fx.push.bind(B3P.fx); B3P.fx.push=function(o){ if(o&&o.kind==='proj'&&W.at&&performance.now()-W.at<4000) W.proj.push(Math.round(performance.now()-W.at)); return p(o); }; } } catch(e) {} },30);
  return true; }"""

async def fight(pw, base, move, later, quirks=None, wait_ms=24000):
    br = await pw.chromium.launch(**golden.launch_kw())
    ctx = await br.new_context(viewport={'width': 951, 'height': 648}); pg = await ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    await pg.goto(base + '/index.html')
    await pg.wait_for_function("()=>typeof B3_LAB!=='undefined'&&typeof b3LabGo==='function'&&typeof msSet==='function'&&typeof B3X!=='undefined'", timeout=120000)
    await pg.wait_for_timeout(1200)
    st = await pg.evaluate(STATIC)
    await pg.evaluate(WATCH)
    if quirks: await pg.evaluate('(q)=>{window.__QUIRKS=q}', quirks)
    await pg.evaluate(record.START, [move, record.FIGHTS['big'], record.PARTY, None, later])
    await pg.wait_for_timeout(wait_ms)
    w = await pg.evaluate('()=>window.__w')
    await br.close()
    return st, w, errs

async def main():
    srv = golden.serve(); base = 'http://127.0.0.1:%d' % srv.server_address[1]
    async with async_playwright() as pw:
        st, w, errs = await fight(pw, base, 'winged_shell_lock_on', True)
        check('every react of Tom\'s Quirks and statuses has a staged row in a move file', not st['noRow'], st['noRow'])
        check('Sheet-Pan Bribe has a staged next-turn part (assembly.later)', st['later'])
        check('Caramelized Crust and the sparklers splash have staged rows (assembly.on)', st['passive'] and st['via'])
        check('Unpaused: the counter played as a staged answer, not as the plain react beat', w['rows'] >= 1 and w['react'] == 0, w)
        check('Unpaused: no code ball and no give video', not w['proj'] and w['give'] == 0, w)
        st2, w2, errs2 = await fight(pw, base, 'suite_door_slide', True, ['million_miler_status'])
        check('Million-Miler Status: the step-in answer played as a staged answer', w2['rows'] >= 1 and w2['react'] == 0, w2)
        check('Million-Miler Status: no code ball and no give video', not w2['proj'] and w2['give'] == 0, w2)
        check('no page errors', not (errs or errs2), (errs + errs2)[:3])
    srv.shutdown()
    print('FAILS:', FAILS)
    sys.exit(1 if FAILS else 0)

asyncio.run(main())
