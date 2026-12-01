# Battle Lab SOLO test (labsolo1): Solo runs on Battle 3 (the battle with the videos), not on battle 2.
# For every fighter Solo offers: pick the fighter, then each Vibe from the splash lists; the fight starts with that member alone against
# The Big One, the picked Vibe is the Primary and the next one the Secondary, both mastered, so every Skill of both is in the deck.
# Then every move in the deck is used once (Pep must be full at every turn), the monster's turns land, nobody in the family loses HP,
# The Big One never goes below 1 HP, and EXIT comes back to that fighter's Vibe list with the same Vibe picked.
# Saves tools/shots/solo-<id>-portrait.png (and landscape for Tom).
# Usage (repo root):  python3 tools/solo_test.py     (env CHROMIUM = chromium binary, optional; IDS=tom,grace to limit; VIBES=all for every Vibe, default the first)
import threading, http.server, socketserver, functools, os, sys
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SHOTS=os.path.join(ROOT,'tools','shots'); os.makedirs(SHOTS,exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class Srv(socketserver.ThreadingTCPServer): daemon_threads=True; allow_reuse_address=True
srv=Srv(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); threading.Thread(target=srv.serve_forever,daemon=True).start(); port=srv.server_address[1]
fails=[]
def need(c,msg):
    if not c: fails.append(msg); print('FAIL',msg)
STATE="""()=>({act:B3.active,ui:B3.ui,state:battle.state,actor:B3.actor&&B3.actor.id,party:B3.F.party.map(u=>[u.id,u.hp,u.maxHp,u.pep,u.vibe,u.pocket,u.skills.length]),
  foes:B3.F.foes.map(f=>[f.id,f.hp,f.maxHp]),solo:!!B3.cfg.solo,turns:B3.F.turnLog.length,over:B3.F.over,deck:B3.deck.map(e=>[e.id,e.can.ok,e.cost])})"""
def wait_turn(pg,ms=90000):
    pg.wait_for_function("()=>B3.active&&battle.state==='command'&&B3.ui==='deck'&&!!B3.actor",timeout=ms)
kw={}
if os.environ.get('CHROMIUM'): kw['executable_path']=os.environ['CHROMIUM']
with sync_playwright() as pw:
    br=pw.chromium.launch(**kw)
    pg=br.new_page(viewport={'width':430,'height':860}); errs=[]
    pg.on('pageerror',lambda e: errs.append('page error: '+str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html?go=solo'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3LabSolo&&typeof splash==='object'&&splash.mode==='solo'",timeout=180000); pg.wait_for_timeout(800)
    cast=pg.evaluate("()=>b3SoloCast()"); names=pg.evaluate("()=>splash.list.map(c=>c.name)"); print('Solo fighters:',names)
    need(len(cast)>=10 and names[-1]=='BACK' and len(names)==len(cast)+1,f'?go=solo opens the fighter list, one row per fighter with a Battle 3 kit: {names}')
    pg.screenshot(path=os.path.join(SHOTS,'solo-picker.png'))
    want=[x for x in os.environ.get('IDS','').split(',') if x] or cast
    for k,id in enumerate(cast):
        if id not in want: continue
        pg.evaluate("(i)=>{ const el=document.getElementById('splash'); el.hidden=false; el.classList.remove('out'); splash.active=true; splashSetMode('solo'); splashPick(i); }",k); pg.wait_for_timeout(300)
        vibes=pg.evaluate("(id)=>B3_CAST[id].vibes",id); rows=pg.evaluate("()=>splash.list.map(c=>c.name)")
        need(pg.evaluate("()=>splash.mode")=='soloVibe' and len(rows)==len(vibes)+1,f'{id}: the fighter row opens the Vibe list: {rows}')
        picks=range(len(vibes)) if os.environ.get('VIBES')=='all' else [0]
        for vi in picks:
            pg.evaluate("(i)=>{ B7.speed=2; splashPick(i); }",vi)
            wait_turn(pg); pg.wait_for_timeout(400)
            s=pg.evaluate(STATE); u=s['party'][0]
            need(s['solo'] and len(s['party'])==1 and u[0]==id and [f[0] for f in s['foes']]==['bigone'],f'{id}/{vibes[vi]}: alone against The Big One on Battle 3 ({s["party"]}, {s["foes"]})')
            nxt=vibes[(vi+1)%len(vibes)]
            need(u[4]==vibes[vi] and u[5]==nxt,f'{id}/{vibes[vi]}: Primary {vibes[vi]} and Secondary {nxt} ({u[4]}, {u[5]})')
            allsk=pg.evaluate("([a,b])=>[...new Set([...B3_VIBES[a].skills,...B3_VIBES[b].skills])].filter(x=>B3_SKILLS[x]&&B3_SKILLS[x].built!==false)",[vibes[vi],nxt])
            deck=[e[0] for e in s['deck']]
            need(all(x in deck for x in allsk),f'{id}/{vibes[vi]}: every Skill of both Vibes is in the deck (missing {[x for x in allsk if x not in deck]})')
            hp0=u[1]; used=0
            if vi==0 and k==0: pg.screenshot(path=os.path.join(SHOTS,f'solo-{id}-portrait.png'))
            for mv in [e[0] for e in s['deck'] if not e[0].startswith('ruckus:')]:
                wait_turn(pg); st=pg.evaluate(STATE)
                need(st['party'][0][3]==pg.evaluate("()=>B3_RULES.pep.max"),f'{id}: Pep is full at the start of the turn ({st["party"][0][3]})')
                ok=pg.evaluate("(mv)=>{ const e=B3.deck.find(x=>x.id===mv); if(!e||!e.can.ok) return 'skip:'+(e?e.can.why:'not in deck'); const o=b3AimOpts(e)[0]||e.opts[0]; return b3Commit(mv,o?o.key:null)?'ok':'refused'; }",mv)
                if ok=='ok': used+=1
                elif not ok.startswith('skip'): need(False,f'{id}: {mv} was refused')
            wait_turn(pg); st=pg.evaluate(STATE)
            need(used>=2,f'{id}/{vibes[vi]}: at least two moves played ({used})')
            need(st['turns']>used,f'{id}/{vibes[vi]}: The Big One took turns too ({st["turns"]} turns logged)')
            need(st['party'][0][1]==hp0 and st['party'][0][1]==st['party'][0][2],f'{id}/{vibes[vi]}: nobody lost HP ({st["party"][0][1]}/{st["party"][0][2]})')
            need(st['foes'][0][1]>=1 and not st['over'],f'{id}/{vibes[vi]}: The Big One is still standing and the fight goes on ({st["foes"]}, over {st["over"]})')
            if k==0 and vi==0:
                pg.evaluate("()=>window.__LE.toggleLayout()"); pg.wait_for_timeout(900); pg.screenshot(path=os.path.join(SHOTS,f'solo-{id}-landscape.png'))
                pg.evaluate("()=>window.__LE.toggleLayout()"); pg.wait_for_timeout(500)
            pg.click('#b3-exit'); pg.wait_for_function("()=>!B3.active&&splash.active",timeout=20000); pg.wait_for_timeout(300)
            back=pg.evaluate("()=>({mode:splash.mode,sel:splash.sel,who:splash.soloWho})")
            need(back=={'mode':'soloVibe','sel':vi,'who':id},f'{id}/{vibes[vi]}: EXIT comes back to the Vibe list on the same Vibe ({back})')
            print(id,vibes[vi],'moves',used,'turns',st['turns'],'hp',st['party'][0][1],'foe',st['foes'][0][1])
    need(not errs,f'no page errors {errs[:3]}')
    br.close()
print('FAILS:',fails)
raise SystemExit(1 if fails else 0)
