'use strict';
// engine/b3-fxkit.js (animpace1b, card c-animpace1; Tom's overrides of 2026-12-11 21:45): the one shared effects kit of the battle screen.
// RULE (Tom's eye E12, override O3): everything here is drawn from the 40 baked painted sheets of data/vfx-paint.js through vpDraw (engine/vfx-paint.js), or is the person's own baked
// picture drawn again (an afterimage). This file never draws a shape, a gradient or a letter in code: no fill, no stroke, no arc, no text. tools/movebench/fxkit_test.py holds it to that.
//
// PRIMITIVES (each is one effect LAYER of the pacing rules, claude/animation-studio.md section 4):
//   aura       ramping, pulsing light behind a unit with painted sparkles orbiting it (`under`: a pool of light on the ground instead)
//   trail      afterimages: of a body (its own last pictures, fading behind it) or of a thing in flight (a painted cell with fading copies behind it)
//   light      timed to the hit: a dim dip (the stage's own dim, b3gDimDip), a painted light pulse at the hit, a rim of light behind the one hit
//   cam        push in on an anchor and ease back (follows a unit that moves), a slow drift, a zoom-out reveal (starts pushed in, eases out)
//   shockwave  2 to 4 staggered painted rings on a ground ellipse
//   emitter    painted cells with velocity, gravity, spin and a lifetime
//   hitstop    the mover and the ones hit hold their picture: frames by tier (T1 2, T2 3, T3 4, T4 5, T5 8 plus one impact frame)
//   life       (animpace1c) automatic, on every held stretch of a move of parts: a settle, a slow lean, a squash on a hit, a slow camera push-in, afterimages on motion (see b3fLifePlan)
//   burst      the flavor's painted impact sheet at the hit
// PRESETS compose them by tier, to the layer minimum of that tier (T1 2, T2 3, T3 4, T4 4, T5 6), in the move's flavor:
//   T1-tap     burst, hitstop                                    (Basic)
//   T2-strike  burst, hitstop, shockwave                         (Skill 1, Skill 2)
//   T3-slam    burst, hitstop, shockwave, cam                    (Skill 3)
//   T4-burst   burst, hitstop, emitter, light                    (Skill 4)
//   T5-limit   burst, hitstop + impact frame, shockwave, emitter, light, cam   (Capstone)
// A move file step {do: "fx", preset: "T3-slam", at, on, flavor, only: [...layers], scale, tint} plays one (engine/b3-stage.js b3gDo); {do: "fx", prim: "aura" ...} plays one primitive.
// An unstaged hit and every monster attack play the preset of their power by themselves (b3fHit, called where the eight-square burst used to be pushed).
// The old code-drawn steps are routed here and draw painted cells: glow -> aura, flash -> light, rings -> shockwave, poof -> a painted puff, ribbon -> trail, heart -> a stream of heal cells,
// sprinkles -> emitter, the default hit burst -> T1-tap or T2-strike, the code ball -> a painted cell with a trail, the white blink -> burst + squash + hitstop.
// A fault in any effect drops that one effect (b3fFault) and never breaks a fight.
const B3F={fx:[],auras:[],trail:{},cams:[],drift:null,log:[],faults:0,seq:1,warm:{}};
const B3F_TIER={'T1-tap':1,'T2-strike':2,'T3-slam':3,'T4-burst':4,'T5-limit':5};
const B3F_NAME=[null,'T1-tap','T2-strike','T3-slam','T4-burst','T5-limit'];
const B3F_HITSTOP=[0,2,3,4,5,8];     // pictures at 24 a second, by tier
const B3F_NEED=[0,2,3,4,4,6];        // effect layers live at the payoff, by tier (Tom 2026-12-11)
const B3F_SLOT={basic:1,s1:2,s2:2,s3:3,s4:4,cap:5},B3F_POWER={light:1,standard:2,heavy:3,capstone:4};   // an automatic hit never plays T5-limit: its camera belongs to a staged Capstone
// Each flavor's painted cells: burst (the whole 8-picture sheet), ring, spark and glow as [sheet, first picture, last picture]. `ground`: the burst stands on the floor point, not the middle.
// `rise`: its emitter floats up (a heal, a ward) instead of flying out and falling. `soft`: the burst is drawn see-through at that alpha (a ward's bright bubble must not white out the person inside it).
const B3F_FLAVOR={
  clobber:{burst:'clobber-impact',ring:['clobber-impact',3,5],spark:['clobber-impact',6,7],glow:['clobber-impact',1,1]},
  racket:{burst:'racket-rings',ring:['racket-rings',5,7],spark:['clobber-impact',6,7],glow:['moon-glow',1,2]},
  sizzle:{burst:'sizzle-wave',ground:true,ring:['hazard-mat',1,6],spark:['pepper-flame',5,7],glow:['clobber-impact',1,1]},
  drench:{burst:'drench-splash',ground:true,ring:['drench-splash',6,7],spark:['drench-splash',5,7],glow:['moon-glow',1,2]},
  razzle:{burst:'razzle-arc',ring:['shield-ward',0,1],spark:['gym-pyro',0,1],glow:['moon-glow',1,2]},
  detonation:{burst:'detonation-pops',ring:['clobber-impact',3,5],spark:['detonation-pops',6,7],glow:['clobber-impact',1,1]},
  support:{burst:'heal-cleanse',ground:true,rise:true,ring:['shield-ward',0,1],spark:['heal-cleanse',5,7],glow:['moon-glow',1,2]},
  shield:{burst:'shield-ward',rise:true,soft:.5,ring:['shield-ward',0,1],spark:['clobber-impact',6,7],glow:['status-badges',6,6]}
};
const B3F_ALIAS={'clobber-impact':'clobber','racket-rings':'racket','sizzle-wave':'sizzle','drench-splash':'drench','razzle-arc':'razzle','detonation-pops':'detonation','heal-cleanse':'support','shield-ward':'shield',heal:'support',ward:'shield'};
const b3fFlavor=f=>B3F_FLAVOR[f]||B3F_FLAVOR[B3F_ALIAS[f]]||B3F_FLAVOR.clobber;
const b3fClamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const b3fEase=q=>{ q=b3fClamp(q,0,1); return q*q*(3-2*q); };
const b3fRand=seed=>{ let s=(seed*2654435761)>>>0; return ()=>{ s=(s^(s<<13))>>>0; s=(s^(s>>>17))>>>0; s=(s^(s<<5))>>>0; return s/4294967296; }; };   // the same sparks for the same effect, every frame

// ---------- pure: what a preset is made of (the engine and tools/movebench/pacing_plan.js both read this) ----------
function b3fTierOf(x) { return typeof x==='number'?b3fClamp(Math.round(x),1,5):(B3F_TIER[x]||B3F_SLOT[x]||B3F_POWER[x]||2); }
function b3fCompose(tier) {
  switch(b3fTierOf(tier)) {
    case 1: return [{k:'burst',h:.5,dur:.36},{k:'hitstop',frames:B3F_HITSTOP[1]}];
    case 2: return [{k:'burst',h:.62,dur:.42},{k:'hitstop',frames:B3F_HITSTOP[2]},{k:'shockwave',n:2,dur:.45}];
    case 3: return [{k:'burst',h:.78,dur:.48},{k:'hitstop',frames:B3F_HITSTOP[3]},{k:'shockwave',n:3,dur:.5},{k:'cam',zoom:1.07,in:.06,hold:.1,out:.28}];
    case 4: return [{k:'burst',h:.9,dur:.52},{k:'hitstop',frames:B3F_HITSTOP[4]},{k:'emitter',n:12,dur:.7},{k:'light',dip:.2,dur:.4}];
    default: return [{k:'burst',h:1.25,dur:.65},{k:'hitstop',frames:B3F_HITSTOP[5],impact:1},{k:'shockwave',n:4,dur:.7},{k:'emitter',n:22,dur:1},{k:'light',dip:.32,dur:.6},{k:'cam',zoom:1.12,in:.07,hold:.22,out:.45}];
  }
}
// The layers one stage step adds, as [{k, a, b}] in seconds of the move (T is the step's own second). Old step names that are routed here count as what they now draw.
function b3fLayersOf(s,T) {
  const out=[],d=s.do;
  if(d==='fx') {
    if(s.prim) { const dur=s.dur||(s.prim==='hitstop'?(s.frames||3)/24:.6); out.push({k:s.prim==='burst'?'paint:'+b3fFlavor(s.flavor).burst:s.prim,a:T,b:T+dur}); return out; }
    const F=b3fFlavor(s.flavor);
    for(const L of b3fCompose(s.preset)) { if(Array.isArray(s.only)&&!s.only.includes(L.k)) continue;
      out.push({k:L.k==='burst'?'paint:'+F.burst:L.k,a:T,b:T+(L.k==='hitstop'?L.frames/24:L.k==='cam'?L.in+L.hold+L.out:L.dur)}); }
  }
  else if(d==='rings') out.push({k:'shockwave',a:T,b:T+(s.dur||1)});
  else if(d==='poof') out.push({k:'emitter',a:T,b:T+(s.dur||.7)});
  else if(d==='ribbon') out.push({k:'trail',a:T,b:T+(s.dur||.8)});
  else if(d==='heart') out.push({k:'emitter',a:T,b:T+(s.dur||.7)});
  return out;
}
// The kit's part of a move's pacing (m is the timeline tools/movebench/pacing_plan.js builds: steps with T, hits, payoff, plays, end, tier, flavor, spark, hasHit).
function b3fPlan(m) {
  const layers=[],cam=[],hitstop=[];
  const add=(s,T)=>{ for(const L of b3fLayersOf(s,T)) { layers.push(L); if(L.k==='cam') { const C=s.prim?null:b3fCompose(s.preset).find(x=>x.k==='cam'); if(C) { cam.push([T,T+C.in]); cam.push([T+C.in+C.hold,T+C.in+C.hold+C.out]); } else cam.push([L.a,L.b]); } if(L.k==='hitstop') hitstop.push([L.a,L.b]); } };
  for(const s of m.steps||[]) add(s,s.T);
  // a hit the move does not draw itself (timing.spark is not false) plays the preset of its tier by itself
  // a hit the move does not draw itself plays the preset of its tier by itself (b3fHit: it draws, it never holds or moves the camera). A move whose damage shows at its late moment (no timing.hits)
  // always gets it, at the power of a standard hit.
  const auto=!!(m.hasHit&&(m.spark||!(m.hits&&m.hits.length))),at=m.hits&&m.hits.length?Math.min(4,m.tier||2):2;
  if(auto) for(const h of (m.hits&&m.hits.length?m.hits:[m.payoff])) add({do:'fx',preset:at,flavor:m.flavor,only:['burst','shockwave','emitter','light']},h);
  const life=b3fLifePlan(m.plays||[],m.steps||[],m.end||0,m);
  for(const it of life.items) if(it.k==='trail') layers.push({k:'trail',a:it.a,b:it.a+it.dur});   // animpace1c: a body's afterimages are an effect layer while they show
  return {layers,cam:cam.concat(life.cam),hitstop,life:life.char,held:life.held,items:life.items,auto};
}
// ---------- animpace1c: the automatic life of held parts ----------
// Tom's override O2 (2026-12-11): outside hit-stop, no stretch of a move longer than 0.25 s has no character or camera motion. A HELD STRETCH is a time when the mover's body does not move:
// no picture change that moves the body (data/b3-still.js: one character a picture of each clip, 1 where it differs from the picture before by more than 4% of the figure; a mouth swap does not)
// and no travel. Every held stretch longer than B3F_LIFE.min gets, by itself: a SETTLE when it follows motion (the pose lands: a small squash that recovers), a slow LEAN toward the monsters that
// keeps creeping until the stretch ends and then lets go (the anticipation before the next action), a SQUASH on a hit that lands inside it, and its share of ONE slow camera push-in on the mover
// (the DRIFT: it grows only during held stretches, never past B3F_LIFE.zmax, and eases out with the last of them). From Skill 1 up the body leaves AFTERIMAGES behind it on a run-in, a run home,
// a glide, a step-out and a snap: 0.2 to 0.7 s of body motion in a part played fast, 1.5x and up (b3fTrail: its own last pictures, fading). A bridge at its own speed gets none: tried on 2026-12-12 and looked at in a real fight, the
// afterimage of a held prop reads as a second prop (Tom's one-held-prop rule), so only a body that travels or snaps leaves them. All of it is timed on the battle clock, so a `beat` holds it and a `slow` slows it with everything else.
// A part with `life: false` (a still Tom approved) gets none and counts as no held stretch; an assembly with `life: false` gets none at all. A stretch a `sway` step of the move already
// covers keeps the move's own sway and gets no lean. Life is NOT active character animation (tools/movebench/pacing_test.py counts it only against dead air).
const B3F_LIFE={min:.25,cap:.125,settle:.22,settleAmp:.022,leanIn:.6,leanOut:.16,deg:1.5,grow:.45,rate:.012,zmax:1.035,release:.3,squash:.18,squashAmp:.04,trailTier:2,trailMin:.2,trailMax:.7,trailSpeed:1.5};
// Does the body move from picture a to picture b of one clip? A clip the table does not have counts as moving (no life is added on a guess).
function b3fMoves(clip,a,b) {
  if(a===b) return false; const S=typeof B3_STILL!=='undefined'?B3_STILL[clip]:null; if(typeof S!=='string') return true;
  const lo=Math.min(a,b),hi=Math.max(a,b); if(!(lo>=0)||hi>=S.length) return true;
  for(let i=lo+1;i<=hi;i++) if(S.charCodeAt(i)===49) return true;
  return false;
}
// The move's body over time. plays: [{at, T0, dur, pad, back, glide, life, clip, talkClip, pics:[{t, clip, i}]}] (seconds of the move; the engine builds it from b3gPlan's plays,
// tools/movebench/pacing_plan.js from the move file). Answers {held:[{a, b, moved}], moving:[[a, b]], travel:[[a, b]]}: `moved` says the stretch follows body motion.
function b3fHeld(plays,total) {
  const L=B3F_LIFE,mv=[],pm=[],block=[],travel=[]; let prev=null,lastMv=0;
  for(const q of plays||[]) {
    const c0=q.at+(q.T0||0),c1=c0+q.dur+(q.pad||0),pics=q.pics||[];
    if(q.T0>0) { mv.push([q.at,c0]); travel.push([q.at,c0]); prev=null; }
    if(q.glide) { mv.push([c0,c0+q.dur]); travel.push([c0,c0+q.dur]); }
    if(q.life===false||!pics.length) { block.push([q.at,c1+(q.back||0)]); prev=null; }
    else pics.forEach((p,k)=>{ const t1=k+1<pics.length?pics[k+1].t:c1,cur={clip:q.talkClip&&p.clip===q.talkClip?q.clip:p.clip,i:p.i};   // an open-mouth copy is the same body as its own picture
      if(prev&&prev.clip===cur.clip&&b3fMoves(cur.clip,prev.i,cur.i)) { mv.push([p.t,Math.min(t1,p.t+L.cap)]); if((q.speed||1)>=L.trailSpeed) pm.push([p.t,Math.min(t1,p.t+L.cap)]); }   // two parts meet on the same pose (docs/MOVE_FILES.md: no jump cuts), so a change of clip is no motion
      prev=cur; });
    if(q.back>0) { mv.push([c1,c1+q.back]); travel.push([c1,c1+q.back]); prev=null; }
  }
  const iv=mv.map(x=>[x[0],x[1],1]).concat(block.map(x=>[x[0],x[1],0])).sort((x,y)=>x[0]-y[0]),held=[]; let t=0,moved=false;
  for(const x of iv) { if(x[0]-t>L.min&&x[0]<=total+1e-6) held.push({a:t,b:x[0],moved}); if(x[1]>t) { t=x[1]; moved=!!x[2]; } }
  if(total-t>L.min) held.push({a:t,b:total,moved});
  // the stretches a part played fast moves the body in place, merged across the 1/8 s a picture counts as moving
  const moving=[]; for(const x of pm.slice().sort((p,q)=>p[0]-q[0])) { const m=moving[moving.length-1]; if(m&&x[0]-m[1]<=L.cap+.02) m[1]=Math.max(m[1],x[1]); else moving.push([x[0],x[1]]); }
  return {held,moving,travel};
}
// The life of one move. steps carry T (their second of the move); `end` is the hand-over, m: {total (the body's end), tier, hits:[seconds], life}. Answers {char:[[a,b]], cam:[[a,b]], items:[...], held:[[a,b]], drift}.
// From the body's end to the hand-over the mover stands on the idle video (it breathes by itself: no lean); only the drift carries on there.
function b3fLifePlan(plays,steps,end,m) {
  const out={char:[],cam:[],items:[],held:[],drift:null}; m=m||{};
  if(m.life===false||!plays||!plays.length) return out;
  const L=B3F_LIFE,total=m.total>0?m.total:end,B=b3fHeld(plays,total),tier=m.tier||2,hits=m.hits||[];
  const sways=(steps||[]).filter(s=>s&&s.do==='sway'&&(s.on==null||s.on==='self')).map(s=>[s.T,s.T+(s.dur||1)]);
  for(const h of B.held) {
    out.held.push([h.a,h.b]);
    if(h.moved) { out.items.push({k:'settle',a:h.a,dur:L.settle,amp:L.settleAmp}); out.char.push([h.a,h.a+L.settle]); }
    if(!sways.some(s=>s[0]<h.b&&s[1]>h.a)) { const la=h.a+(h.moved?L.settle*.5:0),len=h.b-la,inn=Math.min(L.leanIn,len*.5),o=Math.min(L.leanOut,len*.3);
      out.items.push({k:'lean',a:la,dur:len,inn,out:o,deg:L.deg,grow:L.deg*L.grow}); out.char.push([la,h.b]); }
    for(const t of hits) if(t>h.a+.04&&t<h.b-.02) { out.items.push({k:'squash',a:t,dur:L.squash,amp:L.squashAmp}); out.char.push([t,Math.min(h.b,t+L.squash)]); }
  }
  const segs=B.held.map(h=>[h.a,h.b]),lastB=segs.length?segs[segs.length-1][1]:-1;
  if(end-total>1e-6&&lastB>=total-1e-6) segs[segs.length-1][1]=end; else if(end-total>L.min) segs.push([total,end]);
  if(segs.length) {   // the drift: one push-in for the whole move
    let sec=0; for(const g of segs) sec+=g[1]-g[0];
    const last=segs[segs.length-1],rel=last[1]-last[0]>L.release+.1?last[1]-L.release:last[1],rate=Math.min(L.rate,(L.zmax-1)/Math.max(.001,sec));
    out.drift={segs:segs.map(g=>[g[0],Math.min(g[1],rel)]).filter(g=>g[1]>g[0]),rate,rel,out:L.release};
    for(const s of out.drift.segs) out.cam.push([s[0],s[1]]); out.cam.push([rel,rel+L.release]);
  }
  if(tier>=L.trailTier) {
    for(const x of B.travel) out.items.push({k:'trail',a:x[0],dur:x[1]-x[0],n:3});
    for(const s of steps||[]) if(s&&s.do==='stepout') out.items.push({k:'trail',a:s.T,dur:Math.max(.1,s.in||.3),n:3});
    for(const x of B.moving) if(x[1]-x[0]>=L.trailMin&&x[1]-x[0]<=L.trailMax&&!B.travel.some(v=>v[0]<x[1]&&v[1]>x[0])) out.items.push({k:'trail',a:x[0],dur:x[1]-x[0],n:2});   // a snap: a fast part of 0.2 to 0.7 s
  }
  return out;
}
// The engine side: b3gPlay hands the plan of a family move of parts here once its steps and hits have their seconds.
function b3fLifeBegin(R,head,PL,steps,hits,end) {
  try {
    if(!R||R.life===false||!PL||!PL.plays||!head) return null;
    const src=head.src,now=b3fNow();
    // which picture of its clip each shown picture is: the game's pictures are the clip's own frame objects (an open-mouth copy's are its copy's, the same numbers)
    const num=(q,f)=>{ const C=BCLIPS[q.p.clip]; let i=C?C.frames.indexOf(f):-1; if(i<0&&q.p.talk&&BCLIPS[q.p.talk.clip]) i=BCLIPS[q.p.talk.clip].frames.indexOf(f); return i; };
    const plays=PL.plays.map(q=>({at:q.at,T0:q.T0,dur:q.dur,pad:q.pad,back:q.back,glide:(q.dx0||0)!==(q.dx1||0),life:q.stand||q.p.life===false?false:null,clip:q.p.clip,talkClip:null,speed:q.p.speed||1,
      pics:q.stand||!q.CL||!q.CL.frames?[]:q.CL.frames.map((f,k)=>({t:q.at+q.T0+q.CL.ms[k]/1000,clip:q.p.clip,i:num(q,f)}))}));
    const S=typeof B3_SKILLS!=='undefined'&&B3_SKILLS[head.id],P=b3fLifePlan(plays,(steps||[]).map(s=>Object.assign({},s,{T:s._T})),end>PL.total?end:PL.total,{total:PL.total,tier:S?b3fTierOf(S.slot):2,hits:hits||[],life:R.life});
    for(const it of P.items) {
      if(it.k==='settle'||it.k==='squash') B3G.tfs.push({key:src,t0:now+it.a,dur:it.dur,kind:'squash',amp:it.amp,life:true});
      else if(it.k==='lean') B3G.tfs.push({key:src,t0:now+it.a,dur:it.dur,kind:'lean',deg:it.deg,grow:it.grow,inn:it.inn,out:it.out,life:true});
      else if(it.k==='trail') b3After(it.a,()=>{ try { b3fTrailOn(src,{t0:b3fNow(),dur:it.dur,n:it.n}); } catch(e) { b3fFault('trail',e); } });
    }
    if(P.drift) B3F.drift=Object.assign({t0:now,key:src},P.drift);
    B3F.log.push({do:'life',t:now,held:P.held,items:P.items.map(i=>i.k)});
    return P;
  } catch(e) { b3fFault('life',e); return null; }
}
// The drift's zoom at second e of its move: it grows while a held stretch is on, stays where it is in between, and eases out from `rel`.
function b3fDriftZ(D,e) {
  const upTo=t=>{ let s=0; for(const g of D.segs) s+=b3fClamp(t-g[0],0,g[1]-g[0]); return s; };
  if(e>=D.rel+D.out) return 1;
  return e<D.rel?1+D.rate*upTo(e):1+D.rate*upTo(D.rel)*(1-b3fEase((e-D.rel)/D.out));
}

// ---------- the engine side ----------
function b3fFault(what,e) { B3F.faults++; try { if(typeof gameFault==='function') gameFault('fxkit '+what,e); } catch(x) {} }
function b3fReset() { B3F.fx.length=0; B3F.auras.length=0; B3F.trail={}; B3F.cams.length=0; B3F.drift=null; B3F.log.length=0; }
// A move ends: its trails end with it; a camera push still in or held starts easing out now and the drift lets go now (animpace1c: neither is cut, a cut camera is a jump); bursts and sparks already in the air finish.
function b3fEnd() { const t=b3fNow(); B3F.trail={};
  for(const c of B3F.cams) { const e=t-c.t0; if(c.reveal) { if(e<c.hold) c.hold=Math.max(0,e); } else if(e<c.inn+c.hold) c.hold=Math.max(0,e-c.inn); }
  const D=B3F.drift; if(D) { const e=t-D.t0; if(e<D.rel) D.rel=Math.max(0,e); } }
const b3fNow=()=>typeof B3P!=='undefined'?B3P.t:0;
const b3fHOf=key=>{ try { return b3gH(key); } catch(e) { return 60; } };
function b3fSpot(key) { try { const s=b3Spot(key); return {x:s.x,y:s.y,base:s.base,top:s.top,h:Math.max(20,s.base-s.top)}; } catch(e) { return null; } }
function b3fWarm(flavors) { try { const ids=[]; for(const f of flavors) { const F=b3fFlavor(f); for(const id of [F.burst,F.ring[0],F.spark[0],F.glow[0]]) if(!ids.includes(id)) ids.push(id); } if(typeof vpPreload==='function') vpPreload(ids); } catch(e) {} }
function b3fFlavorOfHead(head) { try { if(head&&head.id&&typeof B3_SKILLS!=='undefined'&&B3_SKILLS[head.id]) { const f=B3_SKILLS[head.id].flavor; return f&&f[0]||'clobber'; } } catch(e) {} return 'clobber'; }
function b3fPowerOfHead(head) {
  try { if(!head||!head.id) return 'standard';
    if(head.src&&head.src[0]==='f') { const u=b3Unit(B3.F,head.src),D=u&&B3_FOES[u.id],A=D&&(D.acts||[]).find(a=>a.id===head.id); return A&&A.power||'standard'; }
    const S=B3_SKILLS[head.id]; return S&&typeof S.power==='string'?S.power:'standard'; } catch(e) { return 'standard'; }
}
// One painted cell. o: f0, f1 (pictures), u (0..1 through them), hold (a picture number), alpha, sy, rot, tint, flip
function b3fCell(cell,x,y,side,u,o) { o=o||{}; return vpDraw(gfx,cell[0],x,y,side,u==null?0:u,{f0:cell[1],f1:cell[2],alpha:o.alpha,sy:o.sy,rot:o.rot,tint:o.tint,flip:o.flip,hold:o.hold}); }

// ---- the primitives: each adds one timed thing to B3F.fx (drawn by b3fDrawBack and b3fDrawFront) ----
function b3fBurst(pt,o) { B3F.fx.push({kind:'burst',id:B3F.seq++,t0:o.t0,dur:o.dur||.42,x:pt.x,y:o.ground?pt.base:pt.y,side:o.side,sheet:o.sheet,ground:!!o.ground,tint:o.tint||null,key:pt.key||null,alpha:o.alpha==null?undefined:o.alpha}); }
function b3fShock(pt,o) { B3F.fx.push({kind:'shock',id:B3F.seq++,t0:o.t0,dur:o.dur||.5,n:b3fClamp(o.n||2,1,4),x:pt.x,y:o.upright?pt.y:pt.base,r:o.r,cell:o.cell,sy:o.upright?.62:.34,gap:o.gap||.09,tint:o.tint||null,back:!o.upright}); }
function b3fEmit(pt,o) {
  const n=b3fClamp(o.n||10,1,60),rnd=b3fRand(B3F.seq*7919+17),ps=[];
  for(let i=0;i<n;i++) { const a=o.cone!=null?o.dir+(rnd()-.5)*o.cone:rnd()*Math.PI*2,v=(o.speed||90)*(.45+.75*rnd());
    ps.push({x:(o.spread||0)*(rnd()-.5)*2,y:(o.spreadY||0)*(rnd()-.5)*2,vx:Math.cos(a)*v,vy:Math.sin(a)*v*(o.flat||1)-(o.lift||0),life:(o.life||.6)*(.6+.6*rnd()),d:(o.over||0)*rnd(),rot:rnd()*6.28,vr:(rnd()-.5)*(o.spin==null?9:o.spin),f:rnd(),s:.7+.6*rnd()}); }
  B3F.fx.push({kind:'emit',id:B3F.seq++,t0:o.t0,dur:(o.over||0)+(o.life||.6)*1.2,x:pt.x,y:pt.y,ps,g:o.gravity==null?260:o.gravity,cell:o.cell,size:o.size||10,tint:o.tint||null,floor:o.floor==null?null:o.floor});
}
function b3fLight(pt,o) {
  if(o.dip>0&&typeof b3gDimDip==='function') b3gDimDip(o.dip,o.dur||.4,o.t0);
  B3F.fx.push({kind:'light',id:B3F.seq++,t0:o.t0,dur:o.dur||.4,x:pt.x,y:pt.y,side:o.side||420,cell:o.cell,tint:o.tint||null,peak:o.peak==null?.6:o.peak,rim:o.rim?{x:pt.x,y:pt.y,side:o.rim}:null});
}
function b3fRim(pt,o) { B3F.fx.push({kind:'rim',id:B3F.seq++,t0:o.t0,dur:o.dur||.4,x:pt.x,y:pt.y,side:o.side,cell:o.cell,tint:o.tint||null}); }   // the light behind the one hit (back pass)
const b3fMid=pts=>{ if(!pts||!pts.length) return {x:288,y:200,base:250,h:null,key:null}; let x=0,y=0,b=0; for(const p of pts) { x+=p.x; y+=p.y; b+=p.base==null?p.y:p.base; } return {x:x/pts.length,y:y/pts.length,base:b/pts.length,h:pts[0].h,key:null}; };
// a heal or a ward rises as sparkles; a hit throws sparks that fall and bounce once on the floor line
function b3fEmitFor(p,F,n,dur,k,H,tint,t0) { b3fEmit(p,F.rise?{t0,n,life:dur*.9,speed:46*k,gravity:-110,spread:H*.3,cell:F.spark,size:H*.2,tint}:{t0,n,life:dur*.75,speed:110*k,gravity:300,cell:F.spark,size:H*.2,tint,floor:p.base}); }
function b3fCam(o) { B3F.cams.push({t0:o.t0,z:b3fClamp(o.zoom||1.08,1.01,1.5),inn:b3fClamp(o.in||.07,.03,1.5),hold:b3fClamp(o.hold==null?.12:o.hold,0,6),out:b3fClamp(o.out||.3,.05,2),key:o.key||null,x:o.x==null?288:o.x,y:o.y==null?200:o.y,reveal:!!o.reveal});
  B3F.log.push({do:'cam',t:o.t0,zoom:o.zoom}); }
function b3fAura(key,o) { B3F.auras.push({key,t0:o.t0,dur:o.dur||1,ramp:b3fClamp(o.ramp==null?.25:o.ramp,.02,2),glow:o.glow,spark:o.spark,n:o.under?0:b3fClamp(o.n==null?5:o.n,0,10),under:!!o.under,alpha:o.alpha==null?.5:o.alpha,tint:o.tint||null,rainbow:!!o.rainbow}); }
function b3fTrailOn(key,o) { B3F.trail[key]={until:(o.t0||b3fNow())+(o.dur||.5),n:b3fClamp(o.n||3,1,5),gap:o.gap||.045,s:[]}; }
function b3fStream(from,to,o) { B3F.fx.push({kind:'stream',id:B3F.seq++,t0:o.t0,dur:o.dur||.6,from,to,arc:o.arc||0,cell:o.cell,size:o.size||16,n:b3fClamp(o.n||3,0,5),tint:o.tint||null,spin:o.spin||0}); }
function b3fPuff(pt,o) { B3F.fx.push({kind:'puff',id:B3F.seq++,t0:o.t0,dur:o.dur||.7,x:pt.x,y:pt.y,r:o.r||46}); }
function b3fHitstop(head,frames,impact,t0) {
  try { if(head&&typeof b3vHold==='function') b3vHold(head,t0,{hitStop:frames}); } catch(e) { b3fFault('hitstop',e); }
  try { if(impact&&typeof B3X!=='undefined') B3X.impact={w0:B3X.wall,dur:b3fClamp(impact,1,2)/24,style:'invert',color:null}; } catch(e) {}
  B3F.log.push({do:'hitstop',t:t0,frames,impact:impact||0});
}

// ---- a preset at one or more points. O: {tier|preset, pts:[{x,y,base,h,key}], flavor, head (who holds for the hit-stop), src, only, scale, tint, t0, noStop} ----
function b3fPlay(O) {
  try {
    const tier=b3fTierOf(O.tier||O.preset),F=b3fFlavor(O.flavor),t0=O.t0==null?b3fNow():O.t0,k=O.scale>0?O.scale:1,Hm=O.src?b3fHOf(O.src):60,pts=O.pts||[];
    b3fWarm([O.flavor]);
    for(const L of b3fCompose(tier)) {
      if(Array.isArray(O.only)&&!O.only.includes(L.k)) continue;
      if(L.k==='hitstop') { if(!O.noStop) b3fHitstop(O.head,L.frames,L.impact||0,t0); continue; }
      if(L.k==='cam') { const p=pts.length===1?pts[0]:b3fMid(pts); b3fCam({t0,zoom:1+(L.zoom-1)*k,in:L.in,hold:L.hold,out:L.out,key:p&&p.key||null,x:p?p.x:288,y:p?p.y:200}); continue; }
      for(const p of pts) {
        const H=b3fClamp((Hm+(p.h||Hm))*.5,46,130);   // sized by the mover and by the one it lands on (their mean), so a small monster's hit reads on a tall person and a burst does not swallow a small monster
        if(L.k==='burst') b3fBurst(p,{t0,dur:L.dur,side:H*L.h*1.7*k,sheet:F.burst,ground:F.ground,tint:O.tint,alpha:F.soft});
        else if(L.k==='shockwave') b3fShock(p,{t0:t0+.03,dur:L.dur,n:L.n,r:H*(.75+.15*L.n)*k,cell:F.ring,tint:O.tint});
        else if(L.k==='emitter') b3fEmitFor(p,F,Math.max(4,Math.round(L.n/Math.sqrt(pts.length))),L.dur,k,H,O.tint,t0);
        else if(L.k==='light') { if(p===pts[0]) { const m=b3fMid(pts); b3fLight(m,{t0,dur:L.dur,dip:F.rise?0:L.dip,cell:F.glow,side:H*3.4*k,peak:F.rise?.34:.45,tint:O.tint}); } b3fRim(p,{t0,dur:L.dur,cell:F.glow,side:H*1.6,tint:O.tint}); }   // ONE pulse for the whole preset (several additive pulses wash the family out), a rim of light behind each one it lands on; a heal or a ward does not dim the field
      }
    }
    B3F.log.push({do:'preset',t:t0,preset:B3F_NAME[tier],flavor:O.flavor||'clobber',n:pts.length,only:O.only||null});
  } catch(e) { b3fFault('preset',e); }
}
// A stage step (engine/b3-stage.js b3gDo): {do: fx, preset | prim, on, flavor, only, scale, tint, ...}
function b3fDo(a,ctx,now) {
  try {
    const flavor=a.flavor||b3fFlavorOfHead(ctx.head),ptsOf=on=>{ const out=[]; for(const p of b3gPts(on||'target',ctx)) out.push({x:p.x+(a.dx||0),y:p.y+(a.dy||0),base:p.y+(a.dy||0),h:null,key:null}); return out; };
    let pts; const on=a.on||'target';
    if(on==='target'||on==='each_target'||on==='self'||on==='family'||on==='each_foe') { pts=[]; for(const k of (on==='self'?[ctx.src]:b3gKeysOf(on,ctx)||[])) { const s=b3fSpot(k); if(s) pts.push({x:s.x+(a.dx||0),y:s.y+(a.dy||0),base:s.base+(a.dy||0),h:s.h,key:k}); } if(!pts.length) pts=ptsOf(on); }
    else pts=ptsOf(on);
    const head=ctx.head?Object.assign({},ctx.head,{tgts:ctx.tgts||ctx.head.tgts}):null,F=b3fFlavor(flavor);
    if(!a.prim) { b3fPlay({preset:a.preset,pts,flavor,head,src:ctx.src,only:a.only,scale:a.scale,tint:a.tint,t0:now}); return; }
    const H=b3fHOf(ctx.src),k=a.scale>0?a.scale:1;
    switch(a.prim) {
      case 'aura': for(const p of pts) if(p.key) b3fAura(p.key,{t0:now,dur:a.dur,ramp:a.ramp,glow:F.glow,spark:F.spark,n:a.n,under:a.under===true,alpha:a.alpha,tint:a.tint}); break;
      case 'trail': b3fTrailOn(ctx.src,{t0:now,dur:a.dur,n:a.n}); break;
      case 'light': { b3fLight(b3fMid(pts),{t0:now,dur:a.dur,dip:a.dip==null?(F.rise?0:.2):a.dip,cell:F.glow,side:H*3.4*k,peak:F.rise?.34:.45,tint:a.tint}); for(const p of pts) b3fRim(p,{t0:now,dur:a.dur,cell:F.glow,side:H*1.6,tint:a.tint}); break; }
      case 'cam': { const p=pts[0]; b3fCam({t0:now,zoom:a.zoom,in:a.in,hold:a.hold,out:a.out,key:p&&p.key||null,x:p?p.x:288,y:p?p.y:200,reveal:a.reveal===true}); break; }
      case 'shockwave': for(const p of pts) b3fShock(p,{t0:now,dur:a.dur,n:a.n,r:H*.95*k,cell:F.ring,tint:a.tint}); break;
      case 'emitter': for(const p of pts) b3fEmitFor(p,F,a.n||10,a.dur||.7,k,H,a.tint,now); break;
      case 'hitstop': b3fHitstop(head,b3fClamp(a.frames||3,1,8),a.impact?1:0,now); break;
      case 'burst': for(const p of pts) b3fBurst(p,{t0:now,dur:a.dur,side:H*(a.h||.7)*1.7*k,sheet:F.burst,ground:F.ground,tint:a.tint,alpha:F.soft}); break;
    }
    B3F.log.push({do:'prim',t:now,prim:a.prim,n:pts.length});
  } catch(e) { b3fFault('step',e); }
}
// An unstaged hit (engine/b3-play.js b3Show, where the eight squares were pushed): the preset of the move's power in the hit's flavor, on the one hit. A monster shows it by a squash too.
// The move's own hit-stop and shake (its spec's timing, engine/b3-vfx.js) are already armed, so the automatic preset draws only: it never holds twice.
function b3fHit(b) {
  try {
    const head=typeof B3P!=='undefined'&&B3P.curBeats&&B3P.curBeats[0]&&B3P.curBeats[0].t==='act'?B3P.curBeats[0]:null,s=b3fSpot(b.tgt); if(!s) return;
    const tier=Math.min(4,b3fTierOf(b3fPowerOfHead(head)));
    b3fPlay({tier,pts:[{x:s.x,y:s.y,base:s.base,h:s.h,key:b.tgt}],flavor:b.flavor||b3fFlavorOfHead(head),head,src:head?head.src:b.tgt,noStop:true,only:tier>=3?['burst','shockwave','emitter','light']:null,t0:b3fNow()});
    if(b.tgt&&b.tgt[0]==='f'&&B3P.fa[b.tgt]&&!B3P.fa[b.tgt].stage) B3P.fa[b.tgt].stage={t0:b3fNow(),dur:.3,kind:'squash',sy:.9,sx:1.07,dy:0};
  } catch(e) { b3fFault('hit',e); }
}
// A small painted burst at a point with nothing else (a thing that lands: the stage's falling pictures).
function b3fTap(x,y,flavor) { try { const F=b3fFlavor(flavor); b3fWarm([flavor]); b3fBurst({x,y,base:y},{t0:b3fNow(),dur:.34,side:52,sheet:F.burst,ground:false}); } catch(e) { b3fFault('tap',e); } }
// The old steps, routed: what each draws now.
function b3fGlowCell(color) {   // a glow's colour picks a painted light of the same family, so no tinted copy of a sheet is made
  const m=/^#?([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i.exec(String(color||'')); if(!m) return {glow:['moon-glow',2,3],spark:['moon-glow',0,0]};
  const r=parseInt(m[1],16),g=parseInt(m[2],16),bl=parseInt(m[3],16);
  if(g>r+18&&g>bl+18) return {glow:['heal-cleanse',1,2],spark:['heal-cleanse',6,7]};
  if(bl>r+12||(Math.abs(r-g)<26&&Math.abs(g-bl)<26)) return {glow:['moon-glow',2,3],spark:['moon-glow',0,0]};
  if(r>g+70&&bl>g+30) return {glow:['racket-rings',0,0],spark:['clobber-impact',1,1]};
  return {glow:['status-badges',6,6],spark:['clobber-impact',1,1]};   // warm (gold, orange): the soft warm painted glow, with small painted stars
}
function b3fGlow(keys,a,now) { try { const C=b3fGlowCell(a.color); if(typeof vpPreload==='function') vpPreload([C.glow[0],C.spark[0]]); for(const k of keys) b3fAura(k,{t0:now,dur:a.dur||1,ramp:Math.min(.25,(a.dur||1)*.3),glow:C.glow,spark:C.spark,n:a.under===true?0:Math.min(5,Math.round(2+(a.dur||1)*2)),under:a.under===true,alpha:a.under===true?Math.min(.55,a.alpha||.3)*1.4:.5,rainbow:a.color==='rainbow'}); B3F.log.push({do:'aura',t:now,n:keys.length}); } catch(e) { b3fFault('glow',e); } }
function b3fFlash(a,pt,now) { try { const C=b3fGlowCell(a.color||'#ffffff'); if(typeof vpPreload==='function') vpPreload([C.glow[0]]); b3fLight(pt||{x:288,y:150},{t0:now,dur:Math.max(.12,(a.dur||.3)*1.3),dip:0,cell:C.glow,side:pt?(a.r||120)*2.6:900,peak:pt?.85:.55}); B3F.log.push({do:'light',t:now}); } catch(e) { b3fFault('flash',e); } }
function b3fRings(pt,a,now) { try { if(typeof vpPreload==='function') vpPreload(['racket-rings']); b3fShock({x:pt.x,y:pt.y,base:pt.y},{t0:now,dur:a.dur||1,n:Math.min(4,a.n||3),r:(a.px||190),cell:['racket-rings',5,7],upright:true,gap:.13}); } catch(e) { b3fFault('rings',e); } }
function b3fPoof(pt,a,now) { try { if(typeof vpPreload==='function') vpPreload(['porsche-light']); b3fPuff(pt,{t0:now,dur:a.dur||.7,r:a.px||46}); } catch(e) { b3fFault('poof',e); } }
function b3fRibbon(from,to,a,now) { try { const C=b3fGlowCell(a.color||'#ffe27a'); if(typeof vpPreload==='function') vpPreload([C.glow[0]]); b3fStream(from,to,{t0:now,dur:a.dur||.8,arc:a.arc==null?46:a.arc,cell:C.glow,size:22,n:4}); } catch(e) { b3fFault('ribbon',e); } }
function b3fHeart(from,to,a,now) { try { if(typeof vpPreload==='function') vpPreload(['heal-cleanse']); b3fStream(from,to,{t0:now,dur:a.dur||.7,arc:a.arc==null?40:a.arc,cell:['heal-cleanse',5,7],size:(a.h||14)*2.2,n:3}); b3fEmit({x:to.x,y:to.y},{t0:now+(a.dur||.7)*.9,n:6,life:.5,speed:46,gravity:-40,cell:['heal-cleanse',5,7],size:12}); } catch(e) { b3fFault('heart',e); } }
function b3fSprinkles(a,now) { try { const n=Math.min(60,Math.round((a.n||60)*.6)),dur=a.dur||1.4,emb=!!a.embers; if(typeof vpPreload==='function') vpPreload([emb?'clobber-impact':'gym-pyro']);
  if(emb) b3fEmit({x:a.cx==null?270:a.cx,y:a.y0==null?190:a.y0},{t0:now,n,life:1.3,over:dur,speed:26,gravity:-(a.rise==null?150:a.rise)*.9,spread:a.spread==null?90:a.spread,spreadY:14,cell:['clobber-impact',6,7],size:11,spin:3});
  else b3fEmit({x:288,y:-14},{t0:now,n,life:1.25,over:dur,speed:30,gravity:330,spread:300,cell:['gym-pyro',2,3],size:15,spin:8,cone:1.2,dir:Math.PI/2}); B3F.log.push({do:'emitter',t:now,n}); } catch(e) { b3fFault('sprinkles',e); } }
// BREAK (a monster's Composure breaks): the painted composure-break sheet bursts on it, with a light pulse and a ring on the ground.
function b3fBreak(key,now) { try { const s=b3fSpot(key); if(!s) return; if(typeof vpPreload==='function') vpPreload(['composure-break','moon-glow','shield-ward']); const p={x:s.x,y:s.y,base:s.base,h:s.h,key};
  b3fBurst(p,{t0:now,dur:.7,side:Math.max(90,s.h*1.9),sheet:'composure-break'}); b3fLight(p,{t0:now,dur:.45,dip:.18,cell:['moon-glow',1,2],side:Math.max(240,s.h*4),rim:s.h*1.6}); b3fShock(p,{t0:now+.05,dur:.55,n:2,r:Math.max(40,s.h*.8),cell:['shield-ward',0,1]}); B3F.log.push({do:'break',t:now}); } catch(e) { b3fFault('break',e); } }
// A thing in flight that has no picture of its own (an unstaged throw, a counter's answer): the flavor's painted spark with fading copies behind it.
function b3fDrawProj(e,q) { try { const F=b3fGlowCell(e.color),pos=u=>({x:e.x0+(e.x1-e.x0)*u,y:e.y0+(e.y1-e.y0)*u-Math.sin(u*Math.PI)*(e.arc||0)});
  for(let k=3;k>=0;k--) { const u=q-.07*k; if(u<0) continue; const p=pos(u); b3fCell(F.glow,p.x,p.y,26-k*4,.5,{alpha:k?.5-k*.12:1}); } } catch(x) { b3fFault('proj',x); } }

// ---- drawing: the back pass (under the units) and the front pass (over them). Called by the stage's own passes (engine/b3-stage.js b3gDrawBack, b3gDrawFront). ----
function b3fDrawBack(t) { b3fDraw(t,true); }
function b3fDrawFront(t) { b3fDraw(t,false); }
function b3fDraw(t,back) {
  if(typeof vpDraw!=='function') return;
  if(!back) { B3F.fx=B3F.fx.filter(e=>t-e.t0<e.dur+.05); B3F.auras=B3F.auras.filter(a=>t-a.t0<a.dur); }
  for(const A of B3F.auras) { try { b3fDrawAura(A,t,back); } catch(e) { A.dur=0; b3fFault('aura',e); } }
  for(const e of B3F.fx) { const el=t-e.t0; if(el<0) continue; const u=el/e.dur;
    try {
      if(e.kind==='burst') { if(back||u>=1) continue; vpDraw(gfx,e.sheet,e.x,e.ground?e.y-e.side*.22:e.y,e.side,u,{tint:e.tint,alpha:e.alpha}); }
      else if(e.kind==='shock') { if(back!==e.back) continue; for(let k=0;k<e.n;k++) { const q=(el-k*e.gap)/(e.dur-(e.n-1)*e.gap*.5); if(q<=0||q>=1) continue; const r=e.r*(.25+.95*Math.sqrt(q)); b3fCell(e.cell,e.x,e.y,r*2,q,{sy:e.sy,alpha:Math.min(1,(1-q)*1.6),tint:e.tint}); } }
      else if(e.kind==='emit') { if(back) continue; for(const p of e.ps) { const pe=el-p.d; if(pe<0||pe>p.life) continue; const q=pe/p.life; let y=e.y+p.y+p.vy*pe+.5*e.g*pe*pe; if(e.floor!=null&&y>e.floor) y=e.floor-(y-e.floor)*.25;
          b3fCell(e.cell,e.x+p.x+p.vx*pe,y,e.size*p.s,p.f,{hold:true,rot:p.rot+p.vr*pe,alpha:q>.7?Math.max(0,(1-q)/.3):Math.min(1,q*8),tint:e.tint}); } }
      else if(e.kind==='light') { if(u>=1) continue; const al=e.peak*Math.min(1,u*9)*(1-u)*(1-u);
        if(back) { if(e.rim) b3fCell(e.cell,e.rim.x,e.rim.y,e.rim.side,.5,{alpha:Math.min(1,al*1.5),tint:e.tint}); }
        else b3fCell(e.cell,e.x,e.y,e.side,.5,{alpha:al,tint:e.tint}); }
      else if(e.kind==='rim') { if(!back||u>=1) continue; b3fCell(e.cell,e.x,e.y,e.side,.5,{alpha:Math.min(1,u*9)*(1-u)*(1-u)*.9,tint:e.tint}); }
      else if(e.kind==='stream') { if(back||u>=1) continue; const pos=v=>{ const z=b3fEase(v); return {x:e.from.x+(e.to.x-e.from.x)*z,y:e.from.y+(e.to.y-e.from.y)*z-Math.sin(Math.PI*z)*e.arc}; },al=u>.85?(1-u)/.15:1;
        for(let k=e.n;k>=0;k--) { const v=u-.06*k; if(v<0) continue; const p=pos(v); b3fCell(e.cell,p.x,p.y,e.size*(1-k*.16),.5,{alpha:al*(k?.5-k*.1:1),rot:e.spin*el,tint:e.tint}); } }
      else if(e.kind==='puff') { if(back||u>=1) continue; vpDraw(gfx,'porsche-light',e.x,e.y-u*8,e.r*(1.6+1.6*Math.sqrt(u)),u,{f0:4,f1:7,alpha:Math.min(1,(1-u)*1.5)}); }
    } catch(x) { e.dur=0; b3fFault(e.kind,x); }
  }
}
function b3fDrawAura(A,t,back) {
  const s=b3fSpot(A.key); if(!s) return; const el=t-A.t0; if(el<0) return; const k=Math.min(1,el/A.ramp,(A.dur-el)/Math.min(.3,A.dur*.4)),H=s.h,pulse=.82+.18*Math.sin(el*7.5),tint=A.rainbow?null:A.tint;
  if(k<=0) return;
  if(A.under) { if(back) b3fCell(A.glow,s.x,s.base-3,Math.max(70,H*1.5),.5,{sy:.34,alpha:Math.min(1,A.alpha*k*pulse*1.3),tint}); return; }
  if(back) b3fCell(A.glow,s.x,s.y,Math.max(90,H*1.9)*(.92+.08*pulse),.5,{alpha:Math.min(1,A.alpha*1.5)*k*pulse,tint});
  for(let i=0;i<A.n;i++) { const a=el*3.6+i*6.283/A.n,front=Math.sin(a)>0; if(front===back) continue; const up=((el*.35+i/A.n)%1);
    b3fCell(A.spark,s.x+Math.cos(a)*H*.42,s.base-H*(.12+.8*up)+Math.sin(a)*H*.07,Math.max(18,H*.36),(i%2),{hold:true,rot:a,alpha:k*Math.min(1,up*5,(1-up)*3)*.95,tint}); }
}
// The kit's camera (engine/b3-play.js b3Draw asks once a frame, after the sundae camera and the punch): null, or {z, fx, fy}. Several pushes at once: the deepest wins.
function b3fCamAt(t) {
  let z=1,w=0,sx=0,sy=0; const keep=[];   // the zoom is the deepest one; the point it closes on is the mean of every push's own point, weighted by how deep each is (so nothing jumps when one overtakes another)
  const add=(zz,x,y,key)=>{ if(!(zz>1)) return; if(key) { const s=b3fSpot(key); if(s) { x=s.x; y=s.y; } } const k=zz-1; w+=k; sx+=x*k; sy+=y*k; if(zz>z) z=zz; };
  for(const c of B3F.cams) { const e=t-c.t0; if(e<0) { keep.push(c); continue; } const end=c.inn+c.hold+c.out; if(e>=end) continue; keep.push(c);
    const k=c.reveal?(e<c.hold?1:1-b3fEase((e-c.hold)/(c.inn+c.out))):e<c.inn?b3fEase(e/c.inn)*1.04:e<c.inn+c.hold?1:1-b3fEase((e-c.inn-c.hold)/c.out);
    add(1+(c.z-1)*Math.min(1.04,k),c.x,c.y,c.key); }
  B3F.cams=keep;
  const D=B3F.drift; if(D) { const e=t-D.t0; if(e>=D.rel+D.out) B3F.drift=null; else if(e>=0) add(b3fDriftZ(D,e),288,200,D.key); }   // animpace1c: the slow push-in of a move's held stretches
  return z-1<.0005||!(w>0)?null:{z,fx:b3fClamp(sx/w,0,576),fy:b3fClamp(sy/w,0,324)};
}
// A body's afterimages (engine/b3-play.js b3DrawMember calls this right before it draws the person): its own last pictures, fading, behind it. Never a new picture.
function b3fTrail(key,frame,pal,x,y,scale,t) {
  const T=B3F.trail[key]; if(!T) return;
  try {
    if(t>T.until&&!T.s.length) { delete B3F.trail[key]; return; }
    T.s=T.s.filter(q=>t-q.t<T.gap*(T.n+1));
    for(let i=0;i<T.s.length;i++) { const q=T.s[i],age=(t-q.t)/(T.gap*(T.n+1)); if(Math.abs(q.x-x)+Math.abs(q.y-y)<2&&q.f===frame) continue; drawSprite(q.f,q.pal,q.x,q.y,q.sc,{alpha:Math.max(0,.34*(1-age))}); }
    if(t<=T.until&&(!T.s.length||t-T.s[T.s.length-1].t>=T.gap)) T.s.push({f:frame,pal,x,y,sc:scale,t});
  } catch(e) { delete B3F.trail[key]; b3fFault('trail',e); }
}
// The thing a library projectile throws (engine/vfx-library.js vlProp): a painted light of the effect's colour with a soft halo, drawn on the effect's own canvas.
function b3fPropCell(g,x,y,r,rot,col) { try { const C=b3fGlowCell(col); vpDraw(g,C.glow[0],x,y,r*4.2,.5,{f0:C.glow[1],f1:C.glow[2],alpha:.45}); vpDraw(g,C.glow[0],x,y,r*2.4,.5,{f0:C.glow[1],f1:C.glow[2],rot:rot||0}); } catch(e) { b3fFault('prop',e); } }
// Justin's stud finder (data/stage2: vfx_red_stud_led_ping): a small red painted ping on the spot. It was a red dot and ring drawn in code (engine/b3-vfx.js).
function b3fStudPing(g,x,y,u,z) { try { vpDraw(g,'clobber-impact',x,y,64*z,u,{tint:'#ff3030'}); } catch(e) { b3fFault('stud',e); } }
if(typeof P1_VFX!=='undefined') { P1_VFX.vfx_red_stud_led_ping=b3fStudPing; if(typeof VP_NEEDS!=='undefined') { VP_NEEDS.vfx_red_stud_led_ping=['clobber-impact']; for(const id of ['proj_arc_single','proj_boomerang_return','proj_ally_handoff_party']) VP_NEEDS[id]=(VP_NEEDS[id]||[]).concat(['clobber-impact','moon-glow','heal-cleanse','racket-rings']); } }
