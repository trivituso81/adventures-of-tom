#!/usr/bin/env python3
"""movebench/watchfit_test.py (watchfit1, 2026-11-30): Watch (the corner button on the Move Workbench stage) fits the screen at every size.
Opens #anims/move:lounge_pass_flex, plays the whole move, taps #benchover and FAILS when, at 1500x850, 1920x1080, 1288x618, 1180x820, 951x648 or 678x445:
the bench frame's rect is not fully on screen, its clip inset is not 0 on every side, the timeline (#bnbar) is not above the bottom edge, or leaving Watch leaves a width on the slot.
Usage (repo root): python3 -I tools/movebench/watchfit_test.py [outdir]   Prints FAILS: [] when all pass."""
import threading, http.server, socketserver, functools, os, sys, re, json
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import railshim
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'tools', 'shots', 'watchfit'); os.makedirs(OUT, exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address = True; daemon_threads = True
    def handle_error(self, *a): pass
srv = Srv(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); BASE = 'http://127.0.0.1:%d' % srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
SIZES = [(1500, 850), (1920, 1080), (1288, 618), (1180, 820), (951, 648), (678, 445)]
fails = []
def fail(m): fails.append(m); print('FAIL', m, flush=True)
with sync_playwright() as pw:
    kw = {'args': ['--headless=new', '--no-proxy-server']}
    if os.environ.get('CHROMIUM'): kw['executable_path'] = os.environ['CHROMIUM']
    br = pw.chromium.launch(**kw)
    for w, h in SIZES:
        tag = '%dx%d' % (w, h)
        pg = br.new_page(viewport={'width': w, 'height': h})
        pg.on('pageerror', lambda e: fail('page error: ' + str(e)[:200]))
        pg.goto(BASE + '/battle-guide.html#anims/move:lounge_pass_flex')
        pg.wait_for_selector('#bnstart', state='visible', timeout=90000)
        pg.click('#bnstart')
        pg.wait_for_function("()=>{const c=document.getElementById('bnplay');return c&&(c.textContent==='Pause'||c.textContent==='Play again');}", timeout=120000)
        pg.wait_for_function('()=>BENCH.tl&&BENCH.tl.run', timeout=120000)
        pg.click('#benchover'); pg.wait_for_function("()=>document.body.classList.contains('wbwatch')")
        pg.wait_for_timeout(700)
        m = pg.evaluate("""()=>{const f=BENCH.fr.getBoundingClientRect(),b=document.getElementById('bnbar').getBoundingClientRect(),sl=document.getElementById('benchslot').getBoundingClientRect();
          const cp=BENCH.fr.style.clipPath||'';const n=(cp.split('round')[0].match(/-?[\\d.]+/g)||[]).map(Number);
          return {f:[f.left,f.top,f.right,f.bottom],b:[b.top,b.bottom,b.height],sl:[sl.left,sl.top,sl.right,sl.bottom],clip:n,W:innerWidth,H:innerHeight,disp:BENCH.fr.style.display}}""")
        f = m['f']
        if not (f[0] >= -0.5 and f[1] >= -0.5 and f[2] <= m['W'] + 0.5 and f[3] <= m['H'] + 0.5): fail('%s: frame not fully on screen %s' % (tag, m['f']))
        if m['disp'] != 'block': fail('%s: frame not shown' % tag)
        if any(abs(x) > 0.5 for x in m['clip']) or not m['clip']: fail('%s: clip inset not 0: %s' % (tag, m['clip']))
        if m['b'][2] > 0 and m['b'][1] > m['H'] + 0.5: fail('%s: timeline below the bottom edge %s' % (tag, m['b']))
        if abs((f[2] - f[0]) * 9 - (f[3] - f[1]) * 16) > 16: fail('%s: frame is not 16:9 %s' % (tag, m['f']))
        pg.screenshot(path=os.path.join(OUT, 'watch-%s.png' % tag))
        print(tag, json.dumps(m), flush=True)
        pg.click('#benchover'); pg.wait_for_timeout(500)
        if pg.evaluate("()=>document.getElementById('benchslot').style.width"): fail('%s: slot keeps a width outside Watch' % tag)
        pg.close()
    br.close()
print('FAILS:', fails)
sys.exit(1 if fails else 0)
