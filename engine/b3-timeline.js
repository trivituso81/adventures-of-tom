'use strict';
// engine/b3-timeline.js — Battle 3 timeline: the tick clock, waits, round dividers, push, pull, place and the forecast
// that the turn bar shows (architecture section 2.4). RULES FILE: no drawing, no page, no timers.
//
// Every unit holds `wait`, the ticks until its turn. The next turn belongs to the smallest wait. After acting a unit
// waits Base Recovery x 100 / Speed. A divider sits at every multiple of 100 ticks; crossing one starts a new round.

// Who goes first of two units. Ties: a unit just placed at the front, then the party before enemies, then slot order.
function b3Before(a,b) {
  const d=a.wait-b.wait;
  if(Math.abs(d)>1e-9) return d;
  return (b.pri-a.pri)||(a.side===b.side?0:(a.side==='party'?-1:1))||(a.slot-b.slot);
}
const b3TurnOrder=F=>b3LiveAll(F).filter(u=>!u.standIn).sort(b3Before);   // a Battle Lab SOLO stand-in (engine/b3-core.js) never takes a turn
// The wait a Base Recovery gives this unit right now. A Speed change while a unit is already waiting does not move it;
// it changes the next Recovery (architecture section 6).
function b3WaitFor(F,u,recovery) {
  return recovery*100/Math.max(1,b3Stat(u,'spd'))*b3Mult(u,'recovery')/(u.side==='foe'?F.mods.foeSpeed:1);
}
function b3SetWait(F,u,recovery) { if(!recovery) return; u.wait=b3WaitFor(F,u,recovery); u.pri=0; }   // Recovery 0: the act does not move the unit on the bar

// A new round: "1/round" counts reset, pushes and pulls stop halving, round-length statuses count down, hazards dry.
function b3RoundStart(F,beats) {
  F.round++;
  beats.push({t:'round',n:F.round});
  for(const u of F.units) {
    u.pushes=0; u.pulls=0; u.placed=false; u.granted=0; u.pepRound=0;
    for(const id of Object.keys(u.st)) { const s=u.st[id]; if(s.unit==='round'&&!b3Frozen(u,id)&&--s.n<=0) { b3EndStatus(F,u,id,'time'); beats.push({t:'statusEnd',tgt:u.key,id}); b3AuraEnd(F,u,id,beats); } }
  }
  // Hazards dry up after their rounds.
  // (A vessel, TNB's Grand Amphora, breaks when its rounds run out: engine/b3-custom.js b3VesselExpire.)
  for(const hz of F.hazards.slice()) if(--hz.rounds<=0) { F.hazards.splice(F.hazards.indexOf(hz),1); beats.push({t:'hazardEnd',id:hz.id,side:hz.side}); if(B3_HAZARDS[hz.id].vessel) b3VesselExpire(F,hz,beats); }
  // Stage 22 (chapter 17): a foe with two stances (the Twin Lenses) swaps at every round divider, before the round's first turn.
  for(const u of F.foes) if(b3Alive(u)&&u.D&&u.D.stances&&b3SwapStance(u)) beats.push({t:'stance',tgt:u.key,stance:u.stance,name:u.D.stances[u.stance].name,why:'round'});
  // Stage 22 (chapter 19): the Censor stamps the flavor that did the most damage to it in the round before (a tie, or no damage, stamps nothing).
  for(const u of F.foes) if(b3Alive(u)&&u.D&&u.D.redact) {
    let top=null,best=0,tie=false;
    for(const fl of Object.keys(u.dmgLog||{})) { const v=u.dmgLog[fl]; if(v>best) { top=fl; best=v; tie=false; } else if(v===best&&v>0) tie=true; }
    u.stamp=F.round>=2&&top&&!tie?top:null; u.dmgLog={};
    if(u.stamp) beats.push({t:'stamp',tgt:u.key,flavor:u.stamp,name:(B3_FLAVORS[u.stamp]&&B3_FLAVORS[u.stamp].name)||u.stamp});
  }
  b3Fire(F,'roundStart',{},beats);
  b3ScriptRound(F,beats);   // adds out of the freezer (engine/b3-script.js)
}
// Move the clock to the next turn and say whose it is. Round dividers crossed on the way are started first.
function b3Tick(F,beats) {
  const u=b3TurnOrder(F)[0]; if(!u) return null;
  const dt=Math.max(0,u.wait),to=F.clock+dt;
  while(F.round*B3_RULES.round<=to+1e-9) b3RoundStart(F,beats);
  F.clock=to;
  for(const o of F.units) if(b3Alive(o)) o.wait=Math.max(0,o.wait-dt);
  u.wait=0;
  return u;
}

// ---------- Push, pull, place (spec 2.2) ----------
// Each further push on the same unit inside one round is halved (35, then 17.5, then 8.75). Pulls halve the same way.
function b3Push(F,u,n) {
  if(!b3Alive(u)||b3HasFlag(u,'pushImmune')||b3SpeedHold(u)) return 0;
  const amt=n*Math.pow(B3_RULES.halving,u.pushes)*b3PushShare(u); u.pushes++; u.wait+=amt; if(amt>0) b3FrameMove(u); return amt;
}
function b3Pull(F,u,n) {
  if(!b3Alive(u)) return 0;
  const i0=b3TurnOrder(F).indexOf(u);
  const amt=Math.min(u.wait,n*Math.pow(B3_RULES.halving,u.pulls)); u.pulls++; u.wait-=amt; if(amt>0) b3FrameMove(u);
  // Stage 19: icons leapt past on the turn bar are counted until the unit's next turn ends (Choreographed Momentum).
  const i1=b3TurnOrder(F).indexOf(u); if(i0>=0&&i1>=0&&i1<i0) u.jumped=(u.jumped||0)+(i0-i1);
  return amt;
}
// Place a unit to act next (NeeDoh Stretch Pass). It is a pull of the whole gap, so it halves like one, and each unit can be
// moved this way once a round. A unit that reaches the front goes ahead of anyone else already waiting there.
function b3Place(F,u) {
  if(!b3Alive(u)||u.placed) return 0;
  const amt=b3Pull(F,u,u.wait); u.placed=true;
  if(u.wait<1e-9) { u.wait=0; u.pri=++F.priSeq; }
  return amt;
}

// A Flustered foe goes behind every unit due inside the next 100 ticks (spec 2.7). This ignores the halving of repeat pushes and
// is not a push: nothing blocks it. The unit whose turn is running counts with the wait its move is about to give it (`rec`).
// A foe already further back than all of them stays where it is.
function b3FlusterMove(F,t,rec) {
  let far=-1;
  for(const o of b3LiveAll(F)) {
    if(o===t) continue;
    if(o===F.acting&&!rec) continue;
    const w=o===F.acting?b3WaitFor(F,o,rec):o.wait;
    if(w<=B3_RULES.composure.flusterWindow+1e-9) far=Math.max(far,w);
  }
  if(far<t.wait-1e-9) return 0;
  const moved=far-t.wait; t.wait=far; t.pri=-1;   // pri -1: last among anyone due at the same tick
  return moved;
}

// ---------- Forecast: the next n turns ----------
// Runs the same clock forward on a copy of the waits, counting every future action as Recovery 100.
// opt.actor: the unit whose turn it is now (listed first, `now`). opt.recovery: the Base Recovery of the move it is using or
// has highlighted, so its next turn lands where that move would put it; that entry is marked `ghost` when opt.ghost is set.
// An entry with `div` is the first turn of that round: the bar draws the divider before it.
function b3Forecast(F,n,opt) {
  opt=opt||{};
  const R=B3_RULES.round,L=b3LiveAll(F).filter(u=>!u.standIn).map(u=>({u,w:u.wait,pri:u.pri,side:u.side,slot:u.slot})),out=[];
  const cmp=(a,b)=>b3Before({wait:a.w,pri:a.pri,side:a.side,slot:a.slot},{wait:b.w,pri:b.pri,side:b.side,slot:b.slot});
  const rnd=t=>Math.floor((t+1e-9)/R);
  let t=F.clock,ghost=false;
  const A=opt.actor&&L.find(e=>e.u===opt.actor);
  if(A) { out.push({u:A.u,now:true,at:t,div:0,ghost:false}); A.w=b3WaitFor(F,A.u,opt.recovery||B3_RULES.forecast); A.pri=0; ghost=!!opt.ghost; }
  while(out.length<n&&L.length) {
    L.sort(cmp);
    const e=L[0],dt=Math.max(0,e.w),t2=t+dt;
    out.push({u:e.u,now:false,at:t2,div:rnd(t2)>rnd(t)?rnd(t2)+1:0,ghost:ghost&&e===A});
    if(e===A) ghost=false;
    for(const o of L) o.w-=dt;
    e.w=b3WaitFor(F,e.u,B3_RULES.forecast); e.pri=0; t=t2;
  }
  return out;
}
// The forecast as plain rows for a beat, so the screen can show the bar as it stood at that moment.
function b3BarSnap(F,actor,recovery) { return b3Forecast(F,9,{actor,recovery}).map(e=>({k:e.u.key,now:e.now,div:e.div})); }
