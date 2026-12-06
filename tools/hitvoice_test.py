# Hit sound test (hitvoice1, Tom 2026-12-05: "i want the characters to make a sound when getting hit like oof or ow or hey!").
# A family member says one of their `ouch` lines (data/lines.js) when a hit lands on them in Battle 3 (b3Ouch in engine/b3-play.js).
# Real browser, a real story fight; `say` is replaced by a recorder, so nothing is heard. Run: python3 tools/hitvoice_test.py
import threading, http.server, socketserver, functools, os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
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
    br=pw.chromium.launch(args=['--headless=new','--no-proxy-server'])
    pg=br.new_page(viewport={'width':390,'height':844})
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b3sMode',timeout=180000); pg.wait_for_timeout(1500)
    # 1. every family member who can be hit has short lines, each ending in a sound the voice library lists
    r=pg.evaluate("""()=>{ const ids=['tom','grace','rose','deedee','boppy','amy','tnb','justin','olivia','nara'];
      return ids.map(i=>[i,(LINES[i]&&LINES[i].ouch)||null]); }""")
    for i,l in r: check('ouch lines for '+i,bool(l) and len(l)>=2 and all(len(x)<=8 for x in l),l)
    pg.evaluate("""()=>{ B7.speed=1; splash.active=false; document.getElementById('splash').hidden=true;
      localStorage.setItem('aot-b3-story','chapter'); resetStory('full',2); b3sFresh(); currentMap=worlds.hollow; for(const p of ALL_MEMBERS()) p.hp=p.maxHp;
      for(const x of Object.values(worlds)) if(x.fallen&&x.fallen.length) x.npcs.push(...x.fallen.splice(0));
      window.__m=findMonster('mudling'); MONSTERS.mudling.drop=null; playScene([{battle:'mudling'}]); }""")
    pg.wait_for_function("()=>battle.v3&&B3.active&&B3.F",timeout=30000); pg.wait_for_timeout(2500)
    out=pg.evaluate("""()=>{ const calls=[],real=window.say,realG=window.b3GuardShown,G=new Set(); window.say=(id,kind,d)=>{ calls.push([id,kind]); }; window.b3GuardShown=k=>G.has(k);   // nobody guards unless the test says so
      const F=B3.F,P=F.party,keys=P.map(u=>u.key),ids=P.map(u=>u.id),V=B3.view;
      const hit=(k,o)=>b3Show(Object.assign({t:'hit',tgt:k,dmg:5,hp:V.u[k]?V.u[k].hp:10,flavor:'clobber'},o||{}));
      const n=()=>calls.length,res={ids,keys};
      B3P.t=10; B3P.ouchAt=null;
      hit(keys[0]); res.first=calls.slice();
      B3P.t=10.5; hit(keys[1]); res.soonAfter=n();             // 0.5 s later, another member: held back (family gap 1.1 s)
      B3P.t=11.3; hit(keys[0]); res.sameMemberSoon=n();         // same member 1.3 s later: held back (2.5 s)
      B3P.t=11.3; hit(keys[1]); res.otherMember=n();            // another member, family gap passed: plays
      hit('f0'); res.foeHit=n();                                // a monster is hit: nothing
      B3P.t=20; hit(keys[2],{hp:0}); res.koHit=n();             // a hit that knocks out: the ko line is theirs, no ouch
      B3P.t=21; hit(keys[2],{dmg:0}); res.zero=n();             // no damage: nothing
      B3P.t=3; hit(keys[0]); res.clockBack=n();                 // the fight clock went back (new fight): plays again
      B3P.t=40; G.add('p1'); hit('p1'); res.guarding=n();       // actively guarding: no voice
      B3P.t=44; G.delete('p1'); hit('p1'); res.guardDown=n();   // guard down again: plays
      window.say=real; window.b3GuardShown=realG; res.calls=calls; return res; }""")
    print(out)
    check('first hit: that member says an ouch line',len(out['first'])==1 and out['first'][0][1]=='ouch' and out['first'][0][0]==out['ids'][0],out['first'])
    check('a second member 0.5 s later is held back',out['soonAfter']==1,out['soonAfter'])
    check('the same member 1.3 s later is held back',out['sameMemberSoon']==1,out['sameMemberSoon'])
    check('another member after the family gap plays',out['otherMember']==2,out['otherMember'])
    check('a hit on a monster says nothing',out['foeHit']==2,out['foeHit'])
    check('a knock-out hit says no ouch',out['koHit']==2,out['koHit'])
    check('a hit with no damage says nothing',out['zero']==2,out['zero'])
    check('a new fight clock plays again',out['clockBack']==3,out['clockBack'])
    check('a member who is guarding says nothing',out['guarding']==3,out['guarding'])
    check('the same member after the guard drops plays',out['guardDown']==4,out['guardDown'])
    check('no page errors',not [e for e in errs if 'AudioContext' not in e],errs)
    br.close()
print('FAILED: '+', '.join(fails) if fails else 'ALL PASSED'); raise SystemExit(1 if fails else 0)
