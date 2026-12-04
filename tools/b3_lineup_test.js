// tools/b3_lineup_test.js: the family's standing spots on the battle screen (b3StoryFormation in engine/b3-book.js, lineup2).
// No screen: it reads the lineup's own constants and function out of the engine file and checks every party and every Front and Back setting.
//
// Usage (repo root):  node tools/b3_lineup_test.js          prints FAILS: [] when all pass (tools/smoke.py runs it)
//                     node tools/b3_lineup_test.js --table  also prints each lineup: who stands where and how much of each box shows
//
// A member's "box" is the figure's width and height on the field. "Shows" is the share of the box no member standing in front (lower feet) covers.
// The painted figure fills less than its box, so what the eye sees is a little more than these numbers.
//   L1  every box stays on the family's ground (left..right) and every pair of feet inside its depth (top..bottom)
//   L2  every member's box shows at least 55%; in a party all in one row at least 70% (b3famsize: four tall adults in one row end at 70%)
//   L3  the top 30% of every box (the head) shows at least 55%
//   L4  each row is one slanted line: in party order every member stands to the right of, and not above, the one before
//   L5  every Back row member stands to the right of every Front row member
//   L6  no member stands directly in front of another: two members' centres are never under 10 px apart sideways
'use strict';
const fs=require('fs'),path=require('path'),vm=require('vm');
const src=fs.readFileSync(path.join(path.dirname(__dirname),'engine','b3-book.js'),'utf8');
const take=re=>{ const m=src.match(re); if(!m) { console.log('FAILS: ["the lineup code was not found in engine/b3-book.js: '+re+'"]'); process.exit(1); } return m[0]; };
const code=[take(/^const B3_GROW=[^;]*;/m),take(/^const B3SB_FAM_H=\{[^}]*\};/m),take(/^const B3SB_FAM_W=\{[^}]*\};/m),take(/^const B3SB_LINE=\{[^}]*\};/m),take(/^function b3StoryFormation\(P\) \{[\s\S]*?\n\}/m)].join('\n');
const ctx=vm.createContext({Math}); vm.runInContext(code+'\nthis.T={b3StoryFormation,B3SB_FAM_H,B3SB_FAM_W,B3SB_LINE};',ctx);
const {b3StoryFormation,B3SB_FAM_H,B3SB_FAM_W,B3SB_LINE:L}=ctx.T;
const PARTIES=[['grace','tom','rose','deedee'],['grace','tom','rose','tnb'],['tom','tnb','nara'],['tom','grace','rose'],['tom','grace','rose','boppy'],['tom','amy','justin','olivia'],['tom','grace'],['tom','nara'],['tom']];
const fails=[],table=process.argv.includes('--table'),near=(a,b)=>Math.abs(a-b)<1e-6;
for(const ids of PARTIES) for(let mask=0;mask<(1<<ids.length);mask++) {
  const P=ids.map((id,i)=>({id,key:'p'+i,slot:i,row:mask>>i&1?'back':'front'}));
  if(!P.some(u=>u.row==='front')) continue;   // the rules keep at least one member in Front (b3-core.js)
  const T=b3StoryFormation(P),name=ids.map((id,i)=>id+(P[i].row==='back'?'(B)':'')).join(' '),bad=m=>fails.push(name+': '+m);
  const B=P.map(u=>{ const h=B3SB_FAM_H[u.id]||150*B3_GROW,w=h*(B3SB_FAM_W[u.id]||.4),at=T[u.key]; return {u,x:at[0]-w/2,y:at[1]-h,w,h,cx:at[0],feet:at[1]}; });
  const one=P.every(u=>u.row===P[0].row),line=[];
  for(const a of B) {
    if(a.x<L.left-.5||a.x+a.w>L.right+.5) bad('L1 '+a.u.id+' stands off the ground: '+Math.round(a.x)+' to '+Math.round(a.x+a.w));
    if(a.feet<L.top-.5||a.feet>L.bottom+.5) bad('L1 '+a.u.id+' feet at '+Math.round(a.feet));
    const front=B.filter(b=>b!==a&&(b.feet>a.feet||(near(b.feet,a.feet)&&b.u.slot>a.u.slot)));
    let n=0,c=0,hn=0,hc=0;
    for(let i=0;i<60;i++) for(let j=0;j<120;j++) { const x=a.x+(i+.5)*a.w/60,y=a.y+(j+.5)*a.h/120,cov=front.some(b=>x>=b.x&&x<b.x+b.w&&y>=b.y&&y<b.y+b.h); n++; if(cov) c++; if(j<36) { hn++; if(cov) hc++; } }
    const shows=1-c/n,head=1-hc/hn; line.push(a.u.id+(a.u.row==='back'?'(B)':'')+' '+Math.round(a.cx)+','+Math.round(a.feet)+' '+Math.round(shows*100)+'%');
    if(shows<(one?.70:.55)) bad('L2 '+a.u.id+' shows only '+Math.round(shows*100)+'%');
    if(head<.55) bad('L3 the head of '+a.u.id+' shows only '+Math.round(head*100)+'%');
  }
  for(const r of ['front','back']) { const R=B.filter(b=>b.u.row===r); for(let i=1;i<R.length;i++) if(!(R[i].cx>R[i-1].cx&&R[i].feet>=R[i-1].feet)) bad('L4 the '+r+' row is not one slanted line at '+R[i].u.id); }
  for(const f of B.filter(b=>b.u.row==='front')) for(const k of B.filter(b=>b.u.row==='back')) if(!(k.cx>f.cx)) bad('L5 '+k.u.id+' (Back) does not stand right of '+f.u.id+' (Front)');
  for(let i=0;i<B.length;i++) for(let j=i+1;j<B.length;j++) if(Math.abs(B[i].cx-B[j].cx)<10) bad('L6 '+B[i].u.id+' and '+B[j].u.id+' stand '+Math.round(Math.abs(B[i].cx-B[j].cx))+' px apart sideways');
  if(table) console.log(line.join(' | '));
}
// L7 (b3famsize): every B3_CAST member has a height and a width share of their own (the fallback is a stand-in, not a size)
{ const ids=new Set(); for(const f of fs.readdirSync(path.join(path.dirname(__dirname),'data'))) if(/\.js$/.test(f)) for(const m of fs.readFileSync(path.join(path.dirname(__dirname),'data',f),'utf8').matchAll(/B3_CAST\.([a-z_]+)\s*=/g)) ids.add(m[1]);
  for(const id of ids) { if(!B3SB_FAM_H[id]) fails.push('L7 '+id+' has no height in B3SB_FAM_H'); if(!B3SB_FAM_W[id]) fails.push('L7 '+id+' has no width in B3SB_FAM_W'); }
  if(ids.size<10) fails.push('L7 only '+ids.size+' cast members found'); }
console.log('FAILS: '+JSON.stringify(fails));
process.exit(fails.length?1:0);
