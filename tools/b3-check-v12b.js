// tools/b3-check-v12b.js \u2014 Battle 3 rule tests for spec v12.1 Stage A part b (build v12kitsb): the new moves of Tom, Grace, Rose and Deedee
// (spec v12.1 section 4.1 to 4.4, ids in 7.2) and the Updated and Replaced marks on their live ids.
// New pieces it covers: the target `backFoe` and the `row` op's `room`, the steal op's `give`, the effect condition `notStripped`, and the
// order of an `upgrade` placed before a hit (Pastry-Torch Creme Brulee). Overpep, stars and forks are Stage B and later and are not tested here.
// `node tools/b3-sim.js check` runs it after the file for stage 22, chapter 20.
'use strict';
module.exports=function(T) {
  const {G,ok,noCrit}=T;
  const NF=G('b3NewFight'),act=G('b3Act'),SK=G('B3_SKILLS'),VIBES=G('B3_VIBES'),CAST=G('B3_CAST'),add=G('b3AddStatus'),newL=G('b3NewLoadout'),setMain=G('b3SetMain'),
    options=G('b3Options'),stat=G('b3Stat'),effRow=G('b3EffRow'),addShield=G('b3AddShield'),shieldTotal=G('b3ShieldTotal'),blank=G('b3CheckData'),
    J=x=>JSON.stringify(x);
  const FOUR=['tom','grace','rose','deedee'];
  const NEW={tom:['overhead_bin_bag_bash','gate_podium_mic_change','strategy_guide_bookmark','four_player_couch_co_op','proofing_drawer_warmth','pastry_torch_creme_brulee'],
    grace:['sparkle_gel_mochi_bounce','mystery_blind_box_unbox','safety_scissor_trim','sticker_book_collage_bomb','hip_hop_isolation_pop','showstopper_ringmaster_belt'],
    rose:['giant_bubble_gum_pop','piping_hot_cocoa_splash','backup_lamby_snuggle_tuck','lamby_floor_is_lava','nanas_joy_buzzer_high_five','rubber_snake_toss'],
    deedee:['alcohol_swab_wipe','cherry_cup_liquid_medicine','twisted_towel_laundry_snap','toilet_brush_bleach_blitz','tupperware_leftover_pack','broiled_until_certain_salmon']};
  // A fight at Rank 5 with each member's Main set to the Vibe named in `mains`; tough, plain monsters (no Pet Peeves, no resists, no statuses).
  const mk=(mains,foes)=>{ const loadouts={};
    for(const id of FOUR) { const L=newL(id,5); if(mains&&mains[id]) setMain(id,L,mains[id]); loadouts[id]=L; }
    const F=NF(Object.assign({party:FOUR,level:2,seed:5,rank:5,loadouts},foes?{foes}:{formation:'mudling'}));
    for(const f of F.foes) { f.hp=f.maxHp=9999; f.st={}; f.peeves=[]; f.resists=[]; f.pips=f.maxPips=0; }
    for(const p of F.party) { p.hp=p.maxHp=Math.max(p.maxHp,400); p.pep=10; }
    const U={}; for(const p of F.party) U[p.id]=p; return {F,U,f0:F.foes[0],f1:F.foes[1],f2:F.foes[2]}; };
  const go=(F,u,skill,key)=>{ F.acting=u; const O=options(F,u,SK[skill]).filter(o=>!o.no); if(!O.some(o=>o.key===key)) key=O.length?O[0].key:key; const r=act(F,u,skill,key);
    if(!r.ok) throw new Error('test move refused: '+skill+': '+r.why); return r.beats; };
  const hits=(b,k)=>b.filter(x=>x.t==='hit'&&(!k||x.tgt===k));
  const has=(b,t,f)=>b.some(x=>x.t===t&&(!f||f(x)));

  // ---------- 1. No move of the four kits is SOON any more, and the data check is clean ----------
  for(const id of FOUR) { const soon=CAST[id].vibes.flatMap(v=>[VIBES[v].basic,...VIBES[v].skills]).filter(s=>!SK[s]||SK[s].soon);
    ok(!soon.length,id+': every move of the three Vibes has its rules (no SOON row left): '+J(soon)); }
  ok(J(blank().filter(x=>!/\bt_|\bt13_/.test(x)))==='[]','the data check is clean after part b: '+J(blank().filter(x=>!/\bt_|\bt13_/.test(x))));
  for(const id of FOUR) for(const s of NEW[id]) { const S=SK[s];
    ok(S&&!S.soon&&S.effects.length>0&&S.desc&&S.short&&S.short.length<=60&&!/\u2014/.test(S.desc+S.short),s+': effects, one plain sentence and a short of 60 characters at most');
    ok(S&&(S.flavor.includes('support')?S.power===0:typeof S.power==='string'&&S.hits>=1),s+': a hit has a damage tier and hits, a Support move neither'); }

  // ---------- 2. Every new move is played once, by its owner, in a four-member party ----------
  { let n=0; const bad=[];
    for(const id of FOUR) for(const s of NEW[id]) { try { const {F,U}=mk({[id]:SK[s].vibe}); const u=U[id]; U[id==='tom'?'grace':'tom'].hp=100;
      const O=options(F,u,SK[s]).filter(o=>!o.no); if(!O.length) throw new Error('no target'); F.acting=u; const r=act(F,u,s,O[0].key); if(!r.ok) throw new Error(r.why); n++; }
      catch(e) { bad.push(s+': '+e.message); } }
    ok(n===24&&!bad.length,'all 24 new moves run: '+n+' '+J(bad)); }

  // ---------- 3. Tom ----------
  noCrit(()=>{ const {F,U,f0}=mk(); const b=go(F,U.tom,'overhead_bin_bag_bash',f0.key);
    ok(hits(b,f0.key).length===1&&hits(b,f0.key)[0].flavor==='clobber'&&!!f0.st.bag_bash&&U.tom.pep===8,'Overhead-Bin Bag Bash: 2 Pep, one Clobber hit, Bag Bashed (20% less Attack): '+J(Object.keys(f0.st))); });
  // Gate-Podium Mic Change: a row hit, 1 buff off each, and the Back-row monster in the lowest slot comes to the Front when the Front has room
  noCrit(()=>{ const {F,U,f0,f1}=mk(null,[{id:'mudling',row:'front'},{id:'mudling',row:'back'}]); for(const f of [f0,f1]) add(F,f,'jitterflight',{src:f});
    const b=go(F,U.tom,'gate_podium_mic_change','row:front');
    ok(hits(b,f0.key).length===1&&!hits(b,f1.key).length&&!f0.st.jitterflight&&!!f1.st.jitterflight,'Flight Canceled (gate_podium_mic_change) hits the picked row and strips 1 buff from each monster it hit');
    ok(f1.row==='front'&&has(b,'row',x=>x.tgt===f1.key&&x.row==='front'),'and calls the Back-row monster to the Front: '+f1.row); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk(null,[{id:'mudling',row:'front'},{id:'mudling',row:'front'},{id:'mudling',row:'front'},{id:'mudling',row:'back'}]); const f3=F.foes[3];
    f3.hp=f3.maxHp=9999; go(F,U.tom,'gate_podium_mic_change','row:back'); ok(f3.row==='back','a full Front row (3) takes nobody: the Back-row monster stays where it is'); });
  noCrit(()=>{ const {F,U,f0}=mk({tom:'tom_gamer'}); const b=go(F,U.tom,'strategy_guide_bookmark',f0.key);
    ok(hits(b,f0.key)[0].flavor==='razzle'&&!!f0.st.dazzled&&!!f0.st.walkthrough,'Strategy-Guide Bookmark: a light Razzle hit, Dazzled and Walkthrough (20% less Defense)'); });
  noCrit(()=>{ const {F,U,f0,f1}=mk({tom:'tom_gamer'}); const slow=[U.grace,U.rose,U.deedee].sort((x,y)=>stat(x,'spd')-stat(y,'spd')||x.slot-y.slot)[0],w=slow.wait;
    const b=go(F,U.tom,'four_player_couch_co_op','row:front');
    ok(hits(b,f0.key).length===2&&hits(b,f0.key).map(h=>h.flavor).join()==='razzle,racket','Four-Player Couch Co-Op: a Razzle half then a Racket half on each monster of the row: '+hits(b,f0.key).map(h=>h.flavor));
    ok(has(b,'detonate',x=>x.tgt===f0.key),'the Racket half sets off the Dazzled the Razzle half just put on (as Trophy Striper Haul does)');
    ok(slow.wait<w&&has(b,'pull',x=>x.tgt===slow.key),'and the slowest other family member moves up the turn bar: '+slow.id+' '+w.toFixed(1)+' to '+slow.wait.toFixed(1)); });
  noCrit(()=>{ const {F,U,f0}=mk({tom:'tom_baker'}); U.tom.counters.oven=0; const b=go(F,U.tom,'proofing_drawer_warmth',f0.key);
    ok(!!f0.st.toasty&&!!f0.st.proof_steam&&U.tom.counters.oven===2,'Proofing-Drawer Warmth: Toasty, Proofing Steam (15% slower) and 1 Oven Temp (plus the 1 Preheated Oven adds as his turn ends): '+U.tom.counters.oven);
    U.tom.counters.oven=3; F.acting=U.tom; act(F,U.tom,'proofing_drawer_warmth',f0.key); ok(U.tom.counters.oven===3,'Oven Temp stays at 3 at most'); });
  // Pastry-Torch Creme Brulee: Burnt Sugar only on a monster that was Toasty before the torch; the shield goes to whoever is hurt the most
  noCrit(()=>{ const {F,U,f0,f1}=mk({tom:'tom_baker'}); U.rose.hp=60; go(F,U.tom,'pastry_torch_creme_brulee',f0.key);
    ok(!!f0.st.toasty&&!f0.st.brulee_crust,'on a monster that was not Toasty: the hit leaves Toasty and no Burnt Sugar');
    ok(shieldTotal(U.rose)>0&&!shieldTotal(U.grace)&&!shieldTotal(U.deedee),'the sugar-glass shield goes to the family member hurt the most (Rose): '+shieldTotal(U.rose));
    U.tom.pep=10; F.acting=U.tom; act(F,U.tom,'pastry_torch_creme_brulee',f0.key); ok(!!f0.st.brulee_crust,'on a monster already Toasty: Burnt Sugar (20% less Defense)'); });
  // "Hold On, It's Paused!" (Replaced): Racket now, and the surge is heavy Razzle with 1 Composure pip
  noCrit(()=>{ const {F,U,f0}=mk({tom:'tom_gamer'}); const b=go(F,U.tom,'winged_shell_lock_on',f0.key);
    ok(hits(b,f0.key)[0].flavor==='racket'&&!!f0.st.winged_shell,'"Hold On, It\u2019s Paused!": a Racket hit and the Paused mark');
    const S=G('B3_STATUS').winged_shell.on.actionDeclared.effects; ok(S[0].power==='heavy'&&S[0].flavor[0]==='razzle'&&S[1].op==='composure'&&S[1].n===1,'its surge is a heavy Razzle hit that takes 1 Composure pip'); });

  // ---------- 4. Grace ----------
  noCrit(()=>{ const {F,U,f0}=mk(); const b=go(F,U.grace,'sparkle_gel_mochi_bounce',f0.key);
    ok(!!f0.st.dazzled&&!!f0.st.mochi_glare&&f0.st.mochi_glare.n===1,'Sparkle-Gel Mochi Bounce: Dazzled, and Glitter Eyes for 1 turn'); });
  noCrit(()=>{ const {F,U,f0,f1}=mk(); U.rose.pep=0; const b=go(F,U.grace,'mystery_blind_box_unbox','row:front');
    ok(hits(b,f0.key).length===2&&hits(b,f1.key).length===2&&!!f0.st.blind_box_daze&&!!f1.st.blind_box_daze&&U.rose.pep===1,'Mystery Blind-Box Unbox: both halves on the row, Holo-Card Shower on each, 1 Pep to the family member with the least: '+U.rose.pep); });
  noCrit(()=>{ const {F,U,f0}=mk({grace:'grace_craft'}); addShield(F,f0,50,{src:f0}); const b=go(F,U.grace,'safety_scissor_trim',f0.key);
    ok(!shieldTotal(f0)&&!!f0.st.scissor_snip&&hits(b,f0.key).length===2,'Safety-Scissor Trim: snips the shield away first, then the hit, then Snipped (20% less Defense)'); });
  noCrit(()=>{ const {F,U,f0,f1}=mk({grace:'grace_craft'}); const b=go(F,U.grace,'sticker_book_collage_bomb','row:front');
    ok(!!f0.st.blind&&f0.st.blind.n===1&&!f1.st.blind&&!!f0.st.sticker_eyes&&!!f1.st.sticker_eyes&&!!f1.st.dazzled,'Sticker-Book Collage Bomb: Dazzled and Googly Eyes on the row, Blind for 1 turn on the first monster only'); });
  noCrit(()=>{ const {F,U,f0}=mk({grace:'grace_stage'}); const r0=F.ruckus||0,b=go(F,U.grace,'hip_hop_isolation_pop',f0.key);
    ok(hits(b,f0.key).length===6&&!!f0.st.isolation_pop&&(F.ruckus||0)>=r0+3,'Hip-Hop Isolation Pop: 3 hits of two halves, Popped (20% less Defense), and at least 3% Ruckus: '+hits(b,f0.key).length+' '+F.ruckus); });
  noCrit(()=>{ const {F,U,f0,f1}=mk({grace:'grace_stage'}); const g=U.grace,base=G('b3MoveRec')(F,g,SK.showstopper_ringmaster_belt)*100/stat(g,'spd'),b=go(F,g,'showstopper_ringmaster_belt','row:front');
    ok(!!f0.st.dazzled&&!!f1.st.dazzled&&!has(b,'detonate'),'Showstopper Ringmaster Belt: Dazzled on the row after the hit (the Racket half does not set it off)');
    ok(Math.abs(g.wait-(base-15))<1.5,'and Grace waits 15 ticks less: '+g.wait.toFixed(1)+' against '+(base-15).toFixed(1)); });
  // Ultra-Rare Golden Squishy Share (Replaced): heals 30%, clears debuffs, then the free Skill
  noCrit(()=>{ const {F,U,f0}=mk(); U.rose.hp=100; add(F,U.rose,'slow',{src:f0}); U.rose.pep=4; const b=go(F,U.grace,'colossal_diamond_gold_dumpling',U.rose.key);
    ok(U.rose.hp>=100+Math.round(U.rose.maxHp*.29)&&!U.rose.st.slow,'Ultra-Rare Golden Squishy Share: 30% heal and the debuffs clear: '+U.rose.hp);
    ok(U.rose.pep===5&&F.grant&&F.grant.key===U.rose.key,'then 1 Pep each and the free Skill for Rose'); });

  // ---------- 5. Rose ----------
  noCrit(()=>{ const {F,U,f0}=mk(); go(F,U.rose,'giant_bubble_gum_pop',f0.key); ok(!!f0.st.gum_stuck&&G('B3_STATUS').gum_stuck.mods.length===2,'Giant Bubble-Gum POP!: Bubble Gum (15% less Defense and Speed)'); });
  noCrit(()=>{ const {F,U,f0,f1}=mk(); go(F,U.rose,'piping_hot_cocoa_splash','row:front'); ok(!!f0.st.toasty&&!!f1.st.toasty&&!!U.rose.st.cocoa_rush,'Piping-Hot Cocoa Splash: Toasty on the row, Cocoa Rush on Rose'); });
  noCrit(()=>{ const {F,U,f0}=mk({rose:'rose_cozy'}); U.tom.hp=100; add(F,U.tom,'slow',{src:f0}); add(F,U.tom,'fatigue',{src:f0});
    go(F,U.rose,'backup_lamby_snuggle_tuck',U.tom.key); ok(U.tom.hp>100&&Object.keys(U.tom.st).filter(i=>['slow','fatigue'].includes(i)).length===1&&!!U.tom.st.snuggled,'Backup-Lamby Snuggle Tuck: a heal, 1 debuff cleared (not both), Snuggle Tuck: '+J(Object.keys(U.tom.st))); });
  noCrit(()=>{ const {F,U,f0}=mk({rose:'rose_cozy'}); go(F,U.rose,'lamby_floor_is_lava','row:front'); ok(!!f0.st.toasty&&shieldTotal(U.rose)>0,'The Floor Is Lava!: Toasty on the row and a pillow shield for Rose'); });
  // Nana's Joy-Buzzer High-Five: the stolen buff goes to a random family member (the steal op's `give`), not always to Rose
  noCrit(()=>{ const {F,U,f0}=mk({rose:'rose_prank'}); add(F,f0,'pack_howl',{src:f0}); const b=go(F,U.rose,'nanas_joy_buzzer_high_five',f0.key),w=F.party.filter(p=>p.st.pack_howl);
    ok(!f0.st.pack_howl&&!!f0.st.buzzed&&w.length===1&&has(b,'status',x=>x.id==='pack_howl'&&x.tgt===w[0].key),'Nana\u2019s Joy-Buzzer High-Five: the buff is stolen for one family member (the steal op\u2019s give), and Buzzed (20% less Defense): '+(w[0]&&w[0].id)); });
  noCrit(()=>{ const {F,U,f0,f1}=mk({rose:'rose_prank'}); add(F,f0,'guard_stance',{src:f0}); const w0=f0.wait,w1=f1.wait; go(F,U.rose,'rubber_snake_toss','row:front');
    ok(!f0.st.guard_stance&&f0.wait>w0&&f1.wait>w1,'Rubber-Snake Toss: drops Guard Stance and pushes each monster of the row back'); });
  noCrit(()=>{ const S=SK.backup_lamby_bait_and_switch,L=S.effects.find(e=>e.op==='later'); ok(S.power==='heavy'&&L.effects[0].power==='heavy'&&L.effects[1].n===35,'Backup-Lamby Bait & Switch (Updated): the ambush is a heavy Racket hit with a 35-tick push'); });

  // ---------- 6. Deedee ----------
  noCrit(()=>{ const {F,U,f0}=mk(); add(F,f0,'pack_howl',{src:f0}); go(F,U.deedee,'alcohol_swab_wipe',f0.key);
    ok(!!f0.st.drenched&&!f0.st.pack_howl&&!!f0.st.swabbed,'Alcohol-Swab Wipe: Drenched, 1 buff stripped, Swabbed (15% less Attack)'); });
  noCrit(()=>{ const {F,U,f0}=mk(); for(const p of F.party) { p.hp=200; add(F,p,'slow',{src:f0}); add(F,p,'bleed',{src:f0}); add(F,p,'off_key',{src:f0}); }
    go(F,U.deedee,'cherry_cup_liquid_medicine',U.deedee.key);
    ok(F.party.every(p=>p.hp>200&&!p.st.slow&&!p.st.bleed&&!!p.st.off_key),'Cherry-Cup Liquid Medicine: the whole family heals, Slow and Bleed clear, any other debuff stays'); });
  noCrit(()=>{ const {F,U,f0}=mk({deedee:'deedee_neat'}); add(F,f0,'jitterflight',{src:f0}); add(F,f0,'pack_howl',{src:f0}); go(F,U.deedee,'twisted_towel_laundry_snap',f0.key);
    ok(!f0.st.jitterflight&&!!f0.st.pack_howl&&!!f0.st.slow,'Twisted-Towel Laundry Snap: takes the Evasion buff (not the Attack one), then Slow'); });
  noCrit(()=>{ const {F,U,f0,f1}=mk({deedee:'deedee_neat'}); go(F,U.deedee,'toilet_brush_bleach_blitz','row:front'); ok(!!f0.st.drenched&&!!f1.st.bleached,'Toilet-Brush Bleach Blitz: Drenched and Bleached on the row'); });
  // "Lift Your Feet!" Vacuum Ram (Replaced): heavy; Vacuumed only when nothing came off (`notStripped`)
  noCrit(()=>{ const {F,U,f0}=mk({deedee:'deedee_neat'}); go(F,U.deedee,'hand_me_my_glasses_scrub',f0.key); ok(!!f0.st.vacuumed&&SK.hand_me_my_glasses_scrub.power==='heavy','"Lift Your Feet!" Vacuum Ram with no buff to take: heavy, and Vacuumed (25% less Defense)');
    const {F:F2,U:U2,f0:g0}=mk({deedee:'deedee_neat'}); add(F2,g0,'pack_howl',{src:g0}); go(F2,U2.deedee,'hand_me_my_glasses_scrub',g0.key); ok(!g0.st.vacuumed&&!g0.st.pack_howl,'with a buff to suck off: no Vacuumed'); });
  noCrit(()=>{ const {F,U}=mk({deedee:'deedee_cook'}); go(F,U.deedee,'tupperware_leftover_pack',U.tom.key); ok(!!U.tom.st.stuffed&&shieldTotal(U.tom)>0,'Tupperware Leftover Pack: a heal, a shield and Stuffed'); });
  noCrit(()=>{ const {F,U,f0}=mk({deedee:'deedee_cook'}); add(F,U.tom,'stuffed',{src:U.deedee}); add(F,U.rose,'stuffed_ward',{src:U.deedee}); go(F,U.deedee,'broiled_until_certain_salmon','row:front');
    ok(!!f0.st.toasty&&!!f0.st.well_done,'Broiled-Until-Certain Salmon: Toasty and Well Done (15% less Attack) on the row');
    ok(!!U.tom.st.salmon_crit&&!!U.rose.st.salmon_crit&&!U.grace.st.salmon_crit&&!U.deedee.st.salmon_crit,'Certain Salmon (20% more Crit Rate) only on the Stuffed family members, either kind'); });
  noCrit(()=>{ const J2=G('B3_STATUS').jacket; ok(J2.regen===.10&&J2.dur.n===3&&J2.flags.includes('survive'),'Warm-Blanket Triage Ward (Replaced): 10% regen a turn for 3 turns and the first knock-out held at 1 HP'); });

  // ---------- 7. The seams on their own ----------
  ok(G('B3_EFFECT_WHEN').includes('notStripped'),'the effect condition notStripped is known to the data check');
};
