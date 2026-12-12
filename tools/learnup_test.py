# Victory card learn lines test (learnup1: b3Learned, b3LearnText in engine/b3-progress.js, b7ShowCard in engine/feel.js). Real browser.
# Tom 2026-12-02: a move opened by a Vibe Rank up is announced on the victory card, JRPG style.
# Plays a real Battle 3 story fight with Grace's Main Vibe and a bench member's Main Vibe one point short of Rank 2, portrait and landscape,
# and a fight with no Rank up. Frames: $OUT/learnup-*.png (default tools/shots).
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

def run(br,land,near,tag):
    pg=br.new_page(viewport={'width':390,'height':844})
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b3sMode',timeout=180000); pg.wait_for_timeout(1500)
    want=pg.evaluate("""([land,near])=>{ B7.speed=1; splash.active=false; document.getElementById('splash').hidden=true; if(land) toggleLayout();
      localStorage.setItem('aot-b3-story','chapter'); resetStory('full',2); b3sFresh(); currentMap=worlds.hollow; for(const p of ALL_MEMBERS()) p.hp=p.maxHp;
      for(const x of Object.values(worlds)) if(x.fallen&&x.fallen.length) x.npcs.push(...x.fallen.splice(0));
      window.__m=findMonster('mudling'); MONSTERS.mudling.drop=null;
      const out={};
      // Grace (in the fight) and a member with a kit on the bench: Main Vibe one point short of Rank 2 (rankVp[1]).
      const bench=ALL_MEMBERS().find(m=>!['tom','grace','rose'].includes(m.id)&&b3MemberLoadout(m,true));
      for(const m of [memberById('grace'),bench].filter(Boolean)) { const L=b3MemberLoadout(m,true);
        for(const v in L.vp) L.vp[v]=0;
        if(near) { L.vp[L.main]=B3_RULES.rankVp[1]-1; const V=B3_VIBES[L.main]; const id2=V.skills.slice(0,4).find((id,i)=>b3SkillRank(B3_SKILLS[id],B3_RULES.skillSlots[i])===2); out[m.id]={name:m.name,skill:B3_SKILLS[id2]?B3_SKILLS[id2].name:null}; } }
      out.bench=bench?bench.id:null;
      playScene([{battle:'mudling'}]); return out; }""",[land,near])
    pg.wait_for_function("()=>battle.v3&&B3.active&&B3.F",timeout=30000); pg.wait_for_timeout(2500)
    pg.evaluate("()=>{ for(const f of B3.F.foes) f.hp=1; B3.cfg.auto=true; if(B3.ui==='deck'&&B3.actor){ const p=b3Auto(B3.F,B3.actor); b3Commit(p.skill,p.target); } }")
    shown=False
    for i in range(120):
        if pg.evaluate("()=>!document.getElementById('b7-card').hidden"): shown=True; break
        if pg.evaluate("()=>B3.ui==='done'"): pg.evaluate("()=>b3Pick(0)")
        pg.wait_for_timeout(1000)
    check(tag+': the victory card came up',shown)
    if not shown: pg.screenshot(path=os.path.join(OUT,f'learnup-{tag}-nocard.png')); pg.close(); return
    pg.wait_for_timeout(4500)
    c=pg.evaluate("""()=>{ const c=document.getElementById('b7-card'),b=c.querySelector('.b7-cbox');
      return {text:c.innerText, learn:[...c.querySelectorAll('.b7-learn')].map(e=>({t:e.innerText,shown:!e.hidden,bench:e.classList.contains('bench')})), scroll:b.scrollHeight>b.clientHeight+2}; }""")
    pg.screenshot(path=os.path.join(OUT,f'learnup-{tag}.png'))
    if near:
        g=want.get('grace')
        check(tag+': Grace has a RANK UP and a learned line for her new Skill',g and g['skill'] and 'RANK UP' in c['text'] and any(('Learned '+g['skill']+'!') in x['t'] and x['shown'] and not x['bench'] for x in c['learn']),(g,c['learn']))
        b=want.get(want['bench']) if want['bench'] else None
        check(tag+': the bench member is announced under the rows',(not b) or any(x['bench'] and x['shown'] and (b['name']+' learned') in x['t'] for x in c['learn']),(b,c['learn']))
        check(tag+': no line names a Skill that is not written yet',all('undefined' not in x['t'] and 'null' not in x['t'] for x in c['learn']))
        check(tag+': the card fits without scrolling',not c['scroll'])
        pg.wait_for_timeout(5000)
        check(tag+': the card holds until tapped',pg.evaluate("()=>!document.getElementById('b7-card').hidden"))
    else:
        check(tag+': no Rank up, no learned lines',not c['learn'],c['learn'])
        pg.wait_for_timeout(4000)
        check(tag+': with nothing to read the card closes by itself',pg.evaluate("()=>document.getElementById('b7-card').hidden"))
    pg.close()

with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=os.environ.get('CHROME') or '/usr/bin/google-chrome',args=['--headless=new','--no-proxy-server','--no-sandbox'])
    run(br,False,True,'portrait'); run(br,True,True,'landscape'); run(br,False,False,'norank')
    e=real(errs); check('no page errors',not e,e[:3])
    br.close()
print('FAILED' if fails else 'PASSED'); raise SystemExit(1 if fails else 0)
