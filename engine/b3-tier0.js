'use strict';
// engine/b3-tier0.js (tier0std1, card c-tier0std1; narrowed by tier0fix1, card c-tier0fix1, after Tom's watch of the reel on 2026-12-12): the Tier 0
// standard states of a family member's Vibe. Tier 0 costs $0.00: no video is bought for these.
// Tom (12-12 00:55): "Remove hit, ko2, and lvl (levelup) from Tier 0 playback so they always play real bridged video animations. Keep ONLY guard_out
// (reversed guard), runstop (reversed runstart), and ddg (dodge) in Tier 0." So of his ruling of 12-11 21:09 (CLAUDE.md "No painted poses in battle")
// one still is left, the dodge. The hit, the knock-out and the level up are video again in every fight; this file never draws them.
//
//   dodge      ONE picture, the person's own dodge keyframe (an edit of the studio grey idle anchor, cut out by tools/studio/local_matte_v2.py, baked by
//              tools/studio/bake_tier0.py). Tom: "completely delete ALL alpha crossfade blending between idle and ddg ... Use crisp 1-frame hard cuts
//              into and out of ddg.png paired with snappy ease-out lateral lunge and crisp ease-in return (zero overlapping semi-transparent pose
//              sprites on top of each other)". The frame the dodge starts, the idle video is replaced by the picture, whole and opaque. It lunges
//              to the side in 0.12 s (fast first, slowing), holds 0.35 s, comes home in 0.45 s (slow first, quickening), and the frame it is home the
//              idle video is back. One sprite of the person is drawn on every frame: no cross-fade, no ghost.
//   guard_out  lowering the guard is the guard video's rise played backward, eased, 1.25 times as fast as the rise plays (b3cGuardMs)
//   runstop    stopping a run is the runstart video played backward. No kit has its runstart wired yet (baked, not wired), so nothing plays it today;
//              it is on this list because no video is ever bought for it (tools/studio/fal_dispatch.py refuses one).
//
// Which Vibes: B3C_TIER0 (data/b3-clips.js), Vibe id to {clip, states, review}. `clip` is the baked clip of two pictures (B3T0_PIC). A row with
// review:true is played only while the review switch is on (b3t0Review(true); the Battle Lab reel `?reel=...&tier0=1` and tools/tier0_test.py set it), so a
// kit whose videos Tom has not said to swap keeps them in every story fight. Loaded after engine/b3-play.js.
const B3T0={dodge:{out:.12,hold:.35,back:.45,lunge:26,hop:7},
            guard_out:{speed:1.25}};
const B3T0_PIC={stand:0,dodge:1};                              // the order tools/studio/bake_tier0.py packs them in (the standing picture sets size and feet; it is never drawn)
const B3T0_STATES=['guard_out','runstop','dodge'];
const B3T0S={review:false,state:{},drawn:{}};                  // state: member key to the Tier 0 state they are drawn in right now (tests); drawn: how many frames each state has shown
function b3t0Review(on) { B3T0S.review=!!on; return B3T0S.review; }
try { if(new URLSearchParams(location.search).get('tier0')==='1') B3T0S.review=true; } catch(e) {}   // index.html?...&tier0=1 (the Battle Lab's reel link passes it on): read here, before the welcome screen clears the address
const b3t0E=q=>{ q=Math.max(0,Math.min(1,q)); return q*q*(3-2*q); };
// How far along its lunge a dodge is at e seconds (0 home, 1 fully out): out fast then slowing, held, home slow then quickening.
function b3t0Lunge(P,e) { if(e<P.out) { const r=1-e/P.out; return 1-r*r*r; } if(e<P.out+P.hold) return 1; const q=Math.min(1,(e-P.out-P.hold)/P.back); return 1-q*q; }
// The Tier 0 row of a family member's main Vibe, or null (no row, a review row with the switch off, or its clip is not in the game).
function b3t0Of(u) {
  if(!u||u.side!=='party'||typeof B3C_TIER0==='undefined') return null;
  const E=B3C_TIER0[u.vibe]; return E&&(!E.review||B3T0S.review)&&BCLIPS[E.clip]?E:null;
}
function b3t0Has(u,state) { const E=b3t0Of(u); return !!E&&B3T0_STATES.includes(state)&&(!E.states||E.states.includes(state)); }
// The picture of a state once its clip is loaded; asking keeps the clip wanted for the fight (one small picture).
function b3t0Pic(u,state) { const E=b3t0Of(u); if(!E||B3T0_PIC[state]==null) return null; b3cWant(E.clip,9000); return bclipReady(E.clip)?BCLIPS[E.clip].frames[B3T0_PIC[state]]:null; }
// A dodge begins on a family member: its length when Tier 0 plays it, else 0 (the caller plays the video, as before).
function b3t0Begin(key,state) {
  const u=typeof B3!=='undefined'&&B3.F?b3Unit(B3.F,key):null; if(!u||state!=='dodge'||!b3t0Has(u,state)||!b3t0Pic(u,state)) return 0;
  const P=B3T0.dodge,dur=P.out+P.hold+P.back,B=B3P.body[key];
  if(B&&B.kind==='t0'&&B.state===state&&B3P.t-B.t0<dur*.4) return dur;   // dodging again at once: the dodge under way is left to play
  B3P.body[key]={kind:'t0',state,t0:B3P.t,dur}; return dur;
}
// Is lowering this member's guard the rise played backward (guard_out)? Read by b3cGuardFrame (engine/b3-clips.js).
function b3t0GuardOut(key) { const u=typeof B3!=='undefined'&&B3.F?b3Unit(B3.F,key):null; return b3t0Has(u,'guard_out'); }
// Draws a family member in their Tier 0 dodge. Returns true when it drew them; false sends b3DrawMember down its usual path (a video, or not a dodge).
function b3t0Draw(u,t) {
  B3T0S.state[u.key]=null;
  const E=b3t0Of(u),A=B3P.body[u.key],on=!!A&&A.kind==='t0';
  if(!E) { if(on) delete B3P.body[u.key]; return false; }
  if(b3t0Has(u,'dodge')) b3cWant(E.clip,9000);                    // the dodge picture stays loaded for the fight (one small picture), so the first dodge already has it
  if(!on) return false;
  if(B3.view.u[u.key].ko) { delete B3P.body[u.key]; return false; }
  const e=t-A.t0; if(e>=A.dur) { delete B3P.body[u.key]; return false; }   // home: the hard cut back, the idle video is drawn by the usual path on this same frame
  const S=b3t0Pic(u,'dodge'); if(!S) return false;
  const P=B3T0.dodge,sp=b3Sp(u),home=b3PartyHome(u),dx=Math.round(P.lunge*b3t0Lunge(P,e)),hop=e<P.out?Math.round(P.hop*Math.sin(Math.PI*e/P.out)):0;
  const cx=home.cx+dx,base=home.base,w=S[0].length*sp.scale,h=S.length*sp.scale,ft=feetOf(S);
  if(!(typeof b3rHaloUnder==='function'&&b3rHaloUnder(u))) ellipse(cx+ft.dx*sp.scale,base-1,Math.max(ft.w*sp.scale*.62,w*.3),5,'rgba(47,73,54,.34)');
  drawSprite(S,sp.pal,Math.round(cx-w/2),Math.round(base-hop-h),sp.scale,{flash:false});   // the one sprite of this person on this frame, opaque
  B3P.at[u.key]={cx:Math.round(cx),base:Math.round(base),h:Math.round(h),top:Math.round(base-h)};   // where a library effect lands on them
  B3T0S.state[u.key]='dodge'; B3T0S.drawn.dodge=(B3T0S.drawn.dodge||0)+1;
  return true;
}
