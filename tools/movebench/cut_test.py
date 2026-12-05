#!/usr/bin/env python3
"""movebench/cut_test.py (cutdraft1, card c-cutdraft): a cut is part of the animation's draft, so it plays in the whole-move preview at once.
Tom (2026-11-30): "i should be able to preview something immediately after editing it so i can tweak and preview tweak and preview".
FAILS when:
  C1 b3cCutSeq (engine/b3-clips.js) gives a picture list that differs from tools/movebench/cut_golden.json for any case (the Cut tab's edSeqOf is checked against the same file by edit_test.py);
  C2 b3cCut does not give a clip view of exactly the pictures the recipe plays: the count, times starting at 0 and keeping their own spacing when nothing but the ends changes, a faster part spaced by one
     picture time, a hold repeating a picture, the hit moved to the hit picture's place (or the nearest kept one when it was cut away), `pos` answering where a named picture is, the whole clip and a cut of
     another picture count giving the clip itself, the same cut cached;
  C3 a move spec with a cut hands it to the play layer (msAnimOf, msStageRow, a body state), a recipe the engine cannot read is ignored, and Reset takes it away; the 23 trims of before the cut are cuts now and
     play the pictures they played;
  C4 the Battle Guide's own copy of the view (edView) differs from the engine's (seq, times, length, where each picture is) on any case;
  C5 in the workbench the Cut tab has no Quick trim row, no Make take button and no take picker, the video that is in the game is the one it cuts; a change of speed goes into the draft (body.cut) and the
     whole-move preview is shorter at once, with no row written anywhere; Undo takes the cut out of the draft and the editor and the preview follow; Save draft would write a `cut` field.
Pictures go to outdir (default tools/shots/movebench). Usage: python3 -I tools/movebench/cut_test.py [outdir]. Prints FAILS: [] when all pass."""
import threading, http.server, socketserver, functools, os, sys, json
from playwright.sync_api import sync_playwright
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)))); import railshim  # tabs open before a tap
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tools', 'shots', 'movebench'); os.makedirs(OUT, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address = True; daemon_threads = True
    def handle_error(self, *a): pass
srv = Srv(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); BASE = 'http://127.0.0.1:%d' % srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(detail)[:300]), flush=True)
    if not ok: fails.append(name)
GOLD = json.load(open(os.path.join(ROOT, 'tools', 'movebench', 'cut_golden.json')))
P1 = {'from': 0, 'to': 47, 'speed': 1, 'hold': 0, 'name': '', 'del': False}
def K(lo=0, hi=47, parts=None, hit=None):
    k = {'n': 48, 'lo': lo, 'hi': hi, 'parts': parts or [dict(P1)]}
    if hit is not None: k['hit'] = hit
    return k
CASES = {
    'trim': K(2, 44),
    'fast': K(0, 47, [dict(P1, speed=2)]),
    'hold': K(0, 47, [dict(P1, to=29), dict(P1, **{'from': 30, 'hold': 6})]),
    'cutaway': K(0, 47, [dict(P1, to=19), dict(P1, **{'from': 20, 'to': 29, 'del': True}), dict(P1, **{'from': 30})], hit=35),
    'whole': K(),
}
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None)
    # ---- the engine: index.html loads the same files the game runs
    pg = br.new_page(viewport={'width': 466, 'height': 657}); pg.on('pageerror', lambda e: check('page error', False, e))
    pg.goto(BASE + '/index.html'); pg.wait_for_function("()=>typeof b3cCut==='function'&&typeof msAnimOf==='function'&&typeof BCLIPS!=='undefined'&&!!BCLIPS.grace_squeeze", timeout=90000)
    bad = [c['name'] for c in GOLD if pg.evaluate("rc=>b3cCutSeq(rc)", c['rc']) != c['seq']]
    check('C1 b3cCutSeq gives the golden picture list for every case', not bad, bad)
    r = pg.evaluate("""cases=>{ const C=BCLIPS.grace_squeeze,n=C.n,out={n,imp:C.impact,spacing:C.ms[1]-C.ms[0]},V=k=>b3cCut(C,k);
      const T=V(cases.trim); out.trim={n:T.n,t0:T.ms[0],tl:T.ms[T.n-1],orig:C.ms[2],origEnd:C.ms[44],imp:T.impact,dur:T.dur,frames:T.frames.length,marker:!!T.cut,pos2:b3cPos(T,2),pos0:b3cPos(T,0),pos47:b3cPos(T,47),pos10:b3cPos(T,10),again:V(cases.trim)===T};
      const F=V(cases.fast); out.fast={n:F.n,gap:F.ms[1]-F.ms[0],tick:b3cCutTick(C),imp:F.impact,dur:F.dur,seq:F.seq.slice(0,4)};
      const H=V(cases.hold); out.hold={n:H.n,same:H.seq.slice(-7).every(x=>x===47),gap:H.ms[H.n-1]-H.ms[H.n-2],tick:b3cCutTick(C)};
      const X=V(cases.cutaway); out.cut={n:X.n,hit:X.impact,hitAt:X.seq.indexOf(35),p25:b3cPos(X,25),p19:b3cPos(X,19),p30:b3cPos(X,30),imp:C.impact,pimp:b3cPos(X,C.impact)};
      out.whole=V(cases.whole)===C; out.none=b3cCut(C,null)===C; out.other=b3cCut(C,Object.assign({},cases.trim,{n:47}))===C; out.pos=b3cPos(C,7);
      return out; }""", CASES)
    t = r['trim']
    check('C2 a trim keeps exactly the pictures lo..hi (n - 5 of them) and a frame for each', t['n'] == r['n'] - 5 and t['frames'] == t['n'] and t['marker'], r)
    check('C2 the trimmed times start at 0 and keep their own spacing', t['t0'] == 0 and abs((t['tl'] - t['t0']) - (t['origEnd'] - t['orig'])) < 1.5 and abs(t['dur'] - (t['tl'] + r['spacing'])) < 1.5, r)
    check('C2 the hit stays on the same picture (moved by lo) and a named picture is found in the cut', t['imp'] == r['imp'] - 2 and t['pos2'] == 0 and t['pos0'] == 0 and t['pos47'] == t['n'] - 1 and t['pos10'] == 8, r)
    check('C2 the same cut is cached', t['again'])
    f = r['fast']; check('C2 a part at 2x has half the pictures, each one picture time apart, and the hit lands on its picture', f['n'] == 24 and f['gap'] == f['tick'] and abs(f['imp'] - r['imp'] / 2) <= 1 and f['seq'] == [0, 2, 4, 6], r)
    h = r['hold']; check('C2 a hold repeats the last picture of its part (6 more pictures, one picture time apart)', h['n'] == 48 + 6 and h['same'] and h['gap'] == h['tick'], r)
    x = r['cut']; check('C2 a deleted middle part is gone; the hit set by hand is on its picture; a deleted named picture is on the nearest kept one', x['n'] == 38 and x['hit'] == x['hitAt'] and x['p25'] in (x['p19'], x['p30']), r)
    check('C2 the whole clip, no cut and a cut of another picture count give the clip itself; an uncut clip answers the picture number it is asked', r['whole'] and r['none'] and r['other'] and r['pos'] == 7, r)
    # ---- the spec
    q = pg.evaluate("""cases=>{ const id='move:soup_dumpling_squeeze',sp=msLive(id),out={};
      out.live=msCutOf(id); const sid='move:lamb_tuck_ankle_tackle',ss=msLive(sid),sc=BCLIPS[ss.body.clip]; msSet(sid,Object.assign({},ss,{body:Object.assign({},ss.body,{cut:{n:sc.n,lo:0,hi:sc.n-1,hit:null,parts:[{from:0,to:sc.n-1,speed:2,hold:0,del:false}]}})})); const R=msStageRow(sid); out.row=R&&R.body.cut&&R.body.cut.n; out.view=R&&b3gClipOf(R).cut?b3gClipOf(R).n:null; out.viewWant=sc.n>>1; msReset(sid); msSet(id,Object.assign({},sp,{body:Object.assign({},sp.body,{cut:cases.fast})})); const a=msAnimOf({t:'act',id:'soup_dumpling_squeeze',src:'p0'}); out.a=a&&a.cut&&a.cut.parts[0].speed;
      msReset(id); const b=msAnimOf({t:'act',id:'soup_dumpling_squeeze',src:'p0'}); out.after=b&&b.cut&&b.cut.lo;
      for(const [nm,bad] of [['back',Object.assign({},cases.trim,{lo:5,hi:3})],['gap',Object.assign({},cases.trim,{parts:[{from:0,to:10,speed:1,hold:0}]})],['speed',Object.assign({},cases.trim,{parts:[{from:0,to:47,speed:0,hold:0}]})],['hold',Object.assign({},cases.trim,{parts:[{from:0,to:47,speed:1,hold:99}]})]]) {
        msSet(id,Object.assign({},sp,{body:Object.assign({},sp.body,{cut:bad})})); const c=msAnimOf({t:'act',id:'soup_dumpling_squeeze',src:'p0'}); out['bad_'+nm]=c&&c.cut; msReset(id); }
      out.hit=msCutOf('body:tom:hit'); const C=BCLIPS.tom_hit,V=b3cCut(C,out.hit); out.hitN=V.n; out.hitCut=!!V.cut;
      return out; }""", CASES)
    check('C3 a move whose spec has no cut answers none (reservecard1: the lounge pass fixture is gone, Reserve Card Flex plays from parts; the Soup Dumpling Squeeze clip, 48 pictures, is the fixture now)', q['live'] is None, q)
    check('C3 a spec with a cut hands it to the play layer (a move, its stage row and the clip the stage plays), and Reset takes it away', q['a'] == 2 and q['row'] and q['view'] == q['viewWant'] and q['after'] is None, q)
    check('C3 a backwards cut, parts that do not follow one another, a speed of 0 and a hold of 99 are ignored', not any(q['bad_' + k] for k in ('back', 'gap', 'speed', 'hold')), q)
    check('C3 a body state\'s old trim (tom hit, pictures 17 to 40) plays those 24 pictures', q['hit'] and q['hitN'] == 24 and q['hitCut'], q)
    views = pg.evaluate("""cases=>{ const C=BCLIPS.grace_squeeze,o={}; for(const k in cases){ const V=b3cCut(C,cases[k]); o[k]={seq:V.seq||Array.from({length:C.n},(_,i)=>i),ms:V.ms,dur:V.dur,pmap:V.pmap||Array.from({length:C.n},(_,i)=>i),imp:V.impact}; } return o; }""", CASES)
    pg.close()
    # ---- the Battle Guide's copy
    pg = br.new_page(viewport={'width': 951, 'height': 648}); pg.on('pageerror', lambda e: check('page error', False, e))
    pg.goto(BASE + '/battle-guide.html#anims/move:kettlebell_swing'); pg.wait_for_selector('#bnstart', state='visible', timeout=90000)
    pg.evaluate("loadClip('grace_squeeze')"); pg.wait_for_function("()=>!!CLIPS.grace_squeeze", timeout=30000)
    mine = pg.evaluate("""cases=>{ const D=CLIPS.grace_squeeze,o={}; for(const k in cases){ const V=edView(D,cases[k]); o[k]={seq:V.seq,ms:V.ms,dur:V.dur,pmap:V.pmap}; } return o; }""", CASES)
    diff = [k for k in CASES if mine[k]['seq'] != views[k]['seq'] or mine[k]['ms'] != views[k]['ms'] or abs(mine[k]['dur'] - views[k]['dur']) > 0.01 or mine[k]['pmap'] != views[k]['pmap']]
    check('C4 the page\'s view (edView) is the engine\'s view for every case', not diff, diff)
    bad = [c['name'] for c in GOLD if pg.evaluate("rc=>edSeqOf(rc)", c['rc']) != c['seq']]
    check('C4 the page\'s picture list (edSeqOf) is the golden one for every case', not bad, bad)
    # ---- the workbench: kettlebell swing plays a clip; start its preview, open the Cut tab
    pg.click('#bnstart'); pg.wait_for_function("()=>{const c=document.getElementById('bnplay');return c&&(c.textContent==='Pause'||c.textContent==='Play again');}", timeout=120000)
    pg.wait_for_function('()=>BENCH.tl&&BENCH.tl.run', timeout=120000)
    pg.click('#wbnav [data-wbgo=cut]'); pg.wait_for_selector('#edcv', timeout=60000); pg.evaluate("edStop()")
    check('C5 the Cut tab has no Quick trim row, no Make take button and no take picker', pg.evaluate("!document.querySelector('#s-edit [data-row=trim]')&&!document.getElementById('edsave')&&!document.querySelector('#edroot .ed-pick')&&!document.querySelector('[data-wb^=\"trim:\"]')"))
    check('C5 it says which video it cuts (the one in the game)', 'in the game' in pg.inner_text('#edroot .ed-which'), pg.inner_text('#edroot .ed-which'))
    n = pg.evaluate("ED.D.n"); len0 = pg.evaluate("BENCH.tl.len"); pg.wait_for_timeout(300)
    check('C5 before any change the draft has no cut', pg.evaluate("!(WB.draft.body&&WB.draft.body.cut)") and pg.evaluate("wbDiff().cut===undefined"))
    pg.select_option('#edroot select[data-ed=speed][data-i="0"]', '2')
    cut = pg.evaluate("WB.draft.body&&WB.draft.body.cut")
    check('C5 a speed change is in the draft at once as body.cut', cut and cut['n'] == n and cut['parts'][0]['speed'] == 2 and cut['lo'] == 0 and cut['hi'] == n - 1, cut)
    try: pg.wait_for_function("l=>BENCH.tl&&BENCH.tl.id===WB.id&&BENCH.tl.len<l-0.2", arg=len0, timeout=60000); ok = True
    except Exception: ok = False
    check('C5 the whole-move preview is shorter at once (it replayed with the cut, nothing was made first)', ok, (len0, pg.evaluate("BENCH.tl&&BENCH.tl.len")))
    check('C5 Save draft would write a cut field and the change is counted', pg.evaluate("JSON.stringify(wbDiff().cut)") == json.dumps(cut, separators=(',', ':')) and pg.evaluate("wbChanges()") >= 1, pg.evaluate("JSON.stringify(wbDiff())"))
    pg.screenshot(path=os.path.join(OUT, 'cutdraft-cut.png'))
    # the trim handles are part of the same cut and go into the draft when the finger lifts
    pg.locator('#edh0').scroll_into_view_if_needed(); pg.wait_for_timeout(150)
    h0 = pg.locator('#edh0').bounding_box(); y = h0['y'] + 20
    pg.mouse.move(h0['x'] + 7, y); pg.mouse.down(); pg.mouse.move(h0['x'] + 7 + 3 * 28, y, steps=4); pg.mouse.up(); pg.wait_for_timeout(300)
    cut2 = pg.evaluate("WB.draft.body.cut")
    check('C5 dragging the first handle keeps the first picture in the same cut (the speed stays)', cut2 and cut2['lo'] == 3 and cut2['parts'][0]['speed'] == 2, cut2)
    pg.evaluate("wbUndo()"); pg.wait_for_timeout(300)
    check('C5 Undo of the workbench takes the last change back and the editor follows', pg.evaluate("WB.draft.body.cut&&WB.draft.body.cut.lo")==0 and pg.evaluate("ED.rc.lo")==0 and pg.evaluate("ED.rc.parts[0].speed")==2, pg.evaluate("JSON.stringify([WB.draft.body.cut,ED.rc])"))
    pg.evaluate("wbUndo()"); pg.wait_for_timeout(300)
    check('C5 and Undo again takes the cut out of the draft and the editor is the whole video again', pg.evaluate("!(WB.draft.body&&WB.draft.body.cut)") and pg.evaluate("ED.rc.parts[0].speed")==1 and pg.evaluate("ED.rc.lo")==0, pg.evaluate("JSON.stringify([WB.draft.body,ED.rc])"))
    br.close()
print('FAILS:', fails); sys.exit(1 if fails else 0)
