#!/usr/bin/env python3
"""musicfight1: a fight never plays the welcome (or any non-battle) track while its own track is still loading.
Run: python3 -I tools/music_fight_test.py   (starts its own server)
Checks: F1 the welcome track is the current track before the fight; F2 while the battle track is held back,
no non-battle track is current and any old one is fading (gain under .5); F3 the battle track starts when released
and exactly one track is current with nothing old left; F4 the preload order puts the battle track first."""
import os, sys, threading, http.server, socketserver, functools, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store'); super().end_headers()
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(H, directory=ROOT))
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

fails = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + (' ' + str(info) if info and not ok else ''))
    if not ok: fails.append(name)

src = open(os.path.join(ROOT, 'engine', 'music-clips.js')).read()
m = re.search(r"for\(const id of \(mcBonus\(\)\?\[([^\]]*)\]:\[([^\]]*)\]\)\)", src)
check('F4 preload order starts with battle', bool(m) and m.group(2).split(',')[0].strip() == "'battle'" and m.group(1).split(',')[0].strip() == "'battle'", m and m.groups())

with sync_playwright() as pw:
    br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required', '--no-sandbox'])
    pg = br.new_context(viewport={'width': 390, 'height': 844}).new_page()
    pg.goto(f'http://127.0.0.1:{port}/index.html')
    pg.wait_for_function('()=>window.__LE&&window.__LE.MC')
    pg.evaluate("()=>{try{unlockAudio()}catch(e){}}")
    try:
        pg.wait_for_function("()=>__LE.MC.cur&&__LE.MC.cur.id==='title'", timeout=20000)
        check('F1 welcome track is current before the fight', True)
    except Exception as e:
        check('F1 welcome track is current before the fight', False, str(e)[:80])
    # hold the battle track back: forget it and make its download wait until released
    pg.evaluate("""()=>{
      const M=__LE.MC; M.bufs.delete('battle'); M.loading.delete('battle');
      window.__release=null; const rf=window.fetch.bind(window);
      window.fetch=(u,o)=>(String(u).indexOf('music/battle.mp3')>=0)?new Promise(r=>{window.__release=()=>r(rf(u,o));}):rf(u,o);
      b3LabGo(0);
    }""")
    pg.wait_for_timeout(2500)
    s = pg.evaluate("""()=>{const M=__LE.MC;return {battle:battle.active,cur:M.cur&&M.cur.id,
      curGain:M.cur?M.cur.gain.gain.value:0,old:M.old.map(v=>[v.id,v.gain.gain.value]),loading:[...M.loading.keys()]}}""")
    check('F2 in the fight, battle track still loading', s['battle'] and 'battle' in s['loading'], s)
    check('F2 no welcome track is current while it loads', s['cur'] in (None, 'battle'), s)
    check('F2 the old welcome track is gone or fading', all(g < .5 for _, g in s['old']), s)
    pg.evaluate("()=>window.__release&&window.__release()")
    try:
        pg.wait_for_function("()=>__LE.MC.cur&&__LE.MC.cur.id==='battle'", timeout=20000)
    except Exception: pass
    pg.wait_for_timeout(1500)
    s = pg.evaluate("()=>{const M=__LE.MC;return {cur:M.cur&&M.cur.id,old:M.old.map(v=>v.id)}}")
    check('F3 battle track plays once released, nothing old left', s['cur'] == 'battle' and not s['old'], s)
    br.close()
srv.shutdown()
print('FAILED: ' + ', '.join(fails) if fails else 'ALL PASS')
sys.exit(1 if fails else 0)
