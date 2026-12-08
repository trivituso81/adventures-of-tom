'use strict';
// engine/b3-command.js: the battle command menu (battlecmd1, Tom 2026-12-02; plan claude/battlecmd-plan.md).
// A family member's turn opens on five ribbons, "<Name>'s turn!" above them, where the move list stood: Moves, Combo, Items, Guard, Escape.
//   Moves  the move list as before (B3.menu 'moves').         Combo  Tag Team and Super Tag Team (B3.menu 'combo').
//   Items  the Family Bag's battle items (B3.menu 'items').    Guard  used at once: Guard Stance and 1 Pep, a Quick wait.
//   Escape the Run away? panel (B3.menu 'run'); greyed on a boss and in a story-scene fight.
// B3.ui stays 'deck' the whole time the player picks; B3.menu says which list shows. B3.deck holds every entry of every list (the combo, moves and
// items entries, each with `menu`), so the Combo bar's marks and the test hooks that highlight a move by index keep working: highlighting an entry
// opens its list (b3Select). A free Skill's turn has no menu (it opens on its Free list, as before).
// The rules side: a bag item and Guard are Skill rows made here on first use (B3_SKILLS['item:<id>'], B3_SKILLS.cmd_guard, `cmd` set, never in a kit),
// so b3Act, the preview and the beats treat them like any move. Targets item_hurt, item_pep and all_family are in b3Options (engine/b3-core.js).

const B3_CMD=['moves','combo','items','guard','run'];
const B3_ITEM_CATS=['heal','revive','boost','throw'];
const B3_ITEM_WAIT={quick:80,normal:100};   // the Basic's and a Skill's Base Recovery (B3_RULES.recovery)

// ---------- Bag items as moves ----------
// What a bag item (data/party.js `items`) does in the new battle, or null when it does nothing in a fight. The table in the plan says the same.
function b3ItemRow(id) {
  const it=typeof items!=='undefined'&&items[id]; if(!it||it.slot) return null;
  const W=B3_ITEM_WAIT,row={id:'item:'+id,item:id,cmd:'item',vibe:null,slot:'item',name:it.name,pep:0,flavor:[],power:0,hits:0,tags:[],composure:0,line:null,shape:'give',rec:W.quick};
  if(it.heal) Object.assign(row,{cat:'heal',target:'item_hurt',dogOk:!!it.dogOk,effects:[{op:'heal',flat:it.heal}],short:'Heals '+it.heal+' HP.',desc:'Heals one family member '+it.heal+' HP.'+(it.dogOk?' Nara eats it too.':'')});
  else if(it.healAll) Object.assign(row,{cat:'heal',target:'all_family',effects:[{op:'heal',flat:it.healAll}],rec:W.normal,short:'Heals everyone '+it.healAll+' HP.',desc:'Heals everyone standing '+it.healAll+' HP at once.'});
  else if(it.revive) Object.assign(row,{cat:'revive',target:'ko_ally',effects:[{op:'revive',hp:.5}],rec:W.normal,short:'Wakes someone up at half HP.',desc:'Gets a knocked-out family member back on their feet with half their HP.'});
  else if(it.vp) Object.assign(row,{cat:'boost',target:'item_pep',effects:[{op:'pep',n:it.vp}],short:'+'+it.vp+' Pep right away.',desc:'Gives one family member '+it.vp+' Pep right away.'});
  else if(it.pep) Object.assign(row,{cat:'boost',target:'all_family',effects:[{op:'status',id:'gold_star',to:'allies'}],rec:W.normal,short:'Everyone gets a Gold Star.',desc:'Everyone standing gets a Gold Star for 2 turns: hits, heals and shields are 35% stronger and the hits cannot miss.'});
  else if(it.dmg) Object.assign(row,{cat:'throw',target:'foe',shape:'throw',effects:[{op:'itemHit',n:it.dmg}],short:it.dmg+' damage to one monster.',desc:'Throw it at one monster for '+it.dmg+' damage.'});
  else if(it.confuse) Object.assign(row,{cat:'throw',target:'foe',shape:'throw',effects:[{op:'status',id:'blind'}],short:'Its next attack misses.',desc:'One monster is Blind: its next attack on one target misses.'});
  else if(it.atkDown) Object.assign(row,{cat:'throw',target:'foe',shape:'throw',effects:[{op:'status',id:'overloaded'}],short:'It deals 25% less damage.',desc:'One monster gets Sensory Overload: it deals 25% less damage for 2 turns.'});
  else return null;
  return row;
}
function b3ItemSkill(id) { const k='item:'+id; if(!B3_SKILLS[k]) { const r=b3ItemRow(id); if(!r) return null; B3_SKILLS[k]=r; } return B3_SKILLS[k]; }
function b3GuardSkill() {
  if(!B3_SKILLS.cmd_guard) B3_SKILLS.cmd_guard={id:'cmd_guard',cmd:'guard',vibe:null,slot:'cmd',name:B3_FORECAST.guardName,pep:0,flavor:[],power:0,hits:0,tags:[],composure:0,line:null,
    target:'self',shape:'cast',rec:B3_ITEM_WAIT.quick,effects:[{op:'status',id:'guard_stance',to:'self'},{op:'pep',n:1,to:'self'}],
    short:'Takes 25% less damage until the end of the next turn, and +1 Pep.',desc:'Guard Stance: takes 25% less damage until the end of the next turn. +1 Pep.'};
  return B3_SKILLS.cmd_guard;
}

// ---------- The bag ----------
// A story fight uses the real Family Bag (data/party.js `bag`, saved with the game); a Battle Lab fight brings its own copy (cfg.bag, b3LabBag).
const b3Bag=()=>(B3.cfg&&B3.cfg.bag)||(typeof bag!=='undefined'?bag:[]);
const b3BagCount=id=>b3Bag().filter(x=>x===id).length;
function b3BagIds() {
  const ids=[...new Set(b3Bag())].filter(id=>b3ItemRow(id));
  return ids.sort((a,b)=>B3_ITEM_CATS.indexOf(b3ItemRow(a).cat)-B3_ITEM_CATS.indexOf(b3ItemRow(b).cat)||items[a].name.localeCompare(items[b].name));
}
function b3BagTake(id) { const L=b3Bag(),i=L.indexOf(id); if(i>=0) L.splice(i,1); }
// A Battle Lab fight's own bag: some of every kind of battle item, so the Items list can be tried there.
function b3LabBag() {
  return ['juice','juice','juice','bandage','bandage','jerky','picnic','e_tea','whistle','whistle','lemonade','lemonade','cocoa','goldstar','balloon','balloon','popper','cushion','kazoo'].filter(id=>items[id]);
}
// The deck entries of the Items list.
function b3ItemEntries(F,u) {
  const out=[],W=B3_FORECAST;
  for(const id of b3BagIds()) {
    const S=b3ItemSkill(id),opts=b3Options(F,u,S);
    let can={ok:true,why:''};
    if(S.target==='all_family'&&S.cat==='heal'&&!opts.some(o=>o.units.some(m=>m.hp<m.maxHp))) can={ok:false,why:W.itAllFull};
    else if(!opts.some(o=>!o.no)) can={ok:false,why:S.cat==='heal'?W.itAllFull:S.cat==='revive'?W.itNoKo:S.cat==='boost'?W.itAllPep:W.noTarget};
    out.push({id:S.id,S,item:id,n:b3BagCount(id),name:S.name,grp:'item',cat:S.cat,menu:'items',can,cost:0,opts,rec:false});
  }
  return out;
}

// ---------- Escape ----------
// Allowed in a Battle Lab fight and a map monster's fight. Not on a boss, not in a fight a story scene started, not in a scripted or repick fight.
function b3CanRun() {
  const F=B3.F,W=B3_FORECAST; if(!F) return {ok:false,why:''};
  if(F.foes.some(f=>f.D&&f.D.role==='boss')) return {ok:false,why:W.canRunBoss};
  if(B3.cfg.canRun===false||B3.cfg.setup||F.repick) return {ok:false,why:W.canRunNo};
  return {ok:true,why:''};
}
function b3RunAway() {
  if(!B3.active||battle.state!=='command'||B3.ui!=='deck'||!b3CanRun().ok) return false;
  b3Sfx('select'); B3.F.over='flee'; B3.F.endWord='GOT AWAY!'; B3.ui='busy'; battle.state='busy'; B3.menu='cmd'; B3.actor=null; B3.look=null; B3.sheet=null;
  b3Render(); if(typeof coRibbon==='function') coRibbon(B3_FORECAST.gotAway,'herald');
  setTimeout(()=>{ if(B3.active&&B3.F&&B3.F.over==='flee') b3End('flee'); },1100);
  return true;
}

// ---------- The ribbons ----------
// Each ribbon's state: {ok, why}. Combo is greyed until the gauge reaches the cheaper Combo; Items until the bag holds a battle item.
function b3CmdState(k) {
  const W=B3_FORECAST,F=B3.F;
  if(k==='combo') { const c=b3RuckusCost('double'); return F.ruckus<c?{ok:false,why:bxW(W.cmdNoCombo,{n:c})}:b3GaugeBlockedByMonster(F,B3.actor)?{ok:false,why:W.cmdNoPartner}:{ok:true,why:''}; }   // combogauge1: the gauge shows CHARGED; this says why
  if(k==='items') return b3BagIds().length?{ok:true,why:''}:{ok:false,why:W.bagEmpty};
  if(k==='run') return b3CanRun();
  return {ok:true,why:''};
}
const b3MenuOpen=()=>B3.active&&battle.state==='command'&&B3.ui==='deck'&&!!B3.actor;
function b3CmdPick(k) {
  if(!b3MenuOpen()||B3.menu!=='cmd') return;
  if(k==='combo'&&typeof b3dtOpen==='function'&&b3dtOpen()) return;   // doubleteam1: the radial menu's Double Team screen opens whatever the gauge says (a tile that cannot be used is inspected)
  const st=b3CmdState(k); if(!st.ok) { b3Nope(st.why); return; }
  B3.cmdSel=B3_CMD.indexOf(k);
  if(k==='guard') { const S=b3GuardSkill(); B3.say=B3.actor.name+' guards.'; b3Sfx('select'); b3Commit(S.id,B3.actor.key); return; }
  B3.menu=k; B3.sel=-1; B3.over=null; B3.look=null; B3.note=''; B3.aimK=null; B3.runSel=1; BL.shown=false; b3Sfx('select');
  if(k==='items'&&typeof b3itStart==='function') b3itStart();   // itemspanel1: the Items panel opens on the first tab, focused on the last item used
  b3Render();
}
// Back to the ribbons (Back tag, Esc, B). A free Skill's list has no way back.
function b3CmdBack() {
  if(!b3MenuOpen()||B3.menu==='cmd'||b3Granted()===B3.actor) return false;
  if(B3.menu==='items'&&typeof b3itBack==='function'&&b3itBack()) return true;   // itemspanel1: Back from picking a target returns to the panel
  B3.menu='cmd'; B3.sel=-1; B3.over=null; B3.aimK=null; B3.look=null; B3.note=''; BL.shown=false; b3Sfx('move'); b3Render(); return true;
}
// The deck indexes the list on screen shows, in order.
const b3MenuIdx=()=>{ const r=B3.menu==='items'&&typeof b3itIdx==='function'&&b3itOn()?b3itIdx():null;   // itemspanel1: the Items panel's own order (the tab's rows, usable first)
  return r||B3.deck.map((e,i)=>e.menu===B3.menu?i:-1).filter(i=>i>=0); };

const B3_CMD_ICON={
  moves:'<svg viewBox="0 0 24 24"><path d="M12 2.5l2.8 6.1 6.6.6-5 4.5 1.5 6.6L12 16.9l-5.9 3.4 1.5-6.6-5-4.5 6.6-.6z" fill="#ffd45e" stroke="#5a3510" stroke-width="1.5" stroke-linejoin="round"/></svg>',
  combo:'<svg viewBox="0 0 24 24"><path d="M12 20.5C5 15.4 2.5 12 2.5 8.6 2.5 6 4.5 4 7 4c2 0 3.6 1.2 5 3 1.4-1.8 3-3 5-3 2.5 0 4.5 2 4.5 4.6 0 3.4-2.5 6.8-9.5 11.9z" fill="#e8584e" stroke="#5a1d14" stroke-width="1.5"/><path d="M13 6.5l-3 5h3l-2 5" fill="none" stroke="#ffe7a0" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/></svg>',
  items:'<svg viewBox="0 0 24 24"><path d="M5 9.5h14l-1.3 10.5H6.3z" fill="#c98a45" stroke="#4a2a0e" stroke-width="1.5" stroke-linejoin="round"/><path d="M8.5 9.5V7.5a3.5 3.5 0 017 0v2" fill="none" stroke="#4a2a0e" stroke-width="1.6"/><rect x="9.5" y="12.5" width="5" height="3.2" rx="1" fill="#ffd45e" stroke="#4a2a0e" stroke-width="1.1"/></svg>',
  guard:'<svg viewBox="0 0 24 24"><path d="M12 2.5l8 3v6.2c0 5-3.6 8.4-8 9.8-4.4-1.4-8-4.8-8-9.8V5.5z" fill="#7fb0d8" stroke="#1f3b55" stroke-width="1.5" stroke-linejoin="round"/><path d="M12 5.5v13" stroke="#e8f3ff" stroke-width="1.5"/></svg>',
  run:'<svg viewBox="0 0 24 24"><path d="M3.5 16.5c3-.2 5.2-1.4 6.6-3.6l2.4 1.4c1.4.8 3 1 4.6.6l3.4-.8.6 2.4c.2.8-.3 1.6-1.1 1.8l-9.6 2.2c-2.4.5-4.8-.3-6.6-2z" fill="#f3e2c0" stroke="#4a2a0e" stroke-width="1.4" stroke-linejoin="round"/><path d="M14 9.5l6-4M13 7l5-4.5M11.5 11l6-2" stroke="#e8a63a" stroke-width="1.6" stroke-linecap="round"/></svg>'
};
// The command frame inside #b3-list (wide screens beside the acting member; short and upright screens where the list docks).
function b3CmdHtml(u,wide) {
  const W=B3_FORECAST,rc=b3pOn()?(b3Rec()||null):null,recK=rc?(String(rc.skill).indexOf('ruckus:')===0?'combo':'moves'):null;
  const ttl=wide?bxW(W.turnOf,{n:u.name}):u.name,arc=[0,14,20,14,0],tilt=[4,1.5,0,-1.5,-4];
  const rows=B3_CMD.map((k,i)=>{ const st=b3CmdState(k),hi=B3.cmdSel===i&&B3.keys;
    return '<button type="button" class="cmr k-'+k+(st.ok?'':' off')+(hi?' hi':'')+(recK===k?' rec':'')+'" data-cmd="'+k+'"'+(st.ok?'':' aria-disabled="true"')+' style="--ax:'+(wide?arc[i]:0)+'px;--tilt:'+(wide?tilt[i]:0)+'deg">'
      +'<i class="fr f-cribbon"></i><span class="ci">'+B3_CMD_ICON[k]+'</span><b>'+btEsc(W.cmd[k])+'</b>'+(st.ok?'':'<span class="why">'+btEsc(st.why)+'</span>')+(recK===k?'<span class="tag rec">'+W.recTag+'</span>':'')+'</button>'; }).join('');
  return '<div class="ttl" data-t="'+btEsc(ttl)+'">'+btEsc(ttl)+'</div><div class="cmdv" role="menu">'+rows+'</div>';
}

// ---------- Run away? ----------
function b3RenderRun() {
  const el=$('b3-run'),g=B3SB.g; if(!el) return;
  if(!b3MenuOpen()||B3.menu!=='run'||!g) { el.className='pn'; el.innerHTML=''; el.style.cssText=''; return; }
  const W=B3_FORECAST,k=B3.keys?B3.runSel:-1;
  el.className='pn on'; el.innerHTML=blFR('f-panel')+'<span class="rmed">'+B3_CMD_ICON.run+'</span><h3>'+btEsc(W.runTitle)+'</h3><p>'+btEsc(W.runLine)+'</p>'
    +'<div class="rbt"><button type="button" class="keep'+(k===0?' hi':'')+'" data-run="keep">'+btEsc(W.runKeep)+'</button><button type="button" class="go'+(k===1?' hi':'')+'" data-run="go">'+B3_CMD_ICON.run+'<span>'+btEsc(W.runGo)+'</span></button></div>';
  const w=Math.min(420,g.W-2*(g.pad||8)-24); el.style.width=w+'px'; el.style.left=(g.W/2-w/2)+'px'; el.style.top='0px'; el.style.top=Math.max(g.y0||0,(g.H-el.offsetHeight)/2-20)+'px';
}

// ---------- Keys ----------
// Up and down move along the ribbons (or the list), Enter opens or uses; on Run away? left and right pick, Enter confirms.
function b3CmdDir(d) {
  if(B3.menu==='run') { B3.runSel=B3.runSel===1?0:1; b3Sfx('move'); b3Render(); return true; }
  if(B3.menu!=='cmd') return false;
  if(d==='up'||d==='down') { const n=B3_CMD.length; B3.cmdSel=B3.cmdSel<0?(d==='up'?n-1:0):(B3.cmdSel+(d==='up'?n-1:1))%n; b3Sfx('move'); b3Render(); }
  return true;
}
function b3CmdA() {
  if(B3.menu==='run') { if(B3.runSel===1) b3RunAway(); else b3CmdBack(); return true; }
  if(B3.menu!=='cmd') return false;
  if(B3.cmdSel<0) { B3.cmdSel=0; b3Sfx('move'); b3Render(); } else b3CmdPick(B3_CMD[B3.cmdSel]);
  return true;
}

// ---------- Where the ribbons stand ----------
// Wide screens: in the list's place, right edge where the list's right edge is (beside the acting member), centred on their shoulders.
// Short and upright screens: where the list docks (CSS). Called by b3RenderList (engine/b3-book.js) in place of the move list.
function b3PlaceCmd(el,g,wide,up) {
  const u=B3.actor,r=wide?g.bar:null,fresh=!BL.shown||BL.actor!==u.key,enter=fresh&&B3.enterList; if(enter) B3.enterList=false;
  el.innerHTML=b3CmdHtml(u,wide); el.className='cmdm'+(enter?' enter':''); el.dataset.actor=u.key;
  el.style.display='flex'; el.style.transition='none'; el.style.visibility='hidden';
  if(wide) {
    const w=Math.min(r.w,290); Object.assign(el.style,{width:w+'px',left:(r.x+r.w-w)+'px',maxHeight:(r.bottom-r.top)+'px',height:'auto',top:r.top+'px'});
    const h=el.offsetHeight,y=g.act?g.act.y-h*.42:r.top; el.style.top=Math.round(Math.max(r.top,Math.min(r.bottom-h,y)))+'px';
  } else el.style.left=el.style.top=el.style.width=el.style.maxHeight=el.style.height='';
  el.style.visibility='';
  BL.actor=u.key; BL.x=wide?r.x:null; BL.rib=null; BL.shown=true;
  el.classList.add('show'); el.style.animation=fresh?'':'none';
}
// A bag item's picture: the painted one (data/item-art.js) or its emoji.
function b3ItemPicHtml(id) {
  const has=typeof ITEM_ART!=='undefined'&&ITEM_ART.includes(id);
  return has?'<img alt="" src="art/items/'+id+'.webp?v='+ITEM_ART_V+'">':'<b class="ie">'+btEsc((items[id]&&items[id].icon)||'')+'</b>';
}
