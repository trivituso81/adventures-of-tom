#!/usr/bin/env python3
"""combogauge1: the Double Team gauge (engine/b3-gauge.js, b3-book.css "combogauge1", art/ui/combogauge/). Checks:
 G1 every number in CG_M is the kit's manifest.json; the baked pictures exist at the kit's sizes
 G2 the four states and the spend cases (pure rules, b3GaugeState): below 50 / 50-99 READY / 100 READY / unlocked but CHARGED; 100 to 50 relocks Super, 67 to 17 relocks both
 G3 the drawing is the kit's: at the kit's own scale the gauge matches the kit's static frames (49%, 50%, 100% charged) pixel for pixel, no text drawn
 G4 in a real fight: the headline is the game's move name; the fill follows the manifest formula; no old Combo bar, medallion or Tag Team / Super Tag Team buttons
 G5 the director, WebM and sprite-sheet paths both: crossing 50 plays unlock-50 once then loop-50 while READY, reaching 100 plays unlock-100 then loop-100, a spend stops every
    animation at once and relocks what it must, emblems and checks persist after the animation ends, CHARGED plays no loop, text is above the effects
 G6 CHARGED shows exactly when the turn bar blocks a spend (a monster is next), turn after turn, and the battle menu's Combo entry says why
 G7 layouts: Duo unfolded, desktop, upright and short sideways: the gauge is on screen, text at least 12.5 px, no overlap with the party cards, it takes no taps
 G8 no page errors; every picture and video loads; the old Combo bar's CSS, chips and picture are purged
Writes tools/shots/combogauge-*.png.   Run: python3 tools/combogauge_test.py"""
import threading, http.server, socketserver, functools, os, sys, json, io, subprocess
from playwright.sync_api import sync_playwright
from PIL import Image
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'tools', 'shots'); os.makedirs(OUT, exist_ok=True)
RAW = os.path.join(ROOT, 'art', 'raw', 'ui-combogauge'); ART = os.path.join(ROOT, 'art', 'ui', 'combogauge')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address = True; daemon_threads = True
    def handle_error(self, *a): pass
srv = Srv(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []
def check(ok, what):
    print(('ok   ' if ok else 'FAIL ') + what)
    if not ok: fails.append(what)
M = json.load(open(os.path.join(RAW, 'manifest.json')))
URL = f'http://127.0.0.1:{PORT}'

def open_fight(br, w, h, mode=None, dpr=1, ruckus=0, seed=7):
    ctx = br.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dpr); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror ' + str(e)))
    pg.on('console', lambda m: errs.append('console ' + m.text) if m.type == 'error' else None)
    pg.on('requestfailed', lambda r: errs.append('requestfailed ' + r.url))
    pg.on('response', lambda r: errs.append(f'{r.status} {r.url}') if r.status >= 400 else None)
    if mode: pg.add_init_script(f"window.__CG_MODE='{mode}'")
    pg.goto(URL + '/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
    pg.evaluate("(r)=>{ b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true; if(layout.rotated) toggleLayout(); b3Lab(0,{seed:7,ruckus:r}); }", ruckus)
    wait_turn(pg)
    return ctx, pg, errs
def wait_turn(pg):
    pg.wait_for_function("()=>B3.active&&battle.state==='command'&&B3.ui==='deck'&&B3.actor", timeout=90000); pg.wait_for_timeout(500)

GST = """()=>{ const C=CG.el,u=C.root,cs=e=>getComputedStyle(e),fx=[...C.fx.children].filter(e=>!e.hidden).map(e=>e.className.replace('cgfx ','')+(e.tagName==='VIDEO'?(e.paused?':paused':':playing'):':sheet'));
  return {pct:u.dataset.pct,head:u.dataset.head,tag:u.dataset.tag,pair:u.dataset.pair,star:u.dataset.star,pairOn:C.pair.classList.contains('on'),starOn:C.star.classList.contains('on'),
    pairOp:+cs(C.pair.querySelector('.hi')).opacity,starOp:+cs(C.star.querySelector('.hi')).opacity,fillW:parseFloat(C.fill.style.width),s:C.s,aur:+C.aur.style.opacity,fx,
    one:CG.one&&CG.one.name,loop:CG.loop&&CG.loop.name,q:CG.q.length,hold:CG.hold,mode:CG.mode}; }"""
def st(pg): return pg.evaluate(GST)
def setr(pg, v): pg.evaluate("(v)=>window.__LE.b3Set({ruckus:v})", v)

# ---------- G1 ----------
with open(os.path.join(ROOT, 'engine', 'b3-gauge.js')) as f: src = f.read()
a = src.index('const CG_M={'); b = src.index('};', a) + 2
cgm = subprocess.run(['node', '-e', src[a:b] + ';console.log(JSON.stringify(CG_M))'], capture_output=True, text=True).stdout
CGM = json.loads(cgm)
tr = M['track']['emblem_centers_at_4x']
check(CGM['fillBase4'] == 103 and CGM['fillPer4'] == 20.35 and 'x_end(@4x) = 103 + percent*20.35' in M['track']['fill_crop'], 'G1 fill formula is the manifest\'s (103 + percent x 20.35 at @4x)')
check(CGM['pair4'] == tr['pair'] and CGM['star4'] == tr['star'] and CGM['emblem4'] == M['track']['emblem_size_at_4x'], 'G1 emblem centres and size are the manifest\'s')
check(CGM['canvas'] == [M['animation_canvas_at_2x']['size'][0] // 2, M['animation_canvas_at_2x']['size'][1] // 2] and CGM['offset'] == [M['animation_canvas_at_2x']['track_offset'][0] // 2, M['animation_canvas_at_2x']['track_offset'][1] // 2] and CGM['fps'] == M['fps'], 'G1 animation canvas, track offset and fps are the manifest\'s')
check(all(CGM['anim'][k]['frames'] == M['animations'][k]['frames'] and CGM['anim'][k]['loop'] == M['animations'][k]['loop'] for k in M['animations']) and CGM['anim']['unlock-50']['swap'] == 10 and CGM['anim']['unlock-100']['swap'] == 14, 'G1 animation frame counts, loops and the pop frames (10, 14) are the manifest\'s')
check(CGM['ready']['fill'] == M['text']['tag_ready']['fill'] and CGM['ready']['text'] == M['text']['tag_ready']['text'] and CGM['charged']['fill'] == M['text']['tag_charged']['fill'] and CGM['charged']['text'] == M['text']['tag_charged']['text'] and CGM['headline'] in M['text']['headline'], 'G1 tag and headline colours are the manifest\'s')
css = open(os.path.join(ROOT, 'b3-book.css')).read()
check(all(c.lower() in css.lower() for c in (CGM['ready']['fill'], CGM['ready']['text'], CGM['charged']['fill'], CGM['charged']['text'], CGM['headline'])), 'G1 the stylesheet uses those colours')
sizes = {'track-empty': (1120, 100), 'track-frame': (1120, 100), 'fill-normal': (1120, 100), 'fill-aurora': (1120, 100), 'emblem-pair-locked': (105, 105), 'emblem-pair-unlocked': (105, 105), 'emblem-star-locked': (105, 105), 'emblem-star-unlocked': (105, 105)}
check(all(os.path.exists(os.path.join(ART, n + '.webp')) and Image.open(os.path.join(ART, n + '.webp')).size == sz for n, sz in sizes.items()), 'G1 the eight layers are baked at the kit\'s @2x sizes')
check(all(os.path.exists(os.path.join(ART, n + '.webm')) and os.path.exists(os.path.join(ART, n + '-sheet.webp')) for n in M['animations']), 'G1 the four effects-only animations are baked (WebM and sprite sheet each)')

with sync_playwright() as p:
    br = p.chromium.launch()
    # ---------- G2 pure rules ----------
    ctx = br.new_context(viewport={'width': 951, 'height': 648}); pg = ctx.new_page()
    pg.goto(URL + '/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab", timeout=60000)
    ST = pg.evaluate("""()=>{ const thr={pair:B3_RULES.ruckus.doubleTeam,star:B3_RULES.ruckus.full},nm=k=>b3RuckusName(k),g=(p,u)=>{ const s=b3GaugeState(p,u,thr,nm); return [s.head,s.tag,s.pair,s.star,s.fx,s.aurora]; };
      return {names:[nm('double'),nm('full')],below:g(30,true),belowB:g(49,false),r50:g(50,true),r67:g(67,true),r99:g(99,true),r100:g(100,true),c50:g(50,false),c67:g(67,false),c100:g(100,false),sp1:g(50,true),sp2:g(17,true),z:g(0,true),end:[cgFillEnd(0),cgFillEnd(50),cgFillEnd(100)]}; }""")
    D, S = ST['names']
    check(ST['below'] == [D, None, False, False, None, False] and ST['belowB'] == [D, None, False, False, None, False] and ST['z'][1] is None, f'G2 below 50: headline "{D}", no tag, both emblems outlined, no animation')
    check(ST['r50'] == [D, 'READY', True, False, 'loop-50', False] and ST['r67'][1] == 'READY' and ST['r99'] == [D, 'READY', True, False, 'loop-50', False], 'G2 50 to 99 and usable: READY, pair filled, star outlined, loop-50')
    check(ST['r100'] == [S, 'READY', True, True, 'loop-100', True], f'G2 100 and usable: "{S}" READY, both filled, loop-100 with the aurora fill')
    check(ST['c50'] == [D, 'CHARGED', True, False, None, False] and ST['c100'] == [S, 'CHARGED', True, True, None, False] and ST['c67'][1] == 'CHARGED', 'G2 unlocked but not usable: emblems stay filled, CHARGED replaces READY, no loop, normal fill')
    check(ST['sp1'][2:4] == [True, False] and ST['sp2'][2:4] == [False, False], 'G2 spending: 100 to 50 relocks the star and keeps the pair; 67 to 17 returns both to outlined')
    check(all(abs(a - b) < .2 for a, b in zip(ST['end'], [25.75, 280.0, 534.5])), f'G2 the fill ends at 25.75 / 280 (the pair emblem\'s centre) / 534.5 at 0 / 50 / 100% ({ST["end"]})')
    ctx.close()

    # ---------- G3 the kit's own frames ----------
    ctx = br.new_context(viewport={'width': 700, 'height': 200}, device_scale_factor=2); pg = ctx.new_page(); pg.goto(URL + '/tools/combogauge_static.html'); pg.wait_for_timeout(300)
    for name, args in (('static-49@2x.png', (49, False, False)), ('static-50@2x.png', (50, True, False)), ('static-100-charged@2x.png', (100, True, True))):
        s = pg.evaluate("(a)=>draw(a[0],a[1],a[2])", list(args)); pg.wait_for_timeout(400)
        shot = Image.open(io.BytesIO(pg.screenshot(clip={'x': 0, 'y': 22, 'width': 640, 'height': 60}, omit_background=True))).convert('RGBA')
        ref = Image.open(os.path.join(RAW, 'static', name)).convert('RGBA').crop((0, 90, 1280, 210))
        bg = Image.new('RGBA', ref.size, (60, 80, 40, 255)); A = np.array(Image.alpha_composite(bg, shot)).astype(int); B = np.array(Image.alpha_composite(bg, ref)).astype(int)
        d = np.abs(A - B).max(axis=2)
        # Outside the two emblem boxes (centres 640 and 1120 at 2x) the track, fill and glow are the kit's pixels exactly.
        # Inside them Chrome places a half-pixel-sized <img> about one device pixel soft (a plain 52.5px img of the kit's own
        # emblem does the same in isolation), so the emblem edges get a tolerance.
        cols = np.arange(d.shape[1]); inem = (abs(cols - 640) < 58) | (abs(cols - 1120) < 58)
        out = d[:, ~inem]; inn = d[:, inem]
        check(s == 1 and shot.size == ref.size and out.mean() < .3 and (out > 24).mean() < .001 and inn.mean() < 14 and d.mean() < 2.6,
              f'G3 {name}: the live layers match the kit frame (outside the emblems mean diff {out.mean():.3f}, {100*(out>24).mean():.3f}% off; emblem boxes mean diff {inn.mean():.2f}; whole {d.mean():.2f})')
    ctx.close()

    # ---------- G4, G5, G7 in a real fight ----------
    for mode in ('webm', 'sheet'):
        ctx, pg, errs = open_fight(br, 951, 648, mode=mode, dpr=2, ruckus=0)
        s = st(pg)
        if mode == 'webm':
            D, S = pg.evaluate("()=>[b3RuckusName('double'),b3RuckusName('full')]")
            old = pg.evaluate("()=>({chips:document.querySelectorAll('#b3-combo .cchip, #b3-combo button, #b3-combo .cmd').length,txt:document.getElementById('b3-combo').innerText})")
            check(old['chips'] == 0 and 'COMBO' not in old['txt'].upper(), 'G4 no old COMBO bar, medallion or Tag Team / Super Tag Team buttons in the gauge')
            check(s['head'] == D and s['tag'] == '' and s['pair'] == 'off' and s['star'] == 'off' and not s['pairOn'] and not s['starOn'] and s['pct'] == '0' and not s['fx'], f'G4 0%: "{D}", no tag, both emblems outlined, nothing playing')
            for v in (0, 17, 49, 50, 67, 99, 100):
                setr(pg, v); pg.wait_for_timeout(1700 if v in (50, 100) else 500); s = st(pg)
                exp = pg.evaluate("(v)=>cgFillEnd(v)", v) * s['s']
                check(abs(s['fillW'] - exp) < .02 and s['pct'] == str(v), f'G4 {v}%: the fill ends at {exp:.2f}px (manifest formula), percent shows {s["pct"]}%')
            pg.screenshot(path=os.path.join(OUT, 'combogauge-100.png'))
        # director
        setr(pg, 0); pg.wait_for_timeout(500); setr(pg, 40); pg.wait_for_timeout(500); s = st(pg)
        check(s['fx'] == [] and not s['pairOn'] and not s['starOn'], f'G5[{mode}] 40%: no animation, both outlined')
        setr(pg, 55); pg.wait_for_timeout(160); s = st(pg)
        usable = pg.evaluate("()=>b3GaugeUsable(B3.F,'double')")
        check(s['mode'] == mode, f'G5[{mode}] the effects play from the {mode} path')
        check(s['one'] == 'unlock-50' and s['fx'][:1] and s['fx'][0].startswith('unlock-50') and not s['pairOn'], f'G5[{mode}] crossing 50 plays unlock-50 (the pair emblem pops at frame 10, not yet) {s["fx"]}')
        pg.wait_for_timeout(300); s = st(pg)
        check(s['pairOn'] and s['pairOp'] == 1 and not s['starOn'], f'G5[{mode}] the pair emblem is filled with its check once it pops')
        pg.wait_for_timeout(1600); s = st(pg)
        want = 'loop-50' if usable else None
        check(s['one'] is None and s['loop'] == want and (s['fx'][0].startswith('loop-50') if want else s['fx'] == []), f'G5[{mode}] after the one-shot: {want or "no loop (CHARGED)"} ({s["fx"]})')
        check(s['pairOn'] and s['pairOp'] == 1, f'G5[{mode}] the filled emblem and check persist after the animation ended')
        if usable:
            pg.screenshot(path=os.path.join(OUT, f'combogauge-67-{mode}.png'))
        setr(pg, 100); pg.wait_for_timeout(200); s = st(pg)
        usable = pg.evaluate("()=>b3GaugeUsable(B3.F,'full')")
        check(s['one'] == 'unlock-100' and s['loop'] is None, f'G5[{mode}] reaching 100 plays unlock-100 (and the 50 loop stops) {s["fx"]}')
        pg.wait_for_timeout(750); s = st(pg)
        check(s['starOn'] and s['pairOn'], f'G5[{mode}] the star emblem is filled once it bursts')
        pg.wait_for_timeout(1900); s = st(pg)
        check(s['loop'] == ('loop-100' if usable else None) and s['starOn'] and s['pairOn'] and (s['aur'] == 1 if usable else s['aur'] == 0), f'G5[{mode}] then loop-100 with the aurora fill while READY ({s["fx"]}, aurora {s["aur"]})')
        # text above the effects
        z = pg.evaluate("()=>{ const C=CG.el; return [+getComputedStyle(C.txt).zIndex,+getComputedStyle(C.fx.parentNode).zIndex||0, getComputedStyle(C.fx).position]; }")
        order = pg.evaluate("()=>{ const C=CG.el,k=[...C.u.children]; return [k.indexOf(C.trk),k.indexOf(C.fx),k.indexOf(C.txt)]; }")
        check(z[0] > 0 and order == sorted(order) and order[2] == 2, f'G5[{mode}] the text layer is the last and highest layer ({order}, z {z[0]})')
        # spend 100 to 50
        setr(pg, 50); pg.wait_for_timeout(60); s = st(pg)
        check(s['fx'] == [] and s['loop'] is None and s['one'] is None and s['q'] == 0, f'G5[{mode}] a spend stops every animation at once {s["fx"]}')
        check(not s['starOn'] and s['star'] == 'off' and s['pairOn'] and s['pair'] == 'on', f'G5[{mode}] 100 to 50 relocks Super but leaves the pair move unlocked')
        pg.wait_for_timeout(500); s2 = st(pg); check(abs(s2['fillW'] - pg.evaluate("()=>cgFillEnd(50)") * s2['s']) < .02, f'G5[{mode}] the fill tweens down to the remaining charge')
        setr(pg, 67); pg.wait_for_timeout(300); setr(pg, 17); pg.wait_for_timeout(60); s = st(pg)
        check(not s['pairOn'] and not s['starOn'] and s['fx'] == [] and s['tag'] == '' and s['head'] == pg.evaluate("()=>b3RuckusName('double')"), f'G5[{mode}] 67 to 17 returns both emblems to outlined, no tag, no animation')
        if mode == 'webm':
            pg.screenshot(path=os.path.join(OUT, 'combogauge-17.png'))
        check(not [e for e in errs], f'G8[{mode}] no page errors, failed requests or 4xx ({errs[:3]})')
        ctx.close()

    # ---------- G6 CHARGED follows the turn bar ----------
    ctx, pg, errs = open_fight(br, 951, 648, mode='webm', dpr=1, ruckus=60)
    seen = {'READY': 0, 'CHARGED': 0}; bad = []
    for turn in range(8):
        wait_turn(pg); pg.wait_for_timeout(250)
        r = pg.evaluate("""()=>{ const F=B3.F,a=B3.actor,o=b3TurnOrder(F),nx=o.find(x=>x!==a),el=document.getElementById('b3-combo'),k=b3CmdState('combo');
          return {tag:el.dataset.tag,next:nx?nx.side:null,actor:a.id,ok:k.ok,why:k.why,ruckus:F.ruckus,menu:B3.menu}; }""")
        exp = 'READY' if r['next'] == 'party' else 'CHARGED'
        if r['ruckus'] >= 50:
            seen[r['tag']] = seen.get(r['tag'], 0) + 1
            if r['tag'] != exp: bad.append((turn, r))
            if exp == 'CHARGED' and (r['ok'] or r['why'] != 'Monster is next'): bad.append(('menu', turn, r))
            if exp == 'READY' and not r['ok']: bad.append(('menu-ready', turn, r))
            if exp == 'CHARGED':
                s = st(pg); check(s['fx'] == [] and s['loop'] is None and s['pairOn'], f'G6 turn {turn} ({r["actor"]}): CHARGED shows no loop and the emblem stays filled')
                pg.screenshot(path=os.path.join(OUT, 'combogauge-charged.png'))
        if r['menu'] == 'cmd':
            pg.evaluate("()=>b3CmdPick('guard')"); pg.wait_for_timeout(300)
        else:
            break
        if r['ruckus'] < 50: break
    check(not bad, f'G6 READY when a family member is next, CHARGED when a monster is next, and the Combo entry says "Monster is next" ({bad[:2]})')
    check(seen['READY'] >= 1 and seen['CHARGED'] >= 1, f'G6 both tags were seen over the turns ({seen})')
    ctx.close()

    # ---------- G7 layouts ----------
    for name, w, h in (('duo-unfolded', 951, 648), ('desktop', 1440, 900), ('upright', 390, 844), ('short', 844, 390)):
        ctx, pg, errs = open_fight(br, w, h, mode='webm', dpr=2, ruckus=100)
        pg.wait_for_timeout(1700)
        r = pg.evaluate("""()=>{ const R=e=>{ const r=e.getBoundingClientRect(); return {x:r.left,y:r.top,r:r.right,b:r.bottom,w:r.width,h:r.height}; },C=CG.el;
          const cards=[...document.querySelectorAll('#b3-cards .pc')].map(R);
          return {trk:R(C.trk),txt:R(C.txt),h:R(C.h),tag:R(C.tag),p:R(C.p),fs:[parseFloat(getComputedStyle(C.h).fontSize),parseFloat(getComputedStyle(C.tag).fontSize),parseFloat(getComputedStyle(C.p).fontSize)],
            cards,W:innerWidth,H:innerHeight,pe:getComputedStyle(document.getElementById('b3-combo')).pointerEvents,hit:document.elementFromPoint(R(C.trk).x+30,R(C.trk).y+8).id||document.elementFromPoint(R(C.trk).x+30,R(C.trk).y+8).className}; }""")
        on = lambda b: b['x'] >= -1 and b['y'] >= -1 and b['r'] <= r['W'] + 1 and b['b'] <= r['H'] + 1 and b['w'] > 0
        hit = lambda a, b: a['x'] + 1 < b['r'] and b['x'] + 1 < a['r'] and a['y'] + 1 < b['b'] and b['y'] + 1 < a['b']
        check(on(r['trk']) and on(r['txt']), f'G7 {name}: the gauge is on the screen (track {round(r["trk"]["w"])}px wide)')
        check(min(r['fs']) >= 12.5, f'G7 {name}: headline, tag and percent are at least 12.5 px ({r["fs"]})')
        check(r['h']['r'] <= r['p']['x'] + 1 and r['tag']['r'] <= r['p']['x'] + 1 or r['tag']['w'] == 0, f'G7 {name}: the headline and tag fit left of the percent')
        check(not any(hit(r['trk'], c) or hit(r['txt'], c) for c in r['cards']), f'G7 {name}: no overlap with the party cards')
        check(r['pe'] == 'none', f'G7 {name}: the gauge takes no taps')
        pg.screenshot(path=os.path.join(OUT, f'combogauge-{name}.png')); ctx.close()
    br.close()

# ---------- G8 purge ----------
def grep(pat, *files):
    out = subprocess.run(['grep', '-rlE', pat, *files], capture_output=True, text=True, cwd=ROOT).stdout.split()
    return out
check(not grep('cchip|b3c-shine|b3-combo\\.(wd|cmp)', 'engine', 'b3-book.css', 'b3-deck.css', 'b3-radial.css', 'index.html'), 'G8 the old Combo bar\'s chips, shine and CSS are purged')
check(not os.path.exists(os.path.join(ROOT, 'art', 'ui', 'battle', 'fill.webp')) and not grep('battle/fill\\.webp', 'engine', 'b3-book.css', 'index.html'), 'G8 the old gold fill picture is purged')
print('\nALL PASS' if not fails else f'\n{len(fails)} FAILED'); sys.exit(1 if fails else 0)
