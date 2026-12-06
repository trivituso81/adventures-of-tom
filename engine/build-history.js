// Build label and build history (buildlog1, Tom 2026-11-14; redesigned in builds1, plan claude/builds-plan.md).
// The label ("build <name>, <day and time>") sits on the welcome screen (top left) and in the menu (under Time and Coins).
// Tapping either opens BUILDS: a status strip (this phone's build and how many newer builds are live), a search box,
// the last 7 days grouped by day (today open, other days closed, housekeeping hidden), a marker where this phone is,
// and a detail sheet on a tap. Builds of one board card on one day are one row with "+N earlier tries".
// Data: BUILD_HISTORY in data/build-history.js (tools/build_history.py, called by bump_tags.py on every push): tag, at, what,
// and card / theme / kind when they apply. The panel also asks the server for the newest list (cache:'no-store'), so it can
// say when this phone is behind. Card titles and "what to check" come from the board (builds2, plan 3.3 and 3.5): the live file from GitHub when
// it can be read (the saved token is used when there is one), else the site copy. builds2 also reads the pushed list (the same file on main,
// through the GitHub contents API) so a build that is pushed but not on the site yet shows PUBLISHING, and the last publish run, so a
// failed publish is named. In the works lists what is being built, queued and waiting on Tom's test, read from the board.
// builds3: builds older than 7 days are not in BUILD_HISTORY. They are in data/build-archive/<YYYY-MM>.json (index.json lists the months);
// the Archive view and a typed search read them (buildArchiveLoad), never before. Archive groups them by month, then by day. Search covers
// Recent and Archive together: build name, sentence, theme, card title and the day ("nov 14", "11-14"). The same script draws the screen as its own
// page, builds.html (BUILDLOG.page: no close button, always open; this phone's build comes from localStorage 'aot-build', saved by the game at boot).
// bcc2 (Build Command Center P1, claude/build-command-center/20-overview.md): four tabs, Overview (default), Pipeline, My Tests and History. History is
// the old Recent list with the Archive months under it; Pipeline is the old In the works without its test group, which is My Tests. Every number the
// screen shows comes from buildCounts() with its scope written next to it. A typed search switches to History and clearing it returns to the tab it left.

const BUILDLOG={open:false,fresh:null,el:null,q:'',days:null,tries:{},sheet:null,board:null,recentDays:7,
  view:'overview',prevView:null,prevTop:0,fsheet:false,f:{theme:[],status:[],house:false},gh:'idle',pushed:null,fail:null,boardState:'idle',checkedAt:0,busy:0,updatedAt:0,gopen:{},gmore:{},memo:null,page:false,arch:null,archState:'idle',amonths:{},adays:{},
  sync:{okAt:0,failAt:0,fail:false},polledAt:0,freshSig:'',sig:null,changed:{}};
const BUILD_REPO='trivituso81/adventures-of-tom', BUILD_THEMES=['Story and Dialogue','Tools','Voice Clips','Game Shell','Battle System','Battle Animations','Areas','Characters','Project Ops','No theme'];
const BUILD_ASKS=['play','pictures','animations','voice','script','decide','setup'];   // the Tom cards that are a test or a look

// The live list (what the site serves) is buildRows. The list the screen shows is buildAllRows: the builds pushed to main that the site does
// not have yet (PUBLISHING) on top of it. A memo keeps one render from sorting 500 rows for every row; every change of data clears it.
function buildMemo() {
  if(BUILDLOG.memo) return BUILDLOG.memo;
  const live=(BUILDLOG.fresh||(typeof BUILD_HISTORY!=='undefined'?BUILD_HISTORY:[])).slice().sort((a,b)=>new Date(b.at)-new Date(a.at));
  const liveTags=new Set(live.map(r=>r.tag)), pub=new Set(), extra=[];
  for(const r of (BUILDLOG.pushed||[])) if(!liveTags.has(r.tag)&&!pub.has(r.tag)) { pub.add(r.tag); extra.push(r); }
  extra.sort((a,b)=>new Date(b.at)-new Date(a.at));
  const idx={}; live.forEach((r,i)=>{ idx[r.tag]=i; });
  const arch=(BUILDLOG.arch||[]).filter(r=>!liveTags.has(r.tag)&&!pub.has(r.tag)).sort((a,b)=>new Date(b.at)-new Date(a.at));
  return BUILDLOG.memo={live,all:extra.concat(live,arch),pub,idx,mineIdx:idx[buildMine()]==null?-1:idx[buildMine()]};
}
function buildInvalidate() { BUILDLOG.memo=null; }
function buildRows() { return buildMemo().live; }
function buildAllRows() { return buildMemo().all; }
function buildDayKey(d) { return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0'); }
function buildTime(d) { return d.toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit'}); }
function buildDateTime(d) { return d.toLocaleDateString('en-US',{month:'short',day:'numeric'})+', '+buildTime(d); }
function buildDayName(key) {
  const p=key.split('-').map(Number), d=new Date(p[0],p[1]-1,p[2]), now=new Date(), y=new Date(now.getFullYear(),now.getMonth(),now.getDate()-1);
  const s=d.toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric'});
  return key===buildDayKey(now)?'Today, '+s:key===buildDayKey(y)?'Yesterday, '+s:s;
}
function buildEntry(tag) { return buildAllRows().find(r=>r.tag===tag)||null; }
// " , Nov 14, 8:51 AM" for the label; empty when the build has no entry yet.
function buildWhenLabel(tag) {
  const e=buildEntry(tag); if(!e) return '';
  return ', '+buildDateTime(new Date(e.at));
}

// A tap that works on the iPhone home-screen app (acts on touchend, like the menu button) and with a mouse.
function buildHistoryWire(el) {
  let touched=0;
  el.addEventListener('touchstart',e=>{ e.stopPropagation(); },{passive:true});
  el.addEventListener('touchend',e=>{ e.preventDefault(); e.stopPropagation(); touched=Date.now(); buildHistoryOpen(); });
  el.addEventListener('pointerdown',e=>e.stopPropagation());
  el.addEventListener('click',e=>{ e.preventDefault(); e.stopPropagation(); if(Date.now()-touched>600) buildHistoryOpen(); });
}

function buildEsc(s) { return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }
// Escapes text and wraps every search word in <mark>.
function buildMark(text,words) {
  text=String(text==null?'':text); if(!words.length) return buildEsc(text);
  const re=new RegExp('('+words.map(w=>w.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('|')+')','gi');
  return text.split(re).map((p,i)=>i%2?'<mark>'+buildEsc(p)+'</mark>':buildEsc(p)).join('');
}
// The search words, and the days named in it ("nov 14", "11-14", "2026-11-14"), which are matched against the build's own day, not as words.
const BUILD_MON=['jan','feb','mar','apr','may','jun','jul','aug','sep','oct','nov','dec'];
function buildQuery() {
  let q=BUILDLOG.q.toLowerCase(); const days=[];
  q=q.replace(/\b(\d{4})-(\d{1,2})-(\d{1,2})\b/g,(m,y,a,b)=>{ days.push(y+'-'+String(a).padStart(2,'0')+'-'+String(b).padStart(2,'0')); return ' '; });
  q=q.replace(/\b(\d{1,2})-(\d{1,2})\b/g,(m,a,b)=>{ days.push(String(a).padStart(2,'0')+'-'+String(b).padStart(2,'0')); return ' '; });
  q=q.replace(/\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2})\b/g,(m,a,b)=>{ days.push(String(BUILD_MON.indexOf(a)+1).padStart(2,'0')+'-'+String(b).padStart(2,'0')); return ' '; });
  return {words:q.split(/\s+/).filter(Boolean),days};
}
function buildWords() { return buildQuery().words; }
function buildDayStr(r) { const k=buildDayKey(new Date(r.at)); return k.slice(5); }   // "11-14", this phone's day
function buildHay(r) {
  const b=BUILDLOG.board&&r.card?BUILDLOG.board.cards.find(c=>c.id===r.card):null;
  return ((r.tag||'')+' '+(r.what||'')+' '+(r.theme||'')+' '+(b?b.title||'':'')).toLowerCase();
}
function buildMatch(r,qy) {
  if(qy.days.length) { const k=buildDayKey(new Date(r.at)); if(!qy.days.some(d=>d.length>5?d===k:d===k.slice(5))) return false; }
  if(!qy.words.length) return true;
  const h=buildHay(r); return qy.words.every(w=>h.includes(w));
}
function buildMine() { return typeof BUILD_TAG!=='undefined'?BUILD_TAG:(BUILDLOG.page?buildLs('aot-build'):''); }

// Tries of one card: a fix card's tries (c-fix-x, c-fix-x-2, c-fix-x-3) share one family; parts of one build share their card.
function buildFamily(r) {
  if(!r.card) return 't:'+r.tag;
  return /^c-fix-/.test(r.card)?r.card.replace(/-\d+$/,''):r.card;
}
// One day's builds as groups, newest first: {head, older:[...]}. This phone's build always starts a group, so a newer try of the
// same card is never folded in with it and the marker can sit directly above it.
function buildGroups(rows,mine) {
  const groups=[], open={};
  for(const r of rows) {
    const f=buildFamily(r), g=open[f];
    if(g&&r.tag!==mine) g.older.push(r);
    else { const n={head:r,older:[]}; groups.push(n); open[f]=n; }
  }
  return groups;
}
// The open Tom card a build hands to (a test or a look), when there is one. Needs the board.
function buildTestCard(r) {
  const i=buildCardInfo(r); return i&&i.tom?i.tom:null;
}
// Status of one build (plan 3.3): pub (pushed, not on the site), newer (live and newer than this phone), test (a Tom card is open for it).
function buildStat(r) {
  const m=buildMemo(), pub=m.pub.has(r.tag), i=m.idx[r.tag];
  return {pub,newer:!pub&&m.mineIdx>=0&&i!=null&&i<m.mineIdx,test:!!buildTestCard(r)};
}
function buildFilterPass(r) {
  const f=BUILDLOG.f;
  if(f.theme.length&&!f.theme.includes(r.theme||'No theme')) return false;
  if(f.status.length) {
    const s=buildStat(r);
    if(!f.status.some(k=>k==='pub'?s.pub:k==='live'?(!s.pub&&s.newer):k==='phone'?(!s.pub&&!s.newer):s.test)) return false;
  }
  return true;
}
function buildFilterCount() { const f=BUILDLOG.f; return f.theme.length+f.status.length+(f.house?1:0); }
function buildIsHouse(r,mine) { return r.kind==='house'&&r.tag!==mine; }   // the build this phone runs is never hidden

// bcc1 (Build Command Center P0, claude/build-command-center/10-live-status.md): the header always names the LIVE build (the newest row of the
// list the site itself serves, which is only written when a publish has finished: never guessed from a build being made or from this phone's
// version) and THIS PHONE's build, and says in words, not color alone, whether the phone is up to date, has an update available, or is unknown
// (its build is not in the list). A third line says how fresh the data is: live sync, stale, or offline. Refreshing never reloads the game:
// only the UPDATE GAME button does.
function buildLive() { const r=buildRows(); return r.length?r[0].tag:''; }
function buildDeviceState() {   // 'ok' (newest), 'update' (newer builds are live) or 'unknown' (no list, no phone build, or the phone's build is not in the list)
  const m=buildMemo(), mine=buildMine();
  if(!m.live.length||!mine||m.mineIdx<0) return 'unknown';
  return m.mineIdx>0?'update':'ok';
}
// checking: nothing read yet. live: the last read worked and is recent. stale: the last read worked but is older than BUILD_STALE (timers were
// paused, e.g. the app was in the background). offline: the last read failed or the browser says it is offline.
function buildSyncState() {
  const s=BUILDLOG.sync;
  if(s.fail||(typeof navigator!=='undefined'&&navigator.onLine===false)) return 'offline';
  if(!s.okAt) return 'checking';
  return Date.now()-s.okAt>BUILD_STALE?'stale':'live';
}
function buildSyncHtml() {
  const st=buildSyncState(), t=BUILDLOG.sync.okAt?buildTimeSec(new Date(BUILDLOG.sync.okAt)):'';
  const txt={checking:'Checking the site&hellip;',live:'Live sync. Last updated '+t+'.',stale:'Not updated since '+t+'. Checking again.',
    offline:(t?'Offline. Last synced '+t+'.':'Offline. Not synced yet.')+' Trying again every '+(BUILD_POLL/1000)+' seconds.'}[st];
  return '<div class="bl-st4 '+st+'" data-sync="'+st+'"><span class="bl-dot" aria-hidden="true"></span><span>'+txt+'</span></div>';
}
function buildTimeSec(d) { return d.toLocaleTimeString('en-US',{hour:'numeric',minute:'2-digit',second:'2-digit'}); }
function buildStatusHtml() {
  const rows=buildRows(), m=buildMemo(), mine=buildMine(), idx=m.mineIdx, newer=idx>0?idx:0, np=m.pub.size, dev=buildDeviceState(), live=buildLive();
  let line;
  if(!rows.length||!mine) line='';
  else if(idx<0) line='This build is not in the list yet.';
  else if(!newer) line=np?'The newest live build.':'The newest build.';
  else line=newer+(newer===1?' newer build is live.':' newer builds are live.');
  if(np) line+=' '+np+(newer?(np===1?' more is publishing.':' more are publishing.'):(np===1?' build is publishing.':' builds are publishing.'));
  const fail=BUILDLOG.fail?'<div class="bl-st3">The last publish failed at '+buildEsc(buildTime(new Date(BUILDLOG.fail)))+'.</div>':'';
  const no=BUILDLOG.gh==='fail'?'<div class="bl-st3 dim">Could not check GitHub.</div>':'';
  const word={ok:'Up to date',update:'Update available',unknown:'Unknown'}[dev];
  const liveLine='<div class="bl-st0">Live now: '+(live?'<b>'+buildEsc(live)+'</b>':'<span class="dim">not known yet</span>')+'</div>';
  const phone=mine?'<div class="bl-st1">This phone: <b>'+buildEsc(mine)+'</b> <span class="bl-dev '+dev+'">'+word+'</span></div>':'<div class="bl-st1">Open the game once on this phone. <span class="bl-dev unknown">Unknown</span></div>';
  return '<div class="bl-st" data-act="check">'+liveLine+phone+(line?'<div class="bl-st2">'+buildEsc(line.trim())+'</div>':'')+buildSyncHtml()+fail+no+'</div>'+
    (newer?'<button type="button" class="bl-reload" data-act="reload">UPDATE GAME</button>':'');
}

// The build name as a pill (buildpill1): the same pill style as the status chips, colored by the build's status
// (pub purple, test red, live green; Being built amber and Queued grey on the In the works tab).
function buildNamePill(text,cls,w) { return '<span class="bl-chip bl-name '+cls+'">'+(w?buildMark(text,w):buildEsc(text))+'</span>'; }
function buildNameClass(r) { const s=buildStat(r); return s.pub?'pub':s.test?'test':'live'; }
function buildChips(r) {
  const s=buildStat(r); let h='';
  if(s.pub) h+='<span class="bl-chip pub">PUBLISHING</span>'; else if(s.newer) h+='<span class="bl-chip live">LIVE, RELOAD</span>';
  if(s.test) h+='<span class="bl-chip test">YOUR TEST</span>';
  return h?'<span class="bl-chips">'+h+'</span>':'';
}
function buildRowHtml(r,opt) {
  const d=new Date(r.at), mine=buildMine(), w=opt.words||[];
  const meta=[]; if(r.theme) meta.push(buildMark(r.theme,w)); meta.push(buildEsc(opt.dateTime?buildDateTime(d):buildTime(d)));
  const main='<div class="bl-row'+(r.tag===mine?' mine':'')+(opt.sub?' sub':'')+(buildIsNew(r.tag)?' bl-new':'')+'" role="button" tabindex="0" data-act="sheet" data-tag="'+buildEsc(r.tag)+'">'+
    buildNamePill(r.tag,buildNameClass(r),w)+buildChips(r)+'<span class="bl-what">'+buildMark(r.what||r.tag,w)+'</span>'+
    '<span class="bl-meta">'+meta.join(' &middot; ')+'</span>';
  let tries='';
  if(opt.older&&opt.older.length) {
    const n=opt.older.length, k=opt.key, on=!!BUILDLOG.tries[k];
    tries='<button type="button" class="bl-tries" data-act="tries" data-key="'+buildEsc(k)+'" aria-expanded="'+on+'">+'+n+' earlier '+(n===1?'try':'tries')+' on this card'+(on?' &#9650;':' &#9662;')+'</button>';
  }
  return main+tries+'</div>'+(opt.older&&opt.older.length&&BUILDLOG.tries[opt.key]?opt.older.map(o=>buildRowHtml(o,{sub:true,words:w})).join(''):'');
}

function buildListHtml() {
  if(BUILDLOG.view==='overview') return buildOverviewHtml();
  if(BUILDLOG.view==='pipeline') return buildWorksHtml();
  if(BUILDLOG.view==='tests') return buildTestsHtml();
  const qy=buildQuery(), words=qy.words;
  if(words.length||qy.days.length) {   // search: one flat list over Recent and Archive, newest first (the filters apply to it too)
    const rows=buildAllRows();
    const wait=BUILDLOG.archState==='busy'?'<div class="bl-count dim">Still reading the older builds...</div>':BUILDLOG.archState==='fail'?'<div class="bl-count dim">Could not read the older builds.<button type="button" class="bl-link" data-act="archload">Try again</button></div>':'';
    const hit=rows.filter(r=>buildMatch(r,qy)&&buildFilterPass(r));
    if(!hit.length) return wait+'<div class="bl-empty">No builds match.<button type="button" class="bl-clear" data-act="clear">Clear search</button></div>';
    return '<div class="bl-count">'+hit.length+(hit.length===1?' build':' builds')+'</div>'+wait+hit.map(r=>buildRowHtml(r,{dateTime:true,words})).join('');
  }
  return buildRecentHtml()+'<div class="bl-sech" data-sec="older"><span>OLDER THAN '+BUILDLOG.recentDays+' DAYS</span></div>'+buildArchiveHtml();   // History: the last 7 days by day, then the archive months under them
}
// The last 7 days by day (the old Recent tab).
function buildRecentHtml() {
  const rows=buildAllRows(), mine=buildMine();
  const cut=Date.now()-BUILDLOG.recentDays*864e5, recent=rows.filter(r=>(new Date(r.at).getTime()>=cut||r.tag===mine)&&(r.tag===mine||buildFilterPass(r)));
  const days=[]; for(const r of recent){ const k=buildDayKey(new Date(r.at)); if(!days.includes(k)) days.push(k); }   // newest day first
  if(!days.length) return '<div class="bl-empty">'+(buildFilterCount()?'No builds match.<button type="button" class="bl-clear" data-act="fclear">Clear filters</button>':'No builds in the last '+BUILDLOG.recentDays+' days.')+'</div>';
  const today=buildDayKey(new Date());
  if(!BUILDLOG.days) {
    const withBuilds=days.find(k=>recent.some(r=>buildDayKey(new Date(r.at))===k&&(BUILDLOG.f.house||!buildIsHouse(r,mine))));
    BUILDLOG.days={}; BUILDLOG.days[days.includes(today)?today:(withBuilds||days[0])]=true;
  }
  let out='';
  for(const k of days) {
    const all=recent.filter(r=>buildDayKey(new Date(r.at))===k);
    const hidden=BUILDLOG.f.house?[]:all.filter(r=>buildIsHouse(r,mine)), shown=all.filter(r=>!hidden.includes(r));
    const on=!!BUILDLOG.days[k], hasMe=all.some(r=>r.tag===mine);
    const cnt=shown.length+(shown.length===1?' build':' builds')+(hidden.length?', '+hidden.length+' housekeeping hidden':'');
    out+='<button type="button" class="bl-dayhead" data-act="day" data-day="'+k+'" aria-expanded="'+on+'"><span>'+buildEsc(buildDayName(k).toUpperCase())+(hasMe&&!on?' &middot; THIS PHONE':'')+'</span><span class="bl-dc">'+buildEsc(cnt)+' '+(on?'&#9662;':'&#9656;')+'</span></button>';
    if(!on) continue;
    if(!shown.length) { out+='<div class="bl-empty small">Only housekeeping builds this day.</div>'; continue; }
    for(const g of buildGroups(shown,mine)) {
      if(g.head.tag===mine) out+='<div class="bl-marker"><span>THIS PHONE IS HERE</span></div>';
      out+=buildRowHtml(g.head,{older:g.older,key:k+'|'+buildFamily(g.head)+'|'+g.head.tag});
    }
  }
  return out;
}

// ---- Archive (plan 3.7): builds older than 7 days, by month, then by day. Read only when Archive is opened or a search is typed.
function buildArchiveLoad(force) {
  if(!force&&(BUILDLOG.archState==='busy'||BUILDLOG.archState==='ok')) return;
  BUILDLOG.archState='busy'; if(BUILDLOG.open) buildRenderList();
  const get=u=>fetch(u,{cache:'no-cache'}).then(r=>{ if(!r.ok) throw new Error(u+' '+r.status); return r.json(); });
  get('data/build-archive/index.json').then(ix=>Promise.all((ix.months||[]).map(m=>get('data/build-archive/'+m.month+'.json'))))
    .then(parts=>{ BUILDLOG.arch=[].concat.apply([],parts); BUILDLOG.archState='ok'; })
    .catch(()=>{ BUILDLOG.archState='fail'; }).then(buildRefresh);
}
function buildMonthName(m) { const p=m.split('-').map(Number); return new Date(p[0],p[1]-1,1).toLocaleDateString('en-US',{month:'long',year:'numeric'}); }
function buildArchiveHtml() {
  const st=BUILDLOG.archState;
  if(st==='fail') return '<div class="bl-empty">Could not read the archive.<button type="button" class="bl-clear" data-act="archload">Try again</button></div>';
  if(st!=='ok') return '<div class="bl-empty">Reading the archive...</div>';
  const mine=buildMine(), cut=Date.now()-BUILDLOG.recentDays*864e5;
  const rows=buildAllRows().filter(r=>new Date(r.at).getTime()<cut&&buildFilterPass(r));
  if(!rows.length) return '<div class="bl-empty">'+(buildFilterCount()?'No builds match.<button type="button" class="bl-clear" data-act="fclear">Clear filters</button>':'No builds older than '+BUILDLOG.recentDays+' days.')+'</div>';
  const months=[], by={};
  for(const r of rows) { const k=buildDayKey(new Date(r.at)), m=k.slice(0,7); if(!by[m]) { by[m]={days:[],rows:{}}; months.push(m); } if(!by[m].rows[k]) { by[m].rows[k]=[]; by[m].days.push(k); } by[m].rows[k].push(r); }
  let out=''; BUILDLOG.newestMonth=months[0];
  months.forEach((m,mi)=>{
    const g=by[m], on=BUILDLOG.amonths[m]==null?mi===0:BUILDLOG.amonths[m];
    const vis=g.days.reduce((n,k)=>n+g.rows[k].filter(r=>BUILDLOG.f.house||!buildIsHouse(r,mine)).length,0);
    out+='<button type="button" class="bl-dayhead bl-mh" data-act="month" data-month="'+m+'" aria-expanded="'+on+'"><span>'+buildEsc(buildMonthName(m).toUpperCase())+'</span><span class="bl-dc">'+vis+(vis===1?' build':' builds')+' '+(on?'&#9662;':'&#9656;')+'</span></button>';
    if(!on) return;
    for(const k of g.days) {
      const all=g.rows[k], hidden=BUILDLOG.f.house?[]:all.filter(r=>buildIsHouse(r,mine)), shown=all.filter(r=>!hidden.includes(r)), don=!!BUILDLOG.adays[k];
      const cnt=shown.length+(shown.length===1?' build':' builds')+(hidden.length?', '+hidden.length+' housekeeping hidden':'');
      out+='<button type="button" class="bl-dayhead bl-dh2" data-act="aday" data-day="'+k+'" aria-expanded="'+don+'"><span>'+buildEsc(buildDayName(k).toUpperCase())+'</span><span class="bl-dc">'+buildEsc(cnt)+' '+(don?'&#9662;':'&#9656;')+'</span></button>';
      if(!don) continue;
      if(!shown.length) { out+='<div class="bl-empty small">Only housekeeping builds this day.</div>'; continue; }
      for(const gr of buildGroups(shown,mine)) out+=buildRowHtml(gr.head,{older:gr.older,key:'a|'+k+'|'+buildFamily(gr.head)+'|'+gr.head.tag});
    }
  });
  return out;
}

function buildRenderStatus() { const s=BUILDLOG.el&&BUILDLOG.el.querySelector('.bl-status'); if(s) { BUILDLOG.stHtml=buildStatusHtml(); s.innerHTML=BUILDLOG.stHtml; } buildRenderChrome(); }
// The parts around the list that depend on the data: the view buttons (with the In the works count), the Filters button, the chips of applied filters.
function buildRenderChrome() {
  const el=BUILDLOG.el; if(!el) return;
  const v=el.querySelector('.bl-views'); if(v) v.innerHTML=buildViewsHtml();
  const f=el.querySelector('.bl-find'); if(f) { const b=f.querySelector('.bl-fbtn'); if(b) b.textContent=buildFilterCount()?'Filters '+buildFilterCount():'Filters'; const c=f.querySelector('.bl-fchips'); if(c) c.innerHTML=buildChipsHtml(); }
}
function buildViewsHtml() {
  const c=buildCounts(), sc=c.scope;
  const tabs=[['overview','Overview',0,''],['pipeline','Pipeline',c.building+c.publishing,'building or publishing'],['tests','My Tests',c.tests,sc.tests],['history','History',0,'']];
  return tabs.map(t=>'<button type="button" data-act="view" data-view="'+t[0]+'" aria-pressed="'+(BUILDLOG.view===t[0])+'"'+(t[2]?' aria-label="'+t[1]+', '+t[2]+' '+buildEsc(t[3])+'" title="'+t[2]+' '+buildEsc(t[3])+'"':'')+'>'+t[1]+(t[2]?' <span class="bl-n">'+t[2]+'</span>':'')+'</button>').join('');
}
function buildChipsHtml() {
  const f=BUILDLOG.f, names={pub:'Publishing',live:'Live, not on this phone',phone:'On this phone',test:'Your test'}; let h='';
  for(const t of f.theme) h+='<button type="button" class="bl-fc" data-act="fremove" data-k="theme" data-v="'+buildEsc(t)+'">'+buildEsc(t)+' &#10005;</button>';
  for(const t of f.status) h+='<button type="button" class="bl-fc" data-act="fremove" data-k="status" data-v="'+t+'">'+names[t]+' &#10005;</button>';
  if(f.house) h+='<button type="button" class="bl-fc" data-act="fremove" data-k="house" data-v="">Housekeeping shown &#10005;</button>';
  if(buildFilterCount()>1) h+='<button type="button" class="bl-fc clear" data-act="fclear">Clear all</button>';
  return h;
}
function buildRenderList() {
  const l=BUILDLOG.el&&BUILDLOG.el.querySelector('.bl-list'); if(!l) return;
  const top=l.scrollTop; l.innerHTML=buildListHtml(); l.scrollTop=top;
}

// ---- In the works (plan 3.5), read from the board
function buildBoardCards(kind) {
  const b=BUILDLOG.board; if(!b||!b.cards) return [];
  const ok=c=>!c.backlog&&c.col!=='done';
  if(kind==='built') return b.cards.filter(c=>c.lane==='claude'&&c.col==='prog'&&ok(c));
  if(kind==='queued') return b.cards.filter(c=>c.lane==='claude'&&c.col==='up'&&ok(c));
  if(kind==='blocked') return b.cards.filter(c=>c.lane==='claude'&&c.col==='wait'&&ok(c));   // bcc3: a Claude card that waits is blocked, not queued
  return b.cards.filter(c=>c.lane==='tom'&&c.col!=='wait'&&ok(c)&&BUILD_ASKS.includes(c.ask));   // test: the Tom cards that are a test or a look
}
function buildWhen(iso) {
  const d=new Date(iso); if(!iso||isNaN(d)) return '';
  return buildDayKey(d)===buildDayKey(new Date())?buildTime(d):buildDateTime(d);
}
function buildStarted(c) {
  let at=c.started_at;
  if(!at) { const h=(c.history||[]).filter(x=>x.at&&/start/i.test(x.t||'')); if(h.length) at=h[h.length-1].at; }
  return buildWhen(at);
}
function buildHands(x,id) { return x.lane==='claude'&&x.tag&&(Array.isArray(x.after)?x.after.includes(id):x.after===id); }   // a Claude card hands to a Tom card by `after` (one id, or a list of ids)
function buildHanders(c) {   // the Claude cards that hand to a Tom card, shipped ones oldest first
  const mk=BUILDLOG.board.cards.filter(x=>buildHands(x,c.id));
  return mk.filter(x=>x.col==='done').sort((a,b)=>String(a.done||'').localeCompare(String(b.done||''))).concat(mk.filter(x=>x.col!=='done'));
}
function buildTomBuild(c) {   // the build a Tom card is about: the tag of the newest shipped Claude card that hands to it (same rule as board.html buildOf), else its own build
  const mk=buildHanders(c), sh=mk.filter(x=>x.col==='done');
  if(sh.length) return sh[sh.length-1].tag;
  return c.build||(mk.length?mk[mk.length-1].tag:'');
}
// bcc2 (decision D8): the one counting function. Every number the screen shows comes from here, and each key carries the sentence that says what it counts
// (invariant I7: a count is written next to its scope, and equals the rows listed under it). boardReady is false until the board has been read, so a screen
// can say "Reading the board..." instead of showing a zero it does not know. Publishing and failed come from GitHub (the pushed list and the last publish
// run), so when that list was not read the scope says so and the count is 0. needsYou is the My Tests count for now.
function buildCounts() {
  const m=buildMemo(), ready=!!(BUILDLOG.board&&BUILDLOG.board.cards), pushed=!!BUILDLOG.pushed;
  const blocked=buildBoardCards('blocked').length;
  const c={building:buildBoardCards('built').length,queued:buildBoardCards('queued').length,blocked:blocked,publishing:m.pub.size,failed:(BUILDLOG.fail?1:0)+blocked,tests:buildBoardCards('test').length,boardReady:ready};
  c.needsYou=c.tests;
  c.scope={building:'building now',queued:'queued',publishing:pushed?'publishing':'publishing, from the GitHub list (not read)',
    failed:'need attention (a failed publish and cards that wait)',blocked:'cards that wait',tests:'waiting on you',needsYou:'waiting on you'};
  return c;
}
function buildWorksCount() { const c=buildCounts(); return c.publishing+c.building+c.tests; }
// opt: scope (the words written after the count, I7), limit (rows shown before the more button, default 3), all (the button says "Show all N").
function buildWorksGroup(key,title,rows,openDefault,opt) {
  opt=opt||{}; const lim=opt.limit||3;
  const on=BUILDLOG.gopen[key]==null?openDefault:BUILDLOG.gopen[key], more=!!BUILDLOG.gmore[key], n=rows.length;
  let h='<button type="button" class="bl-dayhead bl-gh" data-act="group" data-g="'+key+'" aria-expanded="'+on+'"><span>'+buildEsc(title.toUpperCase())+'</span><span class="bl-dc">'+n+' '+(on?'&#9662;':'&#9656;')+'</span>'+(opt.scope?'<span class="bl-gs">'+n+' '+buildEsc(opt.scope)+'</span>':'')+'</button>';
  if(!on) return h;
  if(!n) return h+'<div class="bl-empty small">Nothing here.</div>';
  const shown=more?rows:rows.slice(0,lim);
  h+=shown.join('');
  if(n>lim) h+='<button type="button" class="bl-more" data-act="more" data-g="'+key+'">'+(more?'Show fewer':opt.all?'Show all '+n+' &#9662;':(n-lim)+' more &#9662;')+'</button>';
  return h;
}
// bcc3 (I8): elapsed time in words from a stored start time only; empty when the time is missing, in the future or not a date.
function buildElapsed(iso) {
  const t=new Date(iso).getTime(); if(!iso||isNaN(t)) return '';
  const m=Math.floor((Date.now()-t)/60000); if(m<0) return '';
  if(m<1) return 'under 1 min';
  return m<60?m+' min':Math.floor(m/60)+' h'+(m%60?' '+(m%60)+' min':'');
}
// The rows of the Pipeline, My Tests and Overview screens. Each returns html strings, so the three screens list the same rows the same way.
function buildCardRow(c,tag,meta,chip) { return '<a class="bl-row" href="board.html?card='+encodeURIComponent(c.id)+'">'+buildNamePill(tag||'no build name yet',tag?chip[0]:'queue')+(chip?'<span class="bl-chips"><span class="bl-chip '+chip[0]+'">'+chip[1]+'</span></span>':'')+'<span class="bl-what">'+buildEsc(c.title||c.id)+'</span><span class="bl-meta">'+meta.map(buildEsc).join(' &middot; ')+'</span></a>'; }
function buildBoardMsg() {   // empty when the board is read
  if(BUILDLOG.board) return '';
  return BUILDLOG.boardState==='fail'?'<div class="bl-empty">Could not read the board.<button type="button" class="bl-clear" data-act="check">Try again</button></div>':'<div class="bl-empty">Reading the board...</div>';
}
function buildPubRows() { const m=buildMemo(); return buildAllRows().filter(r=>m.pub.has(r.tag)).map(r=>'<div class="bl-row" role="button" tabindex="0" data-act="sheet" data-tag="'+buildEsc(r.tag)+'">'+buildNamePill(r.tag,'pub')+'<span class="bl-chips"><span class="bl-chip pub">PUBLISHING</span></span><span class="bl-what">'+buildEsc(r.what||r.tag)+'</span><span class="bl-meta">pushed '+buildEsc(buildWhen(r.at))+(buildElapsed(r.at)?' &middot; publishing '+buildEsc(buildElapsed(r.at)):'')+'</span></div>'); }
function buildBuiltRows() { return buildBoardCards('built').sort((x,y)=>String(y.started_at||'').localeCompare(String(x.started_at||''))).map(c=>{ const st=buildStarted(c); return buildCardRow(c,c.tag,[c.theme||'No theme'].concat(st?['started '+st]:[]),['build','BUILDING']); }); }
function buildQueuedRows() { return buildBoardCards('queued').map(c=>buildCardRow(c,c.tag,[c.theme||'No theme','up next'],['queue','QUEUED'])); }
// Failed or blocked (bcc3): the last publish failure first (a link to the publish runs), then each Claude card that waits with who it waits on and its newest history line.
function buildFailedRows() {
  const rows=[];
  if(BUILDLOG.fail) rows.push('<a class="bl-row" href="https://github.com/trivituso81/adventures-of-tom/actions/workflows/publish.yml" target="_blank" rel="noopener">'+buildNamePill('publish','failed')+'<span class="bl-chips"><span class="bl-chip failed">FAILED</span></span><span class="bl-what">Last publish failed</span><span class="bl-meta">'+buildEsc(buildTime(new Date(BUILDLOG.fail)))+'</span></a>');
  return rows.concat(buildBoardCards('blocked').map(c=>{
    const h=(c.history||[]).filter(x=>x&&x.t), last=h.length?h[h.length-1].t:'';
    return buildCardRow(c,c.tag,[c.theme||'No theme','waiting on '+(c.waiting_on||'unknown')],['blocked','BLOCKED']).replace('</a>',(last?'<span class="bl-note">'+buildEsc(last)+'</span>':'')+'</a>');
  }));
}
// A Tom test card: the build it is about and where that build is ("still publishing", "reload first", "on this phone", or not named / not found).
function buildTestWhere(c) {
  const tag=buildTomBuild(c), e=tag?buildEntry(tag):null, s=e?buildStat(e):null;
  return {tag,where:!tag?'build not named yet':!e?'build not found':s.pub?'still publishing':s.newer?'reload first':'on this phone'};
}
function buildTestRow(c) { const w=buildTestWhere(c); return buildCardRow(c,w.tag,[w.where],['test',buildTypeLabel(c).toUpperCase()]); }
function buildTestCards() { return buildBoardCards('test').sort((x,y)=>String(y.changed||'').localeCompare(String(x.changed||''))); }   // My Tests order: newest change first
// Needs your attention: a play test whose build is on this phone first (it can be tried now), then the rest by newest change.
function buildAttentionCards() {
  const first=c=>c.ask==='play'&&buildTestWhere(c).where==='on this phone'?1:0;
  return buildTestCards().sort((x,y)=>first(y)-first(x));   // sort is stable: the newest change stays first inside each half
}
function buildWorksHtml() {   // Pipeline
  const b=BUILDLOG.board;
  const c=buildCounts(), fr=buildFailedRows();
  const h=buildWorksGroup('pub','Publishing now',buildPubRows(),true,{scope:'pushed, not on the site yet'});
  if(!b) return h+buildBoardMsg();
  return h+buildWorksGroup('built','Being built',buildBuiltRows(),true,{scope:'cards in progress'})+buildWorksGroup('queued','Queued',buildQueuedRows(),false,{scope:'cards up next',limit:5,all:true})+
    buildWorksGroup('failed','Failed or blocked',fr,fr.length>0,{scope:'need attention'});
}
// bcc4 (D10, D11): My Tests is an inbox of the open Tom cards, grouped by the feature (the Claude card that hands to the card), each typed in words.
// The only action is one link to the card on the board, where All good and Something is wrong live (I3: this file never writes).
const BUILD_TYPES={play:'Gameplay test',pictures:'Visual review',animations:'Visual review',voice:'Asset or input request',script:'Asset or input request',setup:'Asset or input request',decide:'Approval'};
function buildTypeLabel(c) { return BUILD_TYPES[c.ask]||'Request'; }
function buildFeature(c) {   // the group of a Tom card: the Claude card that hands to it (newest shipped, else the last), or Other
  const mk=buildHanders(c), sh=mk.filter(x=>x.col==='done'), f=sh.length?sh[sh.length-1]:mk[mk.length-1];
  return f?{key:f.id,title:f.title||f.id}:{key:'other',title:'Other'};
}
function buildTestGroups() {   // [{key,title,cards}]: groups newest change first (Other last); a play test whose build is on this phone first inside a group, then newest change
  const gs={}, order=[], first=c=>c.ask==='play'&&buildTestWhere(c).where==='on this phone'?1:0, chg=c=>String(c.changed||'');
  for(const c of buildTestCards()) { const f=buildFeature(c); if(!gs[f.key]) { gs[f.key]={key:f.key,title:f.title,cards:[]}; order.push(f.key); } gs[f.key].cards.push(c); }
  const out=order.map(k=>gs[k]); for(const g of out) g.cards.sort((x,y)=>first(y)-first(x)||chg(y).localeCompare(chg(x)));
  const top=g=>g.cards.reduce((m,c)=>chg(c)>m?chg(c):m,'');
  return out.sort((x,y)=>(x.key==='other')-(y.key==='other')||top(y).localeCompare(top(x)));
}
function buildTestFullRow(c) {
  const w=buildTestWhere(c), id=c.id, acc=String(c.next||''), long=acc.length>130, ex=!!BUILDLOG.gmore['a:'+id], hs=(c.history||[]).filter(x=>x&&x.t), ho=!!BUILDLOG.gopen['h:'+id];
  const hands=buildHanders(c).filter(x=>x.col==='done'), last=hands.length?hands[hands.length-1].tag:'', older=hands.slice(0,-1).map(x=>x.tag).filter(t=>t&&t!==last);
  const meta=[w.where].concat(c.ask==='decide'&&Array.isArray(c.choices)?[c.choices.length+' choices']:[],older.length?['latest build for this feature: '+last+', earlier '+older.join(', ')+' still listed']:[],c.changed?['changed '+c.changed]:[]);
  let h='<div class="bl-trow" data-card="'+buildEsc(id)+'"><div class="bl-thead">'+buildNamePill(w.tag||'build not named yet',w.tag?'test':'queue')+'<span class="bl-chips"><span class="bl-chip test">'+buildEsc(buildTypeLabel(c))+'</span></span></div>';
  h+='<span class="bl-what">'+buildEsc(c.title||id)+'</span><span class="bl-meta">'+meta.map(buildEsc).join(' &middot; ')+'</span>';
  if(acc) h+='<div class="bl-acc'+(ex?' open':'')+'">'+buildEsc(acc)+'</div>'+(long?'<button type="button" class="bl-tbtn" data-act="more" data-g="a:'+buildEsc(id)+'">'+(ex?'Show less':'Show more')+'</button>':'');
  if(hs.length) h+='<button type="button" class="bl-tbtn" data-act="group" data-g="h:'+buildEsc(id)+'" aria-expanded="'+ho+'">History ('+hs.length+') '+(ho?'&#9662;':'&#9656;')+'</button>'+(ho?'<ul class="bl-hist">'+hs.map(x=>'<li><b>'+buildEsc(x.d||'')+'</b> '+buildEsc(x.t)+'</li>').join('')+'</ul>':'');
  return h+'<a class="bl-open" href="board.html?card='+encodeURIComponent(id)+'">Open card &#9656;</a></div>';
}
function buildTestsHtml() {   // My Tests
  if(!BUILDLOG.board) return buildBoardMsg();
  const gs=buildTestGroups(); if(!gs.length) return '<div class="bl-empty small">Nothing is waiting on you.</div>';
  return gs.map(g=>buildWorksGroup('f:'+g.key,g.title,g.cards.map(buildTestFullRow),true,{limit:999})).join('');
}
// Overview (bcc2): what needs Tom, the pipeline in three numbers, what is being built, the newest live builds. Sections (a) to (c) come from the board.
function buildSec(title,count) { return '<div class="bl-sech"><span>'+buildEsc(title.toUpperCase())+'</span>'+(count?'<span class="bl-dc">'+buildEsc(count)+'</span>':'')+'</div>'; }
function buildOverviewHtml() {
  const c=buildCounts(), sc=c.scope, b=BUILDLOG.board, msg=buildBoardMsg();
  let h=buildSec('Needs your attention',b?c.needsYou+' '+sc.needsYou:'');
  if(!b) h+=msg;
  else if(!c.needsYou) h+='<div class="bl-empty small">Nothing needs you right now.</div>';
  else h+=buildAttentionCards().slice(0,3).map(buildTestRow).join('')+'<button type="button" class="bl-more" data-act="view" data-view="tests">'+c.needsYou+' in total. Open My Tests &#9656;</button>';
  h+=buildSec('Pipeline','');
  if(!b) h+=msg;
  else h+='<div class="bl-ctrs">'+[['building','building now'],['queued','queued'],['publishing','publishing']].map(k=>'<button type="button" class="bl-ctr" data-act="view" data-view="pipeline" data-count="'+k[0]+'"><b>'+c[k[0]]+'</b><span>'+buildEsc(sc[k[0]])+'</span></button>').join('')+'</div>';
  h+=buildSec('Active builds',b?c.building+' '+sc.building:'');
  if(!b) h+=msg;
  else { const rows=buildBuiltRows(); h+=rows.length?rows.join(''):'<div class="bl-empty small">Nothing is being built right now.</div>'; }
  const latest=buildRows().filter(r=>(BUILDLOG.f.house||r.kind!=='house')&&buildFilterPass(r)).slice(0,5);
  h+=buildSec('Latest releases',latest.length+' newest live '+(latest.length===1?'build':'builds'));
  h+=latest.length?latest.map(r=>buildRowHtml(r,{dateTime:true})).join(''):'<div class="bl-empty small">'+(buildFilterCount()?'No builds match.<button type="button" class="bl-clear" data-act="fclear">Clear filters</button>':'No builds yet.')+'</div>';
  return h;
}

// ---- detail sheet (plan 3.6)
function buildCardInfo(r) {   // {card, tom} from data/board.json: the card of the build and the open Tom card it hands to
  const b=BUILDLOG.board; if(!b||!r||!r.card) return null;
  const card=b.cards.find(c=>c.id===r.card); if(!card) return null;
  const tom=typeof card.after==='string'?b.cards.find(c=>c.id===card.after):null;
  const asks=['play','pictures','animations','voice','script'];   // the sheet's YOUR TEST chip keeps to a test or a look
  return {card,tom:tom&&tom.col!=='done'&&tom.col!=='wait'&&!tom.backlog&&asks.includes(tom.ask)?tom:null};
}
function buildStatusSentence(r) {
  const s=buildStat(r), mine=buildMine(), test=s.test?' Waiting on your test.':'';
  if(s.pub) return 'Publishing. It is pushed but not on the site yet, usually live in about 4 minutes.'+test;
  if(r.tag===mine) return 'On this phone. It is the build running now.'+test;
  if(buildMemo().mineIdx<0) return 'Live.'+test;
  return (s.newer?'Live. Reload to get it.':'On this phone.')+test;
}
function buildSheetHtml(tag) {
  const r=buildEntry(tag); if(!r) return '';
  const d=new Date(r.at), tz=(Intl.DateTimeFormat().resolvedOptions().timeZone||'').replace(/_/g,' ');
  const rel=buildAllRows().filter(x=>x.tag!==r.tag&&buildFamily(x)===buildFamily(r)&&(r.card||x.card)&&x.card);
  const info=buildCardInfo(r);
  const line=(k,v)=>'<div class="bl-sl"><span class="bl-k">'+k+'</span><span class="bl-v">'+v+'</span></div>';
  let h='<div class="bl-sheet" role="dialog" aria-modal="true" aria-label="Build details">'+
    '<div class="bl-shead"><span>BUILD DETAILS</span><button type="button" class="bl-sclose" data-act="sclose" aria-label="Close details">&#10005;</button></div><div class="bl-sbody">'+
    '<div class="bl-ssent">'+buildEsc(r.what||r.tag)+'</div>'+
    line('Build','<span class="bl-mono">'+buildEsc(r.tag)+'</span> <button type="button" class="bl-copy" data-act="copy" data-tag="'+buildEsc(r.tag)+'">Copy name</button>')+
    line('Made',buildEsc(d.toLocaleDateString('en-US',{weekday:'short',month:'short',day:'numeric'})+', '+buildTime(d))+'<small>In this phone\'s time zone'+(tz?' ('+buildEsc(tz)+')':'')+'.</small>')+
    line('Status',buildEsc(buildStatusSentence(r)));
  if(r.theme) h+=line('Theme',buildEsc(r.theme));
  if(r.card) {
    const title=info?info.card.title:(BUILDLOG.boardState==='fail'?r.card:'Reading the board...');
    h+=line('Card',buildEsc(title)+'<a class="bl-open" href="board.html?card='+encodeURIComponent(r.card)+'">Open the card on the board</a>');
  }
  if(info&&info.tom) h+=line('What to check',buildEsc(info.tom.next||''));
  if(rel.length) h+='<div class="bl-sl"><span class="bl-k">Other tries</span><span class="bl-v">'+rel.map(x=>'<button type="button" class="bl-other" data-act="sheet" data-tag="'+buildEsc(x.tag)+'"><span>'+buildEsc(x.what||x.tag)+'</span><small>'+buildEsc(x.tag)+' &middot; '+buildEsc(buildDateTime(new Date(x.at)))+'</small></button>').join('')+'</span></div>';
  return h+'</div></div>';
}
function buildSheetRender() {
  const el=BUILDLOG.el; if(!el) return;
  let s=el.querySelector('.bl-dwrap');
  if(!BUILDLOG.sheet) { if(s) s.hidden=true; return; }
  if(!s) { s=document.createElement('div'); s.className='bl-sheetwrap bl-dwrap'; el.querySelector('.bl-panel').appendChild(s); }
  s.hidden=false; s.innerHTML=buildSheetHtml(BUILDLOG.sheet);
  const b=s.querySelector('.bl-sbody'); if(b) b.scrollTop=0;
}
function buildSheetOpen(tag) { BUILDLOG.sheet=tag; buildSheetRender(); }

// ---- the three reads (plan 3.3): the live list from the site, the pushed list and the last publish run from GitHub, the board.
function buildLs(k) { try { return localStorage.getItem(k)||''; } catch(e) { return ''; } }
function buildGh(path,raw) {
  const tok=buildLs('aot-gh-token'), h={Accept:raw?'application/vnd.github.raw':'application/vnd.github+json'}; if(tok) h.Authorization='Bearer '+tok;
  return fetch('https://api.github.com/repos/'+BUILD_REPO+path,{cache:'no-store',headers:h}).then(r=>{ if(!r.ok) throw new Error('GitHub '+r.status); return raw?r.text():r.json(); });
}
function buildParseList(t) { const rows=[]; for(const line of String(t).split('\n')){ const s=line.trim().replace(/,$/,''); if(s[0]==='{') try{ rows.push(JSON.parse(s)); }catch(e){} } return rows; }
function buildRefresh() { buildInvalidate(); if(!BUILDLOG.open) return; buildNoteChanges(); buildRenderStatus(); buildRenderList(); if(BUILDLOG.sheet) buildSheetRender(); buildRenderUpd(); }
// refresh1: the Refresh button in the header (every tab) and "Updated 4:31 PM" beside it; while a check runs the button reads Checking.
function buildRenderUpd() {
  const el=BUILDLOG.el; if(!el) return;
  const b=el.querySelector('.bl-refresh'), u=el.querySelector('.bl-upd');
  if(b) { b.disabled=BUILDLOG.busy>0; b.innerHTML=BUILDLOG.busy>0?'Checking&hellip;':'&#8635; Refresh'; }
  if(u) u.textContent=BUILDLOG.updatedAt?'Updated '+buildTime(new Date(BUILDLOG.updatedAt)):'';
}
// bcc1: the site poll. The site's own file is static, so it is read every BUILD_POLL ms while the screen is open and in view (GitHub's API is not:
// it keeps the slower gap below). A read that fails marks the sync offline and the next tick tries again; a read that works and changed nothing only
// refreshes the header, so the list, an open sheet and the scroll position are not redrawn every 10 seconds.
const BUILD_POLL=10000, BUILD_STALE=35000;
function buildPollSite(done) {
  BUILDLOG.polledAt=Date.now();
  const fin=()=>{ if(done) done(); };
  if(typeof navigator!=='undefined'&&navigator.onLine===false) { buildSyncFail(); fin(); return; }
  fetch('data/build-history.js',{cache:'no-store'}).then(r=>{ if(!r.ok) throw new Error('site '+r.status); return r.text(); }).then(t=>{
    const rows=buildParseList(t); if(!rows.length) throw new Error('empty');
    const sig=rows.map(r=>r.tag+'|'+(r.what||'')).join('\n');
    BUILDLOG.sync.okAt=Date.now(); BUILDLOG.sync.fail=false;
    if(sig!==BUILDLOG.freshSig||!BUILDLOG.fresh) { BUILDLOG.freshSig=sig; BUILDLOG.fresh=rows; buildRefresh(); } else buildRenderSync();
  }).catch(()=>{ buildSyncFail(); }).then(fin);
}
function buildSyncFail() { BUILDLOG.sync.fail=true; BUILDLOG.sync.failAt=Date.now(); buildRenderSync(); }
// Only the sync line and the header's Live and phone lines (cheap, no list redraw).
function buildRenderSync() {
  const s=BUILDLOG.open&&BUILDLOG.el&&BUILDLOG.el.querySelector('.bl-status'); if(!s) return;
  const h=buildStatusHtml(); if(h!==BUILDLOG.stHtml) { BUILDLOG.stHtml=h; s.innerHTML=h; }
}
// A build that appeared, or moved from publishing to live, since the last draw is marked for 4 seconds (the row gets bl-new).
function buildIsNew(tag) { const t=BUILDLOG.changed[tag]; return !!t&&Date.now()-t<4000; }
function buildNoteChanges() {
  const m=buildMemo(), now={}, t=Date.now(); let any=false;
  for(const r of m.live) now[r.tag]='live';
  for(const k of m.pub) now[k]='pub';
  if(BUILDLOG.sig) for(const k in now) if(BUILDLOG.sig[k]!==now[k]) { BUILDLOG.changed[k]=t; any=true; }
  BUILDLOG.sig=now;
  if(any&&BUILDLOG.el) setTimeout(()=>{ if(BUILDLOG.el) BUILDLOG.el.querySelectorAll('.bl-new').forEach(e=>e.classList.remove('bl-new')); },4100);
}
// force: from the status strip or the first open; otherwise reads at most once in 20 seconds (GitHub allows 60 reads an hour without a token).
function buildCheck(force) {
  if(!force&&Date.now()-BUILDLOG.checkedAt<20000) return;
  BUILDLOG.checkedAt=Date.now(); BUILDLOG.gh='busy'; if(!BUILDLOG.board) BUILDLOG.boardState='busy';
  BUILDLOG.busy=3; buildRenderUpd();
  const done=()=>{ BUILDLOG.busy=Math.max(0,BUILDLOG.busy-1); if(!BUILDLOG.busy) BUILDLOG.updatedAt=Date.now(); buildRenderUpd(); };
  buildPollSite(done);
  const pushed=buildGh('/contents/data/build-history.js?ref=main',true).then(t=>{ const rows=buildParseList(t); if(!rows.length) throw new Error('empty'); BUILDLOG.pushed=rows; return true; });
  const runs=buildGh('/actions/workflows/publish.yml/runs?per_page=3',false).then(j=>{ const done=(j.workflow_runs||[]).find(x=>x.status==='completed'); BUILDLOG.fail=done&&done.conclusion==='failure'?(done.updated_at||done.created_at):null; return true; });
  Promise.all([pushed.catch(()=>false),runs.catch(()=>false)]).then(ok=>{ BUILDLOG.gh=ok[0]&&ok[1]?'ok':'fail'; if(!ok[0]) BUILDLOG.pushed=null; if(!ok[1]) BUILDLOG.fail=null; buildRefresh(); }).then(done);
  buildGh('/contents/data/board.json?ref=main',true).then(t=>JSON.parse(t)).catch(()=>fetch('data/board.json',{cache:'no-store'}).then(r=>{ if(!r.ok) throw new Error('board'); return r.json(); }))
    .then(b=>{ if(!b||!b.cards) throw new Error('board'); BUILDLOG.board=b; BUILDLOG.boardState='ok'; }).catch(()=>{ if(!BUILDLOG.board) BUILDLOG.boardState='fail'; }).then(buildRefresh).then(done);
}
// refresh1 (Tom 2026-11-20: "does it constantly refresh and update once something is done?"): while the screen is open and in view it
// checks again by itself, every minute with the saved GitHub token, every 5 minutes without (3 GitHub reads a check; GitHub allows 60
// an hour without a token). Coming back to the app or the tab checks at once (at most once in 20 seconds).
const BUILD_AUTO_TOKEN=60000, BUILD_AUTO_NOTOKEN=300000;
function buildAutoGap() { return buildLs('aot-gh-token')?BUILD_AUTO_TOKEN:BUILD_AUTO_NOTOKEN; }
function buildAutoTick() {
  if(!BUILDLOG.open||document.visibilityState==='hidden') return;
  if(Date.now()-BUILDLOG.polledAt>=BUILD_POLL-1000) buildPollSite(); else buildRenderSync();
  if(!BUILDLOG.busy&&Date.now()-BUILDLOG.checkedAt>=buildAutoGap()) buildCheck(true);
}
setInterval(buildAutoTick,BUILD_POLL);
// Coming back into view, getting the network back or the page returning from the back-forward cache reads at once (the site always, GitHub at most
// once in 20 seconds); losing the network marks the sync offline without waiting for a failed read.
document.addEventListener('visibilitychange',()=>{ if(document.visibilityState==='visible'&&BUILDLOG.open) { buildPollSite(); buildCheck(false); } });
window.addEventListener('pageshow',e=>{ if(e.persisted&&BUILDLOG.open) { buildPollSite(); buildCheck(false); } });
window.addEventListener('online',()=>{ if(BUILDLOG.open) { buildPollSite(); buildCheck(true); } });
window.addEventListener('offline',()=>{ if(BUILDLOG.open) buildSyncFail(); });

// ---- Filters sheet (plan 3.7): Theme, Status, Show housekeeping
function buildFiltersHtml() {
  const f=BUILDLOG.f, opt=(k,v,label,on)=>'<button type="button" class="bl-opt" data-act="ftoggle" data-k="'+k+'" data-v="'+buildEsc(v)+'" aria-pressed="'+on+'">'+buildEsc(label)+'</button>';
  return '<div class="bl-sheet" role="dialog" aria-modal="true" aria-label="Filters">'+
    '<div class="bl-shead"><span>FILTERS</span><button type="button" class="bl-sclose" data-act="fclose" aria-label="Close filters">&#10005;</button></div><div class="bl-sbody">'+
    '<div class="bl-k bl-fk">Theme</div><div class="bl-opts">'+BUILD_THEMES.map(t=>opt('theme',t,t,f.theme.includes(t))).join('')+'</div>'+
    '<div class="bl-k bl-fk">Status</div><div class="bl-opts">'+[['pub','Publishing'],['live','Live, not on this phone'],['phone','On this phone'],['test','Your test']].map(a=>opt('status',a[0],a[1],f.status.includes(a[0]))).join('')+'</div>'+
    '<div class="bl-k bl-fk">Housekeeping</div><div class="bl-opts">'+opt('house','','Show housekeeping',f.house)+'</div>'+
    '<div class="bl-fbar"><button type="button" class="bl-clear" data-act="fclear">Clear all</button><button type="button" class="bl-copy" data-act="fclose">Done</button></div>'+
    '</div></div>';
}
function buildFiltersRender() {
  const el=BUILDLOG.el; if(!el) return;
  let w=el.querySelector('.bl-fwrap');
  if(!BUILDLOG.fsheet) { if(w) w.hidden=true; return; }
  if(!w) { w=document.createElement('div'); w.className='bl-sheetwrap bl-fwrap'; el.querySelector('.bl-panel').appendChild(w); }
  const top=(w.querySelector('.bl-sbody')||{}).scrollTop||0;
  w.hidden=false; w.innerHTML=buildFiltersHtml(); const b=w.querySelector('.bl-sbody'); if(b) b.scrollTop=top;
}
function buildFilterChanged() { BUILDLOG.days=null; buildRenderChrome(); buildRenderList(); buildFiltersRender(); }

function buildReload() {
  if(typeof splashReload==='function'&&typeof splash!=='undefined'&&splash.active){ buildHistoryClose(); splashReload(); }
  else { const u=new URL(location.href); u.searchParams.set('r',Date.now().toString(36)); location.replace(u.toString()); }
}

// bcc2 (decision D7): typing a search from any tab shows the results in History and remembers the tab (and its scroll) it came from; clearing the
// search (the Clear button, Escape, or deleting the text) goes back there. Choosing a tab by hand forgets it.
function buildSearchChanged(q) {
  const l=BUILDLOG.el&&BUILDLOG.el.querySelector('.bl-list');
  BUILDLOG.q=q;
  if(q.trim()) {
    if(BUILDLOG.view!=='history') { BUILDLOG.prevView=BUILDLOG.view; BUILDLOG.prevTop=l?l.scrollTop:0; BUILDLOG.view='history'; buildRenderChrome(); if(l) l.scrollTop=0; }
    buildArchiveLoad(false);
  } else if(BUILDLOG.prevView) {
    BUILDLOG.view=BUILDLOG.prevView; BUILDLOG.prevView=null; buildRenderChrome(); buildRenderList(); if(l) l.scrollTop=BUILDLOG.prevTop; return;
  }
  buildRenderList();
}

function buildAct(t) {
  const act=t.dataset.act;
  if(act==='sheet') buildSheetOpen(t.dataset.tag);
  else if(act==='sclose') { BUILDLOG.sheet=null; buildSheetRender(); }
  else if(act==='day') { BUILDLOG.days[t.dataset.day]=!BUILDLOG.days[t.dataset.day]; buildRenderList(); }
  else if(act==='tries') { BUILDLOG.tries[t.dataset.key]=!BUILDLOG.tries[t.dataset.key]; buildRenderList(); }
  else if(act==='view') { BUILDLOG.view=t.dataset.view; BUILDLOG.prevView=null; buildRenderChrome(); buildRenderList(); const l=BUILDLOG.el.querySelector('.bl-list'); if(l) l.scrollTop=0; if(BUILDLOG.view==='history') buildArchiveLoad(false); else buildCheck(false); }
  else if(act==='check') buildCheck(true);
  else if(act==='archload') buildArchiveLoad(true);
  else if(act==='month') { const m=t.dataset.month, cur=BUILDLOG.amonths[m]==null?m===BUILDLOG.newestMonth:BUILDLOG.amonths[m]; BUILDLOG.amonths[m]=!cur; buildRenderList(); }
  else if(act==='aday') { BUILDLOG.adays[t.dataset.day]=!BUILDLOG.adays[t.dataset.day]; buildRenderList(); }
  else if(act==='group') { const k=t.dataset.g, cur=BUILDLOG.gopen[k]==null?(k!=='queued'&&k.slice(0,2)!=='h:'):BUILDLOG.gopen[k]; BUILDLOG.gopen[k]=!cur; buildRenderList(); }
  else if(act==='more') { BUILDLOG.gmore[t.dataset.g]=!BUILDLOG.gmore[t.dataset.g]; buildRenderList(); }
  else if(act==='filters') { BUILDLOG.fsheet=true; buildFiltersRender(); }
  else if(act==='fclose') { BUILDLOG.fsheet=false; buildFiltersRender(); }
  else if(act==='ftoggle') { const k=t.dataset.k, v=t.dataset.v;
    if(k==='house') BUILDLOG.f.house=!BUILDLOG.f.house; else { const a=BUILDLOG.f[k], i=a.indexOf(v); if(i<0) a.push(v); else a.splice(i,1); }
    buildFilterChanged(); }
  else if(act==='fremove') { const k=t.dataset.k, v=t.dataset.v; if(k==='house') BUILDLOG.f.house=false; else BUILDLOG.f[k]=BUILDLOG.f[k].filter(x=>x!==v); buildFilterChanged(); }
  else if(act==='fclear') { BUILDLOG.f={theme:[],status:[],house:false}; buildFilterChanged(); }
  else if(act==='clear') { const i=BUILDLOG.el.querySelector('.bl-q'); if(i) i.value=''; buildSearchChanged(''); }
  else if(act==='reload') buildReload();
  else if(act==='copy') {
    const tag=t.dataset.tag, done=()=>{ t.textContent='Copied'; setTimeout(()=>{ t.textContent='Copy name'; },1200); };
    try { navigator.clipboard.writeText(tag).then(done,done); } catch(e) { done(); }
  }
  else if(act==='close') buildHistoryClose();
}

function buildHistoryBuild() {
  const el=BUILDLOG.el;
  el.innerHTML='<div class="bl-panel" role="dialog" aria-modal="true" aria-label="Builds">'+
    '<div class="bl-head"><span>BUILDS</span><span class="bl-upd"></span><button type="button" class="bl-refresh" data-act="check" aria-label="Refresh">&#8635; Refresh</button><button type="button" class="bl-close" data-act="close" aria-label="Close">&#10005;</button></div>'+
    '<div class="bl-status"></div>'+
    '<div class="bl-views"></div>'+
    '<div class="bl-find"><div class="bl-frow"><input class="bl-q" type="search" placeholder="Search builds" autocomplete="off" autocapitalize="off" spellcheck="false" aria-label="Search builds"><button type="button" class="bl-fbtn" data-act="filters">Filters</button></div><div class="bl-fchips"></div></div>'+
    '<div class="bl-list"></div></div>';
  el.querySelector('.bl-q').value=BUILDLOG.q;
  el.querySelector('.bl-q').addEventListener('input',e=>buildSearchChanged(e.target.value));
  buildRenderStatus(); buildRenderList();
}

function buildHistoryOpen() {
  if(BUILDLOG.open) return;
  BUILDLOG.open=true; BUILDLOG.days=null; BUILDLOG.tries={}; BUILDLOG.amonths={}; BUILDLOG.adays={}; BUILDLOG.sheet=null; BUILDLOG.fsheet=false; BUILDLOG.q=''; BUILDLOG.view='overview'; BUILDLOG.prevView=null; BUILDLOG.f={theme:[],status:[],house:false};
  BUILDLOG.sig=null; BUILDLOG.changed={}; BUILDLOG.freshSig=''; BUILDLOG.sync={okAt:0,failAt:0,fail:false}; buildInvalidate(); buildNoteChanges();
  if(typeof sfx!=='undefined'&&sfx.select) sfx.select();
  let el=BUILDLOG.el;
  if(!el) {
    el=BUILDLOG.el=document.createElement('div'); el.id='buildlog';
    for(const t of ['pointerdown','pointerup','touchstart','touchend','mousedown','wheel']) el.addEventListener(t,e=>e.stopPropagation(),{passive:true});
    el.addEventListener('click',e=>{
      e.stopPropagation();
      if(e.target===el) { buildHistoryClose(); return; }
      if(e.target.classList&&e.target.classList.contains('bl-sheetwrap')) {   // a tap outside the sheet
        if(e.target.classList.contains('bl-fwrap')) { BUILDLOG.fsheet=false; buildFiltersRender(); } else { BUILDLOG.sheet=null; buildSheetRender(); }
        return;
      }
      const t=e.target.closest&&e.target.closest('[data-act]'); if(t&&el.contains(t)) { e.preventDefault(); buildAct(t); }
    });
    el.addEventListener('keydown',e=>{ if((e.key==='Enter'||e.key===' ')&&e.target.matches&&e.target.matches('.bl-row')) { e.preventDefault(); buildAct(e.target); } });
    if(BUILDLOG.page) el.classList.add('page');
    (BUILDLOG.page&&document.getElementById('bl-host')||document.getElementById('stage')||document.body).appendChild(el);
  }
  el.hidden=false;
  buildHistoryBuild();
  // The reads: the newest live list from the server (not the saved copy), the pushed list, the last publish run and the board.
  buildCheck(true);
}

function buildHistoryClose() {
  if(!BUILDLOG.open||BUILDLOG.page) return;   // the page builds.html has nothing to close back to
  BUILDLOG.open=false; BUILDLOG.sheet=null; BUILDLOG.fsheet=false; if(BUILDLOG.el) BUILDLOG.el.hidden=true;
  if(typeof sfx!=='undefined'&&sfx.menuClose) sfx.menuClose();
}

// While the list is open the keyboard belongs to it, nothing reaches the game. Escape closes the details sheet, then clears a search,
// then closes the list. In the search box typing works as usual (Enter hides the keyboard).
window.addEventListener('keydown',e=>{
  if(!BUILDLOG.open) return;
  if(BUILDLOG.page) {   // the page has no game behind it: only Escape works (it closes a sheet, then clears the search), every other key is the browser's
    if(e.key==='Escape') { if(BUILDLOG.fsheet) { BUILDLOG.fsheet=false; buildFiltersRender(); } else if(BUILDLOG.sheet) { BUILDLOG.sheet=null; buildSheetRender(); } else if(BUILDLOG.q) buildAct({dataset:{act:'clear'}}); }
    return;
  }
  e.stopImmediatePropagation();
  const inBox=e.target&&e.target.classList&&e.target.classList.contains('bl-q');
  if(e.key==='Escape') {
    e.preventDefault();
    if(BUILDLOG.fsheet) { BUILDLOG.fsheet=false; buildFiltersRender(); }
    else if(BUILDLOG.sheet) { BUILDLOG.sheet=null; buildSheetRender(); }
    else if(BUILDLOG.q) buildAct({dataset:{act:'clear'}});
    else buildHistoryClose();
    return;
  }
  if(inBox) { if(e.key==='Enter') { e.preventDefault(); e.target.blur(); } return; }
  e.preventDefault();
  if(['Backspace','Enter','m','M'].includes(e.key)) { if(BUILDLOG.fsheet) { BUILDLOG.fsheet=false; buildFiltersRender(); } else if(BUILDLOG.sheet) { BUILDLOG.sheet=null; buildSheetRender(); } else buildHistoryClose(); }
},true);
window.addEventListener('keyup',e=>{ if(BUILDLOG.open) e.stopImmediatePropagation(); },true);

// builds.html: the same screen as its own page (plan 3.8). ?build=<name> opens that build's sheet (read the archive first when the live list lacks it).
if(document.getElementById('bl-host')) {
  BUILDLOG.page=true;
  buildHistoryOpen();
  const want=new URLSearchParams(location.search).get('build');
  if(want) {
    if(buildEntry(want)) buildSheetOpen(want);
    else { buildArchiveLoad(false); const t0=Date.now(), iv=setInterval(()=>{ if(buildEntry(want)) { clearInterval(iv); buildSheetOpen(want); } else if(BUILDLOG.archState==='fail'||Date.now()-t0>15000) clearInterval(iv); },200); }
  }
}

// The menu's build label (markup in index.html, under Time and Coins).
(function(){
  const b=document.getElementById('menu-build'); if(!b) return;
  const fill=()=>{ const tag=typeof BUILD_TAG!=='undefined'?BUILD_TAG:'', w=buildWhenLabel(tag).slice(2);
    b.innerHTML='<span class="mp-lbl">Build</span><b>'+buildEsc(tag)+'</b>'+(w?'<small>'+buildEsc(w)+'</small>':''); };
  window.addEventListener('load',fill); fill();
  buildHistoryWire(b);
})();
