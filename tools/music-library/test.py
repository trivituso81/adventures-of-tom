#!/usr/bin/env python3
"""Headless test for music.html (Music Library) against the fake ElevenLabs stub. No real keys.
Run from the repo root:  python3 tools/music-library/test.py   (starts its own servers; screens go to tools/shots/music-*.png)
keysecrets4: takes are made by the music-gen Action, not by the page. The test plays GitHub with tools/art-library/stub.py, plays the Action by running the
real tools/music-library/musicgen.py against a local bare git remote (ElevenLabs is stub.py), and serves branch `musicgen` from a folder.
Checks: the index loads and every chip row adds up to the track count, search and filters, the page holds no ElevenLabs key and sends nothing to ElevenLabs, a missing GitHub
token explains itself, a make needs two taps (credit estimate shown) and commits data/music-requests.json ("music: make <id>"), the Action's refusal (a wrong
key) is shown on the card, the request the stub saw (prompt plus the loop wording, length, instrumental), the take is kept and Used, a second take and Use / Built into the game / Delete switching, many at once (two at a time), Export music takes, and that the real game
(index.html) picks the Used take through mcFetch while every other track still comes from music/. Both orientations are looked at."""
import os, sys, subprocess, time, json, asyncio, base64, tempfile, functools, http.server, socketserver, threading, shutil, urllib.request
from playwright.async_api import async_playwright
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
SHOTS = os.path.join(ROOT, 'tools', 'shots'); os.makedirs(SHOTS, exist_ok=True)
def free_port():
    import socket
    with socket.socket() as k:
        k.bind(('127.0.0.1', 0)); return k.getsockname()[1]
# Free ports each run (the night run of 2026-12-05 died on a fixed port that was still taken).
WEB, STUB, GHS, BRS = free_port(), free_port(), free_port(), free_port()
TMP = tempfile.mkdtemp(prefix='musictest-'); SERVED = TMP + '/served'; os.makedirs(SERVED)
REMOTE, WORK = TMP + '/remote.git', TMP + '/work'
SEEN = set()
def sh(*a, cwd=None, env=None): return subprocess.run(a, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
class Cors(http.server.SimpleHTTPRequestHandler):
    def end_headers(self): self.send_header('Access-Control-Allow-Origin', '*'); self.send_header('Cache-Control', 'no-store'); super().end_headers()
    def log_message(self, *a): pass
def gh_log(): return json.load(urllib.request.urlopen('http://127.0.0.1:%d/log' % GHS))
def setup_remote():
    sh('git', 'init', '-q', '--bare', '-b', 'main', REMOTE); os.makedirs(WORK + '/data')
    open(WORK + '/data/seed.txt', 'w').write('x'); sh('git', 'init', '-q', '-b', 'main', cwd=WORK); sh('git', 'remote', 'add', 'origin', REMOTE, cwd=WORK)
    g = ('git', '-c', 'user.name=t', '-c', 'user.email=t@t'); sh(*g, 'add', '-A', cwd=WORK); sh(*g, 'commit', '-q', '-m', 'seed', cwd=WORK); assert sh('git', 'push', '-q', 'origin', 'main', cwd=WORK).returncode == 0
def act(key='test'):
    """The Action: take the queue the page committed to GitHub (the stub), run musicgen.py for real, and serve what branch musicgen then holds."""
    f = json.load(urllib.request.urlopen('http://127.0.0.1:%d/files' % GHS)).get('data/music-requests.json')
    doc = json.loads(base64.b64decode(f['content'])); doc['requests'] = [r for r in doc['requests'] if r['at'] not in SEEN]; SEEN.update(r['at'] for r in doc['requests'])
    sh('git', 'fetch', '-q', 'origin', 'main', cwd=WORK); sh('git', 'reset', '-q', '--hard', 'origin/main', cwd=WORK)
    open(WORK + '/data/music-requests.json', 'w').write(json.dumps(doc, indent=1) + '\n')
    g = ('git', '-c', 'user.name=t', '-c', 'user.email=t@t'); sh(*g, 'add', '-A', cwd=WORK); sh(*g, 'commit', '-q', '-m', 'music: make test', cwd=WORK); sh('git', 'push', '-q', 'origin', 'main', cwd=WORK)
    env = dict(os.environ, ELEVENLABS_API_KEY=key, ELEVENLABS_BASE='http://127.0.0.1:%d' % STUB, ARTGEN_REMOTE='origin', CI='1')
    out = TMP + '/out%d' % int(time.time() * 1000)
    r = sh(sys.executable, '-I', ROOT + '/tools/music-library/musicgen.py', '--repo', WORK, '--out', out, env=env); print(r.stdout)
    for x in os.listdir(SERVED): shutil.rmtree(SERVED + '/' + x, ignore_errors=True) if os.path.isdir(SERVED + '/' + x) else os.remove(SERVED + '/' + x)
    sh('git', '--git-dir', REMOTE, 'archive', 'musicgen', '-o', TMP + '/b.tar'); sh('tar', '-xf', TMP + '/b.tar', '-C', SERVED)
    return r
fails = []
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m)
    if not c: fails.append(m)
def log():
    import urllib.request
    return json.load(urllib.request.urlopen('http://127.0.0.1:%d/log' % STUB))
IDX = json.load(open(os.path.join(ROOT, 'data', 'music-index.json')))['tracks']
N = len(IDX)  # read from the index, so a new track does not break the counts
N_CORE = sum(1 for t in IDX if t['group'] == 'Core')
N_CORE_J = sum(1 for t in IDX if t['group'] == 'Core' and t['kind'] == 'jingle')
async def main():
    web = subprocess.Popen([sys.executable, '-m', 'http.server', str(WEB)], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    stub = subprocess.Popen([sys.executable, os.path.join(ROOT, 'tools', 'music-library', 'stub.py'), str(STUB)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ghs = subprocess.Popen([sys.executable, os.path.join(ROOT, 'tools', 'art-library', 'stub.py'), str(GHS)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    socketserver.TCPServer.allow_reuse_address = True
    srv = None
    try:
        srv = socketserver.TCPServer(('127.0.0.1', BRS), functools.partial(Cors, directory=SERVED)); threading.Thread(target=srv.serve_forever, daemon=True).start()
        setup_remote(); time.sleep(3)
    except BaseException:
        web.terminate(); stub.terminate(); ghs.terminate()
        if srv: srv.shutdown()
        raise
    URL = 'http://localhost:%d/music.html?gh=http://127.0.0.1:%d&musicgen=http://127.0.0.1:%d&poll=1' % (WEB, GHS, BRS)
    try:
        import urllib.request
        stub_bytes = json.load(urllib.request.urlopen('http://127.0.0.1:%d/size' % STUB))['bytes']
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path=os.environ.get('CHROMIUM') or None, args=['--autoplay-policy=no-user-gesture-required'])
            ctx = await b.new_context(viewport={'width': 390, 'height': 844}, accept_downloads=True)
            pg = await ctx.new_page(); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e)))
            await pg.goto(URL); await pg.wait_for_selector('.card[data-id]')
            ok(await pg.locator('.card[data-id]').count() == N, '%d tracks listed' % N)
            for g in ('fGroup', 'fKind', 'fUse'):
                counts = await pg.eval_on_selector_all('#%s .chip:not(:first-of-type)' % g, 'els=>els.map(e=>+e.querySelector(".n").textContent)')
                ok(sum(counts) == N, '%s chip counts add up to %d (%s)' % (g, N, counts))
            kt = await pg.inner_text('#keys'); ok('no token' in kt and 'paste the ElevenLabs' not in kt, 'starts with no GitHub token and no ElevenLabs key box')
            # filters and search
            await pg.click('#fGroup .chip[data-v="Core"]')
            ok(await pg.locator('.card[data-id]').count() == N_CORE, 'Core shows %d tracks' % N_CORE)
            await pg.click('#fKind .chip[data-v="jingle"]')
            ok(await pg.locator('.card[data-id]').count() == N_CORE_J, 'Core + Jingle shows %d tracks' % N_CORE_J)
            await pg.click('#fKind .chip[data-v="*"]'); await pg.click('#fGroup .chip[data-v="*"]')
            await pg.fill('#q', 'boiler'); ok(await pg.locator('.card[data-id]').count() == 1, 'search finds the Boiler Room')
            await pg.fill('#q', ''); await pg.click('#fUse .chip[data-v="Boss room"]')
            ok(await pg.locator('.card[data-id]').count() == 6, 'Boss room shows 6 tracks')
            await pg.click('#fUse .chip[data-v="*"]')
            ok(await pg.locator('.card[data-id]').count() == N, 'clearing the chips brings all %d back' % N)
            # token handling
            await pg.click('[data-make="town"]'); await pg.click('[data-make="town"]')
            await pg.wait_for_selector('#m-town.err:has-text("Paste the GitHub token")')
            ok(True, 'make without a GitHub token explains itself')
            await pg.fill('#kx', 'test'); await pg.click('#sx')
            ok('token set' in await pg.inner_text('#keys'), 'token saved')
            # a make asks GitHub; a wrong ElevenLabs key shows the Action's refusal
            await pg.fill('[data-prompt="town"]', 'A tiny test tune on a ukulele.')
            await pg.fill('[data-len="town"]', '60')
            await pg.click('[data-make="town"]')
            ok('TAP AGAIN' in await pg.inner_text('[data-make="town"]') and 'credits' in await pg.inner_text('[data-make="town"]'), 'first tap shows the credit estimate and waits')
            await pg.click('[data-make="town"]')
            await pg.wait_for_selector('#m-town:has-text("Asked")')
            put = [x for x in gh_log() if x.get('path') == 'data/music-requests.json']
            ok(len(put) == 1 and put[0]['msg'] == 'music: make town' and put[0]['branch'] == 'main', 'one commit "music: make town" on main')
            ok(log() == [], 'the page sent nothing to ElevenLabs')
            r = act(key='wrong')
            await pg.wait_for_selector('#m-town.err:has-text("not made")', timeout=30000)
            ok('401' in await pg.inner_text('#m-town') and 'xk-' not in await pg.content(), 'the Action ran with a refused key and the card says so (401)')
            ok(len(await pg.locator('.card[data-id="town"] .take').all()) == 0 and await pg.locator('[data-make="town"]').is_enabled(), 'no take kept, MAKE is usable again')
            await pg.click('[data-make="town"]'); await pg.click('[data-make="town"]')
            await pg.wait_for_selector('#m-town:has-text("Asked")')
            act(key='test')
            await pg.wait_for_selector('.card[data-id="town"] .pill.live:has-text("Phone take v1")', timeout=30000)
            ok(True, 'take v1 made on GitHub, kept here and in the game')
            L = log()
            ok(len(L) == 1 and L[0]['ms'] == 60000 and L[0]['instrumental'] is True and L[0]['model'] == 'music_v2_5' and L[0]['format'] == 'auto', 'stub got length 60000 ms, instrumental, the default model music_v2_5 with output_format auto')
            ok(L[0]['prompt'].startswith('A tiny test tune') and L[0]['tail'].endswith('Family-friendly adventure game score.'), 'stub got the edited prompt plus the loop wording')
            ok('came back shorter' in await pg.inner_text('#m-town'), 'a loop that comes back short is flagged')
            # second take, on the old model chosen from the card (music_v1 stays selectable)
            ok(await pg.locator('[data-model="town"] option').count() == 3 and await pg.input_value('[data-model="town"]') == 'music_v2_5', 'the card offers 3 models and defaults to music_v2_5')
            await pg.select_option('[data-model="town"]', 'music_v1')
            await pg.click('[data-make="town"]'); await pg.click('[data-make="town"]')
            await pg.wait_for_selector('#m-town:has-text("Asked")')
            act()
            await pg.wait_for_selector('.card[data-id="town"] .pill.live:has-text("Phone take v2")', timeout=30000)
            L = log()
            ok(len(L) == 2 and L[1]['model'] == 'music_v1' and L[1]['format'] == 'mp3_44100_128', 'the second take went out as music_v1 with the old output format')
            await pg.click('[data-tks="town"]')
            ok('music_v1' in await pg.locator('.card[data-id="town"] .take').first.inner_text() and 'music_v2_5' in await pg.locator('.card[data-id="town"] .take').nth(1).inner_text(), 'the Takes list names the model of each take')
            ok(await pg.locator('.card[data-id="town"] .take').count() == 3, 'Takes list shows v2, v1 and the built-in track')
            await pg.click('[data-tuse$="town|1"]')
            await pg.wait_for_selector('.card[data-id="town"] .pill.live:has-text("Phone take v1")')
            ok(True, 'Use switches the game to the older take')
            await pg.click('[data-builtin="town"]')
            await pg.wait_for_selector('.card[data-id="town"] .pill:has-text("Built-in plays")')
            ok(True, 'Built into the game switches back')
            await pg.click('[data-tuse$="town|2"]')
            await pg.wait_for_selector('.card[data-id="town"] .pill.live:has-text("Phone take v2")')
            await pg.click('[data-tdel$="town|1"]'); await pg.click('[data-tdel$="town|1"]')
            await pg.wait_for_function('document.querySelectorAll(".card[data-id=town] .take").length==2')
            ok(True, 'Delete (two taps) removes a take and keeps the Used one')
            # hearing: play toggles
            await pg.click('[data-play="victory"]'); await pg.wait_for_function('document.querySelector("[data-play=victory]").textContent.includes("Stop")')
            await pg.click('[data-play="victory"]'); await pg.wait_for_function('!document.querySelector("[data-play=victory]").textContent.includes("Stop")')
            ok(True, 'Play and Stop work')
            await pg.click('[data-loop="battle"]'); await pg.wait_for_function('document.querySelector("[data-loop=battle]").textContent.includes("Stop")')
            await pg.click('[data-loop="battle"]'); await pg.wait_for_function('!document.querySelector("[data-loop=battle]").textContent.includes("Stop")')
            ok(True, 'Loop test starts and stops')
            ok(await pg.locator('[data-loop="victory"]').count() == 0, 'jingles have no Loop test')
            # many at once
            await pg.select_option('[data-model="pier"]', 'music_v2')
            await pg.check('[data-sel="row"]'); await pg.check('[data-sel="pier"]')
            ok('2 selected' in await pg.inner_text('#bar'), 'bar shows 2 selected')
            await pg.click('#remake'); ok('TAP AGAIN' in await pg.inner_text('#remake') and 'credits' in await pg.inner_text('#remake'), 'Remake 2 shows the credit estimate first')
            await pg.click('#remake')
            await pg.wait_for_selector('#m-row:has-text("Asked")')
            puts = [x for x in gh_log() if x.get('path') == 'data/music-requests.json']
            ok(len(puts) == 4 and puts[-1]['msg'] == 'music: make row, pier', 'many at once is ONE commit "music: make row, pier"')
            act()
            await pg.wait_for_function('document.querySelector(".card[data-id=row] .pill.live")&&document.querySelector(".card[data-id=row] .pill.live").textContent.includes("Phone take")&&document.querySelector(".card[data-id=pier] .pill.live")&&document.querySelector(".card[data-id=pier] .pill.live").textContent.includes("Phone take")', timeout=45000)
            await pg.wait_for_selector('#bar[hidden]', state='attached', timeout=15000)
            ok(len(log()) == 4, 'many at once made two more takes (4 calls in all)')
            ok(sorted(x['model'] for x in log()[2:]) == ['music_v2', 'music_v2_5'], 'each remade card used its own model (row default v2.5, pier v2)')
            # show filters
            await pg.click('#fShow .chip[data-v="phone"]'); ok(await pg.locator('.card[data-id]').count() == 3, 'Re-made on this phone lists the 3 tracks with takes')
            await pg.click('#fShow .chip[data-v="none"]'); ok(await pg.locator('.card[data-id]').count() == N - 3, 'No take on this phone lists the other %d' % (N - 3))
            await pg.click('#fShow .chip[data-v="all"]')
            await pg.screenshot(path=os.path.join(SHOTS, 'music-portrait.png'))
            await pg.locator('.card[data-id="town"]').scroll_into_view_if_needed(); await pg.locator('.card[data-id="town"]').screenshot(path=os.path.join(SHOTS, 'music-card-portrait.png'))
            await pg.screenshot(path=os.path.join(SHOTS, 'music-portrait-bar.png'))
            # export
            async with pg.expect_download() as dl: await pg.click('#exp')
            d = await dl.value; path = await d.path(); ex = json.load(open(path))
            ok(d.suggested_filename == 'local-music-export.json' and sorted(t['id'] for t in ex['tracks']) == ['pier', 'row', 'town'], 'export file holds the 3 Used takes')
            ok(all(len(base64.b64decode(t['mp3'])) == stub_bytes and t['prompt'] and t['len'] for t in ex['tracks']) and {t['id']: t['model'] for t in ex['tracks']} == {'town': 'music_v1', 'row': 'music_v2_5', 'pier': 'music_v2'}, 'each exported take has its mp3, prompt, length and model')
            ok(not errs, 'no page errors in portrait: %s' % errs)
            # the game picks the Used take
            g = await ctx.new_page(); gerrs = []
            g.on('pageerror', lambda e: gerrs.append(str(e)))
            await g.goto('http://localhost:%d/index.html?nosw' % WEB)
            await g.wait_for_function('typeof lmTake==="function"&&typeof mcFetch==="function"', timeout=180000)
            res = await g.evaluate('''async()=>{const t=await mcFetch('town'),r=await mcFetch('row'),k=await mcFetch('victory'),n=await fetch('music/victory.mp3').then(x=>x.arrayBuffer()),n2=await fetch('music/town.mp3').then(x=>x.arrayBuffer());
              return {town:t.byteLength,row:r.byteLength,victory:k.byteLength,victoryNet:n.byteLength,townNet:n2.byteLength,use:[...LOCALMUSIC.use]};}''')
            ok(res['town'] == stub_bytes and res['town'] != res['townNet'], 'the game plays the Used phone take for town (%d bytes, built-in is %d)' % (res['town'], res['townNet']))
            ok(res['row'] == stub_bytes and res['victory'] == res['victoryNet'], 'row has a take, victory stays on the built-in file')
            ok(len(res['use']) == 3, 'the game sees 3 picked takes')
            # a track switched back to built-in goes back to music/
            await pg.click('[data-builtin="town"]'); await pg.wait_for_selector('.card[data-id="town"] .pill:has-text("Built-in plays")')
            g2 = await ctx.new_page(); await g2.goto('http://localhost:%d/index.html?nosw' % WEB)
            await g2.wait_for_function('typeof lmTake==="function"', timeout=180000)
            r2 = await g2.evaluate('''async()=>{const t=await mcFetch('town'),n=await fetch('music/town.mp3').then(x=>x.arrayBuffer());return [t.byteLength,n.byteLength];}''')
            ok(r2[0] == r2[1], 'after "Built into the game" the game uses music/town.mp3 again')
            ok(not gerrs, 'no page errors in the game: %s' % gerrs)
            await ctx.close()
            # landscape
            c2 = await b.new_context(viewport={'width': 852, 'height': 393}); p2 = await c2.new_page(); e2 = []
            p2.on('pageerror', lambda e: e2.append(str(e)))
            await p2.goto(URL); await p2.wait_for_selector('.card[data-id]')
            ok(await p2.locator('.card[data-id]').count() == N, 'landscape lists %d tracks' % N)
            await p2.screenshot(path=os.path.join(SHOTS, 'music-landscape.png'))
            await p2.locator('.card[data-id]').first.scroll_into_view_if_needed(); await p2.screenshot(path=os.path.join(SHOTS, 'music-landscape-card.png'))
            ok(not e2, 'no page errors in landscape: %s' % e2)
            await b.close()
    finally:
        web.terminate(); stub.terminate(); ghs.terminate(); srv.shutdown()
    print('FAILS:', fails)
    sys.exit(1 if fails else 0)
asyncio.run(main())
