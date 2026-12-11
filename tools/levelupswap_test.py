# levelupswap1 test (card c-levelup-swap): the nine old victory videos are the levelup clips, victory falls back to them, and a person with their own victory stance plays it backward first.
# Real browser, no fight needed: it reads the tables and calls the frame picker the way the battle screen does.
import threading, http.server, socketserver, functools, os
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address=True; daemon_threads=True
    def handle_error(self,*a): pass
srv=Srv(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[]
def check(n,ok,x=''):
    print(('ok   ' if ok else 'FAIL ')+n+(' '+str(x) if (x and not ok) else ''),flush=True)
    if not ok: fails.append(n)
NINE=['tom','grace','rose','deedee','boppy','tnb','amy','justin','olivia']
for w in NINE:
    check('files: %s levelup clip and picture exist, the victory ones are gone'%w, all(os.path.exists(os.path.join(ROOT,p)) for p in ((f'data/clips/{w}_std_levelup.js',f'art/clips/{w}_std_levelup.webp') if w=='rose' else (f'data/clips/{w}-levelup.js',f'art/clips/{w}-levelup.webp'))) and (w in ('tom','rose') or not any(os.path.exists(os.path.join(ROOT,p)) for p in (f'data/clips/{w}-victory.js',f'art/clips/{w}-victory.webp',f'data/moves/body-{w}-victory.json'))))
with sync_playwright() as p:
    br=p.chromium.launch(executable_path=os.environ.get('CHROME') or '/usr/bin/google-chrome',args=['--headless=new','--no-proxy-server','--no-sandbox']); pg=br.new_page(viewport={'width':951,'height':648}); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b3sMode',timeout=180000)
    r=pg.evaluate("""(N)=>N.map(w=>({w,lv:msStateClip(w,'levelup'),vic:msStateClip(w,'victory'),of:b3cOf(w,'victory'),waiting:b3cVictoryWaiting(w),ok:!!BCLIPS[(w==='rose'?'rose_std':w)+'_levelup']}))""",NINE)
    for x in r:
        w=x['w']
        check(f'{w}: levelup is {w}_levelup and loaded as a clip',x['lv']==(w+'_std_levelup' if w=='rose' else w+'_levelup') and x['ok'],x)   # rose: her second-try level up from the standard clips (stdanim2c)
        if w=='tom': check('tom: his own Arms Folded victory (vicbake1) is baked, so victory is tom_victory and he is off the waiting list',x['vic']=='tom_victory' and x['of']=='tom_victory' and not x['waiting'] and os.path.exists(os.path.join(ROOT,'data/clips/tom_victory.js')),x)
        elif w=='rose': check('rose: her own victory (stdanim2c) is baked, so victory is rose_std_victory and she is off the waiting list',x['vic']=='rose_std_victory' and x['of']=='rose_std_victory' and not x['waiting'] and os.path.exists(os.path.join(ROOT,'data/clips/rose_std_victory.js')),x)
        else: check(f'{w}: victory falls back to the levelup clip until a new one is baked',x['vic'] is None and x['of']==w+'_levelup' and x['waiting'],x)
    # the lead-in: give Tom his own victory stance (Grace's levelup clip stands in), take him off the waiting list, and start his turn
    out=pg.evaluate("""async()=>{
      msSet('body:tom:victory',{body:{clip:'grace_levelup'}}); {const k=B3_VICTORY_WAITING.indexOf('tom'); if(k>=0) B3_VICTORY_WAITING.splice(k,1);}
      const V=b3cRev(BCLIPS.grace_levelup),Lv=BCLIPS.tom_levelup; b3cWant('grace_levelup',9000); b3cWant('tom_levelup',9000);
      for(let i=0;i<200&&!(bclipReady('grace_levelup')&&bclipReady('tom_levelup'));i++) await new Promise(r=>setTimeout(r,100));
      b3cGuarding=()=>false; bclipReady=()=>true;   /* the pictures are defined with the clip; loading the sheet needs a fight, which this test does not play */  const u={id:'tom',key:'tom',slot:0},vu={ko:false}; B3P.t=10; B3P.cheer=false; B3P.cheerKey=null; B3P.lv={key:'tom',id:'tom',t0:10,at:null,dur:5};
      const R=b3cGet('tom','victory',9000)&&b3cRev(b3cGet('tom','victory',9000));
      const f0=b3cMemberFrame(u,vu,10,null);                       // the first picture of the backward lead-in
      B3P.t=10+R.dur/1000/2; const fm=b3cMemberFrame(u,vu,B3P.t,null);
      B3P.t=10+R.dur/1000+.05; const f1=b3cMemberFrame(u,vu,B3P.t,null);   // after the lead-in: the levelup clip from its first picture
      const lead=B3P.lv.lead,at=B3P.lv.at;
      return {leadOk:Math.abs(lead-R.dur/1000)<1e-6,lead,at,t0:B3P.lv.t0,first:f0===BCLIPS.grace_levelup.frames[BCLIPS.grace_levelup.n-1],mid:f0!==fm,levelFirst:f1===Lv.frames[0],dur:R.dur}; }""")
    check('lead-in: the stance video plays backward first (its last picture to its first), lasting its own length',out['leadOk'] and out['first'],out)
    check('lead-in: the picture moves during the lead-in',out['mid'],out)
    check('lead-in: then the levelup clip starts from its first picture',out['levelFirst'] and out['at'] is not None and out['at']>=out['t0']+out['lead']-1e-6,out)
    check('no page errors',not [e for e in errs if 'AudioContext' not in e],errs)
    br.close()
print('PASSED' if not fails else 'FAILED: '+'; '.join(fails)); raise SystemExit(1 if fails else 0)
