'use strict';
// engine/b3-whoopee.js (whoopee1, Tom's work order of 2026-12-02): the show of Rose's Mega Whoopee-Cushion Trap, a 6.8 s three-act Capstone.
// Every prop and effect is a PICTURE from the Art Library (stage objects rose/cushion3q, rose/cushionflat, rose/wct_tootburst and the cut-in bust rose/proud, baked to
// art/stage/): nothing here draws confetti, hearts, glows, arcade words or a white flash in code. The only shapes drawn in code are the cut-in ribbon (shared with
// Lamby Group Hug, b3hgDrawCut in engine/b3-hug.js) and the dark-ink contact shadow under the cushion. A picture that is not baked yet shows as the pink NOT FINAL
// box in the Battle Lab and the Workbench, like every stage object. Rose's videos and voice line are played as they are.
// The move file (data/moves/move-mega-whoopee-cushion-trap.json) calls it through stage steps {do:'whoopee', beat} that engine/b3-stage.js hands over (b3gDo):
//   cutin    {asset, text, who, dur}   the diagonal portrait ribbon slides across (Rose's bust on the left, her name and the move's name on the right)
//   launch   {}                        the puffed cushion leaves Rose's feet and skims RIGHT TO LEFT along the ground, then skids to a stop under the monsters
//                                      (drawn behind them, on the ground, with an ink contact shadow)
//   callout  {text, ms}                one storybook pill high above the monsters' lane
//   sit      {}                        the silent sit-down: every monster lifts a little (14 px, .97 x 1.04) and settles its weight onto the cushion, which bulges (1.14 x .84)
//   blast    {stop, pop}               the cushion bursts: the flat picture replaces the puffed one, the golden sound rings spread across the ground, the tuba blast plays,
//                                      a hit stop of `stop` frames (24 a second); the monsters sit-pancake (1.34 x .62) then jolt up startled (.86 x 1.18) and settle,
//                                      always at their feet; the resting family leans away from the blast (5 degrees); the damage burst is `pop` times its size
//   exit     {dur}                     the flat cushion fades off the ground
// The damage and every debuff are the move's hit (timing.hits), shown by the stage player at the blast; the status pills follow 220 ms apart (timing.pills).
const B3WP={on:false,src:null,cut:null,cush:null,burst:null,mtf:{},noSpark:false};
const B3WP_PIC={full:'rose/cushion3q',flat:'rose/cushionflat',burst:'rose/wct_tootburst'};   // wctmatte2: a launch may carry `small` (a baked prop, e.g. rose/wct_smallcushion) that slides in and grows into the full cushion over `grow` seconds
const B3WP_FLIP=true;   // wctpolish1: the mega cushion's nozzle points LEFT, like the held cushion (wct-A) and the small cushion; the baked pictures have it pointing right, so they are drawn mirrored
const B3WP_INK='rgba(43,33,26,.40)';
function b3wpReset() { Object.assign(B3WP,{on:false,src:null,cut:null,cush:null,burst:null,mtf:{},noSpark:false}); if(typeof BF!=='undefined') BF.big=1; }
const b3wpClamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const b3wpOut=q=>{ q=b3wpClamp(q,0,1); return 1-(1-q)*(1-q); };
const b3wpEase=q=>{ q=b3wpClamp(q,0,1); return q*q*(3-2*q); };
function b3wpAspect(key,dflt) { const A=B3G.A[key]; return A&&A.D&&A.D.w&&A.D.h?A.D.w/A.D.h:dflt; }
// one picture, its bottom middle at x,y, w wide; o: sx, sy (about the bottom), alpha
function b3wpPicBottom(key,x,y,w,o) {
  o=o||{}; const h=w/b3wpAspect(key,1.6),al=o.alpha==null?1:o.alpha; if(al<=.002) return;
  gfx.save(); gfx.translate(x,y); gfx.scale(o.sx||1,o.sy||1);
  if(!b3gDraw1(key,0,-h/2,{w,h},0,{alpha:al,flip:o.flip!=null?o.flip:B3WP_FLIP})&&b3gPink()&&!B3G.A[key]) b3gDrawPink({name:key.split('/')[1],size:{w,h}},0,-h/2,0,1,al);
  gfx.restore();
}
const b3wpFoes=()=>{ try { return B3.F.foes.filter(f=>B3P.foe[f.key]&&B3.view.u[f.key]&&!B3.view.u[f.key].ko).map(f=>f.key); } catch(e) { return []; } };
const b3wpFamily=src=>{ try { return B3.F.party.filter(u=>B3.view.u[u.key]&&!B3.view.u[u.key].ko).map(u=>u.key).filter(k=>k!==src); } catch(e) { return []; } };

// ---------- where the cushion stops: under the whole formation, on the front ground line (dry land) ----------
function b3wpGeo() {
  const ks=b3wpFoes(); if(!ks.length) return null;
  let L=1e9,Rr=-1e9,gy=0,top=1e9;
  for(const k of ks) { const b=b3FoeBox(k); L=Math.min(L,b.x-b.w/2); Rr=Math.max(Rr,b.x+b.w/2); gy=Math.max(gy,b.y); top=Math.min(top,b.y); }
  // wide enough for the whole formation, and tall enough that its puffed top reaches the back row's feet (the picture's top surface is about the upper 3/4 of its height)
  const deep=Math.max(0,gy-top),ar=b3wpAspect(B3WP_PIC.full,1.6),w=b3wpClamp(Math.max((Rr-L)*1.12,(deep+14)/.72*ar),130,360),cx=b3wpClamp((L+Rr)/2,w/2+4,576-w/2-4),y=Math.min(320,gy+8);
  return {x:cx,y,w,span:Rr-L,keys:ks};
}

// ---------- the transforms the stage asks of family members ----------
// b3DrawMember (engine/b3-play.js) asks this once a frame for each family member: null, or {sx, sy, k} about the feet (k = tan of the skew).
function b3wpMemberTf(key,t) {
  const L=B3WP.mtf[key]; if(!L||!L.length) return null; let k=0;
  for(const m of L) { const e=t-m.t0; if(e<0) continue; const a=e<.08?b3wpOut(e/.08):1-b3wpEase((e-.08)/.55); k+=Math.tan(-5*Math.PI/180)*Math.max(0,a); }   // leans away from the blast (top toward the right)
  B3WP.mtf[key]=L.filter(m=>t-m.t0<1.2);
  return k?{sx:1,sy:1,k}:null;
}
// While the blast's hit shows, a monster gets no code-drawn burst, shake or white flash: the sit-pancake and the sound rings are the hit (engine/b3-play.js b3Show).
function b3wpNoSpark() { return !!(B3WP.on&&B3WP.noSpark); }

// ---------- the steps (engine/b3-stage.js b3gDo hands these over) ----------
function b3wpDo(a,ctx,now) {
  if(a.do!=='whoopee') return false;
  const src=ctx.src; B3WP.on=true; B3WP.src=src;
  switch(a.beat) {
    case 'cutin': b3Sfx('banner'); B3WP.cut={t0:now,dur:a.dur||.65,asset:a.asset||'rose/proud',text:a.text||'',who:a.who||''}; break;
    case 'launch': {
      const G=b3wpGeo(); if(!G) break; let s; try { s=b3Spot(src); } catch(e) { s=null; }
      const H=s?Math.max(40,s.base-s.top):90,x0=s?s.x-.2*H:500,y0=s?s.base-.07*H:G.y;   // wctpolish1: from her fingertips (the cushion she holds in wct-A), a toy size 0.2 of her height wide
      B3WP.cush=Object.assign(G,{t0:now,x0,y0,dur:a.dur||.85,small:a.small||null,rx:s?s.x:520,sw:.39*H,grow:a.small?(a.grow||.8):0,sit:null,blast:null,exit:null}); b3Sfx('whoosh');
      b3After(a.dur||.85,()=>b3Sfx('bump'));
      break; }
    case 'callout': b3wpCallout(a.text||'Whoopee Trap!',a.ms||1050); break;
    case 'sit': {   // dead silent: no sound on purpose
      const C=B3WP.cush; if(C) C.sit=now;
      for(const k of b3wpFoes()) b3hgFoeKeys(k,[[0,1,1,0],[.16,.97,1.04,-14],[.36,1.02,.98,2],[.42,1.02,.98,2]],now);
      break; }
    case 'blast': {
      const C=B3WP.cush,stop=(a.stop!=null?a.stop:2.8)/24; B3WP.noSpark=true; if(typeof BF!=='undefined') BF.big=a.pop||1.5;
      if(C) { C.blast=now; B3WP.burst={t0:now,x:C.x,y:C.y,w:C.w,rx:C.rx||520}; }
      b3Sfx('whoopeeFart');   // sfxclips1: the ElevenLabs fart (sfx/whoopeeFart.mp3); until it is made this is the tuba blast below
      try { if(ctx.head&&typeof b3vHold==='function') b3vHold(Object.assign({},ctx.head,{tgts:b3wpFoes()}),now,{hitStop:a.stop!=null?a.stop:2.8}); } catch(e) {}
      for(const k of b3wpFoes()) b3hgFoeKeys(k,[[0,1.34,.62,0],[stop,1.34,.62,0],[stop+.15,.86,1.18,-12],[stop+.38,1.05,.96,0],[stop+.62,1,1,0]],now);
      for(const k of b3wpFamily(src)) (B3WP.mtf[k]=B3WP.mtf[k]||[]).push({t0:now});
      if(B3G.guest) B3G.hops.push({key:'guest',t0:now,dur:.3,px:5});   // a guest standing on the field gets the small startled hop (5 px), nothing more
      break; }
    case 'exit': { const C=B3WP.cush; if(C) C.exit={t0:now,dur:a.dur||.8}; break; }
  }
  return true;
}
// The one callout high above the lane, beside the formation (on the field side) so it never covers a monster.
function b3wpCallout(text,ms) {
  try { const C=B3WP.cush,g=B3SB.g,c=B3SB.cv; if(!g||!c) return; const x=C?Math.min(500,C.x+C.w/2+96):260,p=typeof coCam==='function'?coCam(x,40):{x,y:40};
    const e=coNode('pill info hugcall','<b>'+btEsc(text)+'</b>',0,g.y0+g.TB+34,ms); if(!e) return; e.style.left=coClampX((c.left+p.x*c.k)/g.z,e.offsetWidth/2)+'px'; } catch(e) {}
}
// The move is over (engine/b3-stage.js b3gPlay's end): nothing of the trap stays on the field.
function b3wpEnd() { b3wpReset(); }

// ---------- drawing ----------
// Behind the monsters (on the ground): the cushion and its shadow, then the sound rings of the blast.
function b3wpDrawBack(t) {
  if(!B3WP.on) return;
  const C=B3WP.cush;
  if(C) {
    const e=t-C.t0; if(e>=0) {
      let x=C.x,y=C.y,sx=1,sy=1,al=1,key=B3WP_PIC.full;
      if(C.small&&e<C.dur+C.grow) {   // wctpolish1: the small cushion is drawn in front (b3wpDrawFront); here only the mega cushion fades in under the monsters
        const g=e<C.dur?0:b3wpEase((e-C.dur)/C.grow),w=C.sw+(C.w-C.sw)*g;
        if(g>0) { gfx.save(); gfx.globalAlpha=g; ellipse(C.x,C.y-2,w*.46,Math.max(3,w*.05),B3WP_INK); gfx.restore(); b3wpPicBottom(B3WP_PIC.full,C.x,C.y,w,{alpha:g}); }
        if(e>=C.dur&&g<.98) { gfx.save(); gfx.globalAlpha=1-g; ellipse(C.x,C.y-2,w*.46,Math.max(3,w*.05),B3WP_INK); gfx.restore(); b3wpPicBottom(C.small,C.x,C.y,w,{alpha:1-g,flip:false}); }   // wctpolish2: from the end of the slide the growing toy cushion is on the ground layer, under every monster's feet, at the spot where the slide ended (no jump)
        return;
      }
      if(e<C.dur) { const q=b3wpOut(e/C.dur); x=C.x0+(C.x-C.x0)*q; y=C.y0+(C.y-C.y0)*q; al=Math.min(1,e/.08); sx=1+.08*(1-q); sy=1-.06*(1-q); }   // skimming along the ground, stretched a little by the speed
      else if(e<C.dur+.3) { const q=(e-C.dur)/.3; sx=1+.06*Math.sin(Math.PI*q)*(1-q); sy=1-.05*Math.sin(Math.PI*q)*(1-q); x=C.x-6*Math.sin(Math.PI*q)*(1-q); }   // the skid: a little overshoot and settle
      if(C.sit!=null&&t>=C.sit&&(C.blast==null||t<C.blast)) { const q=b3wpEase((t-C.sit-.16)/.26); sx=1+.14*q; sy=1-.16*q; }   // bulges as the monsters settle onto it
      if(C.blast!=null&&t>=C.blast) { key=B3WP_PIC.flat; const q=b3wpOut((t-C.blast)/.12); sx=1.1-.1*q; sy=1; }
      if(C.exit&&t>=C.exit.t0) al=Math.max(0,1-(t-C.exit.t0)/C.exit.dur);
      if(al>.01) {
        gfx.save(); gfx.globalAlpha=al; ellipse(x,y-2,C.w*.46*sx,Math.max(4,C.w*.05),B3WP_INK); gfx.restore();
        b3wpPicBottom(key,x,y,C.w,{sx,sy,alpha:al});
      }
    }
  }
}
// In front of everyone: only the cut-in ribbon.
function b3wpDrawFront(t) {
  if(!B3WP.on) return;
  const C=B3WP.cush;
  if(C&&C.small) { const e=t-C.t0; if(e>=0&&e<C.dur) {   // wctpolish2: the toy cushion in front of the ground and the boss only while it slides from her fingertips to the middle of the row; the grow is drawn behind the monsters (b3wpDrawBack)
    const q=b3wpOut(e/C.dur),g=0,w=C.sw,x=C.x0+(C.x-C.x0)*q,y=C.y0+(C.y-C.y0)*q;
    if(g<.98) { gfx.save(); gfx.globalAlpha=1-g; ellipse(x,y-2,w*.46,Math.max(3,w*.05),B3WP_INK); gfx.restore(); b3wpPicBottom(C.small,x,y,w,{alpha:1-g,flip:false}); } } }
  const B=B3WP.burst; if(B) { const e=t-B.t0; if(e>1.2) B3WP.burst=null; else if(e>=0) {   // wctpolish1: the ring-free toot puff, over the mega cushion on the monsters' side, never past the middle between it and Rose
    const k=.5+.7*b3wpOut(e/.35),al=e<.55?1:Math.max(0,1-(e-.55)/.65),w=Math.min(B.w*1.1*k,2*Math.max(30,(B.rx-B.x)/2-8));   // half the width is at most halfway to Rose
    b3wpPicBottom(B3WP_PIC.burst,B.x,B.y-B.w*.05+w/b3wpAspect(B3WP_PIC.burst,1.9)*.5,w,{alpha:al,flip:false}); } }
  const c=B3WP.cut; if(c) { if(t-c.t0>c.dur+.02) B3WP.cut=null; else if(typeof b3hgDrawCut==='function') b3hgDrawCut(c,t); }
}
window.addEventListener('DOMContentLoaded',()=>{ if(window.__LE) Object.assign(window.__LE,{B3WP,b3wpGeo}); });
