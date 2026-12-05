'use strict';
// engine/m2-pins.js: the Pins page of the menu book (Stage D, build v12pins; spec v12.1 sections 1.4, 2.7 and 3; plan claude/battle-spec-v12.1.md).
// Built on the page system of engine/m2-core.js, the way the Gear page is (engine/m2-vibes.js). It draws and calls; the rules are engine/b3-pins.js
// (b3PinSet, b3PinWins, b3PinWearer) and the data is data/b3-pins.js. It holds no rule of its own.
// The page: the Family Scrapbook. One row per person with a kit shows their Pin slot (tap a person, then give or take off a Pin); one row per Pin, in the
// spec's table order (01 to 20), shows its picture, its passive in the spec's words, the wins counted so far (x of 4), who wears it, and where it is found.
// Before chapter 7 (b3sPinsOpen) the slots are shut and no win counts: the page says so and offers no Give button.
// The picture of a Pin is engine/b3-pictures.js B3_PIN_PIC (b3pPin); with no picture entry the item's own emoji shows, so a Pin never has an empty frame.
Object.assign(M2_ICON,{pins:'<path d="M9 3h6l-1.2 6.2L17 12v2H7v-2l3.2-2.8z"/><path d="M12 14v7"/>'});

const m2PinsOpen=()=>typeof b3sPinsOpen==='function'&&b3sPinsOpen();
// The people whose Pin slot the page shows: the party and the bench, those with a kit (Nara and the late joiners are in when they have a loadout).
const m2PinPeople=()=>m2People().filter(m=>b3HasKit(m.id)&&b3MemberLoadout(m));
function m2PinWho() {
  const all=m2PinPeople(); if(!all.length) return null;
  let m=all.find(x=>x.id===M2.pinWho); if(!m) { m=party.find(x=>all.includes(x))||all[0]; M2.pinWho=m.id; }
  return m;
}
function m2PinPic(id,cls,grey) {
  const p=typeof b3pPin==='function'?b3pPin(id,56,'',grey):'';
  return '<span class="m2-ip m2-pinpic '+(cls||'')+(grey?' dim':'')+'" aria-hidden="true">'+(p||'<em>'+m2Esc(items[id]&&items[id].icon||'')+'</em>')+'</span>';
}
const m2PinWhere=P=>(P.ch==='bonus'?'Nine Scoops':'Chapter '+P.ch)+', '+P.found;
const m2PinName=id=>(ALL_MEMBERS().find(m=>m.id===id)||{}).name||id;
function m2PinWins(n) {
  let s=''; for(let i=0;i<B3_PIN_WINS;i++) s+='<i class="'+(i<n?'on':'')+'"></i>';
  return '<span class="m2-pinwins" role="img" aria-label="'+n+' of '+B3_PIN_WINS+' wins">'+s+'</span>';
}

// One person's slot: the Pin in it (or Empty), as a card the person's name sits on. Tapping it picks the person the Give and Take off buttons are for.
function m2PinSlot(m,open,sel) {
  const L=b3MemberLoadout(m),id=open&&L&&L.pin,P=id&&B3_PINS[id];
  const sub=!open?'The Pin slot opens in Chapter 7.':P?m2Esc(P.text):'Empty. Give a Pin from the Scrapbook.';
  return '<button type="button" class="m2-gs'+(sel?' sel':'')+(P?'':' empty')+'" data-m2="pinwho" data-a="'+m.id+'" data-k="pw-'+m.id+'" aria-pressed="'+sel+'">'+(P?m2PinPic(id):'<span class="m2-ip none"></span>')+
    '<span class="m2-gt"><small>'+m2Esc(m.name)+'</small><b>'+(P?m2Esc(P.name):'No Pin')+'</b><span>'+sub+'</span></span></button>';
}
// One Pin of the Scrapbook, with the button that gives it to the picked person (or takes it off them).
function m2PinRow(id,who,book,S,open) {
  const P=B3_PINS[id],drawn=S.pins.includes(id),owned=drawn||b6Owned(id),w=b3PinWins(S,id),wearer=b3PinWearer(book,id);
  let st,btn='';
  if(drawn) {
    st=wearer?'In the Scrapbook. Worn by '+m2Esc(m2PinName(wearer))+'.':'In the Scrapbook. Nobody wears it.';
    if(open&&who) btn=wearer===who.id?'<button type="button" class="m2-btn" data-m2="pintake" data-a="'+id+'" data-k="pt-'+id+'" aria-label="Take the '+m2Esc(P.name)+' Pin off '+m2Esc(who.name)+'">Take off</button>'
      :'<button type="button" class="m2-btn on" data-m2="pingive" data-a="'+id+'" data-k="pg-'+id+'" aria-label="Give the '+m2Esc(P.name)+' Pin to '+m2Esc(who.name)+'">Give to '+m2Esc(who.name)+'</button>';
  } else if(owned) st=open?'Wear it in fights: '+w+' of '+B3_PIN_WINS+' wins.':'Wins start counting in Chapter 7.';
  else st='Not found yet. '+m2PinWhere(P)+'.';
  return '<div class="m2-pinrow'+(drawn?' drawn':'')+(owned?'':' lost')+'" data-pin="'+id+'">'+m2PinPic(id,'',!owned)+
    '<span class="m2-gt"><b>'+m2Esc(P.name)+'</b><span class="m2-pintxt">'+m2Esc(P.text)+'</span><small class="m2-pinst">'+(drawn?'':(owned&&open?m2PinWins(w):''))+'<em>'+st+'</em></small></span>'+btn+'</div>';
}
function m2PinsBody(d) {
  const S=B3S.scrap,open=m2PinsOpen(),people=m2PinPeople(),who=m2PinWho(),{book}=b3sPinBook();
  const head='<div class="m2-gh"><h2>Family Scrapbook</h2><span class="m2-chip good" role="img" aria-label="'+S.pins.length+' of '+B3_PIN_ORDER.length+' Pins in the Scrapbook">'+S.pins.length+' of '+B3_PIN_ORDER.length+' Pins</span></div>';
  const note='<p class="m2-note">'+(open?'Win '+B3_PIN_WINS+' fights with a signature item on and its Pin goes in the Scrapbook for good. A Pin gives its passive and nothing else, and one person wears it at a time.'
    :'Pins start working in Chapter 7. Until then a signature item is only gear.')+'</p>';
  const slots='<div class="m2-lab">Pin slots</div>'+people.map(m=>m2PinSlot(m,open,!!who&&m.id===who.id)).join('');
  const pins='<div class="m2-lab">The Pins</div>'+B3_PIN_ORDER.map(id=>m2PinRow(id,who,book,S,open)).join('');
  if(d.wide) return {l:head+note+'<div class="m2-scroll">'+slots+'</div>',r:'<div class="m2-gh"><h2>The Pins</h2></div><div class="m2-scroll">'+B3_PIN_ORDER.map(id=>m2PinRow(id,who,book,S,open)).join('')+'</div>',cls:'m2-pins'};
  return {l:head+'<div class="m2-scroll">'+note+slots+pins+'</div>',r:'',single:true,cls:'m2-pins'};
}
function m2PinsAct(act,a,el) {
  if(act==='pinwho') { if(a!==M2.pinWho) { M2.pinWho=a; sfx.tab(); } M2.focusNext=M2.keys?'pw-'+a:null; m2Render(); return; }
  if(act!=='pingive'&&act!=='pintake') return;
  const who=m2PinWho(),S=B3S.scrap; if(!who||!m2PinsOpen()) return;
  m2PinPeople(); const {book}=b3sPinBook();
  const give=act==='pingive',P=B3_PINS[a]; if(!P) return;
  const was=give?b3PinWearer(book,a):null;
  if(give?!b3PinSet(book,S,who.id,a):!b3PinSet(book,S,who.id,null)) { sfx.nope&&sfx.nope(); return; }
  M2.dirty=true; sfx.equip();
  showToast(give?(was&&was!==who.id?m2PinName(was)+' hands the '+P.name+' to '+who.name+'.':who.name+' puts on the '+P.name+' Pin.'):who.name+' takes off the '+P.name+' Pin.',2.4);
  M2.focusNext=M2.keys?(give?'pt-':'pg-')+a:null; m2Render();
}
