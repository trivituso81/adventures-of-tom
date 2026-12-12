'use strict';
// engine/b3-progress.js — Battle 3 progress: Vibe Mastery (spec section 1). Ranks and Vibe Points, overflow, the four loadout
// slots (Main Vibe, Pocket Vibe, two Quirks), the row a family member stands in, and what a loadout gives a unit in a fight.
// RULES FILE: no drawing, no page, no timers, no saves. tools/b3-sim.js loads it in node. Saving and the books are in
// engine/b3-menu.js.
//
// A LOADOUT is one family member's plain record:
//   {main, pocket, quirks:[a, b], vp:{<vibe id>: points}, row}
//   main, pocket  Vibe ids (pocket is null for someone with one Vibe)
//   quirks        two Quirk ids or null, from any of that member's own Vibes, each unlocked by its Vibe's Rank
//   vp            Vibe Points per Vibe. The Rank is worked out from them (B3_RULES.rankVp), never stored.
//   row           'front', 'back' or null (null: by the Main Vibe's Lean, B3_RULES.rowByLean)
//   gate          (v12.1, build v12kitsa) {n, pocket}: how many of the member's Vibes (in the order of B3_CAST[id].vibes) are open, and whether the
//                 Pocket Vibe is. Set by the story layer (engine/b3-menu.js b3MemberLoadout, from the furthest chapter reached or a story flag);
//                 absent in the Battle Lab, the simulator and the tests, where everything is open. Never saved: worked out again on every load.
//   bank          (v12.1) Vibe Points that have no open Vibe to go to yet (the Pocket's half in chapters 1 to 4, a share when every open Vibe is
//                 mastered, what a migrated save holds beyond 750 per Vibe). Paid into the next Vibe when it opens (b3PayBank).
//   pocket2         Casual Mode only: the second of the two Vibes other than the Main (pocket is the first). null otherwise.
//   minor, basic    (v12ledger, spec 1.4, the Extra Vibes Picker) minor: the Core Skills the player picked from the Pocket Vibe (Casual Mode: from both other Vibes), 2 of them (3 in Casual Mode);
//                   null means "not picked yet": the first open ones are taken. basic: the Basic of the Pocket Vibe switched on as a second Basic, or null.
//   casual          (v12ledger) true while Casual Mode is on: main is a real Vibe that keeps its Lean, Basic, Core Skills and Capstone. See "Casual Mode" below.
//   fork            (v12ledger, spec 1.3) {<Core Skill id>: 'B'}: the Skills whose fork is on Path B. Every other Skill plays Path A (once its Vibe is at Rank 5).
//   pool          (late joiners only, a cast row with `late:true`) {total, set}: the Vibe Points they arrived with, and whether the
//                 player has confirmed the split. See "The late joiners' pool" below.
// A BOOK is {<member id>: loadout}. The save holds one book, the Battle Lab holds its own.

// ---------- Ranks ----------
const b3MaxRank=()=>B3_RULES.rankVp.length;
const b3MasterVp=()=>B3_RULES.rankVp[B3_RULES.rankVp.length-1];
function b3RankOf(vp) { const T=B3_RULES.rankVp; let r=1; for(let i=1;i<T.length;i++) if(vp>=T[i]) r=i+1; return r; }
const b3HasKit=id=>!!(B3_CAST[id]&&B3_CAST[id].vibes.length);
const b3VibeRank=(L,vibeId)=>b3RankOf((L.vp&&L.vp[vibeId])||0);
const b3Mastered=(L,vibeId)=>((L.vp&&L.vp[vibeId])||0)>=b3MasterVp();
// ---------- Casual Mode (spec section 1: "Freelancer"; v12ledger, spec 1.4 and 2.1) ----------
// The endgame reward. A member unlocks it by mastering all of their Vibes. It earns no Vibe Points. While it is on (`L.casual`), the Vibe chosen as Main keeps its Lean, Basic, Core
// Skills and Capstone; the member has ALL of their Traits (not only the Main's); and the Extra Vibes Picker takes 3 MINOR Core Skills from either of the other two Vibes (and a second
// Basic if switched on). Before v12ledger it was a pseudo Vibe with no Skills of its own (main 'freelancer', two Pocket Vibes, a chosen Basic, no Lean): the pseudo Vibe stays only as the
// card the Vibes page shows for it (b3VibeOf), and a loadout in the old shape is read into the new one (b3FixLoadout).
const B3_FREELANCER='freelancer';
const B3_FREELANCER_V={id:B3_FREELANCER,name:'Freelancer',lean:null,sig:0,casual:true,subtitles:['Casual Mode','Casual Mode','Casual Mode']};
const b3IsFree=v=>v===B3_FREELANCER;
const b3VibeOf=v=>b3IsFree(v)?B3_FREELANCER_V:B3_VIBES[v];
const b3CasualOpen=(id,L)=>b3HasKit(id)&&B3_CAST[id].vibes.length>0&&B3_CAST[id].vibes.every(v=>b3Mastered(L,v));
// The Basics a Freelancer may choose from: one per Vibe of that member, in the cast row's order.
const b3Basics=id=>B3_CAST[id].vibes.map(v=>B3_VIBES[v].basic);
const b3InCasual=L=>!!(L&&L.casual);
// v12ledger: the Core Skills (s1 to s4, written, open at their Vibe's Rank) of one Vibe.
const b3CoreOpen=(L,vibeId)=>b3Ladder(B3_VIBES[vibeId],b3VibeRank(L,vibeId)).filter(r=>r.kind==='skill'&&r.slot!=='cap'&&r.open&&r.built).map(r=>r.id);
// The Vibes that feed the MINOR list: the Pocket Vibe (Casual Mode: both other Vibes, in the cast's order).
const b3MinorVibes=(id,L)=>b3InCasual(L)?B3_CAST[id].vibes.filter(v=>v!==L.main):(L.pocket?[L.pocket]:[]);
const b3MinorPick=L=>b3InCasual(L)?B3_RULES.minor.casualPick:B3_RULES.minor.pick;
// Every Core Skill the picker may offer right now, Vibe by Vibe, in slot order.
const b3MinorOpen=(id,L)=>b3MinorVibes(id,L).flatMap(v=>b3CoreOpen(L,v));
// The picks as they stand: the player's, kept while still open; with none saved yet (`minor` not an array) the first open ones. Fewer picks than the limit is allowed.
function b3MinorList(id,L) {
  const open=b3MinorOpen(id,L),N=b3MinorPick(L);
  if(!Array.isArray(L.minor)) return open.slice(0,N);
  const out=[]; for(const sk of L.minor) if(open.includes(sk)&&!out.includes(sk)&&out.length<N) out.push(sk);
  return out;
}
// The second Basic that is switched on: the Basic of a Vibe that feeds the MINOR list, else none.
const b3Basic2=(id,L)=>{ const ok=b3MinorVibes(id,L).map(v=>B3_VIBES[v].basic); return L.basic&&ok.includes(L.basic)?L.basic:null; };
// Put the picks and the second Basic back in order after anything that changed the Vibes or their Ranks.
function b3Tidy(id,L) { L.minor=Array.isArray(L.minor)?b3MinorList(id,L):null; L.basic=b3Basic2(id,L); if(!b3InCasual(L)) L.pocket2=null; return L; }   // `minor` stays null (the default picks) until the player picks
// The Rank that opens a Skill (rank1pep): its own `rank` when the row has one (a Core Skill only), else its slot's Rank in B3_RULES.rankUnlock.
function b3SkillRank(S,slot) { const U=B3_RULES.rankUnlock,k=slot||(S&&S.slot); return S&&S.rank>0&&k!=='basic'&&k!=='cap'?S.rank:(U[k]||1); }
// What a Vibe holds, Rank by Rank. `open` is true once `rank` reaches the Rank that unlocks it; `built` is false for a Skill
// whose own row is not written yet (its name comes from B3_SOON) and for a Trait or Quirk whose rule is not written yet.
function b3Ladder(V,rank) {
  const U=B3_RULES.rankUnlock,slots=B3_RULES.skillSlots,T=B3_TRAITS[V.trait];
  // A row marked soon:true (the v12.1 moves whose rules are not written yet) is not built: it shows as SOON and cannot be used.
  const skill=(id,slot)=>{ const S=B3_SKILLS[id],need=b3SkillRank(S,slot); return {kind:slot==='basic'?'basic':slot==='cap'?'cap':'skill',id,slot,rank:need,open:rank>=need,built:!!S&&!S.soon,soon:!!(S&&S.soon),name:S?S.name:B3_SOON[id]||id}; };
  const quirk=(id,k)=>{ const Q=B3_QUIRKS[id],need=U[k?'quirkB':'quirkA']; return {kind:'quirk',id,slot:k?'b':'a',rank:need,open:rank>=need,built:!!(Q&&!Q.soon),name:Q?Q.name:id}; };
  return [{kind:'trait',id:V.trait,slot:'trait',rank:U.trait,open:rank>=U.trait,built:!!(T&&!T.soon),name:T?T.name:V.trait},
    skill(V.basic,'basic'),...V.skills.map((id,i)=>skill(id,slots[i])),...V.quirks.map(quirk)].sort((a,b)=>a.rank-b.rank);
}
// The Subtitle a Vibe shows at this Rank (three tiers, at Ranks 1, 3 and 5).
function b3Subtitle(V,rank) { let t=0; B3_RULES.subtitleRank.forEach((r,i)=>{ if(rank>=r) t=i; }); return V.subtitles[t]; }

// ---------- Vibe gates (v12.1 spec 1.2) ----------
// Everyone starts with one Vibe; the second opens at chapter 5, the Pocket at chapter 7, the third at chapter 12 (or by the story flags
// unlock_vibe2, unlock_pocket, unlock_vibe3). Which Vibes a member has is the order of B3_CAST[id].vibes. A loadout carries its gate as `gate`
// ({n, pocket}); a loadout with no gate has everything open (the Battle Lab, the simulator, the tests).
const B3_GATE_OPEN={n:99,pocket:true};
const b3Gate=L=>L&&L.gate&&typeof L.gate==='object'?L.gate:B3_GATE_OPEN;
const b3OpenIds=(id,L)=>B3_CAST[id].vibes.slice(0,Math.max(1,b3Gate(L).n));
const b3PocketOpen=L=>!!b3Gate(L).pocket;
// The gate a furthest chapter (and a way to read story flags) opens. `reach` is 0 for a save that has not reached chapter 1.
function b3GateFor(reach,flagOf) {
  const R=B3_RULES,f=k=>!!(flagOf&&flagOf(k)); let n=1;
  for(const g of R.gates) if(reach>=g.chapter||f(g.flag)) n=Math.max(n,g.n);
  return {n,pocket:n>=2&&(reach>=R.pocketGate.chapter||f(R.pocketGate.flag))};
}
// The chapter a gate opens at, for the Vibes page ("Opens in chapter 5").
const b3GateChapter=(id,v)=>{ const i=B3_CAST[id].vibes.indexOf(v); if(i<=0) return 1; const g=B3_RULES.gates.filter(x=>x.n>i).sort((a,b)=>a.chapter-b.chapter)[0]; return g?g.chapter:null; };
// Banked Vibe Points go into the open Vibe (not the Main) with the fewest points that is not mastered. Nothing else moves them: with one Vibe open, or
// every other open Vibe mastered, the bank waits.
function b3PayBank(id,L) {
  let bank=Math.max(0,Math.floor(Number(L.bank)||0)); if(bank<=0) { L.bank=0; return; }
  const ids=b3OpenIds(id,L),M=b3MasterVp();
  for(;bank>0;) {
    const to=ids.filter(v=>v!==L.main&&(L.vp[v]||0)<M).sort((a,b)=>(L.vp[a]||0)-(L.vp[b]||0)||B3_CAST[id].vibes.indexOf(a)-B3_CAST[id].vibes.indexOf(b))[0];
    if(!to) break; const got=Math.min(bank,M-(L.vp[to]||0)); L.vp[to]=(L.vp[to]||0)+got; bank-=got;
  }
  L.bank=bank;
}

// ---------- Loadouts ----------
// A fresh loadout: the two Sig Vibes as Main and Pocket, no Quirks, every Vibe at `rank` (1 when left out).
// A late joiner (TNB, Nara, Boppy) starts from the pool instead (spec section 1): `pool` is its size, or, when left out, what every
// Vibe at `rank` would hold in all. The pool is split evenly to begin with; the player may split it once, their own way (b3PoolShift).
function b3NewLoadout(id,rank,pool,gate) {
  const all=B3_CAST[id].vibes,ids=gate?all.slice(0,Math.max(1,gate.n)):all,sig=n=>ids.find(v=>B3_VIBES[v].sig===n);
  const pocketOk=!gate||gate.pocket;
  const main=sig(1)||ids[0],pocket=pocketOk?(sig(2)&&sig(2)!==main?sig(2):ids.find(v=>v!==main)||null):null,vp={};
  const each=B3_RULES.rankVp[Math.max(1,Math.min(b3MaxRank(),rank||1))-1];
  for(const v of all) vp[v]=ids.includes(v)?each:0;
  const L={main,pocket,pocket2:null,basic:null,minor:null,casual:false,fork:{},quirks:Array.from({length:B3_RULES.quirkSlots},()=>null),vp,row:null,bank:0};
  if(gate) L.gate=gate;
  if(b3IsLate(id)) { const total=pool!=null?Math.max(0,Math.floor(pool)):each*ids.length;
    b3PoolEven(id,L,total); L.pool={total,set:false}; }
  return L;
}
// ---------- The late joiners' pool (spec section 1: "arrive ... with a VP pool equal to the most total VP any one character has earned so
// far. The player splits that pool once across the newcomer's Vibes") ----------
// The pool is the largest total of Vibe Points any one family member holds. A late joiner's Vibes start with it split evenly (so they are
// playable at once), and until the player confirms, VP can be moved between the Vibes in steps (b3PoolShift); confirming locks the split
// for good (b3PoolConfirm). My calls: only the Vibes that are built count (a third Vibe that arrives later starts at 0 and earns like any
// other); the pool counts every Vibe Point a member holds, a late joiner's pool included.
const b3IsLate=id=>!!(B3_CAST[id]&&B3_CAST[id].late);
const b3VibeTotal=(id,L)=>B3_CAST[id].vibes.reduce((s,v)=>s+((L&&L.vp&&L.vp[v])||0),0);
function b3PoolSize(book) { let best=0; for(const id in (book||{})) if(b3HasKit(id)&&book[id]) best=Math.max(best,b3VibeTotal(id,book[id])); return best; }
function b3PoolEven(id,L,total) {
  const ids=b3OpenIds(id,L),M=b3MasterVp(),base=Math.floor(total/ids.length),rem=total-base*ids.length;   // only the Vibes open now (v12.1 1.3)
  ids.forEach((v,i)=>{ L.vp[v]=Math.min(M,base+(i<rem?1:0)); });
}
const b3PoolOpen=L=>!!(L&&L.pool&&!L.pool.set);
// Move n Vibe Points from one Vibe to another while the split is open. Returns true when it moved.
function b3PoolShift(id,L,from,to,n) {
  const ids=b3OpenIds(id,L);
  if(!b3PoolOpen(L)||from===to||!ids.includes(from)||!ids.includes(to)||!(n>0)) return false;
  n=Math.min(n,L.vp[from]||0,b3MasterVp()-(L.vp[to]||0)); if(n<=0) return false;
  L.vp[from]-=n; L.vp[to]+=n;
  const pool=b3QuirkPool(id,L); L.quirks=L.quirks.map(q=>q&&pool.includes(q)?q:null);
  return true;
}
function b3PoolConfirm(L) { if(!b3PoolOpen(L)) return false; L.pool.set=true; return true; }
// The Quirks this member may equip right now: from all their own Vibes, each unlocked by its own Vibe's Rank.
function b3QuirkPool(id,L) {
  const out=[];
  for(const v of b3OpenIds(id,L)) for(const q of b3Ladder(B3_VIBES[v],b3VibeRank(L,v))) if(q.kind==='quirk'&&q.open) out.push(q.id);   // an open Vibe's Quirks only
  return out;
}
// ROSE MODE's automatic loadout (stage 7): the two Sig Vibes as Main and Pocket, and the two newest written Quirks the Ranks have opened
// (the last two of the pool, which runs Vibe by Vibe, rung by rung). Ranks, Vibe Points and the row are kept. A new object: the book it
// came from is never changed, so switching back to Grace Mode brings the player's own picks back.
function b3RoseLoadout(id,L) {
  const F=b3FixLoadout(id,L),ids=B3_CAST[id].vibes,sig=n=>ids.find(v=>B3_VIBES[v].sig===n);
  const main=sig(1)||F.main,pocket=sig(2)&&sig(2)!==main?sig(2):F.pocket,out={main,pocket,pocket2:null,basic:null,minor:null,casual:false,fork:{},quirks:[],vp:Object.assign({},F.vp),row:F.row,bank:F.bank||0};   // v12ledger: its S1 and S2 as the MINOR skills, no second Basic, no Casual Mode, every fork on Path A
  if(F.gate) out.gate=F.gate;
  const pool=b3QuirkPool(id,out).filter(q=>B3_QUIRKS[q]&&!B3_QUIRKS[q].soon);
  out.quirks=pool.slice(-B3_RULES.quirkSlots); while(out.quirks.length<B3_RULES.quirkSlots) out.quirks.push(null);
  return b3FixLoadout(id,out);
}
// A valid copy of a loadout: missing parts filled in, anything this build does not know put back to its default.
// A save from before the Vibe fields existed (or a member whose kit arrived later) gets b3NewLoadout through this.
// `gate` (v12.1): undefined takes the loadout's own `gate`; null says everything is open; an object {n, pocket} sets it.
function b3FixLoadout(id,L,gate) {
  const g=gate===undefined?(L&&L.gate&&typeof L.gate==='object'?L.gate:null):gate;
  const D=b3NewLoadout(id,1,null,g); if(!L||typeof L!=='object') return b3Tidy(id,D);
  const all=B3_CAST[id].vibes,ids=g?all.slice(0,Math.max(1,g.n)):all,pocketOk=!g||g.pocket,M=b3MasterVp();
  const out={main:D.main,pocket:D.pocket,pocket2:null,basic:null,minor:null,casual:false,fork:{},quirks:D.quirks.slice(),vp:{},row:L.row==='front'||L.row==='back'?L.row:null,bank:Math.max(0,Math.floor(Number(L.bank)||0))};
  if(g) out.gate=g;
  for(const v of all) { const n=Math.floor(Number(L.vp&&L.vp[v])||0); out.vp[v]=Math.max(0,Math.min(M,n)); }
  // A late joiner's pool: kept as saved; a record from before the pool existed counts as already split.
  if(b3IsLate(id)) out.pool=L.pool&&typeof L.pool==='object'?{total:Math.max(0,Math.floor(Number(L.pool.total)||0)),set:!!L.pool.set}:{total:b3VibeTotal(id,out),set:true};
  // Casual Mode of before v12ledger: main 'freelancer', two Pocket Vibes and a chosen Basic. The Vibe whose Basic it chose (else its first Pocket Vibe) becomes the Main, and Casual Mode stays on.
  let main=L.main,casual=!!L.casual,legacy=b3IsFree(L.main);
  if(legacy) { casual=true; const bv=all.find(v=>B3_VIBES[v].basic===L.basic); main=bv||(all.includes(L.pocket)?L.pocket:all[0]); }
  if(casual&&b3CasualOpen(id,out)) {   // Casual Mode stays only while every Vibe is mastered (a lower Rank in the Lab puts it away)
    out.casual=true; out.main=all.includes(main)?main:all[0];
    const others=all.filter(v=>v!==out.main); out.pocket=others[0]||null; out.pocket2=others[1]||null;
  } else {
    if(ids.includes(main)) out.main=main;
    out.pocket=!pocketOk?null:ids.includes(L.pocket)&&L.pocket!==out.main?L.pocket:ids.find(v=>v!==out.main)||null;
  }
  if(L.pin&&B3_PINS[L.pin]&&pocketOk) out.pin=L.pin;   // v12pins: the Pin slot opens with the Pocket (chapter 7); the Scrapbook's own rules (one wearer, drawn Pins only) are engine/b3-pins.js b3PinFixBook
  b3PayBank(id,out);
  const pool=b3QuirkPool(id,out),seen={};
  out.quirks=out.quirks.map((_,i)=>{ const q=Array.isArray(L.quirks)?L.quirks[i]:null; if(!q||!pool.includes(q)||seen[q]) return null; seen[q]=true; return q; });
  // The Extra Vibes Picker's picks and the second Basic; a legacy Casual loadout's chosen Basic was a Main's Basic, so it is not a second Basic now (b3Tidy drops it).
  out.minor=legacy||!Array.isArray(L.minor)?null:L.minor.slice(); out.basic=legacy&&all.some(v=>B3_VIBES[v].basic===L.basic&&v===out.main)?null:(L.basic||null);
  b3Tidy(id,out);
  // Forks: only the Skills of this member's own Vibes that have a fork row, and only the B picks (A is the default).
  const own=new Set(all.flatMap(v=>B3_VIBES[v].skills));
  for(const k of Object.keys(L.fork&&typeof L.fork==='object'?L.fork:{})) if(L.fork[k]==='B'&&own.has(k)&&B3_SKILLS[k]&&B3_SKILLS[k].fork) out.fork[k]='B';
  return out;
}
// The four slots. Each returns true when the loadout changed. Picking the Pocket Vibe as Main (or the Main as Pocket) trades them.
// v12ledger: a Pocket (or Casual Mode) change puts the MINOR picks back to the first open Skills of the new Vibe(s) and switches the second Basic off.
function b3SetMain(id,L,v) {
  const all=B3_CAST[id].vibes,ids=b3OpenIds(id,L);
  if(b3IsFree(v)) return b3SetCasual(id,L,true);   // the Casual Mode card is the way in
  if(!ids.includes(v)||L.main===v) return false;
  if(b3InCasual(L)) {   // Casual Mode stays on: the new Main keeps its Lean, Basic, Core Skills and Capstone, and the other two Vibes feed the MINOR list
    const o=all.filter(x=>x!==v); L.main=v; L.pocket=o[0]||null; L.pocket2=o[1]||null; L.minor=null; L.basic=null; b3Tidy(id,L); return true;
  }
  const was=L.pocket;
  if(L.pocket===v) L.pocket=b3PocketOpen(L)?L.main:null;
  L.main=v; if(L.pocket!==was) { L.minor=null; L.basic=null; } b3Tidy(id,L); return true;
}
// Casual Mode on or off (spec 1.4). On needs every Vibe mastered.
function b3SetCasual(id,L,on) {
  on=!!on; if(b3InCasual(L)===on) return false;
  const all=B3_CAST[id].vibes;
  if(on) { if(!b3CasualOpen(id,L)) return false; const o=all.filter(x=>x!==L.main); L.casual=true; L.pocket=o[0]||null; L.pocket2=o[1]||null; }
  else { const ids=b3OpenIds(id,L); L.casual=false; L.pocket2=null; L.pocket=b3PocketOpen(L)?(ids.includes(L.pocket)&&L.pocket!==L.main?L.pocket:ids.find(x=>x!==L.main)||null):null; }
  L.minor=null; L.basic=null; b3Tidy(id,L); return true;
}
// The Pocket Vibe (the one other Vibe whose Core Skills the Extra Vibes Picker offers). Casual Mode has no choice to make here: both other Vibes feed the list.
function b3SetPocket(id,L,v) {
  if(!B3_CAST[id].vibes.includes(v)||b3InCasual(L)||!b3OpenIds(id,L).includes(v)||!b3PocketOpen(L)||L.pocket===v) return false;   // a locked Vibe, or no Pocket yet (before chapter 7)
  if(L.main===v) { if(!L.pocket) return false; L.main=L.pocket; }
  L.pocket=v; L.minor=null; L.basic=null; b3Tidy(id,L); return true;
}
// A Core Skill picked or put back in the Extra Vibes Picker. At the limit (2, or 3 in Casual Mode) a new pick takes the place of the oldest one.
function b3ToggleMinor(id,L,skill) {
  if(!b3MinorOpen(id,L).includes(skill)) return false;
  const cur=b3MinorList(id,L),N=b3MinorPick(L),at=cur.indexOf(skill);
  if(at>=0) cur.splice(at,1); else { if(cur.length>=N) cur.shift(); cur.push(skill); }
  L.minor=cur; return true;
}
// The second Basic: the Basic of a Vibe that feeds the MINOR list switched on, or null for off.
function b3SetBasic(id,L,skill) {
  const next=skill||null; if(next&&!b3MinorVibes(id,L).some(v=>B3_VIBES[v].basic===next)) return false;
  if((L.basic||null)===next) return false;
  L.basic=next; return true;
}
// A Core Skill's fork path (spec 1.3): open once its Vibe is at Rank 5. A is the default and is kept as no entry.
function b3SetFork(id,L,skill,path) {
  const S=B3_SKILLS[skill]; if(!S||!S.fork||(path!=='A'&&path!=='B')||!B3_CAST[id].vibes.includes(S.vibe)) return false;
  if(!b3OpenIds(id,L).includes(S.vibe)||b3VibeRank(L,S.vibe)<B3_RULES.rankUnlock.fork) return false;
  const cur=L.fork&&L.fork[skill]==='B'?'B':'A'; if(cur===path) return false;
  L.fork=L.fork||{}; if(path==='B') L.fork[skill]='B'; else delete L.fork[skill]; return true;
}
// q null empties the slot. A Quirk already in the other slot moves here and the two trade places.
function b3SetQuirk(id,L,slot,q) {
  if(slot<0||slot>=L.quirks.length||L.quirks[slot]===q) return false;
  if(q==null) { L.quirks[slot]=null; return true; }
  if(!b3QuirkPool(id,L).includes(q)) return false;
  const at=L.quirks.indexOf(q); if(at>=0) L.quirks[at]=L.quirks[slot];
  L.quirks[slot]=q; return true;
}
function b3SetRow(L,row) { const r=row==='front'||row==='back'?row:null; if(L.row===r) return false; L.row=r; return true; }
// The row a loadout stands in: the chosen one, else by the Main Vibe's Lean.
const b3RowOf=L=>L.row||B3_RULES.rowByLean[(B3_VIBES[L.main]||{}).lean]||'front';   // v12ledger: Casual Mode keeps the Main Vibe's Lean, so its row
// The Battle Lab's Rank picker: every Vibe of this member at exactly `rank`. Quirks that Rank no longer unlocks come off.
function b3SetRank(id,L,rank) {
  const vp=B3_RULES.rankVp[Math.max(1,Math.min(b3MaxRank(),rank))-1];
  for(const v of B3_CAST[id].vibes) L.vp[v]=vp;
  if(L.pool) L.pool.total=vp*B3_CAST[id].vibes.length;   // a late joiner's pool follows the Rank picked
  if(b3InCasual(L)&&!b3CasualOpen(id,L)) Object.assign(L,b3FixLoadout(id,L));   // Casual Mode needs every Vibe mastered
  const pool=b3QuirkPool(id,L); L.quirks=L.quirks.map(q=>q&&pool.includes(q)?q:null);
  b3Tidy(id,L);
}

// ---------- Save migration, v11 to v12.1 (spec 1.5) ----------
// One family member's loadout from a v1 save (Vibe Points on the old Rank scale, Vibes in the old order) to this build's. `gate` is what the save's
// furthest chapter opens ({n, pocket}; null opens everything). The member's total VP (all three Vibes) is poured back: first the save's Main Vibe if it is still
// open, then the others in unlock order, each up to mastery; what is left is banked. Main is kept if open, else the starting Vibe. The Pocket is cleared
// below chapter 7; from chapter 7 it is the save's Pocket Vibe if open (else the other open Vibe), whose Skill 1 and Skill 2 are its two skills (b3Kit).
// A Quirk of a locked Vibe, or one its Vibe's new Rank has not opened, comes off (b3FixLoadout). Rows are kept. A late joiner's pool is marked as locked.
// Pure: running it on the same v1 loadout gives the same result, and the caller runs it once per v1 save.
function b3MigrateV12(id,old,gate) {
  if(!old||typeof old!=='object') return b3FixLoadout(id,null,gate||null);
  const all=B3_CAST[id].vibes,ids=gate?all.slice(0,Math.max(1,gate.n)):all,M=b3MasterVp();
  let total=0; for(const v of all) total+=Math.max(0,Math.floor(Number(old.vp&&old.vp[v])||0));
  const main=ids.includes(old.main)?old.main:ids[0],vp={},keep=total;
  for(const v of all) vp[v]=0;
  for(const v of [main,...ids.filter(x=>x!==main)]) { const put=Math.min(M,total); vp[v]=put; total-=put; }
  const L=b3FixLoadout(id,Object.assign({},old,{main,vp,bank:total,pool:old.pool?{total:keep,set:true}:undefined}),gate||null);
  if(b3IsLate(id)) L.pool={total:keep,set:true};
  return L;
}

// ---------- Vibe Points (spec section 1) ----------
// After a fight every family member earns `vp`: the equipped Main Vibe all of it, the equipped Pocket Vibe half.
// A mastered Vibe keeps nothing: its share, and whatever is left over when a Vibe reaches mastery, goes to that member's
// lowest unmastered Vibe. With every Vibe mastered the points are lost (Casual Mode has nothing to earn, and is never a place points go).
// Returns {gains:{<vibe id>: points}, ranks:[{vibe, from, to}], lost}.
function b3AwardVp(id,L,vp) {
  const all=B3_CAST[id].vibes,ids=b3OpenIds(id,L),M=b3MasterVp(),out={gains:{},ranks:[],lost:0},gated=!!L.gate;
  const lowest=()=>ids.filter(v=>(L.vp[v]||0)<M).sort((a,b)=>(L.vp[a]||0)-(L.vp[b]||0)||all.indexOf(a)-all.indexOf(b))[0];
  // A share with no open Vibe that can take it is banked in a story save (paid into the next Vibe that opens) and lost in the Battle Lab.
  const keep=n=>{ if(gated) L.bank=(L.bank||0)+n; else out.lost+=n; };
  const give=(v,n)=>{
    while(n>0) {
      const to=v&&ids.includes(v)&&(L.vp[v]||0)<M?v:lowest(); if(!to) { keep(n); return; }
      const got=Math.min(n,M-(L.vp[to]||0)),from=b3VibeRank(L,to);
      L.vp[to]=(L.vp[to]||0)+got; n-=got; out.gains[to]=(out.gains[to]||0)+got;
      const now=b3VibeRank(L,to); if(now>from) { const r=out.ranks.find(x=>x.vibe===to); if(r) r.to=now; else out.ranks.push({vibe:to,from,to:now}); }
    }
  };
  give(L.main,Math.max(0,Math.round(vp)));
  // The Pocket half (v12.1 1.3): the equipped Pocket Vibe from chapter 7; in chapters 5 and 6 the open Vibe that is not Main; before chapter 5 it is banked.
  const half=Math.max(0,Math.round(vp*B3_RULES.pocketVp));
  if(L.pocket) give(L.pocket,half);
  else if(gated&&half>0) { const other=ids.filter(v=>v!==L.main&&(L.vp[v]||0)<M).sort((a,b)=>(L.vp[a]||0)-(L.vp[b]||0))[0]; if(other) give(other,half); else keep(half); }
  return out;
}
// learnup1 (Tom 2026-12-02: "When a vibe increase causes an ability to be unlocked, it should be announced in the victory interstitial"):
// what the Rank ups of one award open, in ladder order, as {kind, name, vibe}. Only rows that work in a fight (`built`); a Skill whose row is
// not written yet is not announced.
function b3Learned(ranks) {
  const out=[];
  for(const r of ranks||[]) { const V=B3_VIBES[r.vibe]; if(!V) continue;
    for(const x of b3Ladder(V,r.to)) if(x.built&&x.rank>r.from&&x.rank<=r.to) out.push({kind:x.kind,name:x.name,vibe:V.name}); }
  return out;
}
// The line the victory card shows for one of them.
function b3LearnText(x) { return x.kind==='cap'?'Learned the Capstone '+x.name+'!':x.kind==='quirk'?'New Quirk: '+x.name+'!':x.kind==='trait'?'New Trait: '+x.name+'!':'Learned '+x.name+'!'; }
// Everyone in a book earns, in the party or on the bench. Returns {<member id>: what b3AwardVp returned}.
function b3AwardAll(book,vp) { const out={}; for(const id in book) if(b3HasKit(id)&&book[id]) out[id]=b3AwardVp(id,book[id],vp); return out; }

// ---------- What a loadout gives a unit in a fight ----------
// Main Vibe: its Trait, its Basic, its unlocked Skills and its Lean. Pocket Vibe: its unlocked Skills only (spec section 1).
// A Skill counts once its own row is written. Quirks: the two slots, whatever Vibe they come from.
// Portable Counters: a Vibe row may carry `counter` ({id, name, max, on, n, and the listener fields of engine/b3-hooks.js}):
// the rule its Trait states for building a counter. It builds while that Vibe is the Main Vibe, and also while it is the
// Pocket Vibe if one of the Skills it brings reads the counter (the Skill row names it in `counter`). The Trait's other
// bonuses stay with the Main Vibe, because the Trait itself does.
// v12overpep: the Skills of a kit that may be Overpepped: a Core Skill (s1 to s4) with an Overpep row whose own Vibe is at the Rank that opens Overpep (the Main and the Pocket Vibe each count their own Rank).
function b3OverList(L,vibes,skills) {
  const need=B3_RULES.rankUnlock.overpep,ok=new Set();
  for(const V of vibes) if(V&&b3VibeRank(L,V.id)>=need) for(const s of V.skills) ok.add(s);
  return skills.filter(s=>ok.has(s)&&B3_SKILLS[s]&&B3_SKILLS[s].overpep&&B3_RULES.skillSlots.slice(0,4).includes(B3_SKILLS[s].slot));
}
function b3Kit(id,L) {
  const casual=b3InCasual(L)&&!b3IsFree(L.main),V=B3_VIBES[L.main],P=L.pocket?B3_VIBES[L.pocket]:null,P2=casual&&L.pocket2?B3_VIBES[L.pocket2]:null;
  const open=X=>b3Ladder(X,b3VibeRank(L,X.id)).filter(r=>(r.kind==='skill'||r.kind==='cap')&&r.open&&r.built).map(r=>r.id);
  // v12.1 1.4 and v12ledger: the Main Vibe gives its Basic, Core Skills and Capstone. The Extra Vibes Picker's picks (2 Core Skills of the Pocket Vibe; Casual Mode: 3, from either other Vibe)
  // and the second Basic, if switched on, are the MINOR list (`pocketSkills`: a Skill Lock covers them).
  const mainSkills=open(V),minor=b3MinorList(id,L).filter(s=>!mainSkills.includes(s)),basic2=b3Basic2(id,L),pocketSkills=[...minor,...(basic2?[basic2]:[])];
  const allV=B3_CAST[id].vibes.map(v=>B3_VIBES[v]),vibes=[V,P,P2].filter(Boolean),core=[...mainSkills,...minor];
  const counters=[],traits=casual?[V.trait,...allV.filter(X=>X!==V).map(X=>X.trait)]:[V.trait];
  if(casual) { for(const X of allV) if(X.counter) counters.push(X.counter); }   // every Trait is on, and so is each Vibe's Portable Counter (the Trait states how it builds)
  else { if(V.counter) counters.push(V.counter); if(P&&P.counter&&pocketSkills.some(s=>B3_SKILLS[s].counter===P.counter.id)) counters.push(P.counter); }
  return {pin:L.pin||null,pinOpen:b3PocketOpen(L),main:V.id,pocket:P?P.id:null,pocket2:P2?P2.id:null,basic:V.basic,skills:[...mainSkills,...pocketSkills],pocketSkills,trait:V.trait,traits,quirks:L.quirks.filter(Boolean),
    lean:V.lean,row:b3RowOf(L),counters,rank:b3VibeRank(L,V.id),casual,overpep:b3OverList(L,vibes,core),stars:b3StarList(L,vibes,core),fork:b3ForkMap(L,vibes,core)};
}
// What a kit's Trait and equipped Quirks (those whose rule is written) put on a unit:
//   listeners  flat rows for the hook bus (engine/b3-hooks.js). A row with `on` is one listener; a row with `listen:[...]` is
//              one per entry (ids '<row id>:0', '<row id>:1'...). Each Portable Counter adds one that builds it by its rule.
//   mods       the rows' own mods (engine/b3-core.js b3Mods: they may carry `when` and `per`)
//   counters   counters a Quirk keeps for itself ({id, name, max}: Upgrade Certificate)
//   custom     {<one-off rule name>: its numbers} (engine/b3-custom.js)
//   allyMods   mods the Quirk gives every family member as the fight begins (Coaster Policy: engine/b3-core.js b3NewFight)
// `pins` (v12pins): the ids of the Pins this member has working, from b3PinsOn (engine/b3-pins.js); their rows are laid out the same way.
function b3KitPassives(K,pins) {
  const out={listeners:[],mods:[],counters:[],custom:{},immune:[],shieldMods:[],allyMods:[]};
  for(const P of [...(K.traits||[K.trait]).map(t=>B3_TRAITS[t]),...K.quirks.map(q=>B3_QUIRKS[q]),...(pins||[]).map(i=>B3_PINS[i])]) {   // v12pins: the Pins in play are rows of the same shape
    if(!P||P.soon) continue;
    if(P.on) out.listeners.push(P);
    (P.listen||[]).forEach((L,i)=>out.listeners.push(Object.assign({},L,{id:P.id+':'+i,pid:P.id,name:P.name})));
    for(const m of (P.mods||[])) out.mods.push(Object.assign({},m,{from:P.id}));
    if(P.counter) out.counters.push(P.counter);
    if(P.custom) out.custom[P.custom]=P.n||{};
    if(P.immune) out.immune.push(...P.immune);
    if(P.shieldMods) out.shieldMods.push(...P.shieldMods);
    if(P.allyMods) out.allyMods.push(...P.allyMods.map(m=>Object.assign({},m,{from:P.id})));
  }
  // `extra`: more listeners that travel with the counter (Olivia's Cadence resets on a Support turn), so they hold in the Pocket too.
  for(const C of K.counters) { out.listeners.push(Object.assign({},C,{id:'counter:'+C.id,name:C.name,effects:[{op:'counter',id:C.id,n:C.n||1,max:C.max,to:'self'}]}));
    (C.extra||[]).forEach((L,i)=>out.listeners.push(Object.assign({},L,{id:'counter:'+C.id+':x'+i,name:C.name}))); }
  return out;
}
