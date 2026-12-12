'use strict';
// engine/b3-play.js — Battle 3 play layer: turns beats into what the player sees (architecture section 2.7).
// The rules (engine/b3-core.js and the other rules files) have already worked out the whole result of an action when this
// file gets its beats. Nothing here changes the fight. It moves bodies, shows numbers, and keeps a VIEW of the fight
// (HP, Pep, statuses, the turn bar) that follows the beats as they are revealed, so nothing shows early.
//
// Drawing: Battle 3 has its own draw function (b3Draw) for the party and the enemies. It reuses the shared stage: the battle
// canvas and its 576 x 324 coordinates, the painted backdrops (bgImage), drawSprite and the painted sheets, the party's battle
// frames (BATTLE_SPRITES), the monsters' art (MONSTERS), the painted meter (btMeter) and the pixel font (label).
// engine/battle.js calls b3Update and engine/battle-draw.js calls b3Draw while battle.v3 is set.
//
// Reactions (a ward's answer) play after the move that set them off, one at a time; what a turn's end writes comes last.
// Composure: an Elite or a Boss has its pips on its plate (engine/b3-book.js b3RenderPlates). A Break shows BREAK!, the monster slumps with stars over its
// head and its face on the turn bar tips over; a Marked family member wears a red arrow and a MARKED chip on their card.
//
// Two animation kinds per move: the default is built here from the move's shape (its spec's body.motion) with frames every character already has.
// A video clip (engine/b3-clips.js) plays the move from the clip its spec names (body.clip, engine/b3-spec.js msAnimOf) and lands its hit on the clip's impact frame.
// Every kind ends by calling reveal(), which shows the next hit's beats.

const B3={active:false,F:null,cfg:null,view:null,ui:'busy',sel:0,opts:[],pending:null,actor:null,result:null,artWait:false,log:[]};
const B3P={t:0,q:[],body:{},foe:{},fa:{},fx:[],at:{},cheer:false,cheerAt:null,cheerKey:null,lv:null};   // at: where each family member was last drawn (vfxfight1: library effects land there)
// How an enemy stands that is not in its art: flyers hover this many pixels off the ground.
const B3_BOSS_SIZE=2.5;   // every boss is drawn 2.5 times the usual fit (Tom 2026-11-21, report r-20261121-180138-yorh: "all bosses should be HUGE, at least 2.5x larger")
const B3_FOE_LOOK={skeeter:{hover:14},bigone:{size:2.5}};   // size: drawn this many times larger than the usual fit (Tom 2026-11-21: the Big One 2.5x)
// stage 22 chapter 14: a returning Part 1 monster (data/b3-foes-ch14.js, id with `_r`) is drawn with its Part 1 painting (`art`), so it takes that painting's look too, and `size` on its row (1.25: 25% larger) is its own.
const b3Look=f=>B3_FOE_LOOK[f.id]||B3_FOE_LOOK[f.D&&f.D.art]||{};
// How long the default move animations take, as a multiple of the first build's pace. Tom, 2026-11-18: they were about 2x too fast.
// One number: 1 is the old quick pace, 2 is twice as long. The battle speed button (1x / 2x) still halves it for the player.
const B3_TEMPO=2;
// Body states (architecture 2.7): which painted frame shows each state when no clip does. A state's clip is in its spec (body:<owner>:<state>, engine/b3-spec.js msStateClip).
// A small arrow (the stage's pointer marks, engine/b3-stage.js).
function b3Arrow(x,y,c) { rect(x-7,y-1,14,3,'#0b0d12'); rect(x-6,y,12,2,c); rect(x-4,y+2,8,2,c); rect(x-2,y+4,4,2,c); rect(x-1,y+6,2,1,c); }
const B3_BODY={idle:'idle',hit:'hurtPose',low:'kneel',windup:'windup',dash:'leap',strike:'act',cast:'castPose',give:'point',victory:'celeb'};

// ---------- Timing: everything runs on the battle clock, so 2x speed and the REPORT freeze both work ----------
function b3After(sec,fn) { B3P.q.push({at:B3P.t+sec,fn}); }
function b3Update(dt) {
  B3P.t+=typeof b3xDt==='function'?b3xDt(dt):dt;   // polishloop1: a move's beat (everything holds) or slow motion runs the battle clock slower for a moment (engine/b3-stage.js, the polish kit)
  for(let guard=0;guard<200;guard++) {
    let k=-1; for(let i=0;i<B3P.q.length;i++) if(B3P.q[i].at<=B3P.t&&(k<0||B3P.q[i].at<B3P.q[k].at)) k=i;
    if(k<0) break;
    const s=B3P.q.splice(k,1)[0];
    try { s.fn(); } catch(err) { gameFault('battle step',err); }
  }
  B3P.fx=B3P.fx.filter(f=>B3P.t-f.t0<f.dur);
}
function b3PlayReset() { Object.assign(B3P,{t:0,q:[],body:{},foe:{},fa:{},fx:[],at:{},cheer:false,cheerAt:null,cheerKey:null,lv:null}); if(typeof coClear==='function') coClear(); if(typeof B3C!=='undefined') B3C.gs={}; if(typeof b3gReset==='function') b3gReset(); if(typeof b3vReset==='function') b3vReset(); }   // wanch1: guard clip state starts fresh with the fight's clock

// ---------- The view: what the screen shows right now ----------
function b3ViewSync() {
  const F=B3.F,V=B3.view||(B3.view={u:{},bar:[],charge:{},mark:{},aim:{},haz:[]});
  V.aim=V.aim||{};
  for(const u of F.units) V.u[u.key]=Object.assign(V.u[u.key]||{},{hp:u.hp,maxHp:u.maxHp,pep:u.pep,st:Object.keys(u.st),ko:u.ko,sh:b3ShieldTotal(u),pips:u.pips,maxPips:u.maxPips,ctr:b3CounterShown(u)});
  V.haz=F.hazards.map(h=>({id:h.id,side:h.side,uses:h.uses}));
  V.ruckus=F.ruckus;   // the Super Tag Team gauge (0 to 100)
  // The aim Cartridge Blow showed (a monster's `intent`): kept while it holds, gone when the monster's turn spends it.
  for(const f of F.foes) { if(f.intent&&f.intent.aim) V.aim[f.key]=f.intent.aim; else delete V.aim[f.key]; }
  for(const f of F.foes) { if(f.charge) V.charge[f.key]=f.charge.name; else delete V.charge[f.key]; if(f.mark) V.mark[f.key]=f.mark; else delete V.mark[f.key]; }
}
// The Portable Counter a portrait shows as a number (spec 2.8): the first one this unit is building, 0 when it has none.
function b3CounterShown(u) { return u.badge?u.counters[u.badge]||0:0; }   // v12ledger: the Main Vibe's counter only (u.badge, engine/b3-core.js)
// Is this family member Marked by a monster right now (in the view)?
const b3ViewMarked=key=>Object.keys(B3.view.mark).some(f=>B3.view.mark[f]===key);
// Is a monster about to aim its next attack here, as Cartridge Blow showed (in the view)?
const b3ViewAimed=key=>Object.keys(B3.view.aim||{}).some(f=>B3.view.aim[f]===key);
// The 3 icons for a unit in the view (spec 2.8): its Prime, its strongest debuff, its strongest buff.
function b3ViewIcons(key) {
  const ids=(B3.view.u[key]||{}).st||[],pick=kinds=>ids.filter(id=>B3_STATUS[id]&&kinds.includes(B3_STATUS[id].kind)).sort((a,b)=>B3_STATUS[b].weight-B3_STATUS[a].weight)[0];
  return [pick(['prime']),pick(['debuff','mark']),pick(['buff','stance'])].filter(Boolean);
}

// ---------- Where everyone stands (576 x 324) ----------
// Someone in the Back row stands a little further from the monsters.
// icfinisher1: a mover who has stepped out of the line (engine/b3-sundae.js, step `stepout`) stands that far toward the monsters; the spotlight, her hand points and her idle video follow.
function b3PartyHome(u) { const h=b3PartyHome0(u),dx=typeof b3sdStepDx==='function'?b3sdStepDx(u.key):0,dy=typeof b3sdStepDy==='function'?b3sdStepDy(u.key):0; return dx||dy?Object.assign({},h,{cx:h.cx+dx,base:h.base+dy}):h; }
function b3PartyHome0(u) { const sh=b3StoryHome(u); if(sh) return sh; const T=[null,BATTLE_POS1,BATTLE_POS2,BATTLE_POS3][B3.F.party.length]||BATTLE_POS4,p=T[u.slot]; return {cx:p.x*3+(u.row==='back'?14:0),base:p.base*3}; }
// Enemy slots: the front row stands around the old centre spot, the back row behind it further left. Slots stay put when someone falls.
function b3LayoutFoes() {
  const F=B3.F,fr=F.foes.filter(f=>f.row!=='back'),bk=F.foes.filter(f=>f.row==='back'),n=F.foes.length,want=[0,96,80,68,60][n]||60;
  const fy={1:[264],2:[224,302],3:[218,262,306]},fx={1:[168],2:[184,156],3:[188,158,188]},by={1:[236],2:[214,268]},bx={1:[84],2:[92,70]};
  const place=(f,px,py,k)=>{ const def=btBattleDef(MONSTERS[f.D.art||f.id]),base=def.scale||3,w=def.sprite[0].length;
    B3P.foe[f.key]={def,px,py,sc:Math.max(base*.7,Math.min(base*1.3,want/w))*k*(def.shrink||1)*(b3Look(f).size||(f.D&&f.D.size)||(f.D&&f.D.role==='boss'&&!f.add?B3_BOSS_SIZE:1))}; B3P.fa[f.key]={lunge:null,hurtUntil:0,shakeUntil:0,die:null,hold:0}; };
  fr.forEach((f,k)=>place(f,(fx[fr.length]||fx[3])[k%3],(fy[fr.length]||fy[3])[k%3],1));
  // A helper of a linked foe (data/b3-foes-ch13.js `helperLink`) stands in the gap between the boss and the family, not behind the boss: the boss is drawn 2.5 times large and would hide it,
  // and knocking the helper out is the point of the fight. Every other Back foe keeps its slot.
  let hk=0; bk.forEach((f,k)=>{ const g=b3HelperOf(F,f)?B3_GAP_SPOTS[hk++%2]:null; place(f,g?g[0]:(bx[bk.length]||bx[2])[k%2],g?g[1]:(by[bk.length]||by[2])[k%2],.9); });
  if(B3SB.on) { B3SB.key=''; b3StoryPlace(); }   // b3port1: the monsters stand where the storybook comp puts them (engine/b3-book.js)
}
// The spots of a linked helper (the Drill Worm's Wired Relay Hushling): right of the boss, in front of it (a lower y draws later), left of the family.
const B3_GAP_SPOTS=[[322,300],[312,236]];
// Stage 22 chapter 15: `helpers:[id]` on a boss row says the same thing for layout only (HUSH-9's speaker pods stand in the gap, no damage reduction comes with it).
function b3HelperOf(F,f) { return F.foes.some(o=>o!==f&&o.D&&((o.D.helperLink&&o.D.helperLink.id===f.id)||(o.D.helpers&&o.D.helpers.includes(f.id)))&&b3Alive(o)); }
// An add walks in mid-fight: it takes the free spot of its row that is furthest from everyone standing. Nobody else moves.
// Front adds stand between the caller and the family (they are its blockers); Back adds stand behind it.
const B3_ADD_SPOTS={front:[[246,230],[240,304],[262,267]],back:[[92,214],[70,268],[58,236]]};
function b3FreeSpot(f,back) {
  const taken=B3.F.foes.filter(o=>o!==f&&B3P.foe[o.key]&&b3Alive(o)).map(o=>B3P.foe[o.key]);
  let best=null,bd=-1;
  for(const s of (back&&b3HelperOf(B3.F,f)?B3_GAP_SPOTS:B3_ADD_SPOTS[back?'back':'front'])) { const d=taken.reduce((m,o)=>Math.min(m,Math.hypot((o.px-s[0])*.6,o.py-s[1])),1e9); if(d>bd) { bd=d; best=s; } }
  return best;
}
function b3LayoutAdd(key) {
  const F=B3.F,f=b3Unit(F,key),def=btBattleDef(MONSTERS[f.D.art||f.id]),base=def.scale||3,w=def.sprite[0].length,back=f.row==='back';
  const best=b3FreeSpot(f,back);
  B3P.foe[key]={def,px:best[0],py:best[1],sc:Math.max(base*.7,Math.min(base*1.3,58/w))*(back?.9:1)*(def.shrink||1)*(typeof B3_GROW!=='undefined'?B3_GROW:1)};   // an add is drawn small: 58 wide
  B3P.fa[key]={lunge:null,hurtUntil:0,shakeUntil:0,die:null,hold:0,born:B3P.t};
}
function b3FoeBox(key) { const L=B3P.foe[key],R=L.def.sprite,w=R[0].length*L.sc,h=R.length*L.sc,hov=(B3_FOE_LOOK[L.def.id]||{}).hover||0; return {x:L.px,y:L.py-hov,w,h}; }
// A point on a unit: its middle (aim here), the top of its head, and the spot an attacker stands at.
function b3Spot(key) {
  const u=b3Unit(B3.F,key);
  if(u.side==='foe') { const b=b3FoeBox(key); return {x:b.x,y:b.y-b.h*.5,top:b.y-b.h,base:b.y,sx:Math.min(430,b.x+b.w*.5+34),sb:Math.max(190,Math.min(312,B3P.foe[key].py+4))}; }
  const h=b3PartyHome(u),sp=b3Sp(u),H=sp.idle.length*sp.scale;
  return {x:h.cx,y:h.base-H*.5,top:h.base-H,base:h.base,sx:h.cx-58,sb:h.base};
}

// ---------- Small shows ----------
// Small words over a unit and the big words under the turn bar are the callout layer (engine/b3-book.js, card c-b3port4b): a number on the torso, a stamp or a pill over the head, a ribbon.
function b3Pop(key,text,color,o) { coPop(key,text,o); }
function b3Word(text,color) { coWord(text); }
function b3Sfx(k) { try { if(typeof sfx!=='undefined'&&sfx[k]) sfx[k](); } catch(e) {} }
// A line for the battle log, kept for a screen reader (#b3-msg) and the tests. nocaption1 (Tom 12-01): it is no longer shown on screen (the caption box is gone).
function b3Say(text) {
  const el=$('b3-msg'); if(el) el.textContent=text; B3.log.push(text); if(B3.log.length>60) B3.log.shift();
  B3.say=text; if(B3.ui==='deck'&&battle.state==='command') B3.note=text;
}
const b3Name=key=>b3Unit(B3.F,key).name;
// hitvoice1 (Tom 2026-12-05): a family member says a short Oof, Ow or Hey when a hit lands on them (their `ouch` lines, data/lines.js). Not when the hit knocks
// them out (the ko line is theirs), not when a shield took the whole hit (no damage), not while they are guarding (Tom 2026-12-05), and no more often than once per member every 2.5 s and once per 1.1 s for the whole
// family, so a hit on all four does not become four voices at once. Muted sound is handled by say().
function b3Ouch(b) {
  try {
    const u=b3Unit(B3.F,b.tgt),L=u&&typeof LINES!=='undefined'&&LINES[u.id];
    if(!L||!L.ouch||!(b.dmg>0)||b.hp<=0||b3GuardShown(b.tgt)) return;   // guarding (the guard video shows, same test as the hit beat above): no voice
    const t=B3P.t,P=B3P.ouchAt||(B3P.ouchAt={});
    if(P.any>t) for(const k in P) delete P[k];   // the fight clock went back to 0 (a new fight)
    if(t-(P.any==null?-9:P.any)<1.1||t-(P[u.id]==null?-9:P[u.id])<2.5) return;
    P.any=P[u.id]=t; say(u.id,'ouch',.1);
  } catch(e) {}
}

// ---------- Showing one beat ----------
function b3Show(b) {
  const V=B3.view,vu=b.tgt?V.u[b.tgt]:null,now=B3P.t;
  if(b.t==='hit') {   // tomanswers1: a hit that waits for a staged moment's flying thing to land (b3OnPassive), and a splash a status or Quirk set off that has its own staged picture (assembly.on['via:<id>'])
    if(b.stageDelay>0&&!b.staged) { b.staged=true; b3After(b.stageDelay,()=>{ if(B3.active&&B3.F) b3Show(b); }); return; }
    if(b.via&&!b.viaDone&&typeof msOnRow==='function') { b.viaDone=true; const O=msOnRow(b3OnKey(b)); if(O) { b3gOverlay(O.R,{src:b.src&&B3.F&&b3Unit(B3.F,b.src)?b.src:b.tgt,tgts:[b.tgt]}); if(O.R.timing&&O.R.timing.spark===false) B3G.quietHit=B3P.t+.8; } }
  }
  const staged=(b.t==='react'||b.t==='intercept')&&typeof b3gBeat==='function'&&b3gBeat(b)===true;   // movestage2: a lasting stage element answers (engine/b3-stage.js); polishloop4: true when it draws its own thump (spark false)
  if(b.t==='round') { b3Word('ROUND '+b.n,'#fff1cb'); }
  else if(b.t==='turn') { V.bar=b.bar; B3.turnOf=b.who; b3FxClear(); b3RenderBar(); }
  else if(b.t==='hit') {
    vu.hp=b.hp; if(b.tgt[0]==='f'&&typeof b3HudHpNow==='function') b3HudHpNow(b.tgt);   // hplag1: the monster's HP bar drops the moment the hit lands
    const fl=B3_FLAVORS[b.flavor]||B3_FLAVORS.clobber;
    // card c-b3port4 (R1): a hit on a monster shows the mock's burst and starburst chips (#b3-fx), not a canvas number; the family's numbers stay canvas pops. No Pet Peeve line (the row's Weak! says it).
    const QH=typeof b3gQuietHit==='function'&&b3gQuietHit(),HL=(typeof b3gHitLook==='function'?b3gHitLook():null)||(QH?{spark:false,scale:1,k:0}:null),own=!!HL&&!HL.spark&&b.tgt[0]==='f'&&typeof b3sdDamage==='function';   // polishloop4: QH, a staged answer's own thump   // sundaestack1: a move that draws its own splat (Ice Cream Fling) shows its own number, growing hit by hit, and keeps the tags
    if(own) { for(const tg of b3FxTagsOf(b,vu)) b3FxTag(b.tgt,tg[0],tg[1]); b3sdDamage(b.tgt,String(b.dmg)+(b.crit?'!':''),HL.scale,HL.k); }
    else if(b.tgt[0]==='f') b3FxHit(b.tgt,b.dmg,b3FxTagsOf(b,vu)); else coNum(b.tgt,b.dmg,{fl:b.flavor,crit:b.crit,peeve:b.peeve,sub:b.soak?'Shield took '+b.soak:(b.resist&&!b.peeve?'Resist':'')});   // c-b3port4b (R25): look A on the torso; a Pet Peeve is the heart on a big number
    if(b.tick) coStatus(b.tgt,B3_STATUS[b.tick].short,'info');
    if(b.soak) { vu.sh=b.sh; if(b.tgt[0]==='f') coStamp(b.tgt,'Shield took '+b.soak,'slate'); }
    const quiet=(typeof b3hgNoSpark==='function'&&b3hgNoSpark())||(typeof b3wpNoSpark==='function'&&b3wpNoSpark());   // whoopee1 (and lambyhug1): the Group Hug's squash and fleece burst are its hit: no code burst, shake or white flash on the monster
    if(b.tgt[0]==='f') { const a=B3P.fa[b.tgt],hc=b3cFoeClip(b.tgt,'hit'); a.hurtUntil=now+.7; a.shakeUntil=now+(hc||quiet?0:.28); b3Sfx('hitEnemy'); }
    else { if(b3GuardShown(b.tgt)) B3P.body[b.tgt]={kind:'hit',guard:true,t0:now,dur:.4};   // braced: the guard video takes the hit and slides back a little
      else if(!(typeof b3t0Begin==='function'&&b3t0Begin(b.tgt,'hit'))&&!b3cBodyClip(b.tgt,'hit',true)) B3P.body[b.tgt]={kind:'hit',t0:now,dur:.45}; b3Sfx('hitParty'); b3Ouch(b); }   // tier0std1: a Vibe with a Tier 0 hit plays its keyframe picture (engine/b3-tier0.js)
    if(!own&&!quiet&&typeof b3fHit==='function') b3fHit(b);   // animpace1b (Tom's override O3): the hit's look is the painted preset of the move's power in the hit's flavor (T1-tap to T4-burst), with a squash on a monster; the eight squares and the white blink are gone
  }
  else if(b.t==='miss') { b3Pop(b.tgt,b.why==='dodge'?'DODGE':'MISS','#e8ecf4'); b3Sfx('whoosh'); if(b.tgt[0]!=='f'&&!(typeof b3t0Begin==='function'&&b3t0Begin(b.tgt,'dodge'))&&!b3cBodyClip(b.tgt,'dodge')&&b3cVideoOnly(b3Unit(B3.F,b.tgt))) B3P.body[b.tgt]={kind:'dodge',t0:now,dur:B3_DODGE.dur}; if(b.why==='hidden') b3Say(b3Name(b.src)+' cannot find '+b3Name(b.tgt)+'. It misses.'); }
  else if(b.t==='status') {
    // The new status is a slim pill over the head (engine/b3-book.js coStatus).
    if(!vu.st.includes(b.id)) vu.st.push(b.id);
    const S=B3_STATUS[b.id];
    coStatus(b.tgt,S.short,S.kind==='prime'?'prime':S.kind==='buff'?'buff':'debuff',S.tick&&S.tick.flavor);   // look C: at most two pills over a head, then +N more
  }
  else if(b.t==='statusEnd') { vu.st=vu.st.filter(id=>id!==b.id); if(b.why==='strip') b3Pop(b.tgt,'LOST '+B3_STATUS[b.id].short,'#e8ecf4',{sc:2}); else if(b.why==='cleanse') b3Pop(b.tgt,'CLEARED '+B3_STATUS[b.id].short,'#9be39a',{sc:2}); }
  else if(b.t==='heal') { vu.hp=b.hp; if(b.tgt[0]==='f'&&typeof b3HudHpNow==='function') b3HudHpNow(b.tgt); b3Pop(b.tgt,'+'+b.n,'#8fe3a6'); b3Sfx('heal'); }
  else if(b.t==='shield') { vu.sh=b.sh; if(b.n) b3Pop(b.tgt,'SHIELD +'+b.n,'#9fd0ff',{sc:2}); }
  else if(b.t==='shieldBroken') { B3G.shieldAt=b.tgt; b3Pop(b.tgt,'SHIELD BROKE','#9fd0ff',{sc:2}); }
  else if(b.t==='survive') { b3Pop(b.tgt,'HELD ON!','#ffe08a',{sc:2}); }
  else if(b.t==='immune') { b3Pop(b.tgt,'NOT TODAY','#c8e6c9'); }
  else if(b.t==='shieldEnd') { vu.sh=b.sh; B3G.shieldAt=b.tgt; }
  else if(b.t==='soak') { b3Pop(b.tgt,'NO '+B3_STATUS[b.id].short,'#9fd0ff',{sc:2}); }
  else if(b.t==='revive') {
    vu.ko=false; vu.hp=b.hp; vu.st=[]; delete B3P.body[b.tgt]; V.bar=b.bar; b3RenderBar(b.tgt);
    coRibbon(B3_SKILLS.pick_me_up.name,'quiet'); coNum(b.tgt,b.hp,{heal:true}); b3Pop(b.tgt,'BACK UP!','#9be39a'); b3Sfx('heal'); b3Say(b3Name(b.tgt)+' is back in the fight with '+b.hp+' HP.');
  }
  else if(b.t==='standUp') { vu.ko=false; vu.hp=b.hp; delete B3P.body[b.tgt]; }
  else if(b.t==='skip') { const fz=B3.F&&b3HasFlag(b3Unit(B3.F,b.who),'frozen'); b3Pop(b.who,fz?'FROZEN':'STUNNED',fz?'#aee6ff':'#f2d36b'); b3Say(b3Name(b.who)+(fz?' is frozen solid and loses the turn.':' is stunned and loses the turn.')); }
  else if(b.t==='script') { if(b.word) b3Word(b.word,b.color||'#fff1cb'); if(b.sfx) b3Sfx(b.sfx); b3Say(b.text); }
  else if(b.t==='intercept') { b3Pop(b.src,'STEPS IN','#c9d8f0',{sc:2}); b3Say(b3Name(b.src)+' steps in for '+b3Name(b.tgt)+'.'); }
  else if(b.t==='react') {
    // A reaction begins: its owner strikes a pose and sends the answer across; the hit itself follows in the same group of beats.
    const S=B3_STATUS[b.id],a=b3Spot(b.src),z=b3Spot(b.tgt),K=B3_TEMPO;
    b3Say(b3Name(b.src)+': '+b.name+'!'); if(staged&&typeof coPill==='function') coPill(b.src,S?S.short:'ANSWER','info',null); else b3Pop(b.src,S?S.short:'ANSWER',S?S.color:'#fff1cb',{sc:2});   // bbfix1: a staged answer names its status in the same pill the move showed (rule E35), not a yellow plate
    if(b.src[0]==='f') B3P.fa[b.src].hold=now+.4*K; else if(!(B3P.body[b.src]&&B3P.body[b.src].kind==='cmove'&&B3P.body[b.src].t0>=now-.02)) B3P.body[b.src]={kind:'pose',f:B3_BODY.strike,t0:now,dur:.6*K};   // bbfix1: a counter clip the stage answer just started is not replaced by the strike pose
    if(!staged) { B3P.fx.push({kind:'proj',x0:a.x,y0:a.y,x1:z.x,y1:z.y,color:(S&&S.color)||'#fff1cb',t0:now+.05,dur:.28*K,arc:22}); b3Sfx('whoosh'); }   // polishloop4: a staged answer throws its own painted thing, not the code ball
  }
  else if(b.t==='unmark') { delete V.mark[b.foe]; b3Pop(b.tgt,'MARK CLEARED','#ffe27a',{sc:2}); b3Say(b3Name(b.foe)+' loses its Mark on '+b3Name(b.tgt)+'.'); }   // v12kits: Third-Row Carpool Swap
  else if(b.t==='interrupt') { delete V.charge[b.tgt]; delete V.mark[b.tgt]; if(B3P.fa[b.tgt]) B3P.fa[b.tgt].windId=null; b3Pop(b.tgt,b.why==='break'?'LOST IT':'INTERRUPTED','#ffe27a',{sc:2}); b3Sfx('combo'); b3Say(b3Name(b.tgt)+' loses '+b.name+'. It was cancelled.'); }
  else if(b.t==='pips') {
    vu.pips=b.left; vu.maxPips=b.max;
    if(b.refill) coPips(b.tgt,'refill'); else { coPips(b.tgt,b.n,b.left); B3P.fa[b.tgt].pipAt=now; }   // the pips crack on the boss's plate (R25)
  }
  else if(b.t==='break') {
    V.bar=b.bar; b3RenderBar(b.tgt);
    b3Word('BREAK!','#ff9a8a'); if(typeof b3fBreak==='function') b3fBreak(b.tgt,now); b3Sfx('combo'); B3P.fa[b.tgt].shakeUntil=now+.5; B3P.fa[b.tgt].hurtUntil=now+.9; B3P.fa[b.tgt].flusT=now; B3P.fa[b.tgt].windId=null;
    b3Say('BREAK! '+b3Name(b.tgt)+' is Flustered: it takes 35% more damage until its next turn.');
  }
  else if(b.t==='summon') {
    V.u[b.tgt]={hp:b.hp,maxHp:b.hp,pep:undefined,st:[],ko:false,sh:0,pips:0,maxPips:0};
    b3LayoutAdd(b.tgt); V.bar=b.bar; b3RenderBar(b.tgt); b3Sfx('intro'); b3Say(b.name+' joins the fight!');
  }
  else if(b.t==='stance') {   // stage 22 (chapter 17): the Twin Lenses swap lens (the Pet Peeve chips under it change with it)
    b3Word(b.name.toUpperCase(),'#9ec9ff'); b3Sfx('intro'); b3Say(b3Name(b.tgt)+' swaps to its '+b.name+'.');
  }
  else if(b.t==='phase') {   // stage 22 (chapter 20): the Collector's HP reached a phase line; the next phase starts at once
    vu.hp=b.hp; const nm=b.phase===2?'PHASE 2':b.phase===3?'PHASE 3':'PHASE '+b.phase; b3Word(nm,'#ffd27a'); if(typeof b3fFlash==='function') b3fFlash({color:'#ffd27a',dur:.5},null,now); b3Sfx('intro');
    b3Say(b3Name(b.tgt)+' starts '+nm.toLowerCase()+'. Damage past a phase line is lost.');
  }
  else if(b.t==='frame') {   // stage 22 (chapter 20): Still Frame snapshots the family
    b3Word('STILL FRAME','#9ec9ff'); b3Sfx('intro'); for(const k of b.tgts) b3Pop(k,'FRAMED','#9ec9ff',{sc:2});
    b3Say('Still Frame! Before or on your next turn, move on the turn bar or take part in a Mix or a Detonation.');
  }
  else if(b.t==='frameMiss') {
    if(vu) vu.pep=b.pep; b3Pop(b.tgt,'STILL: -'+b.lost+' PEP, SLOW','#ffd27a',{sc:2}); b3Say(b3Name(b.tgt)+' held still: -'+b.lost+' Pep and Slowed.');
  }
  else if(b.t==='repick') {   // the four are picked again (spec 2.1): the newcomers take the leavers' seats
    for(const k of b.inn.concat(b.out)) { delete B3P.body[k]; if(typeof B3C!=='undefined'&&B3C.gs) delete B3C.gs[k]; }
    b3ViewSync(); b3LayoutFoes(); for(const k of b.inn) b3Pop(k,'IN!','#9be39a',{sc:2}); b3Sfx('heal');
    b3Say('The family changes places: '+b.inn.map(k=>b3Name(k)).join(', ')+' step in.');
  }
  else if(b.t==='stamp') {   // stage 22 (chapter 19): the Censor stamps a flavor REDACTED
    b3Word('REDACTED','#d85a4a'); b3Sfx('intro'); b3Say(b3Name(b.tgt)+' stamps '+b.name+' REDACTED.');
  }
  else if(b.t==='row') {
    // A monster changes its own row (Old Iron-Gill dives to the Back and comes up again): it keeps its size (a Back-row monster is
    // drawn a tenth smaller) and walks to the free spot of that row furthest from everyone standing. Nobody else moves.
    const L=B3P.foe[b.tgt],u=b3Unit(B3.F,b.tgt);
    if(u&&u.side==='party') { b3Sfx('thud'); b3Pop(b.tgt,b.row==='back'?'TO THE BACK':'TO THE FRONT','#ffd27a',{sc:2}); b3Say(u.name+(b.row==='back'?' steps to the back row.':' steps to the front row.')); b3RenderCards(); }
    else if(L&&u) { const spot=b3FreeSpot(u,b.row==='back'); L.px=spot[0]; L.py=spot[1]; L.sc*=b.row==='back'?.9:1/.9;
      b3Sfx('thud'); b3Say(u.name+(b.row==='back'?' dives under the surface.':' comes back up.')); }
  }
  else if(b.t==='rowTrade') {
    // Gate Change: two family members swap rows. Their spots follow `u.row` on the next frame (b3PartyHome); the cards say Back or not.
    b3Sfx('thud'); b3Pop(b.a,b.rowA==='back'?'TO THE BACK':'TO THE FRONT','#ffd27a',{sc:2}); b3Pop(b.b,b.rowB==='back'?'TO THE BACK':'TO THE FRONT','#ffd27a',{sc:2});
    b3Say(b3Name(b.a)+' and '+b3Name(b.b)+' trade rows.'); b3RenderCards();
  }
  else if(b.t==='hazardOn') { V.haz=V.haz.filter(h=>!(h.id===b.id&&h.side===b.side)); V.haz.push({id:b.id,side:b.side,uses:b.uses}); b3Word(B3_HAZARDS[b.id].name.toUpperCase(),B3_HAZARDS[b.id].color); }
  else if(b.t==='hazardTrip') { const h=V.haz.find(x=>x.id===b.id),H=B3_HAZARDS[b.id]; if(h) h.uses=b.left; b3Pop(b.tgt,H.pop||'SLIPPED!',H.color); b3Sfx('thud'); if(b.tgt[0]==='f') b3cFoeClip(b.tgt,'slip'); b3Say(b3Name(b.tgt)+' '+(H.verb||'slips on')+' the '+H.name.toLowerCase()+'.'); }
  else if(b.t==='foresee') {
    // Cartridge Blow: the monster's next act, and who it is aimed at when it is aimed at one family member.
    const who=b3Name(b.foe),at=b.tgt?b3Name(b.tgt):'';
    if(b.tgt) V.aim[b.foe]=b.tgt; else delete V.aim[b.foe];
    b3Pop(b.foe,b.tgt?'NEXT: '+at.toUpperCase():'FORESEEN','#ffe27a',{sc:2}); b3Sfx('combo');
    b3Say(!b.name?who+' has nothing planned.':b.kind==='strike'?who+' will use '+b.name+' on '+at+' next.':b.kind==='wind'?who+' is about to wind up '+b.name+'.':b.kind==='wide'?who+' will use '+b.name+' on the whole family next.':who+' will use '+b.name+' next.');
  }
  else if(b.t==='hazardEnd') { V.haz=V.haz.filter(h=>!(h.id===b.id&&h.side===b.side)); if(b.why==='strip') b3Say('The '+B3_HAZARDS[b.id].name.toLowerCase()+' is scrubbed away.'); else if(b.why==='burst') { b3Word(B3_HAZARDS[b.id].name.toUpperCase()+' BREAKS!',B3_HAZARDS[b.id].color); b3Sfx('combo'); } else if(b.why==='ko') b3Say('The '+B3_HAZARDS[b.id].name.toLowerCase()+' goes with its maker.'); }
  // TNB (stage 9b): the Grand Amphora takes a monster's attack whole; a clay shield is fired into Fired Glaze; Waymo Tailgate Rescue shares HP.
  else if(b.t==='vesselSoak') { const h=V.haz.find(x=>x.id===b.id); if(h) h.uses=b.left; for(const k of b.tgts) b3Pop(k,'AMPHORA TOOK IT','#ffcf9a',{sc:2}); b3Sfx('thud'); b3Say('The '+B3_HAZARDS[b.id].name+' soaks '+b3Name(b.src)+'’s attack whole.'+(b.left?' '+b.left+' '+(b.left===1?'hit':'hits')+' left.':'')); }
  else if(b.t==='vitrify') { b3Pop(b.tgt,'FIRED GLAZE','#ffb38a',{sc:2}); b3Sfx('combo'); b3Say(b3Name(b.tgt)+'’s clay shield is fired into Fired Glaze.'); }
  else if(b.t==='rebalance') { V.u[b.src].hp=b.hpSrc; vu.hp=b.hp; for(const k of [b.src,b.tgt]) if(k[0]==='f'&&typeof b3HudHpNow==='function') b3HudHpNow(k); b3Pop(b.src,'-'+b.n,'#8fe3a6'); b3Pop(b.tgt,'+'+b.n,'#8fe3a6'); b3Sfx('heal'); b3Say(b3Name(b.src)+' shares '+b.n+' HP with '+b3Name(b.tgt)+'.'); }
  else if(b.t==='crack') { b3Pop(b.tgt,'CRACKED','#e6b08a',{sc:2}); }
  // A Trait or Quirk went off (only the ones whose row asks to be named: engine/b3-hooks.js `show`).
  else if(b.t==='aura') { b3Pop(b.src,'AURA','#ffd27a',{sc:2}); b3Say(b.name+': the pair\u2019s aura is up for '+b.rounds+' rounds.'); }   // v12bonds: the Super Tag Team's aura (its statuses show on the cards)
  else if(b.t==='passive') { b3Pop(b.src,b.name.toUpperCase(),'#c9e6a8',{sc:2}); b3Say(b3Name(b.src)+': '+b.name+'.'); b3OnPassive(b); }
  // A granted action: the family member who got it picks a free Skill as soon as this move has played (engine/b3-ui.js b3AfterAct).
  else if(b.t==='grant') { b3Pop(b.tgt,'FREE SKILL!','#ffe27a'); b3Sfx('combo'); b3Say(b3Name(b.tgt)+' gets a free Skill from '+b3Name(b.src)+'. It does not use up '+b3Name(b.tgt)+'’s turn.'); }
  else if(b.t==='grantEnd') { V.bar=b.bar; b3RenderBar(); }
  // The Super Tag Team (stage 6): the gauge moves (the RUCKUS button is its bar), a Mix is named, and a spend is announced.
  else if(b.t==='ruckus') { const pr=V.ruckus||0; V.ruckus=b.v; b3RenderCombo(); if(b.n>0) coCombo(b.n); if(b.v>pr&&typeof b3dtCross==='function') b3dtCross(pr,b.v); }   // the gain sparks on the Combo bar (R25)
  else if(b.t==='mix') { b3Pop(b.tgt,'MIX!','#ffe27a',{sc:2}); b3Sfx('combo'); b3Say('A Mix: '+b3Name(b.src)+' hit '+b3Name(b.tgt)+' with a different flavor than their teammate.'); }
  // A spend shows the pair's Bond title (v12bonds: Birthday Wish and The Extra Place may replace it, engine/b3-skins.js) and, for a Super Tag Team with a live Tombo skin, plays the pair's recorded lines that are not muted; the result is the rule's.
  else if(b.t==='ruckusSpend') { const sk=b.kind==='full'?b3SkinForUnits(B3.F,b.src,b.partner):null,nm=b3SkinTitle(b3Unit(B3.F,b.src).id,b3Unit(B3.F,b.partner).id,b.rank,b.name);
    b3Word(nm.toUpperCase()+'!','#ffd36b'); b3Sfx('combo'); b3Say(b3Name(b.src)+' and '+b3Name(b.partner)+': '+nm+'!');
    if(sk) b3SkinSay(sk,b3Unit(B3.F,b.src).id,b3Unit(B3.F,b.partner).id); }
  else if(b.t==='detonate') {
    const D=B3_DETONATIONS.find(d=>d.id===b.id),c=B3_FLAVORS[D.flavor].color;
    vu.st=vu.st.filter(id=>id!==b.prime);   // the Prime is used up
    b3Word(b.name,c); if(typeof b3fFlash==='function') { b3fFlash({color:c,dur:.4},null,now); const z=b3Spot(b.tgt); b3fTap(z.x,z.y,'detonation'); } b3Sfx('combo');
    b3Say(b.name+' '+b3Name(b.src)+' set off '+b3Name(b.tgt)+'’s '+B3_STATUS[b.prime].name+'.');
  }
  else if(b.t==='push') { V.bar=b.bar; b3RenderBar(b.tgt); if(b.tgt[0]==='f') b3FxTag(b.tgt,'','Pushed back'); else b3Pop(b.tgt,'PUSHED BACK','#ffb070',{sc:2}); }
  else if(b.t==='pull') { V.bar=b.bar; b3RenderBar(b.tgt); b3Pop(b.tgt,b.placed?'UP NEXT':'PULLED UP','#9be39a',{sc:2}); b3Sfx('jumpWhistle'); }
  else if(b.t==='counter') { const cu=b3Unit(B3.F,b.tgt); if(cu&&cu.badge===b.id) vu.ctr=b.v; }
  else if(b.t==='pep') { vu.pep=b.pep; if(b.g!=='pre') coPep(b.tgt,b.n); }   // the coin pulses on the member's card, not over her head
  else if(b.t==='telegraph') {
    V.charge[b.src]=b.name; b3Pop(b.src,'!!','#ff8f80',{sc:4}); b3Sfx('charge');
    const WC=b.src[0]==='f'?b3cWindOf(b):null;
    if(WC) { B3P.fa[b.src].windId=WC; B3P.fa[b.src].windCut=msCutOf('wind:'+b3Unit(B3.F,b.src).id+':'+b.id); B3P.fa[b.src].windT0=null; b3cWant(WC,9000); }   // the monster holds its wound-up picture until the act fires
    if(b.mark) { V.mark[b.src]=b.mark; b3Pop(b.mark,'MARKED','#ff8f80',{sc:2}); b3Say(b3Name(b.src)+' has Marked '+b3Name(b.mark)+'. '+b.name+' lands on '+b3Name(b.mark)+' on its next turn.'); }
    else b3Say(b3Name(b.src)+' is winding up '+b.name+'. It lands on its next turn.');
  }
  else if(b.t==='act') { if(b.foe) { delete V.charge[b.src]; delete V.mark[b.src]; delete V.aim[b.src]; B3P.fa[b.src].windId=null; } }
  else if(b.t==='ko') {
    vu.ko=true; vu.st=[]; delete V.charge[b.tgt]; delete V.mark[b.tgt]; delete V.aim[b.tgt];
    if(b.tgt[0]==='f') { B3P.fa[b.tgt].die=now; b3Sfx('grumpDie'); }
    else { coStamp(b.tgt,B3_FORECAST.koStamp,'slate'); B3P.body[b.tgt]={kind:'ko',t0:now,dur:1e9}; b3Sfx('thud'); b3Say(b3Name(b.tgt)+' is knocked out.'); }
  }
  else if(b.t==='endTurn') { V.bar=b.bar; b3RenderBar(); }
  b3RenderCards();
}

// ---------- tomanswers1: staged moments a move's effects set off (engine/b3-stage.js b3OnKey, engine/b3-spec.js msOnRow) ----------
// A passive beat (a Quirk's pill) whose Quirk has a staged row plays that row's steps beside the fight and holds the Quirk's hit on a monster until the row's first `timing.hits` moment.
function b3OnAnnotate(beats) {
  if(typeof msOnRow!=='function') return;
  beats.forEach((b,i)=>{ if(b.t==='passive'&&b.id&&msOnRow(b3OnKey(b))) b.onHits=beats.slice(i+1).filter(x=>x.t==='hit'&&x.g===b.g&&x.tgt&&x.tgt[0]==='f'); });
}
function b3OnPassive(b) {
  const O=typeof msOnRow==='function'?msOnRow(b3OnKey(b)):null; if(!O) return;
  const hs=b.onHits||[],d=b3gOverlay(O.R,{src:b.src,tgts:hs.length?[hs[0].tgt]:[]});
  for(const h of hs) h.stageDelay=d;
  if(O.R.timing&&O.R.timing.spark===false) B3G.quietHit=B3P.t+d+.8;
}
// A react beat whose status or Quirk has a staged row plays that row as a move of its own, inside the monster's turn: the row's body video (or none), its steps and its hits, and the monster's turn goes on when it has finished.
// `group` is the beats of one reaction (the react beat first). Returns false when there is no row (the default answer plays).
function b3AnswerPlay(group,next) {
  const rb=group[0],O=rb&&rb.t==='react'&&typeof msOnRow==='function'?msOnRow(b3OnKey(rb)):null; if(!O) return false;
  const out=[{t:'act',g:'pre',src:rb.src,id:'ans_'+String(b3OnKey(rb)).replace(/[^a-z0-9_]/g,'_'),name:O.name||String(rb.name).replace(/[!?.]+$/,''),flavor:['clobber'],shape:'strike',hits:[],tgts:[rb.tgt],row:O.R,answer:true}]; let n=0;
  for(const b of group.slice(1)) { if(b.t==='hit') { const g='lh'+(n++); out.push({t:'swing',g,src:rb.src,tgts:[b.tgt]}); out.push(Object.assign({},b,{g})); } else out.push(Object.assign({},b,{g:'post'})); }
  b3PlayMove(out,next,true); return true;
}
// ---------- Playing a list of beats ----------
// Beats that come before a move (round dividers, the turn start, burns) are shown first. Then the move plays: its shape's
// default animation calls reveal() once per hit. The beats after the last hit follow, and then done() runs.
// cozyrosie2: the next-turn part of a move (the `later` op) plays like a move of its own when its spec has `assembly.later` (engine/b3-spec.js msLaterRow): the react beat
// becomes an `act` beat, each of its hits gets a swing, and what is not a hit (the shield, the status that ends when Rose gets Lamby back) is shown when the move is over.
function b3LaterHead(beats) {
  const i=beats.findIndex(b=>b.t==='react'&&b.sid&&typeof msLaterRow==='function'&&msLaterRow(b.sid)); if(i<0) return beats;
  const rb=beats[i],out=[]; let n=0;
  for(let j=0;j<beats.length;j++) { const b=beats[j];
    if(j<i&&b.t!=='statusEnd') { out.push(b); continue; }
    if(j<i) { out.push(Object.assign({},b,{g:'post'})); continue; }
    if(j===i) { out.push({t:'act',g:'pre',src:rb.src,id:rb.sid,name:String(rb.name).replace(/[!?.]+$/,''),flavor:['clobber'],shape:'strike',hits:[],tgts:[rb.tgt],later:true}); continue; }
    if(b.g!==rb.g) { out.push(b); continue; }
    if(b.t==='hit') { const g='lh'+(n++); out.push({t:'swing',g,src:rb.src,tgts:[b.tgt]}); out.push(Object.assign({},b,{g})); }
    else out.push(Object.assign({},b,{g:'post'})); }
  return out;
}
function b3Play(beats,done) {
  beats=b3LaterHead(beats);
  b3OnAnnotate(beats);   // tomanswers1
  B3P.curBeats=beats;
  const i=beats.findIndex(b=>b.t==='act'||b.t==='telegraph'),lead=i<0?beats:beats.slice(0,i),rest=i<0?[]:beats.slice(i);
  let wait=0,link=null;
  for(const b of lead) { if(b.t==='over') continue; const w=wait; b3After(w,()=>b3Show(b)); if(b.t==='round') wait+=.55; else if(b.t==='stance'||b.t==='stamp'||b.t==='phase'||b.t==='frame') wait+=.7; else if(b.t==='repick') wait+=.6; else if(b.t==='hit'||b.t==='heal') wait+=.45; else if(b.t==='ko') wait+=.5; else if(b.t==='hazardTrip') wait+=.6; else if(b.t==='skip') wait+=.8; else if(b.t==='script') wait+=1.7; else if(b.t==='ruckusSpend') { wait+=.9; if(rest.length&&lead.filter(x=>x.t!=='over').pop()===b&&b3RuckusLinked(b)) link={b,w}; } }
  if(!rest.length) { b3After(wait+.05,done); return; }
  // A Super Tag Team spend is one action with two moves in it: the second move's `act` beat is marked part2 and plays after the first.
  const segs=[]; let cur=[]; for(const b of rest) { if(b.t==='act'&&b.part2&&cur.length) { segs.push(cur); cur=[]; } cur.push(b); } segs.push(cur);
  const run=k=>b3PlayMove(segs[k],k+1<segs.length?()=>run(k+1):done,k+1<segs.length);
  if(link) { b3gWarmLink(link.b); b3After(link.w,()=>b3RuckusLink(link.b,()=>run(0))); return; }   // movebench15: a Super Tag Team with a spec plays its link (stage, effects, sound) at the spend beat, then the two moves
  b3After(wait,()=>run(0));
}
// ---------- The Super Tag Team link (movebench15) ----------
// The beat that spends the gauge ('ruckusSpend') has a spec of its own ('ruckus:double', 'ruckus:full'; data/moves/ruckus-*.json): timing (the moment the link shows, the freeze of the two members, the shake),
// stage steps, effects and sound. They play where the two members link up, BEFORE their own moves, and the first move starts when the link has finished (never before the .9 s the beat always took).
// The caster is the member who spends, the target the partner whose turn goes with it. A spend with no spec (or an empty one) plays exactly as before. Nothing here changes the fight.
const b3RuckusHead=b=>({t:'ruckusSpend',kind:b.kind,src:b.src,partner:b.partner,tgts:[b.partner],id:'ruckus_'+b.kind,name:b.name});
function b3RuckusLinked(b) {
  try {
    const H=b3RuckusHead(b),id=msIdOf(H),s=id&&msLive(id); if(!s) return false;
    const T=msTiming(H); return !!(msEffects(H).length||s.stage&&(s.stage.steps||[]).length||T.hitStop>0||T.shake>0);
  } catch(e) { return false; }
}
function b3gWarmLink(b) { try { const R=b3gRowFor(b3RuckusHead(b)); if(R) b3gWarm(R); } catch(e) {} }
function b3RuckusLink(b,cont,waited) {
  const H=b3RuckusHead(b),t0=B3P.t; let over=false,need=.9;
  const end=()=>{ if(over) return; over=true; b3After(Math.max(0,need-(B3P.t-t0)),cont); };
  try {
    const SR=typeof b3gRowFor==='function'?b3gRowFor(H):null;
    if(SR&&!b3gReady(SR)&&(waited||0)<B3C.waitMax) { b3gWarm(SR); b3After(.1,()=>b3RuckusLink(b,cont,(waited||0)+.1)); return; }   // its pictures are still loading: wait for them like a move does, 2.5 s at most
    const cue=sec=>{ const r=b3vArm(H,null,sec,true); need=Math.max(need,sec+B3V.lastLen+.1); return r; };
    if(SR&&b3gReady(SR)) { b3gPlay(SR,{head:H,hits:[],late:[],reveal:()=>{},finishNow:end,cue}); return; }
    const s=msLive(msIdOf(H)),bud=s&&s.timing&&typeof s.timing.budget==='number'?s.timing.budget:1;
    cue(b3cLandAt({dur:bud*1000},msTiming(H))); end();   // no stage (or not baked): the effects, the freeze and the shake alone, the same moment the stage would have used
  } catch(err) { try { gameFault('ruckus link',err); } catch(e) {} end(); }
}
function b3SkillLines(head,SR) {   // ddlines2: the [speaker, kind] pairs of a family skill's `line` field
  try { if(!head||head.t!=='act'||head.answer||typeof B3_SKILLS==='undefined') return []; const S=B3_SKILLS[head.id]; if(!S||!S.line) return [];
    if(SR&&Array.isArray(SR.steps)&&SR.steps.some(x=>x&&x.do==='say')) return [];
    const u=b3Unit(B3.F,head.src); if(!u||u.side!=='party') return [];
    return (Array.isArray(S.line)?S.line:[S.line]).map(k=>[u.id,k]); } catch(e) { return []; }
}
function b3PlayMove(beats,done,mid,waited) {   // mid: the first move of a Super Tag Team pair (the screen is synced when the pair has finished)
  const head=beats[0];
  // Clips (engine/b3-clips.js): ask for what this move will show. A move whose clip is still loading waits for it (2.5 s at most), then plays its default animation.
  b3cWarmBeats(beats);
  try { if(typeof b3fWarm==='function') b3fWarm([b3fFlavorOfHead(head)].concat(beats.filter(b=>b&&b.t==='hit'&&b.flavor).map(b=>b.flavor))); } catch(e) {}   // animpace1b: the painted sheets of the hit's preset
  const SR=typeof b3gRowFor==='function'?b3gRowFor(head):null;   // movestage2: a staged move (its spec's stage section, engine/b3-spec.js msStageRow) waits for its body clip and stage assets like any clip, then plays its row
  if(SR) { b3gWarm(SR); if(!b3gReady(SR)&&(waited||0)<(b3gPartsOf(SR)?B3C.waitAsm:B3C.waitMax)) {   // polishloop6e: a move made of parts waits up to B3C.waitAsm (8 s) for all its clips
    b3After(.1,()=>b3PlayMove(beats,done,mid,(waited||0)+.1)); return; } }
  let PR=b3cPair(head);   // pairmove1: a two-person video when the partner is standing (engine/b3-clips.js)
  const AN=head.t==='act'?msAnimOf(head):null,own=AN?AN.clip:null,cid=PR?PR.clip:own;   // movebench12: the spec's body (clip, pair, sound, cut)
  if(cid&&BCLIPS[cid]&&!b3cReady(cid)&&(waited||0)<B3C.waitMax) { b3After(.1,()=>b3PlayMove(beats,done,mid,(waited||0)+.1)); return; }
  // runwait1 (Tom 2026-11-30: "any move where a character approaches the enemy is preceded and followed by a run and never glide"): every move a family member makes waits (2.5 s at most)
  // for their RUN video, the one they cross the field in, as it does for the move's own video. Without it the crossing drew their idle video sliding along (a glide).
  // Their run video is always loaded while they choose (b3cWanted), so this costs nothing once it is. tools/run_always_test.py fails if a crossing ever draws anything but the run video.
  const RU=head.t==='act'&&!head.answer?b3Unit(B3.F,head.src):null,rid=RU&&RU.side==='party'?b3cOf(RU.id,'run'):null;
  if(rid&&!b3cReady(rid)&&(waited||0)<B3C.waitMax) { b3cWant(rid,8000); b3After(.1,()=>b3PlayMove(beats,done,mid,(waited||0)+.1)); return; }
  if(head.t==='telegraph') { for(const b of beats) if(b.t!=='over') b3Show(b); B3P.fa[head.src].hold=B3P.t+.8; b3After(1.15,done); return; }
  // capbanner1: a family Capstone opens with its banner (engine/b3-stage.js b3gCapBanner); the move starts when the banner has gone. Its bust waits to load like a clip, 2.5 s at most, then the banner is skipped.
  if(!head.capb&&typeof b3gCapBanner==='function') { const CB=b3gCapBanner(head);
    if(CB) { if(!b3gCapBannerReady(CB)&&(waited||0)<(SR&&b3gPartsOf(SR)?B3C.waitAsm:B3C.waitMax)) {   // polishloop6e: the wait above counts toward this one, so a move made of parts gives its banner the same 8 s
      b3After(.1,()=>b3PlayMove(beats,done,mid,(waited||0)+.1)); return; }
      head.capb=true; if(b3gCapBannerReady(CB)) { b3gCapBannerShow(CB); b3After(CB.dur,()=>b3PlayMove(beats,done,mid,waited)); return; } } }
  // ddlines2 (Tom 2026-12-11): a skill's `line` (data/b3-kit-<id>.js, a kind of data/lines.js, or [start kind, end kind]) is spoken when the move starts, and the second kind when it ends,
  // unless the move's stage speaks for itself (a `say` step). Until the move is built its line plays this way over the default animation.
  if(!head.lineSaid) { head.lineSaid=true; const SL=b3SkillLines(head,SR); if(SL[0]) say(SL[0][0],SL[0][1],.3); if(SL[1]) { const d0=done; done=(...x)=>{ say(SL[1][0],SL[1][1]); d0(...x); }; } }
  const pre=beats.filter(b=>b.g==='pre'),post=beats.filter(b=>b.g==='post'&&b.t!=='over'),swings=beats.filter(b=>b.t==='swing');
  // Reactions, each a group of beats that share a `g` ('r0', 'r1'...), and what the turn's end wrote ('end').
  const reacts=[],tail=beats.filter(b=>b.g==='end'&&b.t!=='over');
  for(const b of beats) if(/^r\d+$/.test(b.g)) { let R=reacts.find(r=>r.g===b.g); if(!R) reacts.push(R={g:b.g,beats:[]}); R.beats.push(b); }
  const hits=[]; for(const s of swings) hits.push({swing:s,beats:beats.filter(b=>b.g===s.g&&b.t!=='swing')});
  // whoopee1: a staged move with timing.pills shows what its hit put on the monsters (statuses, a lost stance, cracked Composure) with the hit, as pills one after another (engine/b3-stage.js b3gPills), not after the move
  if(SR&&SR.timing&&Array.isArray(SR.timing.pills)&&hits.length) for(const b of post.filter(b=>b.tgt&&b.tgt[0]==='f'&&(b.t==='status'||b.t==='statusEnd'||b.t==='pips'))) { post.splice(post.indexOf(b),1); hits[hits.length-1].beats.push(b); }
  // A move with no hits (a pass, a ward, a revive) shows its effects when the pose lands, not before: only the cost shows at once.
  const held=(SR&&b3gReady(SR)&&typeof b3gHolds==='function'&&b3gHolds(SR))?pre.filter(b=>b.t==='status'||(b3gHoldsAll(SR)&&(b.t==='shield'||b.t==='heal'||b.t==='cleanse'))||(b3gHoldsStrip(SR)&&b.why==='strip'&&(b.t==='statusEnd'||b.t==='shieldEnd'))):[];   // cozyrosie3: a `status` step with all:true holds the shields, heals and cleanses too   // candystagea: a stage row with a `status` step shows these itself, when the buff lands
  if(!held.length&&SR&&b3gReady(SR)&&typeof b3gHolds==='function'&&b3gHolds(SR)) for(const arr of [post,...hits.map(h=>h.beats)]) for(const b of arr.slice()) if(b.t==='status'&&b.tgt&&b.tgt[0]==='p'&&!held.length) { held.push(b); arr.splice(arr.indexOf(b),1); }   // njbfx1: a buff a HIT hands to a family member (Nana's Joy-Buzzer High-Five steals one) is held for the move's `status` step like one from the pre group (the first one only; it comes with the rules' beats in the post group), so the stolen buff can fly to whoever got it
  const heldPull=(SR&&b3gReady(SR)&&typeof b3gHoldsPull==='function'&&b3gHoldsPull(SR))?tail.filter(b=>b.t==='pull'):[]; for(const b of heldPull) { tail.splice(tail.indexOf(b),1); held.push(b); }   // gspkf4: the move shows its turn-bar jump itself (a `status` step with pull:true); wrap() shows it if the step never ran
  const late=swings.length?[]:pre.filter(b=>b.t!=='act'&&!(b.t==='pep'&&b.n<0)&&!held.includes(b));
  for(const b of pre) if(!late.includes(b)&&!held.includes(b)) b3Show(b);
  const src=head.src,who=b3Name(src);
  b3Say(who+(head.foe?' uses ':': ')+head.name+(head.free?', for free.':'.'));
  let shown=0;
  // Every time below is written at the old quick pace and stretched by B3_TEMPO (K): at(), the body's keys and poses, things in flight.
  const K=B3_TEMPO,at=(s,fn)=>b3After(s*K,fn);
  const reveal=()=>{ const h=hits[shown++]; if(h) for(const b of h.beats) b3Show(b); };
  const wrap=()=>{ if(mid) { b3After(.25,done); return; } for(const b of heldPull) if(!b._sh) { b._sh=true; b3Show(b); } for(const b of tail) b3Show(b); b3ViewSync(); b3RenderCards(); const G=typeof B3G!=='undefined'?B3G.run:null; b3After(G&&G.id===head.id&&typeof G.wrap==='number'?G.wrap:.6,done); };   // lambyhug1: a staged move may name its own wait before the next turn (timing.wrap; Lamby Group Hug: 0)
  const react=i=>{ const R=reacts[i]; if(!R) { wrap(); return; }
    if(b3AnswerPlay(R.beats,()=>b3After(.5*K,()=>react(i+1)))) return;   // tomanswers1: a staged answer plays as a move of its own, then the turn goes on
    b3Show(R.beats[0]); b3After(.34*K,()=>{ for(const b of R.beats.slice(1)) b3Show(b); b3After(.5*K,()=>react(i+1)); }); };
  const finishNow=()=>{ while(shown<hits.length) reveal(); for(const b of post) b3Show(b); if(reacts.length) b3After(.3*K,()=>react(0)); else wrap(); };
  const finish=s=>at(s,finishNow);
  const shape=head.shape,foe=src[0]==='f',fl=B3_FLAVORS[head.flavor[0]]||B3_FLAVORS.support;
  // vfxfight1 (engine/b3-vfx.js): the move's library effects play from the moment its first hit lands; vfx(sec) arms them for `sec` seconds from now and says whether a library projectile will fly (then no default ball).
  const vfx=sec=>typeof b3vArm==='function'?b3vArm(head,own,sec,hits.length>0):false;   // hitstop1: a move with a hit also arms its hit stop for that moment
  if(SR&&b3gReady(SR)) { b3gPlay(SR,{head,hits,late,reveal,finishNow,cue:vfx,held,pepTo:(beats.find(b=>b.t==='pep'&&b.n>0)||{}).tgt}); return; }   // bbu1: pepTo is the member the move's Pep goes to (the golden card's anchor lowest_pep); movestage2: the row's body clip, stage steps and set piece (engine/b3-stage.js)
  // A video clip plays the move (the move's or act's row says which, engine/b3-clips.js). It plays at the clock's own pace, not B3_TEMPO's:
  // the hit shows on the clip's impact frame (a clip with no impact lands at `at` of its length). A family member crosses to the monster first.
  let CL=cid&&b3cReady(cid)?b3cCut(BCLIPS[cid],cid===own?AN.cut:null):null;
  if(!CL&&PR) { PR=null; CL=own&&b3cReady(own)?b3cCut(BCLIPS[own],AN.cut):null; }   // the two-person video did not load in time: the move's own video
  if(CL&&PR) {
    // pairmove1: the partner's body plays the video at the partner's spot, the mover is hidden; the hit lands as the mover springs off (impact frame),
    // carried to the monster by a short arc.
    const TM=msTiming(head),gap=TM.gap,land=b3cLandAt(CL,TM),dur=CL.dur/1000,ph=b3PartyHome(b3Unit(B3.F,PR.key)),fly=.3;
    vfx(hits.length?land+fly:land);
    B3P.body[PR.key]={kind:'cmove',t0:B3P.t,T0:0,jx:ph.cx,jy:ph.base,C:CL,back:0,dur:dur+.12};
    B3P.body[src]={kind:'away',t0:B3P.t,dur:dur+.12};
    const tg=hits.length&&hits[0].swing.tgts[0];
    if(tg) { const z=b3Spot(tg); B3P.fx.push({kind:'proj',x0:ph.cx-24,y0:ph.base-70,x1:z.x,y1:z.y,color:fl.color,t0:B3P.t+land,dur:fly,arc:50}); }
    if(hits.length) hits.forEach((h,k)=>b3After(land+fly+k*gap,reveal)); else b3After(land,()=>{ for(const b of late) b3Show(b); });
    b3After(Math.max(dur+.1,land+fly+Math.max(0,hits.length-1)*gap+.25),finishNow); return;
  }
  if(CL) {
    const TM=msTiming(head),gap=TM.gap,land=b3cLandAt(CL,TM),dur=CL.dur/1000;
    let T0=0,back0=0;
    if(foe) B3P.fa[src].cl={id:cid,C:CL,t0:B3P.t,dur};
    else {
      // movebench4: how he gets there is the spec's `approach`: auto runs to the monster when the hit is on one, stay never does, run does whenever the hit is on a monster; approachSec and returnSec are the two runs
      const home=b3PartyHome(b3Unit(B3.F,src)),tg=hits.length&&hits[0].swing.tgts[0],onFoe=!!tg&&tg[0]==='f',travel=onFoe&&TM.approach!=='stay';
      let jx=home.cx,jy=home.base; if(travel) { const st=b3cStand(src,CL,tg); jx=st.x; jy=st.y; T0=TM.approachSec; back0=TM.returnSec; }
      B3P.body[src]={kind:'cmove',t0:B3P.t,T0,jx,jy,C:CL,back:back0,dur:T0+dur+.12+back0};
    }
    vfx(T0+land);
    const SN=AN&&AN.sound; if(SN&&CL.ms[b3cPos(CL,SN.at)]!=null) b3After(T0+CL.ms[b3cPos(CL,SN.at)]/1000,()=>b3Sfx(SN.sfx));   // a sound on a given clip picture (data/b3-sfx.js)
    if(hits.length) hits.forEach((h,k)=>b3After(T0+land+k*gap,reveal)); else b3After(T0+land,()=>{ for(const b of late) b3Show(b); });
    b3After(Math.max(T0+dur+.1,T0+land+Math.max(0,hits.length-1)*gap+.25),finishNow); return;
  }
  // A move with no hits (a pass, a self buff): a pose, then the effects.
  if(!hits.length) {
    const tg=head.tgts[0];
    const lp=vfx(.5*K);
    // guardrise1 (Tom 12-04: "currently all characters are going into a give animation (an old frame) between idle and guard"): the Guard command plays no pose or clip of its own; the guard video's own rise is the move
    if(foe) B3P.fa[src].hold=B3P.t+.5*K; else if(head.id!=='cmd_guard'&&!b3cBodyClip(src,shape==='give'?'give':'cast')) B3P.body[src]={kind:'pose',f:shape==='give'?B3_BODY.give:B3_BODY.cast,t0:B3P.t,dur:.75*K};
    if(tg&&tg!==src&&!lp) { const a=b3Spot(src),z=b3Spot(tg); B3P.fx.push({kind:'proj',x0:a.x,y0:a.y,x1:z.x,y1:z.y,color:fl.color,t0:B3P.t+.2*K,dur:.3*K,arc:40}); }
    at(head.id==='cmd_guard'?.05:.5,()=>{ for(const b of late) b3Show(b); });
    finish(.6); return;
  }
  let t=.05;
  if(shape==='strike') {
    // Wind up, dash to the target, strike (reveal), hop back for the next hit, then home.
    const keys=[],home=foe?null:b3PartyHome(b3Unit(B3.F,src));
    if(foe) {
      // An enemy leans back first (the hold), then lunges; the hit shows at the far point of the lunge.
      B3P.fa[src].hold=B3P.t+.22*K; t=.22; vfx((.22+.27)*K);   // movebench14: the attack's effects, hit stop and shake come at the first hit (nothing is armed for an attack whose spec has none)
      for(const h of hits) { const z=b3Spot(h.swing.tgts[0]); at(t,()=>{ B3P.fa[src].lunge={t0:B3P.t,dur:.55*K,tx:z.sx,ty:z.sb}; }); at(t+.27,reveal); t+=.6; }
      finish(t); return;
    }
    keys.push({t:0,x:home.cx,y:home.base,f:B3_BODY.windup},{t:.2,x:home.cx,y:home.base,f:B3_BODY.windup});
    t=.2; vfx((.2+.16)*K);
    hits.forEach((h,k)=>{ const z=b3Spot(h.swing.tgts[0]);
      keys.push({t:t+.15,x:z.sx,y:z.sb,f:B3_BODY.dash},{t:t+.16,x:z.sx-8,y:z.sb,f:B3_BODY.strike},{t:t+.3,x:z.sx-8,y:z.sb,f:B3_BODY.strike});
      at(t+.16,reveal); t+=.3;
      if(k<hits.length-1) { keys.push({t:t+.1,x:z.sx+26,y:z.sb,f:B3_BODY.dash,hop:14}); t+=.1; } });
    keys.push({t:t+.24,x:home.cx,y:home.base,f:B3_BODY.idle});
    // runalways1 (Tom 2026-11-30: "any move where a character approaches the enemy is preceded and followed by a run and never glide"): a path segment shows the pose of its FIRST key, so a
    // segment that moves the body but starts on a windup, strike or idle key slid the figure along in that pose. A moving segment always starts on a run key.
    for(let i=0;i<keys.length-1;i++) if(Math.abs(keys[i+1].x-keys[i].x)>1&&keys[i].f!==B3_BODY.dash&&keys[i].t+.01<keys[i+1].t) { keys.splice(i+1,0,{t:keys[i].t+.01,x:keys[i].x,y:keys[i].y,f:B3_BODY.dash}); i++; }
    for(const q of keys) q.t*=K;
    B3P.body[src]={kind:'path',keys,t0:B3P.t,dur:(t+.24)*K};
    finish(t+.2); return;
  }
  // cast, throw, give: stay home, send something across, reveal when it arrives.
  const a=b3Spot(src);
  if(foe) B3P.fa[src].hold=B3P.t+(.25+hits.length*.34)*K;
  else if(shape==='throw'||!b3cBodyClip(src,shape==='give'?'give':'cast')) B3P.body[src]={kind:'pose',f:shape==='give'?B3_BODY.give:shape==='throw'?B3_BODY.strike:B3_BODY.cast,t0:B3P.t,dur:(.35+hits.length*.34)*K};
  t=.2; const lp=vfx((.2+.26)*K);
  for(const h of hits) {
    if(!lp) for(const k of h.swing.tgts) { const z=b3Spot(k); B3P.fx.push({kind:'proj',x0:a.x+(foe?20:-20),y0:a.y,x1:z.x,y1:z.y,color:fl.color,t0:B3P.t+t*K,dur:.26*K,arc:shape==='throw'?46:10}); }
    at(t+.26,reveal); t+=.34;
  }
  finish(t+.1);
}

// ---------- Drawing ----------
function b3Text(text,x,y,color,sc) { label(text,x+sc*.5,y+sc*.5,'#141a22',sc); label(text,x,y,color,sc); }
function b3Draw() {
  battleFit();
  gfx=fightCtx; gfx.setTransform(BS,0,0,BS,0,0);
  const t=B3P.t,F=B3.F,V=B3.view;
  const skk=typeof b3gShakeAt==='function'?b3gShakeAt(t):null; if(skk) gfx.translate(skk.x,skk.y);   // movestage2: a stage shake moves the whole field
  const vsk=typeof b3vShakeAt==='function'?b3vShakeAt(t):null; if(vsk) gfx.translate(vsk.x,vsk.y);
  const cam=typeof b3sdCam==='function'?b3sdCam(t):null; if(cam) { gfx.translate(cam.fx,cam.fy+cam.dy); gfx.scale(cam.z,cam.z); gfx.translate(-cam.fx,-cam.fy); }   // sundaestack1: a move's camera push about the mover and its short tug (engine/b3-sundae.js)   // movebench4: a move's own screen shake (timing.shake, engine/b3-vfx.js)
  const pch=typeof b3xCam==='function'?b3xCam(t):null; if(pch) { gfx.translate(pch.fx,pch.fy); gfx.scale(pch.z,pch.z); gfx.translate(-pch.fx,-pch.fy); }
  const fcm=typeof b3fCamAt==='function'?b3fCamAt(t):null; if(fcm) { gfx.translate(fcm.fx,fcm.fy); gfx.scale(fcm.z,fcm.z); gfx.translate(-fcm.fx,-fcm.fy); }   // animpace1b: the effects kit's camera (a preset's push-in, the slow drift of a held part)   // polishloop1: a move's camera punch-in (engine/b3-stage.js, the polish kit)
  const bg=bgImage((B3.cfg&&B3.cfg.bg)||'pond');
  if(bg&&bg.complete&&bg.naturalWidth) { const sm=gfx.imageSmoothingEnabled; gfx.imageSmoothingEnabled=true; gfx.imageSmoothingQuality='high'; gfx.drawImage(bg,0,0,576,324); gfx.imageSmoothingEnabled=sm; }
  else rect(0,0,576,324,'#14141c');
  if(!F||!V||B3.artWait) { gfx=ctx; return; }
  const solo=typeof b3gSoloKey==='function'?b3gSoloKey(t):null;   // sundaestack1: a solo dim covers the family members who are not acting, so they are drawn first, under it
  if(typeof b3gDrawBack==='function') b3gDrawBack(t);
  if(solo) { const main=gfx,cv=main.canvas,o=B3P.soloCv||(B3P.soloCv=document.createElement('canvas')); if(o.width!==cv.width||o.height!==cv.height) { o.width=cv.width; o.height=cv.height; }
    const oc=o.getContext('2d'); oc.setTransform(1,0,0,1,0,0); oc.clearRect(0,0,o.width,o.height); oc.setTransform(main.getTransform()); oc.imageSmoothingEnabled=main.imageSmoothingEnabled;
    try { gfx=oc; for(const u of F.party) if(u.key!==solo) b3vUnit(u.key,t,tt=>b3DrawMember(u,tt,false)); } finally { gfx=main; }
    oc.setTransform(1,0,0,1,0,0); oc.globalCompositeOperation='source-atop'; oc.globalAlpha=Math.min(.95,b3gDimAt(t)); oc.fillStyle='#02030a'; oc.fillRect(0,0,o.width,o.height); oc.globalAlpha=1; oc.globalCompositeOperation='source-over';
    main.save(); main.setTransform(1,0,0,1,0,0); main.drawImage(o,0,0); main.restore(); }   // movestage2: the set piece's dim over the backdrop
    // What lies on a side's floor (hazards): a sheen under that side's feet and a tag in the top corner on that side.
  for(const h of V.haz||[]) { const H=B3_HAZARDS[h.id],foe=h.side==='foe',L=foe?F.foes.filter(f=>!V.u[f.key].ko&&f.row!=='back'):[];
    gfx.globalAlpha=.3+.08*Math.sin(t*3);
    if(foe) for(const f of L) { const P=B3P.foe[f.key]; if(P) ellipse(P.px,P.py+1,P.def.sprite[0].length*P.sc*.62,7,H.color); }
    else for(const u of F.party) { const hm=b3PartyHome(u); ellipse(hm.cx,hm.base,34,6,H.color); }
    gfx.globalAlpha=1; b3Text(H.short+(h.uses<90?' x'+h.uses:''),foe?70:500,14,H.color,2); }
  if(typeof b3rDrawHalo==='function') b3rDrawHalo(t);   // turnhalo1: the turn halo on the floor, under every character (engine/b3-radial.js)
  // vfxfight1 (engine/b3-vfx.js): a library effect is drawn at its own layer's point: the ones on the floor and the ones standing behind the units come first.
  b3vDraw('ground_decal',t); b3vDraw('behind_units',t);
  // Enemies, back to front.
  for(const f of F.foes.filter(f=>B3P.foe[f.key]).sort((a,b)=>B3P.foe[a.key].py-B3P.foe[b.key].py)) b3vUnit(f.key,t,tt=>b3DrawFoe(f,tt));   // hitstop1: b3vUnit holds a unit at the hit for its hit stop   // an add shows once its `summon` beat has played
  // Party, back to front: by where each member's feet stand (lineup2: two slanted lines, so slot order is no longer up-screen to down-screen), slot order on a tie. lambyhug3: a mover who has stepped out of the line is drawn after every member who has not, so she is never behind an ally.
  for(const u of F.party.map(u=>[b3PartyHome0(u).base,u,(typeof b3sdStepDx==='function'&&b3sdStepDx(u.key,t))||(typeof B3G!=='undefined'&&B3G.run&&B3G.run.lift===u.key&&B3G.run.end==null)?1:0]).sort((a,b)=>a[2]-b[2]||a[0]-b[0]||a[1].slot-b[1].slot).map(e=>e[1])) if(!solo||u.key===solo) { b3vUnit(u.key,t,tt=>b3DrawMember(u,tt)); if(typeof b3gDrawAfter==='function') b3gDrawAfter(u.key,t); }   // polishloop3d: the mover layer, between him and whoever stands in front
  b3vDraw('unit_overlay',t);   // vfxfight1: bursts, badges, shields and heals, over the units that stand behind them
  // Things in flight and bursts.
  for(const e of B3P.fx) {
    const q=(t-e.t0)/e.dur; if(q<0) continue;
    if(e.kind==='proj'&&q<=1&&typeof b3fDrawProj==='function') b3fDrawProj(e,q);   // animpace1b: a painted light with fading copies behind it (engine/b3-fxkit.js), not a ball drawn in code
  }
  if(typeof b3gDrawFront==='function') b3gDrawFront(t);   // movestage2: props, flying things, glows and words of a stage row
  b3vDraw('foreground_sweep',t);   // vfxfight1: waves, beams, vehicles and projectiles that cross the whole field
  b3vDraw('screen_lighting',t);   // vfxfight1: dims, spotlights and the moon: over the whole field, under the numbers and the big words
  if(typeof b3xDrawOver==='function') b3xDrawOver(t);   // polishloop1: an impact frame over the whole field
  gfx=ctx;
}
function b3DrawFoe(f,t) {
  const L=B3P.foe[f.key],A=B3P.fa[f.key],vu=B3.view.u[f.key],def=L.def,R0=def.sprite,FR=def.frames,sc=L.sc;
  const dying=A.die!=null,dc=dying?b3cGet(f.id,'die',9000):null;   // a defeated clip plays out, then the monster fades (engine/b3-clips.js)
  const dq=dying?(dc?Math.max(0,Math.min(1,(t-A.die-dc.dur/1000)/.4)):Math.min(1,(t-A.die)/.9)):0;
  if(dq>=1) return;
  const look=b3Look(f),hov=look.hover||0;
  let lq=0,lp=0; if(A.lunge) { lp=(t-A.lunge.t0)/A.lunge.dur; if(lp>=1) A.lunge=null; else lq=Math.sin(Math.PI*lp); }
  const fl=!dying&&vu.st.includes('flustered');
  const hurt=dying||fl||t<A.hurtUntil,holding=!fl&&t<A.hold;
  let R=R0;
  if(FR) { if(A.lunge&&FR.attack.length) R=FR.attack[Math.min(FR.attack.length-1,Math.floor(lp*FR.attack.length))]; else if(hurt&&FR.hurt) R=FR.hurt; else if(holding&&FR.attack.length) R=FR.attack[0]; }
  const cr=b3cFoeFrame(f,A,vu,t),CFr=cr?cr.fr:null;   // a clip picture, when this monster has one for what it is doing and it is loaded
  if(CFr) R=CFr;
  const w=R[0].length*sc,h=R.length*sc,sw=R0[0].length*sc;
  const bob=hov&&!dying?Math.round(Math.sin(t*3+f.slot*1.7)*2)-hov:0,breath=dying||hov||CFr||msStateClip(f.id,'idle')?0:(.5+.5*Math.sin(t*1.7+f.slot*1.7))*.008;   // wanch1: no code breath for a fighter with an idle video (its breathing is in the video)
  const dx=A.lunge?(A.lunge.tx-L.px-sw*.5)*lq:0,dy=A.lunge?(A.lunge.ty-L.py)*lq-lq*10:0;
  const shake=t<A.shakeUntil?rand(-4,4):0,lean=holding&&!A.lunge&&!CFr?8:0,sway=fl&&!shake&&!CFr?Math.round(Math.sin(t*4.5+f.slot)*2):0;
  const x=Math.round(L.px-w/2+dx+shake-lean+sway),y=Math.round(L.py-h+bob+dy-(dc?0:dq*30));
  if(!dying||dc) ellipse(L.px+dx,L.py-1+(A.lunge?(A.lunge.ty-L.py)*lq:0),sw*.48*(hov?.8:1),Math.max(4,sc*2),hov?'rgba(30,50,40,.22)':'rgba(30,50,40,.3)');
  const flash=dying&&!dc&&dq>.1,alpha=(1-dq)*(A.born!=null?Math.min(1,(t-A.born)/.5):1);
  const SO=typeof b3gFoeOffset==='function'?b3gFoeOffset(f.key,t):null;   // movestage2: pushed back or squashed by a stage row
  if(SO) { gfx.save(); gfx.translate(L.px+SO.dx,L.py+(SO.dy||0)); gfx.scale(SO.sx||1,SO.sq); gfx.translate(-L.px,-L.py); drawSprite(R,def.pal,x,y,sc,{flash,alpha}); gfx.restore(); }
  else if(breath&&!A.lunge&&!shake&&!holding&&!fl&&!CFr) { gfx.save(); gfx.translate(L.px,L.py); gfx.scale(1,1+breath); gfx.translate(-L.px,-L.py); drawSprite(R,def.pal,x,y,sc,{flash,alpha}); gfx.restore(); }
  else drawSprite(R,def.pal,x,y,sc,{flash,alpha});
  if(dying) return;
  // The HP meter, Composure pips, Pet Peeves, wind-up and statuses are the plates' (b3port3: engine/b3-book.js b3RenderPlates), not drawn on the field.
  const top=L.py-R0.length*sc+bob;
  // Stars circle a Flustered monster's head.
  if(fl) for(let k=0;k<3;k++) { const a=t*3.4+k*2.094,xx=L.px+Math.cos(a)*sw*.3,yy=top+2+Math.sin(a)*4; rect(Math.round(xx)-2,Math.round(yy)-2,5,5,'#141a22'); rect(Math.round(xx)-1,Math.round(yy)-1,3,3,k%2?'#fff1cb':'#ffe27a'); }
}
// ---------- The dodge slide (wanch2a: the painted body states are gone; Tom, Grace, Rose and Deedee are videos only, B3_VIDEO_ONLY) ----------
// A dodge with no video of its own slides the fighter's standing video out, holds and slides it home (b3cStandIn shows the video).
// Numbers are battle seconds and battle pixels; +x is away from the monsters.
const B3_DODGE={out:14,hop:6,t1:.14,hold:.1,back:.2,dur:.44};
const b3Ease=q=>{ q=Math.max(0,Math.min(1,q)); return q*q*(3-2*q); };
function b3Slide(P,e) { const o=e<P.t1?b3Ease(e/P.t1):e<P.t1+P.hold?1:1-b3Ease((e-P.t1-P.hold)/P.back); return {dx:P.out*o,hop:P.hop&&e<P.t1?P.hop*Math.sin(Math.PI*e/P.t1):0}; }
// Three stars circle a head (the look of a Flustered monster).
function b3Stars(cx,top,sw,t) { for(let k=0;k<3;k++) { const a=t*3.4+k*2.094,xx=cx+Math.cos(a)*sw*.3,yy=top+2+Math.sin(a)*4; rect(Math.round(xx)-2,Math.round(yy)-2,5,5,'#141a22'); rect(Math.round(xx)-1,Math.round(yy)-1,3,3,k%2?'#fff1cb':'#ffe27a'); } }
// A knocked-out fighter who is not video-only and has no knock-out video. koE is the time since the fall.
function b3KoDraw(u,sp,cx,base,t,koE) {
  const e=koE,frame=e<.16?sp.idle:koFrame(sp),w=frame[0].length*sp.scale,h=frame.length*sp.scale;
  const sink=e<.16?Math.round(e/.16*8):-Math.round(Math.max(0,Math.sin(Math.min(1,(e-.16)/.3)*Math.PI))*5);
  ellipse(cx,base-1,w*.3,5,'rgba(47,73,54,.34)');
  drawKnockedOut({id:u.id},u.slot,sp,frame,cx-w/2,base+sink-h,cx,base+sink,e,t,{flash:0});
}
// Is this family member (by key) standing in a guard video right now?
function b3GuardShown(key) { const u=b3Unit(B3.F,key); return !!(u&&b3cGuardClip(u)&&b3cGuarding(u)); }
function b3DrawMember(u,t) {
  if(typeof b3t0Draw==='function'&&b3t0Draw(u,t)) return;   // tier0std1: a Tier 0 state of this member's Vibe (hit, dodge, ko2, levelup) is drawn from their keyframe picture
  const sp=b3Sp(u),home=b3PartyHome(u),vu=B3.view.u[u.key],A=B3P.body[u.key];
  let cx=home.cx,base=home.base,fk=B3_BODY.idle,flash=false,hop=0,CF=null;
  if(vu.ko) {
    const KF=b3cMemberFrame(u,vu,t,A);   // a knock-out clip plays once and its last picture is held (engine/b3-clips.js)
    if(KF) { const w=KF[0].length*sp.scale,h=KF.length*sp.scale,ft=feetOf(KF);
      ellipse(cx+ft.dx*sp.scale,base-1,Math.max(ft.w*sp.scale*.62,w*.3),5,'rgba(47,73,54,.34)'); drawSprite(KF,sp.pal,Math.round(cx-w/2),Math.round(base-h),sp.scale,{flash:0}); return; }
    if(b3cVideoOnly(u)) {   // idea-tomgrace: no knock-out video yet, so the hit video's deepest wince, dimmed, with stars; nothing painted
      const KS=b3cKoStandIn(u,t,A&&A.kind==='ko'?t-A.t0:9); if(!KS) return;
      const w=KS[0].length*sp.scale,h=KS.length*sp.scale,ft=feetOf(KS);
      ellipse(cx+ft.dx*sp.scale,base-1,Math.max(ft.w*sp.scale*.62,w*.3),5,'rgba(47,73,54,.34)');
      gfx.globalAlpha=.6; drawSprite(KS,sp.pal,Math.round(cx-w/2),Math.round(base-h),sp.scale,{flash:0}); gfx.globalAlpha=1; b3Stars(cx,base-h,w,t); return; }
    b3KoDraw(u,sp,cx,base,t,A&&A.kind==='ko'?t-A.t0:9);
    return;
  }
  const low=vu.hp/vu.maxHp<=B3_RULES.lowHp,cheer=B3P.cheer||B3P.cheerKey===u.key,lvOn=!!(B3P.lv&&B3P.lv.key===u.key&&!vu.ko);   // cheerKey: a test cheers one fighter; lvOn (levelup1): this person's turn in the victory card's level-up sequence
  if(A&&A.kind!=='ko'&&t-A.t0>=A.dur) delete B3P.body[u.key];
  const B=B3P.body[u.key]; let bFade=0,bFrame=null;   // bbfix1: the dissolve of a move's last picture into the idle video
  if(B&&B.kind==='away') return;   // pairmove1: drawn inside the partner's two-person video for now
  if(B&&B.kind==='path') {
    const e=t-B.t0,K=B.keys; let i=0; while(i<K.length-2&&e>=K[i+1].t) i++;
    const a=K[i],b=K[i+1],q=Math.max(0,Math.min(1,(e-a.t)/Math.max(.001,b.t-a.t))),s=q*q*(3-2*q);
    cx=a.x+(b.x-a.x)*s; base=a.y+(b.y-a.y)*s; fk=q<1?a.f:b.f; if(b.hop) hop=Math.sin(q*Math.PI)*b.hop;
    if(fk===B3_BODY.dash) { const R=b3cGet(u.id,'run'); if(R) { CF=bclipLoopFrame(R,e*1000); if(b.x>a.x+1) CF=b3cMirror(CF); } }   // crossing the field: the run clip (it faces the monsters)
  } else if(B&&B.kind==='cmove') {
    // A move played by a clip: run over to the monster, play the clip where they stand, run home.
    const e=t-B.t0,cd=B.C.dur/1000,pd=B.pad!=null?B.pad:.12,ease=q=>{ q=Math.max(0,Math.min(1,q)); return q*q*(3-2*q); },R=b3cGet(u.id,'run');   // reservecard1: a part may hold its last picture for less than the usual .12 s (B.pad)
    if(e<B.T0) { const s=ease(e/B.T0); cx=home.cx+(B.jx-home.cx)*s; base=home.base+(B.jy-home.base)*s; if(B.slide) CF=b3cOnce(B.C,0); else if(R) CF=bclipLoopFrame(R,e*1000); else fk=B3_BODY.dash; }   // polishloop3b (rule E37): a slide glides on the part's first picture
    else if(e<B.T0+cd+pd) { if(B.blend>0&&e>=B.T0+cd+pd-B.blend) { bFade=1-(e-(B.T0+cd+pd-B.blend))/B.blend; bFrame=b3cMemberFrame(u,vu,t,null); } cx=B.jx+(B.dx1!=null?(B.dx0!=null?B.dx0:B.dx1)+(B.dx1-(B.dx0!=null?B.dx0:B.dx1))*Math.max(0,Math.min(1,(e-B.T0)/Math.max(.01,cd))):0)+(typeof b3sdStepDx==='function'&&!B.T0&&!B.back?b3sdStepDx(u.key,t):0); base=B.jy+(typeof b3sdStepDy==='function'&&!B.T0&&!B.back?b3sdStepDy(u.key,t):0);   // icfinisher1: a mover who stepped out of the line plays her clip there
      CF=b3cOnce(B.C,(e-B.T0)*1000); }
    else { const s=ease((e-B.T0-cd-pd)/Math.max(.01,B.back)); cx=B.jx+(home.cx-B.jx)*s; base=B.jy+(home.base-B.jy)*s; if(B.back&&s<1) { if(B.slide) CF=b3cOnce(B.C,Math.max(0,cd*1000-1)); else if(R) CF=b3cMirror(bclipLoopFrame(R,e*1000)); else fk=B3_BODY.dash; } }
  } else if(B&&B.kind==='pose') fk=B.f;
  else if(B&&B.kind==='hit'&&B.guard) { const e=t-B.t0; cx+=Math.round(7*Math.sin(Math.min(1,e/B.dur)*Math.PI)*(1-e/B.dur)*2); }   // braced in the guard video: pushed back half a step, feet sliding home
  else if(B&&B.kind==='hit') { fk=B3_BODY.hit; const e=t-B.t0; if(e<.25) cx+=rand(-4,4); }   // animpace1b: no white blink on the person hit: the painted burst of the hit is on them (b3fHit)
  else if(B&&B.kind==='dodge') { const m=b3Slide(B3_DODGE,t-B.t0); fk=B3_BODY.windup; cx+=m.dx; hop=m.hop; }
  else if(lvOn) { fk=B3_BODY.idle; hop=0; }   // levelup1: standing (the level-up video, or the idle loop when they have none) inside the glow, not the cheer hop
  else if(cheer) { fk=B3_BODY.victory; hop=Math.abs(Math.sin(t*6+u.slot))*16; }
  else if(low) fk=B3_BODY.low;
  // A clip, when one shows this state and is loaded: idle and guard loops, a hit, a dodge, a give or cast, the victory (engine/b3-clips.js).
  if(!CF&&!(B&&(B.kind==='path'||B.kind==='cmove'||B.kind==='pose'||(B.kind==='hit'&&!(B.guard&&b3cGuardClip(u)))))&&!(low&&!cheer)) CF=b3cMemberFrame(u,vu,t,B);
  if(CF&&cheer&&!B) hop=0;
  // idea-tomgrace: a video-only member never shows a painted frame. A reaching pose or the strike of a move plays their give video from its
  // start, anything else (a dodge, low HP, a hit or a move whose video is not loaded) their idle, guard or victory video. None loaded: not drawn.
  const VO=b3cVideoOnly(u);
  if(VO&&!CF) { let reach=false,r0=B?B.t0:t;
    if(B&&B.kind==='pose') reach=B.f===B3_BODY.strike||B.f===B3_BODY.give||B.f===B3_BODY.cast;
    else if(B&&B.kind==='path'&&fk===B3_BODY.strike) { const K=B.keys,e=t-B.t0; let i=0; while(i<K.length-2&&e>=K[i+1].t) i++; while(i>0&&K[i-1].f===B3_BODY.strike) i--; reach=true; r0=B.t0+K[i].t; }
    CF=b3cStandIn(u,vu,t,reach,r0); fk=B3_BODY.idle; }
  if(VO&&!CF) return;
  const frame=CF||sp[fk]||sp.idle,w=frame[0].length*sp.scale,h=frame.length*sp.scale,ft=feetOf(frame);
  if(lvOn) b3LvGlow(cx,base,h,t,false);
  if(!(typeof b3rHaloUnder==='function'&&b3rHaloUnder(u))) ellipse(cx+ft.dx*sp.scale,base-1,Math.max(ft.w*sp.scale*.62,w*.3),5,'rgba(47,73,54,.34)');   // radialfix4: no ground shadow over the turn halo
  if(typeof b3gHopOf==='function') hop+=b3gHopOf(u.key,t);   // sharesiesback2: a stage step's hop
  const x=Math.round(cx-w/2),y=Math.round(base-h-hop);
  B3P.at[u.key]={cx:Math.round(cx),base:Math.round(base),h:Math.round(h),top:Math.round(y)};   // vfxfight1: where a library effect lands on this member
  const idle=fk===B3_BODY.idle&&!CF&&!msStateClip(u.id,'idle'),breath=idle?(.5+.5*Math.sin(t*1.7+u.slot*1.3))*.008:0;
  activeKneelCut=frame===sp.kneel&&!sp.noShift?Math.round(sp.idle.length*.62):0;
  if(bFade>0) { const UF=bFrame||(VO?b3cStandIn(u,vu,t,false,t):null); if(UF) { const uw=UF[0].length*sp.scale,uh=UF.length*sp.scale; drawSprite(UF,sp.pal,Math.round(cx-uw/2),Math.round(base-uh-hop),sp.scale,{flash}); gfx.globalAlpha=Math.max(0,Math.min(1,bFade)); } else bFade=0; }   // bbfix1: the idle under, the move's last picture fading out over it
  const GA=!bFade&&typeof b3gGhostA==='function'?b3gGhostA(u,t):1; if(GA<1) gfx.globalAlpha=GA;   // bait1: a hidden mover is drawn see-through
  const SO=GA<1?{flash,alpha:GA}:{flash};   // bait2: drawSprite sets its own alpha, so the see-through goes in its options
  const MT=(typeof b3hgMemberTf==='function'?b3hgMemberTf(u.key,t):null)||(typeof b3wpMemberTf==='function'?b3wpMemberTf(u.key,t):null)||(typeof b3gMemberTf==='function'?b3gMemberTf(u.key,t):null);   // whoopee1 (the Whoopee blast's lean) and lambyhug1: the Group Hug's cozy squeeze and wind lean, about the feet
  if(typeof b3fTrail==='function') b3fTrail(u.key,frame,sp.pal,x,y,sp.scale,t);   // animpace1b: afterimages of a fast part (the person's own last pictures, fading), behind them
  if(MT) { gfx.save(); gfx.translate(cx,base); gfx.transform(MT.sx,0,MT.k*MT.sy,MT.sy,0,0); gfx.translate(-cx,-base); drawSprite(frame,sp.pal,x,y,sp.scale,SO); gfx.restore(); }
  else if(breath) { gfx.save(); gfx.translate(cx,base); gfx.scale(1,1+breath); gfx.translate(-cx,-base); drawSprite(frame,sp.pal,x,y,sp.scale,SO); gfx.restore(); }
  else drawSprite(frame,sp.pal,x,y,sp.scale,SO);
  if(bFade>0||GA<1) gfx.globalAlpha=1;
  if(lvOn) b3LvGlow(cx,base,h,t,true);
  activeKneelCut=0;
}
// levelup1 (Tom 2026-12-05 22:39): one family member's turn in the victory card's level-up sequence. b3LvBegin starts it (their level-up video plays from its first picture, or their idle loop shows when they have none),
// b3LvEnd stops it; `dur` is how long their turn lasts, which the card's sequence keeps up to date. The glow is drawn by the game around them, never a picture and never in the video (CLAUDE.md "No painted poses in battle"):
// a warm halo behind, then three rings rising off the ground and a few sparkles in front, fading in over .3 s and out over the last .45 s.
function b3LvBegin(key,id,dur) { B3P.lv={key,id,t0:B3P.t,at:null,dur:dur||B3_LEVELUP_GLOW}; return B3P.lv; }
function b3LvEnd() { B3P.lv=null; }
function b3LvGlow(cx,base,h,t,front) {
  const L=B3P.lv; if(!L) return;
  const e=Math.max(0,t-L.t0),d=Math.max(.6,L.dur||B3_LEVELUP_GLOW),k=Math.min(1,e/.3,Math.max(0,(d-e)/.45)); if(k<=0) return;
  gfx.save();
  if(!front) {
    const cy=base-h*.5,r=h*.95,g=gfx.createRadialGradient(cx,cy,r*.1,cx,cy,r);
    g.addColorStop(0,'rgba(255,236,150,'+(.8*k)+')'); g.addColorStop(.55,'rgba(255,214,102,'+(.4*k)+')'); g.addColorStop(1,'rgba(255,214,102,0)');
    gfx.fillStyle=g; gfx.fillRect(cx-r,cy-r,r*2,r*2);
  } else {
    gfx.lineWidth=2;
    for(let i=0;i<3;i++) { const q=((e*.9+i/3)%1),a=(1-q)*k; gfx.globalAlpha=a*.85; gfx.strokeStyle='#fff1b0';
      gfx.beginPath(); gfx.ellipse(cx,base-q*h*.95,h*.2+q*h*.06,h*.05,0,0,Math.PI*2); gfx.stroke(); }
    for(let i=0;i<7;i++) { const q=((e*.6+i*.143)%1),a=Math.sin(q*Math.PI)*k,x=cx+Math.sin(i*2.4+e*1.5)*h*.28,y=base-q*h*1.05,r=2+((i*3)%3);
      gfx.globalAlpha=a; gfx.fillStyle=i%2?'#fff':'#ffe27a'; gfx.fillRect(Math.round(x-r),Math.round(y-1),r*2,2); gfx.fillRect(Math.round(x-1),Math.round(y-r),2,r*2); }
  }
  gfx.restore();
}
// Nothing is drawn over a family member on the canvas (b3look): whose turn it is shows on the turn bar and their card; the aim ring and arrow are the scene's marks (engine/b3-book.js b3RenderMarks).
