# Victory card item section test (winitem1, engine/feel.js b7ItemSeg). Real browser.
# Tom 2026-12-01: an item won in a fight shows as the last section of the victory card (picture, name, type, description,
# IN BATTLE, IN STORY, the drop line), not on its own ITEM GAINED banner after the fight.
# Plays a real story fight with a forced drop on Battle 3 (story battles New) and on battle 2 (Old), portrait and landscape.
# Frames: $OUT/winitem-*.png (default tools/shots).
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
def real(es): return [e for e in es if 'AudioContext' not in e and 'autoplay' not in e.lower() and 'Failed to load resource' not in e]
CARD="()=>{const c=document.getElementById('b7-card'); if(!c||c.hidden) return null; const s=c.querySelector('.b7-item');"\
     " return {text:c.innerText, item:!!s, pic:!!(s&&s.querySelector('.b7-itile .pb-pic,.b7-itile .pb-emoji')), found:/Found:/.test(c.innerText), scroll:c.querySelector('.b7-cbox').scrollHeight>c.querySelector('.b7-cbox').clientHeight+2};}"
BANNER="()=>{const w=document.getElementById('party-banner'); return !!w&&getComputedStyle(w).display!=='none'&&w.classList.contains('item')&&!w.hidden&&w.getBoundingClientRect().height>0&&(typeof partyBannerHeld==='function'&&partyBannerHeld());}"

def run(br,mode,land,tag):
    pg=br.new_page(viewport={'width':390,'height':844})
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b3sMode',timeout=180000); pg.wait_for_timeout(1500)
    pg.evaluate("""([m,land])=>{ B7.speed=1; splash.active=false; document.getElementById('splash').hidden=true; if(land) toggleLayout();
      localStorage.setItem('aot-b3-story',m); resetStory('full',2); b3sFresh(); currentMap=worlds.hollow; for(const p of ALL_MEMBERS()) p.hp=p.maxHp;
      for(const x of Object.values(worlds)) if(x.fallen&&x.fallen.length) x.npcs.push(...x.fallen.splice(0));
      window.__m=findMonster('mudling'); MONSTERS.mudling.drop={id:'cookie',chance:1,msg:'The Mudling left a cookie. It went in a pocket.'};
      window.__banners=0; const ib=itemBanner; itemBanner=function(){ window.__banners++; return ib.apply(this,arguments); };
      playScene([{battle:'mudling'}]); }""",[mode,land])
    if mode=='old':
        pg.wait_for_function("()=>B2.active",timeout=30000); pg.wait_for_timeout(1500)
        pg.evaluate("()=>{ for(const f of B2.foes) f.hp=1; }")
        pg.evaluate("()=>{ if(!B7.auto) b7ToggleAuto(); }")
    else:
        pg.wait_for_function("()=>battle.v3&&B3.active&&B3.F",timeout=30000); pg.wait_for_timeout(2500)
        pg.evaluate("()=>{ for(const f of B3.F.foes) f.hp=1; B3.cfg.auto=true; if(B3.ui==='deck'&&B3.actor){ const p=b3Auto(B3.F,B3.actor); b3Commit(p.skill,p.target); } }")
    shown=False
    for i in range(120):
        if pg.evaluate("()=>!document.getElementById('b7-card').hidden"): shown=True; break
        if mode!='old' and pg.evaluate("()=>B3.ui==='done'"): pg.evaluate("()=>b3Pick(0)")
        pg.wait_for_timeout(1000)
    check(tag+': the victory card came up',shown)
    if not shown: pg.screenshot(path=os.path.join(OUT,f'winitem-{tag}-nocard.png')); pg.close(); return
    pg.wait_for_timeout(1200)
    c=pg.evaluate(CARD)
    pg.screenshot(path=os.path.join(OUT,f'winitem-{tag}.png'))
    t=c['text'] if c else ''
    check(tag+': the card keeps XP and coins',all(x in t for x in('XP','Pocket Coins')),t[:200])
    check(tag+': the card has the ITEM GAINED section with the picture',c and c['item'] and c['pic'] and 'ITEM GAINED' in t,c)
    check(tag+': the section has name, type, description, IN BATTLE, IN STORY and the drop line',all(x in t for x in("Deedee's Cookie",'IN BATTLE','IN STORY','left a cookie')),t)
    check(tag+': the old Found: line is gone',c and not c['found'])
    check(tag+': the whole card fits without scrolling (the item can be read without a tap)',c and not c['scroll'])
    check(tag+': no ITEM GAINED banner was asked for',pg.evaluate("()=>window.__banners")==0)
    pg.wait_for_timeout(7500)
    check(tag+': the card holds until tapped (no auto close with an item)',pg.evaluate("()=>!document.getElementById('b7-card').hidden"))
    pg.evaluate("()=>b7CloseCard(true)"); pg.wait_for_timeout(2500)
    check(tag+': after the card, no banner shows and the item is in the bag',not pg.evaluate(BANNER) and pg.evaluate("()=>bag.includes('cookie')"))
    pg.close()

with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=os.environ.get('CHROME') or '/usr/bin/google-chrome',args=['--headless=new','--no-proxy-server','--no-sandbox'])
    for mode in ('chapter','old'):
        for name in ('portrait','landscape'):
            run(br,mode,name=='landscape',('new' if mode=='chapter' else 'old')+'-'+name)
    e=real(errs); check('no page errors',not e,e[:3])
    br.close()
print('FAILED' if fails else 'PASSED'); raise SystemExit(1 if fails else 0)
