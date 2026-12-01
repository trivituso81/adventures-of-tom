// ---------------------------------------------------------------- b3storyt: the combat callouts (Tom 11-30 16:08)
// Everything a hit, a status or a stage event SAYS is drawn here, in one layer (#co) above every plate and monster.
// Four looks: A the number on the torso, B the angled stamp over the head, C the slim status pill over the head, D the ribbon under the turn bar.
// Meter news never floats over a monster: Combo news sparks on the Combo bar, Pep on the party card, Composure on the boss's pips.
// Times (ms after a hit lands): number and ribbon 0, stamp 160, first pill 320. A move's gag word comes 250 before the number.
const CO={t:[],tilt:0};
const CO_T={gag:250,stamp:160,pill:320,pillGap:620,aoe:60,numMs:1150,stampMs:1250,pillMs:1150,ribMs:1500};
const coSp=()=>S.speed===2?.6:1;
function coAt(ms,fn){CO.t.push(setTimeout(fn,Math.max(0,ms)*coSp()));}
function coClear(){CO.t.forEach(clearTimeout);CO.t=[];const c=$('co');if(c)c.innerHTML='';}
function coNode(cls,html,x,y,ms){const e=document.createElement('div');e.className='co '+cls;e.innerHTML=html;e.style.left=x+'px';e.style.top=y+'px';$('co').appendChild(e);
  if(ms)setTimeout(()=>{e.classList.add('out');setTimeout(()=>e.remove(),260);},ms*coSp());return e;}
// where a unit stands, in the app's own px: key is a monster's letter or a family id
function coUnit(key){const g=S.g||geo(),f=foePos(g)[key]||famPos(g)[key];if(!f)return null;const foe=!!foePos(g)[key];
  return {cx:f.x+f.w/2,top:f.y,mid:f.y+f.h*(foe?.5:.46),w:f.w,h:f.h,foe,g};}
// keep a callout of half-width hw on the stage: not off the left edge, not over the open list
function coClampX(x,hw,g){const bar=$('bar'),open=bar&&bar.classList.contains('show')&&S.phase==='turn';
  const R=open?bar.offsetLeft-62:g.W-8;return Math.max(g.x0+6+hw,Math.min(R-hw,x));}
const CO_FL={clobber:'#c0562a',sizzle:'#f07a1c',drench:'#2f8fd6',razzle:'#e2a81c',racket:'#9a3fa6',support:'#1f9a5c'};
// A. the number on the torso. o: {fl, crit, peeve, heal, sub:'RESIST'|'SHIELD TOOK 12', miss:'MISS'|'DODGE'}
function coNum(key,n,o){o=o||{};const u=coUnit(key);if(!u)return;
  if(o.miss){const x=coClampX(u.cx,34,u.g);coNode('miss',`<b>${esc(o.miss)}</b><i></i>`,x,u.mid,CO_T.numMs);return;}
  const big=o.crit||o.peeve,c=CO_FL[o.heal?'support':o.fl||'clobber'];
  const h=(big?`<span class="sun">${CO_SUN}</span>`:'')+`<b style="--c:${c}">${o.heal?'+':''}${n}${o.crit?'!':''}</b>`+(o.peeve?`<span class="ph">${HEART}</span>`:'')+(o.sub?`<em>${esc(o.sub)}</em>`:'');
  coNode('num'+(big?' big':'')+(u.foe&&u.w<120?' sm':''),h,coClampX(u.cx,big?40:26,u.g),u.mid,CO_T.numMs);}   /* sm: a smaller number on a small monster, so it does not hide it */
const CO_SUN='<svg viewBox="-50 -50 100 100" aria-hidden="true"><path d="'+(()=>{let d='';for(let i=0;i<24;i++){const a=i*Math.PI/12,r=i%2?30:48;d+=(i?'L':'M')+(Math.cos(a)*r).toFixed(1)+' '+(Math.sin(a)*r).toFixed(1);}return d+'Z';})()+'" fill="#ffe7a0" stroke="#3b220f" stroke-width="2.4" stroke-linejoin="round"/></svg>';
// the crown: two slots over a unit's head. Slot 1 is nearest the head.
function coCrownY(u,slot){return Math.max(u.g.y0+u.g.TB+26,u.top-12-slot*25);}
// B. the angled stamp. tone: gold (disruption) or slate (guts, block, intercept)
function coStamp(key,text,tone,slot){const u=coUnit(key);if(!u)return;CO.tilt=(CO.tilt+1)%5;const r=[-4,3,-2,4,-3][CO.tilt];
  const e=coNode('stamp '+(tone||'gold'),`<b>${esc(text)}</b>`,0,coCrownY(u,slot||0),CO_T.stampMs);e.style.setProperty('--r',r+'deg');e.style.left=coClampX(u.cx,e.offsetWidth/2,u.g)+'px';}
// a move's gag word: a cream speech burst with a small tail, before the number
function coGag(key,text){const u=coUnit(key);if(!u)return;const e=coNode('gag',`<b>${esc(text)}</b><i></i>`,0,coCrownY(u,0)-4,400);e.style.left=coClampX(u.cx,e.offsetWidth/2,u.g)+'px';}
// C. the slim status pill. kind: prime (with fl), debuff, buff, info
function coPill(key,text,kind,fl,slot){const u=coUnit(key);if(!u)return;
  const e=coNode('pill '+(kind||'info'),`<i style="${fl?'background:'+CO_FL[fl]:''}"></i><b>${esc(text)}</b>`,0,coCrownY(u,slot==null?1:slot),CO_T.pillMs);
  if(kind==='prime'&&fl)e.style.setProperty('--c',CO_FL[fl]);e.style.left=coClampX(u.cx,e.offsetWidth/2,u.g)+'px';}
// the statuses of one hit: at most two things over a head at once. With a stamp there is one slot left, so pills follow one another;
// three or more at once become the first (a Prime first) and "+N more".
function coStatuses(key,list,t0,hasStamp){if(!list||!list.length)return;const L=list.slice().sort((a,b)=>(b.kind==='prime')-(a.kind==='prime'));
  const show=L.length>=3?[L[0],{text:'+'+(L.length-1)+' more',kind:'info'}]:L,slot=hasStamp?1:0;
  if(!hasStamp&&show.length===2){coAt(t0,()=>coPill(key,show[0].text,show[0].kind,show[0].fl,0));coAt(t0+160,()=>coPill(key,show[1].text,show[1].kind,show[1].fl,1));return;}
  show.forEach((x,i)=>coAt(t0+i*(CO_T.pillMs+80),()=>coPill(key,x.text,x.kind,x.fl,slot)));}
// D. the stage ribbon, hung under the turn bar in the middle of the screen. kind: quiet, herald, redacted, still, ice
function coRibbon(text,kind){const g=S.g||geo(),box=$('co');box.querySelectorAll('.rib').forEach(e=>e.remove());
  const pl=$('plate'),pr=pl&&pl.style.display!=='none'&&pl.offsetHeight&&pl.offsetTop<g.turns.y+g.turns.h+60?pl.offsetLeft+pl.offsetWidth+10:0;
  const e=coNode('rib '+(kind||'quiet'),`<span class="e l"></span><b>${esc(text)}</b><span class="e r"></span>`,0,$('turns').offsetTop+$('turns').offsetHeight+8,CO_T.ribMs),hw=e.offsetWidth/2;
  e.style.left=Math.max(pr+hw,Math.min(g.W-8-hw,g.x0+g.W/2))+'px';
  if(kind==='still'){const f=document.createElement('div');f.className='co flash';box.appendChild(f);setTimeout(()=>f.remove(),700);}}
// ---- meter news goes to its meter
function coCombo(add,word){const g=S.g||geo();S.combo=Math.min(100,S.combo+add);renderCombo(g);const el=$('combo'),u=el.querySelector('.ch u,.trk u');if(!u)return;
  const er=el.getBoundingClientRect(),ur=u.getBoundingClientRect(),z=g.z||1,x=el.offsetLeft+(ur.right-er.left)/z,y=el.offsetTop+(ur.top-er.top)/z+ur.height/z/2;
  coNode('spark','',x,y,520);coNode('mtr',`<b>+${add}%</b>${word?` <em>${esc(word)}</em>`:''}`,x+10,y,1200);}   /* beside the fill's edge, on the gauge's own track */
function coPep(id,n){const g=S.g||geo(),m=S.mem[id];if(!m)return;m.pep=Math.max(0,Math.min(B3_RULES.pep.max,m.pep+n));renderCards(g);
  const c=document.querySelector('#cards .pc[data-mem="'+id+'"]');if(!c)return;const pp=c.querySelector('.pp2')||c;pp.classList.add('pulse');
  const cb=$('cards'),r=pp.getBoundingClientRect(),ar=$('app').getBoundingClientRect(),z=g.z||1;
  coNode('coin '+(n>0?'up':'dn'),`<i></i><b>${n>0?'+':''}${n}</b>`,(r.left-ar.left)/z+r.width/z/2,(r.top-ar.top)/z-12,1000);}
// Composure: pips crack and pop out on the boss's own tray; a refill shimmers gold. Zero pips: the tray turns to FLUSTERED!
function coPips(key,n){const g=S.g||geo(),f=foeBy(key);if(!f||!f.maxPips)return;const el=$('plate');
  if(n==='refill'){f.pips=f.maxPips;f.flu=false;renderPlate(g);el.querySelectorAll('.pip').forEach((p,i)=>{p.classList.add('shim');p.style.animationDelay=i*50+'ms';});return;}
  const lose=Math.min(f.pips,-n);[...el.querySelectorAll('.pip:not(.gone)')].slice(-lose).forEach((p,i)=>{p.classList.add('crack');p.style.animationDelay=i*70+'ms';});
  coAt(360,()=>{f.pips-=lose;if(f.pips<=0){f.flu=true;}renderPlate(S.g||geo());if(f.flu){const t=$('plate').querySelector('.sc.bad');if(t)t.classList.add('flu');}});}
function coCharge(key,name){const f=foeBy(key);if(!f)return;f.wind=name?{name,at:S.party[1]}:null;render(true);}
function coMark(id){for(const k of S.party)S.mem[k].marked=k===id;coStamp(id,'Marked!','gold',0);coAt(300,()=>renderCards(S.g||geo()));}
// ---- one hit, in order. h: {key, gag, num, fl, crit, peeve, sub, miss, stamp, tone, statuses:[{text,kind,fl}]}
function coHit(h,t0){t0=t0||0;const T=t0+(h.gag?CO_T.gag:0);if(h.gag)coAt(t0,()=>coGag(h.key,h.gag));
  coAt(T,()=>{coNum(h.key,h.num,h);const f=foeBy(h.key);if(f&&h.num&&!h.miss){f.hp=Math.max(0,f.hp-h.num);renderStrips(S.g||geo());renderPlate(S.g||geo());}});
  if(h.stamp)coAt(T+CO_T.stamp,()=>coStamp(h.key,h.stamp,h.tone,0));
  coStatuses(h.key,h.statuses,T+CO_T.pill,!!h.stamp);return T;}
// a hit on several: left to right, 60 ms apart
function coSweep(hits,t0){const g=S.g||geo(),op=foePos(g);hits.slice().sort((a,b)=>(op[a.key]?op[a.key].cx:0)-(op[b.key]?op[b.key].cx:0)).forEach((h,i)=>coHit(h,(t0||0)+i*CO_T.aoe));}

// ---------------------------------------------------------------- the test bar: formations and callout previews
const FORMS={
  boss:{n:'1 Boss',f:()=>[foe('A','bigone','front',{hp:418})]},
  three:{n:'3 Mixed',f:()=>[foe('A','mudling','front'),foe('B','grump','front'),foe('C','skeeter','back')]},
  five:{n:'5 Boss + Helpers',f:()=>[foe('A','bigone','front',{hp:418}),foe('B','toad','front'),foe('C','grump','front'),foe('D','skeeter','back'),foe('E','log','back')]},
  pack:{n:'Bog Toad + 4 Pack',f:()=>[foe('A','mudling','front'),foe('B','grump','front'),foe('C','toad','front'),foe('D','skeeter','back'),foe('E','log','back')]}};
function setForm(id){coClear();S=base({id:S.state,foes:FORMS[id].f()});S.form=id;S.hi=null;S.aim=null;render(true);}
// a preview plays with the list folded away, then hands the turn back
function coStage(ms,fn){coClear();$('devp').classList.remove('on');if(FORMS[S.form])setForm(S.form);   /* every preview starts from a fresh fight */
  S.hi=null;S.aim=null;S.phase='playing';S.cap2='';S.caption='';render(true);fn();coAt(ms,()=>{S.phase='turn';render(true);});}
const DEMOS={
  sink:{n:'Kitchen-Sink Single Hit',f(){if(!bossOf())setForm('boss');const k=bossOf().key;
    coStage(4300,()=>{coAt(0,()=>coPep(S.actor,-4));
      const T=coHit({key:k,gag:'Boop!',num:84,fl:'sizzle',crit:true,peeve:true,stamp:'Pushed back!',tone:'gold',statuses:[{text:'Toasty',kind:'prime',fl:'sizzle'},{text:'Weakened',kind:'debuff'}]},200);
      coAt(T,()=>{coRibbon('Panic Boil!','herald');coPips(k,-2);});coAt(T+500,()=>coCombo(10,'Mix!'));});}},
  aoe:{n:'5-Target AoE Sweep',f(){if(liveFoes().length<5)setForm('five');
    coStage(3200,()=>{const R=[{num:18,fl:'clobber'},{num:9,fl:'clobber',sub:'Resist'},{miss:'Dodge'},{num:6,fl:'clobber',sub:'Shield took 12'},{num:22,fl:'clobber',stamp:'Slipped!',tone:'gold'}];
      const g=S.g,op=foePos(g),ks=liveFoes().map(f=>f.key).sort((a,b)=>op[a].cx-op[b].cx);
      coAt(0,()=>coRibbon('Carry-On Roll-Through','quiet'));coSweep(ks.map((key,i)=>Object.assign({key},R[i%R.length])),300);coAt(1200,()=>coCombo(6));});}},
  brk:{n:'Break & Interrupt',f(){if(!bossOf())setForm('boss');if(!S.form)setForm('boss');const k=bossOf().key;
    coStage(4600,()=>{const b=bossOf();b.pips=2;b.flu=false;coCharge(k,'Swamp Chomp');
      coAt(1300,()=>{const T=0;coHit({key:k,num:36,fl:'racket',peeve:true,stamp:'Interrupted!',tone:'gold'},0);coPips(k,-9);coRibbon('Break!','herald');});
      coAt(1900,()=>{const f=foeBy(k);f.wind=null;for(const id of S.party)S.mem[id].marked=false;render(true);});});}},
  ban:{n:'Stage Banner Sampler',f(){coStage(6*1700+300,()=>{[['Round 2','quiet'],['Wet Floor','quiet'],['Shatter Glitz!','herald'],[(RUCK.ruckus_full&&RUCK.ruckus_full.name||'Family Ruckus')+'!','herald'],['Redacted','redacted'],['Still Frame','still']]
      .forEach((x,i)=>coAt(i*1700,()=>coRibbon(x[0],x[1])));});}},
  foe:{n:'Monster turn: Marked',f(){if(!bossOf())setForm('boss');const k=bossOf().key,who=S.party[1]||S.party[0];
    coStage(4200,()=>{coCharge(k,'Swamp Chomp');coAt(500,()=>coMark(who));
      coAt(1900,()=>{coNum(who,18,{fl:'clobber',sub:'Shield took 12'});coAt(CO_T.stamp,()=>coStamp(who,'Not today','slate',0));const f=foeBy(k);f.wind=null;S.mem[who].marked=false;S.mem[who].hp=Math.max(1,S.mem[who].hp-18);render(true);});
      coAt(2700,()=>coPep(who,1));});}},
  /* pass 2: a knock-out, then Pick-Me-Up (B3_RULES.pickMeUp: 4 Pep, back with a quarter of their HP) */
  ko:{n:'Knock-out and Pick-Me-Up',p2:1,f(){coClear();S=base({id:'ko',actor:'tom'});S.mem.tom.pep=5;S.mem.rose.hp=16;const k=S.foes[0].key,P=B3_RULES.pickMeUp;
    coStage(5200,()=>{coCharge(k,'Swamp Chomp');
      coAt(900,()=>{coNum('rose',16,{fl:'clobber'});foeBy(k).wind=null;S.mem.rose.hp=0;S.mem.rose.ko=true;S.mem.rose.st=[];render(true);coAt(CO_T.stamp,()=>coStamp('rose','Knocked out!','slate',0));});
      coAt(2600,()=>{coRibbon(B3_SKILLS.pick_me_up.name,'quiet');coPep('tom',-P.pep);});
      coAt(3300,()=>{const m=S.mem.rose,n=Math.round(m.max*P.hp);m.ko=false;m.hp=n;render(true);coNum('rose',n,{heal:true});coAt(CO_T.stamp,()=>coStamp('rose','Back up!','gold',0));});});}},
  tag:{n:'Phase change: pick your four',p2:1,f(){coClear();S=base({id:'tagin'});const k=S.foes[0].key;S.foes[0].hp=Math.round(S.foes[0].max*.66)+30;
    coStage(2500,()=>{coHit({key:k,num:30,fl:'racket',sub:'The rest is lost'},0);coAt(700,()=>coRibbon('Phase 2','herald'));});
    coAt(2550,()=>{repickOpen(2);render(true);});}}};
function renderDev(){const p=$('devp'),pill=$('devpill');if(!p)return;const g=S.g||geo(),on=g.mode==='wide'&&!Q.has('bare');pill.style.display=on?'':'none';if(!on){p.classList.remove('on');return;}
  const live=S.form||(S.foes.length===1?'boss':'');
  p.innerHTML='<h4>Formation</h4><div class="sg">'+Object.keys(FORMS).map(k=>`<button type="button" data-form="${k}"${live===k?' class="on"':''}>${FORMS[k].n}</button>`).join('')+'</div>'
    +'<h4>Callouts</h4><div class="sg">'+Object.keys(DEMOS).filter(k=>!DEMOS[k].p2).map(k=>`<button type="button" data-demo="${k}">${DEMOS[k].n}</button>`).join('')+'</div>'
    +'<h4>Pass 2 cases</h4><div class="sg">'+STATES.filter(x=>x.p2).map(x=>`<button type="button" data-p2="${x.id}"${S.state===x.id?' class="on"':''}>${x.n}</button>`).join('')+Object.keys(DEMOS).filter(k=>DEMOS[k].p2).map(k=>`<button type="button" data-demo="${k}">${DEMOS[k].n}</button>`).join('')+'</div>';}
document.addEventListener('click',e=>{const t=e.target;
  if(t.closest('#devpill')){$('devp').classList.toggle('on');renderDev();e.stopPropagation();return;}
  const f=t.closest('[data-form]');if(f){setForm(f.dataset.form);renderDev();e.stopPropagation();return;}
  const p2=t.closest('[data-p2]');if(p2){coClear();setState(p2.dataset.p2);e.stopPropagation();return;}
  const d=t.closest('[data-demo]');if(d){DEMOS[d.dataset.demo].f();e.stopPropagation();return;}},true);
Object.assign(window.__STORY,{coHit,coSweep,coNum,coStamp,coPill,coGag,coRibbon,coCombo,coPep,coPips,coCharge,coMark,coClear,setForm,DEMOS,FORMS,bossOf,CO_T});
