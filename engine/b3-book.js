'use strict';
// engine/b3-book.js: the frame of the storybook battle screen in Battle 3 (cards c-b3port1 to c-b3port5; plan claude/b3story-plan.md,
// "Port to the game", G2). The plan calls this file engine/b3-story.js; that name was already taken by the story-fight file (stage 15), so it is b3-book.js.
// It is the game's copy of the approved mock's geo() and its constants D (the mock page, deleted by b3story2; its numbers are kept in tools/b3_golden.json). Those numbers are the
// measure: change a number here only by Tom's word. Battle 3 only: #battle.v3 (b3-book.css). Battle 2 never reads this file.
// What it does:
//   1. b3StoryGeo(): from the battle box's width and height, the mode (wide, short, up), the scale z, and the boxes of the turn bar, tools, list,
//      plate, Combo bar and cards. Written in the mock's "design" pixels: on a wide screen the design (951 x 648 on the Duo) is shown whole and scaled by z.
//   2. b3StoryPlace(): writes the layer #b3-bar (the design, scaled), puts the canvas so that it fills the battle screen (cover, pinned to the bottom,
//      as the mock's backdrop does) and works out where the family and the monsters stand, from the mock's SLOT, FAM_H, FOE_ONE, FOE_F and FOE_B tables.
//   3. The standing spots: engine/b3-play.js asks b3StoryHome(u) (feet and centre of a family member, in canvas units), b3StoryFigK(u) (how much
//      that member's picture is scaled so that the figure is as tall as the mock's) and b3StoryFoes() (the place and size of each monster).
// Canvas units are the game's 576 x 324. One canvas unit is k screen pixels, k = max(W / 576, H / 324) (cover); screen x = left + x * k and
// screen y = top + y * k, with the canvas pinned to the bottom of its box (top = bottom - 324 k) and centred across.
// Every size follows the mock's geo(): a wide screen, a short sideways one (the whole screen is the scene) and an upright one (the scene is a 2 to 1 row under the top edge).
const B3SB={on:false,g:null,key:'',cv:null,fam:{},foe:{},spc:{},ro:null};
// The mock's constants D (app.js), in design pixels at 951 x 648.
const B3SB_D={turns:{x:12,y:15,w:446,h:63},toolsR:18,bar:{x:373,w:280,top:76,bottom:476,wider:40},plate:{x:96,y:466,w:255},mi:{x:127,y:473,w:238},combo:{x:35,y:546,w:390,h:96},cards:{x:460,y:554,w:435,h:78}};
// The family's heights in design pixels (the comp's, times B3_GROW).
const B3_GROW=1.32;   // grow1 (then grow2, 12-01 23:50: another 10%, 1.2 x 1.1) (Tom 2026-12-01: "now that we've redone the battle area and we have so much more space"): every party member and every enemy except a boss is drawn 20% larger
const B3SB_FAM_H={grace:175*50/71*B3_GROW,tom:175*B3_GROW,rose:175*40/71*B3_GROW,deedee:175*65/71*B3_GROW,tnb:175*70/71*B3_GROW,nara:175*42/71*B3_GROW,
  amy:175*65/71*B3_GROW,justin:175*76/71*B3_GROW,olivia:175*68/71*B3_GROW,boppy:175*67/71*B3_GROW};   // b3famsize, heightfix1 (Tom 12-04: Grace looked almost as tall as Tom): everyone at Tom's scale (175 for 71 in) times their real inches over 71 (data/heights.json), no comp heights
// lineup2 (Tom 12-02 06:38, after rowcol1's two upright lines: "too much overlap and you can't see some characters ... ensures each character is mostly visible in the default lineup stance.
// You may use spacing, staggering or any other layout technique"): the family's standing spots (centre x, feet y, design pixels).
// The rule is the staggered line of the classic side-view battles: nobody stands directly in front of anybody. A figure here is about 85 wide and 231 tall and the family's ground is
// 242 wide and 76 deep (the painted floors begin near y 400 to 430), so an upright line hides people however it is spaced; what shows a figure is the room beside it.
//  - Each row (the status screen's Front or Back) is ONE slanted line: its members in party order, each one a step to the right and a step down the screen. A line always runs the
//    whole depth of the ground (top..bottom), so a line of four is shallow and a line of two is steep (as the monsters' Front and Back columns are spread).
//  - The Front row's line is nearest the monsters. The Back row's line starts again at the top, to its right. With room to spare there is up to `gap` of clear ground between
//    the two lines' boxes; when the ground is short the boxes touch there.
//  - The step sideways is fitted to the figures so that every member gives up the SAME share of their own picture to the neighbour standing in front of them (`cover`; the boxes of
//    the default four: about a sixth). When the ground is short the share rises for all alike, and it never falls under `cover` (a line with room to spare stays a line and
//    starts `spare` of that room in from the left). `step`: the least a line moves sideways per member.
//  - left/right: the ground the boxes stay inside (left: the ability list's edge on a short screen, and its 24 px beside the acting member on a wide one; right: the screen edge
//    of a short screen). Test: node tools/b3_lineup_test.js.
const B3SB_LINE={left:684,right:926,top:436,bottom:512,gap:24,cover:.15,step:10,spare:.25};
function b3StoryFormation(P) {   // P: the party (array of units with .id, .key, .row and .slot). Returns {key:[x,y]} in design pixels (feet), or {}.
  const L=B3SB_LINE,H=u=>B3SB_FAM_H[u.id]||150*B3_GROW,W=u=>H(u)*(B3SB_FAM_W[u.id]||.4),out={};
  const rows=['front','back'].map(r=>P.filter(u=>(u.row==='back'?'back':'front')===r).sort((a,b)=>a.slot-b.slot)).filter(c=>c.length),line=[].concat(...rows),n=line.length;
  if(!n) return out;
  const mid=(L.top+L.bottom)/2,Y=[]; for(const col of rows) col.forEach((u,j)=>Y.push(col.length>1?L.top+j*(L.bottom-L.top)/(col.length-1):mid));
  // pair i is member i and the next one along. In a line: their boxes touch at `touch`, and each pixel they close up costs member i 1/k of their picture (the next one's box
  // covers i's box over `oy` of its height). At the row break (brk): the boxes touch, plus whatever clear ground is to spare.
  const brk=rows.length>1?rows[0].length-1:-1,pair=[];
  for(let i=0;i<n-1;i++) { const a=line[i],b=line[i+1],touch=(W(a)+W(b))/2,oy=Math.min(H(a),H(b)-(Y[i+1]-Y[i])); pair.push(i===brk?{fix:touch}:{touch,k:oy>0?W(a)*H(a)/oy:1e6}); }
  const room=(L.right-W(line[n-1])/2)-(L.left+W(line[0])/2),dx=(q,c)=>q.fix||Math.max(L.step,q.touch-c*q.k),span=c=>pair.reduce((t,q)=>t+dx(q,c),0);
  let c=L.cover; if(span(c)>room) { let lo=c,hi=1; for(let k=0;k<30;k++) { c=(lo+hi)/2; if(span(c)>room) lo=c; else hi=c; } c=hi; }
  const fit=span(c)>room?room/span(c):1;   // only if even the least step does not fit: close everything up alike
  const free=Math.max(0,room-span(c)),gap=brk<0?0:Math.min(L.gap,free);
  let x=L.left+W(line[0])/2+(free-gap)*L.spare;
  line.forEach((u,i)=>{ out[u.key]=[x,Y[i]]; if(i<n-1) x+=dx(pair[i],c)*fit+(i===brk?gap:0); });
  // heightfix1: a small member standing last behind a big one must not leave the big one's picture past the ground's edge (the room above counts only the last box)
  for(let i=n-1;i>=0;i--) { const u=line[i],lim=L.right-W(u)/2,nx=i<n-1?Math.min(lim,out[line[i+1].key][0]-L.step):lim; if(out[u.key][0]>nx) out[u.key][0]=nx; }
  return out;
}
// Each figure's width over its height in the mock's own pictures: the list's step and its pointer stand off the figure's box, as the mock's famPos does.
const B3SB_FAM_W={grace:.4176,tom:.3574,rose:.3456,deedee:.3588,tnb:.3897,nara:.6338,amy:.36,justin:.32,olivia:.39,boppy:.40};   // b3famsize: mean row width over height of their idle pictures, scaled like the others'
// The monsters: one stands where The Big One stands in the comp; more than one share that ground, Front row nearer the family.
// FOE_W is the width of the one monster the comp draws (The Big One). FOE_ONE_MAX caps a single other boss at that width.
const B3SB_FOE_W={bigone:311},B3SB_FOE_ONE=[188,452];
const B3SB_FOE_HOVER=14;   // the comp's lift of a hovering monster (FOE_HOVER.skeeter)
const B3SB_WANT={one:150},B3SB_FOE_ONE_MAX=311;
// H1 (b3storyt; design px at 951 x 648, a spot is the middle of the feet): the formations of several monsters. right: where the list's plaques begin.
const B3SB_FORM={right:310,
  f:{1:[[258,420]],2:[[262,335],[246,488]],3:[[264,300],[210,404],[264,512]]},
  b:{1:[[96,404]],2:[[98,318],[84,472]]},
  boss:{at:[170,414],w:128,f:{1:[[268,480]],2:[[268,322],[266,496]],3:[[268,322],[266,496],[268,410]]},b:{1:[[62,402]],2:[[62,304],[58,476]]}}};
// short and upright screens (the mock's FOE_F and FOE_B, as in the mock's foePos): several monsters stand where the first comp put them, 104 wide in the Front row and 96 in the Back.
const B3SB_FOE_F={1:[[300,400]],2:[[320,300],[262,430]],3:[[330,245],[228,330],[330,415]]},B3SB_FOE_B={1:[[118,340]],2:[[112,270],[118,400]]};

// ---------- geometry (the mock's geo(), with the battle's own state in place of the mock's) ----------
const b3StoryLive=()=>B3.F?B3.F.foes.filter(f=>b3Alive(f)).length:1;
function b3StorySafe() {
  const cs=getComputedStyle($('b3-app')),v=[cs.paddingTop,cs.paddingRight,cs.paddingBottom,cs.paddingLeft].map(parseFloat);
  return {t:v[0]||0,r:v[1]||0,b:v[2]||0,l:v[3]||0};
}
// The family's places in design pixels, for the list's step (g.act). Width from the picture's own shape.
function b3StoryFamBoxes(g) {
  const out={},P=B3.F.party,T=b3StoryFormation(P);
  P.forEach(u=>{ const at=T[u.key]; if(!at) return; const h=(B3SB_FAM_H[u.id]||150*B3_GROW)*g.ks,w=h*(B3SB_FAM_W[u.id]||.4),cx=g.sxR(at[0]),feet=g.syB(at[1]); out[u.key]={x:cx-w/2,y:feet-h,w,h,cx,feet}; });
  return out;
}
function b3StoryGeo(RW,RH,sf) {
  const up=RH>RW,short=!up&&RH<500,pad=8,gap=6,D=B3SB_D,g={up,short,sf,pad,gap,z:1,W:RW,H:RH};
  const live=b3StoryLive();
  if(!up&&!short) {
    const z=Math.min(RW/951,RH/648),W=RW/z,H=RH/z,dx=W-951,dy=H-648;   // the design shown whole: scaled up on a bigger screen, down on a slightly smaller one
    Object.assign(g,{mode:'wide',z,W,H,dx,dy,ks:1,LX:40,RX:920+dx,BY:505+dy,x0:8,x1:W-8,y0:8,y1:H-8,TB:77});
    g.scene={x:0,y:0,w:W,h:H};g.turns=Object.assign({},D.turns);g.tools={r:W-D.toolsR,y:0};
    // Tom 12-01 (15:37): on a taller screen the list stays up under the turn bar and grows downward (its top moves down by at most 8 design px), so a long list needs no scroll
    g.bar={x:D.bar.x+dx,w:D.bar.w,top:D.bar.top+Math.min(dy,8),bottom:D.bar.bottom+dy};
    // Tom 11-30: the list is 40 px wider than his comp, to the left, so names fit. Only beside one monster, and then it ends above the monster's HP bar.
    if(live===1) { g.bar.x-=D.bar.wider; g.bar.w+=D.bar.wider; g.bar.top+=3; g.bar.bottom=Math.min(g.bar.bottom,D.mi.y+dy-9); }
    // Tom 12-01 (fix-b3storyv-play): "While staying aligned to the right in the same way the frame should be increased by 25%": beside one monster the list is 25% wider, its right edge where it was
    if(live===1) { const r0=g.bar.x+g.bar.w; g.bar.w=Math.round(g.bar.w*1.25); g.bar.x=r0-g.bar.w; }
    g.sxL=X=>g.LX+(X-40)*g.ks; g.sxR=X=>g.RX-(920-X)*g.ks; g.syB=Y=>g.BY-(505-Y)*g.ks;
    /* Tom 12-01 (comp-1201-select, R29): the list always sits directly LEFT of the member whose turn it is, 24 px from them, with a pointer to them.
       It may cover the members further left; it never covers the acting member. (This replaces the shared steps of 11-30.) */
    if(B3.F&&B3.actor) { const fa=b3StoryFamBoxes(g)[B3.actor.key],home=g.bar.x+g.bar.w;
      if(fa) { const right=Math.max(home,fa.x-24); g.bar.x=right-g.bar.w; g.act={x:fa.x,y:fa.y+fa.h*.34}; } }
    g.plate={x:D.plate.x,y:D.plate.y+dy,w:D.plate.w};g.combo={x:D.turns.x-Math.round(CG_M.offset[0]*Math.min(CG.maxS||.65,D.combo.w/CG_M.canvas[0])),y:D.combo.y+dy,w:D.combo.w,h:D.combo.h};   // doublegaugeleft1 (Tom 12-05 22:08): the Double Team bar's track starts at the page's left margin, in line with the turn bar (its picture has a 40 px margin of its own)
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
// The box the canvas fills, in battle-screen pixels. Wide and short screens: the whole screen. Upright: the mock's 2 to 1 scene row under the top edge (the canvas is 16:9, pinned to the bottom of it).
function b3StoryBox(g,B) {
  if(g.mode!=='up') return {x:0,y:0,w:B.clientWidth,h:B.clientHeight};
  return {x:0,y:g.scene.y,w:g.scene.w,h:g.scene.h};
}
// Called on every render and every resize while a Battle 3 fight is on screen. Returns the geometry.
function b3StoryPlace() {
  const B=$('battle'),app=$('b3-app'),layer=$('b3-bar'); if(!B3SB.on||!B||!app||!layer||!B.clientWidth||!B.clientHeight) return null;
  const sf=b3StorySafe(),g=b3StoryGeo(B.clientWidth,B.clientHeight,sf);
  B3SB.g=g;
  // the layer that holds the turn bar and the tools: the design, scaled by z, over the whole screen
  Object.assign(layer.style,{left:'0px',top:'0px',width:g.W+'px',height:g.H+'px',transform:g.z===1?'':'scale('+g.z+')'});
  app.classList.toggle('sb-wide',g.mode==='wide'); app.classList.toggle('sb-short',g.mode==='short'); app.classList.toggle('sb-up',g.mode==='up');
  let toolsR=g.tools.r;
  const tl=$('b3-tools'); if(tl) Object.assign(tl.style,{right:(g.W-toolsR)+'px',top:g.tools.y+'px',left:'auto'});
  if(g.mode!=='wide'&&tl&&tl.offsetWidth>0) g.turns.w=Math.max(120,Math.floor(toolsR-tl.offsetWidth/g.z-g.turns.x-8));   // short and upright: the turn bar fills the room up to the tools (more faces, so a boss's wind-up badge stays on it) and stops short of them
  // the list's host: on a wide screen the side strip is empty (the list is in the design layer); on short and upright screens it is docked where the mock puts it
  // (the sheet under the combo on an upright screen, the list's own place on a short one)
  const sd=$('b3-side');
  if(g.mode!=='wide') {
    const r=g.mode==='up'?g.sheet:{x:g.bar.x,y:g.bar.top,w:g.bar.w,h:Math.max(60,g.bar.bottom-g.bar.top)};
    sd.style.cssText='display:flex;flex-direction:column;min-height:0;min-width:0;position:absolute;left:'+r.x+'px;top:'+r.y+'px;width:'+r.w+'px;height:'+r.h+'px;right:auto;bottom:auto;z-index:21';
  }
  else sd.style.cssText='display:none';
  // the canvas: cover, pinned to the bottom of its box
  const st=app.querySelector('.battle-stage'),cv=$('battle-canvas'),box=b3StoryBox(g,B);
  { st.style.cssText='position:absolute;left:'+box.x+'px;top:'+box.y+'px;width:'+box.w+'px;height:'+box.h+'px;aspect-ratio:auto;overflow:hidden'; }
  const k=Math.max(box.w/576,box.h/324),cw=576*k,ch=324*k,left=box.x-(cw-box.w)/2,top=box.y+box.h-ch;
  cv.style.cssText='position:absolute;display:block;max-width:none;max-height:none;margin:0;aspect-ratio:auto;left:'+(left-box.x)+'px;top:'+(top-box.y)+'px;width:'+cw+'px;height:'+ch+'px';
  const cvx={k,left,top,box};
  const key=[g.mode,g.z.toFixed(4),g.W.toFixed(1),g.H.toFixed(1),k.toFixed(4),left.toFixed(1),top.toFixed(1),g.ks.toFixed(4),B3.F?B3.F.party.length+':'+B3.F.foes.length+':'+B3.F.party.map(u=>b3StoryIdleVis(u)+(u.row==='back'?'b':'f')).join(','):''].join('|');
  B3SB.cv=cvx;
  if(key!==B3SB.key) { B3SB.key=key; b3StoryFamilySpots(); if(B3.F&&B3P.foe) b3StoryFoes(); }
  return g;
}
// screen pixels (battle-screen box) to canvas units
const b3StoryW=(sx,sy)=>({x:(sx-B3SB.cv.left)/B3SB.cv.k,y:(sy-B3SB.cv.top)/B3SB.cv.k});
// The family: the mock's SLOT table for the party's size, in the party's order. fam[key] = {cx, base (canvas units), fs (figure scale), slotCx}.
function b3StoryFamilySpots() {
  const g=B3SB.g,F=B3.F; B3SB.fam={}; if(!g||!F) return;
  const T=b3StoryFormation(F.party),z=g.z;
  F.party.forEach(u=>{
    const at=T[u.key]; if(!at) return; const w=b3StoryW(g.sxR(at[0])*z,g.syB(at[1])*z);
    const sp=typeof BATTLE_SPRITES!=='undefined'&&BATTLE_SPRITES[u.id],H=sp&&sp.idle?b3StoryIdleVis(u)*sp.scale:0,hPx=(B3SB_FAM_H[u.id]||150*B3_GROW)*g.ks*z;
    B3SB.fam[u.key]={cx:w.x,base:w.y,fs:H?hPx/(B3SB.cv.k*H):1};
  });
}
// The height, in picture rows, of the standing figure as it is drawn when nobody moves: the idle video's picture (loaded, or its size from its definition while it loads; rosesize2),
// else the painted idle frame; the rows below the feet are not part of the figure's height.
function b3StoryIdleVis(u) {
  const sp=BATTLE_SPRITES[u.id]; let fr=sp&&sp.idle;
  if(typeof b3cGet==='function'&&typeof bclipLoopFrame==='function') { const I=b3cGet(u.id,'idle'); if(I&&typeof bclipReady==='function'&&bclipReady(I.id)) { const f=bclipLoopFrame(I,0); if(f&&f.length) fr=f; }
    // rosesize2 (Tom 2026-12-11 21:02: "she still shrinks fown from when the battle starts to when she goes idle"): before the idle video's picture has loaded, its row count is
    // already known from its definition (data/clips/<id>.js), so the figure is sized by the idle video from the first frame, not by the painted idle (88 rows for Rose, the video is 100).
    else { const id=typeof b3cOf==='function'?b3cOf(u.id,'idle'):null,C=id&&typeof BCLIPS!=='undefined'&&BCLIPS[id]; if(C&&C.frames&&C.frames[0]&&C.frames[0].length) fr=C.frames[0]; } }
  return fr?fr.length-(fr._below||0):0;
}
// A family member's feet and centre in canvas units (null: the old spots, e.g. the Battle Guide's own stage).
function b3StoryHome(u) {
  const f=B3SB.on&&B3SB.fam[u.key]; if(!f) return null;
  return {cx:f.cx,base:f.base};   // rowcol1: the spot already follows the member's live row (a row change re-lays the lines; see the key in b3StoryPlace)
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
  const g=B3SB.g,F=B3.F; if(!g||!F||!B3SB.on) return;
  const z=g.z,fr=F.foes.filter(f=>f.row!=='back'&&B3P.foe[f.key]&&!f.add),bk=F.foes.filter(f=>f.row==='back'&&B3P.foe[f.key]&&!f.add),n=fr.length+bk.length;
  const put=(f,at,want,one)=>{ const L=B3P.foe[f.key]; if(!L) return;
    const rel=(L.def.shrink||1)*(b3Look(f).size||(f.D&&f.D.size)||(f.D&&f.D.role==='boss'&&!f.add?B3_BOSS_SIZE:1)),spW=L.def.sprite[0].length;
    const K=f.D&&f.D.role==='boss'?1:B3_GROW;   // grow1: a boss keeps its size
    let wd=one?(B3SB_FOE_W[f.id]?B3SB_FOE_W[f.id]:Math.min(want*rel*K,B3SB_FOE_ONE_MAX)):want*K;   // several monsters: every one is as wide as the mock draws it (H1), a boss wider
    let cx=g.sxL(at[0]);
    if(!one&&g.mode==='wide') { const wp=wd*g.ks,lim=g.sxL(B3SB_FORM.right); let x=cx-wp/2; if(x+wp>lim) x=lim-wp; if(x<g.x0+6) x=g.x0+6; cx=x+wp/2; }   // (the mock clamps a formation on wide screens only)
    // a hovering monster (a Skeeter Swarm) is lifted by the comp's amount (FOE_HOVER, 14 design px); the game's own hover (b3FoeBox) is added on top of py, so it is taken back out here
    const hovU=(B3_FOE_LOOK[L.def.id]||{}).hover||0,hovMock=hovU?B3SB_FOE_HOVER*g.ks*z:0,w=b3StoryW((one?g.sxL(at[0]):cx)*z,g.syB(at[1])*z-hovMock);
    L.px=w.x; L.py=w.y+hovU; L.sc=(wd*g.ks*z/B3SB.cv.k)/spW; };
  if(n===1) { put(fr[0]||bk[0],B3SB_FOE_ONE,B3SB_WANT.one,true); return; }
  if(g.mode!=='wide') {   // the first comp's tables (the mock's foePos)
    fr.forEach((f,k)=>put(f,(B3SB_FOE_F[Math.min(3,fr.length)]||B3SB_FOE_F[3])[k%3],104));
    bk.forEach((f,k)=>put(f,(B3SB_FOE_B[Math.min(2,bk.length)]||B3SB_FOE_B[2])[k%2],96));
    return;
  }
  // H1 (wide screens, more than one monster): a Front column near the centre and a Back column to the left, a little higher and at 90%; a living Front-row boss stands between them
  const boss=fr.find(f=>b3Alive(f)&&f.D&&f.D.role==='boss')||null,T=boss?B3SB_FORM.boss:B3SB_FORM,fr2=fr.filter(f=>f!==boss),wf=boss?84:96;
  if(boss) put(boss,B3SB_FORM.boss.at,B3SB_FORM.boss.w,false);
  fr2.forEach((f,k)=>put(f,(T.f[Math.min(3,fr2.length)]||T.f[2])[k%3],wf,false));
  bk.forEach((f,k)=>put(f,T.b[Math.min(2,bk.length)][k%2],wf*.9,false));
}
function b3StoryOn(on) {
  B3SB.on=!!on; B3SB.key=''; B3SB.fam={};
  if(!on) { if(B3SB.ro) { B3SB.ro.disconnect(); B3SB.ro=null; } { const e=$('b3-side'); if(e) e.style.cssText=''; } return; }   // (the inline place of the list host must not outlive the fight: battle 2 hides it by stylesheet)
  if(typeof ResizeObserver!=='undefined'&&!B3SB.ro) { B3SB.ro=new ResizeObserver(()=>{ if(B3SB.on&&B3.active) b3Render(); }); B3SB.ro.observe($('battle')); }
}

// A check's hook (tools/b3_golden_test.py, __LE.b3Set): set a member's Pep, the highlighted move and the aim, then draw. {pep:{tom:5}, move:<entry id, name or index>, aim:<option key>}.
// It changes only what the screen shows for the person picking; no rule runs.
function b3Set(o) {
  o=o||{}; const F=B3.F; if(!F||!B3.active) return false;
  if(o.pep) for(const k of Object.keys(o.pep)) { const u=F.party.find(x=>x.id===k||x.key===k); if(!u) continue; u.pep=Math.max(0,Math.min(B3_RULES.pep.max,o.pep[k])); const v=B3.view&&B3.view.u&&B3.view.u[u.key]; if(v) v.pep=u.pep; }
  // Test states (cards c-b3port2 and c-b3port3): a member knocked out (the Anyone section), the Combo gauge, a granted free Skill. Used by tools/b3_golden_test.py only.
  if(o.ko) for(const k of o.ko) { const u=F.party.find(x=>x.id===k||x.key===k); if(!u) continue; u.hp=0; u.ko=true; const v=B3.view&&B3.view.u&&B3.view.u[u.key]; if(v) { v.hp=0; v.ko=true; } }
  if(o.ruckus!=null) { F.ruckus=o.ruckus; if(B3.view) B3.view.ruckus=o.ruckus; }
  if(o.free!=null) F.grant=o.free?{key:B3.actor.key,by:F.party.find(x=>x!==B3.actor).key,maxPep:o.free.maxPep||6,free:!!o.free.free,basic:false}:null;
  if(B3.ui==='deck'&&B3.actor&&battle.state==='command') {
    B3.deck=b3DeckBuild();
    const mv=o.move!=null?o.move:o.sel; if(mv!=null) { const i=typeof mv==='number'?mv:B3.deck.findIndex(e=>e.id===mv||e.name===mv||(e.S&&e.S.id===mv)); if(i>=0&&B3.deck[i]) { if(B3.deck[i].menu) B3.menu=B3.deck[i].menu; B3.sel=i; B3.look=null; B3.note=''; b3AimDefault(B3.deck[i]); } }
    if(o.aim) B3.aimK=o.aim;
  }
  b3Render(); return true;
}
// ================================================================================================================================
// The list of moves (card c-b3port2; plan "Port to the game" G2 point 4, G4 R3 to R11 and R17, I3 R18 to R23, I4 R28).
// #b3-list is the mock's #bar: drawn from B3.deck (engine/b3-deck.js) by b3RenderList, which follows the mock's barHtml, sections, secHtml, rowHtml and
// priceHtml, and its showBar (side note first, the pointer, the 180 ms slide). The class names are the mock's own (.ttl, .pnl, .scr,
// .sec, .row, .vb, .bdg, .rl, .dsc, .pc2, .wk, .beak, .dscroll); the rules are in b3-book.css.
// Where it lives: a wide screen puts it in the design layer #b3-bar at the mock's own place (b3StoryGeo's g.bar); a short or upright screen puts it in the
// side column #b3-side, absolutely placed where the mock puts it (g.sheet upright, g.bar short).
// A group of the deck: basic is the BASIC row, main the first Vibe, pocket the second, any (Pick-Me-Up) and ruckus (a Combo) a badge of their own; a Combo
// shows only while it is highlighted (a Combo is chosen in the battle menu's Combo entry). A free Skill's list is one Free section.
// ================================================================================================================================
const BL={x:null,actor:null,key:'',shown:false,tab:'main'};   // tab: which frame of the move list shows, 'main' or 'minor' (the pennant on its left edge, v12ledger)
const blFR=c=>'<i class="fr '+c+'"></i>';
const blStarArt='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l2.9 6.6 7.1.7-5.4 4.8 1.6 7L12 17.4 5.8 21l1.6-7L2 9.3l7.1-.7z" fill="#fff1c2" stroke="#6b4518" stroke-width="1.3"/></svg>';
const blHeart='<svg class="hrt" viewBox="0 0 18 16" aria-hidden="true"><path d="M9 15C2 10 1 6 1 4.5 1 2.5 2.8 1 4.8 1 6.6 1 8 2 9 3.4 10 2 11.4 1 13.2 1 15.2 1 17 2.5 17 4.5 17 6 16 10 9 15z" fill="#c8362c"/></svg>';
// deckfit2 (Tom 12-01: "the icons next to the abilities dont map back to the full icon library for each attack type"): the symbol inside the circle is the flavor's own
// symbol from the one library every screen uses (M2_FLSVG, engine/m2-vibes.js); this file had kept a second, hand-drawn set that had drifted from it.
function blFlIcon(f) {
  const c=B3_FLAVORS[f].color,g=(typeof M2_FLSVG!=='undefined'&&M2_FLSVG[f])||'';
  return '<svg viewBox="0 0 18 18" aria-hidden="true"><circle cx="9" cy="9" r="8.4" fill="'+c+'" stroke="#3b220f" stroke-width="1.2"/><g transform="translate(3.4 3.4) scale(.7)" fill="#3b220f" color="#3b220f">'+g+'</g></svg>';
}
// The little picture inside a Vibe's crest (deckfit2, Tom 12-01: "icons in the art library for every single vibe for every single character, so they can replace the stars"):
// the Vibe's own icon (Art Library, Props > Vibe icons; baked to art/ui/vibes/<vibe id>.webp, listed in data/vibe-art.js). vibeicons1: all 30 are in, so Grace's two old
// cut pictures are gone; a Vibe with no icon (none today) shows the star.
function blVibeArt(vid) {
  return typeof VIBE_ART!=='undefined'&&VIBE_ART.includes(vid)?'art/ui/vibes/'+vid+'.webp?v='+VIBE_ART_V:null;
}
// A Vibe's Rank as small gold stars, one per Rank (deckfit2, Tom 12-01: "if the vibe is rank 3, there should be 3 stars and no dots").
const blRankStar='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l2.9 6.6 7.1.7-5.4 4.8 1.6 7L12 17.4 5.8 21l1.6-7L2 9.3l7.1-.7z" fill="#ffe08a" stroke="#6b4518" stroke-width="2"/></svg>';
// The Skills of a Vibe its Rank has not unlocked yet, in the order they open (deckfit2, Tom 12-01: "when an ability is not yet unlocked, the space where the ability goes
// should have a dotted line with Unlocked at Level X").
function blLocked(u,vid) {
  const V=vid&&B3_VIBES[vid]; if(!V||b3IsFree(vid)) return [];
  return b3Ladder(V,blVibeRank(u,vid)).filter(r=>(r.kind==='skill'||r.kind==='cap')&&!r.open).map(r=>r.rank);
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
function blSections(u,free,tab) {
  const D=B3.deck,W=B3_FORECAST.badge,secs=[],mk=(i,x)=>({i,x,free:free?1:0});
  if(free) { const s={badge:W.free,rows:[]}; D.forEach((x,i)=>{ if(x.S) s.rows.push(mk(i,x)); }); return s.rows.length?[s]:[]; }
  // battlecmd1: the Combo list is one Combo section; the Items list one section per kind of item (Heal, Wake Up, Pep and Boost, Throw)
  if(B3.menu==='combo') { const s={badge:W.combo,rows:[]}; D.forEach((x,i)=>{ if(x.menu==='combo') s.rows.push(mk(i,x)); }); return s.rows.length?[s]:[]; }
  if(B3.menu==='items') return B3_ITEM_CATS.map(c=>({badge:B3_FORECAST.itCat[c],cat:c,rows:D.map((x,i)=>x.menu==='items'&&x.cat===c?mk(i,x):null).filter(Boolean)})).filter(s=>s.rows.length);
  // v12ledger (spec 2.7): the list has two frames. MAIN: Pick-Me-Up, the Basic and the Main Vibe's Skills (7 rows at most). MINOR (from chapter 7): the Extra Vibes Picker's picks and the second Basic.
  const minorV=[u.pocket,u.casual?u.pocket2:null].filter(v=>v&&B3_VIBES[v]),V1=u.vibe;
  const s1={vibe:1,v:b3VibeOf(V1),vid:V1,rows:[]},any={badge:W.any,rows:[]},basic={badge:W.basic,rows:[]},ms=minorV.map(v=>({vibe:2,v:b3VibeOf(v),vid:v,rows:[]}));
  const minorOf=id=>ms.find(s=>B3_VIBES[s.vid].skills.includes(id)||B3_VIBES[s.vid].basic===id)||ms[0];
  D.forEach((x,i)=>{
    if(x.menu&&x.menu!=='moves') return;
    if(blTabOf(x)==='minor') { const s=minorOf(x.S.id); if(s) s.rows.push(mk(i,x)); }
    else if(x.grp==='basic') basic.rows.push(mk(i,x));
    else if(x.grp==='any') any.rows.push(mk(i,x));
    else s1.rows.push(mk(i,x));
  });
  s1.locks=blLocked(u,V1);
  const out=tab==='minor'?ms:[any,basic,s1]; return out.filter(s=>s.rows.length||s.locks&&s.locks.length);
}
// Which frame of the list a move is on: the Extra Vibes Picker's picks and the second Basic are MINOR, everything else MAIN (b3DeckBuild's `grp`).
const blTabOf=x=>x&&x.grp==='pocket'?'minor':'main';
// Whether this member has a MINOR frame to switch to (from chapter 7, when the Minor Vibe's picks are on the list).
const blHasMinor=u=>!!(u&&u.pocketSkills&&u.pocketSkills.length);
// The pennant (spec 2.7): the same frame switches between the MAIN and the MINOR rows. A frame opens with nothing highlighted, as a turn does.
function blSwitchTab() {
  const u=B3.actor; if(!u||!B3.active||battle.state!=='command'||B3.ui!=='deck'||B3.menu!=='moves'||!blHasMinor(u)) return;
  BL.tab=BL.tab==='minor'?'main':'minor'; B3.sel=-1; B3.over=null; B3.look=null; B3.note=''; B3.aimK=null; BL.shown=false; b3Sfx('select'); b3Render();
}
function b3RenderList() {
  if(typeof b3RadHide==='function'&&!(B3SB.on&&b3RadWant(B3SB.g))) b3RadHide();   // radialmenu1
  const el=$('b3-list'),app=$('b3-app'); if(!el||!B3.F||!B3.view) return;
  const g=B3SB.on?B3SB.g:null,wide=!!g&&g.mode==='wide',up=!!g&&g.mode==='up',cmd=B3.active&&battle.state==='command'&&B3.ui==='deck'&&!!B3.actor;
  b3ListHome(g);
  app.classList.toggle('rose',b3pOn());
  if(!cmd||B3.menu==='run') { el.classList.remove('show'); el.style.display='none'; BL.shown=false; return; }
  if(typeof b3RadWant==='function'&&b3RadWant(g)) { el.classList.remove('show'); el.style.display='none'; BL.shown=false; b3RenderRadial(g); return; }   // radialmenu1 and radialmenu2: the Moves list and the command menu of Battle Lab fights on a wide screen (engine/b3-radial.js)
  if(B3.menu==='cmd') { b3PlaceCmd(el,g,wide,up); return; }   // battlecmd1: the command ribbons (engine/b3-command.js)
  const u=B3.actor,v=B3.view.u[u.key],have=v?v.pep:u.pep,det=b3Details(),W=B3_FORECAST,free=b3Granted()===u,rose=b3pOn(),side=wide?'rib':false;
  const pv=B3.pvNow,os=b3AimOpt(),af=os?os.units.filter(t=>t.side==='foe'):[],rec=rose?(b3Rec()||null):null;
  const partner=blPartner(u),names={a:u.name,p:partner};
  let rib=null;
  const price=(x,r)=>{
    if(r.free) return '<span class="pc2 free">'+W.free+'</span>';
    if(x.ruckus) return '<span class="pc2 cmb">'+x.P.cost+'%</span>';
    if(x.item) return '<span class="pc2 qty">'+bxW(W.itLeft,{n:x.n})+'</span>';   // battlecmd1: how many are left in the bag
    if(x.S.slot==='basic') return '<span class="pc2 up"><span class="cns">'+'<i class="on"></i>'.repeat(B3_RULES.pep.basic)+'</span><b>↑</b>'+W.pepWord+'</span>';   // the coins say how much Pep the Basic gives
    if(!x.cost) return '<span class="pc2 free">'+W.free+'</span>';
    let h=''; for(let i=0;i<x.cost;i++) h+='<i class="'+(i<have?'on':'')+'"></i>';
    return '<span class="pc2'+(x.cost>have?' no':'')+'"><span class="cns">'+h+'</span>'+x.cost+' '+W.pepWord+'</span>';
  };
  const flavs=x=>{ if(!x.ruckus) return x.S.flavor.slice(); if(!x.P.partner) return []; const a=B3_SKILLS[u.basic],b=B3_SKILLS[x.P.partner.basic]; return [...new Set([].concat(a?a.flavor:[],b?b.flavor:[]))]; };
  const row=(sec,r)=>{
    const x=r.x,i=r.i,hi=i===B3.sel,why=x.can.ok?null:x.can.why,fl=flavs(x),basic=sec.badge===W.badge.basic;
    let peeve=false,resist=false;
    if(hi&&af.length&&pv&&pv.P) { const T=pv.P.tgts; peeve=af.some(t=>T[t.key]&&T[t.key].peeve); resist=!peeve&&af.length===1&&!!(T[af[0].key]&&T[af[0].key].resist); }
    else if(!hi&&x.S&&x.S.power) peeve=bxPeeve(x,false,u);
    const recMe=rose&&rec&&rec.skill===x.id;
    // deckfit3: on a wide screen the highlighted row's own Weak! line is the unselected one (hidden under its scroll), so highlighting a row never changes its height;
    // the scroll says what the aimed monster takes
    const pvRow=side==='rib'&&hi?(x.S&&x.S.power?bxPeeve(x,false,u):false):null;
    const wkRow=pvRow==null?null:pvRow?'<span class="wk">'+W.weak+' '+blHeart+' '+B3_RULES.peeve+'x</span>':recMe?'<span class="tag rec">'+W.recTag+'</span>':'';
    const wk=peeve?'<span class="wk">'+W.weak+' '+blHeart+' '+B3_RULES.peeve+'x</span>':resist?'<span class="wk">'+btEsc(bxW(W.resist,{flavor:''}).trim())+'</span>':recMe?'<span class="tag rec">'+W.recTag+'</span>':'';
    const ic=x.item?'<span class="em it">'+b3ItemPicHtml(x.item)+'</span>':rose?'<span class="em">'+(x.ruckus?bpIcon('b3_ruckus',28):fl.map(f=>bpIcon(B3P_FLAV[f],28)).join(''))+'</span>':blFlIcon(fl[0]||'support');
    const short=x.ruckus?bxW(B3_RUCKUS[x.ruckus].short,names):(x.S.short||''),desc=x.ruckus?bxW(B3_RUCKUS[x.ruckus].desc,names):(x.S.desc||'');
    const kind=bxKind(x);
    const txt=btEsc(bxW((hi&&det?desc:short)||'',names))+(hi&&why&&(x.ruckus||x.item)?' <b class="why">'+btEsc(why[0].toUpperCase()+why.slice(1))+'.</b>':'');
    // v12overpep: the Overpep pill (spec 2.3 and 2.7): above Use on the scroll, at the foot of the open line on the other screens. Not in Rose Mode (the entry has no `ov` there).
    const ovp=hi&&x.ov?'<button type="button" class="ovp'+(x.over?' on':'')+(x.ov.why&&!x.over?' no':'')+'" data-over="1" aria-pressed="'+!!x.over+'" title="'+btEsc(x.over?W.ovOn:x.ov.why||W.ovHint)+'"><b>'+btEsc(W.ovName)+'</b><span>'+btEsc(bxW(W.ovCost,{n:B3_RULES.overpep.pep}))+'</span></button>':'';
    if(hi) rib={ovp,top:price(x,r)+wk,id:i,poor:!!why,use:x.item&&x.S.target==='all_family'?W.itUseAll:W.use,
      plq:x.item?'<span class="rp it"><b>'+btEsc(W.itCat[x.cat])+'</b></span>':'<span class="rp">'+blFlIcon(fl[0]||'support')+'<b>'+btEsc(x.ruckus?(x.P.partner?bxW(W.withP,{p:x.P.partner.name}):W.badge.combo):x.S.flavor.map(f=>B3_FLAVORS[f].name).join(' and '))+'</b></span>',txt};
    const line=side!=='rib'&&(hi||det)?'<div class="dsc'+(hi?' open':'')+'" data-i="'+i+'">'+(hi?txt+ovp:btEsc(bxW(short,names)))+'</div>':side==='rib'&&det&&!hi?'<div class="dsc" data-i="'+i+'">'+btEsc(bxW(short,names))+'</div>':'';
    return '<div class="row'+(hi?' hi':'')+(why?' poor':'')+(basic?' basic':'')+(x.ruckus?' combo':'')+(r.free?' free':'')+(wk?' haswk':'')+'" data-i="'+i+'" data-id="'+btEsc(x.id)+'" role="button" aria-pressed="'+hi+'">'
      +blFR(hi?'f-band':'f-row')+'<span class="ic">'+ic+'</span><span class="nm">'+price(x,r)+(wkRow==null?wk:wkRow)+btEsc(x.name)+'</span>'+(det?'<span class="kd">'+btEsc(kind)+'</span>':'')+'</div>'+line;
  };
  const sec=s=>{
    const spine=s.vibe?(()=>{ const art=blVibeArt(s.vid),rk=s.vibe&&!b3IsFree(s.vid)?blVibeRank(u,s.vid):0;
      return '<span class="vb v'+s.vibe+'"><i class="fr f-crest" data-m="'+btEsc(W.crest[s.vibe])+'"></i><i class="art">'+(art?'<img src="'+art+'" alt="">':blStarArt)+'</i><b>'+btEsc(s.v.name)+'</b>'
        +(rk?'<i class="rk" title="Rank '+rk+'">'+blRankStar.repeat(rk)+'</i>':'')+'</span>'; })()
      :'<span class="bdg"><b>'+btEsc(s.badge)+'</b></span>';
    const locks=(s.locks||[]).map(n=>'<div class="lock" aria-disabled="true"><span>'+btEsc(bxW(W.locked,{n}))+'</span></div>').join('');
    return '<div class="sec'+(s.vibe?' sv sv'+s.vibe+' rkd':' sb')+(s.cat?' itc':'')+'">'+spine+s.rows.map(r=>row(s,r)).join('')+locks+'</div>';
  };
  // v12ledger: which frame of the list shows (a highlighted move decides it, so the keys cross from one frame to the other), and the pennant that switches it
  const hasMin=!free&&B3.menu==='moves'&&blHasMinor(u),he=B3.deck[B3.sel]; if(!hasMin) BL.tab='main'; else if(he&&(!he.menu||he.menu==='moves')) BL.tab=blTabOf(he);
  const secs=blSections(u,free,BL.tab),otherTab=BL.tab==='minor'?'main':'minor',
    pen=hasMin?'<button type="button" class="pen '+otherTab+'" data-pen="'+otherTab+'" aria-label="'+btEsc(W.penTip[otherTab])+'" title="'+btEsc(W.penTip[otherTab])+'"><i></i><b>'+btEsc(W.pen[otherTab])+'</b></button>':'';
  const ttl=wide?bxW(W.turnOf,{n:u.name}):u.name,frame='<div class="ttl" data-t="'+btEsc(ttl)+'">'+btEsc(ttl)+'</div>'+(free?'':'<button type="button" class="bk" data-back="1" aria-label="'+btEsc(W.back)+'"><i class="fr f-tag"></i><b>‹ '+btEsc(W.back)+'</b></button>')+'<div class="pnl">'+blFR('f-wood')+pen+'<div class="scr">'+secs.map(sec).join('<i class="rl">'+blFR('f-rail')+'</i>')+'</div></div>'
    +(B3.keys&&!up?'<div class="keys">'+W.keysHint+'</div>':'');
  const wasShown=BL.shown,slide=BL.actor&&BL.actor!==u.key&&BL.x!=null?'slide':wasShown?null:'in';   // the mock slides from where the list stood (it stays where it was while a move plays)
  const r=up||g&&g.mode==='short'?null:g.bar;
  const enter=slide==='in'&&B3.enterList; B3.enterList=false;   // the first list of a fight comes in with the turn bar (deckfit2, b3IntroIn)
  el.innerHTML=frame; el.className=(side?'rib':'')+(free?'':' hasbk')+(det?' det':'')+(r&&r.w<300?' nw':'')+(enter?' enter':''); el.dataset.actor=u.key; BL.actor=u.key;
  el.style.display='flex'; el.style.visibility='hidden';
  const scr=el.querySelector('.scr');
  // a render that comes while the 180 ms slide is still running (the screen draws several times per turn) must not cut it short: it leaves the left edge alone
  const sliding=wide&&BL.slideAt&&performance.now()-BL.slideAt<260&&BL.x===r.x;
  if(wide) { Object.assign(el.style,{width:r.w+'px',top:r.top+'px',maxHeight:(r.bottom-r.top)+'px',height:'auto'}); if(!sliding) el.style.left=r.x+'px'; }   // (b3port5: the else belonged to the first if, so a render during the slide wiped the width and the top and the list jumped to the corner)
  else { el.style.left=el.style.top=el.style.width=el.style.maxHeight=el.style.height=''; }
  // rows sit inside sections, so the highlighted row is measured against the scroll box
  const hiEl=scr.querySelector('.row.hi'),ds=scr.querySelector('.dsc.open');
  if(hiEl) { const abs=e=>{ let y=0; for(let n=e;n;n=n.offsetParent) y+=n.offsetTop; return y; },inS=e=>abs(e)-abs(scr)-scr.clientTop,   // layout positions, not screen rectangles: the rotated iPhone turns the screen's axes
      top=inS(hiEl)-6,bt=ds&&!side?ds:hiEl,bot=inS(bt)+bt.offsetHeight+8;
    if(bot>scr.scrollTop+scr.clientHeight) scr.scrollTop=bot-scr.clientHeight; if(top<scr.scrollTop) scr.scrollTop=top; }
  const upd=()=>{ const m=el.querySelector('.more'),left=scr.scrollHeight-scr.clientHeight-scr.scrollTop>6;
    if(left&&!m) { const e=document.createElement('span'); e.className='more'; e.textContent=W.moreBelow; el.querySelector('.pnl').appendChild(e); } else if(!left&&m) m.remove(); };
  upd(); scr.onscroll=upd;
  // the pointer on the frame's right edge, at the acting member's shoulder height (wide screens)
  const pn=el.querySelector('.pnl');
  if(wide&&g.act&&pn) { const bk=document.createElement('i'); bk.className='beak'; const y=g.act.y-r.top-pn.offsetTop; bk.style.top=Math.max(16,Math.min(pn.offsetHeight-30,y))+'px'; pn.appendChild(bk); }
  BL.rib=rib; b3PlaceScroll(el,scr,g,r,rib,det);
  const so=scr.onscroll; scr.onscroll=()=>{ so&&so(); b3PlaceScroll(el,scr,g,r,BL.rib,det,true); };
  // a turn change slides the list from where it stood to the new member (180 ms)
  const ox=BL.x,nx=wide?r.x:null; BL.x=nx;
  el.style.visibility='';
  if(wide&&slide==='slide'&&ox!=null&&Math.abs(ox-nx)>1) { el.style.transition='none'; el.style.left=ox+'px'; void el.offsetWidth; el.style.transition='left .18s ease-out'; el.style.left=nx+'px'; BL.slideAt=performance.now(); }
  else if(!sliding) el.style.transition='none';
  el.classList.add('show'); if(side) el.classList.add('rib'); if(det) el.classList.add('det');
  el.style.animation=slide==='in'||slide==='slide'?'':'none'; BL.shown=true;
}
// The detail scroll of the highlighted move (wide screens; Tom 12-01, comp-1201-select, R29 to R35; the mock's placeScroll). The gold row stays in the list; a
// parchment scroll hangs from its right end, 7 px inside the frame's right edge: the price and Weak! line, the flavor pill, the move's line (the full rules with
// Details on) and the Use button. It may hang below the frame, never onto a party card or off the screen: it slides up along the frame's edge instead.
function b3PlaceScroll(bar,scr,g,r,rib,det,moved) {
  const old=bar.querySelector('.dscroll'); if(old) old.remove(); const hi=scr.querySelector('.row.hi');
  if(!g||g.mode!=='wide'||!hi||!rib) return;
  const z=g.z||1,B=bar.getBoundingClientRect(),H=hi.getBoundingClientRect(),SR=scr.getBoundingClientRect(),P=bar.querySelector('.pnl').getBoundingClientRect();
  if(H.bottom<SR.top+6||H.top>SR.bottom-6) return;   // the row is scrolled out of the list's window
  const d=document.createElement('div'); d.className='dscroll'+(rib.poor?' poor':'');
  d.innerHTML='<i class="dbg"></i><i class="curl ctop"></i><div class="dtop">'+rib.top+'</div>'+rib.plq+'<p class="tx">'+rib.txt+'</p>'+(rib.ovp||'')+'<button type="button" class="use" data-i="'+rib.id+'"'+(rib.poor?' disabled':'')+'>'+btEsc(rib.use||B3_FORECAST.use)+'</button><i class="curl"></i>';
  bar.appendChild(d);
  const w=det&&r.w>=300?132:108,right=(P.right-B.left)/z-7; let top=(H.top-B.top)/z-2;
  Object.assign(d.style,{left:(right-w)+'px',width:w+'px',top:top+'px'});
  // measured from its laid-out size: the drop-down animation starts squashed
  const d0=d.getBoundingClientRect(),dr={left:d0.left,right:d0.left+d.offsetWidth*z,top:d0.top,bottom:d0.top+d.offsetHeight*z}; let lim=innerHeight-6;
  for(const e of document.querySelectorAll('#b3-cards .pc')) { const c=e.getBoundingClientRect(); if(c.width&&dr.right>c.left+2&&dr.left<c.right-2) lim=Math.min(lim,c.top-6); }
  if(dr.bottom>lim) { top=Math.max(4-B.top/z,top-(dr.bottom-lim)/z); d.style.top=top+'px'; }
  const key=B3.actor.key+':'+B3.sel+':'+B3.F.turnLog.length+':'+det; if(moved||BL.key===key) d.classList.add('still'); BL.key=key;
}
// Where the list lives: a wide screen puts it in the design layer; a short or upright screen puts it in #b3-side, which is placed at the mock's own spot.
function b3ListHome(g) {
  const el=$('b3-list'); if(!el) return;
  const want=g&&g.mode==='wide'?$('b3-bar'):$('b3-lw'); if(want&&el.parentNode!==want) { want.appendChild(el); BL.x=null; }
}

// ================================================================================================================================
// Card c-b3port3 (plan "Port to the game" G2 point 4 and G4 R12 to R15, I3 R23 and R24, H1): the party cards (#b3-cards), the Combo bar (#b3-combo), the monster
// info under one monster, the big plate (#b3-plate) and the small plates and foot pills (#b3-strips). They are the mock's own (the deleted mock page: renderCards,
// renderCombo, renderPlate, placePlate, renderStrips, nudgeStrips, foePos), with the class names of the mock and the rules in b3-book.css. Every number comes from
// the rules (B3.view, B3.pvNow = b3Preview); nothing here changes a rule. All of it is laid in the design layer #b3-bar, in design pixels (z scales it).
// ================================================================================================================================
const BC={lastFoe:null};
const bcLetter=x=>x.f.letter||String.fromCharCode(65+B3.F.foes.indexOf(x.f));
const bcHpBar=(hp,max)=>{ const r=max?Math.max(0,hp)/max:0; return '<div class="hp'+(r<=B3_RULES.lowHp?' low':'')+'"><u style="width:'+Math.max(0,100*r)+'%"></u></div>'; };
const bcFlChip=f=>'<span class="fl">'+blFlIcon(f)+btEsc(B3_FLAVORS[f].name)+'</span>';
const bcPips=(maxPips,pips,go)=>{ let h='<span class="pips">'; for(let i=0;i<maxPips;i++) { const live=i<pips; h+='<i class="pip'+(live?'':' gone')+(live&&go&&i>=pips-go?' go':'')+'"></i>'; } return h+'</span>'; };
const bcStChip=(id,cls)=>{ const s=B3_STATUS[id]; if(!s) return ''; const bad=s.kind==='debuff'||s.kind==='mark'; return '<span class="sc'+(bad?' bad':s.kind==='buff'||s.kind==='stance'?' good':'')+(cls?' '+cls:'')+'" title="'+btEsc(s.name)+'">'+btEsc(s.name)+'</span>'; };
const bcHeart='<svg class="hrt" viewBox="0 0 18 16" aria-hidden="true"><path d="M9 15C2 10 1 6 1 4.5 1 2.5 2.8 1 4.8 1 6.6 1 8 2 9 3.4 10 2 11.4 1 13.2 1 15.2 1 17 2.5 17 4.5 17 6 16 10 9 15z" fill="#c2453a" stroke="#6b1f18" stroke-width="1.1"/><path d="M9.6 3.2 7.6 7l2.6 1.6-2 4" fill="none" stroke="#f6e2c8" stroke-width="1.5" stroke-linejoin="round"/></svg>';
const bcCrest='<svg viewBox="0 0 28 32" aria-hidden="true"><path d="M2 3h24v13c0 8-6 12-12 14C8 28 2 24 2 16z" fill="#c9a24e" stroke="#4a3013" stroke-width="1.6"/><path d="M5.2 6h17.6v10c0 6-4.6 9.200-8.800 10.800C9.800 25.200 5.200 22 5.200 16z" fill="#e4c477" stroke="#8d6a22" stroke-width=".8"/></svg>';
const bcRing=(()=>{ const sp=(a,l)=>'<path transform="rotate('+a+')" d="M0,'+(-l)+' L3.3,-36 L0,-27.5 L-3.3,-36Z" fill="#f6dc93" stroke="#8d6a22" stroke-width=".7"/>';
  return '<svg viewBox="-50 -50 100 100" aria-hidden="true"><circle r="36" fill="#5d4a36"/><circle r="36" fill="none" stroke="#3a2815" stroke-width="5.2"/><circle r="36" fill="none" stroke="#dcb65c" stroke-width="3.2"/><circle r="30.5" fill="none" stroke="#cfa651" stroke-width="1.5"/>'+sp(0,49)+sp(90,49)+sp(180,49)+sp(270,49)+sp(45,45)+'</svg>'; })();
const bcRingHtml=(n,word,cls)=>'<div class="dring'+(cls||'')+'">'+bcRing+'<b>'+n+'</b><span>'+word+'</span></div>';
const bcPlace=(el,r)=>{ el.style.left=r.x+'px'; el.style.top=r.y+'px'; el.style.width=r.w+'px'; el.style.height=r.h+'px'; };
// The classes the old deck header set on the app (keys: the keyboard hint; det: DETAILS is on).
function bcAppClasses() { const app=$('b3-app'); if(!app) return; app.classList.toggle('keys',!!B3.keys); app.classList.toggle('det',b3Details()); app.classList.toggle('end',B3.ui==='done'); }   // end: the turn bar, cards and Combo bar fold away under the end panel, as the mock's

// A monster as the plates read it, from the view (what is on the screen, not the rules' own state).
function bcFoes() {
  const out=[]; if(!B3.F||!B3.view) return out;
  for(const f of B3.F.foes) { const v=B3.view.u[f.key]; if(!v||!B3P.foe[f.key]) continue;
    const ch=B3.view.charge[f.key];
    out.push({f,key:f.key,name:f.name,hp:Math.max(0,v.hp),max:v.maxHp,pips:v.pips||0,maxPips:v.maxPips||0,flu:(v.st||[]).includes('flustered'),st:(v.st||[]).filter(x=>x!=='flustered'&&B3_STATUS[x]),
      row:f.row,wind:ch?{name:ch}:null,out:!!v.ko||v.hp<=0,peeves:b3Peeves(f),resists:f.resists||[],boss:!!(f.D&&f.D.role==='boss')}); }
  return out;
}
// The forecast of the highlighted move on one monster: what the mock's fcFoe gives, read from b3Preview.
function bcFcFoe(P,x) {
  if(!P) return null; const T=P.tgts[x.key],pp=P.pips.filter(p=>p.tgt===x.key),cn=P.interrupts.includes(x.key); if(!T&&!pp.length&&!cn) return null;
  const n=pp.reduce((a,p)=>a+p.n,0);
  return {dmg:Math.round((T&&T.dmg)||0),peeve:!!(T&&T.peeve),resist:!!(T&&T.resist),ko:!!(T&&T.ko),pips:Math.max(0,n),brk:P.breaks.includes(x.key),
    push:P.moves.some(m=>m.tgt===x.key&&m.kind==='push'),cancel:cn,leaves:P.adds.filter(a=>a.tgt===x.key&&B3_STATUS[a.id]).map(a=>B3_STATUS[a.id].name)};
}
function bcFcTags(P,x,c,onMon,det) {
  const W=B3_FORECAST,t=[],fl=P.flavor.map(f=>B3_FLAVORS[f].name).join('/');
  if(c.peeve&&!onMon) t.push(['gold','1.5x '+W.peeveTag]); if(c.resist) t.push(['bad',bxW(W.resist,{flavor:fl})]); if(c.ko) t.push(['gold',W.ko]); if(c.brk) t.push(['gold',W.brk]);
  if(c.push) t.push(['','Pushed back']); if(c.cancel) t.push(['good',bxW(W.cancels,{name:x.wind?x.wind.name:'its wind-up'})]);
  if(c.pips&&det&&!c.brk) t.push(['',bxW(W.pips,{n:c.pips,left:x.pips-c.pips})]); if(det) for(const l of c.leaves) t.push(['','Leaves '+l]);
  return t;
}
// What the highlighted move does for a family member it reaches (the mock's fcMem): pills over the card.
function bcFcMem(P,u,det) {
  const o=[],W=B3_FORECAST; if(!P) return o; const k=u.key;
  for(const h of P.heals.filter(x=>x.tgt===k)) o.push(['good',h.n>0?bxW(W.heal,{n:h.n}):W.fullHp]);
  for(const s of P.shields.filter(x=>x.tgt===k)) o.push(['good',bxW(W.shield,{n:s.n})]);
  if(P.revives.includes(k)) o.push(['good',W.revive]);
  if(det) for(const a of P.adds.filter(x=>x.tgt===k)) { const S=B3_STATUS[a.id]; if(S&&(S.kind==='buff'||S.kind==='stance')) o.push(['good',S.name]); }
  return o;
}

// ---------- the party cards (R12 to R14, R23) ----------
function b3RenderCards() {
  const el=$('b3-cards'),g=B3SB.g; if(!el||!g||!B3.F||!B3.view) return;
  const W=B3_FORECAST,det=b3Details(),wide=g.mode==='wide',over=!!B3.F.over,cmd=B3.active&&battle.state==='command'&&B3.ui==='deck';
  const e=cmd?b3Entry():null,P=cmd&&B3.pvNow?B3.pvNow.P:null,aimed=b3AimUnits(),act=B3.actor;
  const IT=typeof b3itCards==='function'?b3itCards():null,itq=typeof b3itOn==='function'&&b3itOn();   // itemspanel1: the Items panel's targets and previews (null on every other screen); itq: the panel is open (no aim glow or forecast chips on the cards)
  let spend=0,gain=0; if(e&&e.can.ok&&!IT) { if(e.S&&e.S.slot==='basic') gain=B3_RULES.pep.basic; else if(e.S) spend=e.cost; }
  el.style.display=''; el.classList.toggle('two',!!g.two); const app=$('b3-app'); if(app) app.classList.toggle('sb-two',!!g.two&&g.mode==='up');
  let h='';
  B3.F.party.forEach((u,i)=>{
    const v=B3.view.u[u.key],ko=!!v.ko,now=u===act&&!over,aim=aimed.includes(u.key)&&!itq,pep=v.pep,max=B3_RULES.pep.max;
    const sp=now?spend:0,gn=now?gain:0,after=Math.max(0,Math.min(max,pep-sp+gn));
    let p='',pf='';
    if((now||wide)&&!ko) { let pp='<span class="pp2">'; for(let k=0;k<max;k++) pp+='<i class="'+(k<pep-sp?'on':k<pep?'spend':k<after?'gain':'')+'"></i>'; pp+='</span>';
      p='<div class="p">'+W.pepWord+' '+pp+(wide?'':'<span>'+(after!==pep?pep+'→'+after:pep)+'</span>')+'</div>';
      if(now&&wide) pf='<span class="pf'+(after<pep?' dn':'')+'">'+(after!==pep?pep+' → '+after+' '+W.pepWord:pep+' '+W.pepWord)+'</span>'; }
    else if(det&&!ko) p='<div class="p">'+W.pepWord+' '+pep+'</div>';
    const mk=b3ViewMarked(u.key)&&!ko,nx=!mk&&b3ViewAimed(u.key)&&!ko,chips=[];
    if(mk&&!wide) chips.push('<span class="sc bad st mk">'+W.marked+'</span>'); if(nx) chips.push('<span class="sc bad st nx">'+W.nextTarget+'</span>'); if(ko) chips.push('<span class="sc bad">'+W.knockedOut+'</span>');
    const fc=aim&&P?bcFcMem(P,u,det):[],back=det&&!g.short&&u.row==='back',ctr=v.ctr?'<b class="ctr" title="'+btEsc(u.counterInfo[u.badge].name)+' '+v.ctr+'">'+v.ctr+'</b>':'';
    const sts=ko?'':b3ViewIcons(u.key).slice(0,mk||nx?2:3).map(id=>bcStChip(id,'st')).join('');   // a Mark or a Next target takes the third icon's place: a card never shows more than 3
    // herocards1 (Tom 12-05 18:03, his hero card kit): on the wide screen each member is the kit's card (plate, HP fill clipped to the HP share, the face in its ring
    // over the top-left corner, name, HP, Pep pips); the one who is up gets the glowing plate. No Pep tab (the kit: "No Pep tab: removed by design").
    if(wide) { const r=v.maxHp?Math.max(0,Math.min(1,v.hp/v.maxHp)):0,st=now?'selected':'normal',ix=typeof b3itCardFx==='function'?b3itCardFx(IT,u):null;
      let pips=''; if(!ko||(ix&&ix.pep1!=null)) for(let k=0;k<max;k++) pips+='<i class="'+(k<pep-sp?'on':k<pep?'spend':k<after?'gain':'')+(ix&&ix.pep1!=null&&k>=pep&&k<ix.pep1?' gh':'')+'"></i>';   // itemspanel1: the Items panel's preview adds ghost dots
      const gr=ix&&ix.hp1!=null&&ix.hp1>ix.hp0&&v.maxHp?'<span class="hpg" style="left:'+(7.65+94.78*r).toFixed(2)+'px;width:'+(94.78*(Math.min(1,ix.hp1/v.maxHp)-r)).toFixed(2)+'px"></span>':'';
      h+='<div class="pc hc'+(now?' now':'')+(aim?' aim':'')+(ko?' ko':'')+(ix?ix.cls:'')+'" data-i="'+i+'" data-key="'+u.key+'" data-mem="'+u.id+'" role="button">'
        +(ix&&ix.ring||'')+'<i class="hcp '+st+'"></i><span class="hpw'+(r<=B3_RULES.lowHp?' low':'')+'" style="width:'+(94.78*r).toFixed(2)+'px"><i></i></span>'+gr+(ix&&ix.tag||'')
        +'<div class="f">'+bxFace(u)+'</div><i class="hcr '+st+'"></i>'+ctr
        +(mk?'<span class="seal" title="Marked"><i></i><b class="sr-only st mk">'+W.marked+'</b></span>':'')
        +'<div class="n">'+btEsc(u.name)+(back?'<em>'+W.back+'</em>':'')+'</div>'
        +'<div class="ht">'+(ix&&ix.ht?ix.ht:(det?Math.max(0,v.hp)+'/'+v.maxHp:Math.max(0,v.hp)+' HP')+(v.sh&&!ko?'<span class="sh"> +'+v.sh+'</span>':''))+'</div>'
        +(ko&&!(ix&&ix.pep1!=null)?'':'<div class="p"><b>'+W.pepWord+'</b><span class="pp2">'+pips+'</span></div>')
        +(sts?'<div class="sts dx">'+sts+'</div>':'')+(chips.length?'<div class="ch">'+chips.join('')+'</div>':'')+(ix&&ix.badges||'')
        +(fc.length&&!itq?'<div class="fc2">'+fc.slice(0,2).map(t=>'<span class="sc '+t[0]+'">'+btEsc(t[1])+'</span>').join(' ')+'</div>':'')+'</div>';
      return; }
    h+='<div class="pc'+(now?' now':'')+(aim?' aim':'')+(ko?' ko':'')+'" data-i="'+i+'" data-key="'+u.key+'" data-mem="'+u.id+'" role="button">'+(mk&&wide?'<span class="seal" title="Marked"><i></i><b class="sr-only st mk">'+W.marked+'</b></span>':'')
      +'<div class="f">'+bxFace(u)+ctr+'</div><div class="n">'+btEsc(u.name)+(back?'<em>'+W.back+'</em>':'')+'</div>'
      +'<div class="ht">'+(det?Math.max(0,v.hp)+'/'+v.maxHp:Math.max(0,v.hp)+' HP')+(v.sh&&!ko?'<span class="sh"> +'+v.sh+'</span>':'')+'</div>'+bcHpBar(v.hp,v.maxHp)+p
      +(sts?'<div class="sts dx">'+sts+'</div>':'')+(chips.length?'<div class="ch">'+chips.join('')+'</div>':'')
      +(fc.length?'<div class="fc2">'+fc.slice(0,2).map(t=>'<span class="sc '+t[0]+'">'+btEsc(t[1])+'</span>').join(' ')+'</div>':'')+pf+'</div>';
  });
  el.innerHTML=h; bcPlace(el,g.cards);
  // herocards1: the kit's four cards, 109.65 px wide (the kit's 129 at .85) and 12 px apart, right-aligned 14 px from the screen edge, bottoms on the old line
  if(wide) { const n=B3.F.party.length,ww=n*109.65+(n-1)*12; el.style.width=ww+'px'; el.style.left=(g.W-14-ww)+'px'; el.style.height='auto'; el.style.top='auto'; el.style.bottom=(g.H-g.cards.y-g.cards.h)+'px'; } else el.style.bottom='auto';
}

// ---------- the Double Team gauge (combogauge1: replaced the Combo bar, its medallion and the Tag Team / Super Tag Team marks; engine/b3-gauge.js draws it) ----------
// The gauge only shows the charge. Spending it stays in the battle menu (the Combo entry, engine/b3-command.js).
function b3RenderCombo() {
  const el=$('b3-combo'),g=B3SB.g; if(!el||!g||!B3.F||!B3.view) return;
  el.style.display=''; if(el.className!=='cg') el.className='cg';   // (the mock hides the bar at the end of the fight under its end panel: card c-b3port4 builds that panel)
  bcPlace(el,g.combo); b3GaugeRender(el,g.combo);
}

// ---------- where each monster stands, in design pixels (the mock's foePos) ----------
function bcFoePos(g) {
  const out={},c=B3SB.cv,z=g.z; if(!c) return out;
  for(const f of B3.F.foes) { if(!B3P.foe[f.key]) continue;
    const b=b3FoeBox(f.key),m=coCam(b.x,b.y),hv=(B3_FOE_LOOK[B3P.foe[f.key].def.id]||{}).hover?B3SB_FOE_HOVER*g.ks:0,w=b.w*m.z*c.k/z,h=b.h*m.z*c.k/z,cx=(c.left+m.x*c.k)/z,feet=(c.top+m.y*c.k)/z;   // lambyhug1: where the camera shows it
    out[f.key]={x:cx-w/2,y:feet-h,w,h,cx,feet,ground:feet+hv,back:f.row==='back'}; }
  return out;
}
const bcOnBody=p=>p.h>=190&&p.w>=190;

// ---------- the monsters' plates: info under one monster, the pinned plate, small plates, foot pills (R15 replaced by R24) ----------
function b3RenderPlates() {
  const g=B3SB.g,pl=$('b3-plate'),box=$('b3-strips'); if(!pl||!box||!g||!B3.F||!B3.view) return;
  const over=!!B3.F.over,W=B3_FORECAST,det=b3Details(),all=bcFoes(),live=all.filter(x=>!x.out),pos=bcFoePos(g);
  const cmd=B3.active&&battle.state==='command'&&B3.ui==='deck',P=cmd&&B3.pvNow?B3.pvNow.P:null,e=cmd?b3Entry():null,aimedK=b3AimUnits();
  const af=all.filter(x=>aimedK.includes(x.key)),lookF=B3.look&&all.find(x=>x.key===B3.look)||null;
  if(af.length===1) BC.lastFoe=af[0].key;
  const pf=lookF||(af.length===1?af[0]:(all.find(x=>x.key===BC.lastFoe&&!x.out)||live[0]||all[0]));
  box.innerHTML=''; pl.className=''; pl.style.display='none'; pl.removeAttribute('data-foe');
  if(over||B3.ui==='repick') return;
  const many=all.length>1,fcOf=x=>af.includes(x)?bcFcFoe(P,x):null;
  if(g.mode==='wide') { box.innerHTML=b3HudRows(g,live,pos,af,lookF); return; }   // enemyhud2: Tom's enemy HUD (kit v2) under every monster (b3HudRows)
  // small plates (short sideways screens, and the upright one has none: g.strips)
  let h='';
  if(g.strips&&many&&g.mode!=='wide') for(const x of live) { const p=pos[x.key]; if(!p) continue; const main=pf===x&&af.length<=1; if(main) continue;
    const tgt=af.includes(x),w=all.length>=4?118:Math.max(124,Math.min(170,p.w*.8)),c=tgt?fcOf(x):null,fc=c&&c.dmg?'<span class="dm'+(c.peeve?' pv':'')+'">'+c.dmg+'</span>':'';
    const hpLine='<div class="ln">'+bcHpBar(x.hp,x.max)+fc+'</div>'+(x.maxPips?'<div class="ln">'+(x.flu?'<span class="sc bad">Flustered</span>':bcPips(x.maxPips,x.pips,c?c.pips:0))+'</div>':'');
    const pe=g.short||all.length>=4?'':'<div class="ln">'+x.peeves.map(bcFlChip).join('')+'</div>';
    h+='<div class="ms pn'+(tgt?' aimd':'')+'" data-foe="'+x.key+'" style="left:'+Math.max(g.x0,p.cx-w/2)+'px;top:'+(p.ground+3)+'px;width:'+w+'px"><div class="nm"><span class="lt">'+bcLetter(x)+'</span><span class="nt">'+btEsc(x.name)+'</span></div>'+hpLine+pe
      +(x.st.length&&det&&!g.short?'<div class="ln">'+x.st.map(bcStChip).join('')+'</div>':'')+'</div>'; }
  box.innerHTML=h;
  // the big plate
  const k=e&&af.length>1?(/random/.test((e.S&&e.S.target)||'')?'random':'all'):null;
  if(k) {
    const cs=af.map(x=>bcFcFoe(P,x)||{dmg:0,peeve:false}),ds=cs.map(c=>c.dmg),lo=Math.min(...ds),hi=Math.max(...ds),np=cs.filter(c=>c.peeve).length;
    pl.style.display=''; pl.className='pl'; pl.innerHTML=blFR('f-plate')+'<div class="top wide2"><span>'+(k==='all'?'Every monster':'Random monsters')+'</span></div><div class="rw">'+(g.mode==='up'?'Each monster shows its own damage.':'Each small plate shows its own damage.')+'</div>'
      +'<div class="rw">'+(np?'<span class="sc gold">Pet Peeve on '+np+' of '+af.length+'</span>':'')+'</div><div class="fcr">'+bcRingHtml(lo===hi?lo:lo+'–'+hi,'each',lo===hi?'':' rng')+'</div>';
    bcPlacePlate(pl,g); return; }
  const f=pf; if(!f) return;
  const p=pos[f.key]; if(!p) return;
  const c=af.length===1&&af[0]===f?bcFcFoe(P,f):null,body=c&&bcOnBody(p),pv=f.peeves;
  pl.style.display='';
  const back=f.row==='back'&&many?'<span class="sc">'+W.backRow+'</span>':'',hpTxt=f.hp+(det?' / '+f.max:'')+' HP';
  let s=blFR('f-plate')+'<span class="crest">'+bcCrest+'<b>'+bcLetter(f)+'</b></span><div class="top"><span>'+btEsc(f.name)+'</span>'+back+'</div><div class="hl">'+bcHpBar(f.hp,f.max)+'<b>'+hpTxt+'</b></div>';
  const pipRow=f.maxPips?(f.flu?'<span class="sc bad">Flustered: takes 35% more</span>':'<span class="plb">Composure</span>'+bcPips(f.maxPips,f.pips,c?c.pips:0)):'';
  s+='<div class="rw">'+pipRow+f.st.map(bcStChip).join('')+'</div>';
  s+='<div class="rw"><span class="plb">'+(pv.length?W.peeves+':':W.noPeeves)+'</span>'+pv.map(bcFlChip).join('')+f.resists.map(r=>'<span class="sc bad">'+bxW(W.resist,{flavor:B3_FLAVORS[r].name})+'</span>').join('')+'</div>';
  if(c&&!body&&(c.dmg||c.cancel||c.push)) { s+='<div class="fcr">'+bcRingHtml(c.dmg,'damage')+'</div>'; const tags=bcFcTags(P,f,c,false,det); if(tags.length) s+='<div class="fcl">'+tags.map(t=>'<span class="sc '+t[0]+'">'+btEsc(t[1])+'</span>').join('')+'</div>'; }
  if(lookF&&lookF===f&&e&&!af.includes(f)) s+='<div class="note">'+(B3.lookNo||W.noAim)+'. Tap here for '+W.fullList+'.</div>';
  pl.className='pl'+(c&&!body?' hasfc':''); pl.dataset.foe=f.key; pl.innerHTML=s; bcPlacePlate(pl,g);
  bcNudge(pl,box);
}
// enemyhud2 (Tom 12-05 20:33, his enemy-hud-kit-v2, the storybook style matching the hero cards; it replaced enemyhud1's navy kit): one row under each monster,
// drawn in the kit's 1x units (origin: the plate body's top-left, the body 224 x 56) inside a box scaled by EH.s (.53, so the 24 px count is 12.7 px), centred
// under the monster with its top on the bottom of the ground shadow; a row that would overlap another moves down just clear of it. The row never grows: up to
// 2 Pet Peeve chips and 1 status chip, everything else in one wide "+N" chip that opens a panel (B3.hudInfo) with the hidden ones' names and details.
// Pieces: art/ui/enemyhud/ (tools/enemyhud/bake_enemyhud.py), padded 8 px (1x); chip glyphs are the effect icons tinted by a CSS mask.
const EH={s:.27,sBoss:.53,body:[224,56],compact:{h:31,cutTop:32,cutBot:57},canvas:[240,72],fill:[20.5,199],pip:{x:19,step:22,step8:19,y:39,size:20,most:8},label:[213,39],heart:[249,28,32],chip0:269,chipTop:7,chip:42,wide:50,gap:6,stGap:12,showW:2,showS:1};
const EH_ST_GLYPH={toasty:'sizzle',drenched:'drench',dazzled:'razzle',razzle_weak:'razzle'};   // a status that belongs to a flavor shows that flavor's glyph; buffs and debuffs their own
const EH_GLYPH_TINT={razzle:'#C49228',racket:'#7C54BE'};   // the kit's tints; the other flavors, buffs and debuffs use the effect kit's block colours (B3R_FX)
const ehImg=f=>'art/ui/enemyhud/'+f+'.webp?v=enemyhud2';
function ehStGlyph(id) { const S=B3_STATUS[id]; return EH_ST_GLYPH[id]||(S&&(S.kind==='buff'||S.kind==='stance')?'buffs':'debuffs'); }
// what a row shows and what goes into +N
function ehSplit(x) {
  const W=x.peeves.filter(f=>B3R_FX[f]),S=x.st.filter(id=>B3_STATUS[id]);
  return {W,vw:W.slice(0,EH.showW),vs:S.slice(0,EH.showS),hidden:W.slice(EH.showW).map(f=>({w:f})).concat(S.slice(EH.showS).map(id=>({st:id})))};
}
// One monster's row in 1x units: [html, width]
function ehRow(x) {
  const C=EH.canvas,fr=x.max?Math.max(0,Math.min(1,x.hp/x.max)):0,F=EH.fill,Pp=EH.pip,T=ehSplit(x),K=EH.compact;
  // hudcompact1 (Tom 12-05 22:07): a monster with no Composure pips gets a frame with no pip row under the HP bar: the kit's plate cut between the bar and the pip row and closed with its own bottom edge (body 31 high instead of 56). Chips (42 high) are centred on it.
  const bs=!!x.boss,slim=!x.maxPips,hasCh=T.W.length||T.vs.length||T.hidden.length;
  // hudcompact2 (Tom 12-06 01:24): the heart and chips sit in a row UNDER the plate, not beside it. hudboss1 (Tom 12-06 10:59: "keep it for all enemies except for bosses"): a boss keeps the kit's layout, the heart and chips BESIDE the plate (the pre-hudbehind1d code).
  const RH=bs?(slim?(hasCh?Math.max(K.h,EH.chip):K.h):EH.body[1]):(slim?K.h:EH.body[1]),py=bs?(RH-(slim?K.h:EH.body[1]))/2:0,chipTop=bs?(slim?(RH-EH.chip)/2:EH.chipTop):RH+2;
  let h=slim?'<span class="ehcl" style="left:-8px;top:'+(py-8)+'px;width:'+C[0]+'px;height:'+K.cutTop+'px"><img class="ehp" src="'+ehImg('plate')+'" alt="" style="left:0;top:0;width:'+C[0]+'px;height:'+C[1]+'px"></span>'
      +'<span class="ehcl" style="left:-8px;top:'+(py-8+K.cutTop)+'px;width:'+C[0]+'px;height:'+(C[1]-K.cutBot)+'px"><img class="ehp" src="'+ehImg('plate')+'" alt="" style="left:0;top:'+(-K.cutBot)+'px;width:'+C[0]+'px;height:'+C[1]+'px"></span>'
    :'<img class="ehp" src="'+ehImg('plate')+'" alt="" style="left:-8px;top:-8px;width:'+C[0]+'px;height:'+C[1]+'px">';
  if(fr>0) h+='<span class="ehf" style="left:'+(F[0]-8)+'px;top:'+(py-8)+'px;width:'+(F[1]*fr).toFixed(2)+'px"><img src="'+ehImg('hp-fill')+'" alt="" style="left:'+(-F[0])+'px;width:'+C[0]+'px;height:'+C[1]+'px"></span>';
  if(x.maxPips) { const mx=x.maxPips,cur=x.flu?0:Math.min(mx,x.pips),step=mx<=6?Pp.step:Pp.step8;
    if(mx<=Pp.most) { h+='<span class="pips">'; for(let i=0;i<mx;i++) { const on=i<cur,c=Pp.x+step*i; h+='<img class="pip'+(on?'':' gone')+'" src="'+ehImg(on?'pip-on':'pip-off')+'" alt="" style="left:'+(c-Pp.size/2)+'px;top:'+(Pp.y-Pp.size/2)+'px;width:'+Pp.size+'px;height:'+Pp.size+'px">'; } h+='</span>'; }
    h+='<b class="ehl'+(cur===0?' brk':'')+'" style="left:'+EH.label[0]+'px;top:'+EH.label[1]+'px">'+cur+'/'+mx+'</b>'; }
  const Ht=EH.heart; let cx=bs?EH.chip0:2,end=EH.body[0];
  if(bs) { if(T.W.length) { h+='<img class="ehh" src="'+ehImg('heart')+'" alt="" style="left:'+(Ht[0]-Ht[2]/2)+'px;top:'+(RH/2-Ht[2]/2)+'px;width:'+Ht[2]+'px;height:'+Ht[2]+'px">'; end=Ht[0]+Ht[2]/2; } else cx=EH.body[0]+EH.gap+4; }
  else if(T.W.length) { h+='<img class="ehh" src="'+ehImg('heart')+'" alt="" style="left:2px;top:'+(chipTop+(EH.chip-Ht[2])/2)+'px;width:'+Ht[2]+'px;height:'+Ht[2]+'px">'; end=2+Ht[2]; cx=end+EH.gap; }
  const chip=(glyph,name,col)=>{ const s='<span class="ehc" style="left:'+cx+'px;top:'+chipTop+'px"><img src="'+ehImg('chip')+'" alt="" style="left:-8px;top:-8px;width:'+(EH.chip+16)+'px;height:'+(EH.chip+16)+'px">'
      +'<i class="g" title="'+btEsc(name)+'" style="background:'+col+';-webkit-mask-image:url('+b3r3Img('fx-'+glyph)+');mask-image:url('+b3r3Img('fx-'+glyph)+')"></i></span>'; end=cx+EH.chip; cx+=EH.chip+EH.gap; return s; };
  T.vw.forEach(f=>{ h+=chip(f,B3_FLAVORS[f].name,EH_GLYPH_TINT[f]||B3R_FX[f]); });
  T.vs.forEach((id,i)=>{ if(!i&&T.vw.length) cx+=EH.stGap-EH.gap; const gl=ehStGlyph(id); h+=chip(gl,B3_STATUS[id].name,EH_GLYPH_TINT[gl]||B3R_FX[gl]); });
  if(T.hidden.length) { h+='<span class="ehc wide" data-hudmore="'+x.key+'" role="button" aria-label="'+T.hidden.length+' more" style="left:'+cx+'px;top:'+chipTop+'px"><img src="'+ehImg('chip-wide')+'" alt="" style="left:-8px;top:-8px;width:'+(EH.wide+16)+'px;height:'+(EH.chip+16)+'px"><b>+'+T.hidden.length+'</b></span>'; end=cx+EH.wide; }
  return bs?[h,end,RH]:[h,Math.max(EH.body[0],end),hasCh?chipTop+EH.chip:RH];
}
function b3HudRows(g,live,pos,af,lookF) {
  if(!(B3.active&&battle.state==='command')) B3.hudInfo=null;
  const cvk=B3SB.cv?B3SB.cv.k/g.z:1,rows=[];
  for(const x of live) { const p=pos[x.key]; if(!p) continue; const R=ehRow(x),Pf=B3P.foe[x.key],ry=Pf?Math.max(4,(Pf.sc||1)*2)*cvk:6;
    rows.push({x,p,html:R[0],w1:R[1],h1:R[2],top:p.ground+ry}); }
  // hudbehind1e (Tom 12-06 01:26: "put it underneath each enemy, half overlapping and half to the left of the enemy"; before it: the cut of hudbehind1, the searches of 1b and 1c, which he
  // rejected because a bar could land in a different place on each monster): every row is under its own monster, its centre on the monster's left edge (the body's left side, 36% of
  // the box width from its centre), so half of the row is under the monster and half sticks out to the left. One rule, the same for every monster.
  for(const r of rows) { const p=r.p; r.s=r.x.boss?EH.sBoss:EH.s; r.w=r.w1*r.s; r.h=r.h1*r.s; r.l=Math.max(g.x0+4,Math.min(g.W-4-r.w,p.cx-p.w*.36-r.w/2)); r.t=r.top; }
  rows.sort((a,b)=>a.t-b.t); rows.forEach((r,i)=>{ for(let j=0;j<i;j++) { const o=rows[j]; if(r.l<o.l+o.w&&o.l<r.l+r.w&&r.t<o.t+o.h&&o.t<r.t+r.h) r.t=o.t+o.h+2; } });
  // hudboss1: the boss's row is the kit's size, so it can reach another monster's body (a helper beside the boss). Only a boss row that does is moved: sideways to the first place under the boss
  // that touches no monster's body (centred under the boss, then to its right); a row that clashes with nothing, and every other monster's row, stays where hudbehind1e put it.
  const bodyHit=(l,t,w,h,me)=>live.some(o=>{ if(o===me) return false; const q=pos[o.key]; if(!q) return false; const bx=q.x+q.w*.14,bw=q.w*.72,by=q.y+q.h*.1; return l<bx+bw&&bx<l+w&&t<q.y+q.h&&by<t+h; });
  for(const r of rows) if(r.x.boss&&bodyHit(r.l,r.t,r.w,r.h,r.x)) { const p=r.p;
    for(const l0 of [p.cx-r.w/2,p.cx+p.w*.36-r.w/2,p.x+p.w-r.w]) { const l=Math.max(g.x0+4,Math.min(g.W-4-r.w,l0)); if(!bodyHit(l,r.t,r.w,r.h,r.x)) { r.l=l; break; } } }
  const cb=g.combo; for(const r of rows) if(cb&&r.l<cb.x+cb.w&&cb.x<r.l+r.w&&r.t+r.h>cb.y-2) r.t=cb.y-2-r.h;   // never over the Combo bar
  let h='';
  const IT=typeof b3itCards==='function'?b3itCards():null,itq=typeof b3itOn==='function'&&b3itOn();   // itemspanel1: a thrown item's targets, damage preview and ghost HP segment
  for(const r of rows) { const tgt=af.includes(r.x)||(lookF&&lookF.key===r.x.key),ix=IT?b3itFoeFx(IT,r.x):null;
    let gh=''; if(ix&&ix.dmg&&r.x.max&&IT.foes[r.x.key]&&IT.foes[r.x.key].dmg>0) { const fr=Math.max(0,Math.min(1,r.x.hp/r.x.max)),lo=Math.max(0,(r.x.hp-IT.foes[r.x.key].dmg)/r.x.max); gh='<span class="ehg" style="left:'+(EH.fill[0]-8+EH.fill[1]*lo).toFixed(2)+'px;top:-8px;width:'+(EH.fill[1]*(fr-lo)).toFixed(2)+'px;height:72px"></span>'; }
    h+='<div class="eh'+(tgt&&!itq?' aimd':'')+(ix?ix.cls:'')+'" data-foe="'+r.x.key+'" style="left:'+r.l.toFixed(1)+'px;top:'+r.t.toFixed(1)+'px;width:'+r.w.toFixed(1)+'px;height:'+r.h.toFixed(1)+'px">'
      +(ix&&ix.ring||'')+'<div class="ehs" style="width:'+r.w1+'px;height:'+r.h1+'px;transform:scale('+r.s+')">'+r.html+gh+'</div>'+(ix&&ix.tag||'')+(ix&&ix.dmg||'')
      +(r.x.wind?'<span class="pen">!! CHARGING: <b>'+btEsc(r.x.wind.name)+'</b></span>':'')+'</div>'; }
  const I=B3.hudInfo&&rows.find(r=>r.x.key===B3.hudInfo); if(I) h+=ehPanel(I,g);
  return h;
}
// hplag1 (Tom 12-05 22:07: "deduction from the hp bar is lagged, it should happen the moment an attack hits"): the plates redraw only when a move ends (b3Render), so a hit beat
// moves the monster's HP fill itself, at once. A bar that has no fill yet (it was empty) or a monster that falls, and every layout that is not the wide one, redraw the plates.
function b3HudHpNow(key) {
  const g=B3SB.g,v=B3.view&&B3.view.u[key]; if(!g||!v||!B3.F) return;
  const row=g.mode==='wide'?document.querySelector('#b3-strips .eh[data-foe="'+key+'"]'):null,f=row&&row.querySelector('.ehf'),fr=v.maxHp?Math.max(0,Math.min(1,v.hp/v.maxHp)):0;
  if(!f||fr<=0) { b3RenderPlates(); return; }
  f.style.width=(EH.fill[1]*fr).toFixed(2)+'px';
}
// the +N panel (enemyhud2: the hidden ones only, Tom's kit: "a separate details panel with the names and details of the hidden attributes"): floats above the
// battle, never changes the row; a tap anywhere on it closes it
function ehPanel(r,g) {
  const x=r.x,ic=(f,col)=>'<i style="background:'+col+';-webkit-mask-image:url('+b3r3Img('fx-'+f)+');mask-image:url('+b3r3Img('fx-'+f)+')"></i>',pw=270,T=ehSplit(x);
  let h='<div class="ehpn" data-hudpanel="1" role="dialog" aria-label="'+btEsc(x.name)+'" style="left:'+Math.max(g.x0+4,Math.min(g.W-4-pw,r.p.cx-pw/2)).toFixed(1)+'px;width:'+pw+'px;top:'+(r.t-6).toFixed(1)+'px;max-height:'+Math.max(120,r.t-6-g.TB-4).toFixed(0)+'px;overflow-y:auto;transform:translateY(-100%)">'
    +'<div class="ehn">'+btEsc(x.name)+'<b class="ehx" aria-label="Close">×</b></div>';
  h+=T.hidden.map(it=>it.w?'<div class="ehi">'+ic(it.w,EH_GLYPH_TINT[it.w]||B3R_FX[it.w])+'<span><b>'+btEsc(B3_FORECAST.peeveTag)+': '+btEsc(B3_FLAVORS[it.w].name)+'</b>Takes '+B3_RULES.peeve+'x damage from '+btEsc(B3_FLAVORS[it.w].name)+' moves.</span></div>'
    :'<div class="ehi">'+ic(ehStGlyph(it.st),EH_GLYPH_TINT[ehStGlyph(it.st)]||B3R_FX[ehStGlyph(it.st)])+'<span><b>'+btEsc(B3_STATUS[it.st].name)+'</b>'+btEsc(B3_STATUS[it.st].desc||'')+'</span></div>').join('');
  return h+'</div>';
}
function bcPlacePlate(el,g) {
  const r=g.plate; el.style.left=r.x+'px'; el.style.width=r.w+'px'; el.style.height='auto'; el.style.top='0px'; const hh=el.offsetHeight,pos=bcFoePos(g),live=B3.F.foes.filter(f=>b3Alive(f)&&pos[f.key]);
  if(g.short) { el.style.top=Math.max(g.y0+g.TB+4,r.bottom-hh)+'px'; return; }
  if(g.up) { el.style.top=r.y+'px'; el.style.height=r.h+'px'; return; }
  const hit=Object.values(pos).some(p=>p.x<r.x+r.w&&p.x+p.w>r.x&&p.ground+50>r.y)&&live.length>1;
  el.style.top=(hit?g.turns.y+g.turns.h+10:Math.min(r.y,g.H-6-hh,g.combo.y-8-hh))+'px';
}
// the big plate keeps its place; a small plate that would lie under it moves up, clear of it, onto its own monster's feet
function bcNudge(pl,box) {
  if(!pl||pl.style.display==='none'||!pl.offsetHeight) return;
  const L=pl.offsetLeft,T=pl.offsetTop,R=L+pl.offsetWidth,B=T+pl.offsetHeight;
  for(const m of box.querySelectorAll('.ms')) { const l=m.offsetLeft,t=m.offsetTop; if(l<R&&l+m.offsetWidth>L&&t<B&&t+m.offsetHeight>T) m.style.top=(T-3-m.offsetHeight)+'px'; }
}


// ================================================================================================================================
// What a turn shows (card c-b3port4; plan G2 point 4, G4 R1 and R2, section 4): the hit layer #b3-fx above every plate, the end panel #b3-end, and the All
// details sheet #b3-sheet. The mock's renderUnits (the .fcx box, .burst, .chs), renderEnd and renderSheet. nocaption1 (Tom 12-01 18:32: "remove every banner that
// appears like this in battle"): the caption box #b3-cap and b3RenderCap are gone; nothing writes the battle log on screen.
// ================================================================================================================================
const BF={hits:{},timer:0,hold:false};
const BF_T=1500;                                              // how long a hit's burst and starburst stay (R1)
const BF_BURST_AT={bigone:[.855,.016]},BF_CHIPS_AT={bigone:[.813,.704]};   // the 11-29 comp: the burst top right of the head, Pushed back! on the belly (share of the box)
const BF_BURST=(()=>{ let l=''; for(const [a,r0,r1] of [[-62,44,58],[-38,46,62],[-12,46,56],[28,44,58],[58,42,54],[150,40,52],[172,42,56],[200,40,50]]) { const t=a*Math.PI/180;
  l+='<path d="M'+(Math.cos(t)*r0).toFixed(1)+' '+(Math.sin(t)*r0*.85).toFixed(1)+'L'+(Math.cos(t)*r1).toFixed(1)+' '+(Math.sin(t)*r1*.85).toFixed(1)+'"/>'; }
  return '<svg viewBox="-60 -50 120 100" aria-hidden="true"><g stroke="#f08a1c" stroke-width="3.2" stroke-linecap="round" fill="none">'+l+'</g></svg>'; })();
const BF_STAR=(()=>{ let d=''; for(let i=0;i<24;i++) { const r=i%2?33:50,t=(i/24)*Math.PI*2-Math.PI/2; d+=(i?'L':'M')+(Math.cos(t)*r*1.42).toFixed(1)+' '+(Math.sin(t)*r).toFixed(1); }
  return '<svg viewBox="-74 -52 148 104" preserveAspectRatio="none" aria-hidden="true"><path d="'+d+'Z" fill="#f2a12a" stroke="#9a2a12" stroke-width="3.4" stroke-linejoin="round"/><path d="'+d+'Z" transform="scale(.74)" fill="#ffd34f"/></svg>'; })();
// A landed hit on a monster: its damage (a move that hits twice shows the sum) and the tags the hit left (R1). Drawn at once; gone after BF_T ms or when the next turn opens.
function b3FxHit(key,dmg,tags) {
  const now=performance.now(); B3CO.numAt[key]=now; let h=BF.hits[key];
  if(!h||now-h.t0>BF_T) h=BF.hits[key]={dmg:0,tags:[],t0:now,c0:now,k:BF.big||1};   // lambyhug1: BF.big (set by a move while its hit shows) sizes the damage burst
  h.dmg+=dmg||0; h.t0=now; for(const t of tags||[]) b3FxTag(key,t[0],t[1]);
  b3RenderFx(); clearTimeout(BF.timer); if(!BF.hold) BF.timer=setTimeout(b3FxExpire,BF_T+30);
}
function b3FxTag(key,cls,text) {
  const now=performance.now(); let h=BF.hits[key]; if(!h||now-h.t0>BF_T) h=BF.hits[key]={dmg:0,tags:[],t0:now,c0:now};
  if(!h.tags.some(t=>t[1]===text)) h.tags.push([cls,text]); h.t0=now;
  b3RenderFx(); clearTimeout(BF.timer); if(!BF.hold) BF.timer=setTimeout(b3FxExpire,BF_T+30);
}
function b3FxExpire() { const now=performance.now(); for(const k of Object.keys(BF.hits)) if(now-BF.hits[k].t0>=BF_T) delete BF.hits[k]; b3RenderFx(); if(Object.keys(BF.hits).length) BF.timer=setTimeout(b3FxExpire,BF_T/3); }
function b3FxClear() { clearTimeout(BF.timer); BF.timer=0; BF.hits={}; b3RenderFx(); }
function b3RenderFx() {
  const box=$('b3-fx'),g=B3SB.g; if(!box) return;
  if(!g||!B3.F||!B3.view||!Object.keys(BF.hits).length) { box.innerHTML=''; return; }
  const pos=bcFoePos(g),placed=[]; let h='';
  for(const f of B3.F.foes.slice().sort((x,y)=>((BF.hits[x.key]||{}).c0||0)-((BF.hits[y.key]||{}).c0||0))) { const c=BF.hits[f.key],p=pos[f.key]; if(!c||!p) continue;
    const big=bcOnBody(p),kk=(big?1:Math.max(.5,Math.min(1,p.w/230)))*(c.k||1),id=(f.D&&f.D.art)||f.id,b=big&&BF_BURST_AT[id]||[.8,.05],ca=big&&BF_CHIPS_AT[id]||[.62,.62],tags=big?c.tags:c.tags.slice(0,1);
    let bx=p.w*b[0],by=p.h*b[1]; by=Math.max(by,g.y0+g.TB+10-p.y+56*kk);   /* lghfinish1: a burst's starburst (56 px each way at size 1) stays under the turn bar; wctpolish1: for every damage burst, not only a big one */
    if((c.k||1)>1) { const W=110*kk,H=84*kk; for(let n=0;n<6&&placed.some(r=>Math.abs(r.x-(p.x+bx))<W&&Math.abs(r.y-(p.y+by))<H);n++) by+=H*.55; placed.push({x:p.x+bx,y:p.y+by}); }   // lambyhug1: a big burst (BF.big) moves down clear of an earlier one
    h+='<div class="fcx land" data-foe="'+f.key+'" style="left:'+p.x+'px;top:'+p.y+'px">'+(c.dmg?'<div class="burst" style="--k:'+kk+';left:'+bx+'px;top:'+by+'px">'+BF_BURST+'<b>'+c.dmg+'</b><span>Damage</span></div>':'')
      +(tags.length?'<div class="chs" style="--k:'+kk+';left:'+(p.w*ca[0])+'px;top:'+(p.h*ca[1])+'px">'+tags.map(t=>'<span class="cp '+t[0]+'">'+BF_STAR+'<b>'+btEsc(t[1])+'!</b></span>').join('')+'</div>':'')+'</div>'; }
  box.innerHTML=h;
}
// ---------- the scene's marks (b3story2): the aim ring and arrow, the floor glow, the wind-up banner, the monster letters ----------
// One layer, drawn in design px like the hit layer. The ring and arrow show on the aimed monster only when more than one monster stands, and on an aimed
// family member; a floor move shows the glow under every monster with a label that names the move. The Flustered stars stay the canvas's (b3Stars).
function b3RenderMarks() {
  const box=$('b3-marks'),g=B3SB.g; if(!box) return;
  if(!g||!B3.F||!B3.view||!B3.active||B3.F.over||B3.ui==='repick'||B3.ui==='done') { box.innerHTML=''; return; }
  const pos=bcFoePos(g),cmd=battle.state==='command'&&B3.ui==='deck',aimed=cmd?b3AimUnits():[],e=cmd?b3Entry():null,sk=e&&e.S||null;
  const all=bcFoes(),foes=all.filter(x=>!x.out&&pos[x.key]),many=foes.length>1,floor=!!sk&&sk.target==='field'&&!!foes.length;
  const af=foes.filter(x=>aimed.includes(x.key)),P=B3.pvNow&&B3.pvNow.P||null;
  let h='';
  for(const x of foes) { const p=pos[x.key];
    if(af.includes(x)&&many&&!floor) { const rw=p.w*.8;
      h+='<div class="ring'+(af.length>1?' rdash':'')+'" style="left:'+(p.cx-rw/2)+'px;top:'+(p.feet-11)+'px;width:'+rw+'px;height:22px"></div>';
      if(af.length===1) h+='<div class="arrow" style="left:'+p.cx+'px;top:'+(p.y-28)+'px"></div>'; }
    if(x.wind&&g.mode!=='wide') h+='<div class="wind" style="left:'+(p.x+p.w*.12)+'px;top:'+(p.y+4)+'px">'+B3_FORECAST.windingUp+' <b>'+btEsc(x.wind.name)+'</b></div>';
    if(g.up||(g.short&&many)) { const c=af.length>1&&P?bcFcFoe(P,x):null;
      h+='<span class="ulet" style="left:'+(p.x+2)+'px;top:'+(p.y+p.h*.35)+'px"><span class="lt">'+bcLetter(x)+'</span>'+(c&&g.up&&c.dmg?'<span class="dm'+(c.peeve?' pv':'')+'">'+c.dmg+'</span>':'')+'</span>'; } }
  if(floor) { const ps=foes.map(x=>pos[x.key]),l=Math.min(...ps.map(p=>p.x))-10,r=Math.max(...ps.map(p=>p.x+p.w))+10,top=Math.min(...ps.map(p=>p.ground))-18,bot=Math.max(...ps.map(p=>p.ground))+14;
    h+='<div class="floor" style="left:'+l+'px;top:'+top+'px;width:'+(r-l)+'px;height:'+Math.max(40,bot-top)+'px"></div><span class="flab" style="left:'+(l+r)/2+'px;top:'+(top+bot)/2+'px">'+btEsc(bxW(B3_FORECAST.floorGoes,{name:sk.name}))+'</span>'; }
  if(aimed.length&&!floor) for(const u of B3.F.party) { if(!aimed.includes(u.key)) continue; const c=coUnit(u.key); if(!c) continue; const v=B3.view.u[u.key],rw=c.w*.9;
    h+='<div class="ring ally" style="left:'+(c.cx-rw/2)+'px;top:'+(c.top+c.h-9)+'px;width:'+rw+'px;height:18px"></div>';
    if(aimed.length===1&&u!==B3.actor) h+='<div class="arrow" style="left:'+c.cx+'px;top:'+(v&&v.ko?c.top+c.h-50:c.top-26)+'px"></div>'; }
  box.innerHTML=h;
}
// The tags a hit beat leaves on a monster (the mock's fcTags with the monster as the place, so no Pet Peeve line).
function b3FxTagsOf(b,vu) {
  const W=B3_FORECAST,t=[]; if(b.resist) t.push(['bad',bxW(W.resist,{flavor:(B3_FLAVORS[b.flavor]||{}).name||''})]); if(vu&&vu.hp<=0) t.push(['gold',W.ko]); return t;
}

// ---------- the end panel: what the fight paid, and Continue ----------
function b3RenderEnd() {
  const el=$('b3-end'),g=B3SB.g; if(!el||!g) return;
  if(!B3.active||!B3.F||B3.ui!=='done'||B3.noPanel) { el.className='pn'; el.innerHTML=''; el.style.cssText=''; return; }   // noPanel: a story win goes straight to its victory card (nowin1)
  const W=B3_FORECAST,over=B3.F.over,title=over==='win'?W.endWin:over==='lose'?W.knockedOut:(B3.F.endWord?B3.F.endWord.charAt(0)+B3.F.endWord.slice(1).toLowerCase():W.endEnd);
  const line=over==='win'?B3.won:over==='lose'?'':(B3.F.endLine||'');
  el.className='pn on'; el.innerHTML=blFR('f-panel')+'<h3>'+btEsc(title)+'</h3>'+(line?'<div class="er"><span>'+btEsc(line)+'</span></div>':'')+'<button class="cont" type="button" data-done="1">'+W.cont+'</button>';
  const w=Math.min(390,g.W-2*g.pad-g.sf.l-g.sf.r); el.style.width=w+'px'; el.style.left=(g.W/2-w/2)+'px'; el.style.top='0px'; el.style.top=Math.max(g.y0,(g.H-el.offsetHeight)/2)+'px';
}

// ---------- All details: one member's or monster's full list, over the screen ----------
function b3RenderSheet() {
  const el=$('b3-sheet'),g=B3SB.g; if(!el) return;
  const t=B3.sheet&&B3.F&&b3Unit(B3.F,B3.sheet);
  el.hidden=!t; if(!t||!g) { el.className='pn'; el.innerHTML=''; el.style.cssText=''; return; }
  const v=B3.view.u[t.key],rows=b3Carried(B3.F,t),W=B3_FORECAST,er=(a,b,x)=>'<div class="er"><span>'+btEsc(a)+'</span><b'+(x?' class="'+x+'"':'')+'>'+btEsc(b)+'</b></div>';
  let h='<h4>'+btEsc(t.name)+'</h4>'+er('HP',v.ko?W.knockedOut:Math.max(0,v.hp)+' / '+v.maxHp+(v.sh?' (+'+v.sh+')':''));
  if(t.side==='foe') { h+=(v.maxPips?er(W.pipsWord,(v.pips||0)+' of '+v.maxPips):'')+er(W.peeves,b3Peeves(t).map(f=>B3_FLAVORS[f].name).join(', ')||W.none)+er(W.rowWord,t.row==='back'?W.back:W.frontRow); }
  else { h+=er(W.pepWord,(v.pep!=null?v.pep:t.pep)+' of '+B3_RULES.pep.max); }
  h+=rows.map(r=>'<div class="er sh-r"><span>'+btEsc(r.name)+(r.left?' ('+btEsc(r.left)+')':'')+'</span><b class="d">'+btEsc(r.desc)+'</b></div>').join('')||'<div class="er sh-r"><span>'+bxW(W.nothingOn,{name:btEsc(t.name)})+'</span></div>';
  el.className='pn on'; el.innerHTML=blFR('f-panel')+h+'<button class="cont" type="button" data-close="1">'+W.close+'</button>';
  const w=Math.min(360,g.W-40); el.style.width=w+'px'; el.style.left=(g.mode==='up'?g.W/2-w/2:Math.max(g.x0,Math.min(g.W-w-8,g.bar.x-70)))+'px'; el.style.top='0px'; el.style.top=Math.max(g.y0+50,(g.H-el.offsetHeight)/2)+'px';
}


// ================================================================================================================================
// The callouts (card c-b3port4b, R25; plan H2 and H3): everything a hit, a status or a stage event SAYS is drawn in one layer #b3-co above every plate and
// monster, in four looks (A the number on the torso, B the angled stamp over the head, C the slim status pill, D the ribbon under the turn bar). Meter news
// goes to its meter: Pep on the member's card, Combo gain on the Combo bar, Composure on the boss's pips. The mock's callouts.js with the game's ids; the old
// canvas numbers and big words are gone, and b3Pop and b3Word (still called by the beats) now route here.
// ================================================================================================================================
const B3CO={t:[],tilt:0,slot:{},stq:{},stampAt:{},numAt:{},log:[]};
const CO_T={gag:250,stamp:160,pill:320,pillGap:620,aoe:60,numMs:1150,stampMs:1250,pillMs:1150,ribMs:1500};
const CO_FL={clobber:'#c0562a',sizzle:'#f07a1c',drench:'#2f8fd6',razzle:'#e2a81c',racket:'#9a3fa6',support:'#1f9a5c'};
const CO_HEART='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21C5 15.5 2 12 2 8.2 2 5.4 4.2 3.5 6.7 3.5c2 0 3.6 1.1 5.3 3.3 1.7-2.2 3.3-3.3 5.3-3.3 2.5 0 4.7 1.9 4.7 4.7 0 3.8-3 7.3-10 12.8z" fill="#e0405a" stroke="#3b220f" stroke-width="1.8" stroke-linejoin="round"/></svg>';
const CO_SUN='<svg viewBox="-50 -50 100 100" aria-hidden="true"><path d="'+(()=>{ let d=''; for(let i=0;i<24;i++) { const a=i*Math.PI/12,r=i%2?30:48; d+=(i?'L':'M')+(Math.cos(a)*r).toFixed(1)+' '+(Math.sin(a)*r).toFixed(1); } return d+'Z'; })()+'" fill="#ffe7a0" stroke="#3b220f" stroke-width="2.4" stroke-linejoin="round"/></svg>';
const coSp=()=>(typeof B7!=='undefined'&&B7.speed===2)?.6:1;
const coLayer=()=>$('b3-co');
function coAt(ms,fn) { const id=setTimeout(()=>{ B3CO.t=B3CO.t.filter(x=>x!==id); try { fn(); } catch(err) { gameFault('callout',err); } },Math.max(0,ms)*coSp()); B3CO.t.push(id); }
function coClear() { B3CO.t.forEach(clearTimeout); B3CO.t=[]; B3CO.slot={}; B3CO.stq={}; B3CO.stampAt={}; B3CO.numAt={}; const c=coLayer(); if(c) c.innerHTML=''; }
function coNode(cls,html,x,y,ms) { const box=coLayer(); if(!box) return null; const e=document.createElement('div'); e.className='co '+cls; e.innerHTML=html; e.style.left=x+'px'; e.style.top=y+'px'; box.appendChild(e);
  Promise.resolve().then(()=>coSafe(e));   // rosepace1: after the caller has set the final left
  if(ms) setTimeout(()=>{ e.classList.add('out'); setTimeout(()=>e.remove(),260); },ms*coSp()); return e; }
// rosepace1 (Tom 2026-12-02, work order section 2.3): damage numbers, stamps, pills and the stage's parchment words stay in a safe box. Never over a Winding up banner (they sit 12 px below
// its bottom edge) and never over the Turn Scroll (12 px clear of its left edge when that is the shorter way out, else 12 px under its bottom edge). The ribbon hangs under the scroll already.
function coSafe(e) {
  try { const g=B3SB.g; if(!g||!e||!e.isConnected||e.classList.contains('rib')||e.classList.contains('flash')||e.classList.contains('spark')) return;
    const w=e.offsetWidth,h=e.offsetHeight; if(!w||!h) return;
    let cx=parseFloat(e.style.left)||0,cy=parseFloat(e.style.top)||0;
    const hit=(a)=>cx+w/2>a.x&&cx-w/2<a.x+a.w&&cy+h/2>a.y&&cy-h/2<a.y+a.h;
    const keep=[]; document.querySelectorAll('#b3-marks .wind').forEach(el=>keep.push({k:'w',x:el.offsetLeft,y:el.offsetTop,w:el.offsetWidth,h:el.offsetHeight}));
    const t=g.turns; if(t&&t.w>0) keep.push({k:'t',x:t.x,y:t.y,w:t.w,h:t.h});
    for(const a of keep) { if(!hit(a)) continue;
      const below=a.y+a.h+12+h/2,left=a.x-12-w/2;
      if(a.k==='t'&&left-w/2>=g.x0+6) cx=left; else cy=below; }
    e.style.left=Math.round(cx)+'px'; e.style.top=Math.round(cy)+'px';
  } catch(err) {} }
// where a unit stands, in design px
function coUnit(key) { const g=B3SB.g,c=B3SB.cv; if(!g||!c||!B3.F||!B3.view) return null;
  if(key[0]==='f') { const p=bcFoePos(g)[key]; return p?{cx:p.cx,top:p.y,mid:p.y+p.h*.5,w:p.w,h:p.h,foe:true}:null; }
  let s; try { s=b3Spot(key); } catch(e) { return null; } if(!s) return null;
  if(typeof B3G!=='undefined'&&B3G.at&&B3G.at.key===key&&B3P.body&&B3P.body[key]) s=Object.assign({},s,{x:B3G.at.cx,top:B3G.at.base-(s.base-s.top),base:B3G.at.base});   // jhckf4 (Tom 12-11 11:34): a member who ran to the monster is over where he or she stands now, so a status pill (Airborne on Grace) shows over the mover, not over the empty home slot
  const z=g.z,A=coCam(s.x,s.top),B=coCam(s.x,s.base),top=(c.top+A.y*c.k)/z,base=(c.top+B.y*c.k)/z;
  return {cx:(c.left+A.x*c.k)/z,top,mid:top+(base-top)*.46,w:90,h:base-top,foe:false}; }
// lambyhug1: a point of the field as a move's camera shows it (engine/b3-sundae.js b3sdCam, a zoom about a point), so callouts and damage chips stay on their unit while the field is zoomed. z is the zoom.
function coCam(x,y) { let c=null; try { c=typeof b3sdCam==='function'&&typeof B3P!=='undefined'?b3sdCam(B3P.t):null; } catch(e) {} return c?{x:c.fx+(x-c.fx)*c.z,y:c.fy+c.dy+(y-c.fy)*c.z,z:c.z}:{x,y,z:1}; }
const coClampX=(x,hw)=>{ const g=B3SB.g; return Math.max(g.x0+6+hw,Math.min(g.W-8-hw,x)); };
const coCrownY=(u,slot)=>Math.max(B3SB.g.y0+B3SB.g.TB+26,u.top-12-slot*25);
// A. the number on the torso. o: {fl, crit, peeve, heal, sub, miss}
function coNum(key,n,o) { o=o||{}; B3CO.numAt[key]=performance.now(); const u=coUnit(key); if(!u) return;
  if(o.miss) { coNode('miss','<b>'+btEsc(o.miss)+'</b><i></i>',coClampX(u.cx,34),u.mid,CO_T.numMs); return; }
  const big=o.crit||o.peeve,c=CO_FL[o.heal?'support':(CO_FL[o.fl]?o.fl:'clobber')];
  const h=(big?'<span class="sun">'+CO_SUN+'</span>':'')+'<b style="--c:'+c+'">'+(o.heal?'+':'')+n+(o.crit?'!':'')+'</b>'+(o.peeve?'<span class="ph">'+CO_HEART+'</span>':'')+(o.sub?'<em>'+btEsc(o.sub)+'</em>':'');
  coNode('num'+(big?' big':'')+(u.foe&&u.w<120?' sm':''),h,coClampX(u.cx,big?40:26),u.mid,CO_T.numMs); }
// two slots over a unit's head; slot 0 is nearest the head. A third thing waits until one is free.
function coCrown(key,ms,draw) { const now=performance.now(),S=B3CO.slot[key]=(B3CO.slot[key]||[0,0]),i=S[0]<=now?0:S[1]<=now?1:-1;
  if(i<0) { coAt(Math.max(60,(Math.min(S[0],S[1])-now)/coSp()),()=>coCrown(key,ms,draw)); return; }
  S[i]=now+ms*coSp(); draw(i); }
const coLate=(key,ms)=>{ const n=B3CO.numAt[key]; return n?Math.max(0,n+ms*coSp()-performance.now())/coSp():0; };   // H3: a stamp comes 160 ms and the first pill 320 ms after the number
function coStamp(key,text,tone) { B3CO.stampAt[key]=performance.now(); coAt(coLate(key,CO_T.stamp),()=>
  coCrown(key,CO_T.stampMs,slot=>{ const u=coUnit(key); if(!u) return; B3CO.tilt=(B3CO.tilt+1)%5; const r=[-4,3,-2,4,-3][B3CO.tilt];
    const e=coNode('stamp '+(tone||'gold'),'<b>'+btEsc(text)+'</b>',0,coCrownY(u,slot),CO_T.stampMs); if(!e) return; e.style.setProperty('--r',r+'deg'); e.style.left=coClampX(u.cx,e.offsetWidth/2)+'px'; })); }
function coPill(key,text,kind,fl) { coCrown(key,CO_T.pillMs,slot=>{ const u=coUnit(key); if(!u) return;
  const e=coNode('pill '+(kind||'info'),'<i style="'+(fl&&CO_FL[fl]?'background:'+CO_FL[fl]:'')+'"></i><b>'+btEsc(text)+'</b>',0,coCrownY(u,slot),CO_T.pillMs); if(!e) return;
  if(kind==='prime'&&fl&&CO_FL[fl]) e.style.setProperty('--c',CO_FL[fl]); e.style.left=coClampX(u.cx,e.offsetWidth/2)+'px'; }); }
// the statuses one hit leaves: at most two things over a head at once; three or more become the first (a Prime first) and "+N more"
function coStatus(key,text,kind,fl) { const q=B3CO.stq[key]; if(q) { q.list.push({text,kind,fl}); return; } B3CO.stq[key]={list:[{text,kind,fl}]};
  coAt(Math.max(CO_T.pill>>1,coLate(key,CO_T.pill)),()=>{ const L=B3CO.stq[key].list.slice().sort((a,b)=>(b.kind==='prime')-(a.kind==='prime')); delete B3CO.stq[key];
    const show=L.length>=3?[L[0],{text:'+'+(L.length-1)+' more',kind:'info'}]:L; show.forEach((x,i)=>coAt(i*CO_T.pillGap*.26,()=>coPill(key,x.text,x.kind,x.fl))); }); }
// D. the stage ribbon, hung under the turn bar in the middle of the screen. kind: quiet, herald, redacted, still, ice
function coRibbon(text,kind) { const g=B3SB.g,box=coLayer(); if(!g||!box) return; box.querySelectorAll('.rib').forEach(e=>e.remove());
  const pl=$('b3-plate'),pr=pl&&pl.style.display!=='none'&&pl.offsetHeight&&pl.offsetTop<g.turns.y+g.turns.h+60?pl.offsetLeft+pl.offsetWidth+10:0;
  const e=coNode('rib '+(kind||'quiet'),'<span class="e l"></span><b>'+btEsc(text)+'</b><span class="e r"></span>',0,g.turns.y+g.turns.h+8,CO_T.ribMs); if(!e) return; const maxW=Math.max(120,g.W-16-pr); if(e.offsetWidth>maxW) { e.style.width=maxW+'px'; e.classList.add('wrap'); } const hw=e.offsetWidth/2;   // v12bonds: a long Bond title wraps onto a second line inside the stage
  e.style.left=Math.max(pr+hw,Math.min(g.W-8-hw,g.x0+g.W/2))+'px';
  if(kind==='still') { const f=document.createElement('div'); f.className='co flash'; box.appendChild(f); setTimeout(()=>f.remove(),700); } }
// ---- meter news goes to its meter
function coBarPt(el,sel) { const u=el&&el.querySelector(sel),bar=$('b3-bar'),z=(B3SB.g&&B3SB.g.z)||1; if(!u) return null; const ur=u.getBoundingClientRect(),br=bar.getBoundingClientRect(); return {x:(ur.right-br.left)/z,y:(ur.top-br.top)/z+ur.height/z/2}; }
function coCombo(add,word) { const p=coBarPt($('b3-combo'),'.cgfill'); if(!p) return; coNode('spark','',p.x,p.y,520); coNode('mtr','<b>+'+add+'%</b>'+(word?' <em>'+btEsc(word)+'</em>':''),p.x+10,p.y,1200); }
function coPep(key,n) { const c=document.querySelector('#b3-cards .pc[data-key="'+key+'"]'); if(!c||!n) return; const pp=c.querySelector('.pp2')||c; pp.classList.add('pulse'); setTimeout(()=>pp.classList.remove('pulse'),520);
  const bar=$('b3-bar'),z=(B3SB.g&&B3SB.g.z)||1,r=pp.getBoundingClientRect(),br=bar.getBoundingClientRect();
  coNode('coin '+(n>0?'up':'dn'),'<i></i><b>'+(n>0?'+':'')+n+'</b>',(r.left-br.left)/z+r.width/z/2,(r.top-br.top)/z-12,1000); }
// Composure: pips crack and pop out of the boss's own plate before the plate is drawn with fewer; a refill shimmers gold
function coPips(key,n,left) { const box=document.querySelectorAll('#b3-plate .pip,#b3-strips .pip');
  if(n==='refill') { coAt(0,()=>{ b3RenderPlates(); document.querySelectorAll('#b3-plate .pip').forEach((p,i)=>{ p.classList.add('shim'); p.style.animationDelay=i*50+'ms'; }); }); return; }
  const live=[...box].filter(p=>!p.classList.contains('gone')),lose=Math.min(live.length,n); live.slice(-lose).forEach((p,i)=>{ p.classList.add('crack'); p.style.animationDelay=i*70+'ms'; });
  coAt(360,()=>b3RenderPlates()); }
// where a beat's words go: the router b3Pop and b3Word call
const CO_SLATE=/^(HELD ON|NOT TODAY|NO |STEPS IN|SHIELD |AMPHORA|CRACKED|ANSWER|LOST |CLEARED )/;
function coPop(key,text,o) { text=String(text); B3CO.log.push({kind:'pop',key,text});
  if(/^\+?-?\d+!?$/.test(text)) { const heal=text[0]==='+',n=text.replace(/[+!]/g,''); coNum(key,heal?text.slice(1):n,Object.assign({heal},o||{})); return; }
  if(text==='MISS'||text==='DODGE') { coNum(key,0,{miss:text}); return; }
  if(text==='PET PEEVE'||text==='RESIST'||text==='!!') return;                                  // the heart on the number, the chip on the monster, the pennant on the plate
  const pep=/^([+-]\d+) PEP$/.exec(text); if(pep) { coPep(key,+pep[1]); return; }
  const rk=/^RUCKUS \+(\d+)%$/.exec(text); if(rk) { coCombo(+rk[1]); return; }
  const m=/^-(\d+) PIPS?$/.exec(text); if(m) return;                                            // the pips crack in the beat itself
  if(text==='COMPOSURE BACK') return;
  coStamp(key,text.charAt(0)+text.slice(1).toLowerCase(),CO_SLATE.test(text)?'slate':'gold'); }
function coWord(text) { text=String(text); B3CO.log.push({kind:'word',text});
  const t=text.toUpperCase(),kind=/^ROUND/.test(t)?'quiet':t==='REDACTED'?'redacted':t==='STILL FRAME'?'still':/^(PHASE|BREAK|YOU WIN|KNOCKED OUT|THE END)/.test(t)||/!$/.test(t)?'herald':'quiet';
  coRibbon(text.charAt(0)+text.slice(1).toLowerCase().replace(/\b(\d)/g,'$1'),kind); }

window.addEventListener('DOMContentLoaded',()=>{ if(window.__LE) Object.assign(window.__LE,{b3Set,B3SB,BF,b3StoryGeo,b3StoryPlace,b3RenderList,b3RenderCards,b3RenderCombo,b3RenderPlates,b3FxHit,b3FxTag,b3FxClear,b3RenderFx,B3CO,coNum,coStamp,coPill,coRibbon,coCombo,coPep,coPips,coClear,coStatus}); });
