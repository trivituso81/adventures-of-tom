'use strict';
// engine/b3-core.js — Battle 3 core: the fight state, its units, start and end, the stat maths (stacking and caps),
// who a move can aim at, and the simple player that the simulator uses.
// RULES FILE: no drawing, no page, no timers. tools/b3-sim.js loads it in node, so it must not touch the canvas,
// the document, the old battle engine or the game's party and monster objects. Everything it knows comes from data/b3-*.js.
//
// A fight is one plain object F (b3NewFight). Every rules function takes F, so many fights can run side by side.
//   F.units   every unit; F.party and F.foes are the two sides. A unit's `key` (p0..p3, f0..f4) names it in beats.
//   F.clock   ticks since the fight began; F.round is the 100-tick window the clock is in (1 first).
//   F.over    null, 'win' or 'lose'; a scripted story fight (cfg.setup.midpoint, engine/b3-script.js) can end with its own result such as 'flee' or 'shell'.
// The rules never show anything. They return BEATS: plain rows saying what happened (hit, prime, detonate, push, pep,
// status, ko...). engine/b3-play.js plays them; the simulator ignores them.

// ---------- Random numbers: seeded, so the same fight can be replayed (simulator against screen) ----------
function b3Rand(F) { if(F.preview) return .999; let t=F.rng=(F.rng+0x6D2B79F5)|0; t=Math.imul(t^(t>>>15),t|1); t^=t+Math.imul(t^(t>>>7),t|61); return ((t^(t>>>14))>>>0)/4294967296; }

// ---------- Character Level stats (B3_LEVELS: straight lines between the bestiary's chapter rows) ----------
function b3LevelStats(level) {
  const T=B3_LEVELS,L=Math.max(1,Math.min(50,level));
  let i=0; while(i<T.length-2&&L>T[i+1][0]) i++;
  const a=T[i],b=T[i+1],q=(L-a[0])/(b[0]-a[0]),at=k=>Math.round(a[k]+(b[k]-a[k])*q);
  return {hp:at(1),atk:at(2),def:at(3),spd:at(4)};
}

// ---------- Units ----------
function b3BlankUnit(key,side,slot) {
  return {key,side,slot,st:{},wait:0,pri:0,pushes:0,pulls:0,placed:false,granted:0,pepRound:0,turns:0,ko:false,stripped:{},peeves:[],resists:[],
    shields:[],counters:{},counterInfo:{},badge:null,crack:0,cracked:{},passives:[],used:{},
    cd:{},            // Skill cooldowns: {skill id: the round it can be used again} (Sofa-Cushion Citadel)
    immune:[],        // status ids this unit cannot be given (Warm Beats Cold)
    shieldMods:[],    // mods every shield this unit puts on carries (Mint-Condition Backup)
    mods:[],          // mods the unit carries for the whole fight (its Main Vibe's Lean, its Trait's and Quirks'), same shape as a status's mods
    custom:{},        // the one-off rules its Quirks switch on, by name, with their numbers (engine/b3-custom.js)
    hitSince:false,   // took or blocked a hit since its last turn ended (Controller Toss)
    // Composure (spec 2.7): pips left and at the start; pipLock = cannot lose pips (from a Break until its next turn ends);
    // broken = Flustered and waiting for its next turn; flusterTurn = that turn is running; flusterMove = fall back when this turn ends.
    pips:0,maxPips:0,pipLock:false,broken:false,flusterTurn:false,flusterMove:false,
    mark:null,    // the key of the family member this foe has Marked for its follow-up act (bestiary 1.1)
    aimLock:null, // {key, act}: the family member this foe must aim `act` at (Cartridge Blow showed it: engine/b3-custom.js)
    intent:null,  // {act, name, kind}: what Cartridge Blow told the player about this foe's next act; void if the foe would now pick another
    lastFlavor:null};   // the flavor of this unit's last move, when it had exactly one (Double Coat)
}
// ---------- Gear (data/b3-gear.js) ----------
// Adds up what a member wears. `list` is their worn item objects (data/party.js shape: stats, perk). Returns {flat:{hp,atk,def,spd}, pct:{atk,def,spd}}:
// flat points to add to the level-line stat, percent shares for a mod of kind 'gear'. A stat or perk the table switches off adds nothing.
function b3GearSum(list) {
  const out={flat:{hp:0,atk:0,def:0,spd:0},pct:{atk:0,def:0,spd:0}};
  for(const it of list||[]) { if(!it) continue;
    for(const k in (it.stats||{})) { const m=B3_GEAR.flat[k]; if(m) out.flat[m.to]+=it.stats[k]*m.per; }
    const ps=(it.perk&&it.perk.stat)||{}; for(const k in ps) { const to=B3_GEAR.pct[k]; if(to) out.pct[to]+=ps[k]; } }
  return out;
}
// A family member in a fight. What they bring comes from their loadout (engine/b3-progress.js): cfg.loadouts[id], or a fresh
// one with every Vibe at cfg.rank (1 when left out). The Main Vibe's Lean is applied here: Max HP is raised at once, the rest
// are mods of kind 'lean', so they multiply with every other kind of bonus (spec 2.4).
// The bare unit of cfg.plain keeps the Vibe it was written against (v12.1 moved three starting Vibes: Deedee, Amy and Olivia), and its two Skills are the ones those
// tests were written against, named in B3_PLAIN_SKILLS (v12kitsb: written down by name, because the new Skill 2s of v12.1 would otherwise take the place of the old ones).
// A member not in the table gets the first two built Skills of that Vibe in slot order. Test affordance only: the story and the Lab never read it.
const B3_PLAIN_VIBE={deedee:'deedee_neat',amy:'amy_fitness',olivia:'olivia_rope'};
const B3_PLAIN_SKILLS={tom:['zone_one_blockade','suite_door_slide'],grace:['needoh_stretch_pass','crunchy_sugar_cube_pop'],rose:['the_floor_is_lava','giddyup_tata_launch'],
  deedee:['wet_floor_hazard','hand_me_my_glasses_scrub'],amy:['burpee_blitz','pace_partner_run'],boppy:['nobody_gets_past_me','cross_country_story_1970'],
  justin:['demo_day_prybar','hang_fresh_drywall'],nara:['jittery_shake_it_off','vacuum_cleaner_bolt'],olivia:['better_than_bobby_hype','criss_cross_double_under'],
  tnb:['center_the_bowl','three_am_kiln_firing']};
// rank1pep (Tom 2026-12-11): the Pep a family member starts a fight with. 0 (the Basics build it), 4 in Rose Mode, the old 4 for the bare cfg.plain units and cfg.testPep (the sim's check suite).
function b3StartPep(cfg) { const P=B3_RULES.pep; if(cfg&&(cfg.plain||cfg.testPep)) return P.testStart; let rose=false; try { rose=!!b7Diff().recommend; } catch(e) {} return rose?P.roseStart:P.start; }
// cfg.plain (rule tests of stages 1 to 3): the bare unit those tests were written against. First Vibe only, its Skill 1 and
// Skill 2, no Pocket Vibe, no Lean, no Trait, no Quirks.
function b3PartyUnit(F,id,level,slot) {
  const C=B3_CAST[id]; if(!C) throw new Error('Battle 3 has no kit yet for '+id);
  const cfg=F.cfg,S=b3LevelStats(level),u=b3BlankUnit('p'+slot,'party',slot);
  let K;
  if(cfg.plain) { const V=B3_VIBES[B3_PLAIN_VIBE[C.id]||C.vibes[0]]; K={main:V.id,pocket:null,basic:V.basic,skills:B3_PLAIN_SKILLS[C.id]?B3_PLAIN_SKILLS[C.id].slice():V.skills.filter(s=>B3_SKILLS[s]&&!B3_SKILLS[s].soon&&B3_SKILLS[s].slot!=='cap').slice(0,2),pocketSkills:[],trait:null,quirks:[],lean:null,row:B3_RULES.rowByLean[V.lean]||'front',counters:[],rank:2}; }
  else K=b3Kit(id,b3FixLoadout(id,(cfg.loadouts&&cfg.loadouts[id])||b3NewLoadout(id,cfg.rank)));
  Object.assign(u,{id,name:C.name,level,row:(cfg.rows&&cfg.rows[id])||K.row,vibe:K.main,pocket:K.pocket,pocket2:K.pocket2||null,lean:K.lean,rank:K.rank,overpep:K.overpep||[],stars:K.stars||[],fork:b3RoseA()?{}:K.fork||{},casual:!!K.casual,basic:K.basic,
    skills:K.skills.slice(),pocketSkills:K.pocketSkills.slice(),trait:K.trait,traits:K.traits||(K.trait?[K.trait]:[]),quirks:K.quirks.slice(),pep:b3StartPep(cfg)});
  // Traits and Quirks listen on the hook bus (engine/b3-hooks.js), and so does the rule that builds a Portable Counter.
  // A Trait or Quirk may also carry mods (some with a `when`), a counter of its own, and the name of a one-off rule.
  // v12pins: the Pins this member has working (the signature items worn and the one in the Pin slot, from chapter 7; engine/b3-pins.js) add their rows to what the kit gives.
  u.pins=cfg.plain?[]:b3PinsOn(K,cfg.gear&&cfg.gear[id]);
  if(!cfg.plain) { const KP=b3KitPassives(K,u.pins); u.passives=KP.listeners; u.mods.push(...KP.mods); Object.assign(u.custom,KP.custom); u.immune.push(...KP.immune); u.shieldMods.push(...KP.shieldMods); u.allyMods=KP.allyMods;
    for(const Ct of KP.counters) u.counterInfo[Ct.id]={name:Ct.name,max:Ct.max}; }
  for(const Ct of K.counters) u.counterInfo[Ct.id]={name:Ct.name,max:Ct.max};
  { const MV=B3_VIBES[K.main]; u.badge=MV&&MV.counter&&u.counterInfo[MV.counter.id]?MV.counter.id:null; }   // v12ledger (spec 2.7): the one counter badge on a portrait is the Main Vibe's counter; every other counter is in the tap list
  const lean=(K.lean&&B3_RULES.leans[K.lean])||{};
  for(const k in lean) if(k!=='hp') u.mods.push({stat:k,kind:'lean',v:lean[k]});
  for(const k of ['hp','atk','def','spd']) u[k]=Math.round(S[k]*(C.stat[k]||1)*(k==='hp'?1+(lean.hp||0):1));
  const G=cfg.gear&&cfg.gear[id];
  if(G) { for(const k of ['hp','atk','def','spd']) u[k]+=G.flat[k]; for(const k of ['atk','def','spd']) if(G.pct[k]) u.mods.push({stat:k,kind:'gear',v:G.pct[k]}); }
  u.maxHp=u.hp;
  if(cfg.hpPct!=null) u.hp=Math.max(1,Math.round(u.maxHp*cfg.hpPct));
  if(cfg.hpShare&&cfg.hpShare[id]!=null) u.hp=Math.max(1,Math.round(u.maxHp*Math.min(1,cfg.hpShare[id])));   // story fights: HP carries between fights as a share of each member's own Max HP
  return u;
}
// o.add: a foe called in mid-fight (bestiary 1.1): half its entry's HP unless o.hp prints a number, and 0 pips.
function b3FoeUnit(F,id,row,slot,o) {
  const D=B3_FOES[id]; if(!D) throw new Error('Battle 3 has no enemy row yet for '+id);
  const u=b3BlankUnit('f'+slot,'foe',slot),add=!!(o&&o.add),pips=add?0:D.pips||0;
  Object.assign(u,{id,name:D.name,D,row:row||D.row,atk:D.atk,def:D.def,spd:D.spd,pips,maxPips:pips,peeves:D.peeves,resists:D.resists,add,
    actIx:0,lastUse:{},lastRound:{},everyUsed:{},uses:{},lastAim:{},charge:null,letter:''});
  // A boss prints its HP for the party size its chapter expects, and a second number for the other size (bestiary 1.1 "Party of 3").
  const n=F.party.length,base=add?(o.hp||D.hp*B3_RULES.add.hp):(n===3&&D.hp3)||(n===4&&D.hp4)||D.hp;
  u.hp=u.maxHp=Math.max(1,Math.round(base*F.mods.foeHp));
  // Stage 22 (chapter 13). `custom` on a foe row switches on a one-off rule the family's Traits also use (the Gold Knight's `boppySpeed`: above half HP a push
  // does nothing to him). `helperLink` {id, reduce}: while a monster of that id stands on its side the foe takes `reduce` less damage (bestiary 1.1
  // "Helper links": it adds to Guard Stance and any other reduction, inside the 60% cap, because it is an ordinary `reduce` mod).
  if(D.stances) b3SetStance(u,D.stance0||Object.keys(D.stances)[0]);   // stage 22 (chapter 17): the Twin Lenses start in one stance
  if(D.redact) { u.stamp=null; u.dmgLog={}; }   // stage 22 (chapter 19): the Dead-Letter Censor's REDACTED stamp (a flavor, or null) and what each flavor did to it this round
  if(D.custom) Object.assign(u.custom,D.custom);
  if(D.helperLink) u.mods.push({stat:'reduce',kind:'helper',v:D.helperLink.reduce,when:{allyStands:D.helperLink.id}});
  // Stage 22 (chapter 20). `helperLinks` is a list of the same thing with a say over which hits it cuts (`flavors`) and the last phase it holds in (`untilPhase`): the Collector's
  // Blue Lens cuts Sizzle and Razzle in half, its Orange Lens cuts everything by a quarter, and in phase 3 neither does. `phases` {lines:[.66,.31]}: see engine/b3-last.js.
  for(const L of (D.helperLinks||[])) u.mods.push({stat:'reduce',kind:'helper',v:L.reduce,when:Object.assign({allyStands:L.id},L.flavors?{flavorAny:L.flavors}:null,L.untilPhase?{phaseAtMost:L.untilPhase}:null)});
  if(D.phases) { u.phase=1; u.phaseDue=false; }
  return u;
}
// Stage 22 (chapter 17): a foe row with `stances` {key:{name,peeves,resists}} can stand in one of them. The stance gives the foe that stance's Pet Peeves and
// Resists (u.peeves and u.resists, which every rule already reads). It is the foe's own state, not a status: a Break, Panic Boil!, a strip or a cleanse cannot take it away.
function b3SetStance(u,key) {
  const S=u.D&&u.D.stances&&u.D.stances[key]; if(!S) return false;
  u.stance=key; u.peeves=S.peeves; u.resists=S.resists; return true;
}
// Swap to the other stance (two stances: the one it is not in). Returns the new key, or null for a foe with no stances.
function b3SwapStance(u) {
  const keys=u.D&&u.D.stances&&Object.keys(u.D.stances); if(!keys||keys.length<2) return null;
  const to=keys[(keys.indexOf(u.stance)+1)%keys.length]; b3SetStance(u,to); return to;
}
// Slot numbers run left to right along one line, Front row first, then Back (spec 2.1 "Adjacent"). A newcomer stands last in its row.
function b3Reslot(F) {
  const rank=f=>f.row==='back'?1:0;
  F.foes.slice().sort((a,b)=>rank(a)-rank(b)||a.slot-b.slot).forEach((f,i)=>{ f.slot=i; });
}
// Two or more of the same monster get a letter each (Mudling A, Mudling B), in the order they joined.
function b3NameFoes(F) {
  const count={},seen={}; for(const f of F.foes) count[f.id]=(count[f.id]||0)+1;
  for(const f of F.foes) if(count[f.id]>1) { f.letter='ABCDEFGH'[seen[f.id]=(seen[f.id]||0)]; seen[f.id]++; f.name=f.D.name+' '+f.letter; }
}
// An add joins the fight. Returns the new unit, or null when its row is full. It waits like anyone arriving (100 x 100 / Speed).
function b3Summon(F,id,row,hp) {
  const D=B3_FOES[id]; if(!D) throw new Error('Battle 3 has no enemy row yet for '+id);
  const r=(row||D.row)==='back'?'back':'front';
  if(b3Live(F,'foe').filter(f=>(f.row==='back'?'back':'front')===r).length>=B3_RULES.add.room[r]) return null;
  const u=b3FoeUnit(F,id,r,999,{add:true,hp});
  u.key='f'+F.foes.length;
  F.foes.push(u); F.units.push(u);
  b3Reslot(F); b3NameFoes(F);
  u.wait=b3WaitFor(F,u,B3_RULES.arrive);
  for(const s of D.start) b3AddStatus(F,u,s,{src:u});
  return u;
}
const b3Alive=u=>!!u&&!u.ko&&u.hp>0;
const b3Live=(F,side)=>(side==='party'?F.party:F.foes).filter(b3Alive);
const b3LiveAll=F=>F.units.filter(b3Alive);
const b3Unit=(F,key)=>F.units.find(u=>u.key===key)||null;
const b3Other=side=>side==='party'?'foe':'party';

// ---------- Start ----------
// cfg: party (ids, 4 at most), level (number) or levels ({id:level}), formation (a B3_FORMATIONS id) or foes ([{id,row}]),
//      seed (number; left out = a random one), mods ({foeHp, taken, foeSpeed}: the difficulty modes' multipliers),
//      loadouts ({id: loadout}: Main and Pocket Vibe, Quirks, VP and row per member, engine/b3-progress.js; a member left out
//      gets a fresh loadout with every Vibe at `rank`, 1 when that is left out too),
//      rows ({id:'front' or 'back'}: overrides where a family member stands; left out = their loadout's row, else by Lean),
//      gear ({id: b3GearSum(worn items)}: what each member wears; left out = bare, as the rule tests were written),
//      hpPct (tests: the party starts at this share of its HP), hpShare ({id: share}: story fights, one share per member), plain (tests: see b3PartyUnit),
//      setup (a story fight's scripted extras: foe start HP, statuses to begin with, a scripted midpoint, adds on a timer: engine/b3-script.js).
// A Quirk that gives the whole family a mod follows whoever is standing in the party: each copy is tagged with the holder's key (`_by`), so a swap
// at a phase change (engine/b3-last.js) takes a leaver's copies away and gives a newcomer's out.
function b3AllyModsRefresh(F) {
  for(const u of F.party) u.mods=u.mods.filter(m=>!m._by);
  for(const h of F.party) for(const m of (h.allyMods||[])) for(const o of F.party) o.mods.push(Object.assign({},m,{_by:h.key}));
}
function b3NewFight(cfg) {
  const seed=cfg.seed==null?Math.floor(Math.random()*2147483647):cfg.seed;
  const F={cfg,seed,rng:seed|0,clock:0,round:1,over:null,acting:null,priSeq:0,stamp:1,turnLog:[],hazards:[],reactions:[],reactSeq:0,later:[],opening:[],
    ruckus:Math.max(0,Math.min(B3_RULES.ruckus.full,cfg.ruckus||0)),   // the Super Tag Team gauge (spec 2.10); cfg.ruckus is what the party walked in with
    grant:null,                                                       // a granted action waiting to be taken (the `grant` op)
    mods:Object.assign({foeHp:1,taken:1,foeSpeed:1},cfg.mods||{})};
  F.party=cfg.party.slice(0,4).map((id,i)=>b3PartyUnit(F,id,(cfg.levels&&cfg.levels[id])||cfg.level||1,i));
  if(F.party.length&&!F.party.some(p=>p.row!=='back')) F.party[0].row='front';   // at least 1 stands in Front (spec 2.1)
  const form=cfg.formation?B3_FORMATIONS[cfg.formation]:null;
  if(cfg.formation&&!form) throw new Error('Battle 3 has no formation called '+cfg.formation);
  const list=(form?form.foes:cfg.foes).map(f=>({id:f.id,row:f.row}));
  // Front row first, then Back: slot numbers run left to right along one line (spec 2.1 "Adjacent").
  const ordered=[...list.filter(f=>(f.row||B3_FOES[f.id].row)!=='back'),...list.filter(f=>(f.row||B3_FOES[f.id].row)==='back')];
  F.foes=ordered.map((f,i)=>b3FoeUnit(F,f.id,f.row,i));
  b3NameFoes(F);
  F.units=[...F.party,...F.foes];
  // A Quirk that gives the whole family a mod (TNB's Coaster Policy) puts it on every family member as the fight begins.
  b3AllyModsRefresh(F);
  for(const u of F.units) u.wait=b3WaitFor(F,u,B3_RULES.startWait[u.side],true);
  for(const u of F.party) { const ah=b3Sum(u,'startAhead'); if(ah>0) u.wait=Math.max(0,u.wait-ah); }   // v12pins: Pond Hoodie starts its wearer further ahead on the turn bar
  for(const f of F.foes) for(const id of f.D.start) b3AddStatus(F,f,id,{src:f});
  b3Fire(F,'battleStart',{g:'pre'},F.opening);
  b3SetupStart(F);   // a story fight's own start: HP shares, an HP floor, statuses a member begins with (engine/b3-script.js)
  // Battle Lab SOLO (engine/b3-lab.js): nobody loses HP, the monster never goes down, and everyone after the fighter is a stand-in who never takes a turn
  // (there only so a move aimed at another family member has someone to land on).
  if(cfg.solo) { F.party.forEach((p,i)=>{ p.hpFloor=p.maxHp; if(i) p.standIn=true; }); for(const f of F.foes) f.hpFloor=1; }
  return F;
}
function b3CheckOver(F) {
  if(F.over) return F.over;
  if(!b3Live(F,'foe').length) F.over='win'; else if(!b3Live(F,'party').length) F.over='lose';
  return F.over;
}
// The beats that close a fight, written once. After a win, knocked-out family members stand back up at 1 HP (spec 2.9).
function b3OverBeats(F,beats,g) {
  if(!F.over||F.overSaid) return;
  F.overSaid=true;
  if(F.over==='win') for(const p of F.party) if(p.ko) { p.ko=false; p.hp=1; p.wait=0; beats.push({t:'standUp',tgt:p.key,hp:1,g}); }
  beats.push({t:'over',result:F.over,g});
}

// ---------- Stat maths: same kind adds, different kinds multiply (spec 2.4) ----------
// Every mod a unit carries for one stat, added up per kind: {kind: sum}.
// A mod may carry two more fields (a status's mods and a Trait's or Quirk's alike):
//   when  conditions that must all hold for it to count (B3_MOD_WHEN). They are judged against `ctx`, which says what the
//         number is being worked out for; with no ctx a mod that has a `when` does not count.
//           ctx for a hit: {F, c (the action), a (attacker), t (target), fl (the flavor part landing)}
//           ctx for the Recovery of the move a unit is using (stat 'moveRec'): {skill}
//         flavor: the hit's flavor is this one.  notBasic: the hit does not come from the attacker's Basic (an answer counts).
//         by:'otherAlly': the attacker is a family member other than the one who put the status on.
//         steppingIn:X: the holder is taking this hit for someone at X of their Max HP or less.
//         allySkill: the move is a Skill aimed at a family member.
//   per   {counter, spend}: `v` is counted once for each point of that counter the holder has built. spend:true empties the
//         counter when the action it counted in ends (engine/b3-resolve.js b3SpendCounters).
//         peeveOrPrime: the target has this hit's flavor as a Pet Peeve, or carries any Prime (Gamer's Intuition).
//         skillPep:X: (ctx.skill) the move is a Skill, not a Basic or a Grand Capstone, and costs X Pep or less (New Game Plus).
//         tgtBelow:X: (ctx.tgt) the move's one target is a family member still up at less than X of their Max HP (First-Ring Pickup).
//         basic: (ctx.skill) the move is a Basic (Carving Momentum).  shielded: the holder has a shield up right now (Coaster Policy).
//         aoe: the act in progress reaches every family member at once (a monster's party-wide act: its tags carry `aoe`), 9c.
//         skillFlavor:X: (ctx.skill) the move has flavor X (Load-Bearing Swing).  supportSkill: (ctx.skill) the move is a Support Skill: not a Basic,
//         deals no damage and builds no counter of its own (b3IsSupport).  oncePerRound:key: counts the first time each round (b3Act marks it).
//         tagsAny:[..]: the act in progress carries one of these tags (Drywall: melee or projectile; Cool-Mist: projectile or aoe), stage 10.
//         v12pins: roundAtMost:N (ctx.F) the fight is in round N or earlier.  tgtHas:id (ctx.t) the hit's target carries that status.  twoFlavor: the move has two flavors.  lastHit: the hit landing is the last of a multi-hit move.
const B3_TARGETS=['foe','ally','family','self','random_foes','all_foes','ko_ally','adjacent_allies','field','ally_pair','family_or_ko','foe_row','either','foe_front','whole_family'];
const B3_MOD_WHEN=['flavorAny','phaseAtMost','flavor','notBasic','by','steppingIn','allySkill','peeveOrPrime','skillPep','tgtBelow','basic','shielded','aoe','skillFlavor','oncePerRound','supportSkill','tagsAny','skillId','pepAtLeast','attackerPips','has','attackerDebuffed','tgtWeak','allyStands','jumped','attackerFast','flavorOrAoe','roundAtMost','tgtHas','twoFlavor','lastHit','inFront','selfPipsBelow','afterAlly','tgtDrenchedOrBare','skillFlavorAny'];
// A foe's Pet Peeves right now: its own, plus any a status forces on it for a while (Masterpiece Portrait Makeover).
function b3Peeves(u) {
  let out=u.peeves;
  for(const id in u.st) { const p=B3_STATUS[id].peeve; if(p) out=out.concat(p.filter(f=>!out.includes(f))); }
  return out;
}
const b3PrimeCount=u=>Object.keys(u.st).filter(id=>B3_STATUS[id].kind==='prime').length;
// Stage 19: a foe is "weak" to a unit when it is slower than that unit or carries any debuff or mark (Pizza King's Trait).
const b3TgtWeak=(u,t)=>!!t&&t.side!==u.side&&Object.keys(t.st).some(i=>i==='spooked'||i==='slow'||t.st[i].racket);   // Greased, Slow, or any debuff a Racket move put on it (Pizza King, v12kitsc)
function b3ModWhen(u,m,ctx,putBy) {
  const W=m.when,c=ctx.c;
  for(const k in W) {
    if(k==='flavor') { if(ctx.fl!==W.flavor) return false; }
    else if(k==='flavorAny') { if(!W.flavorAny.includes(ctx.fl)) return false; }                          // stage 22 (chapter 20): the hit's flavor is one of these (the Blue Lens)
    else if(k==='phaseAtMost') { if(!((u.phase||1)<=W.phaseAtMost)) return false; }                      // the holder is in this phase or an earlier one (the lenses stop cutting in phase 3)
    else if(k==='notBasic') { if(!ctx.a||(c&&c.skill&&c.skill.slot==='basic')) return false; }
    else if(k==='by') { if(!(W.by==='otherAlly'&&ctx.a&&ctx.a.side==='party'&&ctx.a.key!==putBy)) return false; }
    else if(k==='steppingIn') { const I=c&&c.inter&&c.inter[u.key],p=I&&b3Unit(c.F,I.forKey); if(!p||!(p.hp<=p.maxHp*W.steppingIn)) return false; }
    else if(k==='allySkill') { const S=ctx.skill; if(!S||S.slot==='basic'||!['ally','family','ko_ally','adjacent_allies','ally_pair','family_or_ko'].includes(S.target)) return false; }
    else if(k==='peeveOrPrime') { const t=ctx.t; if(!t||!(b3Peeves(t).includes(ctx.fl)||b3PrimeCount(t)>0)) return false; }
    else if(k==='skillPep') { const S=ctx.skill; if(!S||S.slot==='basic'||S.slot==='cap'||!(S.pep<=W.skillPep)) return false; }
    else if(k==='basic') { const S=ctx.skill; if(!S||S.slot!=='basic') return false; }
    else if(k==='shielded') { if(!(b3ShieldTotal(u)>0)) return false; }
    else if(k==='aoe') { if(!(c&&c.tags&&c.tags.includes('aoe'))) return false; }
    else if(k==='skillFlavor') { const S=ctx.skill; if(!S||!S.flavor.includes(W.skillFlavor)) return false; }
    else if(k==='supportSkill') { if(!b3IsSupport(ctx.skill)) return false; }
    else if(k==='oncePerRound') { const F=ctx.F; if(!F||u.used['pr:'+W.oncePerRound]===F.round) return false; }
    else if(k==='tagsAny') { if(!(c&&c.tags&&W.tagsAny.some(t=>c.tags.includes(t)))) return false; }
    else if(k==='skillId') { const S=c&&c.skill; if(!S||S.id!==W.skillId) return false; }                      // stage 19: the move in progress is this one (Triple-Threat Encore Finale)
    else if(k==='pepAtLeast') { if(!(u.pep>=W.pepAtLeast)) return false; }                                   // the holder has this much Pep right now (Upside-Down Pilot Wings)
    else if(k==='attackerPips') { const a=ctx.a; if(!a||!a.maxPips||!(a.pips<a.maxPips*W.attackerPips)) return false; }   // the attacker has less than this share of its Composure left (Too Loud for Secrets)
    else if(k==='has') { if(![].concat(W.has).some(i=>u.st[i])) return false; }                              // the holder wears one of these statuses (Did You Eat?)
    else if(k==='attackerDebuffed') { const a=ctx.a; if(!a||!Object.keys(a.st).some(i=>['debuff','mark'].includes(B3_STATUS[i].kind))) return false; }   // Late-Night Box Stack
    else if(k==='tgtWeak') { if(!b3TgtWeak(u,ctx.t)) return false; }                                          // the target is Greased, Slow, or carries a debuff a Racket move put on it (Never Met a Bad Slice)
    else if(k==='attackerFast') { const a=ctx.a; if(!a||!(b3Stat(a,'spd')>b3Stat(u,'spd')||b3HasFlag(a,'airborne'))) return false; }   // the attacker is faster than the holder, or Airborne (Greased)
    else if(k==='jumped') { if(!((u.jumped||0)>=W.jumped)) return false; }                                   // the holder has leapt past this many icons on the turn bar since its last turn (Choreographed Momentum)
    else if(k==='allyStands') { const F=ctx.F; if(!F||!b3Live(F,u.side).some(o=>o!==u&&o.id===W.allyStands)) return false; }   // stage 22: a monster of this id stands on the holder's side (a boss's helper link)
    else if(k==='flavorOrAoe') { if(!(ctx.fl===W.flavorOrAoe||(c&&c.tags&&c.tags.includes('aoe')))) return false; }   // v12ledger: this flavor, or any area attack (Surge Protector)
    else if(k==='roundAtMost') { const F=ctx.F; if(!F||!(F.round<=W.roundAtMost)) return false; }              // v12pins: only in the first rounds of a fight (Chalk Slate: Skills in round 1 cost 1 Pep less)
    else if(k==='tgtHas') { const t=ctx.t; if(!t||!t.st[W.tgtHas]) return false; }                           // v12pins: the hit's target carries this status (Wallflower Corsage: Dazzled)
    else if(k==='twoFlavor') { const S=c&&c.skill; if(!S||!S.flavor||S.flavor.length<2) return false; }      // v12pins: the move has two flavors (Porcelain Teacup)
    else if(k==='lastHit') { const S=c&&c.skill,n=S?b3HitsOf(u,S):1; if(!(S&&n>1&&(c.hitNo||0)===n-1)) return false; }   // v12pins: the hit landing is the last of a multi-hit move (Tasting Spoon)
    else if(k==='inFront') { const F=ctx.F; if(!F||b3EffRow(F,u)!=='front') return false; }                  // v12bondsc: the holder stands in the Front row (pair 34's aura)
    else if(k==='selfPipsBelow') { if(!u.maxPips||!(u.pips<u.maxPips*W.selfPipsBelow)) return false; }       // v12bondsc: the holder has less than this share of its own Composure left (pair 19: a foe below 50%)
    else if(k==='afterAlly') { const F=ctx.F,L=F&&F.turnLog,p=L&&L.length>1?b3Unit(F,L[L.length-2]):null; if(!p||p===u||p.side!==u.side) return false; }   // v12bondsc: the turn before this one was another member of the holder's side (pair 15: acting back-to-back)
    else if(k==='tgtDrenchedOrBare') { const t=ctx.t; if(!t||!(t.st.drenched||b3BuffCount(t)===0)) return false; }   // v12bondsc: the target is Drenched or wears no buff (pair 29)
    else if(k==='skillFlavorAny') { const S=ctx.skill||(c&&c.skill); if(!S||!(S.flavor||[]).some(f=>W.skillFlavorAny.includes(f))) return false; }   // v12bondsc: the move has one of these flavors (pair 23: Clobber and Racket)
    else if(k==='tgtBelow') { const t=ctx.tgt; if(!t||t.side!==u.side||t.ko||!(t.hp<t.maxHp*W.tgtBelow)) return false; }
    else throw new Error('Battle 3 mod condition not built yet: '+k);
  }
  return true;
}
// A Support Skill: a Skill (not a Basic) that deals no damage and builds no Portable Counter of its own (stage 10: Nap-Window Efficiency,
// Measure Twice Cut Once, Olivia's Cadence reset).
const b3IsSupport=S=>!!S&&S.slot!=='basic'&&!S.power&&!(S.effects||[]).some(e=>e.op==='counter');
// How many hits a move lands: its `hits`, or for a move with `hitsBy` (Olivia's Rope Skills) `base` plus `per` for each point of its Cadence, up to `max`.
const b3HitsOf=(u,S)=>S.hitsBy?Math.min(S.hitsBy.max,S.hitsBy.base+S.hitsBy.per*(u.counters[S.hitsBy.counter]||0)):Math.max(1,S.hits||1);
const b3BuffCount=u=>Object.keys(u.st).filter(id=>B3_STATUS[id].kind==='buff').length;
function b3Mods(u,stat,ctx) {
  const out={};
  const add=(m,stId)=>{ if(m.stat!==stat) return; let v=m.v;
    if(m.when) { if(!(ctx||m.selfWhen)||!b3ModWhen(u,m,ctx||{},stId?u.st[stId].src:null)) return; if(stId&&ctx) v*=b3RelayMod(ctx.c,u,stId); }   // v12bondsc: `selfWhen` marks a mod whose condition looks only at the holder (a shield up), so it counts with no ctx (Speed)
    if(m.per&&m.per.buffs) v*=Math.min(m.per.max==null?99:m.per.max,b3BuffCount(u));   // Trophy-Shelf Ego: once for each different buff
    else if(m.per) { v*=Math.min(m.per.max==null?99:m.per.max,u.counters[m.per.counter]||0); if(m.per.spend&&v&&ctx&&ctx.c) (ctx.c.spend=ctx.c.spend||{})[u.key+':'+m.per.counter]=true; }
    if(stId&&u.st[stId].mult) v*=u.st[stId].mult;   // a doubled buff (Baxter Hill Longboard Express)
    out[m.kind]=(out[m.kind]||0)+v; };
  for(const id in u.st) { if(ctx&&ctx.pierce&&stat==='reduce'&&B3_STATUS[id].kind==='stance') continue; for(const m of B3_STATUS[id].mods) add(m,id); }   // stage 19: a piercing hit ignores a Guard Stance
  for(const m of u.mods) add(m,null);
  // A shield may carry mods from whoever put it on (Mint-Condition Backup): they count once each while any such shield is up.
  if(u.shields.length) { const seen={}; for(const sh of u.shields) for(const m of (sh.mods||[])) if(m.stat===stat&&!seen[m.kind]) { seen[m.kind]=true; out[m.kind]=(out[m.kind]||0)+m.v; } }
  return out;
}
const b3Sum=(u,stat,ctx)=>{ const M=b3Mods(u,stat,ctx); let s=0; for(const k in M) s+=M[k]; return s; };
const b3Mult=(u,stat,ctx)=>{ const M=b3Mods(u,stat,ctx); let m=1; for(const k in M) m*=Math.max(0,1+M[k]); return m; };
// The Base Recovery of a move for the unit using it: the slot's number, times what its Quirks say about that kind of move
// (stat 'moveRec': Ultra-Rare Limited Edition). Fatigue and the like change every Recovery and are applied in b3WaitFor.
const b3MoveRec=(F,u,S)=>(S.over?Math.max(1,S.rec+b3Sum(u,'overRec'))*b3Mult(u,'moveRec',{skill:S,F}):(S.rec!=null?S.rec:B3_RULES.recovery[S.slot])*b3Mult(u,'moveRec',{skill:S,F}));   // v12overpep: an Overpepped Skill waits its own 110 (an item's `overRec` mod takes some off)   // a Skill may print its own Base Recovery in `rec` (Longboard Push & Carve)
// Attack, Defense or Speed with every mod applied. A crack is a battle-long cut of base Defense, 25% at most in total (spec 2.4).
// Pressed Against Your Shins (Nara, stage 9c, `custom:'shins'`): her Attack also grows by `share` of the Speed bonuses she wears (the
// positive Speed mods of her statuses and Quirks, not her Lean).
const b3SpdBuff=u=>{ const M=b3Mods(u,'spd'); let s=0; for(const k in M) if(M[k]>0) s+=M[k]; return s; };
const b3StatPlain=(u,stat)=>u[stat]*(stat==='def'?1-u.crack:1)*b3Mult(u,stat)*(stat==='atk'&&u.custom&&u.custom.shins?1+u.custom.shins.share*b3SpdBuff(u):1);
// Pace-Partner Run (Amy, stage 10): a status with the `paceRun` flag carries a Speed VALUE (`v`, Amy's Speed when she called them). Their Speed is
// raised to it and never lowered by it.
function b3Stat(u,stat) { const v=b3StatPlain(u,stat); if(stat!=='spd') return v;
  let best=v; for(const id in u.st) if(u.st[id].v!=null&&(B3_STATUS[id].flags.includes('paceRun')||B3_STATUS[id].flags.includes('matchSpd'))) best=Math.max(best,u.st[id].v); return best; }   // v12bondsc: matchSpd (pair 22's aura) raises Speed to the fastest ally's, the way a Pace-Partner Run does
// Damage dealt. `extra` is {kind: amount} from the move itself. Bonuses are capped at +100% in total (spec 2.4); penalties are not.
function b3OutMult(u,extra,ctx) {
  const M=b3Mods(u,'out',ctx); for(const k in (extra||{})) M[k]=(M[k]||0)+extra[k];
  let up=1,down=1; for(const k in M) { if(M[k]>=0) up*=1+M[k]; else down*=Math.max(0,1+M[k]); }
  return Math.min(1+B3_RULES.caps.outBonus,up)*down;
}
// Damage taken: penalties of the "takes +X%" kind add together; reductions add together up to the 60% cap.
// `extra` is a reduction that belongs to this one hit (an intercept's "-35% damage").
const b3TakenMult=(u,extra,ctx)=>(1+Math.max(0,b3Sum(u,'taken',ctx)))*(1-Math.min(B3_RULES.caps.reduction,Math.max(0,b3Sum(u,'reduce',ctx)+(extra||0))));
// Evasion. Nervous Vibrations (Nara, stage 9c, `custom:'nervous'`) adds `per` for every Pep she is holding, up to `max`, and only `wide`
// of that against an attack that reaches the whole family (wide: the hit is part of a party-wide act).
const b3Evasion=(u,wide,ctx)=>{ let e=b3Sum(u,'eva',ctx); const n=u.custom&&u.custom.nervous;
  if(n&&u.pep!=null) e+=Math.min(n.max,n.per*u.pep)*(wide?n.wide:1);
  return Math.min(B3_RULES.caps.evasion,Math.max(0,e)); };
const b3MissChance=u=>Math.min(1,Math.max(0,-b3Sum(u,'acc')));
const b3HasFlag=(u,flag)=>Object.keys(u.st).some(id=>B3_STATUS[id].flags.includes(flag));
// Front or Back as the rules see it: a Back-row unit with nobody standing in Front counts as Front (bestiary 1.1).
// Stage 22 (chapter 19) Wall Perch (`D.perch`): the Mail-Chute Courier stays in the Back row even with no monster in Front.
function b3EffRow(F,u) { return u.row==='back'&&((u.D&&u.D.perch)||b3Live(F,u.side).some(o=>o.row!=='back'))?'back':'front'; }
// Neighbouring slots on the same side.
const b3Adjacent=(F,u)=>b3Live(F,u.side).filter(o=>Math.abs(o.slot-u.slot)===1);

// ---------- Statuses ----------
// A fresh one applied during the carrier's own turn does not count that turn (so "1t" on yourself lasts until your next turn ends).
// A buff turned against its carrier (the `invert` op): a debuff row with the buff's own numbers reversed, made once and kept.
function b3InvertRow(id) {
  const rid='inv_'+id; if(B3_STATUS[rid]) return rid; const S=B3_STATUS[id];
  B3_STATUS[rid]={id:rid,name:'Inverted '+S.name,kind:'debuff',group:null,dur:S.dur,mods:S.mods.map(m=>Object.assign({},m,{v:-m.v})),flags:[],inverted:true,short:'INVERTED',color:'#c06080',weight:S.weight,
    desc:S.name+' turned against it: the same numbers, the other way round.'};
  return rid;
}
function b3AddStatus(F,u,id,o) {
  const S=B3_STATUS[id]; if(!S) throw new Error('Battle 3 has no status called '+id);
  const had=u.st[id],src=o&&o.src;
  // A Prime lasts longer when whoever puts it on carries a `primeTurns` mod (Permanent Marker).
  const more=S.kind==='prime'&&src&&!(o&&o.n)?Math.max(0,Math.round(b3Sum(src,'primeTurns'))):0;
  u.st[id]={id,n:((o&&o.n)||S.dur.n)+more,unit:S.dur.unit,src:src?src.key:null,atk:src?b3Stat(src,'atk'):0,at:had?had.at:F.stamp++,skip:F.acting===u,v:o&&o.v!=null?o.v:null};
  delete u.stripped[id];
  return !had;
}
function b3EndStatus(F,u,id,why) {
  if(!u.st[id]) return false; delete u.st[id]; if(why==='strip') u.stripped[id]=true;
  // Encore Poise (Grace, stage 19, `custom:'encore'`): a one-attack buff that runs out after it fired leaves half its bonus for one more turn (the status row's `echo`).
  if((why==='time'||why==='used')&&u.custom&&u.custom.encore&&B3_STATUS[id].echo&&B3_STATUS[B3_STATUS[id].echo]) b3AddStatus(F,u,B3_STATUS[id].echo,{src:u});
  if(id==='toasty'&&u.st.five_alarm) delete u.st.five_alarm;   // Five-Alarm Burn is Toasty turned up: it ends with it (1989 Pickle-Jar Bomb)
  return true;
}
// The 3 icons a unit shows (spec 2.8): its Prime, its strongest debuff, its strongest buff.
function b3Icons(u) {
  const ids=Object.keys(u.st),pick=kinds=>ids.filter(id=>kinds.includes(B3_STATUS[id].kind)).sort((a,b)=>B3_STATUS[b].weight-B3_STATUS[a].weight||u.st[a].at-u.st[b].at)[0];
  return [pick(['prime']),pick(['debuff','mark']),pick(['buff','stance'])].filter(Boolean);
}

// Everything a unit carries, for the full list the player opens by tapping it: statuses, shields, counters and the hazards
// on its side's floor. Rows: {name, short, color, kind, left (text), desc}.
// `left` is the whole phrase the screen prints ("2 turns left", "until its next turn").
function b3Carried(F,u) {
  const turns=n=>n+(n===1?' turn':' turns')+' left',rows=[];
  // Composure, a wound-up act and a Mark come first: they are what the player plans around.
  if(u.maxPips) rows.push({name:'Composure',short:u.pips+' OF '+u.maxPips,color:'#ffd27a',kind:'pips',left:u.pipLock?'locked':'',
    desc:'Pet Peeve hits and Detonations knock pips off, 3 at most in one action. At 0 it is Flustered: it loses a wound-up attack and any stance, falls back on the turn bar and takes 35% more damage until its next turn.'});
  if(u.charge) { const m=u.mark&&b3Unit(F,u.mark);
    rows.push({name:'Winding up '+u.charge.name,short:'!!',color:'#ff8f80',kind:'charge',left:'next turn',
      desc:'It lands on its next turn'+(m?', aimed at '+m.name:'')+'. A Break cancels it, and so does a Skill that interrupts.'}); }
  for(const f of F.foes) if(f.mark===u.key&&b3Alive(f)) rows.push({name:'Marked',short:'MARKED',color:'#ff8f80',kind:'marked',left:'next turn',
    desc:f.name+(f.charge?' will use '+f.charge.name+' on '+u.name:' is aiming at '+u.name)+' on its next turn. A Mark cannot be cleansed.'});
  if(u.stance&&u.D&&u.D.stances) { const S=u.D.stances[u.stance],fl=a=>a.map(x=>(B3_FLAVORS[x]&&B3_FLAVORS[x].name)||x).join(' and ');
    rows.push({name:S.name,short:'LENS',color:'#9ec9ff',kind:'lens',left:'swaps next round',
      desc:'Pet Peeves '+fl(S.peeves)+'. Resists '+fl(S.resists)+'. It swaps lens at every round divider and on Rack Focus. A Break or a cleanse cannot hold it.'}); }
  if(u.stamp&&u.D&&u.D.redact) { const nm=(B3_FLAVORS[u.stamp]&&B3_FLAVORS[u.stamp].name)||u.stamp;
    rows.push({name:'REDACTED: '+nm,short:'REDACTED',color:'#d85a4a',kind:'lens',left:'until the next round',
      desc:'Attacks of only '+nm+' do half damage and take no Composure pips, and the attacker loses 1 Pep after the action. A move with two flavors loses only its '+nm+' half. A Break tears the stamp down. Rotate flavors.'}); }
  // A family member's Vibes come next: the Main Vibe with its Rank and Lean, and the Pocket Vibe.
  if(u.side==='party'&&u.casual&&B3_VIBES[u.vibe]) {   // Casual Mode (engine/b3-progress.js, v12ledger): the Main Vibe's Lean, Basic, Core Skills and Capstone, every Trait, 3 MINOR skills from the other two Vibes
    const V=B3_VIBES[u.vibe],Ln=B3_LEANS[u.lean];
    rows.push({name:'Casual Mode',short:'CASUAL',color:'#c9e6a8',kind:'vibe',left:(Ln?Ln.name+' Lean':''),desc:'Casual Mode: '+V.name+' is the Primary Vibe, every Trait is on'+(u.pocketSkills.length?', and the Secondary Vibe moves are '+u.pocketSkills.map(s=>B3_SKILLS[s].name).join(', ')+'.':'.')});
    for(const t of u.traits) { const T=B3_TRAITS[t]; if(T&&!T.soon) rows.push({name:T.name,short:'TRAIT',color:'#c9e6a8',kind:'trait',left:'',desc:T.desc}); }
    for(const q of u.quirks) { const Q=B3_QUIRKS[q]; if(Q&&!Q.soon) rows.push({name:Q.name,short:'QUIRK',color:'#c9e6a8',kind:'quirk',left:'',desc:Q.desc}); } }
  else if(u.side==='party'&&u.lean&&B3_VIBES[u.vibe]) { const V=B3_VIBES[u.vibe],P=u.pocket&&B3_VIBES[u.pocket],Ln=B3_LEANS[u.lean];
    rows.push({name:V.name,short:'RANK '+u.rank,color:'#c9e6a8',kind:'vibe',left:Ln.name+' Lean',
      desc:'Primary Vibe: '+Ln.desc+'.'+(P?' Secondary Vibe: '+P.name+(u.pocketSkills.length?' ('+u.pocketSkills.map(s=>B3_SKILLS[s].name).join(', ')+').':', which adds no Skill yet.'):'')});
    // The Trait and the equipped Quirks whose rules are written, so the player can read what is working for this family member.
    const T=B3_TRAITS[u.trait]; if(T&&!T.soon) rows.push({name:T.name,short:'TRAIT',color:'#c9e6a8',kind:'trait',left:'',desc:T.desc});
    for(const q of u.quirks) { const Q=B3_QUIRKS[q]; if(Q&&!Q.soon) rows.push({name:Q.name,short:'QUIRK',color:'#c9e6a8',kind:'quirk',left:'',desc:Q.desc}); } }
  const ids=Object.keys(u.st).sort((a,b)=>B3_STATUS[b].weight-B3_STATUS[a].weight||u.st[a].at-u.st[b].at);
  for(const id of ids) { const S=B3_STATUS[id],s=u.st[id];
    rows.push({name:S.name,short:S.short,color:S.color,kind:S.kind,left:s.unit==='round'?s.n+(s.n===1?' round':' rounds')+' left':s.unit==='begin'?'until its next turn':s.unit==='srcBegin'?'until '+((b3Unit(F,s.src)||{}).name||'their')+'\u2019s next turn':turns(s.n),desc:S.desc}); }
  for(const sh of u.shields) rows.push(b3ShieldRow(sh,turns(sh.n)));
  for(const k in u.counters) if(u.counters[k]) { const I=u.counterInfo[k];
    rows.push({name:I?I.name:k,short:String(u.counters[k]),color:'#fff1cb',kind:'counter',left:'',desc:'Built up: '+u.counters[k]+(I&&I.max?' of '+I.max:'')+'.'}); }
  if(u.crack) rows.push({name:'Cracked',short:'CRACKED',color:'#e6b08a',kind:'debuff',left:'this fight',desc:'Defense is cut by '+Math.round(u.crack*100)+'% for the rest of the fight.'});
  for(const hz of F.hazards) if(hz.side===u.side) { const H=B3_HAZARDS[hz.id];
    const unit=H.vessel?(hz.uses===1?' hit':' hits'):(hz.uses===1?' slip':' slips');
    rows.push({name:H.name,short:H.short,color:H.color,kind:'hazard',left:(hz.uses<90?hz.uses+unit+', ':'')+hz.rounds+(hz.rounds===1?' round':' rounds')+' left',desc:H.desc}); }
  return rows;
}

// ---------- Shields, healing, knock-outs (spec 2.4 and 2.9) ----------
// A shield soaks damage before HP. All the shields on one unit hold 40% of its Max HP at most; a shield lasts 3 of its turns.
const b3ShieldTotal=u=>u.shields.reduce((s,x)=>s+x.amt,0);
function b3AddShield(F,u,amt,o) {
  if(!b3Alive(u)) return 0;
  const room=Math.max(0,Math.round(u.maxHp*B3_RULES.caps.shield)-b3ShieldTotal(u)),got=Math.min(room,Math.max(0,Math.round(amt)));
  if(got>0) { const sh={amt:got,n:(o&&o.n)||B3_RULES.shieldTurns,src:o&&o.src?o.src.key:null,skip:F.acting===u,mods:o&&o.src&&o.src.shieldMods&&o.src.shieldMods.length?o.src.shieldMods:null};
    if(o&&o.reflect) sh.reflect=o.reflect;   // v12bondsb: a reflective shield throws that share of what it soaks back at the attacker (b3GlazeReflect)
    if(o&&o.clay) b3ClayBorn(sh,o.src);   // a clay shield of TNB's (engine/b3-custom.js)
    u.shields.push(sh); }
  return got;
}
function b3Heal(F,u,amt) { if(!b3Alive(u)) return 0; const before=u.hp; u.hp=Math.min(u.maxHp,u.hp+Math.max(0,Math.round(amt))); return u.hp-before; }
// Back on their feet at a share of Max HP. They rejoin the turn bar the way a newcomer arrives (spec 2.1): 100 x 100 / Speed ticks.
function b3Revive(F,u,pct) {
  if(!u.ko) return false;
  u.ko=false; u.hp=Math.max(1,Math.round(u.maxHp*pct)); u.wait=b3WaitFor(F,u,B3_RULES.arrive); u.pri=0;
  return true;
}
// Portable Counters (Oven Temp, Reps, Tally...): a number per unit, 0 up to its max.
function b3Counter(u,id,n,max) { const v=Math.max(0,Math.min(max==null?99:max,(u.counters[id]||0)+n)); u.counters[id]=v; return v; }

// ---------- Pep (spec 2.3): the only way Pep changes ----------
// source 'basic' (the unit's own Basic Action) and 'cost' are free of the refund cap; every other gain counts toward +3 a round.
function b3Pep(F,u,n,source) {
  if(u.pep==null||!n) return 0;
  const P=B3_RULES.pep,before=u.pep;
  if(n>0&&source!=='basic') { n=Math.min(n,Math.max(0,P.refundCap-u.pepRound)); u.pepRound+=n; }
  u.pep=Math.max(P.min,Math.min(P.max,u.pep+n));
  return u.pep-before;
}
// A Skill never costs less than the floor (1). Mods of stat 'cost' (New Game Plus) change the number first; a Basic costs 0.
// O (a choice from b3Options) lets a cost that depends on the target count (First-Ring Pickup). With no O the answer is the
// cheapest the move can be for any choice, so the menu and b3CanUse show the best case.
function b3Cost(F,u,S,O) {
  if(F.grant&&F.grant.key===u.key&&F.grant.free) return 0;
  if(!(S.pep>0)) return 0;
  const at=t=>Math.max(B3_RULES.pep.costFloor,S.pep+b3Sum(u,'cost',{skill:S,tgt:t,F})),one=o=>o.units.length===1?o.units[0]:null;
  if(O) return at(one(O));
  if(u.mods.some(m=>m.stat==='cost'&&m.when&&m.when.tgtBelow!=null)) { const os=b3Options(F,u,S).filter(o=>!o.no); if(os.length) return Math.min(...os.map(o=>at(one(o)))); }
  return at(null);
}

// ---------- What a unit can do ----------
// The Basic, the Skills, and Pick-Me-Up while a family member is knocked out (spec 2.9).
// While a granted action waits for this unit (F.grant), the list is only what the grant allows.
const b3Skills=(F,u)=>F.grant&&F.grant.key===u.key?b3GrantSkills(F,u,F.grant):[u.basic,...u.skills,...(u.side==='party'&&F.party.some(p=>p.ko)?['pick_me_up']:[])].map(id=>b3ForkFor(u,B3_SKILLS[id]));   // v12ledger: each with this unit's fork path on
// The Skills a grant lets this unit take: its own Skills (and Pick-Me-Up) that cost G.maxPep or less and have someone to be
// used on. Never a Grand Capstone; the Basic only when the grant says `basic:true` (Burpee Blitz, stage 10).
function b3GrantSkills(F,u,G) {
  return [...(G.basic?[u.basic]:[]),...u.skills,...(u.side==='party'&&F.party.some(p=>p.ko)?['pick_me_up']:[])].map(id=>b3ForkFor(u,B3_SKILLS[id]))
    .filter(S=>S.slot!=='cap'&&(G.basic||S.slot!=='basic')&&S.pep<=G.maxPep&&b3Options(F,u,S).some(o=>!o.no));
}
function b3CanUse(F,u,S) {
  if(!S) return {ok:false,why:'That move is not built yet.'};
  // Skill Lock (a Mental status from a monster): the Skills that come from the Pocket Vibe cannot be used. The Basic and the Main Vibe's Skills can.
  if(u.pocketSkills&&u.pocketSkills.includes(S.id)&&b3HasFlag(u,'skillLock')) return {ok:false,why:u.name+' is Skill Locked: the Secondary Vibe Skills cannot be used.'};
  if(S.needs&&!((u.counters[S.needs.counter]||0)>=S.needs.min)) return {ok:false,why:S.name+' needs '+S.needs.min+' or more '+((u.counterInfo[S.needs.counter]&&u.counterInfo[S.needs.counter].name)||S.needs.counter)+'.'};   // stage 19: Leviathan
  const c=b3Cost(F,u,S);
  if(S.cooldown&&u.cd[S.id]>F.round) return {ok:false,why:S.name+' needs a rest. '+u.name+' can use it again in round '+u.cd[S.id]+'.'};
  if(c>u.pep) return {ok:false,why:'Not enough Pep. '+S.name+' costs '+c+'. '+u.name+' has '+u.pep+'.'};
  if(!b3Options(F,u,S).some(o=>!o.no)) return {ok:false,why:'Nobody to use that on right now.'};
  return {ok:true,why:''};
}
// The choices a move offers: [{key, label, units, no}]. `no` is the reason a choice is greyed out.
function b3Options(F,u,S) {
  const foes=b3Live(F,b3Other(u.side)),mates=b3Live(F,u.side);
  // SEE ME (`foeTaunt`): while it lasts, a single-target attack can only aim at the monster that put it on (if that monster still stands).
  if(S.target==='foe') { const tid=Object.keys(u.st).find(i=>B3_STATUS[i].flags.includes('foeTaunt')),tu=tid&&b3Unit(F,u.st[tid].src),only=tu&&tu.side==='foe'&&foes.includes(tu)?[tu]:foes;
    return only.map(f=>({key:f.key,label:f.name,units:[f]})); }
  if(S.target==='ally') {
    const moves=S.effects.some(e=>e.op==='place'),gr=S.effects.find(e=>e.op==='grant');
    return mates.filter(m=>m!==u).map(m=>({key:m.key,label:m.name,units:[m],ally:true,no:moves&&m.placed?m.name+' was already moved this round.':
      gr&&m.granted>=B3_RULES.grantedPerRound?m.name+' already had a free action this round.':
      gr&&!b3GrantSkills(F,m,gr).length?m.name+' has no Skill that costs '+gr.maxPep+' Pep or less to use right now.':''}));
  }
  if(S.target==='family') return mates.map(m=>({key:m.key,label:m.name,units:[m],ally:true}));   // anyone in the family, the user included
  if(S.target==='self') return [{key:u.key,label:u.name,units:[u],ally:true}];
  // battlecmd1, bag items (engine/b3-command.js): a heal reaches a family member who is hurt (Nara eats only dog-safe food), a Pep item one below full Pep,
  // a party item everyone standing at once.
  if(S.target==='item_hurt') return mates.map(m=>({key:m.key,label:m.name,units:[m],ally:true,no:m.hp>=m.maxHp?B3_FORECAST.itFull.replace('{n}',m.name):S.dogOk===false&&m.id==='nara'?B3_FORECAST.itDog.replace('{n}',m.name):''}));
  if(S.target==='item_pep') return mates.filter(m=>m.pep!=null).map(m=>({key:m.key,label:m.name,units:[m],ally:true,no:m.pep>=B3_RULES.pep.max?B3_FORECAST.itPepFull.replace('{n}',m.name):''}));
  if(S.target==='all_family') return mates.length?[{key:'*',label:B3_FORECAST.itEveryone,units:mates,ally:true}]:[];
  // Either a monster or a family member (the user included): Baby-Wipe Swipe. A monster picked gets the Skill's `effects`, a family member its `allyEffects`.
  if(S.target==='either') return [...foes.map(f=>({key:f.key,label:f.name,units:[f]})),...mates.map(m=>({key:m.key,label:m.name,units:[m],ally:true}))];
  // Two family members: the one picked and whoever else in the family has the smallest share of HP left (Warm-Blanket Triage Ward).
  if(S.target==='ally_pair') return mates.map(m=>{ const o=mates.filter(x=>x!==m).sort((x,y)=>x.hp/x.maxHp-y.hp/y.maxHp||x.slot-y.slot).slice(0,S.pair3?2:1),units=[m,...o];   // v12ledger: `pair3` (Full Bench) takes two others
    return {key:m.key,label:units.map(x=>x.name).join(' and '),units,ally:true}; });
  // Anyone in the family, knocked out or not (To the Moon & Back revives one and heals the rest).
  if(S.target==='family_or_ko') return (u.side==='party'?F.party:F.foes).map(m=>({key:m.key,label:m.name+(m.ko?' (knocked out)':''),units:[m],ally:true}));
  if(S.target==='ko_ally') return (u.side==='party'?F.party:F.foes).filter(m=>m.ko).map(m=>({key:m.key,label:m.name,units:[m],ally:true}));
  if(S.target==='adjacent_allies') { const adj=b3Adjacent(F,u); return adj.length?[{key:'*',label:adj.map(m=>m.name).join(' and '),units:adj,ally:true}]:[]; }
  if(S.target==='field') return foes.length?[{key:'*',label:'The monsters\u2019 floor',units:foes}]:[];
  // One row of monsters (Vacuum-Cleaner Bolt!): a choice for each row that has someone standing in it. It hits like an AoE (spec 2.4: "all foes or a row").
  if(S.target==='foe_row'&&S.widen&&(u.counters[S.widen.counter]||0)>=S.widen.min) return foes.length?[{key:'*',label:'All monsters',units:foes}]:[];   // stage 19: Trophy Striper Haul reaches every monster at Tally 2 or more
  if(S.target==='foe_row') { const out=[];
    for(const row of ['front','back']) { const L=foes.filter(f=>b3EffRow(F,f)===row); if(L.length) out.push({key:'row:'+row,label:(row==='front'?'Front row: ':'Back row: ')+L.map(f=>f.name).join(', '),units:L}); }
    return out; }
  // v12overpep: the whole family in one choice (Overpep widens a pair or a few allies to everyone; the user is in it).
  if(S.target==='whole_family') return mates.length?[{key:'*',label:'The whole family',units:mates,ally:true}]:[];
  // v12overpep: the Front Row (Overpep turns some one-target Skills into a sweep of the front); with nobody in Front the Back row is what stands.
  if(S.target==='foe_front') { const fr=foes.filter(f=>b3EffRow(F,f)==='front'),L=fr.length?fr:foes; return L.length?[{key:'*',label:(fr.length?'Front row: ':'Back row: ')+L.map(f=>f.name).join(', '),units:L}]:[]; }
  if(S.target==='random_foes'||S.target==='all_foes') return foes.length?[{key:'*',label:S.target==='all_foes'?'All monsters':'Random monsters',units:foes}]:[];
  throw new Error('Battle 3 target kind not built yet: '+S.target);
}

// ---------- The simple player ----------
// Picks one move and one target for a party member. No randomness. The simulator plays whole fights with it, and Rose Mode's
// recommended move (stage 7) will ask it too, so there is one piece of code to keep right.
// `only` (optional) narrows the moves it may pick from: only(S) is true for a move it may use.
function b3Auto(F,u,only) {
  let best=null;
  for(const S of b3Skills(F,u)) {
    if((only&&!only(S))||!b3CanUse(F,u,S).ok) continue;
    for(const O of b3Options(F,u,S)) { if(O.no) continue; const sc=b3AutoScore(F,u,S,O); if(!best||sc>best.sc+1e-9) best={skill:S.id,target:O.key,sc}; }
  }
  return best;
}
// Scores are in "damage worth": a move that deals no damage is scored by the damage it should cause or save.
function b3AutoScore(F,u,S,O) {
  const R=B3_RULES,tier=typeof S.power==='number'?S.power:R.power[S.power]||0,cost=b3Cost(F,u,S,O),foes=b3Live(F,b3Other(u.side));
  const std=t=>b3Stat(u,'atk')*100/(100+b3Stat(t,'def')),has=op=>S.effects.find(e=>e.op===op);
  let sc=-1.5*cost+(S.slot==='basic'?3:0);
  // Baby-Wipe Swipe picked on a family member: worth the HP it gives back and the minor debuff it clears, and nothing on someone who needs neither.
  if(S.target==='either'&&O.ally) { const t=O.units[0],got=Math.min(t.maxHp-t.hp,t.maxHp*R.heal.small),
      bad=Object.keys(t.st).filter(id=>B3_STATUS[id].kind==='debuff'&&B3_STATUS[id].weight<=4).length;
    return sc+(t.hp/t.maxHp<.7||bad?got*.5+bad*4+(t.hp/t.maxHp<.35?10:0):-99); }
  // Damage that rides on a move's own effects aimed at every monster, now or later (a wave that follows a heal).
  const wave=(list)=>{ let w=0; for(const e of list||[]) { if(e.op==='damage'&&e.power!=null&&e.to==='foes') w+=foes.reduce((x,t)=>x+std(t)*(typeof e.power==='number'?e.power:R.power[e.power])*(e.aoe?R.aoeShare:1)*(b3Peeves(t).includes(e.flavor[0])?R.peeve:1),0);
    if(e.op==='later') w+=wave(e.effects)*.8; } return w; };
  const wv=wave(S.effects);
  const gr=S.target==='ally'?has('grant'):null;   // a free Skill for someone else; Burpee Blitz's grant is Amy's own (scored below)
  if(gr) {
    // A free Skill for someone else: worth the best thing they could do with it (at no cost to them), plus the Pep it hands out.
    const t=O.units[0]; let best=-99;
    for(const S2 of b3GrantSkills(F,t,gr)) for(const O2 of b3Options(F,t,S2)) if(!O2.no) best=Math.max(best,b3AutoScore(F,t,S2,O2)+(gr.free?1.5*b3Cost(F,t,S2):0));
    sc+=best+3;
  } else if(tier>0) {
    const per=t=>{ let d=std(t)*tier/S.flavor.length,sum=0;
      for(const fl of S.flavor) sum+=d*(b3Peeves(t).includes(fl)?R.peeve:1)*(t.resists.includes(fl)?R.resist:1)*(t.stamp===fl?.5:1);
      return sum; };
    if(O.units.length===1) {
      const t=O.units[0],strip=has('strip'),nb=strip&&strip.all?Object.keys(t.st).filter(id=>B3_STATUS[id].kind===strip.kind).length:0;
      const bonus=has('damage')&&has('damage').bonus,d=per(t)*(1+(bonus&&bonus.per==='stripped'?nb*bonus.add:0));
      sc+=d+(d>=t.hp?20:0)+(1-t.hp/t.maxHp)*2+(S.flavor.some(fl=>b3FindDetonation(t,fl,u))?8:0)+nb*6;
      if(has('interrupt')&&t.charge) sc+=25;
      // A shell that answers the monster's next attack with a hit of its own ("Hold On, It’s Paused!"): worth most of that hit while it is not already on.
      const sh=S.effects.find(e=>e.op==='status'&&B3_STATUS[e.id]&&B3_STATUS[e.id].on&&B3_STATUS[e.id].on.actionDeclared);
      if(sh&&!t.st[sh.id]) sc+=std(t)*R.power.standard*.4;
      // Composure: each pip this move should knock off is worth a little, and the pip that Breaks is worth a lot.
      if(t.maxPips&&!t.pipLock&&t.pips>0) { const det=S.flavor.map(fl=>b3FindDetonation(t,fl,u)).find(Boolean);
        const p=Math.min(R.composure.capPerAction,(S.flavor.some(fl=>b3Peeves(t).includes(fl))?R.composure.peeve:0)+(det?det.pips:0)+(S.composure||0));
        sc+=p*3+(p>=t.pips?14:0); }
    } else {
      sc+=O.units.reduce((s,t)=>s+per(t),0)/O.units.length*(S.target==='all_foes'||S.target==='foe_row'||S.target==='foe_front'?O.units.length*(S.widened?R.overpep.share:R.aoeShare):1);
      // A move on every monster: buffs it strips, a floor it clears, the pips it should take, and a taunt while the family is hurt.
      for(const e of S.effects) if(e.op==='strip') {
        if(e.kind==='hazard') sc+=F.hazards.filter(h=>h.side===u.side).length*8;
        else for(const t of O.units) { const nb=Object.keys(t.st).filter(id=>B3_STATUS[id].kind===e.kind).length; sc+=(e.all?nb:Math.min(nb,e.n||1))*6; } }
      if(S.target==='all_foes') for(const t of O.units) if(t.maxPips&&!t.pipLock&&t.pips>0) { const det=S.flavor.map(fl=>b3FindDetonation(t,fl,u)).find(Boolean);
        const p=Math.min(R.composure.capPerAction,(S.flavor.some(fl=>b3Peeves(t).includes(fl))?R.composure.peeve:0)+(det?det.pips:0)+(S.composure||0));
        sc+=p*3+(p>=t.pips?14:0); }
      if(has('taunt')&&!b3HasFlag(u,'taunt')) sc+=b3Live(F,u.side).reduce((s,m)=>s+(m===u?0:(1-m.hp/m.maxHp)*14+(foes.some(f=>f.mark===m.key)?10:0)),0);
    }
  } else if(has('place')) sc+=4+O.units[0].wait/6;
  else if(has('revive')&&O.units[0].ko) sc+=60;
  else if(has('heal')) {
    // A heal is worth the HP it really gives back, and more on someone close to falling; clearing debuffs is worth a little.
    const t=O.units[0],h=has('heal'),pct=typeof h.pct==='number'?h.pct:R.heal[h.pct],got=Math.min(t.maxHp-t.hp,t.maxHp*pct);
    const bad=has('cleanse')?Object.keys(t.st).filter(id=>['debuff','prime','mark'].includes(B3_STATUS[id].kind)).length:0;
    sc+=got*.5+(t.hp/t.maxHp<.35?20:0)+bad*4-(got<=0&&!bad&&!wv?99:0);
  }
  else if(has('shield')) {
    // A shield on the family: a modest share of what it would soak, nothing for a family that is already wearing it.
    const sh=has('shield'),st=S.effects.find(e=>e.op==='status'),team=sh.to==='allies'?b3Live(F,u.side):O.units;
    const worth=team.reduce((s,m)=>s+Math.min(m.maxHp*sh.pct,Math.max(0,m.maxHp*R.caps.shield-b3ShieldTotal(m)))*.12,0);
    sc+=st&&team.every(m=>m.st[st.id])?-99:worth;
  }
  else if(has('status')&&O.units.every(t=>t.side===u.side)&&S.target!=='self') {
    // A buff on family members (the Ward): worth a little, more on someone who is hurt, nothing if they already wear it.
    const st=has('status'),fresh=O.units.filter(t=>!t.st[st.id]);
    sc+=fresh.length?10+fresh.reduce((s,t)=>s+(1-t.hp/t.maxHp)*16,0):-99;
  }
  else if(has('hazard')) {
    // Worth laying when nothing is on the floor and a monster has an act it would trip on.
    const H=B3_HAZARDS[has('hazard').id];
    if(H.vessel) { sc+=F.hazards.some(h=>h.id===H.id)?-99:std(foes[0])*R.power.heavy*R.aoeShare*foes.length*.5+10; return sc; }
    const n=foes.filter(f=>f.D&&f.D.acts.some(A=>H.any?b3Listed(A)&&!A.then:A.power>0&&A.tags.some(t=>H.tags.includes(t)))).length;
    sc+=F.hazards.some(h=>h.id===H.id)||!n?-99:std(foes[0])*R.power.light*Math.min(H.uses,H.any?n:n+1)+8;
  } else if(has('intercept')) {
    // Worth it by how hurt the family next to him is.
    // A Marked neighbour is about to take a wound-up hit: stepping in is worth that hit.
    const id=has('intercept').id; sc+=O.units.reduce((s,m)=>s+(m.st[id]?0:(1-m.hp/m.maxHp)*30+(foes.some(f=>f.mark===m.key)?24:0)),0);
  } else {
    // A ward: worth the hits it should answer before it runs out.
    const st=has('status'),L=st&&B3_STATUS[st.id].on&&B3_STATUS[st.id].on.afterHit,dm=L&&L.react&&L.effects.find(e=>e.op==='damage');
    if(dm&&foes.length) sc+=u.st[st.id]?-99:std(foes[0])*(typeof dm.power==='number'?dm.power:R.power[dm.power])*Math.min(2,foes.length)*.6;
  }
  if(tier<=0) sc+=wv;
  // A mini-turn Amy gives herself (Burpee Blitz at 3 or more Reps): worth about a Basic's worth of damage and its Pep.
  const sg=S.effects.find(e=>e.op==='grant'&&e.to==='self'); if(sg&&(!sg.needCounter||(u.counters[sg.needCounter.id]||0)>=sg.needCounter.min)) sc+=5;
  return sc;
}

// ---------- Data check: every row points at things that exist (the simulator runs this first) ----------
function b3CheckData() {
  const bad=[],flav=f=>(f||[]).every(x=>B3_FLAVORS[x]);
  const mods=(where,list)=>{ for(const m of (list||[])) { for(const k in (m.when||{})) if(!B3_MOD_WHEN.includes(k)) bad.push(where+': mod condition "'+k+'" not built yet');
    if(!m.stat||!m.kind||typeof m.v!=='number') bad.push(where+': a mod needs stat, kind and v'); } };
  const effects=(where,list)=>{ for(const e of (list||[])) {
    if(!B3_OP_LIST.includes(e.op)) bad.push(where+': unknown op '+e.op); else if(!B3_OPS[e.op]) bad.push(where+': op not built yet: '+e.op);
    if((e.op==='status'||e.op==='prime'||e.op==='intercept'||e.op==='taunt')&&!e.oneOf&&!B3_STATUS[e.id]) bad.push(where+': unknown status '+e.id);
    if(e.oneOf) for(const id of e.oneOf) if(!B3_STATUS[id]) bad.push(where+': unknown status '+id);
    if(e.op==='taunt'&&B3_STATUS[e.id]&&!B3_STATUS[e.id].flags.includes('taunt')) bad.push(where+': status '+e.id+' has no taunt flag');
    if(e.op==='grant'&&!(e.maxPep>0)) bad.push(where+': a grant needs maxPep');
    if(e.op==='ruckus'&&typeof e.n!=='number') bad.push(where+': a ruckus effect needs n');
    if(e.op==='intercept'&&B3_STATUS[e.id]&&!B3_STATUS[e.id].intercept) bad.push(where+': status '+e.id+' has no intercept field');
    if(e.op==='hazard'&&!B3_HAZARDS[e.id]) bad.push(where+': unknown hazard '+e.id);
    if(e.op==='splash'&&e.of&&e.of!=='dealt'&&e.of!=='standard'&&e.of!=='hit') bad.push(where+': splash "of" must be "dealt", "hit" or "standard" (or left out), not '+e.of);
    if(e.op==='damage'&&e.critPerPrime!=null&&typeof e.critPerPrime!=='number') bad.push(where+': critPerPrime must be a number');
    if(e.op==='later') { if(!Array.isArray(e.effects)||!e.name) bad.push(where+': a later effect needs a name and effects'); else effects(where+' later',e.effects); }
    if(e.op==='summon'&&!B3_FOES[e.id]) bad.push(where+': unknown foe to call '+e.id);
    if(e.op==='damage'&&e.power!=null&&(!flav(e.flavor)||(typeof e.power!=='number'&&B3_RULES.power[e.power]==null))) bad.push(where+': a damage effect with its own power needs a flavor and a known tier'); } };
  for(const id in B3_STATUS) { const S=B3_STATUS[id];
    if(S.id!==id) bad.push('status '+id+': id does not match its key');
    if(!S.desc||!S.short||!S.color) bad.push('status '+id+': needs desc, short and color (the player reads them in the status list)');
    if(!['buff','debuff','prime','stance','mark'].includes(S.kind)) bad.push('status '+id+': unknown kind '+S.kind);
    for(const h in (S.on||{})) { if(!B3_HOOKS.includes(h)) bad.push('status '+id+': unknown hook '+h); effects('status '+id,S.on[h].effects); }
    mods('status '+id,S.mods);
    if(S.tick&&!B3_FLAVORS[S.tick.flavor]) bad.push('status '+id+': unknown tick flavor');
    if(!['turn','round','begin','srcBegin'].includes(S.dur.unit)) bad.push('status '+id+': unknown duration unit '+S.dur.unit);
    if(S.peeve&&!flav(S.peeve)) bad.push('status '+id+': unknown peeve flavor'); }
  for(const id in B3_HAZARDS) { const H=B3_HAZARDS[id];
    if(H.id!==id||!H.desc||!H.short||!(H.uses>0)||!(H.rounds>0)) bad.push('hazard '+id+': needs id, desc, short, uses and rounds');
    if(!H.any&&!(H.tags||[]).length) bad.push('hazard '+id+': needs tags, or any:true'); effects('hazard '+id,H.effects); }
  for(const D of B3_DETONATIONS) { if(!B3_STATUS[D.prime]||B3_STATUS[D.prime].kind!=='prime') bad.push('detonation '+D.id+': '+D.prime+' is not a Prime'); if(!B3_FLAVORS[D.flavor]) bad.push('detonation '+D.id+': unknown flavor'); effects('detonation '+D.id,D.effects); }
  for(const k in B3_FLAVORS) { const p=B3_FLAVORS[k].prime; if(p&&!B3_STATUS[p]) bad.push('flavor '+k+': unknown Prime '+p); }
  for(const id in B3_VIBES) { const V=B3_VIBES[id],w='vibe '+id,slots=B3_RULES.skillSlots;
    if(V.id!==id) bad.push(w+': id does not match its key');
    if(!B3_CAST[V.owner]) bad.push(w+': unknown owner'); else if(!B3_CAST[V.owner].vibes.includes(id)) bad.push(w+': its owner\'s cast row does not list it');
    if(!B3_SKILLS[V.basic]||B3_SKILLS[V.basic].slot!=='basic') bad.push(w+': its Basic '+V.basic+' has no Basic row');
    if(!B3_RULES.leans[V.lean]||!B3_LEANS[V.lean]) bad.push(w+': unknown Lean');
    if(!Array.isArray(V.subtitles)||V.subtitles.length!==B3_RULES.subtitleRank.length) bad.push(w+': needs '+B3_RULES.subtitleRank.length+' Subtitles');
    if(!Array.isArray(V.skills)||V.skills.length!==slots.length) bad.push(w+': needs Skill 1 to Skill 4 and a Grand Capstone');
    else V.skills.forEach((s,i)=>{ const S=B3_SKILLS[s];
      if(!S&&!B3_SOON[s]) bad.push(w+': Skill '+s+' has neither a row nor a name in B3_SOON');
      if(S&&(S.slot!==slots[i]||S.vibe!==id)) bad.push(w+': Skill '+s+' should be slot '+slots[i]+' of this Vibe');
      if(S&&S.rank!=null&&!(Number.isInteger(S.rank)&&S.rank>=1&&S.rank<=4&&slots.slice(0,4).includes(S.slot))) bad.push(w+': Skill '+s+' has a rank that is not 1 to 4 on a Core Skill'); });
    const T=B3_TRAITS[V.trait]; if(!T||T.vibe!==id) bad.push(w+': its Trait '+V.trait+' has no row for this Vibe');
    if(!Array.isArray(V.quirks)||V.quirks.length!==2) bad.push(w+': needs Quirk A and Quirk B');
    else for(const q of V.quirks) if(!B3_QUIRKS[q]||B3_QUIRKS[q].vibe!==id) bad.push(w+': its Quirk '+q+' has no row for this Vibe');
    if(V.counter) { const Ct=V.counter;
      if(!Ct.id||!Ct.name||!(Ct.max>0)||!B3_HOOKS.includes(Ct.on)) bad.push(w+': a Portable Counter needs id, name, max and a known hook in `on`'); } }
  for(const id in B3_SOON) if(B3_SKILLS[id]) bad.push('B3_SOON still names '+id+', which now has its own Skill row');
  for(const [what,T] of [['trait',B3_TRAITS],['quirk',B3_QUIRKS]]) for(const id in T) { const P=T[id],w=what+' '+id;
    if(P.id!==id) bad.push(w+': id does not match its key'); if(!P.name||!P.desc) bad.push(w+': needs name and desc (the Vibes screen shows them)');
    if(!B3_VIBES[P.vibe]) bad.push(w+': unknown vibe');
    if(P.soon) continue;
    // A working row is one listener (`on`), several (`listen`), mods, a one-off rule (`custom`), or any mix of them.
    const Ls=[...(P.on?[P]:[]),...(P.listen||[])];
    for(const L of Ls) { if(!B3_HOOKS.includes(L.on)) bad.push(w+': unknown hook '+L.on); effects(w,L.effects); }
    mods(w,P.mods);
    for(const m of (P.mods||[])) if(m.per&&m.per.counter&&!(P.counter&&P.counter.id===m.per.counter)&&!(B3_VIBES[P.vibe]&&B3_VIBES[P.vibe].counter&&B3_VIBES[P.vibe].counter.id===m.per.counter)) bad.push(w+': a mod counts the counter '+m.per.counter+', which neither this row nor its Vibe builds');
    if(P.counter&&!(P.counter.id&&P.counter.name&&P.counter.max>0)) bad.push(w+': its counter needs id, name and max');
    if(P.viaVibe&&!(B3_VIBES[P.vibe]&&B3_VIBES[P.vibe].counter)) bad.push(w+': says its rule is its Vibe\'s counter, but the Vibe has none');
    if(P.custom&&!B3_CUSTOM[P.custom]) bad.push(w+': one-off rule "'+P.custom+'" is not in engine/b3-custom.js');
    mods(w,P.allyMods);
    if(!Ls.length&&!(P.mods||[]).length&&!P.custom&&!P.immune&&!P.shieldMods&&!P.allyMods&&!P.viaVibe) bad.push(w+': not marked soon, but it has no listener, no mods and no one-off rule'); }
  // v12pins: the Family Scrapbook's 20 Pins (data/b3-pins.js): each is a working listener, mods or one-off rule, with the spec's words in `text`.
  if(typeof B3_PINS!=='undefined') { const seen={};
    for(const k of B3_PIN_ORDER) { const P=B3_PINS[k],w='pin '+k;
      if(P.item!==k||P.id!=='pin_'+k) bad.push(w+': item and id must match its key'); if(!P.name||!P.text||!P.found) bad.push(w+': needs name, text and found (the Scrapbook shows them)');
      if(seen[P.no]) bad.push(w+': two Pins share table row '+P.no); seen[P.no]=true;
      const Ls=[...(P.on?[P]:[]),...(P.listen||[])];
      for(const L of Ls) { if(!B3_HOOKS.includes(L.on)) bad.push(w+': unknown hook '+L.on); for(const f in L) if(!['on','carrier','from','tags','limit','limitKey','effects','show','id','no','item','name','ch','text','found','custom','n','mods','listen',...B3_LISTEN_IF].includes(f)) bad.push(w+': listener field "'+f+'" not built yet'); effects(w,L.effects); }
      mods(w,P.mods);
      if(P.custom&&!B3_CUSTOM[P.custom]) bad.push(w+': one-off rule "'+P.custom+'" is not in engine/b3-custom.js');
      if(!Ls.length&&!(P.mods||[]).length&&!P.custom) bad.push(w+': has no listener, no mods and no one-off rule'); }
    if(B3_PIN_ORDER.length!==20) bad.push('pins: the spec has 20 rows, this has '+B3_PIN_ORDER.length); }
  for(const id in B3_CAST) { const C=B3_CAST[id];
    for(const v of C.vibes) if(!B3_VIBES[v]) bad.push('cast '+id+': unknown vibe '+v);
    for(const n of [1,2]) if(C.vibes.filter(v=>B3_VIBES[v]&&B3_VIBES[v].sig===n).length>1) bad.push('cast '+id+': two Vibes are marked sig '+n);
    if(C.vibes.length&&!C.vibes.some(v=>B3_VIBES[v]&&B3_VIBES[v].sig===1)) bad.push('cast '+id+': no Vibe is marked sig 1 (the Main Vibe on joining)'); }
  for(const id in B3_SKILLS) { const S=B3_SKILLS[id],w='skill '+id;
    if(S.id!==id) bad.push(w+': id does not match its key'); if(!S.common&&!B3_VIBES[S.vibe]) bad.push(w+': unknown vibe');
    if(!B3_TARGETS.includes(S.target)) bad.push(w+': target kind "'+S.target+'" not built yet');
    if(S.counter&&!(B3_VIBES[S.vibe]&&B3_VIBES[S.vibe].counter&&B3_VIBES[S.vibe].counter.id===S.counter)) bad.push(w+': reads the counter '+S.counter+', which its Vibe does not build');
    for(const e of S.effects) { const b=e.bonus; if(b&&b.if&&!B3_CONDS.includes(b.if)) bad.push(w+': condition "'+b.if+'" not built yet'); if(e.when&&!B3_EFFECT_WHEN.includes(e.when)) bad.push(w+': effect condition "'+e.when+'" not built yet'); }
    if(S.target==='either'&&!(S.allyEffects&&S.allyEffects.length)) bad.push(w+': a target kind "either" needs allyEffects (what it does on a family member)');
    if(S.allyEffects) effects(w+' allyEffects',S.allyEffects);
    if(S.hitsBy) { const H=S.hitsBy; if(!H.counter||!(H.base>=1)||!(H.per>=0)||!(H.max>=H.base)||S.counter!==H.counter) bad.push(w+': hitsBy needs counter (the Skill\'s own), base, per and max'); }
    if(!S.desc) bad.push(w+': needs desc');
    if(B3_RULES.recovery[S.slot]==null) bad.push(w+': unknown slot '+S.slot); if(!flav(S.flavor)) bad.push(w+': unknown flavor');
    if(typeof S.power!=='number'&&B3_RULES.power[S.power]==null) bad.push(w+': unknown power '+S.power);
    if(S.rec!=null&&!(S.rec>0)) bad.push(w+': rec must be a Base Recovery number');
    if(S.slot==='basic'&&S.pep!==0) bad.push(w+': a Basic costs 0 Pep'); effects(w,S.effects);
    if(S.soon&&((S.effects||[]).length||S.power)) bad.push(w+': a SOON row (soon:true) has no effects and no power until its rule is written'); }
  for(const id in B3_FOES) { const D=B3_FOES[id],w='foe '+id;
    if(D.id!==id) bad.push(w+': id does not match its key'); if(!flav(D.peeves)||!flav(D.resists)) bad.push(w+': unknown Pet Peeve or Resist flavor');
    for(const s of D.start) if(!B3_STATUS[s]) bad.push(w+': unknown starting status '+s);
    if(D.pips&&!['elite','boss'].includes(D.role)) bad.push(w+': only an Elite or a Boss has Composure pips');
    for(const A of D.acts) { const wa=w+' '+A.id;
      if(!flav(A.flavor)) bad.push(wa+': unknown flavor'); if(!B3_FOE_HITS.includes(A.hits)) bad.push(wa+': hits "'+A.hits+'" not built yet');
      for(const k in (A.when||{})) if(!B3_FOE_WHEN.includes(k)) bad.push(wa+': condition "'+k+'" not built yet');
      for(const k of ['then','after']) if(A[k]&&!D.acts.some(x=>x.id===A[k])) bad.push(wa+': '+k+' names an act this foe does not have: '+A[k]);
      if(A.starts&&!D.acts.some(x=>x.id===A.starts&&x.when&&x.when.everyTurn)) bad.push(wa+': starts names an act this foe does not have with an everyTurn count: '+A.starts);
      if(A.then&&!D.acts.some(x=>x.id===A.then&&x.after===A.id)) bad.push(wa+': its follow-up must say after:\''+A.id+'\'');
      if(A.hits==='marked'&&!D.acts.some(x=>x.then===A.id&&x.effects.some(e=>e.op==='mark'))) bad.push(wa+': hits the Marked ally, but no act Marks for it');
      if(A.hits==='attacker'&&A.recovery!==0) bad.push(wa+': a counter act has Recovery 0');
      effects(wa,A.effects); }
    if(D.onKo) effects(w+' onKo',D.onKo);
    if(D.helperLink&&!(B3_FOES[D.helperLink.id]&&D.helperLink.reduce>0&&D.helperLink.reduce<=B3_RULES.caps.reduction)) bad.push(w+': helperLink needs a foe id that exists and a reduce share up to the cap');
    if(D.helpers&&!D.helpers.every(h=>B3_FOES[h])) bad.push(w+': helpers names a foe id that does not exist');
    if(D.custom&&D.custom.boppySpeed&&!(D.custom.boppySpeed.above>0)) bad.push(w+': boppySpeed needs an `above` share'); }
  for(const id in B3_FORMATIONS) for(const f of B3_FORMATIONS[id].foes) if(!B3_FOES[f.id]) bad.push('formation '+id+': unknown foe '+f.id);
  return bad;
}
