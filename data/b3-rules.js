'use strict';
// data/b3-rules.js — Battle 3 (the v11 battle system): every rule number from spec sections 1 and 2.
// Design: claude/battle-architecture.md (Project). Spec: claude/battle-spec-v11.md. Bestiary: claude/bestiary-v11.md.
// Data only. To tune the game, change a number here; no engine file needs to change.
// Battle 3 loads beside the old battle engine. Every Battle 3 global starts with B3 or b3.
const B3_RULES={
  // Timeline (spec 2.2). A wait is in ticks. Recovery Ticks = Base Recovery x 100 / Speed.
  round:100,                                  // a round is a 100-tick window; a divider sits at every multiple
  recovery:{basic:80,s1:100,s2:100,s3:100,s4:100,cap:120},  // Base Recovery by skill slot (v12.1 spec 2.1: s3 and s4 added)
  // Overpep (v12.1 spec 2.1 and 2.3, build v12overpep): a Core Skill used with Overpep costs `pep` more, waits `rec` Base Recovery (an item with the mod stat 'overRec' may take some off:
  // the Brass Light Meter of Stage D), and a skill that Overpep turns from one target into a row or all monsters uses `share` of its tier (a skill that is a row or all monsters to begin with stays at aoeShare).
  // Rose Mode (spec 2.7) Overpeps its starred move by itself only for a Core Skill when the member holds `roseMinPep` or more Pep and `roseMinFoes` or more monsters stand.
  overpep:{pep:2,rec:110,share:.75,roseMinPep:8,roseMinFoes:2},
  telegraph:80,                               // an enemy's announce turn (charge_up) uses this Base Recovery (my call: matches Big Glare and Inlet Submerge)
  startWait:{party:50,foe:75},                // opening waits, x 100 / Speed (architecture section 6)
  arrive:100,                                 // a revived family member rejoins the bar waiting this x 100 / Speed (spec 2.1's rule for arriving)
  forecast:100,                               // the turn bar counts every future action as this Recovery
  halving:.5,                                 // each further push (or pull) on the same unit inside one round
  grantedPerRound:1,
  // Pep (spec 2.3)
  // rank1pep (Tom 2026-12-11): a fight starts with `start` Pep (0), so the Basics build it; Rose Mode starts at `roseStart`. `testStart` is the old 4, kept only for what was
  // written against it: the bare cfg.plain units (stage 1 to 3 rule tests, the Move Workbench bench) and a fight with cfg.testPep (the sim's check suite). The one reader is b3StartPep (engine/b3-core.js).
  pep:{min:0,max:10,start:0,roseStart:4,testStart:4,basic:2,refundCap:3,costFloor:1,detonation:1,intercept:1},
  // Damage (spec 2.4). Damage = Attack x Skill Power x 100 / (100 + Defense) x modifiers.
  power:{light:.5,standard:1,heavy:1.6,capstone:2.2},
  aoeShare:.7,                                // a party Skill that hits all foes or a row uses 70% of its tier
  peeve:1.5,resist:.65,
  crit:{rate:.05,dmg:1.5},
  heal:{tiny:.05,small:.10,standard:.20,party:.15},
  caps:{outBonus:1,reduction:.60,evasion:.60,shield:.40,crack:.25},
  shieldTurns:3,
  backRowClobber:.20,                         // Back-row units take this much less single-target Clobber damage
  statusTurns:2,                              // common statuses last 2 turns unless a row says otherwise
  stunBossTicks:30,                           // a Stun on a Boss is a 30-tick push instead of a lost turn (spec 2.8)
  primeTurns:2,
  // Aggro (spec 2.8)
  aggro:{front:100,back:60},
  // Party rows (spec 2.1): the row a family member stands in by default, from their Main Vibe's Lean. At least 1 stands in Front.
  rowByLean:{guard:'front',striker:'front',tempo:'front',support:'back'},
  // Composure (spec 2.7). One action shaves 3 pips at most from one foe (4 for a Full Super Tag Team). At 0 pips the foe is
  // Flustered: it goes behind every unit due inside the next `flusterWindow` ticks and takes `flusteredTaken` more damage.
  composure:{capPerAction:3,flusteredTaken:.35,peeve:1,flusterWindow:100},
  // Adds (bestiary 1.1): a foe called in mid-fight arrives at this share of its entry's HP, with 0 pips. A side shows 3 in Front and 2 in Back at most.
  add:{hp:.5,room:{front:3,back:2}},
  // Super Tag Team (spec 2.10). Built in stage 6.
  ruckus:{mix:5,detonation:8,extraHit:1,brk:15,doubleTeam:50,full:100},
  // Stage E (spec v12.1 5.1, build v12bonds): Combo Attack = (A's Attack + B's Attack) / 2. Tag Team (50%) is `mult` x Combo Attack on one monster, Super Tag Team (100%) on every monster at the standard 70% share
  // (aoeShare); `mult` is both halves together, one entry per Bond rank (I, II, III); `pips` is the most Composure the action may shave; `refund` is the Pep a Bond III Tag Team gives back to both (inside the 3-a-round cap).
  combo:{tag:{mult:[1.5,1.5,1.5],pips:[2,3,3]},sup:{mult:[2.4,2.8,3.2],pips:[4,4,5]},refund:1,auraRounds:2,secs:{tag:4.0,sup:[7.0,7.0,10.0]}},
  // Vibe Mastery (spec section 1; engine/b3-progress.js). rankVp[k] is the VP that reaches Rank k+1; the last one is mastery.
  // v12.1 (spec 1.3 and 2.1, build v12kitsa): 60, 200, 420, 750 (live v11 was 60, 220, 450, 800).
  rankVp:[0,60,200,420,750],
  // The Rank that unlocks each part of a Vibe. rank1pep (Tom 2026-12-11: "rank one should just be the basic move, and then one ability"): Rank 1 is the Trait, the Basic and
  // Skill 1; each later Core Skill opens one Rank after the one before (s2 at 2, s3 at 3, s4 at 4, beside the Capstone). Overpep opens at Rank 2, Quirk A and the second star
  // at Rank 3, Quirk B and the forks at Rank 5. A Skill row may carry its own `rank` (1 to 4) that wins over its slot's (b3SkillRank, engine/b3-progress.js): the slot keeps
  // the move's length and Recovery, the `rank` only says when it opens. Was {s1:1,s2:1,s3:2,s4:3} (v12.1).
  rankUnlock:{trait:1,basic:1,s1:1,s2:2,s3:3,s4:4,quirkA:3,cap:4,quirkB:5,overpep:2,stars2:3,fork:5},
  // v12ledger (spec 1.3). Two stars (Rank 3 and up): a Core Skill's damage, healing and shields are 10% bigger. There is no VP wallet. At Rank 5 each Core Skill has a fork,
  // Path A (the default) and Path B; the eight templates are the numbers of the paths that name one (engine/b3-fork.js, data/b3-forks.js).
  stars:{pot:1.10},
  fork:{lingering:1,spark:1,wide:1.2,shove:15,breaker:1,poise:.15,quick:15,heavy:1.25},
  // v12ledger (spec 1.4): the Extra Vibes Picker. From chapter 7 the player picks `minor` Core Skills of one other unlocked Vibe (Casual Mode: `casualMinor`, from either other Vibe)
  // and may switch that Vibe's Basic on as a second Basic.
  minor:{pick:2,casualPick:3},
  // The five Core Skill slots of a Vibe, in order; a Vibe's `skills` list is these slots then the Grand Capstone (last).
  skillSlots:['s1','s2','s3','s4','cap'],
  // Vibes unlock by chapter (v12.1 spec 1.2). `n` Vibes of a member's `B3_CAST[id].vibes` are open from the chapter, or from the story flag.
  // The Pocket (MINOR) Vibe opens at `pocket`. The gate reads the furthest chapter a save has reached (B3S.reach) or the flag. Chapters
  // above `maxReach` (the bonus chapter, 21) never count as reached. The Battle Lab, the simulator and the tests have no gate: everything is open.
  gates:[{n:2,chapter:5,flag:'unlock_vibe2'},{n:3,chapter:12,flag:'unlock_vibe3'}],
  pocketGate:{chapter:7,flag:'unlock_pocket'},
  maxReach:20,
  subtitleRank:[1,3,5],                       // the Rank at which each of a Vibe's three Subtitles takes over
  pocketVp:.5,                                // the equipped Pocket Vibe earns this share of a fight's VP (the Main Vibe earns all of it)
  quirkSlots:2,
  // Casual Mode, "Freelancer" (spec 1.4 and 2.1; engine/b3-progress.js; v12ledger): opens when every Vibe of a member is mastered. The Vibe chosen as Main keeps its Lean, Basic, Core
  // Skills and Capstone; the other two Vibes give `minorPick` MINOR skills (any of their Core Skills) and a second Basic if switched on; ALL of the member's Traits are on. It earns no
  // Vibe Points. Before v12ledger it was a pseudo Vibe with no Skills of its own: a loadout of that shape (main 'freelancer') is read into the new one by b3FixLoadout.
  casual:{id:'freelancer',minorPick:3,traits:'all',lean:'main',cap:'main',earnsVp:false},
  labRank:2,                                  // the Rank every Vibe starts at in the Battle Lab (the Rank chapter 1 reaches)
  // Stat Leans (spec section 1): the Main Vibe's Lean only. Max HP is set when the fight begins; the others are mods of kind 'lean'.
  leans:{guard:{hp:.15,def:.15},striker:{atk:.15},tempo:{spd:.15},support:{healGiven:.15}},
  pickMeUp:{pep:4,hp:.25},
  lowHp:.25                                   // the low HP look (battle 2's rule, kept)
};

// The five damage flavors plus Support (spec 2.5). `prime` is the Prime a party hit of that flavor leaves.
const B3_FLAVORS={
  clobber:{id:'clobber',name:'Clobber',prime:null,color:'#f0c27b'},
  sizzle:{id:'sizzle',name:'Sizzle',prime:'toasty',color:'#ff8c5a'},
  drench:{id:'drench',name:'Drench',prime:'drenched',color:'#7cc4f2'},
  razzle:{id:'razzle',name:'Razzle',prime:'dazzled',color:'#ffe27a'},
  racket:{id:'racket',name:'Racket',prime:null,color:'#d7a4f5'},
  support:{id:'support',name:'Support',prime:null,color:'#8fe3a6'}
};

// The six Detonations (spec 2.6). A row matches when the foe holds `prime` and a hit of `flavor` arrives.
// Every Detonation consumes the Prime and gives the attacker +1 Pep. `pips` is the Composure it shaves.
const B3_DETONATIONS=[
  {id:'steam_cloud',name:'Steam Cloud!',prime:'toasty',flavor:'drench',pips:2,effects:[{op:'status',id:'blind'}]},
  {id:'steam_cloud',name:'Steam Cloud!',prime:'drenched',flavor:'sizzle',pips:2,effects:[{op:'status',id:'blind'}]},
  {id:'panic_boil',name:'Panic Boil!',prime:'toasty',flavor:'racket',pips:1,effects:[{op:'strip',kind:'stance'}]},
  {id:'hydro_slip',name:'Hydro-Slip!',prime:'drenched',flavor:'clobber',pips:1,effects:[{op:'push',n:25}]},
  {id:'short_circuit',name:'Short Circuit!',prime:'drenched',flavor:'razzle',pips:2,effects:[{op:'splash',share:.4,flavor:'razzle',to:'adjacent'}]},
  {id:'shatter_glitz',name:'Shatter Glitz!',prime:'dazzled',flavor:'clobber',pips:1,effects:[{op:'strip',kind:'buff',n:1}]},
  {id:'sensory_overload',name:'Sensory Overload!',prime:'dazzled',flavor:'racket',pips:1,effects:[{op:'status',id:'overloaded'}]}
];

// Character Level stat table: one table for everyone (architecture section 6), taken from the player columns of the
// bestiary's chapter baseline (section 1.5). Rows are [level, HP, Attack, Defense, Speed]; levels in between are
// worked out on a straight line, and level 1 continues the first line backwards.
const B3_LEVELS=[
  [2,115,26,16,100],[4,145,31,19,101],[7,190,39,23,102],[9,230,45,26,103],[12,280,53,30,104],
  [14,335,62,34,105],[17,390,71,37,106],[19,445,80,41,107],[22,505,90,45,108],[25,570,102,49,109],
  [27,630,112,52,110],[30,695,124,56,111],[32,755,136,60,112],[35,820,148,63,113],[37,880,162,67,114],
  [40,940,176,70,115],[42,995,190,73,116],[45,1050,205,76,117],[47,1100,220,79,118],[50,1150,235,82,120]
];

// What the Vibes screen says about each Lean.
const B3_LEANS={
  guard:{id:'guard',name:'Guard',desc:'15% more Max HP and 15% more Defense'},
  striker:{id:'striker',name:'Striker',desc:'15% more Attack'},
  tempo:{id:'tempo',name:'Tempo',desc:'15% more Speed'},
  support:{id:'support',name:'Support',desc:'heals and shields given are 15% bigger'}
};

// Filled by the kit files (data/b3-kit-*.js), the status file and the enemy files (data/b3-foes-*.js).
// B3_SOON holds the NAMES of Skills a Vibe row lists whose own rows are not written yet ({id: name}): the Vibes screen shows
// them greyed. A Skill is in B3_SKILLS or in B3_SOON, never both: the kit stage that writes the row deletes the name here.
const B3_CAST={},B3_VIBES={},B3_SKILLS={},B3_SOON={},B3_TRAITS={},B3_QUIRKS={},B3_FOES={},B3_FORMATIONS={};

// Pick-Me-Up (spec 2.9): every family member has this command in every Vibe. It shows in SKILLS while someone is knocked out.
B3_SKILLS.pick_me_up={id:'pick_me_up',vibe:null,common:true,slot:'s1',name:'Pick-Me-Up',pep:B3_RULES.pickMeUp.pep,flavor:['support'],power:0,hits:0,
  target:'ko_ally',tags:[],composure:0,effects:[{op:'revive',hp:B3_RULES.pickMeUp.hp}],line:null,
  short:'Gets a knocked-out family member back on their feet.',
  desc:'Gets a knocked-out family member back on their feet with a quarter of their HP.'};
