# Battle Lab SOLO test (labsolo1): Solo runs on Battle 3 (the battle with the videos), not on battle 2.
# For every fighter Solo offers: pick the fighter, then each Vibe from the splash lists; the fight starts with that member and a stand-in
# (Tom, or Grace for Tom; labsolo2) against The Big One, the picked Vibe is the Primary and the next one the Secondary, both mastered, so
# every Skill of both is in the deck. Then EVERY move in the deck must be usable and is used once (labsolo2: no "Nobody to use that on");
# Pep is full at every turn, the stand-in never takes a turn, the monster's turns land, nobody in the family loses HP, The Big One never
# goes below 1 HP, and EXIT comes back to that fighter's Vibe list with the same Vibe picked.
# Saves tools/shots/solo-<id>-portrait.png (and landscape for Tom).
# Usage (repo root):  python3 tools/solo_test.py     (env CHROMIUM = chromium binary, optional; IDS=tom,grace to limit; VIBES=first for only the first Vibe, default every Vibe)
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
        picks=[0] if os.environ.get('VIBES')=='first' else range(len(vibes))
        for vi in picks:
            pg.evaluate("(i)=>{ B7.speed=2; splashPick(i); }",vi)
            wait_turn(pg); pg.wait_for_timeout(400)
            s=pg.evaluate(STATE); u=s['party'][0]
            mate=pg.evaluate("(id)=>b3SoloPartner(id)",id)
            need(s['solo'] and [p[0] for p in s['party']]==[id,mate] and pg.evaluate("()=>!B3.F.party[0].standIn&&B3.F.party[1].standIn") and [f[0] for f in s['foes']]==['bigone'],f'{id}/{vibes[vi]}: {id} with the stand-in {mate} against The Big One on Battle 3 ({s["party"]}, {s["foes"]})')
            nxt=vibes[(vi+1)%len(vibes)]
            need(u[4]==vibes[vi] and u[5]==nxt,f'{id}/{vibes[vi]}: Primary {vibes[vi]} and Secondary {nxt} ({u[4]}, {u[5]})')
            allsk=pg.evaluate("([a,b])=>[...new Set([...B3_VIBES[a].skills,...B3_VIBES[b].skills])].filter(x=>B3_SKILLS[x]&&B3_SKILLS[x].built!==false)",[vibes[vi],nxt])
            deck=[e[0] for e in s['deck']]
            need(all(x in deck for x in allsk),f'{id}/{vibes[vi]}: every Skill of both Vibes is in the deck (missing {[x for x in allsk if x not in deck]})')
            hp0=u[1]; used=0
            if vi==0 and k==0: pg.screenshot(path=os.path.join(SHOTS,f'solo-{id}-portrait.png'))
            for mv in [e[0] for e in s['deck'] if not e[0].startswith('ruckus:')]:
                wait_turn(pg)
                for _ in range(3):   # a free action (Grace's Colossal Dumpling for the stand-in, Amy's Burpee Blitz for herself) opens its own deck first: take its first Skill
                    if pg.evaluate("(id)=>B3.actor&&B3.actor.id===id&&!B3.F.grant",id): break
                    pg.evaluate("()=>{ const e=B3.deck.find(x=>x.can.ok); if(e){ const o=b3AimOpts(e)[0]||e.opts[0]; b3Commit(e.id,o?o.key:null); } }"); wait_turn(pg)
                st=pg.evaluate(STATE)
                need(st['party'][0][3]==pg.evaluate("()=>B3_RULES.pep.max"),f'{id}: Pep is full at the start of the turn ({st["party"][0][3]})')
                ok=pg.evaluate("(mv)=>{ const e=B3.deck.find(x=>x.id===mv); if(!e||!e.can.ok) return 'blocked:'+(e?e.can.why:'not in deck'); const o=b3AimOpts(e)[0]||e.opts[0]; return b3Commit(mv,o?o.key:null)?'ok':'refused'; }",mv)
                if ok=='ok': used+=1
                else: need(False,f'{id}/{vibes[vi]}: {mv} could not be used ({ok})')
            wait_turn(pg); st=pg.evaluate(STATE)
            need(used>=2,f'{id}/{vibes[vi]}: at least two moves played ({used})')
            need(st['turns']>used,f'{id}/{vibes[vi]}: The Big One took turns too ({st["turns"]} turns logged)')
            need(pg.evaluate("()=>!B3.F.turnLog.includes(B3.F.party[1].key)"),f'{id}/{vibes[vi]}: the stand-in never took a turn')
            need(all(p[1]==p[2] for p in st['party']) and st['party'][0][1]==hp0,f'{id}/{vibes[vi]}: nobody lost HP ({st["party"]})')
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
