'use strict';
// engine/b3-radial-dt.js: the Double Team screen of the radial menu (card c-doubleteam1, Tom 2026-12-05).
// Tom: "Build the Double Team menu in the Battle Lab radial menu": the first menu's Double Team entry opens ONE radial column in the first menu's style: a pair
// header (both portraits, both names, Bond rank and the pair's Bond title) and exactly two move tiles, Double Team (50%) and Super Double Team (100%).
// Where it shows: Battle Lab fights Tom opens with cfg.radial on a wide screen, like the rest of the radial menu (engine/b3-radial.js); the storybook Combo list
// stays for story fights and short or upright screens. The rules are not touched: b3RuckusPlan, b3Ruckus and b3ComboNumbers (engine/b3-ruckus.js) decide who can
// spend what; this file only reads them. The names come from b3RuckusName (the one source, engine/b3-ruckus.js). Every effect line is built from the pair's own
// data (data/b3-bonds.js, data/b3-bond-fx.js and the aura statuses of data/b3-bond-aura.js) at the pair's current Bond rank.
// Hooks into other files: b3RenderRadial calls b3RenderDT when B3.menu is 'combo'; b3RadTap calls b3dtTap; b3CmdPick opens the screen with b3dtOpen (engine/b3-command.js);
// the 'ruckus' beat of b3-play.js calls b3dtCross; b3IKey calls b3dtDetails and b3AimUnits b3dtAimAll (engine/b3-deck.js).
// A tile is Tom's Abilities tile (art/ui/radial3/tile-normal / tile-disabled with the navy cost cap), drawn S=.55 of the mockup's pixels so the three regions fit:
// the two damage flavors with an arrow, the name with its scope and effects, the Charge cost.

const B3DT={S:.55,PW:283,PH:68,GAP:6,CARD:300,pend:{},fl:{},FLASH:900,KEEP:20000};
const B3DT_W={
  scope:{double:'One monster',full:'Every monster'},
  charge:'Charge',noCharge:'Not enough Charge',needFam:'Needs a family member next on the turn bar.',nobody:'Nobody to hit',
  noPartner:'No family partner next',riderLater:'Rider from Bond II',more:'+{n} more',
  bond:['','Bond I','Bond II','Bond III'],
  who:{allies:'The family',foes:'Every monster',backFoes:'Back-row monsters'},
  state:'Set-up: {a} first, then {b}',
  left:'Charge left after: {n}%',
  lock:'Unlocked'
};
const B3DT_FLAV=['clobber','sizzle','drench','razzle','racket'];
const b3dtPct=x=>Math.round(x*100)+'%';
// The spec's printed words name the gauge in the old ways; the screen says Double Team (Tom, 12-05). Used on every pair line shown here.
function b3dtWords(t) {
  return String(t||'').replace(/Super Tag Team/g,b3RuckusName('full')).replace(/Tag Team Gauge|Ruckus Gauge/gi,b3RuckusName('double')+' gauge').replace(/Tag Team/g,b3RuckusName('double'))
    .replace(/Ruckus/g,b3RuckusName('double')+' Charge');
}
const b3dtClauses=t=>String(t||'').split(/,\s*(?:and\s+)?|\s+and\s+|\s+\+\s+/).map(s=>s.trim()).filter(Boolean);
const b3dtSent=t=>{ t=String(t||'').trim(); t=t[0]?t[0].toUpperCase()+t.slice(1):t; return /[.!?★]$/.test(t)?t:t+'.'; };

// Is the radial menu live on this screen? (the same tests as b3RadWant, without looking at which list is open)
function b3dtRadial() {
  const g=typeof B3SB!=='undefined'&&B3SB.on?B3SB.g:null;
  if(!g||g.mode!=='wide'||!B3.F||!B3.cfg||!B3.cfg.lab||!B3.cfg.radial||!B3.active||!B3.actor) return false;
  if(typeof b3Granted==='function'&&b3Granted()===B3.actor) return false;
  try { if(localStorage.getItem('aot-b3-radial')==='off') return false; } catch(e) {}
  return true;
}

// ---------- The pair: who is next, the Bond, the title, the two halves ----------
// {u, partner (a family member next on the turn bar, else null), next (the next unit either way), row, rank, title, A, B (A is the Set-Up partner), flav:[half 1, half 2],
//  kinds:{double|full:{k, i, x, cost, ok, reason, N}}, shared (one reason for both tiles, or '')}
function b3dtFacts(u) {
  const F=B3.F,nx=b3TurnOrder(F).find(x=>x!==u)||null,pp=nx&&nx.side==='party'&&!nx.ko?nx:null,row=pp?b3BondRow(u.id,pp.id):null;
  const rank=row?b3BondOf(F,u,pp):1,base=row?b3BondTitle(row,rank):'',title=row?(typeof b3SkinTitle==='function'?b3SkinTitle(u.id,pp.id,rank,base)||base:base):'';
  const A=row?(u.id===row.set?u:pp):null,B=row?(A===u?pp:u):null,flav=A&&B?[b3ComboFlavor(A),b3ComboFlavor(B)]:[];
  const X={u,partner:row?pp:null,next:nx,row,rank,title,A,B,flav,kinds:{},shared:''};
  if(!row) X.shared=B3DT_W.needFam;
  for(const k of ['double','full']) {
    const i=B3.deck.findIndex(x=>x.ruckus===k),x=B3.deck[i]; if(!x) continue;
    const cost=b3RuckusCost(k),N=row?b3ComboNumbers(F,u,pp,k):null;
    let reason='';
    if(!x.can.ok) reason=!row?'':F.ruckus<cost?B3DT_W.noCharge:/nobody/i.test(x.can.why)?B3DT_W.nobody:b3dtSent(x.can.why).replace(/\.$/,'');
    X.kinds[k]={k,i,x,cost,ok:!!x.can.ok,reason,N};
  }
  return X;
}

// ---------- What the pair's move does at its current Bond rank ----------
function b3dtRiderText(X) { return X.rank>=2&&X.row&&X.row.rider?b3dtWords(X.row.rider.text):''; }
// A cast op of a Super Double Team (the first thing it does, before the aura), in plain words
function b3dtCast(c) {
  const who={allies:'the family',foes:'every monster'}[c.to]||'',nm=id=>((typeof B3_STATUS!=='undefined'&&B3_STATUS[id])||{}).name||id;
  if(c.op==='heal') return 'Heals '+who+' '+b3dtPct(c.pct)+' Max HP';
  if(c.op==='shield') return 'Shields '+who+' for '+b3dtPct(c.pct)+' Max HP';
  if(c.op==='prime') return 'Sets '+nm(c.id)+' on '+who;
  if(c.op==='status') return nm(c.id)+' on '+who+(c.n?' for '+c.n+' turns':'');
  if(c.op==='interrupt') return 'Cancels every charge-up and wind-up';
  return '';
}
// {rounds, cast:[words], lines:[{to, who, text, n, unit}]} for the pair's aura at its Bond rank (the statuses are the real ones the spend puts on)
function b3dtAura(X) {
  const FX=(typeof B3_BOND_FX!=='undefined'&&X.row&&B3_BOND_FX[X.row.no])||null,A=FX&&FX.aura; if(!A) return null;
  const r3=X.rank>=3,st=(r3&&A.st3?A.st3:A.st)||[],cast=(r3&&A.cast3?A.cast3:A.cast)||[];
  return {rounds:(A.rounds&&A.rounds[r3?1:0])||B3_RULES.combo.auraRounds,cast:cast.map(b3dtCast).filter(Boolean),
    lines:st.map(e=>{ const S=B3_STATUS[e.id]||{},d=S.dur||{}; return {to:e.to,who:B3DT_W.who[e.to]||'',text:b3dtWords(String(S.desc||'').replace(/^Bond III\.\s*/,'')),n:d.n||e.n||2,unit:d.unit||'round'}; })};
}
// The tile's two short lines: the scope and the effects
function b3dtShort(X,k) {
  const sc=B3DT_W.scope[k];
  if(!X.row) return {sc,ef:''};
  if(k==='double') {
    const t=b3dtRiderText(X); if(!t) return {sc,ef:B3DT_W.riderLater};
    const c=b3dtClauses(t);
    return {sc,ef:'Rider: '+c[0]+(c.length>1?' '+bxW(B3DT_W.more,{n:c.length-1}):'')+(X.rank>=3?'. 1 Pep back':'')};
  }
  const A=b3dtAura(X); if(!A) return {sc,ef:''};
  const first=A.lines[0]?A.lines[0].text:(A.cast[0]||'');
  return {sc,ef:'Aura '+A.rounds+' rounds: '+first.replace(/\.$/,'')+(A.lines.length>1?' '+bxW(B3DT_W.more,{n:A.lines.length-1}):'')};
}

// ---------- Drawing ----------
const b3dtFxImg=f=>b3r3Img('fx-'+(B3R_FX[f]?f:'clobber'));
function b3dtStars(rank) { let s=''; for(let k=1;k<=3;k++) s+='<img src="'+b3r3Img(k<=rank?'star-on':'star-off')+'" alt="">'; return s; }
// The pair header: the first menu's nameplate (art/ui/radial3/plate with the cream portrait badges drawn by the game), both portraits, both names, and in the gold strip the Bond rank (stars) and the Bond title
function b3dtHead(X) {
  const face=id=>{ const s=btPortrait(id); return '<span class="pf">'+(s?'<img src="'+s+'" alt="">':'<b>'+btEsc(String(id).charAt(0).toUpperCase())+'</b>')+'</span>'; };
  const nm=(X.u.name+(X.partner?' + '+X.partner.name:'')).toUpperCase(),fit=nm.length>15?' xs':nm.length>12?' sm':'';
  const T=X.partner?X.title:B3DT_W.noPartner,tl=T.length>30?' xs':T.length>24?' sm':'';
  const strip=X.partner?'<span class="hsx" aria-label="'+btEsc(B3DT_W.bond[X.rank]+': '+X.title)+'"><span class="st">'+b3dtStars(X.rank)+'</span><i class="'+tl.trim()+'">'+btEsc(T)+'</i></span>'
    :'<span class="hsx none"><i>'+btEsc(T)+'</i></span>';
  return '<div class="hd pair"><i class="hpl"></i><span class="pfs'+(X.partner?' two':'')+'">'+face(X.u.id)+(X.partner?face(X.partner.id):'')+'</span><b class="hn'+fit+'">'+btEsc(nm)+'</b>'+strip+'</div>';
}
// One tile (data-i is its place in the deck, so tap, hold and the keys work as on an Abilities tile)
function b3dtTile(X,k,hi) {
  const K=X.kinds[k]; if(!K) return '';
  const on=K.ok,state=on?'normal':'disabled',fl=X.flav,full=k==='full',S=b3dtShort(X,k);
  const wells=fl.length?fl.map(f=>on?B3R_FX[f]||B3R_FX.clobber:B3R_FC.off):[B3R_FC.off];
  const icons=fl.length?'<img class="cr" src="'+b3dtFxImg(fl[0])+'" alt=""><svg class="ar" viewBox="0 0 14 10" aria-hidden="true"><path d="M1.5 5h9M7.5 1.5L11.5 5l-4 3.5" fill="none" stroke="#F6E2CC" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg><img class="cr" src="'+b3dtFxImg(fl[1])+'" alt="">'
    :'<img class="cr one" src="'+b3r3Img('ic-combo')+'" alt="">';
  const nameOn=B3DT.fl[k]&&performance.now()-B3DT.fl[k]<B3DT.FLASH,fs=nameOn?' flash" style="animation-delay:-'+((performance.now()-B3DT.fl[k])/1000).toFixed(2)+'s':'';
  const rays=full?'<svg class="rays" viewBox="0 0 283 68" aria-hidden="true"><g stroke="#F2C255" stroke-linecap="round" fill="none" opacity=".85">'
    +[-60,-40,-20,0,20,40,60].map(a=>{ const r=a*Math.PI/180,l=a%40?9:13; return '<path d="M'+(221-Math.cos(r)*5).toFixed(1)+' '+(34+Math.sin(r)*10).toFixed(1)+'L'+(221-Math.cos(r)*(5+l)).toFixed(1)+' '+(34+Math.sin(r)*(10+l*1.7)).toFixed(1)+'" stroke-width="1.8"/>'; }).join('')
    +'</g><g fill="#F0B63C"><path d="M64 7l1.6 3.2 3.2 1.6-3.2 1.6L64 16.6l-1.6-3.2-3.2-1.6 3.2-1.6z"/><path d="M205 59l1.3 2.6 2.6 1.3-2.6 1.3L205 66.8l-1.3-2.6-2.6-1.3 2.6-1.3z"/><path d="M212 7l1.1 2.2 2.2 1.1-2.2 1.1L212 13.6l-1.1-2.2-2.2-1.1 2.2-1.1z"/></g></svg>':'';
  const why=!on&&K.reason?'<i class="why">'+btEsc(K.reason)+'</i>':'';
  return '<div class="rp dt '+k+(on?' on':' off')+' '+state+(hi?' hi':'')+(full?' sup':'')+fs+'" data-i="'+K.i+'" data-dt="'+k+'" role="button" aria-pressed="'+hi+'"'+(on?'':' aria-disabled="true"')+' aria-label="'+btEsc(b3RuckusName(k)+(why?': '+K.reason:''))+'">'
    +b3rTile(state,wells)+rays+'<img class="hands" src="'+b3r3Img('ic-combo')+'" alt="">'
    +'<span class="wl dtw">'+icons+'</span>'
    +'<span class="nm"><b>'+btEsc(b3RuckusName(k))+'</b><i class="dsc">'+btEsc(S.sc)+'</i>'+(S.ef?'<i class="ef">'+btEsc(S.ef)+'</i>':'')+why+'</span>'
    +'<span class="cp"><b>'+K.cost+'%</b><i>'+btEsc(B3DT_W.charge)+'</i></span></div>';
}

// ---------- The card (tap and hold, or the keys' highlight) ----------
function b3dtCard(X,k) {
  const F=B3.F,K=X.kinds[k],u=X.u,full=k==='full',nm=b3RuckusName(k),li=(h,t)=>'<li>'+(h?'<b>'+btEsc(h)+'</b> ':'')+btEsc(t)+'</li>',sec=(h,items)=>items.length?'<div class="cs"><h4>'+btEsc(h)+'</h4><ul>'+items.join('')+'</ul></div>':'';
  const R=B3_RULES,fn=f=>(B3_FLAVORS[f]||{}).name||f;
  const top='<div class="ctop"><span class="cwl">'+(X.flav.length?X.flav.map(f=>'<img src="'+b3dtFxImg(f)+'" alt="">').join(''):'<img src="'+b3r3Img('ic-combo')+'" alt="">')+'</span>'
    +'<span class="cn"><b>'+btEsc(nm)+'</b><i>'+btEsc(X.partner?u.name+' + '+X.partner.name+' · '+B3DT_W.bond[X.rank]:u.name)+'</i></span>'
    +'<span class="cb"><b>'+K.cost+'%</b><i>'+btEsc(B3DT_W.charge)+'</i></span></div><img class="cdv" src="'+b3rImg('card-divider')+'" alt="">';
  if(!X.partner) return '<div class="rc dtc">'+top+'<p class="cd">'+btEsc(nm+' needs a family member next on the turn bar. '+(X.next?X.next.name+' is next.':''))+'</p>'
    +'<p class="cw">'+btEsc(X.shared)+'</p></div>';
  const N=K.N,pp=X.partner,a=X.A,b=X.B,atk=Math.round(b3ComboAttack(a,b)),pv=B3.sel===K.i&&B3.pvNow&&B3.pvNow.P,left=Math.max(0,Math.round(pv?F.ruckus+pv.ruckus:F.ruckus-K.cost));
  const desc=(full?'Both strike every monster':'Both strike one monster')+' instead of '+u.name+'’s action. No Pep cost; '+pp.name+' keeps their turn.';
  const A=full?b3dtAura(X):null,rider=!full?b3dtRiderText(X):'';
  const always=[li('Damage','Combined Attack '+atk+' x '+N.mult+', split in two halves: '+fn(X.flav[0])+' first, then '+fn(X.flav[1])+(full?'. Area share '+b3dtPct(R.aoeShare)+'.':'.'))];
  if(full&&A) { for(const c of A.cast) always.push(li('At once',c+'.')); for(const l of A.lines) always.push(li(l.who+', '+l.n+' '+l.unit+(l.n>1?'s':''),b3dtSent(l.text))); }
  else if(rider) always.push(li('Rider',b3dtSent(rider)));
  else always.push(li('Rider',B3DT_W.riderLater+'.'));
  if(!full&&X.rank>=3) always.push(li('Pep back','1 Pep to both '+a.name+' and '+b.name+'.'));
  const some=[li('Priming','Half 1 ('+fn(X.flav[0])+') can Prime a monster, and half 2 ('+fn(X.flav[1])+') can set off that Detonation.')];
  const caps=[li('Composure','At most '+N.pips+' pips for the whole action.'),li('Pep refunds','Count toward the '+R.pep.refundCap+' a round cap.'),li('When','Needs '+K.cost+'% and '+pp.name+' next on the turn bar; '+left+'% left after.')];
  // what this Bond rank gives, and what the next rank adds (the numbers are the rules' own: B3_RULES.combo)
  const rk=full?R.combo.sup:R.combo.tag,FXa=(typeof B3_BOND_FX!=='undefined'&&X.row&&B3_BOND_FX[X.row.no]||{}).aura||{},nr=X.rank;
  const give=[N.mult+' x damage','up to '+N.pips+' pips'];
  if(full) give.push('the pair’s aura'+(nr>=3&&(FXa.st3||FXa.cast3)?' at its Bond III strength':'')); else { if(nr>=2) give.push('the pair’s rider'); if(nr>=3) give.push('1 Pep back to both'); }
  const add=[]; if(nr<3) { const m2=rk.mult[nr],p2=rk.pips[nr]; if(m2!==N.mult) add.push(m2+' x damage'); if(p2!==N.pips) add.push('up to '+p2+' pips');
    if(!full&&nr===1) add.push('the pair’s rider'); if(!full&&nr===2) add.push('1 Pep back to both'); if(full&&nr===2&&(FXa.st3||FXa.cast3)) add.push('a stronger aura'); }
  const bond=[li(B3DT_W.bond[X.rank],give.join(', ')+'.'+(add.length?' Bond '+(nr===1?'II':'III')+' adds '+add.join(', ')+'.':''))];
  return '<div class="rc dtc">'+top+'<p class="cd">'+btEsc(desc)+'</p>'+(K.ok?'':'<p class="cw">'+btEsc(K.reason||b3dtSent(K.x.can.why))+'</p>')
    +sec('Always',always)+sec('Only sometimes',some)+sec('Limits and use',caps)+sec('Bond rank',bond)+'</div>';
}

// ---------- The screen ----------
function b3RenderDT(g) {
  const el=b3RadEl(); if(!el) return;
  const u=B3.actor,fa=b3StoryFamBoxes(g)[u.key]; if(!fa) { b3RadHide(); return; }
  const P=B3RAD,D=B3DT,tag=u.key+':combo',fresh=P.shownFor!==tag; if(fresh) { P.peek=null; P.ov=false; }
  const X=b3dtFacts(u),now=performance.now();
  // a gauge that just crossed a mark flashes the tile that became usable (once, about 0.9 s; the animation goes on across the redraws of this screen)
  for(const k of ['double','full']) if(D.pend[k]&&now-D.pend[k]>D.KEEP) delete D.pend[k]; else if(D.pend[k]&&X.kinds[k]&&X.kinds[k].ok) { D.fl[k]=now; delete D.pend[k]; }
  const top=g.TB+P.TT+6,bottom=g.cards.y-8,note=X.shared?26:0,pillsH=2*D.PH+D.GAP,hdH=P.HH-6,total=pillsH+note;
  const cy=Math.max(top+hdH+total/2,Math.min(bottom-total/2-34,fa.y+fa.h*.42)),y0=Math.max(top+hdH,Math.min(bottom-total-34,cy-pillsH/2));
  const xr=fa.x-54,R=P.R,rows=[0,1].map(k=>{ const py=y0+k*(D.PH+D.GAP),dy=py+D.PH/2-cy,dx=R-Math.sqrt(Math.max(0,R*R-dy*dy)),right=Math.min(xr+dx,fa.x-8); return {k:k?'full':'double',x:right-D.PW,y:py}; });
  P.halo=null; b3rPlaceHalo(u,fa,g);
  const hi=B3.deck[B3.sel]&&B3.deck[B3.sel].ruckus||null,L={rows:rows,y0:y0,pillsH:pillsH};
  let h='';
  const sv=P.PW; P.PW=D.PW; h+=b3rBracket(L,false)+b3rBracket(L,true,fa); P.PW=sv;
  h+='<div class="hdw dtw" style="left:'+(rows[0].x-30)+'px;top:'+(y0-hdH-2)+'px">'+b3dtHead(X)+'</div>';
  rows.forEach(o=>{ h+='<div class="rpw dtt" style="left:'+o.x+'px;top:'+o.y+'px;width:'+D.PW+'px;height:'+D.PH+'px">'+b3dtTile(X,o.k,hi===o.k)+'</div>'; });
  if(X.shared) h+='<div class="dtn" style="left:'+rows[1].x+'px;top:'+(rows[1].y+D.PH+5)+'px;width:'+D.PW+'px">'+btEsc(X.shared)+'</div>';
  const last={x:rows[1].x,y:rows[1].y+note},lay=[{rows:[rows[0],last],y0:y0,pillsH:pillsH}];
  h+=b3rControls(lay,Object.assign({},P,{PW:D.PW,PH:D.PH}),g,false);
  const sel=B3.deck[B3.sel],hiO=hi&&rows.find(o=>o.k===hi),showCard=sel&&sel.ruckus&&hiO&&(P.peek===B3.sel||B3.keys);
  if(showCard) { const rt=rows[0].x-58,w=Math.min(D.CARD,rt-6); h+='<div class="rcw dtcw" data-cy="'+(hiO.y+D.PH/2)+'" style="left:'+Math.max(6,rt-w)+'px;top:'+top+'px;width:'+w+'px">'+b3dtCard(X,sel.ruckus)+'</div>'; }
  P.shownFor=tag; el.innerHTML=h; el.className='on dtm'+(fresh?' in':'');
  const cw=el.querySelector('.rcw');
  if(cw) { const ch=cw.offsetHeight,room=g.cards.y-8-(g.TB+4),want=Number(cw.dataset.cy)-ch/2; cw.style.top=Math.max(g.TB+4,Math.min(g.cards.y-8-Math.min(ch,room),want))+'px'; if(ch>room) cw.style.maxHeight=room+'px'; }
}

// ---------- Input ----------
// The first menu's Double Team entry opens this screen with the cursor on Double Team, whatever the gauge says (a tile that cannot be used is inspected, not hidden).
function b3dtOpen() {
  if(!b3dtRadial()||!B3.deck.some(x=>x.ruckus==='double')) return false;
  B3.cmdSel=B3_CMD.indexOf('combo'); B3.menu='combo'; B3.sel=-1; B3.over=null; B3.look=null; B3.note=''; B3.aimK=null; BL.shown=false; b3Sfx('select');
  const i=B3.deck.findIndex(x=>x.ruckus==='double'); if(i>=0) { B3.sel=i; b3AimDefault(B3.deck[i]); }
  b3Render(); return true;
}
// One tap: use the tile (aimed at the monster tapped before, like an Abilities tile). A tile that cannot be used makes the "no" sound and opens its card instead.
function b3dtTap(i) {
  if(B3RAD.swallow) { B3RAD.swallow=false; return; }
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck'||!B3.deck[i]) return;
  const look=B3.look,e=B3.deck[i]; B3RAD.peek=null;
  const aimLook=()=>{ if(!look) return; const os=e.opts||[]; let k=os.findIndex(o=>o.units[0]&&o.units[0].key===look); if(k<0) k=os.findIndex(o=>o.units.some(t=>t.key===look)); if(k>=0&&!os[k].no) B3.aimK=os[k].key; };
  if(B3.sel!==i) { b3Select(i); aimLook(); }
  if(!e.can.ok) { b3Sfx('nope'); B3RAD.peek=i; b3Render(); return; }
  b3Use();
}
// The keys' details action (I, the pad's Y) shows the card of the highlighted tile.
function b3dtDetails() {
  if(B3.menu!=='combo'||!b3dtRadial()) return false;
  if(B3.sel<0) { const i=B3.deck.findIndex(x=>x.ruckus==='double'); if(i>=0) b3Select(i); }
  B3RAD.peek=B3.sel; b3Sfx('move'); b3Render(); return true;
}
// Double Team's Super tile hits every monster, so its aim marks them all (the Combo list never did). Radial menu only.
function b3dtAimAll() {
  if(!B3.cfg||!B3.cfg.radial) return null;
  const e=b3Entry(); return e&&e.ruckus==='full'&&e.can.ok?b3Live(B3.F,'foe').map(t=>t.key):null;
}

// ---------- The gauge (b3RenderCombo calls this with its element and the stored percent) ----------
// A gain that carries the gauge over 50 or 100 (engine/b3-play.js, the 'ruckus' beat): the tile flashes once when this screen next shows it as usable (the gauge animates its own crossings, engine/b3-gauge.js). Nothing is saved.
function b3dtCross(prev,now) {
  if(!B3.cfg||!B3.cfg.radial) return;
  const R=B3_RULES.ruckus,t=performance.now(); 
  for(const p of [['double',R.doubleTeam],['full',R.full]]) if(prev<p[1]&&now>=p[1]) { B3DT.pend[p[0]]=t; }
}
