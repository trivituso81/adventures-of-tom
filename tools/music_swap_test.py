#!/usr/bin/env python3
"""musicswap1: three fight tracks. battle = regular fights, boss = every boss fight, epicboss = the final boss only (MC_EPIC_BOSS).
Run: python3 -I tools/music_swap_test.py   (starts its own server)
S1 the track list and the files: battle, boss and epicboss exist with their jobs, no dash in a prompt, the manifest and MC_TRACKS agree
S2 what the game asks for: a regular Battle 3 fight wants battle, a boss wants boss, The Collector wants epicboss, a Battle 2 boss wants boss,
   an elite is not a boss, Brain Freeze in Nine Scoops still wants ns_boss
S3 the phone clean-up: a take picked on this phone for battle or boss and prompt edits for the three slots are dropped once, a pick for another
   track and a later edit survive, and the Music Library page loads the same way."""
import os, sys, json, threading, http.server, socketserver, functools, re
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

# ---- S1: files and lists
T = json.load(open(os.path.join(ROOT, 'tools/music-library/tracks.json')))
tr = {t['id']: t for t in T['tracks']}
man = json.load(open(os.path.join(ROOT, 'music/manifest.json')))
src = open(os.path.join(ROOT, 'engine/music-clips.js')).read()
mc = json.loads(re.search(r'const MC_TRACKS=(\{.*?\});', src).group(1))
check('S1 three fight tracks are listed', all(i in tr for i in ('battle', 'boss', 'epicboss')))
check('S1 names', (tr['battle']['name'], tr['boss']['name'], tr['epicboss']['name']) == ('Battle', 'Boss Battle', 'Epic Boss'), [tr[i]['name'] for i in ('battle', 'boss', 'epicboss')])
check('S1 the final boss is named on Epic Boss', 'final boss' in tr['epicboss']['where'].lower())
check('S1 no dash in a fight prompt', not any(re.search('[—–]', tr[i]['prompt']) for i in ('battle', 'boss', 'epicboss')))
check('S1 the three prompts differ', len({tr[i]['prompt'] for i in ('battle', 'boss', 'epicboss')}) == 3)
check('S1 Battle prompt is the easy-going one', re.search(r'easy-going', tr['battle']['prompt']) and 'indie-rock' not in tr['battle']['prompt'])
check('S1 Boss prompt is the old Battle tune, Epic Boss the old Boss tune', 'indie-rock' in tr['boss']['prompt'] and 'swashbuckling' in tr['epicboss']['prompt'])
check('S1 every one has an mp3, a manifest row and an MC_TRACKS row',
      all(os.path.exists(os.path.join(ROOT, 'music', i + '.mp3')) and i in man and i in mc for i in ('battle', 'boss', 'epicboss')))
check('S1 the manifest says which take is which', man['boss']['model'] == 'music_v1' and man['epicboss']['model'] == 'music_v2_5', (man['boss']['model'], man['epicboss']['model']))

def fresh(pw):
    br = pw.chromium.launch(args=['--autoplay-policy=no-user-gesture-required', '--no-sandbox'])
    pg = br.new_context(viewport={'width': 390, 'height': 844}).new_page()
    return br, pg

with sync_playwright() as pw:
    br, pg = fresh(pw)
    pg.goto(f'http://127.0.0.1:{port}/index.html')
    pg.wait_for_function('()=>window.__LE&&window.__LE.MC')
    pg.evaluate("()=>{try{unlockAudio()}catch(e){}}")
    pg.wait_for_timeout(1500)
    def want(setup):
        return pg.evaluate("""(setup)=>{
          const L=window.__LE; try { MC.jingle=null; MC.jingleDone=false; } catch(e) {}
          battle.active=true; B3.active=false; B3.F=null; B2.active=false; B2.foes=[]; STORY.chapter=1;
          eval(setup);
          const r=clipWanted(); battle.active=false; B3.active=false; B3.F=null; B2.active=false; B2.foes=[];
          return r; }""", setup)
    b3 = lambda foes: "B3.active=true;B3.F={foes:%s};" % json.dumps([{'id': i, 'D': {'role': r}} for i, r in foes])
    check('S2 a regular fight wants battle', want(b3([('mudling', 'minion'), ('mudling', 'minion')])) == 'battle')
    check('S2 an elite is not a boss', want(b3([('mudling', 'elite')])) == 'battle')
    check('S2 a boss wants boss', want(b3([('bigone', 'boss')])) == 'boss')
    check('S2 a boss with minions wants boss', want(b3([('bigone', 'boss'), ('mudling', 'minion')])) == 'boss')
    check('S2 the Part 1 finale boss wants boss', want(b3([('lastcall', 'boss')])) == 'boss')
    check('S2 The Collector wants epicboss', want(b3([('leviathan', 'boss')])) == 'epicboss')
    check('S2 a Battle 2 boss wants boss', want("B2.active=true;B2.foes=[{id:'x',boss:true}];") == 'boss')
    check('S2 Brain Freeze in Nine Scoops wants ns_boss (Battle 3)', want("STORY.mode='full';STORY.chapter=21;" + b3([('brainfreeze', 'boss')])) == 'ns_boss')
    check('S2 Brain Freeze in Nine Scoops wants ns_boss (Battle 2)', want("STORY.mode='full';STORY.chapter=21;B2.active=true;B2.foes=[{id:'brainfreeze',boss:'brainfreeze'}];") == 'ns_boss')
    br.close()

    # ---- S3: the phone clean-up
    br, pg = fresh(pw)
    pg.goto(f'http://127.0.0.1:{port}/music.html')
    pg.wait_for_function("()=>typeof lmReady!=='undefined'")
    pg.evaluate("""()=>new Promise(res=>{
      localStorage.removeItem('aot-ml-slots');
      localStorage.setItem('aot-ml-prompts',JSON.stringify({battle:'old battle edit',boss:'old boss edit',epicboss:'x',town:'keep me'}));
      lmDb.then(db=>{ const t=db.transaction('use','readwrite'),s=t.objectStore('use');
        s.put({trackId:'battle',key:'battle|1'});s.put({trackId:'boss',key:'boss|1'});s.put({trackId:'town',key:'town|1'});
        t.oncomplete=()=>res(); }); })""")
    pg.goto(f'http://127.0.0.1:{port}/index.html')
    pg.wait_for_function('()=>window.__LE&&window.__LE.LOCALMUSIC&&window.__LE.LOCALMUSIC.ready')
    s = pg.evaluate("""()=>({use:[...__LE.LOCALMUSIC.use.keys()],marker:localStorage.getItem('aot-ml-slots'),
        pr:JSON.parse(localStorage.getItem('aot-ml-prompts')||'{}')})""")
    check('S3 the picks for battle and boss are dropped, the one for town stays', s['use'] == ['town'], s)
    check('S3 the prompt edits for the three slots are dropped, the town edit stays', s['pr'] == {'town': 'keep me'}, s)
    check('S3 the marker is set', s['marker'] == 'musicswap1', s)
    pg.evaluate("()=>localStorage.setItem('aot-ml-prompts',JSON.stringify({battle:'new edit after the swap'}))")
    pg.goto(f'http://127.0.0.1:{port}/music.html')
    pg.wait_for_selector('.card, .row, [data-id]', timeout=15000)
    pg.wait_for_timeout(800)
    s = pg.evaluate("()=>({pr:JSON.parse(localStorage.getItem('aot-ml-prompts')||'{}'),shown:document.body.innerText.includes('Epic Boss')})")
    check('S3 an edit made after the swap survives the next load', s['pr'].get('battle') == 'new edit after the swap', s)
    check('S3 the Music Library lists Epic Boss', s['shown'], s)
    br.close()

print('FAILED: ' + ', '.join(fails) if fails else 'ALL PASS')
sys.exit(1 if fails else 0)
