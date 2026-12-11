'use strict';
// engine/b3-ops.js — Battle 3 ops: the fixed list of small effects the engine knows how to do (architecture section 2.3).
// A move's `effects` list in data is made of these, so most moves need no code. RULES FILE: no drawing, no page, no timers.
// B3_OP_LIST is the whole design; B3_OPS holds the ones built so far. An op in the list with no function throws
// "not built yet", so the simulator names any kit line that is ahead of the engine.
const B3_OP_LIST=['damage','heal','shield','status','prime','cleanse','strip','steal','invert','push','pull','swapBar','place','pep','ruckus',
  'composure','revive','counter','ward','intercept','mark','hazard','grant','aggro','taunt','pullForward','interrupt','detonateAll','splash',
  'crack','later','summon','row','foresee','vitrify','double','rebalance','tick','upgrade','treasure','goldBall','refresh','prybar','eat','hpLoss','extend','swapGap','replay','tradeRows','bounce','stance','passDebuff','unmark','lock','breakShields','pullBehind','bondSplash','matchSpeed'];
// c is the action in progress: {F, actor, src, skill, rec, targets (chosen), hit (units a damage op landed on), beats, g (which
// part of the move the beats belong to), detonated, tgt (set while a Detonation's, a hook's or a hazard's effects run), partDmg,
// tags (the act's tags), outExtra ({kind: amount} damage modifiers for this action only), stripped and cleansed (counts so far),
// inter (who took a hit for whom), lost and soak (HP lost and shield soaked per target this action),
// ledger (Composure this action has shaved per foe, paid at its end: engine/b3-resolve.js b3PayLedger), pipCap (4 for a Full Super Tag Team)}.
// Also kept on c: landed (hits landed so far), hitNo (which hit of the move is landing), detPrime (the Prime this action set off
// per target), reacted (what has already answered this action: "once per action"), spend (counters a bonus cashed in), relay and
// scale (engine/b3-custom.js). Every event an op fires carries c, so a listener can be limited to once per action.
// Who an effect lands on.
function b3Who(F,c,to) {
  if(to==='self') return [c.actor];
  // Stage E: carrier: the unit that holds the status or passive whose listener is running (c.carrier).  bondPair: the two members of the Combo that was just spent (Partner A first).
  // unit:<id>: the family member with that id, if they are up (a pair's rider names its partners: unit:grace).  bondA and bondB: the Set-Up and the Strike partner.
  if(to==='carrier') return c.carrier&&b3Alive(c.carrier)?[c.carrier]:[];
  if(to==='bondPair'||to==='bondA'||to==='bondB') { const K=c.combo?[c.combo.A.key,c.combo.B.key]:(F.bondPair&&F.bondPair.keys); if(!K) return []; const U=K.map(k=>b3Unit(F,k)).filter(b3Alive); return to==='bondPair'?U:U.slice(to==='bondA'?0:1,to==='bondA'?1:2); }
  if(typeof to==='string'&&to.startsWith('unit:')) return F.party.filter(o=>o.id===to.slice(5)&&b3Alive(o));
  if(to==='attacker') return c.src?[c.src]:[];
  if(to==='adjacent') return c.tgt?b3Adjacent(F,c.tgt):[];
  if(to==='allies') return b3Live(F,c.actor.side);
  if(to==='foes') return b3Live(F,b3Other(c.actor.side));
  // Whoever on the actor's side has the smallest share of their HP left, the actor included (the first in line on a tie).
  if(to==='lowestAlly') return b3Live(F,c.actor.side).sort((x,y)=>x.hp/x.maxHp-y.hp/y.maxHp||x.slot-y.slot).slice(0,1);
  // The family member with the least Pep (the first in line on a tie): a Pep Bone from Sandbox Clue Digger.
  if(to==='lowestPepAlly') return b3Live(F,c.actor.side).filter(o=>o.pep!=null).sort((x,y)=>x.pep-y.pep||x.slot-y.slot).slice(0,1);
  if(to==='lowestPepOther') return b3Live(F,c.actor.side).filter(o=>o.pep!=null).sort((x,y)=>x.pep-y.pep||(x===c.actor)-(y===c.actor)||x.slot-y.slot).slice(0,1);   // bbu2 (Tom 12-10 22:12): the least Pep, and on a tie anyone but the mover; the mover only when she has strictly less than every other living member
  // One monster picked by the fight's own dice (a Squeaky Toy).
  if(to==='randomFoe') { const L=b3Live(F,b3Other(c.actor.side)); return L.length?[L[Math.floor(b3Rand(F)*L.length)]]:[]; }
  // The next unit of the actor's own side due on the turn bar, not counting the actor.
  if(to==='nextAlly') { const n=b3TurnOrder(F).filter(o=>o.side===c.actor.side&&o!==c.actor).slice(0,1); return n.length?n:[c.actor]; }   // rosepace1: alone in the Battle Lab (no one else on the turn bar) the buff is Rose's own
  // Whoever is due next on the turn bar, but only if that is someone else on the actor's side (Sensory Satisfying).
  if(to==='nextIfAlly') { const n=b3TurnOrder(F)[0]; return n&&n!==c.actor&&n.side===c.actor.side?[n]:[]; }
  // The slowest other family member (the lowest Speed, the first in line on a tie): TAP-Card Transfer.
  if(to==='slowestAlly') return b3Live(F,c.actor.side).filter(o=>o!==c.actor).sort((x,y)=>b3Stat(x,'spd')-b3Stat(y,'spd')||x.slot-y.slot).slice(0,1);
  // Stage 10. The monster a move or a listener is about: c.tgt (a hook), else the first one chosen.
  // otherFoes: every other monster.  otherFoesLive: the ones that are Wired or Drenched.  targetNeighbor: the one standing next to it (the lower slot when there are two).
  // linked: the other monster that wears the same Copper Banner.  randomAlly: one family member picked by the fight's own dice, the actor included.
  if(to==='otherFoes'||to==='otherFoesLive') { const p=c.tgt||c.targets[0]; return b3Live(F,b3Other(c.actor.side)).filter(o=>o!==p&&(to==='otherFoes'||o.st.wired||o.st.drenched)); }
  // v12kitsc. targetNeighbors: every monster standing next to the first one chosen (Crushed-Flake Finger Flick spreads Toasty to them).
  if(to==='targetNeighbors') { const p=c.tgt||c.targets[0]; return p?b3Adjacent(F,p):[]; }
  if(to==='targetNeighbor') { const p=c.tgt||c.targets[0]; return p?b3Adjacent(F,p).sort((x,y)=>x.slot-y.slot).slice(0,1):[]; }
  if(to==='linked') return b3Live(F,b3Other(c.actor.side)).filter(o=>o!==c.tgt&&o.st.copper_link);
  // Stage 19. lowestPepAlly: the family member (the actor included) with the least Pep, the first in line on a tie (Wine O'Clock).  lowestHpAlly: the lowest share of HP.
  if(to==='lowestPepAlly') return b3Live(F,c.actor.side).filter(o=>o.pep!=null).sort((x,y)=>x.pep-y.pep||x.slot-y.slot).slice(0,1);
  if(to==='lowestPepOther') return b3Live(F,c.actor.side).filter(o=>o.pep!=null).sort((x,y)=>x.pep-y.pep||(x===c.actor)-(y===c.actor)||x.slot-y.slot).slice(0,1);   // bbu2 (Tom 12-10 22:12): the least Pep, and on a tie anyone but the mover; the mover only when she has strictly less than every other living member
  if(to==='lowestHpAlly') return b3Live(F,c.actor.side).sort((x,y)=>x.hp/x.maxHp-y.hp/y.maxHp||x.slot-y.slot).slice(0,1);
  // Stage 19. bossTargets: only the Bosses among the monsters this act reached (Mega Whoopee-Cushion Trap).
  if(to==='bossTargets') return (c.didDamage?c.hit:c.targets).filter(t=>b3Alive(t)&&t.D&&t.D.role==='boss');
  if(to==='nonBossTargets') return (c.didDamage?c.hit:c.targets).filter(t=>b3Alive(t)&&!(t.D&&t.D.role==='boss'));   // whoopee1: the others (each monster wears ONE Whoopee status)
  if(to==='randomAlly') { const L=b3Live(F,c.actor.side); return L.length?[L[Math.floor(b3Rand(F)*L.length)]]:[]; }
  // Stage 11. otherAllies: every other monster on the actor's side.  randomOtherAlly: one of them picked by the fight's own dice
  // (Scene One, Marker! pulls one other monster forward).
  if(to==='otherAllies') return b3Live(F,c.actor.side).filter(o=>o!==c.actor);
  // Stage 22 (chapter 13). allyBoss: the Boss on the actor's own side other than the actor (the Wired Relay Hushling's feedback lands on the Drill Worm only).
  if(to==='allyBoss') return b3Live(F,c.actor.side).filter(o=>o!==c.actor&&o.D&&o.D.role==='boss');
  if(to==='randomOtherAlly') { const L=b3Live(F,c.actor.side).filter(o=>o!==c.actor); return L.length?[L[Math.floor(b3Rand(F)*L.length)]]:[]; }
  // Stage 12. randomFrontAlly: one monster standing in Front, picked by the fight's own dice, the actor included (Code Red!).
  // unshielded: every family member with no shield on (THE END pushes only those).
  if(to==='randomFrontAlly') { const L=b3Live(F,c.actor.side).filter(o=>b3EffRow(F,o)==='front'); return L.length?[L[Math.floor(b3Rand(F)*L.length)]]:[]; }
  if(to==='unshielded') return b3Live(F,b3Other(c.actor.side)).filter(o=>!b3ShieldTotal(o));
  // Stage 13. frontAllies: every monster standing in Front, the actor included (Members Only).
  // firstTarget: only the first ally the act reached (Fifty-Two Pickup puts its Pep drain and Fatigue on the first one it hits).
  if(to==='frontAllies') return b3Live(F,c.actor.side).filter(o=>b3EffRow(F,o)==='front');
  // lowestOtherAlly: the hurt ally with the lowest share of HP that is not the actor (Cone Head's Scoop Pass).
  if(to==='lowestOtherAlly') return b3Live(F,c.actor.side).filter(o=>o!==c.actor).sort((x,y)=>x.hp/x.maxHp-y.hp/y.maxHp||x.slot-y.slot).slice(0,1);
  if(to==='firstTarget') { const t=c.targets[0]; return t&&b3Alive(t)?[t]:[]; }
  // v12kitsb. backFoe: one monster standing in the Back row (the lowest slot), wherever the act was aimed (Gate-Podium Mic Change calls it to the front).
  if(to==='backFoe') return b3Live(F,b3Other(c.actor.side)).filter(o=>b3EffRow(F,o)==='back').sort((x,y)=>x.slot-y.slot).slice(0,1);
  // v12overpep: who the Overpep rows name. frontFoes: the monsters standing in Front. attackerNeighbors: the monsters beside the one that acted (a hook's c.src).
  // actorNeighbor(s): the family member beside the actor (the lower slot), or all of them. nextAllies2: the two other family members due next on the turn bar.
  // targetRow: the monsters in the same row as the first one chosen (it included); targetRowOthers: the rest of that row. backHexers: Back-row Hexers among the monsters reached.
  // alliesBelowHalf: family members under half HP. foesWith:<id>: monsters wearing that status. targetsWith:<id>: those the act reached that wear it. targetsBuffed: those reached that carry a buff.
  if(to==='frontFoes') return b3Live(F,b3Other(c.actor.side)).filter(o=>b3EffRow(F,o)==='front');
  if(to==='attackerNeighbors') return c.src?b3Adjacent(F,c.src):[];
  if(to==='actorNeighbors') return b3Adjacent(F,c.actor);
  if(to==='actorNeighbor') return b3Adjacent(F,c.actor).sort((x,y)=>x.slot-y.slot).slice(0,1);
  if(to==='nextAllies2') { const n=b3TurnOrder(F).filter(o=>o.side===c.actor.side&&o!==c.actor).slice(0,2); return n.length?n:[c.actor]; }
  if(to==='targetRow'||to==='targetRowOthers') { const p=c.tgt||c.targets[0]; if(!p) return []; const r=b3EffRow(F,p); return b3Live(F,p.side).filter(o=>b3EffRow(F,o)===r&&(to==='targetRow'||o!==p)); }
  if(to==='backHexers') return (c.didDamage?c.hit:c.targets).filter(t=>b3Alive(t)&&t.D&&t.D.role==='hexer'&&b3EffRow(F,t)==='back');
  if(to==='alliesBelowHalf') return b3Live(F,c.actor.side).filter(o=>o.hp<o.maxHp*.5);
  if(typeof to==='string'&&to.startsWith('foesWith:')) { const id=to.slice(9); return b3Live(F,b3Other(c.actor.side)).filter(o=>o.st[id]); }
  if(typeof to==='string'&&to.startsWith('targetsWith:')) { const id=to.slice(12); return (c.didDamage?c.hit:c.targets).filter(t=>b3Alive(t)&&t.st[id]); }
  if(to==='targetsBuffed') return (c.didDamage?c.hit:c.targets).filter(t=>b3Alive(t)&&Object.keys(t.st).some(id=>B3_STATUS[id].kind==='buff'));
  if(to==='target'||to==null) return c.tgt?[c.tgt]:(c.didDamage?c.hit.slice():c.targets.slice());
  { const bw=b3BondWho(F,c,to); if(bw) return bw; }   // v12bondsb: the selectors the Tag Team riders added (engine/b3-bond-ops.js)
  { const fw=b3ForkWho(F,c,to); if(fw) return fw; }   // v12ledger: the selectors the fork paths added (engine/b3-fork.js)
  throw new Error('Battle 3 effect target not built yet: '+to);
}
// A hit is soaked when a shield took all of it and no HP was lost. The status that rides on an enemy's hit then does not land (bestiary 1.1).
const b3Soaked=(c,t)=>!!(c.soak&&c.soak[t.key]>0&&!(c.lost&&c.lost[t.key]>0));
function b3PutStatus(F,c,t,e) {
  const S=B3_STATUS[e.id];
  // Warm Beats Cold: some units cannot be given some statuses at all.
  if(t.immune&&t.immune.includes(e.id)) { c.beats.push({t:'immune',tgt:t.key,id:e.id,g:c.g}); return; }
  // v12bondsc: a status with an `immune` list (a Super Tag Team's aura: Slow, Fatigue) turns those statuses away when the other side sends them.
  if(c.actor.side!==t.side&&Object.keys(t.st).some(i=>(B3_STATUS[i].immune||[]).includes(e.id))) { c.beats.push({t:'immune',tgt:t.key,id:e.id,g:c.g}); return; }
  // v12bondsc: a monster with the `noBuffAct` flag (pair 45's aura) cannot put a buff on anyone.
  if(S.kind==='buff'&&c.actor.side==='foe'&&b3HasFlag(c.actor,'noBuffAct')) { c.beats.push({t:'immune',tgt:t.key,id:e.id,g:c.g}); return; }
  // v12pins, Priority Tag: in its first rounds a monster cannot give its wearer Fatigue (engine/b3-custom.js b3PinGuard).
  if(e.id==='fatigue'&&c.actor.side!==t.side&&b3PinGuard(F,t)) { c.beats.push({t:'immune',tgt:t.key,id:e.id,g:c.g}); return; }
  // Privacy Screen (v12ledger, a Suite Door Slide fork): a family member with the `noRiders` flag is not given a status by an attack from the other side.
  if((S.kind==='debuff'||S.kind==='mark')&&c.actor.side!==t.side&&b3HasFlag(t,'noRiders')) { c.beats.push({t:'immune',tgt:t.key,id:e.id,g:c.g}); return; }
  // Inside Voice (`debuffImmune`): nothing bad from the other side lands while it lasts.
  if((S.kind==='debuff'||S.kind==='mark')&&c.actor.side!==t.side&&b3HasFlag(t,'debuffImmune')) { c.beats.push({t:'immune',tgt:t.key,id:e.id,g:c.g}); return; }
  // A Stun on a Boss is a push instead of a lost turn (spec 2.8).
  if(S.flags.includes('skipTurn')&&t.D&&t.D.role==='boss') { B3_OPS.push(F,Object.assign({},c,{tgt:t}),{n:B3_RULES.stunBossTicks,to:'target'}); return; }
  // Fresh Ride: a family member who wears it is not given the next debuff the other side aims at them; the lock is used up.
  if(S.kind==='debuff'&&c.actor.side!==t.side) { const fr=Object.keys(t.st).find(i=>B3_STATUS[i].flags.includes('blockDebuff'));
    if(fr) { b3EndStatus(F,t,fr,'used'); c.beats.push({t:'soak',tgt:t.key,id:e.id,g:c.g},{t:'statusEnd',tgt:t.key,id:fr,g:c.g}); return; } }
  // Wax-Seal Ward (`bounceDebuff`, chapter 19): the debuff does not land; the seal is used up and the same debuff goes back on whoever sent it.
  if(S.kind==='debuff'&&c.actor.side!==t.side) { const wx=Object.keys(t.st).find(i=>B3_STATUS[i].flags.includes('bounceDebuff'));
    if(wx) { b3EndStatus(F,t,wx,'used'); c.beats.push({t:'soak',tgt:t.key,id:e.id,g:c.g},{t:'statusEnd',tgt:t.key,id:wx,g:c.g});
      if(b3Alive(c.actor)) b3PutStatus(F,Object.assign({},c,{actor:t}),c.actor,Object.assign({},e,{bounced:true})); return; } }
  // Quiet Corner (v12ledger, a Four-Tab Binder fork): a monster with the `noBuff` flag cannot put a buff on itself.
  if(S.kind==='buff'&&c.actor===t&&b3HasFlag(t,'noBuff')) { c.beats.push({t:'immune',tgt:t.key,id:e.id,g:c.g}); return; }
  // Pace-Partner Run: the status carries Amy's Speed as it is right now (b3Stat in engine/b3-core.js reads it).
  b3AddStatus(F,t,e.id,{src:c.actor,n:e.n,v:S.flags.includes('paceRun')?b3Stat(c.actor,'spd'):e.v}); c.beats.push({t:'status',tgt:t.key,id:e.id,g:c.g});
  // Pizza King (v12kitsc): a debuff a Racket move puts on a monster is remembered as `racket` (b3TgtWeak in engine/b3-core.js reads it).
  if((S.kind==='debuff'||S.kind==='mark')&&c.actor.side!==t.side&&t.st[e.id]&&c.skill&&(c.skill.flavor||[]).includes('racket')) t.st[e.id].racket=true;
  // TAP-Card Transfer: a buff TNB puts on lasts longer.
  const tc=c.actor.custom&&c.actor.custom.tapCard; if(tc&&S.kind==='buff'&&t.side===c.actor.side&&S.dur.unit==='turn') t.st[e.id].n+=tc.extend;
  b3Fire(F,S.kind==='prime'?'primeApplied':'statusApplied',{src:c.actor,tgt:t,id:e.id,g:c.g,c},c.beats);
  // "Investigative Scoop" (Olivia, stage 19, `custom:'scoop'`): the first debuff she puts on a Boss lasts 1 turn longer and cannot be cleansed.
  if(c.actor.custom&&c.actor.custom.scoop&&S.kind==='debuff'&&t.D&&t.D.role==='boss'&&!t.scooped&&t.st[e.id]) { t.scooped=true; t.st[e.id].noCleanse=true; t.st[e.id].n+=1; }
  // "Allowed on the Couch" (Nara, stage 19, `custom:'couch'`): a buff put on her alone by a single-target act is copied for half its turns onto the family member with the lowest share of HP.
  if(t.custom&&t.custom.couch&&S.kind==='buff'&&!e.mirror&&(!c.targets||c.targets.length<=1)&&t.st[e.id]) {
    const o=b3Live(F,t.side).filter(x=>x!==t).sort((x,y)=>x.hp/x.maxHp-y.hp/y.maxHp||x.slot-y.slot)[0];
    if(o) b3PutStatus(F,c,o,Object.assign({},e,{mirror:true,n:Math.max(1,Math.ceil(t.st[e.id].n/2))})); }
}
const B3_OPS={
  damage(F,c,e) { b3DamageOp(F,c,e); },
  status(F,c,e) {
    const rides=c.actor.side==='foe'&&c.didDamage&&!c.tgt&&(e.to==='target'||e.to==null);
    for(const t of b3Who(F,c,e.to)) { if(!b3Alive(t)) continue;
      if(rides&&b3Soaked(c,t)) { c.beats.push({t:'soak',tgt:t.key,id:e.id,g:c.g}); continue; }
      // Stage 19: `oneOf:[ids]` puts on one of those statuses, chosen by the fight's own dice (Full-House Sunday Dinner's random boost).
      b3PutStatus(F,c,t,e.oneOf?Object.assign({},e,{id:e.oneOf[Math.floor(b3Rand(F)*e.oneOf.length)]}):e); }
  },
  prime(F,c,e) { B3_OPS.status(F,c,e); },
  // intercept: the status goes on each chosen ally (never on the actor); its data row says how much weaker the actor takes the hit.
  intercept(F,c,e) { for(const t of b3Who(F,c,e.to)) if(b3Alive(t)&&t!==c.actor) b3PutStatus(F,c,t,e); },
  // strip: kind 'stance' drops every stance; kind 'buff' removes n buffs, the heaviest first, or all of them with all:true.
  // kind 'hazard' clears what the other side laid on the actor's own floor (it needs no target).
  // The number removed is kept in c.stripped for a damage bonus that counts it.
  strip(F,c,e) {
    if(e.kind==='hazard') {
      // (Only what the other side laid: a vessel of the family's own, TNB's Grand Amphora, stays.)
      for(const hz of F.hazards.filter(h=>{ const o=b3Unit(F,h.src); return h.side===c.actor.side&&(!o||o.side!==c.actor.side); }).slice(0,e.hazards||99)) { F.hazards.splice(F.hazards.indexOf(hz),1); c.stripped=(c.stripped||0)+1;
        c.beats.push({t:'hazardEnd',id:hz.id,side:hz.side,why:'strip',g:c.g}); b3Fire(F,'buffStripped',{src:c.actor,tgt:null,id:hz.id,hazard:true,g:c.g,c},c.beats); }
      return;
    }
    // kind 'shieldOrBuff' (The Draft's Pilot-Light Gust): takes the biggest shield the target has; with no shield, one buff.
    if(e.kind==='shieldOrBuff') {
      for(const t of b3Who(F,c,e.to)) {
        if(t.shields.length) { const sh=t.shields.slice().sort((a,b)=>b.amt-a.amt)[0]; t.shields.splice(t.shields.indexOf(sh),1); c.stripped=(c.stripped||0)+1;
          c.beats.push({t:'shieldEnd',tgt:t.key,sh:b3ShieldTotal(t),why:'strip',g:c.g}); b3Fire(F,'shieldEnded',{src:t,tgt:t,by:sh.src,g:c.g},c.beats); }
        else B3_OPS.strip(F,Object.assign({},c,{tgt:t}),{kind:'buff',to:'target'}); }
      return;
    }
    for(const t of b3Who(F,c,e.to)) {
      // `stat:[..]` takes only buffs that change one of those stats (Eyes On Me Clap: Speed or Evasion).
      let ids=Object.keys(t.st).filter(id=>B3_STATUS[id].kind===e.kind&&(!e.stat||B3_STATUS[id].mods.some(m=>e.stat.includes(m.stat)))).sort((a,b)=>B3_STATUS[b].weight-B3_STATUS[a].weight);
      if(e.kind!=='stance'&&!e.all) ids=ids.slice(0,e.n||1);
      c.stripped=(c.stripped||0)+ids.length;
      for(const id of ids) { b3EndStatus(F,t,id,'strip'); c.beats.push({t:'statusEnd',tgt:t.key,id,why:'strip',g:c.g}); b3Fire(F,'buffStripped',{src:c.actor,tgt:t,id,g:c.g,c},c.beats); }
    }
  },
  // cleanse: takes debuffs, Primes and marks off (or only `ids`, or only a `group` such as 'mental'); n = at most that many, heaviest first.
  cleanse(F,c,e) {
    for(const t of b3Who(F,c,e.to)) { if(!b3Alive(t)) continue;
      // `minor:true` takes only a light debuff (a status weight of 4 or less: Slow, Fatigue, an accuracy drop), lightest first (Baby-Wipe Swipe).
      let ids=Object.keys(t.st).filter(id=>{ const S=B3_STATUS[id]; if(t.st[id].noCleanse||S.flags.includes('noCleanse')) return false; return e.ids?e.ids.includes(id):e.group?S.group===e.group:e.minor?S.kind==='debuff'&&S.weight<=4:['debuff','prime','mark'].includes(S.kind); })
        .sort((a,b)=>e.minor?B3_STATUS[a].weight-B3_STATUS[b].weight:B3_STATUS[b].weight-B3_STATUS[a].weight);
      if(e.n) ids=ids.slice(0,e.n);
      c.cleansed=(c.cleansed||0)+ids.length;
      for(const id of ids) { b3EndStatus(F,t,id,'cleanse'); c.beats.push({t:'statusEnd',tgt:t.key,id,why:'cleanse',g:c.g}); }
      if(ids.length) b3Fire(F,'cleansed',{src:c.actor,tgt:t,g:c.g,c},c.beats); }
  },
  // heal: pct is a share of the target's Max HP (a number, or a name from B3_RULES.heal). Heals and shields grow with the giver's healGiven.
  heal(F,c,e) {
    let pct=typeof e.pct==='number'?e.pct:B3_RULES.heal[e.pct]; if(e.share) pct*=e.share;   // v12ledger: `share` makes a heal a part of its tier (Double Chart bounces half)
    // `perCounter` adds `add` for every point the actor has built of a Portable Counter; spend:true empties it when the action ends (Diaper-Bag Snack Drop).
    if(e.perCounter) { const n=e.perCounter.fixed!=null?e.perCounter.fixed:(c.actor.counters[e.perCounter.counter]||0); pct+=e.perCounter.add*n; if(e.perCounter.spend&&n&&e.perCounter.fixed==null) (c.spend=c.spend||{})[c.actor.key+':'+e.perCounter.counter]=e.perCounter.keep||true; }   // v12ledger: `keep` stacks stay after the spend (Bottomless Tote)
    // Forty Years a Nurse (a one-off of the Trait row, `custom:'cleanBill'`): a share of the healing that goes past full HP becomes a shield.
    const cb=e.cleanBill?{share:1,cap:.25}:c.actor.custom&&c.actor.custom.cleanBill;   // v12overpep: Cherry-Cup's Overpep turns all the overheal into a shield, up to 25% Max HP
    for(const t of b3Who(F,c,e.to)) { const want=e.flat!=null?Math.round(e.flat*(c.scale||1)):Math.round(t.maxHp*pct*b3Mult(c.actor,'healGiven',{F,c,a:c.actor,t,tgt:t,skill:c.skill})*b3Sc(c,F)),alive=b3Alive(t),got=b3Heal(F,t,want);   // battlecmd1: `flat` heals that many HP (a bag item), no giver bonus
      if(got) { c.beats.push({t:'heal',tgt:t.key,n:got,hp:t.hp,g:c.g}); b3Fire(F,'healed',{src:c.actor,tgt:t,n:got,g:c.g,c},c.beats); }
      const cbt=cb||b3OverhealOf(t);   // v12bondsc: pair 26's aura turns every overheal on its carrier into a shield
      if(cbt&&alive&&want>got) { const sh=b3AddShield(F,t,Math.min((want-got)*cbt.share,t.maxHp*cbt.cap),{src:c.actor,reflect:cbt.reflect});
        if(sh) c.beats.push({t:'shield',tgt:t.key,n:sh,sh:b3ShieldTotal(t),g:c.g}); } }
  },
  shield(F,c,e) {
    // Stage 19: `perCounter:{counter,add}` makes the shield bigger for each point of that Counter on the actor (Five-Hundred-Degree Boule: +10% per Oven Temp).
    const pc=e.perCounter?(c.actor.counters[e.perCounter.counter]||0)*e.perCounter.add:0;
    for(const t of b3Who(F,c,e.to)) { const got=b3AddShield(F,t,t.maxHp*(e.pct+pc)*b3Mult(c.actor,'healGiven')*b3Sc(c,F),{src:c.actor,n:e.turns,clay:e.clay,reflect:e.reflect});
      c.beats.push({t:'shield',tgt:t.key,n:got,sh:b3ShieldTotal(t),g:c.g}); }
  },
  revive(F,c,e) {
    for(const t of b3Who(F,c,e.to)) { if(!b3Revive(F,t,e.hp)) continue;
      c.revived=(c.revived||0)+1;
      c.beats.push({t:'revive',src:c.actor.key,tgt:t.key,hp:t.hp,pep:t.pep,bar:b3BarSnap(F,F.acting,c.rec),g:c.g}); b3Fire(F,'revive',{src:c.actor,tgt:t,g:c.g,c},c.beats); }
  },
  // Stage 19. extend: a status the target already wears lasts n turns longer (Starter Splash on an ally, Investigative Scoop on a boss).
  extend(F,c,e) {
    for(const t of b3Who(F,c,e.to)) for(const id of Object.keys(t.st)) { const S=B3_STATUS[id]; if(e.kind&&S.kind!==e.kind) continue; if(e.ids&&!e.ids.includes(id)) continue; if(S.dur.unit==='permanent') continue; t.st[id].n+=e.n; c.beats.push({t:'extend',tgt:t.key,id,n:e.n,g:c.g}); } },
  // swapBar: the actor and the target trade places on the turn bar (Backstage Pass, Fire Drill Shuffle).
  swapBar(F,c,e) {
    const a=c.actor; for(const t of b3Who(F,c,e.to||'target')) { if(t===a||!b3Alive(t)) continue; const w=a.wait; a.wait=t.wait; t.wait=w;
      c.beats.push({t:'swap',src:a.key,tgt:t.key,bar:b3BarSnap(F,F.acting,c.rec),g:c.g}); b3Fire(F,'barMoved',{src:a,tgt:t,n:0,g:c.g,c},c.beats); } },
  // invert (stage 19, \"Is This Real?\" Fact-Check): the heaviest buff on a monster (n of them) turns into the matching debuff: the same turns, every number against it.
  // The debuff's row is made the first time it is needed (b3InvertRow in engine/b3-core.js).
  invert(F,c,e) {
    for(const t of b3Who(F,c,e.to)) { if(!b3Alive(t)) continue;
      const ids=Object.keys(t.st).filter(id=>B3_STATUS[id].kind==='buff'&&!B3_STATUS[id].noSteal&&!B3_STATUS[id].inverted).sort((a,b)=>B3_STATUS[b].weight-B3_STATUS[a].weight).slice(0,e.n||1);
      for(const id of ids) { const n=t.st[id].n; b3EndStatus(F,t,id,'strip'); c.stripped=(c.stripped||0)+1; c.beats.push({t:'statusEnd',tgt:t.key,id,why:'strip',g:c.g});
        const rid=b3InvertRow(id); b3AddStatus(F,t,rid,{src:c.actor,n}); c.beats.push({t:'status',tgt:t.key,id:rid,g:c.g});
        b3Fire(F,'buffStripped',{src:c.actor,tgt:t,id,g:c.g,c},c.beats); } } },
  // swapGap: the actor trades places with the monster due to act next: it is pushed back, and the actor is pulled up, by the gap between them
  // (`max` ticks at most). Jazz-Hands Cartwheel.
  swapGap(F,c,e) {
    const a=c.actor,nx=b3TurnOrder(F).find(o=>o.side!==a.side&&b3Alive(o)); if(!nx) return;
    const amt=Math.min(e.max,Math.max(0,nx.wait)); if(amt<=0) return;
    B3_OPS.push(F,Object.assign({},c,{tgt:nx}),{n:amt,to:'target'});
    B3_OPS.pull(F,c,{n:amt,next:true,to:'self'}); c.swapped=nx; },   // v12ledger: the monster it traded with (the fork paths read it)
  // replay: the monster's last hit on the family is dealt again, in part, to its own side (Stubbed-Toe Halftime Roar).
  replay(F,c,e) {
    const L=F.lastAllyHit; if(!L) return; const src=b3Unit(F,L.src); if(!src||!b3Alive(src)) return;
    const dmg=Math.max(1,Math.round(L.dmg*e.share*(c.scale||1)));
    b3Hurt(F,c,src,dmg,{src:c.actor.key,flavor:L.flavor||undefined,splash:true}); F.lastAllyHit=null; },
  push(F,c,e) {
    for(const t of b3Who(F,c,e.to)) {
      // v12kits: a status with the `blockPush` flag (Color-Coded Calendar Block) turns away the next push the other side aims at its carrier, and is used up.
      if(t.side!==c.actor.side) { const bp=Object.keys(t.st).find(i=>B3_STATUS[i].flags.includes('blockPush'));
        if(bp&&b3Alive(t)) { b3EndStatus(F,t,bp,'used'); c.beats.push({t:'immune',tgt:t.key,id:'push',g:c.g},{t:'statusEnd',tgt:t.key,id:bp,g:c.g}); continue; } }
      if(t.side!==c.actor.side&&b3Alive(t)&&b3HasFlag(t,'noPush')) { c.beats.push({t:'immune',tgt:t.key,id:'push',g:c.g}); continue; }   // v12bondsc: a Super Tag Team's pushback immunity (pairs 10, 31)
      const w0=t.wait,amt=b3Push(F,t,e.n); if(!amt) continue;
      // `crossed`: the push carried the unit past a round divider on the turn bar (Home-Field Advantage).
      const R=B3_RULES.round,crossed=Math.floor((F.clock+t.wait)/R+1e-9)>Math.floor((F.clock+w0)/R+1e-9);
      c.beats.push({t:'push',tgt:t.key,n:amt,bar:b3BarSnap(F,F.acting,c.rec),g:c.g}); b3Fire(F,'barMoved',{src:c.actor,tgt:t,n:amt,crossed,g:c.g,c},c.beats); }
  },
  pull(F,c,e) {
    for(const t of b3Who(F,c,e.to)) {
      // `next:true` on the unit whose turn this is: it takes `n` ticks off the wait this very turn sets (b3EndTurn), since it has no wait yet.
      if(e.next&&F.acting===t) { t.nextPull=(t.nextPull||0)+e.n; continue; }
      const amt=b3Pull(F,t,e.n); if(!amt) continue;
      c.beats.push({t:'pull',tgt:t.key,n:amt,bar:b3BarSnap(F,F.acting,c.rec),g:c.g}); b3Fire(F,'barMoved',{src:c.actor,tgt:t,n:-amt,g:c.g,c},c.beats); }
  },
  place(F,c,e) {
    for(const t of b3Who(F,c,e.to)) { const amt=b3Place(F,t);
      c.beats.push({t:'pull',tgt:t.key,n:amt,placed:true,bar:b3BarSnap(F,F.acting,c.rec),g:c.g}); b3Fire(F,'barMoved',{src:c.actor,tgt:t,n:-amt,g:c.g,c},c.beats); }
  },
  pep(F,c,e) {
    for(const t of b3Who(F,c,e.to)) { if(t.pep==null||!b3Alive(t)) continue;
      if(e.n<0&&c.actor.side!==t.side&&b3PinGuard(F,t)) { c.beats.push({t:'immune',tgt:t.key,id:'pep',g:c.g}); continue; }   // v12pins, Priority Tag: a monster takes no Pep in its first rounds
      const got=b3Pep(F,t,e.n,'effect'); if(got) c.beats.push({t:'pep',tgt:t.key,n:got,pep:t.pep,g:c.g}); }
  },
  // interrupt: the act a foe is winding up is cancelled, and its Mark with it (bestiary 1.1). Its "every Nth turn" count starts again.
  interrupt(F,c,e) {
    for(const t of b3Who(F,c,e.to)) { if(!b3Alive(t)||!t.charge) continue;
      if(e.aoeOnly&&!(t.charge.hits==='all'||t.charge.tags.includes('aoe'))) continue;   // Lights-Out Reset only cancels a wound-up act on the whole family
      if(t.charge.noInterrupt) continue;   // chapter 20: the Countdown's flash is stopped only by a Break
      const A=b3LoseCharge(F,t); (c.interrupted=c.interrupted||[]).push(t);   // v12ledger: the monsters whose act this move cancelled (fork paths read it)
      c.beats.push({t:'interrupt',src:c.actor.key,tgt:t.key,id:A.id,name:A.name,g:c.g}); }
  },
  // mark: an enemy act Marks the ally it aimed at for its follow-up (bestiary 1.1). Not a status: nothing cleanses it, and it stays
  // through a row change. It is on the ally the act AIMED at, even when someone stepped in and took the act's own hit.
  mark(F,c,e) { const t=c.targets[0]; if(t&&b3Alive(t)) c.actor.mark=t.key; },
  // summon: calls n adds of one kind into a row (bestiary 1.1 "Adds"). A full row takes no more.
  // `ifNoFront`: only when no other monster stands in the Front row (Old Iron-Gill's Soggy Sock, called as it dives behind it).
  summon(F,c,e) {
    if(e.ifNoFront&&b3Live(F,c.actor.side).some(o=>o.row!=='back')) return;
    for(let i=0;i<(e.n||1);i++) { const u=b3Summon(F,e.id,e.row,(F.party.length===3&&e.hp3)||e.hp); if(!u) break;
      u.addedBy=c.actor.key; u.addedTurn=c.actor.turns;   // who called it and on which of that monster's turns (a condition `allyAge` reads it)
      c.beats.push({t:'summon',src:c.actor.key,tgt:u.key,id:u.id,name:u.name,row:u.row,hp:u.hp,bar:b3BarSnap(F,F.acting,c.rec),g:c.g}); }
  },
  // row: a monster changes its own row (Old Iron-Gill's Inlet Submerge and Deep Dive). `row` is 'front' or 'back'. Moving family members
  // between rows is a different thing (the trade, spec 2.1) and is not done here.
  // eat (Chairman Cheeks, Stash for Winter): the named monster of the actor's own side is swallowed. It is knocked out for good with no
  // answer of its own (`eaten` skips its `onKo` row), so it pays no helper feedback.
  eat(F,c,e) {
    for(const o of b3Live(F,c.actor.side)) if(o.id===e.id&&o!==c.actor) { o.eaten=true; o.hp=0; }
    b3KoCheck(F,c);
  },
  // itemHit (battlecmd1): a thrown bag item (Water Balloon, Party Popper): `n` damage on each target, no flavor and no Attack or Defense; a shield soaks it first.
  itemHit(F,c,e) { for(const t of b3Who(F,c,e.to)) { if(!b3Alive(t)) continue; b3Hurt(F,c,t,e.n,{item:true}); if(!c.hit.includes(t)) c.hit.push(t); } },
  // hpLoss (helper feedback, bestiary 1.1): the target loses this share of its Max HP as flat damage: no flavor, no modifiers, no shield,
  // never enough to knock it out (it stops at 1 HP, like bounced damage).
  hpLoss(F,c,e) {
    for(const t of b3Who(F,c,e.to)) { if(!b3Alive(t)) continue;
      const pf=b3PhaseFloor(t),n=Math.min(t.hp-(pf!=null?pf:1),Math.round(t.maxHp*e.pct)); if(n<=0) continue;
      t.hp-=n; if(pf!=null&&t.hp<=pf) t.phaseDue=true; c.beats.push({t:'hit',tgt:t.key,dmg:n,hp:t.hp,g:c.g}); }
  },
  // bounce (stage 22 chapter 16, the Square's Sign behind its eclipse; bestiary 1.1 "Bounced damage"): the foe still takes the whole hit, and the one who hit it takes
  // `pct` of that hit as plain damage: no flavor, no Defense, no modifiers, the shield soaks it first, and it never knocks anyone out (it stops at 1 HP). `c.hitDmg` is the
  // hit that set it off (engine/b3-hooks.js b3Listen); with no hit in hand it does nothing.
  bounce(F,c,e) {
    const base=c.hitDmg||0; if(!(base>0)) return;
    for(const t of b3Who(F,c,e.to||'attacker')) { if(!b3Alive(t)) continue;
      const n=Math.min(Math.max(1,Math.round(base*e.pct)),b3ShieldTotal(t)+t.hp-1); if(n<=0) continue;
      b3Hurt(F,c,t,n,{bounce:true}); }
  },
  // stance (stage 22 chapter 17, the Twin Lenses' Rack Focus): the actor swaps to its other stance (b3SwapStance in engine/b3-core.js). `e.to` can name a stance key to go to
  // instead of swapping. Nothing happens for a foe with no stances.
  stance(F,c,e) {
    const u=c.actor,from=u.stance,to=e.to&&u.D&&u.D.stances&&u.D.stances[e.to]?(b3SetStance(u,e.to),e.to):b3SwapStance(u);
    if(to&&to!==from) c.beats.push({t:'stance',tgt:u.key,stance:to,name:u.D.stances[to].name,why:'act',g:c.g});
  },
  // tradeRows (stage 22, FINAL CALL's Gate Change): the first two units the act hit swap rows, one Front for one Back (spec 2.1). If they
  // already stand in the same row nothing changes, so an act that could only reach one row still hits and pushes both. Only the rows
  // move: Marks, statuses and the turn bar stay where they are.
  tradeRows(F,c,e) {
    const [a,b]=c.targets||[]; if(!a||!b||!b3Alive(a)||!b3Alive(b)||a.side!==b.side||a.side!=='party') return;
    if(b3EffRow(F,a)===b3EffRow(F,b)) return;
    const ra=a.row==='back'?'back':'front',rb=b.row==='back'?'back':'front';
    a.row=rb; b.row=ra; b3FrameMove(a); b3FrameMove(b);
    c.beats.push({t:'rowTrade',a:a.key,b:b.key,rowA:a.row,rowB:b.row,g:c.g});
  },
  // v12kitsb: `room:true` moves a monster only when its new row has a free place (B3_RULES.add.room: 3 in Front, 2 in Back), so a family move never overfills a row.
  // v12kitsc: a monster with the `rowLock` flag (Cellblock Roll-Call Whistle) cannot change rows. `row:'swap'` also works on a family member (Metro TAP-Card Hop):
  // they walk to the other row of their own side; the play layer shows it as TO THE BACK or TO THE FRONT.
  // v12kits: `row:'trade'` swaps rows between two monsters (the "Lachlan, NO!" Tackle): the first monster this action was aimed at and the lowest-slot monster
  // standing in the other row trade places. Nothing happens when every monster stands in one row, or when either carries the `rowLock` flag.
  row(F,c,e) {
    if(e.row==='trade') {
      const a=(c.targets||[]).find(x=>x&&b3Alive(x)&&x.side==='foe'); if(!a) return;
      const want=b3EffRow(F,a)==='front'?'back':'front';
      const b=b3Live(F,a.side).filter(o=>o!==a&&b3EffRow(F,o)===want).sort((x,y)=>x.slot-y.slot)[0];
      if(!b||b3HasFlag(a,'rowLock')||b3HasFlag(b,'rowLock')) return;
      const ra=a.row==='back'?'back':'front',rb=b.row==='back'?'back':'front'; a.row=rb; b.row=ra; b3Reslot(F);
      for(const t of [a,b]) { c.beats.push({t:'row',tgt:t.key,row:t.row==='back'?'back':'front',g:c.g}); b3Fire(F,'rowMoved',{src:c.actor,tgt:t,g:c.g,c},c.beats); }
      return;
    }
    for(const t of b3Who(F,c,e.to)) { const to=e.row==='swap'?(t.row==='back'?'front':'back'):e.row;
      if(t.side==='party'&&e.row==='swap'&&b3Alive(t)) { t.row=to; b3FrameMove(t);
        c.beats.push({t:'row',tgt:t.key,row:to,g:c.g}); continue; }
      if(t.side!=='foe'||t.row===to||b3HasFlag(t,'rowLock')) continue;   // row:'swap' (chapter 19): the other row
      if(e.room&&b3Live(F,t.side).filter(o=>(o.row==='back'?'back':'front')===to).length>=B3_RULES.add.room[to]) continue;
      t.row=to; b3Reslot(F);
      c.beats.push({t:'row',tgt:t.key,row:to,g:c.g}); b3Fire(F,'rowMoved',{src:c.actor,tgt:t,g:c.g,c},c.beats); }   // (stage 19: 2006 Lucky Boat Lure listens)
  },
  // passDebuff (v12kitsc, Floor-Kibble Nose Shove): the heaviest debuff on the actor that can be cleansed moves onto the target with the turns it had left. Nothing happens
  // when the actor carries none; the monster may still shrug it off (an immunity or a Fresh Ride block ends the status, as for any debuff).
  passDebuff(F,c,e) {
    const a=c.actor,t=b3Who(F,c,e.to||'target')[0]; if(!t||!b3Alive(t)) return;
    const id=Object.keys(a.st).filter(i=>B3_STATUS[i].kind==='debuff'&&!a.st[i].noCleanse&&!B3_STATUS[i].flags.includes('noCleanse')).sort((x,y)=>B3_STATUS[y].weight-B3_STATUS[x].weight)[0];
    if(!id) return; const n=a.st[id].n; b3EndStatus(F,a,id,'cleanse'); c.beats.push({t:'statusEnd',tgt:a.key,id,why:'cleanse',g:c.g});
    b3PutStatus(F,c,t,{id,n}); },
  // unmark (v12kits, Third-Row Carpool Swap): the chosen family members lose every Mark a monster has put on them (the monster's follow-up then
  // goes by aggro, as when a Marked ally is knocked out) and every Taunt status they wear (a status with the `taunt` flag).
  unmark(F,c,e) {
    for(const t of b3Who(F,c,e.to)) { if(!b3Alive(t)) continue;
      for(const f of F.foes) if(f.mark===t.key&&b3Alive(f)) { f.mark=null; c.cleansed=(c.cleansed||0)+1; c.beats.push({t:'unmark',foe:f.key,tgt:t.key,g:c.g}); }   // v12ledger: a Mark taken off an ally counts as a debuff taken off (Pep Spark)
      for(const id of Object.keys(t.st)) if(B3_STATUS[id].flags.includes('taunt')) { c.cleansed=(c.cleansed||0)+1; b3EndStatus(F,t,id,'cleanse'); c.beats.push({t:'statusEnd',tgt:t.key,id,why:'cleanse',g:c.g}); } }
  },
  // hazard: lays a B3_HAZARDS row on one side's floor. Laying the same one again replaces it.
  hazard(F,c,e) {
    const H=B3_HAZARDS[e.id],side=H.side==='foe'?b3Other(c.actor.side):c.actor.side;
    F.hazards=F.hazards.filter(h=>!(h.id===e.id&&h.side===side));
    F.hazards.push({id:e.id,side,uses:H.uses,rounds:H.rounds,src:c.actor.key});
    c.beats.push({t:'hazardOn',id:e.id,side,uses:H.uses,rounds:H.rounds,g:c.g});
  },
  // counter: adds to (or, with a negative n, spends from) a Portable Counter.
  // When it fills to its max the `counterFull` hook fires (Walk It Off, Hydrate).
  // id '*' (stage 19, Star in Grace's Key): every Portable Counter the unit keeps.
  counter(F,c,e) { for(const t of b3Who(F,c,e.to||'self')) for(const id of (e.id==='*'?Object.keys(t.counterInfo||{}):[e.id])) { const was=t.counters[id]||0,mx=e.max!=null?e.max:(t.counterInfo[id]||{}).max,v=b3Counter(t,id,e.n>0&&b3HasFlag(t,'counterX2')?e.n*2:e.n,e.max); c.beats.push({t:'counter',tgt:t.key,id,v,g:c.g});
    if(mx!=null&&v>=mx&&was<mx) b3Fire(F,'counterFull',{src:t,tgt:t,id,g:c.g,c},c.beats); } },
  // crack: a battle-long cut of base Defense, 25% in total at most. once:'<name>' lets each foe take that crack one time.
  crack(F,c,e) {
    for(const t of b3Who(F,c,e.to)) { if(!b3Alive(t)||(e.once&&t.cracked[e.once])) continue;
      if(e.once) t.cracked[e.once]=true;
      t.crack=Math.min(B3_RULES.caps.crack,t.crack+e.n); c.beats.push({t:'crack',tgt:t.key,v:t.crack,g:c.g}); }
  },
  // taunt: a status that carries the `taunt` flag: every single-target enemy attack must aim at its carrier (spec 2.8 "locks aggro").
  taunt(F,c,e) { for(const t of b3Who(F,c,e.to||'self')) if(b3Alive(t)) b3PutStatus(F,c,t,e); },
  // vitrify: every clay shield on the chosen units is fired into Fired Glaze (engine/b3-custom.js).
  vitrify(F,c,e) { for(const t of b3Who(F,c,e.to)) for(const sh of t.shields) b3Vitrify(F,t,sh,c); },
  // double: the chosen units' carried status e.id is doubled and lasts at least e.n turns (Baxter Hill Longboard Express).
  double(F,c,e) { b3DoubleBuff(F,c,e); },
  // rebalance: a family member shares HP with the one who has the most (Waymo Tailgate Rescue).
  rebalance(F,c,e) { b3Rebalance(F,c,e); },
  // steal (stage 9c, "No Take, Only Throw!"): the actor rips n buffs off each chosen unit (the heaviest first) and wears them for the
  // turns they had left. A buff whose row says `noSteal` stays where it is. c.stolen counts what was taken (effects may carry
  // `when:'stolen'` or `when:'notStolen'`).
  // v12kitsb: `give:'<to>'` hands what was taken to that unit instead of the actor (Nana's Joy-Buzzer High-Five: a random family member, b3Who's randomAlly).
  steal(F,c,e) {
    for(const t of b3Who(F,c,e.to)) { if(!b3Alive(t)) continue;
      const ids=Object.keys(t.st).filter(id=>B3_STATUS[id].kind==='buff'&&!B3_STATUS[id].noSteal).sort((a,b)=>B3_STATUS[b].weight-B3_STATUS[a].weight).slice(0,e.n||1);
      for(const id of ids) { const s=t.st[id],ws=e.give==='allies'?b3Live(F,c.actor.side):[(e.give&&b3Who(F,c,e.give)[0])||c.actor,...(e.alsoGive?b3Who(F,c,e.alsoGive).slice(0,1):[])].filter((w,i,a)=>w&&a.indexOf(w)===i);   // v12ledger: alsoGive hands a copy to one more unit (Share the Ball)
        b3EndStatus(F,t,id,'strip'); c.beats.push({t:'statusEnd',tgt:t.key,id,why:'strip',g:c.g});
        for(const w of ws) { b3AddStatus(F,w,id,{src:c.actor,n:s.n}); c.beats.push({t:'status',tgt:w.key,id,g:c.g}); }   // v12overpep: give:'allies' copies the buff to the whole family
        c.stolen=(c.stolen||0)+1; b3Fire(F,'buffStripped',{src:c.actor,tgt:t,id,g:c.g,c},c.beats); } }
  },
  // tick (stage 9c, The Ghost One That Looks Back): every damage-over-time status of the chosen flavor on the chosen units ticks n times
  // at once and stays on (engine/b3-resolve.js b3TickHit).
  tick(F,c,e) {
    for(const t of b3Who(F,c,e.to)) for(let i=0;i<(e.n||1);i++) { if(!b3Alive(t)) break;
      for(const id of Object.keys(t.st)) { const S=B3_STATUS[id],s=t.st[id]; if(!S.tick||!s||(e.flavor&&S.tick.flavor!==e.flavor)) continue; b3TickHit(F,c,t,id,s); } }
  },
  // upgrade (stage 9c, 1989 Pickle-Jar Bomb): each chosen unit that carries status `from` is also given status `id` (Five-Alarm Burn on a
  // Toasty monster). The new status ends with the old one (engine/b3-core.js b3EndStatus).
  upgrade(F,c,e) { for(const t of b3Who(F,c,e.to)) if(b3Alive(t)&&t.st[e.from]) b3PutStatus(F,c,t,{id:e.id,n:e.n}); },   // v12ledger: `n` (Vintage Brine) makes the upgraded status last that many turns
  // treasure and goldBall: Nara's Sandbox Clue Digger and Locked On the Gold Ball (engine/b3-custom.js).
  treasure(F,c,e) { b3Treasure(F,c); },
  goldBall(F,c,e) { b3GoldBall(F,c); },
  // ruckus: adds to the Super Tag Team gauge (0 to 100, shared by the party). The gauge's own gains and the two spends are in
  // engine/b3-ruckus.js; this is how a Trait, Quirk or Skill that prints its own gain adds to them.
  ruckus(F,c,e) { b3RuckusAdd(F,c.beats,c.g,e.n,c.actor&&c.actor.key,e.why||'trait'); },   // v12bondsb: a rider passes why:'rider' (the combo's own gain is blocked, a rider's is not)
  // grant: the chosen family member takes one Skill at once, out of turn (spec 2.2 "Granted actions": one per unit per round).
  //   maxPep  only Skills that cost this much or less (never a Grand Capstone; a Basic only with basic:true);  free  it costs them nothing.
  // The rules only open the door (F.grant). Whoever drives the fight (the screen, the simulator) asks that member for their
  // pick and calls b3Act for them before the clock moves on; b3Act then leaves their wait and their statuses' turn counts alone.
  // A door nobody used is closed by b3Next.
  grant(F,c,e) {
    const t=b3Who(F,c,e.to)[0]; if(!t||!b3Alive(t)||t.granted>=B3_RULES.grantedPerRound||!b3GrantSkills(F,t,e).length) return;
    t.granted++; b3FrameMove(t); F.grant={key:t.key,by:c.actor.key,maxPep:e.maxPep,free:!!e.free,basic:!!e.basic,hits:e.hits};   // v12bondsb: `hits` caps how many times the follow-up hits (b3Act in engine/b3-resolve.js; Rose's rider: a free 1-hit follow-up)
    c.beats.push({t:'grant',src:c.actor.key,tgt:t.key,g:c.g});
  },
  // foresee: each monster this move hit says who it will aim its next attack at, and keeps to that (engine/b3-foe.js b3Foresee).
  foresee(F,c,e) { for(const t of b3Who(F,c,e.to)) if(b3Alive(t)&&t.side==='foe') { const I=b3Foresee(F,t); c.beats.push({t:'foresee',foe:t.key,tgt:I?I.aim:null,kind:I?I.kind:null,name:I?I.name:null,g:c.g}); } },
  // later: effects that wait for the actor's next turn and run when it begins, before the actor picks a move (Tattered Lamby Boomerang's
  // tackle, Kingdom of Ten-Thousand Blankets' wave). The monsters it was aimed at are remembered; if they are gone, a random live one
  // takes their place. `who:'foes'` leaves the effects to aim at every monster alive at that time. engine/b3-resolve.js b3RunLater.
  later(F,c,e) { F.later.push({key:c.actor.key,name:e.name,effects:e.effects,tgt:c.targets.map(t=>t.key),who:e.who||'target',skill:c.skill}); },
  // composure: a printed Composure number. It goes into the action's ledger, which is paid when the action ends (the 3-pip cap, the Break).
  // `ifBuffed:true` (LivNews Breaking Exclusive): only the monsters that carry a buff.
  composure(F,c,e) { for(const t of b3Who(F,c,e.to)) { if(e.ifBuffed&&!Object.keys(t.st).some(id=>B3_STATUS[id].kind==='buff')) continue; b3Pips(c,t,e.n); } },
  // refresh (Classroom Lights-Out Reset): every buff and stance the chosen units carry that lasts a number of turns or rounds goes back to its full length.
  refresh(F,c,e) { for(const t of b3Who(F,c,e.to)) { if(!b3Alive(t)) continue;
    for(const id of Object.keys(t.st)) { const S=B3_STATUS[id],s=t.st[id]; if(!['buff','stance'].includes(S.kind)||!['turn','round'].includes(s.unit)) continue;
      const full=S.dur.n; if(s.n<full) { s.n=full; c.beats.push({t:'status',tgt:t.key,id,g:c.g}); } } } },
  // prybar (Demo-Day Prybar, engine/b3-custom.js): rips the barrier off, hits, and blasts the barrier's value into the monsters next to it.
  prybar(F,c,e) { b3Prybar(F,c,e); },
  // splash: a share of the hit that set it off, as plain damage of one flavor (Short Circuit!). With `of:'dealt'` the share is of
  // what the whole action has taken off the monster it is about (Creative Mess); when that is nothing (a debuff from a move that
  // deals no damage), it is a standard hit's worth of the actor's Attack.
  splash(F,c,e) {
    // In a Skill's own list `of:'dealt'` is what this action took off the first monster it was aimed at (Flashlight Block Rewire); a miss arcs nothing.
    let dealt=c.dealt; if(dealt==null) { const p=c.tgt||c.targets[0]; dealt=p?((c.lost&&c.lost[p.key])||0)+((c.soak&&c.soak[p.key])||0):0;
      if(e.of==='dealt'&&c.didDamage&&dealt<=0) return; }
    const base=e.of==='hit'?(c.hitDmg||0):e.of==='dealt'?(dealt>0?dealt:b3Stat(c.actor,'atk')*B3_RULES.power.standard):(c.partDmg||0);   // v12bondsc: `of:'hit'` is the hit that set the listener off (pairs 2 and 16)
    for(const t of b3Who(F,c,e.to)) { if(!b3Alive(t)) continue;
      // v12pins: `of:'standard'` is a standard hit's worth of the actor's Attack on this monster (its Defense counts), whatever the action did (Lucky Bobber's Drench splash).
      const own=e.of==='standard'?b3Stat(c.actor,'atk')*B3_RULES.power.standard*100/(100+b3Stat(t,'def')):base;
      const pv=b3Peeves(t).includes(e.flavor),rs=t.resists.includes(e.flavor);
      const dmg=Math.max(1,Math.round(own*e.share*b3Sc(c,F)*(pv?B3_RULES.peeve:1)*(rs?B3_RULES.resist:1)*b3TakenMult(t)));
      b3Hurt(F,c,t,dmg,Object.assign({src:c.actor.key,flavor:e.flavor,peeve:pv,resist:rs,splash:true},c.via?{via:c.via}:null));   // tomanswers1: via names the status or Quirk whose listener set the splash off (a staged splash, engine/b3-spec.js msOnRow)
      if(pv&&c.actor.side==='party') b3Pips(c,t,0,true); }
  }
};
// An effect may carry `when`: it runs only if something earlier in the same action happened.
//   cleansed  a cleanse in this action took at least one thing off
//   stripped  a strip in this action took at least one buff or stance off
//   revived   a revive in this action brought someone back;  notRevived  none did (To the Moon & Back heals the living instead)
//   stolen    a steal in this action took a buff;  notStolen  none did (No Take, Only Throw! then gives Nara the Attack bonus instead)
//   targetDebuffed  a monster this action hit carries a debuff (Grip-Chicken Snap)
//   notStripped  no strip in this action took anything off (v12kitsb: "Lift Your Feet!" Vacuum Ram cuts Defense instead when it finds no buff)
const B3_EFFECT_WHEN=['targetBuffed','peeveHit','targetCharging','chargingBoost','crit','cleansed','stripped','notStripped','revived','notRevived','stolen','notStolen','targetDebuffed','mixHot','detonated','targetDebuffs2','actorSpiced','actorAirborne'];
// c.scale below 1 (a rider held for the later hits of a multi-hit move, engine/b3-custom.js): only the ops whose size can be
// cut run, at that share; an effect that cannot be split (1 Pep, a status) does not repeat.
const B3_SCALABLE=['damage','splash','heal','shield'];
// An effect may also carry `needCounter:{id,min}`: it runs only if the actor has built at least `min` of that Portable Counter (read before the counter is spent).
function b3RunEffects(F,c,effects) {
  for(const e of (effects||[])) { const fn=B3_OPS[e.op]; if(!fn) throw new Error('Battle 3 op not built yet: '+e.op);
    if(e.needCounter&&!((c.actor.counters[e.needCounter.id]||0)>=e.needCounter.min)) continue;
    if(c.scale!=null&&c.scale<1&&!B3_SCALABLE.includes(e.op)&&!(c.bounce&&e.op==='status'&&B3_STATUS[e.id]&&B3_STATUS[e.id].kind==='buff')) continue;   // (a Tupperware bounce also carries a buff, whole)
    if(e.when) { if(!B3_EFFECT_WHEN.includes(e.when)) throw new Error('Battle 3 effect condition not built yet: '+e.when);
      const hold=e.when==='notRevived'?!(c.revived>0):e.when==='notStripped'?!(c.stripped>0):e.when==='notStolen'?!(c.stolen>0):e.when==='targetDebuffed'?(c.hit||[]).some(t=>Object.keys(t.st).some(id=>B3_STATUS[id].kind==='debuff')):e.when==='detonated'?(c.hit||[]).some(t=>c.detonated&&c.detonated[t.key]):e.when==='targetDebuffs2'?(c.hit||[]).some(t=>Object.keys(t.st).filter(id=>['debuff','mark'].includes(B3_STATUS[id].kind)).length>=2):e.when==='actorSpiced'?!!c.actor.st.spiced_up:e.when==='actorAirborne'?!!c.actor.st.airborne:e.when==='targetBuffed'?(c.hit||[]).some(t=>Object.keys(t.st).some(id=>B3_STATUS[id].kind==='buff')):e.when==='peeveHit'?(c.hit||[]).some(t=>(c.ledger&&c.ledger[t.key]&&c.ledger[t.key].peeve)||(c.detonated&&c.detonated[t.key])):e.when==='targetCharging'?(c.hit||[]).some(t=>t.charge):e.when==='chargingBoost'?(c.hit||[]).some(t=>t.charge&&((c.ledger&&c.ledger[t.key]&&c.ledger[t.key].peeve)||(c.detonated&&c.detonated[t.key]))):(c[e.when]>0);   // stage 19: Supersonic Raspberry reads whether the monster is winding up an act, and whether this was a Pet Peeve hit or a Detonation
      if(!hold) continue; }
    fn(F,c,e); }
}
