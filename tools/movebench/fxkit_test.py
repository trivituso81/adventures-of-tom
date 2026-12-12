#!/usr/bin/env python3
"""movebench/fxkit_test.py (animpace1b, card c-animpace1): the shared painted effects kit, engine/b3-fxkit.js. No browser.

Tom's override O3 (2026-12-11 21:45), eye rule E12: every effect is drawn from the baked painted sheets of data/vfx-paint.js (vpDraw); no ring, puff, ribbon, heart, confetti bar or
pixel word drawn in code, except the Gamer Geek retro steps marked retro: true.

  K1 to K8  tools/movebench/fxkit_check.js runs the kit in an empty sandbox: each preset in each flavor draws only painted cells; layers by tier are 2, 3, 4, 4, 6; hit-stop frames by tier;
            `only`; the routed old steps (glow, flash, rings, poof, ribbon, heart, sprinkles, BREAK, the thing in flight); the automatic hit; a throwing effect is dropped and never breaks
            a fight; the camera; afterimages.
  S1  the kit's own source makes no drawing call of its own (no fill, stroke, arc, ellipse, rect, text, gradient or path)
  S2  the code-drawn things it replaced are gone from the engine: the eight-square burst, the code ball, the white blink, the flat flash, the code glows, rings, poof, ribbon, heart,
      sprinkle bars, the two generic code effects, the code props of the three projectile engines
  S3  move files: no pixel words unless retro: true, and retro: true only in Tom's Gamer Geek files; every fx step names a real preset or primitive
  S4  index.html loads the kit after the painted sheets and the effects library and before the stage engine
Usage (repo root): python3 -I tools/movebench/fxkit_test.py   (prints FAILS: [] when all pass)"""
import glob, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
rd = lambda f: open(os.path.join(ROOT, f), encoding='utf-8').read()
fails = []
def check(name, ok, info=''):
    print(('ok   ' if ok else 'FAIL ') + name + ((' | ' + str(info)[:300]) if info and not ok else ''))
    if not ok: fails.append(name)

p = subprocess.run(['node', os.path.join(HERE, 'fxkit_check.js')], capture_output=True, text=True, cwd=ROOT)
if p.returncode or not p.stdout.strip(): check('K0 fxkit_check.js ran', False, p.stderr[-400:])
else:
    for c in json.loads(p.stdout)['checks']: check(c['name'], c['pass'], c['info'])

# S1: the kit draws through vpDraw and drawSprite only
src = rd('engine/b3-fxkit.js'); code = '\n'.join(l.split('//')[0] for l in src.split('\n'))
draws = sorted(set(re.findall(r'\b(?:gfx|g)\.(fillRect|strokeRect|clearRect|arc|ellipse|fillText|strokeText|beginPath|closePath|fill|stroke|moveTo|lineTo|bezierCurveTo|quadraticCurveTo|rect|createRadialGradient|createLinearGradient|drawImage)\(', code)))
globs = sorted(set(re.findall(r'(?<![\w.])(rect|ellipse|label|line|circle)\(', code)))
check('S1 engine/b3-fxkit.js makes no drawing call of its own (it draws through vpDraw, and a body\'s afterimage through drawSprite)', not draws and not globs, draws + globs)
check('S1b it does draw through vpDraw and drawSprite', 'vpDraw(' in code and 'drawSprite(' in code)

# S2: what it replaced is gone
play = rd('engine/b3-play.js'); stage = rd('engine/b3-stage.js'); vfx = rd('engine/b3-vfx.js'); lib = rd('engine/vfx-library.js')
gone = [('engine/b3-play.js', play, ["kind:'burst'", "kind==='burst'", 'flashUntil', 'B3P.flash', "ellipse(x,y,8,8", 'flash=e<']),
        ('engine/b3-stage.js', stage, ['b3gDrawGlows', 'b3gDrawSprinkles', 'lflash', 'B3G.glows', 'B3G.spr', "kind==='rings'", "kind==='poof'", "kind==='ribbon'", "kind==='heart'", "kind:'rings'", "kind:'poof'", "kind:'ribbon'", "kind:'heart'", "B3P.fx.push({kind:'burst'"]),
        ('engine/b3-vfx.js', vfx, ['vfx_core_clobber_impact:(g', 'vfx_red_stud_led_ping:(g'])]
left = ['%s: %s' % (f, n) for f, s, names in gone for n in names if n in s]
check('S2 the eight-square burst, the white blink, the flat flash, the code glows, rings, poof, ribbon, heart, sprinkle bars and the two generic code effects are gone from the engine', not left, left)
m = re.search(r'function vlProp\(g,id,x,y,r,rot,col\)\{(.*?)\n', lib)
check('S2b the three projectile engines throw a painted light (vlProp draws nothing in code)', bool(m) and 'b3fPropCell' in m.group(1) and not re.search(r'g\.(ellipse|rect|arc|fill|stroke)\(', m.group(1)), m.group(1)[:200] if m else 'vlProp not found')
check('S2c the routed steps call the kit', all(n in stage for n in ('b3fGlow(', 'b3fFlash(', 'b3fRings(', 'b3fPoof(', 'b3fRibbon(', 'b3fHeart(', 'b3fSprinkles(', 'b3fDrawBack(', 'b3fDrawFront(', "case 'fx'")) and 'b3fHit(b)' in play and 'b3fDrawProj(' in play and 'b3fCamAt(' in play and 'b3fTrail(' in play)

# S3: the move files
RETRO_OK = {'move-konami-code.json', 'move-cartridge-blow.json'}   # Tom's Gamer Geek Vibe: Konami Code glyphs, CHEAT ACCEPTED, +30 LIVES, Cartridge Blow PFFFFT
PRESETS = ('T1-tap', 'T2-strike', 'T3-slam', 'T4-burst', 'T5-limit'); PRIMS = ('aura', 'trail', 'light', 'cam', 'shockwave', 'emitter', 'hitstop', 'burst')
pix = []; retro = []; badfx = []; nfx = 0
def walk(o, f):
    if isinstance(o, dict):
        f(o)
        for v in o.values(): walk(v, f)
    elif isinstance(o, list):
        for v in o: walk(v, f)
for path in sorted(glob.glob(os.path.join(ROOT, 'data', 'moves', '*.json'))):
    name = os.path.basename(path); d = json.load(open(path, encoding='utf-8'))
    def f(o, name=name):
        global nfx
        if o.get('do') == 'words' and o.get('style') not in ('story', 'pill') and o.get('retro') is not True: pix.append('%s: %s' % (name, o.get('text') or 'glyphs'))
        if o.get('retro') is True and name not in RETRO_OK: retro.append(name)
        if o.get('do') == 'fx':
            nfx += 1
            if not ((o.get('preset') in PRESETS) ^ (o.get('prim') in PRIMS)): badfx.append('%s: %s' % (name, json.dumps(o)[:80]))
    walk(d.get('live'), f); walk(d.get('draft'), f)
check('S3 no move file has pixel words (a words step with no style) unless it is marked retro: true', not pix, pix)
check('S3b retro: true is only in Tom\'s Gamer Geek files (Konami Code, Cartridge Blow)', not retro, retro)
check('S3c every fx step (%d) names one real preset or one real primitive' % nfx, not badfx and nfx > 0, badfx)

# S4: load order
ix = rd('index.html'); pos = lambda s: ix.find(s)
check('S4 index.html loads engine/b3-fxkit.js once, after data/vfx-paint.js, engine/vfx-paint.js and engine/vfx-library.js, before engine/b3-stage.js',
      ix.count('engine/b3-fxkit.js') == 1 and max(pos('data/vfx-paint.js'), pos('engine/vfx-paint.js'), pos('engine/vfx-library.js')) < pos('engine/b3-fxkit.js') < pos('engine/b3-stage.js'))
# S5 to S7 (animpace1c): the automatic life of held parts is wired, has its table, and is marked so a move's end clears it
stage = rd('engine/b3-stage.js'); spec = rd('engine/b3-spec.js')
check('S5 index.html loads data/b3-still.js once, and the file is one string of 0 and 1 a clip', ix.count('data/b3-still.js') == 1 and len(re.findall(r'^"[a-z0-9_]+":"[01]+",?$', rd('data/b3-still.js'), re.M)) > 100)
check('S6 the stage engine hands a family move of parts to b3fLifeBegin, draws the life transforms (squash, lean) and clears the mover\'s at the move\'s end',
      "b3fLifeBegin(R,head,PL,steps,env.hits.map((h,k)=>hitMoment(k)),end)" in stage and "o.kind==='squash'" in stage and "o.kind==='lean'" in stage and "B3G.tfs=B3G.tfs.filter(o=>!(o.life&&o.key===src))" in stage)
check('S7 a part and an assembly carry life: false from the move file to the game (engine/b3-spec.js)', "life:p.life===false?false:null" in spec and "life:A.life===false?false:null" in spec)
print('FAILS:', json.dumps(fails) if fails else '[]'); sys.exit(1 if fails else 0)
