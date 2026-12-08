'use strict';
// engine/b3-radial.js — the radial ability menu (card c-radialmenu1, Tom 2026-12-05).
// Tom: "implement a new ability menu system laid out like the above, but using totally different graphics ... the abilities should be in a vertical
// radial layout like in the screenshot, with the minor vibe abilities on the outside and main vibe abilities on the inside, each with a header ...
// so i can view in battle lab."
// Where it shows: every fight Tom plays (cfg.radial: set by b3LabGo for Battle Lab fights and by b3sBegin for story fights, radialstory1) on a wide screen (Duo unfolded sideways, desktop), for the command menu
// (Moves, Combo, Items, Guard, Escape, as one column of pills: radialmenu2) and the Moves list. The Combo list of a fight without cfg.radial, a free Skill's list and the
// upright and short screens keep the storybook list (engine/b3-book.js b3RenderList), which hands over here.
// Layout, in design pixels of #b3-bar: two curved columns of pills directly LEFT of the acting member, bowed around them (the middle pill farthest out,
// as in Tom's screenshot). Inner column: the Main Vibe (its Basic, its Skills, the Rank locks). Outer column: the Minor Vibe(s); Pick-Me-Up sits at the
// foot of the outer column, or of the inner one when there is no Minor Vibe. Each column has a header (the Vibe's icon, name, Rank title, Rank stars).
// No floating turn title (radialfix1); the first menu's nameplate says whose turn it is. Under the acting member Tom's gold halo, on the floor (b3rDrawHalo).
// radialmenu2 (Tom 12-05 03:03): one tap on a pill uses the move; tap and hold (B3RAD_HOLD ms) opens the ability card directly left of that pill. The card stays
// open after the finger lifts (so its Overpep box can be tapped) until a move is used or the card is tapped. A move used with one tap aims at the monster tapped
// before it (B3.look) when it can reach it, else at the usual pick (b3AimDefault).
// radialmenu4 (Tom 12-05 12:56, his v3 mockup gen-15 and its cutouts): the tiles, Vibe headers, Back and Overpep chips and beaded brackets are Tom's v3 pieces
// (art/raw/ui-radial-v3/, baked to art/ui/radial3/ by tools/radial/bake_v3.py, drawn at B3R3.S of the mockup's pixel scale). Back and the Overpep switch sit under
// the outer column as in the mockup. The turn halo is Tom's own picture, drawn on the floor (turnhalo1). The flavor icons and the ability card are still the first set:
// art/ui/radial/ (cut from Tom's pictures in art/raw/ui-radial/ by tools/radial/cut_assets.py). Every rule and number comes from the deck
// (B3.deck, engine/b3-deck.js) and the preview (b3Preview); nothing here changes a rule.
// itemspanel1 (Tom 12-07): the Items list is no longer drawn here; engine/b3-items.js draws the Items panel (b3RenderRadial hands over).

const B3RAD={PW:201,PH:48,GAP:5,CG:44,R:470,HH:84,TT:0,CARD:212,peek:null,hold:null,swallow:false,ov:false};   // ov: the Overpep switch of the Moves list (radialmenu3)
const B3RAD_HOLD=420;   // how long a press must last to open the ability card instead of using the move   // pill width and height, gap between pills, gap between columns, the bow's radius, header and title heights, card width
const B3R_ART='art/ui/radial/';
const B3R_V='turnbar1';
const B3R3_ART='art/ui/radial3/';
// The v3 pieces, in design pixels: S is the scale of the mockup's pixels (a tile's canvas is 544 x 147 there). Boxes come from manifest.json.
const B3R3={stars:5,S:.39,tile:[544,147],tileVis:[11,9],head:[655,189],ctl:[424,118],back:[5,4,122,118],ovp:[115,4,420,118],long:[91,830],short:[62,310]};
// The well's colour per flavor (manifest palette: racket purple, razzle gold, the red of Clobber, the green of Support; Sizzle and Drench added in the same weight)
const B3R_FC={cmd:'#2E3358',off:'#A9A6A2'};   // the command well and the grey well (the flavor wells are B3R_FX, radialmenu7)
const B3R_LOCK='<svg viewBox="0 0 24 24"><rect x="5" y="10.5" width="14" height="10" rx="2" fill="#fff"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5" fill="none" stroke="#fff" stroke-width="2.4"/></svg>';
const b3r3Img=f=>B3R3_ART+f+'.webp?v='+B3R_V;
// The flavor icons from Tom's collection; a support move that heals shows the green cross instead of the heart
const B3R_FL={clobber:'fl-clobber',sizzle:'fl-sizzle',drench:'fl-drench',razzle:'fl-razzle',racket:'fl-racket',support:'fl-support'};
const B3R_TGT={foe:'One foe',ally:'One family member',family:'One family member',self:'Self',random_foes:'Random foes',all_foes:'All foes',ko_ally:'A knocked-out member',
  adjacent_allies:'The members beside',field:'The whole field',ally_pair:'Two family members',family_or_ko:'One family member',foe_row:'Enemy row',either:'Anyone',foe_front:'Front row',whole_family:'Whole family'};
const B3R_W={main:'Main Vibe',minor:'Minor Vibe',any:'Anytime',locked:'Unlocks at Rank {n}',trig:'Triggers',on:'on',over:'Overpep Upgrade',overOn:'Overpep is ON',ovt:'Overpep',ovtOn:'Overpep on: the next move you tap gets +{n} Pep of power',ovtOff:'Overpep off',
  tapUse:'Tap the move to use it',runBoss:'Not from a boss',runNo:'Not this fight',turn:"{n}'s Turn!",abil:'Abilities',composure:'−{n} Composure',rec:'{n}t Rec'};

const b3rSent=t=>{ t=String(t||''); t=t[0]?t[0].toUpperCase()+t.slice(1):t; return /[.!?]$/.test(t)?t:t+'.'; };
const b3rImg=f=>B3R_ART+f+'.webp?v='+B3R_V;
const b3rHeals=S=>!!(S&&S.effects&&S.effects.some(e=>e.op==='heal'||e.op==='revive'));
function b3rIcons(x) {
  const fl=x.S?x.S.flavor:[];
  return fl.map(f=>B3R_FL[f]==='fl-support'&&b3rHeals(x.S)?'fl-heal':B3R_FL[f]).filter(Boolean).slice(0,2);
}
// radialmenu7 (Tom 12-05 14:19, his ability effect icons: "separating out heals, buffs, and debuffs from the Support group"): a tile's well shows what the
// move does, with his icon and well colour (manifest suggested_block_color). The five damage flavors as before; a Support move is shown as a Heal (it heals or
// revives), a Debuff (it puts a debuff on a monster) or a Buff (anything else it does for the family). The rules still read one Support flavor.
const B3R_FX={clobber:'#B8322A',sizzle:'#D9772B',drench:'#2F7FC1',razzle:'#C9A23A',racket:'#8A4FC4',heal:'#5E9E3A',buffs:'#2A9D8F',debuffs:'#7B3F6E'};
function b3rSupportKind(S) {
  const E=(S&&S.effects)||[];
  if(E.some(e=>e.op==='heal'||e.op==='revive')) return 'heal';
  if(E.some(e=>e.op==='status'&&B3_STATUS[e.id]&&B3_STATUS[e.id].kind==='debuff'&&(e.on==='target'||e.on==='foes'||!e.on)&&/foe/.test(S.target||''))) return 'debuffs';
  return 'buffs';
}
function b3rFx(x) {
  const S=x.S; if(!S) return [];
  return (S.flavor||[]).map(f=>f==='support'?b3rSupportKind(S):f).filter(f=>B3R_FX[f]).filter((f,i,a)=>a.indexOf(f)===i).slice(0,2);
}
function b3rTileIcons(fx) { return fx.map(f=>'<img class="cr" src="'+b3r3Img('fx-'+f)+'" alt="">').join(''); }
// A v3 tile's painted layers (frame for its state, the icon well tinted per flavor, the bevel on top). The words sit over them.
function b3rTile(state,wells) {
  const w=wells.length===2?'<i class="w1 sa" style="--c:'+wells[0]+'"></i><i class="w2" style="--c:'+wells[1]+'"></i><i class="wd"></i>':'<i class="w1" style="--c:'+(wells[0]||B3R_FC.off)+'"></i>';
  return '<i class="gl"></i><i class="tf '+state+'"></i>'+w+'<i class="tb"></i>';   // gl: the kit's gold glow, shown on a tile that will be Overpepped (radialfix3)
}

// Wanted on this render? (b3RenderList asks before drawing its own list.)
function b3RadWant(g) {
  if(!g||g.mode!=='wide'||!B3SB.on||!B3.F||!B3.cfg||!B3.cfg.radial) return false;
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck'||!B3.actor||(B3.menu!=='moves'&&B3.menu!=='cmd'&&B3.menu!=='items'&&B3.menu!=='combo')) return false;
  if(b3Granted()===B3.actor) return false;   // a free Skill's list keeps the storybook list
  try { if(localStorage.getItem('aot-b3-radial')==='off') return false; } catch(e) {}
  return true;
}
function b3RadEl() {
  let el=$('b3-rad'); const bar=$('b3-bar'); if(!bar) return null;
  if(!el) { el=document.createElement('div'); el.id='b3-rad'; bar.appendChild(el); b3rWireHold(el); b3rPreload(); }
  return el;
}
function b3RadHide() { const el=$('b3-rad'); if(el&&el.innerHTML) { el.innerHTML=''; el.className=''; } B3RAD.shownFor=null; B3RAD.peek=null; B3RAD.halo=null; if(typeof b3itHide==='function'&&!(typeof b3itOn==='function'&&b3itOn())) b3itHide(); }
// turnhalo1 (Tom 12-05 14:06: "use this for the active characters turn instead of the halo you currently have. also all characters should overlay the hero
// - you incorrectly currently have it as a top layer"): Tom's gold halo (art/ui/radial3/turn-halo.webp, tools/radial/bake_v3.py) under the acting member's feet.
// It is drawn on the battle canvas right after the floor hazards and before any monster or member (b3Draw, engine/b3-play.js), so every character stands on it.
// Its place is worked out here in design px from the member's box and turned into canvas units through the two elements' screen boxes.
const B3R_HALO=new Image(); B3R_HALO.src='art/ui/radial3/turn-halo.webp?v=turnhalo1';
function b3rPlaceHalo(u,fa,g) {
  const cv=typeof fightCtx!=='undefined'&&fightCtx&&fightCtx.canvas,bar=$('b3-bar'); B3RAD.halo=null; if(!cv||!bar) return;
  const C=cv.getBoundingClientRect(),Bb=bar.getBoundingClientRect(); if(!C.width||!C.height) return;
  const z=g.z||1,w=fa.w*2.2,h=w*B3R_HALO_AR,sx=576/C.width,sy=324/C.height;
  B3RAD.halo={key:u.key,x:(Bb.left+(fa.cx-w/2)*z-C.left)*sx,y:(Bb.top+(fa.feet-h*.52)*z-C.top)*sy,w:w*z*sx,h:h*z*sy};
}
const B3R_HALO_AR=233/640;   // the baked picture's height over its width
// radialfix4 (Tom 12-05 16:06: "why is there a circle cut out of the glowing spot that Tom is standing on? it should be the original image i provided you and that's
// it"): the acting member's own ground shadow was drawn over the halo, darkening its middle. While the halo shows, that member draws no ground shadow.
function b3rHaloUnder(u) { const H=B3RAD.halo; return !!(H&&u&&B3.active&&battle.state==='command'&&B3.actor===u&&H.key===u.key); }
function b3rDrawHalo(t) {
  const H=B3RAD.halo; if(!H||!B3.active||battle.state!=='command'||!B3.actor||H.key!==B3.actor.key||!B3R_HALO.complete||!B3R_HALO.naturalWidth) return;
  const sm=gfx.imageSmoothingEnabled; gfx.save(); gfx.imageSmoothingEnabled=true; gfx.globalAlpha=.82+.18*Math.sin(t*3.4); gfx.drawImage(B3R_HALO,H.x,H.y,H.w,H.h); gfx.restore(); gfx.imageSmoothingEnabled=sm;
}
// Every graphic of the menu is asked for once, when the menu is first made, so no pill or card is drawn before its picture has arrived.
const B3R_FILES=['card-frame','card-well','card-divider','card-gold','card-over','card-bolt','fl-clobber','fl-sizzle','fl-drench','fl-razzle','fl-racket','fl-support','fl-heal'];
const B3R3_FILES=['tile-glow','plate','strip','header-turn','ic-back','ic-chevron','ic-abilities','ic-combo','ic-items','ic-guard','ic-escape','fx-clobber','fx-sizzle','fx-drench','fx-razzle','fx-racket','fx-heal','fx-buffs','fx-debuffs','tile-normal','tile-basic','tile-disabled','tile-top','well-slot','well-split-a','well-split-b','well-divider','header','star-on','star-off','chip-back','chip-overpep','bracket-long','bracket-short'];
function b3rPreload() { B3RAD.pre=B3R_FILES.map(f=>{ const im=new Image(); im.src=b3rImg(f); return im; }).concat(B3R3_FILES.map(f=>{ const im=new Image(); im.src=b3r3Img(f); return im; })); }
// Tap and hold: a press on a move pill that lasts B3RAD_HOLD ms (and does not slide away) opens its card; the click that follows that press is swallowed.
function b3rWireHold(el) {
  const stop=()=>{ const H=B3RAD.hold; if(H) clearTimeout(H.t); B3RAD.hold=null; };
  el.addEventListener('pointerdown',e=>{ B3RAD.swallow=false; stop(); const p=e.target.closest('.rp[data-i]'); if(!p) return; const i=Number(p.dataset.i);
    B3RAD.hold={i,x:e.clientX,y:e.clientY,t:setTimeout(()=>{ B3RAD.hold=null; B3RAD.swallow=true; b3RadPeek(i); },B3RAD_HOLD)}; });
  el.addEventListener('pointermove',e=>{ const H=B3RAD.hold; if(H&&Math.hypot(e.clientX-H.x,e.clientY-H.y)>12) stop(); });
  el.addEventListener('pointerup',stop); el.addEventListener('pointercancel',stop);
  el.addEventListener('contextmenu',e=>{ if(e.target.closest('.rp')) e.preventDefault(); });
}
// Open the card of move i (it is highlighted, so the aim ring shows where it would land).
function b3RadPeek(i) {
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck'||!B3.deck[i]) return;
  B3RAD.peek=i; if(B3.sel!==i) b3Select(i); else b3Render();
}
// One tap on a move pill: use it. Aimed at the monster tapped before, when the move can reach it.
function b3RadTap(i) {
  if(B3.menu==='combo') return b3dtTap(i);   // doubleteam1
  if(B3RAD.swallow) { B3RAD.swallow=false; return; }
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck'||!B3.deck[i]) return;
  const look=B3.look; B3RAD.peek=null;
  const aimLook=()=>{ if(!look) return; const os=B3.deck[i].opts||[]; let k=os.findIndex(o=>o.units[0]&&o.units[0].key===look); if(k<0) k=os.findIndex(o=>o.units.some(t=>t.key===look)); if(k>=0&&!os[k].no) B3.aimK=os[k].key; };
  if(B3.sel!==i) { b3Select(i); aimLook(); }
  // radialmenu3: with the Overpep switch on, a move that can be Overpepped is used Overpepped (the deck entry keeps its index)
  const e=B3.deck[i];
  if(B3RAD.ov&&e&&e.ov&&!e.ov.why&&!e.over) { B3.over=e.id; b3DeckRefresh(); b3AimDefault(b3Entry()); aimLook(); }
  b3Use();   // the switch turns itself off when the turn changes (b3RenderRadial, fresh)
}
// The Overpep switch (radialmenu3, Tom 12-05 03:21: "In the ability screen, we also need a way to toggle over Pep"): on, every move that can be Overpepped
// shows its Overpep cost and is used Overpepped by one tap; off, nothing is. It turns itself off after a move is used and when the turn changes.
function b3RadOvToggle() {
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck'||B3.menu!=='moves') return;
  B3RAD.ov=!B3RAD.ov; if(!B3RAD.ov&&B3.over) { B3.over=null; b3DeckRefresh(); }
  b3Sfx('select'); b3Render();
}
// Tapping the open card (not its Overpep box) closes it.
function b3RadCloseCard() { if(B3RAD.peek==null) return; B3RAD.peek=null; b3Sfx('move'); b3Render(); }

// The columns: [{side:'inner'|'outer', head:{vid,v,rank}|null, rows:[{i,x}|{lock:n}]}]
function b3rColumns(u) {
  const D=B3.deck,V1=u.vibe,minorV=[u.pocket,u.casual?u.pocket2:null].filter(v=>v&&B3_VIBES[v]);
  const inner={side:'inner',head:{vid:V1,v:b3VibeOf(V1),rank:blVibeRank(u,V1),word:B3R_W.main},rows:[]},outer={side:'outer',head:null,rows:[]};
  const basic=[],main=[],minor=[],any=[];
  D.forEach((x,i)=>{
    if(x.menu&&x.menu!=='moves') return;
    if(x.grp==='pocket') minor.push({i,x}); else if(x.grp==='basic') basic.push({i,x}); else if(x.grp==='any') any.push({i,x}); else main.push({i,x});
  });
  inner.rows=basic.concat(main,blLocked(u,V1).map(n=>({lock:n})));
  if(minor.length) {
    const mv=minorV.find(v=>minor.some(r=>B3_VIBES[v].skills.includes(r.x.S.id)||B3_VIBES[v].basic===r.x.S.id))||minorV[0];
    outer.head=mv?{vid:mv,v:b3VibeOf(mv),rank:blVibeRank(u,mv),word:B3R_W.minor}:null;
    outer.rows=minor.concat(any);
  } else inner.rows=inner.rows.concat(any);
  return outer.rows.length?[inner,outer]:[inner];
}

function b3rCost(x,have) {
  if(x.S&&x.S.slot==='basic') return {cls:'green',n:'+'+B3_RULES.pep.basic};
  if(!x.cost) return {cls:'gold',n:B3_FORECAST.free,word:''};
  return {cls:x.cost>have?'dark':'gold',n:String(x.cost)};
}

function b3rPill(r,have,af,pv,u) {
  if(r.lock) return '<div class="rp off lock one" aria-disabled="true">'+b3rTile('disabled',[B3R_FC.off])+'<span class="wl"><span class="ci">'+B3R_LOCK+'</span></span><span class="nm"><b>'+btEsc(bxW(B3R_W.locked,{n:r.lock}))+'</b></span></div>';
  const x=r.x,i=r.i,hi=i===B3.sel,why=x.can.ok?null:x.can.why,ic=b3rIcons(x),c=b3rCost(x,have);
  let peeve=false;
  if(hi&&af.length&&pv&&pv.P) { const T=pv.P.tgts; peeve=af.some(t=>T[t.key]&&T[t.key].peeve); }
  else if(x.S&&x.S.power) peeve=bxPeeve(x,false,u);
  const wk=peeve?'<i class="wk">'+btEsc(B3_FORECAST.weak)+' '+bcHeart+' '+B3_RULES.peeve+'x</i>':'';
  // radialmenu4: a move that can't be used now (not enough Pep or any other reason) is the grey tile of Tom's mockup; the Basic is the gold-glow tile with the green cost
  const off=!!why,basic=c.cls==='green';
  // radialmenu3: with the Overpep switch on, a move that can be Overpepped shows ✦ and its Overpep cost; one that cannot shows its plain cost, unchanged
  let ovc='',ovOk=false;
  // radialfix5 (Tom 12-05 16:42: "dont make the tile translucent if the ability is not overpepped, its enough to have the pepped abilities glowing"): only the glow marks them
  // turnbar1 (Tom 12-05 17:29: "remove the character prefacing the pep amount and put a soft glow around the pep amount (only for abilities whose pep is affected)")
  if(B3RAD.ov&&x.ov&&(!x.ov.why||x.over)) { c.n=String(x.ov.cost); ovc=' ovr'; ovOk=true; }
  const state=off&&!ovOk?'disabled':basic?'basic':'normal';
  const fx=b3rFx(x),wells=fx.map(f=>state==='disabled'?B3R_FC.off:B3R_FX[f]);
  return '<div class="rp '+state+(fx.length<2?' one':' two')+(wk?' wkon':'')+(hi?' hi':'')+(state==='disabled'?' off':'')+(x.over?' ovon':'')+ovc+'" data-i="'+i+'" role="button" aria-pressed="'+hi+'" aria-label="'+btEsc(x.name)+'">'
    +b3rTile(state,wells.length?wells:[B3R_FC.off])
    +'<span class="wl">'+b3rTileIcons(fx)+'</span>'
    +'<span class="nm"><b>'+btEsc(x.name)+'</b>'+wk+'</span>'
    +'<span class="cp"><b>'+btEsc(c.n)+'</b>'+(c.word===''?'':'<i>'+btEsc(B3_FORECAST.pepWord)+'</i>')+'</span></div>';
}

// radialmenu6 (Tom 12-05 14:10: "here are all the vibe icons for the abilities menu"): the badge shows his sticker emblem of the Vibe (cream and navy,
// art/ui/radial3/emblem/, data/vibe-emblems.js), else the painted Vibe icon the rest of the game uses.
function b3rEmblem(vid) { return typeof VIBE_EMBLEMS!=='undefined'&&VIBE_EMBLEMS.includes(vid)?b3r3Img('emblem/'+vid):blVibeArt(vid); }
// radialmenu4: the Vibe header is Tom's v3 plate (navy nameplate, peach trim, tilted badge, gold Rank strip). The game writes the Vibe's name, its icon on the
// badge, the Rank stars and the Rank title.
function b3rHead(h) {
  if(h&&h.turn) return b3rTurnHead(h.u);
  if(!h||!h.v) return '';
  // radialfix1 (Tom 12-05 14:45): "the rank ribbons show only 3 filled stars. They should show 5 slots, with the unearned ones as hollow outlines". The ribbon is
  // its own 3-slice piece under the plate, so it runs longer when a Rank title needs the room (it may pass the plate's right end).
  // radialfix3 (Tom 12-05 15:48: "the stars basically need to be filled out based on what rank the player has achieved for that vibe"): one filled star per Rank
  // (1 to 5, B3_RULES.rankVp), the Rank title from b3Subtitle (the title of the highest tier reached). Before, the stars stopped at the 3 titles.
  const art=b3rEmblem(h.vid),rk=Math.max(1,Math.min(B3R3.stars,h.rank||1)),sub=h.v.subtitles&&h.v.subtitles.length?b3Subtitle(h.v,rk):null;
  let st=''; for(let k=0;k<B3R3.stars;k++) st+='<img src="'+b3r3Img(k<rk?'star-on':'star-off')+'" alt="">';
  const nm=String(h.v.name||'');
  return '<div class="hd"><span class="hsx"><span class="st" title="Rank '+rk+'">'+st+'</span><i>'+btEsc(sub||h.word)+'</i></span><i class="hpl"></i>'
    +'<span class="va">'+(art?'<img src="'+art+'" alt="">':blStarArt)+'</span><b class="hn'+(nm.length>13?' long':'')+'">'+btEsc(nm)+'</b></div>';
}

// radialmenu5 (Tom 12-05 13:44, his first-menu mockup): the first menu's header is the same plate with no Rank strip, the member's portrait on the badge
// and "<name>'s Turn!" on the plate. It replaces the floating turn title on this menu.
function b3rTurnHead(u) {
  const img=btPortrait(u.id),t=bxW(B3R_W.turn,{n:u.name});
  return '<div class="hd turn"><i class="hpl"></i><span class="pf">'+(img?'<img src="'+img+'" alt="">':'<b>'+btEsc(u.name.charAt(0))+'</b>')+'</span><b class="hn'+(t.length>12?' long':'')+'">'+btEsc(t)+'</b></div>';
}

// The ability card of the focused move (Tom's card picture): icons, name, Vibe and kind, target, cost, the move's words, a Detonation it would set off, Overpep.
function b3rCard(x,u,have,cols) {
  const S=x.S,c=b3rCost(x,have),ic=b3rIcons(x),names={a:u.name,p:blPartner(u)};
  const vid=S.vibe&&B3_VIBES[S.vibe]?S.vibe:null,vname=vid?b3VibeOf(vid).name:(S.id==='pick_me_up'?B3R_W.any:'');
  const desc=bxW(S.desc||S.short||'',names);
  // a living monster holding the Prime this move's flavor detonates
  let trig='';
  for(const fl of S.flavor||[]) for(const D of B3_DETONATIONS) if(D.flavor===fl) {
    const f=B3.F.foes.find(t=>b3Alive(t)&&t.st&&t.st[D.prime]);
    if(f&&!trig) { const eff=(D.effects||[]).map(e=>e.op==='status'&&B3_STATUS[e.id]?B3_STATUS[e.id].name:'').filter(Boolean);
      if(D.pips) eff.push(bxW(B3R_W.composure,{n:D.pips}));
      trig='<div class="cg"><img class="bolt" src="'+b3rImg('card-bolt')+'" alt=""><p>'+btEsc(B3R_W.trig)+' <b>'+btEsc(D.name)+'</b> '+btEsc(B3R_W.on)+' <b>'+btEsc(f.name)+'</b>'+(eff.length?' ('+btEsc(eff.join(' & '))+')':'')+'</p></div>'; }
  }
  let ov='';
  if(x.ov) { const O=B3_RULES.overpep;
    ov='<button type="button" class="rov'+(x.over?' on':'')+(x.ov.why&&!x.over?' no':'')+'" data-over="1" aria-pressed="'+!!x.over+'"><span class="rovh"><b>✦ '+btEsc(B3R_W.over)+'</b><i>'+btEsc(x.ov.cost+' '+B3_FORECAST.pepWord+' · '+bxW(B3R_W.rec,{n:O.rec}))+'</i></span>'
      +'<span class="rovt">'+btEsc(x.over?B3R_W.overOn:(x.ov.why?b3rSent(x.ov.why):B3_FORECAST.ovHint))+'</span></button>'; }
  const why=x.can.ok?'':'<p class="cw">'+btEsc(b3rSent(x.can.why))+'</p>';
  return '<div class="rc">'
    +'<div class="ctop"><span class="cwl">'+ic.map(f=>'<img src="'+b3rImg(f)+'" alt="">').join('')+'</span>'
    +'<span class="cn"><b>'+btEsc(x.name)+'</b><i>'+btEsc([vname,bxKind(x).replace(/^.* (\w+)$/,'$1').replace(/^\w/,m=>m.toUpperCase())].filter(Boolean).join(' · '))+'</i><i>'+btEsc(B3R_TGT[S.target]||'')+'</i></span>'
    +'<span class="cb '+c.cls+'"><b>'+btEsc(c.n)+'</b>'+(c.word===''?'':'<i>'+btEsc(B3_FORECAST.pepWord)+'</i>')+'</span></div>'
    +'<img class="cdv" src="'+b3rImg('card-divider')+'" alt="">'
    +'<p class="cd">'+btEsc(desc)+'</p>'+why+trig+ov
    +(x.can.ok?'<p class="rtap">'+btEsc(B3R_W.tapUse)+'</p>':'')+'</div>';
}

// The command menu as one column of pills (radialmenu2, Tom 12-05 03:04: "the initial menu ... should be done in the same style as the ability's page"):
// the command's own icon in the well, its word, the reason under it when it cannot be used now, and a chevron in the cap.
// radialmenu5: the first menu's icons are Tom's (ui-icons-v2); Moves reads Abilities as in his mockup (this menu only)
const B3R_CMDIC={moves:'abilities',combo:'combo',items:'items',guard:'guard',run:'escape'};
function b3rCmdPill(k,i) {
  const W=B3_FORECAST,st=b3CmdState(k),hi=B3.cmdSel===i&&B3.keys,rc=b3pOn()?(b3Rec()||null):null,recK=rc?(String(rc.skill).indexOf('ruckus:')===0?'combo':'moves'):null;
  // radialfix4 (Tom: "the Escape submessage needs to be changed to something that will fit"): the radial menu's own short reasons for Escape
  const why=st.why===W.canRunBoss?B3R_W.runBoss:st.why===W.canRunNo?B3R_W.runNo:st.why;
  const sub=!st.ok?'<i class="why">'+btEsc(b3rSent(why))+'</i>':recK===k?'<i class="why rec">'+btEsc(W.recTag)+'</i>':'';
  return '<div class="rp one cmd k-'+k+' '+(st.ok?'normal':'disabled off')+(hi?' hi':'')+'" data-cmd="'+k+'" role="button"'+(st.ok?'':' aria-disabled="true"')+' aria-label="'+btEsc(k==='moves'?B3R_W.abil:W.cmd[k])+'">'
    +b3rTile(st.ok?'normal':'disabled',[st.ok?B3R_FC.cmd:B3R_FC.off])
    +'<span class="wl"><img class="cr ci" src="'+b3r3Img('ic-'+B3R_CMDIC[k])+'" alt=""></span><span class="nm"><b>'+btEsc(k==='moves'?B3R_W.abil:W.cmd[k])+'</b>'+sub+'</span><span class="cp"><img class="cr chev" src="'+b3r3Img('ic-chevron')+'" alt=""></span></div>';
}

function b3RenderRadial(g) {
  if(B3.menu==='combo') return b3RenderDT(g);   // doubleteam1: engine/b3-radial-dt.js
  if(B3.menu==='items') return b3RenderItems(g);   // itemspanel1: the Items panel (engine/b3-items.js)
  if(typeof b3itHide==='function') b3itHide();
  const el=b3RadEl(); if(!el) return;
  const u=B3.actor,fa=b3StoryFamBoxes(g)[u.key]; if(!fa) { b3RadHide(); return; }
  const cmd=B3.menu==='cmd',mkey=u.key+(cmd?':cmd':':moves'),fresh=B3RAD.shownFor!==mkey;
  if(fresh) { B3RAD.peek=null; B3RAD.ov=false; }
  const v=B3.view&&B3.view.u[u.key],have=v?v.pep:u.pep,pv=B3.pvNow,os=cmd?null:b3AimOpt(),af=os?os.units.filter(t=>t.side==='foe'):[];
  const cols=cmd?[{side:'inner',head:{turn:true,u},rows:B3_CMD.map((k,i)=>({cmd:k,ci:i}))}]:b3rColumns(u),P=B3RAD;
  const top=g.TB+P.TT+6,bottom=g.cards.y-8,cy=Math.max(top+P.HH+120,Math.min(bottom-120,fa.y+fa.h*.42));
  const xr0=fa.x-54;   // the inner column's right edge at the bow's middle (radialfix1: 24 px more room, for the bracket between the column and the member)
  b3rPlaceHalo(u,fa,g);   // turnhalo1: the turn halo is drawn on the floor by the canvas, under every character
  let h='';
  const lay=[];
  cols.forEach((C,ci)=>{
    const R=P.R+ci*(P.PW+P.CG),xr=xr0-ci*(P.PW+P.CG),n=C.rows.length;
    let pillsH=n*P.PH+(n-1)*P.GAP,gap=P.GAP; const room=bottom-top-P.HH;
    if(pillsH>room) { gap=Math.max(1,(room-n*P.PH)/Math.max(1,n-1)); pillsH=n*P.PH+(n-1)*gap; }
    let y0=cy-pillsH/2; y0=Math.max(top+P.HH,Math.min(bottom-pillsH,y0));
    const rows=C.rows.map((r,k)=>{ const py=y0+k*(P.PH+gap),dy=py+P.PH/2-cy,dx=R-Math.sqrt(Math.max(0,R*R-dy*dy));
      let right=xr+dx; if(ci===0&&py+P.PH>fa.y+8&&py<fa.feet) right=Math.min(right,fa.x-8);   // never onto the acting member
      return {r,x:right-P.PW,y:py}; });
    lay.push({C,rows,y0,pillsH,xr,R,cy});
  });
  // radialmenu4: Tom's beaded brackets, one left of each column and one right of the inner column (flipped), each scaled whole to the column's height
  lay.forEach((L,ci)=>{ h+=b3rBracket(L,false); if(ci===0) h+=b3rBracket(L,true,fa); });
  // headers and pills
  lay.forEach(L=>{ const f=L.rows[0];
    if(L.C.head) h+='<div class="hdw" style="left:'+((L.hx!=null?L.hx:f.x)-30)+'px;top:'+((L.hy!=null?L.hy:L.y0)-(L.C.head.turn?56:P.HH-6))+'px">'+b3rHead(L.C.head)+'</div>';   // the turn plate has no Rank strip, so it sits closer (radialmenu5)
    L.rows.forEach(o=>{ h+='<div class="rpw" style="left:'+o.x+'px;top:'+o.y+'px;width:'+P.PW+'px;height:'+P.PH+'px">'+(o.r.cmd?b3rCmdPill(o.r.cmd,o.r.ci):b3rPill(o.r,have,af,pv,u))+'</div>'; }); });
  // radialmenu4: Back and the Overpep switch are Tom's two navy chips under the outer column (b3rControls); the switch shows once Overpep is open for a move on the list
  if(!cmd) h+=b3rControls(lay,P,g,B3.deck.some(x=>(!x.menu||x.menu==='moves')&&x.ov));
  // the ability card: after a tap and hold (or while the keys move the highlight), directly left of that move's pill
  const sel=B3.deck[B3.sel],hiO=cmd?null:lay.flatMap(L=>L.rows).find(o=>!o.r.lock&&!o.r.lbl&&o.r.i===B3.sel),showCard=!cmd&&sel&&sel.S&&hiO&&(B3RAD.peek===B3.sel||B3.keys);
  if(showCard) h+='<div class="rcw" data-cy="'+(hiO.y+P.PH/2)+'" style="left:'+Math.max(6,hiO.x-P.CARD-12)+'px;top:'+top+'px;width:'+P.CARD+'px">'+b3rCard(sel,u,have,cols)+'</div>';
  B3RAD.shownFor=mkey;
  el.innerHTML=h; el.className='on'+(fresh?' in':'')+(cmd?' cmdm':'');
  // the card: centred on its pill, kept between the turn bar and the party cards
  const cw=el.querySelector('.rcw');
  if(cw) { const ch=cw.offsetHeight,want=Number(cw.dataset.cy)-ch/2; cw.style.top=Math.max(g.TB+4,Math.min(g.cards.y-8-ch,want))+'px'; }
}

// radialfix1 (Tom 12-05 14:45): "drop the title from the abilities screen, since the vibe headers already tell you whose turn it is": no floating turn title on
// either menu (the first menu's nameplate says whose turn it is).

// radialmenu4: a beaded bracket beside a column (Tom's v3 bracket bows away from the tiles; right=true is the flipped one between the inner column and the member).
// It is scaled whole (Tom's note: the beads distort when stretched), the short one for up to three tiles, the long one for more.
function b3rBracket(L,right,fa) {
  const S=B3R3.S,n=L.rows.length,k=(n<=3)?'short':'long',src=B3R3[k],hh=L.pillsH+10,ww=src[0]*hh/src[1];
  const xs=L.rows.map(o=>o.x),ends=Math.max(xs[0],xs[n-1]);
  let x;
  if(!right) x=Math.min(...xs)-ww*.55;   // the bulge sits a little left of the column's farthest-out tile; the tips reach the end tiles
  else {   // radialfix5 (Tom 12-05 16:40: "it doesnt match the other 2 radials ... replace it with one of those, invert it and shrink it"): the kit's short bracket,
    // flipped, at a third of the column's height (half the radialfix4 arc), centred on the column, just right of the farthest tile end
    const sh=hh*.33,sw=B3R3.short[0]*sh/B3R3.short[1];
    return '<img class="brk flip" src="'+b3r3Img('bracket-short')+'" alt="" style="left:'+(Math.max(...L.rows.map(o=>o.x))+B3RAD.PW+2)+'px;top:'+(L.y0-5+(hh-sh)/2)+'px;width:'+sw+'px;height:'+sh+'px">';
  }
  return '<img class="brk'+(right?' flip':'')+'" src="'+b3r3Img('bracket-'+k)+'" alt="" style="left:'+x+'px;top:'+(L.y0-5)+'px;width:'+ww+'px;height:'+hh+'px">';
}

// radialmenu4: Back and the Overpep switch, as in Tom's mockup: his two navy chips side by side under the outer column (right-aligned with its last tile),
// or left of the last tile when there is no room under it. The switch itself is drawn by the game.
function b3rControls(lay,P,g,ovOpen) {
  const S=B3R3.S,C=B3R3.ctl,cw=C[0]*S,ch=C[1]*S,L=lay[lay.length-1];
  const last=L.rows[L.rows.length-1];
  let x=last.x+P.PW-cw+4,y=last.y+P.PH+8;
  if(y+ch>g.cards.y-6) { x=Math.min(...L.rows.map(o=>o.x))-cw-10; y=last.y+(P.PH-ch)/2; }
  const bx=B3R3.back,ox=B3R3.ovp;
  const back='<button type="button" class="bk" data-back="1" aria-label="'+btEsc(B3_FORECAST.back)+'" style="left:'+bx[0]*S+'px;top:'+bx[1]*S+'px;width:'+(bx[2]-bx[0])*S+'px;height:'+(bx[3]-bx[1])*S+'px">'
    +'<img class="cr" src="'+b3r3Img('ic-back')+'" alt=""></button>';
  const ov=ovOpen?'<button type="button" class="ovt'+(B3RAD.ov?' on':'')+'" data-ovt="1" aria-pressed="'+B3RAD.ov+'" title="'+btEsc(B3RAD.ov?bxW(B3R_W.ovtOn,{n:B3_RULES.overpep.pep}):B3R_W.ovtOff)+'" style="left:'+ox[0]*S+'px;top:'+ox[1]*S+'px;width:'+(ox[2]-ox[0])*S+'px;height:'+(ox[3]-ox[1])*S+'px">'
    +'<b>'+btEsc(B3R_W.ovt)+'</b><span class="sw"><i></i></span></button>':'';
  return '<div class="ctl'+(ovOpen?'':' solo')+'" style="left:'+(ovOpen?x:x+(cw-(bx[2])*S))+'px;top:'+y+'px;width:'+cw+'px;height:'+ch+'px">'+back+ov+'</div>';
}
