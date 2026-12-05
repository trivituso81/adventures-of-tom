'use strict';
// engine/b3-skins.js — Battle 3 stage 16: Tombo skins on the Super Tag Team (v12bonds: the recorded lines under the pair's Bond title). PLAY LAYER: it reads story flags, so the rules files
// (engine/b3-ruckus.js and the others the simulator loads) never see it. Table: data/b3-tombo-skins.js.
//
// Which skin is live for a pair of family members: among the skins whose `pairs` hold exactly these two ids and whose story flag is set
// (in a Battle Lab fight, cfg.lab, every skin counts as unlocked, as battle 2's Lab has every Tombo), the one with the highest `rank`;
// on a tie the later row (the newest unlocked in story order is the higher tier of that partner). No skin: no recorded lines. The pair's title is always its Bond title (b3SkinTitle).

function b3SkinUnlocked(s) {
  if(typeof B3!=='undefined'&&B3.cfg&&B3.cfg.lab) return true;
  return typeof flag==='function'&&!!flag(s.flag);
}
// idA, idB: character ids ('tom', 'grace'). Returns the live skin row or null.
function b3SkinFor(idA,idB) {
  let best=null;
  for(const s of B3_SKINS) {
    if(!s.pairs.some(p=>(p[0]===idA&&p[1]===idB)||(p[0]===idB&&p[1]===idA))||!b3SkinUnlocked(s)) continue;
    if(!best||s.rank>=best.rank) best=s;
  }
  return best;
}
// The same, for the two units of a Super Tag Team (unit keys).
function b3SkinForUnits(F,keyA,keyB) {
  const a=b3Unit(F,keyA),b=b3Unit(F,keyB);
  return a&&b?b3SkinFor(a.id,b.id):null;
}
// The recorded lines of the skin the pair says, whoever fires it: [[who, key, mute?], ...] in the table's order, only for the two who fire it.
function b3SkinLines(s,idA,idB) { return s.lines.filter(l=>l[0]===idA||l[0]===idB); }
// The ones that play: a line marked mute (the third element, N1 b of spec 5.1) names a retired old move or food item and is skipped.
function b3SkinPlay(s,idA,idB) { return b3SkinLines(s,idA,idB).filter(l=>!l[2]); }
// Plays them, a beat apart (the partner first, then Tom, as battle 2's Tombos did). `say` is engine/speech.js: a baked clip when the words match
// one, speech synthesis otherwise; it does nothing while sound is off.
function b3SkinSay(s,idA,idB) {
  if(typeof say!=='function') return;
  b3SkinPlay(s,idA,idB).forEach((l,i)=>say(l[0],l[1],.15+i*1.7));
}
// The title the screen shows for a pair at a Bond rank (1 to 3): the pair's Bond title (`base`, engine/b3-bond.js), except where a rank 4 skin replaces it by its story flag
// (the Lab's every-skin switch does not count here, so the Lab shows the three Bond titles): Birthday Wish for Tom with Rose or Grace, The Extra Place for Tom and Grace at Bond III.
function b3SkinTitle(idA,idB,rank,base) {
  for(const id of ['wish','ff4']) {
    const s=B3_SKIN_BY_ID[id]; if(!s||!(typeof flag==='function'&&flag(s.flag))) continue;
    if(!s.pairs.some(p=>(p[0]===idA&&p[1]===idB)||(p[0]===idB&&p[1]===idA))) continue;
    if(id==='ff4'&&rank<3) continue;
    return s.name;
  }
  return base;
}
