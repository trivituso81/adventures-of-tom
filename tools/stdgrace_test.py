# stdanim5w test (card c-stdanim-gracewire): Grace's Performer (grace_stage) and Craft Artist (grace_craft) Vibes play their own standard clips in a live Battle 3 fight at 951 x 648; Squishy Collector keeps her owner clips.
# Performer: all 11 states are grace_perf_std_*. Artist: idle stays the approved apron idle grace_ca_idle, the other 10 are grace_art_std_*. Baked and not wired: runstart, tired (both) and grace_art_std_idle.
# Usage (repo root): python3 tools/stdgrace_test.py   prints FAILS: [] when all pass; writes tools/shots/stdgrace_*.png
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
WIRED = {'grace_stage': {s: 'grace_perf_std_' + s for s in STATES}, 'grace_craft': dict({s: 'grace_art_std_' + s for s in STATES}, idle='grace_ca_idle')}
for v, pre in (('perf', 'grace_perf_std_'), ('art', 'grace_art_std_')):
    for s in STATES + ['runstart', 'tired']:
        check('files: %s%s clip and picture exist' % (pre, s), os.path.exists(os.path.join(ROOT, 'data/clips/%s%s.js' % (pre, s))) and os.path.exists(os.path.join(ROOT, 'art/clips/%s%s.webp' % (pre, s))))
html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
for vibe, m in WIRED.items():
    for s, cid in m.items():
        if cid != 'grace_ca_idle': check('index.html loads %s' % cid, ('data/clips/%s.js' % cid) in html)
check('index.html does not load the unwired runstart, tired or grace_art_std_idle', not any(('data/clips/grace_%s_std_%s.js' % (v, s)) in html for v in ('perf', 'art') for s in ('runstart', 'tired')) and 'data/clips/grace_art_std_idle.js' not in html)
START = """([vibe])=>{ const lo=JSON.parse(JSON.stringify(b3LabBook())); lo.grace=b3SoloLoadout('grace',vibe);
  b3LabGo(0,Object.assign({party:['grace','tom','rose','deedee'],formation:null,foes:[{id:'bigone',row:'front'}],level:2,bg:'pond',award:null,loadouts:lo,keepLoadout:['grace']},b3LabFirstOpt({})));
  return true; }"""
OF = "(S)=>({vibe:B3.F.units.find(x=>x.id==='grace'&&x.side==='party').vibe,of:Object.fromEntries(S.map(s=>[s,b3cOf('grace',s)]))})"
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME') or '/usr/bin/google-chrome', args=['--headless=new', '--no-proxy-server', '--no-sandbox']); errs = []
    for vibe in ('grace_stage', 'grace_craft', 'grace_squishy'):
        pg = br.new_page(viewport={'width': 951, 'height': 648}); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('http://127.0.0.1:%d/index.html' % port)
        pg.wait_for_function("()=>typeof b3LabGo==='function'&&typeof b3SoloLoadout==='function'&&typeof B3C_VIBE_STATE!=='undefined'", timeout=180000); pg.wait_for_timeout(1000)
        pg.evaluate(START, [vibe]); pg.wait_for_function("()=>B3.active&&B3.F&&B3.ui", timeout=60000); pg.wait_for_timeout(1500)
        r = pg.evaluate(OF, STATES)
        check('%s fight: Grace carries the %s Vibe' % (vibe, vibe), r['vibe'] == vibe, r)
        if vibe in WIRED:
            check('%s: every standard state resolves to its wired clip' % vibe, all(r['of'][s] == WIRED[vibe][s] for s in STATES), r['of'])
            check('%s: all 11 clips are defined in BCLIPS' % vibe, pg.evaluate("(S)=>S.every(s=>!!BCLIPS[s])", list(WIRED[vibe].values())))
            pg.evaluate("(S)=>{ for(const id of S) b3cWant(id,9000); }", list(WIRED[vibe].values()))
            pg.wait_for_function("(S)=>S.every(id=>bclipReady(id))", arg=list(WIRED[vibe].values()), timeout=90000)
            check('%s: all 11 clips load and are ready' % vibe, True)
        else:
            check('%s: no state plays a Performer or Artist clip, Grace keeps her owner clips' % vibe, not any(re.search(r'grace_(perf|art)_std_|grace_ca_idle', r['of'][s] or '') for s in STATES), r['of'])
        pg.wait_for_timeout(800); pg.screenshot(path=os.path.join(OUT, 'stdgrace_%s_idle.png' % vibe))
        pg.close()
    check('no page errors', not errs, errs[:3])
    br.close()
print('FAILS:', fails)
sys.exit(1 if fails else 0)
