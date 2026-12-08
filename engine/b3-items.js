'use strict';
// engine/b3-items.js: the battle Items panel (card c-itemspanel1, Tom 2026-12-07; it replaced the radial Items screen of radialitems1).
// Tom: "Replace the current battle Items screen ... with ONE compact smoky-glass panel built for browsing items, plus a lightweight targeting state that uses the real
// party cards / enemy. Landscape only (Surface Duo unfolded sideways, desktop). The panel may cover the battlefield."
// Where it shows: the same screens and fights as the radial menu (b3RadWant in engine/b3-radial.js: wide screens, cfg.radial), when B3.menu is 'items'. The storybook list keeps
// the Items list of every other screen. Nothing here changes a rule: the entries are the deck's own item entries (b3ItemEntries, engine/b3-command.js), the aim step is the
// deck's (b3AimOpts, b3Use), the previews come from b3Preview.
//
// Two states, both B3.menu 'items':
//   browse  (B3IT.stage 'browse')  the glass panel: Back chip, tabs (All plus one per group that has an item), two columns of rows filled row by row, the description strip.
//   target  (B3IT.stage 'target')  the panel folds into a chip at the top (Back chip, the item, the instruction); every valid target shows its ring, "Tap to use" tag and a preview
//           of the result on its own card or enemy plate (engine/b3-book.js asks b3itCards for them); an invalid one is dimmed with its reason. One tap on a valid target uses the item.
// B3.sel is the focused row (a deck index), B3.aimK the aimed option, as everywhere in the deck. B3IT keeps the tab, the scroll (always a whole number of rows) and the last item used.
// Tab words and groups: Heal (Heal one, Heal everyone), Pep, Wake Up, Boost (Team boost), Throw (Damage, Weaken): the groups the old radial screen already used, from the item's own
// category and target in data/party.js. Colours and sizes are the kit's (art/ui/items/, from Tom's items-panel-kit manifest).

const B3IT={tab:'all',stage:'browse',sc:0,prevSc:null,last:null,drag:null,wheelAt:0,tgtIdx:null};
// Sizes in design px (1x of the kit). A row is the kit's 230 x 36 canvas; its visible tile is 224 x 28 inside it. The row pitch is 36, and a row's hit box is 44 high (the
// boxes overlap by 4 px and a tap goes to the nearest row). The viewport shows VR whole rows with half a row of peek above and below (PEEK px each).
// itemspanel2 (Tom 12-08: "the item tiles could be larger, it's hard to tap them on a phone"): rows are drawn at S = 1.3 times the kit (a tile about 47 high), one row every P = 48 px, so a row's tap box is
// the whole 48 and rows never overlap; 5 whole rows show; a small bag gets a panel just tall enough for its rows.
const B3IT_L={RW:230,RH:36,S:1.3,P:48,CW:326,CGAP:10,PADX:20,PADT:8,TABH:46,GAPV:6,VR:5,PEEK:34,STRIPH:62,PADB:10};
const B3IT_C={cream:'#F1E7CF',off:'#B9B9B9',gold:'#C9A24A',goldB:'#D9B25A',navy:'#22305A',text:'#F3E6C8',muted:'#A9A39A',ring:'#E2BC62',
  heal:'#3E8E4E',dmg:'#C0392B',debuff:'#7A3E8E',buff:'#2A9D8F',pep:'#E0852B',offFx:'#8F8F8F'};
const B3IT_W={all:'All',back:'Back',use:'Use',useAll:'Use on everyone',tTgt:'TARGET',tWait:'WAIT',tDur:'DURATION',one:'One ally',foe:'One enemy',every:'Everyone',quick:'Quick',normal:'Normal',
  tapAlly:'Tap an ally to use',tapFoe:'Tap an enemy to use',tapUse:'Tap to use',ko:'Knocked out',fullHp:'Full HP',fullPep:'Full Pep',noEat:'Won’t eat it',notDown:'Not down',unreach:'Can’t reach',
  tabs:{heal:'Heal',pep:'Pep',wake:'Wake Up',boost:'Boost',throw:'Throw'},
  isFull:'Pep is full',itAllFull:'Everyone is at full HP',itNoKo:'No one is down',itAllPep:'Everyone is at full Pep'};
// The groups. fx is the effect icon of the radial kit (art/ui/radial3/fx-<name>.webp); kind says how the item is aimed: 'all' is used at once, 'pick' asks for a family member,
// 'throw' asks for a monster. TODO(pep icon): the Pep items (Hot Cocoa, Fizzy Lemonade) have no icon of their own yet; they use the buff icon on an orange block.
const B3IT_G=[
  {k:'one',tab:'heal',fx:'heal',col:B3IT_C.heal,kind:'pick',ok:S=>S.cat==='heal'&&S.target==='item_hurt'},
  {k:'all',tab:'heal',fx:'heal',col:B3IT_C.heal,kind:'all',ok:S=>S.cat==='heal'&&S.target==='all_family'},
  {k:'wake',tab:'wake',fx:'razzle',col:B3IT_C.heal,kind:'pick',ok:S=>S.cat==='revive'},
  {k:'pep',tab:'pep',fx:'buffs',col:B3IT_C.pep,kind:'pick',ok:S=>S.cat==='boost'&&S.target==='item_pep'},
  {k:'team',tab:'boost',fx:'buffs',col:B3IT_C.buff,kind:'all',ok:S=>S.cat==='boost'&&S.target==='all_family'},
  {k:'dmg',tab:'throw',fx:'clobber',col:B3IT_C.dmg,kind:'throw',ok:S=>S.cat==='throw'&&S.effects.some(e=>e.op==='itemHit')},
  {k:'weak',tab:'throw',fx:'debuffs',col:B3IT_C.debuff,kind:'throw',ok:S=>S.cat==='throw'&&!S.effects.some(e=>e.op==='itemHit')}];
const B3IT_TABS=['heal','pep','wake','boost','throw'];
const b3itGroup=x=>x&&x.item&&x.S?(B3IT_G.find(G=>G.ok(x.S))||null):null;
const b3itImg=f=>'art/ui/items/'+f+'.png?v=itemspanel1';
const b3itFx=f=>'art/ui/radial3/fx-'+f+'.webp?v=turnbar1';

// ---------- tinted 9-slice pieces ----------
// The kit's pieces are white; a plain piece is tinted by a CSS mask. A 9-slice (border-image) cannot be masked in every browser, so the frame and the ring are tinted once here,
// on a canvas, and handed to the CSS as custom properties (--frame, --ring). The panel is drawn without them until they are ready, then drawn again.
const B3IT_TINT={rec:{},pending:0};
function b3itTint(file,color) {
  const k=file+color; if(B3IT_TINT.rec[k]) return B3IT_TINT.rec[k];
  const r=B3IT_TINT.rec[k]={url:'',ok:false}; B3IT_TINT.pending++;
  const im=new Image();
  const done=()=>{ B3IT_TINT.pending--; if(!B3IT_TINT.pending&&typeof b3itOn==='function'&&b3itOn()) b3Render(); };
  im.onload=()=>{ try { const c=document.createElement('canvas'); c.width=im.naturalWidth; c.height=im.naturalHeight; const x=c.getContext('2d'); x.drawImage(im,0,0); x.globalCompositeOperation='source-in'; x.fillStyle=color; x.fillRect(0,0,c.width,c.height); r.url=c.toDataURL('image/png'); r.ok=true; } catch(e) {} done(); };
  im.onerror=done; im.src=b3itImg(file); return r;
}
function b3itTints() { return {frame:b3itTint('panel-frame-9slice',B3IT_C.gold),ring:b3itTint('target-ring-9slice',B3IT_C.ring)}; }
function b3itPre() { b3itTints(); ['item-row-body','item-row-icon-slot','item-row-reason-block','item-row-border','item-row-focus-ring','item-row-shadow','use-button-body','use-button-border','target-tag','target-chip-body','target-chip-border','tab-underline','strip-divider','panel-sheen'].forEach(f=>{ const i=new Image(); i.src=b3itImg(f); });
  ['ic-back','ic-items','chip-back'].forEach(f=>{ const i=new Image(); i.src=b3r3Img(f); }); ['heal','razzle','buffs','clobber','debuffs'].forEach(f=>{ const i=new Image(); i.src=b3itFx(f); }); }

// ---------- what is on the screen ----------
function b3itOn() {
  const g=typeof B3SB!=='undefined'&&B3SB.on?B3SB.g:null;
  return !!(B3.menu==='items'&&g&&typeof b3RadWant==='function'&&b3RadWant(g));
}
const b3itTarget=()=>b3itOn()&&B3IT.stage==='target';
// Every item entry of the deck with its group, in the deck's own order (category, then name: engine/b3-command.js b3BagIds).
const b3itEntries=()=>B3.deck.map((x,i)=>({x,i,G:b3itGroup(x)})).filter(o=>o.x.menu==='items'&&o.G);
function b3itTabs() {
  const E=b3itEntries(),out=[{k:'all',w:B3IT_W.all,n:E.length}];
  B3IT_TABS.forEach(k=>{ const n=E.filter(o=>o.G.tab===k).length; if(n) out.push({k,w:B3IT_W.tabs[k],n}); });
  return out;
}
// The rows of a tab: usable first, then unusable, each in the deck's order (the order never changes while the panel is open).
function b3itList(tab) {
  const E=b3itEntries().filter(o=>tab==='all'||o.G.tab===tab);
  return E.filter(o=>o.x.can.ok).concat(E.filter(o=>!o.x.can.ok));
}
const b3itIdx=()=>b3itList(B3IT.tab).map(o=>o.i);
// A short reason for a row's reason block, and the full sentence for the strip.
function b3itWhy(why,full) {
  const W=B3_FORECAST,T=B3IT_W;
  const m=why===W.itAllFull?[T.isFull==='x'?'':'Everyone full',T.itAllFull]:why===W.itNoKo?['No one is down',T.itNoKo]:why===W.itAllPep?['Pep is full',T.itAllPep]:[why,why];
  if(why===W.itAllFull) m[0]='HP is full';
  const s=m[full?1:0]; return full?(/[.!?]$/.test(s)?s:s+'.'):s;
}
function b3itUseWord(e) { const G=b3itGroup(e); return G&&G.kind==='all'?B3IT_W.useAll:B3IT_W.use; }
function b3itTargetWord(e) { const G=b3itGroup(e); return !G?'':G.kind==='all'?B3IT_W.every:G.kind==='throw'?B3IT_W.foe:B3IT_W.one; }
function b3itWaitWord(e) { return e.S.rec<=B3_ITEM_WAIT.quick?B3IT_W.quick:B3IT_W.normal; }
// The status an item puts on someone, when the data gives it a duration (Gold Star: 2 turns). Nothing otherwise: no field is made up.
function b3itDuration(e) {
  const E=(e.S.effects||[]).find(x=>x.op==='status'&&B3_STATUS[x.id]&&B3_STATUS[x.id].dur); if(!E) return '';
  const d=B3_STATUS[E.id].dur; return d.n+' '+(d.unit||'turn')+(d.n===1?'':'s');
}
// The amount line of the item for the cap (kept from the radial screen's words): not drawn on rows, used by the strip's subtitle fallback.
const b3itSub=e=>String(e.S.short||e.S.desc||'');

// ---------- opening, tabs, focus, scroll ----------
// Called when the Items ribbon is tapped (engine/b3-command.js b3CmdPick): the first tab, scrolled to the top, focus on the item used last if it can still be used, else the first usable item.
function b3itStart() {
  if(B3.menu!=='items'||!b3itOn()) return;
  B3.deck=b3DeckBuild(); B3IT.tab='all'; B3IT.stage='browse'; B3IT.sc=0; B3IT.prevSc=null; B3IT.drag=null;
  const L=b3itList('all'); if(!L.length) return;
  const pick=L.find(o=>o.x.can.ok&&o.x.item===B3IT.last)||L.find(o=>o.x.can.ok)||L[0];
  B3.sel=pick.i; b3AimDefault(pick.x); b3itReveal(L.indexOf(pick),L.length);
}
const b3itRows=n=>Math.ceil(n/2);
const b3itOver=()=>b3itRows(b3itEntries().length)>B3IT_L.VR;   // the panel's size follows the bag (the All tab), so it never changes between tabs
const b3itBase=()=>b3itOver()?B3IT_L.PEEK:5;   // where the first row sits in the viewport
const b3itMaxK=n=>Math.max(0,b3itRows(n)-B3IT_L.VR);
const b3itK=()=>Math.round(B3IT.sc/B3IT_L.P);
// Bring grid position p into the whole rows of the viewport, moving by whole rows only.
function b3itReveal(p,n) {
  const L=B3IT_L,r=Math.floor(p/2),k=b3itK(); let nk=k;
  if(r<k) nk=r; else if(r>k+L.VR-1) nk=r-L.VR+1;
  B3IT.sc=Math.max(0,Math.min(b3itMaxK(n),nk))*L.P;
}
function b3itSetTab(tab,silent) {
  const T=b3itTabs(); if(!T.some(t=>t.k===tab)||B3IT.tab===tab) return false;
  B3IT.tab=tab; B3IT.sc=0; B3IT.prevSc=null; const L=b3itList(tab);
  if(L.length) { const f=L.find(o=>o.x.can.ok)||L[0]; b3Select(f.i); } else b3Render();
  return true;
}
function b3itTabStep(d) {
  const T=b3itTabs(),i=Math.max(0,T.findIndex(t=>t.k===B3IT.tab)); if(T.length<2) return false;
  b3itSetTab(T[(i+d+T.length)%T.length].k); return true;
}
// Keyboard Q and E (engine/b3-deck.js b3Key) and the pad's L and R (engine/main.js): switch tabs in the browse state.
function b3itTabKey(d) { if(!b3itOn()||B3IT.stage!=='browse'||battle.state!=='command'||B3.ui!=='deck') return false; b3Sfx('move'); b3itTabStep(d); return true; }
function b3itPadTabs(L,R) {
  if(!b3itOn()) return false;
  if(B3IT.stage==='browse'&&(L||R)) b3itTabStep(R?1:-1);
  return true;
}
// Scroll by whole rows (the chevrons, the wheel, a settled drag).
function b3itScrollRows(d) {
  const n=b3itList(B3IT.tab).length,k=Math.max(0,Math.min(b3itMaxK(n),b3itK()+d)); if(k===b3itK()) return false;
  B3IT.prevSc=B3IT.sc; B3IT.sc=k*B3IT_L.P; b3Render(); return true;
}
// Arrow keys and the D-pad in the browse state: up and down move a row, left and right the other column (never scrolling); in the target state they cycle the targets.
function b3itDir(d) {
  if(!b3itOn()) return false;
  if(B3IT.stage==='target') { b3AimStep(d); return true; }
  const L=b3itList(B3IT.tab),n=L.length; if(!n) return true;
  let p=L.findIndex(o=>o.i===B3.sel); if(p<0) p=0;
  let q=p;
  if(d==='left') q=p%2===1?p-1:p; else if(d==='right') q=p%2===0&&p+1<n?p+1:p;
  else if(d==='up') q=p-2>=0?p-2:p; else if(d==='down') q=p+2<n?p+2:(Math.floor(p/2)<b3itRows(n)-1?n-1:p);
  if(q===p) { b3Sfx('nope'); return true; }
  b3itReveal(q,n); B3IT.prevSc=null; b3Select(L[q].i); return true;
}
// Enter, A: from the browse state pick the focused item, from the target state use it on the aimed target.
function b3itA() {
  if(!b3itOn()) return false;
  if(B3IT.stage==='target') { const e=b3Entry(); if(e) B3IT.last=e.item; b3Use(); return true; }
  b3itPick(); return true;
}
// Pick the focused item: a usable one used at once when it reaches everyone, else the targeting state; an unusable one only says why.
function b3itPick() {
  if(!b3itOn()||battle.state!=='command'||B3.ui!=='deck') return;
  const e=b3Entry(); if(!e||e.menu!=='items') return;
  if(!e.can.ok) { b3Nope(b3itWhy(e.can.why,true)); return; }
  const G=b3itGroup(e); if(!G) return;
  if(G.kind==='all') { B3IT.last=e.item; b3Use(); return; }
  B3IT.stage='target'; b3AimDefault(e); B3.look=null; B3.note=''; b3Sfx('select'); b3Render();
}
// Back from the target state to the browse state, the same tab, item and scroll; false when not in the target state (the caller then goes back to the first menu).
function b3itBack() {
  if(!b3itOn()||B3IT.stage!=='target') return false;
  B3IT.stage='browse'; B3.look=null; b3Sfx('move'); b3Render(); return true;
}
// A tap on a monster or a family card in the target state (engine/b3-deck.js b3TapUnit): a valid target uses the item at once, an invalid one only says why.
function b3itTap(t) {
  if(!b3itTarget()||battle.state!=='command'||B3.ui!=='deck'||!t) return false;
  const e=b3Entry(); if(!e) return true;
  const os=e.opts||[],k=os.findIndex(o=>o.units[0]===t);
  if(k<0||os[k].no) { b3Sfx('nope'); return true; }
  B3.aimK=os[k].key; B3IT.last=e.item; b3Use(); return true;
}
function b3itHide() { const el=document.getElementById('b3-itp'); if(el&&el.innerHTML) { el.innerHTML=''; el.className=''; } B3IT.stage='browse'; B3IT.drag=null; }

// ---------- previews on the real cards and plates ----------
// For the state on screen: {stage, e, units:{key:{hp0,hp1,max,pep0,pep1,adds:[names],revive,dmg,why}}, dim:{key:reason}, foes:{key:{...}}, tgtKeys}. Null when the panel shows nothing about targets.
// The target state previews every valid target at once; the browse state previews the family only when the focused item reaches everyone (and can be used).
function b3itCards() {
  if(!b3itOn()||battle.state!=='command'||B3.ui!=='deck') return null;
  const e=b3Entry(),F=B3.F; if(!e||e.menu!=='items'||!B3.view) return null;
  const G=b3itGroup(e); if(!G) return null;
  const tgt=B3IT.stage==='target';
  if(!tgt&&!(G.kind==='all'&&e.can.ok)) return null;
  const out={tgt,e,G,units:{},dim:{},foes:{},valid:{}};
  const view=k=>B3.view.u[k];
  (e.opts||[]).forEach(o=>{
    const P=(()=>{ try { return b3Preview(F,B3.actor,e.id,o.key); } catch(err) { return null; } })(),ok=P&&P.ok;
    if(o.no) { out.dim[o.units[0].key]=b3itShortNo(o.no,o.units[0]); return; }
    o.units.forEach(u=>{
      const v=view(u.key); if(!v) return;
      const E=(e.S.effects||[]).find(x=>x.op==='heal'||x.op==='revive'||x.op==='pep'||x.op==='itemHit'||x.op==='status')||{};
      const rec={key:u.key,hp0:Math.max(0,v.hp),max:v.maxHp,pep0:v.pep,adds:[]};
      const hv=ok?P.heals.filter(h=>h.tgt===u.key).reduce((a,h)=>a+h.n,0):0;
      if(E.op==='heal') rec.hp1=Math.min(v.maxHp,v.hp+(ok&&P.heals.some(h=>h.tgt===u.key)?hv:E.flat));
      if(E.op==='revive'||(ok&&P.revives.includes(u.key))) { rec.revive=true; rec.hp1=Math.max(1,Math.round(v.maxHp*(E.hp||.5))); }
      if(E.op==='pep') rec.pep1=Math.min(B3_RULES.pep.max,(v.pep||0)+E.n);
      if(E.op==='itemHit'||(u.side==='foe'&&ok&&P.tgts[u.key])) { const d=ok&&P.tgts[u.key]?Math.round(P.tgts[u.key].dmg):E.n; rec.dmg=d; rec.hp1=Math.max(0,v.hp-d); }
      const adds=ok?P.adds.filter(a=>a.tgt===u.key).map(a=>B3_STATUS[a.id]&&B3_STATUS[a.id].name).filter(Boolean):[];
      if(!adds.length&&E.op==='status'&&B3_STATUS[E.id]&&(o.units.length>0)) adds.push(B3_STATUS[E.id].name);
      rec.adds=adds.filter((n,i,a)=>a.indexOf(n)===i);
      (u.side==='foe'?out.foes:out.units)[u.key]=rec; out.valid[u.key]=true;
    });
  });
  if(tgt) {   // who cannot be used on: every family member that is not a valid target (a heal never reaches the knocked out, a Wake Up only them); monsters only when it is a throw
    const foeThrow=G.kind==='throw';
    if(!foeThrow) F.party.forEach(u=>{ if(out.valid[u.key]||out.dim[u.key]) return; const v=view(u.key); out.dim[u.key]=u.ko||(v&&v.ko)?B3IT_W.ko:(G.k==='wake'?B3IT_W.notDown:B3IT_W.unreach); });
    else F.foes.forEach(f=>{ if(!b3Alive(f)||out.valid[f.key]) return; out.dim[f.key]=B3IT_W.unreach; });
  }
  return out;
}
function b3itShortNo(no,u) {
  const W=B3_FORECAST;
  if(u&&u.ko) return B3IT_W.ko;
  if(no===W.itFull.replace('{n}',u?u.name:'')) return B3IT_W.fullHp;
  if(no===W.itPepFull.replace('{n}',u?u.name:'')) return B3IT_W.fullPep;
  if(no===W.itDog.replace('{n}',u?u.name:'')) return B3IT_W.noEat;
  return /full HP/i.test(no)?B3IT_W.fullHp:/full Pep/i.test(no)?B3IT_W.fullPep:no;
}
// What a party card adds for this state (engine/b3-book.js b3RenderCards): classes, the ring and tag, the HP text, the ghost bar, the ghost pips, the pending badges.
function b3itCardFx(IT,u) {
  if(!IT) return null;
  const k=u.key,p=IT.units[k],why=IT.dim[k],T=B3IT_W;
  const keyFocus=IT.tgt&&B3.keys&&b3AimOpt()&&b3AimOpt().units[0]===u;
  if(why) return {cls:' itdim',tag:'<i class="itt no" data-why="1"><b>'+btEsc(why)+'</b></i>'};
  if(!p) return null;
  const hpTxt=p.hp1!=null&&p.hp1!==p.hp0?'<span class="itn">'+p.hp0+'</span><i class="ita">→</i><span class="itg">'+p.hp1+'</span> HP':null;
  const badges=[]; if(p.revive) badges.push('Wakes up'); p.adds.forEach(n=>badges.push(n));
  return {cls:(IT.tgt?' ittgt':'')+(keyFocus?' itfoc':''),
    tag:IT.tgt?'<i class="itt"><b>'+btEsc(T.tapUse)+'</b></i>':'',
    ring:IT.tgt?'<i class="itr"></i>':'',
    ht:hpTxt,hp0:p.hp0,hp1:p.hp1,max:p.max,pep1:p.pep1,
    badges:badges.length?'<div class="itbd">'+badges.map(n=>'<span class="'+(IT.G.kind==='throw'?'bad':'good')+'">'+btEsc(n)+'</span>').join('')+'</div>':''};
}
// The same for a monster's HUD row (b3HudRows): ring, tag, damage preview and the HP the hit would take.
function b3itFoeFx(IT,x) {
  if(!IT||!IT.tgt) return null;
  const p=IT.foes[x.key],why=IT.dim[x.key]; if(!p&&!why) return null;
  if(why) return {cls:' itdim',tag:'<i class="itt no"><b>'+btEsc(why)+'</b></i>'};
  return {cls:' ittgt',ring:'<i class="itr"></i>',tag:'<i class="itt"><b>'+btEsc(B3IT_W.tapUse)+'</b></i>',
    dmg:p.dmg!=null&&p.dmg>0?'<i class="itdm">−'+p.dmg+'</i>':(p.adds&&p.adds.length?'<i class="itdm st">'+btEsc(p.adds[0])+'</i>':''),after:p.hp1!=null?p.hp1:null};
}
// The lost share of a monster's HP bar for the ghost segment.
const b3itFoeGhost=x=>{ const IT=b3itCards(); if(!IT||!IT.tgt) return null; const p=IT.foes[x.key]; return p&&p.dmg>0&&x.max?{from:Math.max(0,x.hp-p.dmg)/x.max,to:x.hp/x.max}:null; };
// The monsters' own pictures: a ring and tag around each valid monster (the plate under it has its own); positions are the plates' (bcFoePos).
function b3itMonsterRings(g,IT) {
  if(!IT||!IT.tgt) return '';
  const pos=typeof bcFoePos==='function'?bcFoePos(g):{}; let h='';
  for(const k of Object.keys(IT.foes)) { const p=pos[k]; if(!p) continue;
    const w=Math.max(70,p.w*.72),hh=Math.max(60,p.h*.78),x=p.cx-w/2,y=p.y+p.h*.16;
    h+='<div class="itmr" style="left:'+x.toFixed(1)+'px;top:'+y.toFixed(1)+'px;width:'+w.toFixed(1)+'px;height:'+hh.toFixed(1)+'px"><i class="itr"></i><i class="itt"><b>'+btEsc(B3IT_W.tapUse)+'</b></i></div>'; }
  return h;
}

// ---------- drawing ----------
function b3itEl() {
  let el=document.getElementById('b3-itp'); const bar=document.getElementById('b3-bar'); if(!bar) return null;
  if(!el) { el=document.createElement('div'); el.id='b3-itp'; bar.appendChild(el); b3itWire(el); b3itPre(); }
  return el;
}
function b3itGeo(g) {
  const L=B3IT_L,W=L.PADX*2+L.CW*2+L.CGAP,vh=b3itOver()?L.VR*L.P+2*L.PEEK:Math.max(1,b3itRows(b3itEntries().length))*L.P+10,H=L.PADT+L.TABH+L.GAPV+vh+L.GAPV+L.STRIPH+L.PADB;
  let left=(g.W-W)/2; const fam=Object.values(b3StoryFamBoxes(g)); if(fam.length) left=Math.min(left,Math.min(...fam.map(f=>f.x))-14-W);
  return {W,H,vh,left:Math.max(10,left),top:g.TB+8,vtop:L.PADT+L.TABH+L.GAPV};
}
const b3itTag=(cls,html)=>'<i class="'+cls+'"></i>'+(html||'');
function b3itIcon(G,off) { return '<i class="ric" style="-webkit-mask-image:url('+b3itFx(G.fx)+');mask-image:url('+b3itFx(G.fx)+')"></i>'; }
function b3itRow(o,p) {
  const L=B3IT_L,x=o.x,G=o.G,off=!x.can.ok,hi=o.i===B3.sel,c=p%2,r=Math.floor(p/2);
  const left=L.PADX+c*(L.CW+L.CGAP),top=b3itBase()+r*L.P,col=off?B3IT_C.offFx:G.col;
  return '<div class="itw'+(off?' off':'')+(hi?' hi':'')+'" data-i="'+o.i+'" role="button" aria-pressed="'+hi+'" aria-label="'+btEsc(x.name)+'" style="left:'+left+'px;top:'+top+'px">'
    +'<i class="L sh"></i><i class="L bd" style="--c:'+(off?B3IT_C.off:B3IT_C.cream)+'"></i><i class="L is" style="--c:'+col+'"></i>'+(off?'<i class="L rr"></i>':'')+'<i class="L bo"></i>'
    +b3itIcon(G,off)+'<b class="rn'+(x.name.length>15?' sm':'')+'">'+btEsc(x.name)+'</b>'
    +(off?'<span class="rw">'+btEsc(b3itWhy(x.can.why,false))+'</span>':'<span class="rc">x'+x.n+'</span>')
    +(hi?'<i class="L fr"></i>':'')+'<i class="hit"></i></div>';
}
function b3itStrip(e,g) {
  const L=B3IT_L,G=b3itGroup(e),off=!e.can.ok,dur=b3itDuration(e),W=B3IT_W,col=off?B3IT_C.offFx:G.col;
  const sub=off?b3itWhy(e.can.why,true):b3itSub(e);
  const fld=(lab,val)=>'<span class="sf"><i class="sd"></i><b>'+btEsc(lab)+'</b><em>'+btEsc(val)+'</em></span>';
  return '<div class="its"><i class="itsg"></i><i class="itsf"></i>'
    +'<span class="sib" style="--c:'+col+'"><i></i><span class="sic" style="-webkit-mask-image:url('+b3itFx(G.fx)+');mask-image:url('+b3itFx(G.fx)+')"></span></span>'
    +'<span class="snm"><b>'+btEsc(e.name)+'</b><em>'+btEsc(sub)+'</em></span>'
    +'<span class="sfs">'+fld(W.tTgt,b3itTargetWord(e))+fld(W.tWait,b3itWaitWord(e))+(dur?fld(W.tDur,dur):'')+'</span>'
    +'<button type="button" class="itu'+(off?' off':'')+(G.kind==='all'?' wide':'')+'" data-use="1"'+(off?' aria-disabled="true"':'')+'><i class="ub"></i><i class="uo"></i><b>'+btEsc(b3itUseWord(e))+'</b></button></div>';
}
const b3itBackChip=(l,t)=>'<button type="button" class="itbk" data-itb="1" aria-label="'+B3IT_W.back+'" style="left:'+l+'px;top:'+t+'px"><i class="bkc"></i><i class="bki"></i></button>';

function b3RenderItems(g) {
  const el=b3itEl(); if(!el) return;
  if(typeof b3RadHide==='function') b3RadHide();
  const e=b3Entry(); const Tn=b3itTints();
  const root=document.documentElement.style;   // the tinted 9-slices are page variables: the party cards and enemy plates (outside this panel) use the ring too
  if(Tn.frame.ok) root.setProperty('--frame','url('+Tn.frame.url+')'); if(Tn.ring.ok) root.setProperty('--ring','url('+Tn.ring.url+')');
  const geo=b3itGeo(g),L=B3IT_L; let h='';
  if(B3IT.stage==='target'&&e&&e.menu==='items') {
    const G=b3itGroup(e),w=Math.min(380,geo.W-70),cl=geo.left,ct=g.TB+10;
    h+='<div class="itc" style="left:'+cl+'px;top:'+ct+'px">'+b3itBackChip(0,-6)
      +'<div class="itcb" style="left:56px;width:'+w+'px"><i class="itcg"></i><i class="itcf"></i><span class="itci" style="--c:'+G.col+'"><i></i><span class="sic" style="-webkit-mask-image:url('+b3itFx(G.fx)+');mask-image:url('+b3itFx(G.fx)+')"></span></span>'
      +'<b class="itcn">'+btEsc(e.name)+'<em>x'+e.n+'</em></b><span class="itci2">'+btEsc(G.kind==='throw'?B3IT_W.tapFoe:B3IT_W.tapAlly)+'</span></div></div>';
    el.innerHTML=h+b3itMonsterRings(g,b3itCards()); el.className='on tgt'; return;
  }
  const list=b3itList(B3IT.tab),n=list.length,rows=b3itRows(n),over=rows>L.VR,max=b3itMaxK(n),k=b3itK(),tabs=b3itTabs();
  if(!tabs.some(t=>t.k===B3IT.tab)) { B3IT.tab='all'; B3IT.sc=0; }
  const ft=over&&k>0,fb=over&&k<max;
  const tabH=tabs.map(t=>'<button type="button" class="itt2'+(t.k===B3IT.tab?' on':'')+'" data-tab="'+t.k+'" role="tab" aria-selected="'+(t.k===B3IT.tab)+'"><span><b>'+btEsc(t.w)+'</b><sup>'+t.n+'</sup>'+(t.k===B3IT.tab?'<i class="ul"></i>':'')+'</span></button>').join('');
  const rowsH=list.map((o,p)=>b3itRow(o,p)).join('');
  const chev=(cls,y)=>'<button type="button" class="chv '+cls+'" data-chv="'+(cls==='up'?-1:1)+'" aria-label="'+(cls==='up'?'Scroll up':'Scroll down')+'" style="left:'+(L.PADX+L.CW+L.CGAP/2-22)+'px;top:'+y+'px"><svg viewBox="0 0 16 10"><path d="'+(cls==='up'?'M1.5 8.5 8 2l6.5 6.5':'M1.5 1.5 8 8l6.5-6.5')+'" fill="none" stroke="#D9B25A" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg></button>';
  let sb=''; if(over) { const th=geo.vh-2*L.PEEK*.0,tr=geo.vh-8,tk=Math.max(26,tr*L.VR/rows),ty=4+(tr-tk)*(max?k/max:0); sb='<i class="sbt" style="top:'+(geo.vtop+4)+'px;height:'+tr+'px"></i><i class="sbh" style="top:'+(geo.vtop+ty)+'px;height:'+tk+'px"></i>'; }
  let tx=''; if(e&&e.menu==='items') tx=b3itStrip(e,g);
  h='<div class="itg" style="left:'+geo.left+'px;top:'+geo.top+'px;width:'+geo.W+'px;height:'+geo.H+'px">'
    +'<i class="itgl"></i><i class="itgs"></i><i class="itgf"></i>'
    +b3itBackChip(10,L.PADT-2)+'<div class="ittabs" role="tablist" style="left:'+(L.PADX+50)+'px;top:'+L.PADT+'px">'+tabH+'</div>'
    +'<div class="itv'+(ft&&fb?' ftb':ft?' ft':fb?' fb':'')+'" style="top:'+geo.vtop+'px;height:'+geo.vh+'px"><div class="itrows" style="height:'+(b3itBase()+(b3itOver()?L.PEEK:5)+rows*L.P)+'px">'+rowsH+'</div></div>'
    +(ft?chev('up',geo.vtop+L.PEEK*.5-14):'')+(fb?chev('dn',geo.vtop+geo.vh-L.PEEK*.5-16):'')+sb
    +'<div class="itstrip" style="top:'+(geo.vtop+geo.vh+L.GAPV)+'px">'+tx+'</div></div>';
  el.innerHTML=h; el.className='on'; el.dataset.stage='browse';
  // the rows' scroll: a change is animated one row; anything else is drawn in place
  const rr=el.querySelector('.itrows'); if(rr) { const prev=B3IT.prevSc; B3IT.prevSc=null;
    if(prev!=null&&prev!==B3IT.sc) { rr.style.transform='translateY('+(-prev)+'px)'; void rr.offsetWidth; rr.style.transition='transform .18s ease-out'; rr.style.transform='translateY('+(-B3IT.sc)+'px)'; }
    else rr.style.transform='translateY('+(-B3IT.sc)+'px)'; }
}

// ---------- input: taps, drags, the wheel, hover ----------
// The row nearest to a screen point (a row's hit box is 44 high, overlapping its neighbours by 4: the nearest centre wins), or null outside every row.
function b3itRowAt(el,x,y) {
  let best=null,bd=1e9;
  for(const w of el.querySelectorAll('.itw')) { const r=w.getBoundingClientRect(),cx=r.left+r.width*.48,cy=r.top+r.height*.5,hh=Math.min(r.height*1.22,r.height+8)/2; if(x<r.left-4||x>r.right+60||y<cy-hh||y>cy+hh) continue; const d=Math.abs(y-cy)+Math.abs(x-cx)*.05; if(d<bd) { bd=d; best=w; } }
  return best;
}
function b3itViewK(box) { const r=box.getBoundingClientRect(),rot=document.documentElement.classList.contains('rotated'),len=rot?r.width:r.height; return len?box.offsetHeight/len:1; }
function b3itWire(el) {
  const live=()=>b3itOn()&&battle.state==='command'&&B3.ui==='deck'&&B3IT.stage==='browse';
  el.addEventListener('pointerdown',e=>{
    if(!b3itOn()||battle.state!=='command'||B3.ui!=='deck') return;
    const box=e.target.closest('.itv'); B3IT.drag=null; if(!box||B3IT.stage!=='browse') { B3IT.down={t:e.target,x:e.clientX,y:e.clientY,type:e.pointerType}; return; }
    const rr=box.querySelector('.itrows'); rr.style.transition='none';
    B3IT.drag={box,rr,k:b3itViewK(box),x:e.clientX,y:e.clientY,sc0:B3IT.sc,moved:false,pts:[[performance.now(),0]],t:e.target,type:e.pointerType};
    const mv=ev=>{ const D=B3IT.drag; if(!D) return; const rot=document.documentElement.classList.contains('rotated'),raw=rot?-(ev.clientX-D.x):(ev.clientY-D.y),dd=raw*D.k;
      if(!D.moved&&Math.abs(dd)<8) return; D.moved=true; if(ev.cancelable) ev.preventDefault();
      const n=b3itList(B3IT.tab).length,maxPx=b3itMaxK(n)*B3IT_L.P,v=Math.max(-24,Math.min(maxPx+24,D.sc0-dd)); D.rr.style.transform='translateY('+(-v)+'px)'; D.cur=v; D.pts.push([performance.now(),v]); if(D.pts.length>6) D.pts.shift(); };
    const up=ev=>{ window.removeEventListener('pointermove',mv); window.removeEventListener('pointerup',up); window.removeEventListener('pointercancel',up);
      const D=B3IT.drag; B3IT.drag=null; if(!D||!live()) return;
      if(!D.moved) { b3itTapAt(el,ev,D.t,D.type); return; }
      B3IT.swallow=performance.now();
      const n=b3itList(B3IT.tab).length,P=B3IT_L.P,a=D.pts[0],z=D.pts[D.pts.length-1],dt=Math.max(16,z[0]-a[0]),vel=(z[1]-a[1])/dt;   // px per ms, momentum for 160 ms
      const land=D.cur+vel*160,k=Math.max(0,Math.min(b3itMaxK(n),Math.round(land/P)));
      B3IT.prevSc=D.cur; B3IT.sc=k*P; b3Render(); };
    window.addEventListener('pointermove',mv,{passive:false}); window.addEventListener('pointerup',up); window.addEventListener('pointercancel',up);
  });
  // taps outside the rows: tabs, Back, Use, chevrons
  el.addEventListener('pointerup',e=>{ const D=B3IT.down; B3IT.down=null; if(!D||B3IT.drag) return; if(Math.hypot(e.clientX-D.x,e.clientY-D.y)>10) return; b3itTapAt(el,e,D.t,D.type); });
  el.addEventListener('click',e=>{ e.stopPropagation(); });   // the panel owns its taps; nothing under it reacts
  el.addEventListener('wheel',e=>{ if(!live()||!e.target.closest('.itv')) return; e.preventDefault(); const t=performance.now(); if(t-B3IT.wheelAt<90) return; B3IT.wheelAt=t; b3itScrollRows(e.deltaY>0?1:-1); },{passive:false});
  el.addEventListener('pointermove',e=>{
    if(e.pointerType!=='mouse'||e.buttons||B3IT.drag||!live()) return;
    const box=e.target.closest&&e.target.closest('.itv'); if(!box) return; const w=b3itRowAt(el,e.clientX,e.clientY); if(!w) return;
    const i=Number(w.dataset.i); if(i!==B3.sel) b3Select(i); });
}
function b3itTapAt(el,e,target,type) {
  if(!b3itOn()||battle.state!=='command'||B3.ui!=='deck'||B3IT.stage!=='browse') { if(b3itOn()&&B3IT.stage==='target'&&target&&target.closest&&target.closest('[data-itb]')) b3itBack(); return; }
  const t=target&&target.closest?target:null; if(!t) return;
  if(t.closest('[data-itb]')) { b3CmdBack(); return; }
  const tb=t.closest('[data-tab]'); if(tb) { b3Sfx('move'); b3itSetTab(tb.dataset.tab); return; }
  if(t.closest('[data-use]')) { b3itPick(); return; }
  const cv=t.closest('[data-chv]'); if(cv) { b3Sfx('move'); b3itScrollRows(Number(cv.dataset.chv)); return; }
  if(t.closest('.itv')) { const w=b3itRowAt(el,e.clientX,e.clientY); if(!w) return;
    const i=Number(w.dataset.i); if(i===B3.sel) { b3itPick(); return; }   // the focused row tapped again: pick it
    b3Select(i); if(type==='mouse') b3itPick(); }
}
