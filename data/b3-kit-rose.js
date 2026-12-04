'use strict';
// data/b3-kit-rose.js — Battle 3 kit: Rose (spec section 3.3). Built so far: all of Candy Crusher (called Sugar Rush until candycrusher, 2026-11-30; stage 5a wrote its Trait, both
// Quirks and its Grand Capstone); Lamby Lover's Basic. Trait and Quirk rows marked `soon:true` have a name and a sentence but
// no rule yet (stage 5b).
// A multi-hit move's `power` is the whole move's power, shared evenly by its hits (my call: the spec gives one tier per move).
B3_CAST.rose={id:'rose',name:'Rose',vibes:['rose_sugar','rose_cozy','rose_prank'],stat:{hp:1,atk:1,def:1,spd:1}};
B3_VIBES.rose_sugar={id:'rose_sugar',owner:'rose',name:'Candy Crusher',sig:1,lean:'striker',
  subtitles:['Just One','Okay Three','Who\u2019s Counting'],
  trait:'bouncy_physics',basic:'lamb_tuck_ankle_tackle',skills:['giant_bubble_gum_pop','the_floor_is_lava','piping_hot_cocoa_splash','giddyup_tata_launch','double_lamby_return_cart_blitz'],
  quirks:['twin_lamb_relay','its_our_longboard_now'],counter:null};
B3_SKILLS.lamb_tuck_ankle_tackle={id:'lamb_tuck_ankle_tackle',vibe:'rose_sugar',slot:'basic',name:'Lollipop Whack',pep:0,flavor:['clobber'],power:'light',hits:2,
  target:'foe',tags:[],composure:0,effects:[{op:'damage'}],line:null,
  short:'Two quick hits on one monster.',
  desc:'Two quick Clobber hits on one monster.'};
B3_SKILLS.the_floor_is_lava={id:'the_floor_is_lava',vibe:'rose_sugar',slot:'s2',name:'Nerds Toss',pep:3,flavor:['clobber'],power:'standard',hits:3,
  target:'random_foes',tags:[],composure:0,effects:[{op:'damage',bonus:{if:'targetHas',ids:['toasty','dazzled'],add:.25}}],line:null,
  short:'Three hits on random monsters.',
  desc:'Three Clobber hits, each on a random monster. Each hit is 25% harder on a Toasty or Dazzled monster.'};
// One For You, One For Me: the spec's header says Sizzle and its text says "heavy Clobber + Sizzle friction", so it is a two-flavor
// move, Sizzle first (it leaves Toasty), heavy in total. My calls: the family member Rose shares with is the next one due on the
// turn bar, and their +20% Attack lasts the common 2 turns.
B3_SKILLS.giddyup_tata_launch={id:'giddyup_tata_launch',vibe:'rose_sugar',slot:'s4',name:'Chocolate Sharesies',pep:4,flavor:['sizzle','clobber'],power:'heavy',hits:1,
  target:'foe',tags:[],composure:0,effects:[{op:'status',id:'giddyup',to:'nextAlly'},{op:'damage'}],line:null,
  short:'Powers up the next family member, then a heavy hit.',
  desc:'The next family member in line gets 20% more Attack for 2 turns. Then one heavy Sizzle and Clobber hit on one monster.'};

// Don't Tell Mom (Grand Capstone): six hits on random monsters, capstone power shared by the six.
// "+10% escalating dmg/hit vs Flustered": a hit that lands on a Flustered monster is 10% stronger for every hit of the move so
// far (the 1st +10%, the 6th +60%).
B3_SKILLS.double_lamby_return_cart_blitz={id:'double_lamby_return_cart_blitz',vibe:'rose_sugar',slot:'cap',name:'Ice Cream Fling',pep:6,flavor:['clobber'],power:'capstone',hits:6,
  target:'random_foes',tags:[],composure:0,effects:[{op:'damage',bonus:{if:'targetHas',ids:['flustered'],add:.10,grow:true}}],line:null,
  short:'Six hits on random monsters.',
  desc:'Six Clobber hits, each on a random monster. On a Flustered monster each hit is harder than the last: 10% more for the 1st, up to 60% more for the 6th.'};
// Can't Sit Still: +2% Super Tag Team for every hit that lands of a move that hits more than once. The gauge is counted now; the
// screen's bar and what the gauge buys arrive with stage 6.
B3_TRAITS.bouncy_physics={id:'bouncy_physics',vibe:'rose_sugar',name:'Can’t Sit Still',
  on:'afterHit',carrier:'source',multiHit:true,effects:[{op:'ruckus',n:2}],
  desc:'Every hit of a move that hits more than once fills the Super Tag Team gauge 2% more.'};
// Sticky Fingers: one of the lines that needs its own function (engine/b3-custom.js says exactly what it does). `n.share` is the 40%.
B3_QUIRKS.twin_lamb_relay={id:'twin_lamb_relay',vibe:'rose_sugar',name:'Sticky Fingers',
  custom:'twinLambRelay',n:{share:.40},
  desc:'A bonus someone left on a monster for the next hit (such as Deedee’s Spit Shine) is not used up by the first hit of Rose’s multi-hit moves: every later hit gets it too, at 40% strength.'};
// Sugar Zoomies: 3 hits landed in one action. The Speed is on her from that moment until her next turn begins, so
// it shortens exactly one wait: the one she is about to start (my call for "1t" on a Speed buff she earns as her turn ends).
B3_QUIRKS.its_our_longboard_now={id:'its_our_longboard_now',vibe:'rose_sugar',name:'Sugar Zoomies',
  on:'actionEnd',carrier:'source',landed:3,effects:[{op:'status',id:'our_longboard',to:'self'}],
  desc:'When Rose lands 3 or more hits in one turn, she gets 25% more Speed until her next turn.'};

// ---- Lamby Lover (second Sig Vibe; was Cozy Rosie until 2026-12-01) ----
B3_VIBES.rose_cozy={id:'rose_cozy',owner:'rose',name:'Lamby Lover',sig:2,lean:'support',
  subtitles:['Blanket Burrito','Fort Architect','Keeper of the Two Lambies'],
  trait:'well_loved_original',basic:'pocket_pretzel_and_pat',skills:['tattered_lamby_boomerang','backup_lamby_snuggle_tuck','lamby_floor_is_lava','sofa_cushion_citadel','kingdom_of_ten_thousand_blankets'],
  quirks:['mint_condition_backup','emergency_stuffy_swap'],counter:null};
// Well-Loved Original: Rose always holds Lamby, so the Pep comes at the start of every 2nd round (rounds 2, 4, 6...).
B3_TRAITS.well_loved_original={id:'well_loved_original',vibe:'rose_cozy',name:'Well-Loved Original',
  on:'roundStart',every:2,show:true,effects:[{op:'pep',n:1,to:'self'}],
  desc:'Holding Lamby gives Rose 1 Pep every 2 rounds.'};
// Mint-Condition Backup: every shield Rose puts on carries the mod, so it counts for whoever holds one (Rose herself included).
// "+20% Crit Resistance" is read as attacks against them crit 20 points less often (the same stat Dazzled and Little Pinch move).
B3_QUIRKS.mint_condition_backup={id:'mint_condition_backup',vibe:'rose_cozy',name:'Mint-Condition Backup',
  shieldMods:[{stat:'critTaken',kind:'mintBackup',v:-.20}],
  desc:'Family members holding one of Rose’s shields are crit 20% less often.'};
// Emergency Stuffy Swap: the hit comes from the unit that broke the shield (a monster). A light Clobber bonk, once a round (my call: the spec gives no tier).
B3_QUIRKS.emergency_stuffy_swap={id:'emergency_stuffy_swap',vibe:'rose_cozy',name:'Emergency Stuffy Swap',
  on:'shieldBroken',from:'foe',shieldBy:'holder',limit:'round',react:true,show:true,
  effects:[{op:'damage',flavor:['clobber'],power:'light',to:'attacker'}],
  desc:'When one of Rose’s shields breaks, Backup Lamby bonks the monster that broke it. Once a round.'};
// Lamby Bop (was Pocket Pretzel & Pat; Tom 2026-12-01): Backup Lamby's "Baa!" heart goes to whoever in the family has the smallest share of their HP left, Rose included
// (my call: Rose herself when she is the one who is hurt). A tiny heal is 5% of Max HP.
B3_SKILLS.pocket_pretzel_and_pat={id:'pocket_pretzel_and_pat',vibe:'rose_cozy',slot:'basic',name:'Lamby Bop',pep:0,flavor:['clobber'],power:'light',hits:1,
  target:'foe',tags:[],composure:0,effects:[{op:'damage'},{op:'heal',pct:'tiny',to:'lowestAlly'}],line:null,
  short:'Light hit, then a tiny heal for whoever is hurt most.',
  desc:'Rose bops a monster with Lamby: a light Clobber hit. Then Backup Lamby sends a little "Baa!" heart to whoever in the family is hurt the most: a tiny heal.'};

// Lamby Launch (was Tattered Lamby Boomerang): the throw is a light Clobber hit that leaves Lamby stuck on the monster. The spec's "free fast tackle" has no
// time (kit-ops: "when does the free tackle happen"): my call is that it lands when Rose's next turn begins, before she picks a move
// (`later`), as a standard Clobber hit in 2 pieces, with a self-shield of 10% of Max HP (the spec gives no size).
B3_SKILLS.tattered_lamby_boomerang={id:'tattered_lamby_boomerang',vibe:'rose_cozy',slot:'s1',name:'Lamby Launch',pep:2,flavor:['clobber'],power:'light',hits:1,
  target:'foe',tags:[],composure:0,
  effects:[{op:'damage'},{op:'status',id:'lamby_stuck',to:'target'},
    {op:'later',name:'Give Lamby Back!',effects:[{op:'damage',flavor:['clobber'],power:'standard',hits:2,to:'target'},{op:'shield',pct:.10,to:'self'}]}],
  line:null,
  short:'Light hit now, two more next turn, and a small shield.',
  desc:'Rose throws Lamby at a monster: a light Clobber hit, and Lamby stays stuck on it. When her next turn begins she tackles it to get him back: two quick Clobber hits, then a hug with both Lambies gives her a small shield.'};
// Fort Lamby (was Sofa-Cushion Citadel): a 25% Max HP shield on every family member, and nobody can be pushed back for 3 turns. 3-round cooldown.
B3_SKILLS.sofa_cushion_citadel={id:'sofa_cushion_citadel',vibe:'rose_cozy',slot:'s4',name:'Fort Lamby',pep:3,flavor:['support'],power:0,hits:0,
  target:'self',tags:[],composure:0,cooldown:3,
  effects:[{op:'shield',pct:.25,to:'allies'},{op:'status',id:'pillow_fort',to:'allies'}],line:null,
  short:'Shields the whole family. Nobody gets pushed back.',
  desc:'Rose sets Lamby and Backup Lamby down as lookouts on a pillow fort: every family member gets a shield of 25% of their HP and cannot be pushed back on the turn bar for 3 turns. Rose needs 3 rounds before she can build it again.'};
// Lamby Group Hug (was Kingdom of Ten-Thousand Blankets; Grand Capstone): Big Squeeze (Tom approved, cozyrosie3): every family member heals 30%, is cleansed and gets a shield of 20% of their HP;
// lambyhug1 (Tom's work order, 2026-12-01): the Sizzle hit lands on every monster at once, on the smash-hug, instead of waiting for Rose's next turn (heavy at the all-monsters share, as before;
// Toasty, Pet Peeves and Composure follow the normal hit rules).
B3_SKILLS.kingdom_of_ten_thousand_blankets={id:'kingdom_of_ten_thousand_blankets',vibe:'rose_cozy',slot:'cap',name:'Lamby Group Hug',pep:5,flavor:['sizzle'],power:'heavy',hits:1,
  target:'all_foes',tags:[],composure:0,
  effects:[{op:'heal',pct:.30,to:'allies'},{op:'cleanse',to:'allies'},{op:'shield',pct:.20,to:'allies'},{op:'damage'}],
  line:null,
  short:'Heals and shields the family. Sizzle hits every monster.',
  desc:'Lamby and Backup Lamby hug the whole family: everyone heals 30% of their HP, every debuff clears and everyone gets a shield of 20% of their HP. Then the two Lambies squeeze the monsters in a warm Sizzle hug that hits every one of them.'};

// ---- Prankster (third Vibe, stage 19; sig 0) ----
B3_VIBES.rose_prank={id:'rose_prank',owner:'rose',name:'Prankster',sig:0,lean:'tempo',
  subtitles:['Giggle Bug','Twin-Lamb Trickster','Playground Legend'],
  trait:'too_loud_for_secrets',basic:'sneaky_nose_boop',skills:['supersonic_raspberry','nanas_joy_buzzer_high_five','rubber_snake_toss','backup_lamby_bait_and_switch','mega_whoopee_cushion_trap'],
  quirks:['nanas_card_trick','upside_down_pilot_wings'],counter:null};
// Too Loud for Secrets: a monster with less than half its Composure pips left deals 20% less to Rose (a `reduce` mod, read in b3Hit with the attacker in view).
B3_TRAITS.too_loud_for_secrets={id:'too_loud_for_secrets',vibe:'rose_prank',name:'Too Loud for Secrets',
  mods:[{stat:'reduce',kind:'loud',v:.20,when:{attackerPips:.5}}],
  desc:'A monster that has less than half its Composure left is so rattled by Rose’s volume that it deals 20% less damage to her.'};
B3_SKILLS.sneaky_nose_boop={id:'sneaky_nose_boop',vibe:'rose_prank',slot:'basic',name:'Sneaky Nose Boop',pep:0,flavor:['racket'],power:'light',hits:1,
  target:'foe',tags:[],composure:0,effects:[{op:'damage'},{op:'status',id:'nose_boop',to:'target'},{op:'status',id:'nose_swift',to:'self'}],line:null,
  short:'Light hit. Steals 10% Speed for a turn.',
  desc:'Light Racket hit. The monster is 10% slower and Rose 10% faster until their next turns end.'};
// Supersonic Raspberry: light Racket (my call). 1 Composure pip if the monster is winding up an act; a second if the hit was a Pet Peeve hit or a Detonation.
B3_SKILLS.supersonic_raspberry={id:'supersonic_raspberry',vibe:'rose_prank',slot:'s1',name:'Supersonic Raspberry',pep:2,flavor:['racket'],power:'light',hits:1,
  target:'foe',tags:[],composure:0,effects:[{op:'damage'},{op:'composure',n:1,to:'target',when:'targetCharging'},{op:'composure',n:1,to:'target',when:'chargingBoost'}],line:null,
  short:'Light hit. Pips off a monster winding up an act.',
  desc:'Light Racket hit. If the monster is winding up an act it loses 1 Composure pip, 2 if this was a Pet Peeve hit or set off a Prime.'};
// Backup-Lamby Bait & Switch (spec v12.1 4.3, Updated in v12kitsb): heavy Racket (was standard). The bait draws the monsters' aim: Rose cannot be aimed at
// until her next turn begins, then the later part (the `later` op, as Give Lamby Back! is) leaps out from behind the monster with a push of 35.
B3_SKILLS.backup_lamby_bait_and_switch={id:'backup_lamby_bait_and_switch',vibe:'rose_prank',slot:'s4',name:'Backup-Lamby Bait & Switch',pep:4,flavor:['racket'],power:'heavy',hits:1,
  target:'foe',tags:[],composure:0,
  effects:[{op:'status',id:'lamby_hide',to:'self'},{op:'later',name:'BOOOOO!',effects:[{op:'damage',flavor:['racket'],power:'heavy',to:'target'},{op:'push',n:35,to:'target'}]}],line:null,
  short:'Hide now, leap out next turn: heavy hit, push 35.',
  desc:'Rose sets Backup Lamby down as bait and hides: monsters cannot aim at her until her next turn begins. Then she leaps out from right behind the monster for a heavy Racket hit that pushes it back 35 ticks.'};
B3_SKILLS.mega_whoopee_cushion_trap={id:'mega_whoopee_cushion_trap',vibe:'rose_prank',slot:'cap',name:'Mega Whoopee-Cushion Trap',pep:5,flavor:['racket'],power:'standard',hits:1,
  target:'all_foes',tags:[],composure:0,
  effects:[{op:'damage'},{op:'strip',kind:'stance',to:'target'},{op:'status',id:'embarrassed',to:'nonBossTargets'},{op:'status',id:'shamed',to:'bossTargets'},{op:'composure',n:1,to:'bossTargets'}],line:null,
  short:'Hits all, drops stances, fumbles multi-hit acts.',
  desc:'Standard Racket hit on every monster. Each loses its stance and fumbles multi-hit acts (only the first hit lands) for 2 turns. A Boss also gets 25% less Attack and loses 1 Composure pip.'};
// Nana's Card Trick: delaying a monster (a push on the turn bar from Rose) takes 1 minor buff off it for Rose; if there is none, a Pep candy goes to a random family member (once an action).
B3_QUIRKS.nanas_card_trick={id:'nanas_card_trick',vibe:'rose_prank',name:'Nana’s Card Trick',
  on:'barMoved',carrier:'source',pushed:true,tgtFoe:true,limit:'action',show:true,effects:[{op:'steal',n:1,to:'target'},{op:'pep',n:1,to:'randomAlly',when:'notStolen'}],
  desc:'When Rose delays a monster’s turn she steals 1 buff from it, or tosses a Pep candy to a random family member if it has none (once an action).'};
// Upside-Down Pilot Wings: at 8 or more Pep, her Skills (not her Basic) ignore Evasion, shields and a Guard Stance (a `pierce` mod, b3Hit in engine/b3-resolve.js).
B3_QUIRKS.upside_down_pilot_wings={id:'upside_down_pilot_wings',vibe:'rose_prank',name:'Upside-Down Pilot Wings',
  mods:[{stat:'pierce',kind:'wings',v:1,when:{notBasic:true,pepAtLeast:8}}],
  desc:'With 8 or more Pep, Rose’s Skills ignore monster shields, Evasion and Guard Stances.'};

// v12.1 new moves (spec v12.1 section 4.3). Entered as SOON rows in v12kitsa; their rules are written in v12kitsb. Overpep (Stage B) is not built.
// Giant Bubble-Gum POP!: standard Clobber and Bubble Gum (15% less Defense and 15% slower, 2 turns).
B3_SKILLS.giant_bubble_gum_pop={id:'giant_bubble_gum_pop',vibe:'rose_sugar',slot:'s1',name:'Giant Bubble-Gum POP!',pep:2,flavor:['clobber'],power:'standard',hits:1,
  target:'foe',tags:[],composure:0,effects:[{op:'damage'},{op:'status',id:'gum_stuck',to:'target'}],line:null,
  short:'Hit. Lowers the monster\u2019s Defense and Speed.',
  desc:'Rose blows a gum bubble bigger than her head and it bursts in the monster\u2019s face: a standard Clobber hit that cuts Defense and Speed by 15% for 2 turns.'};
// Piping-Hot Cocoa Splash: standard Sizzle on a row (Toasty, 2 turns, by the normal Prime rule) and Cocoa Rush on Rose (15% faster, 1 turn).
B3_SKILLS.piping_hot_cocoa_splash={id:'piping_hot_cocoa_splash',vibe:'rose_sugar',slot:'s3',name:'Piping-Hot Cocoa Splash',pep:3,flavor:['sizzle'],power:'standard',hits:1,
  target:'foe_row',tags:[],composure:0,effects:[{op:'damage'},{op:'status',id:'cocoa_rush',to:'self'}],line:null,
  short:'Row hit. Toasty, and a Speed boost for Rose.',
  desc:'Rose tips a steaming mug of cocoa across a row: a standard Sizzle hit that leaves them Toasty for 2 turns and gives Rose 15% more Speed for 1 turn.'};
// Backup-Lamby Snuggle Tuck: a standard heal (20%), the heaviest debuff cleared, and Snuggle Tuck (15% more Defense, 2 turns).
B3_SKILLS.backup_lamby_snuggle_tuck={id:'backup_lamby_snuggle_tuck',vibe:'rose_cozy',slot:'s2',name:'Backup-Lamby Snuggle Tuck',pep:2,flavor:['support'],power:0,hits:0,
  target:'ally',tags:[],composure:0,effects:[{op:'heal',pct:'standard'},{op:'cleanse',n:1},{op:'status',id:'snuggled',to:'target'}],line:null,
  short:'Heals an ally, clears a debuff, adds Defense.',
  desc:'Rose wraps an ally in a fleece blanket and tucks Backup Lamby in: a 20% heal, clears 1 debuff and gives 15% more Defense for 2 turns.'};
// The Floor Is Lava!: standard Sizzle on a row (Toasty, 2 turns) and a pillow shield of 15% Max HP on Rose.
B3_SKILLS.lamby_floor_is_lava={id:'lamby_floor_is_lava',vibe:'rose_cozy',slot:'s3',name:'The Floor Is Lava!',pep:3,flavor:['sizzle'],power:'standard',hits:1,
  target:'foe_row',tags:[],composure:0,effects:[{op:'damage'},{op:'shield',pct:.15,to:'self'}],line:null,
  short:'Row hit. Toasty, and a pillow shield for Rose.',
  desc:'Rose yells that the floor is lava and hops across the pillows: a standard Sizzle hit on a row that leaves them Toasty for 2 turns and gives Rose a shield of 15% Max HP.'};
// Nana's Joy-Buzzer High-Five: standard Racket, 1 buff stolen and handed to a random family member (the steal op's `give`, engine/b3-ops.js), and Buzzed
// (20% less Defense, 2 turns). My call: "a random ally" may be Rose herself, as randomAlly is everywhere else.
B3_SKILLS.nanas_joy_buzzer_high_five={id:'nanas_joy_buzzer_high_five',vibe:'rose_prank',slot:'s2',name:'Nana\u2019s Joy-Buzzer High-Five',pep:3,flavor:['racket'],power:'standard',hits:1,
  target:'foe',tags:[],composure:0,effects:[{op:'damage'},{op:'steal',n:1,give:'randomAlly',to:'target'},{op:'status',id:'buzzed',to:'target'}],line:null,
  short:'Shock hit. Steals a buff, lowers Defense.',
  desc:'Rose offers a high five with a buzzer in her hand: a standard Racket hit that steals 1 buff for a random family member and cuts Defense by 20% for 2 turns.'};
// Rubber-Snake Toss: standard Racket on a row, each monster it hit pushed 15 ticks back, and every stance dropped (Guard Stance and the monsters' own guards).
B3_SKILLS.rubber_snake_toss={id:'rubber_snake_toss',vibe:'rose_prank',slot:'s3',name:'Rubber-Snake Toss',pep:3,flavor:['racket'],power:'standard',hits:1,
  target:'foe_row',tags:[],composure:0,effects:[{op:'damage'},{op:'push',n:15,to:'target'},{op:'strip',kind:'stance',to:'target'}],line:null,
  short:'Row hit. Pushes foes back, drops their guard.',
  desc:'Rose flings a rubber snake across the floor: a standard Racket hit on a row that pushes each monster 15 ticks back down the turn bar and drops Guard Stance.'};
