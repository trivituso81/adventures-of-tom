'use strict';
// data/b3-forks.js — Battle 3: the fork paths of every Core Skill (spec v12.1 sections 1.3 and 4, Stage C, build v12ledger). Loads after data/b3-overpep.js (the kit files define the Skills).
// At Vibe Rank 5 each Core Skill (slot s1 to s4) has Path A (the default) and Path B, switched freely outside battle. 30 Vibes x 4 Skills x 2 paths = 240 paths.
// `fk(id, A, B)` puts {A, B} on the Skill as `fork`. A path is a row {n (its name), t (the one plain line the player reads), and the patch}:
//   tpl     one of the eight templates of spec 1.3 (engine/b3-fork.js B3_FORK_TPL)           set     fields of the Skill that change (a wider `target` above all)
//   add     effects put after the Skill's own     addFirst  effects put before them            edit    [[match, fields]]: fields changed on the first effect that has the match
//   potMul / potWide / rec / fn: a number, a number, a number added to Base Recovery, and a function (D, T) that changes the copy of the Skill (T.swap changes the status a Skill puts on)
// Where the live row differs from the printed spec line (the Stage A kit rows kept their live numbers) the path says what it does on the live row: docs/handoff/v12ledger.md "Calls I made".
// New statuses a path puts on are defined here with fkSt (kept off the enumerable table B3_STATUS: the guide's lists and the checks that walk the table do not change).
const FK_NAMES={lingering:'Lingering Effect',spark:'Pep Spark',wide:'Wide Reach',shove:'Tempo Shove',breaker:'Breaker Edge',poise:'Iron Poise',quick:'Quick Tempo',heavy:'Heavy Impact'};
const FK_TEXT={lingering:'Statuses, buffs and shields this Skill applies last 1 turn longer.',spark:'Refunds 1 Pep when it hits a Pet Peeve or removes a debuff from an ally. Once a round.',
  wide:'Damage, healing and shields are 20% bigger when it reaches 2 or more targets.',shove:'Each monster it hits is pushed 15 ticks. An ally-only Skill pulls each ally 15 ticks.',
  breaker:'Shaves 1 more Composure from a monster it hits that holds a Prime or a debuff.',poise:'The user gains a shield of 15% Max HP.',quick:'Base Recovery is 15 lower.',heavy:'Damage, healing and shields are 25% bigger.'};
const tp=k=>({tpl:k,n:FK_NAMES[k],t:FK_TEXT[k]});
function fk(id,A,B) { const S=B3_SKILLS[id]; if(!S) throw new Error('fork row for an unknown Skill: '+id); Object.defineProperty(S,'fork',{value:{A,B},enumerable:true,writable:true,configurable:true}); }
// A new status: kind buff or debuff (or mark), n turns, its mods, one plain sentence. Extra fields (flags, on, regen) go in `x`.
const FK_COLOR={buff:'#8fd6a0',debuff:'#e0a0a0',mark:'#e0c08f'};
function fkSt(id,name,kind,n,mods,desc,x) {
  if(B3_STATUS[id]) throw new Error('fork status exists: '+id);
  Object.defineProperty(B3_STATUS,id,{value:Object.assign({id,name,kind,group:null,dur:{n,unit:'turn'},mods:mods||[],flags:[],short:name.toUpperCase().slice(0,10),color:FK_COLOR[kind],weight:4,desc},x||{}),enumerable:false,writable:true,configurable:true});
}
const fkAdd=(...e)=>({add:e}),fkStat=(id,to)=>({op:'status',id,to:to||'target'});
// ---- the statuses the paths add ----
fkSt('dust_storm','Dust Storm','debuff',2,[{stat:'def',kind:'dustStorm',v:-.20}],'20% less Defense.');
fkSt('loud_crunch','Loud Crunch','debuff',2,[{stat:'def',kind:'loudCrunch',v:-.25}],'25% less Defense.');
fkSt('rattled_loud','Rattled','debuff',2,[{stat:'atk',kind:'rattledLoud',v:-.25}],'25% less Attack.');
fkSt('sour_batch','Sour Batch','debuff',2,[{stat:'def',kind:'sour',v:-.10}],'10% less Defense. A second sour bounce makes it 20%.');
fkSt('sour_batch_2','Sour Batch','debuff',2,[{stat:'def',kind:'sour',v:-.10}],'10% less Defense. A second sour bounce makes it 20%.');
fkSt('super_glued','Super-Glued','debuff',2,[],'Cannot change rows.',{flags:['rowLock']});
fkSt('double_turn','Double Turn','buff',3,[{stat:'critDmg',kind:'doubleTurn',v:.25}],'+25% Crit Damage for the next attack Skill.',{flags:['pushImmune'],on:{actionEnd:{carrier:'source',attacks:true,consume:true,effects:[]}}});
fkSt('poise_duet','Duet Cue','buff',3,[{stat:'crit',kind:'poise',v:.25}],'+25% Crit Rate for the next attack Skill.',{flags:['pushImmune'],on:{actionEnd:{carrier:'source',attacks:true,consume:true,effects:[]}}});
fkSt('cone_ten','Cone-Ten Heat','debuff',2,[{stat:'def',kind:'coneTen',v:-.20}],'20% less Defense.');
fkSt('tandem_lane','Tandem Lane','buff',2,[{stat:'spd',kind:'tandemLane',v:.15}],'15% faster.');
fkSt('soaking_coat','Soaking Coat','debuff',1,[{stat:'atk',kind:'soakingCoat',v:-.20}],'20% less Attack.');
fkSt('zoomies','Zoomies','buff',2,[{stat:'spd',kind:'zoomies',v:.25}],'25% faster.');
fkSt('behind_tom','Behind Tom','buff',1,[{stat:'reduce',kind:'behindTom',v:.35,when:{aoe:true}}],'Takes 35% less damage from area attacks.');
fkSt('victory_trot','Victory Trot','buff',2,[{stat:'spd',kind:'victoryTrot',v:.25}],'25% faster.');
fkSt('iron_cuff','Iron Cuff','debuff',2,[{stat:'def',kind:'ironCuff',v:-.15}],'15% less Defense.');
fkSt('shift_commander','Shift Commander','buff',2,[{stat:'def',kind:'shiftCommander',v:.20}],'20% more Defense.');
fkSt('spiced_share','Shared Jar','buff',3,[{stat:'out',kind:'spicedShare',v:.20,when:{flavor:'sizzle'}}],'Sizzle damage is 20% bigger.');
fkSt('melted_armor','Melted Armor','debuff',2,[{stat:'def',kind:'meltedArmor',v:-.30}],'30% less Defense.');
fkSt('heavy_tackle','Heavy Tackle','debuff',2,[{stat:'def',kind:'heavyTackle',v:-.20}],'20% less Defense.');
fkSt('extra_credit','Extra Credit','mark',2,[],'The next family member to hit it heals 10% of their Max HP.',{on:{afterHit:{carrier:'target',fromParty:true,consume:true,react:true,effects:[{op:'heal',pct:.10,to:'attacker'}]}}});
fkSt('quiet_corner','Quiet Corner','debuff',1,[],'Cannot put a buff on itself.',{flags:['noBuff']});
fkSt('protein_boost','Protein Boost','buff',2,[{stat:'atk',kind:'proteinBoost',v:.15}],'15% more Attack.');
fkSt('surge_protector','Surge Protector','buff',1,[{stat:'reduce',kind:'surgeProtector',v:.20,when:{flavorOrAoe:'razzle'}}],'Takes 20% less damage from Razzle and area attacks.');
fkSt('unsportsmanlike','Unsportsmanlike','debuff',2,[{stat:'atk',kind:'unsportsmanlike',v:-.20}],'20% less Attack.');
fkSt('live_arc','Live Arc','mark',2,[{stat:'taken',kind:'liveArc',v:.15,when:{flavor:'razzle'}}],'Takes 15% more Razzle damage.');
fkSt('sticky_berry','Sticky Berry','debuff',2,[{stat:'acc',kind:'stickyBerry',v:-.20}],'Its attacks miss 20% more often.');
fkSt('sibling_rivalry','Sibling Rivalry','buff',2,[{stat:'atk',kind:'siblingRivalry',v:.25}],'25% more Attack.');
fkSt('sharp_sting','Sharp Sting','debuff',2,[{stat:'def',kind:'sharpSting',v:-.20}],'20% less Defense.');
fkSt('crowbar_leverage','Crowbar Leverage','debuff',2,[{stat:'def',kind:'crowbar',v:-.20}],'20% less Defense.');
fkSt('pace_run_atk','Tempo Push','buff',2,[{stat:'atk',kind:'tempoPush',v:.20}],'20% more Attack.');

// ================================ Tom ================================
fk('zone_one_blockade',
  {n:'Gate Agent',t:'The counter hip-check also inflicts -20% Spd.',fn:(D,T)=>T.swap(D,'zone_one','a',S=>{ S.name='Gate Agent Blockade'; S.on.afterHit.effects.push({op:'status',id:'slow',to:'attacker'}); })},
  {n:'Pre-Board',t:'Grants Tom a 15% Max HP shield on cast.',add:[{op:'shield',pct:.15,to:'self'}]});
fk('suite_door_slide',
  {n:'Pod Upgrade',t:'A hit it redirects pays Tom 2 Pep instead of 1, once a round.',fn:(D,T)=>T.swap(D,'suite_door','a',S=>{ S.name='Pod Upgrade'; S.intercept.pep=2; })},
  {n:'Privacy Screen',t:'Blocks status riders on the allies it covers.',fn:(D,T)=>T.swap(D,'suite_door','b',S=>{ S.name='Privacy Screen'; S.flags.push('noRiders'); })});
fk('overhead_bin_bag_bash',tp('lingering'),tp('spark'));
fk('gate_podium_mic_change',tp('breaker'),tp('poise'));
fk('cartridge_blow',
  {n:'Dust Storm',t:'Also puts -20% Def on the monster for 2 turns.',add:[fkStat('dust_storm')]},
  {n:'Double Tap',t:'Also hits a second random monster at 60% power.',add:[{op:'splash',flavor:'racket',share:.6,of:'dealt',to:'randomOtherFoe'}]});
fk('winged_shell_lock_on',
  {n:'Screen Glare',t:'The surge does 50% more damage to a monster that holds a buff or is the fastest.',fn:(D,T)=>T.swap(D,'winged_shell','a',S=>{ S.name='Screen Glare'; const d=S.on.actionDeclared.effects.find(e=>e.op==='damage'); d.bonus={if:'buffedOrFastest',add:.5}; })},
  {n:'Static Arc',t:'The surge splashes 50% as Razzle onto the monsters beside.',fn:(D,T)=>T.swap(D,'winged_shell','b',S=>{ S.name='Static Arc'; S.on.actionDeclared.effects.push({op:'splash',flavor:'razzle',share:.5,of:'dealt',to:'attackerNeighbors'}); })});
fk('strategy_guide_bookmark',tp('lingering'),tp('spark'));
fk('four_player_couch_co_op',tp('wide'),tp('shove'));
fk('sheet_pan_bribe',
  {n:'Extra Frosting',t:'The first heal rises to 25% Max HP.',edit:[[{op:'heal'},{pct:.25}]]},
  {n:'Espresso Glaze',t:'Sugar Kick also pulls the ally 20 ticks forward.',fn:(D,T)=>T.later(D,[{op:'pull',n:20,to:'target'}])});
fk('five_hundred_degree_boule',
  {n:'Crispy Ear',t:'Shaves 1 more Composure from Drenched monsters it hits.',addFirst:[{op:'forkMarkWith',id:'drenched'}],add:[{op:'forkPipsWith',id:'drenched',n:1}]},
  {n:'Thick Crumb',t:'The shield grows 15% Max HP for each Oven Temp stage.',edit:[[{op:'shield'},{perCounter:{counter:'oven',add:.15}}]]});
fk('proofing_drawer_warmth',tp('lingering'),tp('spark'));
fk('pastry_torch_creme_brulee',tp('wide'),tp('shove'));

// ================================ Grace ================================
fk('needoh_stretch_pass',
  {n:'Snap-Back',t:'Also cleanses Slow and Fatigue.',add:[{op:'cleanse',ids:['slow','fatigue'],to:'target'}]},
  {n:'Double Squeeze',t:'Also gives +20% Attack alongside the Speed.',fn:(D,T)=>T.swap(D,'stress_melted','b',S=>{ S.name='Double Squeeze'; S.mods.push({stat:'atk',kind:'needohSqueeze',v:.20}); })});
fk('crunchy_sugar_cube_pop',
  {n:'Loud Crunch',t:'-25% Def on the monsters it interrupts.',add:[fkStat('loud_crunch','interruptedTargets')]},
  {n:'Stress Relief',t:'Refunds 1 Pep to Grace when it cancels a wound-up act.',add:[{op:'forkIf',cond:'interrupted',effects:[{op:'pep',n:1,to:'self'}]}]});
fk('sparkle_gel_mochi_bounce',tp('lingering'),tp('spark'));
fk('mystery_blind_box_unbox',tp('breaker'),tp('poise'));
fk('safety_scissor_trim',tp('quick'),tp('heavy'));
fk('open_string_violin_screech',
  {n:'Rosin Cloud',t:'Adds -15% Spd alongside the -20% Atk.',fn:(D,T)=>T.swap(D,'off_key','a',S=>{ S.name='Rosin Cloud'; S.mods.push({stat:'spd',kind:'rosinCloud',v:-.15}); })},
  {n:'Solo Earworm',t:'35% more damage if only 1 monster stands.',edit:[[{op:'damage'},{bonus:{if:'soloFoe',add:.35}}]]});
fk('sticker_book_collage_bomb',tp('wide'),tp('shove'));
fk('bedazzle_gun_glue_trap',
  {n:'Rhinestone Spikes',t:'The glue deals double chip damage.',fn:(D,T)=>T.hswap(D,'glue_trap','a',H=>{ H.name='Rhinestone Spikes'; H.effects.unshift(Object.assign({},H.effects.find(e=>e.op==='damage'))); })},
  {n:'Super-Glue',t:'Monsters the glue catches cannot change rows.',fn:(D,T)=>T.hswap(D,'glue_trap','b',H=>{ H.name='Super-Glue'; H.effects.push({op:'status',id:'super_glued',to:'target'}); })});
fk('five_six_seven_eight',
  {n:'Aerial Prep',t:'Grace is Airborne after she swaps.',add:[{op:'forkIf',cond:'swapped',effects:[fkStat('airborne','self')]}]},
  {n:'Off-Beat Trip',t:'Also inflicts Slow on the monster she swapped with.',add:[{op:'forkIf',cond:'swapped',effects:[fkStat('slow','swappedFoe')]}]});
fk('hip_hop_isolation_pop',tp('lingering'),tp('spark'));
fk('showstopper_ringmaster_belt',tp('wide'),tp('shove'));
fk('good_scrunchie_pirouette',
  {n:'Double Turn',t:'Poise also adds 25% Crit Damage.',add:[fkStat('double_turn','self')]},
  {n:'Duet Cue',t:'Half of Poise (+25% Crit Rate) goes to the ally beside Grace.',add:[fkStat('poise_duet','actorNeighbor')]});

// ================================ Rose ================================
fk('giant_bubble_gum_pop',tp('quick'),tp('heavy'));
fk('the_floor_is_lava',
  {n:'Sour Batch',t:'Each bounce puts -10% Def on the monster it lands on, up to -20%.',add:[{op:'forkSour'}]},
  {n:'Focus Handful',t:'All the bounces land on one monster.',set:{target:'foe'}});
fk('piping_hot_cocoa_splash',tp('wide'),tp('shove'));
fk('giddyup_tata_launch',
  {n:'Extra Square',t:'The ally Attack buff rises to +30%.',fn:(D,T)=>T.swap(D,['giddyup','choc_boost'],'a',S=>{ S.name='Extra Square'; for(const m of S.mods) if(m.stat==='atk') m.v=.30; })},
  {n:'Melty Mess',t:'The Toasty it leaves lasts 3 turns instead of 2.',add:[{op:'prime',id:'toasty',n:3,to:'target'}]});
fk('tattered_lamby_boomerang',
  {n:'Big Hug',t:'The self-shield also goes to the lowest-HP ally.',fn:(D,T)=>T.later(D,[{op:'shield',pct:.1,to:'lowestOtherAlly'}])},
  {n:'Ankle Latch',t:'The stuck Lamby also slows the monster -20% Spd.',fn:(D,T)=>T.swap(D,'lamby_stuck','b',S=>{ S.name='Ankle Latch'; S.mods.push({stat:'spd',kind:'ankleLatch',v:-.20}); })});
fk('sofa_cushion_citadel',
  {n:'Pillow Turret',t:'Shielded allies deal 15% more Clobber and Sizzle damage.',fn:(D,T)=>T.swap(D,'pillow_fort','a',S=>{ S.name='Pillow Turret'; S.mods.push({stat:'out',kind:'pillowTurret',v:.15,when:{shielded:true,flavorAny:['clobber','sizzle']}}); })},
  {n:'Fast Rebuild',t:'The cooldown drops from 3 rounds to 2.',set:{cooldown:2}});
fk('backup_lamby_snuggle_tuck',tp('lingering'),tp('spark'));
fk('lamby_floor_is_lava',tp('wide'),tp('shove'));
fk('supersonic_raspberry',
  {n:'Extra Loud',t:'Also puts -25% Atk on the monster for 2 turns.',add:[fkStat('rattled_loud')]},
  {n:'Belly Laugh',t:'Refunds 1 Pep on a Pet Peeve hit.',add:[{op:'forkBelly'}]});
fk('backup_lamby_bait_and_switch',
  {n:'Jump-Scare',t:'The ambush always crits.',fn:(D,T)=>T.edit(D,{op:'damage'},{crit:true})},
  {n:'Decoy Fluff',t:'Backup Lamby soaks 1 single-target hit for the family while Rose hides.',fn:(D,T)=>T.swap(D,'lamby_hide','b',S=>{ S.name='Decoy Fluff'; S.flags.push('decoy'); })});
fk('nanas_joy_buzzer_high_five',tp('lingering'),tp('spark'));
fk('rubber_snake_toss',tp('wide'),tp('shove'));

// ================================ Deedee ================================
fk('deedee_makes_it_better',
  {n:'Double Chart',t:'Bounces half the heal to the lowest-HP other ally.',add:[{op:'heal',pct:'standard',share:.5,to:'lowestOtherAlly'}]},
  {n:'Vitamin Shot',t:'Gives the +20% Atk even when no debuff was cleared.',edit:[[{op:'status',id:'all_better'},{when:null}]]});
fk('alcohol_swab_wipe',
  {n:'Sterile Field',t:'Strips 2 buffs instead of 1.',edit:[[{op:'strip'},{n:2}]]},
  {n:'Sharp Sting',t:'Also Drenches the monster for 2 turns and cuts its Def 20%.',add:[{op:'prime',id:'drenched',to:'target'},fkStat('sharp_sting')]});
fk('cherry_cup_liquid_medicine',tp('wide'),tp('shove'));
fk('bring_a_jacket_ward',tp('lingering'),tp('poise'));
fk('twisted_towel_laundry_snap',tp('quick'),tp('heavy'));
fk('wet_floor_hazard',
  {n:'Extra Suds',t:'Trips 3 monsters instead of 2.',fn:(D,T)=>T.hswap(D,'wet_floor','a',H=>{ H.name='Extra Suds'; H.uses=3; })},
  {n:'Caution Cone',t:'Pushes each monster that slips 20 ticks back.',fn:(D,T)=>T.hswap(D,'wet_floor','b',H=>{ H.name='Caution Cone'; H.effects.push({op:'push',n:20,to:'target'}); })});
fk('hand_me_my_glasses_scrub',
  {n:'Deep Suction',t:'Cracks 10% of the monster\'s Def for the rest of the fight, once a fight.',add:[{op:'crack',n:.10,once:'vacuumram',to:'target'}]},
  {n:'Carpet Lines',t:'Pulls Deedee forward 15 ticks for every buff it takes.',add:[{op:'forkPullPer',n:15}]});
fk('toilet_brush_bleach_blitz',tp('wide'),tp('shove'));
fk('tupperware_leftover_pack',tp('quick'),tp('heavy'));
fk('warm_apple_muffins',
  {n:'Fresh Out of the Tin',t:'Every ally also gets a 15% Max HP shield.',add:[{op:'shield',pct:.15,to:'allies'}]},
  {n:'Cinnamon Spice',t:'Stuffed Ward lasts 3 turns.',edit:[[{op:'status',id:'stuffed_ward'},{n:3}]]});
fk('wine_o_clock_pour',
  {n:'Heavy Pour',t:'Gives +3 Pep instead of +2.',edit:[[{op:'pep'},{n:3}]]},
  {n:'Splash Zone',t:'Drenches every monster for 2 turns, not only the row it hits.',add:[{op:'prime',id:'drenched',to:'foes'}]});
fk('broiled_until_certain_salmon',tp('breaker'),tp('poise'));

// ================================ TNB ================================
fk('center_the_bowl',
  {n:'Thick Wall',t:'The shield rises to 40% Max HP.',edit:[[{op:'shield'},{pct:.4}]]},
  {n:'Smooth Spin',t:'Pulls the ally 15 ticks forward.',add:[{op:'pull',n:15,to:'target'}]});
fk('three_am_kiln_firing',
  {n:'Cone-Ten Heat',t:'-20% Def on the Toasty monsters it hits.',add:[fkStat('cone_ten','targetsWith:toasty')]},
  {n:'Studio Warmth',t:'Heals every Fired Glaze holder 15% HP.',add:[{op:'heal',pct:.15,to:'alliesWithGlaze'}]});
fk('bisque_shard_sling',tp('quick'),tp('heavy'));
fk('stoneware_slip_splash',tp('wide'),tp('shove'));
fk('e_bike_tag_along',
  {n:'Pedal Assist',t:'The ally also gets +1 Pep.',add:[{op:'pep',n:1,to:'target'}]},
  {n:'Tandem Lane',t:'TNB also gets +15% Spd for 2 turns.',add:[fkStat('tandem_lane','self')]});
fk('waymo_tailgate_rescue',
  {n:'Full Lidar',t:'The Dazzled it leaves lasts 3 turns instead of 2.',add:[{op:'prime',id:'dazzled',n:3,to:'foes'}]},
  {n:'Smooth Drop-Off',t:'The ally it reaches gets a 25% Max HP shield.',add:[{op:'shield',pct:.25,to:'target'}]});
fk('metro_tap_card_hop',tp('lingering'),tp('quick'));
fk('crosswalk_kickturn_spray',tp('wide'),tp('shove'));
fk('flying_popcorn_jump_scare',
  {n:'Extra Napkins',t:'Cleanses 1 debuff from TNB, or from the ally beside him.',add:[{op:'forkNapkins'}]},
  {n:'Hot Oil Drip',t:'Also makes the monster Toasty for 2 turns.',add:[{op:'prime',id:'toasty',to:'target'}]});
fk('dont_go_in_the_basement',
  {n:'Stuffed Crust',t:'Every ally also gets a 15% Max HP shield.',add:[{op:'shield',pct:.15,to:'allies'}]},
  {n:'Extra Mozzarella',t:'-25% Spd instead of -15%.',fn:(D,T)=>T.swap(D,'strung_up','b',S=>{ S.name='Extra Mozzarella'; S.mods.find(m=>m.stat==='spd').v=-.25; })});
fk('pizza_wheel_slice_cut',tp('lingering'),tp('spark'));
fk('brick_oven_peel_toss',tp('breaker'),tp('poise'));

// ================================ Nara ================================
fk('jittery_shake_it_off',
  {n:'Soaking Coat',t:'-20% Atk for 1 turn on the Drenched monsters.',add:[fkStat('soaking_coat','foesWith:drenched')]},
  {n:'Zoomies',t:'Nara gets +25% Spd for 2 turns.',add:[fkStat('zoomies','self')]});
fk('vacuum_cleaner_bolt',
  {n:'Behind Tom',t:'The lowest-HP other ally also takes 35% less area damage for 1 turn.',add:[fkStat('behind_tom','lowestOtherAlly')]},
  {n:'Dust Cloud',t:'Blinds the first monster hit for 1 turn.',add:[{op:'status',id:'blind',n:1,to:'firstTarget'}]});
fk('clingy_shin_lean',tp('quick'),tp('heavy'));
fk('doorbell_panic_bark',tp('breaker'),tp('poise'));
fk('relentless_tug_of_war',
  {n:'Jaw Lock',t:'-30% Def instead of -25%.',fn:(D,T)=>T.swap(D,'tugged','a',S=>{ S.name='Jaw Lock'; S.mods.find(m=>m.stat==='def').v=-.30; })},
  {n:'Shake Loose',t:'Shaves 1 Composure from the monsters it hits that hold a shield or a buff.',add:[{op:'composure',n:1,to:'targetsGuarded'}]});
fk('no_take_only_throw',
  {n:'Share the Ball',t:'The stolen buff goes to an ally too.',edit:[[{op:'steal'},{alsoGive:'randomOtherAlly'}]]},
  {n:'Victory Trot',t:'Nara gets +25% Spd for 2 turns.',add:[fkStat('victory_trot','self')]});
fk('backyard_squirrel_lunge',tp('quick'),tp('heavy'));
fk('porch_rail_perimeter_bark',tp('breaker'),tp('poise'));
fk('weaponized_puppy_eyes',
  {n:'Tragic Tilt',t:'The monster deals 45% less damage next turn instead of 35%.',fn:(D,T)=>T.swap(D,'puppy_eyes','a',S=>{ S.name='Tragic Tilt'; S.mods.find(m=>m.stat==='out').v=-.45; })},
  {n:'Guilt Trip',t:'The monster is also pushed 15 ticks.',add:[{op:'push',n:15,to:'target'}]});
fk('only_off_your_plate',
  {n:'Prime Cut',t:'The warm plate also adds 25% Crit Damage.',fn:(D,T)=>T.swap(D,'plate_warm','a',S=>{ S.name='Prime Cut'; S.mods.push({stat:'critDmg',kind:'primeCut',v:.25}); })},
  {n:'Clean Plate',t:'Clears 1 debuff from both of them.',add:[{op:'cleanse',n:1,to:'target'},{op:'cleanse',n:1,to:'self'}]});
fk('floor_kibble_nose_shove',tp('quick'),tp('heavy'));
fk('velvet_cushion_claim',tp('lingering'),tp('poise'));

// ================================ Boppy ================================
fk('nobody_gets_past_me',
  {n:'Iron Cuff',t:'The counter-grumble also inflicts -15% Def.',fn:(D,T)=>T.swap(D,'nobody_past','a',S=>{ S.name='Iron Cuff Gate'; S.on.afterHit.effects.push({op:'status',id:'iron_cuff',to:'attacker'}); })},
  {n:'Shift Commander',t:'The allies beside Boppy gain +20% Def for 2 turns.',add:[fkStat('shift_commander','actorNeighbors')]});
fk('cross_country_story_1970',
  {n:'Uphill Mile',t:'Shaves 1 Composure pip when it lands.',add:[{op:'composure',n:1,to:'target'}]},
  {n:'Second Wind',t:'Boppy heals 20% HP while he rambles.',add:[{op:'heal',pct:.2,to:'self'}]});
fk('brass_keyring_jingle',tp('quick'),tp('heavy'));
fk('cellblock_roll_call_whistle',tp('wide'),tp('shove'));
fk('its_nothing_its_fine_chomp',
  {n:'Extra Raw',t:'+25% Crit Rate while Spiced Up.',fn:(D,T)=>T.swap(D,'spiced_up','a',S=>{ S.name='Extra Raw'; S.mods.push({stat:'crit',kind:'extraRaw',v:.25}); })},
  {n:'Share a Jar',t:'An ally also gets the +20% Sizzle bonus.',add:[fkStat('spiced_share','nextAlly')]});
fk('crushed_flake_finger_flick',tp('lingering'),tp('spark'));
fk('pickle_jar_bomb_1989',
  {n:'Vintage Brine',t:'Toasty and Five-Alarm both last 3 turns instead of 2.',fn:(D,T)=>{ T.edit(D,{op:'upgrade'},{n:3}); D.effects.splice(D.effects.findIndex(e=>e.op==='upgrade'),0,{op:'prime',id:'toasty',n:3,to:'foes'}); }},
  {n:'Melted Armor',t:'-30% Def on the Five-Alarm monsters.',add:[fkStat('melted_armor','foesWith:five_alarm')]});
fk('back_porch_scoville_dare',tp('breaker'),tp('poise'));
fk('lead_sinker_boat_slam',
  {n:'Heavy Tackle',t:'Also puts -20% Def on the monster for 2 turns.',add:[fkStat('heavy_tackle')]},
  {n:'Double Hook',t:'Builds +2 Tally instead of +1.',add:[{op:'counter',id:'tally',n:1,max:5,to:'self'}]});
fk('trophy_striper_haul',
  {n:'Ice-Chest Keep',t:'Heals Boppy 15% HP.',add:[{op:'heal',pct:.15,to:'self'}]},
  {n:'High Wake',t:'Pushes each monster it hits 15 ticks back.',add:[{op:'push',n:15,to:'target'}]});
fk('chum_bucket_wake_splash',tp('lingering'),tp('spark'));
fk('twin_throttle_sound_swell',tp('quick'),tp('heavy'));

// ================================ Amy ================================
fk('burpee_blitz',
  {n:'Jump-Tuck',t:'The mini-turn allows Skills of up to 3 Pep.',edit:[[{op:'grant'},{maxPep:3}]]},
  {n:'Core Brace',t:'Also gives a 15% Max HP shield on the mini-turn.',add:[{op:'shield',pct:.15,to:'self',needCounter:{id:'reps',min:3}}]});
fk('pace_partner_run',
  {n:'Tempo Push',t:'Also gives +20% Attack to both of them.',add:[fkStat('pace_run_atk'),fkStat('pace_run_atk','self')]},
  {n:'Cool-Down',t:'Cleanses Fatigue and Slow from both of them.',add:[{op:'cleanse',ids:['slow','fatigue'],to:'target'},{op:'cleanse',ids:['slow','fatigue'],to:'self'}]});
fk('resistance_band_snap',tp('lingering'),tp('spark'));
fk('medicine_ball_slam_circuit',tp('wide'),tp('shove'));
fk('green_pen_checkmark',
  {n:'Redo It',t:'Also inflicts Slow for 2 turns.',add:[fkStat('slow')]},
  {n:'Extra Credit',t:'The next family member to hit the monster heals 10% HP.',add:[fkStat('extra_credit')]});
fk('four_tab_binder',
  {n:'Quiet Corner',t:'The monster cannot buff itself for 1 turn.',add:[fkStat('quiet_corner')]},
  {n:'Group Project',t:'The Mix payoff gives +2 Pep to both attackers.',fn:(D,T)=>T.swap(D,'binder','b',S=>{ S.name='Group Project Mark'; S.on.mix.effects.find(e=>e.op==='pep').n=2; })});
fk('morning_meeting_circle',tp('wide'),tp('shove'));
fk('gold_star_sticker',tp('lingering'),tp('poise'));
fk('mom_arm_seatbelt_stop',
  {n:'Full Bench',t:'Covers 3 allies instead of 2.',set:{pair3:true}},
  {n:'Counter Scold',t:'Deals light Racket damage back when an area attack hits.',fn:(D,T)=>T.swap(D,'seatbelt','b',S=>{ S.name='Counter Scold'; S.on={afterHit:{carrier:'target',from:'foe',tags:['aoe'],limit:'action',react:true,effects:[{op:'damage',flavor:['racket'],power:'light',to:'attacker'}]}}; })});
fk('third_row_carpool_swap',tp('lingering'),tp('spark'));
fk('purse_wipe_stern_look',tp('wide'),tp('shove'));
fk('dairy_free_snack_pack',
  {n:'Protein Boost',t:'Every ally also gets +15% Atk for 2 turns.',add:[fkStat('protein_boost','allies')]},
  {n:'Second Pouch',t:'The lowest-HP ally heals an extra 15%.',add:[{op:'heal',pct:.15,to:'lowestHpAlly'}]});

// ================================ Justin ================================
fk('demo_day_prybar',
  {n:'Crowbar Leverage',t:'-20% Def for 2 turns, even if the monster had no shield.',add:[fkStat('crowbar_leverage')]},
  {n:'Salvage',t:'Justin gains half the broken shield for himself.',edit:[[{op:'prybar'},{salvage:.5}]]});
fk('hang_fresh_drywall',
  {n:'Double Sheet',t:'Blocks 3 hits instead of 2.',fn:(D,T)=>T.swap(D,'drywall','a',S=>{ S.name='Double Sheet'; S.hits.n=3; })},
  {n:'Insulated Wall',t:'Also halves Sizzle and Razzle area attacks.',fn:(D,T)=>T.swap(D,'drywall','b',S=>{ S.name='Insulated Wall'; S.mods.push({stat:'reduce',kind:'insulated',v:.5,when:{aoe:true,flavorAny:['sizzle','razzle']}}); })});
fk('laser_level_chalk_snap',tp('quick'),tp('heavy'));
fk('shop_vac_sawdust_blast',tp('wide'),tp('shove'));
fk('dont_touch_the_copper_banner',
  {n:'Three-Phase',t:'Links up to 3 monsters.',add:[{op:'status',id:'copper_link',to:'thirdLinked'}]},
  {n:'Live Arc',t:'Linked monsters take 15% more Razzle damage.',add:[fkStat('live_arc','foesWith:copper_link')]});
fk('main_breaker_flip',
  {n:'Surge Protector',t:'The family takes 20% less Razzle and area damage for 1 turn.',add:[fkStat('surge_protector','allies')]},
  {n:'Overload',t:'Shaves 2 more Composure from a Wired Boss.',add:[{op:'forkOverload'}]});
fk('zip_tie_cable_bundle',tp('quick'),tp('heavy'));
fk('work_lamp_floodlight_sweep',tp('wide'),tp('shove'));
fk('flag_on_the_play',
  {n:'Unsportsmanlike',t:'Also puts -20% Atk on the monster for 2 turns.',add:[fkStat('unsportsmanlike')]},
  {n:'Loss of Down',t:'The pushback rises to 35 ticks.',edit:[[{op:'push'},{n:35}]]});
fk('giant_dad_sneeze',
  {n:'Startled Jump',t:'Pulls the slowest other ally 15 ticks forward.',add:[{op:'pull',n:15,to:'slowestAlly'}]},
  {n:'Allergy Season',t:'Puts Fatigue on every monster for 2 turns.',add:[{op:'status',id:'fatigue',to:'foes'}]});
fk('two_minute_warning_whistle',tp('lingering'),tp('quick'));
fk('bleacher_heckle_wave',tp('wide'),tp('shove'));

// ================================ Olivia ================================
fk('camera_crew_spotlight',
  {n:'Wide Lens',t:'The splash rises from 25% to 45%.',edit:[[{op:'splash'},{share:.45}]]},
  {n:'Harsh Glare',t:'The first monster hit is Blind for 1 turn.',add:[{op:'status',id:'blind',n:1,to:'firstTarget'}]});
fk('is_this_real_fact_check',
  {n:'Double Receipt',t:'Inverts 2 buffs instead of 1.',edit:[[{op:'invert'},{n:2}]]},
  {n:'Live Chyron',t:'An unbuffed monster takes -30% Def and loses 1 Composure pip.',fn:(D,T)=>{ T.swap(D,'fact_exposed','b',S=>{ S.name='Live Chyron'; S.mods.find(m=>m.stat==='def').v=-.30; }); T.add(D,[{op:'composure',n:1,to:'target',when:'notStripped'}]); }});
fk('on_the_record_quote',tp('quick'),tp('heavy'));
fk('teleprompter_speed_read',tp('breaker'),tp('poise'));
fk('diaper_bag_snack_drop',
  {n:'Bottomless Tote',t:'Keeps 1 Mom Prep after spending.',edit:[[{op:'heal'},{perCounter:{counter:'momprep',add:.04,spend:true,keep:1}}]]},
  {n:'Sippy Cup',t:'Also cleanses Fatigue and Bleed from the family.',add:[{op:'cleanse',ids:['fatigue','bleed'],to:'allies'}]});
fk('cool_mist_humidifier',
  {n:'Cold-Pressed Vitamin C',t:'The allies also regain 10% HP at the start of their turns while it lasts.',fn:(D,T)=>T.swap(D,'cool_mist','a',S=>{ S.name='Vitamin C Mist'; S.regen=.10; })},
  {n:'Sticky Berry',t:'Monsters\' attacks miss 20% more for 2 turns.',add:[fkStat('sticky_berry','foes')]});
fk('color_coded_calendar_block',tp('quick'),tp('heavy'));
fk('lachlan_no_tackle',tp('wide'),tp('shove'));
fk('criss_cross_double_under',
  {n:'Speed Wire',t:'One more hit at the top of the Cadence ladder, up to 6.',set:{hitsBy:{counter:'cadence',base:2,per:1,max:6,grow:.15}}},
  {n:'Footwork',t:'+20% Spd alongside the Evasion.',fn:(D,T)=>T.swap(D,'criss_cross','b',S=>{ S.name='Footwork'; S.mods.push({stat:'spd',kind:'footwork',v:.20}); })});
fk('better_than_bobby_hype',
  {n:'Sibling Rivalry',t:'Also gives +25% Atk for 2 turns.',add:[fkStat('sibling_rivalry','self')]},
  {n:'Instant Max',t:'Jumps straight to 3x Cadence.',edit:[[{op:'counter'},{n:3}]]});
fk('jump_rope_tripwire_sweep',tp('wide'),tp('shove'));
fk('dutch_rope_relay_pass',tp('breaker'),tp('poise'));
