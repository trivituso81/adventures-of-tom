# stdanim3f test (card c-stdanim-rose-prankster): Rose's Prankster (rose_prank) Vibe plays its own 11 standard clips in a live Battle 3 fight at 951 x 648; Lamby Lover keeps rose_prank_std_* and Sugar keeps Rose Candy's rose_std_* clips.
# Usage (repo root): python3 tools/stdroseprankster_test.py   prints FAILS: [] when all pass; writes tools/shots/stdroseprankster_*.png
import threading, http.server, socketserver, functools, os, sys, re, json
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = os.path.join(HERE, 'shots'); os.makedirs(OUT, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address = True; daemon_threads = True
    def handle_error(self, *a): pass
srv = Srv(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
fails = []
def check(n, ok, x=''):
    print(('ok   ' if ok else 'FAIL ') + n + (' ' + str(x) if (x and not ok) else ''), flush=True)
    if not ok: fails.append(n)
STATES = 'idle hit dodge ko guard guardidle run give cast levelup victory'.split()
for s in STATES:
    check('files: rose_prank_std_%s clip and picture exist' % s, os.path.exists(os.path.join(ROOT, 'data/clips/rose_prank_std_%s.js' % s)) and os.path.exists(os.path.join(ROOT, 'art/clips/rose_prank_std_%s.webp' % s)))
    check('index.html loads rose_prank_std_%s' % s, ('data/clips/rose_prank_std_%s.js' % s) in open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read())
START = """([vibe])=>{ const lo=JSON.parse(JSON.stringify(b3LabBook())); lo.rose=b3SoloLoadout('rose',vibe);
  b3LabGo(0,Object.assign({party:['grace','tom','rose','deedee'],formation:null,foes:[{id:'bigone',row:'front'}],level:2,bg:'pond',award:null,loadouts:lo,keepLoadout:['rose']},b3LabFirstOpt({})));
  return true; }"""
OF = "(S)=>({vibe:B3.F.units.find(x=>x.id==='rose'&&x.side==='party').vibe,of:Object.fromEntries(S.map(s=>[s,b3cOf('rose',s)]))})"
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME') or '/usr/bin/google-chrome', args=['--headless=new', '--no-proxy-server', '--no-sandbox']); errs = []
    for vibe, want in (('rose_prank', lambda s: 'rose_prank_std_' + s), ('rose_cozy', lambda s: 'rose_cozy_std_' + s), ('rose_sugar', None)):
        pg = br.new_page(viewport={'width': 951, 'height': 648}); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('http://127.0.0.1:%d/index.html' % port)
        pg.wait_for_function("()=>typeof b3LabGo==='function'&&typeof b3SoloLoadout==='function'&&typeof B3C_VIBE_STATE!=='undefined'", timeout=180000); pg.wait_for_timeout(1000)
        pg.evaluate(START, [vibe]); pg.wait_for_function("()=>B3.active&&B3.F&&B3.ui", timeout=60000); pg.wait_for_timeout(1500)
        r = pg.evaluate(OF, STATES)
        check('%s fight: Rose carries the %s Vibe' % (vibe, vibe), r['vibe'] == vibe, r)
        if want:
            check('%s: every standard state resolves to its own clip' % vibe, all(r['of'][s] == want(s) for s in STATES), r['of'])
            check('%s: all 11 clips are defined in BCLIPS' % vibe, pg.evaluate("([S,v])=>S.every(s=>!!BCLIPS[v+'_std_'+s])", [STATES, vibe]))
        else:
            check('%s: no state plays a rose_cozy_std_ or rose_prank_std_ clip, the owner spec (Rose Candy) stays' % vibe, not any(('cozy' in (r['of'][s] or '')) or ('prank' in (r['of'][s] or '')) for s in STATES), r['of'])
            check('%s: hit, dodge, guard, victory, levelup are Rose Candy rose_std_*' % vibe, all(r['of'][s] == 'rose_std_' + s for s in ('hit', 'dodge', 'guard', 'victory', 'levelup')), r['of'])
        # let the idle load, then film the idle and the guard
        pg.evaluate("()=>{ for(const s of ['idle','guard','guardidle','hit','levelup','victory','ko']) b3cWant(b3cOf('rose',s),9000); }")
        pg.wait_for_function("()=>['idle','guard','guardidle'].every(s=>{const id=b3cOf('rose',s);return id&&bclipReady(id);})", timeout=60000)
        pg.wait_for_timeout(800); pg.screenshot(path=os.path.join(OUT, 'stdroseprankster_%s_idle.png' % vibe))
        pg.close()
    check('no page errors', not errs, errs[:3])
    br.close()
print('FAILS:', fails)
sys.exit(1 if fails else 0)
