'use strict';
// engine/b3-ui.js: Battle 3's fight flow: starting and ending a fight, the turn flow, the turn bar, the tools at its right end.
// It asks the rules what happened (b3Next, b3Act, b3FoeTurn), hands the beats to the play layer (engine/b3-play.js) and waits for it to finish.
// It never changes the fight itself. The screen the player picks moves on (the deck, the aim, the tray, the party cards, the input) is
// engine/b3-deck.js; its look is b3-deck.css, scoped to #battle.v3; the words it adds are data/b3-ux-words.js.
// A granted free Skill (Grace's Ultra-Rare Golden Squishy Share; the rules keep it in F.grant): when the move that granted it has played, the
// deck opens for the family member who got it, holding only the Skills they may take, each marked FREE, with no way out, as before.
// Difficulties with `recommend` (Rose Mode): one move glows (b3Recommend); a turn still opens with nothing highlighted (deckfit2).

// ---------- Start and end ----------
// cfg: party (ids), level or levels, formation (a B3_FORMATIONS id) or foes, bg (a backdrop key), seed, lab (true in the
// Battle Lab: EXIT shows), auto (true: the simple player picks every move, for tests), hpPct and mods (tests), onEnd(result),
// loadouts ({id: loadout}: each member's Vibes, Quirks, VP and row, engine/b3-progress.js) or rank (every Vibe at that Rank),
// award(F) (called once on a win; returns the line the win screen adds, for example the Vibe Points earned), solo (Battle Lab SOLO: full Pep each turn, no HP lost, the monster stays up).
// first (the Battle Guide's "See it in a fight": a move or a monster act to open with, see b3FirstSet), keepLoadout (member ids whose loadout Rose Mode leaves as given).
// Story fights add onTurn(unit) (a tip when a family member's turn opens) and beforeEnd(result, go) (called on CONTINUE after a win; the
// story shows its victory card and calls go() to close the fight).
function b3Start(cfg) {
  // deckfit2 (Tom 12-01): a story fight or a Battle Lab fight opens with the battle transition from the screen the player was on, a 2 second pause on the field, then the
  // turn bar, the cards and the list come in. Test fights (auto) and the Battle Guide's preview fights open as before.
  const intro=!cfg.auto&&!!(cfg.lab||cfg.story);
  if(intro) b3EnterFx(!cfg.lab);   // before the battle screen shows, so the picture is of the screen the player came from
  B3.cfg=cfg; B3.over=null; B3.skipNow=false; B3.recC=null; B3.pvC=null; B3.awarded=false; B3.leaving=false; B3.won=''; B3.result=null; B3.actor=null; B3.ui='busy'; B3.sel=0; B3.view=null; B3.log=[]; B3.turnOf=null;
  B3.deck=[]; B3.aimK=null; B3.look=null; B3.lookNo=''; B3.sheet=null; B3.note=''; B3.say=''; B3.last={}; B3.pvNow=null; B3.menu='cmd'; B3.cmdSel=-1; B3.runSel=1;
  const mods=Object.assign({foeHp:b7FoeHp(),taken:b7Taken(),foeSpeed:typeof b7FoeSpeed==='function'?b7FoeSpeed():1},cfg.mods||{});
  // Rose Mode (pictures on) picks the Vibes and Quirks itself: the Sig Vibes and the newest written Quirks, from the same Ranks.
  let loadouts=cfg.loadouts;
  if(!cfg.plain&&typeof b7Diff==='function'&&b7Diff().pictures&&(loadouts||cfg.rank)) {
    const src=loadouts||{}; loadouts={};
    for(const id of cfg.party) if(typeof b3HasKit==='function'&&b3HasKit(id)) loadouts[id]=(cfg.keepLoadout||[]).includes(id)&&src[id]?src[id]:b3RoseLoadout(id,src[id]||b3NewLoadout(id,cfg.rank));   // keepLoadout: the Battle Guide's "See it in a fight" needs this member's Vibe as set
    if(cfg.scrap) b3RosePins(cfg.party.filter(id=>b3HasKit(id)&&!(cfg.keepLoadout||[]).includes(id)),loadouts,cfg.scrap,cfg.gear);   // v12pins (spec 2.7): Rose Mode wears the first Pin in the Scrapbook that nobody else wears
  }
  B3.F=b3NewFight({party:cfg.party,level:cfg.level,levels:cfg.levels,formation:cfg.formation,foes:cfg.foes,seed:cfg.seed,hpPct:cfg.hpPct,hpShare:cfg.hpShare,gear:cfg.gear,rows:cfg.rows,setup:cfg.setup,reserve:cfg.reserve,
    loadouts,rank:cfg.rank,plain:cfg.plain,mods,ruckus:cfg.ruckus,solo:cfg.solo,bonds:cfg.bonds,bondRank:cfg.bondRank});   // v12bonds: the pairs' Bond ranks
  b3FirstSet();
  b3PlayReset(); b3ViewSync(); b3LayoutFoes();
  B3.view.bar=b3BarSnap(B3.F,null,0);
  clearBattleQueue(); clearInput();
  Object.assign(battle,{active:true,v2:false,v3:true,state:'busy',time:0,enemy:null,monster:null});
  B3.active=true;
  b3ShowUI(true); const app=$('b3-app'); if(app) { app.classList.remove('intro-in'); app.classList.toggle('intro',intro); } b3Render();
  b3Sfx('intro');
  const fs=B3.F.foes,same=fs.every(f=>f.id===fs[0].id);
  b3Say(fs.length===1?fs[0].name+' shows up!':same?['','','Two','Three','Four','Five'][fs.length]+' '+fs[0].D.name+'s show up!':'Monsters show up!');
  // Enemy and battle sheets load on demand (engine/painted.js). Hold the opening on the backdrop until this fight's sheets are in, 5 seconds at most.
  B3.artWait=false;
  if(typeof paintedFightReady==='function') { paintedTick(); B3.artWait=!paintedFightReady(); }
  const t0=performance.now(),go=()=>{ if(!B3.active) return; if(B3.artWait&&!paintedFightReady()&&performance.now()-t0<5000) { b3After(.1,go); return; } B3.artWait=false;
    if(intro) b3After((B3_ENTER.fx+B3_ENTER.hold)*b7Speed(),()=>{ b3IntroIn(); b3Flow(); }); else b3After(1.1,b3Flow); };
  go();
}
// ---------- The way into a fight (deckfit2) ----------
// Tom (12-01 16:52): "when a battle begins we need a transition similar to final fantasy pixel remaster that takes the user from the overworld or whatever screen they are
// coming from into the battle. when the battle begins, before the turn order starts and before the action menu is displayed, there should be a 2 second pause followed by a
// quick sleek animation of the action menu coming into display. this should apply to battles in game as well as the battle lab".
// fx: how long the transition covers the screen (seconds; its look is #bt-enter in b3-book.css); hold: the pause on the field after it, before the turn bar and list come in.
const B3_ENTER={fx:.85,hold:2};
// The transition: a picture of the screen the player was on (the map, for a story fight) flashes twice, then spins into a blur while it zooms and whites out, and the
// battle shows through as it fades. A Battle Lab fight starts from the dark, since its list is a page, not the game's picture.
function b3EnterFx(fromMap) {
  const st=$('stage')||document.body; let o=$('bt-enter');
  if(!o) { o=document.createElement('div'); o.id='bt-enter'; o.setAttribute('aria-hidden','true'); o.innerHTML='<canvas></canvas><i></i>'; st.appendChild(o); }
  const cv=o.querySelector('canvas'),W=Math.max(1,st.offsetWidth||innerWidth),H=Math.max(1,st.offsetHeight||innerHeight); cv.width=W; cv.height=H;
  const c=cv.getContext('2d'); c.fillStyle='#0b0d16'; c.fillRect(0,0,W,H);
  const w=$('world'),B=$('battle');
  if(fromMap&&w&&w.width&&w.offsetWidth&&(!B||B.hidden)) { try {
    if(document.documentElement.classList.contains('rotated')) c.drawImage(w,0,0,W,H);
    else { const s=st.getBoundingClientRect(),r=w.getBoundingClientRect(); c.drawImage(w,r.left-s.left,r.top-s.top,r.width,r.height); }
  } catch(e) {} }
  o.classList.remove('go'); o.hidden=false; void o.offsetWidth; o.classList.add('go');
  clearTimeout(o._t); o._t=setTimeout(()=>{ o.hidden=true; o.classList.remove('go'); },B3_ENTER.fx*1000+80);
}
// After the pause: the turn bar, the tools, the party cards and the Combo bar slide in, and the list's first showing slides in with them (b3RenderList reads B3.enterList).
function b3IntroIn() {
  const app=$('b3-app'); if(!app||!app.classList.contains('intro')) return;
  app.classList.remove('intro'); app.classList.add('intro-in'); B3.enterList=true;
  setTimeout(()=>{ app.classList.remove('intro-in'); },700);
}
function b3ShowUI(on) {
  const B=$('battle'); if(!on) { const app=$('b3-app'); if(app) app.classList.remove('intro','intro-in'); B3.enterList=false; }
  B.classList.toggle('v3',on); B.classList.remove('v2');   // v3 marks Battle 3's own screen (b3-deck.css); battle 2 keeps v2
  $('b3-bar').hidden=!on;
  if(on) B.hidden=false;
  b3StoryOn(on);   // the storybook frame (engine/b3-book.js): the canvas fills the screen, the turn bar and tools are laid over it
  b3SyncTools();
}
function b3End(result) {
  if(typeof b3RepickClose==='function') b3RepickClose();
  if(B3.F&&B3.cfg&&B3.cfg.onRuckus) B3.cfg.onRuckus(B3.F.ruckus);   // the gauge goes on to the next fight
  B3.active=false; B3.result=result; B3.ui='busy'; B3.noPanel=false; B3.actor=null; B3.deck=[]; B3P.q.length=0;
  Object.assign(battle,{active:false,v3:false,state:'idle'});
  b3ShowUI(false);
  $('battle').hidden=true;
  if(typeof stopSpeech==='function') stopSpeech();
  if(typeof canvas!=='undefined'&&canvas.focus) canvas.focus();
  const cb=B3.cfg&&B3.cfg.onEnd; if(cb) cb(result);
}

// ---------- "See it in a fight" (cfg.first, set by engine/b3-lab.js from index.html?go=new&i=<fight>&move=<skill id> or &act=<monster id>:<act id>) ----------
// {kind:'move', owner, move}: that family member uses that Skill on their first turn (their Pep is raised to its cost if it is short).
// {kind:'act', foe, act}: the first monster with that id uses that act on its first turn, or the wind-up that leads to it (a follow-up that
// hits whoever the wind-up Marked cannot start by itself). Either way it only starts the fight: the rules, the numbers and every animation are the fight's own.
// The one who opens stands first on the turn bar (wait 0), so the fight begins with the move and nobody has to take other turns first.
function b3FirstSet() {
  const f=B3.cfg.first; if(!f) return;
  if(f.kind==='move') { const u=B3.F.party.find(x=>x.id===f.owner); if(u) u.wait=0; else B3.cfg.first=null;
    const S=B3_SKILLS[f.move]; if(u&&S&&S.target==='ko_ally') { const m=B3.F.party.find(x=>x!==u&&!x.ko); if(m) { m.ko=true; m.hp=0; } }   // pickmeup1: a revive opens on a fallen ally, as the Battle Guide's stub fight does (bnSetup)
    return; }
  const e=B3.F.foes.find(x=>x.id===f.foe),A=e&&e.D.acts.find(a=>a.id===f.act);
  B3.cfg.first=null;
  if(!A||A.hits==='attacker') return;   // a counter act answers a hit: it cannot open a fight
  const w=e.D.acts.find(a=>a.then===A.id);
  e.force=w?w.id:A.id; e.wait=0;
}
function b3FirstTurn(u) {
  const f=B3.cfg.first; if(!f||f.kind!=='move'||u.id!==f.owner) return false;
  // lpspolish1 (Tom 12-11: Deedee ran in wearing her default outfit): a preview's first move waits (up to 20 s) until the mover's idle and run videos of her main Vibe are loaded, so the Vibe's outfit shows from the first picture to the last
  { const ids=['idle','run'].map(k=>b3cOf(u.id,k)).filter(Boolean); if(ids.some(id=>!bclipReady(id))&&(B3.cfg.firstWait=(B3.cfg.firstWait||0)+1)<=80) { setTimeout(()=>{ if(B3.active&&B3.cfg.first) b3Flow(); },250); return true; } }
  B3.cfg.first=null;
  const F=B3.F,S=B3_SKILLS[f.move]; if(!S||!(u.basic===S.id||u.skills.includes(S.id)||(S.common&&!S.vibe))) return false;   // pickmeup1: a shared move is on every family member's list
  const O=b3Options(F,u,S).find(o=>!o.no); if(!O) return false;
  const c=b3Cost(F,u,S,O); if(u.pep<c) u.pep=Math.min(B3_RULES.pep.max,c);
  if(!b3CanUse(F,u,S).ok) return false;
  b3Say(u.name+' opens with '+S.name+'.');
  return b3Commit(S.id,O.key);
}

// polishloop1: the Solo REEL (engine/b3-lab.js, cfg.reel: the Vibe's move ids in order). On each of the fighter's turns the next move of the list is played, like b3FirstTurn;
// a move that cannot be used this turn leaves the turn to the player and the list goes on at the next one. When the list is empty the fight is the player's.
function b3ReelTurn(u) {
  const L=B3.cfg.reel; if(!L||!L.length) { B3.cfg.reel=null; return false; } if(u.standIn) return false;
  // reellink1: a standard kit's reel opens with the Vibe's standard states (engine/b3-lab.js b3StdShow), then plays its moves
  if(B3.cfg.reelStd&&typeof b3StdShow==='function') { B3.cfg.reelStd=false; b3StdShow(u,()=>{ if(!(B3.cfg.reel&&b3ReelTurn(u))) b3OpenDeck(); }); return true; }
  const F=B3.F,S=B3_SKILLS[L.shift()]; if(!L.length) B3.cfg.reel=null;
  if(!S||!(u.basic===S.id||u.skills.includes(S.id))) return false;
  const O=b3Options(F,u,S).find(o=>!o.no); if(!O) return false;
  const c=b3Cost(F,u,S,O); if(u.pep<c) u.pep=Math.min(B3_RULES.pep.max,c);
  if(!b3CanUse(F,u,S).ok) return false;
  b3Say(u.name+' plays '+S.name+'.');
  return b3Commit(S.id,O.key);
}

// ---------- The turn flow ----------
const b3Over=()=>!!B3.F.over;
function b3Flow() {
  if(!B3.active) return;
  if(B3.skipNow) { b3DoSkip(); return; }
  if(B3.F.repick&&!B3.F.over&&typeof b3RepickStart==='function'&&b3RepickStart()) return;   // chapter 20: a phase ended, the player picks the four again (engine/b3-repick.js)
  const N=b3Next(B3.F);
  b3Play(N.beats,()=>{
    if(!B3.active) return;
    if(b3Over()||!N.unit) { b3Finish(); return; }
    const u=N.unit;
    if(u.side==='foe') { b3Play(b3FoeTurn(B3.F,u),()=>{ if(!B3.active) return; if(b3Over()) b3Finish(); else b3Flow(); }); return; }
    B3.actor=u;
    if(B3.cfg.solo) b3SoloTurn();   // Battle Lab SOLO (engine/b3-lab.js): every move ready at every turn
    if(B3.cfg.first&&b3FirstTurn(u)) return;   // the Battle Guide's "See it in a fight": this member opens with the move asked for, then the fight is the player's
    if(B3.cfg.reel&&b3ReelTurn(u)) return;   // polishloop1: the Solo reel plays the Vibe's moves in order
    if(!B3.cfg.reel&&B3.cfg.reelMore&&!u.standIn&&typeof b3LabReelNext==='function') { B3.cfg.reelMore=false; if(b3LabReelNext()) return; }   // reellink1: a reel of several Vibes or groups goes on in the next fight
    if(B3.cfg.auto) { const rk=B3.cfg.autoRuckus?b3AutoRuckus(B3.F,u):null; if(rk) { b3Commit('ruckus:'+rk.kind,rk.target); return; } const p=b3Auto(B3.F,u); b3Commit(p.skill,p.target); return; }
    b3OpenDeck();
    if(B3.cfg.onTurn) B3.cfg.onTurn(u);   // story fights: the tip for this turn (engine/b3-story.js)
  });
}
// The family member a granted action is waiting for, or null.
const b3Granted=()=>B3.F&&B3.F.grant?b3Unit(B3.F,B3.F.grant.key):null;
// A move has finished playing. If it granted someone a free Skill, they pick it now; otherwise the clock moves on.
// rosepace1 (Tom 2026-12-02): in the Battle Lab only, a small pill beside the speed button says how long the last move took, from the confirming press to the moment Rose is back
// and the next turn can start, on the battle clock (so it reads the same at 2x). A Capstone shows its banner and its stage animation apart: "1.0s + 10.0s".
function b3ClockShow() {
  const c=B3.clk; B3.clk=null; if(!c||!B3.cfg||!B3.cfg.lab) return;
  const T=$('b3-tools'); if(!T) return; let el=$('b3-clock'); if(!el) { el=document.createElement('span'); el.id='b3-clock'; el.title='Length of the last move'; T.appendChild(el); }
  const tot=B3P.t-c.t0,bn=typeof B3G!=='undefined'&&B3G.banner?B3G.banner.dur:0,f=x=>(Math.round(x*10)/10).toFixed(1)+'s';
  el.textContent=bn?f(bn)+' + '+f(tot-bn):f(tot); el.dataset.total=tot.toFixed(3); el.dataset.banner=bn.toFixed(3); el.hidden=false;
}
function b3AfterAct() {
  if(!B3.active) return;
  b3ClockShow();
  B3.actor=null;
  if(b3Over()) { b3Finish(); return; }
  const g=b3Granted();
  if(g) {
    B3.actor=g;
    if(B3.cfg.auto) { const p=b3Auto(B3.F,g); if(p&&b3Commit(p.skill,p.target)) return; B3.F.grant=null; B3.actor=null; }
    else { b3Sfx('select'); b3OpenDeck(); return; }
  }
  b3Flow();
}
// The player's pick goes to the rules; the whole result comes back as beats and is played.
function b3Commit(skillId,optKey) {
  const u=B3.actor,r=/^ruckus:/.test(skillId)?b3Ruckus(B3.F,u,skillId.slice(7),optKey):b3Act(B3.F,u,skillId,optKey);
  if(!r.ok) { b3Nope(r.why); return false; }
  if(/^item:/.test(skillId)&&!B3.cfg.auto) b3BagTake(skillId.slice(5));   // battlecmd1: a bag item is used up (the Lab's own bag in a Battle Lab fight)
  B3.ui='busy'; battle.state='busy'; B3.over=null; B3.look=null; B3.sheet=null; B3.note='';
  B3.clk={t0:B3P.t}; if(typeof B3G!=='undefined') B3G.banner=null;   // rosepace1: the Battle Lab clock starts at the confirming press
  b3Render();
  b3Play(r.beats,b3AfterAct);
  return true;
}
function b3Finish() {
  b3ViewSync(); B3.actor=null;
  const win=B3.F.over==='win';
  // A win may pay something (Vibe Points in the Battle Lab): the line it returns is said on the win screen.
  if(win) { if(B3.cfg.award&&!B3.awarded) { B3.awarded=true; B3.won=B3.cfg.award(B3.F)||''; }
    B3P.cheer=true; B3P.cheerAt=null; for(const m of B3.F.party) b3cWant(b3cOf(m.id,'victory'),9000); b3Sfx('win'); b3Word('YOU WIN!','#ffe27a'); b3Say('The family wins! '+(B3.won?B3.won:'')); }
  else if(B3.F.over!=='lose') { b3Sfx('thud'); b3Word(B3.F.endWord||'THE END','#aee6ff'); b3Say(B3.F.endLine||'The fight ends here.'); }   // a scripted end (engine/b3-script.js): flee, shell
  else { b3Sfx('lose'); b3Word('KNOCKED OUT','#ff9a8a'); b3Say('Everyone is knocked out.'); }
  // A story win goes straight to its victory card, which already shows the XP and the Vibe Points, so the "You win!" panel is skipped there (nowin1, Tom 12-01).
  // A Battle Lab win has no victory card after it, so it keeps the panel: that panel is the only place its Vibe Points line shows.
  // B3.ui stays 'done' (the tests and the Battle Lab read it as "the fight is over"); only the panel is held back.
  const story=win&&!!B3.cfg.beforeEnd&&!B3.leaving;
  B3.ui='done'; battle.state='command'; B3.noPanel=story; b3Render();
  if(story) { B3.leaving=true; b3WinWait(()=>B3.cfg.beforeEnd(B3.F.over,()=>{ B3.leaving=false; b3End(B3.F.over); })); }
}
// victorywait1 (Tom 12-05 22:07: "the victory modal should only be displayed once the characters have finished their victory animations"): the card opens when the longest victory video of
// a standing member has played once (b3cOnce holds its last picture). A video that is not loaded yet is waited for up to 5 s; with no victory video at all the hop plays for 1.2 s.
// levelup2 (Tom 12-06 01:18: "the victory modal can be displayed as soon as the character victory animations are over even if the victory music didnt finish yet"): the card does NOT wait for the victory
// jingle (levelup1 did). It keeps playing under the card; the level-up sequence (b7ShowCard, engine/feel.js) is what waits for it to end before the first person's turn.
function b3WinWait(go) {
  const t0=performance.now(); let fired=false;
  const fire=()=>{ if(!fired) { fired=true; go(); } };
  const tick=()=>{
    if(fired) return; if(!B3.active||!B3.F||B3.F.over!=='win') { fire(); return; }
    let need=0,pending=false;
    for(const m of B3.F.party) { if(m.ko||(B3.view.u[m.key]||{}).ko) continue; const id=typeof b3cOf==='function'?b3cOf(m.id,'victory'):null; if(!id) continue;
      const C=b3cGet(m.id,'victory',9000); if(!C) { pending=true; continue; } need=Math.max(need,C.dur/1000); }
    const el=performance.now()-t0,started=B3P.cheerAt!=null;
    const videoDone=(started&&B3P.t-B3P.cheerAt>=need+.15&&!pending)||el>(pending?5000:8000)||(!started&&!pending&&el>1200);
    if(videoDone) fire(); else setTimeout(tick,80);
  };
  tick();
}

// ---------- The deck opens: the player picks (engine/b3-deck.js) ----------
function b3OpenDeck() {
  // deckfit2 (Tom 12-01): "by default when its a characters turn, no ability should be selected. all abilities should be in the unselected state."
  // battlecmd1 (Tom 12-02): the turn opens on the command ribbons (Moves, Combo, Items, Guard, Escape); a free Skill opens straight on its list.
  B3.menu=b3Granted()===B3.actor?'moves':'cmd'; B3.cmdSel=-1; B3.runSel=1;
  b3FxClear(); coClear(); BL.tab='main'; B3.ui='deck'; battle.state='command'; B3.over=null; B3.deck=b3DeckBuild(); B3.sel=-1;   // (BL.tab: a turn opens on the MAIN frame of the move list, or on the MINOR frame when the recommended move is one of its rows, so the Try this row is on screen)
  { const rc=B3.deck.find(e=>e.rec&&(!e.menu||e.menu==='moves')); if(rc&&blHasMinor(B3.actor)&&blTabOf(rc)==='minor') BL.tab='minor'; }
  B3.look=null; B3.lookNo=''; B3.sheet=null; B3.note='';
  b3AimDefault(null);
  if(b3Granted()===B3.actor&&B3.F.grant.by) { const t=bxW(B3_FORECAST.freeFrom,{who:b3Name(B3.F.grant.by)}); B3.note=t; const el=$('b3-msg'); if(el) el.textContent=t; }   // a free Skill says whose it is
  b3Render();
}

// ---------- The turn bar: the next 8 turns, a divider where a round ends, a ghost where the actor will land ----------
function b3RenderBar(moved) {
  const box=$('b3-turns'); if(!box||!B3.F) return;
  let list;
  // A free Skill does not move anyone: the bar is the plain forecast, with the family member who is picking shown first.
  if(B3.active&&battle.state==='command'&&B3.actor&&B3.ui!=='done'&&b3Granted()===B3.actor) list=[{k:B3.actor.key,now:true,div:0,ghost:false},...b3Forecast(B3.F,8,{}).map(e=>({k:e.u.key,now:false,div:e.div,ghost:false}))];
  let pvTrail=false;   // turnbar1: the chevron trail shows only while a move is highlighted (Tom's kit: "Shown only while a move is highlighted")
  if(list) {}
  else if(B3.active&&battle.state==='command'&&B3.actor&&B3.ui!=='done'&&B3.pvNow&&B3.pvNow.P&&B3.pvNow.P.bar.length) { pvTrail=true;
    // What the highlighted move would really do to the bar: the actor now, then the bar as it stands after the move (the actor's next turn is the ghost).
    let g=false; list=[{k:B3.actor.key,now:true,div:0,ghost:false},...B3.pvNow.P.bar.map(e=>{ const gh=!g&&e.k===B3.actor.key; if(gh) g=true; return {k:e.k,now:false,div:e.div,ghost:gh}; })];
  }
  else if(B3.active&&battle.state==='command'&&B3.actor&&B3.ui!=='done') list=b3Forecast(B3.F,9,{actor:B3.actor,recovery:b3PreviewRecovery(),ghost:true}).map(e=>({k:e.u.key,now:e.now,div:e.div,ghost:e.ghost}));
  else list=B3.view.bar||[];
  // The pieces, as the storybook comp draws them (b3story-plan R16): faces, and a Round ribbon where a new round starts.
  let toks=[]; list.forEach(e=>{ if(e.div) toks.push({r:e.div}); toks.push(e); });
  const g=B3SB.g,wide=g&&g.mode==='wide',max=wide?7:(g&&g.mode==='short'?6:5),gi=toks.findIndex(x=>x.ghost),ri=toks.findIndex(x=>x.r);   // the mock's own counts (b3port5)
  const all=toks.slice();
  if(wide&&gi>0) {   // the comp: four faces, the Round ribbon only when the landing face lies past it (the highlighted move lands in the next round), the dashed arrow, the landing face
    const out=[]; let n=0,rib=null;
    for(let j=0;j<gi;j++) { const x=toks[j]; if(x.r) { if(n<4) out.push(x); else rib=rib||x; continue; } if(n<4) { out.push(x); n++; } }
    if(rib&&!out.some(x=>x.r)) out.push(rib); out.push(toks[gi]); toks=out;
  } else {
    let n=0,cut=toks.length; for(let j=0;j<toks.length;j++) { if(!toks[j].r) n++; if(n===max) { cut=j+1; break; } }
    if(gi>=cut) toks=toks.slice(0,cut-1).concat([toks[gi]]); else if(gi>ri) toks=toks.slice(0,gi+1); else toks=toks.slice(0,cut);   // short and upright screens (the mock's renderTurns): the bar ends at the landing face when it lies past the ribbon
  }
  // a monster's wind-up or Break badge stays on the bar on every screen (the player must see what is coming): its first face is kept even past the cut
  const badged=x=>!x.r&&!x.now&&!x.ghost&&B3.F&&b3Unit(B3.F,x.k).side==='foe'&&(B3.view.charge[x.k]||((B3.view.u[x.k]||{}).st||[]).includes('flustered'));
  if(g&&!wide) { const hb=toks.slice(1).findIndex(badged); if(hb<0) { const bx=all.find(badged); if(bx&&!toks.includes(bx)) toks.push(bx); } }
  while(toks.length&&toks[toks.length-1].r) toks.pop();
  // Remember where each face was, so a face that changes place slides there (a push visibly moves the monster back).
  const was={}; box.querySelectorAll('.bt-tk[data-k]').forEach(el=>{ was[el.dataset.k]=[el.offsetLeft,el.offsetTop]; });
  const paint=()=>{ const seen={};
  box.innerHTML=toks.map(e=>{   // turnbar2 (Tom 12-05 17:52): no scroll behind the faces, the orbs float
    if(e.r) return '<i class="rnd b3-div" title="'+B3_FORECAST.round+' '+e.r+' starts here"><span>'+B3_FORECAST.round+'</span><b>'+e.r+'</b></i>';   // turnbar1: Tom's navy Round chip
    const u=b3Unit(B3.F,e.k),n=seen[e.k]=(seen[e.k]||0)+1,key=e.k+'#'+n,foe=u.side==='foe';
    const flus=foe&&n===1&&((B3.view.u[e.k]||{}).st||[]).includes('flustered');
    const pm=n===1&&B3.pvNow&&B3.pvNow.P&&battle.state==='command'?B3.pvNow.moved[e.k]:null;
    const now=!!e.now;
    const cls='tf bt-tk '+(foe?'foe':'pty')+(now?' now':'')+(e.ghost?' ghost':'')+(moved===e.k&&n===1?' b3-moved':'')+(pm?' b3-pvm':'')+(flus?' b3-flus':'');
    const img=foe?btThumb(u.D&&u.D.art||u.id):btPortrait(u.id);
    const badge=pm?'<i class="bt-int b3-pvb" title="'+(pm.kind==='push'?'Pushed back ':'Pulled forward ')+pm.n+' ticks">'+(pm.kind==='push'?'▶':'◀')+'</i>':flus?'<i class="bt-int b3-brk" title="Flustered">BREAK</i>':foe&&n===1&&B3.view.charge[e.k]?'<i class="bt-int all" title="Winding up '+btEsc(B3.view.charge[e.k])+'">!</i>':'';
    return (e.ghost&&pvTrail?'<i class="chv"></i>':'')+
      '<div class="'+cls+'" data-k="'+key+'" title="'+btEsc(u.name)+'">'+(img?'<img alt="" src="'+img+'">':'<span>'+btEsc(u.name.charAt(0))+'</span>')+(u.letter?'<b>'+u.letter+'</b>':'')+badge+'</div>';
  }).join('');
  if(g) Object.assign(box.style,{left:g.turns.x+'px',top:g.turns.y+'px',height:g.turns.h+'px',width:wide?g.turns.w+'px':'auto',maxWidth:g.turns.w+'px'}); };
  paint();
  b3FillChevrons(box);
  // short and upright screens: the tools hang at the right end, so the bar has only the room up to them; a face that does not fit is left off (the landing face and the one who is up stay)
  if(g&&!wide) for(let guard=0;guard<12&&box.scrollWidth>Math.min(box.clientWidth,g.turns.w)+1&&box.scrollWidth>g.turns.w&&toks.length>2;guard++) { const gx=toks.findIndex(x=>x.ghost); let drop=-1; for(let j=toks.length-1;j>0;j--) { if(!toks[j].ghost&&!toks[j].r&&!badged(toks[j])) { drop=j; break; } } if(drop<=0) break; toks.splice(drop,1); while(toks.length&&toks[toks.length-1].r) toks.pop(); paint(); b3FillChevrons(box); }
  box.querySelectorAll('.bt-tk[data-k]').forEach(el=>{
    const p=was[el.dataset.k]; if(!p) return;
    const dx=p[0]-el.offsetLeft,dy=p[1]-el.offsetTop; if(Math.abs(dx)<1&&Math.abs(dy)<1) return;
    el.style.transition='none'; el.style.transform='translate('+dx+'px,'+dy+'px)';
    void el.offsetWidth;
    el.style.transition='transform .45s cubic-bezier(.2,.8,.2,1)'; el.style.transform='';
  });
}

function b3Render() {
  if(!B3.F||!B3.view) return;
  b3StoryPlace(); b3DeckRefresh(); b3PvCompute(); b3RenderBar(); b3RenderCards(); b3RenderCombo(); b3RenderPlates(); b3RenderMarks(); bcAppClasses(); b3RenderList(); b3RenderRun(); b3RenderEnd(); b3RenderSheet(); b3RenderFx(); b3SyncTools();
}

// WIN NOW (admin option, OPTIONS page, B7.skipBtn): every foe goes down at the next safe moment (between actions) and the fight ends on the
// normal win screen, so rewards are paid as usual. Real fights only, never the Battle Lab.
function b3SkipFight() {
  if(!B7.skipBtn||!B3.active||(B3.cfg&&B3.cfg.lab)||B3.F.over||B3.ui==='done') return;
  B3.skipNow=true;
  if(battle.state==='command') b3DoSkip();
}
function b3DoSkip() {
  B3.skipNow=false; const F=B3.F; if(!B3.active||F.over) return;
  for(const f of F.foes) if(!f.ko) f.hp=0;
  const c={beats:[],g:'end',actor:null,ledger:{}};
  b3KoCheck(F,c); b3CheckOver(F); b3OverBeats(F,c.beats,'end');
  B3.actor=null; B3.ui='busy'; battle.state='busy'; b3Render();
  b3Play(c.beats,()=>{ if(B3.active) b3Finish(); });
}

// turnbar1 (Tom 12-05 17:14): the move-preview trail is Tom's gold chevron, repeated to fill the gap before the landing face (step 14.4 px, the kit's 18 at .8),
// fading in left to right (opacity .4 to 1, the kit's suggestion).
function b3FillChevrons(box) {
  const c=box&&box.querySelector('.chv'); if(!c) return;
  const n=Math.max(1,Math.floor((c.clientWidth+4.8)/14.4)); let h='';
  for(let i=0;i<n;i++) h+='<img src="art/ui/turnbar/chevron.webp?v=turnbar1" alt="" style="opacity:'+(n>1?(.4+.6*i/(n-1)).toFixed(2):1)+'">';
  c.innerHTML=h;
}
// ---------- Exit (Battle Lab), Win now and speed, at the right end of the turn bar (words in index.html match B3_FORECAST) ----------
function b3SyncTools() {
  const T=$('b3-tools'); if(!T) return;
  T.hidden=!B3.active; if(!B3.active) return;
  $('b3-exit').hidden=!(B3.cfg&&B3.cfg.lab);
  $('b3-skip').hidden=!(B7.skipBtn&&B3.cfg&&!B3.cfg.lab);   // WIN NOW: real fights only
  const s=$('b3-speed'); s.querySelector('b').textContent=B7.speed+'x'; s.classList.toggle('on',B7.speed===2);
  const ck=$('b3-clock'); if(ck&&!(B3.cfg&&B3.cfg.lab)) ck.hidden=true;   // rosepace1
}
function b3Speed() { b7ToggleSpeed(); b3SyncTools(); b3Say('Battle speed '+B7.speed+'x.'); }
function b3Exit() { if(!B3.active) return; b3Sfx('select'); b3End('run'); }
