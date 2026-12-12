// tools/movebench/fxkit_check.js (animpace1b): the painted effects kit (engine/b3-fxkit.js) run with no page. Called by tools/movebench/fxkit_test.py; prints one JSON object of checks.
// The kit is loaded into an empty sandbox whose canvas records every call made on it, whose vpDraw records each painted cell, and whose fight is one family member and one monster.
'use strict';
const fs=require('fs'),path=require('path'),vm=require('vm');
const ROOT=path.dirname(path.dirname(__dirname)),rd=f=>fs.readFileSync(path.join(ROOT,f),'utf8');
function world(opt) {
  opt=opt||{}; const calls=[],cells=[],sprites=[],holds=[],dips=[];
  const gfx=new Proxy({},{get(t,k){ if(k==='__calls') return calls; return (...a)=>{ calls.push(String(k)); }; },set(t,k,v){ calls.push('set '+String(k)); return true; }});
  const S={Math,JSON,Object,Array,String,Number,Error,console:{log(){},error(){}},gfx,calls,cells,sprites,holds,dips,
    vpDraw(g,id,x,y,side,u,o){ if(opt.throwOn===id) throw new Error('boom '+id); cells.push({id,x,y,side,u,o:o||{}}); return true; },vpPreload(){},
    drawSprite(f,pal,x,y,sc,o){ sprites.push({f,x,y,o}); },gameFault(){ S.faults=(S.faults||0)+1; },
    b3Spot:k=>k==='gone'?(()=>{ throw new Error('no unit'); })():({x:k[0]==='f'?150:420,y:200,base:250,top:150,sx:170,sb:250}),b3gH:k=>100,
    b3gPts:(on,ctx)=>[{x:300,y:210}],b3gKeysOf:(on,ctx)=>on==='family'?['p0','p1']:['f0'],b3Unit:(F,k)=>({id:k[0]==='f'?'mudling':'tom',side:k[0]==='f'?'foe':'party'}),
    b3vHold(head,t0,T){ holds.push({src:head&&head.src,frames:T.hitStop}); },b3gDimDip(a,d,t0){ dips.push(a); },
    B3:{F:{}},B3P:{t:0,fa:{f0:{}},curBeats:[{t:'act',id:'controller_toss',src:'p0',tgts:['f0']}]},B3X:{wall:0,impact:null},
    B3G:{tfs:[]},afters:[],b3After(sec,fn){ S.afters.push({sec,fn}); },BCLIPS:{},B3_STILL:{mv:'00100',lip:'00',run:'011111'},
    B3_SKILLS:{controller_toss:{flavor:['clobber'],power:'light',slot:'basic'},heavy_one:{flavor:['sizzle'],power:'heavy',slot:'s3'},cap_one:{flavor:['razzle'],power:'capstone',slot:'cap'}},B3_FOES:{mudling:{acts:[{id:'mud_flick',power:'standard'}]}},
    VFXPAINT_DATA:JSON.parse(/const VFXPAINT_DATA=(\{[\s\S]*?\});/.exec(rd('data/vfx-paint.js'))[1])};
  const ctx=vm.createContext(S); vm.runInContext(rd('engine/b3-fxkit.js'),ctx,{filename:'engine/b3-fxkit.js'});
  S.G=n=>vm.runInContext(n,ctx); return S;
}
const out={checks:[]},ok=(name,pass,info)=>out.checks.push({name,pass:!!pass,info:info==null?'':String(info).slice(0,300)});
const drawAll=(S,t0,t1)=>{ for(let t=t0;t<=t1+1e-9;t+=1/30) { S.B3P.t=t; S.G('b3fDrawBack')(t); S.G('b3fCamAt')(t); S.G('b3fDrawFront')(t); } };
const SHEETS=(()=>{ const D=JSON.parse(/const VFXPAINT_DATA=(\{[\s\S]*?\});/.exec(rd('data/vfx-paint.js'))[1]); return Object.keys(D).filter(k=>D[k].n===8); })();
const TIERS=['T1-tap','T2-strike','T3-slam','T4-burst','T5-limit'],NEED=[2,3,4,4,6],STOP=[2,3,4,5,8],FLAVORS=['clobber','racket','sizzle','drench','razzle','detonation','support','shield'];
// 1. every preset in every flavor draws painted cells only, from the 8-picture sheets, and never touches the canvas itself
{ let bad=[],n=0;
  for(const fl of FLAVORS) TIERS.forEach((T,i)=>{ const S=world(); S.G('b3fPlay')({preset:T,pts:[{x:150,y:200,base:250,h:90,key:'f0'}],flavor:fl,head:{t:'act',id:'x',src:'p0',tgts:['f0']},src:'p0',t0:0}); drawAll(S,0,1.4); n++;
    if(!S.cells.length) bad.push(T+' '+fl+': drew nothing'); if(S.calls.length) bad.push(T+' '+fl+': canvas calls '+[...new Set(S.calls)].join(','));
    const odd=[...new Set(S.cells.map(c=>c.id))].filter(id=>!SHEETS.includes(id)); if(odd.length) bad.push(T+' '+fl+': not a painted sheet: '+odd.join(','));
    if(S.cells.some(c=>!(c.side>0)||!isFinite(c.x)||!isFinite(c.y))) bad.push(T+' '+fl+': a cell with no size or place'); });
  ok('K1 every preset in every flavor (40) draws only painted cells of the 8-picture sheets and makes no canvas call of its own',!bad.length,bad.join(' | ')||n+' presets'); }
// 2. the layers of each tier: the pure list, the plan's count, and what the engine really starts
{ const S=world(),comp=S.G('b3fCompose'),lay=S.G('b3fLayersOf'); let bad=[];
  TIERS.forEach((T,i)=>{ const C=comp(T),kinds=new Set(C.map(c=>c.k)),L=lay({do:'fx',preset:T,flavor:'clobber'},1); const keys=new Set(L.map(x=>x.k));
    if(kinds.size!==NEED[i]) bad.push(T+': '+kinds.size+' layers, the tier needs exactly '+NEED[i]+' ('+[...kinds]+')');
    if(keys.size!==NEED[i]) bad.push(T+': the plan counts '+keys.size); if(!L.every(x=>x.a===1&&x.b>1)) bad.push(T+': a layer with no length');
    const hs=C.find(c=>c.k==='hitstop'); if(!hs||hs.frames!==STOP[i]) bad.push(T+': hit-stop '+(hs&&hs.frames)+' pictures, not '+STOP[i]);
    const W=world(); W.G('b3fPlay')({preset:T,pts:[{x:150,y:200,base:250,h:90,key:'f0'}],flavor:'clobber',head:{t:'act',id:'x',src:'p0',tgts:['f0']},src:'p0',t0:0});
    if(W.holds.length!==1||W.holds[0].frames!==STOP[i]) bad.push(T+': the engine held '+JSON.stringify(W.holds));
    if((i===4)!==!!W.B3X.impact) bad.push(T+': impact frame '+(W.B3X.impact?'set':'not set'));
    const fxk=new Set(W.G('B3F').fx.map(e=>e.kind)),cam=W.G('B3F').cams.length,want={burst:1,shock:kinds.has('shockwave'),emit:kinds.has('emitter'),light:kinds.has('light')};
    for(const k in want) if(!!want[k]!==fxk.has(k)) bad.push(T+': '+k+(want[k]?' missing':' not asked for'));
    if(!!cam!==kinds.has('cam')) bad.push(T+': camera '+cam); if(kinds.has('light')&&!W.dips.length) bad.push(T+': no dim dip'); });
  ok('K2 layers by tier are 2, 3, 4, 4, 6; hit-stop is 2, 3, 4, 5, 8 pictures and only T5-limit adds the impact frame; the engine starts exactly those layers',!bad.length,bad.join(' | ')); }
// 3. `only` plays just the named layers; a step with on: family plays on each member
{ const S=world(); S.G('b3fDo')({do:'fx',preset:'T5-limit',only:['shockwave','emitter'],flavor:'support',on:'family'},{src:'p0',head:{t:'act',id:'x',src:'p0',tgts:['p1']},tgts:['p1']},0);
  const k=S.G('B3F').fx.map(e=>e.kind).sort().join(','); ok('K3 only: [shockwave, emitter] on the family starts two rings and two emitters and nothing else (no hold, no camera)',k==='emit,emit,shock,shock'&&!S.holds.length&&!S.G('B3F').cams.length,k); }
// 4. the old steps, routed: each draws painted cells and nothing in code
{ const S=world(); let bad=[];
  const each={glow:()=>S.G('b3fGlow')(['p0'],{dur:.6,color:'#ffd27a'},0),'glow under':()=>S.G('b3fGlow')(['p0'],{dur:.6,color:'#7cc4f2',under:true,alpha:.3},0),flash:()=>S.G('b3fFlash')({dur:.2,color:'#ffffff'},null,0),
    'flash on an anchor':()=>S.G('b3fFlash')({dur:.2,r:60},{x:300,y:200},0),rings:()=>S.G('b3fRings')({x:300,y:200},{n:3,dur:.8},0),poof:()=>S.G('b3fPoof')({x:300,y:240},{},0),ribbon:()=>S.G('b3fRibbon')({x:150,y:200},{x:420,y:200},{},0),
    heart:()=>S.G('b3fHeart')({x:420,y:200},{x:380,y:210},{},0),sprinkles:()=>S.G('b3fSprinkles')({n:40},0),embers:()=>S.G('b3fSprinkles')({n:40,embers:true},0),break:()=>S.G('b3fBreak')('f0',0),'a falling thing lands':()=>S.G('b3fTap')(300,240,'clobber')};
  for(const k in each) { S.cells.length=0; S.calls.length=0; S.G('b3fReset')(); each[k](); drawAll(S,0,1.2); if(!S.cells.length) bad.push(k+': drew nothing'); if(S.calls.length) bad.push(k+': canvas calls'); }
  S.cells.length=0; S.calls.length=0; S.G('b3fDrawProj')({x0:400,y0:200,x1:150,y1:200,arc:20,color:'#f0c27b'},.5); if(S.cells.length<2||S.calls.length) bad.push('thing in flight: '+S.cells.length+' cells');
  ok('K4 glow, flash, rings, poof, ribbon, heart, sprinkles, embers, BREAK, a landing and a thing in flight all draw painted cells and make no canvas call',!bad.length,bad.join(' | ')); }
// 5. an unstaged hit plays the preset of the move's power and never holds; a monster is squashed, never blinked
{ const S=world(); S.G('b3fHit')({t:'hit',tgt:'f0',flavor:'clobber',dmg:9}); const a=S.G('B3F').fx.map(e=>e.kind).sort().join(',');
  const S2=world(); S2.B3P.curBeats=[{t:'act',id:'heavy_one',src:'p0',tgts:['f0']}]; S2.G('b3fHit')({t:'hit',tgt:'f0',flavor:'sizzle',dmg:30}); const b=S2.G('B3F').fx.map(e=>e.kind).sort().join(',');
  const S3=world(); S3.B3P.curBeats=[{t:'act',id:'mud_flick',src:'f0',tgts:['p0']}]; S3.G('b3fHit')({t:'hit',tgt:'p0',flavor:'clobber',dmg:5}); const c=S3.G('B3F').fx.map(e=>e.kind).sort().join(',');
  ok('K5 an unstaged light hit draws a burst (T1-tap), a heavy one a burst and rings (T3-slam without its camera), a monster\'s standard attack a burst and a ring on the family member; none holds; the monster hit is squashed',
    a==='burst'&&b==='burst,shock'&&c==='burst,shock'&&!S.holds.length&&!S2.holds.length&&!S2.G('B3F').cams.length&&S.B3P.fa.f0.stage&&S.B3P.fa.f0.stage.kind==='squash',[a,b,c].join(' / ')); }
// 6. a throwing effect is dropped and never breaks a fight
{ const S=world({throwOn:'racket-rings'}); let threw=null;
  try { S.G('b3fPlay')({preset:'T3-slam',pts:[{x:150,y:200,base:250,h:90,key:'f0'}],flavor:'racket',head:null,src:'p0',t0:0}); S.G('b3fPlay')({preset:'T2-strike',pts:[{x:150,y:200,base:250,h:90,key:'f0'}],flavor:'clobber',head:null,src:'p0',t0:0}); drawAll(S,0,.3); } catch(e) { threw=e; }
  const left=S.G('B3F').fx.filter(e=>e.dur>0).length,faults=S.G('B3F').faults,clob=S.cells.filter(c=>c.id==='clobber-impact').length;
  let threw2=null; try { S.G('b3fPlay')(null); S.G('b3fPlay')({preset:'T9',pts:null}); S.G('b3fHit')({tgt:'gone'}); S.G('b3fDo')({do:'fx',preset:'T1-tap',on:'nowhere'},{src:'gone'},0); S.G('b3fGlow')(['gone'],{},0); drawAll(S,0,.2); S.G('b3fTrail')('p0',null,null,0,0,1,0); } catch(e) { threw2=e; }
  ok('K6 an effect whose picture throws is dropped (2 faults), the clobber effects beside it still draw, and nothing is thrown at the fight; bad input throws nothing either',!threw&&!threw2&&faults>=2&&clob>0,'threw '+(threw||threw2)+' faults '+faults+' clobber cells '+clob+' left '+left); }
// 7. the camera: a push goes in and comes back to nothing; the drift is slow; a reveal starts pushed in
{ const S=world(),cam=S.G('b3fCamAt'); S.G('b3fCam')({t0:0,zoom:1.1,in:.06,hold:.1,out:.3,key:'f0'}); const z=[.03,.1,.3,.5].map(t=>{ const c=cam(t); return c?+c.z.toFixed(3):1; });
  S.G('b3fCam')({t0:1,zoom:1.12,hold:.2,in:.2,out:.3,reveal:true}); const r=[1.05,1.3,1.8].map(t=>{ const c=cam(t); return c?+c.z.toFixed(3):1; });
  ok('K7 a push is in by its `in`, holds, and is gone after its `out`; it follows its unit; a reveal starts at its zoom and eases out to nothing',z[0]>1&&z[1]>=1.09&&z[2]<z[1]&&z[3]===1&&r[0]>=1.11&&r[1]<r[0]&&r[2]===1,JSON.stringify([z,r])); }
// 8. afterimages are the person's own pictures, behind them, and end
{ const S=world(),tr=S.G('b3fTrail'); S.G('b3fTrailOn')('p0',{t0:0,dur:.3}); for(let i=0;i<24;i++) tr('p0',{n:i},{},400-i*9,150,1,i/30);
  const n=S.sprites.length,al=S.sprites.every(s=>s.o.alpha>0&&s.o.alpha<.4); for(let i=24;i<48;i++) tr('p0',{n:i},{},184,150,1,i/30); const gone=!S.G('B3F').trail.p0;
  ok('K8 a trail redraws the mover\'s own last pictures faded (alpha under 0.4), no canvas call, and is gone after its time',n>10&&al&&gone&&!S.calls.length,n+' afterimages, gone '+gone); }
// ---- animpace1c: the automatic life of held parts ----
// a move of three parts: `mv` moves at its third picture, then a lip-sync hold of 1.6 s, then `mv` again
const PICS=(clip,t0,n,step,seq)=>{ const o=[]; for(let k=0;k<n;k++) o.push({t:+(t0+k*step).toFixed(4),clip,i:seq?seq[k%seq.length]:k}); return o; };
const PLAYS=()=>[{at:0,T0:0,dur:.5,pad:0,back:0,glide:false,life:null,clip:'mv',talkClip:null,pics:PICS('mv',0,5,.1)},
  {at:.5,T0:0,dur:1.6,pad:0,back:0,glide:false,life:null,clip:'lip',talkClip:null,pics:PICS('lip',.5,16,.1,[0,1])},
  {at:2.1,T0:0,dur:.5,pad:0,back:0,glide:false,life:null,clip:'mv',talkClip:null,pics:PICS('mv',2.1,5,.1)}];
// 9. the table: which picture change moves the body
{ const S=world(),mv=S.G('b3fMoves'); const r=[mv('mv',0,1),mv('mv',1,2),mv('mv',2,4),mv('mv',4,1),mv('mv',3,3),mv('nothere',0,1),mv('lip',0,1),mv('mv',0,9),mv('mv',-1,2)];
  ok('K9 a picture change moves the body only where the table says so (a mouth swap does not); the same picture never does; a clip or picture the table does not have counts as moving',JSON.stringify(r)===JSON.stringify([false,true,false,true,false,true,false,true,true]),JSON.stringify(r)); }
// 10. the held stretch and what it gets
{ const S=world(),P=S.G('b3fLifePlan')(PLAYS(),[],2.6,{total:2.6,tier:1,hits:[1.2,2.3]}),L=S.G('B3F_LIFE'),k=P.items.map(i=>i.k).join(',');
  const H=P.held,lean=P.items.find(i=>i.k==='lean'),sq=P.items.filter(i=>i.k==='squash');
  ok('K10 the stretch from the last body motion of the first part to the first of the third (0.3 to 2.3 s, mouth swaps and the change of clip included) is one held stretch; it gets a settle, a lean to its end, a squash on the hit inside it (none for the hit outside), and no trail on a Basic',
    H.length===1&&Math.abs(H[0][0]-.3)<.01&&Math.abs(H[0][1]-2.3)<.01&&k==='settle,lean,squash'&&sq.length===1&&Math.abs(sq[0].a-1.2)<1e-6&&Math.abs(lean.a+lean.dur-2.3)<.01&&lean.inn<=L.leanIn&&P.char.length>=2,JSON.stringify({H,k})); }
// 11. the opt-outs, and a stretch that does not follow motion
{ const S=world(),LP=S.G('b3fLifePlan'); const a=PLAYS(); a[1].life=false; const A=LP(a,[],2.6,{total:2.6,tier:2}),B=LP(PLAYS(),[],2.6,{total:2.6,tier:2,life:false});
  const c=[{at:0,T0:0,dur:1.2,pad:0,back:0,glide:false,life:null,clip:'lip',talkClip:null,pics:PICS('lip',0,12,.1,[0,1])}],C=LP(c,[],1.2,{total:1.2,tier:2});
  const d=PLAYS(),D=LP(d,[{do:'sway',kind:'pitch',T:.6,dur:1.2}],2.6,{total:2.6,tier:2});
  ok('K11 a part with life false gets none and is no held stretch; an assembly with life false gets nothing; a stretch from the move\'s start gets no settle; a stretch the move\'s own sway covers gets no lean (it keeps its drift)',
    !A.held.length&&!A.items.some(i=>i.k!=='trail')&&!B.items.length&&!B.drift&&C.items.map(i=>i.k).join(',')==='lean'&&!D.items.some(i=>i.k==='lean')&&!!D.drift,JSON.stringify([A.held,A.items.map(i=>i.k),B.items.length,C.items.map(i=>i.k),D.items.map(i=>i.k)])); }
// 12. the drift: slow, never past its limit, back to nothing, no jump when a move ends early
{ const S=world(),LP=S.G('b3fLifePlan'),Z=S.G('b3fDriftZ'),L=S.G('B3F_LIFE'); const long=[{at:0,T0:0,dur:8,pad:0,back:0,glide:false,life:null,clip:'lip',talkClip:null,pics:PICS('lip',0,80,.1,[0,1])}],P=LP(long,[],8,{total:8,tier:5}),D=P.drift;
  let max=1,jump=0,prev=1; for(let e=0;e<=8.5;e+=1/60) { const z=Z(D,e); max=Math.max(max,z); jump=Math.max(jump,Math.abs(z-prev)); prev=z; }
  const P2=LP(PLAYS(),[],2.6,{total:2.6,tier:2}); S.G('B3F').drift=Object.assign({t0:0,key:'p0'},P2.drift); S.B3P.t=1.4; const cam=S.G('b3fCamAt'),z0=cam(1.4).z; S.G('b3fEnd')(); const z1=cam(1.4).z,z2=cam(1.55).z,z3=cam(1.75);
  ok('K12 the drift grows only in held stretches, never past '+L.zmax+', and eases back to nothing with no jump (under 0.004 a frame at 60 a second); a move that ends mid-stretch lets the camera go from where it is',
    max<=L.zmax+1e-9&&max>1.02&&Z(D,8.4)===1&&jump<.004&&Math.abs(z0-z1)<1e-9&&z2<z1&&z2>1&&z3===null,JSON.stringify({max:+max.toFixed(4),jump:+jump.toFixed(5),z0,z1,z2,z3})); }
// 13. afterimages: from Skill 1 up, on a run-in, a run home, a glide, a step-out and a part that moves
{ const S=world(),LP=S.G('b3fLifePlan'); const mk=sp=>[{at:0,T0:.5,dur:.6,pad:0,back:.4,glide:false,life:null,clip:'mv',talkClip:null,speed:sp,pics:PICS('mv',.5,6,.1,[0,2,1,2,0,2])}],run=mk(2);
  const t1=LP(run,[{do:'stepout',T:.2,in:.3}],1.5,{total:1.5,tier:1}).items.filter(i=>i.k==='trail'),t2=LP(run,[{do:'stepout',T:.2,in:.3}],1.5,{total:1.5,tier:2}).items.filter(i=>i.k==='trail');
  const pl=S.G('b3fPlan')({plays:run,steps:[],end:1.6,total:1.5,tier:3,hits:[.9],payoff:.9,hasHit:true,spark:true,flavor:'clobber'});
  const t3=LP(mk(1),[{do:'stepout',T:.2,in:.3}],1.5,{total:1.5,tier:2}).items.filter(i=>i.k==='trail');
  ok('K13 a Basic gets no afterimages; a Skill gets them on the run-in, the run home, the step-out and a part played fast (1.5x and up); a part at its own speed gets none; they count as a trail layer while they show',
    !t1.length&&t2.length===4&&t2.filter(i=>i.n===3).length===3&&t3.length===3&&pl.layers.some(l=>l.k==='trail'),JSON.stringify([t1.length,t2.map(i=>[i.a,i.dur,i.n]),t3.length])); }
// 14. the engine side: the plan becomes timed transforms on the mover, one drift and timed trails; a fault adds no life and throws nothing
{ const S=world(); const F=n=>({n}); S.BCLIPS.mv={frames:[0,1,2,3,4].map(F)}; S.BCLIPS.lip={frames:[0,1].map(F)}; S.BCLIPS.run={frames:[0,1,2,3,4,5].map(F)};
  const cl=(id,seq,step)=>({frames:seq.map(i=>S.BCLIPS[id].frames[i]),ms:seq.map((x,k)=>k*step*1000)});
  const PL={total:2.6,plays:[{at:0,T0:0,dur:.5,pad:0,back:0,p:{clip:'run',speed:2},CL:cl('run',[0,1,2,3,4],.1)},{at:.5,T0:0,dur:1.6,pad:0,back:0,p:{clip:'lip',lipsync:{}},CL:cl('lip',[0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1],.1)},{at:2.1,T0:0,dur:.5,pad:0,back:0,p:{clip:'mv'},CL:cl('mv',[0,1,2,3,4],.1)}]};
  S.B3P.t=10; const P=S.G('b3fLifeBegin')({},{id:'heavy_one',src:'p0'},PL,[],[1.2],2.9); const tf=S.B3G.tfs,D=S.G('B3F').drift;
  let threw=null,f0=S.G('B3F').faults; try { S.G('b3fLifeBegin')({},{id:'x',src:'p0'},{total:1,plays:[{at:0,get CL(){ throw new Error('boom'); },p:{}}]},[],[]); S.G('b3fLifeBegin')(null,null,null); S.G('b3fLifeBegin')({life:false},{id:'x',src:'p0'},PL,[],[]); } catch(e) { threw=e; }
  ok('K14 in the game the plan becomes transforms on the mover (a squash to settle, a lean, a squash on the hit), all marked life and timed from the move\'s start, one drift on the mover and a trail for the Skill\'s moving part; a fault or life false adds nothing and throws nothing',
    !!P&&tf.length===3&&tf.every(o=>o.life&&o.key==='p0'&&o.t0>=10)&&tf.filter(o=>o.kind==='squash').length===2&&tf.filter(o=>o.kind==='lean').length===1&&!!D&&D.key==='p0'&&D.t0===10&&S.afters.length===1&&!threw&&S.G('B3F').faults===f0+1&&S.B3G.tfs.length===3,
    JSON.stringify({tf:tf.map(o=>[o.kind,+(o.t0-10).toFixed(3)]),afters:S.afters.length,threw:String(threw),faults:S.G('B3F').faults-f0})); }
// 15. animpace1d: a hit stop keeps the picture the unit had when it began, also when the move's next part starts during it (engine/b3-vfx.js b3vUnit)
{ let err=null,seen=[];
  try { const S={Math,JSON,Object,Array,String,Number,Error,isFinite,console:{log(){},error(){}},gameFault(){},B3:{F:{}},b3Unit:(F,k)=>({side:k[0]==='f'?'foe':'party'}),B3P:{t:0,body:{}}};
    const ctx=vm.createContext(S); vm.runInContext(rd('engine/b3-vfx.js'),ctx,{filename:'engine/b3-vfx.js'}); const G=n=>vm.runInContext(n,ctx);
    const A={id:'slam'},B={id:'guard'}; S.B3P.body.p0=A; G('b3vHold')({t:'act',src:'p0',tgts:[]},1,{hitStop:6});
    const draw=t=>G('b3vUnit')('p0',t,tt=>{ seen.push([+tt.toFixed(2),S.B3P.body.p0?S.B3P.body.p0.id:null]); });
    draw(1); S.B3P.body.p0=B; draw(1.1); const after=S.B3P.body.p0===B; draw(1.2); draw(1.3);
    delete S.B3P.body.p0; G('b3vHold')({t:'act',src:'p0',tgts:[]},2,{hitStop:6}); draw(2); S.B3P.body.p0=B; draw(2.1); const after2=S.B3P.body.p0===B; draw(2.4);
    ok('K15 during a hit stop the unit is drawn at the held moment with the body it had when the hold began, even when the next part has replaced it; the new part is untouched and shows once the hold ends; a unit with no body when the hold began shows none until it ends',
      JSON.stringify(seen)===JSON.stringify([[1,'slam'],[1,'slam'],[1,'slam'],[1.3,'guard'],[2,null],[2,null],[2.4,'guard']])&&after&&after2,JSON.stringify(seen)); }
  catch(e) { ok('K15 the hit stop check ran',false,String(e&&e.message||e)); } }
process.stdout.write(JSON.stringify(out));
