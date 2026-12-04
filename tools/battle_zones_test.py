#!/usr/bin/env python3
"""Battle stage zones test (bghd1, Tom 2026-12-01: "characters are allowed to take up ... 2/3 of the bottom of the screen, cause that's where we know land is gonna be").

data/battle-stage-zones.json is the one rule for every battle background. This test fails when:
  Z1  the zone file is not sane (a lift above 0.30, or a lifted bake that changes the size) (the ground line is not one third down, the feet box leaves the ground, a band is upside down);
  Z2  a battle background the game knows (BG_FILES in engine/battle-draw.js, plus 18-dinner-table) has no bghd-<file> entry in the Art Library;
  Z3  a bghd prompt lacks the layout lines, the size or 2k, has no bake, uses a banned word (left, right, era or pixel words), or is over 420 words;
  Z4  (skipped with --quick) a fight at the Duo unfolded or desktop sizes draws a foot outside the feet box or a head above the bodies band.
Usage (repo root): python3 tools/battle_zones_test.py [--quick]      prints FAILS: [] when all pass.
"""
import json, os, re, subprocess, sys, threading, http.server, socketserver, functools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Z = json.load(open(os.path.join(ROOT, 'data', 'battle-stage-zones.json'))); zn = Z['zones']
fails = []
# Z1
if abs(Z['ground_line'] - 1 / 3) > .01: fails.append('Z1 ground line is not one third down')
for k, v in zn.items():
    for ax in ('x', 'y'):
        if ax in v and not (0 <= v[ax][0] < v[ax][1] <= 1): fails.append(f'Z1 {k}.{ax} out of order {v[ax]}')
if zn['feet']['y'][0] < Z['ground_line'] + .05: fails.append('Z1 the feet box starts less than 5% below the ground line')
if zn['feet']['y'][1] > zn['bottom_ui']['y'][0]: fails.append('Z1 the feet box runs into the card strip')
for k, v in (Z.get('lift') or {}).items():
    if not (0 < v <= .30): fails.append(f'Z1 lift {k} {v} out of range')
# Z1b: a lifted bake keeps the full size
if Z.get('lift'):
    import importlib.util, tempfile
    from PIL import Image
    sp = importlib.util.spec_from_file_location('bbg', os.path.join(ROOT, 'tools', 'sprite-bake', 'bake_battle_bg.py')); bbg = importlib.util.module_from_spec(sp); sp.loader.exec_module(bbg)
    with tempfile.TemporaryDirectory() as td:
        k = next(iter(Z['lift'])); src = os.path.join(td, 'a.png'); dst = os.path.join(td, 'a.webp')
        Image.new('RGB', (2816, 1584), (90, 60, 30)).save(src); bbg.bake(k, src, dst)
        if Image.open(dst).size != (Z['picture']['w'], Z['picture']['h']): fails.append('Z1b a lifted bake changed the size')
# Z2, Z3
E = json.loads(subprocess.run(['node', '-e', "process.stdout.write(JSON.stringify(require('./tools/art-library/battle-prompts.js').entries))"], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
ids = {e['id']: e for e in E}
draw = open(os.path.join(ROOT, 'engine', 'battle-draw.js'), encoding='utf-8').read()
files = set(re.findall(r":'(\d\d[ab]?-[a-z-]+)'", re.search(r'const BG_FILES=\{(.*?)\};', draw, re.S).group(1))) | {'18-dinner-table'}
for f in sorted(files):
    if 'bghd-' + f not in ids: fails.append(f'Z2 no Art Library entry bghd-{f}')
BAN = re.compile(r'\b(left|right|16-bit|32-bit|snes|super nintendo|final fantasy|chrono trigger|pixel|retro|sprite)\b', re.I)
NEED = ['one third of the way down', 'Bottom two thirds:', 'Top third:', 'walkable ground from edge to edge', f"{Z['prompt_wh'][0]} x {Z['prompt_wh'][1]}", 'middle 70 percent']
for e in E:
    p = e['prompt']
    for n in NEED:
        if n not in p: fails.append(f"Z3 {e['id']}: missing {n!r}")
    if BAN.search(p): fails.append(f"Z3 {e['id']}: banned word {BAN.search(p).group(0)!r}")
    if len(p.split()) > 420: fails.append(f"Z3 {e['id']}: {len(p.split())} words")
    if e.get('res') != Z['picture']['res'] or e.get('ar') != Z['picture']['ar']: fails.append(f"Z3 {e['id']}: res/ar")
    b = e.get('bake') or {}
    if b.get('script') != 'bake_battle_bg.py' or b.get('args') != [e['id'][5:]]: fails.append(f"Z3 {e['id']}: bake")
    if '—' in p: fails.append(f"Z3 {e['id']}: em dash")
# Z4
if '--quick' not in sys.argv:
    from playwright.sync_api import sync_playwright
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    class Srv(socketserver.ThreadingTCPServer):
        allow_reuse_address = True; daemon_threads = True
    srv = Srv(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); PORT = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    FIGHTS = [0, 1, 4, 5, 9, 21, 26]   # 2 front, front and back, Elite and back, boss, 4 grown-ups, 3 front with a 3-member party, a boss that calls adds
    M = """()=>{ const cv=B3SB.cv,g=B3SB.g,F=B3.F,o=[];
     for(const u of F.party){ const f=B3SB.fam[u.key]; if(!f) continue; const h=(B3SB_FAM_H[u.id]||150*B3_GROW)*g.ks*g.z/cv.k; o.push([u.id,f.cx/576,f.base/324,(f.base-h)/324]); }
     for(const f of F.foes){ const L=B3P.foe[f.key]; if(!L) continue; o.push([f.id,L.px/576,L.py/324,(L.py-L.def.sprite.length*L.sc)/324]); }
     return o; }"""
    fx, fy, by = zn['feet']['x'], zn['feet']['y'], zn['bodies']['y']
    seen = []
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for W, H in Z['measured']['sizes']:
            pg = br.new_page(viewport={'width': W, 'height': H}, has_touch=True)
            pg.goto(f'http://127.0.0.1:{PORT}/index.html'); pg.wait_for_function('()=>window.__LE&&window.__LE.b3Lab', timeout=90000)
            for i in FIGHTS:
                pg.evaluate("(i)=>{ b3LabReset(); splash.active=false; document.getElementById('splash').hidden=true; b3Lab(i,{seed:7}); }", i)
                try: pg.wait_for_function("()=>window.__LE.battle.state==='command'&&B3.actor", timeout=60000)
                except Exception: fails.append(f'Z4 {W}x{H} fight {i} did not start'); continue
                pg.wait_for_timeout(400)
                for who, x, y, top in pg.evaluate(M):
                    seen.append(y)
                    if not (fx[0] <= x <= fx[1] and fy[0] <= y <= fy[1]): fails.append(f'Z4 {W}x{H} fight {i}: {who} feet at {x:.2f},{y:.2f} outside the feet box')
                    if top < by[0]: fails.append(f'Z4 {W}x{H} fight {i}: {who} head at {top:.2f}, above the bodies band')
            pg.close()
    if seen: print(f'feet measured y {min(seen):.2f} to {max(seen):.2f} (feet box {fy[0]} to {fy[1]}, ground line {Z["ground_line"]:.2f})')
print('FAILS:', json.dumps(fails, indent=1))
sys.exit(1 if fails else 0)
