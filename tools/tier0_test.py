# tier0std1 test (card c-tier0std1, Tom 2026-12-11): the five Tier 0 standard states (hit, dodge, ko2, guard_out, levelup) of a Vibe play from the person's own
# keyframe pictures in a live Battle 3 fight at 951 x 648, each renders, each completes, with zero console errors; with the review switch off the game is unchanged.
# Usage (repo root): python3 -I tools/tier0_test.py     prints FAILS: [] when all pass; writes tools/shots/tier0_*.png and tier0_strip.png
import threading, http.server, socketserver, functools, os, sys, re, io, json, glob
from playwright.sync_api import sync_playwright
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = os.environ.get('OUT', os.path.join(HERE, 'shots')); os.makedirs(OUT, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address = True; daemon_threads = True
    def handle_error(self, *a): pass
srv = Srv(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []
def check(n, ok, x=''):
    print(('ok   ' if ok else 'FAIL ') + n + ((' ' + str(x)[:500]) if (x != '' and not ok) else ''), flush=True)
    if not ok: fails.append(n)
def chrome():
    for p in [os.environ.get('CHROME')] + sorted(glob.glob('/opt/pw-browsers/chromium-*/chrome-linux*/chrome')) + ['/usr/bin/google-chrome', '/usr/bin/chromium']:
        if p and os.path.exists(p): return p
rd = lambda p: open(os.path.join(ROOT, p), encoding='utf-8').read()
VIBE, CLIP, WHO = 'deedee_nurse', 'deedee_nurse_std_t0', 'deedee'

# ---- files
idx = rd('index.html'); data = rd('data/b3-clips.js'); eng = rd('engine/b3-tier0.js'); play = rd('engine/b3-play.js')
check('files: the Tier 0 clip and its picture exist, with 5 pictures', os.path.exists(os.path.join(ROOT, 'data/clips/%s.js' % CLIP)) and os.path.exists(os.path.join(ROOT, 'art/clips/%s.webp' % CLIP)) and '"n":5' in rd('data/clips/%s.js' % CLIP))
check('index.html loads the clip and engine/b3-tier0.js after engine/b3-play.js', ('data/clips/%s.js' % CLIP) in idx and 'engine/b3-tier0.js' in idx and idx.index('engine/b3-tier0.js') > idx.index('engine/b3-play.js'))
check('data: B3C_TIER0 holds the Vibe as a REVIEW row (its videos stay in story fights until Tom says swap)', re.search(r"B3C_TIER0=\{%s:\{clip:'%s',ko1:20,review:true\}\}" % (VIBE, CLIP), data) is not None)
check('engine: exactly the five states Tom approved, and the hit and dodge beats and the draw are hooked', "const B3T0_STATES=['hit','dodge','ko2','guard_out','levelup'];" in eng and "b3t0Begin(b.tgt,'hit')" in play and "b3t0Begin(b.tgt,'dodge')" in play and 'b3t0Draw(u,t)) return;' in play)
check('the bake tool is in tools/studio and spends nothing (no fal, no network import)', os.path.exists(os.path.join(ROOT, 'tools/studio/bake_tier0.py')) and not re.search(r'fal_client|requests|urllib|falq', rd('tools/studio/bake_tier0.py')))

START = """([who,vibe])=>{ const lo=JSON.parse(JSON.stringify(b3LabBook())); lo[who]=b3SoloLoadout(who,vibe);
  b3LabGo(0,Object.assign({party:['tom','rose','deedee'],formation:null,foes:[{id:'bigone',row:'front'}],level:2,bg:'pond',award:null,loadouts:lo,keepLoadout:[who]},b3LabFirstOpt({}))); return true; }"""
ST = """([who])=>{ const u=B3.F.units.find(x=>x.id===who&&x.side==='party'),k=u.key,B=B3P.body[k],G=B3C.gs[k],C=b3cGuardClip(u);
  return {key:k,vibe:u.vibe,body:B?{kind:B.kind,state:B.state,dur:B.dur,e:B3P.t-B.t0}:null,now:B3T0S.state[k]||null,drawn:Object.assign({},B3T0S.drawn),at:B3P.at[k]||null,home:b3PartyHome(u).cx,
          row:!!b3t0Of(u),ready:bclipReady('""" + CLIP + """'),t:B3P.t,gs:G?{on:G.on,t0out:!!G.t0out,ms:C?b3cGuardMs(C,G,B3P.t):null,up:C?C.ms[C.rise]:null,dn:C?C.ms[C.lower]:null,active:C?b3cGuardActive(C,k,false,B3P.t):null}:null}; }"""
shots = []
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=chrome(), args=['--headless=new', '--no-proxy-server', '--no-sandbox']); errs = []
    pg = br.new_page(viewport={'width': 951, 'height': 648}); pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None); miss = []; pg.on('response', lambda r: miss.append(r.url.split('/', 3)[-1][:120]) if r.status == 404 else None)
    pg.goto('http://127.0.0.1:%d/index.html' % port)
    pg.wait_for_function("()=>typeof b3LabGo==='function'&&typeof b3SoloLoadout==='function'&&typeof b3t0Draw==='function'&&typeof B3C_TIER0!=='undefined'", timeout=180000); pg.wait_for_timeout(1000)
    pg.evaluate(START, [WHO, VIBE]); pg.wait_for_function("()=>B3.active&&B3.F&&B3.ui", timeout=60000); pg.wait_for_timeout(1500)
    st = lambda: pg.evaluate(ST, [WHO]); wait = pg.wait_for_timeout
    def snap(name):
        s = st(); im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB'); im.save(os.path.join(OUT, 'tier0_%s.png' % name)); shots.append((name, im)); return s
    s = st(); key = s['key']
    check('the fight: Deedee carries the Registered Nut Vibe', s['vibe'] == VIBE, s)
    pg.evaluate("()=>{ for(const s of ['idle','guard','guardidle','hit','dodge','ko','victory','levelup']) b3cWant(b3cOf('deedee',s),30000); }")
    pg.wait_for_function("()=>['idle','guard','ko','victory'].every(s=>{const id=b3cOf('deedee',s);return id&&bclipReady(id);})", timeout=90000)
    foe = pg.evaluate("()=>B3.F.units.find(x=>x.side==='foe').key")
    # ---- review off: nothing changes
    check('review switch OFF (the game as Tom plays it): the Vibe has no Tier 0 row, a hit does not start one', s['row'] is False and pg.evaluate("([k])=>b3t0Begin(k,'hit')", [key]) == 0)
    pg.evaluate("([k,f])=>{ b3Show({t:'miss',tgt:k,src:f,why:'dodge'}); }", [key, foe]); wait(150); s = st()
    check('review switch OFF: a dodge plays her dodge VIDEO as before (body clip, not Tier 0)', s['body'] is not None and s['body']['kind'] == 'cs' and s['body'].get('state') == 'dodge' and not s['drawn'], s)
    pg.evaluate("([k])=>{ B3.view.u[k].sh=5; }", [key]); pg.wait_for_function("([k])=>B3C.gs[k]&&B3C.gs[k].on===true", arg=[key], timeout=20000); wait(1500); pg.evaluate("([k])=>{ B3.view.u[k].sh=0; }", [key]); pg.wait_for_function("([k])=>B3C.gs[k]&&B3C.gs[k].on===false", arg=[key], timeout=20000); s = st()   # read on the first frame drawn after the guard dropped, however busy the machine is
    check('review switch OFF: lowering the guard plays the clip\'s own lowering pictures (ms at or past the lowering mark)', s['gs'] is not None and s['gs']['t0out'] is False and s['gs']['ms'] >= s['gs']['dn'], s['gs'])
    wait(1600)
    # ---- review on
    pg.evaluate("()=>b3t0Review(true)"); pg.wait_for_function("([c])=>{ b3cWant(c,30000); return bclipReady(c); }", arg=[CLIP], timeout=60000); wait(600); s = st()
    check('review switch ON: the row is live, its five pictures are loaded, and standing idle draws none of them', s['row'] and s['ready'] and not s['drawn'] and s['now'] is None, s)
    # hit: through the real beat when it takes one, else begun directly
    how = pg.evaluate("([k,f])=>{ try { b3Show({t:'hit',tgt:k,src:f,dmg:3,hp:Math.max(1,B3.view.u[k].hp-3),flavor:'plain'}); } catch(e) { return 'direct: '+String(e).slice(0,80); } return B3P.body[k]&&B3P.body[k].kind==='t0'?'beat':'beat-missed'; }", [key, foe])
    if how != 'beat': pg.evaluate("([k])=>{ delete B3P.body[k]; b3t0Begin(k,'hit'); }", [key])
    wait(260); s = snap('1_hit')
    check('HIT renders: the body is in the Tier 0 hit (0.92 s), the hit picture is being drawn, pushed back from her spot (%s)' % how, s['body'] and s['body']['kind'] == 't0' and s['body']['state'] == 'hit' and abs(s['body']['dur'] - 0.92) < 1e-6
          and s['drawn'].get('hit', 0) > 3 and s['now'] == 'hit' and s['at']['cx'] - s['home'] >= 6, s)
    wait(900); s = st(); n1 = s['drawn'].get('hit', 0); wait(300); s2 = st()
    check('HIT completes: after 0.92 s the body is clear, she is back on her spot in the idle video, and the picture is no longer drawn', s['body'] is None and s['now'] is None and s2['drawn'].get('hit', 0) == n1 and abs(s2['at']['cx'] - s2['home']) <= 1, (s, s2['drawn']))
    # dodge: through the real miss beat
    pg.evaluate("([k,f])=>{ b3Show({t:'miss',tgt:k,src:f,why:'dodge'}); }", [key, foe]); wait(280); s = snap('2_dodge')
    check('DODGE renders from the real miss beat: Tier 0 dodge, the dodge picture drawn, lunged 20 px or more to the side', s['body'] and s['body']['kind'] == 't0' and s['body']['state'] == 'dodge' and s['drawn'].get('dodge', 0) > 3 and s['at']['cx'] - s['home'] >= 20, s)
    wait(900); s = st(); n1 = s['drawn'].get('dodge', 0); wait(300); s2 = st()
    check('DODGE completes: body clear, home again, picture no longer drawn', s['body'] is None and s2['drawn'].get('dodge', 0) == n1 and abs(s2['at']['cx'] - s2['home']) <= 1, (s, s2['drawn']))
    # guard_out: raise the guard, then lower it
    pg.evaluate("([k])=>{ B3.view.u[k].sh=5; }", [key]); wait(1500); s = snap('3_guard_up'); pg.evaluate("([k])=>{ B3.view.u[k].sh=0; }", [key]); pg.wait_for_function("([k])=>B3C.gs[k]&&B3C.gs[k].on===false", arg=[key], timeout=20000); ms = []
    for i in range(9): wait(70); g = st()['gs']; ms.append(round(g['ms']))
    s = st(); up = s['gs']['up']; need_s = up / 1000.0 / (2 * 1.25)
    check('GUARD_OUT renders: lowering is the rise played BACKWARD (it starts at the top of the rise and only falls: %s ms of a %d ms rise), never the clip\'s own lowering pictures' % (ms[:6], up),
          s['gs']['t0out'] is True and ms[0] <= up and all(a >= b for a, b in zip(ms, ms[1:])) and max(ms) < s['gs']['dn'] and ms[0] > ms[-1], (ms, s['gs']))
    wait(int(need_s * 1000) + 250); s = st()
    check('GUARD_OUT completes in the rise time / 1.25 (%.2f s): the guard video is done and the idle video shows' % need_s, s['gs']['active'] is False and s['gs']['ms'] == 0, s['gs'])
    snap('3_guard_out_done')
    # ko2: knocked out now; the kneel video (ko1) plays, then the down picture
    k1 = pg.evaluate("()=>BCLIPS[b3cOf('deedee','ko')].ms[20]/1000"); pg.evaluate("([k])=>{ B3.view.u[k].ko=true; B3P.body[k]={kind:'ko',t0:B3P.t,dur:1e9}; }", [key]); wait(int(k1 * 1000 * 0.5)); s = st()
    check('KO: while the kneel video (ko1, %.2f s) plays, the down picture is not drawn yet' % k1, s['drawn'].get('ko2', 0) == 0 and s['now'] is None, s)
    wait(int(k1 * 1000 * 0.5) + 130); s = st(); wait(500); s2 = snap('4_ko2')
    check('KO2 renders: when ko1 ends the down picture drops in and is drawn', s['drawn'].get('ko2', 0) > 0 and s2['now'] == 'ko2' and s2['drawn']['ko2'] > s['drawn']['ko2'], (s['drawn'], s2['drawn']))
    n1 = s2['drawn']['ko2']; wait(900); s3 = st()
    check('KO2 completes into its hold: the picture stays up for as long as she is down', s3['now'] == 'ko2' and s3['drawn']['ko2'] > n1, s3['drawn'])
    pg.evaluate("([k])=>{ B3.view.u[k].ko=false; delete B3P.body[k]; }", [key]); wait(400); s = st()
    check('standing up again: the picture is gone, the idle video shows', s['now'] is None, s)
    # levelup: in the victory stance, then her turn in the level-up sequence
    vd = pg.evaluate("()=>BCLIPS[b3cOf('deedee','victory')].dur/1000"); pg.evaluate("([k])=>{ B3P.cheerKey=k; B3P.cheerAt=null; }", [key]); wait(int(vd * 1000) + 300)
    pg.evaluate("([k])=>{ b3LvBegin(k,'deedee',1.9); }", [key]); wait(330); s = snap('5_levelup')
    check('LEVELUP renders: from the victory stance the level-up picture fades in with its hop, inside the glow', s['now'] == 'levelup' and s['drawn'].get('levelup', 0) > 3, s)
    wait(1250); s2 = st(); wait(500); pg.evaluate("()=>{ b3LvEnd(); }"); wait(250); s3 = st(); pg.evaluate("()=>{ B3P.cheerKey=null; B3P.cheerAt=null; }"); wait(300); s4 = snap('6_after')
    check('LEVELUP completes: held to the end of her turn, then the victory stance and the idle video again', s2['now'] == 'levelup' and s3['now'] is None and s4['now'] is None and s4['body'] is None, (s2['now'], s3['now'], s4))
    check('only the four picture states were ever drawn from the Tier 0 clip (guard_out is video), each of them at least once', sorted(k for k, v in s4['drawn'].items() if v > 0) == ['dodge', 'hit', 'ko2', 'levelup'], s4['drawn'])
    # Sounds registered in data/sfx-clips.js whose file is not made yet (the paid sfx-gen Action is Tom's tap) answer 404 on main today; nothing else may be missing or log an error.
    reg = set(re.findall(r'^\s*"(\w+)":\{"v"', rd('data/sfx-clips.js'), re.M)); known = {'sfx/%s.mp3' % n for n in reg if not os.path.exists(os.path.join(ROOT, 'sfx/%s.mp3' % n))}
    other = [m for m in miss if m.split('?')[0] not in known]; real = [e for e in errs if 'Failed to load resource' not in e]
    check('zero page errors and zero console errors through all five states (the only 404s are the %d sounds registered and not generated yet, as on main before this build)' % len(set(m.split('?')[0] for m in miss)), not real and not other and len(errs) - len(real) <= len(miss), (real[:4], other[:6]))
    br.close()
if shots:      # one strip of the battle field's right half (where the family stands), a third of the size
    tiles = [im.crop((im.size[0] // 2 - 60, 60, im.size[0], im.size[1] - 120)) for _, im in shots]; W = sum(t.size[0] for t in tiles); strip = Image.new('RGB', (W, tiles[0].size[1]), (20, 22, 34)); x = 0
    for t in tiles: strip.paste(t, (x, 0)); x += t.size[0]
    strip.save(os.path.join(OUT, 'tier0_strip.png'))
print('FAILS:', fails)
sys.exit(1 if fails else 0)
