'use strict';
// engine/b3-radial.js — the radial ability menu (card c-radialmenu1, Tom 2026-12-05).
// Tom: "implement a new ability menu system laid out like the above, but using totally different graphics ... the abilities should be in a vertical
// radial layout like in the screenshot, with the minor vibe abilities on the outside and main vibe abilities on the inside, each with a header ...
// so i can view in battle lab."
// Where it shows: Battle Lab fights Tom opens (cfg.lab and cfg.radial, set by b3LabGo) on a wide screen (Duo unfolded sideways, desktop), for the Moves list only. Story fights, the Combo and
// Items lists, a free Skill's list and the upright and short screens keep the storybook list (engine/b3-book.js b3RenderList), which hands over here.
// Layout, in design pixels of #b3-bar: two curved columns of pills directly LEFT of the acting member, bowed around them (the middle pill farthest out,
// as in Tom's screenshot). Inner column: the Main Vibe (its Basic, its Skills, the Rank locks). Outer column: the Minor Vibe(s); Pick-Me-Up sits at the
// foot of the outer column, or of the inner one when there is no Minor Vibe. Each column has a header (the Vibe's icon, name, Rank title, Rank stars).
// Over them the turn title; under the acting member Tom's halo. Tap a pill to focus it (the ability card opens beside the columns); tap it again to use it.
// Graphics: art/ui/radial/ (cut from Tom's pictures in art/raw/ui-radial/ by tools/radial/cut_assets.py). Every rule and number comes from the deck
// (B3.deck, engine/b3-deck.js) and the preview (b3Preview); nothing here changes a rule.

const B3RAD={PW:196,PH:48,GAP:6,CG:28,R:430,HH:52,TT:40,CARD:212};   // pill width and height, gap between pills, gap between columns, the bow's radius, header and title heights, card width
const B3R_ART='art/ui/radial/';
const B3R_V='radialmenu1';
// The flavor icons from Tom's collection; a support move that heals shows the green cross instead of the heart
const B3R_FL={clobber:'fl-clobber',sizzle:'fl-sizzle',drench:'fl-drench',razzle:'fl-razzle',racket:'fl-racket',support:'fl-support'};
const B3R_TGT={foe:'One foe',ally:'One family member',family:'One family member',self:'Self',random_foes:'Random foes',all_foes:'All foes',ko_ally:'A knocked-out member',
  adjacent_allies:'The members beside',field:'The whole field',ally_pair:'Two family members',family_or_ko:'One family member',foe_row:'Enemy row',either:'Anyone',foe_front:'Front row',whole_family:'Whole family'};
const B3R_W={main:'Main Vibe',minor:'Minor Vibe',any:'Anytime',locked:'Unlocks at Rank {n}',trig:'Triggers',on:'on',over:'Overpep Upgrade',overOn:'Overpep is ON',
  tapAgain:'Tap again to use',composure:'−{n} Composure',rec:'{n}t Rec'};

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
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck'||!B3.actor||B3.menu!=='moves') return false;
  if(b3Granted()===B3.actor) return false;   // a free Skill's list keeps the storybook list
  try { if(localStorage.getItem('aot-b3-radial')==='off') return false; } catch(e) {}
  return true;
}
function b3RadEl() {
  let el=$('b3-rad'); const bar=$('b3-bar'); if(!bar) return null;
  if(!el) { el=document.createElement('div'); el.id='b3-rad'; bar.appendChild(el); }
  return el;
}
function b3RadHide() { const el=$('b3-rad'); if(el&&el.innerHTML) { el.innerHTML=''; el.className=''; } B3RAD.shownFor=null; }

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
  return '<div class="rp '+c.cls+(ic.length<2?' one':'')+(hi?' hi':'')+(poor?' poor':'')+(x.over?' ovon':'')+'" data-i="'+i+'" role="button" aria-pressed="'+hi+'" aria-label="'+btEsc(x.name)+'">'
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
    +(x.can.ok?'<p class="rtap">'+btEsc(B3R_W.tapAgain)+'</p>':'')+'</div>';
}

function b3RenderRadial(g) {
  const el=b3RadEl(); if(!el) return;
  const u=B3.actor,fa=b3StoryFamBoxes(g)[u.key]; if(!fa) { b3RadHide(); return; }
  const v=B3.view&&B3.view.u[u.key],have=v?v.pep:u.pep,pv=B3.pvNow,os=b3AimOpt(),af=os?os.units.filter(t=>t.side==='foe'):[];
  const cols=b3rColumns(u),P=B3RAD;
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
    lay.push({C,rows,y0,pillsH,xr});
  });
  // arcs (Tom's beaded gold arcs): one along the left of each column, the small one between the inner column and the member
  lay.forEach((L,ci)=>{ const xs=L.rows.map(o=>o.x),mx=Math.min(...xs),bow=Math.max(...xs)-mx;
    h+='<img class="arc" src="'+b3rImg(ci?'arc-a':'arc-b')+'" alt="" style="left:'+(mx-16)+'px;top:'+(L.y0-6)+'px;width:'+Math.max(18,bow+20)+'px;height:'+(L.pillsH+12)+'px">'; });
  h+='<img class="arc sm" src="'+b3rImg('arc-small')+'" alt="" style="left:'+(fa.x-24)+'px;top:'+(fa.y+fa.h*.12)+'px;width:20px;height:'+(fa.h*.62)+'px">';
  // headers and pills
  lay.forEach(L=>{ const f=L.rows[0];
    if(L.C.head) h+='<div class="hdw" style="left:'+(f.x-14)+'px;top:'+(L.y0-P.HH)+'px;width:'+(P.PW+28)+'px">'+b3rHead(L.C.head)+'</div>';
    L.rows.forEach(o=>{ h+='<div class="rpw" style="left:'+o.x+'px;top:'+o.y+'px;width:'+P.PW+'px;height:'+P.PH+'px">'+b3rPill(o.r,have,af,pv,u)+'</div>'; }); });
  // the turn title, over the columns, ending at the inner column's right edge
  const allX=lay.flatMap(L=>L.rows.map(o=>o.x)),left=Math.min(...allX),hy=Math.min(...lay.map(L=>L.y0-P.HH));
  const ttl=bxW(B3_FORECAST.turnOf,{n:u.name});
  h+='<div class="tt" style="left:'+left+'px;width:'+(xr0-left)+'px;top:'+(hy-P.TT)+'px"><span data-t="'+btEsc(ttl)+'">'+btEsc(ttl)+'</span></div>';
  h+='<button type="button" class="bk" data-back="1" style="left:'+(xr0-64)+'px;top:'+(hy-P.TT-26)+'px">‹ '+btEsc(B3_FORECAST.back)+'</button>';
  // the focused move's card, left of the columns, level with its pill
  const sel=B3.deck[B3.sel],hiO=lay.flatMap(L=>L.rows).find(o=>!o.r.lock&&o.r.i===B3.sel);
  if(sel&&hiO&&sel.S) h+='<div class="rcw" data-cy="'+(hiO.y+P.PH/2)+'" style="left:'+Math.max(6,left-P.CARD-14)+'px;top:'+top+'px;width:'+P.CARD+'px">'+b3rCard(sel,u,have,cols)+'</div>';
  const fresh=B3RAD.shownFor!==u.key; B3RAD.shownFor=u.key;
  el.innerHTML=h; el.className='on'+(fresh?' in':'');
  // the card: centred on its pill, kept between the turn bar and the party cards
  const cw=el.querySelector('.rcw');
  if(cw) { const ch=cw.offsetHeight,want=Number(cw.dataset.cy)-ch/2; cw.style.top=Math.max(g.TB+4,Math.min(g.cards.y-8-ch,want))+'px'; }
}
