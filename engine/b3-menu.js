'use strict';
// engine/b3-menu.js — Battle 3: where loadouts are kept (spec section 1). The Vibes page is in engine/m2-vibes.js (card c-menu4 removed this file's own Vibes screen).
// The rules for ranks, Vibe Points and the four slots are in engine/b3-progress.js (no page, no saves). This file keeps the books and the save.
//
// Two books of loadouts (a loadout is {main, pocket, quirks, vp, row}; a book is one per family member):
//   THE SAVE'S: on each family member object as `m.vibes`. It rides along in every save as two fields per member, `vibes`
//               ({main, pocket, quirks, vp}) and `row`. A save from before these fields existed loads with fresh loadouts.
//               Story fights on Battle 3 (engine/b3-story.js, the ADMIN switch) pay Vibe Points into it. A late joiner (TNB, Nara, Boppy) has
//               no loadout until the story recruits them.
//   THE LAB'S:  kept on this device (localStorage 'aot-b3-lab'), because the Battle Lab runs from the title screen with no save
//               loaded. Battle Lab fights use it, a Lab win pays Vibe Points into it, and its page (the Battle Lab's VIBES AND RANKS, M2.lab) has a Rank picker.
//               A change made on the menu's Vibes page is copied to it (Main, Pocket, row), so what Tom picks in the
//               pause menu is what a Lab fight uses.
// GATES (v12.1 spec 1.2 and 1.5): in a story save the loadout carries `gate` ({n, pocket}, never saved) from the furthest chapter reached (B3S.reach, saved as
//   save.b3.reach) and the story flags unlock_vibe2, unlock_pocket and unlock_vibe3. The Lab, the simulator and a game with no story have no gate: everything is open.
//   A save from before v12.1 (save.b3.v below 2) is migrated once on load by b3MigrateV12 (engine/b3-progress.js) and saved as v2.
// Two doors to the one Vibes page (engine/m2-vibes.js): the menu's Vibes tab (the save's book) and BATTLE LAB > VIBES AND RANKS (m2OpenLab, the Lab's book).

// ---------- The save's book ----------
// What the story has opened for this save right now: null (everything open) outside the full story, else {n, pocket} from the furthest chapter and the flags.
function b3GateNow() {
  if(typeof STORY==='undefined'||STORY.mode!=='full'||typeof B3S==='undefined') return null;
  return b3GateFor(B3S.reach||0,k=>typeof flag==='function'&&flag(k));
}
// The furthest chapter a save reached (0 to 20): the saved `b3.reach`, else worked out from the story chapter (a bonus chapter counts as Part 1 cleared, or chapter 1).
function b3ReachOfSave(sv) {
  const st=sv&&sv.story; if(!st||st.mode!=='full') return 0;
  const R=B3_RULES.maxReach,r=sv.b3&&Number(sv.b3.reach); if(sv.b3&&sv.b3.v>=2&&Number.isFinite(r)) return Math.max(0,Math.min(R,Math.floor(r)));
  const c=Math.floor(Number(st.chapter)||0),clear=!!(st.flags&&st.flags['part1-clear']);
  return Math.max(c>=1&&c<=R?c:c>R?(clear?10:1):0,clear?10:0);
}
const b3Member=id=>ALL_MEMBERS().find(m=>m.id===id)||null;
// Whether the story has brought this member in (in the party or on the bench). A late joiner has no loadout before that.
const b3Recruited=m=>!!m&&((typeof party!=='undefined'&&party.includes(m))||(typeof onBench==='function'&&onBench(m)));
// A family member's loadout, made valid for this build. null for someone whose kit is not built yet, and for a late joiner the
// story has not recruited yet (stage 15: the loadout is made when they arrive, from the pool of that moment; `force` makes it now).
function b3MemberLoadout(m,force) {
  if(!m||!b3HasKit(m.id)) return null;
  if(!m.vibes&&b3IsLate(m.id)) {   // a late joiner arriving: the pool is the most VP any one member holds (spec section 1)
    if(!force&&!b3Recruited(m)) return null;
    const book={}; for(const o of ALL_MEMBERS()) if(o.id!==m.id&&b3HasKit(o.id)&&o.vibes) book[o.id]=o.vibes;
    m.vibes=b3NewLoadout(m.id,1,b3PoolSize(book),b3GateNow());
  }
  m.vibes=b3FixLoadout(m.id,m.vibes,b3GateNow());
  return m.vibes;
}
const LE_saveSnapshot_b3=saveSnapshot;
saveSnapshot=function() {
  const s=LE_saveSnapshot_b3();
  for(const sm of (s.members||[])) {
    const m=b3Member(sm.id),L=b3MemberLoadout(m)||(m&&m.vibes)||null;   // someone with no kit yet keeps whatever their save held
    // pocket2 and basic are Casual Mode's two added fields (stage 21); no field is removed. v12ledger adds casual (Casual Mode on), minor (the Extra Vibes Picker's picks, once the player has picked)
    // and fork (the Core Skills on Path B); a save without them reads as the defaults (b3FixLoadout), and a save in the old Casual shape is read into the new one there.
    if(L) { sm.vibes={main:L.main,pocket:L.pocket,quirks:(L.quirks||[]).slice(),vp:Object.assign({},L.vp)}; if(L.pocket2) sm.vibes.pocket2=L.pocket2; if(L.basic) sm.vibes.basic=L.basic; if(L.casual) sm.vibes.casual=true; if(Array.isArray(L.minor)) sm.vibes.minor=L.minor.slice(); if(L.fork&&Object.keys(L.fork).length) sm.vibes.fork=Object.assign({},L.fork); if(L.pool) sm.vibes.pool={total:L.pool.total,set:!!L.pool.set}; if(L.bank>0) sm.vibes.bank=L.bank; if(L.pin) sm.vibes.pin=L.pin; sm.row=L.row||null; }   // v12pins: the Pin slot (an item id), written only when something is in it
  }
  return s;
};
const LE_loadGame_b3=loadGame;
loadGame=function(slot) {
  const sv=readSave(slot),ok=LE_loadGame_b3(slot);
  if(ok&&sv) b3VibesFromSave(sv);
  return ok;
};
// Every member's loadout from a save. A member the save says nothing about (an old save) gets a fresh one. A save from before v12.1 (no `b3.v` of 2) is migrated
// first (spec 1.5): each member's Vibe Points are poured into the Vibes the save's chapter has opened, and the Pocket is cleared below chapter 7.
function b3VibesFromSave(sv) {
  const from=m=>{ const sm=(sv.members||[]).find(x=>x.id===m.id); return sm&&sm.vibes&&typeof sm.vibes==='object'?Object.assign({},sm.vibes,{row:sm.row||null}):null; };
  const all=ALL_MEMBERS(),old=!(sv.b3&&sv.b3.v>=2);
  if(typeof B3S!=='undefined') B3S.reach=b3ReachOfSave(sv);   // the story layer reads it too (engine/b3-story.js), a moment later
  const gate=b3GateNow(),mig=(m,v)=>old&&v&&b3HasKit(m.id)?b3MigrateV12(m.id,v,gate):v;
  for(const m of all) m.vibes=b3IsLate(m.id)?null:mig(m,from(m));
  for(const m of all) if(!b3IsLate(m.id)) b3MemberLoadout(m);
  // Late joiners come second, so a newcomer's pool sees everyone else's Vibe Points. A save from before stage 15 holds a record for
  // someone the story never recruited (made at save time, pool and Vibe Points all empty): it is dropped, and made when they arrive.
  for(const m of all) if(b3IsLate(m.id)) { const v=from(m); m.vibes=v&&(b3Recruited(m)||b3VibeTotal(m.id,v)>0)?mig(m,v):null; b3MemberLoadout(m); }
}

// ---------- The Lab's book ----------
const B3_LAB_KEY='aot-b3-lab';
let b3LabStore=null;
function b3LabBook() {
  if(b3LabStore) return b3LabStore;
  let raw=null; try { raw=JSON.parse(localStorage.getItem(B3_LAB_KEY)||'null'); } catch(e) {}
  const book={},had=raw&&raw.book&&typeof raw.book==='object'?raw.book:{};
  for(const id in B3_CAST) if(b3HasKit(id)) book[id]=had[id]?b3FixLoadout(id,had[id]):b3NewLoadout(id,B3_RULES.labRank);
  return b3LabStore=book;
}
function b3LabSave() { try { localStorage.setItem(B3_LAB_KEY,JSON.stringify({v:1,book:b3LabBook()})); } catch(e) {} }
// Back to how the Lab starts: fresh loadouts with every Vibe at `rank` (the Lab's starting Rank when left out). Tests call it
// before a fight so that Vibe Points won earlier never change what a fight starts with.
function b3LabReset(rank) { b3LabStore={}; for(const id in B3_CAST) if(b3HasKit(id)) b3LabStore[id]=b3NewLoadout(id,rank||B3_RULES.labRank); b3LabSave(); return b3LabStore; }
// The Rank the Lab's Vibes are at, when they all share one (the Rank picker lights that button); 0 when they differ.
function b3LabRank() {
  const B=b3LabBook(),rs=new Set(); for(const id in B) for(const v of B3_CAST[id].vibes) rs.add(b3VibeRank(B[id],v));
  return rs.size===1?[...rs][0]:0;
}
// A win in the Lab pays the formation's Vibe Points to everyone in the Lab's book. Returns the line for the win screen.
function b3LabAward(vp) {
  if(!(vp>0)) return '';
  const B=b3LabBook(),R=b3AwardAll(B,vp),ups=[];
  for(const id in R) for(const r of R[id].ranks) ups.push(B3_VIBES[r.vibe].name+' '+r.to);
  b3LabSave();
  return '+'+vp+' Vibe Points (Secondary Vibes +'+Math.round(vp*B3_RULES.pocketVp)+').'+(ups.length?' Rank up: '+ups.join(', ')+'.':'');
}
// What the pause menu's screen changes is copied here: the Vibes and the row, not the Vibe Points (the Lab has its own Ranks).
function b3LabFollow(id,L) {
  const B=b3LabBook(); if(!B[id]) return;
  B[id]=b3FixLoadout(id,Object.assign({},B[id],{main:L.main,pocket:L.pocket,pocket2:L.pocket2,basic:L.basic,row:L.row,casual:L.casual,minor:L.minor,fork:L.fork}));   // v12ledger: the Extra Vibes Picker, Casual Mode and the paths follow too
  b3LabSave();
}

window.addEventListener('DOMContentLoaded',()=>{ if(window.__LE) Object.assign(window.__LE,{b3LabBook,b3LabSave,b3LabReset,b3LabAward,b3LabRank,b3MemberLoadout,b3VibesFromSave,b3Member,b3GateNow,b3ReachOfSave}); });
