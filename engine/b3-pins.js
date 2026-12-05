'use strict';
// engine/b3-pins.js — the Family Scrapbook's rules (spec v12.1 sections 0.4, 1.2, 1.4, 2.7 and 3; Stage D, build v12pins). RULES FILE: no drawing, no page, no timers.
// Loads after engine/b3-progress.js. The 20 Pins and their passives are data/b3-pins.js; the passives' own rules are the hooks, mods and one-offs they name.
//
// THE SCRAPBOOK is one record the whole family shares: scrap = {wins:{<item id>: battles won with it worn so far}, pins:[<item id>, ...] the Pins drawn, in the order drawn}.
// A signature item worn in a story fight from chapter 7 counts one win for itself when that fight is won (b3ScrapWin). The 4th win draws its Pin for good.
// A Pin never leaves the Scrapbook, and the item it came from is not used up (it stays in the bag and keeps its live stats).
// THE PIN SLOT is one per person (the loadout's `pin`, an item id of a drawn Pin), open when the Pocket is (chapter 7, or the story flag unlock_pocket).
// The slot gives the passive and nothing else. One person wears a Pin at a time: putting it on someone takes it off whoever had it (b3PinSet).
// A passive never counts twice on one person: the signature items they wear and the Pin in the slot are one list with no repeats (b3PinsOn).
// In the Battle Lab, the simulator and a game with no story there is no gate and no Scrapbook of their own: a fight takes whatever pins and gear sigs its cfg gives.
// Before chapter 7 the passives do nothing at all (b3PinsOn gives an empty list while `pinOpen` is false), so chapters 1 to 6 play as they always have.

const b3ScrapNew=()=>({wins:{},pins:[]});
// A valid copy of a Scrapbook record: unknown ids dropped, no repeats, a drawn Pin has no win count left, a count never reaches the draw number. Running it twice changes nothing.
function b3ScrapFix(S) {
  const out=b3ScrapNew(); if(!S||typeof S!=='object') return out;
  for(const id of (Array.isArray(S.pins)?S.pins:[])) if(typeof id==='string'&&B3_PINS[id]&&!out.pins.includes(id)) out.pins.push(id);
  const W=S.wins&&typeof S.wins==='object'?S.wins:{};
  for(const id of Object.keys(W)) { const n=Math.floor(Number(W[id])||0); if(B3_PINS[id]&&n>0&&!out.pins.includes(id)) out.wins[id]=Math.min(B3_PIN_WINS-1,n); }
  return out;
}
const b3PinWins=(S,id)=>S&&S.pins.includes(id)?B3_PIN_WINS:Math.min(B3_PIN_WINS,(S&&S.wins&&S.wins[id])||0);
// A won fight: `ids` are the signature items worn by the members who fought. Each counts once. Returns the ids of the Pins this win drew.
function b3ScrapWin(S,ids) {
  const drawn=[];
  for(const id of [...new Set(ids||[])]) {
    if(!B3_PINS[id]||S.pins.includes(id)) continue;
    S.wins[id]=(S.wins[id]||0)+1;
    if(S.wins[id]>=B3_PIN_WINS) { delete S.wins[id]; S.pins.push(id); drawn.push(id); }
  }
  return drawn;
}
// The signature items a member wears (item ids from their slots).
const b3SigsWorn=ids=>(ids||[]).filter(id=>B3_PINS[id]);
// The Pins a member has working in a fight: the signature items worn, then the Pin in the slot, each once. K is b3Kit's answer (`pin`, and `pinOpen`: the gate), G the member's gear sum (`sigs`).
function b3PinsOn(K,G) {
  if(!K||!K.pinOpen) return [];
  const out=[];
  for(const id of [...((G&&G.sigs)||[]),K.pin]) if(id&&B3_PINS[id]&&!out.includes(id)) out.push(id);
  return out;
}
// Who wears a Pin: the member id, or null. `book` is {member id: loadout}.
function b3PinWearer(book,pin) { for(const id in (book||{})) if(book[id]&&book[id].pin===pin) return id; return null; }
// Put a drawn Pin in a member's slot (or `null`: empty it). One person per Pin: whoever wore it has it taken off. Returns true when something changed, false when the rule refuses
// (the Pin is not drawn, or the slot is not open yet).
function b3PinSet(book,scrap,id,pin) {
  const L=book&&book[id]; if(!L) return false;
  if(pin==null) { if(!L.pin) return false; delete L.pin; return true; }
  if(!B3_PINS[pin]||!scrap||!scrap.pins.includes(pin)||!b3PocketOpen(L)||L.pin===pin) return false;
  const was=b3PinWearer(book,pin); if(was&&book[was]) delete book[was].pin;
  L.pin=pin; return true;
}
// A whole book put right: a Pin that is not drawn, a slot that is not open yet and a second wearer are all cleared (the first member in `order` keeps a Pin two of them hold).
// Returns how many slots it cleared. Running it twice changes nothing the second time.
function b3PinFixBook(book,scrap,order) {
  const seen={}; let n=0;
  for(const id of (order||Object.keys(book||{}))) { const L=book&&book[id]; if(!L||!L.pin) continue;
    if(!B3_PINS[L.pin]||!scrap||!scrap.pins.includes(L.pin)||!b3PocketOpen(L)||seen[L.pin]) { delete L.pin; n++; continue; }
    seen[L.pin]=id; }
  return n;
}
// ROSE MODE (spec 2.7): each member whose loadout the game picked wears "the first Pin in the Scrapbook that nobody else wears". The Scrapbook's order is its page, the spec's table (01 to 20).
// "Nobody else" is everyone else in this fight, a member whose own loadout is kept included; a Pin the member already has from a signature item they wear is skipped, because it would count once.
// `auto` are the member ids Rose Mode picks for, in party order; `loadouts` holds a loadout for everyone in the fight; `gear` is cfg.gear (the sigs). Mutates only the loadouts of `auto`.
function b3RosePins(auto,loadouts,scrap,gear) {
  if(!scrap||!scrap.pins.length) return;
  const taken=new Set(); for(const id in loadouts) if(!auto.includes(id)&&loadouts[id]&&loadouts[id].pin) taken.add(loadouts[id].pin);
  const order=B3_PIN_ORDER.filter(k=>scrap.pins.includes(k));
  for(const id of auto) { const L=loadouts[id]; if(!L||!b3PocketOpen(L)) continue; delete L.pin;
    const own=new Set((gear&&gear[id]&&gear[id].sigs)||[]),pick=order.find(k=>!taken.has(k)&&!own.has(k));
    if(pick) { L.pin=pick; taken.add(pick); } }
}
