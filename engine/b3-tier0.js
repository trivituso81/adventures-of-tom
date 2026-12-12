'use strict';
// engine/b3-tier0.js (tier0std1, card c-tier0std1, Tom 2026-12-11): the Tier 0 standard states of a family member's Vibe.
// Tom's ruling (12-11 21:09, CLAUDE.md "No painted poses in battle"): "Tier 0 ($0.00 matte-extracted studio-anchor keyframes + Battle 3 Canvas procedural
// motion for hit, ddg, ko2, guard_out, and lvl) is APPROVED." For these five states, and only these, no video is bought: the game shows the person's own
// keyframe picture (an edit of the studio grey idle anchor, cut out by tools/studio/local_matte_v2.py, baked by tools/studio/bake_tier0.py) and moves it.
// Every other state and every named move stays video. No painted portrait, no cutout rig, no sprite sheet: one picture per state, moved whole.
//
//   hit        the idle video cross-fades to the hit picture in 0.12 s, holds 0.35 s, returns in 0.45 s: a recoil away from the monsters, a white
//              flash on impact, a squash then a small stretch about the feet
//   dodge      the same timing with the dodge picture: a lunge to the side with a small hop, two fading ghosts trailing it, and a slide home
//   ko2        when the knock-out video (ko1, the kneel) ends: its last picture cross-fades to the down picture in 0.25 s while it drops the last few
//              px and settles with one small squash; the picture is held with the stars
//   guard_out  lowering the guard is the guard video's rise played backward, eased, 1.25 times as fast as the rise plays (b3cGuardMs)
//   levelup    the victory video, then the level-up picture: it fades in over 0.16 s with one hop and is held inside the glow the game draws
//              (b3LvGlow) until the person's turn in the level-up sequence ends, when it fades back to the victory stance
//
// Which Vibes: B3C_TIER0 (data/b3-clips.js), Vibe id to {clip, ko1, states, review}. `clip` is the baked clip of five pictures (B3T0_PIC). A row with
// review:true is played only while the review switch is on (b3t0Review(true); the Battle Lab reel `?reel=...&tier0=1` and tools/tier0_test.py set it), so a
// kit whose videos Tom has not said to swap keeps them in every story fight. Loaded after engine/b3-play.js.
const B3T0={hit:{in:.12,hold:.35,out:.45,back:9,squash:.07,flash:.08,shake:.2},
            dodge:{in:.12,hold:.35,out:.45,lunge:26,hop:7,ghost:[.045,.09]},
            ko2:{fade:.25,drop:12,settle:.14},
            guard_out:{speed:1.25},
            levelup:{in:.16,hop:16,hopT:.46,out:.2}};
const B3T0_PIC={stand:0,hit:1,dodge:2,ko2:3,levelup:4};       // the order tools/studio/bake_tier0.py packs them in
const B3T0_STATES=['hit','dodge','ko2','guard_out','levelup'];
const B3T0S={review:false,state:{},drawn:{}};                  // state: member key to the Tier 0 state they are drawn in right now (tests); drawn: how many frames each state has shown
function b3t0Review(on) { B3T0S.review=!!on; return B3T0S.review; }
try { if(new URLSearchParams(location.search).get('tier0')==='1') B3T0S.review=true; } catch(e) {}   // index.html?...&tier0=1 (the Battle Lab's reel link passes it on): read here, before the welcome screen clears the address
const b3t0E=q=>{ q=Math.max(0,Math.min(1,q)); return q*q*(3-2*q); };
// The Tier 0 row of a family member's main Vibe, or null (no row, a review row with the switch off, or its clip is not in the game).
function b3t0Of(u) {
  if(!u||u.side!=='party'||typeof B3C_TIER0==='undefined') return null;
  const E=B3C_TIER0[u.vibe]; return E&&(!E.review||B3T0S.review)&&BCLIPS[E.clip]?E:null;
}
function b3t0Has(u,state) { const E=b3t0Of(u); return !!E&&(!E.states||E.states.includes(state)); }
// The picture of a state once its clip is loaded; asking keeps the clip wanted for the fight (one small picture, about 1.5 MB).
function b3t0Pic(u,state) { const E=b3t0Of(u); if(!E) return null; b3cWant(E.clip,9000); return bclipReady(E.clip)?BCLIPS[E.clip].frames[B3T0_PIC[state]]:null; }
// A hit or a dodge begins on a family member: true when Tier 0 plays it (else the caller plays the video, as before).
function b3t0Begin(key,state) {
  const u=typeof B3!=='undefined'&&B3.F?b3Unit(B3.F,key):null; if(!u||(state!=='hit'&&state!=='dodge')||!b3t0Has(u,state)||!b3t0Pic(u,state)) return 0;
  const P=B3T0[state],dur=P.in+P.hold+P.out,B=B3P.body[key];
  if(B&&B.kind==='t0'&&B.state===state&&B3P.t-B.t0<dur*.4) return dur;   // a many-hit move: a reaction under way is left to play, as a hit video is
  B3P.body[key]={kind:'t0',state,t0:B3P.t,dur}; return dur;
}
// Is lowering this member's guard the rise played backward (guard_out)? Read by b3cGuardFrame (engine/b3-clips.js).
function b3t0GuardOut(key) { const u=typeof B3!=='undefined'&&B3.F?b3Unit(B3.F,key):null; return b3t0Has(u,'guard_out'); }
// One picture with its feet at (cx, by): o is drawSprite's options (flash, alpha), tf a squash {sx, sy} about the feet.
function b3t0Put(sp,fr,cx,by,o,tf) {
  const w=fr[0].length*sp.scale,h=fr.length*sp.scale,x=Math.round(cx-w/2),y=Math.round(by-h);
  if(tf&&(tf.sx!==1||tf.sy!==1)) { gfx.save(); gfx.translate(cx,by); gfx.scale(tf.sx,tf.sy); gfx.translate(-cx,-by); drawSprite(fr,sp.pal,x,y,sp.scale,o||{flash:false}); gfx.restore(); }
  else drawSprite(fr,sp.pal,x,y,sp.scale,o||{flash:false});
  return {w,h,y};
}
function b3t0Shadow(u,sp,fr,cx,base) { const ft=feetOf(fr),w=fr[0].length*sp.scale; if(!(typeof b3rHaloUnder==='function'&&b3rHaloUnder(u))) ellipse(cx+ft.dx*sp.scale,base-1,Math.max(ft.w*sp.scale*.62,w*.3),5,'rgba(47,73,54,.34)'); }
// Where a library effect lands on this member, and (state given) the count of pictures a Tier 0 state has shown.
function b3t0Mark(u,state,cx,base,h) { B3P.at[u.key]={cx:Math.round(cx),base:Math.round(base),h:Math.round(h),top:Math.round(base-h)}; if(state) { B3T0S.state[u.key]=state; B3T0S.drawn[state]=(B3T0S.drawn[state]||0)+1; } }
// Draws a family member in a Tier 0 state. Returns true when it drew them; false sends b3DrawMember down its usual path (a video, or not a Tier 0 moment).
function b3t0Draw(u,t) {
  B3T0S.state[u.key]=null;
  const E=b3t0Of(u); if(!E) return false;
  b3cWant(E.clip,9000);                                          // the five pictures stay loaded for the fight
  const vu=B3.view.u[u.key],A=B3P.body[u.key],sp=b3Sp(u),home=b3PartyHome(u),cx=home.cx,base=home.base;
  // ---- ko2: after the kneel video, the down picture drops in and is held
  if(vu.ko) {
    if(!b3t0Has(u,'ko2')) return false;
    const S=b3t0Pic(u,'ko2'),C=b3cGet(u.id,'ko',8000); if(!S||!C) return false;
    const P=B3T0.ko2,k1=(E.ko1!=null?C.ms[Math.max(0,Math.min(C.n-1,E.ko1))]:C.dur)/1000,e=A&&A.kind==='ko'?t-A.t0:1e6;
    if(e<k1) { if(E.ko1==null) return false;                     // ko1 is the whole clip: the usual path plays it
      const KF=b3cOnce(C,e*1000); b3t0Shadow(u,sp,KF,cx,base); const d=b3t0Put(sp,KF,cx,base); b3t0Mark(u,null,cx,base,d.h); return true; }   // a kit whose knock-out clip also holds an older ko2 video: only its ko1 part plays
    const q=Math.min(1,(e-k1)/P.fade),s=b3t0E(q),es=e-k1-P.fade,sq=es>0&&es<P.settle?Math.sin(es/P.settle*Math.PI)*.045:0;
    b3t0Shadow(u,sp,S,cx,base);
    if(q<1) b3t0Put(sp,b3cOnce(C,Math.max(0,k1*1000-1)),cx,base,{flash:false,alpha:1-s});
    const d=b3t0Put(sp,S,cx,base-Math.round(P.drop*(1-s)),{flash:false,alpha:q<1?s:1},{sx:1+sq*.6,sy:1-sq});
    if(q>=1&&typeof b3Stars==='function') b3Stars(cx,base-d.h,d.w,t);
    b3t0Mark(u,'ko2',cx,base,d.h); return true;
  }
  // ---- hit and dodge: the idle video under, the picture over it
  if(A&&A.kind==='t0') {
    const e=t-A.t0; if(e>=A.dur) { delete B3P.body[u.key]; return false; }
    const P=B3T0[A.state],S=b3t0Pic(u,A.state),I=b3cMemberFrame(u,vu,t,null); if(!S) return false;
    const env=x=>x<P.in?b3t0E(x/P.in):x<P.in+P.hold?1:1-b3t0E((x-P.in-P.hold)/P.out),a=env(e);
    let dx=0,hop=0,tf=null,flash=false;
    if(A.state==='hit') {
      dx=P.back*a+(e<P.shake?rand(-3,3):0); flash=e<P.flash;
      const sq=e<P.in+.1?P.squash*Math.sin(Math.PI*e/(P.in+.1)):0,st=e>P.in+P.hold?.025*Math.sin(Math.PI*(e-P.in-P.hold)/P.out):0;
      tf={sx:1+sq*.6-st*.4,sy:1-sq+st};
    } else {
      dx=P.lunge*a; hop=e<P.in?P.hop*Math.sin(Math.PI*e/P.in):0;
      for(let g=P.ghost.length-1;g>=0;g--) { const eg=e-P.ghost[g]; if(eg<=0) continue; const ag=env(eg),gx=P.lunge*ag; if(Math.abs(gx-dx)<1.5) continue;   // a ghost shows only while the body moves
        b3t0Put(sp,S,cx+gx,base,{flash:false,alpha:(g?.14:.28)*Math.max(a,ag)}); }
    }
    b3t0Shadow(u,sp,I||S,cx+dx,base);
    if(a<1&&I) b3t0Put(sp,I,cx+dx,base-hop,{flash},tf);
    const d=b3t0Put(sp,S,cx+dx,base-hop,{flash,alpha:(a<1&&I)?a:1},tf);
    b3t0Mark(u,A.state,cx+dx,base,d.h); return true;
  }
  // ---- levelup: the victory video, then the level-up picture inside the glow
  const L=B3P.lv;
  if(L&&L.key===u.key&&b3t0Has(u,'levelup')) {
    const S=b3t0Pic(u,'levelup'),V=b3cGet(u.id,'victory',9000); if(!S||!V) return false;
    const P=B3T0.levelup,held=!!(B3P.cheer||B3P.cheerKey===u.key);   // already in the victory stance (a won fight): no need to play the rise again
    if(L.t0lead==null) L.t0lead=held?0:V.dur/1000;
    const e=t-L.t0-L.t0lead,VF=e<0?b3cOnce(V,(t-L.t0)*1000):b3cOnce(V,V.dur);
    if(e>=0&&L.at==null) { L.at=t; L.clip=P.in+P.hopT; }             // the card's sequence reads how long the motion takes
    const left=L.dur!=null?L.t0+L.dur-t:9,a=e<0?0:Math.min(b3t0E(e/P.in),left<P.out?Math.max(0,left/P.out):1),hop=e>=0&&e<P.hopT?P.hop*Math.sin(Math.PI*e/P.hopT):0;
    const hh=VF.length*sp.scale;
    b3LvGlow(cx,base,hh,t,false); b3t0Shadow(u,sp,VF,cx,base);
    if(a<1) b3t0Put(sp,VF,cx,base);
    const d=a>0?b3t0Put(sp,S,cx,base-hop,{flash:false,alpha:a}):{h:hh};
    b3LvGlow(cx,base,hh,t,true);
    b3t0Mark(u,a>0?'levelup':null,cx,base,d.h); return true;
  }
  return false;
}
