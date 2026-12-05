'use strict';
// engine/b3-radial.js — the radial ability menu (card c-radialmenu1, Tom 2026-12-05).
// Tom: "implement a new ability menu system laid out like the above, but using totally different graphics ... the abilities should be in a vertical
// radial layout like in the screenshot, with the minor vibe abilities on the outside and main vibe abilities on the inside, each with a header ...
// so i can view in battle lab."
// Where it shows: Battle Lab fights Tom opens (cfg.lab and cfg.radial, set by b3LabGo) on a wide screen (Duo unfolded sideways, desktop), for the command menu
// (Moves, Combo, Items, Guard, Escape, as one column of pills: radialmenu2) and the Moves list. Story fights, the Combo and Items lists, a free Skill's list and the
// upright and short screens keep the storybook list (engine/b3-book.js b3RenderList), which hands over here.
// Layout, in design pixels of #b3-bar: two curved columns of pills directly LEFT of the acting member, bowed around them (the middle pill farthest out,
// as in Tom's screenshot). Inner column: the Main Vibe (its Basic, its Skills, the Rank locks). Outer column: the Minor Vibe(s); Pick-Me-Up sits at the
// foot of the outer column, or of the inner one when there is no Minor Vibe. Each column has a header (the Vibe's icon, name, Rank title, Rank stars).
// The turn title sits left of the Main Vibe header, level with the Vibe's name, with Back under it; under the acting member Tom's halo.
// radialmenu2 (Tom 12-05 03:03): one tap on a pill uses the move; tap and hold (B3RAD_HOLD ms) opens the ability card directly left of that pill. The card stays
// open after the finger lifts (so its Overpep box can be tapped) until a move is used or the card is tapped. A move used with one tap aims at the monster tapped
// before it (B3.look) when it can reach it, else at the usual pick (b3AimDefault).
// Graphics: art/ui/radial/ (cut from Tom's pictures in art/raw/ui-radial/ by tools/radial/cut_assets.py). Every rule and number comes from the deck
// (B3.deck, engine/b3-deck.js) and the preview (b3Preview); nothing here changes a rule.

const B3RAD={PW:196,PH:48,GAP:6,CG:28,R:430,HH:52,TT:40,CARD:212,peek:null,hold:null,swallow:false,ov:false};   // ov: the Overpep switch of the Moves list (radialmenu3)
const B3RAD_HOLD=420;   // how long a press must last to open the ability card instead of using the move   // pill width and height, gap between pills, gap between columns, the bow's radius, header and title heights, card width
const B3R_ART='art/ui/radial/';
const B3R_V='radialmenu1';
// The flavor icons from Tom's collection; a support move that heals shows the green cross instead of the heart
const B3R_FL={clobber:'fl-clobber',sizzle:'fl-sizzle',drench:'fl-drench',razzle:'fl-razzle',racket:'fl-racket',support:'fl-support'};
const B3R_TGT={foe:'One foe',ally:'One family member',family:'One family member',self:'Self',random_foes:'Random foes',all_foes:'All foes',ko_ally:'A knocked-out member',
  adjacent_allies:'The members beside',field:'The whole field',ally_pair:'Two family members',family_or_ko:'One family member',foe_row:'Enemy row',either:'Anyone',foe_front:'Front row',whole_family:'Whole family'};
const B3R_W={main:'Main Vibe',minor:'Minor Vibe',any:'Anytime',locked:'Unlocks at Rank {n}',trig:'Triggers',on:'on',over:'Overpep Upgrade',overOn:'Overpep is ON',ovt:'Overpep',ovtOn:'Overpep on: the next move you tap gets +{n} Pep of power',ovtOff:'Overpep off',
  tapUse:'Tap the move to use it',composure:'−{n} Composure',rec:'{n}t Rec'};

const b3rSent=t=>{ t=String(t||''); t=t[0]?t[0].toUpperCase()+t.slice(1):t; return /[.!?]$/.test(t)?t:t+'.'; };
const b3rImg=f=>B3R_ART+f+'.webp?v='+B3R_V;
const b3rHeals=S=>!!(S&&S.effects&&S.effects.some(e=>e.op==='heal'||e.op==='revive'));
function b3rIcons(x) {
  const fl=x.S?x.S.flavor:[];
  return fl.map(f=>B3R_FL[f]==='fl-support'&&b3rHeals(x.S)?'fl-heal':B3R_FL[f]).filter(Boolean).slice(0,2);
}

// Wanted on this render? (b3RenderList asks before drawing its own list.)
function b3RadWant(g) {
  if(!g||g.mode!=='wide'||!B3SB.on||!B3.F||!B3.cfg||!B3.cfg.lab||!B3.cfg.radial) return false;
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck'||!B3.actor||(B3.menu!=='moves'&&B3.menu!=='cmd')) return false;
  if(b3Granted()===B3.actor) return false;   // a free Skill's list keeps the storybook list
  try { if(localStorage.getItem('aot-b3-radial')==='off') return false; } catch(e) {}
  return true;
}
function b3RadEl() {
  let el=$('b3-rad'); const bar=$('b3-bar'); if(!bar) return null;
  if(!el) { el=document.createElement('div'); el.id='b3-rad'; bar.appendChild(el); b3rWireHold(el); b3rPreload(); }
  return el;
}
function b3RadHide() { const el=$('b3-rad'); if(el&&el.innerHTML) { el.innerHTML=''; el.className=''; } B3RAD.shownFor=null; B3RAD.peek=null; }
// Every graphic of the menu is asked for once, when the menu is first made, so no pill or card is drawn before its picture has arrived.
const B3R_FILES=['pill-gold','pill-gold-1','pill-dark','pill-dark-1','pill-green','pill-green-1','halo','arc-a','arc-b','arc-small','star-on','star-off',
  'card-frame','card-well','card-badge','card-divider','card-gold','card-over','card-bolt','fl-clobber','fl-sizzle','fl-drench','fl-razzle','fl-racket','fl-support','fl-heal'];
function b3rPreload() { B3RAD.pre=B3R_FILES.map(f=>{ const im=new Image(); im.src=b3rImg(f); return im; }); }
// Tap and hold: a press on a move pill that lasts B3RAD_HOLD ms (and does not slide away) opens its card; the click that follows that press is swallowed.
function b3rWireHold(el) {
  const stop=()=>{ const H=B3RAD.hold; if(H) clearTimeout(H.t); B3RAD.hold=null; };
  el.addEventListener('pointerdown',e=>{ B3RAD.swallow=false; stop(); const p=e.target.closest('.rp[data-i]'); if(!p) return; const i=Number(p.dataset.i);
    B3RAD.hold={i,x:e.clientX,y:e.clientY,t:setTimeout(()=>{ B3RAD.hold=null; B3RAD.swallow=true; b3RadPeek(i); },B3RAD_HOLD)}; });
  el.addEventListener('pointermove',e=>{ const H=B3RAD.hold; if(H&&Math.hypot(e.clientX-H.x,e.clientY-H.y)>12) stop(); });
  el.addEventListener('pointerup',stop); el.addEventListener('pointercancel',stop);
  el.addEventListener('contextmenu',e=>{ if(e.target.closest('.rp')) e.preventDefault(); });
}
// Open the card of move i (it is highlighted, so the aim ring shows where it would land).
function b3RadPeek(i) {
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck'||!B3.deck[i]) return;
  B3RAD.peek=i; if(B3.sel!==i) b3Select(i); else b3Render();
}
// One tap on a move pill: use it. Aimed at the monster tapped before, when the move can reach it.
function b3RadTap(i) {
  if(B3RAD.swallow) { B3RAD.swallow=false; return; }
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck'||!B3.deck[i]) return;
  const look=B3.look; B3RAD.peek=null;
  const aimLook=()=>{ if(!look) return; const os=B3.deck[i].opts||[]; let k=os.findIndex(o=>o.units[0]&&o.units[0].key===look); if(k<0) k=os.findIndex(o=>o.units.some(t=>t.key===look)); if(k>=0&&!os[k].no) B3.aimK=os[k].key; };
  if(B3.sel!==i) { b3Select(i); aimLook(); }
  // radialmenu3: with the Overpep switch on, a move that can be Overpepped is used Overpepped (the deck entry keeps its index)
  const e=B3.deck[i];
  if(B3RAD.ov&&e&&e.ov&&!e.ov.why&&!e.over) { B3.over=e.id; b3DeckRefresh(); b3AimDefault(b3Entry()); aimLook(); }
  b3Use();   // the switch turns itself off when the turn changes (b3RenderRadial, fresh)
}
// The Overpep switch (radialmenu3, Tom 12-05 03:21: "In the ability screen, we also need a way to toggle over Pep"): on, every move that can be Overpepped
// shows its Overpep cost and is used Overpepped by one tap; off, nothing is. It turns itself off after a move is used and when the turn changes.
function b3RadOvToggle() {
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck'||B3.menu!=='moves') return;
  B3RAD.ov=!B3RAD.ov; if(!B3RAD.ov&&B3.over) { B3.over=null; b3DeckRefresh(); }
  b3Sfx('select'); b3Render();
}
// Tapping the open card (not its Overpep box) closes it.
function b3RadCloseCard() { if(B3RAD.peek==null) return; B3RAD.peek=null; b3Sfx('move'); b3Render(); }

// The columns: [{side:'inner'|'outer', head:{vid,v,rank}|null, rows:[{i,x}|{lock:n}]}]
function b3rColumns(u) {
  const D=B3.deck,V1=u.vibe,minorV=[u.pocket,u.casual?u.pocket2:null].filter(v=>v&&B3_VIBES[v]);
  const inner={side:'inner',head:{vid:V1,v:b3VibeOf(V1),rank:blVibeRank(u,V1),word:B3R_W.main},rows:[]},outer={side:'outer',head:null,rows:[]};
  const basic=[],main=[],minor=[],any=[];
  D.forEach((x,i)=>{
    if(x.menu&&x.menu!=='moves') return;
    if(x.grp==='pocket') minor.push({i,x}); else if(x.grp==='basic') basic.push({i,x}); else if(x.grp==='any') any.push({i,x}); else main.push({i,x});
  });
  inner.rows=basic.concat(main,blLocked(u,V1).map(n=>({lock:n})));
  if(minor.length) {
    const mv=minorV.find(v=>minor.some(r=>B3_VIBES[v].skills.includes(r.x.S.id)||B3_VIBES[v].basic===r.x.S.id))||minorV[0];
    outer.head=mv?{vid:mv,v:b3VibeOf(mv),rank:blVibeRank(u,mv),word:B3R_W.minor}:null;
    outer.rows=minor.concat(any);
  } else inner.rows=inner.rows.concat(any);
  return outer.rows.length?[inner,outer]:[inner];
}

function b3rCost(x,have) {
  if(x.S&&x.S.slot==='basic') return {cls:'green',n:'+'+B3_RULES.pep.basic};
  if(!x.cost) return {cls:'gold',n:B3_FORECAST.free,word:''};
  return {cls:x.cost>have?'dark':'gold',n:String(x.cost)};
}

function b3rPill(r,have,af,pv,u) {
  if(r.lock) return '<div class="rp lock" aria-disabled="true"><b>'+btEsc(bxW(B3R_W.locked,{n:r.lock}))+'</b></div>';
  const x=r.x,i=r.i,hi=i===B3.sel,why=x.can.ok?null:x.can.why,ic=b3rIcons(x),c=b3rCost(x,have);
  let peeve=false;
  if(hi&&af.length&&pv&&pv.P) { const T=pv.P.tgts; peeve=af.some(t=>T[t.key]&&T[t.key].peeve); }
  else if(x.S&&x.S.power) peeve=bxPeeve(x,false,u);
  const wk=peeve?'<i class="wk">'+btEsc(B3_FORECAST.weak)+' '+bcHeart+' '+B3_RULES.peeve+'x</i>':'';
  const poor=why&&!(x.cost>have);   // can't be used for a reason other than Pep: the whole pill greys out (no Pep: only the cap goes dark)
  // radialmenu3: with the Overpep switch on, a move that can be Overpepped shows ✦ and its Overpep cost; one that cannot shows its plain cost, faded
  let ovc='';
  if(B3RAD.ov) { if(x.ov&&(!x.ov.why||x.over)) { c.cls='gold'; c.n='✦'+x.ov.cost; c.word=null; ovc=' ovr'; } else ovc=' ovno'; }
  return '<div class="rp '+c.cls+(ic.length<2?' one':'')+(hi?' hi':'')+(poor?' poor':'')+(x.over?' ovon':'')+ovc+'" data-i="'+i+'" role="button" aria-pressed="'+hi+'" aria-label="'+btEsc(x.name)+'">'
    +'<span class="wl">'+ic.map(f=>'<img src="'+b3rImg(f)+'" alt="">').join('')+'</span>'
    +'<span class="nm"><b>'+btEsc(x.name)+'</b>'+wk+'</span>'
    +'<span class="cp"><b>'+btEsc(c.n)+'</b>'+(c.word===''?'':'<i>'+btEsc(B3_FORECAST.pepWord)+'</i>')+'</span></div>';
}

function b3rHead(h) {
  if(!h||!h.v) return '';
  const art=blVibeArt(h.vid),max=(h.v.subtitles&&h.v.subtitles.length)||3,rk=Math.min(max,h.rank||1),sub=h.v.subtitles&&h.v.subtitles[rk-1];
  let st=''; for(let k=0;k<max;k++) st+='<img src="'+b3rImg(k<rk?'star-on':'star-off')+'" alt="">';
  return '<div class="hd"><span class="va">'+(art?'<img src="'+art+'" alt="">':blStarArt)+'</span><span class="ht"><b>'+btEsc(h.v.name)+'</b><span class="hs"><span class="st" title="Rank '+rk+'">'+st+'</span><i>'+btEsc(sub||h.word)+'</i></span></span></div>';
}

// The ability card of the focused move (Tom's card picture): icons, name, Vibe and kind, target, cost, the move's words, a Detonation it would set off, Overpep.
function b3rCard(x,u,have,cols) {
  const S=x.S,c=b3rCost(x,have),ic=b3rIcons(x),names={a:u.name,p:blPartner(u)};
  const vid=S.vibe&&B3_VIBES[S.vibe]?S.vibe:null,vname=vid?b3VibeOf(vid).name:(S.id==='pick_me_up'?B3R_W.any:'');
  const desc=bxW(S.desc||S.short||'',names);
  // a living monster holding the Prime this move's flavor detonates
  let trig='';
  for(const fl of S.flavor||[]) for(const D of B3_DETONATIONS) if(D.flavor===fl) {
    const f=B3.F.foes.find(t=>b3Alive(t)&&t.st&&t.st[D.prime]);
    if(f&&!trig) { const eff=(D.effects||[]).map(e=>e.op==='status'&&B3_STATUS[e.id]?B3_STATUS[e.id].name:'').filter(Boolean);
      if(D.pips) eff.push(bxW(B3R_W.composure,{n:D.pips}));
      trig='<div class="cg"><img class="bolt" src="'+b3rImg('card-bolt')+'" alt=""><p>'+btEsc(B3R_W.trig)+' <b>'+btEsc(D.name)+'</b> '+btEsc(B3R_W.on)+' <b>'+btEsc(f.name)+'</b>'+(eff.length?' ('+btEsc(eff.join(' & '))+')':'')+'</p></div>'; }
  }
  let ov='';
  if(x.ov) { const O=B3_RULES.overpep;
    ov='<button type="button" class="rov'+(x.over?' on':'')+(x.ov.why&&!x.over?' no':'')+'" data-over="1" aria-pressed="'+!!x.over+'"><span class="rovh"><b>✦ '+btEsc(B3R_W.over)+'</b><i>'+btEsc(x.ov.cost+' '+B3_FORECAST.pepWord+' · '+bxW(B3R_W.rec,{n:O.rec}))+'</i></span>'
      +'<span class="rovt">'+btEsc(x.over?B3R_W.overOn:(x.ov.why?b3rSent(x.ov.why):B3_FORECAST.ovHint))+'</span></button>'; }
  const why=x.can.ok?'':'<p class="cw">'+btEsc(b3rSent(x.can.why))+'</p>';
  return '<div class="rc">'
    +'<div class="ctop"><span class="cwl">'+ic.map(f=>'<img src="'+b3rImg(f)+'" alt="">').join('')+'</span>'
    +'<span class="cn"><b>'+btEsc(x.name)+'</b><i>'+btEsc([vname,bxKind(x).replace(/^.* (\w+)$/,'$1').replace(/^\w/,m=>m.toUpperCase())].filter(Boolean).join(' · '))+'</i><i>'+btEsc(B3R_TGT[S.target]||'')+'</i></span>'
    +'<span class="cb '+c.cls+'"><b>'+btEsc(c.n)+'</b>'+(c.word===''?'':'<i>'+btEsc(B3_FORECAST.pepWord)+'</i>')+'</span></div>'
    +'<img class="cdv" src="'+b3rImg('card-divider')+'" alt="">'
    +'<p class="cd">'+btEsc(desc)+'</p>'+why+trig+ov
    +(x.can.ok?'<p class="rtap">'+btEsc(B3R_W.tapUse)+'</p>':'')+'</div>';
}

// The command menu as one column of pills (radialmenu2, Tom 12-05 03:04: "the initial menu ... should be done in the same style as the ability's page"):
// the command's own icon in the well, its word, the reason under it when it cannot be used now, and a chevron in the cap.
function b3rCmdPill(k,i) {
  const W=B3_FORECAST,st=b3CmdState(k),hi=B3.cmdSel===i&&B3.keys,rc=b3pOn()?(b3Rec()||null):null,recK=rc?(String(rc.skill).indexOf('ruckus:')===0?'combo':'moves'):null;
  const sub=!st.ok?'<i class="why">'+btEsc(b3rSent(st.why))+'</i>':recK===k?'<i class="why rec">'+btEsc(W.recTag)+'</i>':'';
  return '<div class="rp one cmd k-'+k+' '+(st.ok?'gold':'dark poor')+(hi?' hi':'')+'" data-cmd="'+k+'" role="button"'+(st.ok?'':' aria-disabled="true"')+' aria-label="'+btEsc(W.cmd[k])+'">'
    +'<span class="wl"><span class="ci">'+B3_CMD_ICON[k]+'</span></span><span class="nm"><b>'+btEsc(W.cmd[k])+'</b>'+sub+'</span><span class="cp"><b class="chev">›</b></span></div>';
}

function b3RenderRadial(g) {
  const el=b3RadEl(); if(!el) return;
  const u=B3.actor,fa=b3StoryFamBoxes(g)[u.key]; if(!fa) { b3RadHide(); return; }
  const cmd=B3.menu==='cmd',fresh=B3RAD.shownFor!==u.key+(cmd?':cmd':':moves'); if(fresh) { B3RAD.peek=null; B3RAD.ov=false; }
  const v=B3.view&&B3.view.u[u.key],have=v?v.pep:u.pep,pv=B3.pvNow,os=cmd?null:b3AimOpt(),af=os?os.units.filter(t=>t.side==='foe'):[];
  const cols=cmd?[{side:'inner',head:null,rows:B3_CMD.map((k,i)=>({cmd:k,ci:i}))}]:b3rColumns(u),P=B3RAD;
  const top=g.TB+P.TT+4,bottom=g.cards.y-8,cy=Math.max(top+P.HH+120,Math.min(bottom-120,fa.y+fa.h*.42));
  const xr0=fa.x-30;   // the inner column's right edge at the bow's middle
  let h='<div class="halo" style="left:'+(fa.cx-fa.w*1.05)+'px;top:'+(fa.feet-fa.w*.42)+'px;width:'+(fa.w*2.1)+'px;height:'+(fa.w*.84)+'px"></div>';
  const lay=[];
  cols.forEach((C,ci)=>{
    const R=P.R+ci*(P.PW+P.CG),xr=xr0-ci*(P.PW+P.CG),n=C.rows.length;
    let pillsH=n*P.PH+(n-1)*P.GAP,gap=P.GAP; const room=bottom-top-P.HH;
    if(pillsH>room) { gap=Math.max(1,(room-n*P.PH)/Math.max(1,n-1)); pillsH=n*P.PH+(n-1)*gap; }
    let y0=cy-pillsH/2; y0=Math.max(top+P.HH,Math.min(bottom-pillsH,y0));
    const rows=C.rows.map((r,k)=>{ const py=y0+k*(P.PH+gap),dy=py+P.PH/2-cy,dx=R-Math.sqrt(Math.max(0,R*R-dy*dy));
      let right=xr+dx; if(ci===0&&py+P.PH>fa.y+8&&py<fa.feet) right=Math.min(right,fa.x-8);   // never onto the acting member
      return {r,x:right-P.PW,y:py}; });
    lay.push({C,rows,y0,pillsH,xr,R,cy});
  });
  // arcs (Tom's beaded gold arcs): one along the left of each column, the small one between the inner column and the member
  lay.forEach((L,ci)=>{ const xs=L.rows.map(o=>o.x),mx=Math.min(...xs),bow=Math.max(...xs)-mx;
    h+='<img class="arc" src="'+b3rImg(ci?'arc-a':'arc-b')+'" alt="" style="left:'+(mx-16)+'px;top:'+(L.y0-6)+'px;width:'+Math.max(18,bow+20)+'px;height:'+(L.pillsH+12)+'px">'; });
  h+='<img class="arc sm" src="'+b3rImg('arc-small')+'" alt="" style="left:'+(fa.x-24)+'px;top:'+(fa.y+fa.h*.12)+'px;width:20px;height:'+(fa.h*.62)+'px">';
  // headers and pills
  lay.forEach(L=>{ const f=L.rows[0];
    if(L.C.head) h+='<div class="hdw" style="left:'+(f.x-14)+'px;top:'+(L.y0-P.HH)+'px;width:'+(P.PW+28)+'px">'+b3rHead(L.C.head)+'</div>';
    L.rows.forEach(o=>{ h+='<div class="rpw" style="left:'+o.x+'px;top:'+o.y+'px;width:'+P.PW+'px;height:'+P.PH+'px">'+(o.r.cmd?b3rCmdPill(o.r.cmd,o.r.ci):b3rPill(o.r,have,af,pv,u))+'</div>'; }); });
  // the turn title, left of the Main Vibe header and level with the Vibe's name (Tom 12-05 03:02); Back under it. Placed after render (b3rPlaceTitle).
  const ttl=bxW(B3_FORECAST.turnOf,{n:u.name});
  h+='<div class="tt"><span data-t="'+btEsc(ttl)+'">'+btEsc(ttl)+'</span></div>';
  if(!cmd) h+='<button type="button" class="bk" data-back="1">‹ '+btEsc(B3_FORECAST.back)+'</button>';
  // radialmenu3: the Overpep switch, beside Back, once Overpep is open for at least one move on the list
  if(!cmd&&B3.deck.some(x=>(!x.menu||x.menu==='moves')&&x.ov)) h+='<button type="button" class="ovt'+(B3RAD.ov?' on':'')+'" data-ovt="1" aria-pressed="'+B3RAD.ov+'" title="'+btEsc(B3RAD.ov?bxW(B3R_W.ovtOn,{n:B3_RULES.overpep.pep}):B3R_W.ovtOff)+'"><b>✦ '+btEsc(B3R_W.ovt)+'</b><span class="sw"><i></i></span></button>';
  // the ability card: after a tap and hold (or while the keys move the highlight), directly left of that move's pill
  const sel=B3.deck[B3.sel],hiO=cmd?null:lay.flatMap(L=>L.rows).find(o=>!o.r.lock&&o.r.i===B3.sel),showCard=!cmd&&sel&&sel.S&&hiO&&(B3RAD.peek===B3.sel||B3.keys);
  if(showCard) h+='<div class="rcw" data-cy="'+(hiO.y+P.PH/2)+'" style="left:'+Math.max(6,hiO.x-P.CARD-12)+'px;top:'+top+'px;width:'+P.CARD+'px">'+b3rCard(sel,u,have,cols)+'</div>';
  B3RAD.shownFor=u.key+(cmd?':cmd':':moves');
  el.innerHTML=h; el.className='on'+(fresh?' in':'')+(cmd?' cmdm':'');
  b3rPlaceTitle(el,lay,P,g);
  // the card: centred on its pill, kept between the turn bar and the party cards
  const cw=el.querySelector('.rcw');
  if(cw) { const ch=cw.offsetHeight,want=Number(cw.dataset.cy)-ch/2; cw.style.top=Math.max(g.TB+4,Math.min(g.cards.y-8-ch,want))+'px'; }
}

// The turn title: level with a pretend pill one step above the top of the inner column, ending 10 px left of it; Back (and the Overpep switch, left of Back)
// sit under the title, right-aligned with it. If they would run into the Minor Vibe header, they move up above that header instead.
function b3rPlaceTitle(el,lay,P,g) {
  const tt=el.querySelector('.tt'),bk=el.querySelector('.bk'),ot=el.querySelector('.ovt'),hds=el.querySelectorAll('.hdw'); if(!tt) return;
  // radialmenu3 (Tom 12-05 03:22: "Move Tom's turn up as if it were parallel with another pill that was above the top pill on the right side"): the title is level
  // with a pretend pill one step above the top of the inner column (above its header on the Moves list), 10 px left of where that pill would stand on the bow.
  const L0=lay[0],ih=L0.C.head?hds[0]:null,colTop=ih?L0.y0-P.HH:L0.y0,sy=colTop-P.GAP-P.PH,dyS=sy+P.PH/2-L0.cy;
  const sx=L0.xr+(L0.R-Math.sqrt(Math.max(0,L0.R*L0.R-dyS*dyS)))-P.PW;
  const rx=Math.min(sx-10,ih?L0.rows[0].x-14-10:Infinity),cy=sy+P.PH/2;   // never past the Main Vibe header's left edge, so Back and the switch stay clear of it
  const th=tt.offsetHeight,tw=tt.offsetWidth,bh=Math.max(bk?bk.offsetHeight:0,ot?ot.offsetHeight:0),bw=(bk?bk.offsetWidth:0)+(ot?ot.offsetWidth+8:0),gap=bk?6:0;
  let ty=cy-th/2;
  const oh=lay[1]&&lay[1].C.head?{x:lay[1].rows[0].x-14,y:lay[1].y0-P.HH,w:P.PW+28,h:P.HH}:null;
  const hits=t=>oh&&rx-Math.max(tw,bw)<oh.x+oh.w&&rx>oh.x&&t<oh.y+oh.h&&t+th+gap+bh>oh.y;
  if(hits(ty)) ty=oh.y-th-gap-bh-6;
  ty=Math.max(g.TB+4,ty);
  Object.assign(tt.style,{left:(rx-tw)+'px',top:ty+'px'});
  if(bk) Object.assign(bk.style,{left:(rx-bk.offsetWidth)+'px',top:(ty+th+gap+(bh-bk.offsetHeight)/2)+'px'});
  if(ot) Object.assign(ot.style,{left:(rx-bw)+'px',top:(ty+th+gap+(bh-ot.offsetHeight)/2)+'px'});   // the Overpep switch, left of Back
}
