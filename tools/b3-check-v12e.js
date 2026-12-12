// tools/b3-check-v12e.js — Battle 3 rule tests for spec v12.1 Stage B (build v12overpep): Overpep (spec 2.1, 2.3, 2.7 and the Overpep line of every Core Skill in section 4).
// New pieces it covers: engine/b3-over.js (the derived Skill 'id~op', the Rank gate, the Pep and Recovery rules, Rose Mode's rule), the 75% share of a one-target Skill turned into a row
// (S.widened), the targets foe_front and whole_family, the effect selectors and conditions the rows use (frontFoes, nextAllies2, targetRow, foesWith:<id>, actorAirborne ...), and data/b3-overpep.js.
// Section 4 plays every one of the 120 Overpep lines once and checks what its row prints. `node tools/b3-sim.js check` runs it after tools/b3-check-v12d.js.
'use strict';
module.exports=function(T) {
  const {G,ok,noCrit}=T;
  const NF=G('b3NewFight'),act=G('b3Act'),SK=G('B3_SKILLS'),VIBES=G('B3_VIBES'),ST=G('B3_STATUS'),HZ=G('B3_HAZARDS'),add=G('b3AddStatus'),newL=G('b3NewLoadout'),setMain=G('b3SetMain'),
    options=G('b3Options'),OPS=G('B3_OPS'),TG=G('B3_TARGETS'),R=G('B3_RULES'),J=x=>JSON.stringify(x),derive=G('b3OverDerive'),skillBy=G('b3SkillBy'),roseOver=G('b3RoseOver'),
    moveRec=G('b3MoveRec'),cost=G('b3Cost'),canUse=G('b3CanUse'),auto=G('b3Auto'),recommend=G('b3Recommend'),WHEN=G('B3_EFFECT_WHEN'),CONDS=G('B3_CONDS'),OWHY=G('b3OverWhy');
  const CORE=['s1','s2','s3','s4'];
  const COST={zone_one_blockade:4,overhead_bin_bag_bash:4,suite_door_slide:5,gate_podium_mic_change:6,cartridge_blow:4,strategy_guide_bookmark:4,four_player_couch_co_op:5,winged_shell_lock_on:6,sheet_pan_bribe:4,proofing_drawer_warmth:4,pastry_torch_creme_brulee:5,five_hundred_degree_boule:6,needoh_stretch_pass:5,sparkle_gel_mochi_bounce:4,crunchy_sugar_cube_pop:6,mystery_blind_box_unbox:5,safety_scissor_trim:4,open_string_violin_screech:5,sticker_book_collage_bomb:5,bedazzle_gun_glue_trap:6,five_six_seven_eight:4,hip_hop_isolation_pop:5,showstopper_ringmaster_belt:5,good_scrunchie_pirouette:5,giant_bubble_gum_pop:4,the_floor_is_lava:5,piping_hot_cocoa_splash:5,giddyup_tata_launch:6,tattered_lamby_boomerang:4,backup_lamby_snuggle_tuck:4,lamby_floor_is_lava:5,sofa_cushion_citadel:5,supersonic_raspberry:4,nanas_joy_buzzer_high_five:5,rubber_snake_toss:5,backup_lamby_bait_and_switch:6,deedee_makes_it_better:4,alcohol_swab_wipe:4,cherry_cup_liquid_medicine:5,bring_a_jacket_ward:6,twisted_towel_laundry_snap:4,wet_floor_hazard:5,toilet_brush_bleach_blitz:5,hand_me_my_glasses_scrub:6,tupperware_leftover_pack:4,warm_apple_muffins:5,wine_o_clock_pour:5,broiled_until_certain_salmon:6,bisque_shard_sling:4,center_the_bowl:5,stoneware_slip_splash:5,three_am_kiln_firing:6,e_bike_tag_along:4,metro_tap_card_hop:4,crosswalk_kickturn_spray:5,waymo_tailgate_rescue:6,flying_popcorn_jump_scare:4,pizza_wheel_slice_cut:5,dont_go_in_the_basement:6,brick_oven_peel_toss:6,clingy_shin_lean:4,jittery_shake_it_off:5,vacuum_cleaner_bolt:5,doorbell_panic_bark:6,backyard_squirrel_lunge:4,relentless_tug_of_war:5,no_take_only_throw:5,porch_rail_perimeter_bark:6,floor_kibble_nose_shove:4,weaponized_puppy_eyes:5,only_off_your_plate:5,velvet_cushion_claim:6,brass_keyring_jingle:4,nobody_gets_past_me:5,cellblock_roll_call_whistle:5,cross_country_story_1970:5,its_nothing_its_fine_chomp:4,crushed_flake_finger_flick:5,pickle_jar_bomb_1989:6,back_porch_scoville_dare:6,lead_sinker_boat_slam:4,chum_bucket_wake_splash:5,trophy_striper_haul:6,twin_throttle_sound_swell:6,green_pen_checkmark:4,four_tab_binder:5,morning_meeting_circle:6,gold_star_sticker:5,burpee_blitz:4,resistance_band_snap:4,medicine_ball_slam_circuit:5,pace_partner_run:5,mom_arm_seatbelt_stop:4,third_row_carpool_swap:5,purse_wipe_stern_look:5,dairy_free_snack_pack:6,laser_level_chalk_snap:4,demo_day_prybar:5,shop_vac_sawdust_blast:5,hang_fresh_drywall:6,zip_tie_cable_bundle:4,dont_touch_the_copper_banner:5,work_lamp_floodlight_sweep:5,main_breaker_flip:6,flag_on_the_play:4,two_minute_warning_whistle:5,bleacher_heckle_wave:5,giant_dad_sneeze:6,on_the_record_quote:4,camera_crew_spotlight:5,is_this_real_fact_check:5,teleprompter_speed_read:6,color_coded_calendar_block:4,diaper_bag_snack_drop:5,lachlan_no_tackle:5,cool_mist_humidifier:6,better_than_bobby_hype:4,criss_cross_double_under:5,jump_rope_tripwire_sweep:5,dutch_rope_relay_pass:6};
  const ids=Object.keys(COST);
  const owner=id=>VIBES[SK[id].vibe].owner;
  const party=o=>[o,...['tom','grace','rose','deedee'].filter(x=>x!==o)].slice(0,4);
  const MIX=[{id:'mudling',row:'front'},{id:'mudling',row:'front'},{id:'mudling',row:'back'}];
  const mk=(id,o)=>{ o=o||{}; const own=owner(id),P=party(own),L={};
    for(const p of P) L[p]=newL(p,o.rank||5); setMain(own,L[own],SK[id].vibe);
    const F=NF({party:P,level:2,seed:5,rank:o.rank||5,loadouts:L,foes:o.foes||MIX});
    for(const f of F.foes) { f.hp=f.maxHp=9999; f.st={}; f.peeves=[]; f.resists=[]; f.pips=f.maxPips=5; }
    for(const p of F.party) { p.hp=p.maxHp=Math.max(p.maxHp,400); p.pep=10; }
    const u=F.party.find(p=>p.id===own); for(const p of F.party) { p.fork={}; if(p!==u) p.pep=4; } return {F,u,P}; };   // v12ledger: this file checks the Overpep rows, so no fork path is on (tools/b3-check-v12f.js checks the paths)
  // ---------- 1. The data: 120 rows, every one well formed, costs as the spec prints them ----------
  ok(ids.length===120,'the spec lists 120 Core Skills with an Overpep line: '+ids.length);
  { const bad=[]; let n=0;
    for(const id of ids) { const S=SK[id],O=S&&S.overpep;
      if(!S||!O) { bad.push(id+': no Overpep row'); continue; } n++;
      if(!CORE.includes(S.slot)) bad.push(id+': not a Core Skill');
      if(!O.text||O.text.length>110||/—/.test(O.text)) bad.push(id+': text');
      const D=derive(S);
      if(D.pep!==COST[id]||D.pep!==S.pep+R.overpep.pep) bad.push(id+': cost '+D.pep+' is not '+COST[id]);
      if(D.rec!==R.overpep.rec||!D.over||D.overOf!==id||D.id!==id) bad.push(id+': derived shape');
      if(!TG.includes(D.target)) bad.push(id+': target '+D.target);
      for(const e of D.effects) { if(!OPS[e.op]) bad.push(id+': op '+e.op);
        if(e.op==='status'&&!ST[e.id]||e.op==='prime'&&!ST[e.id]||e.op==='upgrade'&&!ST[e.id]) bad.push(id+': status '+e.id);
        if(e.op==='hazard'&&!HZ[e.id]) bad.push(id+': hazard '+e.id);
        if(e.when&&!WHEN.includes(e.when)) bad.push(id+': when '+e.when);
        if(e.bonus&&e.bonus.if&&!CONDS.includes(e.bonus.if)) bad.push(id+': cond '+e.bonus.if); }
      if(D.widened!==(S.target==='foe'&&['foe_row','all_foes','foe_front'].includes(D.target))) bad.push(id+': widened flag'); }
    ok(n===120&&!bad.length,'all 120 Overpep rows are well formed: '+J(bad.slice(0,6)));
    const extra=Object.values(SK).filter(S=>S.overpep&&!COST[S.id]).map(S=>S.id);
    ok(!extra.length,'no Basic, Capstone or common move has an Overpep row: '+J(extra));
    for(const k of ['_over']) ok(!Object.prototype.propertyIsEnumerable.call(SK.zone_one_blockade,k),'the derived Skill is kept off the data row'); }
  ok(R.rankUnlock.overpep===2&&R.overpep.pep===2&&R.overpep.rec===110&&R.overpep.share===.75,'the rules table: Overpep opens at Rank 2, +2 Pep, Base Recovery 110, share 75%');
  ok(skillBy('zone_one_blockade~op')===derive(SK.zone_one_blockade)&&skillBy('zone_one_blockade')===SK.zone_one_blockade,'an id with ~op is the Skill with Overpep on');

  // ---------- 2. The rules ----------
  { // the Rank gate: Overpep opens at Rank 2, per Vibe, on Core Skills the Vibe has open
    const m1=mk('overhead_bin_bag_bash',{rank:1}),m2=mk('overhead_bin_bag_bash',{rank:2});
    ok(!m1.u.overpep.length&&m1.u.overpep!==undefined,'Rank 1: no Overpep');
    ok(m2.u.overpep.includes('overhead_bin_bag_bash')&&m2.u.overpep.includes('zone_one_blockade')&&!m2.u.overpep.includes('suite_door_slide'),'Rank 2 (rank1pep): the two open Skills have Overpep, Skill 3 (Rank 3) is not open yet: '+J(m2.u.overpep));
    const m3=mk('overhead_bin_bag_bash',{rank:3}); ok(m3.u.overpep.includes('suite_door_slide')&&!m3.u.overpep.includes('gate_podium_mic_change'),'Rank 3: Skill 3 has Overpep, Skill 4 (Rank 4) not yet');
    const m4=mk('overhead_bin_bag_bash',{rank:4}); ok(m4.u.overpep.includes('gate_podium_mic_change'),'Rank 4: Skill 4 has Overpep');
    ok(![...m4.u.overpep].some(s=>SK[s].slot==='cap'||SK[s].slot==='basic'),'never the Basic or the Capstone');
    const L=newL('tom',5); setMain('tom',L,'tom_flier'); const pk=Object.keys(VIBES).filter(v=>VIBES[v].owner==='tom'&&v!=='tom_flier')[0];
    ok(!!pk,'Tom has a Pocket Vibe to test with'); }
  { // the pocket Vibe counts at its own Rank
    const P=['tom','grace','rose','deedee'],L={}; for(const p of P) L[p]=newL(p,5); setMain('tom',L.tom,'tom_flier');
    const prog=G('b3Kit'); const K=prog('tom',L.tom); ok(Array.isArray(K.overpep),'the kit lists its Overpep Skills'); }
  noCrit(()=>{ const {F,u}=mk('overhead_bin_bag_bash'); const S=SK.overhead_bin_bag_bash,D=derive(S);
    ok(cost(F,u,D)===S.pep+2&&cost(F,u,S)===S.pep,'Overpep costs 2 Pep more');
    const rec0=moveRec(F,u,S),rec1=moveRec(F,u,D); ok(rec0===100&&rec1===110,'Base Recovery is 110 with Overpep (100 without): '+rec0+' '+rec1);
    u.mods.push({stat:'overRec',kind:'item',v:-10}); ok(moveRec(F,u,D)===100,'an item with the mod overRec -10 takes Overpep back to 100 (the Brass Light Meter, Stage D)'); u.mods.pop();
    const w0=u.pep; F.acting=u; const O=options(F,u,D).filter(o=>!o.no)[0]; const r=act(F,u,'overhead_bin_bag_bash~op',O.key);
    ok(r.ok&&u.pep===w0-D.pep&&r.beats.some(b=>b.t==='act'&&b.over===true),'the act pays the Overpep cost and says it was Overpepped'); });
  noCrit(()=>{ const {F,u}=mk('overhead_bin_bag_bash'); u.pep=3; F.acting=u; const O=options(F,u,SK.overhead_bin_bag_bash).filter(o=>!o.no)[0];
    const r=act(F,u,'overhead_bin_bag_bash~op',O.key); ok(!r.ok&&/Overpep costs 4/.test(r.why),'not enough Pep for Overpep: '+r.why);
    const r2=act(F,u,'overhead_bin_bag_bash',O.key); ok(r2.ok,'the plain move still can be used with the Pep it has'); });
  noCrit(()=>{ const {F,u}=mk('overhead_bin_bag_bash',{rank:1}); F.acting=u; const r=act(F,u,'overhead_bin_bag_bash~op','f0'); ok(!r.ok&&/not open/.test(r.why),'Overpep refused at Rank 1: '+r.why); });
  noCrit(()=>{ const {F,u}=mk('burpee_blitz'); F.grant={key:u.key,maxPep:6,free:true}; const r=act(F,u,'burpee_blitz~op','f0'); ok(!r.ok&&/never Overpepped/.test(r.why),'a free (granted) move is never Overpepped: '+r.why); F.grant=null; });
  noCrit(()=>{ // 75% for one target turned into a row, 70% for a row or all that already was; per target
    const mkd=(id,k,pw)=>{ const {F,u}=mk(id); F.acting=u; const r=act(F,u,id+(k?'~op':''),k?(k.key||'*'):'f0'); return r; };
    const dmg=(b,k)=>b.filter(x=>x.t==='hit'&&x.tgt===k&&!x.splash).reduce((s,x)=>s+x.dmg,0);
    const a=mk('overhead_bin_bag_bash'); a.F.acting=a.u; const one=act(a.F,a.u,'overhead_bin_bag_bash','f0');
    const b=mk('overhead_bin_bag_bash'); b.F.acting=b.u; const row=act(b.F,b.u,'overhead_bin_bag_bash~op','row:front');
    const d1=dmg(one.beats,'f0'),d2=dmg(row.beats,'f0');
    ok(d1>0&&Math.abs(d2/d1-R.overpep.share)<.06,'a one-target Skill turned into a row hits each monster for 75% of its tier: '+d2+' / '+d1);
    const c=mk('gate_podium_mic_change'); c.F.acting=c.u; const rw=act(c.F,c.u,'gate_podium_mic_change','row:front');
    const d=mk('gate_podium_mic_change'); d.F.acting=d.u; const al=act(d.F,d.u,'gate_podium_mic_change~op','*');
    const e1=dmg(rw.beats,'f0'),e2=dmg(al.beats,'f0');
    ok(e1>0&&Math.abs(e2/e1-1)<.06,'a row Skill turned into all monsters stays at 70% per monster: '+e2+' / '+e1); });
  { const {F,u}=mk('zone_one_blockade'); ok(!auto(F,u)||!/~op$/.test(auto(F,u).skill),'the simple player never picks Overpep (so fight numbers are unchanged)'); }
  // Rose Mode (spec 2.7): the game Overpeps the starred move by itself, only for a Core Skill with 8 or more Pep and 2 or more monsters standing
  { const {F,u}=mk('overhead_bin_bag_bash'),S=SK.overhead_bin_bag_bash;
    ok(roseOver(F,u,S),'Rose Mode: a Core Skill, 10 Pep, 3 monsters: Overpep');
    u.pep=8; ok(roseOver(F,u,S),'Rose Mode: 8 Pep is enough'); u.pep=7; ok(!roseOver(F,u,S),'Rose Mode: 7 Pep is not'); u.pep=10;
    ok(!roseOver(F,u,SK[u.basic]),'Rose Mode: a Basic is never Overpepped');
    F.foes[1].ko=true; F.foes[2].ko=true; F.foes[1].hp=F.foes[2].hp=0; ok(!roseOver(F,u,S),'Rose Mode: one monster left, no Overpep');
    const r1=mk('overhead_bin_bag_bash',{rank:1}); ok(!roseOver(r1.F,r1.u,S),'Rose Mode: Rank 1, no Overpep');
    const rec=recommend(F,u); ok(!rec||typeof rec.over==='boolean','the recommended move says whether it is Overpepped');
    { const {F:F2,u:u2}=mk('overhead_bin_bag_bash'); const rp=G('b3RosePick')(F2,u2,{skill:'overhead_bin_bag_bash',target:'f0'}); ok(rp.over&&rp.skill==='overhead_bin_bag_bash~op'&&rp.target==='row:front','Rose Mode plays the starred Skill Overpepped, the aimed monster becoming its row: '+J(rp));
      F2.acting=u2; const r=act(F2,u2,rp.skill,rp.target); ok(r.ok,'and the game can play it');
      u2.pep=5; const rp2=G('b3RosePick')(F2,u2,{skill:'overhead_bin_bag_bash',target:'f0'}); ok(!rp2.over&&rp2.skill==='overhead_bin_bag_bash','with 5 Pep the starred move is played as it is'); } }
  // The Overpepped Skill is a Skill like any other to the Lock, the cooldown and the forecast
  { const {F,u}=mk('sofa_cushion_citadel'); const D=derive(SK.sofa_cushion_citadel); ok(D.cooldown===SK.sofa_cushion_citadel.cooldown&&canUse(F,u,D).ok,'an Overpepped Skill keeps its cooldown and can be asked about'); }

  // ---------- 3. The effect selectors, conditions and targets the rows added ----------
  noCrit(()=>{ const {F,u}=mk('overhead_bin_bag_bash',{foes:MIX});
    const c={F,actor:u,targets:[F.foes[0]],tgt:null,hit:[],didDamage:false,src:null},who=G('b3Who'),keys=a=>a.map(x=>x.key).sort().join(',');
    ok(keys(who(F,c,'frontFoes'))==='f0,f1','frontFoes: the monsters in Front');
    ok(keys(who(F,c,'targetRow'))==='f0,f1'&&keys(who(F,c,'targetRowOthers'))==='f1','targetRow and targetRowOthers: the first monster\'s row, and the rest of it');
    add(F,F.foes[2],'toasty',{src:u}); ok(keys(who(F,c,'foesWith:toasty'))==='f2','foesWith:<id>: the monsters wearing the status');
    ok(who(F,c,'nextAllies2').length===2&&!who(F,c,'nextAllies2').includes(u),'nextAllies2: two other family members');
    F.party[1].hp=10; ok(who(F,c,'alliesBelowHalf').includes(F.party[1]),'alliesBelowHalf'); });
  noCrit(()=>{ const {F,u}=mk('relentless_tug_of_war'),D=derive(SK.relentless_tug_of_war); const O=options(F,u,D);
    ok(O.length===1&&O[0].units.length===2,'foe_front: one choice, the Front row'); for(const f of F.foes) f.row='back';
    ok(options(F,u,D)[0].units.length===3,'foe_front with nobody in Front takes the Back row'); });
  noCrit(()=>{ const {F,u}=mk('mom_arm_seatbelt_stop'),D=derive(SK.mom_arm_seatbelt_stop); const O=options(F,u,D); ok(D.target==='whole_family'&&O.length===1&&O[0].units.length===4,'whole_family: the whole family in one choice'); });

  // ---------- 4. Every Overpep line, played once, checked against what its row prints ----------
  // Tokens: tgt:<kind> derived target; hit=N foes hit; splash=N foes splashed; st:<id>=N units given the status (>= with >=N); pull, push, shield, heal, pep (gains), pips, strip,
  // cleanse = distinct units; counter:<id>>=N; hazard:<id>; revive=N; hitsOn=N hits on f0; swings=N hits in all; ticks>=N; place>=N.
  // opt: key (the choice), foes (the formation), pre {hurt, low, ko, allies:[ids], actor:[ids], foes:{index:[ids]}}.
  const SKEET=[{id:'mudling',row:'front'},{id:'skeeter',row:'back'}];
  const A=(t,o)=>[t,o||{}];
  const ROWS={
    zone_one_blockade:A('st:guard_stance=1 st:zone_aggro=1'),
    overhead_bin_bag_bash:A('tgt:foe_row hit=2 st:bag_bash=2'),
    suite_door_slide:A('tgt:whole_family st:suite_door=3 shield=4'),
    gate_podium_mic_change:A('tgt:all_foes hit=3 push=3'),
    cartridge_blow:A('tgt:foe_row hit=2'),
    strategy_guide_bookmark:A('tgt:foe_row hit=2 st:walkthrough=2 st:dazzled=2'),
    four_player_couch_co_op:A('tgt:all_foes hit=3 pull>=2'),
    winged_shell_lock_on:A('st:winged_shell_o=1'),
    sheet_pan_bribe:A('tgt:ally_pair heal=2',{pre:{hurt:.6}}),
    proofing_drawer_warmth:A('tgt:foe_row hit=2 st:proof_steam=2'),
    pastry_torch_creme_brulee:A('tgt:foe_row hit=2 shield=2'),
    five_hundred_degree_boule:A('counter:oven>=3 shield=4'),
    needoh_stretch_pass:A('st:stretch_atk=1 shield=1'),
    sparkle_gel_mochi_bounce:A('tgt:foe_row hit=2 st:dazzled=2'),
    crunchy_sugar_cube_pop:A('hit=1 pips>=1'),
    mystery_blind_box_unbox:A('tgt:all_foes hit=3 pep=2'),
    safety_scissor_trim:A('tgt:foe_row hit=2 st:scissor_snip=2'),
    open_string_violin_screech:A('tgt:all_foes hit=3 st:fatigue=3'),
    sticker_book_collage_bomb:A('tgt:all_foes hit=3 st:sticker_det=3'),
    bedazzle_gun_glue_trap:A('hazard:glue_trap_o'),
    five_six_seven_eight:A('hit=1 st:airborne=1'),
    hip_hop_isolation_pop:A('hitsOn=10 pips>=1',{pre:{actor:['airborne']}}),
    showstopper_ringmaster_belt:A('tgt:all_foes hit=3 st:ringmaster_atk=4'),
    good_scrunchie_pirouette:A('st:pirouette_atk=1 st:airborne=1'),
    giant_bubble_gum_pop:A('tgt:foe_row hit=2 st:gum_stuck=2'),
    the_floor_is_lava:A('swings=5'),
    piping_hot_cocoa_splash:A('tgt:all_foes hit=3 st:toasty=3 pep=1'),
    giddyup_tata_launch:A('st:choc_boost=2 hit=1'),
    tattered_lamby_boomerang:A('hit=1 st:lamby_stuck=1'),
    backup_lamby_snuggle_tuck:A('tgt:ally_pair heal=2 st:snuggled=2',{pre:{hurt:.6}}),
    lamby_floor_is_lava:A('tgt:all_foes hit=3 st:toasty=3 shield=4'),
    sofa_cushion_citadel:A('shield=4 st:fresh_ride=4'),
    supersonic_raspberry:A('tgt:foe_row hit=2'),
    nanas_joy_buzzer_high_five:A('st:elixir_buzz>=4',{pre:{foes:{0:['elixir_buzz']}}}),
    rubber_snake_toss:A('tgt:all_foes hit=3 push=3'),
    backup_lamby_bait_and_switch:A('st:lamby_hide=1'),
    deedee_makes_it_better:A('tgt:ally_pair heal=2',{pre:{hurt:.6}}),
    alcohol_swab_wipe:A('tgt:foe_row hit=2 st:swabbed=2'),
    cherry_cup_liquid_medicine:A('heal=4',{pre:{hurt:.6}}),
    bring_a_jacket_ward:A('tgt:whole_family st:jacket=4'),
    twisted_towel_laundry_snap:A('tgt:foe_row hit=2 st:slow=2'),
    wet_floor_hazard:A('hazard:wet_floor st:drenched=2'),
    toilet_brush_bleach_blitz:A('tgt:all_foes hit=3 st:bleached=3'),
    hand_me_my_glasses_scrub:A('hit=1 splash>=1'),
    tupperware_leftover_pack:A('tgt:ally_pair st:stuffed=2 shield=2'),
    warm_apple_muffins:A('st:toasty=2'),
    wine_o_clock_pour:A('tgt:foe_row hit=2 pep=2 st:drenched=2'),
    broiled_until_certain_salmon:A('tgt:all_foes hit=3 st:well_done=3'),
    bisque_shard_sling:A('tgt:foe_row hit=2 heal>=2',{pre:{hurt:.6}}),
    center_the_bowl:A('tgt:ally_pair shield=2'),
    stoneware_slip_splash:A('tgt:all_foes hit=3 st:slow=3'),
    three_am_kiln_firing:A('tgt:all_foes hit=3 shield=4'),
    e_bike_tag_along:A('tgt:ally_pair st:e_bike=2'),
    metro_tap_card_hop:A('tgt:ally_pair st:tap_hopped=2'),
    crosswalk_kickturn_spray:A('tgt:all_foes hit=3 push=3'),
    waymo_tailgate_rescue:A('revive=1',{key:'p1',pre:{ko:'p1'}}),
    flying_popcorn_jump_scare:A('tgt:foe_row hit=2 st:spooked=2'),
    pizza_wheel_slice_cut:A('tgt:foe_row hit=2 st:sliced_open=2'),
    dont_go_in_the_basement:A('tgt:all_foes hit=3 pull>=2 pips>=1',{pre:{foes:{0:['spooked']}}}),
    brick_oven_peel_toss:A('tgt:all_foes hit=3 swapped>=1'),
    clingy_shin_lean:A('shield=2'),
    jittery_shake_it_off:A('tgt:all_foes st:drenched=3 cleanse>=2',{pre:{allies:['slow']}}),
    vacuum_cleaner_bolt:A('tgt:foe_row hit=2 push=2'),
    doorbell_panic_bark:A('tgt:foe_row hit=2 push=2'),
    backyard_squirrel_lunge:A('st:slow=1 pips>=1',{foes:SKEET,key:'f1'}),
    relentless_tug_of_war:A('tgt:foe_front hit=2 st:tugged=2'),
    no_take_only_throw:A('hitsOn=2 st:gold_share=1'),
    porch_rail_perimeter_bark:A('tgt:all_foes hit=3 st:perimeter_barked=3'),
    floor_kibble_nose_shove:A('tgt:foe_row hit=2 st:nose_shoved=2'),
    weaponized_puppy_eyes:A('tgt:foe_row hit=2 st:puppy_eyes=2'),
    only_off_your_plate:A('tgt:ally_pair heal>=2',{pre:{hurt:.6}}),
    velvet_cushion_claim:A('shield=4 st:cushion_claim=4'),
    brass_keyring_jingle:A('tgt:foe_row hit=2 st:keyring_rattled=2'),
    nobody_gets_past_me:A('st:nobody_past=1 shield=1 dur:nobody_past=3'),
    cellblock_roll_call_whistle:A('tgt:all_foes hit=3 st:roll_called=3 push=3'),
    cross_country_story_1970:A('st:slow=1 pips>=1 actorNot:slow'),
    its_nothing_its_fine_chomp:A('st:toasty=2 hit=2'),
    crushed_flake_finger_flick:A('hit=1 ticks>=1',{pre:{foes:{0:['toasty'],1:['toasty']}}}),
    pickle_jar_bomb_1989:A('tgt:all_foes hit=3 st:five_alarm=3'),
    back_porch_scoville_dare:A('tgt:foe_row hit=2 st:scoville_dared=2'),
    lead_sinker_boat_slam:A('tgt:foe_front hit=2 st:lead_cracked=2'),
    chum_bucket_wake_splash:A('tgt:all_foes hit=3 st:wake_splashed=3 counter:tally>=2'),
    trophy_striper_haul:A('tgt:all_foes hit=3 power:heavy'),
    twin_throttle_sound_swell:A('shield=4'),
    green_pen_checkmark:A('tgt:foe_row hit=2 st:green_checked=2'),
    four_tab_binder:A('tgt:foe_row hit=2 st:binder_slam=2 st:binder=1'),
    morning_meeting_circle:A('tgt:all_foes hit=3 st:meeting_circle=3 strip>=1',{pre:{foes:{0:['elixir_buzz']}}}),
    gold_star_sticker:A('tgt:ally_pair st:gold_star=2'),
    burpee_blitz:A('grants=1'),
    resistance_band_snap:A('tgt:foe_row hit=2 st:slow=2'),
    medicine_ball_slam_circuit:A('tgt:all_foes hit=3 st:slam_circuit=3 pips>=1',{pre:{foes:{0:['slow']}}}),
    pace_partner_run:A('tgt:ally_pair st:pace_run=2'),
    mom_arm_seatbelt_stop:A('tgt:whole_family st:seatbelt=4'),
    third_row_carpool_swap:A('tgt:ally_pair shield=2 pull>=1'),
    purse_wipe_stern_look:A('tgt:all_foes hit=3 st:purse_look=3'),
    dairy_free_snack_pack:A('heal=4 pep>=1',{pre:{hurt:.7,low:.4}}),
    laser_level_chalk_snap:A('tgt:all_foes hit=3 st:chalk_snapped=3 st:squared_up=1'),
    demo_day_prybar:A('tgt:foe_front hit=2 st:lead_cracked=2'),
    shop_vac_sawdust_blast:A('tgt:all_foes hit=3 st:sawdusted=3 st:blind=2'),
    hang_fresh_drywall:A('tgt:whole_family st:drywall=4'),
    zip_tie_cable_bundle:A('st:wired=2'),
    dont_touch_the_copper_banner:A('tgt:foe_row hit=2 st:copper_link=2'),
    work_lamp_floodlight_sweep:A('tgt:all_foes hit=3 st:wired=3 st:dazzled=3'),
    main_breaker_flip:A('hit=1 splash>=1 st:blackout>=2',{pre:{foes:{0:['wired'],1:['wired']}}}),
    flag_on_the_play:A('tgt:foe_row hit=2 push=2 st:flag_lock=2'),
    two_minute_warning_whistle:A('tgt:whole_family st:whistle_hurry=4 pull>=1'),
    bleacher_heckle_wave:A('tgt:all_foes hit=3 st:heckled=3 st:yellow_flag>=1',{pre:{foes:{0:['elixir_buzz']}}}),
    giant_dad_sneeze:A('tgt:all_foes hit=3 push=3 strip>=1',{pre:{foes:{0:['guard_stance']}}}),
    on_the_record_quote:A('tgt:foe_row hit=2 st:quoted=2'),
    camera_crew_spotlight:A('hit=1 splash>=1 st:dazzled=2'),
    is_this_real_fact_check:A('tgt:all_foes hit=3'),
    teleprompter_speed_read:A('tgt:all_foes hit=3 st:rapid_bulletin=3 pull>=3'),
    color_coded_calendar_block:A('tgt:ally_pair shield=2 st:calendar_block=2 counter:momprep>=2'),
    diaper_bag_snack_drop:A('heal>=1 pep>=1',{pre:{hurt:.6}}),
    lachlan_no_tackle:A('tgt:foe_row hit=2 st:bowled_over=2 push=2'),
    cool_mist_humidifier:A('st:cool_mist_o=4 shield=4 st:drenched=3'),
    better_than_bobby_hype:A('st:hype_atk=1 counter:cadence>=2'),
    criss_cross_double_under:A('hit=1 splash>=1'),
    jump_rope_tripwire_sweep:A('tgt:all_foes hit=3 push=3 st:slow=3'),
    dutch_rope_relay_pass:A('hit=1 st:relay_momentum=1 pull>=1')
  };
  ok(Object.keys(ROWS).length===120&&ids.every(i=>ROWS[i]),'every one of the 120 Overpep lines has a rule check: '+Object.keys(ROWS).length);
  const facts=(b,F)=>{ const foe=k=>F.foes.some(f=>f.key===k),set=(f)=>new Set(b.filter(f).map(x=>x.tgt)).size;
    return {hit:set(x=>x.t==='hit'&&!x.splash&&!x.tick&&foe(x.tgt)),splash:set(x=>x.t==='hit'&&x.splash&&foe(x.tgt)),pull:set(x=>x.t==='pull'),push:set(x=>x.t==='push'),
      shield:set(x=>x.t==='shield'&&x.n>0),heal:set(x=>x.t==='heal'),pep:set(x=>x.t==='pep'&&x.n>0),pips:set(x=>x.t==='pips'),strip:set(x=>x.t==='statusEnd'&&x.why==='strip'),
      cleanse:set(x=>x.t==='statusEnd'&&x.why==='cleanse'),revive:set(x=>x.t==='revive'),hitsOn:b.filter(x=>x.t==='hit'&&x.tgt==='f0'&&!x.splash&&!x.tick).length,
      swings:b.filter(x=>x.t==='hit'&&!x.splash&&!x.tick&&foe(x.tgt)).length,ticks:b.filter(x=>x.t==='hit'&&x.tick).length,swapped:b.filter(x=>x.t==='row'||x.t==='rowTrade'||x.t==='rowMoved').length,
      grants:b.filter(x=>x.t==='grant').length,place:b.filter(x=>x.placed).length}; };
  const stCount=(b,id)=>new Set(b.filter(x=>x.t==='status'&&x.id===id).map(x=>x.tgt)).size;
  const cmp=(have,op,n)=>op==='>='?have>=n:have===n;
  const bad=[];
  for(const id of ids) noCrit(()=>{ const [spec,o]=ROWS[id]; const pre=o.pre||{}; let line='';
    try { const {F,u}=mk(id,{foes:o.foes}); const D=derive(SK[id]);
      if(pre.hurt) for(const p of F.party) p.hp=Math.round(p.maxHp*pre.hurt);
      if(pre.low) { const w=F.party.find(p=>p!==u); w.hp=Math.round(w.maxHp*pre.low); }
      if(pre.ko) { const w=F.party.find(p=>p.key===pre.ko); w.hp=0; w.ko=true; }
      for(const s of (pre.actor||[])) add(F,u,s,{src:u}); for(const s of (pre.allies||[])) for(const p of F.party) if(p!==u) add(F,p,s,{src:p});
      for(const k of Object.keys(pre.foes||{})) for(const s of pre.foes[k]) add(F,F.foes[+k],s,{src:F.foes[+k]});
      F.acting=u; const O=options(F,u,D).filter(x=>!x.no); const first=O.find(x=>!x.units.includes(u))||O[0],key=o.key||(first&&first.key); if(!O.length) throw new Error('no choice');
      const r=act(F,u,id+'~op',key); if(!r.ok) throw new Error(r.why); const b=r.beats,X=facts(b,F);
      for(const tok of spec.split(' ')) { let m;
        if(m=/^tgt:(\w+)$/.exec(tok)) { if(D.target!==m[1]) throw new Error('target '+D.target+' is not '+m[1]); }
        else if(m=/^st:(\w+)(>=|=)(\d+)$/.exec(tok)) { const h=stCount(b,m[1]); if(!cmp(h,m[2],+m[3])) throw new Error(tok+' (got '+h+')'); }
        else if(m=/^counter:(\w+)>=(\d+)$/.exec(tok)) { const v=Math.max(0,...b.filter(x=>x.t==='counter'&&x.id===m[1]&&x.tgt===u.key).map(x=>x.v)); if(v<+m[2]) throw new Error(tok+' (got '+v+')'); }
        else if(m=/^hazard:(\w+)$/.exec(tok)) { if(!b.some(x=>x.t==='hazardOn'&&x.id===m[1])) throw new Error(tok); }
        else if(m=/^dur:(\w+)=(\d+)$/.exec(tok)) { if(!u.st[m[1]]||u.st[m[1]].n!==+m[2]) throw new Error(tok+' (got '+(u.st[m[1]]&&u.st[m[1]].n)+')'); }
        else if(m=/^actorNot:(\w+)$/.exec(tok)) { if(u.st[m[1]]) throw new Error('the user got '+m[1]); }
        else if(m=/^power:(\w+)$/.exec(tok)) { if(D.power!==m[1]) throw new Error('power '+D.power); }
        else if(m=/^(\w+)(>=|=)(\d+)$/.exec(tok)) { if(!(m[1] in X)) throw new Error('token '+tok); if(!cmp(X[m[1]],m[2],+m[3])) throw new Error(tok+' (got '+X[m[1]]+')'); }
        else throw new Error('token '+tok); }
    } catch(e) { bad.push(id+': '+e.message); } });
  ok(!bad.length,'all 120 Overpep lines do what their row prints ('+(120-bad.length)+' of 120): '+J(bad.slice(0,12)));
  // a few lines with something to look at beyond the count
  ok(SK.five_six_seven_eight.overpep.edit[1].max===35&&derive(SK.five_six_seven_eight).effects[1].max===35,'Five-Six-Seven-Eight!: the swap cap rises to 35 ticks');
  ok(derive(SK.sofa_cushion_citadel).effects[0].pct===.35&&derive(SK.cherry_cup_liquid_medicine).effects[0].pct===.25&&derive(SK.dairy_free_snack_pack).effects.find(e=>e.op==='heal').pct===.30,'Fort Lamby 35%, Cherry-Cup 25%, Dairy-Free Snack Pack 30%');
  ok(derive(SK.hip_hop_isolation_pop).hits===5&&derive(SK.the_floor_is_lava).hits===5,'Hip-Hop Isolation Pop and Nerds Toss: 5 hits');
  ok(derive(SK.trophy_striper_haul).power==='heavy'&&derive(SK.trophy_striper_haul).target==='all_foes'&&!derive(SK.trophy_striper_haul).widen,'Trophy Striper Haul: always all monsters at heavy power');
  ok(J(derive(SK.tattered_lamby_boomerang).effects).includes('actorNeighbors'),'Lamby Launch: the tackle also shields the allies beside Rose');
  ok(derive(SK.winged_shell_lock_on).effects[1].id==='winged_shell_o'&&!ST.winged_shell_o.on.actionDeclared.attacks,'"Hold On, It\'s Paused!": the surge is not limited to attacks (it fires on a wait or a buff too)');
  ok(HZ.glue_trap_o.rounds===3&&HZ.glue_trap_o.effects.some(e=>e.op==='prime'&&e.id==='toasty'),'Bedazzle-Gun Glue Trap: 3 rounds and Toasty on entry');
  // the sticker seal and the paused surge, played
  noCrit(()=>{ const {F,u}=mk('sticker_book_collage_bomb'); F.acting=u; act(F,u,'sticker_book_collage_bomb~op','*'); const f=F.foes[0]; ok(!!f.st.sticker_det,'Sticker Seal sits on the monster');
    const b=[]; G('b3Fire')(F,'detonation',{src:u,tgt:f,id:'x',g:0,c:{reacted:{},ledger:{},beats:b}},b); ok(!f.st.sticker_det,'and goes with the next Detonation'); });
};
