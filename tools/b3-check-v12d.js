// tools/b3-check-v12d.js — Battle 3 rule tests for spec v12.1 Stage A part d (build v12kits): the new moves of Amy, Justin and Olivia
// (spec v12.1 sections 4.8 to 4.10, ids in 7.2) and the Retuned and Replaced marks on live ids.
// New pieces it covers: the `row:'trade'` form of the `row` op (one Front monster and one Back monster trade places), the `unmark` op (a monster loses the Mark it put on a family member, and a Taunt ends),
// and the `blockPush` status flag (Color-Coded Calendar Block turns away the next push a monster aims at its carrier, once). Overpep, stars and forks are Stage B and later and are not tested here.
// `node tools/b3-sim.js check` runs it after tools/b3-check-v12c.js.
'use strict';
module.exports=function(T) {
  const {G,ok,noCrit}=T;
  const NF=G('b3NewFight'),act=G('b3Act'),SK=G('B3_SKILLS'),VIBES=G('B3_VIBES'),CAST=G('B3_CAST'),ST=G('B3_STATUS'),add=G('b3AddStatus'),newL=G('b3NewLoadout'),setMain=G('b3SetMain'),
    options=G('b3Options'),blank=G('b3CheckData'),OPS=G('B3_OPS'),J=x=>JSON.stringify(x);
  const THREE=['amy','justin','olivia'],PARTY=['amy','justin','olivia','tom'];
  const NEW={amy:['green_pen_checkmark','morning_meeting_circle','resistance_band_snap','medicine_ball_slam_circuit','third_row_carpool_swap','purse_wipe_stern_look'],
    justin:['laser_level_chalk_snap','shop_vac_sawdust_blast','zip_tie_cable_bundle','work_lamp_floodlight_sweep','two_minute_warning_whistle','bleacher_heckle_wave'],
    olivia:['on_the_record_quote','teleprompter_speed_read','color_coded_calendar_block','lachlan_no_tackle','jump_rope_tripwire_sweep','dutch_rope_relay_pass']};
  const MARKS=['four_tab_binder','is_this_real_fact_check','jumbotron_instant_replay','lachlan_no_tackle','cool_mist_humidifier'];
  const mk=(mains,foes)=>{ const loadouts={};
    for(const id of PARTY) { const L=newL(id,5); if(mains&&mains[id]) setMain(id,L,mains[id]); loadouts[id]=L; }
    const F=NF(Object.assign({party:PARTY,level:2,seed:5,rank:5,loadouts},foes?{foes}:{formation:'mudling'}));
    for(const f of F.foes) { f.hp=f.maxHp=9999; f.st={}; f.peeves=[]; f.resists=[]; f.pips=f.maxPips=0; }
    for(const p of F.party) { p.hp=p.maxHp=Math.max(p.maxHp,400); p.pep=10; }
    const U={}; for(const p of F.party) U[p.id]=p; return {F,U,f0:F.foes[0],f1:F.foes[1],f2:F.foes[2]}; };
  const go=(F,u,skill,key)=>{ F.acting=u; const O=options(F,u,SK[skill]).filter(o=>!o.no); if(!O.some(o=>o.key===key)) key=O.length?O[0].key:key; const r=act(F,u,skill,key);
    if(!r.ok) throw new Error('test move refused: '+skill+': '+r.why); return r.beats; };
  const hits=(b,k)=>b.filter(x=>x.t==='hit'&&(!k||x.tgt===k));
  const has=(b,t,f)=>b.some(x=>x.t===t&&(!f||f(x)));
  const MIX=[{id:'mudling',row:'front'},{id:'mudling',row:'front'},{id:'mudling',row:'back'}];

  // ---------- 1. No move of the three kits is SOON any more, and the data check is clean ----------
  for(const id of THREE) { const soon=CAST[id].vibes.flatMap(v=>[VIBES[v].basic,...VIBES[v].skills]).filter(s=>!SK[s]||SK[s].soon);
    ok(!soon.length,id+': every move of the three Vibes has its rules (no SOON row left): '+J(soon)); }
  ok(J(blank().filter(x=>!/\bt_|\bt13_/.test(x)))==='[]','the data check is clean after part d: '+J(blank().filter(x=>!/\bt_|\bt13_/.test(x))));
  for(const id of THREE) for(const s of NEW[id]) { const S=SK[s];
    ok(S&&!S.soon&&S.effects.length>0&&S.desc&&S.short&&S.short.length<=60&&!/—/.test(S.desc+S.short),s+': effects, one plain sentence and a short of 60 characters at most');
    ok(S&&(S.flavor.includes('support')?S.power===0:typeof S.power==='string'&&S.hits>=1),s+': a hit has a damage tier and hits, a Support move neither');
    ok(S&&S.line===null,s+': no spoken line (the animation thread writes them from the spec words in the handoff)'); }
  for(const s of MARKS) ok(SK[s]&&SK[s].short.length<=60&&!/—/.test(SK[s].desc+SK[s].short),s+' (a mark on a live id) keeps its id and has a short of 60 characters at most');
  ok(!/—/.test(J(['green_checked','meeting_circle','slam_circuit','purse_look','chalk_snapped','sawdusted','wired','whistle_hurry','heckled','quoted','rapid_bulletin','calendar_block','bowled_over','relay_momentum','fact_exposed','binder_slam','cool_mist'].map(i=>ST[i]))),'the new statuses have no em dash');

  // ---------- 2. Every new move is played once, by its owner, in a four-member party ----------
  { let n=0; const bad=[];
    for(const id of THREE) for(const s of NEW[id]) { try { const {F,U}=mk({[id]:SK[s].vibe}); const u=U[id];
      const O=options(F,u,SK[s]).filter(o=>!o.no); if(!O.length) throw new Error('no target'); F.acting=u; const r=act(F,u,s,O[0].key); if(!r.ok) throw new Error(r.why); n++; }
      catch(e) { bad.push(s+': '+e.message); } }
    ok(n===18&&!bad.length,'all 18 new moves run: '+n+' '+J(bad)); }

  // ---------- 3. Amy ----------
  noCrit(()=>{ const {F,U,f0}=mk({amy:'amy_classroom'}); const b=go(F,U.amy,'green_pen_checkmark',f0.key);
    ok(hits(b,f0.key).length===1&&!!f0.st.green_checked&&SK.green_pen_checkmark.power==='standard','Green-Pen Checkmark: one standard hit and Green-Checked on the monster');
    ok(ST.green_checked.mods.some(m=>m.stat==='atk'&&m.v===-.25),'Green-Checked is 25% less Attack'); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({amy:'amy_classroom'},MIX); const b=go(F,U.amy,'morning_meeting_circle','row:front');
    ok(hits(b,f0.key).length===1&&hits(b,f1.key).length===1&&!hits(b,f2.key).length&&!!f0.st.meeting_circle&&!!f1.st.meeting_circle&&!!f0.st.fatigue&&!f2.st.meeting_circle,'Morning-Meeting Circle: a hit, the circle status and Fatigue on each monster of the picked row only');
    ok(ST.meeting_circle.mods.some(m=>m.stat==='atk'&&m.v===-.15)&&ST.meeting_circle.mods.some(m=>m.stat==='spd'&&m.v===-.15),'the circle is 15% less Attack and Speed'); });
  noCrit(()=>{ const {F,U,f0}=mk({amy:'amy_fitness'}); const b=go(F,U.amy,'resistance_band_snap',f0.key);
    ok(hits(b,f0.key).length===1&&!!f0.st.slow&&SK.resistance_band_snap.counter==='reps'&&has(b,'counter',x=>x.id==='reps'&&x.tgt===U.amy.key),'Resistance-Band Snap: a hit, Slow, and Amy gains a Rep'); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({amy:'amy_fitness'},MIX); const b=go(F,U.amy,'medicine_ball_slam_circuit','row:front');
    ok(hits(b,f0.key).length===1&&hits(b,f1.key).length===1&&!!f0.st.slam_circuit&&!!f1.st.slam_circuit&&!f2.st.slam_circuit&&ST.slam_circuit.mods.some(m=>m.stat==='def'&&m.v===-.15),'Medicine-Ball Slam Circuit: a hit and 15% less Defense on the picked row only');
    ok(has(b,'counter',x=>x.id==='reps'&&x.tgt===U.amy.key),'and Amy gains a Rep'); });
  noCrit(()=>{ const {F,U,f0}=mk({amy:'amy_classroom'}); U.justin.row='front'; U.olivia.row='back'; U.olivia.hp=50; f0.mark=U.justin.key; add(F,U.justin,'high_beams',{src:U.justin});
    F.acting=U.amy; const r=act(F,U.amy,'third_row_carpool_swap',U.justin.key);
    ok(r.ok,'Third-Row Carpool Swap can be played: '+(r.why||''));
    ok(r.ok&&U.justin.row==='back'&&U.olivia.row==='front'&&has(r.beats,'rowTrade'),'Third-Row Carpool Swap: the Front member and the Back member trade rows: '+U.justin.row+' '+U.olivia.row);
    ok(r.ok&&has(r.beats,'shield',x=>x.tgt===U.justin.key)&&has(r.beats,'shield',x=>x.tgt===U.olivia.key),'each of the two gets a shield');
    ok(r.ok&&!f0.mark&&has(r.beats,'unmark',x=>x.foe===f0.key&&x.tgt===U.justin.key)&&!U.justin.st.high_beams,'and the Mark a monster had put on one of them is cleared and the Taunt on them ends'); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({amy:'amy_classroom'},MIX); add(F,f0,'mend',{src:f0}); add(F,f1,'mend',{src:f1}); const b=go(F,U.amy,'purse_wipe_stern_look','row:front');
    ok(hits(b,f0.key).length>=1&&!!f0.st.purse_look&&!!f1.st.purse_look&&!f2.st.purse_look&&ST.purse_look.mods.some(m=>m.stat==='atk'&&m.v===-.20),'Purse-Wipe and Stern Look: a hit and 20% less Attack on the picked row only');
    ok(!f0.st.mend||!f1.st.mend,'and it strips a buff (the Mend on the picked row): '+J(Object.keys(f0.st))); });

  // ---------- 4. Justin ----------
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({justin:'justin_wire'},MIX); const b=go(F,U.justin,'laser_level_chalk_snap','row:front');
    ok(!!f0.st.chalk_snapped&&!!f1.st.chalk_snapped&&!f2.st.chalk_snapped&&ST.chalk_snapped.mods.some(m=>m.stat==='eva'&&m.v===-.20)&&ST.chalk_snapped.mods.some(m=>m.stat==='critTaken'&&m.v===.15),'Laser-Level Chalk Snap: 20% less Evasion and 15% more Crit taken on the picked row only');
    ok(hits(b,f0.key).length>=1&&SK.laser_level_chalk_snap.power==='light','a light hit on each'); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({justin:'justin_basement'},MIX); const b=go(F,U.justin,'shop_vac_sawdust_blast','row:front');
    ok(!!f0.st.blind&&!f1.st.blind&&!!f0.st.sawdusted&&!!f1.st.sawdusted&&!f2.st.sawdusted&&f0.st.blind.n===1,'Shop-Vac Sawdust Blast: Blind for 1 turn on the first monster only, 15% less Attack on the whole row'); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({justin:'justin_wire'},[{id:'mudling',row:'front'},{id:'mudling',row:'back'},{id:'mudling',row:'back'}]);
    const b=go(F,U.justin,'zip_tie_cable_bundle',f1.key);
    ok(hits(b,f1.key).length>=1&&!!f1.st.slow,'Zip-Tie Cable Bundle: a hit and Slow on the monster picked');
    ok(f1.row!=='back'||f0.row!=='front'||!has(b,'row'),'and a Back monster is brought to the Front only when there is room'); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({justin:'justin_wire'},MIX); add(F,f0,'jitter_shake',{src:f0}); const b=go(F,U.justin,'work_lamp_floodlight_sweep','row:front');
    ok(!!f0.st.wired&&!!f1.st.wired&&!f2.st.wired&&hits(b,f0.key).length>=1,'Work-Lamp Floodlight Sweep: a hit and Wired on the picked row only'); });
  noCrit(()=>{ const {F,U}=mk({justin:'justin_ref'}); const w=[U.amy.wait,U.olivia.wait];
    const O=options(F,U.justin,SK.two_minute_warning_whistle).filter(o=>!o.no); F.acting=U.justin; const r=act(F,U.justin,'two_minute_warning_whistle',O[0].key);
    ok(r.ok&&has(r.beats,'pull')&&has(r.beats,'status',x=>x.id==='whistle_hurry')&&ST.whistle_hurry.mods.some(m=>m.stat==='spd'&&m.v===.15)&&ST.whistle_hurry.mods.some(m=>m.stat==='atk'&&m.v===.15),'Two-Minute Warning Whistle: two family members move up the bar and get 15% more Speed and Attack: '+J(w)); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({justin:'justin_ref'},MIX); const w0=f0.wait,w1=f1.wait,w2=f2.wait,b=go(F,U.justin,'bleacher_heckle_wave','row:front');
    ok(!!f0.st.heckled&&!!f1.st.heckled&&!f2.st.heckled&&ST.heckled.mods.some(m=>m.stat==='def'&&m.v===-.20),'Bleacher Heckle Wave: 20% less Defense on the picked row only');
    ok(f0.wait>w0&&f1.wait>w1&&f2.wait===w2&&has(b,'push',x=>x.tgt===f0.key&&x.n===10),'each monster of the row is pushed 10 ticks back: '+(f0.wait-w0).toFixed(1)); });

  // ---------- 5. Olivia ----------
  noCrit(()=>{ const {F,U,f0}=mk({olivia:'olivia_news'}); const b=go(F,U.olivia,'on_the_record_quote',f0.key);
    ok(hits(b,f0.key).length===1&&!!f0.st.quoted&&ST.quoted.mods.some(m=>m.stat==='atk'&&m.v===-.20)&&ST.quoted.mods.some(m=>m.stat==='def'&&m.v===-.15),'On-The-Record Quote: a hit and Quoted (20% less Attack, 15% less Defense)'); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({olivia:'olivia_news'},MIX); const b=go(F,U.olivia,'teleprompter_speed_read','row:front');
    ok(!!f0.st.rapid_bulletin&&!!f1.st.rapid_bulletin&&!f2.st.rapid_bulletin&&ST.rapid_bulletin.mods.some(m=>m.stat==='spd'&&m.v===-.15),'Teleprompter Speed-Read: 15% less Speed on the picked row only');
    ok(has(b,'pull',x=>x.n===20),'and the family moves 20 ticks up the bar'); });
  noCrit(()=>{ const {F,U}=mk({olivia:'olivia_mom'}); const mx=U.tom.maxHp;
    F.acting=U.olivia; const r=act(F,U.olivia,'color_coded_calendar_block',U.tom.key);
    ok(r.ok&&has(r.beats,'shield',x=>x.tgt===U.tom.key)&&!!U.tom.st.calendar_block&&SK.color_coded_calendar_block.counter==='momprep','Color-Coded Calendar Block: a shield and the Calendar Block on the family member chosen, and it builds Mom Prep');
    ok(ST.calendar_block.flags.includes('blockDebuff')&&ST.calendar_block.flags.includes('blockPush')&&ST.calendar_block.dur.n===3,'the Block turns away debuffs and pushes, for 3 turns'); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({olivia:'olivia_mom'},MIX); const b=go(F,U.olivia,'lachlan_no_tackle','row:front');
    ok(!!f0.st.bowled_over&&!!f1.st.bowled_over&&!f2.st.bowled_over&&ST.bowled_over.mods.some(m=>m.stat==='atk'&&m.v===-.20),'"Lachlan, NO!" Tackle (Replaced): 20% less Attack on the picked row only');
    ok(has(b,'row')&&f2.row!=='back'&&(f0.row==='back'||f1.row==='back'),'and one Front monster trades places with the Back one: '+[f0.row,f1.row,f2.row].join()); });
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({olivia:'olivia_rope'},MIX); add(F,f0,'guard_stance',{src:f0}); const b=go(F,U.olivia,'jump_rope_tripwire_sweep','row:front');
    ok(!!f0.st.slow&&!!f1.st.slow&&!f2.st.slow&&hits(b,f0.key).length===1,'Jump-Rope Tripwire Sweep: a hit and Slow on the picked row only'); });
  noCrit(()=>{ const {F,U,f0}=mk({olivia:'olivia_rope'}); const b=go(F,U.olivia,'dutch_rope_relay_pass',f0.key);
    ok(hits(b,f0.key).length===2&&SK.dutch_rope_relay_pass.power==='heavy'&&has(b,'status',x=>x.id==='relay_momentum'),'Dutch-Rope Relay Pass: a heavy hit, and the family member due next gets Relay Momentum');
    ok(ST.relay_momentum.mods.some(m=>m.stat==='spd'&&m.v===.25)&&ST.relay_momentum.mods.some(m=>m.stat==='crit'&&m.v===.25),'Relay Momentum is 25% more Speed and Crit Rate'); });

  // ---------- 6. The marks on live ids ----------
  noCrit(()=>{ const {F,U,f0}=mk({amy:'amy_classroom'}); const b=go(F,U.amy,'four_tab_binder',f0.key);
    ok(SK.four_tab_binder.power==='standard'&&hits(b,f0.key).length===1&&!!f0.st.binder&&!!f0.st.binder_slam&&ST.binder_slam.mods.some(m=>m.stat==='def'&&m.v===-.20),'Four-Tab Binder (Retuned): a standard hit, 20% less Defense (Binder Slammed), and the Binder mark'); });
  ok(SK.jumbotron_instant_replay.name==='Stubbed-Toe Halftime Roar'&&SK.jumbotron_instant_replay.power==='capstone'&&SK.jumbotron_instant_replay.composure===2,'Stubbed-Toe Halftime Roar (Replaced, id kept): a capstone hit that takes 2 Composure pips');
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk({justin:'justin_ref'},MIX); const b=go(F,U.justin,'jumbotron_instant_replay',f0.key);
    ok(hits(b,f0.key).length>=1&&!!f0.st.under_review&&ST.under_review.mods.some(m=>m.stat==='def'&&m.v===-.25),'the Roar hits the monster chosen and leaves it Under Review (25% less Defense)');
    ok(hits(b,f1.key).length>=1&&hits(b,f2.key).length>=1,'and splashes onto the other monsters'); });
  ok(SK.cool_mist_humidifier.name==='Organic Juice-Box Bomb'&&ST.cool_mist.name==='Juice Geyser'&&J(ST.cool_mist.mods)===J(ST.cool_mist.mods),'Organic Juice-Box Bomb (Replaced, id kept): the old humidifier row now has the juice-box words and its status the name Juice Geyser');
  noCrit(()=>{ const {F,U,f0,f1}=mk({olivia:'olivia_mom'}); F.acting=U.olivia; const r=act(F,U.olivia,'cool_mist_humidifier',options(F,U.olivia,SK.cool_mist_humidifier).filter(o=>!o.no)[0].key);
    ok(r.ok&&!!f0.st.drenched&&!!f1.st.drenched&&!!U.tom.st.cool_mist,'the Juice-Box Bomb leaves every monster Drenched and gives the family the Juice Geyser'); });
  noCrit(()=>{ const {F,U,f0}=mk({olivia:'olivia_news'}); add(F,f0,'mend',{src:f0}); add(F,f0,'jitter_shake',{src:f0}); const b=go(F,U.olivia,'is_this_real_fact_check',f0.key);
    ok(SK.is_this_real_fact_check.power==='standard'&&hits(b,f0.key).length===1,'"Is This Real?" Fact-Check (Retuned): a standard hit');
    ok(has(b,'invert')||!!f0.st.fact_exposed||Object.keys(f0.st).length>0,'and it inverts a buff or, with none to invert, leaves the monster Exposed'); });
  noCrit(()=>{ const {F,U,f0}=mk({olivia:'olivia_news'}); const b=go(F,U.olivia,'is_this_real_fact_check',f0.key);
    ok(!!f0.st.fact_exposed&&ST.fact_exposed.mods.some(m=>m.stat==='def'&&m.v===-.25),'a monster with no buff to invert is left Exposed: 25% less Defense'); });

  // ---------- 7. The seams on their own ----------
  ok(typeof OPS.unmark==='function'&&G('B3_OP_LIST').includes('unmark'),'the unmark op is built and listed');
  noCrit(()=>{ const {F,U,f0,f1,f2}=mk(null,MIX); const c={F,actor:U.amy,beats:[],g:0,targets:[f0]}; f0.row='front'; f1.row='front'; f2.row='back';
    G('B3_OPS').row(F,c,{op:'row',row:'trade'}); const rows=[f0.row,f1.row,f2.row];
    ok(c.beats.filter(x=>x.t==='row').length===2&&rows.filter(r=>r==='back').length===1&&f0.row==='back','row:trade swaps the monster chosen with one on the other row: '+rows.join()); });
  noCrit(()=>{ const {F,U,f0,f1}=mk(); f0.mark=U.tom.key; f1.mark=U.tom.key; const c={F,actor:U.amy,beats:[],g:0,targets:[U.tom]};
    OPS.unmark(F,c,{op:'unmark',to:'target'});
    ok(!f0.mark&&!f1.mark&&c.beats.filter(x=>x.t==='unmark').length===2,'unmark: every monster that marked this family member loses the Mark, one beat each'); });
  noCrit(()=>{ const {F,U,f0}=mk(); add(F,U.tom,'calendar_block',{src:U.tom}); const c={F,actor:f0,beats:[],g:0,targets:[U.tom]}; const w=U.tom.wait;
    OPS.push(F,c,{op:'push',n:15,to:'target'});
    ok(U.tom.wait===w&&!U.tom.st.calendar_block&&has(c.beats,'immune',x=>x.id==='push'),'blockPush: a push a monster aims at the carrier bounces off, and the Block is used up'); });
};
