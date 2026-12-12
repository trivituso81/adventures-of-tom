'use strict';
// engine/b3-lab.js — the Battle Lab (ADMIN > BATTLE LAB, and battle-lab.html): SOLO, the test fights in data/b3-lab.js, VIBES AND RANKS.
// labsolo1 (Tom 2026-11-30): the old battle 2 Lab (boss fights, Chapter 1 review, clip tests, tryouts) is gone; every Lab fight is this battle.
// A Lab fight uses the Lab's own loadouts (engine/b3-menu.js b3LabBook: Main and Pocket Vibe, Quirks, Ranks, rows), set on
// BATTLE LAB > VIBES AND RANKS. The fight gets a copy, and a win pays its formation's Vibe Points into the Lab's book.
function b3Lab(i,opt) {
  const L=B3_LAB[i]; if(!L) return;
  const vp=(B3_FORMATIONS[L.formation]||{}).vp||0;
  const cfg=Object.assign({lab:true,party:L.party.slice(),reserve:L.reserve?L.reserve.slice():undefined,level:L.level,formation:L.formation,bg:L.bg,rows:L.rows,
    loadouts:JSON.parse(JSON.stringify(b3LabBook())),award:()=>b3LabAward(vp),onEnd:b3LabBack,ruckus:b3LabRuckus(),onRuckus:b3LabRuckusSave,bondRank:b3LabBond(),bag:b3LabBag()},opt||{});   // battlecmd1: the Lab's own bag (engine/b3-command.js)
  if(cfg.first) b3LabFirst(cfg);
  b3Start(cfg);
}
// "See it in a fight" (the Battle Guide's second button beside Play): index.html?go=new&i=<fight index in B3_LAB>&move=<skill id>   or   &act=<monster id>:<act id>.
// b3LabFirstOpt turns those two words into cfg.first; b3LabFirst makes the move usable on the first turn: its owner must be in the fight, the move's Vibe
// the Main Vibe (a Basic needs that; a Skill only needs Main or Pocket, so a Vibe already in the Pocket stays there) and that Vibe at the Rank that unlocks the move's slot.
// Nothing else changes: the rest of the loadouts are the Lab's book as it is. A request that does not fit the fight (owner or monster not in it) starts the fight plainly.
function b3LabFirstOpt(q) {
  if(!q) return null;
  if(q.move&&B3_SKILLS[q.move]&&B3_VIBES[B3_SKILLS[q.move].vibe]) return {first:{kind:'move',owner:B3_VIBES[B3_SKILLS[q.move].vibe].owner,move:q.move}};
  if(q.move&&B3_SKILLS[q.move]&&B3_SKILLS[q.move].common&&!B3_SKILLS[q.move].vibe) return {first:{kind:'move',owner:'tom',move:q.move}};   // pickmeup1: a shared move (Pick-Me-Up) belongs to no Vibe; Tom opens with it
  const a=String(q.act||'').split(':');
  if(a.length===2&&B3_FOES[a[0]]) return {first:{kind:'act',foe:a[0],act:a[1]}};
  return null;
}
function b3LabFirst(cfg) {
  const f=cfg.first;
  if(f.kind!=='move') return;
  const S=B3_SKILLS[f.move],V=S&&B3_VIBES[S.vibe];
  if(S&&S.common&&!S.vibe) { if(!cfg.party.includes(f.owner)) cfg.first=null; return; }   // pickmeup1: nothing to set in a Vibe for a shared move
  if(!V||!cfg.party.includes(V.owner)||!b3HasKit(V.owner)) { cfg.first=null; return; }
  const L=b3FixLoadout(V.owner,cfg.loadouts[V.owner]);
  if(S.slot==='basic'||(L.main!==V.id&&L.pocket!==V.id)) b3SetMain(V.owner,L,V.id);
  const need=b3SkillRank(S);
  if(b3VibeRank(L,V.id)<need) { L.vp[V.id]=B3_RULES.rankVp[need-1]; if(L.pool) L.pool.total=Math.max(L.pool.total,b3VibeTotal(V.owner,L)); }
  cfg.loadouts[V.owner]=L; cfg.keepLoadout=(cfg.keepLoadout||[]).concat(V.owner);
}
// The Super Tag Team gauge keeps its value between Lab fights (spec 2.10), on this device. A saved game keeps its own (stage 15 joins them).
const B3_RUCKUS_KEY='aot-b3-ruckus';
function b3LabRuckus() { try { const v=Number(JSON.parse(localStorage.getItem(B3_RUCKUS_KEY)||'0')); return v>0?Math.min(B3_RULES.ruckus.full,Math.round(v)):0; } catch(e) { return 0; } }
function b3LabRuckusSave(v) { try { localStorage.setItem(B3_RUCKUS_KEY,JSON.stringify(Math.round(v||0))); } catch(e) {} }
// v12bonds (spec 5.1): in a Lab fight every pair stands at one Bond rank, 1 to 3, set on the Battle Lab list (BOND RANK) and kept on this device. It starts at III so the Bond III beat and the
// strongest numbers show; a saved game's pairs are at the rank the story gave them (engine/b3-bond.js).
const B3_BOND_KEY='aot-b3-bond';
function b3LabBond() { try { const v=Math.round(Number(JSON.parse(localStorage.getItem(B3_BOND_KEY)||'3'))); return v>=1&&v<=3?v:3; } catch(e) { return 3; } }
function b3LabBondNext() { const v=b3LabBond()%3+1; try { localStorage.setItem(B3_BOND_KEY,JSON.stringify(v)); } catch(e) {} return v; }
// Leave the title screen and start Lab fight i.
function b3LabGo(i,opt) {
  sfx.select(); unlockAudio(); splash.active=false;
  const el=$('splash'); el.classList.add('out');
  setTimeout(()=>{ if(!splash.active) el.hidden=true; },450);
  b3Lab(i,opt||{});
}
// PROOF: GRACE'S GUARD (VIDEO) (wanproof, claude/video-battle-plan.md 4.5): Grace alone against one Mudling. Her guard is the Wan video
// grace_guard (kind guard, engine/b3-clips.js b3cGuardFrame) and, in this row only, her standing picture is that video's first picture,
// so the eye never sees a switch between two drawings. The rise plays once, the held guard loops, a braced hit nudges her back, the
// lowering plays once. Three rounds, then the list comes back. Nobody takes a turn; only this one clip is loaded for her.
const B3_PROOF={rounds:3,stand:1.6,hold:3.2,hit:.4,after:1.4,down:2.2};
function b3LabGuardProof(opt) {   // opt.manual: set the fight up and play nothing (tools/wanproof_test.py drives it)
  b3LabGo(0,{party:['grace'],formation:null,foes:[{id:'mudling',row:'front'}],seed:7,onEnd:()=>{ B3C.over=null; B3C.gs={}; b3LabBack(); }});
  const F=B3.F,t0=performance.now(),P=B3P,speed0=B7.speed; B7.speed=1;
  B3C.over={F,map:{grace:{guard:'grace_guard'}}}; B3C.gs={}; b3cWant('grace_guard',60000);
  const alive=()=>B3.active&&B3.F===F,U=()=>F.party.find(u=>u.id==='grace'),word=x=>b3Word('GRACE: '+x,'#fff1cb');
  const guard=on=>{ const u=U(); if(!u) return; if(on&&!u.st.guard_stance) b3AddStatus(F,u,'guard_stance',{n:3}); else if(!on&&u.st.guard_stance) b3EndStatus(F,u,'guard_stance'); b3ViewSync(); b3Render(); };
  const K=B3_PROOF,steps=[{fn:()=>{ guard(false); word('STANDING'); },sec:K.stand}];
  for(let r=0;r<K.rounds;r++) steps.push({fn:()=>{ word('GUARD'); guard(true); },sec:K.hold},
    {fn:()=>{ word('BRACED HIT'); P.body[U().key]={kind:'hit',guard:true,t0:P.t,dur:K.hit}; },sec:K.after},
    {fn:()=>{ word('GUARD DOWN'); guard(false); },sec:K.down});
  if(opt&&opt.manual) { B7.speed=speed0; return; }
  let i=0;
  const go=()=>{ if(!alive()) { B7.speed=speed0; return; }
    if(battle.state!=='command'||performance.now()-t0<2200||!bclipReady('grace_guard')) { setTimeout(go,150); return; }
    if(i>=steps.length) { B7.speed=speed0; b3Exit(); return; }
    const s=steps[i++]; s.fn(); setTimeout(go,s.sec*1000); };
  setTimeout(go,150);
}
// SOLO (labsolo1, Tom 2026-11-30: "make sure the Solo feature supports the newest battle system and animations"): one family member alone
// against The Big One, in this battle with its videos. Pick the fighter, then the Vibe: that Vibe is the Primary and the next one in the
// member's list the Secondary, both mastered, so every Skill of both is open and three picks reach every move. At every turn Pep is full and
// counters are full (b3SoloTurn), nobody in the family loses HP and The Big One never goes below 1 HP (engine/b3-core.js), so the
// fight goes on until EXIT, which comes back to the Vibe list.
const B3_SOLO={foe:'bigone',bg:'pond',level:2,order:['tom','grace','rose','amy','deedee','boppy','tnb','nara','justin','olivia']};
const b3SoloCast=()=>[...B3_SOLO.order,...Object.keys(B3_CAST).filter(id=>!B3_SOLO.order.includes(id))].filter(id=>b3HasKit(id));
// The loadout of a Solo fight: every Vibe mastered, `vibe` the Primary, the next Vibe the Secondary; the Quirks and row are the Lab's book's.
function b3SoloLoadout(id,vibe) {
  const vs=B3_CAST[id].vibes,M=b3MasterVp(),book=b3LabBook()[id]||b3NewLoadout(id,B3_RULES.labRank),vp={};
  for(const v of vs) vp[v]=M;
  const L={main:vibe,pocket:vs.length>1?vs[(vs.indexOf(vibe)+1)%vs.length]:null,pocket2:null,basic:null,quirks:book.quirks.slice(),vp,row:book.row||null};
  if(b3IsLate(id)) L.pool={total:M*vs.length,set:true};
  return L;
}
// labsolo2 (Tom 2026-11-30: "NOBODY TO USE THAT ON RIGHT NOW ... NOW I HAVE NO WAY OF TESTING ANIMATIONS"): a stand-in family member stands next to
// the fighter (Tom, or Grace when the fighter is Tom). The stand-in never takes a turn and never loses HP (engine/b3-core.js, b3-timeline.js);
// it is there so a move aimed at another family member (Suite Door Slide, NeeDoh Stretch Pass, Pace Partner Run...) has someone to land on.
const b3SoloPartner=id=>id==='tom'?'grace':'tom';
// polishloop1 (claude/studio/polish-loop.md section 7): `reel` true makes the fight a REEL: the fighter plays the Vibe's moves in order, one a turn (Basic, the four Skills, the Capstone),
// with sound, in the real game; then the fight is the player's, so any move can be played again. It is how Tom watches a whole Vibe once.
const b3ReelMoves=vibe=>{ const V=B3_VIBES[vibe]; return V?[V.basic,...V.skills].filter(s=>B3_SKILLS[s]&&!B3_SKILLS[s].soon):[]; };
function b3LabSolo(id,vibe,reel,moves,std) {
  splash.solo={id,vibe};
  const mate=b3SoloPartner(id),book=b3LabBook();
  b3LabGo(0,{party:[id,mate],reserve:undefined,formation:null,foes:[{id:B3_SOLO.foe,row:'front'}],level:B3_SOLO.level,bg:B3_SOLO.bg,rows:undefined,
    solo:true,loadouts:{[id]:b3SoloLoadout(id,vibe),[mate]:JSON.parse(JSON.stringify(book[mate]))},keepLoadout:[id],award:null,reel:reel?(moves&&moves.length?moves.slice():b3ReelMoves(vibe)):undefined,reelStd:!!(reel&&std),reelMore:!!(reel&&splash.reelQueue&&splash.reelQueue.length)});
}
// reellink1 (card c-reellink1, Tom 2026-12-11): ONE link plays a whole review reel (the links tools/studio/fal_dispatch.py prints when the work-in-progress cap is reached).
//   battle-lab.html?reel=std_<person>[&vibes=a,b,c]     a standard kit: for each of the person's Vibes (those named, else all), a Solo fight in which the fighter first shows
//                                                        the standard states one after another (guard up and down, hit, dodge, give, cast, knock-out and up again, victory,
//                                                        level up: b3StdShow), then plays the Vibe's moves in order; then the next Vibe
//   battle-lab.html?reel=batch_<id>&moves=m1,m2,...      a batch of custom moves: the moves named, in that order, each in a Solo fight of the Vibe it belongs to
// After the last one the fight is the player's. index.html?go=reel&i=<vibe id> still opens one Vibe's reel. Add &tier0=1 to see a review row of B3C_TIER0 (engine/b3-tier0.js).
function b3ReelPlan(name,extra) {
  const m=/^(std|batch)_(.+)$/.exec(String(name||'')),list=v=>String(v||'').split(',').map(s=>s.trim()).filter(Boolean); if(!m||typeof B3_VIBES==='undefined') return null;
  if(m[1]==='std') { const all=Object.keys(B3_VIBES).filter(v=>B3_VIBES[v].owner===m[2]),want=list(extra&&extra.vibes).filter(v=>all.includes(v)),V=want.length?want:all;
    return V.map(v=>({id:m[2],vibe:v,moves:b3ReelMoves(v),std:true})).filter(s=>s.moves.length); }
  const out=[];
  for(const sk of list(extra&&extra.moves)) { if(!B3_SKILLS[sk]||B3_SKILLS[sk].soon) continue; const v=Object.keys(B3_VIBES).find(x=>B3_VIBES[x].basic===sk||(B3_VIBES[x].skills||[]).includes(sk)); if(!v) continue;
    const last=out[out.length-1]; if(last&&last.vibe===v) last.moves.push(sk); else out.push({id:B3_VIBES[v].owner,vibe:v,moves:[sk],std:false}); }
  return out;
}
function b3LabReelStart(S) { b3LabSolo(S.id,S.vibe,true,S.moves,S.std); }
function b3LabReel(name,extra) { const P=b3ReelPlan(name,extra); if(!P||!P.length) return false; splash.reelQueue=P.slice(1); splash.reelName=name; b3LabReelStart(P[0]); return true; }
// The fighter's turn after a reel's last move: the next Vibe (or the next group of moves) starts in a fight of its own. False when the queue is empty: the fight is the player's.
function b3LabReelNext() { const Q=splash.reelQueue; if(!Q||!Q.length) return false; const S=Q.shift(); if(typeof b3t0Review==='function'&&typeof B3T0S!=='undefined') b3t0Review(B3T0S.review);
  setTimeout(()=>{ try { if(B3.active) b3End('run'); } catch(e) {} b3LabReelStart(S); },350); return true; }
// The standard states of the fighter's Vibe, shown one after another on the battle screen, each the way a fight starts it. `done` runs when the last one is over.
function b3StdShow(u,done) {
  const k=u.key,vu=()=>B3.view&&B3.view.u[k],live=()=>B3.active&&B3.F&&b3Unit(B3.F,k)===u,dur=(st,d)=>{ const id=b3cOf(u.id,st),C=id&&BCLIPS[id]; return C?C.dur/1000:d; };
  for(const st of ['guard','guardidle','hit','dodge','give','cast','ko','victory','levelup']) b3cWant(b3cOf(u.id,st),30000);
  const T0=typeof b3t0Begin==='function'?b3t0Begin:()=>0,E=typeof b3t0Of==='function'?b3t0Of(u):null,ko=E&&E.ko1!=null&&BCLIPS[b3cOf(u.id,'ko')]?BCLIPS[b3cOf(u.id,'ko')].ms[E.ko1]/1000+1.6:dur('ko',2)+1.2,vic=dur('victory',1.2)+.6;
  let t=.5; const at=(d,fn)=>{ b3After(t,()=>{ if(live()) fn(); }); t+=d; };
  const b3Say=txt=>{ window.b3Say(txt); const m=/: (.+)\.$/.exec(txt); if(m&&typeof b3Pop==='function') b3Pop(k,m[1].toUpperCase(),'#e8ecf4'); };   // reellink1a: the state's name also pops over the fighter, where every screen size shows it
  at(2.0,()=>{ b3Say(u.name+': guard.'); u._sh=vu().sh; vu().sh=Math.max(1,vu().sh||0); });
  at(1.6,()=>{ vu().sh=u._sh||0; });
  at(1.4,()=>{ b3Say(u.name+': hit.'); if(!T0(k,'hit')) b3cBodyClip(k,'hit'); });
  at(1.4,()=>{ b3Say(u.name+': dodge.'); if(!T0(k,'dodge')) b3cBodyClip(k,'dodge'); });
  at(dur('give',1)+.5,()=>{ b3Say(u.name+': give.'); b3cBodyClip(k,'give'); });
  at(dur('cast',1)+.5,()=>{ b3Say(u.name+': cast.'); b3cBodyClip(k,'cast'); });
  at(ko,()=>{ b3Say(u.name+': knocked out.'); vu().ko=true; B3P.body[k]={kind:'ko',t0:B3P.t,dur:1e9}; });
  at(.9,()=>{ vu().ko=false; delete B3P.body[k]; });
  at(vic,()=>{ b3Say(u.name+': victory.'); B3P.cheerKey=k; B3P.cheerAt=null; });
  at(2.3,()=>{ b3Say(u.name+': level up.'); b3LvBegin(k,u.id,2.2); });
  at(.5,()=>{ b3LvEnd(); B3P.cheerKey=null; B3P.cheerAt=null; });
  b3After(t,()=>{ if(live()&&done) done(); });
}
// At the start of every turn in Solo: Pep full for everyone, no Skill resting, every Portable Counter full (Boppy's Leviathan needs 2 Whopper Tally),
// and the once-a-round limits on the stand-in cleared, so every move in the deck can be used at any time.
function b3SoloTurn() {
  const F=B3.F;
  for(const p of F.party) {
    p.pep=B3_RULES.pep.max; p.cd={}; p.placed=false; p.granted=0;
    for(const k in p.counterInfo) p.counters[k]=Math.max(p.counters[k]||0,p.counterInfo[k].max||0);
  }
  b3ViewSync();
}
SPLASH_MODES.solo={tab:'Solo: pick a fighter',cue:'A / Enter to pick. B / Esc to go back',
  text:'One fighter against The Big One, every move ready at every turn. Tom (or Grace, for Tom) stands by for the moves that help a family member and never takes a turn. Nobody gets hurt; leave with EXIT.',
  choices:()=>[...b3SoloCast().map(id=>({name:B3_CAST[id].name.toUpperCase(),sub:B3_CAST[id].vibes.map(v=>B3_VIBES[v].name).join(', ')+'.',cast:[id],act:()=>{ splash.soloWho=id; splashOpen('soloVibe'); }})),
    {name:'BACK',sub:'',cls:'back',act:splashBack}]};
SPLASH_MODES.soloVibe={get tab(){ const C=B3_CAST[splash.soloWho]; return 'Solo: '+(C?C.name:'')+', pick a Vibe'; },cue:'A / Enter to fight. B / Esc to go back',
  choices:()=>{ const id=splash.soloWho,vs=(B3_CAST[id]||{vibes:[]}).vibes;
    return [...vs.map((v,k)=>{ const V=B3_VIBES[v],P=vs.length>1?B3_VIBES[vs[(k+1)%vs.length]]:null,sk=x=>[x.basic,...x.skills].filter(s=>B3_SKILLS[s]).map(s=>B3_SKILLS[s].name);
        return {name:V.name.toUpperCase(),sub:sk(V).join(', ')+(P?'. Secondary: '+P.name+'.':'.'),cast:[id],act:()=>b3LabSolo(id,v)}; }),
      ...vs.map(v=>({name:'REEL: '+B3_VIBES[v].name.toUpperCase(),sub:'Plays its '+b3ReelMoves(v).length+' moves in order, one a turn, then the fight is yours.',cast:[id],act:()=>b3LabSolo(id,v,true)})),
      {name:'BACK',sub:'',cls:'back',act:splashBack}]; }};
SPLASH_PARENT.solo='lab'; SPLASH_PARENT.soloVibe='solo';
// Back on the Battle Lab list after a fight (win, lose or EXIT); after a Solo fight, on that fighter's Vibe list with the same Vibe picked.
function b3LabBack() {
  const el=$('splash'); if(!el) return;
  if(splash.labPage&&!splash.solo) { splashToLabPage(); return; }   // a test fight opened from battle-lab.html ends back on that page
  el.hidden=false; el.classList.remove('out');
  splash.active=true;
  const S=splash.solo; splash.solo=null;
  if(S) { splash.soloWho=S.id; splashSetMode('soloVibe',Math.max(0,B3_CAST[S.id].vibes.indexOf(S.vibe))); }
  else splashSetMode('lab');
  splash.last=performance.now(); requestAnimationFrame(splashFrame);
}
SPLASH_MODES.lab={tab:'Battle Lab',cue:'A / Enter to fight. B / Esc to go back',
  text:'Solo, the test fights, and the Vibes they use. Everyone has a Main Vibe and an Extra Vibes Picker: change them under VIBES AND RANKS.',
  choices:()=>{ const r=b3LabRank();
    return [
      {name:'SOLO',sub:'Pick anyone and a Vibe: every move ready at every turn against The Big One, with a stand-in for the moves that help someone. Leave with EXIT.',cls:'nav',to:'solo'},
      {name:"PROOF: GRACE'S GUARD (VIDEO)",sub:'Grace against one Mudling. Her guard is a video made by Wan 3.0: watch it go up, take a hit and come down, three times (about 30 seconds). Then the list comes back.',cast:['grace'],act:()=>b3LabGuardProof()},
      ...B3_LAB.map((L,i)=>({name:L.name,sub:L.sub,cast:L.party,act:()=>b3LabGo(i)})),
      {name:'BOND RANK: '+B3_BOND_NAME[b3LabBond()].replace('Bond ',''),sub:'How close every pair is in these fights (Bond I, II or III): it sets the Double Team and Super Double Team numbers, riders and auras. Press to change it.',cls:'nav',bond:true,act:()=>{ sfx.select(); b3LabBondNext(); splashSetMode('lab',splash.sel); }},
      {name:'VIBES AND RANKS',sub:'Main Vibe, Extra Vibes Picker, Quirks and rows for these fights. '+(r?'Every Vibe is Rank '+r+'.':'The Vibes are at different Ranks.'),cls:'nav',vibes:true,act:()=>m2OpenLab()},
      {name:'BACK',sub:'',cls:'back',act:splashBack}]; }};
window.addEventListener('DOMContentLoaded',()=>{ if(window.__LE) Object.assign(window.__LE,{B3,B3P,B3_LAB,b3Start,b3Lab,b3LabGo,b3LabGuardProof,b3LabSolo,b3SoloLoadout,b3SoloCast,b3SoloTurn,b3SoloPartner,b3End,b3Dir,b3A,b3Back,b3Pick,b3Use,b3Select,b3Commit,b3Auto,b3OpenSheet,b3TapUnit}); });
