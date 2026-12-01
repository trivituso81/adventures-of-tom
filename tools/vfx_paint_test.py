#!/usr/bin/env python3
"""vfx_paint_test.py (vfxpaint2, every effect since vfxpaint3): the painted battle effects (engine/vfx-paint.js, art/vfx/, data/vfx-paint.js) in Chrome.
  1. Every picture the registry names exists, loads and has its frames; no code-drawn drawer of a converted effect is left (no old shapes of vlDrench, vlRazzle ... are searched by name).
  2. Each converted library effect (and each of its modes) is drawn on a mid-grey field at five moments of its life: it draws something visible, never throws, and leaves the canvas state as it found it.
  3. A cue that arms a converted effect asks for its pictures (vpNeeds), and a missing picture draws nothing instead of throwing.
Sheet: tools/shots/vfx-paint.png (the effects at five moments each, on a dark painted-battle grey). Run (repo root): python3 tools/vfx_paint_test.py"""
import threading, http.server, socketserver, functools, os, sys, json, io, re
from playwright.sync_api import sync_playwright
from PIL import Image
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
OUT=os.environ.get('OUT',os.path.join(HERE,'shots')); os.makedirs(OUT,exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
class Srv(socketserver.ThreadingTCPServer):
    allow_reuse_address=True; daemon_threads=True
    def handle_error(self,*a): pass
srv=Srv(('127.0.0.1',0),functools.partial(Q,directory=ROOT)); port=srv.server_address[1]
threading.Thread(target=srv.serve_forever,daemon=True).start()
fails=[]
def need(ok,what):
    print(('ok   ' if ok else 'FAIL ')+what[:240])
    if not ok: fails.append(what)
src=open(os.path.join(ROOT,'data/vfx-paint.js')).read()
reg=json.loads(re.search(r'VFXPAINT_DATA=(\{.*\});',src,re.S).group(1))
for k,v in reg.items(): need(os.path.exists(os.path.join(ROOT,v['src'])),'picture exists: '+v['src'])
lib=open(os.path.join(ROOT,'engine/vfx-library.js')).read()
need('spawn' not in lib.split('function vlDrench')[1].split('function vlRazzle')[0] and 'vlDrop(g,vlLerp' not in lib,'the old drops of the drench are gone')
CASES=[('vfx_core_clobber_impact',{}),('vfx_core_clobber_impact',{'hits':4,'pierceShield':True}),('vfx_core_sizzle_wave',{}),('vfx_core_sizzle_wave',{'scope':'aoe','applyToasty':True,'fiveAlarm':True,'triggerTicks':2}),
 ('vfx_core_drench_splash',{}),('vfx_core_drench_splash',{'mode':'row_wave'}),('vfx_core_drench_splash',{'mode':'aoe_cloud'}),('vfx_core_drench_splash',{'mode':'shake_360','tintHex':'#16a34a'}),
 ('vfx_core_razzle_beam_arc',{}),('vfx_core_razzle_beam_arc',{'style':'glitter_flick'}),('vfx_core_razzle_beam_arc',{'style':'blackout_flash'}),
 ('vfx_core_racket_rings',{}),('vfx_core_racket_rings',{'shape':'cone_blast','targetScope':'aoe'}),('vfx_core_racket_rings',{'shape':'story_loops'}),
 ('vfx_core_detonation_pops',{'recipe':'steam'}),('vfx_core_detonation_pops',{'recipe':'short_circuit'}),('vfx_core_detonation_pops',{'recipe':'hydro_slip'}),
 ('vfx_core_composure_break',{'pipsShaved':2}),('vfx_core_composure_break',{'triggeredBreak':True}),
 ('vfx_core_heal_cleanse',{}),('vfx_core_heal_cleanse',{'isRevive':True,'overhealShield':True}),
 ('vfx_core_shield_ward',{}),('vfx_core_shield_ward',{'skin':'velvet'}),('vfx_core_shield_ward',{'skin':'drywall','shieldPct':80}),
 ('vfx_core_timeline_chevrons',{'dir':'push'}),('vfx_core_timeline_chevrons',{'dir':'pull','pepDelta':2}),('vfx_core_timeline_chevrons',{'dir':'swap'}),('vfx_core_timeline_chevrons',{'dir':'bonus_turn'}),
 ('vfx_core_status_debuff_badges',{'mode':'buff_up'}),('vfx_core_status_debuff_badges',{'mode':'debuff_down'}),('vfx_core_status_debuff_badges',{'mode':'steal'}),('vfx_core_status_debuff_badges',{'mode':'invert'}),
 ('proj_ground_hazard_mat',{'hazardType':'molten_lava'}),('proj_ground_hazard_mat',{'hazardType':'wet_floor','durationRounds':2}),('proj_ground_hazard_mat',{'hazardType':'hot_glue'}),('proj_ground_hazard_mat',{'hazardType':'skateboard_debris'}),
 ('setpiece_black_porsche_suv',{}),('setpiece_delta_one_pod_doors',{}),('setpiece_giant_sky_controller',{}),('setpiece_3tier_sparkler_cake',{}),('setpiece_diamond_gold_dumpling',{}),('setpiece_giant_easel_portrait',{}),
 ('setpiece_broadway_spotlights',{}),('setpiece_sofa_cushion_fort',{}),('setpiece_blanket_kingdom_castle',{}),('setpiece_mega_whoopee_cushion',{}),('setpiece_8seat_sunday_table',{}),('setpiece_rising_full_moon',{}),
 ('setpiece_50yr_dust_tsunami',{}),('setpiece_rikers_iron_gates',{}),('setpiece_cattail_pier_leviathan',{}),('setpiece_cattail_pier_leviathan',{'fishTier':'leviathan'}),('setpiece_sentient_ghost_pepper',{}),
 ('setpiece_leaning_grand_amphora',{}),('setpiece_waymo_and_la_metro',{}),('setpiece_waymo_and_la_metro',{'vehicle':'la_metro_express'}),('setpiece_eighth_dining_chair',{}),('setpiece_stadium_jumbotron',{}),
 ('setpiece_michael_sprint_and_chopper',{'mode':'livnews_chopper'}),('setpiece_gym_bleachers_and_ruckus_crest',{})]
# vfxpaint3: the code shapes each converted effect used to draw (a name left in engine/vfx-library.js means a drawer was not purged)
GONE=["vlStar(g,cx,cy,R,R*.46","'rgba(249,115,22,.5)'","g.ellipse(x,y,rx,ry,0,0,VL_TAU); g.fill();   // the shell","pods.forEach((q,i)=>{ const cx=x+q[0], cy=y+q[1]+H*.05, k=vlEase(vlClamp((u-.08-i*.06)/cl,0,1)), pop=vlBack(vlClamp((u-i*.06)/.12,0,1));\n    g.save()",
  "const tiers=[[30","the steamer with its lid thrown open","the A-frame legs","a golden cone","the cushion bricks","a quilted tower with battlements","'#fbcfe8'); gr.addColorStop(1,'#ec4899')","   // eight chairs","the wall of water with its curling crest",
  "the iron bars with spear tips","weathered pilings","   // a ghost pepper with a face","the body\n","the gleaming train","the white SUV with its roof puck","carved legs","a little replay of the hit","the helicopter","neon bleachers and the crowd","the cart","LIV 7"]
for k in GONE: need(k not in lib,'the old code drawing is gone: '+k[:60])
JS="""async ([cases,ids])=>{
  vpPreload(ids); for(let i=0;i<100&&!ids.every(k=>VP_IMG[k]&&VP_IMG[k].ready);i++) await new Promise(r=>setTimeout(r,100));
  const miss=ids.filter(k=>!(VP_IMG[k]&&VP_IMG[k].ready)); const W=576,Ht=324,out=[];
  for(const [id,par] of cases){ const row={id,par,u:[],thrown:null,state:true}; const L=P1_VFX_MS[id]; for(const uu of [.12,.3,.5,.7,.9]){
    const c=document.createElement('canvas'); c.width=W; c.height=Ht; const g=c.getContext('2d'); g.fillStyle='#4a5a4a'; g.fillRect(0,0,W,Ht); const before=g.getImageData(0,0,W,Ht).data.slice(); g.save();
    try{ P1_VFX[id](g,P1_VFX_SELF[id]?430:150,200,uu,1.8,Object.assign({_h:110,_from:{x:430,y:200},_foe:{x:150,y:200,h:110}},par)); }catch(e){ row.thrown=String(e); }
    const gg=g; const okState=gg.globalAlpha===1&&gg.globalCompositeOperation==='source-over'; row.state=row.state&&okState; g.restore();
    const after=g.getImageData(0,0,W,Ht).data; let n=0; for(let i=0;i<after.length;i+=4) if(Math.abs(after[i]-before[i])+Math.abs(after[i+1]-before[i+1])+Math.abs(after[i+2]-before[i+2])>40) n++; row.u.push(n); row.png=(row.png||[]).concat(c.toDataURL('image/png')); }
    out.push(row); }
  return {miss,out,needs:vpNeeds(['setpiece_black_porsche_suv','vfx_core_heal_cleanse'])}; }"""
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None,args=['--no-sandbox']); pg=br.new_page(viewport={'width':430,'height':900}); errs=[]
    pg.on('pageerror',lambda e: errs.append(str(e))); pg.goto('http://127.0.0.1:%d/index.html'%port); pg.wait_for_function("()=>typeof vpDraw==='function'&&typeof P1_VFX==='object'&&typeof B3_LAB!=='undefined'",timeout=60000); pg.wait_for_timeout(500)
    r=pg.evaluate(JS,[CASES,list(reg.keys())])
    need(not r['miss'],'every picture loaded in the page (missing: %s)'%r['miss'])
    need(r['needs']==['porsche-car','porsche-light','heal-cleanse'],'a cue asks for the pictures its effects draw: %s'%r['needs'])
    rows=r['out']; import base64
    for row in rows:
        lab='%s %s'%(row['id'].replace('vfx_core_','').replace('setpiece_',''),json.dumps(row['par']))
        need(row['thrown'] is None,'no throw: '+lab+' '+str(row['thrown'] or ''))
        need(max(row['u'])>400,'draws something visible at some moment: %s %s'%(lab,row['u']))
        need(row['state'],'leaves alpha and blend as it found them: '+lab)
    cw,ch=288,162; half=(len(rows)+1)//2
    for part,rs in (('vfx-paint.png',rows[:half]),('vfx-paint-2.png',rows[half:])):
        sh=Image.new('RGB',(cw*5,ch*len(rs)),(30,30,30))
        for ri,row in enumerate(rs):
            for ci,d in enumerate(row['png']): sh.paste(Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert('RGB').resize((cw,ch)),(ci*cw,ri*ch))
        sh.save(os.path.join(OUT,part))
    # a missing picture draws nothing and does not throw
    ok=pg.evaluate("()=>{ const c=document.createElement('canvas'); const g=c.getContext('2d'); try{ return vpDraw(g,'nothing-here',10,10,50,.5)===false&&vpObject(g,'nothing-here',10,10,50)===false; }catch(e){ return false; } }")
    need(ok,'a missing picture draws nothing and does not throw')
    need(not errs,'no page errors: %s'%errs[:2]); br.close()
print('\nFAILED %d'%len(fails) if fails else '\nALL OK'); sys.exit(1 if fails else 0)
