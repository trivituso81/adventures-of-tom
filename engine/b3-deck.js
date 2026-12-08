'use strict';
// engine/b3-deck.js: Battle 3's screen (build battleux1, plan claude/battleux-plan.md section 3).
// One list of moves, "the deck" (drawn by b3RenderList in engine/b3-book.js, the storybook list). The first tap on a move highlights it, a tap on the highlighted
// move uses it, on every device (no Use button). A tap on a monster or a family member aims the highlighted move; it never uses it.
// What the move does is the list's scroll and the plates (engine/b3-book.js). The words this screen adds live in data/b3-ux-words.js (B3_KIND, B3_SIZE,
// B3_FORECAST, B3_RUCKUS); a move's one plain line is its `short` field in data/b3-kit-*.js. Layout: b3-deck.css, scoped to #battle.v3.
// State: B3.deck (the entries), B3.sel (the highlighted entry), B3.aimK (the aimed option's key), B3.look (a monster shown on its plate that
// is not the target), B3.sheet (a unit whose full list is open), B3.note (a line in the caption box: a reason or a story tip), B3.say (the log line).
// B3.ui is 'busy' (a move or monster plays), 'deck' (the player picks) or 'done' (CONTINUE).
// b3look (claude/b3look-plan.md): the menu's look, and every fact in one place. A part marked class "dx" is a detail: b3-deck.css shows it only
// while DETAILS is on (#b3-app.det); a part marked "nd" shows only while it is off. Tones on chips: good (green), bad (coral), gold; flavor colors
// on the flavor circles; nothing else is colored.

const bxW=(s,o)=>String(s).replace(/\{(\w+)\}/g,(m,k)=>o&&o[k]!=null?o[k]:'');
const bxFace=u=>{ const im=u.side==='foe'?btThumb(u.D&&u.D.art||u.id):btPortrait(u.id); return im?'<img alt="" src="'+im+'">':'<b class="bx-ph">'+btEsc(u.name.charAt(0))+'</b>'; };
const bxShare=u=>{ const v=B3.view&&B3.view.u[u.key]; return v?Math.max(0,v.hp)/v.maxHp:u.hp/u.maxHp; };

// ---------- Details: always off in a fight ----------
// deckfit2 (Tom 12-01): "because descriptions are displayed in selected state, we no longer have the need for the Details toggle at the top of the screen". The switch is gone
// from the tools; the highlighted move's scroll carries its description. The menu's own "Show skill descriptions" (M2_DET_KEY, engine/m2-vibes.js) is not touched.
function b3Details() { return false; }

// ---------- Building the deck ----------
// Entries: {id, S, ruckus, P, name, grp, can:{ok,why}, cost, opts, rec}. opts are the choices of who it reaches (b3Options; for a Ruckus move, the monsters).
function b3DeckBuild() {
  const F=B3.F,u=B3.actor,out=[]; if(!u) return out;
  const free=b3Granted()===u,rc=b3Rec();
  // battlecmd1: both Combos are always in the deck (the Combo list shows why one cannot be used yet); `menu` says which list an entry is in.
  if(!free) for(const k of ['double','full']) {
    const P=b3RuckusPlan(F,u,k);
    out.push({id:'ruckus:'+k,ruckus:k,P,S:null,name:P.title?(typeof b3SkinTitle==='function'?b3SkinTitle(u.id,P.partner.id,P.rank,P.title):P.title):b3RuckusName(k),grp:'ruckus',menu:'combo',can:P.ok?{ok:true,why:''}:{ok:false,why:P.why},cost:0,opts:P.ok?P.foeOpts:[],rec:!!(rc&&rc.skill==='ruckus:'+k)});
  }
  for(const base of b3Skills(F,u)) {
    // v12overpep: a Core Skill with Overpep open carries `ov` ({why: '' when it can be turned on, on, cost}); with the pill on, the entry is the Overpepped Skill (same id, `over:true`).
    const ovOpen=!free&&b3OverOpen(u,base),ovWhy=ovOpen?b3OverWhy(F,u,base):'',ovOn=ovOpen&&!ovWhy&&B3.over===base.id,S=ovOn?b3ForkFor(u,b3OverDerive(B3_SKILLS[base.id])):base;   // v12ledger: the Overpep row comes from the plain Skill, with the fork path on top
    const opts=b3Options(F,u,S),can=b3CanUse(F,u,S);
    out.push({id:S.id,S,over:ovOn,ov:ovOpen&&!b3RecOn()?{why:ovWhy,on:ovOn,cost:base.pep+B3_RULES.overpep.pep}:null,name:S.name,grp:S.id==='pick_me_up'?'any':u.pocketSkills&&u.pocketSkills.includes(S.id)?'pocket':S.slot==='basic'?'basic':'main',menu:'moves',
      can:can.ok&&!opts.length?{ok:false,why:B3_FORECAST.noTarget}:can,cost:b3Cost(F,u,S),opts,rec:!!(rc&&rc.skill===S.id)});
  }
  if(!free&&typeof b3ItemEntries==='function') out.push(...b3ItemEntries(F,u));   // battlecmd1: the Items list (engine/b3-command.js)
  return out;
}
// The move a key press highlights first when nothing is highlighted (a turn opens with no move highlighted, deckfit2): the recommended move (Rose Mode),
// else the Basic, else the first row (a free Skill's list has no Basic).
function b3DeckStart() {
  // battlecmd1: the first highlight of the list on screen (the move list from the command ribbons, and for the test hooks)
  const m=B3.menu&&B3.menu!=='cmd'&&B3.menu!=='run'?B3.menu:'moves',ok=e=>!e.menu||e.menu===m;
  let i=B3.deck.findIndex(e=>ok(e)&&e.rec); if(i<0) i=B3.deck.findIndex(e=>ok(e)&&e.grp==='basic'); if(i<0) i=B3.deck.findIndex(e=>ok(e)&&e.can.ok); if(i<0) i=B3.deck.findIndex(ok);
  return Math.max(0,i);
}
const b3Entry=()=>B3.deck&&B3.deck[B3.sel]||null;
// Every render asks the rules again what each move can do now (Pep, a Skill locked, the RUCKUS gauge full), keeping the highlight on the same move.
function b3DeckRefresh() {
  if(B3.ui!=='deck'||!B3.actor||battle.state!=='command') return;
  const id=B3.deck[B3.sel]&&B3.deck[B3.sel].id; B3.deck=b3DeckBuild();
  if(id==null) { B3.sel=-1; return; }   // nothing highlighted yet: it stays that way
  let i=B3.deck.findIndex(e=>e.id===id); if(i<0) { i=b3DeckStart(); b3AimDefault(B3.deck[i]); } B3.sel=i;
}
// The recommended move (difficulties with `recommend`: Rose Mode), asked once per turn.
const b3RecOn=()=>{ try { return !!b7Diff().recommend; } catch(e) { return false; } };
function b3Rec() {
  if(!B3.actor||!B3.F||battle.state!=='command'||!b3RecOn()) return null;
  const k=B3.actor.key+'|'+B3.F.clock+'|'+B3.F.turnLog.length+'|'+(B3.F.grant?1:0)+'|'+B3.F.ruckus;
  if(!B3.recC||B3.recC.k!==k) B3.recC={k,r:b3Recommend(B3.F,B3.actor)};
  return B3.recC.r;
}
// The Base Recovery of the highlighted move, for the ghost on the turn bar (b3MoveRec: a Quirk can shorten some moves).
function b3PreviewRecovery() {
  const u=B3.actor,e=b3Entry(); if(!u||battle.state!=='command') return null;
  if(!e) return b3MoveRec(B3.F,u,B3_SKILLS[u.basic]);
  if(e.ruckus) return e.P.ok?b3MoveRec(B3.F,u,e.P.parts[0].S):B3_RULES.recovery.basic;
  return b3MoveRec(B3.F,u,e.S);
}

// ---------- Aim (plan rule 3) ----------
// The options of the highlighted move that can be aimed at.
const b3AimOpts=e=>e?e.opts.filter(o=>!o.no):[];
// Where a move is aimed when it is highlighted: the monster with a Pet Peeve to it, else where this person last aimed this move, else the front
// monster; a heal at whoever is hurt most; anything else at the first family member.
function b3AimDefault(e) {
  B3.aimK=null; if(!e) return;
  const F=B3.F,u=B3.actor,os=b3AimOpts(e);
  if(!os.length) { B3.aimK=e.opts[0]?e.opts[0].key:null; return; }
  if(e.opts.length===1) { B3.aimK=e.opts[0].key; return; }
  if(os.some(o=>!o.ally)) {
    const fl=e.S?e.S.flavor:[],foes=os.filter(o=>!o.ally);
    let o=foes.find(x=>x.units.length===1&&fl.some(f=>b3Peeves(x.units[0]).includes(f)));
    if(!o) { const last=B3.last[u.key+'|'+e.id]; o=foes.find(x=>x.key===last); }
    if(!o) o=foes.find(x=>x.units[0].side==='foe'&&b3EffRow(F,x.units[0])==='front')||foes[0];
    B3.aimK=o.key; return;
  }
  const heals=e.S&&e.S.effects.some(x=>x.op==='heal'||x.op==='revive');
  B3.aimK=(heals?os.slice().sort((a,b)=>bxShare(a.units[0])-bxShare(b.units[0]))[0]:os[0]).key;
}
const b3AimOpt=()=>{ const e=b3Entry(); return e?(e.opts.find(o=>o.key===B3.aimK)||null):null; };
// Everyone the aim is on, for the picture's marker (engine/b3-play.js b3Draw): the keys of the aimed option's units.
function b3AimUnits() {
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck'||B3.look) return [];
  if(typeof b3itOn==='function'&&b3itOn()&&B3IT.stage==='browse'&&!(b3itCards())) return [];   // itemspanel1: browsing items marks nobody (an everyone item shows its previews on the cards instead)
  const all=typeof b3dtAimAll==='function'?b3dtAimAll():null; if(all) return all;   // doubleteam1: Super Double Team marks every monster
  const o=b3AimOpt(); return o?o.units.map(u=>u.key):[];
}
function b3AimStep(d) {
  const e=b3Entry(),os=b3AimOpts(e); if(!e||os.length<2) { b3Nope(); return; }
  const i=Math.max(0,os.findIndex(o=>o.key===B3.aimK));
  B3.aimK=os[(i+(d==='left'||d==='up'?os.length-1:1))%os.length].key; B3.look=null; B3.note=''; b3Sfx('move'); b3Render();
}

// ---------- What the highlighted move would do (engine/b3-preview.js, cached) ----------
// B3.pvNow: {ok, why, P, moved}. The turn bar reads P.bar and moved (engine/b3-ui.js b3RenderBar).
function b3PvCompute() {
  B3.pvNow=null;
  const u=B3.actor,F=B3.F,e=b3Entry(); if(!u||!F||battle.state!=='command'||B3.ui!=='deck'||!e) return;
  if(!e.can.ok) { B3.pvNow={ok:false,why:e.can.why,P:null,moved:{}}; return; }
  const o=b3AimOpt(),key=e.ruckus?(e.opts.length?B3.aimK:null):(o&&!o.no?o.key:undefined);
  if(key===undefined) { B3.pvNow={ok:false,why:o&&o.no?o.no:B3_FORECAST.noTarget,P:null,moved:{}}; return; }
  const ck=[e.id,e.over?1:0,key,u.key,F.clock,F.turnLog.length,F.ruckus,F.round,F.grant?1:0,u.pep].join('|');
  if(B3.pvC&&B3.pvC.k===ck) { B3.pvNow=B3.pvC.v; return; }
  const P=b3Preview(F,u,e.id+(e.over?'~op':''),key),v={ok:P.ok,why:P.why||'',P:P.ok?P:null,moved:{}};
  if(P.ok) for(const m of P.moves) if(!v.moved[m.tgt]) v.moved[m.tgt]={kind:m.kind,n:m.n}; else v.moved[m.tgt].n+=m.n;
  B3.pvC={k:ck,v}; B3.pvNow=v;
}
// What the highlighted move does to one unit it reaches. Kept: damage, knocks it out, BREAK, sets off, cancels, heals, shields, revives.
// Does the highlighted move hit a Pet Peeve where it is aimed? Other rows: does any monster have it as a Pet Peeve (b3Matchups).
function bxPeeve(x,sel,u) {
  if(!x.S) return false;
  if(sel&&B3.pvNow&&B3.pvNow.P) { const o=b3AimOpt(),P=B3.pvNow.P; return !!o&&o.units.some(t=>P.tgts[t.key]&&P.tgts[t.key].peeve); }
  return b3Matchups(B3.F,u,x.S).some(m=>m.peeve);
}
// The kind words beside the flavor circle, the menu's way: "Racket basic", "Clobber skill"; a Combo says who it is with.
function bxKind(x) {
  if(x.ruckus&&!x.P.partner) return B3_FORECAST.badge.combo;
  if(x.ruckus) return bxW(B3_FORECAST.skinWith,{name:b3RuckusName(x.ruckus),p:x.P.partner.name});   // v12bonds: the name is the pair's Bond title, so the kind line says which spend it is and who with
  if(x.item) return B3_FORECAST.itCat[x.cat];
  const S=x.S,k=B3_KIND[S.slot==='cap'?'cap':S.id==='pick_me_up'?'revive':S.slot]||B3_KIND.s1;
  return S.flavor.map(f=>B3_FLAVORS[f].name).join(' and ')+' '+k;
}

// ---------- All details: the sheet is drawn by b3RenderSheet (engine/b3-book.js) ----------
function b3OpenSheet(key) {
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck'||!b3Unit(B3.F,key)) return false;
  B3.sheet=key; b3Sfx('move'); b3Render(); return true;
}
const b3SheetKeys=()=>[...B3.F.party,...b3Live(B3.F,'foe')].map(u=>u.key);

// ---------- Choosing ----------
function b3Nope(text) { b3Sfx('nope'); if(text) { B3.note=text; b3Say(text); } }
// Highlight a move (the first tap). It starts aimed (rule 3) and any unit shown on the plate is put away.
function b3Select(i) {
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck'||!B3.deck[i]) return;
  if(B3.over&&B3.deck[i].id!==B3.over) { B3.over=null; B3.deck=b3DeckBuild(); }   // v12overpep: the pill belongs to the move it was turned on for
  const e=B3.deck[i]; if(e.menu&&B3.menu!==e.menu) { B3.menu=e.menu; B3.cmdSel=B3_CMD.indexOf(e.menu); }   // battlecmd1: highlighting an entry opens its list (a Combo bar mark, the test hooks)
  B3.sel=i; B3.look=null; B3.note=''; B3.sheet=null; b3AimDefault(e); b3Sfx('move');
  const MC=e.S?msClipOf('move:'+e.S.id):null; if(MC) { b3cWant(MC,12000); b3cWant(b3cOf(B3.actor.id,'run'),12000); }   // start loading the move's clip while the player reads it
  if(e.S&&typeof b3gWarmMove==='function') b3gWarmMove('move:'+e.S.id);   // ownclips2: and the clips of every part of an assembled move
  if(e.S&&e.S.slot==='cap'&&B3.actor&&typeof B3G!=='undefined'&&B3G.A[B3.actor.id+'/bust']) B3C.need.set('stage_'+B3G.A[B3.actor.id+'/bust'].fk,performance.now()+12000);   // capbanner1: and the Capstone banner's bust
  b3Render();
}
// The second tap, Enter or A: use the highlighted move on its aim.
function b3Use() {
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck') return false;
  const e=b3Entry(),u=B3.actor; if(!e) { if(B3.deck.length) b3Select(b3DeckStart()); return false; }   // Enter or A with nothing highlighted highlights the first move
  if(!e.can.ok) { b3Nope(e.can.why); return false; }
  const o=b3AimOpt(),key=e.ruckus?(e.opts.length?B3.aimK:null):(o&&!o.no?o.key:undefined);
  if(key===undefined) { b3Nope(o&&o.no?o.no:B3_FORECAST.noTarget); return false; }
  if(e.opts.length>1&&key) B3.last[u.key+'|'+e.id]=key;
  b3Sfx('select'); B3.say=u.name+' uses '+e.name+'.';
  // v12overpep (spec 2.7): in Rose Mode the game Overpeps the starred move by itself when its rule holds; otherwise the pill decides.
  if(!e.ruckus&&!e.over&&e.rec&&e.S&&b3RecOn()&&b3RoseOver(B3.F,u,e.S)) { const rp=b3RosePick(B3.F,u,{skill:e.id,target:key}); if(rp.over) return b3Commit(rp.skill,rp.target); }
  return b3Commit(e.id+(e.over?'~op':''),key);
}
// The Overpep pill (spec 2.3): turns Overpep on or off for the highlighted move, for this one use. The aim starts again, since a wider Skill offers other choices.
function b3OverToggle() {
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck') return;
  const e=b3Entry(); if(!e||!e.ov) return;
  if(!e.over&&e.ov.why) { b3Nope(e.ov.why); return; }
  B3.over=e.over?null:e.id; b3Sfx('select'); b3DeckRefresh(); b3AimDefault(b3Entry()); b3Render();
}
// A tap on a move: highlight it, or use it when it is the highlighted one. Also the Battle Lab's hook (window.__LE.b3Pick).
function b3Pick(i) {
  if(B3.ui==='done') { b3Continue(); return; }
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck') return;
  if(i===B3.sel) b3Use(); else b3Select(i);
}
function b3Continue() {
  if(!B3.active||B3.ui!=='done'||B3.leaving) return;   // leaving: the victory card is already up, and its own Continue ends the fight (nowin1)
  b3Sfx('select'); const over=B3.F.over;
  if(B3.cfg.beforeEnd&&over==='win'&&!B3.leaving) { B3.leaving=true; B3.cfg.beforeEnd(over,()=>{ B3.leaving=false; b3End(over); }); } else b3End(over);   // beforeEnd: the story's victory card, shown over the fight before it closes
}
// A tap on a monster or a family member (the picture, a party card): aim the highlighted move there when it can be aimed there, else show that unit (a monster on its plate, a member as All details).
function b3TapUnit(t) {
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck'||!t) return;
  if(typeof b3itTap==='function'&&b3itTap(t)) return;   // itemspanel1: picking a target for an item
  if(B3.sheet) { B3.sheet=t.key; b3Sfx('move'); b3Render(); return; }
  const e=b3Entry(),os=e?e.opts:[]; let k=-1;
  if(os.length>1) { k=os.findIndex(o=>o.units[0]===t); if(k<0) k=os.findIndex(o=>o.units.includes(t)); }
  if(k>=0&&!os[k].no) { B3.aimK=os[k].key; B3.look=null; B3.note=''; b3Sfx('move'); b3Render(); return; }
  const why=k>=0?os[k].no:'';
  if(t.side!=='foe') { B3.look=null; B3.lookNo=''; B3.note=''; B3.sheet=t.key; b3Sfx('move'); b3Render(); return; }   // a member the move cannot aim at: her All details, as the mock's tapMem does
  B3.look=(B3.look===t.key&&!why)?null:t.key; B3.lookNo=why; B3.note=''; b3Sfx('move'); b3Render();
}
// Esc, B, X: close the sheet, else put away the monster shown on its plate. A free Skill's deck has no way out.
function b3Back() {
  if(B3.ui!=='deck'||battle.state!=='command') return;
  if(B3.sheet) { B3.sheet=null; b3Sfx('move'); b3Render(); }
  else if(B3.look) { B3.look=null; b3Sfx('move'); b3Render(); }
  else b3CmdBack();   // battlecmd1: out of a list, back to the command ribbons
}
// I and the pad's Y: the full list for the monster on the plate, else for the member whose turn it is.
function b3IKey() {
  if(B3.sheet) { b3Back(); return; }
  if(typeof b3dtDetails==='function'&&b3dtDetails()) return;   // doubleteam1: in the Double Team column the details key shows the tile's card
  if(B3.ui==='deck'&&B3.actor) b3OpenSheet(B3.look||B3.actor.key);
}

// ---------- Input: touch and mouse, keyboard, gamepad ----------
// Up and down (W, S) move the highlight, left and right (A, D) the aim, Enter or Space uses, 1 to 9 highlight a move, I the full list, Esc closes it.
// A gamepad's D-pad does the same, A uses, Y is the list and B closes. A sheet that is open takes the arrows to step through everyone.
function b3Dir(d) {
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck') return;
  if(B3.sheet) { const K=b3SheetKeys(),i=Math.max(0,K.indexOf(B3.sheet)); B3.sheet=K[(i+(d==='up'||d==='left'?K.length-1:1))%K.length]; b3Sfx('move'); b3Render(); return; }
  if(typeof b3itDir==='function'&&b3itDir(d)) return;   // itemspanel1: the Items panel's grid and target cycling
  if(b3CmdDir(d)) return;   // battlecmd1: the command ribbons and Run away?
  if(d==='up'||d==='down') { const L=b3MenuIdx(),n=L.length,k=L.indexOf(B3.sel); if(n) b3Select(L[k<0?(d==='up'?n-1:0):(k+(d==='up'?n-1:1))%n]); }
  else b3AimStep(d);
}
function b3A() {
  if(!B3.active) return;
  if(typeof B7!=='undefined'&&B7.card) { b7CloseCard(); return; }   // ntfix-ch13-b3-test: a victory card that holds for an item or a new move closes on Enter or A too, not only on a tap
  if(B3.ui==='done') { b3Continue(); return; }
  if(battle.state!=='command'||B3.ui!=='deck') return;
  if(B3.sheet) b3Back(); else if(typeof b3itA==='function'&&b3itA()) return; else if(!b3CmdA()) b3Use();
}
function b3Key(e) {
  const c=e.code,dirs={ArrowUp:'up',ArrowDown:'down',ArrowLeft:'left',ArrowRight:'right',KeyW:'up',KeyS:'down',KeyA:'left',KeyD:'right'};
  if(c==='KeyL') { if(!e.repeat) toggleLayout(); return; }
  if(c==='KeyF') { if(!e.repeat) b3Speed(); return; }
  B3.keys=true;
  if(c==='KeyI') { if(!e.repeat) b3IKey(); return; }
  if((c==='KeyQ'||c==='KeyE')&&typeof b3itTabKey==='function'&&b3itTabKey(c==='KeyE'?1:-1)) { e.preventDefault(); return; }   // itemspanel1: tabs
  const dg=/^(Digit|Numpad)([1-9])$/.exec(c);
  if(dg) { e.preventDefault(); if(!e.repeat&&B3.ui==='deck'&&battle.state==='command'&&!B3.sheet) { const n=Number(dg[2])-1; if(B3.menu==='cmd') { if(B3_CMD[n]) b3CmdPick(B3_CMD[n]); } else if(B3.menu!=='run') { const L=b3MenuIdx(); if(L[n]!=null) b3Select(L[n]); } } return; }
  if(dirs[c]) { e.preventDefault(); b3Dir(dirs[c]); }
  else if((c==='Enter'||c==='Space')&&!e.repeat) { e.preventDefault(); b3A(); }
  else if((c==='Escape'||c==='Backspace'||c==='KeyX')&&!e.repeat) { e.preventDefault(); b3Back(); }
}
function b3Pad(dir,dirEdge,A,B,Y) {
  if(Y) { B3.keys=true; b3IKey(); return; }
  if(dirEdge&&dir) { B3.keys=true; b3Dir(dir); }
  if(A) { B3.keys=true; b3A(); } else if(B) b3Back();
}
// The living enemy under a canvas point (its picture plus a little slack, and the HP bar under its feet).
function b3FoeAt(x,y) {
  let best=null,bd=1e9;
  for(const f of b3Live(B3.F,'foe')) {
    if(!B3P.foe[f.key]) continue;   // an add that has not walked in yet
    const p=b3FoeBox(f.key),pad=8;
    if(x<p.x-p.w/2-pad||x>p.x+p.w/2+pad||y<p.y-p.h-pad||y>p.y+22) continue;
    const d=Math.hypot(x-p.x,y-(p.y-p.h/2)); if(d<bd) { bd=d; best=f; }
  }
  return best;
}
// The family member standing under a canvas point (their body, a little wider than they are).
function b3MemberAt(x,y) {
  let best=null,bd=1e9;
  for(const u of B3.F.party) {
    const s=b3Spot(u.key),dx=Math.abs(x-s.x),w=22;
    if(dx>w||y<s.top-8||y>s.base+8) continue;
    if(dx<bd) { bd=dx; best=u; }
  }
  return best;
}
const b3UnitAt=(cx,cy)=>{ const q=btCanvasPt(cx,cy); if(!q||!q.inside) return null; return b3FoeAt(q.x,q.y)||b3MemberAt(q.x,q.y); };

(function b3Wire() {
  const app=$('b3-app'),cv=$('battle-canvas'); if(!app||!cv) return;
  // A pointer takes over from the keys. Patch the hint in place: rebuilding the rows here would replace the row under the finger before the click lands on it.
  app.addEventListener('pointerdown',()=>{ if(!B3.keys) return; B3.keys=false; if(!B3.active) return; app.classList.remove('keys'); const k=document.querySelector('#b3-list .keys'); if(k) k.remove(); },true);
  app.addEventListener('click',e=>{
    if(!B3.active) return;
    const tool=e.target.closest('[data-tool]');
    if(tool) { e.stopPropagation(); const k=tool.dataset.tool; if(k==='speed') b3Speed(); else if(k==='exit') b3Exit(); else if(k==='skip') b3SkipFight(); return; }
    if(e.target.closest('[data-done]')) { b3Continue(); return; }
    if(battle.state!=='command'||B3.ui!=='deck') return;
    if(e.target.closest('[data-close]')) { b3Back(); return; }
    // battlecmd1: the command ribbons, the list's Back tag and Run away?
    const cm=e.target.closest('#b3-list [data-cmd],#b3-rad [data-cmd]'); if(cm) { b3CmdPick(cm.dataset.cmd); return; }
    if(e.target.closest('#b3-list [data-back]')) { b3CmdBack(); return; }
    const rn=e.target.closest('#b3-run [data-run]'); if(rn) { if(rn.dataset.run==='go') b3RunAway(); else b3CmdBack(); return; }
    if(B3.menu==='run'||B3.menu==='cmd') { if(e.target.closest('#b3-list,#b3-run,#b3-rad')) return; }
    const sh=e.target.closest('[data-sheet]'); if(sh) { b3OpenSheet(sh.dataset.sheet); return; }
    if(e.target.closest('#b3-sheet')) return;
    if(e.target.closest('#b3-list [data-pen]')) { e.stopPropagation(); blSwitchTab(); return; }   // v12ledger: the MAIN / MINOR pennant
    const ovp=e.target.closest('#b3-list [data-over]'); if(ovp) { e.stopPropagation(); b3OverToggle(); return; }
    if(e.target.closest('#b3-rad [data-back]')) { b3CmdBack(); return; }   // radialmenu1 (engine/b3-radial.js)
    if(e.target.closest('#b3-rad [data-ovt]')) { e.stopPropagation(); b3RadOvToggle(); return; }   // radialmenu3: the Overpep switch
    const rov=e.target.closest('#b3-rad [data-over]'); if(rov) { e.stopPropagation(); b3OverToggle(); return; }
    const rmv=e.target.closest('#b3-rad [data-i]'); if(rmv) { b3RadTap(Number(rmv.dataset.i)); return; }   // radialmenu2: one tap uses the move (tap and hold opens its card)
    if(e.target.closest('#b3-rad .rcw')) { b3RadCloseCard(); return; }
    const mv=e.target.closest('#b3-list [data-i]'); if(mv) { b3Pick(Number(mv.dataset.i)); return; }
    const pc=e.target.closest('#b3-cards .pc[data-i]'); if(pc) { b3TapUnit(B3.F.party[Number(pc.dataset.i)]); return; }
    // enemyhud1: the +N chip opens the monster's panel; a tap on the panel closes it
    const hm=e.target.closest('#b3-strips [data-hudmore]'); if(hm) { B3.hudInfo=B3.hudInfo===hm.dataset.hudmore?null:hm.dataset.hudmore; b3RenderPlates(); return; }
    if(e.target.closest('#b3-strips [data-hudpanel]')) { B3.hudInfo=null; b3RenderPlates(); return; }
    const fp=e.target.closest('#b3-strips [data-foe]'); if(fp) { const t=b3Unit(B3.F,fp.dataset.foe); if(t) b3TapUnit(t); return; }
    const bp=e.target.closest('#b3-plate[data-foe]'); if(bp) { if(B3.look) b3OpenSheet(B3.look); return; }
  });
  // A tap on the picture: a monster or a family member.
  cv.addEventListener('click',e=>{ if(!B3.active) return; const t=b3UnitAt(e.clientX,e.clientY); if(t) b3TapUnit(t); });
  cv.addEventListener('pointermove',e=>{
    if(!B3.active||e.pointerType!=='mouse') return;
    cv.style.cursor=battle.state==='command'&&B3.ui==='deck'&&b3UnitAt(e.clientX,e.clientY)?'pointer':'';
  });
})();
