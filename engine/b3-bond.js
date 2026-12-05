'use strict';
// engine/b3-bond.js — Stage E (spec v12.1 section 5.1, build v12bonds): the Bond ranks of the 45 pairs. RULES FILE: no drawing, no page, no timers.
// Loads after engine/b3-progress.js (it reads b3Mastered) and before engine/b3-ruckus.js. The 45 rows are data/b3-bonds.js.
//
// A pair's Bond belongs to the pair and never resets when a Vibe is swapped. The save keeps one record for the whole family (s.b3.bond):
//   bond = {v:1, seeded:0|1, first:{<pair key>: the chapter the pair first fought together in}, n:{<pair key>: story battles won together}}
// `seeded` is 1 once the record is the real thing: a new game's is born so, and a save from before Stage E (no record) is given one by b3BondSeed, once.
// A pair is born the moment two family members start a story fight together (b3BondSeen); a won fight counts one battle together for every pair that fought it (b3BondWin).
// The rank the pair stands at (b3BondRankOf) comes from that record, the chapter the story is in, and whether BOTH have mastered one Vibe (b3BondMastered).
// A fight is handed the ranks as `cfg.bonds` ({pair key: 1 to 3}); `cfg.bondRank` (the Battle Lab's picker, tests) puts every pair at one rank. A pair with neither is
// at the rank it starts at: Bond I, or Bond II for a pair with Justin or Olivia ("at once").

const b3BondKey=(x,y)=>{ const ix=B3_BOND_ORDER.indexOf(x),iy=B3_BOND_ORDER.indexOf(y); return ix<0||iy<0||x===y?null:(ix<iy?x+'|'+y:y+'|'+x); };
const b3BondRow=(x,y)=>{ const k=b3BondKey(x,y); return k?B3_BOND_BY_KEY[k]:null; };
const b3BondNew=()=>({v:1,seeded:1,first:{},n:{}});
// A valid copy of a Bond record: unknown pair keys dropped, a chapter 1 to 20 (or the bonus chapter as 21), a count that is a whole number. Running it twice changes nothing.
function b3BondFix(S) {
  const out={v:1,seeded:S&&S.seeded?1:0,first:{},n:{}}; if(!S||typeof S!=='object') return out;
  const F=S.first&&typeof S.first==='object'?S.first:{},N=S.n&&typeof S.n==='object'?S.n:{};
  for(const k of Object.keys(F)) { const c=Math.floor(Number(F[k])); if(B3_BOND_BY_KEY[k]&&c>=1&&c<=99) out.first[k]=c; }
  for(const k of Object.keys(N)) { const n=Math.floor(Number(N[k])); if(B3_BOND_BY_KEY[k]&&n>0) out.n[k]=Math.min(999,n); }
  return out;
}
// A save from before Stage E has no record of who fought together. Its record is made once from the chapter reached and the family it has: every pair among `ids` that has no record
// first fought in Chapter 1 and has won as many battles together as chapters finished, when the save is in Chapters 1 to 8 (a save past chapter 8 leaves the pair to be born at its next
// fight, which puts it at Bond II at once). Returns true when it changed anything. Running it again changes nothing: `seeded` is 1 after the first run.
function b3BondSeed(S,ids,chapter) {
  if(S.seeded) return false; S.seeded=1;
  const fin=Math.max(0,Math.floor(chapter||1)-1); if(fin<1||chapter>=B3_BOND_RULES.lateFrom) return true;
  for(let i=0;i<ids.length;i++) for(let j=i+1;j<ids.length;j++) { const row=b3BondRow(ids[i],ids[j]); if(!row||b3BondLate(row,null)) continue; S.first[row.key]=1; S.n[row.key]=Math.min(999,fin); }
  return true;
}
// "Later": a pair with Justin or Olivia, or one that first fought together from chapter 9 (Bond I is skipped).
const b3BondLate=(row,first)=>B3_BOND_RULES.lateIds.some(id=>row.a===id||row.b===id)||(first!=null&&first>=B3_BOND_RULES.lateFrom);
// The rank of a pair: S the record, chapter the story's chapter now, mastered true when both have mastered one Vibe.
function b3BondRankOf(row,S,chapter,mastered) {
  const first=S&&S.first?S.first[row.key]:null,n=(S&&S.n&&S.n[row.key])||0,late=b3BondLate(row,first),R=B3_BOND_RULES,E=late?R.late:R.early;
  let rank=late||n>=E.ii?2:1;
  if(chapter>=R.iiiChapter&&mastered&&n>=E.iii) rank=3;
  return rank;
}
// A member has mastered one Vibe: any open Vibe at the top Rank (the loadout's `vp`, engine/b3-progress.js).
const b3BondMastered=L=>!!L&&!!L.vp&&Object.keys(L.vp).some(v=>b3Mastered(L,v));
// The ranks for a fight: {pair key: rank} for every pair among `ids`. `loadouts` is {member id: loadout} (mastery is read from it).
function b3BondFightMap(S,ids,chapter,loadouts) {
  const out={};
  for(let i=0;i<ids.length;i++) for(let j=i+1;j<ids.length;j++) { const row=b3BondRow(ids[i],ids[j]); if(!row) continue;
    out[row.key]=b3BondRankOf(row,S,chapter,b3BondMastered(loadouts&&loadouts[ids[i]])&&b3BondMastered(loadouts&&loadouts[ids[j]])); }
  return out;
}
// A story fight starts with these members: every pair among them that has no record yet is born, with this chapter as the chapter it first fought in.
function b3BondSeen(S,ids,chapter) {
  for(let i=0;i<ids.length;i++) for(let j=i+1;j<ids.length;j++) { const row=b3BondRow(ids[i],ids[j]); if(row&&S.first[row.key]==null) S.first[row.key]=Math.max(1,Math.min(99,Math.floor(chapter)||1)); }
}
// A won story fight: every pair among the members who fought it counts one battle together. Returns the keys of the pairs whose rank went up (a rank is read before and after).
function b3BondWin(S,ids,chapter,loadouts) {
  const before=b3BondFightMap(S,ids,chapter,loadouts);
  for(let i=0;i<ids.length;i++) for(let j=i+1;j<ids.length;j++) { const row=b3BondRow(ids[i],ids[j]); if(row) S.n[row.key]=Math.min(999,(S.n[row.key]||0)+1); }
  const after=b3BondFightMap(S,ids,chapter,loadouts),up=[];
  for(const k of Object.keys(after)) if(after[k]>before[k]) up.push(k);
  return up;
}
// In a fight: the rank of the pair of these two units (or ids). cfg.bondRank puts every pair at one rank.
function b3BondOf(F,x,y) {
  const ix=typeof x==='string'?x:x.id,iy=typeof y==='string'?y:y.id,row=b3BondRow(ix,iy); if(!row) return 1;
  const c=F.cfg||{}; if(c.bondRank>=1&&c.bondRank<=3) return c.bondRank;
  if(c.bonds&&c.bonds[row.key]>=1&&c.bonds[row.key]<=3) return c.bonds[row.key];
  return b3BondRankOf(row,null,0,false);
}
// The title a pair shows at a rank (1 to 3), the same everywhere on screen. A rank 4 skin (b3SkinFor in the play layer) may replace the Bond III one.
const b3BondTitle=(row,rank)=>row?row.titles[Math.max(1,Math.min(3,rank))-1]:'';
const B3_BOND_NAME=['','Bond I','Bond II','Bond III'];

// ---------- The combo's clips and objects: the lookups (spec 5.1 and 5.2a, N3 a, N5 b, N7 a) ----------
// A spend is a plan of beats: Set-Up partner's `setup`, Strike partner's `strike`, and at Bond III the Set-Up partner's `ext` (the Attack Extension), so the 44 standard pairs run A, B, A and no two
// clips of one body play back to back. #02 (Tom and Rose) asks for its two combined clips and takes the standard solo stand-ins (N6). Each beat names the clip the game would use (`clip`: the real
// name, or null), the stand-in (`stand`: the partner's own Basic move, which the act beat already carries) and the Vibe object that flies (`obj`: `vobj_<vibe id>` when the cutout exists, else the
// Main Vibe icon). `secs` is the length the whole spend is meant to run on screen (4.0 Tag Team; 7.0 Super Tag Team, 10.0 at Bond III). Nothing waits on any of it: the rules never read this.
const B3_COMBO_BEATS=['setup','strike','ext'];
const b3ComboClipName=(heroId,beat)=>heroId+'_combo_'+beat;
const b3VibeObjectName=vibeId=>'vobj_'+vibeId;
function b3ComboClipLookup(heroId,beat,standMove) { const asked=b3ComboClipName(heroId,beat),real=!!B3_COMBO_ASSETS.clips[asked]; return {asked,clip:real?asked:null,stand:!real,move:real?null:standMove}; }
function b3VibeObjectLookup(vibeId) { const asked=b3VibeObjectName(vibeId),real=!!B3_COMBO_ASSETS.objects[asked]; return {asked,obj:real?asked:null,stand:!real,icon:real?null:vibeId}; }
// #02 Tom and Rose (spec 5.3, N6 a): the two combined Shoulder-Ride clips are the Charge (Bond I and II) and the Charge then the Overhead Slam (Bond III). While they are not made the spend
// runs the standard stand-ins like any other pair and each beat names the combined clips that will replace it (`combined`); when every one of them exists the spend plays them instead.
const B3_COMBINED_02=['tomrose_combined_charge','tomrose_combined_slam'];
function b3ComboSeq(P) {
  const A=P.A,B=P.B,n=P.rank>=3?3:2,out=[];
  for(let i=0;i<n;i++) { const who=i===1?B:A,beat=B3_COMBO_BEATS[i],L=b3ComboClipLookup(who.id,beat,who.basic);
    out.push(Object.assign({beat,unit:who.key,vobj:b3VibeObjectLookup(who.vibe)},L)); }
  if(P.row.combined) {
    const names=P.rank>=3?B3_COMBINED_02.slice():[B3_COMBINED_02[0]];
    for(const e of out) e.combined=names.slice();
    if(names.every(x=>!!B3_COMBO_ASSETS.clips[x])) return names.map((x,i)=>({beat:i?'slam':'charge',unit:A.key,vobj:b3VibeObjectLookup(A.vibe),asked:x,clip:x,stand:false,move:null,combined:names.slice()}));
  }
  return out;
}
const b3ComboSecs=(kind,rank)=>kind==='full'?B3_RULES.combo.secs.sup[Math.max(1,Math.min(3,rank))-1]:B3_RULES.combo.secs.tag;

// ---------- What a spend adds on top of its damage ----------
// Called by b3Ruckus (engine/b3-ruckus.js) once the two halves have landed, with the plan P (b3RuckusPlan's answer) and the action `c`.
//   Tag Team  Bond II and up: the pair's rider (data/b3-bond-fx.js `rider`) runs on the monster that was hit.  Bond III: 1 Pep back to both partners (B3_RULES.combo.refund, inside the 3-a-round cap).
//   Super Tag Team  the pair's effect (`aura.cast`: a heal, a shield, a status on the monsters...) and the aura itself: its status goes on every family member and/or monster for B3_RULES.combo.auraRounds
//   rounds (or the 3 rounds an on or off effect lasts at Bond III when the row prints no longer one; the rows carry their own durations in data/b3-bond-fx.js).
function b3BondFx(F,c,P) {
  const FX=(typeof B3_BOND_FX!=='undefined'&&B3_BOND_FX[P.row.no])||{},B=c.beats;
  c.combo=Object.assign(c.combo||{},{A:P.A,B:P.B,rank:P.rank,row:P.row,kind:P.kind});
  if(P.kind==='double') {
    const tg=c.targets.filter(b3Alive)[0]||null; c.tgt=tg; c.didDamage=c.hit.length>0; c.dealt=null;   // v12bondsb: a splash `of:'dealt'` reads what the two halves took off the monster
    if(P.rank>=2&&FX.rider&&FX.rider.effects&&b3Alive(c.actor)) b3RunEffects(F,c,FX.rider.effects);
    if(P.rank>=3) for(const x of [P.A,P.B]) if(b3Alive(x)) { const got=b3Pep(F,x,B3_RULES.combo.refund,'bond'); if(got) B.push({t:'pep',tgt:x.key,n:got,pep:x.pep,g:'post'}); }
    c.tgt=null;
    return;
  }
  c.tgt=null;
  const A=FX.aura; if(!A) return;
  F.bondPair={keys:[P.A.key,P.B.key],no:P.row.no,rank:P.rank,round:F.round};
  const cast=P.rank>=3&&A.cast3?A.cast3:A.cast;   // v12bondsc: a cast that grows at Bond III (shield sizes)
  if(cast&&cast.length) b3RunEffects(F,c,cast);
  const st=P.rank>=3&&A.st3?A.st3:A.st;
  for(const e of (st||[])) b3RunEffects(F,c,[Object.assign({op:'status',n:A.rounds&&A.rounds[P.rank>=3?1:0]},e)]);
  B.push({t:'aura',src:c.actor.key,pair:P.row.no,rank:P.rank,name:P.row.titles[Math.max(1,P.rank)-1],rounds:(A.rounds&&A.rounds[P.rank>=3?1:0])||2,g:'post'});
}
