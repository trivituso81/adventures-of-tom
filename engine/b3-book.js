'use strict';
// engine/b3-book.js: the frame of the storybook battle screen in Battle 3 (cards c-b3port1 to c-b3port5; plan claude/b3story-plan.md,
// "Port to the game", G2). The plan calls this file engine/b3-story.js; that name was already taken by the story-fight file (stage 15), so it is b3-book.js.
// It is the game's copy of the approved mock's geo() and its constants D (battle-story.html, source claude/battleux-mock2/src/app.js). The mock is the
// measure: change a number here only when the mock changes. Battle 3 only: #battle.v3 (b3-book.css). Battle 2 never reads this file.
// What it does:
//   1. b3StoryGeo(): from the battle box's width and height, the mode (wide, short, up), the scale z, and the boxes of the turn bar, tools, list,
//      plate, Combo bar and cards. Written in the mock's "design" pixels: on a wide screen the design (951 x 648 on the Duo) is shown whole and scaled by z.
//   2. b3StoryPlace(): writes the layer #b3-bar (the design, scaled), puts the canvas so that it fills the battle screen (cover, pinned to the bottom,
//      as the mock's backdrop does) and works out where the family and the monsters stand, from the mock's SLOT, FAM_H, FOE_ONE, FOE_F and FOE_B tables.
//   3. The standing spots: engine/b3-play.js asks b3StoryHome(u) (feet and centre of a family member, in canvas units), b3StoryFigK(u) (how much
//      that member's picture is scaled so that the figure is as tall as the mock's) and b3StoryFoes() (the place and size of each monster).
// Canvas units are the game's 576 x 324. One canvas unit is k screen pixels, k = max(W / 576, H / 324) (cover); screen x = left + x * k and
// screen y = top + y * k, with the canvas pinned to the bottom of its box (top = bottom - 324 k) and centred across.
// Short and upright screens keep the old arrangement of the rest of the screen until card c-b3port5; only their frame and spots follow the mock's formulas.
const B3SB={on:false,stage:false,g:null,key:'',cv:null,fam:{},foe:{},spc:{},ro:null};
// The mock's constants D (app.js), in design pixels at 951 x 648.
const B3SB_D={turns:{x:12,y:15,w:446,h:63},toolsR:18,bar:{x:373,w:280,top:76,bottom:476,wider:40},plate:{x:96,y:466,w:255},mi:{x:127,y:473,w:238},combo:{x:35,y:546,w:390,h:96},cards:{x:460,y:554,w:435,h:78}};
// The family's spots (centre x, feet y) and heights, from the comp; three members take the first, second and a spot between the third and fourth.
const B3SB_SLOT={4:[[710,435],[766,465],[827,482],[877,504]],3:[[710,435],[768,465],[852,493]],2:[[710,435],[766,465]],1:[[710,435]]};
const B3SB_FAM_H={grace:155,tom:175,rose:117,deedee:159,tnb:175,nara:97};
// Each figure's width over its height in the mock's own pictures (battle-story/<id>.webp): the list's step and its pointer stand off the figure's box, as the mock's famPos does.
const B3SB_FAM_W={grace:.4176,tom:.3574,rose:.3456,deedee:.3588,tnb:.3897,nara:.6338};
// The monsters: one stands where The Big One stands in the comp; more than one share that ground, Front row nearer the family.
// FOE_W is the width of the one monster the comp draws (The Big One). FOE_ONE_MAX caps a single other boss at that width.
const B3SB_FOE_W={bigone:311},B3SB_FOE_ONE=[188,452],B3SB_FOE_F={1:[[300,400]],2:[[320,300],[262,430]],3:[[330,245],[228,330],[330,415]]},B3SB_FOE_B={1:[[118,340]],2:[[112,270],[118,400]]};
const B3SB_FOE_HOVER=14;   // the comp's lift of a hovering monster (FOE_HOVER.skeeter)
const B3SB_WANT={one:150,front:104,back:96},B3SB_FOE_ONE_MAX=311;
const B3SB_BACK_STEP=14;   // a member whose row changed after the fight began steps this many canvas units back (or forward): Gate Change still shows on the field

// ---------- geometry (the mock's geo(), with the battle's own state in place of the mock's) ----------
const b3StoryLive=()=>B3.F?B3.F.foes.filter(f=>b3Alive(f)).length:1;
function b3StorySafe() {
  const cs=getComputedStyle($('b3-app')),v=[cs.paddingTop,cs.paddingRight,cs.paddingBottom,cs.paddingLeft].map(parseFloat);
  return {t:v[0]||0,r:v[1]||0,b:v[2]||0,l:v[3]||0};
}
// The family's places in design pixels, for the list's step (g.act). Width from the picture's own shape.
function b3StoryFamBoxes(g) {
  const out={},P=B3.F.party,n=P.length,T=B3SB_SLOT[Math.min(4,n)];
  P.forEach((u,i)=>{ const h=(B3SB_FAM_H[u.id]||150)*g.ks,w=h*(B3SB_FAM_W[u.id]||.4),cx=g.sxR(T[i][0]),feet=g.syB(T[i][1]); out[u.key]={x:cx-w/2,y:feet-h,w,h,cx,feet}; });
  return out;
}
function b3StoryGeo(RW,RH,sf) {
  const up=RH>RW,short=!up&&RH<500,pad=8,gap=6,D=B3SB_D,g={up,short,sf,pad,gap,z:1,W:RW,H:RH};
  const live=b3StoryLive();
  if(!up&&!short) {
    const z=Math.min(RW/951,RH/648),W=RW/z,H=RH/z,dx=W-951,dy=H-648;   // the design shown whole: scaled up on a bigger screen, down on a slightly smaller one
    Object.assign(g,{mode:'wide',z,W,H,dx,dy,ks:1,LX:40,RX:920+dx,BY:505+dy,x0:8,x1:W-8,y0:8,y1:H-8,TB:77});
    g.scene={x:0,y:0,w:W,h:H};g.turns=Object.assign({},D.turns);g.tools={r:W-D.toolsR,y:0};
    g.bar={x:D.bar.x+dx,w:D.bar.w,top:D.bar.top+dy,bottom:D.bar.bottom+dy};
    // Tom 11-30: the list is 40 px wider than his comp, to the left, so names fit. Only beside one monster, and then it ends above the monster's HP bar.
    if(live===1) { g.bar.x-=D.bar.wider; g.bar.w+=D.bar.wider; g.bar.top+=3; g.bar.bottom=Math.min(g.bar.bottom,D.mi.y+dy-9); }
    g.sxL=X=>g.LX+(X-40)*g.ks; g.sxR=X=>g.RX-(920-X)*g.ks; g.syB=Y=>g.BY-(505-Y)*g.ks;
    /* Tom 11-30: the list steps right for each member in turn: the room it has (from its home spot to where the note beside it, 227 px past the frame,
       would leave the screen) is shared evenly over the party's places (0, 18, 37, 55 px on the Duo). It never reaches the acting member. */
    if(B3.F&&B3.actor) { const fa=b3StoryFamBoxes(g)[B3.actor.key],home=g.bar.x+g.bar.w,i=B3.F.party.indexOf(B3.actor),n=B3.F.party.length;
      if(fa) { const room=Math.max(0,W-16-227-home),right=Math.max(home,Math.min(fa.x-24,home+Math.round(room*(n>1?i/(n-1):0)))); g.bar.x=right-g.bar.w; g.act={x:fa.x,y:fa.y+fa.h*.34}; } }
    g.plate={x:D.plate.x,y:D.plate.y+dy,w:D.plate.w};g.mi={x:D.mi.x,y:D.mi.y+dy,w:D.mi.w};g.combo={x:D.combo.x+dx,y:D.combo.y+dy,w:D.combo.w,h:D.combo.h};
    g.cards={x:D.cards.x+dx,y:D.cards.y+dy,w:D.cards.w,h:D.cards.h};g.strips=true;
    return g;
  }
  const x0=sf.l+pad,x1=RW-sf.r-pad,y0=sf.t+pad,y1=RH-sf.b-pad;Object.assign(g,{x0,x1,y0,y1,TB:44});
  if(up) {
    g.mode='up';g.scene={x:0,y:sf.t,w:RW,h:Math.round(RW/2)};
    g.turns={x:x0+2,y:sf.t+5,w:RW-2*pad-sf.l-sf.r-214,h:40};g.tools={r:x1,y:sf.t};
    const below=g.scene.y+g.scene.h+gap;g.plate={x:x0,y:below,w:x1-x0,h:88};
    g.two=RW<420;g.cards={x:x0,y:g.plate.y+g.plate.h+gap,w:x1-x0,h:g.two?108:52};g.combo={x:x0,y:g.cards.y+g.cards.h+gap,w:x1-x0,h:52};
    g.sheet={x:sf.l,y:g.combo.y+g.combo.h+gap,w:RW-sf.l-sf.r,h:RH-sf.b-(g.combo.y+g.combo.h+gap)};
    g.ks=Math.min((g.scene.h-g.TB-14)/387,(RW-16)/600);g.LX=6;g.RX=RW-6;g.BY=g.scene.y+g.scene.h-5;g.strips=false;
  } else {
    g.mode='short';const PC=52,CH=64,CW=Math.min(250,(x1-x0)*.36);
    g.scene={x:0,y:0,w:RW,h:RH};g.turns={x:x0+2,y:y0,w:x1-x0-310,h:40};g.tools={r:x1,y:sf.t};
    g.combo={x:x0,y:y1-CH,w:CW,h:CH};g.cards={x:x0+CW+gap,y:y1-PC,w:x1-x0-CW-gap,h:PC};
    g.plate={x:x0,w:Math.min(270,(x1-x0)*.36),bottom:g.combo.y-gap};
    g.BY=g.cards.y-5;g.ks=Math.min((g.BY-(y0+g.TB+2))/387,((x1-x0)-246)/574);g.LX=x0;g.RX=x1;
    const r=g.RX-238*g.ks-5,l=g.LX+336*g.ks+5,w=Math.max(236,Math.min(280,r-l));
    g.bar={x:r-w,w,top:y0+g.TB+2,bottom:g.cards.y-gap};g.strips=true;
  }
  g.sxL=X=>g.LX+(X-40)*g.ks; g.sxR=X=>g.RX-(920-X)*g.ks; g.syB=Y=>g.BY-(505-Y)*g.ks;
  return g;
}

// ---------- the frame and the standing spots ----------
// The box the canvas fills, in battle-screen pixels. Wide and short screens: the whole screen. Upright: the scene row of the screen's own grid,
// until card c-b3port5 gives the upright screen its own arrangement.
function b3StoryBox(g,B) {
  if(g.mode!=='up') return {x:0,y:0,w:B.clientWidth,h:B.clientHeight};
  const st=B.querySelector('#b3-app .battle-stage'); return {x:st.offsetLeft,y:st.offsetTop,w:st.offsetWidth,h:st.offsetHeight};
}
// Called on every render and every resize while a Battle 3 fight is on screen. Returns the geometry.
function b3StoryPlace() {
  const B=$('battle'),app=$('b3-app'),layer=$('b3-bar'); if(!B3SB.on||!B||!app||!layer||!B.clientWidth||!B.clientHeight) return null;
  const sf=b3StorySafe(),g=b3StoryGeo(B.clientWidth,B.clientHeight,sf);
  B3SB.g=g;
  // the layer that holds the turn bar and the tools: the design, scaled by z, over the whole screen
  Object.assign(layer.style,{left:'0px',top:'0px',width:g.W+'px',height:g.H+'px',transform:g.z===1?'':'scale('+g.z+')'});
  app.classList.toggle('sb-wide',g.mode==='wide'); app.classList.toggle('sb-short',g.mode==='short'); app.classList.toggle('sb-up',g.mode==='up');
  B3SB.stage=g.mode==='wide';   // short and upright screens keep the old arrangement of the scene and the standing spots until card c-b3port5 (the packed forms); only the turn bar and tools are the storybook's
  // short and upright screens keep the old grid: its bar row is made as tall as the new turn bar, and on a short screen the tools stand left of the old side column
  if(g.mode==='wide') app.style.removeProperty('--bx-barh'); else app.style.setProperty('--bx-barh',Math.ceil((g.turns.y+g.turns.h+4)*g.z)+'px');
  const sd0=$('b3-side'); let toolsR=g.tools.r;
  if(g.mode==='short'&&sd0&&sd0.offsetWidth>0) toolsR=Math.min(toolsR,g.W-(B.clientWidth-sd0.offsetLeft)/g.z-8);
  const tl=$('b3-tools'); if(tl) Object.assign(tl.style,{right:(g.W-toolsR)+'px',top:g.tools.y+'px',left:'auto'});
  if(g.mode!=='wide'&&tl&&tl.offsetWidth>0) g.turns.w=Math.max(120,Math.floor(toolsR-tl.offsetWidth/g.z-g.turns.x-8));   // short and upright: the turn bar fills the room up to the tools (more faces, so a boss's wind-up badge stays on it) and stops short of them
  // the old list and tray, laid over the frame in their own look: the list where the comp's list stands, the tray along the bottom (wide) or the bottom strip (short)
  const sd=$('b3-side'),ty=$('b3-tray');
  if(g.mode!=='wide') { sd.style.cssText=''; ty.style.cssText=''; }
  else {
    const z=g.z,bw=B.clientWidth,bh=B.clientHeight,c=g.cards,hd=46,left=Math.round(c.x*z);   // the old party strip and the deck header stand where the mock's cards will (card c-b3port3 replaces them)
    sd.style.cssText='left:'+left+'px;top:'+Math.round((c.y-hd)*z)+'px;width:'+Math.round(c.w*z)+'px;height:'+Math.round((c.h+hd)*z)+'px;right:auto;bottom:auto;display:flex;flex-direction:column';
    const tw=left-8-Math.round(12*z),th=Math.min(150,Math.round(150*z));
    ty.style.cssText='left:'+Math.round(12*z)+'px;bottom:'+Math.round(8*z)+'px;width:'+tw+'px;height:auto;min-height:'+th+'px;max-height:'+Math.round(bh*.5)+'px;top:auto;right:auto';   // the old tray grows upward to hold its text (All details)
  }
  // the canvas: cover, pinned to the bottom of its box
  const st=app.querySelector('.battle-stage'),cv=$('battle-canvas'),box=b3StoryBox(g,B);
  if(g.mode!=='wide') { st.style.cssText=''; cv.style.cssText=''; }
  else { st.style.cssText='grid-area:1/1/-1/-1;position:absolute;left:0;top:0;width:'+box.w+'px;height:'+box.h+'px;aspect-ratio:auto;overflow:hidden'; }
  const k=Math.max(box.w/576,box.h/324),cw=576*k,ch=324*k,left=box.x-(cw-box.w)/2,top=box.y+box.h-ch;
  if(g.mode==='wide') cv.style.cssText='position:absolute;display:block;max-width:none;max-height:none;margin:0;aspect-ratio:auto;left:'+(left-box.x)+'px;top:'+(top-box.y)+'px;width:'+cw+'px;height:'+ch+'px';
  const cvx={k,left,top,box};
  const key=[g.mode,g.z.toFixed(4),g.W.toFixed(1),g.H.toFixed(1),k.toFixed(4),left.toFixed(1),top.toFixed(1),g.ks.toFixed(4),B3.F?B3.F.party.length+':'+B3.F.foes.length+':'+B3.F.party.map(b3StoryIdleVis).join(','):''].join('|');
  B3SB.cv=cvx;
  if(key!==B3SB.key) { B3SB.key=key; b3StoryFamilySpots(); if(B3.F&&B3P.foe&&B3SB.stage) b3StoryFoes(); }
  return g;
}
// screen pixels (battle-screen box) to canvas units
const b3StoryW=(sx,sy)=>({x:(sx-B3SB.cv.left)/B3SB.cv.k,y:(sy-B3SB.cv.top)/B3SB.cv.k});
// The family: the mock's SLOT table for the party's size, in the party's order. fam[key] = {cx, base (canvas units), fs (figure scale), slotCx}.
function b3StoryFamilySpots() {
  const g=B3SB.g,F=B3.F; B3SB.fam={}; if(!g||!F||!B3SB.stage) return;
  const n=F.party.length,T=B3SB_SLOT[Math.min(4,n)],z=g.z;
  if(!B3P.row0||B3P.row0._f!==F) { B3P.row0={_f:F}; for(const u of F.party) B3P.row0[u.key]=u.row; }   // the row each member began in: the comp's spots are for these
  F.party.forEach(u=>{
    const at=T[Math.min(u.slot,T.length-1)],w=b3StoryW(g.sxR(at[0])*z,g.syB(at[1])*z);
    const sp=typeof BATTLE_SPRITES!=='undefined'&&BATTLE_SPRITES[u.id],H=sp&&sp.idle?b3StoryIdleVis(u)*sp.scale:0,hPx=(B3SB_FAM_H[u.id]||150)*g.ks*z;
    B3SB.fam[u.key]={cx:w.x,base:w.y,fs:H?hPx/(B3SB.cv.k*H):1};
  });
}
// The height, in picture rows, of the standing figure as it is drawn when nobody moves: the idle video's picture when one is loaded (a video-only member is drawn from it),
// else the painted idle frame; the rows below the feet are not part of the figure's height.
function b3StoryIdleVis(u) {
  const sp=BATTLE_SPRITES[u.id]; let fr=sp&&sp.idle;
  if(typeof b3cGet==='function'&&typeof bclipLoopFrame==='function') { const I=b3cGet(u.id,'idle'); if(I&&typeof bclipReady==='function'&&bclipReady(I.id)) { const f=bclipLoopFrame(I,0); if(f&&f.length) fr=f; } }
  return fr?fr.length-(fr._below||0):0;
}
// A family member's feet and centre in canvas units (null: the old spots, e.g. the Battle Guide's own stage).
function b3StoryHome(u) {
  const f=B3SB.on&&B3SB.fam[u.key]; if(!f) return null;
  const r0=B3P.row0&&B3P.row0[u.key],step=r0&&u.row!==r0?(u.row==='back'?B3SB_BACK_STEP:-B3SB_BACK_STEP):0;
  return {cx:f.cx+step,base:f.base};
}
// How much a member's picture is scaled on the field, so that the figure is as tall as the mock's (1 where the old spots are used).
const b3StoryFigK=u=>B3SB.on&&B3SB.fam[u.key]?B3SB.fam[u.key].fs:1;
const b3StoryFigKId=id=>{ if(!B3SB.on||!B3.F) return 1; const u=B3.F.party.find(x=>x.id===id); return u?b3StoryFigK(u):1; };
// A member's sprite as the field draws it: the same frames and palette with the scale already multiplied (the original is never touched).
function b3Sp(u) {
  const sp=BATTLE_SPRITES[u.id],f=b3StoryFigK(u); if(!sp||f===1) return sp;
  const c=B3SB.spc[u.key]; if(c&&c.s===sp&&c.f===f) return c.p;
  const p=Object.create(sp); p.scale=sp.scale*f; B3SB.spc[u.key]={s:sp,f,p}; return p;
}
// The monsters: the mock's FOE_ONE (one monster), FOE_F (Front row) and FOE_B (Back row) tables. Sets the place and size of every monster already laid out
// by b3LayoutFoes (engine/b3-play.js), which keeps the animation state; the sizes keep what the old layout gave each monster (a boss is larger).
function b3StoryFoes() {
  const g=B3SB.g,F=B3.F; if(!g||!F||!B3SB.on||!B3SB.stage) return;
  const z=g.z,fr=F.foes.filter(f=>f.row!=='back'&&B3P.foe[f.key]&&!f.add),bk=F.foes.filter(f=>f.row==='back'&&B3P.foe[f.key]&&!f.add),n=fr.length+bk.length;
  const put=(f,at,want,one)=>{ const L=B3P.foe[f.key]; if(!L) return;
    const rel=(L.def.shrink||1)*(b3Look(f).size||(f.D&&f.D.size)||(f.D&&f.D.role==='boss'&&!f.add?B3_BOSS_SIZE:1)),spW=L.def.sprite[0].length;
    let wd=B3SB_FOE_W[f.id]&&one?B3SB_FOE_W[f.id]:want*rel; if(one&&!B3SB_FOE_W[f.id]) wd=Math.min(wd,B3SB_FOE_ONE_MAX);
    // a hovering monster (a Skeeter Swarm) is lifted by the comp's amount (FOE_HOVER, 14 design px); the game's own hover (b3FoeBox) is added on top of py, so it is taken back out here
    const hovU=(B3_FOE_LOOK[L.def.id]||{}).hover||0,hovMock=hovU?B3SB_FOE_HOVER*g.ks*z:0,w=b3StoryW(g.sxL(at[0])*z,g.syB(at[1])*z-hovMock);
    L.px=w.x; L.py=w.y+hovU; L.sc=(wd*g.ks*z/B3SB.cv.k)/spW; };
  if(n===1) { put(fr[0]||bk[0],B3SB_FOE_ONE,B3SB_WANT.one,true); return; }
  fr.forEach((f,k)=>put(f,B3SB_FOE_F[Math.min(3,fr.length)][k%3],B3SB_WANT.front,false));
  bk.forEach((f,k)=>put(f,B3SB_FOE_B[Math.min(2,bk.length)][k%2],B3SB_WANT.back,false));
}
function b3StoryOn(on) {
  B3SB.on=!!on; B3SB.key=''; B3SB.fam={};
  if(!on) { if(B3SB.ro) { B3SB.ro.disconnect(); B3SB.ro=null; } return; }
  if(typeof ResizeObserver!=='undefined'&&!B3SB.ro) { B3SB.ro=new ResizeObserver(()=>{ if(B3SB.on&&B3.active) b3Render(); }); B3SB.ro.observe($('battle')); }
}

// A check's hook (tools/b3port_test.py, __LE.b3Set): set a member's Pep, the highlighted move and the aim, then draw. {pep:{tom:5}, move:<entry id, name or index>, aim:<option key>}.
// It changes only what the screen shows for the person picking; no rule runs.
function b3Set(o) {
  o=o||{}; const F=B3.F; if(!F||!B3.active) return false;
  if(o.pep) for(const k of Object.keys(o.pep)) { const u=F.party.find(x=>x.id===k||x.key===k); if(!u) continue; u.pep=Math.max(0,Math.min(B3_RULES.pep.max,o.pep[k])); const v=B3.view&&B3.view.u&&B3.view.u[u.key]; if(v) v.pep=u.pep; }
  // Test states for the list (card c-b3port2): a member knocked out (the Anyone section), the Combos gauge, a granted free Skill. Used by tools/b3port_test.py only.
  if(o.ko) for(const k of o.ko) { const u=F.party.find(x=>x.id===k||x.key===k); if(!u) continue; u.hp=0; u.ko=true; const v=B3.view&&B3.view.u&&B3.view.u[u.key]; if(v) { v.hp=0; v.ko=true; } }
  if(o.ruckus!=null) { F.ruckus=o.ruckus; if(B3.view) B3.view.ruckus=o.ruckus; }
  if(o.free!=null) F.grant=o.free?{key:B3.actor.key,by:F.party.find(x=>x!==B3.actor).key,maxPep:o.free.maxPep||6,free:!!o.free.free,basic:false}:null;
  if(B3.ui==='deck'&&B3.actor&&battle.state==='command') {
    B3.deck=b3DeckBuild();
    const mv=o.move!=null?o.move:o.sel; if(mv!=null) { const i=typeof mv==='number'?mv:B3.deck.findIndex(e=>e.id===mv||e.name===mv||(e.S&&e.S.id===mv)); if(i>=0&&B3.deck[i]) { B3.sel=i; B3.look=null; B3.note=''; b3AimDefault(B3.deck[i]); } }
    if(o.aim) B3.aimK=o.aim;
  }
  b3Render(); return true;
}
// ================================================================================================================================
// The list of moves (card c-b3port2; plan "Port to the game" G2 point 4, G4 R3 to R11 and R17, I3 R18 to R23, I4 R28).
// #b3-list is the mock's #bar: drawn from B3.deck (engine/b3-deck.js) by b3RenderList, which follows the mock's barHtml, sections, secHtml, rowHtml and
// priceHtml, and its showBar (side note first, the steps per member, the pointer, the 180 ms slide). The class names are the mock's own (.ttl, .tsub, .pnl, .scr,
// .sec, .row, .vb, .bdg, .rl, .dsc, .pc2, .wk, .beak, .ability-ribbon); the rules are in b3-book.css.
// Where it lives: a wide screen puts it in the design layer #b3-bar at the mock's own place (b3StoryGeo's g.bar); a short or upright screen keeps it in the old
// grid's side column (#b3-side), until card c-b3port5 gives those screens their packed forms.
// A group of the deck: basic is the BASIC row, main the first Vibe, pocket the second, any (Pick-Me-Up) and ruckus (a Combo) a badge of their own; a Combo
// shows only while it is highlighted (a Combo is chosen on the Combo bar's marks, card c-b3port3). A free Skill's list is one Free section.
// ================================================================================================================================
const BL={x:null,actor:null,key:'',shown:false};
const blFR=c=>'<i class="fr '+c+'"></i>';
const blStarArt='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l2.9 6.6 7.1.7-5.4 4.8 1.6 7L12 17.4 5.8 21l1.6-7L2 9.3l7.1-.7z" fill="#fff1c2" stroke="#6b4518" stroke-width="1.3"/></svg>';
const blHeart='<svg class="hrt" viewBox="0 0 18 16" aria-hidden="true"><path d="M9 15C2 10 1 6 1 4.5 1 2.5 2.8 1 4.8 1 6.6 1 8 2 9 3.4 10 2 11.4 1 13.2 1 15.2 1 17 2.5 17 4.5 17 6 16 10 9 15z" fill="#c8362c"/></svg>';
function blFlIcon(f) {
  const c=B3_FLAVORS[f].color,g={clobber:'<path d="M3 9l3-5 3 2 3-4 1 5 3 2-4 1-1 4-3-3z"/>',sizzle:'<path d="M9 2c1 3 5 4 5 8a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 3 2 3 0-3-1-4 1-7z"/>',
    drench:'<path d="M9 2c3 4 5 6 5 9a5 5 0 0 1-10 0c0-3 2-5 5-9z"/>',razzle:'<path d="M9 1l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>',
    racket:'<path d="M2 7h3l4-4v12l-4-4H2z"/><path d="M11 6c2 2 2 4 0 6M13 4c4 3 4 7 0 10" stroke="#3b220f" fill="none" stroke-width="1.6"/>',
    support:'<path d="M9 15C2 10 2 4 6 4c2 0 3 1 3 2 0-1 1-2 3-2 4 0 4 6-3 11z"/>'}[f];
  return '<svg viewBox="0 0 18 18" aria-hidden="true"><circle cx="9" cy="9" r="8.4" fill="'+c+'" stroke="#3b220f" stroke-width="1.2"/><g transform="translate(2.5 2.5) scale(.72)" fill="#3b220f">'+g+'</g></svg>';
}
// The little picture inside a Vibe's crest: Grace's two Vibes have one (art/ui/battle/vban1-art, vban2-art), the others the star.
function blVibeArt(vid) {
  const c=B3_CAST.grace&&B3_CAST.grace.vibes.map(v=>B3_VIBES[v]); if(!c) return null;
  const a=c.find(v=>v.sig===1),b=c.find(v=>v.sig===2); return a&&vid===a.id?'vban1-art':b&&vid===b.id?'vban2-art':null;
}
// The Rank of one of a member's Vibes (the Main Vibe's is on the unit; the others are read from the loadout the fight started from).
function blVibeRank(u,vid) {
  if(vid===u.vibe) return u.rank||1;
  const F=B3.F,cfg=F.cfg||{};
  try { const L=b3FixLoadout(u.id,(cfg.loadouts&&cfg.loadouts[u.id])||b3NewLoadout(u.id,cfg.rank)); return b3VibeRank(L,vid); } catch(e) { return u.rank||1; }
}
// The member next on the turn bar who is up for a Combo (the {p} of a Combo's words); a plain Skill's {p} is the next family member.
function blPartner(u) {
  const F=B3.F,e=B3.deck.find(x=>x.ruckus&&x.P&&x.P.partner); if(e) return e.P.partner.name;
  const o=F.party.filter(p=>p!==u&&!p.ko),i=F.party.indexOf(u),n=F.party.slice(i+1).concat(F.party.slice(0,i)).find(p=>o.includes(p)); return n?n.name:u.name;
}
// What the list shows, as sections (the mock's sections()): [{badge|vibe,v,rows:[{i,x,free}]}].
function blSections(u,free) {
  const D=B3.deck,W=B3_FORECAST.badge,secs=[],mk=(i,x)=>({i,x,free:free?1:0});
  if(free) { const s={badge:W.free,rows:[]}; D.forEach((x,i)=>{ if(x.S) s.rows.push(mk(i,x)); }); return s.rows.length?[s]:[]; }
  const casual=b3IsFree(u.vibe),V1=casual?u.pocket:u.vibe,V2=casual?u.pocket2:u.pocket,hiE=B3.ui==='deck'?D[B3.sel]:null;
  const s1={vibe:1,v:b3VibeOf(V1),vid:V1,rows:[]},s2={vibe:2,v:V2?b3VibeOf(V2):null,vid:V2,rows:[]},any={badge:W.any,rows:[]},basic={badge:W.basic,rows:[]};
  const ofSkill=id=>[V1,V2].find(v=>v&&B3_VIBES[v]&&B3_VIBES[v].skills.includes(id));
  D.forEach((x,i)=>{
    if(x.ruckus) return;
    if(x.grp==='basic') basic.rows.push(mk(i,x));
    else if(x.grp==='any') any.rows.push(mk(i,x));
    else { const v=ofSkill(x.S.id)||(x.grp==='main'?V1:V2); (v===V1?s1:s2).rows.push(mk(i,x)); }
  });
  const out=[]; if(hiE&&hiE.ruckus) out.push({badge:W.combo,rows:[mk(B3.sel,hiE)]});
  out.push(any,basic,s1,s2); return out.filter(s=>s.rows.length);
}
function b3RenderList() {
  const el=$('b3-list'),app=$('b3-app'); if(!el||!B3.F||!B3.view) return;
  const g=B3SB.on?B3SB.g:null,wide=!!g&&g.mode==='wide',up=!!g&&g.mode==='up',cmd=B3.active&&battle.state==='command'&&B3.ui==='deck'&&!!B3.actor;
  b3ListHome(g);
  app.classList.toggle('rose',b3pOn());
  if(!cmd) { el.classList.remove('show'); el.style.display='none'; BL.shown=false; return; }
  const u=B3.actor,v=B3.view.u[u.key],have=v?v.pep:u.pep,det=b3Details(),W=B3_FORECAST,free=b3Granted()===u,rose=b3pOn(),side=wide?'rib':false;
  const pv=B3.pvNow,os=b3AimOpt(),af=os?os.units.filter(t=>t.side==='foe'):[],rec=rose?(b3Rec()||null):null;
  const partner=blPartner(u),names={a:u.name,p:partner};
  let rib=null;
  const price=(x,r)=>{
    if(r.free) return '<span class="pc2 free">'+W.free+'</span>';
    if(x.ruckus) return '<span class="pc2 cmb">'+x.P.cost+'%</span>';
    if(x.S.slot==='basic') return '<span class="pc2 up"><span class="cns">'+'<i class="on"></i>'.repeat(B3_RULES.pep.basic)+'</span><b>↑</b>'+W.pepWord+'</span>';   // the coins say how much Pep the Basic gives
    if(!x.cost) return '<span class="pc2 free">'+W.free+'</span>';
    let h=''; for(let i=0;i<x.cost;i++) h+='<i class="'+(i<have?'on':'')+'"></i>';
    return '<span class="pc2'+(x.cost>have?' no':'')+'"><span class="cns">'+h+'</span>'+W.pepWord+'</span>';
  };
  const flavs=x=>{ if(!x.ruckus) return x.S.flavor.slice(); const a=B3_SKILLS[u.basic],b=B3_SKILLS[x.P.partner.basic]; return [...new Set([].concat(a?a.flavor:[],b?b.flavor:[]))]; };
  const row=(sec,r)=>{
    const x=r.x,i=r.i,hi=i===B3.sel,why=x.can.ok?null:x.can.why,fl=flavs(x),basic=sec.badge===W.badge.basic;
    let peeve=false,resist=false;
    if(hi&&af.length&&pv&&pv.P) { const T=pv.P.tgts; peeve=af.some(t=>T[t.key]&&T[t.key].peeve); resist=!peeve&&af.length===1&&!!(T[af[0].key]&&T[af[0].key].resist); }
    else if(!hi&&x.S&&x.S.power) peeve=bxPeeve(x,false,u);
    const recMe=rose&&rec&&rec.skill===x.id;
    const wk=peeve?'<span class="wk">'+W.weak+' '+blHeart+' '+B3_RULES.peeve+'x</span>':resist?'<span class="wk">'+btEsc(bxW(W.resist,{flavor:''}).trim())+'</span>':recMe?'<span class="tag rec">'+W.recTag+'</span>':'';
    const ic=rose?'<span class="em">'+(x.ruckus?bpIcon('b3_ruckus',28):fl.map(f=>bpIcon(B3P_FLAV[f],28)).join(''))+'</span>':blFlIcon(fl[0]||'support');
    const short=x.ruckus?bxW(B3_RUCKUS[x.ruckus].short,names):(x.S.short||''),desc=x.ruckus?bxW(B3_RUCKUS[x.ruckus].desc,names):(x.S.desc||'');
    const kind=bxKind(x);
    const txt=btEsc(bxW((hi&&det?desc:short)||'',names));
    if(hi) rib={plq:'<span class="rp">'+blFlIcon(fl[0]||'support')+'<b>'+btEsc(x.ruckus?bxW(W.withP,{p:x.P.partner.name}):x.S.flavor.map(f=>B3_FLAVORS[f].name).join(' and '))+'</b></span>',txt};
    const line=side!=='rib'&&(hi||det)?'<div class="dsc'+(hi?' open':'')+'" data-i="'+i+'">'+(hi?txt:btEsc(bxW(short,names)))+'</div>':side==='rib'&&det&&!hi?'<div class="dsc" data-i="'+i+'">'+btEsc(bxW(short,names))+'</div>':'';
    return '<div class="row'+(hi?' hi':'')+(why?' poor':'')+(basic?' basic':'')+(x.ruckus?' combo':'')+(r.free?' free':'')+(wk?' haswk':'')+'" data-i="'+i+'" data-id="'+btEsc(x.id)+'" role="button" aria-pressed="'+hi+'">'
      +blFR(hi?'f-band':'f-row')+'<span class="ic">'+ic+'</span><span class="nm">'+price(x,r)+wk+btEsc(x.name)+'</span>'+(det?'<span class="kd">'+btEsc(kind)+'</span>':'')+'</div>'+line;
  };
  const sec=s=>{
    const spine=s.vibe?(()=>{ const art=blVibeArt(s.vid),rk=s.vibe&&!b3IsFree(s.vid)?blVibeRank(u,s.vid):0;
      return '<span class="vb v'+s.vibe+'">'+blFR('f-crest')+'<i class="art">'+(art?'<img src="art/ui/battle/'+art+'.webp" alt="">':blStarArt)+'</i><b>'+btEsc(s.v.name)+'</b>'
        +(rk?'<i class="rk" title="Rank '+rk+'">'+[1,2,3,4,5].map(n=>'<u class="'+(n<=rk?'on':'')+'"></u>').join('')+'</i>':'')+'</span>'; })()
      :'<span class="bdg"><b>'+btEsc(s.badge)+'</b></span>';
    return '<div class="sec'+(s.vibe?' sv sv'+s.vibe+' rkd':' sb')+'">'+spine+s.rows.map(r=>row(s,r)).join('')+'</div>';
  };
  const secs=blSections(u,free),casual=b3IsFree(u.vibe);
  const subTxt=casual?W.casual:bxW(W.rankTag,{n:u.rank||1,sub:b3Subtitle(b3VibeOf(u.vibe),u.rank||1)});
  const frame='<div class="ttl" data-t="'+btEsc(u.name)+'">'+btEsc(u.name)+'</div>'+'<div class="tsub">'+btEsc(subTxt)+'</div>'+'<div class="pnl">'+blFR('f-wood')+'<div class="scr">'+secs.map(sec).join('<i class="rl">'+blFR('f-rail')+'</i>')+'</div></div>'
    +(B3.keys&&!up?'<div class="keys">'+W.keysHint+'</div>':'');
  const wasShown=BL.shown,slide=BL.actor&&BL.actor!==u.key&&BL.x!=null?'slide':wasShown?null:'in';   // the mock slides from where the list stood (it stays where it was while a move plays)
  const r=up||g&&g.mode==='short'?null:g.bar;
  el.innerHTML=frame; el.className=(side?'rib':'')+(r&&r.w<300?' nw':''); el.dataset.actor=u.key; BL.actor=u.key;
  el.style.display='flex'; el.style.visibility='hidden';
  const scr=el.querySelector('.scr');
  // a render that comes while the 180 ms slide is still running (the screen draws several times per turn) must not cut it short: it leaves the left edge alone
  const sliding=wide&&BL.slideAt&&performance.now()-BL.slideAt<260&&BL.x===r.x;
  if(wide) Object.assign(el.style,{width:r.w+'px',top:r.top+'px',maxHeight:(r.bottom-r.top)+'px',height:'auto'});
  if(wide&&!sliding) el.style.left=r.x+'px';
  else { el.style.left=el.style.top=el.style.width=el.style.maxHeight=el.style.height=''; }
  // rows sit inside sections, so the highlighted row is measured against the scroll box
  const hiEl=scr.querySelector('.row.hi'),ds=scr.querySelector('.dsc.open');
  if(hiEl) { const sr=scr.getBoundingClientRect(),z=(g&&g.z)||1,y0=sr.top-scr.scrollTop*z,top=(hiEl.getBoundingClientRect().top-y0)/z-6,bot=((ds&&!side?ds:hiEl).getBoundingClientRect().bottom-y0)/z+8;
    if(bot>scr.scrollTop+scr.clientHeight) scr.scrollTop=bot-scr.clientHeight; if(top<scr.scrollTop) scr.scrollTop=top; }
  const upd=()=>{ const m=el.querySelector('.more'),left=scr.scrollHeight-scr.clientHeight-scr.scrollTop>6;
    if(left&&!m) { const e=document.createElement('span'); e.className='more'; e.textContent=W.moreBelow; el.querySelector('.pnl').appendChild(e); } else if(!left&&m) m.remove(); };
  upd(); scr.onscroll=upd;
  // the pointer on the frame's right edge, at the acting member's shoulder height (wide screens)
  const pn=el.querySelector('.pnl');
  if(wide&&g.act&&pn) { const bk=document.createElement('i'); bk.className='beak'; const y=g.act.y-r.top-pn.offsetTop; bk.style.top=Math.max(16,Math.min(pn.offsetHeight-30,y))+'px'; pn.appendChild(bk);
    const hr=el.querySelector('.row.hi'),br=bk.getBoundingClientRect(),rr=hr&&hr.getBoundingClientRect(); if(rr&&br.bottom>rr.top&&br.top<rr.bottom) bk.classList.add('hid'); }   // the gold band takes the pointer's place when they meet
  BL.rib=rib; b3PlaceRibbon(el,scr,g,r,rib,det);
  const so=scr.onscroll; scr.onscroll=()=>{ so&&so(); b3PlaceRibbon(el,scr,g,r,BL.rib,det,true); };
  // a turn change slides the list from where it stood to the new member (180 ms)
  const ox=BL.x,nx=wide?r.x:null; BL.x=nx;
  el.style.visibility='';
  if(wide&&slide==='slide'&&ox!=null&&Math.abs(ox-nx)>1) { el.style.transition='none'; el.style.left=ox+'px'; void el.offsetWidth; el.style.transition='left .18s ease-out'; el.style.left=nx+'px'; BL.slideAt=performance.now(); }
  else if(!sliding) el.style.transition='none';
  el.classList.add('show'); if(side) el.classList.add('rib');
  el.style.animation=slide==='in'||slide==='slide'?'':'none'; BL.shown=true;
}
// The ribbon of the highlighted move (wide screens): one strip as tall as its row plus 4 px above and below, laid over the list: [picture][name][price, Weak!],
// a dashed brass seam on the frame's right border, [flavor pill][the move's line], ending in a swallowtail. It unrolls left to right (220 ms) when another move is
// highlighted. R19 (Tom 11-30 19:48): the words have 6 px more right room than the mock's, so no word reaches the 14 px notch.
function b3PlaceRibbon(bar,scr,g,r,rib,det,moved) {
  const old=bar.querySelector('.ability-ribbon'); if(old) old.remove(); const hi=scr.querySelector('.row.hi'),pn=bar.querySelector('.pnl');
  if(!g||g.mode!=='wide'||!hi||!rib) return;
  const z=g.z||1,B=bar.getBoundingClientRect(),H=hi.getBoundingClientRect(),P=pn.getBoundingClientRect(),SC=scr.getBoundingClientRect();
  if(H.bottom<SC.top+8||H.top>SC.bottom-8) return;   // scrolled out of the list's window
  const left=(H.left-B.left)/z-4,top=(H.top-B.top)/z-4,rowW=H.width/z,rowH=H.height/z,seam=(P.right-B.left)/z-left-4,avail=g.W-8-(r.x+(P.right-B.left)/z)-2,pad=det?38:26,tail=det?40:28;
  const rb=document.createElement('div'); rb.className='ability-ribbon';
  const c=hi.cloneNode(true); c.classList.add('ribrow'); ['data-i','data-id','aria-pressed','role'].forEach(a=>c.removeAttribute(a)); const fr=c.querySelector('.fr'); if(fr) fr.remove();
  rb.innerHTML='<div class="rbg"></div><i class="seam" style="left:'+seam+'px"></i><div class="rx" style="left:'+(seam+9)+'px;width:'+Math.max(120,avail-9-pad)+'px"><span class="ri">'+rib.plq+'<span class="tx">'+rib.txt+'</span></span></div><i class="curl"></i>';
  c.style.width=rowW+'px'; c.style.margin='0'; delete c.dataset.grown; rb.insertBefore(c,rb.children[1]);
  Object.assign(rb.style,{left:left+'px',top:top+'px',height:(rowH+8)+'px'}); bar.appendChild(rb);
  // as wide as its words need, never past the screen; taller only when the words need more than the row's height (Details on)
  const rx=rb.querySelector('.rx'),ri=rx.querySelector('.ri'); rx.style.width='max-content'; const need=Math.min(rx.offsetWidth+2,Math.max(120,avail-9-pad)); rx.style.width=need+'px';
  const extra=Math.max(0,ri.offsetHeight-(rowH+8)+6);
  if(extra&&!hi.dataset.grown) { hi.dataset.grown=1; hi.style.marginTop=hi.style.marginBottom=(Math.ceil(extra/2)+4)+'px';
    const m=Math.ceil(extra/2)+6,h2=hi.getBoundingClientRect(),s2=scr.getBoundingClientRect(),b0=(h2.bottom-s2.top)/z+m-scr.clientHeight; if(b0>0) scr.scrollTop+=b0;
    const t0=(hi.getBoundingClientRect().top-s2.top)/z-m; if(t0<0) scr.scrollTop+=t0;
    return b3PlaceRibbon(bar,scr,g,r,rib,det,moved); }
  if(hi.dataset.grown) { const mg=(parseFloat(hi.style.marginTop)||4)-4; rb.style.top=(top-mg)+'px'; rb.style.height=(rowH+8+2*mg)+'px'; c.style.top=(4+mg)+'px'; }
  rb.style.width=(seam+9+need+tail)+'px';
  const key=B3.actor.key+':'+B3.sel+':'+B3.F.turnLog.length; if(moved||BL.key===key) rb.classList.add('still'); BL.key=key;
}
// Where the list lives: a wide screen puts it in the design layer; a short or upright screen keeps it in the old grid's side column.
function b3ListHome(g) {
  const el=$('b3-list'); if(!el) return;
  const want=g&&g.mode==='wide'?$('b3-bar'):$('b3-lw'); if(want&&el.parentNode!==want) { want.appendChild(el); BL.x=null; }
}

window.addEventListener('DOMContentLoaded',()=>{ if(window.__LE) Object.assign(window.__LE,{b3Set,B3SB,b3StoryGeo,b3StoryPlace,b3RenderList}); });
