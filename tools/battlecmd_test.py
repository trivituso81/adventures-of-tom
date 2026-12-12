# tools/battlecmd_test.py: the battle command menu (battlecmd1, Tom 2026-12-02; claude/battlecmd-plan.md).
# Plays Battle Lab fights and checks, in the real game:
#   C1  a turn opens on the five ribbons (Moves, Double Team, Items, Guard, Escape) with "<Name>'s turn!", nothing highlighted, no move row shown
#   C2  Double Team is greyed with "Needs 50%" below 50%, opens the Double Team list at 50% or more; a Double Team bar mark opens it too
#   C3  Moves opens the move list (no Combo or item rows in it), Back and Esc return to the ribbons
#   C4  Items lists the Lab bag by kind with counts; a heal on a hurt member heals that many HP, takes one from the bag and ends the turn
#   C5  an item that would do nothing is greyed with the reason (everyone full: Heal; nobody knocked out: Revive)
#   C6  Guard puts Guard Stance on the member, gives 1 Pep and ends the turn
#   C7  Escape opens Run away?; Keep Fighting goes back; Escape ends the fight as 'flee'; a boss fight greys Escape
#   C8  keys: Down then Enter opens Moves; Esc goes back; the digit 3 opens Items
#   C9  a free Skill's turn opens straight on its list, with no Back tag
#   C10 nothing on the ribbons is cut, under 12.5 px or under 44 px tall, at 852 x 393 and 393 x 852
# oldlist1 (Tom 12-11): the ribbons and the storybook list exist only on short and upright screens (a wide screen has the radial menu, tools/radial_test.py),
# so C1 to C9 play at 852 x 393 (the iPhone held sideways).
# Screens: tools/shots/battlecmd-<size>.png (ribbons, Items, Run away? side by side). Env: CHROMIUM (optional).
import threading, http.server, socketserver, functools, os, sys, io
from playwright.sync_api import sync_playwright
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
OUT=os.environ.get('OUT',os.path.join(HERE,'shots')); os.makedirs(OUT,exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address=True; daemon_threads=True
    def handle_error(self,*a): pass
srv=Srv(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[]
def check(name,ok,info=''):
    print(('  ok   ' if ok else '  FAIL ')+name+('' if ok else '  '+str(info)[:300]))
    if not ok: fails.append(name)
def shot(pg): return Image.open(io.BytesIO(pg.screenshot())).convert('RGB')
def wait_turn(pg,t=60000): pg.wait_for_function("()=>window.__LE.battle.state==='command'&&B3.actor&&B3.ui==='deck'||B3.ui==='done'",timeout=t)
def open_fight(pg,i):
    pg.evaluate("()=>{ if(B3.active) { B3.cfg.onEnd=null; b3End('lose'); } }")   # (no Lab list behind the next fight)
    pg.evaluate(f"()=>window.__LE.b3Lab({i})"); wait_turn(pg); pg.wait_for_timeout(2600)
def ev(pg,js,arg=None): return pg.evaluate(js,arg) if arg is not None else pg.evaluate(js)
def key(pg,code):   # the key goes through the game's own window listener (engine/draw.js), as a press does
    pg.evaluate("(c)=>window.dispatchEvent(new KeyboardEvent('keydown',{code:c,key:c}))",code); pg.wait_for_timeout(120)
def wait_next(pg,turns):
    pg.wait_for_function("(n)=>B3.ui==='done'||(battle.state==='command'&&B3.actor&&B3.ui==='deck'&&B3.F.turnLog.length>n)",arg=turns,timeout=60000)
RIB="""()=>{ const L=document.getElementById('b3-list'); const b=[...L.querySelectorAll('.cmr')];
  return {menu:B3.menu,sel:B3.sel,cmdSel:B3.cmdSel,show:L.classList.contains('show')&&L.offsetParent!==null,ttl:(L.querySelector('.ttl')||{}).textContent||'',
    rows:L.querySelectorAll('.pnl .row[data-i]').length,labels:b.map(x=>x.querySelector('b').textContent),off:b.filter(x=>x.classList.contains('off')).map(x=>x.dataset.cmd),
    why:b.map(x=>(x.querySelector('.why')||{}).textContent||''),bk:!!L.querySelector('[data-back]')}; }"""
LOOK="""()=>{ const bad=[],bat=document.getElementById('battle').getBoundingClientRect();
  for(const e of document.querySelectorAll('#b3-list .cmr,#b3-list .bk,#b3-run button')) { if(!e.offsetParent) continue; const r=e.getBoundingClientRect();
    if(r.height<43.5) bad.push('tap '+e.textContent.trim()+' '+r.height.toFixed(1));
    if(r.left<bat.left-1||r.right>bat.right+1||r.top<bat.top-1||r.bottom>bat.bottom+1) bad.push('off '+e.textContent.trim());
    for(const t of e.querySelectorAll('b,span')) { const fs=parseFloat(getComputedStyle(t).fontSize)*(r.width/e.offsetWidth||1); if(t.textContent.trim()&&fs<12.4) bad.push('small '+t.textContent.trim()+' '+fs.toFixed(1)); }
    const b=e.querySelector('b'); if(b&&b.scrollWidth>b.clientWidth+1) bad.push('cut '+b.textContent); }
  return bad; }"""
with sync_playwright() as p:
    br=p.chromium.launch(**({'executable_path':os.environ['CHROMIUM']} if os.environ.get('CHROMIUM') else {}))
    pg=br.new_page(viewport={'width':852,'height':393}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab",timeout=90000)
    print('C1 the ribbons')
    open_fight(pg,2); r=ev(pg,RIB)
    check('C1 a turn opens on the ribbons',r['menu']=='cmd' and r['show'] and r['rows']==0,r)
    check('C1 five ribbons in order',r['labels']==['Moves','Double Team','Items','Guard','Escape'],r['labels'])
    check('C1 the title names whose turn (short and upright screens show the name)',r['ttl']==ev(pg,"()=>B3.actor.name"),r['ttl'])
    check('C1 nothing highlighted',r['sel']==-1,r)
    print('C2 Combo')
    check('C2 Combo greyed below 50%',('combo' in r['off']) and 'Needs 50%' in r['why'],r)
    ev(pg,"()=>window.__LE.b3Set({ruckus:60})"); pg.wait_for_timeout(200); r=ev(pg,RIB)
    check('C2 Combo usable at 60%','combo' not in r['off'],r)
    ev(pg,"()=>b3CmdPick('combo')"); pg.wait_for_timeout(300); r=ev(pg,RIB)
    n=ev(pg,"()=>[...document.querySelectorAll('#b3-list .pnl .row[data-i]')].map(e=>B3.deck[+e.dataset.i].menu)")
    check('C2 the Combo list shows the two Combos only',r['menu']=='combo' and n==['combo','combo'],(r,n))
    ev(pg,"()=>b3CmdBack()"); pg.wait_for_timeout(200)
    ok=ev(pg,"()=>{ const c=document.getElementById('b3-combo'); if(!c) return 'no gauge'; c.click(); return [B3.menu,getComputedStyle(c).pointerEvents]; }")
    check('C2 the Double Team gauge takes no taps (activation stays in the battle menu)',ok[0]!='combo' and ok[1]=='none',ok)
    ev(pg,"()=>{ b3CmdBack(); window.__LE.b3Set({ruckus:0}); }"); pg.wait_for_timeout(200)
    print('C3 Moves and Back')
    ev(pg,"()=>document.querySelector('#b3-list [data-cmd=moves]').click()"); pg.wait_for_timeout(300); r=ev(pg,RIB)
    menus=ev(pg,"()=>[...new Set([...document.querySelectorAll('#b3-list .pnl .row[data-i]')].map(e=>B3.deck[+e.dataset.i].menu))]")
    check('C3 Moves opens the move list',r['menu']=='moves' and r['rows']>=3 and menus==['moves'],(r,menus))
    check('C3 the list has a Back tag',r['bk'],r)
    ev(pg,"()=>document.querySelector('#b3-list [data-back]').click()"); pg.wait_for_timeout(250)
    check('C3 Back returns to the ribbons',ev(pg,"()=>B3.menu")=='cmd')
    ev(pg,"()=>b3CmdPick('moves')"); key(pg,'Escape'); pg.wait_for_timeout(150)
    check('C3 Esc returns to the ribbons',ev(pg,"()=>B3.menu")=='cmd')
    print('C4 Items')
    ev(pg,"()=>{ const F=B3.F; for(const u of F.party) u.hp=Math.round(u.maxHp*.5); b3ViewSync(); b3CmdPick('items'); }"); pg.wait_for_timeout(350)
    secs=ev(pg,"()=>[...document.querySelectorAll('#b3-list .sec .bdg b')].map(e=>e.textContent)")
    check('C4 the Items list has its kinds',secs[:3]==['Heal','Revive','Boost'] and 'Throw' in secs,secs)
    qty=ev(pg,"()=>(document.querySelector('#b3-list .row .pc2.qty')||{}).textContent||''")
    check('C4 rows show how many are left',qty.startswith('x'),qty)
    left0=ev(pg,"()=>B3.cfg.bag.filter(x=>x==='bandage').length")
    pre=ev(pg,"""()=>{ const i=B3.deck.findIndex(e=>e.item==='bandage'); b3Select(i); const o=b3AimOpt(); const t=o.units[0]; return {i,key:t.key,hp:t.hp,max:t.maxHp,turns:B3.F.turnLog.length,real:bag.filter(x=>x==='bandage').length}; }""")
    pg.wait_for_timeout(250); sh_items=shot(pg)
    ev(pg,"()=>b3Use()")
    wait_next(pg,pre['turns'])
    post=ev(pg,"(k)=>{ const u=b3Unit(B3.F,k); return {hp:u.hp,left:B3.cfg.bag.filter(x=>x==='bandage').length,real:bag.filter(x=>x==='bandage').length}; }",pre['key'])
    heal=ev(pg,"()=>items.bandage.heal")
    check('C4 the bandage healed its HP',post['hp']>=min(pre['max'],pre['hp']+heal)-1 or post['hp']<pre['hp']+heal and post['hp']>pre['hp'],(pre,post,heal))
    check('C4 one bandage left the Lab bag',post['left']==left0-1,(left0,post))
    check('C4 the real bag is untouched in the Lab',post['real']==pre['real'],(pre,post))
    print('C5 greyed items')
    open_fight(pg,2)
    ev(pg,"()=>b3CmdPick('items')"); pg.wait_for_timeout(300)
    gr=ev(pg,"()=>{ const g=id=>{ const e=B3.deck.find(x=>x.item===id); return e?e.can:null; }; return {heal:g('juice'),rev:g('whistle'),pep:g('lemonade')}; }")
    check('C5 a heal is greyed when everyone is full',gr['heal'] and not gr['heal']['ok'] and 'full HP' in gr['heal']['why'],gr)
    check('C5 a revive is greyed when nobody is knocked out',gr['rev'] and not gr['rev']['ok'] and 'knocked out' in gr['rev']['why'],gr)
    check('C5 a Pep item is usable below full Pep',gr['pep'] and gr['pep']['ok'],gr)
    print('C6 Guard')
    ev(pg,"()=>b3CmdBack()")
    g0=ev(pg,"()=>({key:B3.actor.key,pep:B3.actor.pep,turns:B3.F.turnLog.length})")
    ev(pg,"()=>document.querySelector('#b3-list [data-cmd=guard]').click()")
    wait_next(pg,g0['turns'])
    g1=ev(pg,"(k)=>{ const u=b3Unit(B3.F,k); return {guard:!!u.st.guard_stance,pep:u.pep}; }",g0['key'])
    check('C6 Guard puts on Guard Stance',g1['guard'],g1)
    check('C6 Guard gives 1 Pep',g1['pep']==min(10,g0['pep']+1),(g0,g1))
    print('C7 Escape')
    ev(pg,"()=>b3CmdPick('run')"); pg.wait_for_timeout(300)
    vis=ev(pg,"()=>{ const r=document.getElementById('b3-run'); return {on:r.classList.contains('on'),t:(r.querySelector('h3')||{}).textContent,list:document.getElementById('b3-list').classList.contains('show')}; }")
    check('C7 Run away? shows and the list folds',vis['on'] and vis['t']=='Run away?' and not vis['list'],vis)
    sh_run=shot(pg)
    ev(pg,"()=>document.querySelector('#b3-run [data-run=keep]').click()"); pg.wait_for_timeout(250)
    check('C7 Keep Fighting goes back to the ribbons',ev(pg,"()=>B3.menu")=='cmd')
    ev(pg,"()=>{ window.__ended=null; const f=B3.cfg.onEnd; B3.cfg.onEnd=r=>{ window.__ended=r; }; b3CmdPick('run'); document.querySelector('#b3-run [data-run=go]').click(); }")
    pg.wait_for_function("()=>window.__ended!=null",timeout=5000)
    check('C7 Escape ends the fight as flee',ev(pg,"()=>window.__ended")=='flee')
    boss=ev(pg,"()=>{ for(let i=0;i<B3_LAB.length;i++) if((B3_FORMATIONS[B3_LAB[i].formation]||{}).foes&&B3_FORMATIONS[B3_LAB[i].formation].foes.some(f=>(B3_FOES[f.id]||{}).role==='boss')) return i; return -1; }")
    if boss>=0:
        open_fight(pg,boss); r=ev(pg,RIB)
        check('C7 a boss fight greys Escape',('run' in r['off']) and any('boss' in w for w in r['why']),r)
    else: check('C7 a Lab boss fight to try',False,'no boss fight in B3_LAB')
    print('C8 keys')
    open_fight(pg,2)
    key(pg,'ArrowDown'); key(pg,'Enter'); pg.wait_for_timeout(150)
    check('C8 Down then Enter opens Moves',ev(pg,"()=>B3.menu")=='moves')
    key(pg,'Escape'); key(pg,'Digit3'); pg.wait_for_timeout(150)
    check('C8 the digit 3 opens Items',ev(pg,"()=>B3.menu")=='items')
    print('C9 a free Skill')
    ev(pg,"()=>{ b3CmdBack(); window.__LE.b3Set({free:{maxPep:6}}); b3OpenDeck(); }"); pg.wait_for_timeout(300); r=ev(pg,RIB)
    check('C9 a free Skill opens on its list with no Back',r['menu']=='moves' and r['rows']>0 and not r['bk'],r)
    ev(pg,"()=>{ window.__LE.b3Set({free:false}); b3OpenDeck(); }")
    print('C10 sizes')
    for (w,h) in [(852,393),(393,852)]:
        pg.set_viewport_size({'width':w,'height':h}); open_fight(pg,2)
        bad=ev(pg,LOOK); a=shot(pg)
        ev(pg,"()=>{ const F=B3.F; for(const u of F.party) u.hp=Math.round(u.maxHp*.5); b3ViewSync(); b3CmdPick('items'); b3Select(B3.deck.findIndex(e=>e.item==='bandage')); }"); pg.wait_for_timeout(350); b=shot(pg)
        ev(pg,"()=>{ b3CmdBack(); b3CmdPick('run'); }"); pg.wait_for_timeout(350); bad+=ev(pg,LOOK); c=shot(pg)
        check(f'C10 {w}x{h}: ribbons and Run away? read and tap',not bad,bad[:6])
        S=Image.new('RGB',(w*3+20,h),'#000'); S.paste(a,(0,0)); S.paste(b,(w+10,0)); S.paste(c,(2*w+20,0)); S.save(os.path.join(OUT,f'battlecmd-{w}x{h}.png'))
        ev(pg,"()=>b3CmdBack()")
    check('no page errors',not errs,errs[:3])
    br.close()
print('battlecmd:','ALL PASS' if not fails else 'FAILS: '+', '.join(fails)); sys.exit(1 if fails else 0)
