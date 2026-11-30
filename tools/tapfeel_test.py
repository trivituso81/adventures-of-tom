#!/usr/bin/env python3
"""tapfeel1 test: python3 tools/tapfeel_test.py
Every button of the Battle Guide answers a tap at once (Tom 2026-11-28). Nothing is spent: no request leaves the machine.
T1 a tapped button lights up at once (class tapped).
T2 a button whose tap starts a request is marked working within a moment (greyed, spinner), and more taps on it do nothing.
T3 it is free again when the answer is back.
T4 a button that asks nothing (a stepper) is never locked: five quick taps count five.
Prints FAILS: []."""
import functools, http.server, os, socketserver, sys, threading, time
from playwright.sync_api import sync_playwright
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), 'movebench')); import railshim  # animux1: tabs open before a tap
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(detail)[:300]))
    if not ok: fails.append(name)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if 'slow-thing' in self.path:
            time.sleep(1.2); self.send_response(200); self.send_header('Content-Type', 'application/json'); self.end_headers(); self.wfile.write(b'{}'); return
        super().do_GET()
srv = socketserver.ThreadingTCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start(); port = srv.server_address[1]
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None); pg = br.new_page(viewport={'width': 430, 'height': 900})
    def gh(route):
        if 'api.github.com' in route.request.url: return route.fulfill(status=404, body='{}', content_type='application/json')
        route.continue_()
    pg.route('**/*', gh); pg.goto('http://127.0.0.1:%d/battle-guide.html' % port); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{window.N={slow:0,step:0};const d=document.createElement('div');d.style.cssText='position:fixed;top:0;left:0;z-index:99999';
      d.innerHTML='<button id="tslow">Make</button><button id="tstep">+1</button>';document.body.appendChild(d);
      document.getElementById('tslow').addEventListener('click',()=>{N.slow++;fetch('/slow-thing').catch(()=>{});});
      document.getElementById('tstep').addEventListener('click',()=>{N.step++;});}""")
    pg.click('#tslow'); lit = pg.evaluate("document.getElementById('tslow').classList.contains('tapped')")
    check('T1 the button lights up at once', lit)
    pg.wait_for_timeout(120); working = pg.evaluate("document.getElementById('tslow').hasAttribute('data-working')")
    pg.evaluate("for(let i=0;i<4;i++)document.getElementById('tslow').click()"); n = pg.evaluate('N.slow')
    look = pg.evaluate("(()=>{const b=document.getElementById('tslow'),c=getComputedStyle(b);return [c.opacity,c.pointerEvents,getComputedStyle(b,'::after').animationName]})()")
    check('T2 a tap that starts a request marks the button working and more taps do nothing', working and n == 1 and look == ['0.55', 'none', 'tapspin'], (working, n, look))
    pg.wait_for_timeout(1700); free = pg.evaluate("!document.getElementById('tslow').hasAttribute('data-working')"); pg.click('#tslow'); n2 = pg.evaluate('N.slow')
    check('T3 the button is free again when the answer is back', free and n2 == 2, (free, n2))
    pg.wait_for_timeout(1700)
    for _ in range(5): pg.click('#tstep')
    st = pg.evaluate("[N.step,document.getElementById('tstep').hasAttribute('data-working')]")
    check('T4 a button that asks nothing is never locked', st == [5, False], st)
    br.close()
print('FAILS:', fails); sys.exit(1 if fails else 0)
