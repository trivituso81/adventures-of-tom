'use strict';
// data/scenes.js — Cutscene scripts for engine/story.js (step reference at SCENE_OPS there).
// A scene is an array of steps, or a function returning one (it runs when the scene starts, so it can use where things are).
const SCENES={};
// b3s15, b3s17: true while the switch sends chapter n's story fights to Battle 3 (engine/b3-story.js). Battle 2's Tombo rows do not exist there.
const B3_CH_ON=n=>typeof b3sChapterOn==='function'&&b3sChapterOn(n);

// The opening (START NEW): Tom stretches inside Long Island Taxi Co., Sal sends him out, he steps out alone, Grace and Rose shout TATA!!! and run in from the west,
// jump on him for a hug, Rose climbs onto his shoulders, Grace shows off her squishy (painted poses), then both join the party.
SCENES.opening=()=>{
  const h=houseById.taxi,dx=h.door.x,dy=h.door.y,row=dy+1,gStart=10,rStart=9;
  const gTiles=[],rTiles=[];
  for(let x=gStart+1;x<=dx-1;x++) gTiles.push([x,row]);
  for(let x=rStart+1;x<=dx-1;x++) rTiles.push([x,row+1]);
  // gem-canon01 (Tom 2026-11-20): the stretch and his first line happen inside the taxi office, Sal sends him out, then the greeting outside.
  const toRoom=()=>{ currentMap=worlds.taxi; player.x=8; player.y=9; player.facing='down'; player.move=null; player.hidden=false;
    placeFollowers(); for(const f of followers) f.hidden=true; refreshAreaUI(); resize(); camera.snap=true; };
  const toSquare=()=>{ currentMap=worlds[h.area]||town; player.x=dx; player.y=dy; player.facing='down'; player.move=null;
    placeFollowers(); for(const f of followers) f.hidden=true; refreshAreaUI(); resize(); camera.snap=true; };
  // opening-zoom1 (Tom 2026-11-26): the chapter opens on the Square, the camera pushes in on Long Island Taxi Co., then a medium fade to the office (no cut).
  const toOutside=()=>{ currentMap=worlds[h.area]||town; player.x=dx; player.y=dy; player.facing='down'; player.move=null; player.hidden=true;
    placeFollowers(); for(const f of followers) f.hidden=true; refreshAreaUI(); resize(); camera.snap=true; setSceneZoom(1); sceneZoomManual=false; };
  const settleZoom=()=>{ setSceneZoom(1); sceneZoomManual=false; };
  return [
    {call:toOutside}, {cam:[h.x+h.w/2,h.y+h.h/2-.5]}, {wait:.5},
    {zoom:2.4,time:1.6},                             // camera zooms into the taxi company
    {fade:'out',time:.8},                            // medium fade
    {call:settleZoom},
    {call:toRoom}, {show:'tom'}, {cam:[8.5,6.6]},   // frame Tom and Sal together (landscape shows about six rows)
    {fade:'in',time:.8},
    {wait:.7},
    {face:'tom',dir:'up'},
    {step:stretchStep()},
    {face:'tom',dir:'up'},
    {talk:'Tom',lines:["Oof, I'm finally here! At least the 6 hours went by fast on Delta One!"],voice:[['tom','intro1']]},
    {talk:'Tom',lines:["Thanks for the JFK pickup, Sal."]},   // fix-gem-canon01play-2 (Tom 2026-11-20): right after the Delta One line
    {talk:'Sal',lines:["You got it, kid. Head outside, I think there's a couple of pipsqueaks looking for you."]},
    {cam:null}, {walk:'tom',to:[[8,10],[8,11],[8,12],[8,13],[8,14],[8,15]],speed:.26},
    {call:()=>sfx.doorOut()},
    {fade:'out',time:.45},
    {call:toSquare},
    {noGo:[9,dy+1,27,dy+3]},                       // keep villagers from wandering through the scene
    {fade:'in',time:.45},
    {zoom:2,time:.9},                                // camera pushes in as Tom steps out; back out at the end
    {walk:'tom',to:[[dx,row]],speed:.3},
    {wait:.3},
    {call:()=>{ intro.bubble={text:'TATA!!!',t:0}; snd.gasp(); }}, {say:['grace','introshout']}, {say:['rose','introshout',.5]},
    {step:hugHearStep()},                            // painted: Tom hears them, lights up, crouches with his arms open (data/story-poses.js "hug")
    {face:'tom',dir:'left'},
    {place:'grace',at:[gStart,row],dir:'right'}, {show:'grace'},
    {place:'rose',at:[rStart,row+1],dir:'right'}, {show:'rose'},
    {all:[
      {walk:'grace',to:gTiles,speed:.11,onStep:i=>{ if(i%2) snd.patter(0); }},
      {seq:[{wait:.25},{walk:'rose',to:rTiles,speed:.11,onStep:i=>{ if(i%2===0) snd.patter(1); }}]}
    ]},
    {call:()=>{ intro.bubble=null; }}, {face:'grace',dir:'right'}, {face:'rose',dir:'up'},
    {step:hugStep()},
    {talk:'Grace',lines:["TATA! You're BACK!",'We waited for you for a hundred years.'],voice:[['grace','intro1'],['grace','intro2']]},
    {talk:'Rose',lines:['A hundred MILLION years!'],voice:[['rose','intro1']]},
    {step:hugEndStep()},   // cutpolish3: the hug lets go between her two lines, so "Tata, up!" is Rose herself, on the ground, hopping
    {all:[
      {talk:'Rose',lines:['Tata, up! Up up up!'],voice:[['rose','intro2']]},
      {seq:[{wait:.4},{hop:'rose',from:[dx-1,row+1],to:[dx-1,row+1],time:.22,arc:8,lift:[0,0]},{wait:.12},{hop:'rose',from:[dx-1,row+1],to:[dx-1,row+1],time:.22,arc:8,lift:[0,0]}]}
    ]},
    {call:()=>{ const r=sceneActor('rose'); snd.whee(); snd.oof(.38); r.depthBias=-.05; r.facing='left'; }},
    {hop:'rose',from:[dx-1,row+1],to:[dx,row],time:.5,arc:22,lift:[0,SHOULDER]},
    {call:()=>{ const r=sceneActor('rose'); r.x=dx; r.y=row; r.scr={x:dx,y:row}; r.lift=SHOULDER; r.noShadow=true; r.seat=true; sfx.giggle(); }}, {flag:'ride'},   // she rides until ch1Theft (engine/rose-ride.js rideSync)
    // Tom carrying Rose, painted (data/story-poses.js, ride1): he kneels to take her, stands up with her, she cheers from the top.
    {pose:'tom',f:'tr_kneel'}, {wait:.5}, {pose:'tom',f:'tr_lift'}, {wait:.5}, {pose:'tom',f:'tr_cheer'},
    {trace:'rose-shoulders'}, {flag:'tombo:rose1'},   // Double-Decker Airplane unlocks here (chapter 1)
    {talk:'Rose',lines:['I\'m the tallest! Giddyup, Tata!'],voice:[['rose','intro3']]},
    {pose:'tom',f:'tr_sit'},
    {talk:'Tom',lines:['Hello, Rose. Please keep your arms and legs inside the uncle at all times.'],voice:[['tom','intro2']]},
    // Grace's painted squishy poses (data/story-poses.js, storypose1): hide it, reveal, hold it up high, then the close-up.
    {pose:'grace',f:'sq_hide'}, {wait:.55},
    {pose:'grace',f:'sq_reveal'}, {call:()=>snd.squeak()}, {wait:.45},
    {pose:'grace',f:'sq_raise'}, {call:()=>snd.gasp()}, {wait:.6},
    {pose:'grace',f:'sq_show'}, {call:()=>{ intro.showcase={t:0}; snd.sparkle(); }},
    {talk:'Grace',lines:["Tata, LOOK. A sparkling diamond gold dumpling squishy!"],voice:[['grace','intro3']]},
    {pose:'grace',f:'sq_careful'},
    {talk:'Grace',lines:["It's limited edition. There are only two in the whole world. You can squeeze it!"],voice:[['grace','intro4']]},
    {call:()=>{ intro.showcase=null; }},
    {pose:'grace',f:'sq_squeeze'}, {call:()=>{ snd.squeak(); setTimeout(()=>snd.squeak(),380); }}, {wait:.8},
    {flag:'saw-squishy'}, {flag:'tombo:grace1'},      // Squishy Delivery unlocks here (chapter 1)
    {pose:'grace',f:'sq_hug'},
    {talk:'Tom',lines:['That\'s the shiniest dumpling I\'ve ever seen. And I\'ve seen a LOT of dumplings.'],voice:[['tom','intro3']]},
    {pose:'grace',f:'sq_wave'},
    {pose:'grace'}, {pose:'tom',f:'tr_sit'},   // Rose stays up on his shoulders into Grace's list (ch1Goal); she hops down at its end (roofnpc1)
    {flag:'opening-done'},
    {call:finishOpening}
  ];
};

// A walk route along the map from where the actor stands now to (x,y) (for walks that start wherever Tom happens to be).
const routeTo=(a,x,y)=>()=>sceneRoute(a,x,y);
// ======================================================================================================
// CHAPTER 1: Muffin to See Here (the heading must keep the form `CHAPTER n: Title`: tools/voice-library/make-index.js files lines by it). Rebuilt 2026-11-17 from claude/story-ch01-draft2.md, locked by Tom; every line is word for word from that file).
// Long Island only; no flights. Flags, in story order: opening-done, ch1-goal (scene 1, the Square), ch1-amy (scene 2, Rivituso Row),
// ch1-ellie (optional scene 2b), ch1-theft (scene 3, Deedee joins), ch1-t1 (scene 4, one fight of three Mudlings), ch1-tuts (Grump Hollow's
// other monsters wake up), ch1-spot (scene 5), ch1-pond (scene 6, the Big One surfaces), ch1-crown (it wears the pan), battle:bigone ('win'),
// ch1-tin (the BOO scene, pan back), ch1-home (scene 7), ch1-job (scene 8a), ch1-done (scene 8b). Tombos: tombo:rose1 and tombo:grace1 (opening),
// tombo:deedee1 (when Deedee joins, scene 3).
// ======================================================================================================
const CH1_TIN_LINE='Take the pan home to Rivituso Row.';

// Rose hops down from Tom's shoulders (ch1Theft, once he is through the kitchen door): he crouches, she springs off, the `ride` flag is cleared. `land` is the
// tile she lands on. Only when she is still up there (a save loaded mid-scene or a skipped opening may have her on the ground already).
const CH1_DISMOUNT=land=>{ const up=()=>{ const r=sceneActor('rose'); return !!(r&&r.seat); }; let at=null;
  return [
    {if:up,then:[
      {call:()=>{ at=[player.x,player.y]; }}, {pose:'tom',f:'tr_kneel'}, {wait:.22}, {pose:'tom',f:'tr_hopoff'}, {call:()=>snd.whee(true)}, {wait:.18}, {pose:'tom'},   // fix-reports (r-20261120-091238-jecm: Rose shown twice): the painted hop-off frame holds Rose in the air, so Tom's frame is dropped the moment her own actor takes over
      {call:()=>{ const r=sceneActor('rose'); r.noShadow=false; r.seat=false; r.depthBias=0; }}, {flag:'ride',value:false},
      {hop:'rose',from:()=>at,to:land,time:.3,arc:10,lift:[SHOULDER,0]},
      {call:()=>{ const r=sceneActor('rose'); r.x=land[0]; r.y=land[1]; r.scr=null; r.lift=0; }}
    ]},
    {flag:'ride',value:false}
  ];
};
// 1. The Square, right after the opening (the squishy beat stays exactly as built): Grace's list.
SCENES.ch1Goal=[
  {flag:'ch1-goal'},
  {wait:.6},
  {talk:'Grace',lines:["Tata, don't walk yet. I wrote down everything that happened since you left. Number one. Boppy saw the Big One again."]},
  {talk:'Rose',lines:["It's bigger than a BUS! It ate a boat!"]},
  {talk:'Grace',lines:["It did not eat a boat. Nobody's ever seen it but Boppy, and he's been saying it for twenty years."]},
  {talk:'Tom',lines:["Twenty years, one witness. That's a strong number one. What's number two?"]},
  {talk:'Grace',lines:["Number two. Deedee made apple muffins. They're for you, so nobody's allowed to have one yet."]},
  {talk:'Rose',lines:["I licked one. Only the top!"]},
  {talk:'Tom',lines:["Thank you for telling me, Rose. That one's yours. Grace, I'm so sorry, but number two can't wait. I'm starving!"]},
  {face:'tom',dir:'down'}, {wait:.25},   // Rose, still on his shoulders, turns Tom by the ears toward Rivituso Row (no ear frame yet); a short beat so the box does not sit closed
  {talk:'Grace',lines:["Number three. Rose licked a muffin."]},
  {interstitial:{ch1Reveal:'list'}},   // Grace holds up the finished list: the close-up (ch1art3), A to continue. Only after her third item (Tom report r-20261120-000755-3h9p)
  {if:()=>!B3_CH_ON(1),then:[{toast:'New Tombos: Squishy Delivery (Grace) and Double-Decker Airplane (Rose). In battle, find them inside ▶︎ HEAL (Squishy Delivery) and ▲ ATTACK (Double-Decker Airplane).',time:4}],else:[{toast:'New Tombo skins: Squishy Delivery (Tom + Grace) and Double-Decker Airplane (Tom + Rose). They show when that pair fires a Full Super Tag Team.',time:4.4}]},   // b3s15: the Tombo rows are battle 2's; the flags above still set
  {toast:"Goal: Deedee and Boppy's house. Rivituso Row, south of the Square.",time:4.5},
  // Tom (with Rose still on his shoulders, cutpolish3) and Grace walk out onto the open plaza path toward the Rivituso Row arch, so control comes back
  // on the main path and not in the pocket by the Taxi Co. door (roofnpc1, Gemini audit 2026-11-18). Rose rides along; she hops down in the kitchen.
  {pose:'tom'},
  {all:[{walk:'tom',to:routeTo('tom',16,22),speed:.28},{walk:'grace',to:routeTo('grace',17,22),speed:.28}]},
  {face:'tom',dir:'down'}, {face:'grace',dir:'left'},
  {call:()=>{ introKeepZoom=false; }}, {zoom:1,time:1.2},   // the one zoom out of the intro, after the last word
  {call:()=>{ partyBanner('grace','join'); partyBanner('rose','join'); }},   // one banner each, one after the other, only now that all of scene 1 is done (Tom 2026-11-19)
  {call:()=>queueToast("Goal: Deedee and Boppy's house. Head south through the Rivituso Row arch.",4.5)}   // the one popup objective of a new game (roofnpc1)
];

// 2. Rivituso Row, passing Amy's house. Amy leans out of her upstairs window (the dormer over the GREGORI door) and calls down.
// amywin1 (Tom 2026-11-19): "Amy can't be seen - shouldn't her head be peering out of a window? Why did the party stop when hidden by a sign".
// The scene fires the moment the party arrives on the Row (still on the steps, where the LONG ISLAND SQUARE arch hid Tom's head), so it first
// walks them down onto the open path in front of her house; the camera holds between her window and the party in both orientations.
const CH1_AMY_WIN={sheet:'amy',win:[402,98,466,161],cx:434,top:110,facing:'down'};   // the dormer window in art/row.webp (row4), art px
SCENES.ch1Amy=[
  {flag:'ch1-amy'},
  {all:[{walk:'tom',to:routeTo('tom',8,8),speed:.28},{walk:'grace',to:routeTo('grace',9,8),speed:.28}]},   // Rose rides along on Tom's shoulders
  {face:'tom',dir:'left'}, {face:'grace',dir:'left'},
  {cam:[7.2,4.7],time:.6}, {zoom:1.45,time:.6},   // push in on the party and Amy's window together (Tom report r-20261120-001019-feou)
  {prop:'amywin',kind:'windowfig',set:Object.assign({map:'row',u:0},CH1_AMY_WIN)},
  {propTo:'amywin',field:'u',to:1,time:.35},
  {talk:'Amy',lines:["Brother! I'm watching you from the window. I've seen people move faster walking on the sand at Robert Moses."]},
  {talk:'Tom',lines:["I'm carrying a child and receiving a news report."]},
  {talk:'Amy',lines:["I carried both of them up that street with the groceries. Go see Mom. I'm coming over after my run."]},
  {propTo:'amywin',field:'u',to:0,time:.3}, {prop:'amywin',hide:true},
  {zoom:1,time:.5}, {cam:null}, {face:'tom',dir:'right'},   // Amy is gone: Tom turns to Grace for the last two lines (facehold1)
  {talk:'Tom',lines:["Your mother says I'm slow."]},
  {talk:'Grace',lines:["You are slow. I've been on number four since the taxi place."]},
  {call:()=>{ if(typeof storyPosesLoad==='function') { storyPosesLoad('deedee'); storyPosesLoad('boppy'); } }}   // Deedee's greeting poses are ready before the kitchen (roofnpc2); last, so the 20 s idle release (engine/painted.js) does not drop them during this scene (amywin1)
];

// 2b. Optional: Aunt Ellie's door.
SCENES.ch1Ellie=[
  {flag:'ch1-ellie'},
  {walk:'tom',to:routeTo('tom',6,19),speed:.25}, {face:'tom',dir:'up'},
  {place:'grace',at:[7,19],dir:'up'},   // Rose is still up on his shoulders (cutpolish3)
  {spawn:{name:'Aunt Ellie',look:'oolong',sheet:'ellie',kin:true,at:[7,18],dir:'down'}},
  {sfx:'doorIn'}, {wait:.4},
  {talk:'Aunt Ellie',lines:["Tom. They gave you a seat that turns into a bed, and you still got off that plane wrinkled."]},
  {talk:'Tom',lines:["Hi, Aunt Ellie. It's a travel wrinkle. It's supposed to fall out by dinner."]},
  {talk:'Aunt Ellie',lines:["Then I'll look at you again at dinner. Come in. Rose, darling, what is that on your hands?"]},
  {talk:'Rose',lines:["Cinnamon! From Deedee's muffin!"]},
  {talk:'Aunt Ellie',lines:["Then you'll stay up there, please. Your uncle wipes clean. My chairs don't."]},
  {talk:'Grace',lines:["Aunt Ellie, I'm reading Tata everything he missed. You're number four."]},
  {talk:'Aunt Ellie',lines:["Am I? What did I do?"]},
  {talk:'Grace',lines:["You got new curtains."]},
  {talk:'Aunt Ellie',lines:["I did. And what's number three?"]},
  {talk:'Grace',lines:["Rose licked a muffin."]},
  {talk:'Aunt Ellie',lines:["Then the curtains are three, Grace. Fix your list. I'm not coming in behind a licked muffin."]},
  {wait:.9},   // Grace sighs and erases
  {talk:'Rose',lines:["Aunt Ellie, did you miss Tata?"]},
  {talk:'Aunt Ellie',lines:["Sure. The street was quieter without him, and I didn't care for it. Now go and see your mother, Tom, before I change my mind."]},
  {sfx:'doorOut'}, {despawn:'Aunt Ellie'}
];

// 3. Deedee's kitchen: twelve muffins, Boppy's bread story, and the mud ball. Deedee joins.
const CH1_MUD=1.1;   // heist1: the Mudling's draw scale in the kitchen (data/mudling-heist.js cells), set by eye against Rose
// A step that ends once the open box has typed up to these words (or closed): a turn timed to a word in a line (heist1, Boppy turns on "Wait,").
const CH1_AT_WORDS=w=>({step:{start(){},update(){ if(!dialog.active) return true; const t=(dialog.chars||[]).join?dialog.chars.join(''):String(dialog.chars||''); const i=t.indexOf(w); return i>=0&&dialog.shown>=i; }}});
SCENES.ch1Theft=[
  {flag:'ch1-theft'}, {noHuddle:true},   // staged by hand below: the party holds its spots by the island instead of hopping between speakers
  {call:()=>{ if(typeof storyPosesLoad==='function') { storyPosesLoad('deedee'); storyPosesLoad('boppy'); } }},
  {place:'Deedee',at:[7,9],dir:'right'}, {place:'Boppy',at:[13,10],dir:'up'},   // Boppy sits at the dining table with an empty plate, his back to the door; Deedee faces Tom (cutpolish3: people who talk stand side by side and face left or right, never the camera)
  {prop:'muffinpan',kind:'muffinpan',set:{map:'grands',x:4.3,y:7.25,s:1.3}},   // twelve muffins on the baking island (stand-in)
  {all:[{walk:'tom',to:routeTo('tom',9,9),speed:.25},{walk:'grace',to:routeTo('grace',10,10),speed:.25},
    {if:()=>{ const r=sceneActor('rose'); return !(r&&r.seat); },then:[{walk:'rose',to:routeTo('rose',8,10),speed:.25}]}]},   // they walk in together (no snapping); Rose rides in on Tom's shoulders (a save without the ride flag walks her in)
  {face:'tom',dir:'left'}, {face:'grace',dir:'left'},
  ...CH1_DISMOUNT([8,10]),   // through the door, Rose hops down (cutpolish3: she was taken down in the Square before)
  {face:'rose',dir:'right'},
  {talk:'Deedee',lines:["My favorite son! I missed that face. Now sit, you're having a muffin."]},
  {talk:'Tom',lines:["Hi, Mom! Is that the cinnamon topping? I've been thinking about that topping since I flew over Kansas."]},
  {talk:'Deedee',lines:["I made twelve and they're all still there. I've been standing between that pan and your father since six this morning."]},
  {face:'tom',dir:'right'}, {face:'grace',dir:'right'}, {face:'rose',dir:'right'},
  {talk:'Boppy',lines:["In my own kitchen! Tom, back at Rikers I had a key to every door in the place, and here I can't get near a muffin. You know, one time a fella tried to walk out of the mess hall with a whole loaf of bread under his hat..."]},
  {wait:.8},   // a beat after Boppy's story, then the bang (ch1nodoor: the door frame height-marks look is cut)
  // heist1 (claude/heist-redo-plan.md sections 3 and 4): the theft is watched action. Boppy never turns around until "Wait, where'd the muffins go?";
  // Deedee stands her ground by the island; the Mudling of the fights (data/mudling-heist.js, mscale CH1_MUD) rolls in as a ball, bowls the three over,
  // lifts the whole pan over its head and sneaks out the long way, right behind Boppy's chair, while his story goes on.
  // fix-heist1play (Tom 11-20: "Looks very sloppy"): it walks in like the old scene (no rolling ball, no bowling over, nobody on the floor), everyone is startled
  // and Rose screams, it goes straight to the island, lifts the pan and runs straight out the door (no detour behind Boppy), his story goes on over its exit.
  // fix-heist1play-5 (Tom's 11-20 09:46 recording, plan claude/heist-fix5-plan.md, eight rows): the Mudling's whole path. Every move is hops with a squash on each landing
  // (hopwalk). It stops clear of Rose, charges THROUGH the people in order (Rose, Grace, Tom, Deedee), each knocked when it reaches them (a contact trigger, not a timer),
  // waits on open floor clear of the stool, hops up onto the island and is drawn in front of it (plateTop), hops down onto open floor and runs out the door in view
  // while the three stay on the floor watching it; they get up once it is gone. Tiles were chosen by looking at frames (tools/scene_record.py), not by the numbers.
  // Beat 1, the bang: the party jumps and turns, Deedee is shocked, it hops up the hall.
  {sfx:'bonk'}, {sfx:'doorIn'}, {call:()=>{ storyPosesLoad('deedee'); const b=sceneActor('Boppy'); if(b) b.storyBack=true; }},   // storyBack: no mood, talk or reaction pose turns him (engine/emotions.js)
  {prop:'mudprints',kind:'mudprints',set:{map:'grands',x:8,y:11,t0:performance.now()}},   // three mud prints up the hall (8,11 to 8,13), they fade over 4 s (SPK.mudprints)
  // Beat 2, the charge: it stops at (8,12.2), clear of Rose, looks left and right while she screams, and 0.5 s into the scream it charges through the four of them.
  {all:[
    {seq:[
      {spawn:{name:'Big Mudling',monster:'mudling',mscale:CH1_MUD,at:[8,15],dir:'up',fade:0}},
      {pose:'Big Mudling',f:'mh_look',dir:'left'},
      {fadeActor:'Big Mudling',to:1,time:.12},
      {hopwalk:'Big Mudling',to:[[8,12.2]],snd:'splat'},
      {pose:'Big Mudling',f:'mh_look',dir:'right'}, {wait:.25}, {pose:'Big Mudling',f:'mh_look',dir:'left'}, {wait:.25}, {pose:'Big Mudling',f:'mh_look',dir:'right'}, {wait:.05},
      {all:[{cam:[7.4,8.7],time:.5},   // landscape shows only seven rows: the camera comes up so Deedee's head and the whole lane are in frame
        {hopwalk:'Big Mudling',to:[[8,10.7],[9.9,10.5],[9.2,10.2],[7.4,10.3],[6.8,10]],per:.2,reach:.75,arc:7,snd:'splat',hits:[
          {who:'rose',r:1.7,run:[{knock:'rose',to:[8,8.5],fly:.5,arc:26}]},
          {who:'grace',r:1.7,run:[{knock:'grace',to:[10.6,8.6],fly:.5,arc:24}]},
          {who:'tom',r:1.3,run:[{knock:'tom',to:[9.3,8.2],fly:.5,arc:26}]},
          {who:'Deedee',r:1.7,run:[{pose:'Deedee',f:'em_surprised',mid:'deedee',dir:'down'},
            {hop:'Deedee',from:()=>{ const q=position(sceneActor('Deedee')); return [q.x,q.y]; },to:[6.9,8],time:.4,arc:8,settle:true}]}   // shoved straight back from where it hit her, shocked, still on her feet (Tom 11-20)
        ]}]}]},
    {seq:[{face:'tom',dir:'down'},{face:'rose',dir:'down'},{face:'grace',dir:'down'},{face:'Deedee',dir:'down'},
          {pose:'Deedee',f:'em_surprised',mid:'deedee',dir:'down'}]},
    {seq:[{wait:.15},{hop:'rose',from:()=>[8,10],to:[8,10],time:.3,arc:12},{hop:'grace',from:()=>[10,10],to:[10,10],time:.3,arc:10}]},
    {seq:[{wait:.95},{talk:'Rose',lines:["AHHH! DEEDEE!"]}]},   // Rose screams as it arrives; the charge starts about half a second into it and does not wait for her voice clip
    {cam:[7.4,9.6],time:.6}
  ]},
  // Beat 3, the stand-off: it is on open floor beside the island, clear of the stool, and looks around (a small hop on each turn) while Deedee says her line.
  {face:'Deedee',dir:'left'}, {pose:'Deedee',f:'em_angry',mid:'deedee',dir:'left'},
  {all:[
    {talk:'Deedee',lines:["Excuse me! I just washed that floor."]},
    {seq:[{pose:'Big Mudling',f:'mh_look',dir:'right'}, {sfx:'look'}, {wait:.4},
          {hopwalk:'Big Mudling',to:[[6.8,10]],arc:3,min:.16,sq:.06}, {pose:'Big Mudling',f:'mh_look',dir:'left'}, {wait:.5},
          {hopwalk:'Big Mudling',to:[[6.8,10]],arc:3,min:.16,sq:.06}, {pose:'Big Mudling',f:'mh_look',dir:'right'}, {wait:.45},
          {hopwalk:'Big Mudling',to:[[6.8,10]],arc:3,min:.16,sq:.06}, {pose:'Big Mudling',f:'mh_look',dir:'left'}, {wait:.5}]}
  ]},
  // Beat 4, the lift: it hops up onto the island beside the pan (drawn in front of the painted counter, plateTop) and the pan leaves the counter on the frame it is overhead.
  {pose:'Big Mudling',f:'mh_reach',dir:'left'}, {wait:.2},
  {call:()=>{ const m=sceneActor('Big Mudling'); if(m) m.plateTop=true; }},
  {all:[{cam:[7.4,8.3],time:.5},   // the island is the top of the picture: the camera comes up so its head is not cut by the screen edge in landscape
        {hop:'Big Mudling',from:()=>[6.8,10],to:[4.7,7.5],time:.5,arc:16,lift:[0,20],settle:true}]},
  {pose:'Big Mudling',f:'mh_reach',dir:'left'}, {wait:.45},
  {pose:'Big Mudling',f:'mh_hold',dir:'right'}, {sfx:'pickup'}, {prop:'muffinpan',hide:true}, {flag:'muffins-gone'},   // the painted island loses its muffins too (engine/plate.js grandsEmpty)
  {prop:'crumbs',kind:'crumbs',set:{map:'grands',x:5.2,y:8.4}}, {wait:.6},   // a few crumbs where the muffins were
  // Beat 5, the escape: down onto open floor (still drawn in front of the island until it lands), then really running out through the door, in view, while the three on the
  // floor watch it go. They get up only after it is through the door; Deedee walks back to her spot beside Tom.
  {hop:'Big Mudling',from:()=>[4.7,7.5],to:[6.9,10],time:.5,arc:12,lift:[20,0],settle:true},
  {call:()=>{ const m=sceneActor('Big Mudling'); if(m) m.plateTop=false; }},
  {all:[
    {seq:[{pose:'Big Mudling',f:['mh_sneak_a','mh_sneak_b'],fps:8,dir:'right'},
          {hopwalk:'Big Mudling',to:[[7.6,11.2],[8,12.4],[8,13.8],[8,15.4]],per:.2,reach:.8,arc:6,snd:'splat'},
          {sfx:'doorOut'},{despawn:'Big Mudling'}, {wait:.3},
          {all:[
            {getup:'tom',to:[9,9],dir:'down'},
            {getup:'rose',to:[8,10],delay:.15,dir:'down'},
            {getup:'grace',to:[10,10],delay:.3,dir:'down'},
            {seq:[{pose:'Deedee'},{walk:'Deedee',to:[[7,9]],speed:.3},{face:'Deedee',dir:'down'}]}
          ]}]},
    {seq:[{wait:.3},{face:'Deedee',dir:'down'},{cam:[8,10.8],time:.9}]},
    {lookat:['tom','rose','grace'],at:'Big Mudling',time:3},
    {seq:[{wait:1.5},{talk:'Boppy',lines:["...so I say to him, \"Nice hat.\" He says, \"Thank you.\" And the hat is steaming."]}]}
  ]},
  {cam:null},
  {pose:'Deedee'},   // her shock ends when her pan line opens (cutpolish4)
  {talk:'Deedee',lines:["That thing took my good twelve-cup pan! I don't even put that pan in the DISHWASHER."]},
  {face:'tom',dir:'right'},
  {all:[{talk:'Boppy',lines:["...and I only caught him because the hat kept getting taller. Wait, where'd the muffins go?"]},
    {seq:[CH1_AT_WORDS('Wait,'),{call:()=>{ const b=sceneActor('Boppy'); if(b) b.storyBack=false; }},{face:'Boppy',dir:'left'}]}]},   // heist1: he turns around only now
  {talk:'Deedee',lines:["A ball of mud came through the door and took them. Pan and all."]},
  {talk:'Boppy',lines:["The mud gets a muffin and I don't?"]},
  {talk:'Deedee',lines:["Girls, sneakers. Tom, hold the door. Hubby, you stay right there."]},
  {talk:'Boppy',lines:["Tom, you heard her."]},
  {join:'deedee'},   // Deedee, Tom and the girls run out the back door; Boppy sits back down with his empty plate
  // Deedee steps out of her kitchen spot into line; the girls line up beside Tom (roofnpc2: they used to stack on one tile).
  {place:'deedee',at:[7,9],dir:'down'},
  {all:[{walk:'grace',to:routeTo('grace',9,10),speed:.22},{walk:'rose',to:routeTo('rose',11,10),speed:.22},{walk:'deedee',to:routeTo('deedee',12,10),speed:.22}]},
  {face:'tom',dir:'down'}, {face:'grace',dir:'left'}, {face:'rose',dir:'left'}, {face:'deedee',dir:'left'},
  {call:()=>{ intro.endTrail=[[12,10],[11,10],[10,10],[9,10],[8,10]]; }},
  {wait:1.2},
  {flag:'tombo:deedee1'},
  {if:()=>!B3_CH_ON(1),then:[{toast:'New Tombo: Wine and Gossip (Tom + Deedee).',time:3}],else:[{toast:'New Tombo skin: Wine and Gossip (Tom + Deedee). It shows when they fire a Full Super Tag Team.',time:3.4}]},
  {toast:'Goal: follow the thief into Grump Hollow, north of the Square.',time:4.5},
  {call:()=>queueToast('Goal: follow the muddy trail to Grump Hollow, north of the Square.',4.5)}   // pops up once (roofnpc2, Gemini audit: players stalled at the front gate)
];

// 4. The path into Grump Hollow: Rose asks the mud nicely. ONE fight, three Mudlings (the old three tutorial fights are gone; 'basics' teaches all of it).
const CH1_AFTER=(lost,lines)=>[
  {if:()=>lost(),then:[{heal:true},{talk:'Deedee',lines:['Up, up. Everybody up. Deedee will make it better.','There. Good as new. Try not to do that again.']}],else:[]},
  ...lines
];
SCENES.ch1Mudling=[
  {flag:'ch1-t1'},
  {walk:'tom',to:[[6,19]],speed:.25}, {face:'tom',dir:'up'},
  {place:'grace',at:[7,19],dir:'up'}, {place:'rose',at:[7,20],dir:'up'}, {place:'deedee',at:[6,20],dir:'up'},
  {place:'Mudling',at:[9,16],dir:'left'},
  {call:()=>{ const m=findMonster('mudling'); if(m) m.carry='muffins'; }},
  {spawn:{name:'Mudling B',monster:'mudling',carry:'muffins',at:[10,15],dir:'left'}},
  {spawn:{name:'Mudling C',monster:'mudling',carry:'muffins',at:[10,17],dir:'left'}},
  {talk:'Grace',lines:["Tata, look! There's the mud blob holding the muffins!"]},   // r-20261121-165412-a75h
  {talk:'Rose',lines:["Hello, mud! Can we please have Deedee's muffins back? Thank you!"]},
  {talk:'Mudling',lines:["No. Ours now."]},
  {talk:'Rose',lines:["But I said PLEASE!"]},
  {talk:'Deedee',lines:["Girls, behind me. You three have till I count to three. Then I'm getting the hose."]},
  {call:()=>{ for(const n of ['Mudling','Mudling B','Mudling C']) { const a=sceneActor(n); if(a) a.carry=null; } sfx.splat(); }}, {wait:.6},   // the Mudlings push all the muffins into their mouths at once
  {talk:'Deedee',lines:["Three."]},
  {despawn:'Mudling B'}, {despawn:'Mudling C'},
  {battle:'mudling',tut:'basics',count:3},
  ...CH1_AFTER(()=>flag('battle:mudling')!=='win',[
    {call:()=>{ sfx.splat(); }},   // the mud melts into the path
    {flag:'ch1-trail'},   // hollowtrail1: four wrappers lie from the gate up to the top left corner (stage 1 painting, HOLLOW_TRAIL)
    {talk:'Grace',lines:["3 wrappers, let's follow them!"]},
    {flag:'ch1-tuts'},
    {toast:'Goal: follow the muffin wrappers up to the top left corner. The Hollow’s monsters are awake now.',time:5}])
];

// 5. Boppy's fishing spot: the grey patch and the orange block with the dragonfly. Tom pulls and fails; Deedee lifts the bulb with a tissue.
const ch1Tug=id=>({hop:id,from:()=>{ const a=sceneActor(id); return [a.x,a.y]; },to:()=>{ const a=sceneActor(id); return [a.x,a.y]; },time:.28,arc:6});
SCENES.ch1Spot=[
  {flag:'ch1-spot'},
  {around:[17.2,11.2],size:[1.7,.9]},
  {talk:'Rose',lines:["The grass is Boppy color!"]},
  {talk:'Grace',lines:["It's grey, Rose. And it's just that one spot. And that orange cube has a dragonfly in it."]},
  {talk:'Rose',lines:["He's stuck! Tata, get him out!"]},
  {talk:'Tom',lines:["Yes. Right away. Everybody give the dragonfly some room."]},
  ch1Tug('tom'), {sfx:'bonk'}, ch1Tug('tom'), {sfx:'bonk'}, {wait:.3},
  {flag:'ch1-bulb'}, {call:()=>sfx.pickup()},   // Deedee bends down and picks something out of the grass with a tissue
  {talk:'Grace',lines:["Deedee, what's that?"]},
  {talk:'Deedee',lines:["A flashbulb. It's burnt. Somebody set it off right here. Look in the glass. Little purple-black sparkles, like crushed-up stars. They change color when you tip it."]},
  {talk:'Grace',lines:["It's a clue! I'm starting a new list. Burnt bulb. Grey grass. Orange cube with a dragonfly in it."]},
  {call:()=>{ sfx.splat(); sfx.thud(); }}, {wait:.8},   // a huge splash from across the pond; everyone turns
  {toast:'Goal: the splash came from across the pond. Follow it.',time:4.5}
];

// 6. The Big One. It already wears the pan. After the fight (ch1AfterBoss) it is still wearing it and sulking; Rose's BOO does the rest.
SCENES.ch1Pond=[
  {flag:'ch1-pond'}, {call:()=>storyWorld()},
  {hide:'The Big One'}, {cam:[16,9]},
  {call:()=>setFlag('ch1-crown')},   // the pan is on its head from the start
  {pose:'The Big One',foe:'attack3',dir:'left'}, {show:'The Big One'}, {call:()=>{ sfx.splat(); sfx.thud(); }}, {wait:.6},
  {talk:'Tom',lines:["GAH! Grace, I'm holding your hand. That's for me, not for you."]},
  {talk:'Grace',lines:["I know, Tata. You're squeezing. Is that the Big One? Boppy only said it was as big as the couch!"]},
  {talk:'Deedee',lines:["For once in his life he rounded down."]},
  {talk:'The Big One',lines:["GLUB. I was small at breakfast. Then a flash. Now I don't fit under my log."]},
  {talk:'Deedee',lines:["And that's my good twelve-cup pan on your head. It's never been in pond water in its life."]},
  {talk:'The Big One',lines:["It's my crown. A little muddy one brought it. I'm keeping it."]},
  {talk:'Tom',lines:["Mom, wait. Bosses hit in a pattern. Watch what he does twice, then go."]},
  {talk:'Deedee',lines:["I worked the night shift, Tom. I've walked up to worse. Mister, take off my pan."]},
  {pose:'The Big One',f:null},
  {battle:'bigone',tut:'bigone'},
  ...bigOneRetry(8)
];
// gem-bug01 (Gemini BUG-01): the Big One sits on open water, so the old "face it and press A" retry could never be reached after a loss. Losing now heals
// the party, Deedee says her line and the fight starts again at once; this repeats up to 8 losses in a row. If that is ever used up, the pond scene is
// re-armed (its flag cleared) so walking back into the hollow plays it again.
function bigOneRetry(left){
  const lost=()=>flag('battle:bigone')!=='win';
  if(left<=0) return [{if:lost,then:[{heal:true},{call:()=>setFlag('ch1-pond',false)},{toast:'Deedee healed everyone. Walk back toward the pond to try again.',time:5}],else:[]}];
  return [{if:lost,then:[
    {heal:true},
    {talk:'Deedee',lines:['Up, up. Everybody up. Deedee will make it better.','Tom, you stand in front of whoever it stares at. Cozy Rosie, make it laugh. Then we try again.']},
    {battle:'bigone'},
    ...bigOneRetry(left-1)],else:[]}];
}
// 6b. After the fight (won in the scene, or on a retry with A): the fish still wears the pan and sulks. BOO. It laughs, the pan comes off, the coin.
SCENES.ch1AfterBoss=[
  {flag:'ch1-tin'},
  {pose:'The Big One',foe:'attack3',dir:'left'},   // sulking in the shallows, still wearing the pan
  {walk:'rose',to:routeTo('rose',16,10),speed:.2}, {face:'rose',dir:'up'},   // Rose tiptoes through the reeds behind it
  {talk:'Rose',lines:["BOO!"]},
  {call:()=>{ setFlag('ch1-crown',false); sfx.splat(); sfx.thud(); }},   // the fish jumps and the pan flies off its head
  {prop:'muffinpan',kind:'muffinpan',set:{map:'hollow',x:16.5,y:7.5,empty:true,z:0}},
  {propTo:'muffinpan',field:'x',to:14.5,time:.7,zField:'z',arc:1.6}, {sfx:'bonk'},
  {talk:'The Big One',lines:["HA! HA! You got me! No one ever surprised me like that before!"]},
  {talk:'Tom',lines:["Rose can surprise anybody."]},
  {propTo:'muffinpan',field:'y',to:11.5,time:1.2}, {sfx:'splat'},   // the fish pushes the pan across the water with its nose
  {call:()=>sfx.pickup()},
  {talk:'The Big One',lines:["Take this coin. The sneaky one can have it. It's the only thing I've got."]},
  {ch1Reveal:'coin'},
  {if:()=>!bag.includes('dragonflycoin'),then:[{give:'dragonflycoin'}],else:[]},
  {talk:'Rose',lines:["Thank you, fish! Wait, there's a bug on this money!"]},
  {talk:'The Big One',lines:["The man in the folding chair. Will he be back?"]},
  {talk:'Grace',lines:["That's Boppy. He's here every single day."]},
  {talk:'The Big One',lines:["Good. He was in the middle of a story. The one about the race."]},
  {talk:'Deedee',lines:["He's been in the middle of that one for fifty-one years."]},
  {call:()=>sfx.splat()}, {hide:'The Big One'},   // the fish sinks
  {prop:'muffinpan',hide:true}, {call:()=>sfx.pickup()},   // Deedee picks up the pan. It is empty.
  {pose:'The Big One',f:null},
  {toast:'Goal: '+CH1_TIN_LINE,time:4.5}
];

// 7. Home. Boppy is proved right about the fish and still wants his muffin.
SCENES.ch1End=()=>[
  {flag:'ch1-home'},
  {place:'Boppy',at:[13,10],dir:'up'},
  {walk:'tom',to:[[8,10]],speed:.25}, {face:'tom',dir:'up'},
  {place:'grace',at:[9,11],dir:'up'}, {place:'rose',at:[7,11],dir:'up'}, {place:'deedee',at:[7,9],dir:'down'},
  {call:()=>sfx.pickup()},   // Deedee tucks the flashbulb, still in its tissue, into the back of the kitchen drawer
  {talk:'Rose',lines:["Boppy! Your fish is REAL! He's CAR size and he gave me money!"]},
  {talk:'Boppy',lines:["Now that's real gold. Same as these. Look."]},
  {interstitial:{ch1Reveal:'grin'}},   // he grins and taps a back tooth
  {talk:'Rose',lines:["You've got money in your TEETH!"]},
  {talk:'Boppy',lines:["Safest place there is. Gold is for keeping, Cozy Rosie. You put that where nobody's going to look."]},
  {talk:'Rose',lines:["Under Lamby! Nobody looks under Lamby!"]},
  {talk:'Boppy',lines:["Good girl. Now. Who's got my muffin?"]},
  {talk:'Grace',lines:["The fish ate them, Boppy."]},
  {talk:'Boppy',lines:["The fish ate them ALL?"]},
  {talk:'Deedee',lines:["Give me an hour and we'll have twelve more."]},   // Deedee sets the empty pan on the counter and takes the flour down
  {talk:'Tom',lines:["Alright, time for me to head back to LA. Let's head to Sal's!"]},
  {toast:"Goal: it's Sunday. Head out the front door. Cab 7 is waiting at the Square.",time:5}
];

// 8a. Rivituso Row, the front door: Grace's job and her second best pencil; Rose waves him to the cab.
SCENES.ch1Job=[
  {flag:'ch1-job'},
  {talk:'Grace',lines:["Tata, you have a job. If you see anything grey in California, or an orange cube, you write it down and text me."]},
  {talk:'Tom',lines:["On it. Um, can I borrow a pencil?"]},
  {talk:'Grace',lines:["Okay, that's my second best one. Don't lose it."]},   // she thinks, then takes a pencil from behind her ear
  {call:()=>sfx.pickup()},
  {talk:'Rose',lines:["One more ride, Tata! To the cab!"]},
  {toast:'Goal: Cab 7, at the Square. Talk to Sal.',time:4}
];
// 8b. The Square: one lap with Rose on his shoulders, a fade for the second, the cab, TNB's text on the seat (Tom does not read it).
SCENES.ch1Sunday=[
  {flag:'ch1-sunday'},
  {talk:'Sal',lines:["Los Angeles? You got it."]},
  {sfx:'doorOut'}, {wait:.6},
  {fade:'out',time:.8},   // Cab 7 pulls away
  {call:()=>sfx.ding()}, {interstitial:{ch1Reveal:'phone',keep:true}},   // cutpolish4b: the phone lights up on the cab seat; fix-ch1flight: it stays up while TNB's text is read
  {talk:'TNB',lines:["hey babe. safe flight. the smog over 2nd ave turned purple this morning. it'll probably blow over."]},
  {ch1RevealEnd:true},
  {card:1,done:true,time:3.4}, {flag:'ch1-done'},   // fix-ch1flight-3: no fade in here; the screen stays black until the flight starts (the cab interior flashed)
  {trip:'west',quiet:true}   // TNB's text goes straight into the airport run (report r-20261120-184534-ict4); the chapter 2 save comes on landing
];

// ======================================================================================================
// CHAPTER 2: Smog on 2nd Avenue, built to the locked script claude/story-ch02-draft4.md (ch2build). Tom flies to LA alone; TNB and Nara join.
// Flags, in story order: ch2-sal (Sal's brakes line), ch2-goal, ch2-tnb (scene 1, TNB joins), ch2-nara (scene 2, Nara joins, met-nara,
// tombo:nara1, ch2-smog), tombo:tnb1, ch2-lawn (scene 3, the Smoglet fight), ch2-odette, ch2-carmen, ch2-source (scene 4, the trail opens),
// ch2-t1, ch2-tuts (scene 5), ch2-lemon + ch2-bulb (scene 6), ch2-boss (scene 7), battle:bigshake ('win'), ch2-clear (scene 8), ch2-done (scene 9).
// ======================================================================================================
const CH2={mode:'full',chapter:2};
const ch2Tap=id=>({hop:id,from:()=>{ const a=sceneActor(id); return [a.x,a.y]; },to:()=>{ const a=sceneActor(id); return [a.x,a.y]; },time:.22,arc:4});
const CH2_LOST=(f,name)=>({if:()=>flag('battle:'+f)!=='win',then:[{heal:true},{toast:'Face '+name+' and press A to try again. Everyone is healed.',time:5}],else:[]});

// Landing downtown. The script has no landing line; only the goal toast.
SCENES.ch2Arrive=[
  {flag:'ch2-goal'},
  {zoom:2,time:.01},   // the camera is already pushed in on Tom from the landing (travel.js arriveLA)
  {talk:'Tom',lines:["And there's the purple. TNB texted about it in the cab. It looks even better than it sounded."]},
  {zoom:1,time:.8},
  {toast:"Goal: TNB's Loft (LOFTS), Spring Street, bottom middle of Downtown.",time:4.5}
];
// Scene 1. TNB's loft: Tom insists TNB go first, then can't hold his news in. TNB joins.
SCENES.ch2Loft=[
  {flag:'ch2-tnb'},
  {place:'TNB',at:[8,9],dir:'down'},
  {walk:'tom',to:routeTo('tom',8,10),speed:.22}, {face:'tom',dir:'up'},
  {talk:'TNB',lines:["Hey, babe. You've got your news face on."]},
  {talk:'Tom',lines:["Babe! Hi! I missed you. I made a list of everything I need to tell you. It's three things, and number three is a fish."]},
  {talk:'TNB',lines:["Start with three."]},
  {talk:'Tom',lines:["I can't skip ahead. Number one is a ball of mud that ran into my mother's kitchen and stole her muffin pan, with the muffins in it."]},
  {talk:'TNB',lines:["Huh. Are the muffins okay?"]},
  {talk:'Tom',lines:["Number two is the muffins. They're gone. Number three is the fish. He was the size of a cab, wearing the pan on his head like a crown."]},
  {talk:'TNB',lines:["Okay. Look at the sky, babe. It's been purple since this morning."]},
  {talk:'Tom',lines:["That's not on my list. Okay. Number four, the sky."]},
  {talk:'TNB',lines:["Same color as my soda. I checked."]},
  {walk:'tom',to:routeTo('tom',8,10),speed:.2}, {face:'tom',dir:'up'},   // Tom goes to the window
  {talk:'TNB',lines:["It's coming off the hills. I figure we walk up and poke it."]},
  {talk:'Tom',lines:["Poke it. Yes. But maybe just gently."]},
  {join:'tnb'},
  {wait:1.2},
  {toast:'Goal: home to 2nd Ave in Jefferson Park, south of Downtown. Tom’s house is 3468.',time:4.5}
];
// Scene 2. Tom's porch: Nara jumps on Tom, the work stick, the smog rolls down 2nd Avenue. Nara joins.
SCENES.ch2Porch=[
  {flag:'ch2-nara'},
  {call:()=>{ NARA_NPC.visitedOnce=true; NARA_NPC.path=[]; NARA_NPC.move=null; NARA_NPC.idle=1e9; }},
  {walk:'tom',to:()=>sceneRoute('tom',Math.round(NARA_NPC.x),Math.round(NARA_NPC.y)+1),speed:.22}, {face:'tom',dir:'up'},
  {face:'nara',dir:'down'},
  {call:()=>{ sfx.bark(); sfx.bark(.16); }},
  {hop:'nara',from:()=>[NARA_NPC.x,NARA_NPC.y],to:()=>[NARA_NPC.x,NARA_NPC.y],time:.5,arc:10},   // paws on his chest, up he goes
  {call:()=>{ snd.oof&&snd.oof(0); sfx.giggle&&sfx.giggle(); }}, {hearts:'tom'}, {wait:.5},
  {talk:'Tom',lines:["Nara, no jumping. Hello. Yes. Hello. That's my whole face. Thank you."]},
  {call:()=>{ sfx.pickup(); }}, {wait:.4},   // Tom picks a long stick off the lawn
  {call:()=>{ sfx.whoosh(); }}, {hearts:'nara'},   // Nara drops flat, tail going
  {talk:'Tom',lines:["No. This isn't that kind of stick. This is a work stick."]},
  {talk:'TNB',lines:["She thinks you're sticking around."]},
  {call:()=>{ setFlag('ch2-smog'); storyWorld(); sfx.growl?sfx.growl():sfx.bark(); sfx.whoosh(); }}, {wait:1},   // Nara goes stiff and growls; purple smog rolls down 2nd Avenue
  {talk:'TNB',lines:["Huh. Now it's between us and the bread."]},
  {talk:'Tom',lines:["Okay. Work stick. This is what you're for."]},
  {join:'nara'},
  {call:()=>{ grantItem('naraball'); if(typeof heartTrace==='function') { heartTrace('nara-meet'); setFlag('met-nara'); } }},
  {flag:'tombo:nara1'},
  {if:()=>!B3_CH_ON(2),then:[{toast:'New Tombo: Sit. Paw. Treat. (Tom + Nara). In battle, it is inside ▲ ATTACK.',time:3.6}],else:[{toast:'New Tombo skin: Sit. Paw. Treat. (Tom + Nara). It shows when they fire a Full Super Tag Team.',time:3.6}]},
  {toast:'Goal: the smog is coming down 2nd Ave. Walk toward Mr. Washington’s porch.',time:4.5}
];
// Scene 3. 2nd Avenue: Mr. Washington is stuck on one greeting; two Smoglets; one fight.
SCENES.ch2Smog=[
  {flag:'ch2-smog'}, {call:()=>{ storyWorld(); sfx.whoosh(); }},
  {wait:.6},
  {place:'Mr. Washington',at:[10,18],dir:'left'},
  {walk:'tom',to:routeTo('tom',8,18),speed:.22}, {face:'tom',dir:'right'},
  {place:'tnb',at:[7,18],dir:'right'}, {place:'nara',at:[8,19],dir:'up'},
  {talk:'Mr. Washington',lines:["Morning, Tom! Back from your folks? How's your mama?"]},
  {talk:'Tom',lines:["Morning, Mr. Washington. She's well, thank you."]},
  {talk:'Mr. Washington',lines:["Morning, Tom! Back from your folks? How's your mama?"]},
  {talk:'Tom',lines:["Still well! Thank you."]},
  {talk:'Mr. Washington',lines:["Morning, Tom! Back from your folks? How's your mama?"]},
  {talk:'Tom',lines:["She's... consistently well."]},
  {spawn:{name:'Smoglet',monster:'smoglet',at:[14,18],dir:'left'}},
  {spawn:{name:'Smoglet B',monster:'smoglet',at:[14,20],dir:'left'}},
  // The first Smoglet drifts onto the porch; Mr. Washington drifts back up his walk (report r-20261114-161716-9078).
  {all:[{walk:'Mr. Washington',to:[[11,18],[11,17],[11,16]],speed:.2},{walk:'Smoglet',to:[[13,18],[12,18],[11,18],[10,18]],speed:.4}]},
  {face:'Mr. Washington',dir:'down'},
  {call:()=>{ sfx.whoosh(); sfx.splat&&sfx.splat(); }},
  {talk:'Smoglet',lines:["Ahem. You're in my way."]},
  {talk:'Tom',lines:["Okay. So. You coughed on Mr. Washington's porch. He sweeps that porch every MORNING."]},
  {walk:'Smoglet B',to:[[13,20],[12,20],[12,19]],speed:.36},   // a second cloud floats up beside the first
  {talk:'Smoglet',lines:["Ahem. There's two of us."]},
  {talk:'Tom',lines:["We can do this! I've done this one time."]},
  {flag:'tombo:tnb1'},
  {if:()=>!B3_CH_ON(2),then:[{toast:'New Tombo: Popcorn Jump (Tom + TNB).',time:2.6}],else:[{toast:'New Tombo skin: Popcorn Jump (Tom + TNB). It shows when they fire a Full Super Tag Team.',time:3.2}]},
  {battle:()=>findMonster('smoglet'),tut:'ch2lawn',count:2},
  {despawn:'Smoglet'}, {despawn:'Smoglet B'},
  {if:()=>flag('battle:smoglet')!=='win',then:[{heal:true},{toast:'Everyone is healed. Try again: walk back toward Mr. Washington’s porch.',time:5}],else:[]},
  {flag:'ch2-lawn'},
  {toast:'Goal: the smoke on Jefferson Boulevard, at the top of the park (CREOLE and PUPUSAS).',time:5}
];
// Scene 4. The boulevard: Doña Carmen's griddle is smoking. One outdoor scene at the two storefronts; the trail opens at the end.
SCENES.ch2Odette=[
  {flag:'ch2-odette'}, {flag:'ch2-carmen'},
  // The party stands on the street, not in a front yard (report r-20261121-174119-0522).
  {place:'tom',at:[13,8],dir:'up'}, {place:'tnb',at:[14,8],dir:'up'}, {place:'nara',at:[14,9],dir:'up'},
  {spawn:{name:'Miss Odette',look:'odette',at:[5,7],dir:'right'}},
  {spawn:{name:'Doña Carmen',look:'carmen',at:[11,7],dir:'left'}},
  {call:()=>{ sfx.sizzle?sfx.sizzle():sfx.whoosh(); }},
  {talk:'Miss Odette',lines:["This gumbo is perfect. Doesn't need a thing."]},
  {talk:'TNB',lines:["She's never said that. Last week she sent a bowl back to herself."]},
  {talk:'Doña Carmen',lines:["Everything's fine. Everything's fine."]},
  {call:()=>{ sfx.sizzle?sfx.sizzle():sfx.whoosh(); }},
  {walk:'tom',to:routeTo('tom',10,8),speed:.24}, {face:'tom',dir:'up'},   // Tom steps up to the griddle and flips the pupusas
  {call:()=>{ sfx.sizzle?sfx.sizzle():sfx.whoosh(); }}, ch2Tap('tom'), {wait:.8},
  {talk:'Doña Carmen',lines:["Perfect. You cook so well, Tom."]},
  {talk:'Tom',lines:["Did you hear that? She said I cook WELL."]},
  {talk:'TNB',lines:["She's in the smog, babe."]},
  {talk:'Tom',lines:["I know. I'm keeping it."]},
  {call:()=>{ sfx.whoosh(); }}, {hearts:'tom'}, {wait:.8},   // more smog pours down; the Observatory pipes puff purple
  {talk:'Tom',lines:["Oh, Observatory. Not you."]},
  {flag:'ch2-source'},
  {despawn:'Miss Odette'}, {despawn:'Doña Carmen'},
  {toast:'Goal: Griffith Park, north through Downtown. The trail is open now.',time:5}
];
// Scene 5. The trail: a parking ticket from a monster, then a coyote who only looks at Nara.
SCENES.ch2Flurry=[
  {flag:'ch2-t1'},
  // The party steps up into the clearing first so the DOWNTOWN arch does not cover them (report r-20261121-174358-pwub).
  {if:()=>player.y>14,then:[{walk:'tom',to:routeTo('tom',12,13),speed:.24},{wait:.5}],else:[]},
  {place:'Ticket Flurry',at:()=>[player.x-5,player.y]},
  {walk:'Ticket Flurry',to:()=>[[player.x-4,player.y],[player.x-3,player.y],[player.x-2,player.y]],speed:.25},
  {talk:'Ticket Flurry',lines:["No parking Saturdays. Noon to two. You parked."]},
  {talk:'Tom',lines:["I was in New York on Saturday. I still have my boarding pass."]},
  {talk:'Ticket Flurry',lines:["Denied."]},
  {battle:'tickets',tut:'ch2flurry'},
  CH2_LOST('tickets','the Ticket Flurry')
];
SCENES.ch2Coyote=[
  {flag:'ch2-tuts',value:'pending'},
  {place:'Canyon Coyote',at:()=>[player.x-5,player.y]},
  {walk:'Canyon Coyote',to:()=>[[player.x-4,player.y],[player.x-3,player.y],[player.x-2,player.y]],speed:.3},
  {talk:'Canyon Coyote',lines:["Dog. Run with us. We never sit."]},
  {call:()=>{ sfx.bark(); }}, {hearts:'nara'},   // Nara plants herself in front of Tom and barks once, very loudly
  {talk:'TNB',lines:["Easy. She's spoken for. You want the rest of my soda?"]},
  {call:()=>{ sfx.growl?sfx.growl():sfx.bark(); }}, {wait:.4},
  {battle:'coyote',tut:'ch2coyote'},
  CH2_LOST('coyote','the Canyon Coyote'),
  {flag:'ch2-tuts'},
  {heal:true},
  {toast:'Goal: the grey lemon tree, up the trail near the Observatory. The park’s monsters are awake now.',time:5}
];
// Scene 6. The grey lemon tree: the cloud made sense, the block does not. Tom texts Grace.
SCENES.ch2Lemon=[
  {flag:'ch2-lemon'},
  {around:[3.6,7.9],size:[2.2,1.1]},   // the tree stands at art px (225,455), its dirt circle at tile 3 to 4, row 8
  {talk:'Tom',lines:["That's the block. From the pond. The dragonfly was in one just like it."]},
  {talk:'TNB',lines:["You didn't mention a dragonfly."]},
  {talk:'Tom',lines:["The fish took up a lot of the story."]},
  ch2Tap('tom'), {sfx:'bonk'}, {wait:.4},   // Tom taps the block with the stick, very lightly
  ch2Tap('tnb'), {sfx:'bonk'}, {wait:.2}, ch2Tap('tnb'), {sfx:'bonk'}, {wait:.3},   // TNB knocks on it with his knuckles
  {talk:'TNB',lines:["It's not glass. It's not resin. I don't like it."]},
  {call:()=>{ sfx.bark&&sfx.bark(); }}, {hearts:'nara'}, {call:()=>sfx.pickup()}, {wait:.5},   // Nara drops a burnt flashbulb on Tom's shoe and backs up
  {call:()=>sfx.ding&&sfx.ding()},
  {talk:'Narrator',lines:['Tom pulls out his phone and calls Grace on Long Island. She picks up on the first ring.']},   // fix-ch2play (r-20261121-180035-bjdf, 180050-39xy): it was not clear this is a phone call
  {talk:'Tom',lines:["Grace, reporting in. There's a lemon stuck in an orange block, and Nara found a burnt flashbulb right next to it. I wrote it down."]},
  {call:()=>sfx.ding&&sfx.ding()},
  {talk:'Grace',lines:["Tata, don't touch it! Send me a picture of both. And don't let Nara lick it."]},
  {call:()=>{ sfx.squeak&&sfx.squeak(); }}, {wait:.3},   // camera click
  {call:()=>{ sfx.pickup(); setFlag('ch2-bulb'); }},   // Tom pockets the bulb (chapter 3 needs it); no line
  {call:()=>{ sfx.thud(); }}, {wait:.5}, {call:()=>{ sfx.thud(); }},
  {toast:'Goal: the Observatory, just up the trail. The ground is humming.',time:4.5}
];
// Scene 7. The Big Shake stands up. Boss fight.
SCENES.ch2Boss=[
  {flag:'ch2-boss'}, {call:()=>storyWorld()},
  {hide:'The Big Shake'},
  {call:()=>{ sfx.thud(); }},
  {call:()=>{ sfx.thud(); sfx.whoosh(); }},
  {show:'The Big Shake'}, {face:'The Big Shake',dir:'right'},
  {call:()=>{ snd.gasp&&snd.gasp(); }},
  {hop:'nara',from:()=>{ const a=sceneActor('nara'); return [a.x,a.y]; },to:()=>[player.x,player.y+1],time:.35,arc:10},   // Tom picks up Nara without deciding to
  {hearts:'nara'},
  {talk:'Tom',lines:["GAH! I've got you, Nara. We're fine. We're both fine."]},
  {talk:'The Big Shake',lines:["RUMBLE. A flash woke me up. Now everybody runs."]},
  {battle:'bigshake',tut:'bigshake'},
  CH2_LOST('bigshake','The Big Shake')
];
// Scene 8. After the fight (won in the scene, or on a retry with A): the sneeze, the coin, the blue sky, the tree stays grey.
SCENES.ch2AfterBoss=[
  {flag:'ch2-clear'},
  {call:()=>{ sfx.whoosh(); sfx.levelChime&&sfx.levelChime(); }},
  {call:()=>{ const f=sceneActor('tom'),b=sceneActor('The Big Shake'); if(!f||!b) return; const p=position(f),q=position(b),dx=q.x-p.x,dy=q.y-p.y; f.facing=Math.abs(dx)>Math.abs(dy)?(dx<0?'left':'right'):(dy<0?'up':'down'); f.stageFaced=true; }},   // fix-ch2play (r-20261121-180230-crne): Tom and TNB face Mr. Shake
  {call:()=>{ const f=sceneActor('tnb'),b=sceneActor('The Big Shake'); if(!f||!b) return; const p=position(f),q=position(b),dx=q.x-p.x,dy=q.y-p.y; f.facing=Math.abs(dx)>Math.abs(dy)?(dx<0?'left':'right'):(dy<0?'up':'down'); f.stageFaced=true; }},
  {talk:'TNB',lines:["I don't run. I've been sleeping on you every Sunday. Sorry. I thought you were a hill."]},
  {talk:'The Big Shake',lines:["RUMBLE. That was you? You snore."]},
  {talk:'TNB',lines:['You should hear Tom.']},   // report r-20261121-180326-tsde (Tom: "he should say you should hear tom"); a new line, read by speech synthesis until recorded
  {call:()=>{ if(typeof bossFrame==='function') bossFrame('bigshake','touched'); }},   // w82d: eyes wide, mouth open for the build-up
  {talk:'The Big Shake',lines:["My pipe itches. Hold on. Hh... HHH..."]},
  {call:()=>{ sfx.whoosh(); sfx.thud(); }}, {endfx:'sneeze',on:'The Big Shake'}, {wait:.25},
  {call:()=>{ sfx.thud(); if(typeof bossFrame==='function') bossFrame('bigshake','calm'); }}, {endfx:'dust',on:'The Big Shake'},
  {call:()=>{ sfx.pickup(); }},
  {hop:'nara',from:()=>{ const a=sceneActor('nara'); return [a.x,a.y]; },to:()=>{ const a=sceneActor('nara'); return [a.x,a.y]; },time:.5,arc:12},   // Nara catches the coin in the air
  {hop:'nara',from:()=>{ const a=sceneActor('nara'); return [a.x,a.y]; },to:()=>{ const a=sceneActor('nara'); return [a.x,a.y]; },time:.4,arc:5},   // her one full circle (hops; no walk frames yet)
  {hearts:'nara'}, {wait:.4},
  {call:()=>{ sfx.pickup(); }}, {wait:.4},   // Nara drops the coin in his hand
  {ch2Reveal:'coin'},
  {if:()=>!bag.includes('lemoncoin'),then:[{give:'lemoncoin'}],else:[]},
  {talk:'Tom',lines:["Gold. And there's a lemon stamped on it."]},
  {finale:'bigshake'},   // the hill sits back down, the smog thins, the sky turns blue
  {toast:'Goal: back to 2nd Ave in Jefferson Park. Bread.',time:4.5}
];
// Scene 9. 2nd Avenue again: everyone is back to normal, Doña Carmen takes the compliment back, and there is finally bread.
SCENES.ch2End=[
  {flag:'ch2-done',value:'pending'},
  {place:'Mr. Washington',at:[12,18],dir:'right'},
  // c-reports-13 (r-20261121-180541-ojxd, Tom: "the cut scene took too long to start"; answer: start the moment the party arrives): the party is placed beside Mr. Washington at once, no 17 tile walk first.
  {place:'tom',at:[14,18],dir:'left'},
  {if:()=>{ const a=sceneActor('tnb'); return !!(a&&!a.hidden); },then:[{place:'tnb',at:[16,17],dir:'left'}]},
  {if:()=>{ const a=sceneActor('nara'); return !!(a&&!a.hidden); },then:[{place:'nara',at:[16,19],dir:'left'}]},
  {face:'tom',dir:'left'},
  {talk:'Mr. Washington',lines:["Morning, Tom! Back from your folks? How's your mama?"]},
  {talk:'Tom',lines:["She's well, Mr. Washington."]},
  {talk:'Mr. Washington',lines:["Glad to hear it. Tell her I said hello."]},
  {trace:'washington'},
  {spawn:{name:'Miss Odette',look:'odette',at:[8,19],dir:'right'}},
  {spawn:{name:'Doña Carmen',look:'carmen',at:[8,17],dir:'right'}},
  {all:[{walk:'Miss Odette',to:routeTo('Miss Odette',13,19),speed:.3},{walk:'Doña Carmen',to:routeTo('Doña Carmen',13,17),speed:.3}]},
  {talk:'Doña Carmen',lines:["Tom! Who turned my pupusas? They're all wrong."]},
  {talk:'Tom',lines:["You said I cook well."]},
  {talk:'Doña Carmen',lines:["I never said that."]},
  {talk:'Miss Odette',lines:["Both of you, back to my restaurant. This gumbo needs salt and you two need lunch."]},
  {call:()=>{ sfx.pickup(); }}, {hearts:'nara'}, {wait:.8},   // a piece of bread is gone from Tom's plate; Nara sits very straight beside it
  {despawn:'Miss Odette'}, {despawn:'Doña Carmen'},
  {hearts:'tom'}, {call:()=>sfx.levelChime()},
  {fade:'out',time:.8}, {card:2,done:true,time:3.4}, {flag:'ch2-done'}, {fade:'in',time:.8},
  {save:true},
  {toast:'Chapter 2 complete! When you\'re ready, Sol at Angel City Cab Co. (downtown) flies you home for chapter 3.',time:6}
];

// When each scene starts (engine/story.js storyTriggers). Every scene sets the flag that stops its own trigger.
const CH1={mode:'full',chapter:1};
const TRIGGERS=[
  {id:'ch1-goal',map:'town',when:{...CH1,flag:'opening-done',notFlag:'ch1-goal'},scene:'ch1Goal'},
  {id:'ch1-amy',map:'row',when:{...CH1,flag:'ch1-goal',notFlag:'ch1-amy'},scene:'ch1Amy'},
  {id:'ch1-ellie',map:'row',at:[4,15,9,19],when:{...CH1,flag:'ch1-amy',notFlag:['ch1-ellie','ch1-theft']},scene:'ch1Ellie'},
  {id:'ch1-theft',map:'grands',when:{...CH1,notFlag:'ch1-theft'},scene:'ch1Theft'},
  {id:'ch1-t1',map:'hollow',at:[4,17,8,21],when:{...CH1,flag:'ch1-theft',notFlag:'ch1-t1'},scene:'ch1Mudling'},
  {id:'ch1-fol-toad',map:'hollow',when:{...CH1,flag:'ch1-beat:toad',notFlag:['ch1-fol-toad','ch1-spot']},scene:'ch1FolToad'},
  {id:'ch1-fol-log',map:'hollow',when:{...CH1,flag:'ch1-beat:log',notFlag:['ch1-fol-log','ch1-spot']},scene:'ch1FolLog'},
  {id:'ch1-spot',map:'hollow',at:[14,1,22,20],when:{...CH1,flag:'ch1-tuts',notFlag:'ch1-spot',test:S=>!S.flags['ch1-trail']||!!S.flags['ch1-beat:log']},scene:'ch1Spot'},
  {id:'ch1-pond',map:'hollow',at:[14,1,22,20],when:{...CH1,flag:'ch1-spot',notFlag:'ch1-pond'},scene:'ch1Pond'},
  {id:'ch1-after',map:'hollow',when:{...CH1,flag:{'battle:bigone':'win'},notFlag:'ch1-tin'},scene:'ch1AfterBoss'},
  {id:'ch1-end',map:'grands',when:{...CH1,flag:'ch1-tin',notFlag:'ch1-home'},scene:'ch1End'},
  {id:'ch1-job',map:'row',when:{...CH1,flag:'ch1-home',notFlag:'ch1-job'},scene:'ch1Job'},
  {id:'ch2-arrive',map:'blvd',when:{...CH2,notFlag:'ch2-goal'},scene:'ch2Arrive'},
  {id:'ch2-loft',map:'lofts',when:{...CH2,notFlag:'ch2-tnb'},scene:'ch2Loft'},
  {id:'ch2-porch',map:'jpark',at:[2,14,11,21],when:{...CH2,flag:'ch2-tnb',notFlag:'ch2-nara'},scene:'ch2Porch'},
  {id:'ch2-smog',map:'jpark',when:{...CH2,flag:'ch2-nara',notFlag:'ch2-lawn'},scene:'ch2Smog'},
  {id:'ch2-odette',map:'jpark',at:[1,6,13,10],when:{...CH2,flag:'ch2-lawn',notFlag:'ch2-source'},scene:'ch2Odette'},
  {id:'ch2-t1',map:'griffith',at:[1,1,22,19],when:{...CH2,flag:'ch2-source',notFlag:'ch2-t1'},scene:'ch2Flurry'},
  {id:'ch2-t2',map:'griffith',at:[1,1,22,12],when:{...CH2,flag:'ch2-t1',notFlag:'ch2-tuts'},scene:'ch2Coyote'},
  {id:'ch2-lemon',map:'griffith',at:[1,1,14,12],when:{...CH2,flag:'ch2-tuts',notFlag:'ch2-lemon'},scene:'ch2Lemon'},
  {id:'ch2-boss',map:'griffith',at:[1,1,8,7],when:{...CH2,flag:'ch2-lemon',notFlag:'ch2-boss'},scene:'ch2Boss'},
  {id:'ch2-after',map:'griffith',when:{...CH2,flag:{'battle:bigshake':'win'},notFlag:'ch2-clear'},scene:'ch2AfterBoss'},
  {id:'ch2-end',map:'jpark',when:{...CH2,flag:'ch2-clear',notFlag:'ch2-done'},scene:'ch2End'}
];

// Map rules for the story. Chapter 1: The Big One stays under the pond until the thief brings it the tin.
const STORY_WORLD=[
  ()=>{
    const b=findMonster('bigone'); if(!b) return;
    const under=STORY.chapter===1&&!flag('ch1-pond');
    if(under&&!b.sunk&&!b.fin) { b.sunk={x:b.x,y:b.y}; b.home={x:b.x,y:b.y}; b.x=15; b.y=7; b.move=null; b.hidden=true; }   // home stays the shore spot: a defeated Big One returns to `home`, and (15,7) is open water
    else if(!under&&b.sunk) { b.x=b.sunk.x; b.y=b.sunk.y; b.home={x:b.sunk.x,y:b.sunk.y}; b.sunk=null; b.hidden=false; }
    // Once beaten he stays on the shore with the frown frame (the painted stance frame is the shocked one; scenes clear and reset scenePose).
    if(!under&&flag('battle:bigone')==='win'&&!b.settled&&!(b.scenePose&&b.scenePose.f)) b.scenePose={foe:'attack3',dir:'left'};
  },
  // Chapter 1: Boppy stays at the dining table (13,10) all chapter; before the Theft scene he is already there, his back to the door, so the player never sees him move
  // when the scene starts. (Tom, 2026-11-14, report r-20261114-150730-vqel and r-20261114-100519-wlbn: he was by the front door, then sped to the back.)
  ()=>{
    if(currentMap.id!=='grands') return;
    const b=currentMap.npcs.find(n=>n.name==='Boppy'); if(!b) return;
    const pre=STORY.chapter===1;   // all of chapter 1 (roofnpc2, Gemini audit 2026-11-18: after the theft he wandered across the dining chairs; he sits back down with his plate)
    if(pre&&!b.theftPre) { b.theftPre=true; b.x=13; b.y=10; b.facing='up'; b.path=[]; b.move=null; b.idle=1e9; }
    else if(!pre&&b.theftPre) { b.theftPre=false; b.idle=0; }
  },
  // Chapter 2: the Big Shake stays under the hill until the party reaches the Observatory.
  ()=>{
    const b=findMonster('bigshake'); if(!b) return;
    const under=STORY.chapter===2&&!flag('ch2-boss');
    if(under&&!b.sunk&&!b.fin) { b.sunk={x:b.x,y:b.y}; b.home={x:b.x,y:b.y}; b.x=0; b.y=0; b.move=null; b.hidden=true; }
    else if(!under&&b.sunk) { b.x=b.sunk.x; b.y=b.sunk.y; b.home={x:b.sunk.x,y:b.sunk.y}; b.sunk=null; b.hidden=false; }
  },
  // Chapter 2: Nara waits on Tom's porch (only once TNB is with Tom); the smog puts neighbors in a trance.
  ()=>{
    if(typeof NARA_NPC==='undefined') return;
    const J=worlds.jpark,has=J.npcs.includes(NARA_NPC);
    if(STORY.chapter===2&&!flag('ch2-tnb')&&!inParty(nara)) { if(has) J.npcs.splice(J.npcs.indexOf(NARA_NPC),1); }
    else if(!has&&!inParty(nara)) J.npcs.push(NARA_NPC);
    // report r-20261114-161002-ak0n (Tom: Nara "only happens when entering the house and exiting. She used to stop him before he enters"):
    // a chapter jump or a replay in the same session left NARA_NPC.visitedOnce from the last run, so her porch meeting never started.
    if(STORY.chapter===2&&flag('ch2-tnb')&&!flag('met-nara')&&!inParty(nara)&&NARA_NPC.visitedOnce) { NARA_NPC.visitedOnce=false; NARA_NPC.porch=false; }
    if(STORY.chapter===2&&flag('ch2-tnb')&&!flag('met-nara')&&!NARA_NPC.visitedOnce&&!NARA_NPC.porch) {
      const d=houseById.tomhouse.door; NARA_NPC.x=d.x; NARA_NPC.y=d.y+1; NARA_NPC.facing='down'; NARA_NPC.path=[]; NARA_NPC.move=null; NARA_NPC.idle=1e9; NARA_NPC.porch=true;
    }
  },
  ()=>{
    const on=STORY.chapter===2&&!!flag('ch2-smog')&&!flag('ch2-clear');
    for(const n of currentMap.npcs) {
      n.trance=on&&CH2_TRANCE.includes(n.name);
      if(n.trance&&!n.held) { n.path=[]; n.idle=1; }
    }
  }
];
// Who the smog puts in a trance (they stand still with a purple swirl over their heads).
const CH2_TRANCE=['Mr. Washington','Marisol','Larry','Miss Odette','Doña Carmen'];
// Grump Hollow's monsters hold still until the three tutorial fights are done.
// HOLD_RULES: one function per chapter; any that returns true keeps that map monster still. Later chapters push onto it.
const HOLD_RULES=[
  n=>STORY.chapter===1&&flag('ch1-tuts')!==true&&currentMap.id==='hollow',
  n=>STORY.chapter===2&&flag('ch2-tuts')!==true&&currentMap.id==='griffith'];   // Griffith Park holds still until its two story fights
const STORY_HOLD=n=>HOLD_RULES.some(f=>f(n));
// Deedee's twelve-cup muffin pan, worn by The Big One (a code-drawn stand-in: Art Library list).
const STORY_CROWN=a=>a.monster==='bigone'&&flag('ch1-crown')?'pan':null;
const STORY_PROPS={
  // The pan on the Big One's head: silver, twelve cups.
  pan(cx,y,a,worn) {
    const w=worn?15:10,yy=Math.round(y-(worn?2:6));
    ellipse(cx,yy+4,w+1,5,'#2b2a26'); ellipse(cx,yy+3,w,4,'#9aa1a6'); ellipse(cx,yy+2,w-1,3,'#c9cfd3');
    for(let r=0;r<2;r++) for(let c=0;c<4;c++) ellipse(cx-w*.6+c*(w*.4),yy+1+r*3,2,1,'#6f767b');
  },
  // The painted muffin pan held in front of a Mudling (fix-cutpolish4b: the code-drawn heap of four looked terrible).
  muffins(cx,y,a) { PROPART.draw('ch1/pan_full',cx,y+9,{w:18}); }   // fix-reports5 (r-20261120-140511-a306: "apple muffins are covering the mud blob's face"): smaller and lower, held at its belly
};

// Grump Hollow muffin wrapper trail (hollowtrail1; Tom's reports r-20261120-140805-mhzt, r-20261120-141016-j0za, r-20261120-141209-58bx).
// fix-hollowtrail-play-2 (Tom 2026-11-21): the trail is three legs of four wrappers, never scattered. Only three monsters trigger it:
// the Mudling at the gate (4 wrappers up to the top left corner, to the Bog Toad), the Bog Toad (4 wrappers to the middle, to the Log Lump),
// the Log Lump (4 wrappers east to Boppy's fishing spot, the boss trigger). Each painting shows only the current leg's four wrappers
// (tools/sprite-bake/bake_hollow_trail.py WRAPPERS); Grace picks up the last leg's when its monster falls and says "3 wrappers, let's follow them!".
// The Skeeter Swarm and the Pond Grump are ordinary monsters and change nothing. After chapter 1: the base painting.
const HOLLOW_TRAIL_GOALS=['Goal: follow the wrappers to the middle of the clearing, to the Log Lump.','Goal: follow the wrappers east, around the pond, to Boppy’s fishing spot.'];
function hollowTrailStage() {
  if(typeof STORY==='undefined'||STORY.mode!=='full'||STORY.chapter!==1||!flag('ch1-trail')) return 0;
  if(flag('ch1-spot')) return 3;
  if(!flag('ch1-beat:toad')) return 1;
  if(!flag('ch1-beat:log')) return 2;
  return 3;
}
PLATE_VARIANT.hollow=()=>{ const n=hollowTrailStage(); return n&&typeof HOLLOW_TRAIL!=='undefined'&&HOLLOW_TRAIL[n]||null; };
// Called by monsterFall (engine/world.js) when a map monster is beaten (a won fight or a POP). Only the Toad and the Log move the trail on.
function storyMonsterFell(n) {
  if(!n||(n.monster!=='toad'&&n.monster!=='log')||typeof STORY==='undefined'||STORY.mode!=='full'||STORY.chapter!==1||currentMap.id!=='hollow'||!flag('ch1-trail')) return;
  const was=hollowTrailStage();
  setFlag('ch1-beat:'+n.monster,true);
  const now=hollowTrailStage();
  if(now>was&&HOLLOW_TRAIL_GOALS[now-2]) storySetGoal(HOLLOW_TRAIL_GOALS[now-2]);   // the quest label pulses with the next leg
}
SCENES.ch1FolToad=[{flag:'ch1-fol-toad'},{talk:'Grace',lines:["3 wrappers, let's follow them!"]}];   // after the Toad (trigger ch1-fol-toad)
SCENES.ch1FolLog=[{flag:'ch1-fol-log'},{talk:'Grace',lines:["3 wrappers, let's follow them!"]}];   // after the Log (trigger ch1-fol-log)

// Story effects drawn on the map (engine/story.js, in map coordinates): chapter 2's purple smog, the trance swirls
// over the neighbors, and the Observatory pipes in Griffith Park.
const CH2_SMOG_MAPS={jpark:.26,blvd:.18,griffith:.3,creole:.18,pupuseria:.18,tomhouse:.08};
const STORY_MAPFX=[
  // Nara's trail in Griffith Park (data/maps-la.js `find` objects): a twinkle sits on the next find until it is searched.
  time=>{
    const M=currentMap; if(!M||M.id!=='griffith'||STORY.chapter<2||!flag('ch2-source')) return;
    for(const o of M.objects) {
      if(!o.find||flag(o.find.flag)||(o.find.needs&&!flag(o.find.needs))) continue;
      const x=Math.round((o.x+.5)*T),y=Math.round((o.y+.5)*T),k=.5+.5*Math.sin(time*4+o.x);
      gfx.globalAlpha=.35+.5*k; ellipse(x,y,5+k*4,5+k*4,'#fff3a8'); gfx.globalAlpha=.9; ellipse(x,y,2,2,'#ffffff'); gfx.globalAlpha=1;
    }
  },
  time=>{
    if(STORY.chapter!==2) return;
    const M=currentMap,smog=!!flag('ch2-smog')&&!flag('ch2-clear');
    // Smog puffs rise beside the Observatory's two side towers until the Big Shake is beaten (the code-drawn grey pipes are gone: report r-20261114-110455-n7ws, they looked pasted on).
    if(M.id==='griffith') for(const [px,py] of [[3.3,2.9],[9.9,2.9]]) {   // beside the Observatory's two side towers (`griffith2`)
      const x=Math.round(px*T),y=Math.round(py*T);
      if(smog||!flag('ch2-tnb')) for(let k=0;k<4;k++) { const ph=(time*.5+k/4)%1; gfx.globalAlpha=(1-ph)*.7; ellipse(x+1+Math.sin(time*2+k)*5,y-18-ph*40,5+ph*12,4+ph*8,k%2?'#8a5aa8':'#b48ad0'); }
      gfx.globalAlpha=1;
    }
    if(!smog&&!(M.id==='blvd'&&!flag('ch2-clear'))) return;   // Downtown is under the haze from the landing, before the goal toast (report r-20261121-172850-q5km)
    const a=CH2_SMOG_MAPS[M.id]; if(!a) return;
    // A purple haze over the whole map, with slow drifting puffs.
    gfx.globalAlpha=a; rect(0,0,M.w*T,M.h*T,'#7a4aa0');
    for(let k=0;k<Math.round(M.w*M.h/40);k++) {
      const n=hash(k,91),x=((n%(M.w*T))+time*(6+k%5))%(M.w*T+60)-30,y=(n>>>10)%(M.h*T);
      gfx.globalAlpha=Math.min(.7,a*1.8); ellipse(x,y,26+(n%16),10+(n%7),'#c49ae0');
    }
    gfx.globalAlpha=1;
    // Trance stars circling the neighbors' heads (drawTranceStars, below).
    for(const n of M.npcs) if(n.trance&&!n.hidden) drawTranceStars(n,time);
  }
];
// Three smooth lavender stars with the game's dark outline circle a flat ring above the head, over a soft purple glow, with
// a quick twinkle: the same painted look as the knocked-out stars (koStar, engine/battle-draw.js), tinted to the smog.
// The ring sits on the real top of the painted figure (actorHeadAnchor, engine/town-render.js), so it clears the head at any size.
function tranceStar(x,y,r,rot,a) {
  gfx.save(); gfx.translate(x,y); gfx.rotate(rot); gfx.globalAlpha=a;
  gfx.beginPath(); for(let k=0;k<10;k++) { const ang=-Math.PI/2+k*Math.PI/5,q=k%2?r*.48:r; gfx.lineTo(Math.cos(ang)*q,Math.sin(ang)*q); } gfx.closePath();
  gfx.lineJoin='round'; gfx.lineWidth=Math.max(1.4,r*.34); gfx.strokeStyle=OUT; gfx.stroke();
  const g=gfx.createLinearGradient(0,-r,0,r); g.addColorStop(0,'#fbf0ff'); g.addColorStop(.5,'#d3a8f5'); g.addColorStop(1,'#9a5ac8');
  gfx.fillStyle=g; gfx.fill();
  gfx.beginPath(); gfx.arc(-r*.22,-r*.2,Math.max(.7,r*.14),0,Math.PI*2); gfx.fillStyle='#ffffff'; gfx.fill();
  gfx.restore();
}
function drawTranceStars(n,time) {
  const H=actorHeadAnchor(n),k=Math.max(1,actorK()),rx=Math.max(13,H.w*.36),cy=H.top-9*k,spin=time*2.6+hash(n.x|0,n.y|0)%7;
  gfx.save();
  const glow=gfx.createRadialGradient(H.cx,cy,2,H.cx,cy,rx+6); glow.addColorStop(0,'rgba(214,170,255,.38)'); glow.addColorStop(1,'rgba(214,170,255,0)');
  gfx.fillStyle=glow; gfx.beginPath(); gfx.ellipse(H.cx,cy,rx+6,10,0,0,Math.PI*2); gfx.fill();
  gfx.restore();
  const stars=[0,1,2].map(i=>{ const a=spin+i*Math.PI*2/3; return {i,x:H.cx+Math.cos(a)*rx,y:cy+Math.sin(a)*rx*.3,front:Math.sin(a)}; }).sort((p,q)=>p.front-q.front);
  for(const s of stars) {
    const front=s.front>0,r=(front?6.4:4.5)*Math.min(1.5,k*.9+.1),tw=(Math.sin(time*8+s.i*2)+1)/2;
    tranceStar(s.x,s.y,r,time*1.5+s.i*1.7,front?1:.65);
    if(front&&tw>.8) {
      gfx.save(); gfx.globalAlpha=(tw-.8)*5; gfx.fillStyle='#ffffff';
      const sx=s.x+r+2,sy=s.y-r*.7; gfx.fillRect(sx-.5,sy-2.5,1,5); gfx.fillRect(sx-2.5,sy-.5,5,1); gfx.restore();
    }
  }
  gfx.globalAlpha=1;
}

// Tips for the tutorial fights (engine/story.js b2TutTip): one fight of three Mudlings now carries 'basics', the Big One carries 'bigone'. ▲ Attack (basic move first), ▶︎ Heal, ◀︎ Warmth, ▼ Bag, B Inspect. Tombos sit inside whichever of the first three fits.
const TUTORIALS={
  basics:{tips:[
    {id:'tom',who:'tom',dir:'up',text:'Tom’s turn. Tap ▲ Attack (or press A). His free basic move, Disconnected Controller, is first; basic moves also earn 1 VP.'},
    {id:'grace',who:'grace',dir:'up',text:'See the pink bar under each Mudling? That\'s Warmth. Kind moves fill it, and a full bar sends a monster home happy. ▲ Attack, then Cartwheel, for now.'},
    {id:'rose',who:'rose',dir:'left',text:'Rose’s RASPBERRY is under the ◀︎ WARMTH button. A Goofed monster loses its next turn, and Mudlings love a raspberry (lots of Warmth).'},
    {id:'deedee',who:'deedee',text:'B, or tapping the portrait in the middle, Inspects a monster: why it\'s grumpy, what it likes, and what it\'s weak to.'},
    {id:'vp',who:'tom',text:'VP is the blue pips on each card: +2 every turn, +1 for a basic move. Skills learned with Stamp Points cost VP.'},
    {id:'dance',who:'grace',dir:'right',when:()=>b2LiveParty().some(p=>p.hp<p.maxHp*.85),text:'Somebody is hurt. Grace’s DANCE (▶︎) heals the whole party.'},
    {id:'hug',who:'deedee',dir:'right',when:()=>b2LiveParty().some(p=>p.hp<p.maxHp*.9),text:'Deedee’s MOON & BACK (▶︎) hugs everyone: a heal now, and Tucked In heals a little more each turn.'},
    {id:'heart',who:'tom',tombo:true,when:u=>b2TomboRows(u).some(r=>!r.why),text:'The HEART meter (the pink hearts) is a quarter full. A TOMBO is Tom plus a partner: look for the pink TOMBO rows inside ▲ ATTACK, ▶︎ HEAL and ◀︎ WARMTH.'},
    {id:'heart2',who:'rose',tombo:true,when:u=>b2TomboRows(u).some(r=>!r.why),text:'Rose can start a Tombo too. ▲ ATTACK, TOMBO: Double-Decker Airplane.'}]},
  // The boss: a few reminders, only when they matter.
  bigone:{tips:[
    {id:'tin',who:'rose',dir:'right',when:()=>B2.foes.some(f=>f.st.pietin&&b2Alive(f)),text:'That muffin pan is a helmet (GRIT +50%). Make The Big One laugh: Rose’s RASPBERRY (▶︎) knocks it right off.'},
    {id:'defend',who:'tom',dir:'right',when:()=>B2.foes.some(f=>f.intent&&f.intent.kind==='lock'&&b2Alive(f.intent.target)&&!f.intent.target.st.guarded),text:'The red LOCK means a big hit is coming for one person. ▶︎ HEAL, DEFEND, then that person: Tom steps in front and takes it.'},
    {id:'shield',who:'*',when:()=>B2.foes.some(f=>f.shield&&b2Alive(f)),text:'A shield! Two Sparkle or Chatter hits crack it before the Belly-Flop. RASPBERRY counts, and any Tombo breaks it at once.'},
    {id:'tombo',who:'tom',tombo:true,when:u=>b2TomboRows(u).some(r=>!r.why),text:'HEART is ready. TOMBOs: ▶︎ HEAL has Wine and Gossip (heals everyone a lot); ▲ ATTACK has Double-Decker Airplane (hits hard and stuns).'}]},
  // Chapter 2 (Los Angeles): the new crew's signatures and their Tombos.
  ch2lawn:{
    setup() { B2.heart=Math.max(B2.heart,30); b2Render(); },
    tips:[
      {id:'wardrobe',who:'tnb',dir:'right',when:()=>b2LiveParty().some(p=>p.hp<p.maxHp*.8),text:'TNB’s WARDROBE (▶︎) heals one person a lot, dresses them in the next costume on his rack, and gets them back up if they\'re knocked out.'},
      {id:'puppy',who:'nara',dir:'right',text:'Nara’s PUPPY DOG EYES (▶︎): the monster is Smitten and skips its next turn. Its Warmth bar fills too.'},
      {id:'tombo',who:['tom','tnb'],tombo:'tnb1',when:u=>b2TomboRows(u).some(r=>r.T.id==='tnb1'&&!r.why),text:'▲ ATTACK, TOMBO: Popcorn Jump. Tom and TNB rain popcorn on every enemy at once, and the whole party glows.'},
      {id:'fetch',who:['tom','nara'],tombo:'nara1',when:u=>b2TomboRows(u).some(r=>r.T.id==='nara1'&&!r.why),text:'▲ ATTACK, TOMBO: Sit. Paw. Treat. Always a critical hit, and Nara marks the monster with her scent.'}]},
  ch2flurry:{tips:[
    {id:'inspect',who:'*',text:'Tickets dodge a lot. B, or tapping the portrait in the middle, Inspects it: Cozy and Splash are its weak spots. Moves that hit everyone never miss.'},
    {id:'stamp',who:'tom',when:()=>typeof b6SpLeft==='function'&&B2.party.some(p=>b6SpLeft(p)>0),text:'Tip: Stamp Points pile up. After this fight, Menu, then STAMPS: Tom’s Starter Splash is a quick Splash hit that delays the enemy.'}]},
  ch2coyote:{
    // The coyote telegraphs a Pack Howl on Nara and acts after the whole party.
    setup() {
      const c=B2.foes[0],n=B2.party.find(p=>p.id==='nara'&&b2Alive(p)); if(!c||!n) return;
      c.intent={kind:'lock',target:n,act:{name:'Pack Howl',stat:'pow',mult:1.7,elem:'chatter',target:'one',msg:'{e} throws its head back. A PACK HOWL at {t}!'}};
      c.ct=Math.max(...B2.party.map(p=>p.ct))+40;
    },
    tips:[
      {id:'defend',who:'tom',dir:'right',when:()=>B2.foes.some(f=>f.intent&&f.intent.kind==='lock'&&b2Alive(f.intent.target)&&!f.intent.target.st.guarded),
        text:'The coyote locked onto Nara (the red LOCK). ▶︎ HEAL, DEFEND, then Nara: Tom takes the hit for her.'},
      {id:'wardrobe2',who:'tnb',dir:'right',when:()=>b2LiveParty().some(p=>p.hp<p.maxHp*.6),text:'Someone is hurting. WARDROBE heals half and adds a costume.'}]},
  bigshake:{tips:[
    {id:'after',who:'*',when:()=>B2.foes.some(f=>f.boss&&f.intent&&f.intent.kind==='all'&&!f.shield),text:'An Aftershock is coming (!! on the turn ribbon). It hits everyone. Save WARDROBE and HEART for right after.'},
    {id:'clog',who:'*',when:()=>B2.foes.some(f=>f.shield&&b2Alive(f)),text:'The pipes are clogged! 2 Splash or Sparkle hits break the clog before the Big Rumble. PUPPY DOG EYES is Sparkle. Any Tombo breaks it at once.'},
    {id:'tombo',who:'tom',tombo:true,when:u=>b2TomboRows(u).some(r=>!r.why),text:'HEART is ready. ▲ ATTACK, TOMBO: Popcorn Jump hits everything; Sit. Paw. Treat. is a sure critical hit.'}]}
};

// ======================================================================================================
// CHAPTER 3: Paces & Peppers (build plan C3a, and C3b: the Snag, Sundial Hollow, the coin, the Deep Pool and Old Iron-Gill).
// Sol flies Tom home (storyTripSteps sets chapter 3). Party: Tom, Grace, Rose and Boppy (Deedee bakes, Amy grades).
// Flags, in story order: ch3-sol (Sol's line), ch3-goal, ch3-boppy (Boppy joins; the pier path opens), ch3-tea (optional,
// Kettle Cottage), ch3-story (the 1970 story, Heart-Trace boppy-1970), ch3-pier, tombo:boppy1, ch3-jar (Iron-Gill takes the
// pepper jar), ch3-r1 (Soggy Socks), ch3-tuts (the Tangle; the marsh wakes up), ch3-wait (the old reeds).
// C3b: ch3-snag (the Snag moves; the old reeds open), ch3-hollow (Sundial Hollow), c3t_net (Tom holds the net over his head, a painted pose),
// ch3-bulb (Rose takes the bulb off the sundial), ch3-coin (old name kept: the hollow scene is over and the stepping stones to the Deep Pool
// open; there is no coin in the sundial any more, story-ch03.md), ch3-pool (Iron-Gill surfaces), battle:irongill ('win'), ch3-clear,
// ch3-release (Iron-Gill goes back down), ch3-done. ch3build1 (2026-11-13) rewrote every scene to the locked claude/story-ch03.md.
// ======================================================================================================
const CH3={mode:'full',chapter:3};
// A walkable tile about d tiles from Tom (for monsters that pop out of the reeds), and a route to a tile beside him.
const ch3Free=(x,y)=>walkable(currentMap,x,y)&&currentMap.tiles[y][x]!=='water'&&!(player.x===x&&player.y===y)&&!followers.some(f=>f.x===x&&f.y===y)&&!currentMap.npcs.some(n=>n.x===x&&n.y===y&&!n.hidden);
const spotNear=d=>()=>{
  for(let r=d;r<=d+3;r++) for(const [dx,dy] of [[-r,0],[0,-r],[r,0],[0,r],[-r,-1],[-r,1],[r,-1],[r,1],[-1,-r],[1,-r],[-1,r],[1,r]]) {
    const x=player.x+dx,y=player.y+dy; if(within(currentMap,x,y)&&ch3Free(x,y)) return [x,y]; }
  return [player.x,player.y-1];
};
const routeBeside=a=>()=>{
  const n=sceneActor(a); if(!n) return [];
  let best=null;
  for(const [dx,dy] of [[-1,0],[1,0],[0,-1],[0,1]]) { const x=player.x+dx,y=player.y+dy; if(!within(currentMap,x,y)||!ch3Free(x,y)) continue;
    const p=findPath(currentMap,n,{x,y}); if(p.length&&(!best||p.length<best.length)) best=p; }
  return best?best.slice(-4).map(p=>[p.x,p.y]):[];
};

// 1. Home again (after the usual welcome at the cab): Boppy wants to go fishing.
SCENES.ch3Arrive=[
  {flag:'ch3-goal'},
  {zoom:2,time:.9},   // camera pushes in on Tom and the girls greeting him; back out at the end
  {talk:'Grace',lines:['Tata! Boppy has been waiting by his window since BREAKFAST. He has his fishing hat on.']},
  {talk:'Rose',lines:['He said if you were late he\'d catch the fish without you. He catches one every time. It\'s always THIS big.']},
  {talk:'Tom',lines:['Then we\'d better hurry, before it gets any bigger.']},
  {zoom:1,time:.8},
  {toast:"Goal: Deedee and Boppy's house. Rivituso Row, south of the Square.",time:4.5}
];
// 2. Deedee and Boppy's house (story-ch03.md scene 2): the lemon coin, Boppy wants a coin of his own, the Whisker Perch,
// the second flashbulb next to the first, the pepper jar. Boppy joins; Deedee stays to bake.
SCENES.ch3Fishing=[
  {flag:'ch3-boppy'},
  {place:'Deedee',at:[7,9],dir:'right'}, {place:'Boppy',at:[10,8],dir:'down'},
  {walk:'tom',to:routeTo('tom',8,10),speed:.25}, {face:'tom',dir:'up'},
  {place:'grace',at:[9,10],dir:'up'}, {place:'rose',at:[7,10],dir:'up'},
  {hearts:'Deedee'},
  {talk:'Deedee',lines:["My favorite son!",'Did they feed you on that plane?'],voice:[['deedee','greet',0,"My favorite son!"]]},
  {talk:'Tom',lines:['It was Delta One, Mom. They fed me twice.']},
  {talk:'Deedee',lines:['Twice! You must be starving!']},
  {talk:'Boppy',lines:['Tom. Good. Sit down. No. Don\'t sit down. We\'re going fishing.']},
  {talk:'Tom',lines:['Wait, I have to show you something first. A hill in Los Angeles stood up, talked to us, and sneezed this at me.']},
  {call:()=>sfx.coin&&sfx.coin()}, {ch2Reveal:'coin'},
  {talk:'Deedee',lines:['A hill stood up? Out there too? First my kitchen, now California!']},
  {talk:'Boppy',lines:['That\'s gold like my teeth! Cozy Rosie has one, and now you have one. Where\'s mine?']},
  {talk:'Rose',lines:['You have to get it from a monster, Boppy.']},
  {talk:'Boppy',lines:['Then I know just the fish. The Whisker Perch. Whiskers like a cat. I saw him at Cattail Pier in 1994, and he was THIS big.']},
  {talk:'Rose',lines:['Last time he was only THIS big.']},
  {talk:'Boppy',lines:['He grew. It\'s been thirty years.']},
  {talk:'Grace',lines:['We believe you now, Boppy. You were right about the Big One.']},
  {talk:'Boppy',lines:['Say that again, slower. Deary, are you hearing this?']},
  {talk:'Deedee',lines:['I heard it. Don\'t let it go to your head. Your hat won\'t fit.']},
  {talk:'Tom',lines:['I believe every fish story you ever told me. I\'m bringing the big net.']},
  {talk:'Tom',lines:['Mom, there\'s one more thing. There was a lemon frozen inside an orange block, just like the dragonfly. And this was lying under it.']},
  {call:()=>sfx.pickup()}, {wait:.4}, {call:()=>sfx.thud()},   // Tom sets the bulb down; Deedee's junk drawer opens and the pond bulb goes next to it
  {ch3Reveal:'bulbs2'},
  {talk:'Deedee',lines:['Same bulb. One at my pond and one three thousand miles away.']},
  {talk:'Tom',lines:['Two thousand four hundred and seventy-five.']},
  {talk:'Deedee',lines:['Tom. Not now.']},
  {talk:'Deedee',lines:['I don\'t know what this is and I don\'t like it. They\'re both going in the drawer, and all four of you are coming home in one piece. That\'s not a request.']},
  {call:()=>sfx.thud()},
  {talk:'Grace',lines:['I\'m bringing a notebook. For science. And for proof.']},
  {talk:'Boppy',lines:['And I\'m bringing THIS. My pepper jar. Homegrown, pickled in 1989. Older than your mother.']},
  {talk:'Deedee',lines:['Not one pepper for me either. Peppers give me gas.']},
  {talk:'Grace',lines:['Deedee. EVERYTHING gives you gas.']},
  {talk:'Deedee',lines:['Who told you that.']},
  {talk:'Grace',lines:['Tata. At the apple muffins.']},
  {talk:'Deedee',lines:['Tata is on thin ice.']},
  {talk:'Deedee',lines:['I have three pies in, so I\'m staying put. Do NOT let him eat peppers on an empty stomach.']},
  {talk:'Boppy',lines:['I never eat peppers on an empty stomach. I eat them on a full stomach. Then it\'s empty.']},
  {talk:'Tom',lines:['You said next time you were coming.']},
  {talk:'Boppy',lines:['Stomach or no stomach. Let\'s go fishing!']},
  {join:'boppy'},
  {wait:2.8},
  {toast:'Goal: Cattail Pier, through the gap at the bottom of Rivituso Row.',time:4.5},
  {toast:'Tip: Kettle Cottage in the Square makes a stomach tea Boppy swears by. If you want to stop on the way.',time:4.5}
];
// 3. Optional: Kettle Cottage. Stomach tea, and the kettle's gossip: a flash over the marsh this morning.
SCENES.ch3Tea=[
  {flag:'ch3-tea'},
  {talk:'Oolong',lines:['Boppy! The usual? Ginger, peppermint, and a little honey for the stomach.']},
  {talk:'Boppy',lines:['The stomach thanks you. The stomach is still complaining. But it thanks you.']},
  {heal:true}, {hearts:'boppy'}, {trace:'boppy-tea'}, {call:()=>sfx.levelChime()},
  // The kettle whistles, low and long, and Oolong leans in to listen (an action, not a narration box).
  {call:()=>{ tone({type:'sine',f0:1180,f1:1320,dur:1.5,vol:.07}); tone({type:'sine',f0:1760,f1:1980,dur:1.3,vol:.03,delay:.1}); }},
  {hop:'Oolong',from:()=>{ const a=sceneActor('Oolong'); return a?[a.x,a.y]:[player.x,player.y]; },to:()=>{ const a=sceneActor('Oolong'); return a?[a.x,a.y]:[player.x,player.y]; },time:.3,arc:3},
  {wait:1.2},
  {talk:'Oolong',lines:['The kettle says there was a big flash over the marsh this morning. Like lightning, but with no thunder and no rain.']},
  {talk:'Tom',lines:['A flash! The fish at the pond said that. So did the hill!']},
  {talk:'Boppy',lines:['Lightning over my marsh? If anybody\'s frying that perch, it\'s me.']},
  {talk:'Oolong',lines:['The kettle also says it\'ll rain on Tuesday. The kettle is wrong a lot. Enjoy the pier.']},
  {toast:'Everyone is healed. Goal: Cattail Pier, south of Rivituso Row.',time:4}
];
// 4. On the way down the Row: the 1970 story, and everybody walks too fast.
SCENES.ch3Story=[
  {flag:'ch3-story'},
  {talk:'Boppy',lines:['Did I ever tell you about 1970? Sit down. This takes a while.'],voice:[['boppy','trackstar',0,'Did I ever tell you about 1970? Sit down. This takes a while.']]},
  {talk:'Grace',lines:['You did. Forty times.']},
  {talk:'Boppy',lines:['Then forty-one. First year of college. Cross country. Five miles through the woods, up the big hill, and I never breathed hard.',
    'Last hill, I passed the whole field. Champion. They put my name on a plaque. The plaque is in a box. Somewhere.']},
  {talk:'Rose',lines:['Can you still run that fast?']},
  {talk:'Boppy',lines:['...Sure. Sure I can. I just choose not to. It\'s bad for the stomach.']},
  {trace:'boppy-1970'}, {hearts:'boppy'},
  {talk:'Rose',lines:['Race you to the pier, Boppy!']},
  {talk:'Grace',lines:['Last one there\'s a soggy sock!']},
  {talk:'Boppy',lines:['Why is everybody walking like they\'re going to a fire? Slow down! My stomach is doing flips!']},
  {talk:'Tom',lines:['Boppy speed, everybody. We walk at Boppy speed.']},
  {toast:'Goal: Cattail Pier. Through the gap at the bottom of the Row.',time:4}
];
// 5. The end of the pier: the system, the net, the Tombo, and the Whisker Perch (Old Iron-Gill) takes the pepper jar.
SCENES.ch3Pier=[
  {flag:'ch3-pier'},
  {walk:'tom',to:routeTo('tom',11,12),speed:.25}, {face:'tom',dir:'down'},
  {place:'boppy',at:[12,12],dir:'down'}, {place:'grace',at:[10,12],dir:'down'}, {place:'rose',at:[13,12],dir:'down'},
  {talk:'Boppy',lines:['This is the spot. Forty years, this spot. Now everybody be QUIET.']},
  {talk:'Rose',lines:['I AM BEING QUIET.']},
  {talk:'Grace',lines:['Rose. Inside voice. Outside.']},
  {talk:'Tom',lines:['Shhh. Quiet on the pier, everybody. Boppy has a whole system.']},
  {talk:'Boppy',lines:['Tom holds the tackle box. I cast. The fish comes. Nobody talks. That\'s the system.']},
  {talk:'Tom',lines:['I\'ve got the tackle box in one hand and the big net in the other. I\'m ready.']},
  {flag:'tombo:boppy1'},
  {if:()=>!B3_CH_ON(3),then:[{toast:'New Tombo: You Hold the Net (Tom + Boppy). In battle, it is inside ▲ ATTACK.',time:3.6}],else:[{toast:'New Tombo skin: You Hold the Net (Tom + Boppy). It shows when they fire a Full Super Tag Team.',time:3.6}]},
  {call:()=>sfx.whoosh()}, {wait:1.4},
  {talk:'Boppy',lines:['...Any minute now.']},
  {wait:1.2},
  {talk:'Grace',lines:['It\'s been a minute. I wrote it down.']},
  {talk:'Boppy',lines:['Snack. A pickled pepper settles the stomach.']},
  {talk:'Rose',lines:['Deedee said NO peppers.']},
  {talk:'Boppy',lines:['Deedee isn\'t here.']},
  {call:()=>{ const b=sceneActor('boppy'); if(b) b.carry='jar'; sfx.pickup(); }},
  {wait:.6},
  {call:()=>{ sfx.splat(); sfx.thud(); }},
  {spawn:{name:'Old Iron-Gill',monster:'irongill',at:[23,13],dir:'left'}},
  {walk:'Old Iron-Gill',to:[[22,13],[21,13],[20,13],[19,13]],speed:.45,onStep:()=>sfx.splat()},
  {face:'rose',dir:'right'}, {face:'boppy',dir:'right'}, {face:'tom',dir:'right'},
  {talk:'Old Iron-Gill',lines:['BLORP.']},
  {talk:'Rose',lines:['TATA! A FISH! A HUGE ONE! WITH A MUSTACHE!']},
  {talk:'Boppy',lines:['Those are WHISKERS! That\'s him! That\'s the Whisker Perch! Old Iron-Gill himself!']},
  {talk:'Grace',lines:['Boppy, he\'s way bigger than THIS big. He\'s bigger than the pier!']},
  {talk:'Boppy',lines:['I TOLD everybody he grew!']},
  {talk:'Old Iron-Gill',lines:['Blorp. Something smells like peppers.']},
  {talk:'Boppy',lines:['He TALKS? Thirty years I\'ve been talking to that fish, and NOW he answers?']},
  {call:()=>{ const b=sceneActor('boppy'),g=sceneActor('Old Iron-Gill'); if(b) b.carry=null; if(g) g.carry='jar'; sfx.pickup(); sfx.splat(); }},
  {talk:'Boppy',lines:['MY JAR!']},
  {talk:'Old Iron-Gill',lines:['GULP. Spicy. I love it. Bye.']},
  {walk:'Old Iron-Gill',to:[[19,14],[19,15],[19,16],[19,17],[19,18],[19,19],[18,19],[17,19],[16,19],[15,19],[14,19],[13,19],[12,19],[11,19],[10,19],[9,19],[8,19],[7,19],[6,19],[5,19],[4,19],[3,19],[2,19],[1,19]],speed:.12,onStep:i=>{ if(i%3===0) sfx.splat(); }},
  {despawn:'Old Iron-Gill'},
  {talk:'Tom',lines:['That was UNCALLED for!'],voice:[['tom','hurt',0,'That was UNCALLED for!']]},
  {talk:'Rose',lines:['Boppy, that\'s what the Big One was like! Now you saw one too!']},
  {talk:'Boppy',lines:['I saw one! And Deedee is going to believe me. That\'s worse. She\'ll want details.']},
  {talk:'Boppy',lines:['Pickled in 1989. Nobody takes Boppy’s peppers. NOBODY.','Iron-Gill swam west with my jar, into the Whispering Marsh. Come on, we\'re going after him. And nobody walk fast.']},
  {flag:'ch3-jar'},
  {toast:'Goal: follow Old Iron-Gill west, into the Whispering Marsh.',time:4.5}
];
// 6. The Whispering Marsh: two story fights on the way in, then the old reeds.
const CH3_AFTER=(lost,lines)=>[
  {if:()=>lost(),then:[{heal:true},{talk:'Boppy',lines:['Up. Everybody up. Headcount. One, two, three, four. Good. Nobody is missing. Again.']}],else:[]},
  ...lines
];
SCENES.ch3Sock=[
  {flag:'ch3-r1'},
  {place:'Soggy Sock',at:spotNear(3)},
  {call:()=>sfx.splat()},
  {walk:'Soggy Sock',to:routeBeside('Soggy Sock'),speed:.35,onStep:()=>sfx.splat()},
  {talk:'Soggy Sock',lines:['Squelch. Have you seen my other sock? It looks just like me. It\'s ALSO angry.']},
  {talk:'Rose',lines:['Tata, that sock has a FACE.']},
  {talk:'Boppy',lines:['A talking sock! All my life I\'ve been losing socks, and THIS is where they go?']},
  {talk:'Tom',lines:['Excuse me, Mr. Sock. We haven\'t seen your other sock. We\'re very sorry.']},
  {battle:'soggysock',tut:'ch3sock'},
  ...CH3_AFTER(()=>flag('battle:soggysock')!=='win',[
    {talk:'Boppy',lines:['Socks. Out here. Nobody keeps track of their socks anymore.']}])
];
SCENES.ch3Tangle=[
  {flag:'ch3-tuts',value:'pending'},
  {place:'Tangle',at:spotNear(3)},
  {call:()=>sfx.whoosh()},
  {walk:'Tangle',to:routeBeside('Tangle'),speed:.35},
  {talk:'Tangle',lines:['Snarl. Somebody cast me badly in 1997. I\'ve been in a knot ever since. Nobody gets past ME.']},
  {talk:'Boppy',lines:['Excuse me? Nobody gets past ME. That\'s MY line. I was saying that at Rikers before you were a knot.']},
  {talk:'Grace',lines:['Boppy, were YOU the one who cast it badly in 1997?']},
  {talk:'Boppy',lines:['It was windy. Write that down. It was very windy.']},
  {battle:'tangle',tut:'ch3tangle'},
  ...CH3_AFTER(()=>flag('battle:tangle')!=='win',[]),
  {flag:'ch3-tuts'},
  {heal:true},
  {talk:'Grace',lines:['Boppy, you\'re breathing kind of hard.']},
  {talk:'Boppy',lines:['I\'m breathing EXACTLY as hard as I want to.']},
  {talk:'Tom',lines:['We take it slow. Iron-Gill’s wake goes northwest, toward those big reeds.']},
  {toast:'Goal: follow Iron-Gill’s wake to the far corner of the marsh (top left). The marsh’s monsters are awake now.',time:5}
];
// 7. The old reeds: the ripples go straight in, and something big and soggy is sitting on the old boardwalk (the Snag, next scene).
SCENES.ch3Wait=[
  {flag:'ch3-wait'},
  {talk:'Boppy',lines:['The old reeds. I played back in there when I was nine. There\'s a sundial in a clearing. We called it Sundial Hollow.']},
  {face:'tom',dir:'up'}, {call:()=>{ sfx.splat(); }}, {wait:.5}, {call:()=>{ sfx.splat(); sfx.thud(); }}, {wait:.6},
  {talk:'Tom',lines:['Then we ask it nicely to move. Iron-Gill isn\'t keeping that jar.']}
];
// 8. The Snag sits on the old boardwalk (Boppy's boot is stuck on it). Once it drifts off, the reeds open onto Sundial Hollow.
SCENES.ch3Snag=[
  {flag:'ch3-snag',value:'pending'},
  {place:'Snag',at:spotNear(2)},
  {call:()=>{ sfx.splat(); sfx.thud(); }},
  {walk:'Snag',to:routeBeside('Snag'),speed:.45,onStep:()=>sfx.splat()},
  {talk:'Snag',lines:['Creak. This was a boardwalk once. Now it\'s MY spot. Everything catches on me here. I like it.']},
  {talk:'Boppy',lines:['You\'re sitting on the way to Sundial Hollow. Shove over.']},
  {talk:'Tom',lines:['He means please. Could you please shove over?']},
  {talk:'Snag',lines:['Make me. Slowly. I\'m very heavy when wet. I\'m always wet.']},
  {talk:'Rose',lines:['Tata, it\'s a LOG with a BOOT.']},
  {talk:'Boppy',lines:['That\'s my boot! I lost that boot in 1988!']},
  {battle:'snag',tut:'ch3snag'},
  ...CH3_AFTER(()=>flag('battle:snag')!=='win',[]),
  {flag:'ch3-snag'},
  // The Snag rolls over, creaks and drifts off; the old reeds lean apart around a narrow mossy boardwalk (an action, not a narration box).
  {call:()=>{ ch3OpenReeds(); storyWorld(); sfx.whoosh(); sfx.splat(); }},
  {wait:1}, {call:()=>sfx.splat()}, {wait:.4},
  {talk:'Grace',lines:['A secret boardwalk. Of course there\'s a secret boardwalk.']},
  {talk:'Boppy',lines:['Not secret. Just old. Like me. Nobody comes back here anymore.']},
  {toast:'Goal: through the old reeds (top left) into Sundial Hollow.',time:4.5}
];
// 9. Sundial Hollow (story-ch03.md scene 8): the clearing has no colour, and a fish frozen mid-jump in an orange block hangs in the air
// over the grey water. Boppy pokes it with his rod, Tom holds the net under it, Grace finds the hole, Rose finds the bulb on the sundial.
// The block is drawn at SUNDIAL_SPOT (engine/plate.js); the grey circle is drawSundialGrey (a stand-in until ch3-hollow-grey is approved).
SCENES.ch3Hollow=[
  {flag:'ch3-hollow'},
  {around:[10.5,9.3],size:[1.4,.7],tom:[10,10]},   // the block hangs over the water at tile 10.5, row 8.4; the party stands on the bank under it
  {cam:[10.5,8.9]}, {zoom:1.45,time:.7},   // frame the party AND the block above them (the automatic camera frames the party only, which cut the block off in landscape)
  {talk:'Boppy',lines:['This is Sundial Hollow. I haven\'t been back here since I was nine.']},
  {talk:'Boppy',lines:['It was green. All of this was green. Who took the green out of my hollow?']},
  {talk:'Rose',lines:['Tata! There\'s a fish in the SKY!']},
  {talk:'Grace',lines:['It\'s inside an orange block, like the dragonfly. It\'s just hanging there. Nothing is holding it up!']},
  {talk:'Boppy',lines:['That fish jumped, and he never came down. Seventy-some years I\'ve been fishing, and I never saw a fish stay up.']},
  ch1Tug('boppy'), {sfx:'bonk'}, ch1Tug('boppy'), {wait:.3},   // Boppy pokes the block with his rod; it doesn't move
  {talk:'Boppy',lines:['Tom. Get under it with the net.']},
  {talk:'Tom',lines:['It can\'t be moved. I tried one at the pond and one in California.']},
  {talk:'Boppy',lines:['Then it won\'t hurt to hold the net.']},
  {face:'tom',dir:'up'}, {call:()=>sfx.whoosh()}, {pose:'tom',f:'c3t_net',mid:'tom'}, {wait:.6},   // Tom holds the big net up over his head (painted pose c3t_net, the approved Library picture ch3-tom-net)
  {talk:'Tom',lines:['I\'m holding the net.']},
  {talk:'Boppy',lines:['Good. Hold it better.']},
  ch1Tug('tom'), {wait:.3},
  {talk:'Grace',lines:['There\'s a little round hole in the side, like the dragonfly one had. I\'m drawing it.']},
  {walk:'rose',to:()=>{ const p=findPath(currentMap,sceneActor('rose'),{x:13,y:11}); return p.length?p.map(q=>[q.x,q.y]):[]; },speed:.2},
  {face:'rose',dir:'left'}, {call:()=>{ setFlag('ch3-bulb'); sfx.pickup(); }},
  ch1Tug('rose'),
  {talk:'Rose',lines:['And there\'s Deedee\'s litter! On the clock rock!']},
  {talk:'Grace',lines:['Dragonfly: grey grass, orange block, round hole, burnt bulb. Fish: grey reeds, orange block, round hole, burnt bulb.']},
  {talk:'Tom',lines:['Lemon: grey tree, orange block, round hole, burnt bulb.']},
  {talk:'Grace',lines:['I\'m writing that down too. In pen.']},
  {talk:'Boppy',lines:['Somebody want to tell me what it means?']},
  {talk:'Grace',lines:['I don\'t know yet, Boppy. I\'m only on page two.']},
  {talk:'Boppy',lines:['Well, it\'s a small one anyway. Mine was double.']},
  {call:()=>{ sfx.splat(); sfx.thud(); }}, {wait:.4}, {call:()=>sfx.splat()},   // a huge splash from the north
  {face:'boppy',dir:'up'},
  {talk:'Boppy',lines:['That\'s the Deep Pool. That\'s where Iron-Gill goes to sulk. Tom, you can put the net down.']},
  {pose:'tom'}, {call:()=>{ setFlag('ch3-coin'); ch3DrainSpillway(); }},
  {zoom:1,time:.8}, {cam:null},   // ch3-coin is the old flag name for "the hollow scene is done": the way north to the Deep Pool is open
  {toast:'Goal: the Deep Pool, over the stepping stones at the top of Sundial Hollow.',time:4.5}
];
// 10. The Deep Pool: Old Iron-Gill surfaces with the gold coin caught in its mustache. Boss fight.
SCENES.ch3Pool=[
  {flag:'ch3-pool'}, {pose:'tom'}, {call:()=>{ storyWorld(); }},
  {hide:'Old Iron-Gill'},
  {walk:'tom',to:routeTo('tom',10,4),speed:.25}, {face:'tom',dir:'up'},
  {place:'boppy',at:[11,4],dir:'up'}, {place:'rose',at:[9,5],dir:'up'}, {place:'grace',at:[12,5],dir:'up'},
  {talk:'Boppy',lines:['The Deep Pool. Nobody has ever seen the bottom. My father said it goes all the way to Ohio.']},
  {call:()=>{ sfx.splat(); sfx.thud(); }}, {wait:.5},
  {call:()=>{ const b=findMonster('irongill'); if(b) b.carry='mcoin'; }},
  {show:'Old Iron-Gill'}, {face:'Old Iron-Gill',dir:'down'},
  {talk:'Old Iron-Gill',lines:['Blorp. The old man. And his small, loud friends.']},
  {talk:'Boppy',lines:['You took my jar.']},
  {talk:'Old Iron-Gill',lines:['I took your jar. Forty years you sit on that pier and you never once come to visit. You only ever bring HOOKS.','This morning there was a flash over the hollow. Now I\'m big enough to come up and say it to your face.']},
  {talk:'Rose',lines:['Boppy, he\'s sad! And spicy!']},
  {talk:'Rose',lines:['And he has gold in his mustache!']},
  {talk:'Boppy',lines:['First the Big One asks about me, and now this one. I\'m very big with the fish, Tom.']},
  {talk:'Tom',lines:['You\'re a celebrity. I\'ll hold the net.']},
  {talk:'Boppy',lines:['Tom. Tackle box. We do this the old way.']},
  {talk:'Tom',lines:['Quiet on the pier, everybody.']},
  {battle:'irongill',tut:'irongill'},
  {if:()=>flag('battle:irongill')!=='win',then:[
    {heal:true},
    {if:()=>B3_CH_ON(3),then:[
      {talk:'Boppy',lines:['Headcount. One, two, three, four. Good.','He dives every third turn, Tom. Break his pips, or knock out the sock he hides behind. And heal right after the belch.']}],else:[
      {talk:'Boppy',lines:['Headcount. One, two, three, four. Good.','He belches every third turn, Tom. Heal right after. When he dives, hit the water hard, or do our Tombo.']}]},
    {toast:'Face Old Iron-Gill and press A to try again. Everyone is healed.',time:5}],else:[]}
];
// 11. After Iron-Gill (won in the scene, or on a retry with A): the jar comes back, the coin shakes loose for Boppy, catch and
// release, and the walk back through the hollow, still grey, the fish still in the air.
SCENES.ch3AfterBoss=()=>[
  {flag:'ch3-clear'},
  {pose:'tom'},
  {place:'boppy',at:[11,4],dir:'up'}, {place:'rose',at:[9,5],dir:'up'}, {place:'grace',at:[12,5],dir:'up'},   // the fight may have left Boppy lagging behind
  {call:()=>{ sfx.splat(); sfx.levelChime&&sfx.levelChime(); }},
  ...(flag('kind:irongill')?[
    {talk:'Old Iron-Gill',lines:['Blorp. You told me about 1970. Nobody tells me anything. They only fish.','Come by the pier sometimes, old man. No hooks. Just talking.']}]:[
    {talk:'Old Iron-Gill',lines:['Blorp. Fine. FINE. Take your jar. It was too spicy anyway.']}]),
  {call:()=>{ sfx.raspberry&&sfx.raspberry(); sfx.thud(); }},   // the burp; the jar lands on the bank
  ...(bag.includes('pepperjar')?[]:[{give:'pepperjar'}]),
  {talk:'Boppy',lines:['My jar. Still sealed. Still hot.']},
  {talk:'Old Iron-Gill',lines:['And take this. It\'s been itching my mustache all day.']},
  {call:()=>{ const b=findMonster('irongill'); if(b) b.carry=null; sfx.coin&&sfx.coin(); }}, {wait:.5},
  {ch3Reveal:'coin'},
  {interstitial:{ch1Reveal:'grin'}},
  {talk:'Boppy',lines:['Gold like my teeth, with a fish on it! I got one! Cozy Rosie, I got one!']},
  {give:'fishcoin'}, {ch3Reveal:'hat'},
  {talk:'Rose',lines:['Boppy got treasure! Now your mouth matches your hat!']},
  {talk:'Boppy',lines:['And look at that. Forty years, and I finally caught Old Iron-Gill.']},
  {talk:'Grace',lines:['Technically he caught your jar, and then we caught him. I\'m writing it down anyway. For proof.']},
  {talk:'Boppy',lines:['Put the date. Put the time. And put that he was THIS big.']},
  {talk:'Grace',lines:['Boppy, he was bigger than that.']},
  {talk:'Boppy',lines:['First time in my life I ever undersold a fish.']},
  {talk:'Boppy',lines:['Go on, you old bucket. Catch and release. I\'ll come by. No hooks.']},
  {finale:'irongill'},
  {call:()=>{ setFlag('ch3-release'); storyWorld(); sfx.splat(); }},
  {wait:.6}, {call:()=>sfx.splat()}, {wait:.4},   // Iron-Gill sinks back into the Deep Pool, burping softly; friendly bubbles
  {trace:'boppy-irongill'}, {hearts:'boppy'},
  {talk:'Rose',lines:['Boppy, can we go home now? I want to tell Deedee EVERYTHING.']},
  {talk:'Boppy',lines:['Everything except the pepper part.']},
  {talk:'Rose',lines:['ESPECIALLY the pepper part.']},
  {walk:'tom',to:routeTo('tom',10,10),speed:.22}, {face:'tom',dir:'up'},   // back through the hollow: still grey, the fish still in the air
  {wait:.5},
  {talk:'Boppy',lines:['Still up there. Somebody ought to let that fish finish his jump.']},
  {toast:'Goal: home to Deedee and Boppy’s house on Rivituso Row.',time:4.5}
];
// 12. Deedee and Boppy's house: Boppy's catch, Rose tells on him, the gold coin, the third flashbulb, Deedee's rule. Apple muffins.
SCENES.ch3End=[
  {flag:'ch3-done',value:'pending'},
  {place:'Deedee',at:[7,9],dir:'right'},
  {walk:'tom',to:routeTo('tom',8,10),speed:.25}, {face:'tom',dir:'up'},
  {place:'boppy',at:[9,9],dir:'left'}, {place:'grace',at:[9,10],dir:'up'}, {place:'rose',at:[7,10],dir:'up'},
  {hearts:'Deedee'},
  {talk:'Deedee',lines:['There they are! Well? Did anybody catch anything?']},
  {talk:'Boppy',lines:['Old Iron-Gill. Forty years, Deary. I TOLD everybody.']},
  {talk:'Deedee',lines:['Nobody believed you.']},
  {talk:'Grace',lines:['I have proof. It\'s in my notebook. I drew his mustache.']},
  {talk:'Rose',lines:['Deedee! Boppy almost ate a PEPPER! On the pier! Before LUNCH!']},
  {talk:'Deedee',lines:['Did he.']},
  {talk:'Deedee',lines:['Hand me my glasses. I want to look at him properly. Where ARE my glasses.']},
  {talk:'Rose',lines:['Apron pocket, Deedee!']},
  {talk:'Deedee',lines:['Thank you, Cozy Rosie. Now. Let me look at him.']},
  {talk:'Boppy',lines:['...Almost isn\'t eating. Almost is fine.']},
  {talk:'Boppy',lines:['Look. I got gold. From the fish.']},
  {talk:'Deedee',lines:['Fifty-one years I\'ve been married to you, hubby, and you never once brought ME gold from a fish.']},
  {talk:'Boppy',lines:['It\'s gold like my teeth!']},
  {talk:'Deedee',lines:['I paid for those teeth.']},
  {talk:'Grace',lines:['Deedee, there\'s another orange block. There\'s a fish in it, and it\'s stuck up in the air over the water.']},
  {talk:'Rose',lines:['And more litter.']},
  {call:()=>sfx.pickup()}, {wait:.4}, {call:()=>sfx.thud()},   // Rose sets the bulb down; Deedee takes the other two out of the drawer and lines up all three
  {ch3Reveal:'bulbs3'},
  {talk:'Deedee',lines:['Three. My pond, California, and the marsh.']},
  {talk:'Deedee',lines:['New rule. Nobody in this family goes anywhere alone. Not to the pond, not to the pier, not to the mailbox. Tom, that goes for Los Angeles too.']},
  {talk:'Tom',lines:['Yes, Mom.']},
  {talk:'Deedee',lines:['Sit down, you. I made apple muffins. Everybody sit. And eat SLOWLY.']},
  {talk:'Boppy',lines:['Slowly. Finally. Somebody in this family gets it.']},
  {trace:'ch3-crisp'}, {hearts:'tom'}, {call:()=>sfx.levelChime()},
  {talk:'Tom',lines:['Best fishing trip ever. Nobody fell in. Mostly.']},
  {talk:'Deedee',lines:['I love you all to the moon and back. Now eat.']},
  {fade:'out',time:.8}, {card:3,done:true,time:3.4}, {flag:'ch3-done'}, {fade:'in',time:.8},
  {save:true},
  {toast:'Chapter 3 complete! When you\'re ready, Sal at Long Island Taxi Co. (the Square) flies you to Los Angeles for chapter 4.',time:6}
];
TRIGGERS.push(
  {id:'ch3-goal',map:'town',when:{...CH3,notFlag:'ch3-goal'},scene:'ch3Arrive'},
  {id:'ch3-boppy',map:'grands',when:{...CH3,flag:'ch3-goal',notFlag:'ch3-boppy'},scene:'ch3Fishing'},
  {id:'ch3-tea',map:'tea',when:{...CH3,flag:'ch3-boppy',notFlag:['ch3-tea','ch3-jar'],test:()=>inParty(boppy)},scene:'ch3Tea'},
  {id:'ch3-story',map:'row',at:[10,16,14,20],when:{...CH3,flag:'ch3-boppy',notFlag:'ch3-story'},scene:'ch3Story'},
  {id:'ch3-pier',map:'pier',at:[9,10,14,13],when:{...CH3,flag:'ch3-boppy',notFlag:'ch3-pier'},scene:'ch3Pier'},
  {id:'ch3-r1',map:'reeds',at:[17,9,25,14],when:{...CH3,flag:'ch3-jar',notFlag:'ch3-r1'},scene:'ch3Sock'},
  {id:'ch3-r2',map:'reeds',at:[1,1,16,21],when:{...CH3,flag:'ch3-r1',notFlag:'ch3-tuts'},scene:'ch3Tangle'},
  {id:'ch3-wait',map:'reeds',at:[1,1,8,5],when:{...CH3,flag:'ch3-tuts',notFlag:'ch3-wait'},scene:'ch3Wait'},
  {id:'ch3-snag',map:'reeds',when:{...CH3,flag:'ch3-wait',notFlag:'ch3-snag'},scene:'ch3Snag'},
  {id:'ch3-hollow',map:'sundial',when:{...CH3,flag:'ch3-snag',notFlag:'ch3-hollow'},scene:'ch3Hollow'},
  {id:'ch3-pool',map:'sundial',at:[1,1,20,8],when:{...CH3,flag:'ch3-coin',notFlag:'ch3-pool'},scene:'ch3Pool'},
  {id:'ch3-after',map:'sundial',when:{...CH3,flag:{'battle:irongill':'win'},notFlag:'ch3-clear'},scene:'ch3AfterBoss'},
  {id:'ch3-end',map:'grands',when:{...CH3,flag:'ch3-clear',notFlag:'ch3-done'},scene:'ch3End'}
);
// The marsh holds still until its two story fights. Before Iron-Gill shows up, the pier has nothing to fight anyway.
HOLD_RULES.push(n=>STORY.chapter===3&&flag('ch3-tuts')!==true&&currentMap.id==='reeds');
// Sundial Hollow holds still until the hollow scene is over (ch3-coin).
HOLD_RULES.push(n=>STORY.chapter===3&&!flag('ch3-coin')&&currentMap.id==='sundial');

// C3b map changes. They check flags (not events), so they also hold after loading a save.
// The old reeds at the top left of the marsh: four reed tiles step aside once the Snag has moved.
function ch3OpenReeds() {
  const M=worlds.reeds; if(!M||M.reedsOpen) return;
  for(const [x,y] of [[3,1],[4,1],[3,2],[4,2]]) {
    const o=M.objectAt.get(key(x,y)); if(o) { M.objects.splice(M.objects.indexOf(o),1); M.objectAt.delete(key(x,y)); }
    tile(M,x,y,'boards');
  }
  M.reedsOpen=true; M.mini=null;
}
// Sundial Hollow's spillway drains at the end of the hollow scene (ch3-coin). On the painted plate (spec.drainOpen) only the
// painted stepping-stone crossing opens; without it the old rows 9 and 10 turn to mud.
function ch3DrainSpillway() {
  const M=worlds.sundial; if(!M||M.drained) return;
  if(M.spec&&M.spec.drainOpen) for(const [x,y] of M.spec.drainOpen) tile(M,x,y,'mud');
  else for(const y of [9,10]) for(let x=1;x<M.w-1;x++) tile(M,x,y,'mud');
  M.drained=true; M.mini=null;
}
STORY_WORLD.push(()=>{
  if(STORY.mode!=='full') return;
  if(flag('ch3-snag')===true) {
    ch3OpenReeds();
    // The Snag drifts off to the east shallows (its old spot was right in front of the boardwalk).
    const sn=worlds.reeds&&worlds.reeds.npcs.find(n=>n.monster==='snag');
    if(sn&&!sn.drifted&&!sn.held) { sn.drifted=true; sn.x=21; sn.y=4; sn.move=null; sn.home={x:21,y:4}; }
  }
  if(flag('ch3-coin')) ch3DrainSpillway();
  // Old Iron-Gill stays at the bottom of the Deep Pool until the party walks out to it, and goes back down after.
  const b=findMonster('irongill'); if(!b) return;
  const under=!flag('ch3-pool')||!!flag('ch3-release');
  if(under&&!b.sunk&&!b.fin) { b.sunk={x:b.x,y:b.y}; b.x=0; b.y=0; b.move=null; b.hidden=true; }
  else if(!under&&b.sunk) { b.x=b.sunk.x; b.y=b.sunk.y; b.sunk=null; b.hidden=false; }
});

// The fish coin caught in Old Iron-Gill's mustache (ch3Pool until the coin shakes loose in ch3AfterBoss). A stand-in drawn in code until
// the Library picture ch3-irongill-coin is approved: the painted fish coin (art/props/sundial/ch3_coin.webp) hanging in its whiskers.
STORY_PROPS.mcoin=(cx,y,a)=>{ const f=a.facing,dx=Math.round((f==='right'?1.1:f==='left'?-1.1:-.95)*T),x=cx+dx,yy=Math.round(y+T*.05),w=Math.round(T*.42);
  if(!PROPART.draw('sundial/ch3_coin',x,yy,{w,rot:-.25})) { ellipse(x,yy,w/2,w/2,'#e2b23c'); }
  if((Math.floor(elapsedTime*3)%5)===0) { rect(x+w/2-2,yy-w/2-3,2,5,'#fff6c0'); rect(x+w/2-4,yy-w/2-1,6,2,'#fff6c0'); } };
// Boppy's pepper jar, carried by Boppy, then by Old Iron-Gill (it has it in its mouth).
STORY_PROPS.jar=(cx,y)=>{ const yy=Math.round(y-8);
  rect(cx-5,yy-1,10,12,OUT); rect(cx-4,yy,8,10,'#e8f0e0'); rect(cx-4,yy+3,8,6,'#d94a3a'); rect(cx-2,yy+4,2,4,'#f48a5a'); rect(cx+1,yy+5,2,3,'#7aa05a');
  rect(cx-5,yy-3,10,3,OUT); rect(cx-4,yy-2,8,1,'#c9a85a'); rect(cx-3,yy+1,1,2,'#ffffff'); };

// Boppy catches his breath (story bible section 5, chapter 3 on). Walking with the family outdoors on Long Island he drifts
// a little further behind with every step (f.lag, a fractional distance in tiles, so he glides back instead of snapping).
// When he is BOPPY_WIND.max tiles behind, the whole party is forced to stop (movePlayer refuses, see partyHalted) until he
// has walked back up to within BOPPY_WIND.resume tiles. If Tom just stops, he catches up too. Only while he is the last follower.
// Tune: rate (tiles of drift per step, picked per stretch), max (tiles behind that stops the party), resume, catch (tiles per second).
const BOPPY_WIND={lag:0,halt:false,rate:.15,max:3,resume:.7,catchStep:.6,catchTime:.25,last:0,puff:0,say:0};
function boppyWindFollower() {
  if(STORY.mode!=='full'||STORY.chapter<3||!inParty(boppy)||!currentMap.outside||regionOf(currentMap)!=='le'||intro.active||battle.active) return null;
  const f=followers[followers.length-1]; return f&&f.member===boppy?f:null;
}
const LE_movePlayer_ch3=movePlayer;
movePlayer=function(dir) {
  const f=boppyWindFollower(),W=BOPPY_WIND;
  if(!f) { W.lag=0; W.halt=false; for(const x of followers) x.lag=0; return LE_movePlayer_ch3(dir); }
  if(W.halt) return false;   // the party waits for Boppy
  if(party.includes(grace)&&W.lag<W.max) {
    if(W.lag===0) W.rate=.12+Math.random()*.06;   // a new stretch: a slightly different drift each time
    W.lag=Math.min(W.max,W.lag+W.rate);
  }
  f.lag=W.lag;
  const ok=LE_movePlayer_ch3(dir);
  if(!ok) { W.lag=Math.max(0,W.lag-W.rate); f.lag=W.lag; return ok; }   // a blocked step does not count
  W.last=performance.now();
  if(W.lag>=W.max) { W.halt=true; W.say=performance.now()+1800; }
  return ok;
};
const LE_placeFollowers_ch3=placeFollowers;
placeFollowers=function() { BOPPY_WIND.lag=0; BOPPY_WIND.halt=false; return LE_placeFollowers_ch3(); };
STORY_WORLD.push(()=>{
  const W=BOPPY_WIND; if(W.lag<=0&&!W.halt) return;
  const f=boppyWindFollower(); if(!f) { W.lag=0; W.halt=false; return; }
  if(player.move||f.move) return;
  // Catch up when the party is halted, or when Tom has simply stopped for a moment.
  if(!W.halt&&performance.now()-W.last<650) return;
  W.lag=Math.max(0,W.lag-W.catchStep); f.lag=W.lag;
  if(W.halt&&W.lag<=W.resume) { W.halt=false; W.lag=Math.min(W.lag,W.resume); f.lag=W.lag; W.puff=performance.now()+900; }
  if(W.lag===0) W.puff=performance.now()+900;
  followerToSpot(f,followers.indexOf(f),W.catchTime);
});
STORY_MAPFX.push(time=>{
  // Props a follower carries in a scene (only monsters draw their own).
  for(const f of followers) if(f.carry&&STORY_PROPS[f.carry]&&!f.hidden) { const p=position(f); STORY_PROPS[f.carry](Math.round((p.x+.5)*T)+9,Math.round((p.y+1)*T-12),f); }
  const W=BOPPY_WIND,now=performance.now(); if(W.lag<1&&!W.halt&&now>W.puff) return;
  const f=boppyWindFollower(); if(!f||f.hidden) return;
  const p=position(f),cx=Math.round((p.x+.5)*T),top=Math.round(p.y*T)-14;
  for(let k=0;k<3;k++) { const ph=(time*1.6+k/3)%1; gfx.globalAlpha=(1-ph)*.85; ellipse(cx+10+ph*10,top+6-ph*16,2+ph*4,2+ph*3,'#ffffff'); }
  gfx.globalAlpha=1;
  if(now<W.say) { rect(cx-44,top-30,88,18,OUT); rect(cx-43,top-29,86,16,'#fff8e6'); rect(cx-3,top-12,6,4,OUT); rect(cx-2,top-13,4,3,'#fff8e6'); label('SLOW DOWN!',cx,top-26,'#2b2a26',2); }
});

// Tips for the marsh story fights and Old Iron-Gill.
TUTORIALS.ch3snag={tips:[
  {id:'goof',who:'*',text:'The Snag is slow and sleepy. Rose’s RASPBERRY goofs it easily, and Cozy hits work best. B Inspects it.'}]};
TUTORIALS.irongill={tips:[
  {id:'inspect',who:'*',text:'Old Iron-Gill is weak to Kinetic and Sparkle. His favorite kind moves: Boppy’s GRUMBLE and his 1970 story.'},
  {id:'belch',who:'*',when:()=>B2.foes.some(f=>f.boss&&f.intent&&f.intent.kind==='all'&&!f.shield),text:'PEPPER BELCH next turn hits everyone (see the turn ribbon). Heal right after it: Grace’s DANCE (▶︎) or a snack from the ▼ Bag.'},
  {id:'dive',who:['tom','boppy'],tombo:'boppy1',when:u=>B2.foes.some(f=>f.boss&&f.shield)&&b2TomboRows(u).some(r=>r.T.id==='boppy1'&&!r.why),text:'He\'s diving! ▲ ATTACK, TOMBO: You Hold the Net breaks his guard in one go.'},
  {id:'dive2',who:'*',when:()=>B2.foes.some(f=>f.boss&&f.shield),text:'He\'s diving for a DEEP DIVE. Break his guard first: 2 Splash or Kinetic hits, or any Tombo.'}]};
// Tips for the two marsh fights.
TUTORIALS.ch3sock={
  setup() { B2.heart=Math.max(B2.heart,30); b2Render(); },
  tips:[
    {id:'grumble',who:'boppy',dir:'right',text:'Boppy’s GRUMBLE (▶︎): he complains about his stomach. A whole row hits 30% softer and goes after Boppy, who guards. The marsh LOVES a good grumble (lots of Warmth).'},
    {id:'inspect',who:'*',text:'Socks are weak to Cozy and Sparkle, and shrug off Splash. B, or the portrait in the middle, Inspects one.'},
    {id:'tombo',who:['tom','boppy'],tombo:'boppy1',when:u=>b2TomboRows(u).some(r=>r.T.id==='boppy1'&&!r.why),text:'▲ ATTACK, TOMBO: You Hold the Net. Tom holds the net, Boppy scoops up everybody. It hits every enemy and they all go soft.'}]};
TUTORIALS.ch3tangle={
  // Boppy already has a little heartburn from that pickled pepper he almost ate.
  setup() { const b=B2.party.find(p=>p.id==='boppy'); if(b) { b.burn=Math.max(b.burn||0,2); } b2Render(); },
  tips:[
    {id:'burn',who:'boppy',dir:'right',when:u=>(u.burn||0)<3,text:'See the ●●○ on Boppy’s card? That\'s his Heartburn. GRUMBLE, then every hit he takes while guarding adds a pip. At 3, watch out.'},
    {id:'roar',who:'boppy',dir:'up',when:u=>(u.burn||0)>=3,text:'HEARTBURN! Boppy’s next attack lets out the Warden’s Counter-Roar: whoever hit him last loses its turn. ▲ Attack, Cap Swat.'},
    {id:'slow',who:'*',when:()=>b2LiveParty().some(p=>p.st&&p.st.slow),text:'Slowed: that one acts later on the turn ribbon for a while. Grace’s DANCE heals everybody in the meantime.'}]};

// ======================================================================================================
// CHAPTER 4: Backlot Bedlam. Sal flies Tom to LA (storyTripSteps sets chapter 4). TNB has a wardrobe job at Sunset Gold
// Studios (east end of Downtown). Party: Tom, TNB (locked in by the scene), Nara. Everyone else stays on Long Island.
// Flags, in story order: ch4-sal (Sal's line), ch4-goal (TNB at the cab stand, heart-kiss; TNB joins), ch4-nara (Nara
// joins on the porch), ch4-gate (the rack is gone), ch4-snack (optional: the one snack Nara eats, Heart-Trace),
// ch4-fetch (Nara's fetch finds the tag; the hydrant), ch4-main (Cue Card Crab), ch4-west (Clapper Snapper),
// ch4-ny (Boom Mic Moth), ch4-sets (Stage 7 opens), ch4-stage, ch4-rigseq (the boxes switched on so far), ch4-rig (the
// rig is fixed; the catwalk comes down), ch4-boss, battle:directorscut ('win'), ch4-clear (the rack is back), ch4-done.
// ======================================================================================================
const CH4={mode:'full',chapter:4};
const ch4Kiss=()=>({call:()=>{ const t=sceneActor('tnb'); if(t) { kiss={npc:t,start:elapsedTime}; sfx.kiss(); } }});
const CH4_AFTER=(lost,lines)=>[
  {if:()=>lost(),then:[{heal:true},{talk:'TNB',lines:['Cut. Reset. Back to one. Everybody gets a touch-up.']}],else:[]},
  ...lines,
  {if:()=>flag('ch4-main')&&flag('ch4-west')&&flag('ch4-ny')&&!flag('ch4-sets'),then:[
    {flag:'ch4-sets'}, {call:()=>{ sfx.thud(); sfx.levelChime(); }},
    {talk:'Kiki',lines:['(on the radio) ...kkkt... Stage 7! The big door just unlocked itself! From the INSIDE! Is that bad? That feels bad.']},
    {talk:'TNB',lines:['All three sets are clear, and Stage 7 just unlocked itself. That\'s where the fog came from, so that\'s where my rack is.']},
    {toast:'Goal: Soundstage 7, the big door at the top of the Backlot.',time:4.5}],else:[]}
];

// 1. Downtown, right off the plane: TNB is waiting at the cab stand on his lunch break. The kiss. Tom tells him about the fish in the air and
// Deedee's rule, and TNB hangs a laminated VISITOR lanyard on him (story-ch04.md scene 1). TNB joins.
SCENES.ch4Arrive=[
  {flag:'ch4-goal'},
  {join:'tnb',quiet:true}, {hide:'tnb'},
  {place:'tnb',at:[28,21],dir:'left'}, {show:'tnb'},
  {talk:'TNB',lines:['Well, well, well...'],voice:[['tnb','greet',0,'Well, well, well...']]},
  {walk:'tnb',to:routeBeside('tnb'),speed:.2},
  {face:'tom',dir:'left'},
  ch4Kiss(),
  {talk:'TNB',lines:['Look who flew in for my big day. I\'m on a forty-minute lunch. I spent thirty of it on the Metro.']},
  {talk:'Tom',lines:['Then we have ten minutes! I\'ll take all ten. I have so much to tell you.']},
  {trace:'tnb-hello4'}, {hearts:'tom'},
  {talk:'Tom',lines:['A fish on Long Island jumped out of the water and froze in the air, inside one of those orange blocks. It\'s still hanging up there!']},
  {talk:'TNB',lines:['It\'s just hanging in the air? Babe! That\'s a flying fish!','And he\'s got more air time than you do.']},
  {talk:'Tom',lines:['Nobody has more air time than me. He\'s seven feet up. I was at thirty-six thousand.']},
  {talk:'Tom',lines:['And my mother made a rule. Nobody in the family goes anywhere alone, and that goes for Los Angeles too.']},
  {talk:'TNB',lines:['Nobody in the family. Does that count me?']},
  {talk:'Tom',lines:['You were the first one I thought of.']},
  {talk:'TNB',lines:['Then it\'s a good thing I got you this.']},
  {call:()=>sfx.pickup()}, {ch4Reveal:'visitor'}, {pose:'tom',f:'c4t_visitor',mid:'tom'},
  {talk:'Tom',lines:['A lanyard! With my name on it! It\'s LAMINATED!']},
  {talk:'TNB',lines:['Of course it\'s laminated. I wanted this to last.']}, {pose:'tom'},
  {talk:'Tom',lines:['Do I have to give it back?']},
  {talk:'TNB',lines:['Never. Where I go, you go. That\'s Deedee\'s rule. So stick close, babe, and don\'t leave me hanging like that fish.']},
  {talk:'TNB',lines:['Big shoot today. BACKLOT BEDLAM. Car chases, a saloon, a fake New York. I have forty costumes on one rack, and every single one is steamed.',
    'Also, Olivia dropped Nara at your place again. Family trip to the desert. She\'s been howling at your front door since nine.']},
  {talk:'Tom',lines:['Then we get Nara. Then I watch you be very important. I\'m not joking.']},
  {talk:'TNB',lines:['Very, very important. I have a lanyard. And now so do you.']},
  {party:{lock:['tom','tnb']}},
  {toast:'Goal: pick up Nara at Tom’s house (3468) in Jefferson Park, south of Downtown.',time:4.5}
];
// 2. Jefferson Park: Nara sees Tom from the porch two blocks away, howls, runs, three laps, leans. TNB clips the only spare badge on her collar.
SCENES.ch4Nara=[
  {flag:'ch4-nara'},
  {pose:'nara',f:'c4n_howl',mid:'nara'}, {call:()=>{ sfx.bark&&sfx.bark(); sfx.bark&&sfx.bark(.2); }}, {wait:.9}, {pose:'nara'},
  {walk:'Nara',to:routeBeside('Nara'),speed:.1,onStep:i=>{ if(i%4===0) sfx.bark&&sfx.bark(); }},
  {hearts:'tom'}, {call:()=>sfx.thud&&sfx.thud()},
  {talk:'Tom',lines:['Hi. Hi. Yes. I know. I was gone FOREVER. It was six days.']},
  {join:'nara'},
  {talk:'TNB',lines:['She\'s coming to set. I already asked. Nobody said yes, but nobody said no fast enough.']},
  {talk:'Tom',lines:['She has to come. Nobody goes anywhere alone. Does she get a lanyard?']},
  {talk:'TNB',lines:['I only had one spare badge.']},
  {call:()=>sfx.pickup()},
  {talk:'Tom',lines:['It says STUNT DOUBLE. Whose stunt double is she?']},
  {talk:'TNB',lines:['The horse\'s.']},
  {hearts:'nara'},
  {talk:'Tom',lines:['Nara! You\'re in the movies!']},
  {toast:'Goal: Sunset Gold Studios, the gate at the east end of Downtown.',time:4.5}
];
// 3. Studio Gate: the rack is gone after a huge flash, and the shoot is about to collapse. Tom hears "flash" and his stomach drops.
SCENES.ch4Gate=[
  {flag:'ch4-gate'},
  {talk:'Ray',lines:['Sunset Gold Studios. Closed set. Name?']},
  {talk:'TNB',lines:['Ray, it\'s me. Wardrobe. I left eighty minutes ago. You waved.']},
  {talk:'Tom',lines:['Hello, Ray. I\'m Tom. I\'m a visitor. It says so right here.']},
  {talk:'Ray',lines:['I wave at everybody. That\'s the job. Go on in.']},
  {talk:'Tom',lines:['He didn\'t even look at it.']},
  {talk:'TNB',lines:['He never looks. But you held it up beautifully.']},
  {walk:'Kiki',to:routeBeside('Kiki'),speed:.14},
  {talk:'Kiki',lines:['TNB! TNB! The rack! Rack two! It\'s GONE.']},
  {talk:'TNB',lines:['Gone? It\'s a rack. It has wheels. It doesn\'t have ambitions.']},
  {talk:'Kiki',lines:['It was right there in Stage 7. Then there was a HUGE flash, and the fog machine turned itself on, and the lights went out, and things started CLAPPING.']},
  {talk:'Tom',lines:['A flash! What kind of flash?']},
  {talk:'Kiki',lines:['I thought it was lightning for the storm scene. We don\'t HAVE a storm scene!']},
  {walk:'Dana',to:routeBeside('Dana'),speed:.2},
  {talk:'Dana',lines:['I\'m Dana Park, the director, and this is my first feature. Without the costumes we can\'t shoot, and without a shoot there\'s no movie.',
    'And the Backlot is full of little grumpy things. One of them ate a cue card. One of them is clapping at the horse.']},
  {talk:'Tom',lines:['I\'ve seen grumpy things like that! On my street, and at my parents\' pond. They always show up right after a flash.']},
  {talk:'Dana',lines:['You\'ve seen them before? Wonderful. You\'re hired.']},
  {talk:'Tom',lines:['I\'m hired! I\'ve been a visitor for one hour!']},
  {talk:'TNB',lines:['Babe. Forty costumes. I steamed every single one. By hand. While humming.']},
  {talk:'Tom',lines:['Then we go get them back. Nara, stay close. This is a professional environment.']},
  {walk:'nara',to:()=>{ const p=findPath(currentMap,sceneActor('nara'),{x:15,y:12}); return p.length?p.map(q=>[q.x,q.y]):[]; },speed:.12},   // Nara is already at the snack table with her nose on the edge of it
  {toast:'Goal: the Backlot, north past the trailers. Find TNB’s rack.',time:4.5},
  {toast:'Tip: Toni at craft services (right) might have something picky Nara will actually eat.',time:4.5}
];
// 4. Optional: craft services. The one snack Nara will eat (talk to Toni or the table; data in ch4Crafty below).
SCENES.ch4Snack=[
  {flag:'ch4-snack'},
  {talk:'Toni',lines:['Plain roast chicken. No salt, no skin, no sauce. I keep it for the grips. They\'re also picky.']},
  {call:()=>{ sfx.pickup(); }}, {wait:.5},   // Nara takes it very gently, then swallows it whole, then sits again in case there is more
  {call:()=>{ sfx.splat&&sfx.splat(); }}, {pose:'nara',f:'c4n_sit',mid:'nara'}, {wait:.4},
  {hearts:'nara'}, {trace:'nara-snack'}, {call:()=>sfx.levelChime()},
  {talk:'TNB',lines:['She\'s never eaten anything that fast. Not even my shoe.']},
  {talk:'Toni',lines:['Here. For the road. Don\'t tell the grips.']}, {pose:'nara'},
  {give:'jerky'}, {give:'jerky'},
  {toast:'Toni slips you two Chicken Jerky. Nara watches the bag the whole time.',time:3.5}
];
// 5. The Backlot: Nara bolts after something shiny, meets the fire hydrant, and brings back a costume tag from rack two.
SCENES.ch4Fetch=[
  {flag:'ch4-fetch',value:'pending'},
  {face:'tom',dir:'up'},
  {talk:'TNB',lines:['The Backlot. Main Street up on the left, the Western street on the right, New York down on the left. All fake. All very expensive.']},
  {call:()=>{ sfx.bark&&sfx.bark(); }}, {pose:'nara',f:'c4n_alert',mid:'nara'}, {wait:.6}, {pose:'nara'},   // her ears go straight up: something shiny is skittering across New York
  {talk:'Tom',lines:['Nara. NARA. Don\'t...']},
  {walk:'nara',to:routeTo('nara',14,6),speed:.1,onStep:i=>{ if(i%3===0) sfx.bark&&sfx.bark(); }},
  {talk:'TNB',lines:['That\'s a closed set! She\'s not on the call sheet!']},
  {talk:'Tom',lines:['She\'s the stunt double! She has a badge!']},
  {face:'nara',dir:'down'},
  {wait:.5},
  {call:()=>{ const n=sceneActor('nara'); if(n) n.carry='tag'; sfx.pickup(); }},
  {hearts:'nara'}, {wait:.4},   // she gets VERY excited about the fire hydrant
  {call:()=>{ const n=sceneActor('nara'); if(n&&typeof naraPuddle==='function') naraPuddle(currentMap,n.x,n.y); sfx.splat&&sfx.splat(); }},
  {talk:'TNB',lines:['She peed on the hydrant. That hydrant is fiberglass. That hydrant is a PROP.']},
  {talk:'Tom',lines:['She doesn\'t know that. Let her have this.']},
  {walk:'nara',to:routeBeside('nara'),speed:.12},
  {face:'tom',dir:'left'},
  {call:()=>{ const n=sceneActor('nara'); if(n) n.carry=null; sfx.pickup(); sfx.splat&&sfx.splat(); }}, {pose:'nara',f:'c4n_tag',mid:'nara'}, {hearts:'nara'}, {wait:.7}, {pose:'nara'},   // she drops it at Tom's feet, very proud, very slobbery
  {talk:'TNB',lines:['That\'s a costume tag. That\'s MY tag. WARDROBE, RACK 2, HAND WASH ONLY. I underlined it twice.',
    'And it smells like grape fog juice. Only Stage 7 has a fog machine, so my rack must be in Stage 7.']},
  {talk:'Tom',lines:['You can tell it\'s grape from one sniff?']},
  {talk:'TNB',lines:['Babe. I\'d know grape anywhere. It\'s my favorite color and my favorite flavor.']},
  {talk:'Tom',lines:['Good girl. Professional environment, very good girl.']},
  {trace:'nara-fetch'},
  {flag:'ch4-fetch'},
  {talk:'TNB',lines:['Stage 7 is locked from the inside, though. And every set out here has one of those grumpy things on it, wrecking the shoot. The crew can\'t work like this.']},
  {talk:'Tom',lines:['Then we get them off the sets, one at a time: Main Street, the Western street and New York. After that we deal with Stage 7.']},
  {toast:'Goal: clear the three sets: the Western street (top left), New York (top right), and Main Street (the jungle set, right).',time:5}
];
// 6. The three sets. Each troublemaker was ordinary movie gear this morning and is now alive and far too bright; each is seen before anyone reacts.
SCENES.ch4Crab=[
  {flag:'ch4-main',value:'pending'},
  {walk:'Cue Card Crab',to:routeBeside('Cue Card Crab'),speed:.3},
  {toast:'The crab holds up a cue card. It says: GO AWAY.',time:2.8},
  {talk:'Tom',lines:['That crab is made of cue cards! And it\'s holding one up for us to read!']},
  {talk:'Cue Card Crab',lines:['Pinch. This is MY set. I hold up the lines. Every line. I hold up this one: GO AWAY.']},
  {talk:'TNB',lines:['Those are the neatest cue cards I\'ve ever seen. Is that calligraphy?']},
  {talk:'Cue Card Crab',lines:['...Don\'t try to be nice to me. Nobody is nice to me. I\'ll PINCH.']},
  {talk:'Tom',lines:['Excuse me, Mr. Crab. Do you have a card that says PLEASE COME IN?']},
  {toast:'The crab holds up a new card. It says: NO.',time:2.8},
  {talk:'TNB',lines:['Babe, I think we\'re on the wrong side of the cards.']},
  {battle:'cuecrab',tut:'ch4crab'},
  ...CH4_AFTER(()=>flag('battle:cuecrab')!=='win',[
    {flag:'ch4-main'},
    {talk:'TNB',lines:['Main Street is clear. The bank is safe. The pie is still foam.']}])
];
SCENES.ch4Clapper=[
  {flag:'ch4-west',value:'pending'},
  {call:()=>{ sfx.bonk&&sfx.bonk(); }},
  {walk:'Clapper Snapper',to:routeBeside('Clapper Snapper'),speed:.18},
  {talk:'Clapper Snapper',lines:['SNAP! Scene one, take one! SNAP! I go first! Nothing happens until I clap! SNAP!']},
  {talk:'Tom',lines:['He goes first? All right. Rules are rules. Where\'s my mark? I\'d like to stand on my mark.']},
  {talk:'TNB',lines:['Babe, you\'re not in the movie.']},
  {talk:'Tom',lines:['I have a lanyard!']},
  {battle:'clapper',tut:'ch4clapper'},
  ...CH4_AFTER(()=>flag('battle:clapper')!=='win',[
    {flag:'ch4-west'},
    {talk:'Tom',lines:['The Western street is clear. The horse can come out of its trailer now.']},
    {talk:'TNB',lines:['Stand down, Nara. The horse is doing his own stunts today.']}])
];
SCENES.ch4Moth=[
  {flag:'ch4-ny',value:'pending'},
  {call:()=>{ sfx.whoosh(); }},
  {walk:'Boom Mic Moth',to:routeBeside('Boom Mic Moth'),speed:.25},
  {talk:'Boom Mic Moth',lines:['Bzzz. I hear everything on this set. Everything. Your knees click, Tom.']},
  {talk:'Tom',lines:['That was UNCALLED for!'],voice:[['tom','hurt',0,'That was UNCALLED for!']]},
  {talk:'TNB',lines:['I like the click. That\'s how I know you\'re home.']},
  {talk:'TNB',lines:['Cover your ears, babe. When a boom mic screeches, nobody can get a word out.']},
  {battle:'boommoth',tut:'ch4moth'},
  ...CH4_AFTER(()=>flag('battle:boommoth')!=='win',[
    {flag:'ch4-ny'},
    {talk:'TNB',lines:['New York is clear. It never looked better. It\'s plywood.']}])
];
// 7. Soundstage 7: dark, foggy, and the catwalk is up.
SCENES.ch4Stage=[
  {flag:'ch4-stage'},
  {talk:'TNB',lines:['Somebody killed the work lights. And look, the catwalk is up. You only raise a catwalk when you\'re hiding something up there.']},
  {talk:'Tom',lines:['The stage set is at the top. The rack is up there. I can smell the steamer.']},
  {talk:'Tom',lines:['It\'s very dark in here. Could you hold my lanyard?']},
  {talk:'TNB',lines:['I\'ve got your lanyard, babe.']},
  {talk:'TNB',lines:['The main light rig runs the catwalk motor. If I get power back to it, the catwalk comes down.',
    'Three junction boxes. They have to come up in the right order or the dimmer pops. The rig will tell us the order.']},
  {toast:'Goal: get the light rig working. Look at the rig (middle of the floor), then flip the three junction boxes in the right order.',time:5.5}
];
// 8. The rig works. TNB tapes the cable. The work lights bang on and the catwalk comes down. The hat scene (ch4Hat) follows on the floor.
SCENES.ch4Rig=[
  {flag:'ch4-rig'},
  {call:()=>{ sfx.levelChime(); }},
  {talk:'TNB',lines:['Blue, orange, red. And one strip of gaffer tape. Okay, two. Okay, four.']},
  {call:()=>{ sfx.thud(); sfx.whoosh(); }},
  {call:()=>{ ch4LowerCatwalk(); storyWorld(); }}, {wait:1.2},
  {talk:'Tom',lines:['You fixed a whole soundstage with tape! Can you fix my knees?']},
  {talk:'TNB',lines:['I fix everything with tape. You know this. Your kitchen drawer knows this.']},
  {trace:'tnb-rig'}, {hearts:'tnb'}
];
// 8b. The floor of Soundstage 7 with the lights on (story-ch04.md scene 8): a circle with no colour, TNB's table in it, and the hero cowboy hat
// frozen on its stand in a beach-ball-sized orange block. Tom knows the signs now. TNB moves the table; the block stays in the air.
// Drawn by drawStage7Spot (engine/plate.js): the grey circle is a stand-in made in code.
SCENES.ch4Hat=[
  {flag:'ch4-hat'},
  {call:()=>{ const m=currentMap.npcs.find(n=>n.monster==='extra'); if(m) { m.x=15; m.y=11; m.move=null; m.path=[]; } }},   // the trench-coat extra wanders off to the right so the floor is clear
  {place:'tom',at:[9,11],dir:'up'}, {place:'tnb',at:[8,11],dir:'up'}, {place:'nara',at:[10,11],dir:'up'},   // in a row below the table, all facing the block
  {cam:[9.2,9.6]}, {zoom:1.4,time:.7},
  {talk:'TNB',lines:['Hold on. One of the lights must still be out. That whole patch of floor is grey.']},
  {talk:'Tom',lines:['It\'s not the lights. Look up. Every one of them is on.']},
  {talk:'TNB',lines:['Then why is my table grey? And the floor? And my tape marks?']},
  {talk:'TNB',lines:['Babe. That\'s the hero hat. The cowboy wears it in every scene of the movie. And it\'s inside a big orange block!']},
  {talk:'Tom',lines:['It\'s just like the dragonfly, the lemon and the fish. And every one is bigger than the last.']},
  {talk:'TNB',lines:['Well, hats off to whoever did this. No, really. I can\'t get the hat off.']},
  {talk:'Tom',lines:['There\'s going to be a little round hole in the side.']},
  {face:'tom',dir:'up'}, {wait:.4},
  {talk:'Tom',lines:['There it is.']},
  {talk:'Tom',lines:['And there\'s going to be a burnt flashbulb on the floor, somewhere close.']},
  {pose:'tom',f:'c4t_kneel',mid:'tom'}, {call:()=>sfx.select&&sfx.select()}, {wait:.5}, {call:()=>sfx.select&&sfx.select()}, {wait:.4},   // he gets down on his knees (they click) and looks under the table
  {pose:'tom',f:'c4t_bulb',mid:'tom'}, {call:()=>sfx.pickup()}, {wait:.7}, {pose:'tom'},
  {talk:'TNB',lines:['You knew exactly where to look. Babe, how are you this good at it?']},
  {pose:'tom',f:'c4t_cross',mid:'tom'},
  {talk:'Tom',lines:['I\'ve had three practices. And I\'ve lost a pulling contest to a plum, a grapefruit and a watermelon. I\'m not pulling on a beach ball.']},
  {talk:'TNB',lines:['Then I\'ll just move the table.']},
  {pose:'tom'}, {pose:'tnb',f:'c4b_pull',mid:'tnb'}, {call:()=>ch4Table(1)}, {wait:1.1}, {pose:'tnb'},
  {talk:'TNB',lines:['I moved the table. The hat didn\'t come with it.']},
  {talk:'Tom',lines:['That\'s what the fish does!']},
  {talk:'TNB',lines:['I don\'t like it. Put the table back. I want the table back under it right now.']},
  {pose:'tnb',f:'c4b_pull',mid:'tnb'}, {call:()=>ch4Table(0)}, {wait:1.1}, {pose:'tnb'},
  {talk:'TNB',lines:['Thank you. That\'s better. That\'s a hat on a table. That\'s normal.']},
  {talk:'Tom',lines:['Hat: grey floor, orange block, round hole, burnt bulb. I\'m sending it to Amy for Grace. She keeps the list in her notebook.']},
  {talk:'TNB',lines:['Who brings a flashbulb onto a movie set? We have four hundred lights in here and not one of them is that.']},
  {call:()=>{ sfx.thud(); sfx.whoosh(); }}, {wait:.5},   // from the top of the stairs, a huge voice: "CUT!"
  {face:'tnb',dir:'up'},
  {talk:'TNB',lines:['That came from the stage set. And that\'s where the wheel tracks go.']},
  {zoom:1,time:.8}, {cam:null}, {flag:'ch4-hatdone'},
  {toast:'Goal: up the stairs to the stage set (top).',time:4.5}
];
// 9. The stage set: The Director's Cut, sitting on TNB's rack, wearing the gold coin on its beret. Boss fight.
SCENES.ch4Boss=[
  {flag:'ch4-boss'}, {call:()=>storyWorld()},
  {hide:'The Director’s Cut'},
  {walk:'tom',to:routeTo('tom',10,9),speed:.25}, {face:'tom',dir:'up'},
  {place:'tnb',at:[9,9],dir:'up'}, {place:'nara',at:[11,9],dir:'up'},
  {pose:'tnb',f:'c4b_shock',mid:'tnb'},
  {talk:'TNB',lines:['My rack. MY RACK. All forty. Still steamed. Oh, I could cry.']}, {pose:'tnb'},
  {call:()=>{ sfx.thud(); sfx.whoosh(); }},
  {show:'The Director’s Cut'}, {face:'The Director’s Cut',dir:'down'},
  {talk:'Tom',lines:['That megaphone is as big as a refrigerator! And it\'s sitting on your costumes!']},
  {talk:'The Director’s Cut',lines:['CUT! CUT! CUT! Who said you could walk onto my set? The blocking is WRONG.',
    'I\'ve been on this lot for forty years, and every bad take was yelled through ME. Nobody ever gets it right.',
    'This morning there was a big flash down on the floor. Now I\'m big enough to do my own yelling.',
    'So I took the costumes. With no costumes there\'s no take, and with no take there\'s no BAD take. It\'s perfect. It\'s my best work.']},
  {talk:'Tom',lines:['Excuse me, sir. Those are his costumes. He steamed all forty by hand. While humming.']},
  {talk:'TNB',lines:['Babe. It\'s a megaphone in a beret. It has notes.']},
  {talk:'TNB',lines:['And look at the beret. That\'s a gold coin.']},
  {talk:'The Director’s Cut',lines:['That\'s my AWARD. I found it on the floor. Forty years on this lot, and it\'s my first one.']},
  {call:()=>{ sfx.bark&&sfx.bark(); }}, {face:'nara',dir:'up'}, {wait:.3},   // Nara growls at the megaphone: a very small growl, very serious
  {talk:'Tom',lines:['This is a closed set. And you\'re not on the call sheet.']},
  {talk:'Tom',lines:['We are. We have lanyards.']},
  {battle:'directorscut',tut:'directorscut'},
  {if:()=>flag('battle:directorscut')!=='win',then:[
    {heal:true},
    {if:()=>B3_CH_ON(4),then:[
      {talk:'TNB',lines:['Back to one, everybody. Touch-ups.','Babe, when it winds up CUT, have Tom step in front, or break its pips to cancel it. Then we tell it great take.']}],else:[
      {talk:'TNB',lines:['Back to one, everybody. Touch-ups.','Babe, when it says CUT, put WARDROBE on whoever is next. When it braces, Popcorn Jump. Or just tell it GREAT TAKE. Three times.']}]},
    {toast:'Face The Director’s Cut and press A to try again. Everyone is healed.',time:5}],else:[]}
];
// 10. After the boss (won in the scene, or on a retry with A): the megaphone is told "great take", gives its award to TNB for best costumes.
SCENES.ch4AfterBoss=[
  {flag:'ch4-clear'},
  {call:()=>{ sfx.levelChime&&sfx.levelChime(); }},
  {if:()=>!!flag('kind:directorscut'),then:[
    {talk:'The Director’s Cut',lines:['...Great take. Nobody has ever said that to me. Forty years. Not once.','I think I\'d like to hear it again. Somewhere quiet. On a shelf.']},
    {talk:'The Director’s Cut',lines:['If I can get a "great take", somebody else should get the award. Best costumes. It goes to the skinny one with the tape.']},
    {call:()=>{ sfx.whoosh(); sfx.pickup(); }}, {wait:.4}],else:[
    {talk:'The Director’s Cut',lines:['Fine. FINE. That’s a wrap. On me. I\'m going back in the prop closet.']},
    {call:()=>{ sfx.pickup(); sfx.thud&&sfx.thud(); }}, {wait:.4},
    {talk:'TNB',lines:['Finders keepers. I\'m calling it best costumes.']}]},
  {give:'hatcoin'}, {pose:'tnb',f:'c4b_toss',mid:'tnb'}, {wait:.6}, {pose:'tnb',f:'c4b_thanks',mid:'tnb'},
  {talk:'TNB',lines:['I\'ve never won anything! I\'d like to thank my steamer. I\'d like to thank my tape.',
    'And I\'d like to thank my babe, who flew two thousand four hundred and seventy-five miles to watch me work.']},
  {talk:'Tom',lines:['He said the right number!']}, {pose:'tnb'},
  {ch4Reveal:'coin'},
  {talk:'Tom',lines:['It has a cowboy hat on it. Rose has a dragonfly, I have a lemon, and my father has a fish.']},
  {talk:'TNB',lines:['And now I have a hat. Babe, I love my award. I don\'t love that there are four of them.']},
  {face:'nara',dir:'up'},   // Nara sits in front of TNB and stares at the coin, tail sweeping
  {talk:'TNB',lines:['It\'s not a frisbee, Nara. It\'s an award.']},
  {talk:'The Director’s Cut',lines:['The lighting was too flat. Nobody asked me. But it was.']},
  {finale:'directorscut'},
  {call:()=>{ setFlag('ch4-wrap'); storyWorld(); sfx.whoosh(); }},
  {talk:'TNB',lines:['Forty. I counted. I\'m going to count again. Forty.']},
  {talk:'TNB',lines:['Help me push. This thing has four wheels and four opinions.']},
  {toast:'Goal: wheel the rack back to the Studio Gate. Dana is waiting. (Down the stairs, past the grey circle.)',time:5}
];
// 10b. The hat in its block is still on the floor as they push the rack past it: TNB takes the identical backup hat off the rack.
SCENES.ch4Backup=[
  {flag:'ch4-backup'},
  {talk:'TNB',lines:['The hero hat is still stuck in there. Good thing wardrobe always has a double.']},
  {pose:'tnb',f:'c4b_hat',mid:'tnb'}, {call:()=>sfx.pickup()}, {wait:.4},
  {talk:'Tom',lines:['A backup hat! You\'re the most prepared man I know. And I set two alarms for everything.']},
  {talk:'TNB',lines:['I always keep one under my hat.']}, {pose:'tnb'},
  {toast:'Goal: wheel the rack back to the Studio Gate. Dana is waiting.',time:4.5}
];
// 11. Studio Gate: the wrap party. Chapter complete. A second lanyard, TNB's pun, Amy's text and the photo for the plane.
SCENES.ch4End=[
  {flag:'ch4-done',value:'pending'},
  {walk:'Dana',to:routeBeside('Dana'),speed:.2},
  {talk:'Dana',lines:['The rack! The costumes! We can shoot! We\'re shooting! That\'s a WRAP on today, everybody!']},
  {call:()=>{ sfx.levelChime(); }},
  {talk:'Kiki',lines:['WRAP PARTY AT CRAFTY! Toni made a cake! It\'s shaped like a clapper! It\'s not clapping!']},
  {talk:'Dana',lines:['TNB, the studio wants you to have this. Gold-plated. It\'s the steamer from the lot’s very first wardrobe department.']},
  {give:'n_steamer'}, {pose:'tnb',f:'c4b_steamer',mid:'tnb'},
  {toast:'TNB gets a new Signature Tool: the Golden Garment Steamer (POW +4, WARMTH +7). Equip it in the menu.',time:4.5},
  {talk:'TNB',lines:['I\'m going to cry. I\'m not going to cry. I\'m a professional. I\'m crying a little.']}, {pose:'tnb'},
  {talk:'Tom',lines:['You\'re a professional. A crying professional. I\'m so proud of you.']},
  {talk:'TNB',lines:['Two awards in one day, babe. I\'m on a hot steam streak.']},
  {talk:'Dana',lines:['And crew jackets. Wrap Party Jackets. Only the crew gets one. You\'re crew now. Even the stunt double.']},
  {give:'wrapjacket'},
  {toast:'New outfit: the Wrap Party Jacket. Purple satin. Anyone can wear it.',time:4},
  {call:()=>sfx.pickup()}, {ch4Reveal:'crew'}, {pose:'tom',f:'c4t_crew',mid:'tom'},
  {talk:'Tom',lines:['A second lanyard! I have TWO lanyards!']},
  {pose:'tom'},
  {talk:'TNB',lines:['You know what this whole day was? A real steam-ulating experience.']},
  {talk:'Tom',lines:['Steam-ulating! I flew two thousand four hundred and seventy-five miles for that pun.']},
  {talk:'TNB',lines:['Worth it?']},
  ch4Kiss(),
  {talk:'Tom',lines:['Worth it. Every mile. I\'d have flown them for zero puns.']},
  {call:()=>{ if(typeof naraPuddle==='function') { const n=sceneActor('nara'); if(n) naraPuddle(currentMap,n.x,n.y); } }}, {hearts:'nara'},   // Nara leans on both of them and leaves a tiny excited puddle
  {talk:'Toni',lines:['Not next to the cake! ...Fine. She\'s crew.']},
  {trace:'ch4-wrap'}, {hearts:'tom'},
  {call:()=>{ sfx.ding&&sfx.ding(); }}, {pose:'tom',f:'c4t_phone',mid:'tom'},
  {talk:'Tom',lines:['It\'s Amy. "Grace put the hat on page three. Also, parent-teacher conference night is Thursday. Thirty parents. I need backup. Bring snacks. And bring the good uncle."']},
  {talk:'TNB',lines:['You\'re the only uncle.']},
  {talk:'Tom',lines:['Which makes me the good one. By default. I\'ll take it.']}, {pose:'tom'},
  {talk:'TNB',lines:['Go. But nobody goes anywhere alone, so take my picture for the plane.']},
  {call:()=>sfx.pickup&&sfx.pickup()}, {ch4Reveal:'phone'},
  {talk:'Tom',lines:['That\'s the one I\'m looking at for six hours.']},
  {party:null},
  {fade:'out',time:.8}, {card:4,done:true,time:3.4}, {flag:'ch4-done'}, {fade:'in',time:.8},
  {save:true},
  {toast:'Chapter 4 complete! When you\'re ready, Sol at Angel City Cab Co. (downtown) flies you home for chapter 5.',time:6}
];
TRIGGERS.push(
  {id:'ch4-arrive',map:'blvd',when:{...CH4,notFlag:'ch4-goal'},scene:'ch4Arrive'},
  {id:'ch4-nara',map:'jpark',when:{...CH4,flag:'ch4-goal',notFlag:'ch4-nara',test:()=>!inParty(nara)},scene:'ch4Nara'},
  {id:'ch4-gate',map:'studio',when:{...CH4,flag:'ch4-nara',notFlag:'ch4-gate'},scene:'ch4Gate'},
  {id:'ch4-fetch',map:'backlot',when:{...CH4,flag:'ch4-gate',notFlag:'ch4-fetch',test:()=>inParty(nara)},scene:'ch4Fetch'},
  {id:'ch4-main',map:'backlot',at:[9,9,13,13],when:{...CH4,flag:'ch4-fetch',notFlag:'ch4-main'},scene:'ch4Crab'},
  {id:'ch4-west',map:'backlot',at:[0,5,9,7],when:{...CH4,flag:'ch4-fetch',notFlag:'ch4-west'},scene:'ch4Clapper'},
  {id:'ch4-ny',map:'backlot',at:[12,3,15,6],when:{...CH4,flag:'ch4-fetch',notFlag:'ch4-ny'},scene:'ch4Moth'},
  {id:'ch4-stage',map:'stage7',when:{...CH4,flag:'ch4-sets',notFlag:'ch4-stage'},scene:'ch4Stage'},
  {id:'ch4-hat',map:'stage7',when:{...CH4,flag:'ch4-rig',notFlag:'ch4-hat'},scene:'ch4Hat'},
  {id:'ch4-boss',map:'stageset',when:{...CH4,flag:'ch4-hat',notFlag:'ch4-boss'},scene:'ch4Boss'},
  {id:'ch4-after',map:'stageset',when:{...CH4,flag:{'battle:directorscut':'win'},notFlag:'ch4-clear'},scene:'ch4AfterBoss'},
  {id:'ch4-backup',map:'stage7',when:{...CH4,flag:'ch4-clear',notFlag:'ch4-backup'},scene:'ch4Backup'},
  {id:'ch4-end',map:'studio',when:{...CH4,flag:'ch4-clear',notFlag:'ch4-done'},scene:'ch4End'}
);
// The Backlot holds still until Nara's fetch; each set's troublemaker holds still until its story fight.
const CH4_SET_FLAG={cuecrab:'ch4-main',clapper:'ch4-west',boommoth:'ch4-ny'};
HOLD_RULES.push(n=>STORY.chapter===4&&currentMap.id==='backlot'&&(flag('ch4-fetch')!==true||(CH4_SET_FLAG[n.monster]&&flag(CH4_SET_FLAG[n.monster])!==true)));
// Soundstage 7's monsters hold still in the dark until the light rig is fixed (nobody can see anybody), and through the hat scene after it.
HOLD_RULES.push(n=>STORY.chapter===4&&currentMap.id==='stage7'&&(!flag('ch4-rig')||!flag('ch4-hatdone')));

// Map changes. They check flags (not events), so they also hold after loading a save.
// The catwalk up to the stage set in Soundstage 7 comes down once the rig is fixed: the gate on the stairs (data/maps-la.js stage7 gates)
// opens on the flag ch4-rig, so there is no tile to change on the painted map.
function ch4LowerCatwalk() {
  const M=worlds.stage7; if(!M||M.catwalkDown) return;
  M.catwalkDown=true; M.mini=null;
}
STORY_WORLD.push(()=>{
  if(STORY.mode!=='full') return;
  if(flag('ch4-rig')) ch4LowerCatwalk();
  // Nara waits on Tom's porch until she joins.
  if(STORY.chapter===4&&!flag('ch4-nara')&&typeof NARA_NPC!=='undefined') {
    if(inParty(nara)) setFlag('ch4-nara');
    else if(!NARA_NPC.porch4&&worlds.jpark.npcs.includes(NARA_NPC)) { const d=houseById.tomhouse.door; Object.assign(NARA_NPC,{x:d.x,y:d.y+1,facing:'down',path:[],move:null,idle:1e9,porch4:true}); }
  }
  if(NARA_NPC&&NARA_NPC.porch4&&flag('ch4-nara')&&NARA_NPC.idle>1e8) NARA_NPC.idle=1;
  // The Director's Cut stays out of sight until the party walks onto the set, and leaves after.
  const b=findMonster('directorscut'); if(!b) return;
  const under=STORY.chapter<4||(STORY.chapter===4&&!flag('ch4-boss'))||!!flag('ch4-wrap');
  if(under&&!b.sunk&&!b.fin) { b.sunk={x:b.x,y:b.y}; b.x=0; b.y=0; b.move=null; b.hidden=true; }
  else if(!under&&b.sunk) { b.x=b.sunk.x; b.y=b.sunk.y; b.sunk=null; b.hidden=false; }
});

// The light rig puzzle. Junction boxes switched on in the order of the gels on the rig (blue, amber, red). A wrong box
// trips the dimmer and everything goes off again. Progress is kept in the flag ch4-rigseq.
const CH4_RIG_ORDER=['blue','amber','red'];
const ch4Seq=()=>(flag('ch4-rigseq')||'').split(',').filter(Boolean);
function ch4BoxOn(c) { return typeof flag==='function'&&(!!flag('ch4-rig')||ch4Seq().includes(c)); }
function ch4Box(o) {
  if(STORY.mode!=='full'||STORY.chapter!==4||!flag('ch4-stage')||flag('ch4-rig')) return false;
  const seq=ch4Seq();
  if(seq.includes(o.jbox)) { openDialog(o.name,['It\'s already on. The little light is lit.']); return true; }
  const right=CH4_RIG_ORDER[seq.length]===o.jbox;
  // Close-up of the box (closeup10): the switch is thrown on screen first (full with an A THROW button the first time, quick and automatic after), then the old outcome runs.
  const outcome=()=>{
    setFlag('ch4-boxcu',true);
    if(!right) {
      setFlag('ch4-rigseq',false); sfx.bump(); sfx.thud&&sfx.thud();
      openDialog('TNB',[seq.length?'POP. The dimmer tripped. Everything is off again.':'CLUNK. The switch flips, sparks, and flips right back.',
        pick(['Order matters, babe. Look at the gels on the rig. Left to right.','The rig tells us the order. The colors across the front.','Wrong one. The rig is the cheat sheet. Go look at it.'])]);
      return;
    }
    seq.push(o.jbox); setFlag('ch4-rigseq',seq.join(','));
    sfx.select(); sfx.ding&&sfx.ding();
    if(seq.length<CH4_RIG_ORDER.length) { openDialog(o.name,['CLICK. The switch holds. The little light comes on. '+(seq.length===1?'One down.':'Two down.')]); return; }
    playScene('ch4Rig');
  };
  const first=!flag('ch4-boxcu');
  if(!closeupSwitch('ch4',{color:o.jbox,right,quick:!first,onDone:outcome})) outcome();
  return true;
}
// Craft services: pick the one snack picky Nara will eat (Heart-Trace). Toni or the table.
const CH4_SNACKS=[
  {label:'A CHEESE DANISH',no:'Nara sniffs the danish. She looks at Tom like he has said something very hurtful.'},
  {label:'KALE CHIPS',no:'Nara licks one kale chip. She puts it on Tom’s shoe. Gently. On purpose.'},
  {label:'PLAIN ROAST CHICKEN',ok:true},
  {label:'A FANCY SLIDER',no:'Nara sniffs the slider. Too much sauce. She turns her whole body away from it.'}];
function ch4Crafty(n) {
  if(STORY.mode!=='full'||STORY.chapter!==4||!inParty(nara)||!flag('ch4-gate')||flag('ch4-snack')) return false;
  openChoice('Toni',['Craft services! Bagels, cheese sticks, licorice, coffee. And something for the dog?','Nara sits. Very polite. Very picky. What does she get?'],
    CH4_SNACKS.map(sn=>({label:sn.label,fn:()=>{ if(sn.ok) playScene('ch4Snack'); else { sfx.nope&&sfx.nope(); openDialog('Nara',[sn.no,'Toni: "Picky! I respect that. Try again."'],n); } }})),n);
  return true;
}
const LE_pressAction_ch4=pressAction;
pressAction=function() {
  if(!transition&&!intro.active&&!dialog.active&&!player.move&&STORY.mode==='full') {
    const t=facingTarget(),v=t&&t.value;
    if(t&&t.kind==='npc'&&v.crafty&&ch4Crafty(v)) return;
    if(t&&t.kind==='object'&&v.crafty) { const toni=currentMap.npcs.find(n=>n.crafty); if(ch4Crafty(toni||null)) return; }
    if(t&&t.kind==='object'&&v.jbox&&ch4Box(v)) return;
  }
  return LE_pressAction_ch4();
};
// TNB's costume tag, carried by Nara.
STORY_PROPS.tag=(cx,y)=>{ const yy=Math.round(y-6); rect(cx-5,yy-1,10,8,OUT); rect(cx-4,yy,8,6,'#f4f0e6'); rect(cx-3,yy+1,6,1,'#8a6aa0'); rect(cx-3,yy+3,4,1,'#8a6aa0'); rect(cx-1,yy-3,2,3,'#d94a3a'); };
// Soundstage 7 in the dark (until the rig is fixed): a pool of light around Tom. The fog machine room is always foggy.
STORY_MAPFX.push(time=>{
  const M=currentMap; if(M.id!=='stage7') return;
  // Fog in the fog machine corner (x 16 to 23, rows 3 to 12), drifting.
  for(let k=0;k<16;k++) { const n=hash(k,77),fx=16*T+((n%(7*T))+time*(8+k%4)*(k%2?1:-1)+7*T*4)%(7*T),fy=3*T+(n>>>9)%(9*T);
    gfx.globalAlpha=.32; ellipse(fx,fy,22+n%12,10+n%6,'#eef2f6'); }
  gfx.globalAlpha=1;
  if(flag('ch4-rig')) return;
  const p=position(player),px=(p.x+.5)*T,py=(p.y+.5)*T,c=gfx;
  const g=c.createRadialGradient(px,py,T*1.2,px,py,T*4.2); g.addColorStop(0,'rgba(8,9,14,0)'); g.addColorStop(1,'rgba(8,9,14,.82)');
  c.fillStyle=g; c.fillRect(0,0,M.w*T,M.h*T);
});

// Tips for the chapter 4 story fights and The Director's Cut.
TUTORIALS.ch4crab={
  setup() { B2.heart=Math.max(B2.heart,30); b2Render(); },
  tips:[
    {id:'praise',who:'*',dir:'down',care:1,text:'The crab is armored, but it really wants a compliment. ▼ Bag, then COMPLIMENT. It\'s free and fills its Warmth bar fast.'},
    {id:'inspect',who:'*',text:'Kinetic hits bounce off its shell. Splash and Chatter work. B Inspects it.'}]};
TUTORIALS.ch4clapper={tips:[
  {id:'first',who:'*',text:'The Clapper Snapper always goes first, and it\'s fast. Watch the turn ribbon: it shows up a lot.'},
  {id:'tombo',who:['tom','tnb'],tombo:'tnb1',when:u=>b2TomboRows(u).some(r=>r.T.id==='tnb1'&&!r.why),text:'▲ ATTACK, TOMBO: Popcorn Jump. Cozy, on every enemy. Clappers hate Cozy.'}]};
TUTORIALS.ch4moth={tips:[
  {id:'silence',who:'*',when:u=>!!u.st.silenced,text:'Silenced (MUTED): only the free basic move under ▲ Attack works for a couple of turns. The special, any Tombo and the ▼ Bag still work.'},
  {id:'moth',who:'*',text:'The moth is weak to Splash and Kinetic. Nara’s ▲ Jump Up is Kinetic.'}]};
TUTORIALS.directorscut={tips:[
  {id:'cut',who:'*',when:()=>B2.foes.some(f=>f.boss&&f.intent&&f.intent.kind==='cut'),text:'CUT! is coming (on the ribbon). Whoever is next loses their turn. TNB’s WARDROBE makes them Fresh: CUT! can\'t touch them.'},
  {id:'take',who:'*',dir:'down',care:1,text:'It\'s never once heard "great take." ▼ Bag, GREAT TAKE! Say it three times and it gives up happy. Anyone can say it.'},
  {id:'heal',who:'*',when:()=>B2.foes.some(f=>f.boss&&f.intent&&f.intent.kind==='heal'),text:'Take Two is coming: it\'ll heal itself. Hit it hard now.'},
  {id:'wrap',who:['tom','tnb'],tombo:'tnb1',when:u=>B2.foes.some(f=>f.boss&&f.shield)&&b2TomboRows(u).some(r=>r.T.id==='tnb1'&&!r.why),text:'It\'s bracing for THAT’S A WRAP. ▲ ATTACK, TOMBO: Popcorn Jump smashes the guard in one go.'},
  {id:'wrap2',who:'*',when:()=>B2.foes.some(f=>f.boss&&f.shield),text:'It\'s bracing for THAT’S A WRAP on everyone. Break its guard: any Tombo, or 3 Cozy hits (TNB’s Kiln Door Policy breaks it at once).'}]};

// ======================================================================================================
// CHAPTER 5: Parent-Teacher Conference of Doom. Sol flies Tom home (storyTripSteps sets chapter 5). Conference night at
// Long Island Elementary (east of the Square). Party: Tom, Grace, Rose and Amy (locked in by the scene). TNB and Nara stay
// in LA; Deedee bakes; Boppy rests.
// Flags, in story order: ch5-sol (Sol's line), ch5-goal (Amy joins in the Square; tombo:amy1), ch5-pruitt (the
// schoolyard), ch5-hall (the glitter trail; the hallway wakes up), ch5-snack (optional: Deedee's plate in the staff
// fridge, Heart-Trace), ch5-art (Tardy Bell), ch5-music (Glitter Glue), ch5-gym (Dodgeball Dread), ch5-clock-art,
// ch5-clock-music, ch5-clock-gym (set to 7:00), ch5-clocks (the Cafetorium opens), ch5-boss, battle:redpen ('win'),
// ch5-clear (the sheet is back, with a gold coin), ch5-wrap (the pen leaves), ch5-done (the parking lot).
// ======================================================================================================
const CH5={mode:'full',chapter:5};
const CH5_ROOMS=[{c:'art',name:'Art room',mon:'tardybell'},{c:'music',name:'Music room',mon:'glitterglue'},{c:'gym',name:'Gym',mon:'dodgeball'}];
const CH5_AFTER=(lost,lines)=>[
  {if:()=>lost(),then:[{heal:true},{talk:'Amy',lines:['Up! Everybody up! Walk it off. Hydrate. We go again.']}],else:[]},
  ...lines
];

// 1. The Square, right after the girls' welcome: Amy, two iced coffees, a clipboard and a binder with tabs. Amy joins.
SCENES.ch5Arrive=[
  {flag:'ch5-goal'},
  {join:'amy',quiet:true}, {hide:'amy'},
  {place:'amy',at:spotNear(4),dir:'up'}, {show:'amy'},
  {talk:'Amy',lines:["TOM. Oh, thank goodness."]},
  {walk:'amy',to:routeBeside('amy'),speed:.12,onStep:i=>{ if(i%2===0) sfx.run(); }},
  {talk:'Amy',lines:["Two iced coffees. Both mine. Here, have one. That's how much I need you tonight."]},
  {call:()=>sfx.pickup()}, {ch5Reveal:'coffees'},
  {talk:'Tom',lines:["You're sharing your iced coffee? Amy, you never even shared your Halloween candy!"]},
  {talk:'Amy',lines:["You get one coffee and one binder. Don't get used to it."]},
  {call:()=>sfx.pickup()}, {ch5Reveal:'binder'}, {pose:'tom',f:'c5t_hug',mid:'tom'},
  {talk:'Tom',lines:["It has TABS! Color-coded tabs! Amy, this is the nicest thing you've ever done for me."]},
  {pose:'tom'},
  {talk:'Amy',lines:["Tab one is the schedule. Tab two is the thirty parents. Tab three is what to do if one of them cries."]},
  {talk:'Tom',lines:["What's tab four?"]},
  {talk:'Amy',lines:["Tab four was empty until recess. Then there was a huge flash on the playground. Now the bells ring whenever they feel like it and every clock says a different time."]},
  {talk:'Tom',lines:["A flash! Amy, that's how it starts every single time!"]},
  {talk:'Grace',lines:["I was THERE, Tata! Moss kicked the kickball, there was a big flash, and the ball never came down!"]},
  {talk:'Rose',lines:["Then we had indoor recess. Indoor recess is the worst recess."]},
  {talk:'Amy',lines:["And the sign-up sheet got up off the table and ran away."]},
  {talk:'Grace',lines:["Ran off? Like, RAN? On legs?"]},
  {talk:'Amy',lines:["On little paper legs! I watched it go! I teach second grade. I've seen everything, and I've never seen THAT."]},
  {talk:'Tom',lines:["Does tab four say what to do about a sheet of paper with legs?"]},
  {talk:'Amy',lines:["Tab four says \"Ask Tom.\" I wrote it in pen."]},
  {talk:'Amy',lines:["I told Principal Pruitt this morning that something would go wrong tonight. I called it."]},
  {talk:'Tom',lines:["I told TNB on Tuesday. I called it first."]},
  {talk:'Amy',lines:["You can't call it from California!"]},
  {trace:'amy-coffee'}, {hearts:'tom'},
  {flag:'tombo:amy1'},
  {party:{lock:['tom','grace','rose','amy']}},
  {if:()=>!B3_CH_ON(5),then:[{toast:'New Tombo: I Called It! (Tom + Amy). In battle, it is inside ▲ ATTACK.',time:3.5}],else:[{toast:'New Tombo skin: I Called It! (Tom + Amy). It shows when they fire a Full Super Tag Team.',time:3.5}]},
  {talk:'Rose',lines:["Mom. Mom. Are we going to SCHOOL? At NIGHT? That's the best thing that ever happened."]},
  {talk:'Amy',lines:["Everybody is coming. I have a clipboard, and I'm not afraid to use it."]},
  {talk:'Tom',lines:["And I have a binder! I'm bound to be useful."]},
  {talk:'Amy',lines:["Was that a pun? Did TNB teach you that?"]},
  {talk:'Tom',lines:["I'm filling in for him while he's in Los Angeles."]},
  {toast:'Goal: Long Island Elementary, through the gate at the east end of the Square.',time:4.5}
];
// 2. The schoolyard: the bell, Clara, the VISITOR sticker, Principal Pruitt, and Clara's dad.
SCENES.ch5Pruitt=[
  {flag:'ch5-pruitt'},
  {walk:'tom',to:routeTo('tom',5,8),speed:.2},
  {call:()=>sfx.ding()}, {wait:.7}, {call:()=>sfx.ding()}, {wait:.6}, {call:()=>{ sfx.ding(); }}, {wait:.5},
  {spawn:{name:'Clara',look:'pip',at:[7,8],dir:'down'}},
  {spawn:{name:'Mrs. Kowalski',look:'kowalski',at:[8,8],dir:'left'}},
  {talk:'Grace',lines:["That's Clara. She's in my class. Hi, Clara."]},
  {talk:'Clara',lines:["Hi, Grace. I'm waiting for my dad."]},
  {talk:'Mrs. Kowalski',lines:["Pickup was at five thirty. He called and said ten minutes. That was forty minutes ago."]},
  {talk:'Clara',lines:["He's coming. He just works far away a lot."]},
  {talk:'Rose',lines:["You can have a gummy worm while you wait. Tata's boyfriend sent them."]},
  {talk:'Clara',lines:["...Thank you."]},
  {walk:'Principal Pruitt',to:routeBeside('Principal Pruitt'),speed:.2},
  {talk:'Principal Pruitt',lines:["Mrs. Gregori! Thank goodness. And you brought the whole family."]},
  {talk:'Amy',lines:["Principal Pruitt, this is my brother Tom. He's seen things like this four times already. He's our expert."]},
  {talk:'Tom',lines:["Hello. I hear your bells are haunted."]},
  {talk:'Tom',lines:["Do visitors get a lanyard here? I have two already."]},
  {talk:'Principal Pruitt',lines:["Visitors get a sticker."]},
  {call:()=>sfx.pickup()}, {pose:'tom',f:'c5t_sticker',mid:'tom'},
  {talk:'Tom',lines:["A sticker! Amy, where's your sticker?"]},
  {talk:'Amy',lines:["I work here, Tom."]},
  {talk:'Tom',lines:["So you don't get one. I'm so sorry. That must be hard."]}, {pose:'tom'},
  {talk:'Principal Pruitt',lines:["Not haunted. Grumpy. Thirty-one years in this building. I know the difference."]},
  {talk:'Principal Pruitt',lines:["Ever since that flash at recess, the bells ring at random and the clocks in the hall all say different times. And the sign-up sheet got up off the table and walked into the school.",
    "The Cafetorium doors run on the bell system, and the bells run on the hallway clocks.","Until the clocks are right, those doors won't open, and thirty parents are on their way."]},
  {talk:'Grace',lines:["Doors don't just not open. That's not how doors work."]},
  {talk:'Principal Pruitt',lines:["So please set every clock in the hall to exactly seven o'clock. Not seven-thirty, and not six-fifty-nine. Seven."]},
  {talk:'Tom',lines:["Exactly seven. Amy, I like this man."]},
  {talk:'Rose',lines:["Tata. A school. At NIGHT. With MONSTERS, probably."]},
  {talk:'Tom',lines:["Stay close, everybody. This is a professional learning environment."]},
  // alvarez: he comes in from the east along row 9 and stops at (9,9), beside Clara and clear of Mrs. Kowalski (8,8). From the west he
  // spawned on Amy (2,9), walked through Grace (4,9) and stopped on Principal Pruitt (6,8).
  {spawn:{name:'Man in the long coat',look:'vance',at:[14,9],dir:'left'}},
  {walk:'Man in the long coat',to:[[13,9],[12,9],[11,9],[10,9],[9,9]],speed:.3,onStep:i=>{ if(i%2===0) sfx.run(); }},
  {face:'Man in the long coat',dir:'left'}, {face:'Clara',dir:'right'},
  {talk:'Clara',lines:["You said five thirty."]},
  {talk:'Man in the long coat',lines:["I know, sweetheart. I'm sorry. I'm here now."]},
  {wait:.8},
  {walk:'Man in the long coat',to:[[10,9],[11,9],[12,9],[13,9],[14,9],[14,10],[15,10]],speed:.25},
  {walk:'Clara',to:[[7,9],[8,9],[9,9],[10,9],[11,9],[12,9],[13,9],[14,9],[14,10],[15,10]],speed:.25},
  {despawn:'Clara'}, {despawn:'Man in the long coat'}, {despawn:'Mrs. Kowalski'},
  {talk:'Amy',lines:["That's Clara's dad. He's the last one here every single day. But he always comes."]},
  {toast:'Goal: the kickball field, through the playground gate (east side of the yard). Then the school doors, at the top.',time:5.5}
];
// 3. The kickball field: six cones, a grey circle, the orange block in the air, a burnt flashbulb on second base.
SCENES.ch5Field=[
  {flag:'ch5-field'},
  {walk:'tom',to:routeTo('tom',18,9),speed:.2}, {face:'tom',dir:'up'},
  {place:'amy',at:[17,9],dir:'right'}, {place:'grace',at:[18,8],dir:'down'}, {place:'rose',at:[17,10],dir:'up'},
  {talk:'Amy',lines:["There it is. I put six cones around it. I didn't know what else to do. Cones are what we have."]},
  {talk:'Rose',lines:["The ball is in the SKY! And a SHOE!"]},
  {talk:'Grace',lines:["That's Moss's sneaker. Moss kicked so hard that it flew off, and then the flash got the ball and the shoe together. Moss had to hop to the bus."]},
  {talk:'Tom',lines:["Moss really put a best foot forward. And it never came back."]},
  {talk:'Amy',lines:["That's two. I'm counting."]},
  {talk:'Tom',lines:["It's as big as a washing machine! The hat in Los Angeles was only as big as a beach ball. They keep getting bigger!"]},
  {talk:'Amy',lines:["The grass under it is grey. Second base is grey. Tom, I do recess duty every day, and I have never had to write THAT up."]},
  {talk:'Tom',lines:["It hangs there by itself, like the fish and the hat. TNB pulled a whole table out from under the hat and it didn't drop an inch."]},
  {talk:'Amy',lines:["Nobody touch it. There's a form for this and I don't know which one."]},
  {pose:'tom',f:'c5t_flip',mid:'tom'}, {wait:.8},
  {talk:'Tom',lines:["It's not in the binder. I checked all four tabs."]},
  {pose:'tom',f:'c5t_over',mid:'tom'},
  {talk:'Amy',lines:["What are you doing?"]},
  {talk:'Tom',lines:["It's in case it falls. This is a three-inch binder, Amy."]},
  {pose:'tom'},
  {talk:'Tom',lines:["There's going to be a little round hole in the side. Grace, I'll spot you."]},
  {hide:'grace'}, {pose:'tom',f:'c5t_lift',mid:'tom'}, {wait:1.2},
  {talk:'Grace',lines:["Round hole! It's right under the sneaker. I'm not touching it, Mom. I'm LOOKING."]},
  {pose:'tom'}, {show:'grace'}, {place:'grace',at:[18,8],dir:'down'},
  {flag:'tombo:grace2'},   // Uncle Spotter Toss unlocks here: Tom lifts Grace to look (chapter 5)
  {if:()=>!B3_CH_ON(5),then:[{toast:'New Tombo: Uncle Spotter Toss (Tom + Grace). 50% HEART.',time:3.2}],else:[{toast:'New Tombo skin: Uncle Spotter Toss (Tom + Grace). It shows when they fire a Full Super Tag Team.',time:3.5}]},
  {talk:'Tom',lines:["And there's going to be a burnt flashbulb close by."]},
  {walk:'tom',to:[[19,9]],speed:.2}, {pose:'tom',f:'c4t_bulb',mid:'tom'}, {call:()=>sfx.pickup()},   // jykk: Tom holds up the bulb
  {talk:'Tom',lines:["Second base."]},
  {pose:'tom'},
  {talk:'Amy',lines:["How did you know that?"]},
  {talk:'Tom',lines:["I've had four practices. I still have the one from the movie studio in my pocket."]},
  {talk:'Amy',lines:["You're walking around with burnt light bulbs in your pocket? Mom has a drawer for those!"]},
  {talk:'Grace',lines:["Kickball: grey grass, orange block, round hole, burnt bulb. Page four."]},
  {talk:'Amy',lines:["That's five. Three here, and two out where you live. Tom, who is doing this?"]},
  {talk:'Tom',lines:["I don't know. Nobody knows. But every time, there's a flash, and then things wake up."]},
  {call:()=>{ sfx.ding(); }}, {wait:.6},
  {talk:'Amy',lines:["Then let's go see what woke up in my school."]},
  {toast:'Goal: into the school (the front doors, at the top).',time:4.5}
];
// 4. The hallway: every clock is wrong. Rose finds the glitter trail; Grace reads the room numbers.
SCENES.ch5Hall=[
  {flag:'ch5-hall',value:'pending'},
  {call:()=>{ sfx.ding(); }},
  {talk:'Tom',lines:["...Every clock in this hall says a different time."]},
  {talk:'Amy',lines:["That one says four. That one says nine. That one is going BACKWARDS. I teach time, Tom. This is personal."]},
  {talk:'Tom',lines:["Don't worry, Amy. We'll fix every one of them. It's about time."]},
  {talk:'Amy',lines:["Three."]},
  {talk:'Rose',lines:["Tata! Tata! SPARKLY FOOTPRINTS!"]},
  {face:'rose',dir:'up'},
  {talk:'Rose',lines:["Little paper feet. With glitter. They go EVERYWHERE."]},
  {talk:'Grace',lines:["I can read the doors. Room One is ART. Room Two is MUSIC. Room Three is the GYM.",
    "The gym isn't a room. It's a gym. It has a number anyway."]},
  {talk:'Grace',lines:["The footprints go into all three rooms and out again, and then east to the Cafetorium. The sign-up sheet went that way."]},
  {talk:'Amy',lines:["Girls. That's excellent detective work. Gold stars. Both of you."]},
  {trace:'sisters-trail'}, {hearts:'rose'},
  {talk:'Tom',lines:["Then we clear the monsters out of Art, Music and the Gym. After each room, we set its hallway clock to seven o'clock.","When all three are right, the Cafetorium opens."]},
  {flag:'ch5-hall'},
  {toast:'Goal: clear the Art room, the Music room and the Gym (top). After each, set its hallway clock to 7:00.',time:5.5},
  {toast:'Tip: the staff room (bottom left) has a fridge. Rose is hungry.',time:4}
];
// 4. Optional: the staff fridge. Which one is not somebody's lunch? (data in ch5Fridge below).
SCENES.ch5Snack=[
  {flag:'ch5-snack'},
  {talk:'Grace',lines:['FOR EVERYONE, LOVE DEEDEE. That\'s Deedee’s handwriting! Everyone means us!']},
  {call:()=>sfx.pickup()},
  {talk:'Rose',lines:['Apple muffins! Deedee brings the teachers APPLE MUFFINS?']},
  {talk:'Mr. Halverson',lines:['Every conference night. Twelve years. It\'s the only reason Gary shows up.']},
  {talk:'Amy',lines:['She never told me that. Of course she never told me that.']},
  {talk:'Tom',lines:['To the moon and back. And apparently to the staff room.']},
  {hearts:'grace'}, {trace:'deedee-plate'}, {call:()=>sfx.levelChime()},
  {heal:true},
  {talk:'Mr. Halverson',lines:['Take some for the road. Don\'t tell Gary.']},
  {give:'picnic'},
  {toast:'Everyone is healed. Mr. Halverson slips you a Picnic Basket.',time:3.5}
];
// 6. The three rooms. A troublemaker in each one, shown before anyone reacts.
SCENES.ch5Art=[
  {flag:'ch5-art',value:'pending'},
  {call:()=>sfx.ding()},
  {walk:'Tardy Bell',to:routeBeside('Tardy Bell'),speed:.2,onStep:()=>sfx.ding()},
  {talk:'Amy',lines:["That bell is HOPPING! Tom! It has a FACE!"]},
  {talk:'Tom',lines:["That's what they do! I've been telling you on the phone for weeks!"]},
  {talk:'Amy',lines:["You also told me a hill sneezed on you!"]},
  {talk:'Tom',lines:["It DID!"]},
  {talk:'Tardy Bell',lines:["DING! You're LATE! Everybody is late! I ring and I ring and nobody is ever on time!"]},
  {talk:'Amy',lines:["I've never been late in my life. Not once. Not even when I was born. I was early."]},
  {talk:'Tardy Bell',lines:["...DING. Prove it."]},
  {talk:'Tom',lines:["Excuse me, Mr. Bell. I set two alarms for everything. Does that ring a bell?"]},
  {talk:'Amy',lines:["Four."]},
  {battle:'tardybell',tut:'ch5bell'},
  ...CH5_AFTER(()=>flag('battle:tardybell')!=='win',[
    {flag:'ch5-art'},
    {talk:'Grace',lines:["Tata, listen. The clock outside the Art room stopped spinning."]},
    {toast:'The Art room clock (in the hall, beside the Art door) can be set now.',time:4}])
];
SCENES.ch5Music=[
  {flag:'ch5-music',value:'pending'},
  {walk:'Glitter Glue',to:routeBeside('Glitter Glue'),speed:.3,onStep:()=>sfx.splat()},
  {talk:'Glitter Glue',lines:["Squelch. I glued the piano. I glued the xylophone. I glued a recorder to a tuba. It's ART."]},
  {talk:'Rose',lines:["Tata, it's SPARKLY. I love it. I hate it. I love it."]},
  {talk:'Grace',lines:["You can't glue a xylophone. That's not how xylophones work."]},
  {talk:'Tom',lines:["Stay close, everybody. We have to stick together."]},
  {talk:'Amy',lines:["Five. And glitter never comes out, Tom. Never."]},
  {battle:'glitterglue',tut:'ch5glue'},
  ...CH5_AFTER(()=>flag('battle:glitterglue')!=='win',[
    {flag:'ch5-music'},
    {talk:'Rose',lines:["The glitter footprints stop here! And over there. And on Tata."]},
    {call:()=>sfx.ding()},
    {talk:'Amy',lines:["LAAAAA! The piano works!"]},
    {talk:'Grace',lines:["Mom. Inside voice."]},
    {talk:'Amy',lines:["That WAS my inside voice."]},
    {talk:'Tom',lines:["That's the big note from the end of act one! Keep going, I know the next part!"]},
    {call:()=>{ sfx.levelChime(); sfx.ding(); }}, {wait:.5}, {call:()=>{ sfx.levelChime(); }}, {wait:.4},
    {talk:'Rose',lines:["Now there are TWO of them."]},
    {toast:'The Music room clock (in the hall, beside the Music door) can be set now.',time:4}])
];
SCENES.ch5Gym=[
  {flag:'ch5-gym',value:'pending'},
  {call:()=>sfx.bonk&&sfx.bonk()},
  {walk:'Dodgeball Dread',to:routeBeside('Dodgeball Dread'),speed:.15,onStep:()=>sfx.bonk&&sfx.bonk()},
  {talk:'Dodgeball Dread',lines:["BOING. Everybody against the wall. Nobody picks me first. Nobody EVER picks me first."]},
  {talk:'Amy',lines:["Oh, I remember you. Fourth grade. You and me. Every Friday."]},
  {talk:'Tom',lines:["Amy was the scariest kid in dodgeball. They had to make a rule about her."]},
  {talk:'Amy',lines:["The Rivituso Rule. No throwing at the teacher. It's still painted on the wall."]},
  {battle:'dodgeball',tut:'ch5dodge'},
  ...CH5_AFTER(()=>flag('battle:dodgeball')!=='win',[
    {flag:'ch5-gym'},
    {talk:'Amy',lines:["You know I was terrified of that thing? Every Friday. That's why I threw so hard."]},
    {talk:'Tom',lines:["I know. You threw one at me at Thanksgiving. I was holding a pie."]},
    {talk:'Amy',lines:["You caught the pie, though."]},
    {talk:'Tom',lines:["I caught the pie."]},
    {trace:'amy-dodgeball'}, {hearts:'amy'},
    {toast:'The Gym clock (in the hall, beside the Gym door) can be set now.',time:4}])
];
// 7. All three clocks say seven: one bell, right on time. The Cafetorium doors open.
SCENES.ch5Clocks=[
  {flag:'ch5-clocks'},
  {call:()=>{ sfx.ding(); }}, {wait:1.1},
  {talk:'Amy',lines:["Seven o'clock exactly. On my watch too."]},
  {call:()=>{ ch5OpenCafe(); storyWorld(); sfx.thud(); sfx.levelChime(); }},
  {talk:'Principal Pruitt',lines:["(on the intercom) ...ksssh... Attention, please. The Cafetorium doors are OPEN. Parents, please wait in the hall. There's something in the Cafetorium.",
    "Mrs. Gregori’s brother, please go into the Cafetorium. Thank you. ...ksssh."]},
  {talk:'Amy',lines:["The footprints go in there. The sign-up sheet must be in there."]},
  {talk:'Grace',lines:["And the something."]},
  {toast:'Goal: the Cafetorium, at the east end of the hall.',time:4.5}
];
// 8. The Cafetorium: The Red Pen, Amy's own pen, grading the sign-up sheet on the stage. Boss fight.
SCENES.ch5Boss=[
  {flag:'ch5-boss'}, {call:()=>storyWorld()},
  {hide:'The Red Pen'},
  {walk:'tom',to:routeTo('tom',9,6),speed:.25}, {face:'tom',dir:'up'},
  {place:'amy',at:[10,6],dir:'up'}, {place:'grace',at:[8,6],dir:'up'}, {place:'rose',at:[11,6],dir:'up'},
  {talk:'Grace',lines:["There! The sign-up sheet! On the podium!"]},
  {talk:'Rose',lines:["It's covered in RED."]},
  {call:()=>{ sfx.thud(); sfx.whoosh(); }},
  {show:'The Red Pen'}, {face:'The Red Pen',dir:'down'},
  {talk:'Amy',lines:["That's MY red pen! I dropped my clipboard at recess when the flash went off, and when I picked it up the pen was gone!"]},
  {talk:'Tom',lines:["Amy, your pen is as tall as a door! And it's wearing glasses!"]},
  {talk:'The Red Pen',lines:["Click. Wrong. Wrong. Wrong. Every name on this sheet is written wrong.",
    "Kowalski has a W. Delgado has a G. Gregori has TWO Rs, and nobody ever writes them neatly."]},
  {talk:'Amy',lines:["That's the conference sign-up sheet. Thirty parents are waiting for it."]},
  {talk:'The Red Pen',lines:["I have marked a hundred thousand wrong answers in this school. Every quiz, every spelling test and every crooked line.",
    "But nobody ever grades ME, and nobody ever writes NEAT next to MY work. So tonight I'm grading the grown-ups."]},
  {talk:'Tom',lines:["Amy, he's the mean judge! Like on our shows!"]},
  {talk:'Amy',lines:["There's always a mean judge. And he always cries in the finale."]},
  {talk:'The Red Pen',lines:["At recess there was a big flash, and now I'm big enough to grade everybody. I made the bells and the clocks wrong so that everybody would be late. Late is late. Points off."]},
  {talk:'The Red Pen',lines:["And YOU. With the binder. Tab three is crooked."]},
  {talk:'Tom',lines:["It is NOT crooked!"]},
  {pose:'tom',f:'c5t_flip',mid:'tom'}, {wait:.9},
  {talk:'Tom',lines:["...It's a little crooked."]}, {pose:'tom'},
  {talk:'Rose',lines:["Tata, it's a PEN. With GLASSES."]},
  {talk:'Rose',lines:["And it has a gold star on its clip!"]},
  {talk:'The Red Pen',lines:["That's the only gold star in this school that isn't a sticker. I found it in the grass. I'm saving it for one perfect paper. There has never been one."]},
  {talk:'Amy',lines:["I'm going to count to three, and you're going to put the sheet down. One."]},
  {talk:'Tom',lines:["That's her teacher voice. I'd listen."]},
  {battle:'redpen',tut:'redpen'},
  {if:()=>flag('battle:redpen')!=='win',then:[
    {heal:true},
    {if:()=>B3_CH_ON(5),then:[
      {talk:'Amy',lines:["Up. Everybody. Walk it off.","Tom, when it winds up SEE ME, step in front of them. When it puts its red pen up, mix it up: two of us, two different moves, in the same round.","Then we tell it that its handwriting is nice."]}],else:[
      {talk:'Amy',lines:["Up. Everybody. Walk it off.","Tom, when it says SEE ME, step in front of them. Grace, use Squishy on anyone it circles. And somebody tell it that its handwriting is nice.","If we say it three times, I think it'll calm down."]}]},
    {toast:'Face The Red Pen and press A to try again. Everyone is healed.',time:5}],else:[]}
];
// 9. After the boss (won in the scene, or on a retry with A): the pen gives Amy its gold star. Conference night.
SCENES.ch5AfterBoss=()=>[
  {flag:'ch5-clear'},
  {call:()=>{ sfx.levelChime&&sfx.levelChime(); }},
  ...(flag('kind:redpen')?[
    {talk:'The Red Pen',lines:["...Nice handwriting. Nobody has ever said that. A hundred thousand papers. Not once.","I fixed the spelling. And I gave everyone a gold star. In red. It's the only color I have."]},
    {talk:'Amy',lines:["The mean judge cried in the finale. I called it."]},
    {talk:'The Red Pen',lines:["Mrs. Gregori. When an answer is wrong, you write \"good try\" next to my X. I always thought that was silly. It isn't."]},
    {talk:'The Red Pen',lines:["One perfect paper. This is for you."]},
    {call:()=>sfx.pickup()}, {give:'kickcoin'},
    {talk:'Amy',lines:["I got a gold star! Wait until Mom sees this. I'm her favorite this year, so my picture goes on the front of the Christmas tree."]}]:[
    {talk:'The Red Pen',lines:["Click. Fine. FINE. Pencils down. I'm going back in my cup."]},
    {call:()=>sfx.pickup()}, {give:'kickcoin'},
    {talk:'Amy',lines:["It dropped its gold star on my clipboard. I'm keeping it. Wait until Mom sees this. I'm her favorite this year, so my picture goes on the front of the Christmas tree."]}]),
  {finale:'redpen'},
  {talk:'Tom',lines:["Mom calls me her favorite son every single time I walk in the door!"]},
  {talk:'Amy',lines:["You're her ONLY son, Tom."]},
  {ch5Reveal:'coin'},
  {talk:'Grace',lines:["It's a gold coin, Mom. It has a kickball on it."]},
  {talk:'Tom',lines:["Rose has a dragonfly. I have a lemon. Boppy has a fish and TNB has a cowboy hat. And now you have a kickball."]},
  {talk:'Amy',lines:["Five coins and five orange blocks. Grace, put it on the list."]},
  {talk:'Grace',lines:["It's already on the list."]},
  {pose:'tom',f:'c5t_chest',mid:'tom'}, {call:()=>sfx.pickup()}, {wait:.8},
  {talk:'Tom',lines:["Thank you! That's been bothering me for ten whole minutes."]}, {pose:'tom'},
  {call:()=>{ setFlag('ch5-wrap'); storyWorld(); sfx.whoosh(); }},
  {talk:'Amy',lines:["...It's going to my desk. Of course it's going to my desk."]},
  {talk:'Grace',lines:["The sign-up sheet! It's a bit crumpled. But every name is spelled right."]},
  {talk:'Rose',lines:["Mom, can I keep it? I'll keep it inside Lamby."]},
  {talk:'Amy',lines:["It stays on my clipboard. Not inside Lamby."]},
  {fade:'out',time:.6},
  {spawn:{name:'Principal Pruitt',look:'pruitt',at:[12,6],dir:'left'}},
  {spawn:{name:'Mr. Delgado',look:'delgado',at:[11,7],dir:'up'}},
  {fade:'in',time:.6},
  {talk:'Principal Pruitt',lines:["You got the sheet back, and the bells and the clocks are working! Parents, come on in! Conference night is ON!"]},
  {fade:'out',time:.8}, {wait:.8}, {call:()=>{ sfx.pickup(); sfx.ding(); }}, {wait:.6}, {fade:'in',time:.8},
  {talk:'Mr. Delgado',lines:["She said my son is KIND!"]},
  {talk:'Tom',lines:["A parent is crying! Tab three! I know this one!"]},
  {pose:'tom',f:'c5t_read',mid:'tom'}, {wait:.9},
  {talk:'Tom',lines:["\"Tissue first. Then a cookie.\""]},
  {call:()=>sfx.pickup()}, {pose:'tom'},
  {talk:'Mr. Delgado',lines:["Thank you. That's a very good binder."]},
  {talk:'Tom',lines:["I KNOW!"]},
  {talk:'Principal Pruitt',lines:["Mrs. Gregori. Best conference night in thirty-one years. Not one parent cried. Well. Mr. Delgado. Happy tears.",
    "This is for you. My Golden Stopwatch. Thirty-one Field Days. It's never once stopped early."]},
  {give:'a_stopwatch'},
  {toast:'Amy gets a new Signature Tool: the Golden Stopwatch (POW +5, WARMTH +6). Equip it in the menu.',time:4.5},
  {talk:'Amy',lines:["Principal Pruitt, I can't take this.","...I'm taking it. Thank you."]},
  {talk:'Amy',lines:["Thirty parents, and the only one who cried was happy. Tom, that was better than a season finale."]},
  {talk:'Tom',lines:["And nobody flipped a table!"]},
  {talk:'Amy',lines:["I had a tab ready for that."]},
  {talk:'Principal Pruitt',lines:["And Field Day shirts. Staff shirts. You're all staff now. Even the small loud ones."]},
  {give:'fielddaytee'},
  {toast:'New outfit: the Field Day Tee. GO SNAILS. Anyone can wear it.',time:4},
  {despawn:'Principal Pruitt'}, {despawn:'Mr. Delgado'},
  {toast:'Goal: walk Amy out to her minivan, in the schoolyard parking lot.',time:4.5}
];
// 10. The schoolyard at night: Justin texts, the block is still up there, Tom keeps the binder. Chapter complete.
SCENES.ch5End=[
  {flag:'ch5-done',value:'pending'},
  {walk:'tom',to:routeTo('tom',12,6),speed:.2}, {face:'tom',dir:'down'},
  {place:'amy',at:[11,6],dir:'down'}, {place:'grace',at:[13,6],dir:'down'}, {place:'rose',at:[12,7],dir:'up'},
  {talk:'Amy',lines:["Thirty conferences. One gold star. One very well-behaved pen."]},
  {call:()=>sfx.ding()},
  {talk:'Amy',lines:["Oh. A text. From Justin.","\"Heard it went great. Proud of you. Stuck at work till nine. Save me some casserole.\" With a little heart."]},
  {talk:'Grace',lines:["Dad used the heart! He only uses the heart on special days!"]},
  {talk:'Amy',lines:["Girls. Did we save some casserole for Daddy?"]},
  {talk:'Rose',lines:["...Define save."]},
  {walk:'tom',to:routeTo('tom',18,9),speed:.2}, {face:'tom',dir:'up'},
  {place:'amy',at:[17,9],dir:'right'}, {place:'grace',at:[18,8],dir:'down'}, {place:'rose',at:[17,10],dir:'up'},
  {talk:'Rose',lines:["The ball is STILL up there."]},
  {talk:'Tom',lines:["It's really hanging in there."]},
  {talk:'Amy',lines:["Six. I'm telling TNB."]},
  {talk:'Tom',lines:["He'll be so proud."]},
  {talk:'Amy',lines:["On Monday morning I have to explain that to the whole school."]},
  {talk:'Tom',lines:["I have two burnt flashbulbs in my pocket, and nobody can explain those to me."]},
  {talk:'Amy',lines:["Those go to Mom. She called me four times about her rule. Nobody goes anywhere alone."]},
  {talk:'Grace',lines:["I put all five on one page. Mine has a chart."]},
  {talk:'Tom',lines:["Can I have a copy for tab four?"]},
  {talk:'Grace',lines:["You can have a copy. The chart stays with me."]},
  {walk:'tom',to:routeTo('tom',6,12),speed:.2}, {face:'tom',dir:'left'},
  {place:'amy',at:[5,12],dir:'right'}, {place:'grace',at:[7,12],dir:'left'}, {place:'rose',at:[6,13],dir:'up'},
  {talk:'Amy',lines:["Everybody in the van. Tom, you too. You were a good uncle tonight. By a lot."]},
  {talk:'Tom',lines:["By default."]},
  {talk:'Amy',lines:["By a LOT. Take the compliment, Tom."]},
  {talk:'Tom',lines:["...Can I keep the binder?"]},
  {talk:'Amy',lines:["It's yours. I made it for you. Your name is on the spine."]},
  {talk:'Tom',lines:["My name is on the SPINE!"]},
  {trace:'ch5-wrap'}, {hearts:'amy'}, {call:()=>sfx.levelChime()},
  {party:null},
  {fade:'out',time:.8}, {card:5,done:true,time:3.4}, {flag:'ch5-done'}, {fade:'in',time:.8},
  {save:true},
  {toast:'Chapter 5 complete! When you\'re ready, Sal at Long Island Taxi Co. flies you to Los Angeles for chapter 6.',time:6}
];
TRIGGERS.push(
  {id:'ch5-goal',map:'town',when:{...CH5,notFlag:'ch5-goal'},scene:'ch5Arrive'},
  {id:'ch5-pruitt',map:'schoolyard',when:{...CH5,flag:'ch5-goal',notFlag:'ch5-pruitt'},scene:'ch5Pruitt'},
  {id:'ch5-field',map:'schoolyard',at:[16,8,20,10],when:{...CH5,flag:'ch5-pruitt',notFlag:'ch5-field'},scene:'ch5Field'},
  {id:'ch5-hall',map:'school',when:{...CH5,flag:'ch5-field',notFlag:'ch5-hall'},scene:'ch5Hall'},
  {id:'ch5-art',map:'school',at:[1,3,8,5],when:{...CH5,flag:'ch5-hall',notFlag:'ch5-art'},scene:'ch5Art'},
  {id:'ch5-music',map:'school',at:[10,3,17,5],when:{...CH5,flag:'ch5-hall',notFlag:'ch5-music'},scene:'ch5Music'},
  {id:'ch5-gym',map:'school',at:[19,2,28,5],when:{...CH5,flag:'ch5-hall',notFlag:'ch5-gym'},scene:'ch5Gym'},
  {id:'ch5-boss',map:'cafetorium',when:{...CH5,flag:'ch5-clocks',notFlag:'ch5-boss'},scene:'ch5Boss'},
  {id:'ch5-after',map:'cafetorium',when:{...CH5,flag:{'battle:redpen':'win'},notFlag:'ch5-clear'},scene:'ch5AfterBoss'},
  {id:'ch5-end',map:'schoolyard',when:{...CH5,flag:'ch5-clear',notFlag:'ch5-done'},scene:'ch5End'}
);
// The hallway holds still until the girls find the trail; each room's troublemaker holds still until its story fight.
const CH5_ROOM_FLAG={tardybell:'ch5-art',glitterglue:'ch5-music',dodgeball:'ch5-gym'};
HOLD_RULES.push(n=>STORY.chapter===5&&currentMap.id==='school'&&(flag('ch5-hall')!==true||(CH5_ROOM_FLAG[n.monster]&&flag(CH5_ROOM_FLAG[n.monster])!==true)));

// Map changes. They check flags (not events), so they also hold after loading a save.
// The Cafetorium doors (painted double doors, east end of the hall) open once the three clocks say seven.
function ch5OpenCafe() {
  const M=worlds.school; if(!M||M.cafeOpen) return;
  // The painted double doors (x 27 to 28, y 7 to 8): the locked-door object comes off and the two bottom tiles become exits.
  const o=M.objectAt.get(key(27,8));
  if(o) { M.objects.splice(M.objects.indexOf(o),1); for(const yy of [7,8]) for(const xx of [27,28]) M.objectAt.delete(key(xx,yy)); }
  for(const [x,sy] of [[27,6],[28,7]]) { opening(M,x,8,'cafetorium',{x:1,y:sy},'right','lino'); M.solid[8*M.w+x]=0; }
  M.cafeOpen=true; M.mini=null;
}
STORY_WORLD.push(()=>{
  if(STORY.mode!=='full') return;
  if(flag('ch5-clocks')||STORY.chapter>5) ch5OpenCafe();
  // The Red Pen stays out of sight until the party walks into the Cafetorium, and leaves after.
  const b=findMonster('redpen'); if(!b) return;
  b.mscale=1.5;   // drawn bigger on the stage (it is the boss)
  const under=STORY.chapter<5||(STORY.chapter===5&&!flag('ch5-boss'))||!!flag('ch5-wrap');
  if(under&&!b.sunk&&!b.fin) { b.sunk={x:b.x,y:b.y}; b.x=0; b.y=0; b.move=null; b.hidden=true; }
  else if(!under&&b.sunk) { b.x=b.sunk.x; b.y=b.sunk.y; b.sunk=null; b.hidden=false; }
});

// The hallway clocks. Each one spins until its room is cleared; then it can be set. Conferences are at seven.
function ch5ClockState(c) {
  if(typeof STORY==='undefined'||STORY.chapter>5||flag('ch5-clocks')||flag('ch5-clock-'+c)) return 'set';
  if(STORY.chapter===5&&flag('ch5-'+c)===true) return 'ready';
  return 'spin';
}
function ch5Clock(o) {
  if(STORY.mode!=='full'||STORY.chapter!==5||!flag('ch5-hall')) return false;
  const R=CH5_ROOMS.find(r=>r.c===o.clock); if(!R) return false;
  const st=ch5ClockState(o.clock);
  if(st==='set') { openDialog(o.name,['Seven o’clock. Right on time. Amy taps the glass, approvingly.']); return true; }
  if(st==='spin') { openDialog(o.name,['The hands spin around and around. Something in the '+R.name+' is making it go haywire.','Grace: "We have to clear the '+R.name+' first, Tata."']); return true; }
  // The hands have stopped: the close-up dial (data/closeup-ch5.js, engine/closeup.js DIAL mode). Only seven is right; a wrong time gets Amy's line.
  return closeupDial('ch5',{
    onWrong:(i,t)=>{ openDialog('Amy',[pick(['Conferences are at SEVEN, Tom. Seven.','Tom. Seven. I have said it eleven times today.','Principal Pruitt said seven. Seven sharp. Not '+t.label+'.'])]); },
    onRight:()=>{
      setFlag('ch5-clock-'+o.clock); sfx.ding&&sfx.ding();
      const n=CH5_ROOMS.filter(r=>flag('ch5-clock-'+r.c)).length;
      if(n>=3) { playScene('ch5Clocks'); return; }
      openDialog(o.name,['Click. Seven o’clock. The clock ticks normally for the first time in days.',n===1?'One clock down. Two to go.':'Two clocks down. One to go.']);
    }
  });
}
// The staff fridge: pick the one thing in it that is not somebody's lunch (Heart-Trace).
const CH5_FRIDGE=[
  {label:'A YOGURT THAT SAYS GARY',no:'It says GARY. Underlined twice. Under that: THIS MEANS YOU, GARY. Grace closes the fridge a little.'},
  {label:'A CONTAINER OF FISH',no:'Rose opens it. Rose closes it. Rose would like to go home now.'},
  {label:'A PLATE: FOR EVERYONE, LOVE DEEDEE',ok:true},
  {label:'A SAD DESK SALAD',no:'It\'s labeled TUESDAY. It\'s not Tuesday. It hasn\'t been Tuesday for a while.'}];
function ch5Fridge(o) {
  if(STORY.mode!=='full'||STORY.chapter!==5||!flag('ch5-hall')||flag('ch5-snack')) return false;
  openChoice('Staff fridge',['Every lunch in here has a name on it. Rose is hungry. Grace says the rules are the rules.','Which one is NOT somebody’s lunch?'],
    CH5_FRIDGE.map(f=>({label:f.label,fn:()=>{ if(f.ok) playScene('ch5Snack'); else { sfx.nope&&sfx.nope(); openDialog('Staff fridge',[f.no]); } }})));
  return true;
}
const LE_pressAction_ch5=pressAction;
pressAction=function() {
  if(!transition&&!intro.active&&!dialog.active&&!player.move&&STORY.mode==='full') {
    const t=facingTarget(),v=t&&t.value;
    if(t&&t.kind==='object'&&v.clock&&ch5Clock(v)) return;
    if(t&&t.kind==='object'&&v.fridge&&ch5Fridge(v)) return;
  }
  return LE_pressAction_ch5();
};
// Conference night: Long Island is dark outside until the chapter is over. Warm light spills from the doors.
const CH5_NIGHT_MAPS=['town','row','schoolyard'];
STORY_MAPFX.push(time=>{
  if(STORY.chapter!==5||flag('ch5-done')===true||!CH5_NIGHT_MAPS.includes(currentMap.id)) return;
  const M=currentMap,c=gfx;
  c.globalCompositeOperation='multiply'; rect(-T,-3*T,(M.w+2)*T,(M.h+4)*T,'#5a64a8'); c.globalCompositeOperation='source-over';
  const glow=(x,y,r,a)=>{ const g=c.createRadialGradient(x,y,2,x,y,r); g.addColorStop(0,'rgba(255,214,140,'+a+')'); g.addColorStop(1,'rgba(255,214,140,0)'); c.fillStyle=g; c.fillRect(x-r,y-r,r*2,r*2); };
  c.globalCompositeOperation='lighter';
  for(const h of M.houses||[]) if(h.door) glow((h.door.x+.5)*T,(h.door.y+.6)*T,T*2.2,.28);
  if(M.id==='town') glow(10.9*T,12.5*T,T*2.5,.18);
  if(M.id==='schoolyard') { glow(12*T,3.5*T,T*3.2,.3); glow(3.5*T,11.5*T,T*2,.1); }
  const p=position(player); glow((p.x+.5)*T,(p.y+.5)*T,T*2.6,.14);
  c.globalCompositeOperation='source-over';
  for(let k=0;k<14;k++) { const n=hash(k,55); if((Math.floor(time*1.5)+k)%7===0) continue; rect(n%(M.w*T),(n>>>9)%(3*T),2,2,'#fff6c0'); }
});

// Tips for the chapter 5 story fights and The Red Pen.
TUTORIALS.ch5bell={
  setup() { B2.heart=Math.max(B2.heart,30); b2Render(); },
  tips:[
    {id:'pep',who:'amy',dir:'left',text:'Amy’s PEP TALK (◀︎ WARMTH): everyone else’s next attack or heal is +50%. School monsters love a pep talk, too (lots of Warmth).'},
    {id:'tardy',who:'*',when:()=>b2LiveParty().some(p=>p.st.tardy),text:'Tardy: PEP -35%, so that person acts later on the turn ribbon. It wears off in a turn or two.'},
    {id:'tombo',who:['tom','amy'],tombo:'amy1',when:u=>b2TomboRows(u).some(r=>r.T.id==='amy1'&&!r.why),text:'▲ ATTACK, TOMBO: I Called It! Tom and Amy fight over the same monster, bump every enemy, and the party speeds up.'}]};
TUTORIALS.ch5glue={tips:[
  {id:'inspect',who:'*',text:'Glitter Glue shrugs off Sparkle. Splash and Kinetic work. B Inspects it.'},
  {id:'glued',who:'grace',dir:'right',keys:['squishy','squishy_squeeze','dumpling_consult'],when:()=>b2LiveParty().some(p=>p.st.glued),text:'Someone is Glued (PEP down). Grace’s Squishy Squeeze (▶︎ Heal) heals them and unsticks it.'}]};
TUTORIALS.ch5dodge={tips:[
  {id:'pace',who:'amy',text:'See PACE on Amy’s card? Pace Setter: every turn Amy acts, the whole party gets a little faster. Keep her moving.'},
  {id:'dodge',who:'*',text:'The Dread dodges a lot of single hits. Hits on everyone never miss, like the Tombo I Called It!'}]};
TUTORIALS.redpen={tips:[
  {id:'seeme',who:'tom',dir:'right',when:()=>B2.foes.some(f=>f.boss&&f.intent&&f.intent.kind==='lock'&&b2Alive(f.intent.target)&&f.intent.target.id!=='tom'&&!f.intent.target.st.guarded),
    text:'SEE ME is coming (the red LOCK). ▶︎ HEAL, DEFEND, then whoever it\'s after: Tom takes the mark instead.'},
  {id:'marked',who:'grace',dir:'right',keys:['squishy','squishy_squeeze','dumpling_consult'],when:()=>b2LiveParty().some(p=>p.st.seeme),text:'Someone is marked SEE ME: double damage, and the pen keeps going after them. Grace’s Squishy Squeeze (▶︎ Heal) clears it.'},
  {id:'praise',who:'*',dir:'down',care:1,text:'It grades everyone, and nobody ever grades it back. ▼ Bag, NICE HANDWRITING. Three times and it gives up happy.'},
  {id:'final',who:'amy',dir:'up',when:u=>B2.foes.some(f=>f.boss&&f.shield)&&u.kit.skills.some(s=>['quiz','eyes_up_front','inside_voices','false_start'].includes(s.key)),text:'FINAL GRADE on everyone next turn! Amy’s Eyes Up Front or False Start (▲ Attack) breaks the wind-up outright.'},
  {id:'final2',who:'*',when:()=>B2.foes.some(f=>f.boss&&f.shield),text:'FINAL GRADE is coming. Break its guard: 2 Splash or Sparkle hits, or any Tombo.'}]};

// Away: map npcs with `away` (a list of story conditions, data/maps-*.js) leave their map while any condition matches,
// and come back when none do (Justin at work during chapter 5; Olivia and Michael on their desert trip).
const AWAY_NPCS=[];
for(const id in worlds) for(const n of worlds[id].npcs) if(n.away) AWAY_NPCS.push({map:worlds[id],n});
function syncAwayNpcs() {
  for(const {map,n} of AWAY_NPCS) {
    const gone=n.away.some(storyMatch),has=map.npcs.includes(n);
    if(gone&&has) { map.npcs.splice(map.npcs.indexOf(n),1); n.move=null; n.path=[]; }
    else if(!gone&&!has&&!inPartyAsNpc(n)) map.npcs.push(n);   // a member who joined from this NPC stays out of the map until she leaves the party
  }
}
// True while the NPC's member is in the party or on the bench (recruitJoin and benchAdd link them with member.homeNpc).
function inPartyAsNpc(n) { return Object.values(MEMBERS()).some(m=>m.homeNpc===n); }
STORY_WORLD.push(syncAwayNpcs);
syncAwayNpcs(); // once at load too, so a visitor's second copy (Aunt Ellie at the Rivituso house) never shows outside the story

// ======================================================================================================
// CHAPTER 6: The Great Squirrel Conspiracy. Sal flies Tom to LA (storyTripSteps sets chapter 6). Bready Mercury, Tom's
// sourdough starter, has been stolen, and things are missing all over 2nd Ave. Party: Tom, TNB (locked in by the scene),
// Nara. The squirrels' crew works out of the Old Oak in Old Oak Park (south end of 2nd Ave).
// Flags, in story order: ch6-sal (Sal's line), ch6-goal (the text), ch6-tnb (Tom's kitchen, heart-kiss; TNB joins),
// ch6-nara (2nd Ave; Nara joins), ch6-park (Bernadette's briefing; the park wakes up), ch6-play (Peanut Gallery),
// ch6-garden (Twig Spy), ch6-picnic (Cheek Stuffer), ch6-dig-play, ch6-dig-garden, ch6-dig-picnic (Nara digs each cache:
// a lost thing and a scrap of the knock), ch6-scraps (all three), ch6-fetch (optional: the dog park, Heart-Trace),
// ch6-door (the secret knock), ch6-oak, ch6-board (the corkboard), ch6-ladder (Nara rides the bucket), ch6-boss,
// battle:chairman ('win'), ch6-clear (Bready Mercury is back, with a gold coin), ch6-wrap (the Chairman leaves), ch6-oak-block (the picnic
// block and grey circle show), ch6-disc (the discovery at the picnic table: bb-oakpark and bb-oakpark-run are set by the block break and the
// squirrels' run up the Oak), ch6-street (2nd Ave: vests, gold ball), ch6-crock (TNB's crock on the island), ch6-ret (the crock scene is over),
// ch6-lemon, ch6-hat (the return scenes; bb-griffith, bb-stage7, bb-hollow, bb-sundial, bb-schoolyard are set by each block break), ch6-done (the call home).
// ======================================================================================================
const CH6={mode:'full',chapter:6};
const CH6_CACHES=[
  {c:'play',fight:'ch6-play',place:'the sandbox',item:'eleven tennis balls',who:'Marisol',acorns:2,knock:'SCRATCH'},
  {c:'garden',fight:'ch6-garden',place:'the garden',item:'a pair of reading glasses',who:'Mr. Washington',acorns:1,knock:'TAP TAP'},
  {c:'picnic',fight:'ch6-picnic',place:'the picnic tables',item:'a little yellow toy truck',who:'Lachlan',acorns:3,knock:'CHITTER'}];
const CH6_KNOCK=['TAP TAP','SCRATCH','CHITTER'];
const ch6Dug=c=>typeof flag==='function'&&!!flag('ch6-dig-'+c);
const ch6CanDig=c=>{ const C=CH6_CACHES.find(k=>k.c===c); return !!C&&STORY.mode==='full'&&STORY.chapter===6&&flag(C.fight)===true&&!ch6Dug(c); };
const CH6_AFTER=(lost,lines)=>[
  {if:()=>lost(),then:[{heal:true},{talk:'TNB',lines:['Okay. Shake it off. Everybody gets a snack and a hug. In that order.']}],else:[]},
  ...lines
];

// 1. Downtown, right off the plane: a text from TNB (story-ch06.md scene 1). Tom reads it out loud.
SCENES.ch6Arrive=[
  {flag:'ch6-goal'},
  {call:()=>sfx.ding&&sfx.ding()}, {wait:.6},
  {talk:'Tom',lines:[`It's TNB. "Babe. Come home. Your house. NOW. It's about Bready Mercury."`,`"Also there are acorns in the flour."`,
    `He has a key. I gave him a key for exactly this kind of emergency.`,`I didn't picture acorns.`]},
  {toast:'Goal: Tom’s house (3468) in Jefferson Park, south of Downtown.',time:4.5}
];
// 2. Tom's kitchen: the jar is gone. The heart-kiss. TNB joins (story-ch06.md scene 2).
SCENES.ch6Kitchen=[
  {flag:'ch6-tnb'},
  {join:'tnb',quiet:true},
  // TNB is already in the kitchen (he has a key), back to the door, studying the island, before Tom walks in.
  {place:'tnb',at:[10,5],dir:'up'}, {show:'tnb'},   // in front of the spot on the island where the jar stood (item1: they stand at the thing they talk about)
  {walk:'tom',to:routeTo('tom',11,5),speed:.2}, {face:'tom',dir:'left'},
  {wait:.5}, {face:'tnb',dir:'right'}, {wait:.3},
  {talk:'TNB',lines:[`Well, well, well...`],voice:[['tnb','greet',0,'Well, well, well...']]},
  ch4Kiss(),
  {talk:'TNB',lines:[`Hi, babe. I missed you. Now please don't panic, but look at the island.`]},
  {around:[918/78.4,322/78.4],tom:[11,5],at:{tnb:[12,4]}},   // both turn to the spot on the island where the jar stood, and keep looking at it
  {talk:'Tom',lines:[`The jar is gone! Where's Bready Mercury?`]},
  {talk:'TNB',lines:[`I fed him at eight and sang him his song. Then I went out for grape soda, and when I came back the window was open and he was gone.`]},
  {talk:'Tom',lines:[`Which song did you sing him?`]},
  {talk:'TNB',lines:[`"I Want to Bake Free."`]},
  {talk:'Tom',lines:[`And now he HAS!`]},
  {call:()=>sfx.pickup()},   // TNB points at the flour: tiny footprints run across it to the windowsill
  {talk:'TNB',lines:[`He had help, babe. Four toes in front and five in back. I looked it up. Those are squirrel feet.`]},
  {talk:'Tom',lines:[`A squirrel took our starter? He's nine years old! He's flown Delta One twice!`]},
  {interstitial:{ch6Reveal:'acorn'}},   // TNB holds up the acorn from the windowsill, a tiny X carved in it
  {talk:'TNB',lines:[`And it left this. I've seen every horror movie ever made, babe, and this is how they all start.`]},
  {talk:'Tom',lines:[`That was UNCALLED for!`],voice:[['tom','hurt',1,'That was UNCALLED for!']]},
  {talk:'TNB',lines:[`The window was open, so it isn't breaking and entering. It's baking and entering.`]},
  {talk:'Tom',lines:[`Don't make me laugh. This is all very jarring.`]},
  {talk:'TNB',lines:[`Babe! That's seven! Amy texted me about the other six. I've never been so proud.`]},
  {trace:'tnb-hello6'}, {hearts:'tom'},
  {talk:'Tom',lines:[`I have news from Long Island too. It happened at Amy's school. A kickball and a sneaker are frozen in an orange block as big as a washing machine, and it's hanging in the air over second base.`]},
  {talk:'TNB',lines:[`That makes five. And every one is bigger than the last. Babe, what comes after a washing machine?`]},
  {talk:'Tom',lines:[`I don't know. I just don't want to find out in my kitchen.`]},
  {talk:'TNB',lines:[`Olivia texted me too. Nara hasn't slept in three days. She just stands at the window and growls at trees.`]},
  {talk:'Tom',lines:[`Nara is scared of the vacuum. Nara doesn't growl at trees.`]},
  {talk:'TNB',lines:[`Exactly. Something is going on out there.`,`And nobody goes anywhere alone. So we get him back together.`]},
  {talk:'Tom',lines:[`Together. Hold on, Bready Mercury. We're coming!`]},
  {party:{lock:['tom','tnb']}},
  {flag:'tombo:tnb2'},   // Red Line Transfer unlocks here (chapter 6)
  {if:()=>!B3_CH_ON(6),then:[{toast:'New Tombo: Red Line Transfer (Tom + TNB). 50% HEART.',time:3.2}],else:[{toast:'New Tombo skin: Red Line Transfer (Tom + TNB). It shows when they fire a Full Super Tag Team.',time:3.4}]},
  {toast:'Goal: out to 2nd Ave. Find Olivia, Michael and Nara.',time:4.5}
];
// 3. 2nd Ave: Nara growls at the jacaranda, Olivia and Michael list what is missing, Bernadette saw a flash (story-ch06.md scene 3).
SCENES.ch6Nara=[
  {flag:'ch6-nara'},
  {call:()=>{ sfx.bark&&sfx.bark(); sfx.bark&&sfx.bark(.2); }},
  {walk:'Olivia',to:routeBeside('Olivia'),speed:.2},
  // Tom may have met Nara first (she waits on the porch and joins when asked). Then Olivia only fills him in.
  {if:()=>inParty(nara),
    then:[
      {talk:'Olivia',lines:[`Tom! Oh, thank goodness. You already have her. She hasn't slept since Sunday.`]},
      {hearts:'tom'}, {call:()=>{ sfx.bark&&sfx.bark(); }}, {wait:.8}],
    else:[
      {talk:'Olivia',lines:[`Tom! Oh, thank goodness. Can you take her? Please? She hasn't slept since Sunday.`]},
      {walk:'nara',to:routeBeside('nara'),speed:.1},   // she runs three laps round Tom, slams into his shins and leans on him (no new frames yet: she runs up and the hearts show it)
      {hearts:'tom'}, {call:()=>{ sfx.bark&&sfx.bark(); }}, {wait:.8}]},
  {talk:'Olivia',lines:[`She's been doing that all night. And it's not just us. Things are going missing all over the block: Lachlan's toy truck, Mr.`,`Washington's reading glasses, and Marisol says every tennis ball.`]},
  {talk:'Michael',lines:[`I found my car keys in the gutter. With three peanuts. Arranged in a triangle.`]},
  {talk:'TNB',lines:[`A triangle. Babe. A triangle is a SYMBOL.`]},
  {talk:'Tom',lines:[`A peanut triangle! What does it mean?`]},
  {talk:'TNB',lines:[`Nothing good, babe. In the movies a triangle never means anything good.`]},
  {talk:'Tom',lines:[`They took something of ours too. Bready Mercury is gone, jar and all.`]},
  {talk:'Olivia',lines:[`Your bread jar? Oh, Tom. I'm so sorry.`]},
  {talk:'Olivia',lines:[`Bernadette from the Neighborhood Watch says it's squirrels. She has a clipboard about it. She's in Old Oak Park, at the south end of 2nd Ave.`,
    `She also says there was a big flash in the park on Sunday morning. She wrote down the time.`]},
  {talk:'Tom',lines:[`A flash! TNB, did you hear that?`]},
  {talk:'TNB',lines:[`I heard it, babe. I was hoping I didn't.`]},
  {join:'nara'},
  {talk:'Tom',lines:[`Nara. Want to go for a walk?`]},
  {call:()=>{ sfx.bark&&sfx.bark(); }}, {wait:.6},   // she is at the end of the street before he finishes the word, and looks back and barks
  {talk:'Olivia',lines:[`Bring her back tired! Please! Michael, can you grab Isla? She's licking the mailbox.`]},
  {flag:'tombo:nara2'},   // Tug of War unlocks here (chapter 6)
  {if:()=>!B3_CH_ON(6),then:[{toast:'New Tombo: Tug of War (Tom + Nara). 50% HEART.',time:3.2}],else:[{toast:'New Tombo skin: Tug of War (Tom + Nara). It shows when they fire a Full Super Tag Team.',time:3.4}]},
  {toast:'Goal: Old Oak Park, through the south end of 2nd Ave.',time:4.5}
];
// 4. Old Oak Park: Bernadette's briefing, then the picnic tables: the grey circle, the block, the round hole, the bulb in her bag (story-ch06.md scene 4).
// bern1 (Tom 2026-11-14): Bernadette is bossy, short-fused and keeps score. Tom is "3468", TNB is "the Other Tom", Nara is "the dog".
// Tom and TNB trade looks: an action the player watches, no words. Two people turn to each other for a beat, then turn back to `back`.
const sceneTurn=(a,to)=>{ if(!a||!to||a===to) return; const dx=to.x-a.x,dy=to.y-a.y; if(!dx&&!dy) return; a.facing=Math.abs(dx)>=Math.abs(dy)?(dx>0?'right':'left'):(dy>0?'down':'up'); };
const lookBeat=(a,b,back,hold=1.1)=>[
  {call:()=>{ const A=sceneActor(a),B=sceneActor(b); sceneTurn(A,B); sceneTurn(B,A); }}, {wait:hold},
  {call:()=>{ const K=sceneActor(back); sceneTurn(sceneActor(a),K); sceneTurn(sceneActor(b),K); }}, {wait:.25}];
// Waits (in a {seq} that runs beside another step) until fn() is true.
const ch6Wait=fn=>({step:{start(){},update(){ return !!fn(); }}});
SCENES.ch6Park=[
  {flag:'ch6-park',value:'pending'},
  {walk:'Bernadette',to:routeBeside('Bernadette'),speed:.2},
  {talk:'Bernadette',lines:[`Stop right there. Neighborhood Watch. Names and house numbers.`]},
  {talk:'Tom',lines:[`Tom. 3468. I've lived on 2nd Ave for six years.`]},
  {talk:'Bernadette',lines:[`I know who you are, 3468. You WATER a drought garden. I've left you two notes about it.`]},
  {talk:'TNB',lines:[`Hi. I'm TNB.`]},
  {talk:'Bernadette',lines:[`I don't do initials. You're the Other Tom.`]},
  ...lookBeat('tom','tnb','Bernadette'),
  {talk:'Bernadette',lines:[`Captain Bernadette. I've run this Watch for nineteen years without one thank-you card. So listen closely, because I'm only saying this once.`,`The squirrels are organized.`]},
  {talk:'TNB',lines:[`I KNEW it.`]},
  {talk:'Bernadette',lines:[`Don't humor me, Other Tom. I get humored at every block meeting.`,
    `They have lookouts in the playground, a spy in the community garden, and one at the picnic tables eating anything that's not nailed down.`,
    `I reported all of it. The city sent me a pamphlet about squirrels.`,
    `Everything they steal goes up THAT tree, the Old Oak. There's a little door in the trunk that opens with a secret knock. I've only ever heard bits of it.`]},
  {talk:'TNB',lines:[`Could you do the bits you know?`]},
  {talk:'Bernadette',lines:[`I'm a Captain. I don't chitter.`]},
  {talk:'Tom',lines:[`Olivia said you saw a flash on Sunday.`]},
  {talk:'Bernadette',lines:[`I didn't "see a flash." I logged one. Sunday, 6:12 in the morning, at the picnic tables, with no thunder. By 6:20 the squirrels had lookouts. Follow me, and keep up.`]},
  // She walks them to the picnic tables (bottom left). The party stands east of the last table; Bernadette beside them.
  {walk:'Bernadette',to:routeTo('Bernadette',9,16),speed:.22},
  {walk:'tom',to:routeTo('tom',7,16),speed:.2}, {walk:'tnb',to:routeTo('tnb',7,17),speed:.2}, {walk:'nara',to:routeTo('nara',6,17),speed:.2},
  {face:'tom',dir:'left'}, {face:'tnb',dir:'left'}, {face:'nara',dir:'left'}, {face:'Bernadette',dir:'left'},
  {cam:[5.6,15.4]}, {zoom:1.4,time:.8},
  {flag:'ch6-oak-block'},   // the grey circle and the orange block show from here (engine/block-break.js BB_SPOTS.oakpark)
  {call:()=>sfx.whoosh&&sfx.whoosh()}, {wait:1},
  {talk:'Tom',lines:[`The whole picnic is grey! And there's an orange block on the table. It's as big as a bathtub!`]},
  {talk:'TNB',lines:[`Babe, there's a picnic basket inside it. And a squirrel! He's halfway into the basket with his tail in the air!`]},
  {talk:'Bernadette',lines:[`Nineteen years I've waited to catch one in the act. Now I have, and he's stuck in a block where I can't even write him up.`]},
  // Nara charges the block and barks at the squirrel. It doesn't move. She bows to it. Nothing. She sits down and tilts her head (no new frames yet: she runs up, barks and waits).
  {walk:'nara',to:routeTo('nara',6,16),speed:.08}, {call:()=>{ sfx.bark&&sfx.bark(); }}, {wait:.5}, {call:()=>{ sfx.bark&&sfx.bark(.15); }}, {wait:1.2},
  {talk:'TNB',lines:[`She's never had one hold still before. She doesn't know what to do with it.`]},
  {talk:'Tom',lines:[`Excuse me, Mr. Squirrel. Are you all right in there?`]},
  {talk:'TNB',lines:[`Okay. I know this part now. There's going to be a little round hole in the side. There it is.`]},
  {talk:'Tom',lines:[`You know the signs!`]},
  {talk:'TNB',lines:[`I learned from the best. And there's going to be a burnt flashbulb. I just can't find it.`]},
  {talk:'Bernadette',lines:[`That's because I found it first. Under the last table, at 6:31. Bagged, labeled and dated. Some of us were up.`]},
  {talk:'Tom',lines:[`That's the sixth one! Could we have it? My mother keeps them in a drawer.`]},
  {talk:'Bernadette',lines:[`Your mother keeps evidence in a drawer. Of course she does. No. She can file a request, and I'll deny it.`]},
  ...lookBeat('tom','tnb','Bernadette',1.4),   // Tom opens his mouth. TNB puts a hand on his arm.
  {talk:'TNB',lines:[`Whose picnic was it?`]},
  {talk:'Bernadette',lines:[`A birthday party, setting up early with no permit. They ran when the squirrels got big. The cake is still on table two, and the cake is evidence. I've counted the frosting roses, Other Tom.`]},
  {talk:'TNB',lines:[`I wasn't going to touch it!`]},
  {talk:'Bernadette',lines:[`You were looking.`]},
  {talk:'Tom',lines:[`Dragonfly, lemon, fish, hat, kickball, and now a whole picnic basket. This is the biggest one yet, and it's five blocks from my house.`]},
  {talk:'TNB',lines:[`One thing at a time, babe. That block isn't going anywhere. Bready Mercury already did.`]},
  // Nara puts her nose to the grass and pulls: left, right, back. Three fresh holes, three different directions.
  {face:'nara',dir:'down'}, {call:()=>{ sfx.bark&&sfx.bark(); }}, {wait:.4}, {face:'nara',dir:'right'}, {wait:.4}, {face:'nara',dir:'up'}, {wait:.4},
  {talk:'Tom',lines:[`The squirrels buried something in three different spots.`]},
  {talk:'Bernadette',lines:[`Then here's what you're going to do. Clear the squirrels out of those three spots and let the dog dig. I'd bet a piece of that knock is in every hole.`]},
  {talk:'Tom',lines:[`Are you coming with us?`]},
  {talk:'Bernadette',lines:[`I'm the Captain. I supervise. I'll be right here with my clipboard, writing down how it goes.`]},
  {talk:'TNB',lines:[`Babe. She's scary, she's rude, and she has a corkboard with red string. I can't decide how I feel.`]},
  {talk:'Tom',lines:[`I can. Walk faster.`]},
  {cam:null}, {zoom:1,time:.6},
  {walk:'Bernadette',to:routeTo('Bernadette',13,14),speed:.22},   // back to her post, and the party back out of the picnic corner so the lookout there does not start at once
  {walk:'tom',to:routeTo('tom',12,16),speed:.2},
  {flag:'ch6-park'},
  {toast:'Goal: clear the playground (top left), the garden (top right) and the picnic tables (bottom left). Then let Nara dig.',time:5.5},
  {toast:'Tip: the dog park (bottom right) has a bench. Nara looks very hopeful.',time:4}
];
// 5. The three lookouts (story-ch06.md scene 5). Each one is walked up before anyone speaks.
SCENES.ch6Gallery=[
  {flag:'ch6-play',value:'pending'},
  {walk:'Peanut Gallery',to:routeBeside('Peanut Gallery'),speed:.25},
  {talk:'Tom',lines:[`That peanut is as big as a trash can, and it's booing us!`]},
  {talk:'Peanut Gallery',lines:[`BOO! BOOOO! Get off the stage! This is OUR playground!`]},
  {talk:'TNB',lines:[`Is it heckling us? From inside a peanut?`]},
  {talk:'Peanut Gallery',lines:[`Your shoes are untied! Made you look! BOOOO!`]},
  {talk:'Tom',lines:[`My shoes don't have laces.`,`...I looked anyway.`]},
  {talk:'TNB',lines:[`Tough crowd. Don't worry, babe. They'll come out of their shell.`]},
  {battle:'peanutgallery',tut:'ch6gallery'},
  ...CH6_AFTER(()=>flag('battle:peanutgallery')!=='win',[
    {flag:'ch6-play'},
    {talk:'TNB',lines:[`The playground is clear. And Nara is staring at the sandbox like it owes her money.`]},
    {toast:'Nara can dig in the sandbox now (the fresh dirt, by the climbing dome).',time:4}])
];
SCENES.ch6Spy=[
  {flag:'ch6-garden',value:'pending'},
  {walk:'Twig Spy',to:routeBeside('Twig Spy'),speed:.3},
  {talk:'Twig Spy',lines:[`...You didn't see me. I'm a stick. Sticks don't talk.`]},
  {talk:'TNB',lines:[`That stick has binoculars.`]},
  {talk:'Twig Spy',lines:[`Standard issue. Code name: Twig. I report to the Chairman. Pretend I said nothing.`]},
  {talk:'Tom',lines:[`Who's the Chairman?`]},
  {talk:'Twig Spy',lines:[`I said NOTHING.`]},
  {talk:'Tom',lines:[`Excuse me, Mr. Twig. We're looking for a jar of sourdough starter. He answers to Bready Mercury.`]},
  {talk:'Twig Spy',lines:[`I've never heard of Operation Big Bread.`]},
  {talk:'TNB',lines:[`Babe. He just told us the name of the operation.`]},
  {talk:'Twig Spy',lines:[`I said NOTHING.`]},
  {battle:'twigspy',tut:'ch6spy'},
  ...CH6_AFTER(()=>flag('battle:twigspy')!=='win',[
    {flag:'ch6-garden'},
    {talk:'Tom',lines:[`The garden is clear. Every tomato has exactly one bite out of it. That's a policy.`]},
    {toast:'Nara can dig in the garden now (the fresh dirt, between the beds).',time:4}])
];
SCENES.ch6Stuffer=[
  {flag:'ch6-picnic',value:'pending'},
  {walk:'Cheek Stuffer',to:routeBeside('Cheek Stuffer'),speed:.35},
  {talk:'Cheek Stuffer',lines:[`Mmmf. Mmmf mmf! (These are MY sandwiches.)`]},
  {talk:'Tom',lines:[`Those are somebody’s sandwiches. Somebody’s whole birthday picnic.`]},
  {talk:'Cheek Stuffer',lines:[`Mmf. (Winter is coming. Winter is ALWAYS coming.)`]},
  {talk:'TNB',lines:[`Buddy. It's Los Angeles. It's seventy-four degrees.`]},
  {call:()=>{ const c=sceneActor('Cheek Stuffer'),t=sceneActor('tom'); if(c&&t) c.facing='left'; }},   // he points a paw at the orange block (it is up and to his left)
  {talk:'Cheek Stuffer',lines:[`Mmf mmf. (And nobody touches Agent Crumb. He's on a mission.)`]},
  {talk:'Tom',lines:[`Is Agent Crumb the one in the basket?`]},
  {talk:'Cheek Stuffer',lines:[`Mmf. (Three days in there. Bravest squirrel we have.)`]},
  {battle:'cheekstuffer',tut:'ch6stuffer'},
  ...CH6_AFTER(()=>flag('battle:cheekstuffer')!=='win',[
    {flag:'ch6-picnic'},
    {talk:'TNB',lines:[`The picnic is clear. The cake survived. The cake is a hero.`]},
    {toast:'Nara can dig at the picnic tables now (the fresh dirt, under the last table).',time:4}])
];
// 6. Nara digs up a cache: a lost thing from 2nd Ave, and a scrap of the secret knock (data in CH6_CACHES).
const ch6DigScene=C=>[
  {flag:'ch6-dig-'+C.c},
  {call:()=>{ sfx.bark&&sfx.bark(); sfx.run&&sfx.run(); }}, {wait:.5}, {call:()=>{ sfx.run&&sfx.run(); }}, {wait:.6},   // Nara digs. Dirt goes everywhere. Most of it lands on TNB.
  {if:()=>CH6_CACHES.filter(k=>ch6Dug(k.c)).length===1,then:[
    {talk:'TNB',lines:[`I'm wearing most of the sandbox, babe.`]},
    {talk:'Tom',lines:[`It suits you. You've always looked good in earth tones.`]}],else:[]},
  {call:()=>sfx.pickup()},
  {talk:'Tom',lines:[C.c==='picnic'?`A little yellow toy truck. That's Lachlan's.`:cap(C.item)+'. Those are '+C.who+'’s.']},
  ...(C.c==='garden'?[
    {talk:'Tom',lines:[`Mr. Washington reads the paper on his porch every morning. He's been reading the same headline for three days.`]},
    {talk:'TNB',lines:[`We bring them back today. Personally. With a pastry.`]},
    {trace:'washington-glasses'}, {hearts:'nara'}]:[]),
  {talk:'TNB',lines:[`And there's a scrap of paper in here. A drawing of `+['','one acorn','two acorns','three acorns'][C.acorns]+`. And one word: `+C.knock+`.`]},
  {call:()=>sfx.levelChime()},
  {toast:'Knock scrap: '+['','one acorn','two acorns','three acorns'][C.acorns]+', '+C.knock+'.',time:4},
  {if:()=>CH6_CACHES.every(k=>ch6Dug(k.c)),then:[
    {flag:'ch6-scraps'}, {wait:4.2},
    {talk:'TNB',lines:[`That's all three scraps. One acorn, two acorns, three acorns. It's a sequence, babe. It's ALWAYS a sequence.`]},
    {talk:'Tom',lines:[`One acorn: TAP TAP. Two acorns: SCRATCH. Three acorns: CHITTER.`]},
    {toast:'Goal: the little door in the Old Oak (top of the park). Knock the way the scraps say.',time:5}],else:[]}
];
for(const C of CH6_CACHES) SCENES['ch6Dig_'+C.c]=ch6DigScene(C);
// 7. Optional: the dog park. What will Nara fetch? (data in ch6Throw below).
SCENES.ch6Fetch=[
  {flag:'ch6-fetch'},
  {talk:'Tom',lines:[`I always keep a heel of sourdough in my jacket for emergencies. Nara, this is an emergency.`]},
  {call:()=>sfx.whoosh()},   // he throws it. She catches it in midair, runs six laps, lies down on his feet and eats it very, very slowly.
  {walk:'nara',to:routeBeside('nara'),speed:.08}, {wait:.8},
  {call:()=>{ sfx.bark&&sfx.bark(); }},
  {hearts:'nara'}, {trace:'nara-dogpark'}, {call:()=>sfx.levelChime()},
  {talk:'TNB',lines:[`She hasn't eaten in three days, and she just ate your emergency bread.`]},
  {talk:'Tom',lines:[`She'll only eat bread if I throw it. Still true. Still very picky. Still very athletic.`]},
  {heal:true},
  {toast:'Everyone is healed. Nara is very, very proud of herself.',time:3.5}
];
// 8. The secret knock works: the little door opens (story-ch06.md scene 8).
SCENES.ch6Door=[
  {flag:'ch6-door'},
  {call:()=>{ sfx.thud(); }}, {wait:.4}, {call:()=>{ sfx.thud(); }}, {wait:.4}, {call:()=>{ sfx.thud(); }}, {wait:.8},   // Tom knocks: tap tap, scratch, chitter
  {talk:'Tiny voice',lines:[`Password accepted. Welcome, Agent...`,`...wait. You're very tall. Are you a squirrel?`]},
  {talk:'Tom',lines:[`Yes.`]},
  {call:()=>{ sfx.run&&sfx.run(); }}, {wait:.6}, {call:()=>{ sfx.run&&sfx.run(); }}, {wait:.4},   // very small running footsteps, going up
  {call:()=>{ ch6OpenDoor(); storyWorld(); sfx.doorIn&&sfx.doorIn(); sfx.levelChime(); }},
  {talk:'TNB',lines:[`Babe. You lied to a squirrel.`]},
  {talk:'Tom',lines:[`I know! I feel terrible. I'm going to apologize as soon as we get up there.`]},
  {toast:'Goal: inside the Old Oak.',time:4}
];
// 9. Inside the Old Oak.
SCENES.ch6Oak=[
  {flag:'ch6-oak'},
  {call:()=>{ if(!flag('ch6-door')) { setFlag('ch6-door',true); ch6OpenDoor(); storyWorld(); } }},   // anyone already inside (old saves) counts as past the door
  {talk:'TNB',lines:[`Babe. We're inside a tree. This is the second act of every horror movie I've ever seen.`]},
  {talk:'Tom',lines:[`Then we stay together.`]},
  {talk:'TNB',lines:[`That's what they always say in the second act.`]},
  {face:'nara',dir:'up'}, {call:()=>sfx.bark&&sfx.bark()}, {wait:.8},   // Nara sniffs the air, her tail goes straight up and she looks straight up the trunk
  {talk:'Tom',lines:[`She smells bread! Bready Mercury is up at the top of this tree, and there's no ladder.`]},
  {talk:'TNB',lines:[`HANG IN THERE, BREADY! WE KNEAD YOU!`]},
  {talk:'Tom',lines:[`Was that "need" with a K?`]},
  {talk:'TNB',lines:[`It's always with a K, babe.`]},
  {toast:'Goal: find a way up. The war room is on the left, the pantry on the right.',time:4.5}
];
// 10. The war room corkboard: Tom and TNB read it out loud (story-ch06.md scene 10).
SCENES.ch6Board=[
  {flag:'ch6-board'},
  {talk:'TNB',lines:[`Babe. Babe. They have a corkboard. With RED STRING. I've waited my whole life for this.`]},
  {interstitial:{ch6Reveal:'board'}},
  {talk:'Tom',lines:[`There's an X on every porch on 2nd Avenue. And there's a drawing of Nara. It says "THREAT LEVEL: VERY HIGH."`]},
  {hearts:'nara'},   // Nara looks at the drawing of herself. Her tail wags.
  {talk:'TNB',lines:[`She likes it. They got her good side.`]},
  {talk:'Tom',lines:[`That's my house. That's my JAR. Why is my jar in the middle of everything?`]},
  {talk:'TNB',lines:[`It says "OPERATION BIG BREAD" across the top. Everything connects to the jar, babe. That's how corkboards work.`]},
  {talk:'Tom',lines:[`"BY ORDER OF THE CHAIRMAN. WINTER IS COMING. HOARD EVERYTHING."`]},
  {talk:'TNB',lines:[`And look in the corner. It's the picnic table, with a sad face drawn on it. "AGENT CRUMB. STILL IN THE ORANGE THING. DAY THREE."`]},
  {talk:'Tom',lines:[`They can't get him out either.`]},
  {talk:'TNB',lines:[`"SUPPLY LINE. ROPE LADDER. SEE BUCKET, PANTRY." Babe, that's our way up.`]},
  {toast:'Goal: the pantry (right). Look for the bucket on the rope.',time:4.5}
];
// 11. The bucket: Nara is the counterweight. The rope ladder comes down.
SCENES.ch6Ladder=[
  {flag:'ch6-ladder'},
  {talk:'TNB',lines:[`It's a counterweight. Put enough weight in the bucket and the ladder comes down. Classic pulley.`]},
  {talk:'Tom',lines:[`We need about forty pounds.`]},
  {talk:'TNB',lines:[`...`]},
  {talk:'Tom',lines:[`...`]},
  {talk:'Tom',lines:[`Nara. Sit. In the bucket.`]},
  {hearts:'nara'}, {wait:.9},   // Nara looks at the bucket. She looks at Tom. She gets in the bucket.
  {call:()=>{ sfx.thud(); sfx.whoosh(); }}, {wait:.5},
  {call:()=>{ ch6LowerLadder(); storyWorld(); }},   // the bucket sinks with a long creak and a rope ladder unrolls down the middle of the trunk
  {wait:1}, {hearts:'tom'},   // she is out of the bucket before it stops moving, and leans on Tom with all her weight
  {talk:'Tom',lines:[`Very brave. Extremely brave. You'll be getting a lot of chicken.`]},
  {talk:'TNB',lines:[`She really pulled her weight.`]},
  {talk:'Tom',lines:[`All forty pounds of it.`]},
  {trace:'nara-bucket'}, {hearts:'nara'},
  {toast:'Goal: up the rope ladder to the top of the Oak.',time:4.5}
];
// 12. The crown: Chairman Cheeks, on the hoard, with Bready Mercury on top. Boss fight (story-ch06.md scene 12).
SCENES.ch6Boss=[
  {flag:'ch6-boss'}, {call:()=>storyWorld()},
  {hide:'Chairman Cheeks'},
  {walk:'tom',to:routeTo('tom',9,7),speed:.25}, {face:'tom',dir:'up'},
  {place:'tnb',at:[8,7],dir:'up'}, {place:'nara',at:[10,7],dir:'up'},
  {talk:'TNB',lines:[`Babe. Look. On top of the pile.`]},
  {talk:'Tom',lines:[`BREADY MERCURY!`]},
  {call:()=>{ sfx.thud(); sfx.whoosh(); }},
  {show:'Chairman Cheeks'}, {face:'Chairman Cheeks',dir:'down'},
  {talk:'Tom',lines:[`That squirrel is as big as a mailbox, and he's wearing a TIE!`]},
  {talk:'Chairman Cheeks',lines:[`ORDER. ORDER! Who let a DOG into the Oak?`,
    `I'm Chairman Cheeks.`,`Every acorn, every peanut and every shiny thing on 2nd Avenue gets carried up this tree, because winter is coming and we need a hoard.`]},
  {talk:'Tom',lines:[`It's Los Angeles. Winter is a light jacket.`]},
  {talk:'Chairman Cheeks',lines:[`That's what they WANT you to think.`,
    `And this jar is the best thing we ever took. You feed it and it grows, so it never runs out. It smells like bread FOREVER. It's the perfect hoard.`,
    `On Sunday there was a flash at the picnic tables. It took my best agent, and it made me big enough to run things. So I'm running things.`]},
  {talk:'Tom',lines:[`That's Bready Mercury. He's nine. You feed him flour and water, and then you SHARE the bread. That's the whole point of him.`]},
  {talk:'Chairman Cheeks',lines:[`Share? ...Nobody shares with a squirrel. For twenty years I've been chased off every bird feeder on this block.`]},
  {call:()=>{ sfx.bark&&sfx.bark(); }}, {wait:.5},   // Nara growls. A very small growl. Very serious.
  {talk:'TNB',lines:[`It's a squirrel in a tiny tie, babe. I'm so scared and so delighted.`]},
  {talk:'Tom',lines:[`Sir, at the door I told one of your squirrels that I was a squirrel. That wasn't true, and I'm sorry.`]},
  {talk:'Chairman Cheeks',lines:[`Apology noted. You're still trespassing.`]},
  {talk:'Tom',lines:[`Put the starter down. No touching, please.`]},
  {battle:'chairman',tut:'chairman'},
  {if:()=>flag('battle:chairman')!=='win',then:[
    {heal:true},
    {if:()=>B3_CH_ON(6),then:[
      {talk:'TNB',lines:[`Okay. Shake it off. Everybody gets a snack.`,`Babe, when he calls in an acorn pile, knock it out before he eats it. It pays us back and takes a bite out of him.`,`Then we go again. You've got this.`]}],else:[
      {talk:'TNB',lines:[`Okay. Shake it off. Everybody gets a snack.`,`Babe, when it buries an acorn, break the acorn before it can eat it. Nara digs them up for double. And maybe try sharing something with it.`,`Three times should do it.`]}]},
    {toast:'Face Chairman Cheeks and press A to try again. Everyone is healed.',time:5}],else:[]}
];
// 13. After the boss (won in the scene, or on a retry with A): Bready Mercury comes home, with a gold coin glued to his bottom (story-ch06.md scene 13).
// Nara takes the coin and walks off with it. The Chairman walks the party out (he hops ahead and waits at the picnic tables, scene 14).
SCENES.ch6AfterBoss=()=>[
  {flag:'ch6-clear'},
  {flag:'ch6-take',value:'pending'},   // keeps the painted jar on the chest (engine/plate.js crownJarState) until Tom lifts it below
  {call:()=>{ sfx.levelChime&&sfx.levelChime(); }},
  {talk:'Chairman Cheeks',lines:[`Fine. FINE. This meeting is adjourned. I'm going to go stare at a bird feeder.`]},
  {call:()=>{ const b=findMonster('chairman'); if(b) b.facing='down'; sfx.whoosh&&sfx.whoosh(); }}, {wait:.7},   // he straightens his tie
  // Tom walks up to the chest and lifts Bready Mercury off the hoard himself.
  {walk:'tom',to:routeTo('tom',10,5),speed:.25}, {face:'tom',dir:'up'},
  {wait:.4},
  {call:()=>{ CROWN_JAR_T0=performance.now(); setFlag('ch6-take'); sfx.pickup&&sfx.pickup(); }},
  {hearts:'tom'},
  {wait:.9},
  {give:'bready'},
  {talk:'Tom',lines:[`Hello, Bready Mercury. Did you miss me? You were on an adventure.`,`You're going to be extremely sour about this.`]},
  {talk:'TNB',lines:[`That's eight! Babe, you're on a roll.`]},
  {talk:'Tom',lines:[`He's a starter. Sour is a compliment.`]},
  {talk:'TNB',lines:[`And look at the bottom of the jar. Something gold is stuck to it.`]},
  {ch6Reveal:'jar'},
  {call:()=>sfx.pickup()},   // Tom peels it off
  {ch6Reveal:'coin'},
  {talk:'Tom',lines:[`It's a gold coin with a picnic basket on it! He climbed out of the jar again and glued it on.`]},
  ...(flag('kind:chairman')?[{talk:'Chairman Cheeks',lines:[`I found that under the picnic table on Sunday. It's the shiniest thing I own, so I kept it under the best thing I own.`]}]:[]),
  {walk:'nara',to:routeTo('nara',9,6),speed:.1}, {hearts:'nara'}, {call:()=>sfx.pickup&&sfx.pickup()}, {wait:.7},   // Nara sniffs the coin, licks it, takes it very gently out of Tom's hand
  {talk:'Tom',lines:[`Nara! That's not bread! It only smells like bread!`]},
  {talk:'TNB',lines:[`Let her carry it, babe. She's wanted a gold frisbee since the lemon.`]},
  {talk:'Chairman Cheeks',lines:[flag('kind:chairman')?`The dog has my coin. ...Fine. I'm practicing sharing. I'll walk you out. It's procedure.`:`That coin is MINE. I'm following that dog.`]},
  {finale:'chairman'},   // he hops off the hoard and goes ahead of them
  {call:()=>{ setFlag('ch6-wrap'); storyWorld(); }},
  {toast:'Goal: out of the Oak and back to the picnic tables, with Nara.',time:4.5}
];
// 14. THE DISCOVERY: the picnic table (story-ch06.md scene 14). The coin rolls into the round hole; the block breaks; the colour comes back.
// The Chairman is the one voice allowed over the break: he is cut off in the middle of a sentence by the colour (engine/block-break.js shrinks him).
const CH6D={};
SCENES.ch6Discovery=[
  {flag:'ch6-disc',value:'pending'},
  {call:()=>{ for(const k of ['click','close','still','crack','fall','ring','done']) CH6D[k]=false; }},
  // they come out of the Oak and walk past the grey tables; the Chairman has gone ahead and hops up on the last table
  {spawn:{name:'Chairman Cheeks',monster:'chairman',look:'moss',at:[6,16],dir:'left',mscale:1.1}},
  {walk:'tom',to:routeTo('tom',7,16),speed:.2}, {walk:'tnb',to:routeTo('tnb',7,17),speed:.2}, {walk:'nara',to:routeTo('nara',8,16),speed:.2},
  {face:'tom',dir:'left'}, {face:'tnb',dir:'left'}, {face:'nara',dir:'left'},
  {cam:[5.6,15.4]}, {zoom:1.4,time:.8}, {wait:.5},
  {talk:'Chairman Cheeks',lines:[flag('kind:chairman')?`Agent Crumb. Bravest squirrel I ever commanded. He went in for one sandwich.`:`That's MY coin, and that's MY agent in there. I want them both back.`]},
  {talk:'Tom',lines:[`I'm sorry about your friend, sir.`]},
  // Nara jumps onto the bench, puts her front paws on the table and drops the coin on the tabletop in front of Tom. She backs up and barks once.
  {walk:'nara',to:routeTo('nara',6,17),speed:.1}, {call:()=>{ BB.pre='oakpark'; sfx.coin&&sfx.coin(); sfx.bark&&sfx.bark(); }}, {wait:.8},
  {talk:'Tom',lines:[`Nara, I've told you. We don't play fetch with gold.`]},
  {talk:'TNB',lines:[`She only eats bread if you throw it, babe. And that coin smells like Bready Mercury.`]},
  {talk:'Tom',lines:[`...One throw. A very small one.`]},
  {call:()=>{ sfx.pickup&&sfx.pickup(); }}, {wait:.3},
  {all:[
    {blockbreak:'oakpark',onPhase:ph=>{ CH6D[ph]=true; }},
    {seq:[
      ch6Wait(()=>CH6D.still),
      {talk:'Tom',lines:[`It rolled into the little round hole. TNB, it fits! It fits exactly!`]},
      ch6Wait(()=>CH6D.crack),
      {talk:'TNB',lines:[`Babe. It's cracking.`]},
      ch6Wait(()=>CH6D.fall), {wait:.9},
      {talk:'Chairman Cheeks',lines:[`AGENT CRUMB! You're out! By order of the Chairman, I hereby declare this the greatest day in the history of...`]},
      ch6Wait(()=>!currentMap.npcs.some(n=>n.monster==='chairman')),   // the colour has reached him and he is an ordinary squirrel
      {talk:'Chairman Cheeks',lines:[`Squeak.`]}]}]},
  {flag:'bb-oakpark'}, {wait:.6},
  {talk:'TNB',lines:[`The grass is green. The tables are brown. Babe, it all came back.`]},
  {talk:'Tom',lines:[`And the Chairman is just a squirrel. Sir? Mr. Chairman?`]},
  {squirrelsrun:'oakpark'}, {flag:'bb-oakpark-run'},   // the two squirrels on the table look at each other, then run up the Old Oak together, sandwich and all
  {talk:'Tom',lines:[`He can't talk anymore.`]},
  {talk:'TNB',lines:[`He still knows where your back fence is. Saturdays, babe. A deal is a deal.`,`But what just HAPPENED?`]},
  {talk:'Tom',lines:[`The coin has a picnic basket on it, and the block had a picnic basket in it. That hole is exactly as big as a coin.`,
    `TNB, the coin came OUT of that hole. Nara just put it back!`]},
  {talk:'TNB',lines:[`So the block breaks, the color comes back, and the squirrels go back to being squirrels. Babe. It's a key.`]},
  {walk:'Bernadette',to:routeTo('Bernadette',9,16),speed:.12},   // she runs up with her clipboard
  {talk:'Bernadette',lines:[`Nineteen years I've watched this park, and the ONE time something happens, I'm at my car getting a pen. What did you DO?`]},
  {talk:'Tom',lines:[`The dog did it.`]},
  {talk:'Bernadette',lines:[`The dog. Wonderful. Nineteen years, and a dog gets the credit. She's going in the report. Spell her name.`]},
  {talk:'TNB',lines:[`N, A, R, A.`]},
  {talk:'Bernadette',lines:[`I know how to spell Nara.`]},
  ...lookBeat('tnb','tom','Bernadette',1.4),   // TNB looks at Tom. Tom looks at the sky.
  {talk:'Tom',lines:[`TNB. I have a coin with a lemon on it in my pocket.`]},
  {talk:'TNB',lines:[`And I have a hat.`]},
  {talk:'Tom',lines:[`Rose has the dragonfly. My father has the fish. Amy has the kickball.`]},
  {talk:'TNB',lines:[`Five blocks and five coins. Babe, we've been carrying the answer around like loose change.`]},
  {talk:'Tom',lines:[`Nara, you're a genius. You're getting so much chicken.`]},
  {face:'nara',dir:'right'}, {wait:.8}, {face:'nara',dir:'up'}, {wait:.8},   // Nara sits on the bench and looks at the place where the coin was. Then she looks at Tom.
  {talk:'Tom',lines:[`...I'm sorry. I think that one is used up.`]},
  {talk:'TNB',lines:[`We owe her a throw, babe.`]},
  {talk:'Bernadette',lines:[`Evidence released. Tell your mother to keep it somewhere dry. And don't thank me. Nobody does.`]},
  {talk:'Tom',lines:[`Thank you, Bernadette.`]},
  {talk:'Bernadette',lines:[`I said don't.`]},
  {talk:'Tom',lines:[`First Bready Mercury goes home. Then the lemon, then the hat. And then I'm calling my mother.`]},
  {cam:null}, {zoom:1,time:.6},
  {walk:'Bernadette',to:routeTo('Bernadette',13,14),speed:.22},
  {flag:'ch6-disc'},
  {toast:'Goal: 2nd Ave. Show everybody that Bready Mercury is home.',time:4.5}
];
// 15. 2nd Ave: everything comes back; Nara gets her gold ball thrown; the vests (story-ch06.md scene 15).
SCENES.ch6End=[
  {flag:'ch6-street',value:'pending'},
  {walk:'tom',to:routeTo('tom',12,20),speed:.2}, {face:'tom',dir:'up'},
  {place:'Olivia',at:[12,19],dir:'down'}, {place:'Michael',at:[13,19],dir:'down'},
  {place:'tnb',at:[11,20],dir:'up'}, {place:'nara',at:[13,20],dir:'up'},
  {spawn:{name:'Bernadette',look:'bernadette',at:[10,19],dir:'right'}},
  {talk:'Olivia',lines:[`Tom! You found everything! Marisol’s balls, Mr. Washington’s glasses, Lachlan’s truck. He hasn't put it down. He's eating cereal with one hand.`]},
  {talk:'Bernadette',lines:[`Captain's report: case closed.`,`And I want it noted that I was right. For nineteen years. Out loud, please.`]},
  {talk:'TNB',lines:[`Noted. You were right, Bernadette.`]},
  {talk:'Bernadette',lines:[`Louder. Mr. Washington's porch didn't hear you.`]},
  {talk:'TNB',lines:[`...YOU WERE RIGHT, BERNADETTE.`]},
  {talk:'Bernadette',lines:[`Also in the report: the squirrels are regular squirrels again, and a dog fixed my park in one afternoon. I'm not discussing it.`]},
  {talk:'Michael',lines:[`Lachlan wants Nara to have this. He painted a tennis ball gold. It took him four days and most of a bottle of paint.`]},
  {give:'y_goldball'},
  {toast:'Nara gets a new Signature Tool: the Golden Tennis Ball (POW +6, WARMTH +4). Equip it in the menu.',time:4.5},
  // Nara takes it very gently. Then she drops it on Tom's shoe and backs up, tail going.
  {walk:'nara',to:routeTo('nara',12,21),speed:.1}, {hearts:'nara'}, {wait:.5},
  {talk:'Tom',lines:[`A gold ball. Nara, THIS gold we can throw!`]},
  {call:()=>sfx.whoosh&&sfx.whoosh()},   // he throws it. She catches it in midair and runs a lap around the whole block.
  {walk:'nara',to:routeTo('nara',16,20),speed:.06}, {walk:'nara',to:routeTo('nara',12,21),speed:.06}, {hearts:'nara'},
  {talk:'TNB',lines:[`Finally! She's been waiting since the lemon.`]},
  {talk:'Bernadette',lines:[`And these are Neighborhood Watch vests. I give out one every nineteen years. Today I'm giving out three, so don't make me regret it. The dog's fits best.`]},
  {give:'watchvest'},
  {toast:'New outfit: the Neighborhood Watch Vest. Reflective orange. Anyone can wear it.',time:4},
  {talk:'Tom',lines:[`Bernadette, this is really kind of you.`]},
  {talk:'Bernadette',lines:[`It's reflective. Don't get sentimental. And 3468? Stop watering the cactus.`]},
  {talk:'Tom',lines:[`...It looked thirsty.`]},
  {despawn:'Bernadette'},
  {flag:'ch6-street'},
  {toast:'Goal: Tom’s house (3468). Put Bready Mercury back on the island.',time:5}
];
// 15b. Tom's kitchen: TNB's crock for Bready Mercury, and the last pun. The return (scenes 16 to 18, ch6Lemon, ch6Hat, ch6Call) follows; chapter 6 ends in ch6Call.
SCENES.ch6Crock=[
  {flag:'ch6-ret',value:'pending'},
  {place:'tnb',at:[10,5],dir:'right'}, {show:'tnb'},
  {walk:'tom',to:routeTo('tom',11,5),speed:.2}, {face:'tom',dir:'left'},
  {around:[918/78.4,322/78.4],tom:[11,5],at:{tnb:[12,4]}},
  {wait:.5},   // Tom goes to put the jar back on the island. TNB stops him and opens a cupboard.
  {talk:'TNB',lines:[`Before you put him back, I have something. I was saving it for when you landed. Then the squirrels happened.`]},
  {ch6Reveal:'crock'},
  {talk:'TNB',lines:[`He kept climbing out of the jar, so I made him a bigger home. I threw it on the wheel last week. It came out of the kiln on Thursday.`]},
  {talk:'Tom',lines:[`You made him a crock! It has his name on it. And a crown!`]},
  {talk:'TNB',lines:[`He's a Queen fan, babe. He needs a crown.`]},
  {talk:'Tom',lines:[`It's perfect. ...It came out on Thursday? I was at conference night. I love watching you open the kiln.`]},
  {talk:'TNB',lines:[`I know. I almost waited.`]},
  {talk:'Tom',lines:[`Don't wait for me. Just save me the next one.`]},
  {call:()=>{ setFlag('ch6-crock'); sfx.pickup&&sfx.pickup(); }}, {wait:.8},   // Tom pours the starter into the crock. It fits, with room to spare.
  {talk:'TNB',lines:[`There. Now he's got room to rise to the occasion.`,`You know what today was, babe? Absolutely nuts.`]},
  {talk:'Tom',lines:[`Nuts! I've been waiting all day for you to say it.`]},
  {talk:'TNB',lines:[`I was saving it for the end. Tell Amy to put me down for one.`]},
  ch4Kiss(),
  {talk:'Tom',lines:[`It was completely nuts. And I wouldn't have missed it.`]},
  {trace:'ch6-wrap'}, {hearts:'tom'},
  {flag:'ch6-ret'},
  {toast:'Goal: Griffith Park. Take the lemon coin to the grey lemon tree.',time:6}
];
// Scenes 16 to 18 (story-ch06.md): the return. Tom and TNB open the lemon and the hat with their own coins, then Tom calls home and the family opens the other three.
// The break itself is engine/block-break.js (BB_SPOTS griffith, stage7, hollow, sundial, schoolyard); the call is engine/video-call.js.
// Stand-ins, said plainly to Tom: Nara has no catch or sour-face frames (a hop stands in), the hill is not shown closing its eyes, the megaphone and the
// lemon, dragonfly and kickball are drawn in code, Boppy is not shown soaked and Rose's two-handed coin pose is not used.
const ch6Hop=(who,arc,time)=>({hop:who,from:()=>{ const p=position(sceneActor(who)); return [p.x,p.y]; },to:()=>{ const p=position(sceneActor(who)); return [p.x,p.y]; },time:time||.5,arc:arc||26});
const ch6Coin=item=>({call:()=>{ const i=bag.indexOf(item); if(i>=0) bag.splice(i,1); sfx.pickup&&sfx.pickup(); }});
// 16. The lemon (Griffith Park, below the Observatory).
SCENES.ch6Lemon=[
  {flag:'ch6-lemon',value:'pending'},
  {around:[3.6,7.9],size:[2.2,1.1]},
  {cam:[3.9,7.6]}, {zoom:1.5,time:.8}, {wait:.3},
  {talk:'Tom',lines:[`This coin has flown nine thousand nine hundred miles in my pocket, and it never earned one SkyMile.`]},
  {talk:'TNB',lines:[`Then give it somewhere to land, babe.`]},
  ch6Coin('lemoncoin'),
  // Nobody speaks from the click until the colour is back. Nara jumps for the lemon as it falls (the block falls apart 7.1 s in, the lemon lands about 8.1 s).
  {all:[{blockbreak:'griffith'},{seq:[{wait:7.7},ch6Hop('nara',30,.5)]}]},
  {flag:'bb-griffith'},
  {talk:'Tom',lines:[`It worked! It worked on purpose!`]},
  {talk:'TNB',lines:[`Look at her face. That dog has no zest for it at all.`]},
  {hearts:'nara'},
  {talk:'TNB',lines:[`He's a hill again. Goodnight, sir. I'm still coming up for a nap on Sunday.`]},
  {talk:'Tom',lines:[`He liked the naps.`]},
  {talk:'TNB',lines:[`I know. That's why I'm going.`]},
  {cam:null}, {zoom:1,time:.8},
  {flag:'ch6-lemon'},
  {toast:'Goal: Soundstage 7. TNB has a hat to open.',time:6}
];
// 17. The hat (Soundstage 7).
SCENES.ch6Hat=[
  {flag:'ch6-hat',value:'pending'},
  {call:()=>ch4Table(0)},
  {place:'tom',at:[9,11],dir:'up'}, {place:'tnb',at:[8,11],dir:'up'}, {place:'nara',at:[10,11],dir:'up'},
  {cam:[9.2,9.6]}, {zoom:1.4,time:.7}, {wait:.4},
  {talk:'TNB',lines:[`My first award. I've had it for nine days.`]},
  {talk:'Tom',lines:[`You don't have to use it. We could look for another way.`]},
  {talk:'TNB',lines:[`Babe. There's a hat stuck in a block, and I'm wardrobe. It was an honor just to be nominated.`]},
  ch6Coin('hatcoin'),
  {blockbreak:'stage7'},
  {flag:'bb-stage7'},
  {talk:'TNB',lines:[`And THAT is why you put the table back.`]},
  {prop:'mega',kind:'megaphone',set:{map:'stage7',x:13,y:11,show:true}},
  {walk:'tnb',to:routeTo('tnb',12,11),speed:.2}, {face:'tnb',dir:'right'}, {wait:.3},
  {call:()=>sfx.pickup&&sfx.pickup()},
  {walk:'tnb',to:routeTo('tnb',16,9),speed:.2}, {propTo:'mega',field:'x',to:16.5,time:.1}, {prop:'mega',kind:'megaphone',set:{y:8.4}},
  {talk:'TNB',lines:[`Great take.`]},
  {walk:'tnb',to:routeTo('tnb',9,11),speed:.2}, {face:'tnb',dir:'up'},
  {talk:'Tom',lines:[`You just gave away the only award you ever won.`]},
  {talk:'TNB',lines:[`I've still got the gold steamer. And I've got a babe who flew out to watch me work. I'm still on a streak.`]},
  {cam:null}, {zoom:1,time:.8},
  {flag:'ch6-hat'},
  {toast:'Goal: Tom\'s porch. Call home.',time:6}
];
// 18. The call home. Tom on his porch; the three Long Island scenes fill the screen with Tom and TNB in the corner (engine/video-call.js).
const CH6_FAM=(map)=>({
  hollow:[{id:'rose',at:[16,11],dir:'right'},{id:'deedee',at:[17,12],dir:'up'},{id:'grace',at:[15,12],dir:'right'},{id:'boppy',at:[19,11],dir:'left'},{id:'amy',at:[18,12],dir:'up'}],
  sundial:[{id:'boppy',at:[10,10],dir:'up'},{id:'rose',at:[11,10],dir:'up'},{id:'deedee',at:[9,10],dir:'up'},{id:'grace',at:[12,10],dir:'up'},{id:'amy',at:[13,10],dir:'up'}],
  schoolyard:[{id:'amy',at:[17,9],dir:'right'},{id:'grace',at:[19,10],dir:'up'},{id:'rose',at:[16,10],dir:'up'},{id:'deedee',at:[20,9],dir:'left'},{id:'boppy',at:[21,10],dir:'left'}]})[map];
SCENES.ch6Call=[
  {flag:'ch6-done',value:'pending'},
  {walk:'tom',to:routeTo('tom',6,17),speed:.2}, {face:'tom',dir:'down'},
  {place:'tnb',at:[7,17],dir:'down'}, {place:'nara',at:[5,17],dir:'down'},
  {prop:'ball',kind:'ball',set:{map:'jpark',x:5,y:17.3,z:0,show:true}},
  {wait:.5}, {call:()=>sfx.pickup&&sfx.pickup()},   // Tom makes a video call; Nara is asleep on the gold ball
  {talk:'Deedee',lines:[`My favorite son! Did you eat?`]},
  {talk:'Tom',lines:[`Mom, get everybody. Rose's coin, Dad's coin and Amy's coin. I know what they're for!`]},
  {talk:'Deedee',lines:[`Slow down. You sound like your father with a fish.`]},
  {talk:'Tom',lines:[`Every coin goes back into the little round hole in its own block. The block breaks, the color comes back, and everything that woke up goes back to normal. Nara figured it out.`]},
  {talk:'Grace',lines:[`The round hole is where the coin came OUT! Tata, I drew that hole on every single page!`]},
  {talk:'Deedee',lines:[`Then we're going to the pond. All of us, together. Amy, hold the phone up so your brother can see.`]},
  // The pond
  {fade:'out',time:.6},
  {callto:{map:'hollow',view:[17,13],cast:CH6_FAM('hollow')}}, {callframe:true},
  {cam:[17.2,10.9]}, {zoom:1.55,time:.01},
  {fade:'in',time:.7},
  {talk:'Rose',lines:[`But it's my treasure.`]},
  {talk:'Deedee',lines:[`Cozy Rosie, that dragonfly has been stuck in there a long time.`]},
  {face:'rose',dir:'up'}, {wait:.8},
  {talk:'Rose',lines:[`...Okay. Fly, bug.`]},
  ch6Coin('dragonflycoin'),
  {blockbreak:'hollow'},
  {flag:'bb-hollow'},
  {talk:'Rose',lines:[`It's a GUMBALL MACHINE! You put the coin in and the bug comes out!`]},
  {talk:'Grace',lines:[`That's not how gumball machines work.`]},
  {talk:'Rose',lines:[`It is NOW.`]},
  {all:[ch6Hop('rose',34,.5),{seq:[{wait:.2},ch6Hop('rose',34,.5)]}]},
  {talk:'Tom',lines:[`I saw it! Amy, hold the phone still!`]},
  {talk:'Amy',lines:[`I AM holding it still. Rose is jumping.`]},
  // Sundial Hollow
  {fade:'out',time:.6},
  {callto:{map:'sundial',view:[10,12],cast:CH6_FAM('sundial')}},
  {cam:[10.5,8.9]}, {zoom:1.4,time:.01},
  {fade:'in',time:.7},
  {talk:'Boppy',lines:[`Gold like my teeth. Best thing I ever caught.`]},
  {talk:'Rose',lines:[`Boppy, you have to put it in.`]},
  {talk:'Boppy',lines:[`Have to? I WANT to. Gold is for keeping. Fish are for jumping.`]},
  ch6Coin('fishcoin'),
  {blockbreak:'sundial'},
  {flag:'bb-sundial'},
  {talk:'Boppy',lines:[`...He was a small one anyway.`]},
  {talk:'Deedee',lines:[`You gave away your gold, hubby.`]},
  {talk:'Boppy',lines:[`I've got plenty left.`]},   // he grins and taps a gold tooth (no frame for it yet)
  {talk:'Deedee',lines:[`I paid for those.`]},
  // The kickball field
  {fade:'out',time:.6},
  {callto:{map:'schoolyard',view:[18,12],cast:CH6_FAM('schoolyard')}},
  {cam:[18.5,7.9]}, {zoom:1.3,time:.01},
  {fade:'in',time:.7},
  {talk:'Amy',lines:[`My one gold star.`]},
  {talk:'Grace',lines:[`Mom, you give out forty of those a week.`]},
  {talk:'Amy',lines:[`I give them out. Nobody ever gave ME one.`]},
  {talk:'Amy',lines:[`...Moss needs his shoe.`]},
  ch6Coin('kickcoin'),
  {all:[{blockbreak:'schoolyard'},{seq:[{wait:8.1},ch6Hop('amy',30,.5)]}]},
  {flag:'bb-schoolyard'},
  {talk:'Amy',lines:[`Monday morning just got a lot easier to explain.`]},
  {talk:'TNB',lines:[`Amy! Put me down for nine today. And put Tom down for eight.`]},
  {talk:'Amy',lines:[`Nine? I'm not counting yours. You're a professional.`]},
  // The end of the call
  {talk:'Grace',lines:[`That's all six. Tata, I need a bigger chart.`]},
  {talk:'Deedee',lines:[`Good. Now who is DOING this? Somebody is going around with a flashbulb.`]},
  {talk:'Tom',lines:[`I don't know yet, Mom. I have three more bulbs for your drawer.`]},
  {talk:'Deedee',lines:[`The drawer is ready.`]},
  {talk:'Grace',lines:[`Tata, one more thing. The library is WHISPERING. Like actually. Page says it's fine. It's NOT fine. Come home.`]},
  {fade:'out',time:.6},
  {callback:true}, {callframe:false}, {cam:null}, {zoom:1,time:.01},
  {fade:'in',time:.7},
  {talk:'TNB',lines:[`The library is whispering. Is that not just... its job?`]},
  {talk:'Tom',lines:[`Not on Long Island. On Long Island, the library shushes YOU.`]},
  {wait:.6},
  {talk:'Tom',lines:[`They did all three, and I watched it on a phone.`]},
  {talk:'TNB',lines:[`Then go and watch the next one in person. I'll feed Bready. Fifty and fifty, and I'll sing.`]},
  {prop:'ball',hide:true},
  {party:null},
  {fade:'out',time:.8}, {card:6,done:true,time:3.4}, {flag:'ch6-done'}, {fade:'in',time:.8},
  {save:true},
  {toast:'Chapter 6 complete! When you\'re ready, Sol at Angel City Cab Co. flies you home for chapter 7.',time:6}
];
TRIGGERS.push(
  {id:'ch6-arrive',map:'blvd',when:{...CH6,notFlag:'ch6-goal'},scene:'ch6Arrive'},
  {id:'ch6-kitchen',map:'tomhouse',when:{...CH6,flag:'ch6-goal',notFlag:'ch6-tnb'},scene:'ch6Kitchen'},
  {id:'ch6-nara',map:'jpark',when:{...CH6,flag:'ch6-tnb',notFlag:'ch6-nara'},scene:'ch6Nara'},
  {id:'ch6-park',map:'oakpark',when:{...CH6,flag:'ch6-nara',notFlag:'ch6-park',test:()=>inParty(nara)},scene:'ch6Park'},
  {id:'ch6-play',map:'oakpark',at:[1,4,10,10],when:{...CH6,flag:'ch6-park',notFlag:'ch6-play'},scene:'ch6Gallery'},
  {id:'ch6-garden',map:'oakpark',at:[15,4,24,10],when:{...CH6,flag:'ch6-park',notFlag:'ch6-garden'},scene:'ch6Spy'},
  {id:'ch6-picnic',map:'oakpark',at:[1,13,10,20],when:{...CH6,flag:'ch6-park',notFlag:'ch6-picnic'},scene:'ch6Stuffer'},
  {id:'ch6-oak',map:'oak',when:{...CH6,notFlag:'ch6-oak'},scene:'ch6Oak'},
  {id:'ch6-boss',map:'crown',when:{...CH6,flag:'ch6-ladder',notFlag:'ch6-boss'},scene:'ch6Boss'},
  {id:'ch6-after',map:'crown',when:{...CH6,flag:{'battle:chairman':'win'},notFlag:'ch6-clear'},scene:'ch6AfterBoss'},
  {id:'ch6-discovery',map:'oakpark',when:{...CH6,flag:'ch6-clear',notFlag:'ch6-disc'},scene:'ch6Discovery'},
  {id:'ch6-end',map:'jpark',when:{...CH6,flag:'ch6-disc',notFlag:'ch6-street'},scene:'ch6End'},
  {id:'ch6-crock',map:'tomhouse',when:{...CH6,flag:'ch6-street',notFlag:'ch6-ret'},scene:'ch6Crock'},
  {id:'ch6-lemon',map:'griffith',at:[1,1,8,9],when:{...CH6,flag:'ch6-ret',notFlag:'ch6-lemon'},scene:'ch6Lemon'},
  {id:'ch6-hat',map:'stage7',when:{...CH6,flag:'ch6-lemon',notFlag:'ch6-hat'},scene:'ch6Hat'},
  {id:'ch6-call',map:'jpark',when:{...CH6,flag:'ch6-hat',notFlag:'ch6-done'},scene:'ch6Call'}
);
// The park holds still until Bernadette's briefing; each lookout holds still until its story fight.
const CH6_LOOKOUT_FLAG={peanutgallery:'ch6-play',twigspy:'ch6-garden',cheekstuffer:'ch6-picnic'};
HOLD_RULES.push(n=>STORY.chapter===6&&currentMap.id==='oakpark'&&(flag('ch6-park')!==true||(CH6_LOOKOUT_FLAG[n.monster]&&flag(CH6_LOOKOUT_FLAG[n.monster])!==true)));

// Map changes. They check flags (not events), so they also hold after loading a save.
// The little door in the Old Oak (row 4) comes off once the secret knock works.
function ch6OpenDoor() {
  const M=worlds.oakpark; if(!M||M.doorOpen) return;
  const o=M.objects.find(o=>o.kind==='oakdoor');
  if(o) { M.objects.splice(M.objects.indexOf(o),1); for(const x of [12,13]) M.objectAt.delete(key(x,4)); }
  for(const x of [12,13]) tile(M,x,4,'path');
  if(M.sealedDoor) { for(const [k,p] of M.sealedDoor) M.portals.set(k,p); M.sealedDoor=null; }   // give the doorway back (see ch6SealDoor)
  M.doorOpen=true; M.mini=null;
}
// Until the knock works the little door must be solid. Its two tiles are exits into the Old Oak, and the plate mask clears solid on every
// exit tile, so without this Tom could walk straight in around the puzzle (phone report, 2026-10-31: stuck inside with the stale knock goal).
function ch6SealDoor() {
  const M=worlds.oakpark; if(!M||M.doorOpen||M.sealedDoor) return;
  M.sealedDoor=new Map();
  for(const x of [12,13]) { const k=key(x,4); if(M.portals.has(k)) { M.sealedDoor.set(k,M.portals.get(k)); M.portals.delete(k); } M.solid[4*M.w+x]=1; }
  M.mini=null;
}
// The rope ladder up the middle of the Old Oak (the shaft in columns 11 and 12, rows 3 to 5, between the crown landing and the middle landing;
// the `ladder` cells in the oak spec) comes down once Nara rides the bucket. It is drawn live over the painting (below).
function ch6LowerLadder() {
  const M=worlds.oak; if(!M||M.ladderDown) return;
  const gap=M.objects.find(o=>o.kind==='oakgap');   // the "drop" sign above the middle landing goes once there is a ladder
  if(gap) { M.objects.splice(M.objects.indexOf(gap),1); for(let y=gap.y;y<gap.y+gap.h;y++) for(let x=gap.x;x<gap.x+gap.w;x++) M.objectAt.delete(key(x,y)); }
  for(const [x,y] of (M.spec&&M.spec.ladder)||[]) tile(M,x,y,'ladder');
  M.ladderDown=true; M.mini=null;
}
STORY_WORLD.push(()=>{
  if(STORY.mode!=='full') return;
  if(flag('ch6-door')||STORY.chapter>6) ch6OpenDoor(); else if(STORY.chapter===6) ch6SealDoor();
  if(flag('ch6-ladder')||STORY.chapter>6) ch6LowerLadder();
  // Chairman Cheeks stays out of sight until the party climbs into the crown, and leaves after.
  const b=findMonster('chairman'); if(!b) return;
  b.mscale=1.5;
  const under=STORY.chapter<6||(STORY.chapter===6&&!flag('ch6-boss'))||!!flag('ch6-wrap');
  if(under&&!b.sunk&&!b.fin) { b.sunk={x:b.x,y:b.y}; b.x=0; b.y=0; b.move=null; b.hidden=true; }
  else if(!under&&b.sunk) { b.x=b.sunk.x; b.y=b.sunk.y; b.sunk=null; b.hidden=false; }
});

// Nara digs up a cache (a fresh dirt mound in the park).
function ch6Mound(o) {
  if(STORY.mode!=='full'||STORY.chapter!==6||!flag('ch6-park')) return false;
  const C=CH6_CACHES.find(k=>k.c===o.dig); if(!C) return false;
  if(ch6Dug(C.c)) { openDialog(o.name,['A hole. Nara is very proud of it. She checks on it every time she walks past.']); return true; }
  if(!inParty(nara)) { openDialog(o.name,['Fresh dirt. Somebody with a better nose should dig here.']); return true; }
  if(flag(C.fight)!==true) { openDialog('TNB',['Nara wants to dig, babe. But that thing in '+C.place+' is watching us. Lookouts first.']); return true; }
  playScene('ch6Dig_'+C.c); return true;
}
// The secret knock: three knocks in a row, in the order of the acorns on the scraps (one, two, three).
const CH6_KNOCKS=['TAP TAP','SCRATCH','CHITTER','LET NARA BARK'];
function ch6Knock(o) {
  if(STORY.mode!=='full'||STORY.chapter!==6||flag('ch6-door')) return false;
  // ch6-scraps is only set at the end of the last dig scene. If that scene was cut short (app closed, old save), all three
  // digs are still recorded, so the door works it out itself and recaps the knock.
  let recap=null;
  if(!flag('ch6-scraps')&&CH6_CACHES.every(k=>ch6Dug(k.c))) {
    setFlag('ch6-scraps',true);
    recap='TNB: "We have all three scraps, babe. One acorn: TAP TAP. Two acorns: SCRATCH. Three acorns: CHITTER."';
  }
  if(!flag('ch6-scraps')) {
    const n=CH6_CACHES.filter(k=>ch6Dug(k.c)).length;
    openDialog(o.name,['A little round door with an acorn for a knocker. Somebody behind it\'s chittering.',
      'TNB: "We need the whole knock, babe. '+(n?'We have '+n+' of 3 scraps.':'Bernadette said the lookouts know it. Nara can dig up the rest.')+'"']);
    return true;
  }
  const seq=[];
  const ask=()=>openChoice('Little door',[...(recap&&!seq.length?[recap]:[]),seq.length?'Knock '+(seq.length+1)+' of 3. (So far: '+seq.join(', ')+'.)':'Tom lifts the acorn knocker. Knock 1 of 3.'],
    CH6_KNOCKS.map(k=>({label:k,fn:()=>{
      if(k==='LET NARA BARK') { sfx.bark&&sfx.bark(); openDialog('Little door',['WOOF!','From inside, a tiny voice: "Was that a DOG? Nobody open the door! NOBODY!"','TNB: "Okay. That was on us."']); return; }
      seq.push(k); sfx.bonk&&sfx.bonk();
      if(seq.length<3) { ask(); return; }
      if(seq.join('|')===CH6_KNOCK.join('|')) { playScene('ch6Door'); return; }
      sfx.nope&&sfx.nope();
      openDialog('Little door',['Silence. Then, from inside: "Wrong knock. Go away."',
        'TNB: "'+pick(['One acorn first. Then two. Then three. Count the acorns, babe.','The scraps have acorns on them. One, two, three. That\'s the order.','Wrong order. The acorns tell us the order.'])+'"']);
    }})));
  ask(); return true;
}
// The dog park: throw something for Nara (Heart-Trace).
const CH6_THROWS=[
  {label:'A STICK',no:'Nara watches the stick fly. She looks at Tom. She doesn\'t do sticks. She\'s never done sticks.'},
  {label:'A TENNIS BALL',no:'Nara brings a ball back. It\'s not that ball. It\'s a different dog’s ball. The different dog is very upset.'},
  {label:'TOM’S SHOE',no:'TNB: "Babe. No." Tom puts his shoe back on.'},
  {label:'A HEEL OF SOURDOUGH',ok:true}];
function ch6Throw(o) {
  if(STORY.mode!=='full'||STORY.chapter!==6||!inParty(nara)||!flag('ch6-park')||flag('ch6-fetch')) return false;
  openChoice('Dog park',['A whole dog park, and Nara hasn\'t played in three days. She sits. She stares at Tom.','What does Tom throw?'],
    CH6_THROWS.map(t=>({label:t.label,fn:()=>{ if(t.ok) playScene('ch6Fetch'); else { sfx.nope&&sfx.nope(); openDialog('Nara',[t.no]); } }})));
  return true;
}
// The war room corkboard and the pantry bucket.
function ch6Board(o) {
  if(STORY.mode!=='full'||STORY.chapter!==6||flag('ch6-board')) return false;
  playScene('ch6Board'); return true;
}
function ch6Bucket(o) {
  if(STORY.mode!=='full'||STORY.chapter!==6||flag('ch6-ladder')) return false;
  if(!flag('ch6-board')) { openDialog(o.name,['A bucket on a rope. The rope runs up over a branch and across to the middle of the trunk.','TNB: "Supply line of some kind. I bet the war room knows."']); return true; }
  if(!inParty(nara)) { openDialog(o.name,['It needs about forty pounds in it. Nobody here weighs forty pounds.']); return true; }
  playScene('ch6Ladder'); return true;
}
const LE_pressAction_ch6=pressAction;
pressAction=function() {
  if(!transition&&!intro.active&&!dialog.active&&!player.move&&STORY.mode==='full') {
    const t=facingTarget(),v=t&&t.value;
    if(t&&t.kind==='object') {
      if(v.dig&&ch6Mound(v)) return;
      if(v.knock&&ch6Knock(v)) return;
      if(v.dogpark&&ch6Throw(v)) return;
      if(v.warboard&&ch6Board(v)) return;
      if(v.bucket&&ch6Bucket(v)) return;
    }
  }
  return LE_pressAction_ch6();
};
// The Old Oak is painted and lit by its own lanterns, so the dark is a soft pool around Tom, not a blackout. In chapter 6 one soft golden pulse always
// marks the next thing to do: the corkboard, then the bucket, then the hooks above the shaft. Once Nara has lowered the ladder it is drawn live over the
// painting: a rope ladder from the hooks on the crown landing down to the middle landing, swaying a little.
STORY_MAPFX.push(time=>{
  const M=currentMap; if(M.id!=='oak') return;
  const p=position(player),px=(p.x+.5)*T,py=(p.y+.5)*T,c=gfx;
  const g=c.createRadialGradient(px,py,T*3,px,py,T*9); g.addColorStop(0,'rgba(20,12,6,0)'); g.addColorStop(1,'rgba(20,12,6,.32)');
  c.fillStyle=g; c.fillRect(0,0,M.w*T,M.h*T);
  if(STORY.mode==='full'&&STORY.chapter===6&&!flag('ch6-boss')) {
    const t=!flag('ch6-board')?[5.8,2.2,2.3]:!flag('ch6-ladder')?[23,4.3,1.5]:[11.95,2.7,2.0];   // x, y (tiles), radius
    const k=.5+.5*Math.sin(time*3.2),r=t[2]*T*(.92+.14*k),gx=t[0]*T,gy=t[1]*T;
    const h=c.createRadialGradient(gx,gy,0,gx,gy,r); h.addColorStop(0,'rgba(255,226,140,'+(.34+.3*k)+')'); h.addColorStop(.55,'rgba(255,196,90,'+(.14+.14*k)+')'); h.addColorStop(1,'rgba(255,190,80,0)');
    c.save(); c.globalCompositeOperation='lighter'; c.fillStyle=h; c.fillRect(gx-r,gy-r,r*2,r*2); c.restore();
    for(let i=0;i<4;i++) { const a=time*.9+i*1.57,q=.5+.5*Math.sin(time*4+i*2.1); c.globalAlpha=.35+.5*q; rect(Math.round(gx+Math.cos(a)*r*.55)-1,Math.round(gy+Math.sin(a)*r*.4)-1,3,3,'#fff1b8'); }
    c.globalAlpha=1;
  }
  if(!M.ladderDown) return;
  const cx=11.95*T,half=1.0*T,top=2.7*T,bot=6.15*T,sway=Math.sin(time*1.3)*.04*T;
  // This draws over the actors, so it fades out where the party is climbing, otherwise the rungs would hide them.
  const climbers=[player,...followers].map(a=>position(a)).filter(q=>Math.abs(q.x-11.5)<1.1).map(q=>[(q.y+1)*T-1.7*T,(q.y+1)*T+2]);
  const fade=y=>climbers.some(([a,b])=>y>=a&&y<=b)?.12:1;
  for(const s of [-1,1]) for(let y=top;y<bot;y+=4) { gfx.globalAlpha=fade(y); rect(cx+s*half-1+sway*.4,y,4,4,'#2b1d12'); rect(cx+s*half+sway*.4,y,2,4,'#d9bd8a'); }
  for(let y=top+.12*T;y<bot-.05*T;y+=.26*T) { const sw=sway*(1-(y-top)/(bot-top)*.6); gfx.globalAlpha=fade(y); rect(cx-half+sw*.4,y,half*2+2,4,'#2b1d12'); rect(cx-half+sw*.4,y+1,half*2+2,2,'#b98a52'); }
  gfx.globalAlpha=1;
  rect(cx-half-3,top-3,half*2+8,6,'#2b1d12'); rect(cx-half-2,top-2,half*2+6,3,'#8a8f98');   // the hooks on the crown landing
});

// Tips for the chapter 6 story fights and Chairman Cheeks.
TUTORIALS.ch6gallery={
  setup() { B2.heart=Math.max(B2.heart,30); b2Render(); },
  tips:[
    {id:'heckled',who:'*',when:()=>b2LiveParty().some(p=>p.st.heckled),text:'Heckled: WARMTH -30%, so kind moves and heals go weaker. It wears off in a turn or two.'},
    {id:'weak',who:'*',text:'The Peanut Gallery is weak to Chatter and Cozy, and shrugs off Kinetic. TNB’s Jump Scare is Chatter. B Inspects it.'},
    {id:'tombo',who:['tom','tnb'],tombo:'tnb1',when:u=>b2TomboRows(u).some(r=>r.T.id==='tnb1'&&!r.why),text:'▲ ATTACK, TOMBO: Popcorn Jump. Cozy, on every enemy.'}]};
TUTORIALS.ch6spy={tips:[
  {id:'dodge',who:'*',text:'The Twig Spy dodges a lot of single hits. Hits on everyone never miss, like Popcorn Jump.'},
  {id:'spotted',who:'*',when:()=>b2LiveParty().some(p=>p.st.spotted),text:'Spotted: that person takes 35% more damage for a while. Tom can DEFEND them (▶︎).'}]};
TUTORIALS.ch6stuffer={tips:[
  {id:'vp',who:'*',text:'The Cheek Stuffer is tough and steals VP. Splash and Chatter work; it shrugs off Kinetic. Tom’s Starter Splash is Splash.'},
  {id:'kind',who:'nara',dir:'up',text:'Squirrel crews love Nara’s Puppy Dog Eyes and TNB’s moves. A full Warmth bar sends it home happy.'}]};
TUTORIALS.chairman={tips:[
  {id:'cache',who:'nara',when:()=>B2.foes.some(f=>f.D.inert&&b2Alive(f)),text:'An Acorn Cache! Nara digs it up for DOUBLE damage. Break it before the Chairman eats it and heals.'},
  {id:'cache2',who:'*',when:()=>B2.foes.some(f=>f.D.inert&&b2Alive(f)),text:'DIG UP is coming: break the Acorn Cache (back row) before the Chairman’s next turn, or it eats it and heals.'},
  {id:'share',who:'*',dir:'down',care:1,text:'Nobody has ever shared with it. ▼ Bag, SHARE A SNACK. Three times and it gives up happy. Anyone can do it.'},
  {id:'stash',who:['tom','tnb'],tombo:true,when:u=>B2.foes.some(f=>f.boss&&f.shield)&&b2TomboRows(u).some(r=>!r.why),text:'THE BIG STASH is coming. Any TOMBO smashes its guard in one go.'},
  {id:'stash2',who:'*',when:()=>B2.foes.some(f=>f.boss&&f.shield),text:'THE BIG STASH on everyone next turn! Break its guard: 2 Kinetic or Splash hits, or any Tombo.'}]};

// ======================================================================================================
// CHAPTER 7: The Whispering Stacks. Sol flies Tom home (storyTripSteps sets chapter 7). The Hush Library is whispering:
// every book in the Stacks is repeating everything it ever overheard. Party: Tom, Grace and Rose (nobody else can join).
// Flags, in story order: ch7-sol (Sol's line), ch7-goal (Grace's text, in the Square), ch7-page (Page; the staff door
// opens), ch7-stacks (the whispers; the Stacks wake up), ch7-story (optional: story time, Heart-Trace), ch7-fic (The
// Cliffhanger), ch7-non (The Know-It-All), ch7-pic (Pop-Up Panic), ch7-cards (all three catalog cards), ch7-door (the
// password; the Reading Room opens), ch7-boss, battle:unread ('win'), ch7-clear (the coin), ch7-wrap (the Unread
// settles), ch7-hallend (Grace opened the block in the hall, scene ch7Hall; the painted cart is back), ch7-done (the library).
// ======================================================================================================
const CH7={mode:'full',chapter:7};
const CH7_CARDS=[
  {c:'fic',fight:'ch7-fic',n:1,letter:'S',title:'SECRETS OF THE SOUP DUMPLING'},
  {c:'non',fight:'ch7-non',n:2,letter:'H',title:'HOW TO WHISPER, VOLUME 2'},
  {c:'pic',fight:'ch7-pic',n:3,letter:'H',title:'HUSH, LITTLE LAMBY'}];
const CH7_AFTER=(lost,lines)=>[
  {if:()=>lost(),then:[{heal:true},{talk:'Grace',lines:['Okay. Everybody up. I\'m in charge of getting up. Up, up, UP.']}],else:[]},
  ...lines
];
// What each troublemaker leaves behind: a catalog card with a gold letter circled. All three: the password.
const ch7CardSteps=c=>{ const C=CH7_CARDS.find(k=>k.c===c); return [
  {call:()=>sfx.pickup()},
  {talk:'Grace',lines:['It dropped a card! An old catalog card. It says CARD '+C.n+' OF 3, and the title is '+C.title+'.','The first letter is circled in gold pen. '+C.letter+'.']},
  {call:()=>sfx.levelChime()},
  {toast:'Catalog card '+C.n+' of 3: the letter '+C.letter+'.',time:4},
  {if:()=>CH7_CARDS.every(k=>flag(k.fight)===true),then:[
    {flag:'ch7-cards'}, {wait:4.2},
    {talk:'Grace',lines:['That\'s all three cards, Tata. Card one, card two, card three. Three gold letters.']},
    {talk:'Tom',lines:['The three gold letters spell the password for the Reading Room doors. We enter them in card order: one, two, three.']},
    {talk:'Rose',lines:['S. H. H. ...Shh! The password is SHH!']},
    {talk:'Grace',lines:['I was about to say that.']},
    {toast:'Goal: the Reading Room doors (top of the hall). Put the gold letters in card order.',time:5}],else:[]}]; };

// 1. The Square: the bigger chart (story-ch07.md scene 1, ch7build stage 2). Tom has just thanked the plane (engine/travel.js ARRIVALS[7]); the girls
// come running in with the roll of paper. The chart and Rose rolled up in it are drawn stand-ins (engine/scene-props.js).
const ch7Row=(x0,x1,y)=>{ const t=[],d=x1>x0?1:-1; for(let x=x0+d;x!==x1+d;x+=d) t.push([x,y]); return t; };
SCENES.ch7Arrive=[
  {flag:'ch7-goal',value:'pending'},
  {zoom:2,time:.9},   // camera pushes in on Tom and the girls; out again when the chart opens
  {face:'tom',dir:'left'},
  {place:'grace',at:[13,22],dir:'right'}, {place:'rose',at:[5,22],dir:'right'}, {show:'grace'}, {show:'rose'},
  {prop:'chart',kind:'strip',set:{map:'town',follow:['grace','rose'],u:0}},
  {all:[{walk:'grace',to:ch7Row(13,22,22),speed:.1},{seq:[{wait:.3},{walk:'rose',to:ch7Row(5,12,22),speed:.11}]}]},
  {face:'grace',dir:'right'},
  {talk:'Grace',lines:['Tata! You came home! The library is still whispering. ALL the books at once, and they\'re telling everybody\'s SECRETS.']},
  {talk:'Rose',lines:['A book told me Boppy eats cookies in the car. In the CAR, Tata. Before DINNER.']},
  {talk:'Grace',lines:['A book told everybody I sing in the shower. Which is PRIVATE. Also I\'m very good.']},
  {call:()=>sfx.whoosh&&sfx.whoosh()},
  {talk:'Whispers',lines:['...psst... the uncle is back... psst... he says thank you to the airplane when he gets off...']},
  {talk:'Tom',lines:['I heard that from all the way over HERE! And it\'s true! I do thank the airplane!']},
  {talk:'Grace',lines:['Tata, that\'s not how airplanes work. They can\'t hear you.']},
  {talk:'Tom',lines:['It carried me all the way home, Grace. I\'m not going to just walk off.']},
  {talk:'Rose',lines:['I say thank you to the bathtub.']},
  {talk:'Tom',lines:['See? Rose gets it.']},
  {talk:'Grace',lines:['Page says everything is fine. Page has said fine eleven times. I counted. Nobody says fine eleven times if it\'s fine.']},
  {talk:'Tom',lines:['Then we\'re going in together. I watched the last three on a phone. I\'m seeing this one in person.']},
  {cam:[17,21.5]}, {zoom:1,time:.8},
  {call:()=>{ const P=SCENE_PROPS.chart,g=position(sceneActor('grace')),r=position(sceneActor('rose')); P.follow=null; P.x0=g.x+.5; P.y0=g.y+.78; P.x1=r.x+.5; }},
  {propTo:'chart',field:'u',to:1,time:1.6},
  {talk:'Grace',lines:['Good, because I made the bigger chart. It has six rows, and I left room for seven. A library doesn\'t whisper for no reason, Tata.']},
  // Rose tries to roll the chart back up from her end, and rolls herself up in it.
  {call:()=>sfx.whoosh&&sfx.whoosh()},
  {hide:'rose'}, {prop:'roseroll',kind:'roseroll',set:{map:'town',x:12,y:22}},
  {talk:'Rose',lines:['Help! I\'m stuck in Los Angeles!']},
  {talk:'Grace',lines:['Don\'t wrinkle row six!']},
  {talk:'Tom',lines:['First stop is Deedee\'s. I\'ve got three burnt bulbs for her drawer, and she\'s waiting for them.']},
  // The chart rolls up again with Rose coming out of it, and they head for Deedee's house.
  {call:()=>{ if(SCENE_PROPS.roseroll) SCENE_PROPS.roseroll.show=false; }}, {show:'rose'}, {place:'rose',at:[12,22],dir:'right'},
  {call:()=>{ const P=SCENE_PROPS.chart; P.follow=['grace','rose']; }},
  {propTo:'chart',field:'u',to:0,time:1.0},
  {trace:'grace-text'}, {hearts:'grace'},
  {propsClear:true}, {cam:null},
  {flag:'ch7-goal'},
  {toast:'Goal: Deedee and Boppy\'s house, on Rivituso Row. Three burnt bulbs for her drawer.',time:4.5}
];
// 1b. Deedee's kitchen: six in a row (story-ch07.md scene 2, ch7build stage 2). Deedee has the drawer open, Grace unrolls the chart and says the
// pattern out loud, everybody looks at Tom, Grace fills in row seven, the meteor, the pie crust. Drawn stand-ins: the bulbs, the chart over the table.
SCENES.ch7Kitchen=[
  {flag:'ch7-kitchen',value:'pending'},
  {prop:'chart',kind:'charttable',set:{map:'grands',x:12.1,y:6,w:3.4,h:3.7,crisp:true,show:false}},
  {prop:'bulbs',kind:'bulbs',set:{map:'grands',x:12.6,y:6.2,n:6,lit:0,gap:.5,show:true}},
  {cam:[12.3,8.5]},   // ch7t1: 12.3, not 11.5 (landscape cut the chart and Boppy off at the right edge)
  {place:'Deedee',at:[10,10],dir:'right'}, {place:'Boppy',at:[14,10],dir:'up'},
  {place:'tom',at:[9,11],dir:'right'}, {place:'grace',at:[11,11],dir:'up'}, {place:'rose',at:[8,11],dir:'right'},
  {talk:'Deedee',lines:['My favorite son! The drawer is open. Hand them over.']},
  {call:()=>{ SCENE_PROPS.bulbs.lit=3; sfx.pickup&&sfx.pickup(); }},
  {talk:'Tom',lines:['The movie studio, the kickball field and the picnic table. The last one came in a sandwich bag, Mom. It was evidence.']},
  {call:()=>{ SCENE_PROPS.bulbs.lit=6; sfx.pickup&&sfx.pickup(); }},
  {talk:'Deedee',lines:['Six, and every one the same. Sit down. Did you eat?']},
  {talk:'Tom',lines:['On the plane. Twice.']},
  {talk:'Deedee',lines:['That\'s not eating. That\'s a tray.']},
  {call:()=>{ SCENE_PROPS.chart.show=true; sfx.whoosh&&sfx.whoosh(); }},
  {talk:'Boppy',lines:['Gracie, my apple muffins are under there.']},
  {talk:'Grace',lines:['Your apple muffins are under California, Boppy. Don\'t move. I\'m presenting.',
    'Row one, the dragonfly. A flash. A grey patch. An orange block. A round hole. A burnt bulb. And something that woke up, holding a gold coin.',
    'Row two, the lemon. Row three, the fish. Row four, the hat. Row five, the kickball. Row six, the picnic basket. Every row has the same six boxes, and every box is checked.',
    'It\'s not six strange things. It\'s ONE strange thing, six times.']},
  {talk:'Rose',lines:['And the coin is the money for the gumball machine.']},
  {talk:'Grace',lines:['And every block is bigger than the one before. A plum, a grapefruit, a watermelon, a beach ball, a washing machine, a bathtub.']},
  {talk:'Boppy',lines:['My fish was no watermelon. Put down "rowboat."']},
  {talk:'Grace',lines:['The BLOCK was a watermelon, Boppy. That\'s not how charts work. You can\'t make it bigger because you want to.']},
  {talk:'Boppy',lines:['Then put a star next to it.']},
  {talk:'Grace',lines:['I did. The star means "Boppy says it was bigger." It\'s in the key.']},
  {talk:'Rose',lines:['There are a LOT of stars.']},
  {talk:'Grace',lines:['Now look at the last column. It says WHERE. Long Island. Los Angeles. Long Island. Los Angeles. Long Island. Los Angeles.']},
  {talk:'Tom',lines:['It goes back and forth.']},
  {talk:'Grace',lines:['It goes back and forth. Like YOU, Tata.']},
  // Everybody looks at Tom.
  {face:'Deedee',dir:'right'}, {face:'Boppy',dir:'down'}, {face:'grace',dir:'right'}, {face:'rose',dir:'right'}, {wait:.9},
  {talk:'Rose',lines:['Is it Tata?']},
  {talk:'Tom',lines:['It\'s not me! I have boarding passes! I kept every single one!']},
  {talk:'Deedee',lines:['Nobody thinks it\'s you, Tom. Whoever it is leaves their bulbs on the ground. You\'ve never left anything on the ground in your life.']},
  {talk:'Boppy',lines:['He cleaned up at his own birthday party. During the party.']},
  {talk:'Tom',lines:['It was a nice party! I wanted it to stay nice!']},
  {talk:'Grace',lines:['So row seven is on Long Island. And the library started whispering on Monday night. So I filled row seven in already.',
    'A flash. A grey patch. An orange block that\'s bigger than a bathtub. A round hole. A burnt bulb. And something that woke up, with a gold coin that has a book on it.']},
  {call:()=>{ SCENE_PROPS.chart.pencil=true; sfx.pickup&&sfx.pickup(); }},
  {talk:'Tom',lines:['You filled it in before we\'ve even been there?']},
  {talk:'Grace',lines:['In pencil. I\'ll go over it in pen when I\'m right.']},
  {talk:'Tom',lines:['What\'s this one down here? "MY MEET. TATA COMES."']},
  {note:['MY MEET.','TATA COMES.'],time:2.6},
  {talk:'Grace',lines:['That\'s not a clue. That\'s a reminder.']},
  {talk:'Tom',lines:['I\'ll be there.']},
  {talk:'Grace',lines:['I know. It\'s in pen.']},
  {talk:'Deedee',lines:['Seven times, on two sides of the country. I want to know who is doing it. And I want to know who raised them, because they can\'t pick up after themselves.']},
  {talk:'Boppy',lines:['A flash and no thunder. I saw one of those once. The night the meteor came down. Big as a Buick.']},
  {talk:'Deedee',lines:['It was a pebble. It went through the roof of Penny\'s shop.']},
  {talk:'Boppy',lines:['A Buick-sized pebble.']},
  {talk:'Grace',lines:['Should I put the meteor on the chart?']},
  {talk:'Deedee',lines:['Put it in the key. Under the star.']},
  {talk:'Tom',lines:['Dad, are you coming to the library?']},
  {talk:'Boppy',lines:['I\'m not setting one foot in that library. It knows things.']},
  {talk:'Deedee',lines:['The cookies in the car? I\'ve been vacuuming that car since before Tom was born, hubby. I didn\'t need a book to tell me.']},
  {talk:'Boppy',lines:['...What else does it know?']},
  {talk:'Deedee',lines:['Go and find out.']},
  {talk:'Boppy',lines:['I\'ll stay here and guard the apple muffins, Deary.']},
  {talk:'Deedee',lines:['You three stay together. Nobody goes anywhere alone. And Tom, this time you see it with your own eyes.']},
  {talk:'Tom',lines:['That\'s why I came home, Mom.']},
  {talk:'Deedee',lines:['One more thing. If a book down there says one word about my pie crust, you didn\'t hear it.']},
  {talk:'Rose',lines:['What about your pie crust?']},
  {talk:'Deedee',lines:['NOTHING about my pie crust. Go.']},
  {propsClear:true}, {cam:null},
  {flag:'ch7-kitchen'},
  {toast:'Goal: The Hush Library (BOOKS), at the top of the Square.',time:4.5}
];
// 2. The Hush Library: Page admits it is not fine (story-ch07.md scene 3, ch7build stage 3). Grace questions her with the chart. The staff door to the Stacks.
SCENES.ch7Page=[
  {flag:'ch7-page',value:'pending'},
  // ch7t1: Page used to walk onto the tile beside Tom, which pushed Grace up behind the low shelf (she looked like she was standing on it).
  {place:'rose',at:[6,12],dir:'up'}, {place:'tom',at:[7,12],dir:'up'}, {place:'grace',at:[8,12],dir:'up'},   // placed, not walked (the party comes in stacked on the door tile), three rows below Page so the huddle rule keeps the marks
  {walk:'Page',to:routeTo('Page',8,9),speed:.25}, {face:'Page',dir:'down'},
  {talk:'Page',lines:['Oh! Tom. Girls. Welcome to the Hush Library. Everything is fine.']},
  {talk:'Grace',lines:['Twelve.']},
  {talk:'Whispers',lines:['...psst... Page hums in the elevator... psst... Page has never finished Moby Dick... psst...']},
  {talk:'Page',lines:['...It\'s not fine. It started on Monday night, and it\'s coming up from the Stacks, the old part of the library downstairs.',
    'Every book down there is whispering everything it ever overheard.','That\'s seventy years of people reading quietly and thinking nobody was listening.']},
  {talk:'Tom',lines:['Books can HEAR? Oh no. I argue with my cookbooks!']},
  {talk:'Page',lines:['Books overhear EVERYTHING. That\'s why we whisper in here. It was never for the people. It\'s for the books.']},
  // Grace questions Page with her chart, one box at a time.
  {talk:'Grace',lines:['Page, on Monday night, was there a big flash?']},
  {talk:'Page',lines:['...How do you know about the flash?']},
  {talk:'Grace',lines:['It\'s on my chart. Is there a spot down there where all the color is gone?']},
  {talk:'Page',lines:['Who TOLD you?']},
  {talk:'Grace',lines:['Nobody told me. It\'s row seven. And is there a big orange block? Bigger than a bathtub?']},
  {talk:'Page',lines:['My returns cart is inside it. I put a sheet over it. And a sign.']},
  {talk:'Tom',lines:['What does the sign say?']},
  {talk:'Page',lines:['"WET FLOOR." It was the only sign I had.']},
  {talk:'Grace',lines:['And did you find a little burnt bulb on the floor?']},
  {talk:'Page',lines:['I catalogued it. It\'s in the card catalog under B. "Bulb, burnt, origin unknown."']},
  {talk:'Grace',lines:['Technically correct.']},
  {talk:'Page',lines:['Deeply concerning.']},
  {talk:'Tom',lines:['Page, why did you tell everybody it was fine?']},
  {talk:'Page',lines:['Because a library that isn\'t quiet gets closed. And then nobody reads ANY of them.']},
  {talk:'Rose',lines:['Are there monsters down there? Say yes.']},
  {talk:'Page',lines:['The Stacks have three sections: Fiction, Nonfiction and Picture Books.','The Reading Room is at the very back, and I think the whispering starts in there.',
    'But the Reading Room doors use the old card catalog lock, and I lost the password in 1998.']},
  {talk:'Grace',lines:['I have read every book in the kids section. Twice. I can read ALL the signs.']},
  {talk:'Page',lines:['Then you\'re in charge of the signs. Here. The staff door is open.']},
  {call:()=>{ sfx.thud(); sfx.doorIn&&sfx.doorIn(); }},
  {talk:'Page',lines:['Please be careful. And please, don\'t answer the books. It only encourages them.']},
  {flag:'ch7-page'},
  {toast:'Goal: the Stacks, through the STAFF ONLY door (back right of the library).',time:4.5}
];
// 3. The Stacks (story-ch07.md scene 4): the whispers tell on Tom and Rose, Pie crust, the ear-covering row, then the hall: Page's bedsheet, the block,
// Grace's boxes, the quiet grey shelf. The ears row is the approved ch7-ears-row picture drawn over the three of them. Tom pulling the sheet is
// still the ordinary Tom (the ch7-tom-poses sheet is not baked yet).
var ch7HushUntil=0;   // the whispers go quiet for a moment (the one second after Grace's answer, the door)
// ch7t1: the Stacks monsters are held where they stand for the whole scene. Before, the scene's opening clear-out walked them out of the
// picture around Tom at the door, straight into the hall, where three of them stood in a column at x 12 and walled the party off from the block.
const ch7StacksHold=on=>{ const M=worlds.stacks; if(M) for(const n of M.npcs) if(n.monster) { n.held=on; if(on) { n.path=[]; n.move=null; n.stageRoute=null; n.stageShoo=false; } } };
SCENES.ch7Stacks=[
  {call:()=>ch7StacksHold(true)},
  {flag:'ch7-stacks',value:'pending'},
  {talk:'Whispers',lines:['psst... psst... the uncle is here... the TALL one... psst... he talks to his bread...']},
  {talk:'Tom',lines:['I do talk to my bread! He\'s a very good listener.']},
  {talk:'Whispers',lines:['...psst... he sings to it too...']},
  {talk:'Tom',lines:['That\'s TNB! If you\'re going to gossip, get it right!']},
  {talk:'Rose',lines:['Tata. Tata. The books are looking at us.']},
  {talk:'Grace',lines:['Books can\'t look. They don\'t have... okay, that one has eyes.']},
  {talk:'Whispers',lines:['...psst... the small one... psst... she has a secret...']},
  {talk:'Rose',lines:['I ATE THE COOKIE DOUGH! And I jumped on Boppy\'s chair! And I moved Grace\'s bookmark!']},
  {talk:'Whispers',lines:['...psst... never mind... she tells everybody everything...']},
  {talk:'Rose',lines:['I don\'t HAVE secrets. I\'m too loud.']},
  {talk:'Whispers',lines:['...psst... Deedee\'s pie crust... psst... it comes from...']},
  {talk:'Tom',lines:['LA LA LA LA LA! I can\'t hear you! I promised my mother!']},
  // Tom covers Rose's ears, Rose covers Grace's, Grace covers Tom's. They stand in a row until the whisper gives up.
  {call:()=>{ const t=position(sceneActor('tom')); scenePropSet('ears','img',{show:true,map:'stacks',art:'stacks/ch7_ears',x:t.x+.9,y:t.y+1,w:2.9}); sfx.pickup&&sfx.pickup(); }},
  {hide:'tom'}, {hide:'grace'}, {hide:'rose'}, {wait:2.6},
  {call:()=>{ ch7HushUntil=Date.now()+2500; }},
  {propsClear:true}, {show:'tom'}, {show:'grace'}, {show:'rose'},
  {talk:'Grace',lines:['Is it over?']},
  {talk:'Tom',lines:['WHAT?']},
  // The hall: the floor goes grey, there is something the size of a golf cart under a bedsheet with a yellow sign in front.
  {flag:'ch7-hall'}, {call:()=>storyWorld()}, {cam:[12,9.5]},
  {all:[{walk:'tom',to:routeTo('tom',12,10),speed:.2},{seq:[{wait:.3},{walk:'grace',to:routeTo('grace',11,10),speed:.2}]},{seq:[{wait:.6},{walk:'rose',to:routeTo('rose',10,10),speed:.2}]}]},
  {face:'tom',dir:'right'}, {face:'grace',dir:'right'}, {face:'rose',dir:'right'}, {wait:.6},
  {cam:[15,9]},
  {talk:'Grace',lines:['The floor is grey. That\'s box two.']},
  {walk:'tom',to:routeTo('tom',14,10),speed:.2}, {face:'tom',dir:'right'}, {wait:.3},   // ch7t1: 14, not 15 (on 15 the WET FLOOR sign was drawn over him)
  {call:()=>{ setFlag('ch7-unsheet'); sfx.whoosh&&sfx.whoosh(); }}, {wait:.8},
  {talk:'Tom',lines:['It\'s an orange block as big as a golf cart! And there\'s a whole book cart inside it!']},
  {talk:'Rose',lines:['The books are FALLING OFF! And they\'re stuck in the air!']},
  {talk:'Grace',lines:['Bigger than a bathtub. Check.']},
  {walk:'grace',to:routeTo('grace',19,10),speed:.2}, {face:'grace',dir:'up'},
  {talk:'Grace',lines:['And there\'s the round hole. Check. It\'s exactly as big as a coin.']},
  {talk:'Tom',lines:['You got every box right, and you did it at Deedee\'s kitchen table.']},
  {talk:'Grace',lines:['I\'m going over it in pen.']},
  // Rose puts her ear against a grey shelf (the first grey shelf end, left of the runner to the Reading Room doors).
  {cam:[14,7.5]}, {walk:'rose',to:routeTo('rose',14,7),speed:.2}, {face:'rose',dir:'left'}, {wait:.5},
  {talk:'Rose',lines:['These books aren\'t whispering.']},
  {talk:'Grace',lines:['The grey ones are quiet. It\'s the only quiet spot down here.']},
  {talk:'Tom',lines:['It\'s the only part of the library that still works like a library.']},
  {talk:'Rose',lines:['I want to ride that cart.']},
  {talk:'Grace',lines:['Rose. It\'s in a block.']},
  {talk:'Rose',lines:['After.']},
  {talk:'Rose',lines:['When we put the coin in, will the books stop talking?']},
  {talk:'Grace',lines:['Everything that woke up goes back to the way it was, Rose. The big squirrel couldn\'t talk at all afterwards.']},
  {call:()=>{ ch7HushUntil=Date.now()+1000; }}, {wait:1.2},
  {talk:'Tom',lines:['If you can guess all of it before we get here, then it\'s no accident. Somebody stood right here on Monday night, in my nieces\' library.']},
  {talk:'Grace',lines:['And they didn\'t even take out a book.']},
  {talk:'Grace',lines:['FICTION is that way. NONFICTION is that way. PICTURE BOOKS are down there. The READING ROOM is at the top.','I can read every sign. Rose can\'t read yet.']},
  {talk:'Rose',lines:['I can read PICTURES. Pictures are harder.']},
  {talk:'Grace',lines:['...That\'s actually true.']},
  {talk:'Grace',lines:['The last box on row seven is something that woke up, with a coin. I bet it\'s behind those doors.']},
  {trace:'sisters-stacks'}, {hearts:'rose'},
  {talk:'Tom',lines:['Something in each of these sections must know a piece of the password. We\'ll ask nicely first. Then we\'ll ask nicely again, but louder.']},
  {talk:'Rose',lines:['Louder? In a LIBRARY?']},
  {cam:null},
  {call:()=>ch7StacksHold(false)},
  {flag:'ch7-stacks'},
  {toast:'Goal: Fiction (top left), Nonfiction (top right), Picture Books (bottom). Then the Reading Room doors (top).',time:5.5},
  {toast:'Tip: Picture Books has a story time chair. Rose has a book ready.',time:4}
];
// 4. Optional: story time. Which book does Rose want? (data in ch7Storytime below).
SCENES.ch7Story=[
  {flag:'ch7-story'},
  {talk:'Tom',lines:['Lamby’s Big Day. Page one. Lamby woke up and decided it was going to be a big day.']},
  {talk:'Rose',lines:['Do the voice. Do Lamby’s voice.']},
  {talk:'Tom',lines:['(a very small voice) Today I\'m going to jump on everybody.']},
  {talk:'Rose',lines:['THAT IS WHAT I DO.']},
  {talk:'Grace',lines:['Okay. That\'s actually a good book. Don\'t tell anyone I said that.']},
  {call:()=>{ ch7HushUntil=Date.now()+4000; sfx.whoosh&&sfx.whoosh(); }}, {wait:1.4},   // all around the rug, the picture books go quiet
  {talk:'A picture book',lines:['...again?']},
  {hearts:'rose'}, {trace:'storytime'}, {call:()=>sfx.levelChime()},
  {heal:true},
  {give:'bandage'},
  {toast:'Everyone is healed. Rose found a Dino Bandage in Lamby’s book.',time:3.5}
];
// 5. The three wings (story-ch07.md scene 6). A troublemaker in each one, each walking up before its first line.
SCENES.ch7Fic=[
  {flag:'ch7-fic',value:'pending'},
  {walk:'The Cliffhanger',to:routeBeside('The Cliffhanger'),speed:.25},
  {talk:'The Cliffhanger',lines:['And then... the uncle walked into Fiction... and he saw... he saw...']},
  {talk:'Tom',lines:['What did I see? Tell me! I love a twist!']},
  {talk:'The Cliffhanger',lines:['Find out next time!']},
  {talk:'Grace',lines:['That\'s SO annoying. Finish your SENTENCES.']},
  {talk:'The Cliffhanger',lines:['And his mother\'s favorite child... has always, ALWAYS been...']},
  {talk:'Tom',lines:['Been WHO? Me or Amy? Say it!']},
  {talk:'The Cliffhanger',lines:['Find out next time!']},
  {talk:'Tom',lines:['That was UNCALLED for!']},
  {battle:'cliffhanger',tut:'ch7cliff'},
  ...CH7_AFTER(()=>flag('battle:cliffhanger')!=='win',[
    {flag:'ch7-fic'},
    {talk:'Rose',lines:['Tata. What did you see? When you walked into Fiction?']},
    {talk:'Tom',lines:['I don\'t know, Cozy Rosie! And I don\'t know who Deedee\'s favorite is! This is worse than a season finale!']},
    ...ch7CardSteps('fic')])
];
SCENES.ch7Non=[
  {flag:'ch7-non',value:'pending'},
  {walk:'The Know-It-All',to:routeBeside('The Know-It-All'),speed:.25},
  {talk:'The Know-It-All',lines:['Actually, it\'s li-BRAR-y. Two Rs. Everybody says it wrong. Actually.']},
  {talk:'Grace',lines:['Actually, I KNOW that. Actually, I said it right.']},
  {talk:'The Know-It-All',lines:['Actually, you said it bossy.']},
  {talk:'Rose',lines:['Tata. It sounds like Grace.']},
  {talk:'Grace',lines:['It does NOT sound like me. Tata. Tell her.']},
  {talk:'The Know-It-All',lines:['Actually, Los Angeles is two thousand four hundred and seventy-five miles away. Everybody says three thousand. Actually.']},
  {talk:'Tom',lines:['THANK you! Finally, somebody else is counting!']},
  {talk:'Rose',lines:['Now it sounds like Tata.']},
  {talk:'Tom',lines:['...It does. Grace, it sounds like BOTH of us.']},
  {talk:'The Know-It-All',lines:['Actually, the password is none of your business. Actually.']},
  {battle:'knowitall',tut:'ch7know'},
  ...CH7_AFTER(()=>flag('battle:knowitall')!=='win',[
    {flag:'ch7-non'},
    {talk:'Grace',lines:['Tata. Am I a know-it-all? Be honest. Actually, don\'t be honest.']},
    {talk:'Tom',lines:['You know a lot, and you tell people. So do I. You got it from me, and I got it from Deedee.',
      'But that book never asked us one single question. We ask. That\'s why you\'re in charge of the signs down here.']},
    {talk:'Grace',lines:['...Okay. I can work on the asking part. A little. Starting tomorrow.']},
    {trace:'grace-knowitall'}, {hearts:'grace'},
    ...ch7CardSteps('non')])
];
SCENES.ch7Pic=[
  {flag:'ch7-pic',value:'pending'},
  {walk:'Pop-Up Panic',to:routeBeside('Pop-Up Panic'),speed:.2},
  {call:()=>sfx.whoosh()},
  {talk:'Pop-Up Panic',lines:['BOO!']},
  {talk:'Rose',lines:['AAAAH!']},
  {talk:'Rose',lines:['...Hey. HEY. Nobody scares ME. I do the scaring. That\'s MY job.']},
  {talk:'Pop-Up Panic',lines:['...Boo?']},
  {talk:'Rose',lines:['BOOOOOOO!']},
  {talk:'Pop-Up Panic',lines:['AAAAH!']},
  {talk:'Grace',lines:['Rose. You scared a book.']},
  {battle:'popup',tut:'ch7pop'},
  ...CH7_AFTER(()=>flag('battle:popup')!=='win',[
    {flag:'ch7-pic'},
    {talk:'Rose',lines:['Tata, did you see? I scared it back. It was TERRIFIED.']},
    {talk:'Tom',lines:['It was terrified. Best scaring I\'ve ever seen. Ten out of ten.']},
    {trace:'rose-boo'}, {hearts:'rose'},
    ...ch7CardSteps('pic')])
];
// 6. The password works (story-ch07.md scene 7): the Reading Room doors open, and every book stops whispering at once.
SCENES.ch7Door=[
  {flag:'ch7-door'},
  {call:()=>{ sfx.thud(); }}, {wait:.5}, {call:()=>{ sfx.pickup&&sfx.pickup(); }}, {wait:.4}, {call:()=>{ sfx.pickup&&sfx.pickup(); }}, {wait:.4},   // click, click
  {call:()=>{ sfx.thud(); sfx.doorIn&&sfx.doorIn(); }}, {wait:.6},   // CLUNK: the brass drawer slides shut by itself
  {call:()=>{ ch7OpenDoors(); storyWorld(); sfx.levelChime(); }},
  {wait:1.4},
  {talk:'A dry old voice',lines:['...Who\'s there?']},
  {talk:'Rose',lines:['Tata. The door talked.']},
  {talk:'Tom',lines:['The thing behind the door talked. Stay close.']},
  {toast:'Goal: the Reading Room.',time:4}
];
// 7. The Reading Room (story-ch07.md scene 8): The Unread, on the dais. Boss fight.
SCENES.ch7Boss=[
  {flag:'ch7-boss'}, {call:()=>storyWorld()},
  {hide:'The Unread'},
  {walk:'tom',to:routeTo('tom',9,7),speed:.25}, {face:'tom',dir:'up'},
  {place:'grace',at:[8,7],dir:'up'}, {place:'rose',at:[10,7],dir:'up'},
  {talk:'Grace',lines:['Tata. On the dais. It\'s a book. A really, REALLY big book.']},
  {call:()=>{ sfx.thud(); sfx.whoosh(); }},
  {show:'The Unread'}, {face:'The Unread',dir:'down'},
  {talk:'Rose',lines:['It\'s as big as a SUITCASE! And it has an EYE!']},
  {talk:'The Unread',lines:['...Visitors. Nobody comes to the Reading Room. Nobody has come since 1952.']},
  {talk:'Tom',lines:['Excuse me, sir. Are you the one who told the whole Square that I thank the airplane?']},
  {talk:'The Unread',lines:['You do. Every single time. I think it\'s lovely. That\'s why I told everybody.']},
  {talk:'The Unread',lines:['I\'m the oldest book in the Stacks. I\'ve sat on this shelf for seventy years, and in all that time nobody has checked me out or opened me. Not once.',
    'So I listened instead. Everybody who ever sat in this room thought nobody could hear them, and I heard ALL of it.',
    'On Monday night there was a flash out in the hall. For seventy years I had nothing to say it with. Now I do.',
    'If nobody will read me, then I\'ll read THEM. Out loud. To everybody.']},
  {talk:'Rose',lines:['You told everybody Boppy eats cookies in the car.']},
  {talk:'The Unread',lines:['He does. In the CAR.']},
  {talk:'Grace',lines:['You can\'t just tell people’s secrets! That\'s the rudest thing a book can do! That\'s a RULE!',
    'And what\'s your name? Your cover doesn\'t say anything. It only says "VOLUME ONE."']},
  {talk:'The Unread',lines:['Volume one of what? I don\'t know either. Nobody ever opened me to find out.']},
  {talk:'Rose',lines:['You don\'t have a picture on the front. That\'s why.']},
  {talk:'The Unread',lines:['...Is THAT why?']},
  {call:()=>sfx.pickup&&sfx.pickup()},   // Grace tugs Tom's sleeve and points at the gold edge showing between the pages
  {talk:'Grace',lines:['Tata. Gold, between the pages. That\'s my last box.']},
  {talk:'The Unread',lines:['Then read me. Go on. Nobody ever does.']},
  {talk:'Tom',lines:['Girls, behind me. No touching, please.']},
  {battle:'unread',tut:'unread'},
  {if:()=>flag('battle:unread')!=='win',then:[
    {heal:true},
    {if:()=>B3_CH_ON(7),then:[
      {talk:'Grace',lines:['Up, everybody. I\'m in charge now.','Tata, when it winds up THE END, shield everybody. And when it hides behind the Bookmark Ribbon, wait it out or strip the guard. Then somebody should just read it. Out loud.']}],else:[
      {talk:'Grace',lines:['Up, everybody. I\'m in charge now.','Tata, it TELLS us its chapter. Mystery, Chatter. Adventure, Kinetic. Read the message. And maybe somebody should just read it. Out loud. Three times.']}]},
    {toast:'Face The Unread and press A to try again. Everyone is healed.',time:5}],else:[]}
];
// 8. After the boss (story-ch07.md scene 9; won in the scene, or on a retry with A): the coin is the book's first bookmark. Tom tells the book what the coin
// does, the book chooses, Grace swaps the coin for her own bookmark, Tom lifts the book. Stage 4 carries it to the hall, where Grace opens the block.
SCENES.ch7AfterBoss=()=>[
  {flag:'ch7-clear'},
  // ch7t1: staged here. Unstaged, the boss rule lined the party up left of the dais (x 3 to 5), off the left of the phone screen, so nobody was seen in this scene.
  {place:'tom',at:[9,7],dir:'up'}, {place:'grace',at:[8,7],dir:'up'}, {place:'rose',at:[10,7],dir:'up'}, {cam:[9.5,5.5]},
  {call:()=>{ sfx.levelChime&&sfx.levelChime(); }},
  ...(flag('kind:unread')?[
    {talk:'The Unread',lines:['...You read me. Out loud. With VOICES.','Seventy years. That was the best chapter of my whole life. It was chapter one.']},
    {talk:'Rose',lines:['I did the dragon.']},
    {talk:'The Unread',lines:['You were a wonderful dragon.']}]:[
    {talk:'The Unread',lines:['...Fine. The end. I\'ll be quiet. I\'m very good at quiet. I\'ve had a lot of practice.']}]),
  {finale:'unread'},
  {call:()=>{ setFlag('ch7-wrap'); storyWorld(); sfx.whoosh(); }},
  ...(flag('kind:unread')?[
    {talk:'Grace',lines:['There was a dragon in you the whole time, and nobody knew!']},
    {talk:'The Unread',lines:['Neither did I. I only know chapter one. That\'s as far as anybody has ever read.']}]:[]),
  {call:()=>sfx.pickup()},   // the book settles on the lectern; the green lamps stop flickering; a gold coin sticks out between its pages
  {talk:'Grace',lines:['There\'s the coin! He\'s using it for a bookmark.']},
  {talk:'The Unread',lines:['The little books brought it to me on Monday night. It\'s the first bookmark I ever had. You don\'t need one until somebody opens you.']},
  {ch7Reveal:'coin'},
  {talk:'Grace',lines:['It\'s a book CART. I wrote down "a book." I\'m giving myself half a point.']},
  {face:'tom',dir:'left'},   // Grace reaches for the coin; Tom puts a hand on her shoulder
  {talk:'Tom',lines:['Grace, wait. He should know what it does first.',
    'Sir, that coin opens the orange block in the hall. When it does, everything that woke up on Monday night goes back to the way it was. The last one was a squirrel. He couldn\'t talk afterwards.']},
  {talk:'The Unread',lines:['I know. I heard the one in charge explain it out in the hall. Books overhear everything.',
    ...(flag('kind:unread')?['I talked for four days, and everybody covered their ears. You read to me for five minutes, and it was the best day I ever had.']:
      ['I talked for four days, and nobody came to listen. Maybe the quiet ones get read.']),
    'A book isn\'t supposed to talk. A book is supposed to be READ. So take the coin. But I have conditions.']},
  {talk:'Grace',lines:['I LOVE conditions.']},
  {talk:'The Unread',lines:['One. Somebody reads the rest of me. All of it. Out loud.']},
  {talk:'Grace',lines:['Me. Saturdays. I\'ll do every voice.']},
  {talk:'The Unread',lines:['Two. The small loud one is always the dragon.']},
  {talk:'Rose',lines:['I was ALREADY always the dragon.']},
  {talk:'The Unread',lines:['Three. I\'ve only just got a place, and I\'d hate to lose it. I\'m going to need a new bookmark.']},
  {talk:'Grace',lines:['You can have mine. I bedazzled it myself.']},   // Grace takes a sparkly bookmark covered in plastic gems out of her notebook
  {talk:'The Unread',lines:['It says, "THIS IS GRACE\'S PAGE. DO NOT MOVE IT. THIS MEANS YOU, ROSE."']},
  {talk:'Rose',lines:['I only moved it ONE time!']},
  {talk:'Grace',lines:['You moved it twice. It\'s in my notebook.']},
  {talk:'The Unread',lines:['It\'s the most beautiful thing anybody has ever put in me.']},
  {call:()=>{ setFlag('ch7-gracecoin'); sfx.pickup(); }},   // Grace slides the coin out and puts her bookmark in its place; she is holding the coin
  {talk:'The Unread',lines:['And four. Carry me out to the hall. I\'ve never seen how anything ends.']},
  {talk:'Tom',lines:['It would be an honor, sir. I\'m going to lift you by the spine. Is that all right?']},
  {talk:'The Unread',lines:['Mind the corners. They\'re seventy.']},
  {call:()=>sfx.thud&&sfx.thud()},   // Tom lifts the book off the lectern. His knees click.
  {talk:'Tom',lines:['You\'re heavier than you look.']},
  {talk:'The Unread',lines:['It\'s the dust.']},
  {toast:'Goal: carry the book out to the hall in the Stacks. Grace has the coin.',time:4.5}
];
// 8b. The hall: Grace opens the block (story-ch07.md scene 10, ch7build stage 4). Tom carries the Unread out (a picture held in front of him, engine below), Page waits
// by the block, Grace puts the coin in; the break is bbPlay('stacks') (engine/block-break.js: the cart drops onto four wheels, seven books land, the cart rolls into
// Tom's shins, the colour ring shrinks the book in his arms and switches the whispering off shelf by shelf). Nobody speaks from the click until the colour has finished.
var BB_HELD=null;   // {show,lift} the Unread in Tom's arms (drawn over Tom in STORY_MAPFX below)
const ch7Page=(on)=>{ const M=worlds.stacks,n=M&&M.npcs.find(n=>n.name==='Page'); if(n) { n.sceneShow=!!on; n.hidden=!on; } };
SCENES.ch7Hall=()=>flag('bb-stacks')?[{call:()=>{ setFlag('ch7-hallend'); ch7Page(false); BB_HELD=null; }}]:[
  {call:()=>{ PROPART.preload(['stacks/ord_unread','stacks/ch7_cart','stacks/ch7_cartrose']); ch7Page(true); BB_HELD={show:true,lift:0,big:1}; storyWorld(); }},
  {cam:[15,8.5]},
  {place:'tom',at:[14,5],dir:'down'}, {place:'grace',at:[15,5],dir:'down'}, {place:'rose',at:[14,4],dir:'down'},
  {place:'Page',at:[21,10],dir:'left'},   // ch7t1: 21, not 20 (20,10 is the only way round to the hole)
  {call:()=>{ for(const n of worlds.stacks.npcs) if(n.monster&&!n.hidden&&n.x>=17&&n.y>=7&&n.y<=10) { n.x=27; n.y=8; n.move=null; n.path=[]; } }},   // and no Shusher wandering in that gap
  // ch7t1: Grace goes first. Her way round to the hole passes the one-tile neck at x 17 on row 10, and once Tom stood on 16,10 she had no route and never moved.
  {all:[{walk:'grace',to:routeTo('grace',19,10),speed:.18},{seq:[{wait:.6},{walk:'tom',to:routeTo('tom',16,10),speed:.2}]},{seq:[{wait:.9},{walk:'rose',to:routeTo('rose',15,10),speed:.2}]}]},
  {face:'tom',dir:'up'}, {face:'grace',dir:'left'}, {face:'rose',dir:'up'}, {face:'Page',dir:'left'}, {wait:.5},
  {call:()=>ch7StacksHold(true)},   // ch7t1: once everyone is in place the monsters hold still, or a Dog-Ear wanders into the hall during the break
  {talk:'The Unread',lines:['Higher. I can\'t see over the globe.']},
  {call:()=>{ BB_HELD.lift=22; sfx.pickup&&sfx.pickup(); }}, {wait:.6},
  {talk:'Tom',lines:['First I held a net. Then I held a binder. Now I\'m a lectern! I keep getting promoted!']},
  {talk:'Page',lines:['Is that the Reading Room book? It hasn\'t left that room since 1952!']},
  {talk:'The Unread',lines:['Hello, Page. You hum in the elevator.']},
  {talk:'Page',lines:['...Everything is fine.']},
  {talk:'Grace',lines:['Thirteen.']},
  {wait:.5},
  {talk:'Grace',lines:['Tata. If I put it in, he stops.']},
  {talk:'Tom',lines:['I know. He knows too. I\'m right here.']},
  {talk:'The Unread',lines:['You\'re the one in charge, aren\'t you? Go on, then. Turn the page.']},
  {face:'grace',dir:'up'}, {cam:[17.2,9]}, {zoom:1.3,time:.7}, {wait:.4},
  {blockbreak:'stacks'},
  {wait:.8},
  {talk:'Rose',lines:['Tata. He stopped.']},
  {call:()=>{ sfx.pickup&&sfx.pickup(); BB_HELD.show=false; }},
  {talk:'Grace',lines:['He didn\'t stop, Rose. He\'s on page twelve. He\'s waiting for Saturday.']},
  {talk:'Tom',lines:['Thank you, sir.']},
  {talk:'Grace',lines:['Tata, he can\'t hear you anymore.']},
  {talk:'Tom',lines:['Neither can the airplane.']},
  {talk:'Grace',lines:['...Thank you, sir.']},
  {talk:'Rose',lines:['THANK YOU, BOOK!']},
  {talk:'Page',lines:['Shhh.']},
  {talk:'Rose',lines:['Thank you, book.']},
  {talk:'Tom',lines:['I saw it. All of it, from right here. Not on a phone.']},
  {talk:'Grace',lines:['You were standing in the way of the cart.']},
  {talk:'Tom',lines:['I had the best seat in the house!']},
  {zoom:1,time:.6},
  // Rose climbs onto the cart and rides it
  {walk:'rose',to:routeTo('rose',16,10),speed:.25}, {hide:'rose'}, {call:()=>{ BB.cart.rose=true; sfx.pickup&&sfx.pickup(); }}, {wait:.4},
  {talk:'Rose',lines:['It\'s AFTER. Push me!']},
  {talk:'Page',lines:['That cart is for returns only.']},
  {talk:'Rose',lines:['I\'m RETURNING. I\'m returning upstairs.']},
  {talk:'Grace',lines:['That\'s not how returns work.']},
  {talk:'Tom',lines:['It\'s a little bit how returns work.']},
  // Tom pushes the cart up the hall, past Fiction
  {cam:null},
  {call:()=>{ BB.cart.follow='tom'; BB.cart.dx=-70; BB.cart.dy=-8; }},
  {all:[{walk:'tom',to:routeTo('tom',8,10),speed:.22},{seq:[{wait:.5},{walk:'grace',to:routeTo('grace',10,10),speed:.22}]},{seq:[{wait:.7},{walk:'Page',to:routeTo('Page',11,10),speed:.22}]}]},
  {call:()=>{ BB.cart.follow=null; BB.cart.x=8*64+32-70; BB.cart.base=11*64-8; }},
  {walk:'tom',to:routeTo('tom',6,5),speed:.22}, {face:'tom',dir:'left'}, {wait:.4},
  {freedDecor:'cliff',remove:true}, {call:()=>sfx.pickup&&sfx.pickup()}, {wait:.8},
  {talk:'Tom',lines:['"To be continued in volume two." Page! Where\'s volume two?']},
  {talk:'Page',lines:['Checked out. In 1998. It was a bad week.']},
  {talk:'Tom',lines:['NO!']},
  // Picture Books: Rose hops off the cart and opens the pop-up book on the rug
  {fade:'out',time:.5},
  {call:()=>{ BB.cart.rose=false; }},
  {place:'tom',at:[14,17],dir:'right'}, {place:'grace',at:[14,18],dir:'right'}, {place:'Page',at:[13,19],dir:'right'}, {place:'rose',at:[15,17],dir:'down'}, {show:'rose'}, {cam:[15.5,16.5]},
  {fade:'in',time:.5}, {wait:.4},
  {call:()=>sfx.thud&&sfx.thud()}, {freedDecor:'pop',set:{id:'stacks/ord_pop_open',w:120}}, {wait:.5},
  {talk:'Rose',lines:['AAAAH! ...Again!']},
  {cam:null},
  {call:()=>{ setFlag('ch7-hallend'); ch7Page(false); BB_HELD=null; ch7StacksHold(false); }},
  {toast:'Goal: back up to the Hush Library. Page is waiting.',time:4.5}
];
// 9. The Hush Library: properly quiet. Rewards. TNB's text. Chapter complete.
SCENES.ch7End=[
  {flag:'ch7-done',value:'pending'},
  // ch7t1: staged like ch7Page (Page walking up beside Tom pushed Grace up behind the low shelf).
  {place:'rose',at:[6,12],dir:'up'}, {place:'tom',at:[7,12],dir:'up'}, {place:'grace',at:[8,12],dir:'up'},   // placed, not walked (the party comes in stacked on the door tile), three rows below Page so the huddle rule keeps the marks
  {walk:'Page',to:routeTo('Page',8,9),speed:.25}, {face:'Page',dir:'down'},
  {talk:'Page',lines:['Listen. It\'s quiet. Properly quiet. The good kind. The dictionaries are snoring.']},
  {talk:'Page',lines:['Everything is fine.']},
  {talk:'Grace',lines:['Fourteen. And that\'s the first one I believe.']},
  {talk:'Grace',lines:['It just wanted somebody to read it. That\'s all. All of it was because nobody read it.']},
  {talk:'Page',lines:['Then we\'ll read it. Story time, Saturdays, out loud. And I think I know who should do the voices.',
    'Grace. This is for you. A Gold Library Card. No limit. No late fees. Ever.']},
  {give:'g_librarycard'},
  {toast:'Grace gets a new Signature Tool: the Gold Library Card (POW +6, WARMTH +6). Equip it in the menu.',time:4.5},
  {talk:'Grace',lines:['No late fees. EVER? Tata. I\'m going to take out every book. Every single one. Alphabetically.']},
  {talk:'Page',lines:['And sweaters. I knit one every winter. I have run out of people. Please take some.']},
  {give:'hushsweater'},
  {toast:'New outfit: the Hush Library Sweater. SHHH on the front. Anyone can wear it.',time:4},
  {talk:'Rose',lines:['It\'s itchy. I love it.']},
  // Deedee walks in; Boppy stops in the doorway and looks at the shelves
  {bench:'deedee',quiet:true}, {bench:'boppy',quiet:true},   // guests: they walk along but sit out fights (the party holds four)
  // ch7t1: the bench steps line the party up again, so everyone is placed here: Deedee walks in past them, Boppy stops at the front (rows 13 and 14 are under the dialogue box in portrait).
  {place:'rose',at:[6,12],dir:'up'}, {place:'tom',at:[7,12],dir:'up'}, {place:'grace',at:[8,12],dir:'up'},
  {place:'deedee',at:[9,15],dir:'up'}, {place:'boppy',at:[9,15],dir:'up'}, {hide:'boppy'},
  {walk:'deedee',to:[[9,14],[9,13],[9,12],[9,11],[9,10],[10,10]],speed:.25}, {face:'deedee',dir:'left'},
  {show:'boppy'}, {walk:'boppy',to:[[9,14],[9,13],[9,12]],speed:.3}, {face:'boppy',dir:'up'}, {face:'tom',dir:'right'}, {wait:.3},   // he stops at the front and looks at the shelves
  {talk:'Boppy',lines:['Is it safe? Has it stopped talking?']},
  {talk:'Rose',lines:['It\'s all quiet, Boppy. It can\'t tell on you anymore.']},
  {call:()=>sfx.pickup&&sfx.pickup()}, {wait:.7},   // Boppy takes a cookie out of his coat pocket and eats it
  {talk:'Deedee',lines:['I saw that.']},
  {talk:'Boppy',lines:['The books didn\'t.']},
  {talk:'Tom',lines:['Mom, here\'s number seven. Page had it filed in the card catalog.']},
  {talk:'Page',lines:['It\'s checked out on Grace\'s card. It\'s due back in three weeks.']},
  {talk:'Deedee',lines:['It\'s going in my drawer, and it\'s staying in my drawer.']},
  {talk:'Page',lines:['Then there will be a late fee.']},
  {talk:'Grace',lines:['NO late fees. EVER.']},
  {talk:'Deedee',lines:['Tom. Did that library say anything about my pie crust?']},
  {talk:'Tom',lines:['I didn\'t hear one word, Mom.']},
  {talk:'Rose',lines:['He sang LA LA LA.']},
  {talk:'Deedee',lines:['That\'s my favorite son.']},
  {talk:'Tom',lines:['Mom, one of the books knew who your favorite really is.']},
  {talk:'Deedee',lines:['And?']},
  {talk:'Tom',lines:['It turned back into a regular book before it told me.']},
  {talk:'Deedee',lines:['Smart book.']},
  {talk:'Deedee',lines:['Seven bulbs. Somebody was in this library on Monday night, down there with the children\'s books. I don\'t like it one bit.']},
  {talk:'Grace',lines:['And the next one is in Los Angeles, Deedee. It goes back and forth.']},
  {call:()=>{ sfx.ding&&sfx.ding(); }},
  {talk:'Tom',lines:['It\'s TNB. "Babe. Bernadette signed you up for the 2nd Ave potluck. You\'re on bread. For forty people."',
    '"I said yes for you. You\'re welcome. Bready and I have already started."']},
  {talk:'Grace',lines:['Forty people? Tata. That\'s a FEAST.']},
  {talk:'Tom',lines:['Forty people! It\'s a good thing he lives in a crock now.']},
  {talk:'Grace',lines:['Tata, row eight is going to be in Los Angeles. I left room.']},
  {talk:'Tom',lines:['I\'ll look for every box. And I\'ll call you before I touch anything.']},
  {talk:'Grace',lines:['Good. I\'m in charge of row eight.']},
  {trace:'ch7-wrap'}, {hearts:'grace'}, {call:()=>sfx.levelChime()},
  {leave:'boppy'}, {leave:'deedee'}, {party:null},
  {flag:'tombo:deedee2'},   // Pick the Rhubarb unlocks here (chapter 7)
  {fade:'out',time:.8}, {card:7,done:true,time:3.4}, {flag:'ch7-done'}, {fade:'in',time:.8},
  {save:true},
  {if:()=>!B3_CH_ON(7),then:[{toast:'New Tombo: Pick the Rhubarb (Tom + Deedee). 50% HEART.',time:3.2}],else:[{toast:'New Tombo skin: Pick the Rhubarb (Tom + Deedee). It shows when they fire a Full Super Tag Team.',time:3.4}]},
  {toast:'Chapter 7 complete! Long Island is yours to explore.',time:6}
];
TRIGGERS.push(
  {id:'ch7-goal',map:'town',when:{...CH7,notFlag:'ch7-goal'},scene:'ch7Arrive'},
  {id:'ch7-kitchen',map:'grands',when:{...CH7,flag:'ch7-goal',notFlag:'ch7-kitchen'},scene:'ch7Kitchen'},
  {id:'ch7-page',map:'library',when:{...CH7,flag:'ch7-kitchen',notFlag:'ch7-page'},scene:'ch7Page'},
  {id:'ch7-stacks',map:'stacks',when:{...CH7,flag:'ch7-page',notFlag:'ch7-stacks'},scene:'ch7Stacks'},
  {id:'ch7-fic',map:'stacks',at:[1,1,12,7],when:{...CH7,flag:'ch7-stacks',notFlag:'ch7-fic'},scene:'ch7Fic'},
  {id:'ch7-non',map:'stacks',at:[17,1,28,7],when:{...CH7,flag:'ch7-stacks',notFlag:'ch7-non'},scene:'ch7Non'},
  {id:'ch7-pic',map:'stacks',at:[8,13,21,19],when:{...CH7,flag:'ch7-stacks',notFlag:'ch7-pic'},scene:'ch7Pic'},
  {id:'ch7-boss',map:'readroom',when:{...CH7,flag:'ch7-door',notFlag:'ch7-boss'},scene:'ch7Boss'},
  {id:'ch7-after',map:'readroom',when:{...CH7,flag:{'battle:unread':'win'},notFlag:'ch7-clear'},scene:'ch7AfterBoss'},
  {id:'ch7-hall',map:'stacks',when:{...CH7,flag:'ch7-clear',notFlag:'ch7-hallend'},scene:'ch7Hall'},
  {id:'ch7-end',map:'library',when:{...CH7,flag:'ch7-hallend',notFlag:'ch7-done'},scene:'ch7End'}
);
// The Stacks hold still until the whispers scene; each wing's troublemaker holds still until its story fight.
const CH7_WING_FLAG={cliffhanger:'ch7-fic',knowitall:'ch7-non',popup:'ch7-pic'};
HOLD_RULES.push(n=>STORY.chapter===7&&currentMap.id==='stacks'&&(flag('ch7-stacks')!==true||(CH7_WING_FLAG[n.monster]&&flag(CH7_WING_FLAG[n.monster])!==true)));

// Map changes. They check flags (not events), so they also hold after loading a save.
// The Reading Room doors (top of the Stacks hall) open once the password works.
function ch7OpenDoors() {
  const M=worlds.stacks; if(!M||M.doorsOpen) return;
  const o=M.objects.find(o=>o.kind==='readdoors');
  if(o) { M.objects.splice(M.objects.indexOf(o),1); for(const x of [14,15]) M.objectAt.delete(key(x,1)); }
  for(const x of [14,15]) tile(M,x,1,'hallwood');
  M.doorsOpen=true; M.mini=null;
}
STORY_WORLD.push(()=>{
  if(STORY.mode!=='full') return;
  if(flag('ch7-door')||STORY.chapter>7) ch7OpenDoors();
  // Until the password works the two door tiles are solid, so the party cannot walk around the catalog lock (they are exits).
  else { const M=worlds.stacks; if(M&&!M.doorsOpen) for(const x of [14,15]) M.solid[1*M.w+x]=1; }
  // The block in the Stacks hall is solid (tiles x 16 to 18, rows 7 and 8; row 9 is already shelf and row 10 stays open in front of it) until it is broken.
  if(STORY.chapter===7&&flag('ch7-hall')&&!flag('bb-stacks')) { const M=worlds.stacks; if(M) for(const x of [16,17,18]) for(const y of [7,8]) M.solid[y*M.w+x]=1; }
  { const pg=worlds.stacks&&worlds.stacks.npcs.find(n=>n.name==='Page'); if(pg&&!pg.sceneShow) pg.hidden=true; }   // the second Page (hall scene) is only there while that scene plays
  // The Unread stays out of sight until the party walks into the Reading Room, and settles on the lectern after.
  const b=findMonster('unread'); if(!b) return;
  b.mscale=1.5;
  const under=STORY.chapter<7||(STORY.chapter===7&&!flag('ch7-boss'))||!!flag('ch7-wrap');
  if(under&&!b.sunk&&!b.fin) { b.sunk={x:b.x,y:b.y}; b.x=0; b.y=0; b.move=null; b.hidden=true; }
  else if(!under&&b.sunk) { b.x=b.sunk.x; b.y=b.sunk.y; b.sunk=null; b.hidden=false; }
});

// The STAFF ONLY door in the library room goes down to the Stacks once Page has opened it (and after chapter 7).
function ch7StacksDoor(o) {
  if(STORY.mode!=='full'||!(STORY.chapter>7||(STORY.chapter===7&&flag('ch7-page')))) return false;
  beginTransition({kind:'edge',to:'stacks',spawn:{x:1,y:10},facing:'right'});
  return true;
}
// The Reading Room doors: the catalog lock wants a three-letter password (the gold letters, in card order). The close-up is data/closeup-ch7.js.
function ch7Catalog(o) {
  if(STORY.mode!=='full'||STORY.chapter!==7||!flag('ch7-stacks')||flag('ch7-door')) return false;
  if(!flag('ch7-cards')) {
    const n=CH7_CARDS.filter(k=>flag(k.fight)===true).length;
    openDialog(o.name,['A brass lock shaped like a card catalog drawer. Three little letter wheels. Behind the doors, something is whispering.',
      'Grace: \"We need the password, Tata. '+(n?'We have '+n+' of 3 catalog cards.':'Page said somebody down here knows it. Fiction, Nonfiction, Picture Books.')+'\"']);
    return true;
  }
  return ch7Closeup();
}
// Story time: pick the book Rose wants (Heart-Trace).
const CH7_BOOKS=[
  {label:'A BOOK ABOUT TAXES',no:'Rose falls asleep on page one. Then she wakes up and says no.'},
  {label:'THE DICTIONARY',no:'Rose: \"Read the A part.\" Tom reads the A part. Rose: \"Is there a story?\" There\'s not a story.'},
  {label:'THE SCARIEST ONE',no:'Grace: \"NO. She\'ll be up all night and she\'ll come in MY room.\" Rose: \"I WILL.\"'},
  {label:'LAMBY’S BIG DAY',ok:true}];
function ch7Storytime(o) {
  if(STORY.mode!=='full'||STORY.chapter!==7||!flag('ch7-stacks')||flag('ch7-story')) return false;
  openChoice(o.name,['Rose climbs into the big rocking chair and points at Tom. Then at the basket of books. Then at Tom again.','Which one does Tom read?'],
    CH7_BOOKS.map(b=>({label:b.label,fn:()=>{ if(b.ok) playScene('ch7Story'); else { sfx.nope&&sfx.nope(); openDialog('Story time',[b.no]); } }})));
  return true;
}
const LE_pressAction_ch7=pressAction;
pressAction=function() {
  if(!transition&&!intro.active&&!dialog.active&&!player.move&&STORY.mode==='full') {
    const t=facingTarget(),v=t&&t.value;
    if(t&&t.kind==='object') {
      if(v.stacks&&ch7StacksDoor(v)) return;
      if(v.catalog&&ch7Catalog(v)) return;
      if(v.storytime&&ch7Storytime(v)) return;
    }
  }
  return LE_pressAction_ch7();
};
// The Stacks are dim (lamp light around Tom), and until the Unread settles, whispers drift up off the shelves, in
// the library room upstairs too.
const CH7_WHISPERS=['psst','shhh','psst...','did you hear','shh','he talks to his bread','psst','nobody reads me'];
STORY_MAPFX.push(time=>{
  const M=currentMap,id=M.id;
  if(id==='stacks') {
    const p=position(player),px=(p.x+.5)*T,py=(p.y+.5)*T,c=gfx;
    const g=c.createRadialGradient(px,py,T*2.5,px,py,T*8); g.addColorStop(0,'rgba(18,10,8,0)'); g.addColorStop(1,'rgba(18,10,8,.5)');
    c.fillStyle=g; c.fillRect(0,0,M.w*T,M.h*T);
  }
  const loud=STORY.mode==='full'&&STORY.chapter===7&&!flag('bb-stacks')&&(id==='stacks'||id==='readroom'||(id==='library'&&flag('ch7-goal')));
  if(!loud||Date.now()<ch7HushUntil||flag('ch7-door')) return;
  for(let k=0;k<(id==='library'?4:9);k++) {
    const n=hash(k,77),per=6+(n%5),ph=((time+(n%100)/10)%per)/per;
    const tx=(n>>>3)%(M.w-2)+1,ty=(n>>>11)%(M.h-2)+1; if(M.tiles[ty][tx]==='bkvoid') continue;
    if(id==='stacks'&&typeof bbRingR==='function'&&bbRingR('stacks')>=Math.hypot((tx+.5)*64-1110,(ty+.5)*64-531)) continue;   // the colour ring has passed this shelf: it has gone quiet
    const x=tx*T,y=ty*T-ph*T*1.5;
    gfx.globalAlpha=Math.sin(ph*Math.PI)*.75; label(CH7_WHISPERS[(k+Math.floor(time/per))%CH7_WHISPERS.length],x,y,'#e9dcff',1); gfx.globalAlpha=1;
  }
});

// The Unread in Tom's arms (hall scene): the picture is held over Tom, big as a suitcase, and shrinks to an ordinary old book as the colour ring passes him.
STORY_MAPFX.push(time=>{
  const H=typeof BB_HELD!=='undefined'?BB_HELD:null; if(!H||!H.show||currentMap.id!=='stacks'||!PROPART.ready('stacks/ord_unread')) return;
  const p=position(player),cx=(p.x+.5)*T,fy=(p.y+1)*T,d=Math.hypot(cx/T*64-1110,fy/T*64-531),r=bbRingR('stacks');
  const u=r<0?0:bbClamp((r-d)/90,0,1),w=T*(1.7-1.0*bbEase(u)),im=PROPART.get('stacks/ord_unread'),h=w*im.naturalHeight/im.naturalWidth;
  PROPART.draw('stacks/ord_unread',cx,fy-T*(.95+H.lift/64)-h*.15+(u?0:0),{w});
});

// Tips for the chapter 7 story fights and The Unread.
TUTORIALS.ch7cliff={
  setup() { B2.heart=Math.max(B2.heart,30); b2Render(); },
  tips:[
    {id:'weak',who:'*',text:'The Cliffhanger is weak to Cozy and Chatter, and shrugs off Kinetic. Rose’s RASPBERRY and Tom’s Flashcard Flurry are Chatter.'},
    {id:'shushed',who:'*',when:()=>b2LiveParty().some(p=>p.st.shushed),text:'Shushed: no Chatter moves (and no Tombos) for a turn or two. Basic moves and other skills still work.'},
    {id:'kind',who:'grace',dir:'up',text:'Library books love a good show. Grace’s Welcome Back to My Channel and DANCE warm them up fast.'}]};
TUTORIALS.ch7know={tips:[
  {id:'grit',who:'*',when:()=>b2LiveParty().some(p=>p.st.gritdown),text:'GRIT Down: that person takes more from hits. Grace’s Squishy Squeeze (▶︎) clears it.'},
  {id:'weak',who:'*',text:'The Know-It-All is weak to Chatter and Sparkle, and shrugs off Cozy. B Inspects it.'}]};
TUTORIALS.ch7pop={tips:[
  {id:'dodge',who:'*',text:'Pop-Up Panic folds flat and dodges a lot of single hits. Hits on everyone never miss.'},
  {id:'weak',who:'rose',dir:'up',text:'It\'s weak to Kinetic and Sparkle. Rose’s Lamby Launch is Kinetic. Scare it back.'}]};
TUTORIALS.unread={tips:[
  {id:'chapter',who:'*',text:'The Unread is reading one chapter at a time. The message says which genre, and what works on it. B Inspects it too.'},
  {id:'page',who:'*',when:()=>B2.foes.some(f=>f.boss&&f.intent&&f.intent.kind==='page'),text:'PAGE TURN is coming: next turn its weak spot changes. Spend big skills now, while you know the weak spot.'},
  {id:'read',who:'*',dir:'down',care:1,text:'Nobody has ever read it. ▼ Bag, READ ALOUD. Three times and it gives up happy. Anyone can do it.'},
  {id:'shushed',who:'grace',dir:'right',keys:['squishy','squishy_squeeze','dumpling_consult'],when:u=>b2LiveParty().some(p=>p.st.shushed)&&u.kit.skills.some(s=>s.key==='squishy'||s.key==='dumpling_consult'||s.key==='squishy_squeeze'),text:'Shushed! Grace’s Squishy Squeeze (▶︎ Heal) clears it, so Chatter moves and Tombos come back.'},
  {id:'end',who:['tom','grace','rose'],tombo:true,when:u=>B2.foes.some(f=>f.boss&&f.shield)&&b2TomboRows(u).some(r=>!r.why),text:'THE END is coming. Any TOMBO smashes its guard in one go.'},
  {id:'end2',who:'*',when:()=>B2.foes.some(f=>f.boss&&f.shield),text:'THE END on everyone next turn! Break its guard: 2 Sparkle or Cozy hits, or any Tombo.'}]};

// ======================================================================================================
// CHAPTER 8: Feast on Jefferson Park. Sal flies Tom to LA (storyTripSteps sets chapter 8). It is the day of the 2nd Ave
// potluck; Tom is on bread for forty, and at noon every oven and stove on the block went cold. Party: Tom, TNB (locked
// in by the scene), Nara. The flames went east, into the old Division Nine Car Barn at the end of Jefferson Boulevard.
// Flags, in story order: ch8-sal (Sal's line), ch8-goal (TNB's text, downtown), ch8-block (2nd Ave: the heart-kiss,
// Bernadette, Olivia hands over Nara; the Car Barn gate opens), ch8-barn (inside: the cold; the barn wakes up),
// ch8-paint (Wet Blanket), ch8-shop (The Draft), ch8-lunch (The Picky Eater), ch8-pilots (all three pilot lights),
// ch8-plate (optional: Nara eats off Tom's plate, Heart-Trace), ch8-pail (optional: the lunch pail on Track 1),
// ch8-motor (TNB fixes the turntable motor), ch8-tt ('east' while the bridge points at Track 4), ch8-turn (first time),
// ch8-boss, battle:ironbelly ('win'), ch8-clear (forty loaves and the coin), ch8-wrap (Ironbelly settles), ch8-feast
// (the table on 2nd Ave), ch8-done.
// ======================================================================================================
const CH8={mode:'full',chapter:8};
const CH8_SHOPS=[
  {c:'paint',fight:'ch8-paint',place:'the Paint Shop',whose:'Mr. Washington’s',dish:'gumbo'},
  {c:'shop',fight:'ch8-shop',place:'the Machine Shop',whose:'Olivia’s',dish:'lasagna'},
  {c:'lunch',fight:'ch8-lunch',place:'the Lunchroom',whose:'my own',dish:'forty loaves'}];
const CH8_AFTER=(lost,lines)=>[
  {if:()=>lost(),then:[{heal:true},{talk:'TNB',lines:['Okay. Up. Everybody up. Hot cocoa later. Lots of it.']}],else:[]},
  ...lines
];
// What each troublemaker was hogging: one pilot light from a 2nd Ave stove. All three: the turntable motor.
const ch8PilotSteps=c=>{ const C=CH8_SHOPS.find(k=>k.c===c); return [
  {call:()=>sfx.pickup()},
  {talk:'Tom',lines:['A pilot light. A tiny blue flame, floating right there. That is '+C.whose+' stove. That\'s the '+C.dish+'.']},
  {talk:'Nara',lines:['Nara sniffs it. It\'s warm. Her tail goes like a propeller.']},
  {call:()=>sfx.levelChime()},
  {toast:'Pilot light '+CH8_SHOPS.filter(k=>flag(k.fight)===true).length+' of 3.',time:3.5},
  {if:()=>CH8_SHOPS.every(k=>flag(k.fight)===true),then:[
    {flag:'ch8-pilots'}, {wait:3.7},
    {talk:'TNB',lines:['That\'s all three pilot lights, babe. The little steam motor by the turntable has three empty burners.','If I put a flame in each one, I can get the turntable moving.']},
    {talk:'Tom',lines:['You can fix anything.']},
    {talk:'TNB',lines:['I can fix most things. I fixed your dishwasher with a butter knife.']},
    {toast:'Goal: the turntable motor (bottom of the corridor, by the turntable).',time:5}],else:[]}]; };

// 1. Downtown, right off the plane: a text from TNB.
SCENES.ch8Arrive=[
  {flag:'ch8-goal'},
  {call:()=>sfx.ding&&sfx.ding()},
  {talk:'Narrator',lines:['A text from TNB.','"Babe. Potluck is TONIGHT. Forty people. You\'re on bread."','"Also every oven on 2nd Ave just went cold. At the same time. At noon. Come home."']},
  {talk:'Tom',lines:['Bready Mercury’s dough has been rising since Thursday. Forty loaves. It needs a five hundred degree oven.','I didn\'t fly here to serve forty people raw dough.']},
  {toast:'Goal: 2nd Ave in Jefferson Park, south of Downtown.',time:4.5}
];
// 2. 2nd Ave: TNB, the heart-kiss, Bernadette's clipboard, cold ovens. Olivia hands over Nara.
SCENES.ch8Block=[
  {flag:'ch8-block',value:'pending'},
  {join:'tnb',quiet:true}, {hide:'tnb'},
  {walk:'tom',to:routeTo('tom',12,20),speed:.2}, {face:'tom',dir:'right'},
  {place:'tnb',at:[13,20],dir:'left'}, {show:'tnb'},
  {talk:'TNB',lines:['Well, well, well...'],voice:[['tnb','greet',0,'Well, well, well...']]},
  ch4Kiss(),
  {talk:'TNB',lines:['Hi. Missed you. Don\'t panic. Touch your stove.']},
  {talk:'Tom',lines:['...I haven\'t been home yet.']},
  {talk:'TNB',lines:['Right. Well, it\'s cold. Everybody’s is cold. I tried to light yours. The flame LEANED, babe. Sideways. Toward the boulevard. Like it wanted to leave.']},
  {trace:'tnb-hello8'}, {hearts:'tom'},
  {spawn:{name:'Bernadette',look:'bernadette',at:[11,20],dir:'right'}},
  {talk:'Bernadette',lines:['Tom. Good. Neighborhood Watch Captain, potluck committee chair. Forty RSVPs. Thirty-nine dishes. One bread guy.','Every pilot light on 2nd Avenue went out at noon. Every one. Including mine. I had a casserole IN there.']},
  {talk:'Tom',lines:['Did you call the gas company?']},
  {talk:'Bernadette',lines:['They said it\'s the weekend. I said it\'s the POTLUCK. They hung up. I\'ve filed a report. With myself.']},
  {walk:'Olivia',to:routeBeside('Olivia'),speed:.2},
  {talk:'Olivia',lines:['Tom! Can you take Nara? She won\'t eat. Her dinner is cold, so she won\'t eat it. Michael warmed it in his hands. She still won\'t eat it.']},
  {walk:'Nara',to:routeBeside('Nara'),speed:.1},
  {talk:'Nara',lines:['Nara slams into Tom’s shins and leans on him with all forty pounds. Then she turns, points her nose east, and sniffs. Hard.']},
  {join:'nara'}, {hearts:'nara'}, {trace:'nara-hello8'},
  {talk:'TNB',lines:['She\'s pointing east, toward the end of the boulevard. Babe, that\'s the old Car Barn, Division Nine. The streetcars ran out of there until 1963.','I\'ve wanted to go in there since I MOVED here.']},
  {talk:'Bernadette',lines:['The barn has been chained up for sixty years. Here, take the committee key. I\'m the committee.','We\'re closing the boulevard for the potluck tables, and I need the bread by six.']},
  {despawn:'Bernadette'},
  {talk:'Olivia',lines:['Bring her back fed! Please! Michael, Isla is eating the lasagna. It\'s a brick. She\'s eating a brick.']},
  {party:{lock:['tom','tnb']}},
  {flag:'ch8-block'},
  {toast:'Goal: the old Car Barn, at the east end of Jefferson Boulevard.',time:4.5}
];
// 3. The Car Barn: cold, frost, and little blue flames drifting toward the turntable.
SCENES.ch8Barn=[
  {flag:'ch8-barn',value:'pending'},
  {talk:'TNB',lines:['Oh. Oh, babe. Look at it. The tracks are still in the floor. The time clock. The crew bench. I\'m going to cry a little.']},
  {talk:'Tom',lines:['It\'s beautiful. You can cry a little. I\'ll wait.','...It\'s also freezing in here, and it\'s seventy-four degrees outside.']},
  {talk:'Nara',lines:['Nara watches a little blue flame drift past her nose, along the floor, toward the back. Then another one. Then another.']},
  {talk:'Tom',lines:['Those little flames are pilot lights. They\'re the pilot lights from every stove on the block, and something down here is collecting them.']},
  {talk:'TNB',lines:['And three of them got stuck on the way. Look: the Paint Shop, the Machine Shop and the Lunchroom.','Something in each room is hogging a flame.']},
  {flag:'ch8-barn'},
  {toast:'Goal: the Paint Shop (top left), the Machine Shop (top right), the Lunchroom (bottom left). Get the pilot lights back.',time:5.5},
  {toast:'Tip: Nara hasn\'t eaten all day. The Lunchroom has tables.',time:4}
];
// 4. The three shops. A troublemaker in each one, hogging a pilot light.
SCENES.ch8Paint=[
  {flag:'ch8-paint',value:'pending'},
  {walk:'Wet Blanket',to:routeBeside('Wet Blanket'),speed:.3},
  {talk:'Wet Blanket',lines:['...Oh. Visitors. Great. I suppose you want that little flame.','Why bother. It\'s just going to go out. Everything goes out eventually.']},
  {talk:'TNB',lines:['Wow. Okay. Big mood, buddy.']},
  {talk:'Tom',lines:['That little flame cooks somebody\'s gumbo, and it has for forty years. Hand it over.']},
  {battle:'wetblanket',tut:'ch8blanket'},
  ...CH8_AFTER(()=>flag('battle:wetblanket')!=='win',[
    {flag:'ch8-paint'},
    {talk:'TNB',lines:['It dried out a little. Look. It\'s almost fluffy. It\'s a blanket again.']},
    ...ch8PilotSteps('paint')])
];
SCENES.ch8Shop=[
  {flag:'ch8-shop',value:'pending'},
  {walk:'The Draft',to:routeBeside('The Draft'),speed:.35},
  {talk:'The Draft',lines:['Wooooo. Pfft. Pfft. Pfft. That was me. I blew them all out. Every stove on the block.','Ironbelly asked for the flames, so I carried them. I\'m a delivery draft.']},
  {talk:'Tom',lines:['Who\'s Ironbelly.']},
  {talk:'The Draft',lines:['Wooooo. I said nothing. I\'m just air.']},
  {talk:'TNB',lines:['Babe, close a door on it. Any door.']},
  {battle:'thedraft',tut:'ch8draft'},
  ...CH8_AFTER(()=>flag('battle:thedraft')!=='win',[
    {flag:'ch8-shop'},
    {talk:'Tom',lines:['So somebody named Ironbelly wanted every flame on 2nd Ave, and sent a draft to fetch them.']},
    {talk:'TNB',lines:['That\'s either a boat or a stove. In a car barn, babe, it\'s a stove.']},
    ...ch8PilotSteps('shop')])
];
SCENES.ch8Lunch=[
  {flag:'ch8-lunch',value:'pending'},
  {walk:'The Picky Eater',to:routeBeside('The Picky Eater'),speed:.25},
  {talk:'The Picky Eater',lines:['Ew. EW. Who are you. What\'s that. Is that a dog? Ew. Is that BREAD? Bread is the worst. Bread TOUCHES things.']},
  {talk:'Nara',lines:['Nara looks at the lunchbox. The lunchbox looks at Nara. Two very picky eaters. Nobody blinks.']},
  {talk:'TNB',lines:['Babe. It\'s her. It\'s Nara as a lunchbox.']},
  {talk:'Tom',lines:['That flame is the pilot light from my oven, and I have forty loaves to bake. Put it down. No touching, please.']},
  {battle:'pickyeater',tut:'ch8picky'},
  ...CH8_AFTER(()=>flag('battle:pickyeater')!=='win',[
    {flag:'ch8-lunch'},
    {talk:'The Picky Eater',lines:['...Fine. FINE. Take it. I\'ll try a bite of something. Later. Maybe. If it\'s warm. And not touching.']},
    {talk:'Nara',lines:['Nara nods. She understands completely.']},
    ...ch8PilotSteps('lunch')])
];
// 5. Optional: Nara has not eaten all day (data in ch8Plate below).
SCENES.ch8Plate=[
  {flag:'ch8-plate'},
  {talk:'Narrator',lines:['Tom takes out the sandwich he packed for himself. Turkey, mustard, his own sourdough. He puts it on his own plate. He sits down.']},
  {talk:'Nara',lines:['Nara is at his elbow in half a second. She looks at the sandwich. She looks at Tom. She takes the whole thing, very gently, off his plate.','She eats it in three bites. She licks the plate. She lies down on his feet.']},
  {call:()=>{ sfx.bark&&sfx.bark(); }},
  {hearts:'nara'}, {trace:'nara-plate'}, {call:()=>sfx.levelChime()},
  {talk:'TNB',lines:['She wouldn\'t eat her own dinner. She ate YOUR dinner.']},
  {talk:'Tom',lines:['It was on my plate. That\'s the rule. Food on her plate is suspicious. Food on my plate is a gift.']},
  {heal:true},
  {toast:'Everyone is healed. Nara finally ate. Tom didn\'t.',time:3.5}
];
// 6. Optional: the lunch pail on Track 1.
SCENES.ch8Pail=[
  {flag:'ch8-pail'},
  {talk:'Tom',lines:['A note taped inside the lid: FOR THE NEXT SHIFT. HAVE A GOOD RUN. BOOKER W.','And a picnic basket. Somebody packed it a very long time ago. It\'s somehow fine.']},
  {give:'picnic'},
  {talk:'TNB',lines:['Babe. Somebody left lunch for the next guy. Sixty years ago. That\'s the nicest thing I\'ve ever seen in a train yard.']},
  {toast:'Got a Picnic Basket.',time:3}
];
// 7. TNB fixes the turntable motor with the three pilot lights.
SCENES.ch8Motor=[
  {flag:'ch8-motor'},
  {talk:'TNB',lines:['Okay. Burner one. Burner two. Burner three. Righty tighty. Lefty... no, righty. Righty tighty.']},
  {call:()=>{ sfx.thud(); sfx.whoosh&&sfx.whoosh(); }},
  {talk:'Turntable motor',lines:['FWOOMP. Three little blue flames catch under the boiler. The needle on the gauge creeps up. The pipes start to tick.']},
  {call:()=>sfx.levelChime()},
  {talk:'TNB',lines:['Steam. We have STEAM, babe. I fixed a hundred-year-old turntable motor. I\'m going to put this on my resume.']},
  {talk:'Tom',lines:['Put it at the top. New section.']},
  {talk:'TNB',lines:['Under hero.']},
  {trace:'tnb-motor'}, {hearts:'tnb'},
  {toast:'Goal: pull the turntable lever (top of the corridor). Track 4 goes to the Boiler Room.',time:5}
];
// 8. The lever swings the bridge round to Track 4 for the first time.
SCENES.ch8Turn=[
  {flag:'ch8-turn'},
  {talk:'Turntable',lines:['CLANK. Hissss. The whole turntable groans, and the bridge swings slowly round, rails and all, until it lines up with Track 4.']},
  {talk:'TNB',lines:['Babe. BABE. We turned a turntable. Do you know how many people get to turn a turntable? Like eleven.']},
  {talk:'Nara',lines:['Nara sniffs the air across the pit. Warm. Bread-oven warm. Her ears go flat, then up, then flat.']},
  {toast:'Goal: across the turntable to Track 4, the Boiler Room.',time:4.5}
];
// 9. The Boiler Room: Old Ironbelly, on the hearth. Boss fight.
SCENES.ch8Boss=[
  {flag:'ch8-boss'}, {call:()=>storyWorld()},
  {hide:'Old Ironbelly'},
  {walk:'tom',to:routeTo('tom',9,7),speed:.25}, {face:'tom',dir:'up'},
  {place:'tnb',at:[8,7],dir:'up'}, {place:'nara',at:[10,7],dir:'up'},
  {talk:'TNB',lines:['Babe. It\'s warm in here. Like, really warm. Like, opening-the-oven-door warm.']},
  {call:()=>{ sfx.thud(); sfx.whoosh&&sfx.whoosh(); }},
  {show:'Old Ironbelly'}, {face:'Old Ironbelly',dir:'down'},
  {talk:'Old Ironbelly',lines:['...Who\'s in my Boiler Room. Nobody comes down here. Not since the last car went out. 1963.',
    'I\'m Old Ironbelly, built in 1912, cast iron all the way through.','I baked biscuits for the night crew every night for fifty-one years, and cornbread on Fridays.']},
  {talk:'Tom',lines:['You took every pilot light on 2nd Avenue.']},
  {talk:'Old Ironbelly',lines:['Everybody up there has a little fire of their own, and I\'ve been cold for sixty years. I only borrowed a few.','And look at me. I\'m WARM again. I\'m five hundred degrees. Do you know how long it\'s been since I was five hundred degrees?','A man in a long coat left a gold coin in my ash pan. He said keep the fires, and the night shift never has to end.']},
  {talk:'TNB',lines:['On the day of the POTLUCK, though.']},
  {talk:'Old Ironbelly',lines:['A potluck, where everybody brings a dish. But nobody ever brings anything to the oven. Nobody has put a single thing in me to bake since 1963.']},
  {talk:'Nara',lines:['Nara growls. A small growl. She\'s very hungry, and very serious.']},
  {talk:'Tom',lines:['Give the flames back. No touching, please.']},
  {battle:'ironbelly',tut:'ironbelly'},
  {if:()=>flag('battle:ironbelly')!=='win',then:[
    {heal:true},
    {if:()=>B3_CH_ON(8),then:[
      {talk:'TNB',lines:['Okay. Up. Everybody up. That was hot. That was SO hot.','Babe, when she winds up BROIL, shield everybody. And hit her with a Drench while she\'s burning, it sets her off.','Then somebody bake something in her. That\'s all she wants.']}],else:[
      {talk:'TNB',lines:['Okay. Up. Everybody up. That was hot. That was SO hot.','Babe, Splash moves cool her down, and Cozy moves stoke her up, so go easy on those.','What she really wants is for somebody to bake something in her. Do that three times.']}]},
    {toast:'Face Old Ironbelly and press A to try again. Everyone is healed.',time:5}],else:[]}
];
// 10. After the boss (won in the scene, or on a retry with A): forty loaves, a peel and a gold coin.
SCENES.ch8AfterBoss=()=>[
  {flag:'ch8-clear'},
  {call:()=>{ sfx.levelChime&&sfx.levelChime(); }},
  ...(flag('kind:ironbelly')?[
    {talk:'Old Ironbelly',lines:['...Bread. There\'s bread in me. And a little pot. And a dog’s dinner. Sixty years of nothing, and now THIS.','I don\'t need all those little flames. I can make my own fire. I always could. I just needed something to make it FOR.']},
    {talk:'Tom',lines:['Forty loaves. Tonight. You\'re the only oven on 2nd Ave hot enough for Bready Mercury.']},
    {talk:'Old Ironbelly',lines:['Then bring me the dough, baker. And don\'t open the door. I\'ll know.']}]:[
    {talk:'Old Ironbelly',lines:['...Fine. FINE. Take your little flames back. I\'ll be cold again. I\'m used to it.']},
    {talk:'Tom',lines:['Or. Forty loaves. Tonight. You\'re the only oven on 2nd Ave hot enough.']},
    {talk:'Old Ironbelly',lines:['...Forty? Nobody has asked me for forty anything since 1963. Bring the dough.']}]),
  {finale:'ironbelly'},
  {call:()=>{ setFlag('ch8-wrap'); storyWorld(); sfx.whoosh(); }},
  {talk:'The Boiler Room',lines:['The little blue flames lift off her grate, one by one, and drift up the flue toward 2nd Avenue. Her own fire settles in, low and gold.']},
  {fade:'out',time:.8},
  {talk:'The Boiler Room',lines:['Two hours later.']},
  {fade:'in',time:.8},
  {talk:'TNB',lines:['Forty loaves, babe. FORTY. They\'re crackling. Listen to them. They\'re singing.']},
  {talk:'Old Ironbelly',lines:['That\'s the crust. That\'s what crust does when it\'s done right. Here. Take my peel. Fifty-one years of biscuits. It wants to work again.']},
  {give:'t_peel'},
  {toast:'Tom gets a new Signature Tool: Ironbelly’s Bread Peel (POW +6, WARMTH +7). Equip it in the menu.',time:4.5},
  {trace:'ironbelly-bread'}, {hearts:'tom'},
  {talk:'Nara',lines:['Nara is digging in the ash pan. Nara has found something. Nara is very proud of it.']},
  {call:()=>sfx.pickup()},
  {coinFind:6},
  {talk:'Tom',lines:['A gold coin. Same little clock face.','That\'s six coins. The sundial, the steamer, the sign-up sheet, my jar, the book from 1952, and now an oven that nobody has opened since 1963.']},
  {talk:'TNB',lines:['Same deal as all the others, babe. He finds something that\'s been alone for years, gives it a coin, and tells it nobody ever has to leave. Very neat.','Very quiet. Very spooky. I love it. I hate it.']},
  {talk:'Tom',lines:['There\'s not a speck of ash on this coin, so somebody put it in the oven after the fire went out. I\'m adding it to the list.','Six times he\'s tried to stop something of ours. Six times it let go the minute somebody was nice to it. I don\'t think he planned for nice.']},
  {toast:'Goal: take the bread to the potluck. They closed Jefferson Boulevard for the tables.',time:4.5}
];
// 11. Jefferson Boulevard, closed for the 2nd Ave potluck: the feast. Rewards. A letter for Tom. Chapter complete.
SCENES.ch8End=[
  {flag:'ch8-done',value:'pending'}, {flag:'ch8-feast'},
  {walk:'tom',to:routeTo('tom',14,10),speed:.2}, {face:'tom',dir:'up'},
  {place:'tnb',at:[13,10],dir:'up'}, {place:'nara',at:[15,10],dir:'up'},
  {place:'Olivia',at:[12,7],dir:'down'}, {place:'Michael',at:[13,7],dir:'down'}, {place:'Mr. Washington',at:[16,7],dir:'down'},
  {spawn:{name:'Bernadette',look:'bernadette',at:[14,7],dir:'down'}},
  {talk:'Bernadette',lines:['Forty loaves. Six o’clock. On the dot. Potluck committee report: we\'re a success.','The gumbo is hot. The casserole is hot. Everything is hot. I\'d like it noted.']},
  {talk:'TNB',lines:['Noted, Bernadette.']},
  {talk:'Olivia',lines:['Tom. TOM. Nara is eating. Look at her. She\'s EATING.']},
  {talk:'Nara',lines:['Nara is eating bread off Tom’s plate. Tom put it there for her. She knows exactly what she\'s doing.']},
  {talk:'Mr. Washington',lines:['Tom. Come here. This was my daddy’s. He drove the 7 line out of that barn for thirty years. Night run. He swore by the biscuits.','He\'d want it on somebody who went back in there and lit that stove. Here.']},
  {give:'motorcoat'},
  {toast:'New outfit: the Motorman’s Coat. Navy wool, brass buttons, a 7 LINE pin. Anyone can wear it.',time:4.5},
  {talk:'Tom',lines:['...Thank you. I\'ll take very good care of it.']},
  {talk:'Mr. Washington',lines:['I know you will. Now stand up straight. He\'d say that too.']},
  {talk:'Michael',lines:['Lachlan has eaten three rolls and fallen asleep in the bread basket. I\'m leaving him there. He\'s happy.']},
  {talk:'TNB',lines:['You know what tonight was, babe? Toast.']},
  {talk:'Tom',lines:['...']},
  {talk:'TNB',lines:['Because the bread. And we\'re TOASTING. It works on two levels.']},
  {talk:'Tom',lines:['It works on one level. Barely.','...I love that level.']},
  ch4Kiss(),
  {trace:'ch8-wrap'}, {hearts:'tom'},
  {call:()=>{ sfx.ding&&sfx.ding(); }},
  {talk:'Narrator',lines:['A text from Deedee. "Honey. A letter came for you at our house. Fancy envelope. Gold wax seal with a little clock on it."','"It says THE MOON CLUB. Nobody gets invited to the Moon Club. I\'ve lived here forty years. I love you to the moon and back. Call me."']},
  {talk:'TNB',lines:['The Moon Club. Babe. That\'s a secret society. I\'ve seen this movie. Several times. It never goes well for the tall one.']},
  {talk:'Tom',lines:['A little clock on the seal. That\'s his clock, the one on every coin. He\'s done sending coins to lonely things. Now he\'s sending mail to me.']},
  {party:null},
  {fade:'out',time:.8}, {card:8,done:true,time:3.4}, {flag:'ch8-done'}, {fade:'in',time:.8},
  {despawn:'Bernadette'},
  {save:true},
  {toast:'Chapter 8 complete! Los Angeles is yours to explore.',time:6}
];
TRIGGERS.push(
  {id:'ch8-arrive',map:'blvd',when:{...CH8,notFlag:'ch8-goal'},scene:'ch8Arrive'},
  {id:'ch8-block',map:'jpark',when:{...CH8,flag:'ch8-goal',notFlag:'ch8-block'},scene:'ch8Block'},
  {id:'ch8-barn',map:'carbarn',when:{...CH8,flag:'ch8-block',notFlag:'ch8-barn'},scene:'ch8Barn'},
  {id:'ch8-paint',map:'carbarn',at:[1,1,12,7],when:{...CH8,flag:'ch8-barn',notFlag:'ch8-paint'},scene:'ch8Paint'},
  {id:'ch8-shop',map:'carbarn',at:[17,1,28,7],when:{...CH8,flag:'ch8-barn',notFlag:'ch8-shop'},scene:'ch8Shop'},
  {id:'ch8-lunch',map:'carbarn',at:[1,13,12,19],when:{...CH8,flag:'ch8-barn',notFlag:'ch8-lunch'},scene:'ch8Lunch'},
  {id:'ch8-boss',map:'boiler',when:{...CH8,flag:'ch8-turn',notFlag:'ch8-boss'},scene:'ch8Boss'},
  {id:'ch8-after',map:'boiler',when:{...CH8,flag:{'battle:ironbelly':'win'},notFlag:'ch8-clear'},scene:'ch8AfterBoss'},
  {id:'ch8-end',map:'jpark',when:{...CH8,flag:'ch8-clear',notFlag:'ch8-done'},scene:'ch8End'}
);
// The barn holds still until the party walks in; each shop's troublemaker holds still until its story fight.
const CH8_SHOP_FLAG={wetblanket:'ch8-paint',thedraft:'ch8-shop',pickyeater:'ch8-lunch'};
HOLD_RULES.push(n=>STORY.chapter===8&&currentMap.id==='carbarn'&&(flag('ch8-barn')!==true||(CH8_SHOP_FLAG[n.monster]&&flag(CH8_SHOP_FLAG[n.monster])!==true)));

// Map changes. They check flags (not events), so they also hold after loading a save.
// The turntable bridge: north-south (Track 3 to Track 1) or east-west (the corridor to Track 4, the Boiler Room).
function ch8SetBridge(east) {
  const M=worlds.carbarn; if(!M||(!!M.ttEast===!!east&&M.ttSet)) return;
  for(const [x,y] of BARN_TT.v) tile(M,x,y,east?'ttpit':'ttbridge',!!east);
  for(const [x,y] of BARN_TT.h) tile(M,x,y,east?'ttbridge':'ttpit',!east);
  M.ttEast=!!east; M.ttSet=true; M.mini=null;
}
const ch8MotorOn=()=>STORY.mode==='full'&&(STORY.chapter>8||(STORY.chapter===8&&!!flag('ch8-motor')));
STORY_WORLD.push(()=>{
  if(STORY.mode!=='full') return;
  ch8SetBridge(STORY.chapter>8?flag('ch8-tt')!=='north':flag('ch8-tt')==='east');
  // Old Ironbelly stays out of sight until the party walks into the Boiler Room, and settles back into the wall after.
  const b=findMonster('ironbelly'); if(!b) return;
  b.mscale=1.5;
  const under=STORY.chapter<8||(STORY.chapter===8&&!flag('ch8-boss'))||!!flag('ch8-wrap');
  if(under&&!b.sunk&&!b.fin) { b.sunk={x:b.x,y:b.y}; b.x=0; b.y=0; b.move=null; b.hidden=true; }
  else if(!under&&b.sunk) { b.x=b.sunk.x; b.y=b.sunk.y; b.sunk=null; b.hidden=false; }
});

// The turntable motor: three burners, three pilot lights.
const ch8MotorReady=()=>STORY.mode==='full'&&STORY.chapter===8&&!!flag('ch8-pilots')&&!flag('ch8-motor');
function ch8Motor(o) {
  if(STORY.mode!=='full'||STORY.chapter!==8||flag('ch8-motor')||!flag('ch8-barn')) return false;
  if(!flag('ch8-pilots')) {
    const n=CH8_SHOPS.filter(k=>flag(k.fight)===true).length;
    openDialog(o.name,['A little steam motor for the turntable. Three empty burners, cold as a mailbox.','TNB: "Three burners, babe. We need three flames. '+(n?'We have '+n+' of 3 pilot lights.':'The shops have them. Paint Shop, Machine Shop, Lunchroom.')+'"']);
    return true;
  }
  playScene('ch8Motor'); return true;
}
// The lever swings the bridge round, either way, once there is steam.
function ch8Lever(o) {
  if(STORY.mode!=='full'||STORY.chapter<8) return false;
  if(!ch8MotorOn()) { openDialog(o.name,['A big iron lever: TURNTABLE. Tom pulls. It won\'t budge.','TNB: "No steam, babe. That motor at the bottom of the corridor runs it."']); return true; }
  const east=!worlds.carbarn.ttEast, first=east&&STORY.chapter===8&&!flag('ch8-turn');
  // Close-up of the lever (closeup9): full length the first time (it waits for A), a half-second swing after that. Then the bridge turns as before.
  const turn=()=>{
    setFlag('ch8-tt',east?'east':'north'); ch8SetBridge(east); placeFollowers();
    sfx.thud(); sfx.whoosh&&sfx.whoosh();
    if(first) { playScene('ch8Turn'); return; }
    openDialog('Turntable',[east?'CLANK. The bridge swings round to Track 4: the Boiler Room.':'CLANK. The bridge swings back round: Track 3 at the top, Track 1 at the bottom.']);
  };
  if(!closeupLever('ch8',{to:east?'east':'north',quick:!first,onDone:turn})) turn();
  return true;
}
// Nara has not eaten all day: what does Tom give her? (Heart-Trace)
const ch8CanPlate=()=>STORY.mode==='full'&&STORY.chapter===8&&!!flag('ch8-barn')&&!flag('ch8-plate')&&inParty(nara);
const CH8_PLATES=[
  {label:'HER OWN KIBBLE',no:'Nara sniffs the kibble. She looks at Tom like he\'s insulted her family.'},
  {label:'A NICE CARROT',no:'Nara takes the carrot, carries it three steps away, and leaves it there. A message.'},
  {label:'OLIVIA’S LASAGNA',no:'TNB: "Babe. It\'s a brick. A cold brick." Nara agrees with TNB.'},
  {label:'TOM’S OWN SANDWICH',ok:true}];
function ch8Plate(o) {
  if(!ch8CanPlate()) return false;
  openChoice(o.name,['Nara sits next to the table. She hasn\'t eaten all day. She stares at Tom. She stares at the table. She stares at Tom.','What does Tom give her?'],
    CH8_PLATES.map(p=>({label:p.label,fn:()=>{ if(p.ok) playScene('ch8Plate'); else { sfx.nope&&sfx.nope(); openDialog('Nara',[p.no]); } }})));
  return true;
}
function ch8Pail(o) {
  if(STORY.mode!=='full'||STORY.chapter!==8||flag('ch8-pail')) return false;
  playScene('ch8Pail'); return true;
}
const LE_pressAction_ch8=pressAction;
pressAction=function() {
  if(!transition&&!intro.active&&!dialog.active&&!player.move&&STORY.mode==='full') {
    const t=facingTarget(),v=t&&t.value;
    if(t&&t.kind==='object') {
      if(v.ttmotor&&ch8Motor(v)) return;
      if(v.ttlever&&ch8Lever(v)) return;
      if(v.plate&&ch8Plate(v)) return;
      if(v.pail&&ch8Pail(v)) return;
    }
  }
  return LE_pressAction_ch8();
};
// The Car Barn is cold (a blue chill, frost at the edges) with little blue pilot lights drifting along the hall toward
// the turntable, until Ironbelly lets them go. The Boiler Room glows. Jefferson Park is a little blue until the feast,
// and on the night of the feast there is a long table down the middle of Jefferson Boulevard.
const CH8_FLAMES=[[2,10],[9,10],[16,11],[19,12],[20,11],[26,15],[7,7],[21,7],[8,19]];
STORY_MAPFX.push(time=>{
  const M=currentMap,id=M.id,c=gfx;
  const cold=STORY.mode==='full'&&STORY.chapter===8&&!flag('ch8-wrap');
  if(id==='carbarn') {
    if(cold) {
      c.globalAlpha=.16; rect(0,0,M.w*T,M.h*T,'#9fd8ff'); c.globalAlpha=1;
      for(let k=0;k<CH8_FLAMES.length;k++) {
        const [fx,fy]=CH8_FLAMES[k],ph=((time*.25+k*.37)%1),tx=(fx+(28-fx)*ph)*T,ty=(fy+(14.5-fy)*ph*ph)*T+Math.sin(time*3+k)*4;
        c.globalAlpha=Math.sin(ph*Math.PI)*.9; ellipse(tx,ty,4,6,'#6cb0ff'); ellipse(tx,ty+1,2,3,'#dff0ff'); c.globalAlpha=1;
      }
    } else if(STORY.mode==='full'&&STORY.chapter>=8) { c.globalAlpha=.06; rect(0,0,M.w*T,M.h*T,'#ffb04a'); c.globalAlpha=1; }
  }
  if(id==='boiler') {
    const f=.12+.05*Math.sin(time*3.3)+.03*Math.sin(time*7.1),g=c.createRadialGradient(6.5*T,4*T,T,6.5*T,4*T,T*9);
    g.addColorStop(0,'rgba(255,140,60,'+(f*2).toFixed(3)+')'); g.addColorStop(1,'rgba(255,140,60,0)');
    c.fillStyle=g; c.fillRect(0,0,M.w*T,M.h*T);
  }
  if(id==='jpark'&&STORY.mode==='full'&&STORY.chapter===8) {
    if(!flag('ch8-clear')) { c.globalAlpha=.08; rect(0,0,M.w*T,M.h*T,'#9fd8ff'); c.globalAlpha=1; }
    if(flag('ch8-feast')&&flag('ch8-done')!==true) {   // the potluck table down Jefferson Boulevard (drawn only; the scene keeps everyone off it)
      const x0=12*T-8,x1=18*T+8,y=8*T+12;
      ellipse((x0+x1)/2,y+26,(x1-x0)/2,5,'#00000040');
      rect(x0,y,x1-x0,22,OUT); rect(x0+1,y+1,x1-x0-2,20,'#f4f0e6');
      for(let k=x0+1;k<x1-1;k+=8) rect(k,y+1,4,20,'#d94a3a40');
      for(const lx of [x0+6,x1-10]) rect(lx,y+20,4,10,OUT);
      for(let k=0;k<9;k++) { const dx=x0+14+k*(x1-x0-28)/8; ellipse(dx,y+8,9,5,OUT);
        ellipse(dx,y+8,8,4,['#c98a4a','#e8c84a','#c8463a','#7a4a22','#c98a4a','#6ac06a','#e86a3a','#c98a4a','#f4f0e6'][k]);
        if(k%3===0) { c.globalAlpha=.5; ellipse(dx+Math.sin(time*2+k)*2,y-4-(time*10+k*5)%10,3,4,'#ffffff'); c.globalAlpha=1; } }
    }
  }
});

// Tips for the chapter 8 story fights and Old Ironbelly.
TUTORIALS.ch8blanket={
  setup() { B2.heart=Math.max(B2.heart,30); b2Render(); },
  tips:[
    {id:'weak',who:'*',text:'The Wet Blanket is weak to Cozy and Kinetic, and shrugs off Splash. TNB’s Kiln Blast and Tom’s Dutch Oven are Cozy.'},
    {id:'chilled',who:'*',when:()=>b2LiveParty().some(p=>p.st.chilled),text:'Chilled: WARMTH and PEP down, so kind moves and heals go weaker and that person acts later. TNB’s Quick Change (▶︎) clears it.'},
    {id:'tombo',who:['tom','tnb'],tombo:'tnb1',when:u=>b2TomboRows(u).some(r=>r.T.id==='tnb1'&&!r.why),text:'▲ ATTACK, TOMBO: Popcorn Jump. Cozy, on every enemy.'}]};
TUTORIALS.ch8draft={tips:[
  {id:'dodge',who:'*',text:'The Draft dodges a lot of single hits. Hits on everyone never miss, like Popcorn Jump. It\'s weak to Cozy and Sparkle.'}]};
TUTORIALS.ch8picky={tips:[
  {id:'vp',who:'*',text:'The Picky Eater is tough and steals VP. Chatter and Splash work; it shrugs off Kinetic. Tom’s Starter Splash is Splash.'},
  {id:'kind',who:'nara',dir:'up',text:'Car Barn things love Nara’s Puppy Dog Eyes and TNB’s moves. A full Warmth bar sends it home happy.'}]};
TUTORIALS.ironbelly={tips:[
  {id:'heat',who:'*',text:'Old Ironbelly heats up every turn: WARM, HOT, HOTTER, BROIL. At BROIL she hits everyone. Splash cools her one step; Cozy stokes her up.'},
  {id:'broil',who:'*',when:()=>B2.foes.some(f=>f.boss&&f.intent&&f.intent.kind==='broil'),text:'BROIL is coming! One Splash hit calls it off: Tom’s Starter Splash or Nara’s Happy Puddle.'},
  {id:'bake',who:'*',dir:'down',care:1,text:'Nobody has baked in her since 1963. ▼ Bag, BAKE SOMETHING. It also cools her a step. Three times and she gives up happy.'},
  {id:'furnace',who:['tom','tnb','nara'],tombo:true,when:u=>B2.foes.some(f=>f.boss&&f.shield)&&b2TomboRows(u).some(r=>!r.why),text:'FULL FURNACE is coming. Any TOMBO smashes her guard in one go.'},
  {id:'furnace2',who:'*',when:()=>B2.foes.some(f=>f.boss&&f.shield),text:'FULL FURNACE on everyone next turn! Break her guard: 2 Splash or Kinetic hits, or any Tombo.'}]};

// ======================================================================================================
// ======================================================================================================
// CHAPTER 9: The Moon Club Invitation. Sol flies Tom home (storyTripSteps sets chapter 9). A gold-sealed invitation came
// for Tom at the Rivituso house: THE MOON CLUB, tonight, at moonrise, admit three, adults only. It is a full moon, and
// there is no moon. Party: Tom, Deedee and Boppy (locked in by the scene). Grace and Rose stay at the Rivituso house
// with Aunt Ellie, who brought cards. The Moon Club is up the stairs behind Luna's telescope (the MOON building).
// Flags, in story order: ch9-sol (Sol's line), ch9-goal (the girls, in the Square), ch9-letter (the invitation; the
// party), ch9-luna (Luna; the little silver door opens), ch9-club (inside: the thread of moonlight, the empty mirror
// stands), ch9-coat (The Hanger-On), ch9-cards (The Sore Loser), ch9-ball (The Wallflower), ch9-mirrors (all three
// back), ch9-rotA/B/C (1 when a mirror is turned '\'), ch9-dance (optional: the jukebox, Heart-Trace), ch9-door (the
// moonbeam reaches the lock; the Dome opens), ch9-boss, battle:mirrorball ('win'), ch9-clear (the moon goes home; the
// coin), ch9-done (the Rivituso house).
// ======================================================================================================
const CH9={mode:'full',chapter:9};
const CH9_AFTER=(lost,lines)=>[
  {if:()=>lost(),then:[{heal:true},{talk:'Deedee',lines:['Okay, everybody up. Deedee is a nurse. Up, up. Little sip of water. Good.']}],else:[]},
  ...lines
];
// What each troublemaker had: one of the club's three mirrors. All three: point the moonlight at the Dome.
const ch9MirrorSteps=c=>{ const M=CLUB_MIRRORS.find(k=>k.fight==='ch9-'+c); return [
  {call:()=>sfx.pickup()},
  {talk:'Tom',lines:['A round mirror in a brass frame. It says MIRROR '+('ABC'.indexOf(M.m)+1)+' on the back. It goes on a stand in the hall.']},
  {call:()=>{ sfx.levelChime(); storyWorld(); }},
  {toast:'Mirror '+CLUB_MIRRORS.filter(k=>flag(k.fight)===true).length+' of 3 is back on its stand in the hall.',time:3.5},
  {if:()=>CLUB_MIRRORS.every(k=>flag(k.fight)===true),then:[
    {flag:'ch9-mirrors'}, {wait:3.7},
    {talk:'Boppy',lines:['We\'ve got three mirrors, three stands and one little moonbeam.','If we aim the mirrors right, the moonbeam bounces to the lock on the Dome doors.','I didn\'t drive a car for forty years without learning about mirrors.']},
    {talk:'Deedee',lines:['You drove into the mailbox twice, honey.']},
    {talk:'Boppy',lines:['The mailbox moved.']},
    {toast:'Goal: turn the three mirror stands in the hall (A turns one) until the moonbeam reaches the Dome doors.',time:5.5}],else:[]}]; };

// 1. The Square, right after the girls' welcome: Deedee has a letter.
SCENES.ch9Arrive=[
  {flag:'ch9-goal'},
  {zoom:2,time:.9},   // camera pushes in on Tom and the girls greeting him; back out at the end
  {talk:'Grace',lines:['Tata. TATA. Deedee has a LETTER for you. It\'s GOLD. She won\'t let us open it.','She let us hold it. For one second. Then she took it back and said, careful, that\'s wax.']},
  {talk:'Rose',lines:['It smells like a candle. I licked it a little.']},
  {talk:'Tom',lines:['You licked my mail.']},
  {talk:'Rose',lines:['A LITTLE.']},
  {talk:'Grace',lines:['Also the moon is gone. Look. It\'s supposed to be a full moon. Luna said so. Luna is very upset.']},
  {talk:'Tom',lines:['...There\'s no moon.','There\'s no moon, and I have a gold letter. Okay.']},
  {trace:'girls-letter'}, {hearts:'grace'},
  {zoom:1,time:.8},
  {toast:'Goal: Deedee and Boppy’s house (RIVITUSO), on Rivituso Row, south of the Square.',time:4.5}
];
// 2. The Rivituso house: the invitation. The party.
SCENES.ch9Letter=[
  {flag:'ch9-letter',value:'pending'},
  {walk:'Deedee',to:routeBeside('Deedee'),speed:.2},
  {talk:'Deedee',lines:['Tom! There you are. Sit. No, stand. Read it. Read it out loud. I have read it eleven times.']},
  {call:()=>sfx.pickup()},
  {talk:'Tom',lines:['\"THE MOON CLUB requests the pleasure of TOM. Tonight, at moonrise. Admit three. Adults only. Dress: your very best.\"','Gold wax seal. A little clock on it.']},
  {talk:'Grace',lines:['ADULTS ONLY? I\'m basically an adult. I have a YouTube channel. I have a SKINCARE ROUTINE.']},
  {talk:'Rose',lines:['I\'m six. Is six adults?']},
  {talk:'Aunt Ellie',lines:['Girls. You\'re staying with me. I brought cards. I cheat. You\'ll learn a great deal.']},
  {talk:'Deedee',lines:['Forty years I\'ve lived in this town. Every full moon, the lights used to go on in that dome above Luna’s. Nobody I know has ever been invited. Not once.','Admit three, Tom. You. Me. And Boppy.']},
  {talk:'Boppy',lines:['I\'m not wearing a tie.']},
  {talk:'Deedee',lines:['You\'re wearing the tie.']},
  {talk:'Boppy',lines:['...I\'m wearing the tie.']},
  {talk:'Aunt Ellie',lines:['The Moon Club. I haven\'t heard that name since 1971.']},
  {talk:'Tom',lines:['You went?']},
  {talk:'Aunt Ellie',lines:['Darling, I went to everything. The last dance. A big silver ball turned all night. Then they locked the doors and nobody ever said why.','I left a coat there. Purple velvet. I was in a hurry.']},
  {talk:'Deedee',lines:['And now the moon is missing. Three nights. I power walk at nine. I walked straight into the Hendersons’ hedge.']},
  {talk:'Tom',lines:['The moon is missing, a club that\'s been locked for fifty years just invited me, and the invitation has the same little gold clock as my coins.','Everybody get your shoes.']},
  {leave:'grace'}, {call:()=>{ ch9GirlsMove(); sfx.doorOut(); }},
  {bench:'deedee',quiet:true}, {bench:'boppy',quiet:true},   // guests: they walk along but sit out fights (the party holds four)
  {party:{lock:['tom','deedee','boppy'],bar:['grace','rose'],allow:['deedee','boppy']}},
  {trace:'deedee-invite'}, {hearts:'tom'}, {call:()=>sfx.levelChime()},
  {toast:'Deedee and Boppy join the party. Grace and Rose stay with Aunt Ellie.',time:3.5},
  {flag:'ch9-letter'},
  {toast:'Goal: the Moon Club. Luna’s observatory (MOON) in the Square.',time:4.5}
];
// 3. Luna's observatory: the little silver door.
SCENES.ch9Luna=[
  {flag:'ch9-luna',value:'pending'},
  {walk:'Luna',to:routeBeside('Luna'),speed:.25},
  {talk:'Luna',lines:['Oh! Visitors. At night. Is that... is that an INVITATION?']},
  {talk:'Tom',lines:['The Moon Club. Tonight. Admit three.']},
  {talk:'Luna',lines:['Twelve years I have swept this floor. That little silver door in the back has never once opened. I thought it was a closet.','And my telescope can\'t find the moon. It\'s not behind a cloud. It\'s not anywhere. It\'s just GONE.']},
  {talk:'Deedee',lines:['Honey, show her the seal.']},
  {call:()=>{ sfx.thud(); sfx.doorIn&&sfx.doorIn(); }},
  {talk:'Little silver door',lines:['Tom holds up the invitation. The brass moon on the little door clicks, and the door swings open by itself.']},
  {talk:'Luna',lines:['...It wasn\'t a closet.']},
  {talk:'Boppy',lines:['Stairs. Of course it\'s stairs. Nobody take them fast.']},
  {flag:'ch9-luna'},
  {toast:'Goal: up the stairs, through the little silver door (back right of the observatory).',time:4.5}
];
// 4. The Moon Club: dust since 1971, one thread of moonlight, three empty mirror stands.
SCENES.ch9Club=[
  {flag:'ch9-club',value:'pending'},
  {talk:'Deedee',lines:['Oh. Oh, Tom. It\'s beautiful.','It\'s FILTHY. Fifty years of dust. Somebody hand me a mop.']},
  {talk:'Boppy',lines:['Nobody is here. A party and nobody is here.']},
  {talk:'Tom',lines:['Look at the east window. Moonlight. Just a thread of it.','The moon isn\'t gone. Something up in the Dome is pulling all of its light inside. Only a little gets out.']},
  {talk:'Deedee',lines:['Somebody read me that plaque. My glasses are in my other purse.']},
  {talk:'Boppy',lines:['You\'re wearing them, Dee.']},
  {talk:'Deedee',lines:['Oh. So I am. Well then.']},
  {talk:'Deedee',lines:['The plaque says MEMBERS ARE ADMITTED BY MOONLIGHT. And look, there are three little brass stands that used to hold mirrors.','Somebody took the mirrors.']},
  {talk:'Boppy',lines:['There\'s a coat check, a card room and a ballroom. Three rooms and three missing mirrors. I\'d say there\'s one mirror hiding in each room.','Assistant Deputy Warden. Rikers. I know what a lineup looks like.']},
  {trace:'grands-club'}, {hearts:'deedee'},
  {flag:'ch9-club'},
  {toast:'Goal: find the three mirrors. Coat Check (top left), Card Room (top right), Ballroom (bottom).',time:5.5},
  {toast:'Tip: the Ballroom has a jukebox. Somebody here hasn\'t danced in a while.',time:4}
];
// 5. The three rooms. A troublemaker in each one, holding a mirror.
SCENES.ch9Coat=[
  {flag:'ch9-coat',value:'pending'},
  {walk:'The Hanger-On',to:routeBeside('The Hanger-On'),speed:.25},
  {talk:'The Hanger-On',lines:['Ticket? Do you have a ticket? I\'m holding this coat for ticket seven. She said she\'d be right back.','That was 1971. I haven\'t let go once. I\'m VERY good at hanging on.']},
  {talk:'Deedee',lines:['Purple velvet. Tom. That\'s Aunt Ellie’s coat.']},
  {talk:'Tom',lines:['And our mirror is hanging off your other shoulder.']},
  {talk:'The Hanger-On',lines:['Nobody gets anything without a ticket.']},
  {battle:'coathanger',tut:'ch9coat'},
];
// The end of the Hanger-On fight on its own: it also finishes a save that closed after the fight but before the mirror (see TRIGGERS).
SCENES.ch9CoatEnd=[
  ...CH9_AFTER(()=>flag('battle:coathanger')!=='win',[
    {flag:'ch9-coat'},
    {talk:'The Hanger-On',lines:['...Okay. Okay. You can take it to her. Tell her I held on the whole time.']},
    {talk:'Deedee',lines:['We\'ll tell her, honey. She\'ll be so pleased. She\'ll pretend not to be. That\'s how you know.']},
    ...ch9MirrorSteps('coat')])
];
SCENES.ch9Coat.push(...SCENES.ch9CoatEnd);
SCENES.ch9Cards=[
  {flag:'ch9-cards',value:'pending'},
  {walk:'The Sore Loser',to:routeBeside('The Sore Loser'),speed:.25},
  {talk:'The Sore Loser',lines:['Deal me in. No. Wait. Don\'t deal me in. You\'re cheating. Everybody is cheating. The MIRROR is cheating.']},
  {talk:'Boppy',lines:['Gin rummy with Deedee, fifty years. I\'ve never won a hand. Not one. I know a sore loser when I see one.']},
  {talk:'Deedee',lines:['You ARE a sore loser, honey.']},
  {talk:'Boppy',lines:['I\'m a sore WINNER. Who hasn\'t won yet.']},
  {battle:'soreloser',tut:'ch9cards'},
];
// The end of the Sore Loser fight on its own: it also finishes a save that closed after the fight but before the mirror (see TRIGGERS).
SCENES.ch9CardsEnd=[
  ...CH9_AFTER(()=>flag('battle:soreloser')!=='win',[
    {flag:'ch9-cards'},
    {talk:'The Sore Loser',lines:['...Best two out of three?']},
    {talk:'Boppy',lines:['Sunday. My house. Bring your own deck. You\'ll lose. I\'ll lose too. We can lose together.']},
    {talk:'Deedee',lines:['Look at you. Making a friend.']},
    {trace:'boppy-cards'}, {hearts:'boppy'},
    ...ch9MirrorSteps('cards')])
];
SCENES.ch9Cards.push(...SCENES.ch9CardsEnd);
SCENES.ch9Ball=[
  {flag:'ch9-ball',value:'pending'},
  {walk:'The Wallflower',to:routeBeside('The Wallflower'),speed:.15},
  {talk:'The Wallflower',lines:['Oh. Oh no. People. Don\'t look at me. I\'m just here. With the wall. And this mirror. Which I\'m hiding behind.']},
  {talk:'Deedee',lines:['Oh, sweetheart. Nobody asked you to dance, did they?']},
  {talk:'The Wallflower',lines:['Every song, 1924 to 1971. I stood right here. Nobody. Ever.']},
  {talk:'Tom',lines:['Then we\'ll ask. Nicely. After you give us the mirror.']},
  {battle:'wallflower',tut:'ch9ball'},
];
// The end of the Wallflower fight on its own: it also finishes a save that closed after the fight but before the mirror (see TRIGGERS).
SCENES.ch9BallEnd=[
  ...CH9_AFTER(()=>flag('battle:wallflower')!=='win',[
    {flag:'ch9-ball'},
    {talk:'The Wallflower',lines:['...You were very nice about it, for a fight. Here\'s the mirror. It used to hang over the bandstand, before she came and took its place.']},
    {talk:'Tom',lines:['She?']},
    {talk:'The Wallflower',lines:['The Mirrorball. Up in the Dome. She hasn\'t stopped spinning in three nights.']},
    ...ch9MirrorSteps('ball')])
];
SCENES.ch9Ball.push(...SCENES.ch9BallEnd);
for(const N of ['Coat','Cards','Ball']) SCENES['ch9Reset'+N]=[{flag:'ch9-'+({Coat:'coat',Cards:'cards',Ball:'ball'})[N],value:false}];
// 6. Optional: the jukebox. Which record for Deedee and Boppy? (data in ch9Jukebox below).
SCENES.ch9Dance=[
  {flag:'ch9-dance'},
  {call:()=>sfx.levelChime()},
  {talk:'Boppy',lines:['A slow one. My stomach gets one song. One. Deedee. May I.']},
  {talk:'Deedee',lines:['Fifty-two years, and he still asks. Every time.']},
  {talk:'Ballroom',lines:['They dance across the dusty floor, slow and small and very close. Boppy doesn\'t mention his stomach once.']},
  {hearts:'deedee'}, {hearts:'boppy'}, {trace:'grands-dance'},
  {talk:'Narrator',lines:['(Tom doesn\'t take a picture. Tom takes four pictures.)']},
  {heal:true},
  {toast:'Everyone is healed. Deedee and Boppy had one song.',time:3.5}
];
// 7. The moonbeam reaches the lock: the Dome doors open.
SCENES.ch9Door=[
  {flag:'ch9-door'},
  {interstitial:{closeupWatch:'ch9'}},
  {call:()=>{ sfx.levelChime(); }}, {wait:.8},
  {talk:'Dome doors',lines:['The thread of moonlight bounces off three mirrors and lands right in the middle of the moon-shaped lock. It glows. Click. CLUNK.']},
  {call:()=>{ ch9OpenDoors(); storyWorld(); sfx.doorIn&&sfx.doorIn(); }},
  {talk:'Deedee',lines:['Admitted by moonlight. Oh, I have goosebumps. Tom, feel my arm.']},
  {talk:'Boppy',lines:['Somebody up there is playing music. Very loud music. In 1971 they called that a nuisance.']},
  {toast:'Goal: the Dome.',time:4}
];
// 8. The Dome: the Mirrorball, full of the moon. Boss fight.
SCENES.ch9Boss=[
  {flag:'ch9-boss'}, {call:()=>storyWorld()},
  {hide:'The Mirrorball'},
  {walk:'tom',to:routeTo('tom',9,7),speed:.25}, {face:'tom',dir:'up'},
  {place:'deedee',at:[8,7],dir:'up'}, {place:'boppy',at:[10,7],dir:'up'},
  {talk:'Deedee',lines:['Tom. Over the bandstand. It\'s so BRIGHT. I can\'t look at it. I\'m looking at it.']},
  {call:()=>{ sfx.whoosh(); sfx.ding&&sfx.ding(); }},
  {show:'The Mirrorball'}, {face:'The Mirrorball',dir:'down'},
  {talk:'The Mirrorball',lines:['Guests! GUESTS! Oh, at last. Welcome to the Moon Club. Nobody has come up those stairs since 1971.',
    'Every full moon, they danced under me. Then came the last dance, in 1971. The band said see you next moon, and nobody ever came back.']},
  {talk:'Tom',lines:['So you took the moon.']},
  {talk:'The Mirrorball',lines:['I CAUGHT it. All of it. Every bit of moonlight, right here in me.','If I\'m the brightest thing in the whole sky, somebody will HAVE to come dance. And look. Somebody did.','The gentleman in the long coat said you would. He gave me a gold coin and wrote the invitation himself. He said you\'d bring your mother.']},
  {talk:'Deedee',lines:['Honey, there\'s a whole town walking into hedges down there.']},
  {talk:'The Mirrorball',lines:['Then they can come UP. One more dance. Just one. Everybody, under me, forever.']},
  {talk:'Boppy',lines:['Forever is a lot of dancing. And everybody dances too fast.']},
  {talk:'Tom',lines:['Deedee, Boppy, behind me. No touching, please.']},
  {battle:'mirrorball',tut:'mirrorball'},
  {if:()=>flag('battle:mirrorball')!=='win',then:[
    {heal:true},
    {if:()=>B3_CH_ON(9),then:[
      {talk:'Deedee',lines:['Up, everybody. Deedee is a nurse.','Tom, when she goes dazzled, hit her with Clobber or Racket, that breaks her shine. And shield everyone before the LAST DANCE.','And honey, nobody has asked her to dance since 1971. Be kind about it.']}],else:[
      {talk:'Deedee',lines:['Up, everybody. Deedee is a nurse.','Tom, whatever kind of move her shiny side is showing bounces right back at us, so use a different kind.','And honey, nobody has asked her to dance since 1971. Ask her three times.']}]},
    {toast:'Face the Mirrorball and press A to try again. Everyone is healed.',time:5}],else:[]}
];
// 9. After the boss (won in the scene, or on a retry with A): the moon goes home. A compact, a coin, a boarding pass.
SCENES.ch9AfterBoss=()=>[
  {flag:'ch9-clear'},
  {call:()=>{ sfx.levelChime&&sfx.levelChime(); }},
  ...(flag('kind:mirrorball')?[
    {talk:'The Mirrorball',lines:['...You asked me. Three times. Nobody has asked me to dance since 1971.','I don\'t need the moon. I just needed somebody to ASK.']}]:[
    {talk:'The Mirrorball',lines:['...Fine. The party is over. It was over in 1971. I just didn\'t want to be the one to turn off the lights.']},
    {talk:'Deedee',lines:['Oh, honey. Nobody has to turn off the lights. We\'ll come back. Every full moon. I\'ll bring apple muffins.']}]),
  {finale:'mirrorball'},
  {call:()=>{ storyWorld(); sfx.whoosh(); }},
  {talk:'The Dome',lines:['The Mirrorball turns once, slowly, and lets go. A great round light rises out of her, up through the glass, and settles in the sky. The moon. Right where it belongs.']},
  {talk:'The Mirrorball',lines:['One dance. Before you go. Somebody. Please.']},
  {talk:'Deedee',lines:['Tom. Dance with your mother.']},
  {talk:'Tom',lines:['I mostly sway.']},
  {talk:'Deedee',lines:['Then sway with your mother.']},
  {talk:'The Dome',lines:['Tom and Deedee sway under the Mirrorball, and a thousand little moons go round and round the Dome. Boppy keeps time on the bass drum. Badly. Proudly.']},
  {hearts:'tom'}, {hearts:'deedee'}, {trace:'tom-deedee-dance'},
  {talk:'The Mirrorball',lines:['Here. One of my little mirrors. For the lady who said she\'d come back. So you can carry a bit of the moon home.']},
  {give:'d_compact'},
  {toast:'Deedee gets a new Signature Tool: the Moonlit Compact (POW +5, WARMTH +8). Equip it in the menu.',time:4.5},
  {talk:'Boppy',lines:['Something fell out of her top. On the bandstand. Something gold.']},
  {call:()=>sfx.pickup()},
  {coinFind:7},
  {talk:'Tom',lines:['A gold coin. Same little clock face.','That\'s seven coins. The sundial, the steamer, the sign-up sheet, my jar, the book from 1952, the oven from 1963, and now a mirrorball from 1971.']},
  {talk:'Deedee',lines:['So he wrote that invitation, Tom. It wasn\'t her. She can\'t hold a pen. She\'s a ball.','He wanted you up here, dancing under her forever, with me and your father.','He knew you\'d come, and he knew you\'d bring your mother. That\'s a man who has been watching this family.']},
  {talk:'Tom',lines:['Seven coins. Seven times he\'s tried to make something of ours stand still, and this time he was aiming at us. I\'m adding it to the list.']},
  {talk:'Boppy',lines:['Fifty years that ball waited for somebody to come back. Same as Old Iron-Gill at my pier. This fella knows where all the lonely things are.','I don\'t like a fella who knows that.']},
  {toast:'Goal: back to the Rivituso house. Aunt Ellie and the girls are waiting up.',time:4.5}
];
// 10. The Rivituso house: the moon is back. Ellie's coat. A boarding pass. Chapter complete.
SCENES.ch9End=[
  {flag:'ch9-done',value:'pending'},
  {call:()=>ch9GirlsMove()},
  // Tom and Boppy step into the room, off the gate lane and clear of the newel post (facing2, Tom 2026-11-12).
  {all:[{walk:'tom',to:routeTo('tom',8,11),speed:.28},{walk:'boppy',to:routeTo('boppy',6,10),speed:.28}]},
  {talk:'Grace',lines:['TATA! The MOON came back! We saw it from the window! Aunt Ellie said it was probably you.']},
  {talk:'Rose',lines:['I won at cards. I cheated. Aunt Ellie said I\'m a natural.']},
  {talk:'Aunt Ellie',lines:['She is. It\'s frightening. Well? Was there a ball?']},
  {talk:'Deedee',lines:['Ellie. There was a BALL. A big silver one. She remembered you. And look what we brought home.']},
  {talk:'Aunt Ellie',lines:['...My coat. Ticket seven.','I left it at the last dance. I was in a hurry. I had a date with a man who turned out to be a disappointment. The coat wasn\'t.']},
  {talk:'Aunt Ellie',lines:['It hasn\'t fit me since 1972. Keep it, Tom. Somebody in this family should wear velvet properly.']},
  {give:'velvetcoat'},
  {toast:'New outfit: the Moon Club Velvet Coat. Purple velvet, 1971. Anyone can wear it.',time:4.5},
  {talk:'Boppy',lines:['I wore the tie. Everybody saw. Nobody can say I didn\'t wear the tie.']},
  {talk:'Deedee',lines:['Tom, there was something else in the envelope. Stuck to the bottom. I didn\'t see it. I read it eleven times and I didn\'t see it.']},
  {talk:'Boppy',lines:['Eleven times. Without her glasses. Eleven.']},
  {talk:'Deedee',lines:['I couldn\'t FIND them, honey.']},
  {call:()=>sfx.pickup()},
  {talk:'Tom',lines:['A boarding pass. \"BOARDING GROUP 0. FROM: LONG ISLAND. TO: NOWHERE. GATE: TO BE ANNOUNCED.\" And a little gold clock.','There\'s no boarding group zero. I have flown Delta One forty times. I\'d know.']},
  {talk:'Grace',lines:['Tata. It has the little clock on it. The coin man wants you to go on a TRIP.']},
  {talk:'Rose',lines:['Can I come? I\'ll be good. I\'ll be medium good.']},
  {trace:'ch9-wrap'}, {hearts:'deedee'}, {call:()=>sfx.levelChime()},
  {leave:'boppy'}, {leave:'deedee'}, {party:null},
  {call:()=>ch9GirlsBack()}, {join:'grace'},
  {fade:'out',time:.8}, {card:9,done:true,time:3.4}, {flag:'ch9-done'}, {fade:'in',time:.8},
  {save:true},
  {toast:'Chapter 9 complete! When you\'re ready, Sal at Long Island Taxi Co. (the Square) has a ride for chapter 10.',time:6}
];
TRIGGERS.push(
  {id:'ch9-goal',map:'town',when:{...CH9,notFlag:'ch9-goal'},scene:'ch9Arrive'},
  {id:'ch9-letter',map:'grands',when:{...CH9,flag:'ch9-goal',notFlag:'ch9-letter'},scene:'ch9Letter'},
  {id:'ch9-luna',map:'observatory',when:{...CH9,flag:'ch9-letter',notFlag:'ch9-luna'},scene:'ch9Luna'},
  {id:'ch9-club',map:'moonclub',when:{...CH9,flag:'ch9-luna',notFlag:'ch9-club'},scene:'ch9Club'},
  {id:'ch9-coat',map:'moonclub',at:[1,1,12,7],when:{...CH9,flag:'ch9-club',notFlag:'ch9-coat'},scene:'ch9Coat'},
  {id:'ch9-cards',map:'moonclub',at:[17,1,28,7],when:{...CH9,flag:'ch9-club',notFlag:'ch9-cards'},scene:'ch9Cards'},
  // The whole Ballroom, side walkways included (the old box stopped at column 21, so Tom could reach the Wallflower from the east walkway without starting her scene).
  {id:'ch9-ball',map:'moonclub',at:[3,13,28,20],when:{...CH9,flag:'ch9-club',notFlag:'ch9-ball'},scene:'ch9Ball'},
  // A room scene marks its flag 'pending' while it runs. If the game closed in the middle (the autosave after the fight keeps
  // 'pending'), the room was stuck forever. Back in the club: a finished fight plays just the ending, an unfinished one resets the room so its scene plays again on the way in.
  ...[['coat','coathanger','Coat'],['cards','soreloser','Cards'],['ball','wallflower','Ball']].flatMap(([c,foe,N])=>[
    {id:'ch9-'+c+'-end',map:'moonclub',when:{...CH9,flag:{['ch9-'+c]:'pending'},test:S=>!!S.flags['battle:'+foe]},scene:'ch9'+N+'End'},
    {id:'ch9-'+c+'-redo',map:'moonclub',when:{...CH9,flag:{['ch9-'+c]:'pending'},test:S=>!S.flags['battle:'+foe]},scene:'ch9Reset'+N}]),
  {id:'ch9-boss',map:'dome',when:{...CH9,flag:'ch9-door',notFlag:'ch9-boss'},scene:'ch9Boss'},
  {id:'ch9-after',map:'dome',when:{...CH9,flag:{'battle:mirrorball':'win'},notFlag:'ch9-clear'},scene:'ch9AfterBoss'},
  {id:'ch9-end',map:'grands',when:{...CH9,flag:'ch9-clear',notFlag:'ch9-done'},scene:'ch9End'}
);
// The club holds still until the party has looked around; each room's troublemaker holds still until its story fight.
const CH9_ROOM_FLAG={coathanger:'ch9-coat',soreloser:'ch9-cards',wallflower:'ch9-ball'};
HOLD_RULES.push(n=>STORY.chapter===9&&currentMap.id==='moonclub'&&(flag('ch9-club')!==true||(CH9_ROOM_FLAG[n.monster]&&flag(CH9_ROOM_FLAG[n.monster])!==true)));

// Grace and Rose spend chapter 9 at the Rivituso house with Aunt Ellie (engine/travel.js puts girls who are away at
// the Gregori house; this moves them across, and back again at the end).
const CH9_GIRL_LINES={Grace:['Aunt Ellie is teaching us cards. She says the first rule of cards is never trust anyone who says they don\'t cheat.','When I\'m an adult I\'m going to the Moon Club EVERY night. With a fan. A big one.'],
  Rose:['I\'m winning. I don\'t know the rules. I\'m still winning.','Tata, bring me back a piece of the moon. A small one. For my room.']};
function ch9GirlsMove() {
  const from=worlds.amyhouse,to=worlds.grands; if(!from||!to) return;
  for(const n of from.npcs.filter(n=>n.girlAtHome)) {
    from.npcs.splice(from.npcs.indexOf(n),1);
    if(!to.npcs.some(m=>m.girlAtHome&&m.name===n.name)) { n.move=null; n.path=[]; n.lines=CH9_GIRL_LINES[n.name]||n.lines; n.visitedOnce=false; to.npcs.push(n); }
  }
  ch9Pose(true);
}
// Chapter 9 pose (Tom 2026-11-08): Aunt Ellie stands behind the sofa facing the TV with Grace on one side of her and Rose on the other,
// and none of the three moves (`still`, honoured by updateNPCs). Undone when the girls go home.
const CH9_POSE={Grace:[7,7],'Aunt Ellie':[8,7],Rose:[9,7]};
function ch9Pose(on) {
  const M=worlds.grands; if(!M) return;
  for(const n of M.npcs) {
    const q=CH9_POSE[n.name]; if(!q||(n.name!=='Aunt Ellie'&&!n.girlAtHome)) continue;
    if(on) { n.x=q[0]; n.y=q[1]; n.move=null; n.path=[]; n.facing='up'; n.still='up'; }
    else if(n.name==='Aunt Ellie') { n.x=9; n.y=9; n.still=null; }
  }
}
function ch9GirlsBack() {
  const to=worlds.grands; if(!to) return;
  for(let i=to.npcs.length-1;i>=0;i--) if(to.npcs[i].girlAtHome) to.npcs.splice(i,1);
  ch9Pose(false);
}
// Map changes. They check flags (not events), so they also hold after loading a save.
// The Dome doors (top of the club hall) open once the moonbeam reaches their lock.
function ch9OpenDoors() {
  const M=worlds.moonclub; if(!M||M.doorsOpen) return;
  const o=M.objects.find(o=>o.kind==='clubdoors');
  const dy=o?o.y:2;   // the Dome doors sit on row 2 of the painted hall
  if(o) { M.objects.splice(M.objects.indexOf(o),1); for(const x of [14,15]) M.objectAt.delete(key(x,dy)); }
  for(const x of [14,15]) tile(M,x,dy,'marble');
  M.doorsOpen=true; M.mini=null;
}
STORY_WORLD.push(()=>{
  if(STORY.mode!=='full') return;
  if(flag('ch9-door')||STORY.chapter>9) ch9OpenDoors();
  if(STORY.chapter===9&&flag('ch9-letter')&&flag('ch9-done')!==true&&!party.includes(grace)) ch9GirlsMove();
  else if(party.includes(grace)) ch9GirlsBack();
  // The Mirrorball stays out of sight until the party walks into the Dome, and hangs there quietly after.
  const b=findMonster('mirrorball'); if(!b) return;
  b.mscale=1.5;
  const under=STORY.chapter<9||(STORY.chapter===9&&!flag('ch9-boss'))||!!flag('ch9-clear');
  if(under&&!b.sunk&&!b.fin) { b.sunk={x:b.x,y:b.y}; b.x=0; b.y=0; b.move=null; b.hidden=true; }
  else if(!under&&b.sunk) { b.x=b.sunk.x; b.y=b.sunk.y; b.sunk=null; b.hidden=false; }
});

// The little silver door in Luna's observatory goes up to the Moon Club once it has opened (and after chapter 9).
function ch9ClubDoor(o) {
  if(STORY.mode!=='full'||!(STORY.chapter>9||(STORY.chapter===9&&flag('ch9-luna')))) return false;
  beginTransition({kind:'edge',to:'moonclub',spawn:{x:1,y:10},facing:'right'});
  return true;
}
// A mirror stand: empty until its room's troublemaker gives the mirror back; then A turns it a quarter turn.
function ch9Mirror(o) {
  if(STORY.mode!=='full'||STORY.chapter<9||!flag('ch9-club')) return false;
  const M=CLUB_MIRRORS.find(m=>m.m===o.mirror); if(!M) return false;
  if(!clubMirrorBack(M)) {
    const n=CLUB_MIRRORS.filter(k=>flag(k.fight)===true).length;
    openDialog(o.name,['An empty brass stand on a swivel. MIRROR '+('ABC'.indexOf(M.m)+1)+' OF 3.','Boppy: \"'+(n?n+' of 3 back. ':'')+'Somebody in '+M.from+' has this one. I can feel it in my stomach.\"']);
    return true;
  }
  setFlag('ch9-rot'+M.m,clubRot(M)?0:1); worlds.moonclub.mini=null;
  sfx.select&&sfx.select(); sfx.whoosh&&sfx.whoosh();
  if(STORY.chapter===9&&!flag('ch9-door')&&clubBeam().hit) { playScene('ch9Door'); return true; }
  showToast('Click. The mirror turns. '+(clubRot(M)?'Now it leans like \\':'Now it leans like /')+'.',1.8);
  return true;
}
// The Dome doors' moon lock, before the moonbeam reaches it.
function ch9DomeLock(o) {
  if(STORY.mode!=='full'||STORY.chapter!==9||flag('ch9-door')||!flag('ch9-club')) return false;
  const n=CLUB_MIRRORS.filter(k=>flag(k.fight)===true).length;
  openDialog(o.name,['A lock shaped like a full moon. It\'s cold and dark. The plaque says MEMBERS ARE ADMITTED BY MOONLIGHT.',
    'Deedee: \"'+(n>=3?'All three mirrors are back, honey. Bounce that little moonbeam up here.':'We need the mirrors, Tom. '+n+' of 3 so far.')+'\"']);
  return true;
}
// The jukebox: which record for Deedee and Boppy? (Heart-Trace)
const CH9_RECORDS=[
  {label:'SOMETHING FAST',no:'Boppy: \"Fast? I was a champion runner. I\'m not a champion dancer. The stomach has spoken.\"'},
  {label:'THE CHICKEN DANCE',no:'Deedee does the chicken dance alone, with total commitment. Boppy claps. Nobody else is allowed to talk about it.'},
  {label:'A POLKA',no:'Boppy: \"A polka is just running in a circle. I didn\'t retire to run in a circle.\"'},
  {label:'A SLOW ONE',ok:true}];
function ch9Jukebox(o) {
  if(STORY.mode!=='full'||STORY.chapter!==9||!flag('ch9-club')||flag('ch9-dance')||!inParty(deedee)||!inParty(boppy)) return false;
  openChoice(o.name,['The jukebox glows pink, then blue, then gold. Deedee is looking at Boppy. Boppy is looking at his shoes.','Which record does Tom put on?'],
    CH9_RECORDS.map(r=>({label:r.label,fn:()=>{ if(r.ok) playScene('ch9Dance'); else { sfx.nope&&sfx.nope(); openDialog('Jukebox',[r.no]); } }})));
  return true;
}
const LE_pressAction_ch9=pressAction;
pressAction=function() {
  if(!transition&&!intro.active&&!dialog.active&&!player.move&&STORY.mode==='full') {
    const t=facingTarget(),v=t&&t.value;
    if(t&&t.kind==='object') {
      if(v.club&&ch9ClubDoor(v)) return;
      if(v.mirror&&ch9Mirror(v)) return;
      if(v.domelock&&ch9DomeLock(v)) return;
      if(v.jukebox&&ch9Jukebox(v)) return;
    }
  }
  return LE_pressAction_ch9();
};
// Chapter 9 is one long night. Long Island is dark, with stars and no moon until the Mirrorball lets it go. The
// Moon Club is dim (lamp light round Tom), the moonbeam is drawn from the east window, and the Dome glitters.
// The moonbeam (Tom 11-07: the old three-line laser looked flat and geometric). Soft light in many faint layers added together
// (no blur filter, so it stays cheap on the phone), a slow shimmer, dust motes drifting along it, a soft spill where it comes in at
// the east end of the hall, a flare on each mirror it bounces off, and a bloom on the moon lock once it gets there.
function clubMoonbeam(c,M,time,glow) {
  // clubBeam traces tile centres on the floor; the light travels at the height of the mirror glass (about 1.3 tiles up on the 82 px
  // stand), so lift it there. Once it reaches the Dome doors it ends on their moon lock.
  const LIFT=1.3*T,B=clubBeam(M),moon=clubMoonBack();
  const P=B.pts.map(([x,y],i)=>B.hit&&i===B.pts.length-1?[x*T,1.6*T]:[x*T,y*T-LIFT]);
  const k=(moon?1:.8)*(.88+.12*Math.sin(time*1.7)+.05*Math.sin(time*5.3));
  c.save(); c.globalCompositeOperation='lighter'; c.lineCap='round'; c.lineJoin='round';
  const path=()=>{ c.beginPath(); P.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y)); };
  for(const [lw,col,al] of [[34,'110,130,215',.045],[25,'130,150,230',.06],[17,'160,180,245',.08],[11,'195,210,255',.11],[6.5,'225,235,255',.16],[3.4,'245,248,255',.22],[1.8,'255,255,248',.24]]) {
    path(); c.strokeStyle='rgba('+col+','+(al*k)+')'; c.lineWidth=lw; c.stroke(); }
  // dust motes: each rides along the beam at its own speed and drifts a little across it
  let len=0; const seg=[]; for(let i=1;i<P.length;i++) { const d=Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]); seg.push([len,d]); len+=d; }
  const at=t=>{ for(let i=0;i<seg.length;i++) if(t<=seg[i][0]+seg[i][1]||i===seg.length-1) { const f=seg[i][1]?(t-seg[i][0])/seg[i][1]:0,a=P[i],b=P[i+1];
    return [a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,(b[1]-a[1])/(seg[i][1]||1),-(b[0]-a[0])/(seg[i][1]||1)]; } return [P[0][0],P[0][1],0,0]; };
  const n=Math.min(60,Math.floor(len/14));
  for(let i=0;i<n;i++) {
    const h=hash(i,77),sp=6+(h%9),t=(len-((time*sp+(h%997)*1.7)%len)),[x,y,nx,ny]=at(t);
    const w=Math.sin(time*(.6+(h%5)*.15)+i)*(2+(h%4)),tw=.5+.5*Math.sin(time*(1.3+(h%7)*.2)+i*1.9);
    const r=.8+(h%3)*.45; c.fillStyle='rgba(255,252,235,'+(.18+.42*tw)*k+')';
    c.beginPath(); c.arc(x+nx*w,y+ny*w,r,0,Math.PI*2); c.fill();
  }
  c.restore();
  // soft spill where the moonlight comes in, a flare on every mirror it bounces off, and the lock once it is reached
  glow(P[0][0]-2,P[0][1],T*1.6,.22*k,'200,215,255');
  for(let i=1;i<P.length-1;i++) { glow(P[i][0],P[i][1],T*1.1,.32*k,'235,242,255'); glow(P[i][0],P[i][1],T*.35,.45*k,'255,255,245'); }
  if(B.hit) { glow(14.5*T,1.6*T,T*2.4,.38*k,'255,248,216'); glow(14.5*T,1.6*T,T*.7,.5*k,'255,255,240'); }
}
const CH9_NIGHT_MAPS=['town','row'];
STORY_MAPFX.push(time=>{
  const M=currentMap,id=M.id,c=gfx,night=STORY.mode==='full'&&STORY.chapter===9&&flag('ch9-done')!==true;
  const glow=(x,y,r,a,col='255,214,140')=>{ const g=c.createRadialGradient(x,y,2,x,y,r); g.addColorStop(0,'rgba('+col+','+a+')'); g.addColorStop(1,'rgba('+col+',0)'); c.fillStyle=g; c.fillRect(x-r,y-r,r*2,r*2); };
  if(night&&CH9_NIGHT_MAPS.includes(id)) {
    const moon=!!flag('ch9-clear');
    c.globalCompositeOperation='multiply'; rect(-T,-3*T,(M.w+2)*T,(M.h+4)*T,moon?'#7a84c0':'#4a5498'); c.globalCompositeOperation='source-over';
    c.globalCompositeOperation='lighter';
    for(const h of M.houses||[]) if(h.door) glow((h.door.x+.5)*T,(h.door.y+.6)*T,T*2.2,.28);
    const p=position(player); glow((p.x+.5)*T,(p.y+.5)*T,T*2.6,.14);
    c.globalCompositeOperation='source-over';
    for(let k=0;k<14;k++) { const n=hash(k,91); if((Math.floor(time*1.5)+k)%7===0) continue; rect(n%(M.w*T),(n>>>9)%(3*T),2,2,'#fff6c0'); }
    if(moon) { const mx=(M.w-5)*T,my=T*1.2; glow(mx,my,T*2.5,.25,'255,248,216'); ellipse(mx,my,12,12,'#fff8d8'); ellipse(mx-4,my-3,3,3,'#e8e0c0'); }
  }
  if(id==='moonclub') {
    const p=position(player),px=(p.x+.5)*T,py=(p.y+.5)*T;
    const g=c.createRadialGradient(px,py,T*3,px,py,T*9); g.addColorStop(0,'rgba(10,10,30,0)'); g.addColorStop(1,'rgba(10,10,30,'+(clubMoonBack()?.25:.5)+')');
    c.fillStyle=g; c.fillRect(0,0,M.w*T,M.h*T);
    if(STORY.mode==='full'&&STORY.chapter>=9&&flag('ch9-club')) clubMoonbeam(c,M,time,glow);
  }
  if(id==='dome') {
    const moon=clubMoonBack();
    // The painted Dome (art/dome.webp) already has its own night; only the old tile version needs the dark wash.
    if(!plateFor(M)) { c.globalAlpha=moon?.12:.22; rect(0,0,M.w*T,M.h*T,'#0c1024'); c.globalAlpha=1; }
    for(let k=0;k<16;k++) { const a=time*.6+k*.39,x=9.5*T+Math.cos(a)*T*(4+k%5),y=6*T+Math.sin(a*1.3)*T*(2+k%3);
      c.globalAlpha=moon?.25:.55; ellipse(x,y,3,2,'#dfe6f2'); }
    c.globalAlpha=1;
    if(!moon&&STORY.chapter===9&&flag('ch9-boss')) glow(9.5*T,(plateFor(M)?4.2:3)*T,T*5,.35,'230,240,255');
  }
});

// Tips for the chapter 9 story fights and the Mirrorball.
TUTORIALS.ch9coat={
  setup() { B2.heart=Math.max(B2.heart,30); b2Render(); },
  tips:[
    {id:'weak',who:'*',text:'The Hanger-On is weak to Kinetic and Splash, and shrugs off Cozy. Boppy’s Patient Angler and Tom’s Starter Splash are Splash.'},
    {id:'snub',who:'*',when:()=>b2LiveParty().some(p=>p.st.snubbed),text:'Snubbed: WARMTH and COOL down, so kind moves and heals go weaker. Deedee’s Registered Nut (▶︎) clears it.'},
    {id:'tombo',who:['tom','deedee'],tombo:'deedee1',when:u=>b2TomboRows(u).some(r=>r.T.id==='deedee1'&&!r.why),text:'▶︎ HEAL, TOMBO: Wine and Gossip. A big party heal, and Warm Crusts on the tray.'}]};
TUTORIALS.ch9cards={tips:[
  {id:'vp',who:'*',text:'The Sore Loser steals VP and shrugs off Chatter. Cozy and Sparkle work. Boppy’s Pepper Breath is Cozy.'},
  {id:'tombo',who:['tom','boppy'],tombo:'boppy1',when:u=>b2TomboRows(u).some(r=>r.T.id==='boppy1'&&!r.why),text:'▲ ATTACK, TOMBO: You Hold the Net. Splash on every enemy, and they all hit softer.'}]};
TUTORIALS.ch9ball={tips:[
  {id:'dodge',who:'*',text:'The Wallflower dodges a lot of single hits. Hits on everyone never miss, like Deedee’s To the Moon & Back.'},
  {id:'kind',who:'deedee',dir:'right',text:'Moon Club things love Deedee’s MOON & BACK (▶︎). A full Warmth bar sends it home happy.'}]};
TUTORIALS.mirrorball={tips:[
  {id:'mirror',who:'*',text:'MIRROR SIDE: hits of that element bounce back at whoever used it. She turns a new side every turn. The message says which. Tombos never bounce.'},
  {id:'solo',who:'tom',dir:'right',when:()=>B2.foes.some(f=>f.boss&&f.intent&&f.intent.kind==='lock'&&b2Alive(f.intent.target)&&f.intent.target.id!=='tom'&&!f.intent.target.st.guarded),
    text:'SPOTLIGHT: a SOLO is coming for someone. ▶︎ HEAL, DEFEND, then pick them: Tom takes it instead.'},
  {id:'dance',who:'*',dir:'down',care:1,text:'Nobody has asked her to dance since 1971. ▼ Bag, ASK HER TO DANCE. Three times and she gives up happy.'},
  {id:'last',who:['tom','deedee','boppy'],tombo:true,when:u=>B2.foes.some(f=>f.boss&&f.shield)&&b2TomboRows(u).some(r=>!r.why),text:'LAST DANCE is coming. Any TOMBO smashes her guard in one go.'},
  {id:'last2',who:'*',when:()=>B2.foes.some(f=>f.boss&&f.shield),text:'LAST DANCE on everyone next turn! Break her guard: 2 Chatter or Kinetic hits, or any Tombo.'}]};

// ======================================================================================================
// ======================================================================================================
// CHAPTER 10: Boarding Group Zero (the Part 1 finale). After chapter 9, every clock on Long Island stops at
// midnight. Sal has a boarding pass on his dashboard too: BOARDING GROUP 0, the same as Tom's. Long Island Regional has
// four gates and one door nobody uses: Terminal Zero, closed since 1989. Last night its lights came on. Sal drives Tom
// and the girls there; Amy joins at the cab (locked in by the scene). Deedee starts Sunday dinner; Boppy rests.
// Flags, in story order: ch10-start (Sal's ride; the chapter card; Amy joins), ch10-term (Terminal Zero: the PA, the
// gate clock with no hands), ch10-sec (The Long Line: the hour hand), ch10-bag (The Unclaimed: the minute hand),
// ch10-lounge (The Armrest Hog: the second hand), ch10-hands (all three back), ch10-photo (optional: the photo booth,
// Heart-Trace), ch10-fails (wrong coin orders, for Grace's hints), ch10-door (seven coins in order; Gate Zero opens),
// ch10-boss, battle:lastcall ('win'), ch10-clear (coin #8; every clock starts again), ch10-gone (Flight 0 has left),
// ch10-done (Sunday dinner at the Rivituso house; Part 1 complete and its clear data saved).
// ======================================================================================================
const CH10={mode:'full',chapter:10};
const CH10_AFTER=(lost,lines)=>[
  {if:()=>lost(),then:[{heal:true},{talk:'Amy',lines:['Up! Everybody up! Walk it off. Hydrate. We have a flight to catch. Probably.']}],else:[]},
  ...lines
];
const CH10_HAND_NAME={hour:'HOUR',minute:'MINUTE',second:'SECOND'};
// What each troublemaker had: one of the gate clock's hands. All three: the coins.
const ch10HandSteps=c=>{ const H=TERM_HANDS.find(k=>k.fight==='ch10-'+c); return [
  {call:()=>sfx.pickup()},
  {talk:'Tom',lines:['A long brass clock hand. Stamped on the back: GATE 0, '+CH10_HAND_NAME[H.h]+'. It goes on the gate clock.']},
  {call:()=>{ sfx.levelChime(); storyWorld(); }},
  {toast:'Clock hand '+TERM_HANDS.filter(k=>flag(k.fight)===true).length+' of 3 is back on the Gate Zero clock.',time:3.5},
  {if:()=>TERM_HANDS.every(k=>flag(k.fight)===true),then:[
    {flag:'ch10-hands'}, {wait:3.7},
    {talk:'Amy',lines:['The clock has all three hands now, and it still isn\'t moving. Tom, look at the slots around the face. There are seven of them.']},
    {talk:'Tom',lines:['Seven slots, and I have seven gold coins. They\'re in a sock in my bag.','I\'ve been keeping a list. I have also been keeping the coins.']},
    {talk:'Grace',lines:['They go in the order we found them, going around the face like a clock! I KNEW the list was important.']},
  {talk:'Tom',lines:['Each coin was holding a piece of time still. I think this clock is where they came from. Put them back, and the time goes back too.']},
    {toast:'Goal: the Gate Zero doors (top of the concourse). Put the seven coins in, in the order Tom found them.',time:5.5}],else:[]}]; };

// 1. The taxi stand (after chapter 9, Sal offers the ride): every clock stopped, Amy, Terminal Zero.
SCENES.ch10Start=[
  {flag:'ch10-start',value:'pending'},
  {chapter:10},
  {call:()=>{ if(!party.includes(grace)) setGirlsAway(false); }},
  {fade:'out',time:.6}, {card:10,time:3.2}, {fade:'in',time:.6},
  {join:'amy',quiet:true}, {hide:'amy'},
  {place:'amy',at:spotNear(3),dir:'up'}, {show:'amy'},
  {talk:'Amy',lines:['TOM. Don\'t get in that cab.']},
  {walk:'amy',to:routeBeside('amy'),speed:.12,onStep:i=>{ if(i%2===0) sfx.run(); }},
  {talk:'Amy',lines:['You\'re not taking my girls to a closed airport at midnight without me.','Every clock in our house stopped at twelve. The microwave. The oven. My running watch. My RUNNING WATCH, Tom.']},
  {talk:'Tom',lines:['It\'s every clock in town. They all stopped at midnight. Sal calls it zero o\'clock.']},
  {talk:'Grace',lines:['Mom, it\'s SO good. We have boarding passes. Well. Tata has one. And Sal has one. Group ZERO.']},
  {talk:'Rose',lines:['I\'m in group zero too. I decided.']},
  {talk:'Amy',lines:['Fine. I have run through every airport in America. I\'ve never missed a connection.','Justin is at the shop, rewiring the whole block by flashlight. He says go. He says bring snacks.']},
  {trace:'amy-airport'}, {hearts:'amy'},
  {party:{lock:['tom','grace','rose','amy'],allow:['amy']}},
  {toast:'Amy joins the party.',time:3},
  {talk:'Sal',lines:['Cab seven! Everybody in. We\'re going to Long Island Regional Airport, to the door nobody uses.']},
  {fade:'out',time:.8},
  {flag:'ch10-start'},
  {call:()=>{ sfx.travel&&sfx.travel(); beginTransition({kind:'edge',to:'terminal',spawn:{x:15,y:19},facing:'up'}); }},
  {wait:.5},
  {fade:'in',time:.6}
];
// 2. Terminal Zero: dust since 1989, every board at midnight, a gate clock with no hands.
SCENES.ch10Term=[
  {flag:'ch10-term',value:'pending'},
  {call:()=>sfx.ding&&sfx.ding()},
  {talk:'Speaker',lines:['DING. Good evening, and welcome to Terminal Zero. Flight Zero to Nowhere is now boarding at Gate Zero. Boarding Group Zero only.','DING. Passengers are reminded that the gate clock is missing its hands. Passengers will kindly find them.']},
  {talk:'Tom',lines:['A gate agent who makes the passengers fix the clock. I have flown Delta One forty times. That\'s a first.']},
  {talk:'Amy',lines:['Directory. Security top left. Baggage Claim top right. The Lounge bottom left. Gate Zero, up the middle.']},
  {talk:'Grace',lines:['Everything is from the olden days. That phone has a CORD. Rose. Rose, don\'t lick the phone.']},
  {talk:'Rose',lines:['I was SMELLING it.']},
  {talk:'Tom',lines:['Every board says midnight. Every gate says zero. And somebody dusted the plants.','Stay close, everybody. Shoes on. Liquids in a bag.']},
  {trace:'girls-terminal'}, {hearts:'grace'},
  {flag:'ch10-term'},
  {flag:'tombo:rose2'}, {flag:'tombo:amy2'},   // Seat 1A Stowaway and Wing Walk unlock here (chapter 10)
  {if:()=>!B3_CH_ON(10),then:[{toast:'New Tombos: Seat 1A Stowaway (Rose) and Wing Walk (Amy). 50% HEART each.',time:3.6}],else:[{toast:'New Tombo skins: Seat 1A Stowaway (Tom + Rose) and Ymamot Creation (Tom + Amy). They show when that pair fires a Full Super Tag Team.',time:4.4}]},
  {toast:'Goal: find the gate clock’s three hands. Security (top left), Baggage Claim (top right), the Lounge (bottom left).',time:5.5},
  {toast:'Tip: there\'s a photo booth by the curb doors. There\'s a quarter on the seat.',time:4}
];
// 3. The three wings. A troublemaker in each one, holding a clock hand.
SCENES.ch10Sec=[
  {flag:'ch10-sec',value:'pending'},
  {walk:'The Long Line',to:routeBeside('The Long Line'),speed:.12},
  {talk:'The Long Line',lines:['Please wait to be called. PLEASE. WAIT. TO BE CALLED.','Nobody has reached the front of me since 1989. I\'m holding the hour hand. Nobody gets an hour without waiting for it.']},
  {talk:'Amy',lines:['I don\'t wait in lines. I move to the front, and I say thank you to every single person on the way.']},
  {talk:'Tom',lines:['Shoes off, everyone. Not you, Rose. Rose, put your shoe back on.']},
  {battle:'longline',tut:'ch10sec'},
  ...CH10_AFTER(()=>flag('battle:longline')!=='win',[
    {flag:'ch10-sec'},
    {talk:'The Long Line',lines:['...Next. NEXT! You. You\'re at the front. Somebody is finally at the front.']},
    {talk:'Rose',lines:['I\'m at the front! I\'m the FRONT! Do I win?']},
    {talk:'The Long Line',lines:['You win. Here. The hour hand. Go on through.']},
    {trace:'rose-front'}, {hearts:'rose'},
    ...ch10HandSteps('sec')])
];
SCENES.ch10Bag=[
  {flag:'ch10-bag',value:'pending'},
  {walk:'The Unclaimed',to:routeBeside('The Unclaimed'),speed:.12},
  {talk:'The Unclaimed',lines:['Round and round. Round and round. Every other bag got picked up. Every one. Since 1989.','I have the minute hand. It goes round and round too. We understand each other.']},
  {talk:'Grace',lines:['It has SO many stickers. Tata, look. Paris. Tokyo. Cleveland.']},
  {talk:'Tom',lines:['A well-traveled bag. We\'ll pick you up. After you give us the minute hand.']},
  {battle:'unclaimed',tut:'ch10bag'},
  ...CH10_AFTER(()=>flag('battle:unclaimed')!=='win',[
    {flag:'ch10-bag'},
    {talk:'The Unclaimed',lines:['...You stopped the carousel. For me.']},
    {talk:'Grace',lines:['I\'m picking you up. Officially. You\'re claimed. I\'m putting a sticker on you. It says GRACE.']},
    {talk:'The Unclaimed',lines:['Claimed. Oh. Here. The minute hand. Take it to the gate.']},
    {trace:'grace-claim'}, {hearts:'grace'},
    ...ch10HandSteps('bag')])
];
SCENES.ch10Lounge=[
  {flag:'ch10-lounge',value:'pending'},
  {walk:'The Armrest Hog',to:routeBeside('The Armrest Hog'),speed:.12},
  {talk:'The Armrest Hog',lines:['Occupied. All of them. Both armrests. The middle seat. The window. Mine.','The second hand is mine too. I\'m not giving up a single second.']},
  {talk:'Tom',lines:['Lounge etiquette. You get one armrest. The middle seat gets both. That\'s the rule.']},
  {talk:'Amy',lines:['Tom has very strong opinions about armrests.']},
  {talk:'Tom',lines:['Everybody should have very strong opinions about armrests.']},
  {battle:'armresthog',tut:'ch10lounge'},
  ...CH10_AFTER(()=>flag('battle:armresthog')!=='win',[
    {flag:'ch10-lounge'},
    {talk:'The Armrest Hog',lines:['...Fine. You can sit. Here. The second hand. And you can have an armrest. One. The left one.']},
    {talk:'Tom',lines:['Thank you. That was very big of you.']},
    {call:()=>sfx.pickup()},
    {talk:'Amy',lines:['Tom. The cabinet. Pajamas. With a little gold zero on the pocket.']},
    {give:'zeropjs'},
    {toast:'New outfit: Lie-Flat Pajamas. Navy, a little gold 0. Anyone can wear them.',time:4},
    ...ch10HandSteps('lounge')])
];
// 4. Optional: the photo booth. Which pose? (data in ch10Photo below)
SCENES.ch10Photo=[
  {flag:'ch10-photo'},
  {call:()=>{ sfx.ding&&sfx.ding(); sfx.levelChime(); }},
  {talk:'Photo booth',lines:['Everybody squishes in. Rose on Tom’s lap. Grace in front, doing a pose. Amy at the edge, half out of frame, laughing.','FLASH. FLASH. FLASH. FLASH. Four little photos slide out, still warm.']},
  {talk:'Amy',lines:['Sending it to Justin.']},
  {call:()=>sfx.ding&&sfx.ding()},
  {talk:'Amy',lines:['\"Best one yet. Is that an airport? At midnight?? Proud of you guys.\" With the heart. He used the heart.']},
  {talk:'Grace',lines:['TWO hearts this year! That\'s a record!']},
  {hearts:'amy'}, {hearts:'tom'}, {trace:'photo-justin'},
  {heal:true},
  {toast:'Everyone is healed. One strip for the fridge, one for Tom’s wallet.',time:3.5}
];
// 5. The coins go in, in order: Gate Zero opens.
SCENES.ch10Door=[
  {flag:'ch10-door'},
  {call:()=>{ sfx.levelChime(); storyWorld(); }}, {wait:.8},
  {talk:'Gate clock',lines:['The seventh coin clicks into its slot. All three hands shiver. The clock doesn\'t start. The middle slot is still empty.','But the doors under it go CLUNK, and swing open by themselves.']},
  {call:()=>{ ch10OpenDoors(); storyWorld(); sfx.doorIn&&sfx.doorIn(); }},
  {talk:'Grace',lines:['The sundial, the steamer, the sign-up sheet, the jar, the book, the oven, the Mirrorball. I knew it. I KNEW the list was important.']},
  {talk:'Amy',lines:['Seven coins. Seven times this man tried to make something stand still, and seven times you took the coin away. And now they all fit his clock.']},
  {talk:'Tom',lines:['It\'s his clock. And the middle slot is still empty, so there\'s one more coin out there, and one more lonely thing holding it.']},
  {toast:'Goal: Gate Zero.',time:4},
  // Tom (2026-11-12): once the clock is done the party walks into the next room by itself (fade through the doors; the ch10-boss trigger plays on arrival).
  {fade:'out',time:.6},
  {call:()=>{ sfx.doorIn&&sfx.doorIn(); const g=worlds.gatezero; if(g) { currentMap=g; player.x=9; player.y=12; player.facing='up'; player.move=null; placeFollowers(); refreshAreaUI(); resize(); camera.snap=true; } }},
  {fade:'in',time:.7}
];
// 6. Gate Zero: the Last Call, still calling Flight 0. Boss fight.
SCENES.ch10Boss=[
  {flag:'ch10-boss'}, {call:()=>storyWorld()},
  {hide:'The Last Call'},
  {walk:'tom',to:routeTo('tom',9,7),speed:.25}, {face:'tom',dir:'up'},
  {place:'grace',at:[8,7],dir:'up'}, {place:'rose',at:[10,7],dir:'up'}, {place:'amy',at:[11,7],dir:'up'},
  {talk:'Rose',lines:['A PLANE. A real one. Out the window. Its lights are on. Tata, its lights are ON.']},
  {call:()=>{ sfx.ding&&sfx.ding(); sfx.whoosh(); }},
  {show:'The Last Call'}, {face:'The Last Call',dir:'down'},
  {talk:'The Last Call',lines:['DING. Passengers! Oh. Oh, PASSENGERS. At Gate Zero. This is the LAST CALL for Flight Zero.',
    'Flight Zero was due out at midnight in 1989. I called it and called it, but nobody came to the gate and nobody answered.']},
  {talk:'Tom',lines:['So you stopped every clock on Long Island at midnight.']},
  {talk:'The Last Call',lines:['If it\'s always midnight, the flight is never late. If the flight is never late, somebody might still come.','The gentleman in the long coat gave me the last coin. He said: hold midnight, and Group Zero will come.','He said you always make your connection.','And somebody DID. Group Zero. Now boarding. All of you. Forever.']},
  {talk:'Amy',lines:['My running watch hasn\'t moved in a day. I can\'t log a run. Do you understand what you\'ve done.']},
  {talk:'Grace',lines:['Rose, she\'s a sign that talks. Like the one at the dentist. But MAD.']},
  {talk:'Tom',lines:['Girls, Amy, behind me. Watch the board. When she calls your name, you move. No touching, please.']},
  {battle:'lastcall',tut:'lastcall'},
  {if:()=>flag('battle:lastcall')!=='win',then:[
    {heal:true},
    {if:()=>B3_CH_ON(10),then:[
      {talk:'Amy',lines:['Up, everybody. Walk it off.','Tom, when she marks one of us, shield that person or interrupt her before GATE CLOSED. And shield everybody for FINAL BOARDING.','And nobody has answered her call since 1989. So let\'s answer it.']}],else:[
      {talk:'Amy',lines:['Up, everybody. Walk it off.','Tom, when she calls one of us, that person has to move before her next turn. Or you stand in front of them.','And nobody has answered her call since 1989. Answer her three times.']}]},
    {toast:'Face the Last Call and press A to try again. Everyone is healed.',time:5}],else:[]}
];
// 7. After the boss (won in the scene, or on a retry with A): coin #8, every clock starts, Flight 0 leaves.
SCENES.ch10AfterBoss=()=>[
  {flag:'ch10-clear'},
  {call:()=>{ sfx.levelChime&&sfx.levelChime(); }},
  ...(flag('kind:lastcall')?[
    {talk:'The Last Call',lines:['...You answered. Three times. Thirty-seven years, and somebody answered.','I didn\'t need midnight. I needed somebody to say HERE.']}]:[
    {talk:'The Last Call',lines:['...Fine. Flight Zero is cancelled. It was cancelled in 1989. I just didn\'t want to be the one to flip the flap.']},
    {talk:'Amy',lines:['Hey. Nobody cancelled you. You just needed a crowd. Look. You have a crowd.']}]),
  {talk:'The Last Call',lines:['Something for the gate clock. It\'s been in my bottom row since 1989.']},
  {call:()=>sfx.pickup()},
  {talk:'Tom',lines:['A gold coin. Same little clock face. Number eight.','That\'s all eight. A sundial, a movie, a school, my jar, a book, an oven, the moon, and now midnight.','Eight times he tried to stop something, and eight times it let go.']},
  {talk:'Gate Zero',lines:['Tom walks back out to the gate clock and pushes the eighth coin into the middle slot. Click.','The second hand jumps. Then the minute hand. Then, slowly, the hour hand. TICK. TICK. TICK.']},
  {finale:'lastcall'},
  {call:()=>{ storyWorld(); sfx.ding&&sfx.ding(); }},
  {talk:'Amy',lines:['My watch. Tom. My WATCH. It says twelve oh one. Twelve oh one!']},
  {talk:'Grace',lines:['Every clock in the whole town is going again. I can FEEL it.']},
  {talk:'The Last Call',lines:['For the smallest passenger in Group Zero. Junior pilot wings. I\'ve been saving them for somebody.']},
  {give:'r_wings'},
  {toast:'Rose gets her Signature Tool: Junior Pilot Wings (POW +5, WARMTH +7). Equip it in the menu.',time:4.5},
  {talk:'Rose',lines:['I\'m a PILOT. I\'m wearing them upside down. On purpose. It\'s a pilot thing.']},
  {hearts:'rose'}, {trace:'lastcall-wings'},
  // Julian comes out of the jet bridge, walks over to the podium, leaves the card (a gold glint), bows, and goes back in (ch10vance1, Tom 2026-11-12).
  {spawn:{name:'Long coat',look:'vance',at:[16,4],dir:'down',fade:0}},
  {call:()=>sfx.doorIn&&sfx.doorIn()},
  {cam:[13.5,5.5]},
  {all:[{fadeActor:'Long coat',to:1,time:.7},{face:'tom',dir:'right'},{face:'grace',dir:'right'},{face:'rose',dir:'right'},{face:'amy',dir:'right'}]},
  {talk:'Grace',lines:['Tata. Tata. The jet bridge. There\'s a man.']},
  {walk:'Long coat',to:CH10_COAT_PATH,speed:.34,onStep:ch10WatchCoat},
  {face:'Long coat',dir:'left'}, {wait:.35},
  {call:()=>{ CH10_CARD.t0=performance.now(); CH10_CARD.read=false; sfx.ding&&sfx.ding(); }},
  {wait:.8},
  {face:'Long coat',dir:'down'}, {call:ch10WatchCoat}, {wait:.25},
  {seq:ch10Bow()},
  {talk:'Grace',lines:['He\'s wearing a long coat, like the man Rose saw at the school. He\'s tipping his hat at you.']},
  {wait:.4},
  {walk:'Long coat',to:CH10_COAT_PATH_BACK,speed:.34,onStep:ch10WatchCoat},
  {face:'Long coat',dir:'up'},
  {fadeActor:'Long coat',to:0,time:.6},
  {call:()=>sfx.doorIn&&sfx.doorIn()}, {despawn:'Long coat'}, {cam:null},
  {call:()=>{ CH10_PLANE.t0=performance.now(); sfx.whoosh(); }},
  {talk:'Gate Zero',lines:['The jet bridge door clicks shut. Outside the big window, Flight Zero turns on its lights, pushes back, and rolls away into the dark. Very quietly. Like it\'s done this before.']},
  {wait:1.5}, {flag:'ch10-gone'},
  {talk:'Amy',lines:['Tom. Who IS that?']},
  {walk:'tom',to:routeTo('tom',7,4),speed:.25}, {face:'tom',dir:'left'},
  {face:'grace',dir:'up'}, {face:'rose',dir:'up'}, {face:'amy',dir:'up'},
  {call:()=>{ CH10_CARD.read=true; }},
  {talk:'Tom',lines:['He\'s the man who handed out the coins. Eight tries to stop our towns, and none of them held.','I don\'t know his name, but he knows I always make my connection.','He left a card on the podium. Gold ink. \"THANK YOU FOR FLYING NOWHERE. YOUR LAYOVER WILL BE ANNOUNCED.\" And a little clock.']},
  {call:()=>sfx.pickup()},
  {talk:'Tom',lines:['My boarding pass changed. \"BOARDING GROUP 0. FROM: LONG ISLAND. TO: NOWHERE. STATUS: LAYOVER.\"']},
  {talk:'Rose',lines:['What\'s a layover?']},
  {talk:'Tom',lines:['A layover is a stop in the middle of a trip. It means this trip isn\'t over. And neither is he.']},
  {hearts:'tom'},
  {talk:'Amy',lines:['Okay. It\'s twelve oh four. Mom has been holding Sunday dinner since midnight. Everybody to the cab.']},
  {fade:'out',time:.8},
  {call:()=>{ beginTransition({kind:'edge',to:'row',spawn:{x:14,y:14},facing:'up'}); }},
  {wait:.5}, {fade:'in',time:.6},
  {toast:'Goal: Deedee and Boppy’s house (RIVITUSO) for Sunday dinner. Everyone is waiting.',time:4.5}
];
// 8. The Rivituso house: Sunday dinner at midnight. Part 1 complete.
SCENES.ch10End=[
  {flag:'ch10-done',value:'pending'},
  {talk:'Deedee',lines:['THERE they are. Tom! The oven clock started blinking twelve oh one and I cried a little. Into the gravy. It\'s fine. It\'s seasoning.']},
  {talk:'Boppy',lines:['Every clock in this house started at once. Eleven clocks. I didn\'t know we\'d eleven clocks.','My stomach is still on midnight. My stomach is always on midnight.']},
  {talk:'Aunt Ellie',lines:['Sit. Tell me about the airport. Leave nothing out. I\'ll know.']},
  {spawn:{name:'Justin',look:'bean',at:spotNear(2),dir:'down'}},
  {call:()=>{ const j=currentMap.npcs.find(n=>n.scripted&&n.name==='Justin'); if(j) j.sheet='justin'; sfx.doorIn&&sfx.doorIn(); }},
  {talk:'Grace',lines:['DAD!']},
  {talk:'Justin',lines:['Hey, everybody. The lights all came back on at twelve oh one. So I came back too. I brought bread.']},
  {talk:'Tom',lines:['It\'s store-bought.']},
  {talk:'Justin',lines:['It\'s store-bought.']},
  {talk:'Tom',lines:['I\'ll allow it. Tonight.']},
  {talk:'Deedee',lines:['None for me, Justin. Store-bought gives me gas.']},
  {talk:'Rose',lines:['Deedee! EVERYTHING gives you GAS!']},
  {talk:'Sunday dinner',lines:['Everybody laughs. Boppy laughs so hard he has to hold his stomach. Deedee laughs last, and longest.']},
  {talk:'Deedee',lines:['Fine. One slice. For the girl who said it.']},
  {call:()=>sfx.ding&&sfx.ding()},
  {talk:'Narrator',lines:['A text from TNB. \"babe. every clock in LA stopped at midnight. they just started again. was that you?\"','Tom writes back: \"Mostly Amy.\" TNB sends a heart. Tom sends one back. Then another one.']},
  {talk:'Amy',lines:['Mostly Amy. Put that on a shirt.']},
  {talk:'Deedee',lines:['Everybody sit. Everybody. Justin, you too. Ellie, that\'s Boppy’s chair. Boppy, that\'s my chair. Boppy.']},
  {talk:'Deedee',lines:['And has anybody seen my glasses? I can\'t read the oven.']},
  {talk:'Rose',lines:['They\'re on the BUTTER, Deedee.']},
  {talk:'Deedee',lines:['Of course they are. Nobody touch the butter.']},
  {talk:'Rose',lines:['Tata. Next time there\'s a layover, can I come?']},
  {talk:'Grace',lines:['WE are coming. All of us. I\'m already packing. In my head.']},
  {talk:'Tom',lines:['Everybody comes next time.','To the moon and back, everybody. Eat. Deedee made everything.']},
  {talk:'Deedee',lines:['To the moon and BACK.']},
  {trace:'ch10-wrap'}, {hearts:'deedee'}, {hearts:'tom'}, {call:()=>sfx.levelChime()},
  {party:null},
  {fade:'out',time:.8}, {card:10,done:true,time:3.4}, {partCard:1,done:true,time:3.6}, {flag:'ch10-done'}, {partClear:true}
  // Chapter 11 follows straight on: TRIGGER ch11-bridge (data/scenes-p2.js) fires on this map once ch10-done is set.
];
TRIGGERS.push(
  {id:'ch10-term',map:'terminal',when:{...CH10,flag:'ch10-start',notFlag:'ch10-term'},scene:'ch10Term'},
  {id:'ch10-sec',map:'terminal',at:[1,1,9,6],when:{...CH10,flag:'ch10-term',notFlag:'ch10-sec'},scene:'ch10Sec'},
  {id:'ch10-bag',map:'terminal',at:[19,1,28,6],when:{...CH10,flag:'ch10-term',notFlag:'ch10-bag'},scene:'ch10Bag'},
  {id:'ch10-lounge',map:'terminal',at:[1,14,13,17],when:{...CH10,flag:'ch10-term',notFlag:'ch10-lounge'},scene:'ch10Lounge'},
  {id:'ch10-boss',map:'gatezero',when:{...CH10,flag:'ch10-door',notFlag:'ch10-boss'},scene:'ch10Boss'},
  {id:'ch10-after',map:'gatezero',when:{...CH10,flag:{'battle:lastcall':'win'},notFlag:'ch10-clear'},scene:'ch10AfterBoss'},
  {id:'ch10-end',map:'grands',when:{...CH10,flag:'ch10-clear',notFlag:'ch10-done'},scene:'ch10End'}
);
// The terminal holds still until the party has looked around; each wing's troublemaker holds still until its story fight.
const CH10_ROOM_FLAG={longline:'ch10-sec',unclaimed:'ch10-bag',armresthog:'ch10-lounge'};
HOLD_RULES.push(n=>STORY.chapter===10&&currentMap.id==='terminal'&&(flag('ch10-term')!==true||(CH10_ROOM_FLAG[n.monster]&&flag(CH10_ROOM_FLAG[n.monster])!==true)));

// Map changes. They check flags (not events), so they also hold after loading a save.
// The Gate Zero doors (top of the concourse) open once the seven coins are in.
function ch10OpenDoors() {
  const M=worlds.terminal; if(!M||M.doorsOpen) return;
  const o=M.objects.find(o=>o.kind==='gatedoors');
  if(o) { M.objects.splice(M.objects.indexOf(o),1); for(let x=o.x;x<o.x+o.w;x++) { M.objectAt.delete(key(x,o.y)); tile(M,x,o.y,'terrazzo'); } }
  M.doorsOpen=true; M.mini=null;
}
STORY_WORLD.push(()=>{
  if(STORY.mode!=='full') return;
  if(flag('ch10-door')||STORY.chapter>10) ch10OpenDoors();
  // The Last Call stays dark until the party walks into Gate Zero, and goes quiet again after.
  const b=findMonster('lastcall'); if(!b) return;
  b.mscale=1.4;
  const under=STORY.chapter<10||(STORY.chapter===10&&!flag('ch10-boss'))||!!flag('ch10-clear');
  if(under&&!b.sunk&&!b.fin) { b.sunk={x:b.x,y:b.y}; b.x=0; b.y=0; b.move=null; b.hidden=true; }
  else if(!under&&b.sunk) { b.x=b.sunk.x; b.y=b.sunk.y; b.sunk=null; b.hidden=false; }
});

// Sal: after chapter 9 his ride to Terminal Zero starts chapter 10; during chapter 10 it is the only place he goes;
// after it, Terminal Zero is one more stop on the usual menu.
const LE_talkToDriver_ch10=talkToDriver;
talkToDriver=function(n) {
  if(STORY.mode!=='full'||n.name!=='Sal') return LE_talkToDriver_ch10(n);
  const term=()=>beginTransition({kind:'edge',to:'terminal',spawn:{x:15,y:19},facing:'up'});
  if(STORY.chapter===9&&flag('ch9-done')===true) {
    n.visitedOnce=true;
    openChoice(n.name,['Tom! Every clock in town stopped. Midnight. Cab seven’s clock. The depot clock. My watch. Zero o’clock.',
      'And somebody left this on my dashboard. A boarding pass. BOARDING GROUP 0. Same as yours?',
      'Long Island Regional has four gates. And a fifth door nobody uses. TERMINAL ZERO. Closed since 1989. Last night, every light in it came on.'],[
      {label:'TO TERMINAL ZERO',fn:()=>playScene('ch10Start')},
      {label:'NOT YET',fn:()=>openDialog(n.name,['Okay. Cab seven is parked. It\'s midnight. It\'s been midnight for a while.'],n)}],n);
    return;
  }
  if(STORY.chapter===10&&flag('ch10-start')===true&&flag('ch10-done')!==true) {
    n.visitedOnce=true;
    openChoice(n.name,['Back to Terminal Zero? It\'s the only place open. It\'s the only place anything is open.'],[
      {label:'TERMINAL ZERO',fn:term},
      {label:'JUST VISITING',fn:()=>openDialog(n.name,['Okay. It\'s still midnight. I\'m not going anywhere.'],n)}],n);
    return;
  }
  if(STORY.chapter>=10&&flag('ch10-done')===true) {
    n.visitedOnce=true;
    openChoice(n.name,['Where to? Terminal Zero? Somebody moved my clock up four minutes. I don\'t ask questions.'],[
      {label:'TERMINAL ZERO',fn:term},
      {label:'SOMEWHERE ELSE',fn:()=>LE_talkToDriver_ch10(n)}],n);
    return;
  }
  return LE_talkToDriver_ch10(n);
};

// The gate clock: before its hands are back, and the seven coins in order once they are.
const CH10_COINS=['THE SUNDIAL','THE STEAMER','THE SIGN-UP SHEET','BREADY’S JAR','THE 1952 BOOK','THE 1963 OVEN','THE MIRRORBALL'];
const CH10_HINTS=[
  'Grace: \"Tata. You said the list like a HUNDRED times. It starts with the sundial. In the marsh. With Boppy.\"',
  'Grace: \"Okay. I\'ll just say it. Sundial, steamer, sign-up sheet, jar, book, oven, Mirrorball. Going round.\"'];
function ch10Gate(o) {
  if(STORY.mode!=='full'||STORY.chapter!==10||flag('ch10-door')||!flag('ch10-term')) return false;
  const n=TERM_HANDS.filter(k=>flag(k.fight)===true).length;
  if(n<3) {
    const miss=TERM_HANDS.filter(k=>flag(k.fight)!==true).map(k=>CH10_HAND_NAME[k.h].toLowerCase()+' hand ('+k.from+')');
    openDialog(o.name,['GATE 0. The doors are locked tight. Above them the big clock has '+(n?n+' of its 3 hands':'no hands at all')+', and seven empty coin slots round the face.',
      'Amy: \"Still missing: '+miss.join(', ')+'.\"']);
    return true;
  }
  openChoice(o.name,['The clock has all three hands now. They don\'t move. Seven coin slots round the face, one in the middle.','Tom takes out the sock. Seven gold coins.'],[
    {label:'PUT THE COINS IN',fn:()=>ch10Closeup()},   // the painted close-up screen (data/closeup-ch10.js)
    {label:'NOT YET',fn:()=>{}}]);
  return true;
}
// The photo booth: which pose? (Heart-Trace)
const CH10_POSES=[
  {label:'SERIOUS FACES',no:'Everybody tries. Rose lasts one second. FLASH. Four photos of Rose laughing and everyone else trying very hard.'},
  {label:'SCARY FACES',no:'Rose does her scariest face. The booth jams. A little card slides out: PLEASE DO NOT SCARE THE BOOTH.'},
  {label:'ONE FOR JUSTIN',ok:true}];
function ch10Photo(o) {
  if(STORY.mode!=='full'||STORY.chapter!==10||!flag('ch10-term')||flag('ch10-photo')||!inParty(amy)) return false;
  openChoice(o.name,['FOUR POSES, ONE QUARTER. Grace already has the quarter. Rose is already on the seat.','Which pose?'],
    CH10_POSES.map(r=>({label:r.label,fn:()=>{ if(r.ok) playScene('ch10Photo'); else { sfx.nope&&sfx.nope(); openDialog('Photo booth',[r.no]); } }})));
  return true;
}
const LE_pressAction_ch10=pressAction;
pressAction=function() {
  if(!transition&&!intro.active&&!dialog.active&&!player.move&&STORY.mode==='full') {
    const t=facingTarget(),v=t&&t.value;
    if(t&&t.kind==='object') {
      if(v.gatelock&&ch10Gate(v)) return;
      if(v.photobooth&&ch10Photo(v)) return;
    }
  }
  return LE_pressAction_ch10();
};
// Terminal Zero is dim until the clocks start (lamp light round Tom); Gate Zero shows Flight 0 through the window
// until it pushes back and rolls away.
const CH10_PLANE={t0:0};
// Flight Zero outside the Gate Zero window. art/gatezero.webp is the room with the window empty (the apron, no plane); the plane (art/gatezero-plane.webp)
// and the window frames and jet bridge that stand in front of it (art/gatezero-frame.webp) are drawn over it, same place and size as the first painting
// (art px, plate 1280 x 896). While it leaves, the plane eases left behind the frames and is clipped to the window opening (it passes behind the board).
// Drawn from plateLive (engine/plate.js), under the people.
const GATE_PLANE_IMG={plane:null,frame:null,box:{plane:[516,31],frame:[524,49]}};
function gatePlaneImgs() {
  if(!GATE_PLANE_IMG.plane) { GATE_PLANE_IMG.plane=new Image(); GATE_PLANE_IMG.plane.src='art/gatezero-plane.webp?v=gatezero1'; GATE_PLANE_IMG.frame=new Image(); GATE_PLANE_IMG.frame.src='art/gatezero-frame.webp?v=gatezero1'; }
  return GATE_PLANE_IMG.plane.complete&&GATE_PLANE_IMG.plane.naturalWidth&&GATE_PLANE_IMG.frame.complete&&GATE_PLANE_IMG.frame.naturalWidth;
}
function gatePlaneDraw(time) {
  const gone=STORY.mode==='full'&&(STORY.chapter>10||!!flag('ch10-gone'));
  const leaving=CH10_PLANE.t0?(performance.now()-CH10_PLANE.t0)/1000:0;
  if(gone&&!(leaving>0&&leaving<4)) return;
  if(!gatePlaneImgs()) return;
  const s=T/64,c=gfx,dx=-leaving*leaving*46,[px,py]=GATE_PLANE_IMG.box.plane,[fx,fy]=GATE_PLANE_IMG.box.frame;
  c.save(); c.beginPath(); c.rect(412*s,0,(940-412)*s,250*s); c.clip();
  c.imageSmoothingEnabled=true; c.imageSmoothingQuality='high';
  c.drawImage(GATE_PLANE_IMG.plane,(px+dx)*s,py*s,GATE_PLANE_IMG.plane.naturalWidth*s,GATE_PLANE_IMG.plane.naturalHeight*s);
  c.restore();
  c.save(); c.imageSmoothingEnabled=true; c.imageSmoothingQuality='high';
  c.drawImage(GATE_PLANE_IMG.frame,fx*s,fy*s,GATE_PLANE_IMG.frame.naturalWidth*s,GATE_PLANE_IMG.frame.naturalHeight*s);
  c.restore();
}
// Julian's walk at the end of chapter 10: out of the jet bridge (16,4), along the carpet in front of the seats (row 5), up to the podium's right side (7,4) and back.
const CH10_COAT_PATH=[[16,5],[15,5],[14,5],[13,5],[12,5],[11,5],[10,5],[9,5],[8,5],[7,5],[7,4]];
const CH10_COAT_PATH_BACK=[[7,5],[8,5],[9,5],[10,5],[11,5],[12,5],[13,5],[14,5],[15,5],[16,5],[16,4]];
// The card he leaves on the podium: twinkles from when he sets it down until Tom reads it; stays on the counter after.
const CH10_CARD={t0:0,read:true};
// The family turns to follow him as he walks.
function ch10WatchCoat() {
  const c=sceneActor('Long coat'); if(!c) return; const cx=position(c).x;
  sceneCam=[Math.min(13,Math.max(7,cx))+.5,5.5];   // the camera goes with him (portrait shows about 7 tiles across), halfway between him and the family
  for(const id of ['tom','grace','rose','amy']) { const a=sceneActor(id); if(!a) continue; const dx=cx-position(a).x; a.facing=Math.abs(dx)<.6?'up':(dx<0?'left':'right'); a.stageFaced=true; }
}
// A small polite bow: two quick dips.
function ch10Bow() {
  const dip=v=>({call:()=>{ const c=sceneActor('Long coat'); if(c) c.lift=v; }});
  return [dip(-2.5),{wait:.16},dip(0),{wait:.12},dip(-2.5),{wait:.16},dip(0)];
}
STORY_MAPFX.push(time=>{
  const M=currentMap,id=M.id,c=gfx;
  if(id==='terminal'&&!termClockGo()) {
    const p=position(player),px=(p.x+.5)*T,py=(p.y+.5)*T;
    const g=c.createRadialGradient(px,py,T*3,px,py,T*10); g.addColorStop(0,'rgba(10,14,30,0)'); g.addColorStop(1,'rgba(10,14,30,.42)');
    c.fillStyle=g; c.fillRect(0,0,M.w*T,M.h*T);
  }
  if(id==='gatezero') {
    if(STORY.mode==='full'&&STORY.chapter>=10&&(CH10_CARD.t0||flag('ch10-gone'))) {   // the card on the podium counter
      const x=5.5*T,y=3.86*T,w=Math.round(T*.34),h=Math.round(T*.2);
      c.save(); c.translate(x,y); c.rotate(-.12);
      c.fillStyle='#d4a640'; c.fillRect(-w/2-1,-h/2-1,w+2,h+2); c.fillStyle='#f6ecd2'; c.fillRect(-w/2,-h/2,w,h);
      c.fillStyle='#c9952e'; c.fillRect(-w/2+2,-1,w-4,1);
      c.restore();
      if(CH10_CARD.t0&&!CH10_CARD.read) {   // a gold twinkle
        const g=((performance.now()-CH10_CARD.t0)/1000)%1.1,a=g<.5?Math.sin(g/.5*Math.PI):0,r=T*(.18+.22*a);
        if(a>0) { c.save(); c.globalAlpha=a; c.fillStyle='#fff3c0';
          c.beginPath(); c.moveTo(x,y-r); c.lineTo(x+r*.18,y-r*.18); c.lineTo(x+r,y); c.lineTo(x+r*.18,y+r*.18); c.lineTo(x,y+r); c.lineTo(x-r*.18,y+r*.18); c.lineTo(x-r,y); c.lineTo(x-r*.18,y-r*.18); c.closePath(); c.fill();
          c.restore(); }
      }
    }
    if(STORY.chapter===10&&flag('ch10-boss')&&!flag('ch10-clear')) { const gl=c.createRadialGradient(9.5*T,3*T,2,9.5*T,3*T,T*4); gl.addColorStop(0,'rgba(242,199,90,.25)'); gl.addColorStop(1,'rgba(242,199,90,0)'); c.fillStyle=gl; c.fillRect(5*T,0,9*T,7*T); }
  }
});

// Tips for the chapter 10 story fights and the Last Call.
TUTORIALS.ch10sec={
  setup() { B2.heart=Math.max(B2.heart,30); b2Render(); },
  tips:[
    {id:'weak',who:'*',text:'The Long Line is weak to Kinetic and Sparkle, and shrugs off Chatter. Amy’s Kettlebell Swing and Grace’s Cartwheel are Kinetic.'},
    {id:'slow',who:'*',when:()=>b2LiveParty().some(p=>p.st.slow),text:'Slowed: PEP down, so that person comes round less often. Watch the turn ribbon.'},
    {id:'tombo',who:['tom','amy'],tombo:'amy1',when:u=>b2TomboRows(u).some(r=>r.T.id==='amy1'&&!r.why),text:'▲ ATTACK, TOMBO: I Called It! A hit on every enemy, and the party gets faster.'}]};
TUTORIALS.ch10bag={tips:[
  {id:'shell',who:'*',text:'The Unclaimed has a hard shell: it shrugs off Kinetic. Splash and Cozy get through. Tom’s Starter Splash and Grace’s Welcome Back to My Channel work.'},
  {id:'kind',who:'amy',dir:'up',text:'Terminal things love Amy’s PEP TALK and Rose’s RASPBERRY. A full Warmth bar sends them home happy.'}]};
TUTORIALS.ch10lounge={tips:[
  {id:'hog',who:'*',text:'The Armrest Hog lowers POW and shrugs off Cozy. Chatter and Sparkle get it to scoot over.'},
  {id:'tombo',who:['tom','rose'],tombo:'rose1',when:u=>b2TomboRows(u).some(r=>r.T.id==='rose1'&&!r.why),text:'▲ ATTACK, TOMBO: Double-Decker Airplane. A big hit, and it sees stars and loses its next turn.'}]};
TUTORIALS.lastcall={tips:[
  {id:'call',who:'*',text:'NOW BOARDING: each turn she calls someone (gold BOARDING tag). They must act before her next turn, or the gate closes on them and they lose a turn.'},
  {id:'escort',who:'tom',dir:'right',when:()=>B2.foes.some(f=>f.call&&b2Alive(f.call)&&f.call.id!=='tom'&&f.call.st.boarding&&!f.call.st.guarded),
    text:'Called someone slow? ▶︎ HEAL, DEFEND, then pick them: Tom walks them onto the plane.'},
  {id:'answer',who:'*',dir:'down',care:1,text:'Nobody has answered her since 1989. ▼ Bag, ANSWER THE CALL. Three times and she gives up happy.'},
  {id:'final',who:['tom','grace','rose','amy'],tombo:true,when:u=>B2.foes.some(f=>f.boss&&f.shield)&&b2TomboRows(u).some(r=>!r.why),text:'FINAL BOARDING is coming. Any TOMBO smashes her guard in one go.'},
  {id:'final2',who:'*',when:()=>B2.foes.some(f=>f.boss&&f.shield),text:'FINAL BOARDING on everyone next turn! Break her guard: 2 Kinetic or Sparkle hits, or any Tombo.'}]};

