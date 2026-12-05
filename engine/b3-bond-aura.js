'use strict';
// engine/b3-bond-aura.js — Stage E part c (build v12bonds): what the 45 Super Tag Team auras need beyond the game's own mods, flags and hooks (data/b3-bond-aura.js).
// RULES FILE: no drawing, no page, no timers. Loads after engine/b3-bond-ops.js (it adds to B3_OPS); the functions are called from engine/b3-resolve.js, b3-timeline.js, b3-custom.js and b3-ops.js.
// An aura is a few ordinary statuses put on the family (or on the monsters) for 2 rounds, named `au<pair no><a for Bond I and II, c for Bond III><letter>`. A status field or flag says what is new:
//   reflectAll:X          every shield its carrier wears throws X of what it soaks back at the attacker (pair 5).
//   pierceFlavors:[..]    its carrier's moves of those flavors ignore shields and Guard Stance (pair 23).
//   extraHit:{power:X}    a Basic of its carrier hits one more time at X of its power (pair 20).
//   overheal:{share,cap,reflect}  healing past full HP becomes a shield that reflects (pair 26).
//   immune:[ids]          the statuses the other side cannot put on its carrier (pairs 31, 40).
//   onEnd:[effects]       runs on its carrier when the status runs out (pair 27: Pep).
//   aura:true             an aura status: the freeze of pair 44 does not hold it.
// Flags: matchSpd (Speed raised to the fastest ally's, `v` on the status), freezeBuffs (buffs do not count down), noPush, counterX2, ruckusHits2, noRowGuard, noCounterAct, noBuffAct, trueAim, debuffImmune, survive, blockDebuff (the game's own).
function b3AuraReflect(t) {
  let best=0; for(const id in t.st) { const r=B3_STATUS[id].reflectAll; if(r>best) best=r; }
  return best;
}
function b3AuraPierce(a,c) {
  const S=c&&c.skill; if(!a||!S||!(S.flavor||[]).length) return false;
  for(const id in a.st) { const P=B3_STATUS[id].pierceFlavors; if(P&&S.flavor.some(f=>P.includes(f))) return true; }
  return false;
}
function b3OverhealOf(u) {
  for(const id in u.st) if(B3_STATUS[id].overheal) return B3_STATUS[id].overheal;
  return null;
}
// A buff does not count down while its carrier wears a `freezeBuffs` aura (pair 44); the aura itself does.
function b3Frozen(u,id) { const S=B3_STATUS[id]; return S.kind==='buff'&&!S.aura&&b3HasFlag(u,'freezeBuffs'); }
// Pair 20: after a Basic has landed, it hits once more at part power (only the ops whose size repeats run again, like every held-back repeat).
function b3AuraExtra(F,c) {
  const a=c.actor,S=c.skill; if(!S||S.slot!=='basic'||a.side!=='party'||!c.hit.length||F.preview) return;
  const id=Object.keys(a.st).find(i=>B3_STATUS[i].extraHit); if(!id) return;
  const x=B3_STATUS[id].extraHit;
  c.beats.push({t:'passive',src:a.key,id:'bond_extra',name:'Extra Hit',g:c.g});
  b3RunEffects(F,Object.assign({},c,{scale:x.power/Math.max(1,b3HitsOf(a,S)),skill:Object.assign({},S,{hits:1,hitsBy:null}),hitNo:0}),S.effects);   // one hit of `x.power` of what each hit of the Basic was (its power is split over its hits)
}
// Pair 27: a status that has run out may leave something behind (Pep for everyone who wore the aura).
function b3AuraEnd(F,u,id,beats) {
  const E=B3_STATUS[id].onEnd; if(!E||!b3Alive(u)) return;
  b3RunEffects(F,{F,actor:u,src:null,tgt:u,carrier:u,targets:[u],hit:[],beats,g:'end',detonated:{},reacted:{},ledger:{},scale:1},E);
}
Object.assign(B3_OPS,{
  // matchSpeed: puts the status on each chosen unit with the Speed of the fastest family member as its `v` (b3Stat raises their Speed to it).
  matchSpeed(F,c,e) {
    const fast=Math.max(0,...b3Live(F,c.actor.side).map(o=>b3StatPlain(o,'spd')));
    for(const t of b3Who(F,c,e.to)) if(b3Alive(t)) b3PutStatus(F,c,t,{id:e.id,n:e.n,v:fast});
  }
});
