#!/usr/bin/env python3
"""kidsize1, kidsize2: every family member is drawn in the new battle at real height next to Tom (data/heights.json), within 2%.

Static part (always): every member with an idle video. On screen height = the standing figure of the idle video (median trimmed frame height / k,
in rows) x the battle scale, which is BATTLE_SIZE in data/battle-size.js times the sprite's own scale (BASE below; 1 for everyone but Boppy).
--browser: also loads the game (python3 tools/serve.py must be running on :8000, or pass --url) and measures the painted idle that is drawn for
members with no idle video yet (Justin, Olivia, Nara), by drawing it alone and reading its height in pixels."""
import json, os, re, statistics, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
rd = lambda f: open(os.path.join(R, f), encoding='utf-8').read()
TOL = .02
BASE = {'boppy': 2}   # data/boppy-hires-battle.js: scale 2 x BATTLE_SIZE.boppy
PAINTED = ['justin', 'olivia', 'nara']   # no idle video: the painted idle is drawn
src = re.search(r'const BATTLE_SIZE=\{([^}]*)\}', rd('data/battle-size.js')).group(1)
size = {k: float(v) for k, v in re.findall(r'(\w+):(\d*\.?\d+)(?=[,}]|$)', src)}
size['tnb'] = float(re.search(r'tnb:\(.*?\)\?(\d*\.?\d+)', src).group(1))
inch = json.loads(rd('data/heights.json'))['inches']
kits = sorted(re.sub(r'^b3-kit-|\.js$', '', f) for f in os.listdir(os.path.join(R, 'data')) if re.match(r'b3-kit-\w+\.js$', f))

def rows(i):
    d = json.loads(re.search(r'bclipDefine\("[^"]+",(\{.*\})\);', rd('data/clips/%s-idle.js' % i), re.S).group(1))
    return statistics.median(r[3] for r in d['rects']) / d['k']

px = {i: rows(i) * size[i] * BASE.get(i, 1) for i in kits if os.path.exists(os.path.join(R, 'data/clips/%s-idle.js' % i))}
ppi = px['tom'] / inch['tom']
missing = [i for i in kits if i not in px and i not in PAINTED]
if '--browser' in sys.argv:
    url = sys.argv[sys.argv.index('--url') + 1] if '--url' in sys.argv else 'http://localhost:8000/index.html'
    from playwright.sync_api import sync_playwright
    JS = """async(ids)=>{const o={};for(const id of ids){const sp=BATTLE_SPRITES[id];let res=null;
      for(let k=0;k<60&&!res;k++){const c=document.createElement('canvas');c.width=900;c.height=900;const g=c.getContext('2d'),old=gfx;gfx=g;
        try{drawSprite(sp.idle,sp.pal,10,10,sp.scale,{})}finally{gfx=old;}
        const d=g.getImageData(0,0,900,900).data;let t=-1,b=-1;
        for(let y=0;y<900;y++) for(let x=0;x<900;x++) if(d[(y*900+x)*4+3]>40){if(t<0)t=y;b=y;break;}
        if(t>=0) res=b-t+1; else await new Promise(r=>setTimeout(r,250));}
      o[id]=res;}return o}"""
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(); pg.goto(url, timeout=120000)
        pg.wait_for_function("()=>window.__LE&&typeof BATTLE_SPRITES!=='undefined'", timeout=120000)
        got = pg.evaluate(JS, PAINTED); b.close()
    for i in PAINTED:
        if got.get(i): px[i] = got[i]
        else: missing.append(i)
bad = len(missing)
for i in missing: print('%-7s no idle video and not measured  FAIL' % i)
for i, v in px.items():
    want = inch[i] * ppi; ok = abs(v / want - 1) <= TOL; bad += not ok
    print('%-7s %5.1f px, real height wants %5.1f px  %s' % (i, v, want, 'ok' if ok else 'FAIL'))
if '--browser' not in sys.argv: print('(painted %s checked only with --browser)' % ', '.join(PAINTED))
print('battle heights', 'ok' if not bad else 'FAIL'); sys.exit(1 if bad else 0)
