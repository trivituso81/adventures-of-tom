'use strict';
// data/b3-overpep.js — Battle 3: the Overpep line of each of the 120 Core Skills (spec v12.1 sections 2.3 and 4, Stage B, build v12overpep).
// Loads after every data/b3-kit-*.js. A row is `ov(id, text, patch)`: `text` is the plain sentence the player reads; `patch` is what changes
// on the Skill (the fields are listed at the top of engine/b3-over.js: set, fx, add, addFirst, edit). The cost (+2 Pep), the Base Recovery (110) and the
// 75% share of a one-target Skill turned into a row are the rules (B3_RULES.overpep); they are never written in a row. The Basic and the Capstone have no row.
// A number the spec leaves out is a call, listed in docs/handoff/v12overpep.md. Every row is played once by tools/b3-check-v12e.js.
const ov=(id,text,patch)=>{ const S=B3_SKILLS[id]; if(!S) throw new Error('Overpep row for a Skill that does not exist: '+id); S.overpep=Object.assign({text},patch||{}); };
const st=(id,to,n)=>Object.assign({op:'status',id,to},n?{n}:null);
const WIDE={set:{target:'foe_row'}},ALL={set:{target:'all_foes'}},PAIR={set:{target:'ally_pair'}},FAM={set:{target:'whole_family'}},FRONT={set:{target:'foe_front'}};
// ---- new statuses and the one hazard the rows need ----
const ovStatus=(id,name,kind,n,mods,desc,extra)=>{ B3_STATUS[id]=Object.assign({id,name,kind,group:null,dur:{n,unit:'turn'},mods,flags:[],short:name.toUpperCase(),color:kind==='buff'?'#ffe27a':'#e8a37a',weight:5,desc},extra||{}); };
ovStatus('zone_aggro','Zone Boss','buff',2,[{stat:'aggro',kind:'zoneBoss',v:.40}],'Everyone in the terminal looks at Tom: monsters aim at him 40% more.');
ovStatus('stretch_atk','Gel Stretch','buff',2,[{stat:'atk',kind:'gelStretch',v:.20}],'A stretchy gel pass fires them up: 20% more Attack.');
ovStatus('ringmaster_atk','Showtime','buff',2,[{stat:'atk',kind:'showtime',v:.15}],'The ringmaster belt gets the crowd going: 15% more Attack.');
ovStatus('pirouette_atk','Pirouette High','buff',2,[{stat:'atk',kind:'pirouetteHigh',v:.30}],'A perfect spin and the scrunchie stays: 30% more Attack.');
ovStatus('choc_boost','Sugar Share','buff',2,[{stat:'atk',kind:'sugarShare',v:.25},{stat:'spd',kind:'sugarShare',v:.25}],'Shared chocolate: 25% more Attack and 25% faster.');
ovStatus('gold_share','Gold Share','buff',2,[{stat:'atk',kind:'goldShare',v:.25}],'Nara shared the gold ball grip: 25% more Attack.');
ovStatus('hype_atk','Trash-Talk Fuel','buff',2,[{stat:'atk',kind:'hypeFuel',v:.25}],'The trash talk worked twice: 25% more Attack.');
ovStatus('cool_mist_o','Juice Geyser Plus','buff',2,[{stat:'reduce',kind:'coolMist',v:.35,when:{tagsAny:['projectile','aoe']}}],'A bigger sticky geyser: takes 35% less damage from thrown attacks and attacks on the whole family.');
ovStatus('lead_cracked','Lead Sinker Dent','debuff',2,[{stat:'def',kind:'leadDent',v:-.15}],'A dent from the lead sinker: 15% less Defense.');
ovStatus('sticker_det','Sticker Seal','debuff',2,[{stat:'def',kind:'stickerSeal',v:0}],'Plastered in stickers: the next Detonation on it takes 1 more Composure pip.',
  {on:{detonation:{carrier:'target',consume:true,effects:[{op:'composure',n:1,to:'target'}]}}});
B3_STATUS.winged_shell_o=Object.assign({},B3_STATUS.winged_shell,{id:'winged_shell_o',name:'Paused (Overpep)',short:'PAUSED',
  on:{actionDeclared:{carrier:'source',answer:'putter',react:true,quiet:true,consume:true,
    effects:[{op:'damage',flavor:['razzle'],power:'heavy',to:'attacker'},{op:'composure',n:1,to:'attacker'},{op:'damage',flavor:['razzle'],power:'light',aoe:true,to:'attackerNeighbors'}]}},
  desc:'Tom paused it: PAUSED, DO NOT TOUCH. If it does anything before Tom’s next turn, even waiting or buffing, unpausing blasts it with a heavy Razzle surge that knocks off 1 Composure pip and sparks the monsters beside it.'});
B3_HAZARDS.glue_trap_o={id:'glue_trap_o',name:'Hot Glue Trap',side:'foe',uses:99,rounds:3,any:true,tags:[],out:0,
  effects:[{op:'damage',flavor:['sizzle','razzle'],power:'light',to:'target'},{op:'status',id:'fatigue',to:'target'},{op:'prime',id:'toasty',to:'target'}],short:'GLUE',color:'#ff9ad0',pop:'STUCK!',verb:'gets stuck in',
  desc:'Hot glue, googly eyes and rhinestones cover the monsters’ floor for 3 rounds. Every monster that acts takes a light Sizzle and Razzle hit, goes Toasty and waits 20% longer after its move.'};

// ================================ Tom: Frequent Flier, Gamer Geek, Star Baker ================================
ov('zone_one_blockade','Tom also takes Guard Stance for 2 turns and draws 40% more aggro.',{add:[st('guard_stance','self',2),st('zone_aggro','self')]});
ov('overhead_bin_bag_bash','The roller bag bowls across a whole row of monsters, not just one.',WIDE);
ov('suite_door_slide','The pod doors cover all allies for 2 turns and give each a 10% shield.',Object.assign({add:[{op:'shield',pct:.10,to:'target'}]},FAM));
ov('gate_podium_mic_change','Hits all monsters and pushes each 15 ticks back.',Object.assign({add:[{op:'push',n:15,to:'target'}]},ALL));
ov('cartridge_blow','Blows dust across a whole row and always gets the 40% bonus.',Object.assign({edit:{0:{bonus:{if:'always',add:.4}}}},WIDE));
ov('strategy_guide_bookmark','Dazzles and cuts Defense 20% on a whole row.',Object.assign({add:[{op:'prime',id:'dazzled',to:'target'}]},WIDE));
ov('four_player_couch_co_op','Sweeps all monsters and pulls 2 allies 15 ticks forward.',Object.assign({edit:{1:{to:'nextAllies2'}}},ALL));
ov('winged_shell_lock_on','The surge fires even if the monster waits or buffs, and sparks the monsters beside it.',{edit:{1:{id:'winged_shell_o'}}});
ov('sheet_pan_bribe','Feeds 2 allies.',PAIR);
ov('proofing_drawer_warmth','Warm steam drifts over a whole row: Toasty and 15% slower.',WIDE);
ov('pastry_torch_creme_brulee','The torch hits a whole row and coats 2 allies.',Object.assign({add:[{op:'shield',pct:.2,to:'nextAlly'}]},WIDE));
ov('five_hundred_degree_boule','Oven Temp jumps to 3 before the shields are worked out.',{addFirst:[{op:'counter',id:'oven',n:3,max:3,to:'self'}]});
ov('needoh_stretch_pass','The ally also gets 20% more Attack and a 15% gel shield.',{add:[st('stretch_atk','target'),{op:'shield',pct:.15,to:'target'}]});
ov('sparkle_gel_mochi_bounce','Bounces across a whole row and Dazzles all of it.',Object.assign({add:[{op:'prime',id:'dazzled',to:'target'}]},WIDE));
ov('crunchy_sugar_cube_pop','Also knocks off 1 Composure pip, always.',{add:[{op:'composure',n:1,to:'target'}]});
ov('mystery_blind_box_unbox','Hits all monsters and gives 2 allies 1 Pep.',Object.assign({edit:{2:{to:'nextAllies2'}}},ALL));
// ================================ Grace: Craft Artist, Stage Performer ================================
ov('safety_scissor_trim','Snips a whole row: 20% less Defense on all of it.',WIDE);
ov('open_string_violin_screech','Also makes every monster wait 20% longer (Fatigue, 2 turns).',{add:[st('fatigue','target')]});
ov('sticker_book_collage_bomb','Plasters every monster. The next Detonation on each takes 1 more Composure pip.',Object.assign({add:[st('sticker_det','target')]},ALL));
ov('bedazzle_gun_glue_trap','The glue lasts 3 rounds and sets monsters Toasty as they get stuck.',{fx:[{op:'hazard',id:'glue_trap_o'}]});
ov('five_six_seven_eight','The swap can reach 35 ticks, and Grace ends up Airborne.',{edit:{1:{max:35}},add:[st('airborne','self')]});
ov('hip_hop_isolation_pop','Adds 2 more isolation hits, and shaves 1 Composure pip if Grace is Airborne.',{set:{hits:5,power:'heavy'},edit:{1:{n:5}},add:[{op:'composure',n:1,to:'target',when:'actorAirborne'}]});
ov('showstopper_ringmaster_belt','Belts across all monsters and gives the whole family 15% more Attack for 2 turns.',Object.assign({add:[st('ringmaster_atk','allies')]},ALL));
ov('good_scrunchie_pirouette','Grace also gets 30% more Attack for 2 turns and goes Airborne.',{add:[st('pirouette_atk','self'),st('airborne','self')]});
// ================================ Rose: Candy Crusher, Lamby Lover, Prankster ================================
ov('giant_bubble_gum_pop','The mega-bubble pops across a whole row: 15% less Defense and Speed on all of it.',WIDE);
ov('the_floor_is_lava','Throws 5 handfuls instead of 3, for 10% more damage in all.',{set:{hits:5,power:1.1}});
ov('piping_hot_cocoa_splash','Splashes all monsters with Toasty, and the ally beside Rose gets 1 Pep.',Object.assign({add:[{op:'prime',id:'toasty',to:'target'},{op:'pep',n:1,to:'actorNeighbor'}]},ALL));
ov('giddyup_tata_launch','Two allies get 25% more Attack and Speed before the slam.',{fx:[st('choc_boost','nextAllies2'),{op:'damage'}]});
ov('tattered_lamby_boomerang','The tackle also gives the allies beside Rose a 15% shield.',{fx:[{op:'damage'},{op:'status',id:'lamby_stuck',to:'target'},{op:'later',name:'Give Lamby Back!',effects:[{op:'damage',flavor:['clobber'],power:'standard',hits:2,to:'target'},{op:'shield',pct:0.1,to:'self'},{op:'shield',pct:.15,to:'actorNeighbors'}]}]});
ov('backup_lamby_snuggle_tuck','Tucks in 2 allies with cozy blankets.',PAIR);
ov('lamby_floor_is_lava','The whole monster floor turns to lava: all monsters go Toasty, and the family gets 10% shields.',Object.assign({add:[{op:'prime',id:'toasty',to:'target'},{op:'shield',pct:.10,to:'allies'}]},ALL));
ov('sofa_cushion_citadel','The shield grows to 35% Max HP and each ally blocks 1 incoming debuff.',{edit:{0:{pct:.35}},add:[st('fresh_ride','allies')]});
ov('supersonic_raspberry','The raspberry hits a whole row.',WIDE);
ov('nanas_joy_buzzer_high_five','The stolen buff is copied to the whole family.',{edit:{1:{give:'allies'}}});
ov('rubber_snake_toss','A whole trick can of snakes covers all monsters and pushes each 20 ticks.',Object.assign({edit:{1:{n:20}}},ALL));
ov('backup_lamby_bait_and_switch','The ambush also shaves 1 Composure pip and stuns the monster.',{fx:[st('lamby_hide','self'),{op:'later',name:'BOOOOO!',effects:[{op:'damage',flavor:['racket'],power:'heavy',to:'target'},{op:'push',n:35,to:'target'},{op:'composure',n:1,to:'target'},st('stun','target')]}]});
// ================================ Deedee: Registered Nut, Neat Freak, Home Cook ================================
ov('deedee_makes_it_better','Heals and cleanses 2 allies.',PAIR);
ov('alcohol_swab_wipe','Swabs a whole row.',WIDE);
ov('cherry_cup_liquid_medicine','The heal grows to 25%, and any healing past full becomes a Clean Bill shield.',{edit:{0:{pct:.25,cleanBill:true}}});
ov('bring_a_jacket_ward','Wraps the whole family in warm blankets.',FAM);
ov('twisted_towel_laundry_snap','Snaps across a whole row.',WIDE);
ov('wet_floor_hazard','The Front row is Drenched at once, as the floor goes wet.',{add:[{op:'prime',id:'drenched',to:'frontFoes'}]});
ov('toilet_brush_bleach_blitz','Splashes all monsters and washes 1 hazard off the family’s floor.',Object.assign({add:[{op:'strip',kind:'hazard',hazards:1}]},ALL));
ov('hand_me_my_glasses_scrub','Splashes 50% damage and strips buffs on the monsters next to the target.',{add:[{op:'splash',of:'dealt',share:.5,flavor:'clobber',to:'targetNeighbors'},{op:'strip',kind:'buff',all:true,to:'targetNeighbors'}]});
ov('tupperware_leftover_pack','Packs leftovers for 2 allies.',PAIR);
ov('warm_apple_muffins','Also scorches the Front row of monsters with Toasty steam.',{add:[{op:'prime',id:'toasty',to:'frontFoes'}]});
ov('wine_o_clock_pour','2 allies get 2 Pep and the whole row is Drenched.',{edit:{2:{to:'nextAllies2'}},add:[{op:'prime',id:'drenched',to:'target'}]});
ov('broiled_until_certain_salmon','Scorches all monsters, and Stuffed lasts 1 turn longer.',Object.assign({add:[{op:'extend',n:1,ids:['stuffed','stuffed_ward','salmon_crit'],to:'allies'}]},ALL));
// ================================ TNB: Ceramicist, Longboarder, Pizza King ================================
ov('bisque_shard_sling','Sweeps a whole row and heals 2 allies 15%.',Object.assign({add:[{op:'heal',pct:.15,to:'nextAlly'}]},WIDE));
ov('center_the_bowl','Shapes clay shields onto 2 allies.',PAIR);
ov('stoneware_slip_splash','Hits all monsters and slows them 20%.',Object.assign({add:[st('slow','target')]},ALL));
ov('three_am_kiln_firing','Shields the family with 15% clay first, then fires them into Fired Glaze.',{addFirst:[{op:'shield',pct:.15,clay:true,to:'allies'}]});
ov('e_bike_tag_along','Unlocks e-bikes for 2 allies.',PAIR);
ov('metro_tap_card_hop','Pulls 2 allies 20 ticks forward.',PAIR);
ov('crosswalk_kickturn_spray','Sweeps all monsters and pushes each 20 ticks.',Object.assign({edit:{2:{n:20}}},ALL));
ov('waymo_tailgate_rescue','Revives at 70% HP, or heals both 20% after balancing them.',{edit:{2:{hp:.7}},add:[{op:'heal',pct:.2,to:'target',when:'notRevived'},{op:'heal',pct:.2,to:'self',when:'notRevived'}]});
ov('flying_popcorn_jump_scare','Slaps a whole row with Greased.',WIDE);
ov('pizza_wheel_slice_cut','Cross-cuts a whole row.',WIDE);
ov('dont_go_in_the_basement','Pulls 2 allies 20 ticks forward and shaves 1 Composure pip on Greased monsters.',{add:[{op:'pull',n:20,to:'slowestAlly'},{op:'composure',n:1,to:'foesWith:spooked'}]});
ov('brick_oven_peel_toss','Hits all monsters and swaps the Front and Back rows.',Object.assign({add:[{op:'row',row:'swap',to:'foes'}]},ALL));
// ================================ Nara: Attached Pup, Guard Dog, Picky Princess ================================
ov('clingy_shin_lean','Both the ally and Nara get a 15% shield.',{add:[{op:'shield',pct:.15,to:'nextAlly'},{op:'shield',pct:.15,to:'self'}]});
ov('jittery_shake_it_off','Clears 1 debuff from every ally.',{edit:{1:{n:1,to:'allies'}}});
ov('vacuum_cleaner_bolt','Pushes the whole row 15 ticks back.',{add:[{op:'push',n:15,to:'target'}]});
ov('doorbell_panic_bark','The bark hits a whole row.',WIDE);
ov('backyard_squirrel_lunge','Also slows the monster for 2 turns and shaves 1 Composure pip on Back-row Hexers.',{addFirst:[{op:'composure',n:1,to:'backHexers'}],add:[st('slow','target')]});
ov('relentless_tug_of_war','Sweeps the Front row: 25% less Attack and Defense.',FRONT);
ov('no_take_only_throw','Strikes twice and shares 25% more Attack with the ally beside Nara.',{set:{hits:2,power:'heavy'},add:[st('gold_share','actorNeighbor')]});
ov('porch_rail_perimeter_bark','The bark hits all monsters.',ALL);
ov('floor_kibble_nose_shove','The shove splashes across a whole row.',WIDE);
ov('weaponized_puppy_eyes','Charms a whole row.',WIDE);
ov('only_off_your_plate','A second ally joins the snack share.',PAIR);
ov('velvet_cushion_claim','Also gives the whole family a 15% shield.',{add:[{op:'shield',pct:.15,to:'allies'}]});
// ================================ Boppy: The Dep, Pepper Boss, Boat Angler ================================
ov('brass_keyring_jingle','Rattles a whole row: 20% less Defense on all of it.',WIDE);
ov('nobody_gets_past_me','Also gives Boppy a 25% shield, and the taunt lasts 3 turns.',{edit:{0:{n:3}},add:[{op:'shield',pct:.25,to:'self'}]});
ov('cellblock_roll_call_whistle','Hits all monsters and pushes each 15 ticks back.',Object.assign({add:[{op:'push',n:15,to:'target'}]},ALL));
ov('cross_country_story_1970','Boppy skips the self-slow and the monster loses 1 Composure pip.',{fx:[{op:'damage'},st('slow','target'),st('story_lock','target'),st('fatigue','target'),{op:'composure',n:1,to:'target'}]});
ov('its_nothing_its_fine_chomp','A ring of Toasty Sizzle bursts onto the Front row at once.',{add:[{op:'damage',flavor:['sizzle'],power:'light',aoe:true,to:'frontFoes'},{op:'prime',id:'toasty',to:'frontFoes'}]});
ov('crushed_flake_finger_flick','Also gives every Toasty monster 1 burn tick right now.',{add:[{op:'tick',n:1,flavor:'sizzle',to:'foesWith:toasty'}]});
ov('pickle_jar_bomb_1989','Toasty goes on first, then every monster is upgraded to Five-Alarm Burn.',{addFirst:[{op:'prime',id:'toasty',to:'foes'}]});
ov('back_porch_scoville_dare','The dare hits a whole row.',WIDE);
ov('lead_sinker_boat_slam','Sweeps the Front row and dents 15% of Defense for 2 turns.',Object.assign({add:[st('lead_cracked','target')]},FRONT));
ov('chum_bucket_wake_splash','Drenches all monsters and builds 2 more Tally.',Object.assign({add:[{op:'counter',id:'tally',n:2,to:'self'}]},ALL));
ov('trophy_striper_haul','Always hits all monsters, at heavy power.',{set:{target:'all_foes',power:'heavy',widen:null}});
ov('twin_throttle_sound_swell','Also gives the whole family a 15% shield.',{add:[{op:'shield',pct:.15,to:'allies'}]});
// ================================ Amy: Classroom Boss, Fitness Queen, SuperMom ================================
ov('green_pen_checkmark','Ticks off a whole row: 25% less Attack.',WIDE);
ov('four_tab_binder','The whole row loses 20% Defense, and the target also wears the Binder Mark.',{fx:[{op:'damage'},st('binder_slam','target'),st('binder','firstTarget')],set:{target:'foe_row'}});
ov('morning_meeting_circle','Hits all monsters and strips 1 buff from each.',Object.assign({add:[{op:'strip',kind:'buff',n:1,to:'target'}]},ALL));
ov('gold_star_sticker','Gold-stars 2 allies.',PAIR);
ov('burpee_blitz','The bonus mini-turn comes even with 0 to 2 Reps.',{edit:{1:{needCounter:null}}});
ov('resistance_band_snap','Snaps a whole row: Slow on all of it.',WIDE);
ov('medicine_ball_slam_circuit','Slams all monsters and shaves 1 Composure pip on the Slowed ones.',Object.assign({add:[{op:'composure',n:1,to:'targetsWith:slow'}]},ALL));
ov('pace_partner_run','Brings 2 allies up to Amy’s Speed.',PAIR);
ov('mom_arm_seatbelt_stop','Protects the whole family from attacks on everyone for 2 turns.',FAM);
ov('third_row_carpool_swap','Also pulls both allies 15 ticks forward.',{add:[{op:'pull',n:15,to:'target'}]});
ov('purse_wipe_stern_look','Hits all monsters.',ALL);
ov('dairy_free_snack_pack','The heal grows to 30%, and allies under half HP get 1 Pep.',{edit:{0:{pct:.30}},addFirst:[{op:'pep',n:1,to:'alliesBelowHalf'}]});
// ================================ Justin: Basement Boss, Live Wire, Armchair Ref ================================
ov('laser_level_chalk_snap','Marks all monsters, and Justin’s next hit is a sure crit.',Object.assign({add:[st('squared_up','self')]},ALL));
ov('demo_day_prybar','Sweeps the Front row and dents 15% of Defense for 2 turns.',Object.assign({add:[st('lead_cracked','target')]},FRONT));
ov('shop_vac_sawdust_blast','Blasts all monsters, and the Front row goes Blind for 1 turn.',Object.assign({edit:{1:{to:'frontFoes'}}},ALL));
ov('hang_fresh_drywall','Drywall goes up in front of the whole family.',FAM);
ov('zip_tie_cable_bundle','The monster and the one beside it are both Wired for 2 turns.',{add:[st('wired','target'),st('wired','targetNeighbors')]});
ov('dont_touch_the_copper_banner','Links a whole row of monsters.',Object.assign({fx:[{op:'damage'},st('copper_link','target')]},WIDE));
ov('work_lamp_floodlight_sweep','Floods all monsters with Dazzled and Wired.',Object.assign({add:[{op:'prime',id:'dazzled',to:'target'}]},ALL));
ov('main_breaker_flip','Arcs 50% damage to every Wired monster and locks their counters.',{add:[{op:'splash',of:'dealt',share:.5,flavor:'razzle',to:'foesWith:wired'},st('blackout','foesWith:wired')]});
ov('flag_on_the_play','Flags a whole row: pushed 20 ticks and locked out of attacks on everyone.',Object.assign({edit:{1:{n:20}}},WIDE));
ov('two_minute_warning_whistle','Rallies the whole family.',FAM);
ov('bleacher_heckle_wave','Hits all monsters and flags the buffed ones with a Yellow Flag.',Object.assign({add:[st('yellow_flag','targetsBuffed')]},ALL));
ov('giant_dad_sneeze','The push grows to 30 ticks and Guard Stances are blown away.',{edit:{1:{n:30}},add:[{op:'strip',kind:'stance',to:'target'}]});
// ================================ Olivia: News Anchor, Working Mom, Rope Champ ================================
ov('on_the_record_quote','Quotes a whole row: 20% less Attack and 15% less Defense.',WIDE);
ov('camera_crew_spotlight','Dazzles the whole row of the target, and the splash grows to 50%.',{edit:{1:{share:.5}},add:[{op:'prime',id:'dazzled',to:'targetRow'}]});
ov('is_this_real_fact_check','Fact-checks all monsters.',ALL);
ov('teleprompter_speed_read','Hits all monsters and pulls a third ally 20 ticks forward.',Object.assign({add:[{op:'pull',n:20,to:'slowestAlly'}]},ALL));
ov('color_coded_calendar_block','Blocks calendars for 2 allies, and builds 2 Mom Prep.',Object.assign({add:[{op:'counter',id:'momprep',n:2,to:'self'}]},PAIR));
ov('diaper_bag_snack_drop','Counts Mom Prep as full (3) and keeps the stacks Olivia has.',{edit:{0:{perCounter:{counter:'momprep',add:.04,fixed:3}},1:{needCounter:null}}});
ov('lachlan_no_tackle','Also knocks the whole row 20 ticks back.',{add:[{op:'push',n:20,to:'target'}]});
ov('cool_mist_humidifier','Mitigation grows to 35%, and the whole family gets a 15% shield.',{edit:{0:{id:'cool_mist_o'}},add:[{op:'shield',pct:.15,to:'allies'}]});
ov('better_than_bobby_hype','Builds 2 Cadence and adds 25% more Attack for 2 turns.',{edit:{0:{n:2}},add:[st('hype_atk','self')]});
ov('criss_cross_double_under','50% of the flurry splashes across the rest of the row.',{add:[{op:'splash',of:'dealt',share:.5,flavor:'clobber',to:'targetRowOthers'}]});
ov('jump_rope_tripwire_sweep','Trips all monsters: Slow and a 15 tick push.',Object.assign({add:[{op:'push',n:15,to:'target'}]},ALL));
ov('dutch_rope_relay_pass','The ally is also placed right behind Olivia on the turn bar.',{add:[{op:'place',where:'next',to:'nextAlly'}]});
