# stdanimdeedeew test (card c-stdanim-deedee-wire): Deedee's three Vibes (Home Cook deedee_cook, Neat Freak deedee_neat, School Nurse "Registered Nut" deedee_nurse) play their own standard clips in a live Battle 3 fight at 951 x 648; the other Vibes of the family are untouched.
# Every Vibe: all 11 states are deedee_<cook|neat|nurse>_std_*. Baked and not wired: runstart, tired.
# Usage (repo root): python3 tools/stddeedee_test.py   prints FAILS: [] when all pass; writes tools/shots/stddeedee_*.png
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
VIBES = {'deedee_cook': 'cook', 'deedee_neat': 'neat', 'deedee_nurse': 'nurse'}
WIRED = {v: {s: 'deedee_%s_std_%s' % (k, s) for s in STATES} for v, k in VIBES.items()}
for v in VIBES.values():
    for s in STATES + ['runstart', 'tired']:
        check('files: deedee_%s_std_%s clip and picture exist' % (v, s), os.path.exists(os.path.join(ROOT, 'data/clips/deedee_%s_std_%s.js' % (v, s))) and os.path.exists(os.path.join(ROOT, 'art/clips/deedee_%s_std_%s.webp' % (v, s))))
html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
for vibe, m in WIRED.items():
    for s, cid in m.items():
        check('index.html loads %s' % cid, ('data/clips/%s.js' % cid) in html)
check('index.html does not load the unwired runstart or tired', not any(('data/clips/deedee_%s_std_%s.js' % (v, s)) in html for v in VIBES.values() for s in ('runstart', 'tired')))
START = """([vibe])=>{ const lo=JSON.parse(JSON.stringify(b3LabBook())); lo.deedee=b3SoloLoadout('deedee',vibe);
  b3LabGo(0,Object.assign({party:['deedee','tom','rose','grace'],formation:null,foes:[{id:'bigone',row:'front'}],level:2,bg:'pond',award:null,loadouts:lo,keepLoadout:['deedee']},b3LabFirstOpt({})));
  return true; }"""
OF = "(S)=>({vibe:B3.F.units.find(x=>x.id==='deedee'&&x.side==='party').vibe,of:Object.fromEntries(S.map(s=>[s,b3cOf('deedee',s)]))})"
with sync_playwright() as p:
    br = p.chromium.launch(executable_path=os.environ.get('CHROME') or '/usr/bin/google-chrome', args=['--headless=new', '--no-proxy-server', '--no-sandbox']); errs = []
    for vibe in ('deedee_cook', 'deedee_neat', 'deedee_nurse'):
        pg = br.new_page(viewport={'width': 951, 'height': 648}); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto('http://127.0.0.1:%d/index.html' % port)
        pg.wait_for_function("()=>typeof b3LabGo==='function'&&typeof b3SoloLoadout==='function'&&typeof B3C_VIBE_STATE!=='undefined'", timeout=180000); pg.wait_for_timeout(1000)
        pg.evaluate(START, [vibe]); pg.wait_for_function("()=>B3.active&&B3.F&&B3.ui", timeout=60000); pg.wait_for_timeout(1500)
        r = pg.evaluate(OF, STATES)
        check('%s fight: Deedee carries the %s Vibe' % (vibe, vibe), r['vibe'] == vibe, r)
        if True:
            check('%s: every standard state resolves to its wired clip' % vibe, all(r['of'][s] == WIRED[vibe][s] for s in STATES), r['of'])
            check('%s: all 11 clips are defined in BCLIPS' % vibe, pg.evaluate("(S)=>S.every(s=>!!BCLIPS[s])", list(WIRED[vibe].values())))
            pg.evaluate("(S)=>{ for(const id of S) b3cWant(id,9000); }", list(WIRED[vibe].values()))
            pg.wait_for_function("(S)=>S.every(id=>bclipReady(id))", arg=list(WIRED[vibe].values()), timeout=90000)
            check('%s: all 11 clips load and are ready' % vibe, True)
        pg.wait_for_timeout(800); pg.screenshot(path=os.path.join(OUT, 'stddeedee_%s_idle.png' % vibe))
        pg.close()
    check('no page errors', not errs, errs[:3])
    br.close()
print('FAILS:', fails)
sys.exit(1 if fails else 0)
