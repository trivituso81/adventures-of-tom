'use strict';
// engine/b3-gauge.js — combogauge1 (Tom 12-05 19:58, with combo-gauge-kit.zip, a mockup and a preview video): the Double Team gauge, in the old Combo bar's spot.
// A shared resource indicator, not a second command menu: the battle menu's Combo entry still spends the charge. It replaced the COMBO bar, the round percentage
// medallion and the Tag Team / Super Tag Team buttons. Every size, position, colour, fill formula and timing is the kit's manifest.json (art/raw/ui-combogauge/),
// copied into CG_M below; tools/combogauge_test.py fails if a number here stops matching the manifest. Pictures: art/ui/combogauge/ (tools/combogauge/bake_combogauge.py).
//
// Drawn bottom to top: track-empty, the fill (fill-normal, or fill-aurora at 100% READY) cropped to the charge, track-frame, the pair emblem (at 50%), the star emblem
// (at 100%), the effects-only animations (WebM with alpha where the browser keeps the alpha, otherwise the sprite sheets), and last the text (headline, READY or CHARGED tag,
// percent), so rays and sparkles never cover a label. The text is the game's condensed italic font; the kit's font is a stand-in.
//
// States (b3GaugeState): below 50 the headline is the lower move's name with no tag and both emblems are outlined; 50 to 99 and usable this turn it has READY, the pair emblem is
// filled with a check; 100 and usable the headline is the higher move's name with READY and both are filled; unlocked but not usable this turn (the next unit on the turn bar is
// not family) the emblems stay filled, CHARGED replaces READY and no loop plays. A spend recomputes from what is left.
// Names are the game's own (b3RuckusName), so the gauge says what the battle menu says.

// ---------- the kit's numbers (manifest.json) ----------
const CG_M={
  fillBase4:103, fillPer4:20.35, scale4:4,                       // fill_crop: x_end(@4x) = 103 + percent x 20.35; the layers are @2x files, so a unit here is 1/4 of an @4x pixel
  fade4:6,                                                       // "Fade the last ~6px" (@4x)
  track:[560,50],                                                // track at @1x (the @4x master is 2240 x 200)
  emblem4:210, pair4:[1120,100], star4:[2080,100],               // emblem size and centres at @4x
  canvas:[640,150], offset:[40,50],                              // the animation canvas at @1x (1280 x 300 @2x), and where the track's top left sits on it (80,100 @2x)
  fps:30,
  anim:{'unlock-50':{frames:36,loop:false,swap:10},'loop-50':{frames:60,loop:true},'unlock-100':{frames:48,loop:false,swap:14},'loop-100':{frames:60,loop:true}},   // swap: the frame where the emblem pops (and the fill sweep ends)
  ready:{fill:'#F6C85A',text:'#6E3C0A'}, charged:{fill:'#968C78',text:'#3C372D'}, headline:'#FAECCE'
};
const CG_URL='art/ui/combogauge/', CG_V='?v=combogauge1';
const CG={maxS:0,F:null,S:null,el:null,mode:null,ready:null,one:null,loop:null,pend:{pair:false,star:false},timers:[],q:[],hold:false,sheetSeen:{}};

// ---------- pure rules (tested without a page) ----------
const cgClamp=v=>Math.max(0,Math.min(100,Math.round(v||0)));
// where the fill ends, in @1x design units along the track (0% to 25.75, 50% to the pair emblem's centre 280, 100% to 534.5)
const cgFillEnd=pct=>(CG_M.fillBase4+cgClamp(pct)*CG_M.fillPer4)/CG_M.scale4;
// {pct, pair, star, kind, head, tag (null, 'READY' or 'CHARGED'), fx (the loop that plays), aurora}. thr: {pair, star} the charges that unlock each move; name(kind): the game's name for it.
function b3GaugeState(pct,usable,thr,name) {
  pct=cgClamp(pct); const pair=pct>=thr.pair,star=pct>=thr.star,kind=star?'full':'double',tag=!pair?null:usable?'READY':'CHARGED';
  return {pct,pair,star,kind,head:name(kind),tag,fx:tag==='READY'?(star?'loop-100':'loop-50'):null,aurora:star&&tag==='READY'};
}
// The next unit on the turn bar after u (the partner a spend needs): null when there is none.
const b3GaugeNext=(F,u)=>b3TurnOrder(F).find(x=>x!==u)||null;
// The member who is, or is next to be, up: the acting family member, or the first family member on the turn bar while a monster acts.
function b3GaugeWho(F) {
  const a=typeof B3!=='undefined'?B3.actor:null; if(a&&a.side==='party'&&b3Alive(a)) return a;
  return b3TurnOrder(F).find(x=>x.side==='party')||null;
}
// Can that member spend the charge now? (the rules' own answer, engine/b3-ruckus.js: a family member next on the turn bar, a Bond, someone to hit)
function b3GaugeUsable(F,kind) { if(F.over) return false; const u=b3GaugeWho(F); return !!u&&b3RuckusPlan(F,u,kind).ok; }
// Is the charge enough for a spend but the turn bar blocks it because a monster is next? (the battle menu's Combo entry says so)
function b3GaugeBlockedByMonster(F,u) {
  if(!u||F.over||u.side!=='party') return false; const nx=b3GaugeNext(F,u); return !!nx&&nx.side!=='party';
}
function b3GaugeNow() {
  const F=B3.F,thr={pair:B3_RULES.ruckus.doubleTeam,star:B3_RULES.ruckus.full},pct=cgClamp(B3.view?B3.view.ruckus:F.ruckus);
  const kind=pct>=thr.star?'full':'double',usable=pct>=thr.pair&&b3GaugeUsable(F,kind);
  return b3GaugeState(pct,usable,thr,b3RuckusName);
}

// ---------- effects: WebM with alpha where it works, else the sprite sheets ----------
function cgProbe() {
  if(CG.ready) return CG.ready;
  return CG.ready=new Promise(res=>{
    const fin=m=>{ CG.mode=m; res(m); };
    if(window.__CG_MODE) return fin(window.__CG_MODE);
    try {
      const v=document.createElement('video'); if(!v.canPlayType||!v.canPlayType('video/webm; codecs="vp9"')) return fin('sheet');
      v.muted=true; v.playsInline=true; v.preload='auto'; let done=false;
      const end=m=>{ if(done) return; done=true; try { v.removeAttribute('src'); v.load(); } catch(e) {} fin(m); };
      v.onerror=()=>end('sheet'); setTimeout(()=>end('sheet'),4000);
      v.onloadeddata=()=>{ try { const c=document.createElement('canvas'); c.width=c.height=8; const x=c.getContext('2d',{willReadFrequently:true}); x.drawImage(v,0,0,8,8); end(x.getImageData(0,0,1,1).data[3]<250?'webm':'sheet'); } catch(e) { end('sheet'); } };
      v.src=CG_URL+'loop-50.webm'+CG_V;
    } catch(e) { fin('sheet'); }
  });
}
function cgFxEl(name) {
  const C=CG.el; if(C.fxEls[name]) return C.fxEls[name];
  let e; if(CG.mode==='webm') { e=document.createElement('video'); e.muted=true; e.playsInline=true; e.preload='auto'; e.setAttribute('playsinline',''); e.src=CG_URL+name+'.webm'+CG_V; }
  else e=document.createElement('div');
  e.className='cgfx '+name; e.hidden=true; e.style.width=cgPx(CG_M.canvas[0]*C.s); e.style.height=cgPx(CG_M.canvas[1]*C.s); C.fx.appendChild(e); return C.fxEls[name]=e;
}
function cgFxStop(L) {
  if(!L) return; L.tok=-1; const C=CG.el; if(!C) return; const e=C.fxEls[L.name]; if(!e) return;
  e.hidden=true; if(L.raf) cancelAnimationFrame(L.raf); L.raf=0;
  if(CG.mode==='webm') { try { e.pause(); } catch(x) {} } else e.style.backgroundImage='';
}
// Plays one animation; done() runs when a one-shot ends. Returns the handle (stop it with cgFxStop).
let cgTok=0;
function cgFxPlay(name,done) {
  const L={name,tok:++cgTok,raf:0},A=CG_M.anim[name];
  cgProbe().then(()=>{
    if(L.tok<0||!CG.el) return; const e=cgFxEl(name);
    if(CG.mode==='webm') {
      e.loop=!!A.loop; e.hidden=false; try { e.currentTime=0; } catch(x) {}
      if(!A.loop) e.onended=()=>{ if(L.tok<0) return; e.hidden=true; if(done) done(); };
      const p=e.play(); if(p&&p.catch) p.catch(()=>{ if(L.tok<0) return; e.hidden=true; if(!A.loop&&done) done(); });
    } else {
      const s=CG.el.s,cw=CG_M.canvas[0]*s,ch=CG_M.canvas[1]*s,rows=Math.ceil(A.frames/6);
      e.style.backgroundImage='url('+CG_URL+name+'-sheet.webp'+CG_V+')'; e.style.backgroundSize=(6*cw)+'px '+(rows*ch)+'px'; e.hidden=false;
      const t0=performance.now(),step=()=>{ if(L.tok<0) return; let f=Math.floor((performance.now()-t0)*CG_M.fps/1000);
        if(f>=A.frames) { if(A.loop) f%=A.frames; else { e.hidden=true; if(done) done(); return; } }
        e.style.backgroundPosition=(-(f%6)*cw)+'px '+(-Math.floor(f/6)*ch)+'px'; L.raf=requestAnimationFrame(step); };
      step();
    }
  });
  return L;
}

// ---------- the director: what plays when ----------
const cgClearTimers=()=>{ CG.timers.forEach(clearTimeout); CG.timers=[]; };
function cgStopAll() { cgClearTimers(); cgFxStop(CG.one); cgFxStop(CG.loop); CG.one=CG.loop=null; CG.q=[]; CG.pend={pair:false,star:false}; }
// the loop that should play now: only while READY, never over a one-shot, never straight after a spend (until the next command window)
function cgLoops() {
  const S=CG.S; if(!S||!CG.el) return;
  const want=!CG.one&&!CG.q.length&&!CG.hold&&S.fx?S.fx:null;
  if(CG.loop&&CG.loop.name!==want) { cgFxStop(CG.loop); CG.loop=null; }
  if(want&&!CG.loop) CG.loop=cgFxPlay(want);
}
function cgNextOne() {
  if(CG.one||!CG.q.length) { cgLoops(); return; }
  const it=CG.q.shift(),A=CG_M.anim[it.name],ms=A.swap*1000/CG_M.fps;
  cgFxStop(CG.loop); CG.loop=null;
  CG.one=cgFxPlay(it.name,()=>{ CG.one=null; cgNextOne(); });
  CG.timers.push(setTimeout(()=>{ CG.pend[it.emb]=false; cgEmblems(); },ms));
}
// Crossing a threshold upward plays its unlock once. The emblem and its check stay in the state whether or not the animation was seen (cgEmblems).
function cgCross(prev,S) {
  const thr=[['pair',B3_RULES.ruckus.doubleTeam,'unlock-50'],['star',B3_RULES.ruckus.full,'unlock-100']];
  for(const [emb,at,name] of thr) if(prev.pct<at&&S.pct>=at) { CG.pend[emb]=true; CG.q.push({name,emb}); }
  cgNextOne();
}

// ---------- the drawing ----------
const cgPx=v=>(Math.round(v*100)/100)+'px';
function cgBuild(el) {
  const C={fx:null,fxEls:{},s:1};
  el.innerHTML='<div class="cgu"><div class="cgtrk"><i class="cge"></i><div class="cgfill"><img class="cgn" alt="" src="'+CG_URL+'fill-normal.webp'+CG_V+'"><img class="cga" alt="" src="'+CG_URL+'fill-aurora.webp'+CG_V+'"></div><i class="cgf"></i>'
    +'<span class="cgem cgpair"><img class="lo" alt="" src="'+CG_URL+'emblem-pair-locked.webp'+CG_V+'"><img class="hi" alt="" src="'+CG_URL+'emblem-pair-unlocked.webp'+CG_V+'"></span>'
    +'<span class="cgem cgstar"><img class="lo" alt="" src="'+CG_URL+'emblem-star-locked.webp'+CG_V+'"><img class="hi" alt="" src="'+CG_URL+'emblem-star-unlocked.webp'+CG_V+'"></span></div>'
    +'<div class="cgfxbox"></div><div class="cgtxt"><span class="cgh"></span><span class="cgtag" hidden></span><b class="cgp"></b></div></div>';
  C.u=el.firstChild; C.trk=C.u.querySelector('.cgtrk'); C.fill=C.u.querySelector('.cgfill'); C.fx=C.u.querySelector('.cgfxbox'); C.txt=C.u.querySelector('.cgtxt');
  C.h=C.u.querySelector('.cgh'); C.tag=C.u.querySelector('.cgtag'); C.p=C.u.querySelector('.cgp'); C.pair=C.u.querySelector('.cgpair'); C.star=C.u.querySelector('.cgstar'); C.aur=C.u.querySelector('.cga');
  el._cg=C; return C;
}
// Size and place everything from the box the layout gives (g.combo): the unit is the kit's 640 x 150 canvas scaled to the box's width, the text row above the track.
function cgLayout(el,box) {
  const C=el._cg,s=Math.min(CG.maxS||.65,box.w/CG_M.canvas[0]),tw=CG_M.track[0]*s,th=CG_M.track[1]*s,ox=CG_M.offset[0]*s,fs=Math.round(Math.min(22,Math.max(15,36*s))),th2=fs+2,gap=3,uh=th2+gap+th;
  const key=[box.w,box.h,s].join('|'); C.s=s; if(C.key===key) return C; C.key=key;
  C.u.style.cssText='left:0;top:'+cgPx(Math.max(-th2,(box.h-uh)/2))+';width:'+cgPx(CG_M.canvas[0]*s)+';height:'+cgPx(uh);
  const ty=th2+gap;
  C.trk.style.cssText='left:'+cgPx(ox)+';top:'+cgPx(ty)+';width:'+cgPx(tw)+';height:'+cgPx(th);
  C.fill.style.height=cgPx(th); C.fill.querySelectorAll('img').forEach(i=>{ i.style.width=cgPx(tw); i.style.height=cgPx(th); });
  C.fill.style.setProperty('--fade',cgPx(CG_M.fade4/CG_M.scale4*s));
  const em=CG_M.emblem4/CG_M.scale4*s;
  for(const [e,c] of [[C.pair,CG_M.pair4],[C.star,CG_M.star4]]) Object.assign(e.style,{width:cgPx(em),height:cgPx(em),left:cgPx(Math.floor(c[0]/2-CG_M.emblem4/4)/2*s),top:cgPx(Math.floor(c[1]/2-CG_M.emblem4/4)/2*s)});   // on the @2x pixel grid, as the kit's own frames are (top left = centre - 52.5, rounded down)
  C.fx.style.cssText='left:0;top:'+cgPx(ty-CG_M.offset[1]*s)+';width:'+cgPx(CG_M.canvas[0]*s)+';height:'+cgPx(CG_M.canvas[1]*s);
  C.txt.style.cssText='left:'+cgPx(ox)+';top:0;width:'+cgPx(tw)+';height:'+cgPx(th2)+';font-size:'+fs+'px';
  C.tag.style.fontSize=Math.max(12.5,Math.round(fs*.57*10)/10)+'px';
  for(const n in C.fxEls) { C.fxEls[n].style.width=cgPx(CG_M.canvas[0]*s); C.fxEls[n].style.height=cgPx(CG_M.canvas[1]*s); }
  return C;
}
// the fill follows the charge (the kit's formula); dur: seconds the sweep takes (an unlock's sweep ends when its emblem pops; a spend is 0.3 s)
function cgSweep(dur) { const C=CG.el; if(C) C.fill.style.transitionDuration=dur+'s'; }
function cgFill(S) { const C=CG.el; C.fill.style.width=cgPx(cgFillEnd(S.pct)*C.s); C.aur.style.opacity=S.aurora?'1':'0'; }
// the emblems: filled with their check whenever the state says unlocked, except for the instant before an unlock's pop (the animation shows it), and outlined the moment a spend takes them below
function cgEmblems() { const C=CG.el,S=CG.S; if(!C||!S) return; C.pair.classList.toggle('on',S.pair&&!CG.pend.pair); C.star.classList.toggle('on',S.star&&!CG.pend.star); }
function cgText(S) {
  const C=CG.el; C.h.textContent=S.head; C.p.textContent=S.pct+'%';
  C.tag.hidden=!S.tag; C.tag.textContent=S.tag||''; C.tag.className='cgtag '+(S.tag==='CHARGED'?'ch':'rd');
  const u=C.root; u.dataset.pct=S.pct; u.dataset.head=S.head; u.dataset.tag=S.tag||''; u.dataset.pair=S.pair?'on':'off'; u.dataset.star=S.star?'on':'off'; u.dataset.kind=S.kind;
  u.setAttribute('aria-label',S.head+' gauge '+S.pct+'%'+(S.tag?', '+S.tag.toLowerCase():''));
}
// Called by b3RenderCombo (engine/b3-book.js) on every render of the battle screen: el is #b3-combo already placed at the layout's box.
function b3GaugeRender(el,box) {
  if(!B3.F||!B3.view) return;
  const C=el._cg||cgBuild(el); CG.el=C; C.root=el;
  if(CG.F!==B3.F) { cgStopAll(); CG.F=B3.F; CG.S=null; CG.hold=false; }   // a new fight starts from its own charge, no animation
  cgLayout(el,box);
  const S=b3GaugeNow(),prev=CG.S;
  if(CG.hold&&B3.active&&typeof battle!=='undefined'&&battle.state==='command'&&B3.ui==='deck') CG.hold=false;   // the loops come back when a family member's command window opens
  if(prev&&prev.pct===S.pct&&prev.tag===S.tag&&prev.head===S.head&&C.drawn===C.key) { CG.S=S; cgLoops(); return; }
  CG.S=S;
  if(prev&&S.pct<prev.pct) { cgStopAll(); CG.hold=true; cgSweep(.3); }                                       // spending: no animation going down
  else if(prev&&S.pct>prev.pct) cgSweep(S.pct>=B3_RULES.ruckus.full&&prev.pct<B3_RULES.ruckus.full?CG_M.anim['unlock-100'].swap/CG_M.fps:S.pct>=B3_RULES.ruckus.doubleTeam&&prev.pct<B3_RULES.ruckus.doubleTeam?CG_M.anim['unlock-50'].swap/CG_M.fps:.3);
  else cgSweep(0);
  C.drawn=C.key; cgFill(S); cgText(S);
  if(prev&&S.pct>prev.pct) cgCross(prev,S);
  cgEmblems(); cgLoops();
}
