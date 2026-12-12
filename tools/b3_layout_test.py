# Battle 3 screen layout test (battleux1, rewritten by b3port5 on the storybook screen; plan claude/b3story-plan.md "Port to the game", sections G5, E7, F6).
# Plays the first turns of three Battle Lab fights at the six screen sizes of the plan (951 x 648 Duo unfolded, 1440 x 900 desktop, 466 x 657 Duo folded upright,
# 678 x 445 Duo folded sideways, 393 x 852 and 852 x 393 iPhone) plus the game's own rotated-stage mode on an upright iPhone, with DETAILS off and on, and FAILS when
# (the checks of the old mock page's test, made on the game's own elements; the mock's numbers are kept in tools/b3_golden.json and compared by tools/b3_golden_test.py):
#   - the highlighted move is not fully on screen and inside the list's scroll box (the turn starts on it, then the last move and the one with the longest name);
#   - a name is cut (a move, a monster plate, a family card, the list's title);
#   - text is under 12.5 px (every size but the desktop), or a tap target (a row, a button, a card, a small plate) is under 43.5 px;
#   - a panel (turn bar, tools, list, plate, Combo bar, cards, small plates, caption, end panel, All details) leaves the screen or covers another one;
#   - the list covers a monster's face (screens at least 500 px tall) or a waiting family member to the right of the acting one;
#   - a family member or a monster stands off the screen, or the page scrolls;
#   - there is more than one Use button, or the caption text overflows;
#   - DETAILS off: a part marked as a detail (class dx) shows, a Pet Peeve is missing from the plate that is shown, a status is written on the scene;
#   - Rose Mode: a move has no picture, no price, or the recommended move has no tag;
#   - at the end of a win: moves are left in the list, or Continue is missing or under 44 px.
# Usage (repo root):  python3 tools/b3_layout_test.py          all sizes
#                     python3 tools/b3_layout_test.py 393x852  one size (or its name)
# Env: OUT = folder for the screenshots (default tools/shots), SEED (default 7). Prints FAILS: [] when all pass.
import threading, http.server, socketserver, functools, os, sys, json
from playwright.sync_api import sync_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=os.environ.get('OUT',os.path.join(ROOT,'tools','shots')); os.makedirs(OUT,exist_ok=True)
SEED=int(os.environ.get('SEED','7'))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address=True; daemon_threads=True
    def handle_error(self,*a): pass
srv=Srv(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); PORT=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
# name, width, height, rotated (the game's own quarter-turn on an upright phone), moves that must show without scrolling at the start of a turn
# The move counts are what the mock's list shows at that size (its list box is the same, b3port5 measured both): the Duo shows every move of the sample fights, a desktop 7,
# the packed forms 2 (Duo folded upright), 3 (the sideways screens) and 7 (iPhone upright); the game shows only the Skills the Rank has opened, so it never shows more rows than the mock.
# oldlist1 (Tom 12-11): the list exists only on short and upright screens; the wide sizes (Duo unfolded, desktop) have the radial menu, checked by
# tools/radial_test.py, tools/doubleteam_test.py, tools/itemspanel_test.py and tools/radialstory_test.py.
SIZES=[('duo-folded-up',466,657,False,2),
       ('duo-folded-side',678,445,False,3),('iphone-up',393,852,False,7),('iphone-side',852,393,False,3),
       ('iphone-rotated',393,852,True,3)]
FIGHTS=[0,5,9]   # two Mudlings (Basic and the first Vibes), The Big One, Boppy joins (long names)
fails=[]; shots=[]
CHECK="""(phone)=>{
  const bat=document.getElementById('battle').getBoundingClientRect(),app=document.getElementById('b3-app');
  const inside=(r,b,slack)=>r.left>=b.left-slack&&r.right<=b.right+slack&&r.top>=b.top-slack&&r.bottom<=b.bottom+slack;
  const vis=e=>{ for(let p=e;p&&p!==document.body;p=p.parentElement){ const c=getComputedStyle(p); if(c.display==='none'||c.visibility==='hidden'||+c.opacity===0||p.hidden) return false; } const r=e.getBoundingClientRect(); return r.width>0&&r.height>0; };
  const R=e=>{ const r=e.getBoundingClientRect(); return {l:r.left,t:r.top,r:r.right,b:r.bottom}; };
  // a rotated stage reports its boxes turned: bat is the turned box too, so every comparison below is made in the same (turned) frame
  const rows=document.querySelector('#b3-list .scr')||document.getElementById('b3-list'),tray=document.getElementById('b3-cap');
  let sc=rows; for(let e=rows;e&&e!==document.body;e=e.parentElement){ if(e.scrollHeight>e.clientHeight+1&&/auto|scroll/.test(getComputedStyle(e).overflowY)){ sc=e; break; } }
  const sb=sc.getBoundingClientRect();
  const rowEls=[...document.querySelectorAll('#b3-list .pnl .row[data-i]')];
  const names=rowEls.map(r=>{ const n=r.querySelector('.nm'); return n?n.textContent.trim():''; });
  const sel=rowEls.findIndex(r=>r.classList.contains('hi'));
  const o={sel,n:rowEls.length,names,bad:[]};
  // names cut: the box a name is drawn in is smaller than its text (a row's name is measured by its own text range)
  const cut=[],rotated=document.documentElement.classList.contains('rotated');   // a rotated stage turns every rectangle: its text is judged by the box's own scroll size alone
  rowEls.forEach((r,i)=>{ const n=r.querySelector('.nm'); if(!n) return; const rg=document.createRange(); rg.selectNodeContents(n); const t=rg.getBoundingClientRect(),b=n.getBoundingClientRect();
    if((!rotated&&(t.right>b.right+1||t.bottom>b.bottom+1))||n.scrollWidth>n.clientWidth+1||n.scrollHeight>n.clientHeight+1) cut.push(names[i]); });
  for(const e of document.querySelectorAll('#b3-strips .ms .nm,#b3-plate .top span,#b3-cards .pc .n,#b3-list .ttl,#b3-plate .nm')) { if(!vis(e)) continue; if(e.scrollWidth>e.clientWidth+1) cut.push((e.textContent||'').trim().slice(0,30)); }
  o.cut=cut;
  // text under 12.5 px and taps under 43.5 px (the mock's own checks, phone-sized screens)
  const small=[],taps=[],tw=document.createTreeWalker(app,NodeFilter.SHOW_TEXT); let n;
  while((n=tw.nextNode())) { const t=n.textContent.trim(); if(!t) continue; const e=n.parentElement; if(!e||!vis(e)) continue; if(e.closest('#b3-fx,#b3-co')) continue; const fs=parseFloat(getComputedStyle(e).fontSize); if(phone&&fs<12.5) small.push(t.slice(0,24)+' '+fs); }
  o.small=small;
  for(const e of app.querySelectorAll('#b3-list .row,button,#b3-cards .pc,#b3-strips .ms')) { if(e.disabled||!vis(e)) continue; const r=e.getBoundingClientRect(); const ow=e.offsetWidth||r.width,oh=e.offsetHeight||r.height,z=Math.sqrt((r.width*r.height)/(ow*oh))||1,w=Math.min(ow,oh)*z,h=Math.max(ow,oh)*z,rot=(r.width>r.height)!==(ow>oh)&&Math.abs(ow-oh)>2;   // a rotated stage turns the boxes: measure the sides, not the axes
    if(Math.min(w,h)<43.5||Math.max(w,h)<43.5) taps.push((e.className||e.tagName)+' '+(e.textContent||'').trim().slice(0,18)+' '+Math.round(ow*z)+'x'+Math.round(oh*z)); }
  o.taps=taps;
  // panels: inside the battle screen, and none covering another
  const P={}; for(const id of ['b3-turns','b3-tools','b3-list','b3-plate','b3-combo','b3-cap','b3-end','b3-sheet']) { const e=document.getElementById(id); if(e&&vis(e)) P[id]=R(e); }
  P.cards=[...document.querySelectorAll('#b3-cards .pc')].filter(vis).map(R); P.strips=[...document.querySelectorAll('#b3-strips .ms')].filter(vis).map(R);
  o.off=[]; for(const [k,v] of Object.entries(P)) for(const r of (Array.isArray(v)?v:[v])) if(!inside({left:r.l,right:r.r,top:r.t,bottom:r.b},bat,1.5)) o.off.push(k);
  o.panels=P;
  const foes=[...document.querySelectorAll('#b3-strips .ms')].length;
  // the scene: where the monsters and the family stand, in the battle screen's own pixels (the canvas box and the spots the engine laid out)
  const cv=B3SB.cv; o.stand=[];
  for(const u of B3.F.party) { const a=B3P.at[u.key]; if(a&&cv) o.stand.push({id:u.id,key:u.key,cx:cv.left+a.cx*cv.k,b:cv.top+a.base*cv.k,t:cv.top+(a.top==null?a.base-(a.h||0):a.top)*cv.k}); }
  o.foes=[]; for(const f of B3.F.foes) { const L=B3P.foe[f.key]; if(!L||f.hp<=0) continue; const bx=b3FoeBox(f.key); o.foes.push({id:f.id,l:cv.left+(bx.x-bx.w/2)*cv.k,r:cv.left+(bx.x+bx.w/2)*cv.k,t:cv.top+(bx.y-bx.h)*cv.k,b:cv.top+bx.y*cv.k}); }
  const BX=document.getElementById('battle'); o.bat={w:BX.clientWidth,h:BX.clientHeight};   // the battle's own box, before any turn of the stage
  o.trayOver=tray?(tray.scrollHeight>tray.clientHeight+1||tray.scrollWidth>tray.clientWidth+1):false;
  o.use=document.querySelectorAll('#b3-list .use').length;
  // v12overpep: the Overpep pill (spec 2.7): one pill when the highlighted move can be Overpepped (not in Rose Mode), none otherwise; it is a tap target and stays on the battle screen
  const pills=[...document.querySelectorAll('#b3-list .ovp')].filter(vis); o.ovp=pills.map(e=>({on:e.classList.contains('on'),h:e.getBoundingClientRect().height,inBattle:inside(e.getBoundingClientRect(),bat,1),inList:inside(e.getBoundingClientRect(),sb,1)||inside(e.getBoundingClientRect(),document.getElementById('b3-list').getBoundingClientRect(),40)}));
  const be=B3.deck&&B3.deck[B3.sel]; o.ovWant=be&&be.ov?1:0; o.ovOn=!!(be&&be.over);
  o.selRect=sel>=0?(()=>{ const r=rowEls[sel].getBoundingClientRect(); return {inScroll:r.top>=sb.top-1&&r.bottom<=sb.bottom+1&&r.left>=sb.left-1&&r.right<=sb.right+1,inBattle:inside(r,bat,1)}; })():null;
  o.rowsInView=rowEls.filter(r=>{ const q=r.getBoundingClientRect(); return q.top>=sb.top-1&&q.bottom<=sb.bottom+1; }).length;
  o.pageScroll=document.documentElement.scrollHeight>window.innerHeight+1||document.documentElement.scrollWidth>window.innerWidth+1;
  o.longest=names.reduce((a,n,i)=>n.length>(names[a]||'').length?i:a,0);
  o.mode=B3SB.g&&B3SB.g.mode; o.acting=B3.actor&&B3.actor.key; o.act=o.acting&&B3P.at[o.acting]&&cv?{cx:cv.left+B3P.at[o.acting].cx*cv.k}:null;
  return o;
}"""
LOOK="""(det)=>{
  const bad=[],app=document.getElementById('b3-app'),e=b3Entry();
  const shown=el=>{ const c=getComputedStyle(el); if(c.display==='none'||c.visibility==='hidden') return false; const r=el.getBoundingClientRect(); return r.width>0&&r.height>0; };
  if(app.classList.contains('det')!==!!det) bad.push('the screen does not follow the DETAILS setting');
  // the scene: record what is written on the canvas for a few frames
  const W=window.__bxDrawn||[]; window.__bxDrawn=null;
  for(const w of W) { if(/^(MARKED|NEXT TARGET)$/.test(w)) bad.push('the scene writes '+w+' over a family member (their card says it)');
    if(!det&&B3.F.foes.some(f=>b3ViewIcons(f.key).some(id=>B3_STATUS[id].short===w&&id!=='flustered'))) bad.push('DETAILS off: the scene writes the status '+w); }
  // battleux3, b3port3: the monster whose plate is shown (the info under the only monster, or the pinned or aimed plate) names every one of its Pet Peeves, whatever DETAILS says;
  // a monster with a foot pill shows one little picture for each (two at most, one in the Back row).
  const pl=document.getElementById('b3-plate'),pf=pl&&pl.dataset.foe&&B3.F.foes.find(f=>f.key===pl.dataset.foe);
  if(pf&&pf.hp>0&&pl.offsetWidth>0) { const want=b3Peeves(pf).map(k=>B3_FLAVORS[k].name).sort().join(','),got=[...pl.querySelectorAll('.mf .mw,.fl')].map(e=>e.textContent.trim()).sort().join(',');
    if(want!==got) bad.push('the plate shows Pet Peeves ['+got+'] for '+pf.name+', they are ['+want+']'); }
  for(const p of document.querySelectorAll('#b3-strips .fp')) { const f=B3.F.foes.find(x=>x.key===p.dataset.foe),n=Math.min(b3Peeves(f).length,f.row==='back'?1:2),g=p.querySelectorAll('.pvi').length;
    if(f&&n!==g) bad.push('the pill of '+f.name+' shows '+g+' Pet Peeve pictures, wanted '+n); }
  // Rose Mode (b3p): the rows carry pictures, with the recommended move starred (set by the test on turn 0 of the first fight)
  if(window.__bxRose) { const rows=[...document.querySelectorAll('#b3-list .pnl .row[data-i]')];
    if(rows.some(r=>!r.querySelector('.ic .em img'))) bad.push('Rose Mode: a move has no picture');
    if(rows.some(r=>!r.querySelector('.pc2'))) bad.push('Rose Mode: a move has no price');
    if(rows.some(r=>r.classList.contains('rec'))&&!rows.some(r=>r.classList.contains('rec')&&r.querySelector('.tag.rec'))) bad.push('Rose Mode: the recommended move has no tag'); }
  return bad;
}"""
SPY="""()=>{ if(!window.__bxSpy){ window.__bxSpy=window.b3Text; window.b3Text=function(t){ if(window.__bxDrawn) window.__bxDrawn.push(String(t)); return window.__bxSpy.apply(this,arguments); }; } window.__bxDrawn=[]; }"""
def look(pg,det,pt):
    pg.evaluate(SPY); pg.wait_for_timeout(120)
    for b in pg.evaluate(LOOK,det): fails.append(f'{pt}: {b}')
def end_check(pg,name):
    """Finish the fight with a win: the end panel says what the win paid and has Continue, the deck holds no moves."""
    pg.evaluate("()=>{ for(const f of B3.F.foes) f.hp=0; const c={beats:[],g:'end',actor:null,ledger:{}}; b3KoCheck(B3.F,c); b3CheckOver(B3.F); b3Finish(); }"); pg.wait_for_timeout(300)
    v=pg.evaluate("()=>({rows:[...document.querySelectorAll('#b3-list .pnl .row[data-i]')].filter(e=>e.offsetParent!==null).length,go:!!document.querySelector('#b3-end [data-done]'),btn:(document.querySelector('#b3-end [data-done]')||{offsetHeight:0}).offsetHeight})")
    if v['rows']: fails.append(f'{name} end: {v["rows"]} moves are still in the deck')
    if not v['go']: fails.append(f'{name} end: no Continue')
    elif v['btn']<44: fails.append(f'{name} end: Continue is {v["btn"]} px tall')
def wait_cmd(pg,t=40000): pg.wait_for_function("()=>window.__LE.battle.state==='command'&&(B3.actor||B3.ui==='done')",timeout=t)
def hit(a,b,m=0): return a['l']<b['r']-m and b['l']<a['r']-m and a['t']<b['b']-m and b['t']<a['b']-m
def judge(v,pt,w,h,rot,opening=False):
    if opening:   # deckfit2 (Tom 12-01): a turn opens with no move highlighted
        if v['sel']>=0: fails.append(f'{pt}: a move is highlighted when the turn opens')
    elif v['sel']<0: fails.append(f'{pt}: no row is highlighted')
    elif not v['selRect']['inScroll']: fails.append(f'{pt}: the highlighted move is not fully inside the list box')
    elif not v['selRect']['inBattle']: fails.append(f'{pt}: the highlighted move is off the battle screen')
    if v['cut']: fails.append(f'{pt}: a name is cut: {v["cut"][:3]}')
    if v['small']: fails.append(f'{pt}: text under 12.5 px: {v["small"][:3]}')
    if v['taps']: fails.append(f'{pt}: tap targets under 44 px: {v["taps"][:3]}')
    if v['off']: fails.append(f'{pt}: sticks out of the battle screen: {sorted(set(v["off"]))}')
    if v['trayOver']: fails.append(f'{pt}: the caption text overflows its box')
    if v['pageScroll']: fails.append(f'{pt}: the page scrolls')
    if v['use']>1: fails.append(f'{pt}: {v["use"]} Use buttons')
    if len(v['ovp'])!=v['ovWant']: fails.append(f'{pt}: {len(v["ovp"])} Overpep pills, wanted {v["ovWant"]}')
    for q in v['ovp']:
        if q['h']<43.5: fails.append(f'{pt}: the Overpep pill is {q["h"]:.0f} px tall')
        if not q['inBattle']: fails.append(f'{pt}: the Overpep pill is off the battle screen')
        if q['on']!=v['ovOn']: fails.append(f'{pt}: the pill says {q["on"]}, the move is Overpepped: {v["ovOn"]}')
    B=v['bat']
    for m in v['stand']:
        if not (0<m['cx']<B['w'] and m['b']<=B['h']+1): fails.append(f'{pt}: {m["id"]} stands off the screen (x {m["cx"]:.0f} of {B["w"]}, feet {m["b"]:.0f} of {B["h"]})')
    for f in v['foes']:
        if f['r']<=0 or f['l']>=B['w'] or f['b']<=0: fails.append(f'{pt}: the monster {f["id"]} is off the screen {f}')
    P=v['panels']
    if not rot:
        lst=P.get('b3-list')
        if lst:
            others=[P[k] for k in ('b3-turns','b3-tools','b3-plate','b3-combo') if k in P]+P['cards']
            if any(hit(lst,o,2) for o in others): fails.append(f'{pt}: the list covers the plate, the Combo bar, a card, the turn bar or the tools')
            if h>=500 and v['mode']!='up':
                for f in v['foes']:
                    face={'l':f['l']+(f['r']-f['l'])*.25,'r':f['r']-(f['r']-f['l'])*.25,'t':f['t'],'b':f['t']+(f['b']-f['t'])*.6}
                    if hit(lst,face,40): fails.append(f'{pt}: the list covers the face of {f["id"]}')
            if v['mode']!='up' and v['act']:
                for m in v['stand']:
                    if m['key']==v['acting'] or m['cx']<v['act']['cx']: continue
                    ht=m['b']-m['t']; head={'l':m['cx']-.18*ht,'r':m['cx']+.18*ht,'t':m['t'],'b':m['t']+.3*ht}
                    if hit(lst,head,2): fails.append(f'{pt}: the list covers the head of {m["id"]}, who waits to the right of the acting member')
        for k in ('b3-turns','b3-tools'):
            if k in P and 'b3-plate' in P and hit(P[k],P['b3-plate'],2): fails.append(f'{pt}: {k} and the plate overlap')
        if 'b3-turns' in P and 'b3-tools' in P and hit(P['b3-turns'],P['b3-tools'],2): fails.append(f'{pt}: the turn bar and the tools overlap')
        for c in P['cards']:
            if 'b3-combo' in P and hit(c,P['b3-combo'],1.5): fails.append(f'{pt}: a card overlaps the Combo bar')
            if 'b3-plate' in P and hit(c,P['b3-plate'],1.5): fails.append(f'{pt}: a card overlaps the plate')
def run_size(br,name,w,h,rot,fit):
    phone=w<1100
    ctx=br.new_context(viewport={'width':w,'height':h},device_scale_factor=1); pg=ctx.new_page(); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function("()=>window.__LE&&window.__LE.b3Lab",timeout=60000)
    for idx in FIGHTS:
        for det in (0,):   # deckfit2: the battle screen has no Details switch (always off)
            pg.evaluate("([i,d])=>{ localStorage.setItem('aot-b3-details',d?'on':'off'); b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true; if(!!layout.rotated!==%s) toggleLayout(); b3Lab(i,{seed:%d}); }"%('true' if rot else 'false',SEED),[idx,det])
            wait_cmd(pg); pg.wait_for_timeout(450)
            for turn in range(4):
                if pg.evaluate("()=>B3.ui")=='done': break
                tag=f'{name} fight {idx} details {det} turn {turn}'
                n=pg.evaluate("()=>B3.deck.length")
                picks=[None,n-1,'longest']
                for pk in picks:
                    if pk is not None:
                        v0=pg.evaluate(CHECK,phone); i=v0['longest'] if pk=='longest' else pk
                        pg.evaluate("(i)=>b3Select(i)",i); pg.wait_for_timeout(260)
                    v=pg.evaluate(CHECK,phone); pt=f'{tag} move {v["sel"]}'
                    look(pg,det,pt)
                    judge(v,pt,w,h,rot,pk is None)
                    if det==0 and turn==0 and pk is None:
                        # at the start of a turn the list must show the moves the plan promises without scrolling
                        if v['rowsInView']<min(fit,v['n']): fails.append(f'{pt}: only {v["rowsInView"]} of {v["n"]} moves are in view (the plan promises {fit})')
                        p=os.path.join(OUT,f'b3-layout-{name}-f{idx}.png'); pg.screenshot(path=p); shots.append(p)
                if det==0 and turn==0:
                    # v12overpep: turn the pill on for the first move that can be Overpepped, look at the screen, turn it off again
                    j=pg.evaluate("()=>B3.deck.findIndex(e=>e.ov&&!e.ov.why)")
                    if j>=0:
                        pg.evaluate("(i)=>b3Select(i)",j); pg.wait_for_timeout(200)
                        pg.evaluate("()=>b3OverToggle()"); pg.wait_for_timeout(260)
                        v=pg.evaluate(CHECK,phone); pt=f'{tag} Overpep on, move {v["sel"]}'
                        if not v['ovOn']: fails.append(f'{pt}: the pill did not turn Overpep on')
                        judge(v,pt,w,h,rot,False)
                        if v['sel']>=0 and idx==FIGHTS[0]:
                            p=os.path.join(OUT,f'b3-layout-{name}-overpep.png'); pg.screenshot(path=p); shots.append(p)
                        pg.evaluate("()=>b3OverToggle()"); pg.wait_for_timeout(200)
                        if pg.evaluate("()=>!!(b3Entry()&&b3Entry().over)"): fails.append(f'{pt}: the pill did not turn Overpep off')
                # play the turn with the Basic so the next member comes up
                pg.evaluate("()=>{ const i=B3.deck.findIndex(e=>e.grp==='basic'); if(i>=0) b3Select(i); }"); pg.wait_for_timeout(150)
                pg.evaluate("()=>b3Use()");
                try: wait_cmd(pg,30000)
                except Exception: break
                pg.wait_for_timeout(300)
            if idx==FIGHTS[0] and det==0 and pg.evaluate("()=>B3.ui")!='done': end_check(pg,name)
    # Rose Mode pass: pictures on, recommended move on; the first fight's first turns at DETAILS off and on
    for det in (0,):   # deckfit2: no Details switch
        pg.evaluate("([d])=>{ localStorage.setItem('aot-b3-details',d?'on':'off'); window.__bxRose=true; window.__bxD0=B7.diff; b7SetDiff('rose'); b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true; b3Lab(0,{seed:%d}); }"%SEED,[det])
        try: wait_cmd(pg)
        except Exception: pass
        pg.wait_for_timeout(450)
        for pk in (None,'last'):
            if pk: pg.evaluate("()=>b3Select(B3.deck.length-1)"); pg.wait_for_timeout(200)
            if not pg.evaluate("()=>bpOn()"): fails.append(f'{name}: Rose Mode did not turn on'); break
            pt=f'{name} rose details {det} {pk}'; look(pg,det,pt)
            v=pg.evaluate(CHECK,phone); judge(v,pt,w,h,rot,pk is None)
        p=os.path.join(OUT,f'b3-layout-{name}-rose{det}.png'); pg.screenshot(path=p); shots.append(p)
    pg.evaluate("()=>{ window.__bxRose=false; b7SetDiff(window.__bxD0||'grace'); }")
    real=[e for e in errs if 'AudioContext' not in e]
    if real: fails.append(f'{name}: page errors {real[:3]}')
    ctx.close()
with sync_playwright() as p:
    br=p.chromium.launch(args=['--autoplay-policy=no-user-gesture-required'])
    want=sys.argv[1] if len(sys.argv)>1 else None
    for name,w,h,rot,fit in SIZES:
        if want and want!=f'{w}x{h}' and want!=name: continue
        print('size',name,w,h,'rotated' if rot else ''); run_size(br,name,w,h,rot,fit)
    br.close()
print('shots',len(shots))
print('FAILS:',fails)
raise SystemExit(1 if fails else 0)
