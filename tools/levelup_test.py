# Level-up sequence on the victory card test (levelup1, engine/feel.js b7ShowCard, engine/b3-ui.js b3WinWait, engine/music-clips.js, engine/b3-play.js b3LvBegin). Real browser, 951 x 648
# (the iPhone Duo unfolded sideways, Tom 12-05 11:36), Battle 3 story fights against the Mudling.
# Tom 12-05 22:39: the party does its victory animation while the victory music plays; once both are complete the victory card shows the XP; each character who levels up performs a level up animation while their
# level up music plays; one at a time, back to back, top of party to bottom.
# Fights played (frames in $OUT/levelup-*.png, default tools/shots):
#   three     sound on, three members level up; the first two have a level-up video (a stand-in: their own real levelup video), the third has none
#   novideo   sound on, three members level up, nobody has a level-up video (idle loop, glow and jingle for each)
#   soundoff  sound off, three members level up; the first has a video, the others none (the video alone, then the glow alone)
#   skip      sound on, a tap in the middle of the first turn skips to the finished card and stops the jingle
# and a made-up card with a member who gains two levels (one chime, one turn, Lv steps through both).
import threading, http.server, socketserver, functools, os, json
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

SAMPLER="""()=>{ window.__L={log:[],chimes:[],cardAt:null,jl:null,jt:null,k:'',sawJingle:false,stops:0};
  const o=sfx.levelChime; sfx.levelChime=function(){ __L.chimes.push(performance.now()); return o.apply(this,arguments); };
  const st=mcLevelStop; mcLevelStop=function(){ if(MC.lvSrc) __L.stops++; return st.apply(this,arguments); };
  setInterval(()=>{ const c=document.getElementById('b7-card'),vis=!!c&&!c.hidden,rows=vis?[...c.querySelectorAll('.b7-row')]:[];
    const now=rows.map((r,i)=>r.classList.contains('lvnow')?i:-1).filter(i=>i>=0);
    const L=B3P.lv,o={t:performance.now(),vis,now,n:now.length,lv:rows.map(r=>r.querySelector('.b7-lv').textContent),id:L?L.id:null,key:L?L.key:null,clip:!!(L&&L.at!=null),
      ups:rows.map(r=>!r.querySelector('.b7-up').hidden),song:mcLevelLeft()};
    const k=JSON.stringify([o.vis,o.now,o.lv,o.id,o.ups,o.clip]); if(k!==__L.k){ __L.k=k; __L.log.push(o); }
    if(typeof B3!=='undefined'&&B3.active&&B3.F&&B3.F.over==='win'&&MC.jingle&&!MC.jingle.move) __L.sawJingle=true;
    if(now.length===1&&__L.jt==null) __L.jt=mcJingleLeft();
    if(vis&&__L.cardAt==null){ __L.cardAt=performance.now(); __L.jl=mcJingleLeft(); } },30); }"""

def start(br,tag,sound_on,videos):
    pg=br.new_page(viewport={'width':951,'height':648})
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b3sMode',timeout=180000); pg.wait_for_timeout(1500)
    pg.mouse.click(5,5)   # unlocks audio (engine/audio.js unlockAudio)
    pg.evaluate("""([snd])=>{ B7.speed=1; splash.active=false; document.getElementById('splash').hidden=true;
      localStorage.setItem('aot-b3-story','chapter'); resetStory('full',2); b3sFresh(); currentMap=worlds.hollow; for(const p of ALL_MEMBERS()) p.hp=p.maxHp;
      for(const x of Object.values(worlds)) if(x.fallen&&x.fallen.length) x.npcs.push(...x.fallen.splice(0));
      window.__m=findMonster('mudling'); MONSTERS.mudling.drop=null; b6BattleXp=()=>60;
      sound.enabled=snd; music.on=snd; if(snd) { mcLoad('levelup'); mcLoad('victory'); } }""",[sound_on])
    if sound_on: pg.wait_for_function("()=>!!mcBuf('levelup')&&!!mcBuf('victory')&&sound.ctx&&sound.ctx.state==='running'",timeout=60000)
    pg.evaluate("()=>playScene([{battle:'mudling'}])")
    pg.wait_for_function("()=>battle.v3&&B3.active&&B3.F",timeout=30000); pg.wait_for_timeout(2500)
    info=pg.evaluate("""([videos])=>{ const ids=B3.F.party.map(p=>p.id),lv=ids.slice(0,3);
      for(const m of ALL_MEMBERS()) b6SetTotal(m,lv.includes(m.id)?60:0);   // 60 + the fight's 60 XP is a level; 0 + 60 is not
      // levelupswap1: every person has a real levelup video now; this test hides it for the ones that should have none (the idle loop and the glow)
      const with_=[]; for(let i=0;i<lv.length;i++) { if(i<videos&&b3cOf(lv[i],'levelup')) with_.push(lv[i]); else msSet('body:'+lv[i]+':levelup',{}); }
      for(const f of B3.F.foes) f.hp=1; B3.cfg.auto=true; if(B3.ui==='deck'&&B3.actor){ const p=b3Auto(B3.F,B3.actor); b3Commit(p.skill,p.target); }
      return {party:ids,levellers:lv,videos:with_,jingle:MC_TRACKS.levelup[1]}; }""",[videos])
    pg.evaluate(SAMPLER)
    return pg,info

def wait_card(pg):
    for i in range(150):
        if pg.evaluate("()=>!document.getElementById('b7-card').hidden"): return True
        if pg.evaluate("()=>B3.ui==='done'"): pg.evaluate("()=>b3Pick(0)")
        pg.wait_for_timeout(500)
    return False

def turns(log):
    """[(row index, start ms, end ms, id)] from the sampler log: a turn is a stretch with one row lit."""
    out=[]; cur=None
    for e in log:
        n=e['now'][0] if e['n']==1 else None
        if cur and (n!=cur[0]): out.append((cur[0],cur[1],e['t'],cur[3])); cur=None
        if n is not None and not cur: cur=(n,e['t'],None,e['id'])
    return out

def play(br,tag,sound_on,videos,shots=True):
    pg,info=start(br,tag,sound_on,videos)
    check(tag+': the fight won and the victory card came up',wait_card(pg))
    if not pg.evaluate("()=>!document.getElementById('b7-card').hidden"): pg.screenshot(path=os.path.join(OUT,f'levelup-{tag}-nocard.png')); pg.close(); return None
    mem=pg.evaluate("()=>B3S.card.members.map(m=>({id:m.id,ups:m.ups,lvl0:m.lvl0,lvl1:m.lvl1}))")
    want=[i for i,m in enumerate(mem) if m['ups']]
    check(tag+': three members level up (the others do not)',len(want)==3,mem)
    pg.screenshot(path=os.path.join(OUT,f'levelup-{tag}-0card.png'))
    seen=set()
    for i in range(400):
        c=pg.evaluate("()=>{ const c=document.getElementById('b7-card'); if(!c||c.hidden) return {closed:true}; const r=[...c.querySelectorAll('.b7-row')].findIndex(r=>r.classList.contains('lvnow')); return {row:r}; }")
        if c.get('closed'): break
        r=c.get('row',-1)
        if r>=0 and r not in seen:
            seen.add(r); pg.wait_for_timeout(1000)
            if shots: pg.screenshot(path=os.path.join(OUT,f'levelup-{tag}-turn{len(seen)}.png'))
        if len(seen)==len(want) and r<0: break
        pg.wait_for_timeout(100)
    pg.wait_for_timeout(600)
    if shots: pg.screenshot(path=os.path.join(OUT,f'levelup-{tag}-9done.png'))
    L=pg.evaluate("()=>window.__L"); T=turns(L['log'])
    return pg,info,mem,want,L,T

def common(tag,info,mem,want,L,T,sound_on):
    check(tag+': each person who levelled takes one turn, top of the party to the bottom',[t[0] for t in T]==want,([t[0] for t in T],want))
    check(tag+': the person on the battle screen is the person whose row is lit',all(t[3]==mem[t[0]]['id'] for t in T),[(t[0],t[3]) for t in T])
    check(tag+': never two rows lit at once',all(e['n']<=1 for e in L['log']))
    check(tag+': one chime for each person who levelled, not one for the card',len(L['chimes'])==len(want),len(L['chimes']))
    check(tag+': each chime comes at the start of that person\'s turn',len(L['chimes'])==len(T) and all(abs(c-t[1])<400 for c,t in zip(L['chimes'],T)),([round(c-T[0][1]) for c in L['chimes']] if T else None))
    check(tag+': a turn starts only when the one before has ended (back to back)',all(T[i][2]<=T[i+1][1]+1 for i in range(len(T)-1)),[(t[1],t[2]) for t in T])
    vis=[e for e in L['log'] if e['vis']]
    seq_end=T[-1][2] if T else 0
    check(tag+': the card stays open through the whole sequence (no early close)',all(e['vis'] for e in L['log'] if T and T[0][1]<=e['t']<=seq_end))
    check(tag+': after the sequence everyone shows the new Lv and LEVEL UP',bool(vis) and all(vis[-1]['ups'][i] and vis[-1]['lv'][i]=='Lv '+str(mem[i]['lvl1']) for i in want),vis[-1] if vis else None)
    check(tag+': the battle screen turn ended with the sequence',all(e['id'] is None for e in L['log'] if e['t']>seq_end+50))
    return [(t[2]-t[1])/1000 for t in T]

with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=os.environ.get('CHROME') or '/usr/bin/google-chrome',args=['--headless=new','--no-proxy-server','--no-sandbox','--autoplay-policy=no-user-gesture-required'])
    # --- three: sound on, the first two have a video, the third has none
    r=play(br,'three',True,2)
    if r:
        pg,info,mem,want,L,T=r; d=common('three',info,mem,want,L,T,True); J=info['jingle']
        print('  three turn lengths',[round(x,2) for x in d],'jingle',J,'card at jingle left',L['jl'],flush=True)
        check('three: the victory jingle played (sound on)',L['sawJingle'])
        check('three: the card did not wait for the victory music (it was still playing when the card opened)',L['jl'] is not None and L['jl']>0.3,L['jl'])
        check('three: the first level-up turn started only after the victory jingle ended',L['jt'] is not None and L['jt']<=0.15,L['jt'])
        check('three: every turn lasts at least the level-up jingle',all(x>=J-0.15 for x in d),d)
        check('three: the two with a video had it on the battle screen (video started)',sum(1 for e in L['log'] if e['clip'])>=2)
        check('three: the one with no video still has a full turn (idle loop and glow)',len(d)==3 and d[2]>=J-0.15 and d[2]<=J+1.2,d)
        # a made-up card: one member gains two levels
        pg.wait_for_timeout(6500)
        two=pg.evaluate("""async()=>{ if(!document.getElementById('b7-card').hidden) b7CloseCard(true); await new Promise(r=>setTimeout(r,800));
          __L.chimes.length=0; __L.log.length=0; __L.k=''; B7.speed=1;
          const R={title:'VICTORY',line:'x',xp:150,purse:1,calm:0,drop:null,heart:null,foot:'F',members:[
            {id:'tom',name:'Tom',lvl0:3,xp0:20,lvl1:5,xp1:70,ups:2,rw:[]},{id:'grace',name:'Grace',lvl0:3,xp0:20,lvl1:4,xp1:70,ups:1,rw:[]},{id:'rose',name:'Rose',lvl0:3,xp0:20,lvl1:3,xp1:70,ups:0,rw:[]}]};
          let done=false; b7ShowCard(R,()=>{ done=true; }); await new Promise(r=>setTimeout(r,16000)); return {chimes:__L.chimes.length,log:__L.log.map(e=>({lv0:e.lv[0],now:e.now})),open:!document.getElementById('b7-card').hidden}; }""")
        steps=[e['lv0'] for e in two['log']]
        check('two levels: one chime for Tom and one for Grace (two chimes, not three)',two['chimes']==2,two['chimes'])
        check('two levels: Tom\'s Lv steps through both (Lv 3, Lv 4, Lv 5)',[s for s in steps if s in('Lv 3','Lv 4','Lv 5')][:3]==['Lv 3','Lv 4','Lv 5'] or ('Lv 4' in steps and 'Lv 5' in steps),steps)
        pg.close()
    # --- novideo
    r=play(br,'novideo',True,0)
    if r:
        pg,info,mem,want,L,T=r; d=common('novideo',info,mem,want,L,T,True); J=info['jingle']
        print('  novideo turn lengths',[round(x,2) for x in d],flush=True)
        check('novideo: each turn lasts the level-up jingle (and no longer than it plus a moment)',all(J-0.15<=x<=J+1.2 for x in d),d)
        check('novideo: the card did not wait for the victory music',L['jl'] is not None and L['jl']>0.3,L['jl'])
        check('novideo: the first level-up turn started only after the victory jingle ended',L['jt'] is not None and L['jt']<=0.15,L['jt'])
        check('novideo: nobody had a level-up video, so none started',not any(e['clip'] for e in L['log']))
        pg.close()
    # --- soundoff
    r=play(br,'soundoff',False,1)
    if r:
        pg,info,mem,want,L,T=r; d=common('soundoff',info,mem,want,L,T,False)
        print('  soundoff turn lengths',[round(x,2) for x in d],flush=True)
        check('soundoff: no wait for a victory jingle (the card was not held for music)',L['jl']==0,L['jl'])
        check('soundoff: nothing baked was played',not L['sawJingle'])
        check('soundoff: the turn with a video lasts the video, not the jingle',len(d)==3 and d[0]<info['jingle']+0.6,d)
        check('soundoff: the turns with no video and no jingle last the glow time (about 1.8 s)',len(d)==3 and all(1.6<=x<=2.6 for x in d[1:]),d)
        pg.close()
    # --- skip
    pg,info=start(br,'skip',True,2)
    check('skip: the victory card came up',wait_card(pg))
    for i in range(200):
        if pg.evaluate("()=>document.querySelector('#b7-card .b7-row.lvnow')!==null"): break
        pg.wait_for_timeout(100)
    pg.wait_for_timeout(1200)
    before=pg.evaluate("()=>({lit:document.querySelectorAll('#b7-card .b7-row.lvnow').length,song:mcLevelLeft(),lv:!!B3P.lv})")
    check('skip: the first turn is under way with its jingle playing',before['lit']==1 and before['song']>0.5 and before['lv'],before)
    pg.evaluate("()=>document.getElementById('b7-card').click()"); pg.wait_for_timeout(500)
    after=pg.evaluate("""()=>{ const rows=[...document.querySelectorAll('#b7-card .b7-row')]; return {open:!document.getElementById('b7-card').hidden,lit:document.querySelectorAll('#b7-card .b7-row.lvnow').length,
      lvs:rows.map(r=>r.querySelector('.b7-lv').textContent),ups:rows.map(r=>!r.querySelector('.b7-up').hidden),song:mcLevelLeft(),lv:!!B3P.lv,stops:__L.stops}; }""")
    pg.screenshot(path=os.path.join(OUT,'levelup-skip-finished.png'))
    mem=pg.evaluate("()=>B3S.card.members.map(m=>({lvl1:m.lvl1,ups:m.ups}))")
    check('skip: a tap skips to the finished card (card still open, everyone at their new Lv with LEVEL UP)',after['open'] and after['lit']==0 and all((after['ups'][i] and after['lvs'][i]=='Lv '+str(m['lvl1'])) for i,m in enumerate(mem) if m['ups']),after)
    check('skip: the jingle was stopped and the battle screen turn ended',after['song']==0 and not after['lv'] and after['stops']>=1,after)
    pg.evaluate("()=>document.getElementById('b7-card').click()"); pg.wait_for_timeout(600)
    check('skip: the next tap closes the card',pg.evaluate("()=>document.getElementById('b7-card').hidden"))
    pg.close()
    e=real(errs); check('no page errors',not e,e[:3])
    br.close()
print('FAILED' if fails else 'PASSED'); raise SystemExit(1 if fails else 0)
