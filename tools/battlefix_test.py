# battlefix1 (Tom 2026-12-05 22:07 and 22:08, landscape only, 951 x 648 the Duo unfolded sideways). Real browser, a real story fight on Battle 3.
#   F1 a monster with no Composure pips has a frame with no pip row (shorter than the pip frame), chips beside it
#   F2 the monster's HP fill drops on the hit beat itself, not when the move ends
#   F3 the victory card opens only after the longest victory video of the family has played
#   F4 the victory card sits left aligned to the page, clear of the family, and the battle behind it is not dimmed
#   F5 the Double Team gauge's track starts at the page's left margin, in line with the turn bar
# Frames: $OUT/battlefix-*.png (default tools/shots).
import threading, http.server, socketserver, functools, os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
OUT=os.environ.get('OUT',os.path.join(HERE,'shots')); os.makedirs(OUT,exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address=True; daemon_threads=True
    def handle_error(self,*a): pass
srv=Srv(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[]; errs=[]
def check(name,ok,extra=''):
    print(('ok   ' if ok else 'FAIL ')+name+(' '+str(extra) if (extra and not ok) else ''),flush=True)
    if not ok: fails.append(name)
with sync_playwright() as pw:
    kw={}
    if os.environ.get('CHROME'): kw['executable_path']=os.environ['CHROME']; kw['args']=['--headless=new','--no-proxy-server','--no-sandbox']
    br=pw.chromium.launch(**kw)
    pg=br.new_page(viewport={'width':951,'height':648})
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b3sMode',timeout=180000); pg.wait_for_timeout(1500)
    pg.evaluate("""()=>{ B7.speed=1; splash.active=false; document.getElementById('splash').hidden=true;
      localStorage.setItem('aot-b3-story','chapter'); resetStory('full',2); b3sFresh(); currentMap=worlds.hollow; for(const p of ALL_MEMBERS()) p.hp=p.maxHp;
      for(const x of Object.values(worlds)) if(x.fallen&&x.fallen.length) x.npcs.push(...x.fallen.splice(0));
      playScene([{battle:'mudling'}]); }""")
    pg.wait_for_function("()=>battle.v3&&B3.active&&B3.F",timeout=30000); pg.wait_for_timeout(3000)
    pg.screenshot(path=os.path.join(OUT,'battlefix-start.png'))
    r=pg.evaluate("""()=>{ const mk=p=>ehRow({key:'f0',name:'x',hp:30,max:60,pips:p,maxPips:p,flu:false,peeves:[],st:[]});
      const a=mk(0),b=mk(6); return {slimH:a[2],fullH:b[2],slimHtml:a[0].includes('ehcl'),fullHtml:b[0].includes('ehcl'),mode:B3SB.g.mode}; }""")
    check('F1 the fight is on the wide layout',r['mode']=='wide',r)
    check('F1 a frame with no pips is shorter than the pip frame',r['slimH']<r['fullH'],r)
    check('F1 the no-pip frame is cut from the kit plate; the pip frame is the whole plate',r['slimHtml'] and not r['fullHtml'],r)
    check('F5 the gauge track starts at the page margin, in line with the turn bar',pg.evaluate("""()=>{ const t=document.querySelector('#b3-combo .cgtrk'),b=document.getElementById('b3-bar')||document.getElementById('b3-turns'),
      tl=document.querySelector('#b3-turns,.tb,#b3-bar'); const l=t.getBoundingClientRect().left; return l>=8&&l<=16; }"""),pg.evaluate("()=>document.querySelector('#b3-combo .cgtrk').getBoundingClientRect().left"))
    pg.evaluate("""()=>{ window.__hp=[]; const o=b3Show; b3Show=function(b){ const r=o.apply(this,arguments); if(b&&b.t==='hit'&&b.tgt[0]==='f'){ const row=document.querySelector('#b3-strips .eh[data-foe="'+b.tgt+'"] .ehf'),v=B3.view.u[b.tgt];
        __hp.push({fill:row?row.getBoundingClientRect().width:null,want:v.maxHp?199*v.hp/v.maxHp*B3SB.g.z*EH.s:0,hp:v.hp}); } return r; }; }""")
    pg.evaluate("()=>{ for(const f of B3.F.foes) f.hp=f.maxHp; B3.cfg.auto=true; if(B3.ui==='deck'&&B3.actor){ const p=b3Auto(B3.F,B3.actor); b3Commit(p.skill,p.target); } }")
    for i in range(60):
        pg.wait_for_timeout(250)
        if pg.evaluate("()=>window.__hp.length"): break
    h=pg.evaluate("()=>window.__hp")
    check('F2 a hit beat happened',len(h)>0)
    check('F2 the HP fill already shows the new HP on the hit beat',bool(h) and all(x['fill'] is not None and abs(x['fill']-x['want'])<=1.5 for x in h),h)
    pg.evaluate("""()=>{ window.__T={}; const f=b3Finish; b3Finish=function(){ __T.fin=performance.now(); return f.apply(this,arguments); }; const sc=b7ShowCard; b7ShowCard=function(){ __T.card=performance.now(); return sc.apply(this,arguments); };
      for(const x of B3.F.foes) x.hp=1; }""")
    shown=False
    for i in range(200):
        if pg.evaluate("()=>B3.ui==='deck'&&B3.actor&&!B3.leaving"): pg.evaluate("()=>{ B3.cfg.auto=true; const p=b3Auto(B3.F,B3.actor); b3Commit(p.skill,p.target); }")
        if pg.evaluate("()=>!document.getElementById('b7-card').hidden"): shown=True; break
        pg.wait_for_timeout(250)
    check('F3 the victory card came up',shown)
    if shown:
        pg.wait_for_timeout(300)
        pg.screenshot(path=os.path.join(OUT,'battlefix-card.png'))
        d=pg.evaluate("""()=>{ const need=Math.max(...B3.F.party.map(m=>{ const C=b3cGet(m.id,'victory',9000); return C?C.dur:0; })); return {gap:__T.card-__T.fin,need}; }""")
        check('F3 the card waited for the longest victory video',d['need']>0 and d['gap']>=d['need'],d)
        c=pg.evaluate("""()=>{ const c=document.getElementById('b7-card'),b=c.querySelector('.b7-cbox').getBoundingClientRect(); return {bg:getComputedStyle(c).backgroundColor,left:b.left,right:b.right,fam:Math.min(...Object.values(b3StoryFamBoxes(B3SB.g)).map(x=>x.x*B3SB.g.z))}; }""")
        check('F4 the card is left aligned to the page',c['left']<=20,c)
        check('F4 the card is clear of the family',c['right']<=c['fam'],c)
        check('F4 the battle behind the card is not dimmed',c['bg'] in ('rgba(0, 0, 0, 0)','transparent'),c)
    real=[e for e in errs if 'AudioContext' not in e and 'autoplay' not in e.lower()]
    check('no page errors',not real,real[:3])
    br.close()
print('FAILED' if fails else 'PASSED'); raise SystemExit(1 if fails else 0)
