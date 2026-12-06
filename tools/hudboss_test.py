# hudboss1 (Tom 2026-12-06 10:59: "undo the resizing of the enemy HP bar and other enemy indicators for boss enemies only ... keep it for all enemies except for bosses").
# Real browser, the Duo unfolded sideways (951 x 648), Battle 3 test fights opened by index.html?go=new&i=N.
#   H1 a boss's HP row is the kit size (EH.sBoss .53), every other monster's row the half size (EH.s .27), in the same fight (fight 88: Marlowe and two Grey Notes)
#   H2 a boss's heart and chips sit BESIDE the plate (row wider than the plate), a helper's sit under it (row no wider than the plate)
#   H3 no boss row covers another monster's body
#   H4 the chapter 1 boss (fight 5) and the last boss (fight 97) are the kit size; two Mudlings (fight 0) are half size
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
def check(name,ok,extra=''):
    print(('ok   ' if ok else 'FAIL ')+name+(' '+str(extra) if (extra and not ok) else ''),flush=True)
    if not ok: fails.append(name)
JS="""()=>{ const pos=bcFoePos(B3SB.g); return B3.F.foes.map(f=>{ const e=document.querySelector('#b3-strips .eh[data-foe="'+f.key+'"]'); if(!e) return {key:f.key,missing:true};
  const s=e.querySelector('.ehs'),q=pos[f.key]; return {key:f.key,boss:!!(f.D&&f.D.role==='boss'),scale:parseFloat(s.style.transform.replace('scale(','')),w1:parseFloat(s.style.width),
    l:parseFloat(e.style.left),t:parseFloat(e.style.top),w:parseFloat(e.style.width),h:parseFloat(e.style.height),body:{x:q.x,y:q.y,w:q.w,h:q.h}}; }); }"""
def rows(pg,i):
    pg.goto(f'http://127.0.0.1:{port}/index.html?go=new&i={i}&duo=1'); pg.wait_for_selector('#b3-strips .eh',timeout=60000); pg.wait_for_timeout(3500)
    return pg.evaluate(JS)
with sync_playwright() as pw:
    kw={}
    if os.environ.get('CHROME'): kw['executable_path']=os.environ['CHROME']; kw['args']=['--headless=new','--no-proxy-server','--no-sandbox']
    br=pw.chromium.launch(**kw); pg=br.new_page(viewport={'width':951,'height':648}); errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
    r=rows(pg,88); b=[x for x in r if x.get('boss')]; o=[x for x in r if not x.get('boss') and not x.get('missing')]
    check('H1 fight 88 has one boss row and helper rows',len(b)==1 and len(o)==2,r)
    check('H1 the boss row is scaled .53 and the helpers .27',all(abs(x['scale']-.53)<.005 for x in b) and all(abs(x['scale']-.27)<.005 for x in o),r)
    check('H2 the boss row is wider than the plate (heart and chips beside it)',all(x['w1']>230 for x in b),b)
    check('H2 a helper row is no wider than the plate (chips under it)',all(x['w1']<=226 for x in o),o)
    hit=[]
    for x in b:
        for q in r:
            if q['key']==x['key'] or q.get('missing'): continue
            B=q['body']; bx=B['x']+B['w']*.14; bw=B['w']*.72; by=B['y']+B['h']*.1
            if x['l']<bx+bw and bx<x['l']+x['w'] and x['t']<B['y']+B['h'] and by<x['t']+x['h']: hit.append((x['key'],q['key']))
    check('H3 no boss row covers another monster',not hit,(hit,b))
    for i,name in ((5,'chapter 1 boss'),(97,'last boss')):
        r=rows(pg,i); check('H4 %s row is the kit size'%name,len(r)==1 and r[0].get('boss') and abs(r[0]['scale']-.53)<.005,r)
    r=rows(pg,0); check('H4 two Mudlings are half size',len(r)==2 and all(not x['boss'] and abs(x['scale']-.27)<.005 for x in r),r)
    check('no page error',not errs,errs); br.close()
print('FAILED: '+', '.join(fails) if fails else 'ALL PASS'); raise SystemExit(1 if fails else 0)
