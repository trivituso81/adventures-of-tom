// tools/movebench/pacing_plan.js (animpace1): the picture timeline of every assembled move, rebuilt with the engine's own arithmetic and no browser.
// It loads engine/b3-clips.js (b3cCut, b3cRev, b3cSpeed, b3cLip, b3cTalk), the baked clip lists (data/clips/<id>.js), the lip-sync envelopes (data/lipsync.js), the kit rows
// (slot, target, power) and, once it exists, engine/b3-fxkit.js (the presets and the life plan) into an empty sandbox, then repeats b3gPlan's accumulation (engine/b3-stage.js:
// T0 run-in, the part's pictures, pad, the run back) for each move file whose parts are all baked. tools/movebench/pacing_test.py reads the JSON it prints and measures the pictures.
//   node tools/movebench/pacing_plan.js            every assembled move whose parts are all baked
//   node tools/movebench/pacing_plan.js --spec f   one move file (a draft)
'use strict';
const fs=require('fs'),path=require('path'),vm=require('vm');
const ROOT=path.dirname(path.dirname(__dirname));
const rd=f=>fs.readFileSync(path.join(ROOT,f),'utf8');
const BCLIPS={};
const ctx=vm.createContext({Math,JSON,Object,Array,String,Number,Error,console:{log(){},error(){}},BCLIPS,PAINTED:{},performance:{now:()=>0},setInterval(){},setTimeout(){},
  bclipDefine(id,D){ const frames=[],shown={}; for(let i=0;i<D.n;i++){ const key=D.rects[i].join(','); if(shown[key]!==undefined){ frames.push(frames[shown[key]]); continue; } shown[key]=i; frames.push({clip:id,i}); } BCLIPS[id]=Object.assign({id,frames,kind:'strike'},D); }});
const run=(f,src)=>vm.runInContext(src==null?rd(f):src,ctx,{filename:f});
for(const f of ['data/b3-rules.js',...fs.readdirSync(path.join(ROOT,'data')).filter(f=>/^b3-kit-.*\.js$/.test(f)).sort().map(f=>'data/'+f)]) { try { run(f); } catch(e) {} }
run('data/lipsync.js'); run('engine/b3-clips.js');
if(fs.existsSync(path.join(ROOT,'data/b3-still.js'))) run('data/b3-still.js');   // animpace1c: which picture of each clip moves the body (the kit's held stretches read it)
if(fs.existsSync(path.join(ROOT,'engine/b3-fxkit.js'))) run('engine/b3-fxkit.js');
const G=name=>vm.runInContext(name,ctx);
const b3cCut=G('b3cCut'),b3cRev=G('b3cRev'),b3cSpeed=G('b3cSpeed'),b3cLip=G('b3cLip'),b3cTalk=G('b3cTalk'),b3cLipSeq=G('b3cLipSeq'),B3LIP=G('B3LIP'),SK=G('B3_SKILLS'),SPEEDMAX=G('B3C_SPEEDMAX');
const FX=G("typeof b3fPlan==='function'?{plan:b3fPlan,life:b3fLifePlan,tier:b3fTierOf,layers:b3fLayersOf}:null");
// a clip's file is named after its id, but older ones use a hyphen where the id has an underscore (data/clips/tom-idle.js defines tom_idle): the index is read from each file's own bclipDefine
const CLIPFILE={}; for(const f of fs.readdirSync(path.join(ROOT,'data/clips'))) if(/\.js$/.test(f)) { const fd=fs.openSync(path.join(ROOT,'data/clips',f),'r'),buf=Buffer.alloc(1200),n=fs.readSync(fd,buf,0,1200,0); fs.closeSync(fd); const m=/bclipDefine\("([^"]+)"/.exec(buf.toString('utf8',0,n)); CLIPFILE[m?m[1]:f.slice(0,-3)]='data/clips/'+f; }
const loadClip=id=>{ if(BCLIPS[id]) return true; const f=CLIPFILE[id]; if(!f) return false; try { run(f); } catch(e) { return false; } return !!BCLIPS[id]; };
const num=(v,d,lo,hi)=>typeof v==='number'&&isFinite(v)?Math.max(lo,Math.min(hi,v)):d;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const TIER={basic:1,s1:2,s2:2,s3:3,s4:4,cap:5};

// engine/b3-spec.js msAssemblyRow: the parts as the game reads them
function partsOf(A) {
  return A.parts.map(p=>({id:String(p.id),clip:typeof p.clip==='string'&&p.clip?p.clip:null,marks:p.marks||{},budget:typeof p.budget==='number'&&p.budget>0?p.budget:1,at:p.at==='target'?'target':'home',plays:p.plays>1?Math.min(4,p.plays|0):1,
    start:typeof p.start==='number'?p.start:null,cut:p.cut||null,reverse:p.reverse===true,speed:typeof p.speed==='number'&&p.speed>=.25&&p.speed<=SPEEDMAX?p.speed:1,pad:typeof p.pad==='number'&&p.pad>=0&&p.pad<=.5?p.pad:null,
    lipsync:p.lipsync&&typeof p.lipsync==='object'?p.lipsync:null,talk:p.talk&&typeof p.talk==='object'&&typeof p.talk.clip==='string'&&p.talk.clip?p.talk:null,dx:p.dx,dx0:p.dx0,life:p.life}));
}
const markMs=(marks,CL,name)=>{ const m=marks&&marks[name]; if(!m) return null; return m.pic!=null?(CL.ms[Math.max(0,Math.min(CL.n-1,CL.pmap?CL.pmap[Math.max(0,Math.min(CL.pmap.length-1,m.pic))]:m.pic))]||0):m.f!=null?m.f*CL.dur:m.ms!=null?m.ms:null; };
function atOf(at,ids) {
  if(typeof at==='number') return at;
  if(typeof at==='string') return ids[at]!=null?ids[at]:0;
  if(at&&at.mark) return (ids[at.mark]||0)+(at.plus||0);
  if(at&&at.step) return (ids[at.step]||0)+(at.plus||0);
  if(at&&at.hit) return (ids.$hit||0)+(at.plus||0);
  return 0;
}
// One move file: the timeline, or {skip: why}.
function planOf(file,spec) {
  const live=spec.live||{},A=live.assembly; if(!A||!Array.isArray(A.parts)||!A.parts.length) return {skip:'no assembly'};
  const parts=partsOf(A),missing=[]; for(const p of parts) for(const c of (p.talk?[p.clip,p.talk.clip]:[p.clip])) if(!c||!loadClip(c)) missing.push(c);
  if(missing.length) return {skip:'not baked: '+missing.join(', ')};
  const sid=String(spec.id||'').replace(/^move:/,''),S=SK[sid]||null,st=live.timing||{},at=A.timing||{};
  const TM=Object.assign({approach:st.approach==='stay'||st.approach==='run'?st.approach:'auto',approachSec:num(st.approachSec,.55,.2,1.2),returnSec:num(st.returnSec,.5,.2,1.2),gap:num(st.gap,.35,.15,.8)},at);
  const onFoe=S?/foe/.test(String(S.target||'')):parts.some(p=>p.at==='target'),fwd=!onFoe&&(TM.approach==='run'||TM.approach==='slide')&&typeof TM.forward==='number'&&TM.forward>0?Math.min(120,TM.forward):0;
  let t=0,lastTarget=-1,there=false,CL0=null; const marks={},plays=[];
  parts.forEach((p,i)=>{ if(p.at==='target') lastTarget=i; });
  const lipLine=sp=>sp&&sp.line&&B3LIP[sp.line]||null;
  parts.forEach((p,i)=>{
    const view=id=>b3cSpeed(p.reverse?b3cRev(b3cCut(BCLIPS[id],p.cut||null)):b3cCut(BCLIPS[id],p.cut||null),p.speed);
    let CL=p.lipsync?b3cLip(BCLIPS[p.clip],p.lipsync,lipLine(p.lipsync)):view(p.clip); const dur=CL.dur/1000;
    if(!CL0) CL0=CL;
    if(p.start!=null) t=Math.max(t,p.start);
    if(p.talk&&!p.lipsync) CL=b3cTalk(CL,view(p.talk.clip),p.talk,lipLine(p.talk),t-(p.talk.at||0));
    const travel=p.at==='target'&&(onFoe&&TM.approach!=='stay'||fwd>0);
    for(let pl=1;pl<=p.plays;pl++) {
      const T0=travel&&!there?TM.approachSec:0,back=travel&&i===lastTarget&&pl===p.plays?TM.returnSec:0,pad=typeof p.pad==='number'?p.pad:.12;
      const pics=CL.frames.map((f,k)=>({t:+(t+T0+CL.ms[k]/1000).toFixed(4),clip:f.clip,i:f.i}));
      // when the part's line is being said: a lip-sync hold starts `skip` seconds into its line, a talking part names the line's start (`talk.at`)
      const LS=p.lipsync||p.talk||null,LL=LS?lipLine(LS):null,lsec=LS?(LL&&LL.sec)||LS.sec||0:0,l0=p.lipsync?t+T0-(p.lipsync.skip||0):p.talk?(p.talk.at||0):0;
      plays.push({part:p.id,clip:p.clip,talkClip:p.talk&&!p.lipsync?p.talk.clip:null,at:+t.toFixed(4),T0,dur:+dur.toFixed(4),pad,back,travel,lipsync:!!p.lipsync,talk:!!CL.talk,reverse:p.reverse,speed:p.speed,slide:TM.approach==='slide',line:LS&&lsec>0?[+l0.toFixed(4),+(l0+lsec).toFixed(4)]:null,
        glide:(p.dx!=null||p.dx0!=null)&&String(p.dx0==null?0:p.dx0)!==String(p.dx==null?0:p.dx),life:p.life===false?false:null,pics});
      for(const m in p.marks) { const ms=markMs(p.marks,CL,m); if(ms!=null) marks[p.id+'.'+m+(pl>1?'#'+pl:'')]=t+T0+ms/1000; }
      if(travel) there=true;
      t+=T0+dur+pad+back;
    }
  });
  const total=t+(typeof TM.tailSec==='number'&&TM.tailSec>0?Math.min(.5,TM.tailSec):0);
  // the stage steps at their moments (b3gPlay)
  const stg=A.stage||{},steps0=[].concat(stg.steps||[],stg.setpiece&&stg.setpiece.steps||[]),ids=Object.assign({},marks);
  const hasHit=S?Array.isArray(S.effects)&&S.effects.some(e=>e&&e.op==='damage'):Array.isArray(at.hits)&&at.hits.length>0;
  const contact=st.contact&&typeof st.contact==='object'&&typeof st.contact.sec==='number'?st.contact.sec:null;
  if(!(typeof at.late==='string'&&at.late)&&!(Array.isArray(at.hits)&&at.hits.length)) ids.$hit=contact!=null?contact:CL0.dur/2000;
  const steps=[]; let lastEnd=total;
  for(const s of steps0) { const T=atOf(s.at,ids); if(s.id) ids[s.id]=T; steps.push(Object.assign({},s,{T:+T.toFixed(4)})); if(!s.while_ghost&&s.do!=='ghost'&&s.do!=='fx') lastEnd=Math.max(lastEnd,T+(s.dur||s.hold||0)); }
  let hits=Array.isArray(at.hits)&&at.hits.length?at.hits.map(a=>atOf(a,ids)):null;
  const lateT=typeof at.late==='string'&&at.late?atOf(at.late,ids):(ids.$hit!=null?ids.$hit:0);
  // THE PAYOFF is the first hit. A move with no hit: the moment its timing names (assembly.timing.late, or the spec's contact when that is a step or a mark of the assembly), else the step that
  // shows its status, else where the engine shows its results (the contact second, or the middle of the first part).
  const cName=st.contact&&typeof st.contact==='object'?(st.contact.step||st.contact.mark||null):null,statusStep=steps.find(x=>x.do==='status'&&x.pull!==true);
  const payoff=hits?hits[0]:(typeof at.late==='string'&&at.late)?lateT:(cName&&ids[cName]!=null)?ids[cName]:statusStep?statusStep.T:lateT,SE=typeof at.settle==='number'?clamp(at.settle,0,.15):null;
  const nHits=hasHit?Math.max(1,S&&S.hits||1):0,gp=num(TM.gap,.35,0,5),lastHit=hits&&nHits?(nHits<=hits.length?hits[nHits-1]:hits[hits.length-1]+(nHits-hits.length)*gp):payoff;
  const end=Math.max(total+(SE==null?.1:SE),lastEnd+(SE==null?.15:SE),lastHit+.3,stg.setpiece&&stg.setpiece.dur||0);
  const out={id:spec.id,file,rev:spec.rev,owner:(BCLIPS[parts[0].clip]||{}).owner||null,slot:S?S.slot:null,tier:S?TIER[S.slot]||null:null,power:S?S.power:null,flavor:S&&S.flavor?S.flavor[0]:null,budget:A.budget,pacing:A.pacing||null,life:A.life===false?false:null,
    total:+total.toFixed(4),end:+end.toFixed(4),payoff:+payoff.toFixed(4),hits:hits?hits.map(h=>+h.toFixed(4)):null,hasHit,plays,steps,spark:at.spark!==false,approach:TM.approach,
    hitStop:Math.round(num(st.hitStop,0,0,12))};
  if(FX) { try { out.fx=FX.plan(out); } catch(e) { out.fxError=String(e&&e.message||e); } }
  return out;
}
function main() {
  const a=process.argv.slice(2),i=a.indexOf('--spec'),files=i>=0?[a[i+1]]:fs.readdirSync(path.join(ROOT,'data/moves')).filter(f=>/^move-.*\.json$/.test(f)).sort().map(f=>'data/moves/'+f);
  const moves=[],skipped=[];
  for(const f of files) { let spec; try { spec=JSON.parse(fs.readFileSync(path.isAbsolute(f)?f:path.join(ROOT,f),'utf8')); } catch(e) { skipped.push({file:f,why:'unreadable'}); continue; }
    const r=planOf(f,spec); if(r.skip) { if(r.skip!=='no assembly') skipped.push({file:f,why:r.skip}); } else moves.push(r); }
  const clips={}; for(const m of moves) for(const q of m.plays) for(const p of q.pics) if(!clips[p.clip]) { const C=BCLIPS[p.clip]; clips[p.clip]={src:String(C.src).split('?')[0],k:C.k,w:C.w,h:C.h,rects:C.rects}; }
  process.stdout.write(JSON.stringify({moves,skipped,clips,fxkit:!!FX}));
}
if(require.main===module) main();
module.exports={planOf};
