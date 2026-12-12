# Smoke test: title loads clean; Battle Lab plays moves through the real UI path (keyboard, then the gamepad path for the last id);
# landscape layout; every move of the chosen characters is built.
# Usage (from the repo root):  python3 tools/smoke.py            (default characters tnb,nara)
#                              IDS=grace,rose python3 tools/smoke.py
# Env: IDS = comma list of characters to drive (party is tom + ids, max 4); BUILD = folder to serve (default: repo root);
#      CHROMIUM = path to a chromium binary (default: Playwright's own, install with `python3 -m playwright install chromium`).
import threading, http.server, socketserver, functools, base64, os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
ROOT=os.environ.get('BUILD',os.path.dirname(HERE))
SHOTS=os.path.join(HERE,'shots'); os.makedirs(SHOTS,exist_ok=True)
IDS=os.environ.get('IDS','tnb,nara').split(',')
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
socketserver.TCPServer.allow_reuse_address=True
srv=socketserver.TCPServer(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[]
def shot(pg,fn): open(fn,'wb').write(base64.b64decode(pg.evaluate("()=>document.getElementById('battle-canvas').toDataURL()").split(',')[1]))
def launch(pw):
    kw={'args':['--headless=new','--no-proxy-server']}
    if os.environ.get('CHROMIUM'): kw['executable_path']=os.environ['CHROMIUM']
    return pw.chromium.launch(**kw)
with sync_playwright() as pw:
    br=launch(pw)
    pg=br.new_page(viewport={'width':430,'height':860}); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e))); pg.on('console',lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b2Start'); pg.wait_for_timeout(1500)
    pg.screenshot(path=os.path.join(SHOTS,'smoke-title.png'))
    built=pg.evaluate("""(ids)=>{ const L=window.__LE,o={}; for(const id of ids) o[id]=['basic','sig','A1','A2','A3','A4','A5','B1','B2','B3','B4','B5','A6','B6'].map(s=>s+':'+(L.b8Built(id,s,'p')?'Y':'n')).join(' '); return o; }""",IDS)
    print('built',built)
    for id,v in built.items():
        # Justin's approved kit has nine moves; the other five stamp slots are placeholders until Tom sends more.
        PARTIAL={'justin':{'A6','B3','B4','B5','B6'},'olivia':{'B4','B5','B6'}}.get(id,set())
        miss=[x for x in v.split() if x.endswith(':n') and x[:-2].split(':')[-1] not in PARTIAL]
        if miss: fails.append(f'{id} not all built: {v}')
    party=['tom']+[i for i in IDS if i!='tom']
    party=party[:4]
    pg.evaluate("""(party)=>{ const L=window.__LE; splash.active=false; document.getElementById('splash').hidden=true;
      L.b2Start({party:party,level:30,foes:[['mudling','front'],['mudling','front']],bag:[],heart:0,allSkills:true});
      for(const f of L.B2.foes){ f.maxHp=f.hp=99999; f.warmGoal=1e9; } }""",party)
    played=set(); pad=IDS[-1]
    for turn in range(12):
        pg.wait_for_function("()=>window.__LE.battle.state==='command'&&window.__LE.B2.actor&&window.__LE.B2.actor.side==='party'",timeout=40000)
        who=pg.evaluate("()=>window.__LE.B2.actor.id")
        pg.evaluate("()=>{ for(const p of window.__LE.B2.party){ p.hp=p.maxHp; p.vp=10; } window.__said=[]; const os=window.say; if(!window.__w){ window.__w=1; window.say=function(id,k){ (window.__said=window.__said||[]).push(id+'.'+k); return os.apply(this,arguments); }; } }")
        if who==pad:
            pg.evaluate("()=>{ const L=window.__LE; L.b2Dir('right'); }"); pg.wait_for_timeout(250)
            pg.evaluate("()=>window.__LE.b2A()"); pg.wait_for_timeout(250); pg.evaluate("()=>window.__LE.b2A()")
        else:
            pg.keyboard.press('ArrowRight'); pg.wait_for_timeout(250); pg.keyboard.press('Enter'); pg.wait_for_timeout(250); pg.keyboard.press('Enter')
        pg.wait_for_timeout(1500)
        if who in IDS: shot(pg,os.path.join(SHOTS,f'smoke-{who}.png'))
        pg.wait_for_function("()=>window.__LE.battle.state!=='busy'||!window.__LE.B2.active",timeout=30000)
        said=pg.evaluate("()=>window.__said||[]"); print(turn,who,said)
        if who in IDS and said: played.add(who)
    if played!=set(IDS): fails.append(f'UI path played only {played}')
    pg.evaluate("()=>window.__LE.toggleLayout()"); pg.wait_for_timeout(800); pg.screenshot(path=os.path.join(SHOTS,'smoke-landscape.png'))
    pg.evaluate("()=>window.__LE.toggleLayout()")
    real=[e for e in errs if 'AudioContext' not in e and 'autoplay' not in e.lower() and 'Failed to load resource' not in e]
    if real: fails.append(f'errors: {real[:5]}')
    br.close()
# Load time rule (CLAUDE.md): the service worker never re-asks for a ?v= file, so every changed file must have moved its tag.
import subprocess, sys
tc=subprocess.run([sys.executable,os.path.join(HERE,'tag_check.py')],capture_output=True,text=True); print(tc.stdout.strip())
if tc.returncode: fails.append('tags not bumped: '+'; '.join(l.strip() for l in tc.stdout.split('\n')[1:] if l.strip()))
# Build history (buildlog1): the build on the title stamp must be the newest entry Tom sees when he taps the build label.
bh=subprocess.run([sys.executable,os.path.join(HERE,'build_history.py'),'check'],capture_output=True,text=True); print(bh.stdout.strip())
if bh.returncode: fails.append(bh.stdout.strip())
# Real heights (heights1): every main character is drawn at their real height next to Tom, from data/heights.json.
ht=subprocess.run([sys.executable,os.path.join(HERE,'heights_test.py'),'--fast'],capture_output=True,text=True)
if ht.returncode: fails.append('heights: '+'; '.join(l for l in ht.stdout.split('\n') if l.startswith('FAIL')))
# Battle heights (kidsize1): the video-only family stand at real height next to Tom in the new battle.
bt=subprocess.run([sys.executable,os.path.join(HERE,'battle_height_test.py')],capture_output=True,text=True)
if bt.returncode: fails.append('battle heights: '+'; '.join(l for l in bt.stdout.split('\n') if 'FAIL' in l))
# Clip sizes (gracefit1): a person is the same size in idle, guard, hit, dodge and run.
cs=subprocess.run([sys.executable,os.path.join(HERE,'clip_size_test.py')],capture_output=True,text=True)
if cs.returncode: fails.append('clip sizes: '+cs.stdout.strip().split('\n')[-1])
# Working agreement (nightclean): no standing rule heading and no sentence of Tom's may be dropped from CLAUDE.md or claude/handoff-rules.md.
rc=subprocess.run([sys.executable,os.path.join(HERE,'night','rules_check.py')],capture_output=True,text=True); print(rc.stdout.strip().split('\n')[-1])
if rc.returncode: fails.append('rules_check: '+'; '.join(l for l in rc.stdout.split('\n') if l.startswith('FAIL')))
# Pose facing (facing1): every baked mood or talking frame says which way its painting leans (docs/pose-facing.tsv).
pf=subprocess.run([sys.executable,os.path.join(HERE,'pose-facing-apply.py'),'--check'],capture_output=True,text=True); print(pf.stdout.strip())
if pf.returncode: fails.append(pf.stdout.strip())
# Line gaps (linegap1): the hold after each story line (docs/line-gaps.tsv) matches data/line-gaps.js and data/scenes.js.
lg=subprocess.run([sys.executable,os.path.join(HERE,'gap-apply.py'),'--check'],capture_output=True,text=True); print(lg.stdout.strip())
if lg.returncode: fails.append(lg.stdout.strip())
# Battle 3 (docs/BATTLE3.md): the data check and the rule tests, with no screen (about half a second).
b3=subprocess.run(['node',os.path.join(HERE,'b3-sim.js'),'check'],capture_output=True,text=True); print('b3 rules',b3.stdout.strip().replace('\n',' '))
if b3.returncode: fails.append('battle 3 rules: '+(b3.stdout.strip() or b3.stderr.strip())[:400])
# Battle pacing (animpace1, Tom 2026-12-11): every assembled move measured with no browser against its baseline: active character animation, dead air, the talk freeze, the payoff's effect layers (about 15 s).
pc=subprocess.run([sys.executable,'-I',os.path.join(HERE,'movebench','pacing_test.py')],capture_output=True,text=True); print('\n'.join(l[:400] for l in pc.stdout.strip().split('\n')[-3:]) if pc.stdout.strip() else pc.stderr.strip()[-300:])
if pc.returncode: fails.append('battle pacing: '+(pc.stdout.strip().split('\n')[-1] if pc.stdout.strip() else pc.stderr.strip())[:600])
# The family's standing spots on the battle screen (lineup2): every party and every Front and Back setting, with no screen.
ln=subprocess.run(['node',os.path.join(HERE,'b3_lineup_test.js')],capture_output=True,text=True); print('b3 lineup',ln.stdout.strip()[:300])
if ln.returncode: fails.append('battle 3 lineup: '+(ln.stdout.strip() or ln.stderr.strip())[:400])
# Board (board1): data/board.json is valid and every card has what the page needs (claude/board-plan.md).
bc=subprocess.run([sys.executable,os.path.join(HERE,'board_check.py')],capture_output=True,text=True); print(bc.stdout.strip())
if bc.returncode: fails.append(bc.stdout.strip()[:400])
# Board (board2): the sync job's rules replayed on the real commits of 2026-11-19 (claude/board2-plan.md section 4).
bt=subprocess.run([sys.executable,os.path.join(HERE,'board_sync_test.py')],capture_output=True,text=True); print(bt.stdout.strip().splitlines()[-1] if bt.stdout.strip() else bt.stderr.strip()[:300])
if bt.returncode: fails.append('board_sync_test: '+bt.stdout.strip()[-400:])
# Move Workbench (movebench3): data/move-specs.js is exactly what the files of data/moves/ give.
mb=subprocess.run([sys.executable,'-I',os.path.join(HERE,'movebench','bundle.py'),'--check'],capture_output=True,text=True); print(mb.stdout.strip())
if mb.returncode: fails.append('move specs: '+mb.stdout.strip()[:300])
# nighttests: a test script that is not in tools/night/tests.json (or its skip list) fails here, so a new test cannot be forgotten.
nm=subprocess.run([sys.executable,os.path.join(HERE,'night','manifest_check.py')],capture_output=True,text=True); print(nm.stdout.strip())
if nm.returncode: fails.append(nm.stdout.strip()[:400])
print('FAILS:',fails)
raise SystemExit(1 if fails else 0)
