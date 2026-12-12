# tier0 test (tier0std1, card c-tier0std1; rewritten by tier0fix1, card c-tier0fix1, after Tom's watch of 2026-12-12 00:55).
# Tom: "Remove hit, ko2, and lvl (levelup) from Tier 0 playback so they always play real bridged video animations. Keep ONLY guard_out (reversed guard), runstop
# (reversed runstart), and ddg (dodge) in Tier 0." In a live Battle 3 fight at 951 x 648 this proves, from the log of every sprite of the person the game draws:
#   the dodge is ONE opaque picture on every frame, cut in and out in one frame (no cross-fade, no ghost, never two sprites of her at once), lunging out fast and home quickening;
#   lowering the guard is the rise played backward; the hit, the knock-out and the level up are her videos again, with nothing of Tier 0 drawn;
#   the knock-out clip plays without its held pictures (kneel straight into the fall: no picture stays up longer than two ticks before she is down) and no stars are drawn over her;
#   with the review switch off the game is unchanged but for the knock-out join; zero console errors.
# Usage (repo root): python3 -I tools/tier0_test.py     prints FAILS: [] when all pass; writes tools/shots/tier0_*.png and tier0_strip.png
import threading, http.server, socketserver, functools, os, sys, re, io, json, glob, subprocess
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
code = lambda src: re.sub(r'//[^\n]*', '', src)      # a script without its comments
VIBE, CLIP, WHO = 'deedee_nurse', 'deedee_nurse_std_t0', 'deedee'
KO = 'deedee_nurse_std_ko'; TICK = 1000 / 12.0

# ---- files
idx = rd('index.html'); data = rd('data/b3-clips.js'); eng = rd('engine/b3-tier0.js'); play = rd('engine/b3-play.js'); clips = rd('engine/b3-clips.js'); E = code(eng)
check('files: the Tier 0 clip and its sheet exist, with 2 pictures (stand, ddg): the hit, down and level-up pictures are gone from it', os.path.exists(os.path.join(ROOT, 'data/clips/%s.js' % CLIP)) and os.path.exists(os.path.join(ROOT, 'art/clips/%s.webp' % CLIP)) and '"n":2' in rd('data/clips/%s.js' % CLIP))
check('index.html loads the clip and engine/b3-tier0.js after engine/b3-play.js', ('data/clips/%s.js' % CLIP) in idx and 'engine/b3-tier0.js' in idx and idx.index('engine/b3-tier0.js') > idx.index('engine/b3-play.js'))
check('data: B3C_TIER0 holds the Vibe as a REVIEW row (her dodge video stays in story fights until Tom says swap), with no knock-out picture number', re.search(r"B3C_TIER0=\{%s:\{clip:'%s',review:true\}\}" % (VIBE, CLIP), data) is not None)
check('engine: Tier 0 is exactly guard_out, runstop and dodge (Tom 12-12 00:55); only the dodge beat is hooked, a hit is never Tier 0', "const B3T0_STATES=['guard_out','runstop','dodge'];" in eng and "const B3T0_PIC={stand:0,dodge:1};" in eng
      and "b3t0Begin(b.tgt,'dodge')" in play and "b3t0Begin(b.tgt,'hit')" not in play and 'b3t0Draw(u,t)) return;' in play)
check('engine: the Tier 0 file has no cross-fade and no ghost in its code: no alpha, no globalAlpha, no ghost, ONE drawSprite, and it draws no stars, no glow, no hit, no knock-out, no level up',
      not re.search(r'alpha|globalAlpha|ghost|b3Stars|b3LvGlow|levelup|ko2|\bhit\b|flash:\s*(true|e<)', E) and E.count('drawSprite(') == 1, re.findall(r'alpha|globalAlpha|ghost|b3Stars|b3LvGlow|levelup|ko2|\bhit\b', E)[:6])
check('the bake tool is in tools/studio and spends nothing (no fal, no network import)', os.path.exists(os.path.join(ROOT, 'tools/studio/bake_tier0.py')) and not re.search(r'fal_client|requests|urllib|falq', rd('tools/studio/bake_tier0.py')))
kj = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools/studio/ko_join.py'), '--check'], capture_output=True, text=True); kl = [l for l in kj.stdout.split('\n') if l.startswith(('ok   ', 'FAIL '))]
check('knock-out join, measured on the baked pictures of all %d kits: every row of B3C_KO_JOIN is what the measure gives, and no picture the game shows before the rest repeats the one before it' % len(kl), kj.returncode == 0 and len(kl) == 9 and all(l.startswith('ok') for l in kl), kj.stdout[-600:])
check('the clip engine plays a knock-out clip through its join cut (b3cKoJoin), and a cut Tom saved on the state wins', 'function b3cKoJoin(C)' in clips and "K&&K.n===C.n?K:state==='ko'?b3cKoJoin(C):K" in clips)
check('runstop has nothing to play yet: no kit has its runstart wired (so no video is drawn or bought for it)', 'runstart:' not in data[data.index('const B3C_VIBE_STATE='):data.index('const B3C_TIER0=')])

START = """([who,vibe])=>{ const lo=JSON.parse(JSON.stringify(b3LabBook())); lo[who]=b3SoloLoadout(who,vibe);
  b3LabGo(0,Object.assign({party:['tom','rose','deedee'],formation:null,foes:[{id:'bigone',row:'front'}],level:2,bg:'pond',award:null,loadouts:lo,keepLoadout:[who]},b3LabFirstOpt({}))); return true; }"""
ST = """([who])=>{ const u=B3.F.units.find(x=>x.id===who&&x.side==='party'),k=u.key,B=B3P.body[k],G=B3C.gs[k],C=b3cGuardClip(u);
  return {key:k,vibe:u.vibe,body:B?{kind:B.kind,state:B.state,dur:B.dur,e:B3P.t-B.t0}:null,now:B3T0S.state[k]||null,drawn:Object.assign({},B3T0S.drawn),at:B3P.at[k]||null,home:b3PartyHome(u).cx,
          row:!!b3t0Of(u),ready:bclipReady('""" + CLIP + """'),t:B3P.t,gs:G?{on:G.on,t0out:!!G.t0out,ms:C?b3cGuardMs(C,G,B3P.t):null,up:C?C.ms[C.rise]:null,dn:C?C.ms[C.lower]:null,active:C?b3cGuardActive(C,k,false,B3P.t):null}:null}; }"""
# Every sprite of the person the game draws, frame by frame: which clip picture, where, how opaque. Stars over anyone are counted.
LOG = """()=>{ if(window.__log) return; window.__log=[]; window.__stars=0;
  const own=fr=>{ if(!fr||!fr._paint) return null; const pa=fr._paint.a,pid=typeof pa==='string'?pa:(pa&&pa.id)||''; if(pid.indexOf('clip_deedee')!==0) return null; const id=pid.slice(5),C=BCLIPS[id]; return id+':'+(C&&C.frames?C.frames.indexOf(fr):-1); };
  const ds=drawSprite; drawSprite=function(fr,pal,x,y,sc,o){ const w=own(fr); if(w) window.__log.push({t:Math.round(B3P.t*1000),w,x,y,a:o&&o.alpha!=null?o.alpha:1,ga:gfx.globalAlpha}); return ds.apply(this,arguments); };
  const bs=b3Stars; b3Stars=function(){ window.__stars++; return bs.apply(this,arguments); }; }"""
def frames(log, t0=None, t1=None):
    """The log as frames in order: [(t, [entries])], one per game clock value."""
    out = []
    for e in log:
        if (t0 is not None and e['t'] < t0) or (t1 is not None and e['t'] > t1): continue
        if out and out[-1][0] == e['t']: out[-1][1].append(e)
        else: out.append((e['t'], [e]))
    return out
shots = []
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=chrome(), args=['--headless=new', '--no-proxy-server', '--no-sandbox']); errs = []
    pg = br.new_page(viewport={'width': 951, 'height': 648}); pg.on('pageerror', lambda e: errs.append(str(e)[:200])); pg.on('console', lambda m: errs.append(m.text[:200]) if m.type == 'error' else None); miss = []; pg.on('response', lambda r: miss.append(r.url.split('/', 3)[-1][:120]) if r.status == 404 else None)
    pg.goto('http://127.0.0.1:%d/index.html' % port)
    pg.wait_for_function("()=>typeof b3LabGo==='function'&&typeof b3SoloLoadout==='function'&&typeof b3t0Draw==='function'&&typeof B3C_TIER0!=='undefined'&&typeof B3C_KO_JOIN!=='undefined'", timeout=180000); pg.wait_for_timeout(1000)
    pg.evaluate(START, [WHO, VIBE]); pg.wait_for_function("()=>B3.active&&B3.F&&B3.ui", timeout=60000); pg.wait_for_timeout(1500)
    st = lambda: pg.evaluate(ST, [WHO]); wait = pg.wait_for_timeout; log = lambda: pg.evaluate("()=>window.__log.slice()"); clear = lambda: pg.evaluate("()=>{ window.__log.length=0; window.__stars=0; }")
    def snap(name):
        s = st(); im = Image.open(io.BytesIO(pg.screenshot())).convert('RGB'); im.save(os.path.join(OUT, 'tier0_%s.png' % name)); shots.append((name, im)); return s
    s = st(); key = s['key']
    check('the fight: Deedee carries the Registered Nut Vibe', s['vibe'] == VIBE, s)
    pg.evaluate("()=>{ for(const s of ['idle','guard','guardidle','hit','dodge','ko','victory','levelup']) b3cWant(b3cOf('deedee',s),30000); }")
    pg.wait_for_function("()=>['idle','guard','hit','dodge','ko','victory','levelup'].every(s=>{const id=b3cOf('deedee',s);return id&&bclipReady(id);})", timeout=90000)
    foe = pg.evaluate("()=>B3.F.units.find(x=>x.side==='foe').key"); pg.evaluate(LOG)
    # ---- review off: the game as Tom plays it
    check('review switch OFF: the Vibe has no Tier 0 row, a dodge does not start one, and neither does a hit', s['row'] is False and pg.evaluate("([k])=>b3t0Begin(k,'dodge')", [key]) == 0 and pg.evaluate("([k])=>b3t0Begin(k,'hit')", [key]) == 0)
    pg.evaluate("([k,f])=>{ b3Show({t:'miss',tgt:k,src:f,why:'dodge'}); }", [key, foe]); wait(150); s = st()
    check('review switch OFF: a dodge plays her dodge VIDEO as before (body clip, not Tier 0)', s['body'] is not None and s['body']['kind'] == 'cs' and s['body'].get('state') == 'dodge' and not s['drawn'], s)
    pg.evaluate("([k])=>{ B3.view.u[k].sh=5; }", [key]); pg.wait_for_function("([k])=>B3C.gs[k]&&B3C.gs[k].on===true", arg=[key], timeout=20000); wait(1500); pg.evaluate("([k])=>{ B3.view.u[k].sh=0; }", [key]); pg.wait_for_function("([k])=>B3C.gs[k]&&B3C.gs[k].on===false", arg=[key], timeout=20000); s = st()
    check('review switch OFF: lowering the guard plays the clip\'s own lowering pictures (ms at or past the lowering mark)', s['gs'] is not None and s['gs']['t0out'] is False and s['gs']['ms'] >= s['gs']['dn'], s['gs'])
    kc = pg.evaluate("()=>{ const C=b3cGet('deedee','ko'),R=BCLIPS['" + KO + "']; return {n:C.n,raw:R.n,dur:Math.round(C.dur),rawDur:Math.round(R.dur),seq:C.seq}; }")
    want = [i for i in range(39) if not 14 <= i <= 19]
    check('review switch OFF too: her knock-out clip is played without its 6 held pictures (33 of 39, %.2f s of %.2f s): the join fix is in every fight, not behind the switch' % (kc['dur'] / 1000.0, kc['rawDur'] / 1000.0), kc['n'] == 33 and kc['raw'] == 39 and kc['seq'] == want and abs(kc['dur'] - 33 * TICK) < 3, kc)
    wait(1600)
    # ---- review on
    pg.evaluate("()=>b3t0Review(true)"); pg.wait_for_function("([c])=>{ b3cWant(c,30000); return bclipReady(c); }", arg=[CLIP], timeout=60000); wait(600); s = st()
    check('review switch ON: the row is live, its pictures are loaded, and standing idle draws none of them', s['row'] and s['ready'] and not s['drawn'] and s['now'] is None, s)
    # hit: the real beat plays her hit VIDEO
    pg.wait_for_function("()=>{ for(const s of ['idle','hit','dodge','guard','guardidle']) b3cWant(b3cOf('deedee',s),60000); return ['idle','hit','guard'].every(s=>bclipReady(b3cOf('deedee',s))); }", timeout=60000)
    clear(); pg.evaluate("([k,f])=>{ b3Show({t:'hit',tgt:k,src:f,dmg:3,hp:Math.max(1,B3.view.u[k].hp-3),flavor:'plain'}); }", [key, foe]); wait(300); s = snap('1_hit'); wait(900); L = log()
    hv = sorted(set(e['w'] for e in L if e['w'].startswith('deedee_nurse_std_hit:')))
    check('HIT is her hit VIDEO again (review switch on): the real beat plays the body clip, %d of its pictures were drawn, and no Tier 0 picture' % len(hv), s['body'] and s['body']['kind'] == 'cs' and s['body']['state'] == 'hit' and len(hv) >= 8 and not any(e['w'].startswith(CLIP) for e in L) and not s['drawn'], (s, hv[:4]))
    wait(300)
    # dodge: through the real miss beat, read frame by frame
    clear(); wait(120); hx = pg.evaluate("([who,c])=>{ const u=B3.F.units.find(x=>x.id===who&&x.side==='party'),sp=b3Sp(u),S=BCLIPS[c].frames[1]; return Math.round(b3PartyHome(u).cx-S[0].length*sp.scale/2); }", [WHO, CLIP])
    pg.evaluate("([k,f])=>{ b3Show({t:'miss',tgt:k,src:f,why:'dodge'}); }", [key, foe]); wait(60); sb = st(); wait(220); s = snap('2_dodge'); wait(1000); L = log(); F = frames(L)
    kind = lambda e: 'ddg' if e['w'] == CLIP + ':1' else 'idle' if e['w'].startswith('deedee_nurse_std_idle:') else e['w']
    seq = [kind(es[0]) if len(es) == 1 else 'MANY' for _, es in F]; runs = []
    for k_ in seq:
        if runs and runs[-1][0] == k_: runs[-1][1] += 1
        else: runs.append([k_, 1])
    D = [(t, es[0]) for t, es in F if len(es) == 1 and kind(es[0]) == 'ddg']; dx = [e['x'] - hx for _, e in D]; dur = (D[-1][0] - D[0][0]) / 1000.0 if D else 0
    check('DODGE renders from the real miss beat: Tier 0 dodge (0.92 s), lunged 20 px or more to the side', sb['body'] and sb['body']['kind'] == 't0' and sb['body']['state'] == 'dodge' and abs(sb['body']['dur'] - 0.92) < 1e-6 and s['drawn'].get('dodge', 0) > 3 and s['at']['cx'] - s['home'] >= 20, (sb, s))
    check('DODGE, zero overlap: on every one of the %d frames logged, ONE sprite of her is drawn, never two' % len(F), len(F) > 40 and all(len(es) == 1 for _, es in F), [(t, [e['w'] for e in es]) for t, es in F if len(es) != 1][:4])
    check('DODGE, zero alpha: every sprite of her is fully opaque (alpha 1, canvas alpha 1) on every frame: no cross-fade, no ghost', all(e['a'] == 1 and e['ga'] == 1 for _, es in F for e in es), [e for _, es in F for e in es if e['a'] != 1 or e['ga'] != 1][:4])
    check('DODGE, hard cuts: the frames read idle video, then the dodge picture, then idle video, with nothing between (%s); the standing picture of the Tier 0 clip is never drawn' % ', '.join('%s x%d' % (a, b) for a, b in runs),
          [r[0] for r in runs] == ['idle', 'ddg', 'idle'] and not any(e['w'] == CLIP + ':0' for e in L), runs)
    out = [i for i, v in enumerate(dx) if v >= 26]; i_out = out[0] if out else 0; i_back = out[-1] if out else 0; t_out = (D[i_out][0] - D[0][0]) / 1000.0 if D else 9; hold = (D[i_back][0] - D[i_out][0]) / 1000.0 if D else 0
    st_out = [b - a for a, b in zip(dx[:i_out], dx[1:i_out + 1])]; st_back = [a - b for a, b in zip(dx[i_back:], dx[i_back + 1:])]
    check('DODGE lunge: out fast then slowing (all %d px in %.2f s, the first step the biggest: %s), held %.2f s, home slow then quickening (steps %s ... %s), %.2f s in all' % (max(dx or [0]), t_out, st_out[:4], hold, st_back[:3], st_back[-3:], dur),
          max(dx or [0]) == 26 and min(dx) >= 0 and t_out <= 0.17 and st_out and st_out[0] == max(st_out) and all(v >= 0 for v in st_out) and 0.28 <= hold <= 0.42 and len(st_back) >= 6 and all(v >= 0 for v in st_back)
          and sum(st_back[-3:]) > sum(st_back[:3]) and 0.80 <= dur <= 0.95, (dx[:8], dx[-8:], dur))
    after = [es[0] for t, es in F if D and t > D[-1][0]][:1]
    check('DODGE completes: the frame after the last dodge picture is the idle video on her own spot, the body is clear', bool(after) and kind(after[0]) == 'idle' and st()['body'] is None and abs(st()['at']['cx'] - st()['home']) <= 1, (after, st()))
    # guard_out: raise the guard, then lower it
    pg.evaluate("([k])=>{ B3.view.u[k].sh=5; }", [key]); wait(1500); s = snap('3_guard_up'); pg.evaluate("([k])=>{ B3.view.u[k].sh=0; }", [key]); pg.wait_for_function("([k])=>B3C.gs[k]&&B3C.gs[k].on===false", arg=[key], timeout=20000); ms = []
    for i in range(9): wait(70); g = st()['gs']; ms.append(round(g['ms']))
    s = st(); up = s['gs']['up']; need_s = up / 1000.0 / (2 * 1.25)
    check('GUARD_OUT renders: lowering is the rise played BACKWARD (it starts at the top of the rise and only falls: %s ms of a %d ms rise), never the clip\'s own lowering pictures' % (ms[:6], up),
          s['gs']['t0out'] is True and ms[0] <= up and all(a >= b for a, b in zip(ms, ms[1:])) and max(ms) < s['gs']['dn'] and ms[0] > ms[-1], (ms, s['gs']))
    wait(int(need_s * 1000) + 250); s = st()
    check('GUARD_OUT completes in the rise time / 1.25 (%.2f s): the guard video is done and the idle video shows' % need_s, s['gs']['active'] is False and s['gs']['ms'] == 0, s['gs'])
    snap('3_guard_out_done')
    # knock-out: her video, kneel straight into the fall
    WANT = "()=>{ for(const s of ['idle','hit','ko','victory','levelup']) b3cWant(b3cOf('deedee',s),60000); return ['idle','hit','ko','victory','levelup'].every(s=>bclipReady(b3cOf('deedee',s))); }"
    pg.wait_for_function(WANT, timeout=60000)      # a clip not asked for in a while is unloaded; a fight asks for the knock-out clip when the beat is queued
    clear(); pg.evaluate("([k])=>{ B3.view.u[k].ko=true; B3P.body[k]={kind:'ko',t0:B3P.t,dur:1e9}; }", [key]); wait(1250); snap('4_ko_join'); wait(2600); s = snap('4_ko_down'); L = log(); stars = pg.evaluate("()=>window.__stars")
    F = frames(L); K = [(t, int(es[0]['w'].split(':')[1])) for t, es in F if len(es) == 1 and es[0]['w'].startswith(KO + ':')]; order = []; first = {}
    for t, i in K:
        if i not in first: first[i] = t; order.append(i)
    dwell = [(order[j], first[order[j + 1]] - first[order[j]]) for j in range(len(order) - 1)]; worst = max(dwell, key=lambda d: d[1]) if dwell else (None, 9999); j13 = [d for d in dwell if d[0] == 13]
    check('KO is her knock-out VIDEO (review switch on): one opaque sprite of her on every frame, nothing of Tier 0 drawn', len(F) > 100 and all(len(es) == 1 and es[0]['a'] == 1 and es[0]['ga'] == 1 for _, es in F) and len(K) == len(F) and 'ko2' not in s['drawn'] and s['now'] is None, (len(F), len(K), s['drawn']))
    check('KO, zero freeze: the kneel goes straight into the fall. Pictures shown, in order: 0 to 13, then 20 to 38; the six held pictures 14 to 19 are never drawn', order == want and not any(14 <= i <= 19 for _, i in K), order)
    check('KO, zero freeze: no picture stays up longer than two ticks before she is down (longest: picture %s for %d ms; a tick is %d ms; the hold used to be 583 ms). Picture 13 hands over to 20 after %d ms' % (worst[0], worst[1], round(TICK), j13[0][1] if j13 else -1),
          bool(dwell) and worst[1] <= 2 * TICK + 4 and bool(j13) and j13[0][1] <= 2 * TICK + 4, dwell)
    check('KO: down in %.2f s (33 pictures at 12 a second; it was 3.25 s), then her last picture is held' % ((first.get(38, 0) - first.get(0, 0)) / 1000.0), 38 in first and 0 in first and 2.4 <= (first[38] - first[0]) / 1000.0 <= 2.95 and K[-1][1] == 38, first.get(38))
    check('KO: no stars or boxes are drawn over her while she is down (b3Stars was called %d times in the whole knock-out)' % stars, stars == 0)
    pg.evaluate("([k])=>{ B3.view.u[k].ko=false; delete B3P.body[k]; }", [key]); wait(400); s = st()
    check('standing up again: the idle video shows', s['now'] is None and s['body'] is None, s)
    # levelup: in the victory stance, then her turn in the level-up sequence plays her level-up VIDEO
    vd = pg.evaluate("()=>BCLIPS[b3cOf('deedee','victory')].dur/1000"); pg.evaluate("([k])=>{ B3P.cheerKey=k; B3P.cheerAt=null; }", [key]); wait(int(vd * 1000) + 300)
    pg.wait_for_function(WANT, timeout=60000); clear(); pg.evaluate("([k])=>{ b3LvBegin(k,'deedee',1.9); }", [key]); wait(1900); s = snap('5_levelup'); L = log(); lv = sorted(set(e['w'] for e in L if e['w'].startswith('deedee_nurse_std_levelup:')))
    check('LEVELUP is her level-up VIDEO again: %d of its pictures were drawn in her turn, and no Tier 0 picture' % len(lv), len(lv) >= 8 and not any(e['w'].startswith(CLIP) for e in L) and 'levelup' not in s['drawn'], (lv[:4], s['drawn']))
    wait(500); pg.evaluate("()=>{ b3LvEnd(); }"); wait(250); pg.evaluate("()=>{ B3P.cheerKey=null; B3P.cheerAt=null; }"); wait(300); s4 = snap('6_after')
    check('after it all she stands in the idle video, and the dodge is the only Tier 0 picture state ever drawn (guard_out is the guard video backward)', s4['now'] is None and s4['body'] is None and sorted(k for k, v in s4['drawn'].items() if v > 0) == ['dodge'], s4['drawn'])
    # Sounds registered in data/sfx-clips.js whose file is not made yet (the paid sfx-gen Action is Tom's tap) answer 404 on main today; nothing else may be missing or log an error.
    reg = set(re.findall(r'^\s*"(\w+)":\{"v"', rd('data/sfx-clips.js'), re.M)); known = {'sfx/%s.mp3' % n for n in reg if not os.path.exists(os.path.join(ROOT, 'sfx/%s.mp3' % n))}
    other = [m for m in miss if m.split('?')[0] not in known]; real = [e for e in errs if 'Failed to load resource' not in e]
    check('zero page errors and zero console errors through it all (the only 404s are the %d sounds registered and not generated yet, as on main before this build)' % len(set(m.split('?')[0] for m in miss)), not real and not other and len(errs) - len(real) <= len(miss), (real[:4], other[:6]))
    br.close()
if shots:      # one strip of the battle field's right half (where the family stands), a third of the size
    tiles = [im.crop((im.size[0] // 2 - 60, 60, im.size[0], im.size[1] - 120)) for _, im in shots]; W = sum(t.size[0] for t in tiles); strip = Image.new('RGB', (W, tiles[0].size[1]), (20, 22, 34)); x = 0
    for t in tiles: strip.paste(t, (x, 0)); x += t.size[0]
    strip.save(os.path.join(OUT, 'tier0_strip.png'))
print('FAILS:', fails)
sys.exit(1 if fails else 0)
