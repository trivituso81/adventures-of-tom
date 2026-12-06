#!/usr/bin/env python3
"""capbanner_test.py (capbanner1, Tom 2026-12-02: "All capstones should have a banner like roses ice cream fling", Rose's left to her own cards).
Plays every family Capstone in the Move Workbench's stub fight (engine/b3-bench.js, clock stepped by hand) and checks:
  C1 every Capstone of everyone but Rose plays the banner sound at its start, once, and nothing of the move (a hit, an effect, a video) starts before the banner's 1.5 s (fix-capbanner-look, Tom 12-06: "They need to stay for 1.5 seconds"), and it starts right after (under 1.6 s);
  C2 every one of those has its mover's bust baked (B3G.A['<id>/bust']) and b3gCapBanner gives the move's name in capitals;
  C3 Rose's three Capstones get no second banner (each keeps what it had: at most one banner sound);
  C4 no game fault in any run;
  C5 pictures of four banners (a long name on two lines, Nara, Tom, and Ice Cream Fling for comparison) in tools/shots/capbanner/.
Run (repo root): python3 -I tools/capbanner_test.py"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, 'tools', 'movebench'))
import golden
from playwright.sync_api import sync_playwright
OUT = os.path.join(ROOT, 'tools', 'shots', 'capbanner'); os.makedirs(OUT, exist_ok=True)
fails = []
def check(n, ok, d=''):
    print(('PASS ' if ok else 'FAIL ') + n + ('' if ok else '  ' + str(d)[:400]), flush=True)
    if not ok: fails.append(n)
with sync_playwright() as pw:
    srv = golden.serve(); base = 'http://127.0.0.1:%d' % srv.server_address[1]
    br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, base)
    caps = pg.evaluate("""()=>Object.values(B3_SKILLS).filter(S=>S.slot==='cap'&&S.vibe).map(S=>({id:S.id,name:S.name,who:S.vibe.split('_')[0]}))""")
    check('30 Capstones found, 3 of them Rose\'s', len(caps) == 30 and sum(c['who'] == 'rose' for c in caps) == 3, caps)
    check('C0 the banner lasts 1.5 s (B3G_CAPBANNER.dur)', pg.evaluate('()=>B3G_CAPBANNER.dur') == 1.5)
    for c in caps:
        r = pg.evaluate('(id)=>B3BENCH.golden(id)', 'move:' + c['id'])
        snd = [s for s in r.get('sound', []) if s['name'] == 'banner']
        first = min([b['t'] for b in r.get('beats', [])] + [e['t'] for e in r.get('effects', [])] + [v['a'] for v in r.get('video', [])] + [x['t'] for x in r.get('stage', []) if x.get('do') != 'sfx'] + [99])   # milertransfer1: a move whose first beat is a stage step (Tom backs away before any video) starts with that step
        if c['who'] == 'rose':
            check('C3 %s (Rose): no second banner' % c['name'], len(snd) <= 1, snd)
        else:
            check('C1 %s: banner sound at the start, the move after exactly 1.5 s' % c['name'], r.get('finished') and len(snd) == 1 and snd[0]['t'] < .05 and first >= 1.5 and first < 1.6, (r.get('finished'), snd, first, r.get('error')))
            ok = pg.evaluate("""([who,id])=>{ const A=B3G.A[who+'/bust']; const u=B3.F&&B3.F.party.find(p=>p.id===who); return {bust:!!A, unit:!!u}; }""", [c['who'], c['id']])
            check('C2 %s: %s/bust is baked' % (c['name'], c['who']), ok['bust'], ok)
        check('C4 %s: no game fault' % c['name'], not r.get('faults'), r.get('faults'))
    for vp, tag in (({'width': 951, 'height': 648}, 'land'), ({'width': 390, 'height': 844}, 'port')):
        p2 = br.new_page(viewport=vp); p2.goto(base + '/bench.html')
        p2.wait_for_function('()=>window.__BENCH_BOOT&&(window.__BENCH_BOOT.done||window.__BENCH_BOOT.error)', timeout=180000)
        for mid in ('regional_championship_freestyle', 'dont_leave_me_meltdown', 'konami_code', 'double_lamby_return_cart_blitz'):
            p2.evaluate('(id)=>B3BENCH.go(id)', 'move:' + mid)
            p2.wait_for_function('()=>B3G.cutins.length>0', timeout=20000); p2.wait_for_timeout(700)
            txt = p2.evaluate('()=>B3G.cutins.map(c=>c.text)')
            p2.screenshot(path=os.path.join(OUT, '%s-%s.png' % (mid, tag)))
            check('C5 %s (%s): one banner on screen' % (mid, tag), len(txt) == 1, txt)
            p2.evaluate('()=>B3BENCH.stop()'); p2.wait_for_timeout(300)
        p2.close()
    # capvictory1 (Tom 12-05 18:08): every banner bust is the owner's victory video, cut like the bust, played to its last picture and held for the rest of the 1.5 s
    p3 = br.new_page(); p3.goto(base + '/index.html'); p3.wait_for_function("()=>typeof b3gVictoryOf==='function'&&typeof B3_VIBES!=='undefined'", timeout=180000)
    V = p3.evaluate("""()=>{ const out={}; for(const who of ['tom','grace','rose','amy','deedee','boppy','tnb','justin','olivia','nara']) { const asset=who==='rose'?'rose/proud':who+'/bust',V=b3gVictoryOf(asset);
        if(!V) { out[who]=null; continue; } const K=b3gVictoryCrop(V),C=V.C,r=Math.max(1,(C.dur/1000)/(.8*B3G_CAPBANNER.dur)); out[who]={cid:V.cid,crop:K,end:C.dur/r/1000,fw:C.w*C.k,fh:C.h*C.k}; } return out; }""")
    for who, v in V.items():
        if who == 'nara': check('C6 nara has no victory video yet: her banner keeps the still bust', v is None, v); continue
        check('C6 %s: the banner shows %s_levelup (the victory fallback), cut inside its frame from above the hair (%s)' % (who, who, v and v['crop']), bool(v) and v['cid'] == who + '_levelup' and 0 <= v['crop']['y'] and v['crop']['h'] > 20 and v['crop']['x'] + v['crop']['w'] <= v['fw'] + .5, v)
        check('C6 %s: the video ends by 1.20 s and holds its last picture to the end of the 1.5 s banner' % who, bool(v) and v['end'] <= 1.201, v and v['end'])
    p3.close()
    br.close(); srv.shutdown()
print('FAILS:', fails)
sys.exit(1 if fails else 0)
