'use strict';
// engine/b3-repick.js — Battle 3, stage 22 chapter 20: the screen side of the last fight's "pick your four again" (rules: engine/b3-last.js b3Repick).
// When a phase ends and the fight has a bench (`reserve`), b3Flow stops here: a panel lists all eight (who is in, who is on the bench, the HP and Pep each would
// come back with, FRESH for a newcomer), the player taps four, CONTINUE swaps them in, and the fight goes on. In an auto fight (the Lab's Rose Mode test, the chapter test) the
// rules pick for the player (b3RepickAuto). Nothing here touches a rule: the page only asks b3Repick for what the player chose.
const B3R={pick:null,box:null};

// Called by b3Flow when the rules say the player may pick again. Returns true when it took over the flow (the page, or an auto pick, carries on from here).
function b3RepickStart() {
  const F=B3.F; if(!F||!F.repick||F.over) return false;
  if(B3.cfg.auto||B3.cfg.autoRepick) { const r=b3RepickAuto(F); if(r.ok) b3RepickPlay(r.beats); else { F.repick=null; return false; } return true; }
  B3.ui='busy'; battle.state='busy'; B3.actor=null;
  B3R.pick=F.party.map(p=>p.id);
  b3RepickOpen();
  return true;
}
// The page is the mock's "Pick your four" (card c-b3port4, R27): a parchment panel in the design layer with eight tiles (face, name, IN NOW, BENCH or FRESH, HP, Pep, a tick on the
// chosen), Continue or "Pick n more". The bench's faces are loaded before it opens, so no tile circle is blank on its first paint (Tom 11-30 19:48).
function b3RepickFaces(L,done) {
  let n=L.length,fin=false; const end=()=>{ if(fin) return; fin=true; clearTimeout(t); done(); },t=setTimeout(end,1500),one=()=>{ if(--n<=0) end(); };
  if(!n) { end(); return; }
  for(const r of L) { const u=btPortrait(r.id); if(!u) { one(); continue; } const im=new Image(); im.onload=one; im.onerror=one; im.src=u; }
}
function b3RepickOpen() {
  const F=B3.F,host=$('b3-bar'); if(!host) return;
  b3RepickClose();
  const seats=F.party.length,box=document.createElement('div'); box.id='b3-repick'; box.className='pn'; box.setAttribute('role','dialog'); box.setAttribute('aria-label',B3_FORECAST.repickTitle); B3R.box=box;
  b3RepickFaces(b3RepickList(F),()=>{
    if(B3R.box!==box||!B3.active) return;
    host.appendChild(box); b3RepickRender(seats);
  });
}
function b3RepickRender(seats) {
  const F=B3.F,box=B3R.box,g=B3SB.g; if(!box||!g) return;
  seats=seats||F.party.length;
  const W=B3_FORECAST,L=b3RepickList(F),full=B3R.pick.length===seats;
  box.className='pn on';
  box.innerHTML=blFR('f-panel')+'<h3>'+W.repickTitle+'</h3><p class="rps">'+bxW(W.repickSub,{n:F.repick.phase})+'<br>'+bxW(W.repickNew,{pep:b3StartPep(F.cfg)})+'</p><div class="rpg">'+L.map(r=>{
    const on=B3R.pick.includes(r.id),tag=r.fresh?W.repickFresh:r.here?W.repickIn:W.repickBench;
    const hpt=r.ko?W.knockedOut:r.fresh?W.fullHp2:r.hp+'/'+r.maxHp+' HP',im=btPortrait(r.id);
    return '<button type="button" class="rpt rp-m'+(on?' on':'')+(!on&&full?' dim':'')+(r.ko?' ko':'')+'" data-id="'+btEsc(r.id)+'" aria-pressed="'+on+'"><span class="f">'+(im?'<img alt="" src="'+im+'">':'')+'</span><b>'+btEsc(r.name)+'</b>'
      +'<em class="'+(r.fresh?'fr2':'')+'">'+tag+'</em><span class="rh">'+hpt+'</span><span class="rh">'+r.pep+' '+W.pepWord+'</span>'+(on?'<i class="ck"></i>':'')+'</button>'; }).join('')
    +'</div><button class="cont rp-go" type="button"'+(full?'':' disabled')+'>'+(full?W.cont:bxW(W.repickMore,{n:seats-B3R.pick.length}))+'</button>';
  for(const el of box.querySelectorAll('.rp-m')) el.addEventListener('click',()=>{ const id=el.dataset.id,i=B3R.pick.indexOf(id);
    if(i>=0) B3R.pick.splice(i,1); else if(B3R.pick.length<seats) B3R.pick.push(id); else { b3Sfx('nope'); return; }
    b3Sfx('select'); b3RepickRender(seats); });
  box.querySelector('.rp-go').addEventListener('click',b3RepickDone);
  const w=Math.min(600,g.W-2*g.pad-g.sf.l-g.sf.r); box.style.width=w+'px'; box.style.left=(g.W/2-w/2)+'px'; box.style.top='0px'; box.style.top=Math.max(g.y0,(g.H-box.offsetHeight)/2)+'px';
}
function b3RepickClose() { if(B3R.box&&B3R.box.parentNode) B3R.box.parentNode.removeChild(B3R.box); B3R.box=null; }
function b3RepickDone() {
  const F=B3.F; if(!F||!F.repick||B3R.pick.length!==F.party.length) return;
  const r=b3Repick(F,B3R.pick.slice());
  if(!r.ok) { b3Sfx('nope'); return; }
  b3RepickClose(); b3RepickPlay(r.beats);
  // R27: the tag-in banner, the list folded (the swap plays with nobody choosing); the names are those who come in
  const rp=r.beats.find(x=>x.t==='repick'),nm=rp?rp.inn.map(k=>b3Name(k)):[];
  if(typeof coRibbon==='function') b3After(.05,()=>coRibbon(nm.length?(nm.length>1?B3_FORECAST.tagIn:B3_FORECAST.tagIn1).replace('{n}',nm.join(' and ')):B3_FORECAST.sameFour,'herald'));
}
// The swap is played (the new faces walk in), then the fight waits for the newcomers' pictures, 5 seconds at most, like the opening does.
function b3RepickPlay(beats) {
  b3Play(beats,()=>{
    if(!B3.active) return;
    b3ViewSync(); b3LayoutFoes(); b3RenderCards(); b3RenderBar();
    if(typeof paintedFightReady==='function') paintedTick();
    const t0=performance.now(),go=()=>{ if(!B3.active) return; if(typeof paintedFightReady==='function'&&!paintedFightReady()&&performance.now()-t0<5000) { b3After(.1,go); return; } b3Flow(); };
    go();
  });
}
