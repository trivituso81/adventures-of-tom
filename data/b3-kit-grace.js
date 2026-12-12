'use strict';
// data/b3-kit-grace.js — Battle 3 kit: Grace (spec section 3.2). Built: all of Squishy Collector (stage 5a) and all of Craft
// Artist (stage 5b). A Trait or Quirk row marked `soon:true` has a name and a sentence but no rule yet.
B3_CAST.grace={id:'grace',name:'Grace',vibes:['grace_squishy','grace_craft','grace_stage'],stat:{hp:1,atk:1,def:1,spd:1}};
B3_VIBES.grace_squishy={id:'grace_squishy',owner:'grace',name:'Squishy Collector',sig:1,lean:'tempo',
  subtitles:['NeeDoh Molder','Bao-Bun Collector','Golden Squishy Keeper'],
  trait:'sensory_satisfying',basic:'soup_dumpling_squeeze',skills:['needoh_stretch_pass','sparkle_gel_mochi_bounce','crunchy_sugar_cube_pop','mystery_blind_box_unbox','colossal_diamond_gold_dumpling'],
  quirks:['slow_rise_memory_foam','ultra_rare_limited_edition'],counter:null};
// Bao-Bun Squishy Pop (live id soup_dumpling_squeeze; spec v12.1 4.2, Updated): the rule is unchanged, v12kitsb rewrote the words.
B3_SKILLS.soup_dumpling_squeeze={id:'soup_dumpling_squeeze',vibe:'grace_squishy',slot:'basic',name:'Bao-Bun Squishy Pop',pep:0,flavor:['clobber'],power:'light',hits:1,
  target:'foe',tags:[],composure:0,effects:[{op:'damage'},{op:'status',id:'squished',to:'target'}],line:null,
  short:'Light hit. The next family member to hit it gets 1 Pep.',
  desc:'Grace squeezes a slow-rise bao-bun squishy so it bounces off the monster: a light Clobber hit. The next other family member to hit that monster gains 1 Pep.'};
// rank1pep: opens at Rank 3 (a support move that pays off once the player reads the turn bar).
B3_SKILLS.needoh_stretch_pass={id:'needoh_stretch_pass',vibe:'grace_squishy',slot:'s1',rank:3,name:'NeeDoh Stretch Pass',pep:3,flavor:['support'],power:0,hits:0,
  target:'ally',tags:[],composure:0,effects:[{op:'place',where:'next'},{op:'status',id:'stress_melted',to:'target'}],line:null,
  short:'Pulls one family member up to act right after Grace.',
  desc:'Pulls one family member up the turn bar to act right after Grace, with 20% more Speed for 2 turns. Once a round for each person.'};
// Crunchy Sugar-Cube Pop: 4 Pep and the full 30-tick push (decision 3 in claude/battle-v11-decisions.md). Light power is my call:
// the spec names no damage tier, and the cancel and the push are what the 4 Pep buys.
// rank1pep: opens at Rank 2 (the chapter 1 Rank 2 lock before the boss, Tom's v12.1 override 1).
B3_SKILLS.crunchy_sugar_cube_pop={id:'crunchy_sugar_cube_pop',vibe:'grace_squishy',slot:'s3',rank:2,name:'Crunchy Sugar-Cube Pop',pep:4,flavor:['racket'],power:'light',hits:1,
  target:'foe',tags:[],composure:0,effects:[{op:'damage'},{op:'interrupt',to:'target'},{op:'push',n:30,to:'target'}],line:null,
  short:'Light hit. Stops the move it’s winding up, pushes it back.',
  desc:'Light Racket hit. Cancels the attack a monster is winding up and pushes it 30 ticks back on the turn bar.'};

// Ultra-Rare Golden Squishy Share (live id colossal_diamond_gold_dumpling; Grand Capstone; spec v12.1 4.2, Replaced in v12kitsb): the chosen family member heals
// 30% of Max HP and every debuff on them clears; Grace and that member each gain 1 Pep; then they take a Skill of 4 Pep or less at once, for free. It is their
// one granted action of the round (spec 2.2): someone who already had one, or who has no such Skill to use, cannot be chosen. "Any skill" means a Skill, never the Basic.
B3_SKILLS.colossal_diamond_gold_dumpling={id:'colossal_diamond_gold_dumpling',vibe:'grace_squishy',slot:'cap',name:'Ultra-Rare Golden Squishy Share',pep:6,flavor:['support'],power:0,hits:0,
  target:'ally',tags:[],composure:0,effects:[{op:'heal',pct:.30,to:'target'},{op:'cleanse',to:'target'},{op:'pep',n:1,to:'self'},{op:'pep',n:1,to:'target'},{op:'grant',maxPep:4,free:true,to:'target'}],line:null,
  short:'Heals, cleanses, then a free Skill right now.',
  desc:'Grace lets one family member squeeze her golden squishy: they heal 30% of their HP and every debuff clears, Grace and they each gain 1 Pep, and they use a Skill of 4 Pep or less right now, for free, without losing their place on the turn bar. Once a round for each person.'};
// Sensory Satisfying: judged as Grace's turn ends. If the very next face on the turn bar is family, they get So Satisfying
// for their next turn. My call: "skill potency" is damage dealt and heals and shields given.
B3_TRAITS.sensory_satisfying={id:'sensory_satisfying',vibe:'grace_squishy',name:'Sensory Satisfying',
  on:'turnEnd',carrier:'source',effects:[{op:'status',id:'so_satisfying',to:'nextIfAlly'}],
  desc:'If a family member is next on the turn bar when Grace finishes her turn, their next turn hits 15% harder and heals 15% more.'};
// Slow-Rise Memory Foam: any push, pull or pass Grace causes counts, a Hydro-Slip! she sets off included.
B3_QUIRKS.slow_rise_memory_foam={id:'slow_rise_memory_foam',vibe:'grace_squishy',name:'Slow-Rise Memory Foam',
  on:'barMoved',carrier:'source',effects:[{op:'status',id:'memory_foam',to:'self'}],
  desc:'When Grace moves anyone on the turn bar, she gets 15% Evasion until her next turn.'};
// Ultra-Rare Limited Edition: a Skill aimed at a family member (NeeDoh Stretch Pass, the Dumpling, Pick-Me-Up), not a Basic.
B3_QUIRKS.ultra_rare_limited_edition={id:'ultra_rare_limited_edition',vibe:'grace_squishy',name:'Ultra-Rare Limited Edition',
  mods:[{stat:'moveRec',kind:'ultraRare',v:-.30,when:{allySkill:true}}],
  desc:'Grace waits 30% less after a Skill she uses on a family member.'};

// ---- Craft Artist (second Sig Vibe) ----
B3_VIBES.grace_craft={id:'grace_craft',owner:'grace',name:'Craft Artist',sig:2,lean:'striker',
  subtitles:['Finger-Paint Dabbler','Serial Bedazzler','Grand Mixed-Media Master'],
  trait:'creative_mess',basic:'glitter_brush_flick',skills:['safety_scissor_trim','open_string_violin_screech','sticker_book_collage_bomb','bedazzle_gun_glue_trap','masterpiece_portrait_makeover'],
  quirks:['permanent_marker','double_coat'],counter:null};
// Creative Mess: 25% of the damage the action dealt to that monster (a standard hit's worth when it dealt none: a hazard's Fatigue)
// splashes as Razzle onto the monsters next to it. A Prime and a debuff put on the same monster in one action splash once
// (`limit:'actionTarget'`, shared by both listeners through `limitKey`). A mark (Squished, a Winged Shell) is not a debuff.
B3_TRAITS.creative_mess={id:'creative_mess',vibe:'grace_craft',name:'Creative Mess',
  listen:[{on:'primeApplied',carrier:'source',tgtFoe:true,limit:'actionTarget',limitKey:'creative_mess',effects:[{op:'splash',flavor:'razzle',share:.25,to:'adjacent',of:'dealt'}]},
    {on:'statusApplied',carrier:'source',tgtFoe:true,kinds:['debuff'],limit:'actionTarget',limitKey:'creative_mess',effects:[{op:'splash',flavor:'razzle',share:.25,to:'adjacent',of:'dealt'}]}],
  desc:'When Grace puts a Prime or a debuff on a monster, the monsters next to it take a 25% Razzle splash.'};
// Permanent Marker: a mod on Grace, read when a Prime goes on (engine/b3-core.js b3AddStatus): 1 more of the monster's turns.
B3_QUIRKS.permanent_marker={id:'permanent_marker',vibe:'grace_craft',name:'Permanent Marker',
  mods:[{stat:'primeTurns',kind:'marker',v:1}],
  desc:'A Prime Grace puts on a monster lasts 1 more of its turns.'};
// Double Coat (the one-off, engine/b3-custom.js): Grace remembers the flavor of her last move. A Razzle move after a Racket move,
// or a Racket move after a Razzle move, takes 1 Composure pip off every monster it hit, free. My calls: her Basic counts as a
// move, and a move of any other flavor in between (Glue Trap's Sizzle, a Support move) starts the count again.
B3_QUIRKS.double_coat={id:'double_coat',vibe:'grace_craft',name:'Double Coat',
  custom:'doubleCoat',n:{pips:1},
  desc:'When Grace follows a Razzle Skill with a Racket Skill, or the other way round, the second one knocks 1 Composure pip off for free.'};
B3_SKILLS.glitter_brush_flick={id:'glitter_brush_flick',vibe:'grace_craft',slot:'basic',name:'Glitter-Brush Flick',pep:0,flavor:['razzle'],power:'light',hits:1,
  target:'foe',tags:[],composure:0,effects:[{op:'damage'}],line:null,
  short:'Light hit. Leaves the monster Dazzled.',
  desc:'Light Razzle hit. Leaves the monster Dazzled.'};
// Open-String Violin Screech: standard power at the all-monsters share (70%). It sets off Dazzled by the normal Racket rule.
B3_SKILLS.open_string_violin_screech={id:'open_string_violin_screech',vibe:'grace_craft',slot:'s2',name:'Open-String Violin Screech',pep:3,flavor:['racket'],power:'standard',hits:1,
  target:'all_foes',tags:[],composure:0,effects:[{op:'damage'},{op:'status',id:'off_key',to:'target'}],line:null,
  short:'Hits every monster and makes them weaker for 2 turns.',
  desc:'Racket hit on every monster. Each one it hits has 20% less Attack for 2 turns. It sets off Dazzled.'};
// Bedazzle-Gun Glue Trap: lays the Glue Trap hazard (data/b3-status.js) on the monsters' floor for 2 rounds.
B3_SKILLS.bedazzle_gun_glue_trap={id:'bedazzle_gun_glue_trap',vibe:'grace_craft',slot:'s4',name:'Bedazzle-Gun Glue Trap',pep:4,flavor:['sizzle'],power:0,hits:0,
  target:'field',tags:[],composure:0,effects:[{op:'hazard',id:'glue_trap'}],line:null,
  short:'For 2 rounds, monsters that move take a hit and wait longer.',
  desc:'Covers the monsters\u2019 floor in hot glue and rhinestones for 2 rounds. Every monster that acts takes a light Sizzle and Razzle hit and waits 20% longer after its move.'};
// Masterpiece Portrait Makeover (Grand Capstone): heavy Razzle on one monster, then Razzle becomes one of its Pet Peeves for 2 of
// its turns. The damage comes first, so the blast itself does not use the weakness (my call: the spec says "forcing temporary
// weakness", which is for the hits that follow).
B3_SKILLS.masterpiece_portrait_makeover={id:'masterpiece_portrait_makeover',vibe:'grace_craft',slot:'cap',name:'Masterpiece Portrait Makeover',pep:5,flavor:['razzle'],power:'heavy',hits:1,
  target:'foe',tags:[],composure:0,effects:[{op:'damage'},{op:'status',id:'razzle_weak',to:'target'}],line:null,
  short:'Heavy hit. Razzle becomes its Pet Peeve.',
  desc:'Heavy Razzle hit. For 2 of its turns Razzle is one of that monster\u2019s Pet Peeves: Razzle hits do 50% more and knock a Composure pip off.'};

// ---- Stage Performer (third Vibe, stage 19; sig 0) ----
B3_VIBES.grace_stage={id:'grace_stage',owner:'grace',name:'Stage Performer',sig:0,lean:'striker',
  subtitles:['Back-Row Dancer','Recital Soloist','Spotlight Headliner'],
  trait:'choreographed_momentum',basic:'jazz_hands_cartwheel',skills:['five_six_seven_eight','hip_hop_isolation_pop','showstopper_ringmaster_belt','good_scrunchie_pirouette','grand_jete_spotlight_finale'],
  quirks:['standing_ovation','encore_poise'],counter:null};
// Choreographed Momentum: the turn bar counts the icons Grace leaps past (b3Pull in engine/b3-timeline.js, `jumped`); 2 or more since her last turn
// is +25% damage. The two stances are Airborne (Five-Six-Seven-Eight!) and the ordinary Grounded one, which is simply no stance (my call).
B3_TRAITS.choreographed_momentum={id:'choreographed_momentum',vibe:'grace_stage',name:'Choreographed Momentum',
  mods:[{stat:'out',kind:'momentum',v:.25,when:{jumped:2}},{stat:'critDmg',kind:'finale',v:.50,when:{skillId:'grand_jete_spotlight_finale',has:'airborne'}}],
  desc:'When Grace leaps past 2 or more icons on the turn bar since her last turn, her hits do 25% more damage. In the air (Airborne) her Grand Jet\u00e9 crits harder.'};
B3_SKILLS.five_six_seven_eight={id:'five_six_seven_eight',vibe:'grace_stage',slot:'s1',name:'Five-Six-Seven-Eight!',pep:2,flavor:['clobber'],power:'standard',hits:1,
  target:'foe',tags:[],composure:0,effects:[{op:'damage'},{op:'swapGap',max:25}],line:null,
  short:'Hit, then swap places with the next monster to act.',
  desc:'Standard Clobber hit. Grace then trades places on the turn bar with the monster due to act next: it is pushed back and she moves up by the gap, 25 ticks at most.'};
// Jazz-Hands Cartwheel: standard Clobber (my call: the spec says "Clobber damage"). The swap is the `swapGap` op (engine/b3-ops.js).
B3_SKILLS.jazz_hands_cartwheel={id:'jazz_hands_cartwheel',vibe:'grace_stage',slot:'basic',name:'Jazz-Hands Cartwheel',pep:0,flavor:['clobber'],power:'light',hits:1,
  target:'foe',tags:[],composure:0,effects:[{op:'damage'},{op:'status',id:'airborne',to:'self'}],line:null,
  short:'Light hit. Grace springs into the air.',
  desc:'Light Clobber hit. Grace ends a cartwheel in a jazz-hands pose and springs Airborne until her next turn ends: monster ground sweeps miss her.'};
B3_SKILLS.good_scrunchie_pirouette={id:'good_scrunchie_pirouette',vibe:'grace_stage',slot:'s4',name:'Good-Scrunchie Pirouette',pep:3,flavor:['support'],power:0,hits:0,
  target:'self',tags:[],composure:0,effects:[{op:'status',id:'poise',to:'self'},{op:'pull',n:30,next:true,to:'self'}],line:null,
  short:'Poise for her next attack, and an earlier next turn.',
  desc:'Poise: +50% Crit Rate for her next attack Skill and nothing on the turn bar can push her. Her next turn comes 30 ticks sooner.'};
// Triple-Threat Encore Finale (live id grand_jete_spotlight_finale; spec v12.1 4.2, Updated): heavy Clobber (table 2.4), 2 Composure pips. The +50% Crit Damage
// from Airborne is in her Trait. The rule is unchanged; v12kitsb rewrote the words.
B3_SKILLS.grand_jete_spotlight_finale={id:'grand_jete_spotlight_finale',vibe:'grace_stage',slot:'cap',name:'Triple-Threat Encore Finale',pep:6,flavor:['clobber'],power:'heavy',hits:1,
  target:'foe',tags:[],composure:0,effects:[{op:'damage'},{op:'composure',n:2,to:'target'}],line:null,
  short:'Heavy hit, crits harder from the air. 2 Composure pips.',
  desc:'A belt, a hip-hop floor turn and a handspring into a split-leap dismount: a heavy Clobber hit that takes 2 Composure pips. If Grace is Airborne, its crits do 50% more damage.'};
B3_QUIRKS.standing_ovation={id:'standing_ovation',vibe:'grace_stage',name:'Standing Ovation',
  on:'crit',carrier:'source',limit:'action',show:true,effects:[{op:'pep',n:1,to:'self'},{op:'pull',n:15,next:true,to:'self'}],
  desc:'When Grace crits, the audience cheers: she gets 1 Pep and her next turn comes 15 ticks sooner (once an action).'};
// Encore Poise: a buff that fires once and is used up (Poise) leaves its half-strength echo for one more turn (b3EndStatus, `custom:'encore'`).
B3_QUIRKS.encore_poise={id:'encore_poise',vibe:'grace_stage',name:'Encore Poise',custom:'encore',n:{},
  desc:'A one-attack buff of Grace\u2019s keeps half its bonus for 1 more turn after it fires.'};

// v12.1 new moves (spec v12.1 section 4.2). Entered as SOON rows in v12kitsa; their rules are written in v12kitsb. Overpep (Stage B) is not built.
// Sparkle-Gel Mochi Bounce: standard Razzle (it leaves Dazzled, 2 turns) and Glitter Eyes (15% more misses, 1 turn).
// rank1pep: opens at Rank 1 (Squishy Collector's Rank 1 Skill is an attack).
B3_SKILLS.sparkle_gel_mochi_bounce={id:'sparkle_gel_mochi_bounce',vibe:'grace_squishy',slot:'s2',rank:1,name:'Sparkle-Gel Mochi Bounce',pep:2,flavor:['razzle'],power:'standard',hits:1,
  target:'foe',tags:[],composure:0,effects:[{op:'damage'},{op:'status',id:'mochi_glare',to:'target'}],line:null,
  short:'Hit. Dazzles, and it misses more for a turn.',
  desc:'A glitter squishy bounces off the monster\u2019s forehead: a standard Razzle hit that leaves it Dazzled, and its attacks miss 15% of the time for 1 turn.'};
// Mystery Blind-Box Unbox: standard Racket and Razzle on a row (Racket first, so it leaves no Prime), Holo-Card Shower (15% slower, 2 turns), and 1 Pep
// for the family member with the least (`lowestPepOther`: never Grace unless she is the only one left).
B3_SKILLS.mystery_blind_box_unbox={id:'mystery_blind_box_unbox',vibe:'grace_squishy',slot:'s4',name:'Mystery Blind-Box Unbox',pep:3,flavor:['racket','razzle'],power:'standard',hits:1,
  target:'foe_row',tags:[],composure:0,effects:[{op:'damage'},{op:'status',id:'blind_box_daze',to:'target'},{op:'pep',n:1,to:'lowestPepOther'}],line:null,
  short:'Row hit. Slows the row, gives an ally Pep.',
  desc:'Grace tears open a blind box: a Racket and Razzle hit on a row that cuts Speed by 15% for 2 turns and gives 1 Pep to the teammate with the least.'};
// Safety-Scissor Trim: the snip comes first (the biggest shield, or 1 buff with no shield: strip kind shieldOrBuff), then a standard Clobber and Razzle hit
// and Snipped (20% less Defense, 2 turns). My call: snipping before the hit, so the hit is not soaked by the shield it cuts away.
B3_SKILLS.safety_scissor_trim={id:'safety_scissor_trim',vibe:'grace_craft',slot:'s1',name:'Safety-Scissor Trim',pep:2,flavor:['clobber','razzle'],power:'standard',hits:1,
  target:'foe',tags:[],composure:0,effects:[{op:'strip',kind:'shieldOrBuff',to:'target'},{op:'damage'},{op:'status',id:'scissor_snip',to:'target'}],line:null,
  short:'Hit. Snips off a shield or buff, lowers Defense.',
  desc:'Grace snips zigzags around the monster\u2019s armor: it loses 1 shield or buff, then a standard Clobber and Razzle hit cuts its Defense by 20% for 2 turns.'};
// Sticker-Book Collage Bomb: standard Razzle on a row (Dazzled), Blind for 1 turn on the main target (the first monster of the row, `firstTarget`) and
// Googly Eyes (20% more misses, 2 turns: my call, the spec gives the row's cut no length) on every monster it hit.
B3_SKILLS.sticker_book_collage_bomb={id:'sticker_book_collage_bomb',vibe:'grace_craft',slot:'s3',name:'Sticker-Book Collage Bomb',pep:3,flavor:['razzle'],power:'standard',hits:1,
  target:'foe_row',tags:[],composure:0,effects:[{op:'damage'},{op:'status',id:'blind',n:1,to:'firstTarget'},{op:'status',id:'sticker_eyes',to:'target'}],line:null,
  short:'Row hit. Dazzles, and blinds the main target.',
  desc:'Grace plasters a row with puffy stickers: a standard Razzle hit that leaves them Dazzled and makes their attacks miss 20% of the time for 2 turns. The first monster in the row is also Blind for 1 turn.'};
// Hip-Hop Isolation Pop: 3 hits of standard Clobber and Racket (the power is shared by the hits), +3 Super Tag Team, and Popped (20% less Defense, 2 turns).
B3_SKILLS.hip_hop_isolation_pop={id:'hip_hop_isolation_pop',vibe:'grace_stage',slot:'s2',name:'Hip-Hop Isolation Pop',pep:3,flavor:['clobber','racket'],power:'standard',hits:3,
  target:'foe',tags:[],composure:0,effects:[{op:'damage'},{op:'ruckus',n:3},{op:'status',id:'isolation_pop',to:'target'}],line:null,
  short:'Three hits. Lowers Defense, builds Ruckus.',
  desc:'A sharp three-count chest pop, wave and sneaker hit: a standard Clobber and Racket combo of 3 hits that adds 3% Ruckus and cuts Defense by 20% for 2 turns.'};
// Showstopper Ringmaster Belt: standard Racket and Razzle on a row. The Racket half comes first and leaves no Prime, so Dazzled (printed, 2 turns) is put on
// after the hit; then Grace moves 15 ticks up the turn bar (taken off the wait this turn sets).
B3_SKILLS.showstopper_ringmaster_belt={id:'showstopper_ringmaster_belt',vibe:'grace_stage',slot:'s3',name:'Showstopper Ringmaster Belt',pep:3,flavor:['racket','razzle'],power:'standard',hits:1,
  target:'foe_row',tags:[],composure:0,effects:[{op:'damage'},{op:'prime',id:'dazzled',to:'target'},{op:'pull',n:15,next:true,to:'self'}],line:null,
  short:'Row hit. Dazzles, and Grace moves up the bar.',
  desc:'Grace belts a big-top showtune: a standard Racket and Razzle hit on a row that leaves them Dazzled for 2 turns and moves Grace 15 ticks up the turn bar.'};
