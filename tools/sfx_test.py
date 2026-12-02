# sfxclips1 test: ElevenLabs sound effects as battle sounds and as cues of spoken lines (engine/sfx-clips.js, data/sfx-clips.js, data/voice-cues.js, tools/sfx/sfxgen.py).
# Usage (repo root): python3 tools/sfx_test.py     Env: CHROMIUM = browser binary (default /usr/bin/google-chrome when it exists)
import os, sys, json, re, io, wave, math, struct, threading, http.server, socketserver, functools, tempfile, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, 'sfx')); sys.path.insert(0, os.path.join(HERE, 'movebench'))
import sfxgen, schema
fails = []
def check(name, ok, info=''):
    print(('ok   ' if ok else 'FAIL ') + name + (' ' + str(info) if info != '' else ''))
    if not ok: fails.append(name)

# ---- 1. the files agree with each other
reg = sfxgen.load_registry(ROOT)
sounds = set(schema.sound_names())
check('S1 every registered sound is also a synthesized sound of the sfx table (the fallback, and a name move files accept)', all(k in sounds for k in reg), [k for k in reg if k not in sounds])
s = open(os.path.join(ROOT, 'data', 'voice-cues.js'), encoding='utf-8').read()
cues = json.loads(re.sub(r';\s*$', '', s[s.index('const VOICE_CUES=') + 17:].strip()))
ok = True
for key, cu in cues.items():
    if not isinstance(cu.get('cues'), list) or not cu['cues']: ok = False
    for q in cu.get('cues', []):
        if q.get('sfx') not in reg: ok = False; print('   unknown sound', q.get('sfx'))
        at = q.get('at')
        if not (at == 'end' or (isinstance(at, (int, float)) and not isinstance(at, bool))): ok = False
check('S2 every voice cue names a registered sound and a time', ok)
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('S3 the raspberry cue is keyed to the exact words of Rose\'s raspberry line', "raspberry_blow:['Pbbbbbt!']" in lines and 'rose|Pbbbbbt!' in cues)
w = open(os.path.join(ROOT, 'engine', 'b3-whoopee.js'), encoding='utf-8').read()
check('S4 the whoopee blast plays the whoopeeFart sound', "b3Sfx('whoopeeFart')" in w)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
a, b, c = (idx.find('src="%s' % f) for f in ('data/sfx-clips.js', 'data/voice-cues.js', 'engine/sfx-clips.js'))
check('S5 index.html loads the registry and the cues before the engine file, after speech.js', 0 < idx.find('engine/speech.js') < a < c and b < c)

# ---- 2. the generator, against a stand-in for ElevenLabs
class H(http.server.BaseHTTPRequestHandler):
    seen = []
    def log_message(self, *a): pass
    def do_POST(self):
        n = int(self.headers.get('Content-Length') or 0); body = json.loads(self.rfile.read(n) or b'{}')
        H.seen.append((self.path, self.headers.get('xi-api-key'), body))
        self.send_response(200); self.send_header('Content-Type', 'audio/mpeg'); self.end_headers(); self.wfile.write(b'ID3fake-mp3-' + body['text'][:8].encode())
srv = socketserver.TCPServer(('127.0.0.1', 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
tmp = tempfile.mkdtemp()
try:
    for d in ('data', 'docs'): os.makedirs(os.path.join(tmp, d))
    shutil.copy(os.path.join(ROOT, 'data', 'sfx-clips.js'), os.path.join(tmp, 'data'))
    open(os.path.join(tmp, 'docs', 'CHANGES.md'), 'w').write('# Changes\n\n')
    for cmd in (['init', '-q', '-b', 'main'], ['add', '-A'], ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '-m', 'init']):
        subprocess.run(['git', '-C', tmp] + cmd, check=True)
    env = dict(os.environ, ELEVENLABS_BASE='http://127.0.0.1:%d' % srv.server_address[1], ELEVENLABS_API_KEY='k-test', GITHUB_RUN_NUMBER='7')
    env.pop('COSTS_LOG_REPO', None)
    gen = [sys.executable, '-I', os.path.join(HERE, 'sfx', 'sfxgen.py'), '--repo', tmp]
    p = subprocess.run(gen + ['--dry-run'], capture_output=True, text=True, env=env)
    check('S6 a dry run sends nothing and writes nothing', p.returncode == 0 and not H.seen and not os.path.exists(os.path.join(tmp, 'sfx')), p.stdout[-120:])
    p = subprocess.run(gen + ['--cap-secs', '1'], capture_output=True, text=True, env=env)
    check('S7 over the cap of seconds: nothing is sent', p.returncode == 2 and not H.seen)
    p = subprocess.run(gen + ['--no-push'], capture_output=True, text=True, env=env)
    check('S8 a run makes both files, asks for the registry\'s length and influence, and commits', p.returncode == 0 and len(H.seen) == 2
          and all(x[0].startswith('/v1/sound-generation') and x[1] == 'k-test' and x[2]['model_id'] == 'eleven_text_to_sound_v2' for x in H.seen)
          and {x[2]['duration_seconds'] for x in H.seen} == {reg['whoopeeFart']['secs'], reg['raspberry']['secs']}, p.stdout[-200:])
    man = json.load(open(os.path.join(tmp, 'sfx', 'manifest.json')))
    check('S9 the manifest holds each rev and the files exist', all(man['sounds'][k]['rev'] == reg[k]['v'] and os.path.getsize(os.path.join(tmp, 'sfx', k + '.mp3')) > 0 for k in reg))
    check('S10 CHANGES.md got the entry for build sfx-7', open(os.path.join(tmp, 'docs', 'CHANGES.md')).read().startswith('## sfx-7 '))
    n = len(H.seen)
    p = subprocess.run(gen + ['--no-push'], capture_output=True, text=True, env=env)
    check('S11 a second run has nothing to make and sends nothing', p.returncode == 0 and len(H.seen) == n and 'nothing to make' in p.stdout)
    p = subprocess.run(gen + ['--ids', 'raspberry', '--force', '--no-push'], capture_output=True, text=True, env=env)
    check('S12 --ids with --force makes only that one again', len(H.seen) == n + 1 and H.seen[-1][2]['text'] == reg['raspberry']['text'])
    env2 = dict(env); env2['ELEVENLABS_API_KEY'] = ''
    p = subprocess.run(gen + ['--force', '--no-push'], capture_output=True, text=True, env=env2)
    check('S13 no key: nothing is sent, exit 2', p.returncode == 2 and len(H.seen) == n + 1)
finally:
    srv.shutdown(); shutil.rmtree(tmp, ignore_errors=True)

# ---- 3. the engine, in a browser
def wav_bytes():
    b = io.BytesIO(); w = wave.open(b, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(22050)
    w.writeframes(b''.join(struct.pack('<h', int(8000 * math.sin(i / 8.0))) for i in range(22050))); w.close(); return b.getvalue()
WAV = wav_bytes()
from playwright.sync_api import sync_playwright
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
web = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(Q, directory=ROOT)); port = web.server_address[1]
threading.Thread(target=web.serve_forever, daemon=True).start()
with sync_playwright() as pw:
    kw = {'args': ['--headless=new', '--no-proxy-server', '--autoplay-policy=no-user-gesture-required']}
    exe = os.environ.get('CHROMIUM') or ('/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
    if exe: kw['executable_path'] = exe
    br = pw.chromium.launch(**kw)
    ctx = br.new_context(viewport={'width': 430, 'height': 860}, service_workers='block'); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    serve_files = {'on': False}
    def route(r):
        if serve_files['on']: r.fulfill(status=200, body=WAV, content_type='audio/mpeg')
        else: r.fulfill(status=404, body='no')
    pg.route('**/sfx/*.mp3*', route)
    pg.goto('http://127.0.0.1:%d/index.html' % port); pg.wait_for_function('()=>window.__LE&&window.__LE.b2Start', timeout=120000); pg.wait_for_timeout(1500)
    pg.mouse.click(215, 430); pg.wait_for_timeout(300)
    pg.evaluate("()=>{ splash.active=false; document.getElementById('splash').hidden=true; audio(); }")
    pg.wait_for_function("()=>sound.ctx&&sound.ctx.state==='running'", timeout=20000)
    pg.evaluate("""()=>{ window.XT={tuba:0,clip:0,src:0,plays:[]}; const o=sfx.tubaBlast; sfx.tubaBlast=function(...a){ XT.tuba++; return o.apply(sfx,a); };
      if(window.speechSynthesis) speechSynthesis.speak=function(){ XT.clip++; };   // the raspberry line has no baked clip yet (f -1): it is spoken by speech synthesis, counted here too
      const pc=playClip; playClip=function(...a){ XT.clip++; return pc.apply(null,a); };
      const cs=sound.ctx.createBufferSource.bind(sound.ctx); sound.ctx.createBufferSource=function(){ XT.src++; return cs(); };
      const pa=sfxcPlayAt; sfxcPlayAt=function(id,when,g){ const r=pa(id,when,g); XT.plays.push([id,when,g,r]); return r; }; }""")
    pg.evaluate("()=>sfxcLoad('whoopeeFart')"); pg.wait_for_timeout(800)
    r = pg.evaluate("()=>{ sfx.whoopeeFart(); return {tuba:XT.tuba,failed:SFXC.failed.has('whoopeeFart')}; }")
    check('E1 no file yet (404): the whoopee fart falls back to the synthesized tuba blast', r['tuba'] == 1 and r['failed'], r)
    pg.evaluate("()=>{ SFXC.failed.clear(); }")
    pg.evaluate("()=>{ XT.clip=0; say('rose','raspberry_blow'); }"); pg.wait_for_timeout(400); r = pg.evaluate("()=>({clip:XT.clip})")
    check('E2 the raspberry cue has no file yet: the spoken clip still plays (never silent)', r['clip'] >= 1, r)
    serve_files['on'] = True
    pg.evaluate("()=>{ SFXC.failed.clear(); sfxcLoad('whoopeeFart'); sfxcLoad('raspberry'); }"); pg.wait_for_function("()=>SFXC.bufs.has('whoopeeFart')&&SFXC.bufs.has('raspberry')", timeout=10000)
    r = pg.evaluate("()=>{ XT.tuba=0; XT.src=0; sfx.whoopeeFart(); return {tuba:XT.tuba,src:XT.src}; }")
    check('E3 file loaded: the whoopee fart plays the file (one buffer source), not the synthesized one', r['tuba'] == 0 and r['src'] == 1, r)
    pg.evaluate("()=>{ XT.clip=0; XT.src=0; say('rose','raspberry_blow'); }"); pg.wait_for_timeout(400); r = pg.evaluate("()=>({clip:XT.clip,src:XT.src})")
    check('E4 mute cue with the sound loaded: the raspberry plays and the spoken clip does not', r['clip'] == 0 and r['src'] == 1, r)
    r = pg.evaluate("()=>{ sound.enabled=false; XT.src=0; sfx.whoopeeFart(); const a=XT.src; sound.enabled=true; return a; }")
    check('E5 sound off: nothing plays', r == 0, r)
    r = pg.evaluate("""()=>{ XT.plays.length=0; sfxcCues({cues:[{sfx:'raspberry',at:0},{sfx:'raspberry',at:-0.3,gain:.5},{sfx:'whoopeeFart',at:'end'}]},10,2);
      return XT.plays.map(p=>[p[0],p[1],p[2]]); }""")
    check('E6 cue times: from the start, back from the end, at the end', r == [['raspberry', 10, None], ['raspberry', 11.7, 0.5], ['whoopeeFart', 12, None]], r)
    pg.evaluate("""()=>{ window.__o=VOICE_CUES['rose|Pbbbbbt!']; VOICE_CUES['rose|Pbbbbbt!']={cues:[{sfx:'raspberry',at:0.1}]}; XT.clip=0; XT.plays.length=0; say('rose','raspberry_blow'); }"""); pg.wait_for_timeout(500)
    r = pg.evaluate("()=>{ const out={clip:XT.clip}; VOICE_CUES['rose|Pbbbbbt!']=window.__o; return out; }")
    check('E7 a cue without mute plays with the spoken clip: the voice plays and the sound is scheduled', r['clip'] >= 1, r)
    n = pg.evaluate("()=>XT.plays.filter(p=>p[0]==='raspberry'&&p[3]).length")
    check('E8 ...and the scheduled sound did play', n >= 1, n)
    import base64
    B64 = base64.b64encode(WAV).decode()
    pg.evaluate("(b)=>{ window.__b64=b; XT.plays.length=0; playClip({mp3:b},undefined,{cues:[{sfx:'raspberry',at:-0.25},{sfx:'whoopeeFart',at:'end'}]}); }", B64); pg.wait_for_function("()=>XT.plays.length>=2", timeout=8000) if False else pg.wait_for_timeout(1800)
    r = pg.evaluate("()=>XT.plays.map(p=>p[0])")
    check('E10 a baked clip played with cues schedules them (battle say / playClip)', r == ['raspberry', 'whoopeeFart'], r)
    pg.evaluate("(b)=>{ VOICE_CUES['x|Hi']={cues:[{sfx:'raspberry',at:0}]}; XT.plays.length=0; dvPlay(b,'x|Hi'); }", B64); pg.wait_for_timeout(600)
    r = pg.evaluate("()=>XT.plays.map(p=>p[0])")
    check('E11 a dialogue clip played with a key schedules its cues (dvPlay)', r == ['raspberry'], r)
    pg.evaluate("()=>{ delete VOICE_CUES['x|Hi']; }")
    check('E9 no page errors', not errs, errs[:2])
    br.close()
shutil.rmtree(os.path.join(ROOT, 'tools', '__pycache__'), ignore_errors=True)
print('FAILED: ' + ', '.join(fails) if fails else 'all ok'); sys.exit(1 if fails else 0)
