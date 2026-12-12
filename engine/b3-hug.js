'use strict';
// engine/b3-hug.js (lambyhug1, Tom's work order of 2026-12-01): the show of Rose's Lamby Group Hug, a 6.8 s three-act finisher.
// Every prop and effect is a PICTURE from the Art Library (stage objects rose/lghlamby (lghmatte2: the standing giant Lamby), rose/backuplunge, rose/fleeceburst, rose/quiltbadge and the cut-in bust
// rose/proud, baked to art/stage/): nothing here draws confetti, hearts, glows or a white flash in code. The only shapes drawn in code are the cut-in ribbon Tom
// asked for (warm dark-parchment band with a gold trim) and the dark-ink contact shadow under each Lamby. A picture that is not baked yet shows as the pink
// NOT FINAL box in the Battle Lab and the Workbench, like every stage object. Rose's videos and voice line are played as they are, at 1.0x.
// The move file (data/moves/move-kingdom-of-ten-thousand-blankets.json) calls it through stage steps {do:'hug', beat} that engine/b3-stage.js hands over (b3gDo):
//   cutin    {asset, text, who, dur}   the diagonal portrait ribbon slides across (Rose's bust on the left, her name and the move's name on the right)
//   widen    {}                        the solo dim lets the family back into the light, and the allies do the cozy squeeze (scale .93 x 1.05 over 140 ms, elastic settle)
//   care     {each}                    the held heal, cleanse and shield beats land one family member at a time (`each` s apart, Rose first): a quilt-heart badge
//                                      pops beside each and floats up, and one storybook pill per member says what they got (each pill at its own slot offset)
//   lambs    {}                        Lamby (left flank, facing right) and Backup Lamby (right flank, facing left) hop in from just outside their flank along the ground (120 px across,
//                                      a 30 px hop), at 0.69 times the tallest monster (lambyhug3: 60 percent of the old size), with a crisp dark-brown ink contact shadow under each.
//                                      Their feet are always on the monsters' ground line and the left one stands at least 80 px inside the left edge of what the screen shows.
//   callout  {text, ms}                one storybook pill high above the monsters' lane
//   brace    {}                        coyote time: both Lambies freeze exactly where they stand (no jump, no move at all); the monsters gulp (scaleX .96, scaleY 1.04 at their feet)
//   smash    {stop}                    both Lambies slam inward on the monsters, sideways only; ONE fleece burst pops behind and around the squeeze point; a hit stop of `stop` frames (24 a second);
//                                      the monsters squeeze then pancake at their feet; a 12 px side to side shake; the resting family leans away (skewX -3deg)
//   exit     {dur}                     both Lambies hop back out along the ground (120 px, a 30 px hop) and fade
// The damage itself is the move's hit (timing.hits) and is shown by the stage player (staggered by timing.stagger, the damage burst at timing.pop size).
const B3HG={on:false,src:null,cut:null,lambs:null,burst:null,badges:[],pills:[],mtf:{},noSpark:false,hearts:[]};
const B3HG_PIC={lamby:'rose/lghlamby',backup:'rose/backuplunge',burst:'rose/fleeceburst',badge:'rose/quiltbadge'};
const B3HG_FLIP={lamby:false,backup:false};   // set true if a picture comes back facing the other way (Lamby must face right, Backup Lamby left)
const B3HG_INK='rgba(35,24,16,.40)';   // the crisp dark-brown ink oval under each Lamby
function b3hgReset() { Object.assign(B3HG,{on:false,src:null,cut:null,lambs:null,burst:null,badges:[],pills:[],mtf:{},noSpark:false,hearts:[]}); if(typeof BF!=='undefined') BF.big=1; }
const b3hgEase=q=>{ q=Math.max(0,Math.min(1,q)); return q*q*(3-2*q); };
const b3hgOut=q=>{ q=Math.max(0,Math.min(1,q)); return 1-(1-q)*(1-q); };
const b3hgIn=q=>{ q=Math.max(0,Math.min(1,q)); return q*q; };
const b3hgClamp=(v,a,b)=>Math.max(a,Math.min(b,v));
// lambyhug3: the part of the 576 wide field the screen really shows. The canvas is scaled to cover its box (engine/b3-book.js), so a tall or narrow screen crops the sides; and the move's camera
// zoom (engine/b3-sundae.js) crops it further. l and r are field units, k is screen pixels per field unit (a padding given in pixels is padding/k field units).
function b3hgView(t) {
  let l=0,r=576,k=1; try { const c=B3SB.cv; if(c&&c.box&&c.k) { k=c.k; l=Math.max(0,(c.box.x-c.left)/c.k); r=Math.min(576,(c.box.x+c.box.w-c.left)/c.k); } } catch(e) {}
  try { const m=typeof b3sdCam==='function'?b3sdCam(t==null?B3P.t:t):null; if(m) { l=m.fx+(l-m.fx)/m.z; r=m.fx+(r-m.fx)/m.z; k*=m.z; } } catch(e) {}
  return {l,r,k};
}
function b3hgAspect(key,dflt) { const A=B3G.A[key]; return A&&A.D&&A.D.w&&A.D.h?A.D.w/A.D.h:dflt; }   // width over height
// one picture, its feet (bottom middle) at x,y, h tall; o: sx, sy (about the feet), alpha, flip
function b3hgPicFeet(key,x,y,h,o) {
  o=o||{}; const w=h*b3hgAspect(key,.85),al=o.alpha==null?1:o.alpha; if(al<=.002) return;
  gfx.save(); gfx.translate(x,y); gfx.scale(o.sx||1,o.sy||1);
  if(!b3gDraw1(key,0,-h/2,{w,h},0,{alpha:al,flip:!!o.flip})&&b3gPink()&&!B3G.A[key]) b3gDrawPink({name:key.split('/')[1],size:{w,h}},0,-h/2,0,1,al);
  gfx.restore();
}
// one picture, its middle at x,y, w wide
function b3hgPicMid(key,x,y,w,o) {
  o=o||{}; const h=w/b3hgAspect(key,1),al=o.alpha==null?1:o.alpha; if(al<=.002) return;
  if(!b3gDraw1(key,x,y,{w,h},0,{alpha:al,rot:o.rot||0})&&b3gPink()&&!B3G.A[key]) b3gDrawPink({name:key.split('/')[1],size:{w,h}},x,y,o.rot||0,1,al);
}
const b3hgFamily=src=>{ try { return B3.F.party.filter(u=>B3.view.u[u.key]&&!B3.view.u[u.key].ko).sort((a,b)=>((a.key===src?-2:a.id==='tom'?-1:0)-(b.key===src?-2:b.id==='tom'?-1:0))||a.slot-b.slot).map(u=>u.key); } catch(e) { return []; } };
const b3hgFoes=()=>{ try { return B3.F.foes.filter(f=>B3P.foe[f.key]&&B3.view.u[f.key]&&!B3.view.u[f.key].ko).map(f=>f.key); } catch(e) { return []; } };

// ---------- the transforms the stage asks of family members and monsters ----------
// b3DrawMember (engine/b3-play.js) asks this once a frame for each family member: null, or {sx, sy, k} about the feet (k = tan of the skew).
function b3hgMemberTf(key,t) {
  const L=B3HG.mtf[key]; if(!L||!L.length) return null; let sx=1,sy=1,k=0;
  for(const m of L) { const e=t-m.t0; if(e<0) continue;
    if(m.kind==='squeeze') { let a; if(e<.14) a=b3hgEase(e/.14); else { const q=(e-.14)/.55; a=q>=1?0:(1-q)*(1-q)*Math.cos(q*7.5); } sx*=1+(.93-1)*a; sy*=1+(1.05-1)*a; }
    else if(m.kind==='lean') { const a=e<.09?b3hgOut(e/.09):1-b3hgEase((e-.09)/.5); k+=Math.tan(-3*Math.PI/180)*Math.max(0,a); } }
  B3HG.mtf[key]=L.filter(m=>t-m.t0<1.2);
  return sx===1&&sy===1&&!k?null:{sx,sy,k};
}
// A monster's shape over time as keys [t, sx, sy] (t from the start, eased between keys); engine/b3-stage.js b3gFoeOffset reads it, anchored at the feet.
function b3hgFoeKeys(key,keys,now) { const A=B3P.fa[key]; if(!A) return; A.stage={t0:now,dur:keys[keys.length-1][0]+.001,kind:'keys',keys}; }
function b3hgKeysAt(keys,e) {
  if(e<=keys[0][0]) return {sx:keys[0][1],sy:keys[0][2],dy:keys[0][3]||0};   // whoopee1: an optional 4th value is a lift in px (negative is up)
  for(let i=1;i<keys.length;i++) if(e<=keys[i][0]) { const a=keys[i-1],b=keys[i],q=b3hgEase((e-a[0])/Math.max(.001,b[0]-a[0])); return {sx:a[1]+(b[1]-a[1])*q,sy:a[2]+(b[2]-a[2])*q,dy:(a[3]||0)+((b[3]||0)-(a[3]||0))*q}; }
  const z=keys[keys.length-1]; return {sx:z[1],sy:z[2],dy:z[3]||0};
}
// While the hug's hit shows, the monster gets no code-drawn burst, shake or white flash: the squash and the fleece burst are the hit (engine/b3-play.js b3Show).
function b3hgNoSpark() { return !!(B3HG.on&&B3HG.noSpark); }

// ---------- where the two Lambies stand ----------
function b3hgGeo(now) {
  const ks=b3hgFoes(); if(!ks.length) return null;
  let L=1e9,Rr=-1e9,H=0,gy=0;
  for(const k of ks) { const b=b3FoeBox(k); L=Math.min(L,b.x-b.w/2); Rr=Math.max(Rr,b.x+b.w/2); H=Math.max(H,b.h); gy=Math.max(gy,b.y); }
  const bl=gy,br=gy;   // both stand on the front ground line (the front-most monster's feet): dry land, never the water behind a back-row monster
  const V=b3hgView(now),h=b3hgClamp(H*.69,42,116),wl=h*b3hgAspect(B3HG_PIC.lamby,.85),wr=h*b3hgAspect(B3HG_PIC.backup,.85);   // .69 = 60 percent of the old 1.15 times the tallest monster (about 70 percent of it)
  let px=576; try { for(const u of B3.F.party) px=Math.min(px,b3PartyHome0(u).cx); } catch(e) {}
  // lghhug2 (Tom 12-11: "they should start on either side of the enemy barely overlapping even if the left one is slightly off screen"): Lamby stands just outside the monsters' left edge and Backup Lamby just outside the right edge, each overlapping the monsters by about a twelfth of its width; the left one may be partly off the screen (at most 30 percent of it: it never stands further out than 0.2 of its width inside the picture's left edge)
  const lx=b3hgClamp(Math.max(L-wl*.42,V.l+wl*.2),-wl*.3,576-wl/2),rx=b3hgClamp(Rr+wr*.42,wr/2+2,Math.min(576-wr*.3,Math.max(wr/2+2,px-wr*.55)));
  const cxm=(L+Rr)/2,pl=Math.min(Math.max(L+wl*.3,lx+wl*.15),cxm-wl*.1),pr=Math.max(Rr-wr*.3,cxm+wr*.1);   // the squeeze: each pushes in about a third of its width onto the monsters (a hug), never past the middle
  return {h,wl,wr,lx,rx,ly:Math.min(318,bl+2),ry:Math.min(318,br+2),pl,pr,cx:(L+Rr)/2,mid:Math.min(bl,br)-H*.5,span:Rr-L,H,keys:ks};
}

// ---------- the steps (engine/b3-stage.js b3gDo hands these over) ----------
function b3hgDo(a,ctx,now) {
  if(a.do!=='hug') return false;
  const src=ctx.src; B3HG.on=true; B3HG.src=src;
  switch(a.beat) {
    case 'cutin': b3Sfx('banner'); B3HG.cut={t0:now,dur:a.dur||.65,asset:a.asset||'rose/proud',text:a.text||'',who:a.who||''}; break;
    case 'widen': {
      if(B3G.dim) B3G.dim.solo=null;   // the allies come back into the warm light (the battlefield stays dark)
      for(const k of b3hgFamily(src)) if(k!==src) (B3HG.mtf[k]=B3HG.mtf[k]||[]).push({kind:'squeeze',t0:now});
      break; }
    case 'care': {
      const each=a.each!=null?a.each:.25,fam=b3hgFamily(src),held=B3G.held.splice(0);
      B3HG.pills=[]; B3HG.rungs=fam.length; fam.forEach((k,i)=>b3After(i*each,()=>b3hgCare(k,i,held.filter(b=>b.tgt===k))));
      const rest=held.filter(b=>!fam.includes(b.tgt)); if(rest.length) b3After(fam.length*each,()=>{ for(const b of rest) b3Show(b); });
      break; }
    case 'lambs': { const G=b3hgGeo(now); if(!G) break; B3HG.lambs=Object.assign(G,{t0:now,brace:null,smash:null,exit:null}); b3After(.35,()=>b3Sfx('thud')); break; }
    case 'callout': b3hgCallout(a.text||'Group Hug!',a.ms||800); break;
    case 'brace': { const Lb=B3HG.lambs; if(Lb) Lb.brace=now; b3Sfx('whoosh');
      for(const k of b3hgFoes()) b3hgFoeKeys(k,[[0,1,1],[.12,.96,1.04],[.4,.96,1.04]],now); break; }
    case 'smash': {
      const Lb=B3HG.lambs,stop=(a.stop!=null?a.stop:2.8)/24; B3HG.noSpark=true; if(typeof BF!=='undefined') BF.big=a.pop||1.5;
      if(Lb) { Lb.smash=now; Lb.stop=stop;
        B3HG.burst={t0:now,x:Lb.cx,y:Lb.mid,w:b3hgClamp(Math.max(Lb.span*1.35,Lb.H*1.4,(Lb.pr-Lb.pl)*1.6),120,430)}; }   // ONE burst, centred on the squeeze point (between the two Lambies), behind the monsters
      B3HG.hearts=[]; if(Lb) for(let i=0;i<9;i++) { const an=-Math.PI*(.08+.84*i/8),sp=70+((i*37)%5)*22; B3HG.hearts.push({t0:now+.07,x:Lb.cx,y:Lb.mid,vx:Math.cos(an)*sp*1.25,vy:Math.sin(an)*sp,w:Lb.H*(.2+((i*13)%4)*.045)}); }   // lghhug2: the hug comes out of the monster as the hit: quilt hearts pop out of it and fly off
      b3Sfx('thud');
      try { if(ctx.head&&typeof b3vHold==='function') b3vHold(Object.assign({},ctx.head,{tgts:b3hgFoes()}),now,{hitStop:a.stop!=null?a.stop:2.8}); } catch(e) {}
      for(const k of b3hgFoes()) b3hgFoeKeys(k,[[0,.68,1.28],[stop,.68,1.28],[stop+.17,1.30,.66],[stop+.42,.95,1.05],[stop+.66,1,1]],now);
      B3G.shake={t0:now,dur:.28,amp:12,axis:'x',wave:true};
      for(const k of b3hgFamily(src)) if(k!==src) (B3HG.mtf[k]=B3HG.mtf[k]||[]).push({kind:'lean',t0:now});
      if(B3G.guest) B3G.hops.push({key:'guest',t0:now,dur:.3,px:5});   // a guest standing on the field gets the small delighted hop (5 px), nothing more
      break; }
    case 'exit': { const Lb=B3HG.lambs; if(Lb) Lb.exit={t0:now,dur:a.dur||.3}; b3Sfx('whoosh'); break; }
  }
  return true;
}
// One family member's share of the hug: their held beats land (heal and shield quietly, anything else as usual), the badge pops, and one pill says it.
function b3hgCare(key,i,beats) {
  if(!B3.active) return;
  let heal=0,shield=0;
  for(const b of beats) { const vu=B3.view.u[b.tgt]; if(!vu) continue;
    if(b.t==='heal') { vu.hp=b.hp; heal+=b.n||0; } else if(b.t==='shield') { vu.sh=b.sh; shield+=b.n||0; } else b3Show(b); }
  const s=b3Spot(key),H=s.base-s.top;
  B3HG.badges.push({key,t0:B3P.t,x:s.x-H*.36,y:s.top+H*.34,w:b3hgClamp(H*.28,16,30)});
  b3Sfx('heal');
  const parts=[]; if(heal>0) parts.push('+'+heal+' HP'); if(shield>0) parts.push('Shield +'+shield);
  if(parts.length) b3hgPill(key,parts.join(' · '),i);
  try { if(typeof b3RenderCards==='function') b3RenderCards(); } catch(e) {}
}
// A storybook pill over a family member. lambyhug3: the pills stand on a ladder so two never meet. The first (the mover's) sits 20 px above her head; each next one is 36 px higher than the
// one before and over its own member's x (the order is the mover, then Tom, then the others); the second one also keeps 120 px side to side from the first. The family's slots can be 20 px apart, so the ladder, not the
// slot, keeps them apart. (If the ladder would run into the turn bar the whole ladder moves down instead.)
function b3hgPill(key,text,i) {
  try { const u=coUnit(key),us=coUnit(B3HG.src); if(!u) return; const now=performance.now(),g=B3SB.g;
    B3HG.pills=(B3HG.pills||[]).filter(p=>p.until>now);
    const e=coNode('pill buff hugpill','<i></i><b>'+btEsc(text)+'</b>',0,0,1150); if(!e) return;
    const head=us?us.top:u.top,minY=g.y0+g.TB+16; let y=head-20-i*36; if(i>0&&head-20-(B3HG.rungs||1)*36<minY) y=Math.max(y,minY);
    const hw=e.offsetWidth/2; let cx=coClampX(u.cx,hw);
    if(i===1) for(const p of B3HG.pills) if(Math.abs(cx-p.cx)<120) { const a=p.cx+120,b=p.cx-120,okA=a<=g.W-8-hw,okB=b>=g.x0+6+hw; cx=okA&&(!okB||Math.abs(a-cx)<=Math.abs(b-cx))?a:okB?b:cx; }   // the second pill is always 120 px from the first; the rest stay over their own member and the rungs keep them apart
    y=Math.max(minY,y); for(let n=0;n<8;n++) { const hit=B3HG.pills.find(p=>Math.abs(cx-p.cx)<120&&Math.abs(y-p.y)<36); if(!hit) break; y=hit.y+36; }   // a taken rung moves this one down to the next free rung
    e.style.left=cx+'px'; e.style.top=y+'px'; B3HG.pills.push({cx,y,until:now+1150}); } catch(e) {}
}
// The one callout high above the monsters' lane.
function b3hgCallout(text,ms) {
  try { const Lb=B3HG.lambs,g=B3SB.g,c=B3SB.cv; if(!g||!c) return; const x=Lb?Lb.cx:200,p=typeof coCam==='function'?coCam(x,40):{x,y:40};
    const e=coNode('pill info hugcall','<b>'+btEsc(text)+'</b>',0,g.y0+g.TB+34,ms); if(!e) return; e.style.left=coClampX((c.left+p.x*c.k)/g.z,e.offsetWidth/2)+'px'; } catch(e) {}
}
// The move is over (engine/b3-stage.js b3gPlay's end): nothing of the hug stays on the field.
function b3hgEnd() { b3hgReset(); }

// ---------- drawing ----------
// Behind the monsters: the ONE fleece burst of the smash (lambyhug3: no wisps or rings at the Lambies' feet any more).
function b3hgDrawBack(t) {
  if(!B3HG.on) return;
  const B=B3HG.burst; if(B) { const e=t-B.t0; if(e>1.05) B3HG.burst=null; else if(e>=0) {
    const k=e<.2?.35+.65*b3hgOut(e/.2):1+.12*b3hgOut((e-.2)/.8),al=e<.55?1:Math.max(0,1-(e-.55)/.5);
    b3hgPicMid(B3HG_PIC.burst,B.x,B.y,B.w*k,{alpha:al}); } }
}
// In front of everyone: the Lambies, the badges, and the cut-in ribbon on top.
function b3hgDrawFront(t) {
  if(!B3HG.on) return;
  const Lb=B3HG.lambs;
  if(Lb) b3hgDrawLambs(Lb,t);
  B3HG.hearts=B3HG.hearts.filter(h=>t-h.t0<1.1);
  for(const h of B3HG.hearts) { const e=t-h.t0; if(e<0) continue; const k=e<.12?.3+.7*b3hgOut(e/.12):1,al=e>.7?Math.max(0,(1.1-e)/.4):1;
    b3hgPicMid(B3HG_PIC.badge,h.x+h.vx*e,h.y+h.vy*e+90*e*e,h.w*k,{alpha:al}); }
  B3HG.badges=B3HG.badges.filter(b=>t-b.t0<1);
  for(const b of B3HG.badges) { const e=t-b.t0; if(e<0) continue; const k=e<.14?.4+.6*b3hgOut(e/.14):1,al=e<.1?e/.1:e>.75?Math.max(0,(1-e)/.25):1;
    b3hgPicMid(B3HG_PIC.badge,b.x,b.y-18*b3hgOut(e/1),b.w*k,{alpha:al}); }
  if(B3HG.cut) b3hgDrawCut(B3HG.cut,t);
}
// lambyhug3: the Lambies stay on the ground line the whole time. They hop in along the ground from 120 px outside their flank (a 30 px hop), stand still, freeze for the coyote hold, slam
// sideways onto the monsters (y never changes) and hop back out the same low way. Nothing arrives from or leaves through the top of the screen.
const B3HG_HOP={run:60,arc:30,out:60};
function b3hgDrawLambs(Lb,t) {
  const e=t-Lb.t0; if(e<0) return;
  const side=(which)=>{
    const L=which==='lamby',x0=L?Lb.lx:Lb.rx,y0=L?Lb.ly:Lb.ry,w=L?Lb.wl:Lb.wr,dir=L?1:-1,hd=dir,pin=L?Lb.pl:Lb.pr,key=L?B3HG_PIC.lamby:B3HG_PIC.backup;
    let x=x0,lift=0,sx=1,sy=1,al=1,shadow=1;
    // the hop in: an arc along the ground from outside the flank, a little squash on landing
    if(e<.35) { const q=e/.35; x=x0-hd*B3HG_HOP.run*(1-b3hgOut(q)); lift=Math.sin(Math.PI*q)*B3HG_HOP.arc; al=Math.min(1,q*4); shadow=Math.min(1,q*2); }
    else if(e<.47) { const q=(e-.35)/.12; sy=1-.1*Math.sin(Math.PI*q); sx=1+.06*Math.sin(Math.PI*q); }
    // the coyote hold (brace to smash): exactly where they stand, nothing moves
    // the smash: sideways onto the monsters (x only), held through the hit stop, then pressing in until they leave
    if(Lb.smash!=null&&t>=Lb.smash) { const es=t-Lb.smash,stop=Lb.stop||.117,q=Math.min(1,es/.07);
      if(es<.07) { x=x0+(pin-x0)*b3hgIn(q); sx=1.05; }
      else if(es<.07+stop) { x=pin; sx=.9; sy=1.08; }
      else { const p=Math.min(1,(es-.07-stop)/.3); x=pin+(dir*-4)*Math.sin(es*16)*(1-p); sx=.9+.05*b3hgEase(p); sy=1.08-.04*b3hgEase(p); }
      if(Lb.exit&&t>=Lb.exit.t0) { const q=Math.min(1,(t-Lb.exit.t0)/Lb.exit.dur); x=pin-hd*B3HG_HOP.out*b3hgOut(q); lift=Math.sin(Math.PI*q)*B3HG_HOP.arc; al=1-q; shadow=1-q; sx=1; sy=1; } }
    if(al<=.01) return;
    gfx.save(); gfx.globalAlpha=Math.max(0,Math.min(1,shadow))*al; ellipse(x,y0-1,w*.34,Math.max(3,Lb.h*.035),B3HG_INK); gfx.restore();
    b3hgPicFeet(key,x,y0-lift,Lb.h,{sx,sy,alpha:al,flip:B3HG_FLIP[which]});
  };
  side('lamby'); side('backup');
}
// The cut-in: a slanted warm dark-parchment band (never flat black) with a crisp gold trim slides in from the left; Rose's bust sits inside it on the left and her name and the move's
// name on the right. lambyhug3: the words are laid out inside the picture the screen really shows (b3hgView: tall screens crop the sides of the field), with at least 72 screen px of
// room between the last letter and the right edge, and a long name (Mega Whoopee-Cushion Trap) drops to a smaller size or two lines instead of running off the edge.
function b3hgCutLayout(c,V,gfx0) {
  const pad=72/V.k,x0=V.l+Math.min(212,(V.r-V.l)*.38),x1=V.r-pad,room=Math.max(60,x1-x0),face=px=>'italic 900 '+px+'px Fraunces, Georgia, serif';
  const fit=(lines,fs0)=>{ let fs=fs0; gfx0.font=face(fs); const w=Math.max(...lines.map(l=>gfx0.measureText(l).width)); if(w>room) fs=Math.max(11,Math.floor(fs0*room/w)); return fs; };
  let lines=[c.text],fs=fit(lines,32);
  const words=String(c.text).split(/(?<=[ -])/);
  if(fs<24&&words.length>1) { let best=null; for(let i=1;i<words.length;i++) { const a=words.slice(0,i).join('').trim(),b=words.slice(i).join('').trim(); gfx0.font=face(20); const m=Math.max(gfx0.measureText(a).width,gfx0.measureText(b).width); if(!best||m<best.m) best={m,l:[a,b]}; }
    const f2=fit(best.l,30); if(f2>fs*1.15) { lines=best.l; fs=f2; } }
  return {lines,fs,x0,x1,cx:(x0+x1)/2,face};
}
function b3hgDrawCut(c,t) {
  const e=t-c.t0; if(e<0) return; if(e>c.dur+.02) { B3HG.cut=null; return; }
  const inq=b3hgOut(Math.min(1,e/.18)),outq=c.dur-e<.15?Math.max(0,(c.dur-e)/.15):1,al=Math.min(1,inq*1.5)*outq,sk=22,y0=104,y1=220,V=b3hgView(t);
  gfx.save(); gfx.globalAlpha=al; gfx.translate((1-inq)*-620,0);
  gfx.beginPath(); gfx.moveTo(-10,y0+sk); gfx.lineTo(586,y0-sk); gfx.lineTo(586,y1-sk); gfx.lineTo(-10,y1+sk); gfx.closePath();
  gfx.fillStyle='#2B211A'; gfx.fill();
  gfx.save(); gfx.clip();
  const A=B3G.A[c.asset],bw=Math.min(118,(V.r-V.l)*.26),bh=A&&A.D&&A.D.w?bw*A.D.h/A.D.w:bw*1.2,bx=V.l+bw*.5+Math.min(67,(V.r-V.l)*.1),by=y0+sk*.4+bh*.5-6;
  if(!b3gDraw1(c.asset,bx,by,{w:bw,h:bh},0,{alpha:al})&&b3gPink()&&!A) b3gDrawPink({name:'Rose',size:{w:bw,h:bh}},bx,by,0,1,al);
  gfx.restore();
  gfx.strokeStyle='#E8C35A'; gfx.lineWidth=3; gfx.beginPath(); gfx.moveTo(-10,y0+sk); gfx.lineTo(586,y0-sk); gfx.moveTo(-10,y1+sk); gfx.lineTo(586,y1-sk); gfx.stroke();
  gfx.strokeStyle='rgba(232,195,90,.45)'; gfx.lineWidth=1; gfx.beginPath(); gfx.moveTo(-10,y0+sk+5); gfx.lineTo(586,y0-sk+5); gfx.moveTo(-10,y1+sk-5); gfx.lineTo(586,y1-sk-5); gfx.stroke();
  // the words, fitted between the bust and a generous right margin
  const L=b3hgCutLayout(c,V,gfx),n=L.lines.length;
  gfx.save(); gfx.translate(L.cx-(1-inq)*24,150); gfx.rotate(-.075); gfx.textAlign='center'; gfx.textBaseline='middle'; gfx.lineJoin='round';
  gfx.font=L.face(L.fs); gfx.strokeStyle='#1A120C'; gfx.lineWidth=6; gfx.fillStyle='#FFF1CB';
  L.lines.forEach((ln,i)=>{ const dy=6+(i-(n-1)/2)*L.fs*1.08; gfx.strokeText(ln,0,dy); gfx.fillText(ln,0,dy); });
  if(c.who) { gfx.font='800 13px Fraunces, Georgia, serif'; gfx.fillStyle='#E8C35A'; gfx.fillText(c.who.toUpperCase(),0,-(n*L.fs*.54)-8); }
  gfx.restore();
  gfx.restore();
  { let w=0; gfx.save(); gfx.font=L.face(L.fs); for(const ln of L.lines) w=Math.max(w,gfx.measureText(ln).width); gfx.restore(); B3HG.cutBox={right:L.cx+w/2,limit:L.x1,view:V,fs:L.fs,lines:L.lines.length}; }   // read by tools/lambyhug_test.py
}
window.addEventListener('DOMContentLoaded',()=>{ if(window.__LE) Object.assign(window.__LE,{B3HG,b3hgGeo}); });
