"""deskedit2: the five tabs of the animation studio and Tom's own Final mark (battle-guide.html). Run: python3 -I tools/movebench/final_test.py
F1 the rail has five tabs (Video, Cut, Timing, Effects & sound, More); Effects & sound shows Stage, Effects and Sound one under the other; More shows Saved versions and the note;
F2 the first change he makes starts the preview by itself;
F3 Mark final turns into Final, the list row shows the FINAL label at once and after a reload (no token: kept in this browser, with words that say so)."""
import os, sys, threading, http.server, socketserver, functools
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FAILS = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)))
    if not ok: FAILS.append(name)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address = True; daemon_threads = True
    def handle_error(self, *a): pass
srv = Srv(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); PORT = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    br = p.chromium.launch()
    for w, h in ((1320, 680), (951, 648), (390, 844)):
        pg = br.new_page(viewport={'width': w, 'height': h}); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto('http://127.0.0.1:%d/battle-guide.html#anims/move:lounge_pass_flex' % PORT)
        pg.wait_for_selector('#wbnav', state='visible', timeout=90000); pg.wait_for_timeout(1200)
        tabs = pg.evaluate("[...document.querySelectorAll('#wbnav [data-wbgo]')].map(b=>b.dataset.wbgo)")
        check('F1 %dx%d: five tabs' % (w, h), tabs == ['video', 'cut', 'timing', 'layers', 'more'], tabs)
        vis = "(ids=>ids.filter(i=>{const e=document.getElementById(i);return e&&e.getClientRects().length>0}))"
        pg.click('#wbnav [data-wbgo=layers]'); pg.wait_for_timeout(200)
        check('F1 %dx%d: Effects & sound shows stage, effects and sound together' % (w, h), pg.evaluate(vis + "(['s-stage','s-effects','s-sound','s-timing','s-takes'])") == ['s-stage', 's-effects', 's-sound'])
        pg.click('#wbnav [data-wbgo=more]'); pg.wait_for_timeout(200)
        check('F1 %dx%d: More shows saved versions and the note' % (w, h), pg.evaluate(vis + "(['s-versions','s-note','s-stage'])") == ['s-versions', 's-note'])
        pg.click('#wbnav [data-wbgo=cut]'); pg.wait_for_timeout(200)
        check('F1 %dx%d: Cut holds the quick trim and the editor' % (w, h), pg.evaluate("!!document.querySelector('#s-edit [data-row=trim]')&&!!document.querySelector('#s-edit #edroot')&&!document.querySelector('#s-video [data-row=trim]')"))
        check('F1 %dx%d: nothing scrolls sideways' % (w, h), pg.evaluate("(()=>{const s=document.getElementById('sheet');return s.scrollWidth<=s.clientWidth+1})()"))
        pg.click('#wbnav [data-wbgo=timing]'); pg.wait_for_timeout(200)
        check('F2 %dx%d: the preview is off before a change' % (w, h), pg.evaluate("document.getElementById('benchslot').dataset.on") != '1')
        pg.locator('#s-timing .wbseg button').nth(2).click(); pg.wait_for_timeout(600)
        check('F2 %dx%d: the first change starts the preview' % (w, h), pg.evaluate("document.getElementById('benchslot').dataset.on") == '1')
        pg.click('#wbundo'); pg.wait_for_timeout(200)
        check('F3 %dx%d: the button says Mark final' % (w, h), 'Mark final' in pg.inner_text('#wbfinal') and pg.get_attribute('#wbfinal', 'aria-pressed') == 'false')
        pg.click('#wbfinal'); pg.wait_for_timeout(500)
        check('F3 %dx%d: it turns into Final and says it is kept on this device only (no token)' % (w, h), pg.get_attribute('#wbfinal', 'aria-pressed') == 'true' and 'this device only' in pg.inner_text('#wbfinalmsg'), pg.inner_text('#wbfinal'))
        pg.click('#bclose'); pg.wait_for_timeout(600)
        rows = pg.evaluate("[...document.querySelectorAll('.anim.isfinal')].map(e=>e.innerText)")
        check('F3 %dx%d: the list row carries the FINAL label at once' % (w, h), len(rows) == 1 and 'Lounge Pass Flex' in rows[0] and 'FINAL' in rows[0], rows)
        pg.reload(); pg.wait_for_selector('.anim', timeout=60000); pg.wait_for_timeout(1200)
        check('F3 %dx%d: and after a reload' % (w, h), pg.evaluate("document.querySelectorAll('.anim.isfinal').length") == 1)
        pg.evaluate("openPlayer('move:lounge_pass_flex')"); pg.wait_for_selector('#wbfinal', timeout=30000); pg.wait_for_timeout(500); pg.click('#wbfinal'); pg.wait_for_timeout(400); pg.click('#bclose'); pg.wait_for_timeout(500)
        check('F3 %dx%d: a second tap takes the mark off' % (w, h), pg.evaluate("document.querySelectorAll('.anim.isfinal').length") == 0)
        check('F %dx%d: no page error' % (w, h), not errs, errs)
        pg.close()
    br.close()
print('FAILS:', FAILS); sys.exit(1 if FAILS else 0)
