#!/usr/bin/env python3
"""Test for studioapi1 (the studio-gen Action: tools/art-library/studiogen.py, the checks in studiocheck.py). No real key, no money.
Run from the repo root:  python3 tools/art-library/studiogen_test.py
  1. the request file: the real file passes; every bad shape is named (twice listed job, a source that is not an earlier job of the right kind, a bad name,
     an empty prompt, an em dash, the same first and last frame, an est that does not match the price, a path outside the repo, a card with no batch).
  2. decide(): already made, held after a charged failure, resumed when pending, skipped (and so everything made from it), retried after an uncharged failure, made again at a new rev.
  3. the exact request bodies of the three kinds (the pilot's settings), and the parity job equals job 7 of claude/studio/batch-00-pilot.md word for word.
  4. a run against a stand-in fal queue, a stand-in raw server and a local bare git remote: pictures, then clips from the pictures' outputs, then a matte whose alpha is
     checked with ffmpeg; the card, the costs file, branch studiogen and the report; a second tap sends nothing; the card closes when every job is made.
  5. failures: a matte with a black background fails (charged, kept as -FAILED, held until the rev is raised), a request fal could not make fails and skips what is made from it,
     a refusal and a shape error are uncharged and tried again, a refused or empty key and a missing tool or missing source stop before anything is sent, the cap, a request
     that is still being made is finished by the next run with no second send and no second charge, the key is never printed, a dry run sends nothing.
  6. the workflow file: no concurrency at the top, the job holds it, FAL_KEY, COSTS_LOG_REPO, pipefail, an ffmpeg check, and the commit prefixes cannot start the job again."""
import os, sys, json, re, time, shutil, subprocess, tempfile, threading, io, hashlib, functools
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer, SimpleHTTPRequestHandler
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
HERE = os.path.join(ROOT, 'tools', 'art-library')
sys.path.insert(0, HERE)
import studiocheck as sc
import studiogen as sg
from PIL import Image
fails = []
KEY = 'fal-test-SECRET'
def ok(c, m):
    print(('PASS ' if c else 'FAIL ') + m, flush=True)
    if not c: fails.append(m)
def sh(*a, cwd=None, env=None):
    return subprocess.run(a, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
TMP = tempfile.mkdtemp(prefix='studiogen-test-')
FAL = {}
def r2(x): return round(x, 2)

# ---- 1. the request file

def job(n, step, name, **kw):
    d = {'n': n, 'step': step, 'name': name, 'rev': 1}
    if step == 'pictures': d.update(sources=[{'repo': 'art/raw/stage/idle.png'}], prompt='Edit it.')
    if step == 'clips': d.update(first={'job': 1}, last={'job': 2}, duration=2.0, seed=1, prompt='Move.')
    if step == 'matte': d.update(source={'job': 3}, secs=2.0)
    d.update(kw)
    e, m = sc.estimate(d); d['est'], d['max'] = r2(e), r2(m)
    return d

def good_jobs():
    return [job(1, 'pictures', 'pic-a'), job(2, 'pictures', 'pic-b', sources=[{'repo': 'art/raw/stage/idle.png'}, {'job': 1}]),
            job(3, 'clips', 'clip-ab'), job(4, 'matte', 'clip-ab-matte')]

def requests_test():
    real = json.load(open(ROOT + '/data/studio-requests.json', encoding='utf-8'))
    ok(sc.check_doc(real) == [], 'the real data/studio-requests.json passes: %s' % sc.check_doc(real))
    ok(sc.check_batch('b', {'jobs': good_jobs()}) == [], 'a good batch of the three steps passes: %s' % sc.check_batch('b', {'jobs': good_jobs()}))
    def bad(mut, want, label):
        js = good_jobs(); mut(js); p = sc.check_batch('b', {'jobs': js})
        ok(any(want in x for x in p), '%s -> "%s" (got %s)' % (label, want, p))
    bad(lambda j: j.append(dict(j[0])), 'listed twice', 'a job listed twice')
    bad(lambda j: j[0].update(name='bad name!'), 'name is letters', 'a bad name')
    bad(lambda j: j[0].update(prompt='  '), 'prompt is empty', 'an empty prompt')
    bad(lambda j: j[0].update(prompt='a — b'), 'em dash', 'an em dash')
    bad(lambda j: j[2].update(last={'job': 1}), 'two different pictures', 'the same first and last frame')
    bad(lambda j: j[2].update(first={'job': 4}), 'not an earlier job', 'a source that comes later')
    bad(lambda j: j[3].update(source={'job': 1}), 'which is a pictures job', 'a matte made from a picture job')
    bad(lambda j: j[2].update(first={'job': 3}), 'not an earlier job', 'a job made from itself')
    bad(lambda j: j[0].update(est=1.0), 'est and max are', 'an est that does not match the price')
    bad(lambda j: j[0].update(sources=[{'repo': '../x.png'}]), 'not a path inside the repo', 'a path outside the repo')
    bad(lambda j: j[3].update(source={'repo': 'art/raw/stage/idle.png'}), 'is not a video', 'a picture path for a matte')
    bad(lambda j: j[0].update(step='nope'), 'step is one of', 'an unknown step')
    bad(lambda j: j[2].update(duration=40), 'duration is a number of seconds', 'a clip of 40 seconds')
    bad(lambda j: j[0].update(sources=[{'repo': 'a.png', 'job': 1}]), 'is {"repo": path} or {"job": number}', 'a source that is both')
    doc = {'batches': {'b': {'jobs': good_jobs()}}}
    card = {'id': 't-x', 'lane': 'tom', 'studio': {'batch': 'b', 'steps': ['pictures', 'clips', 'matte'], 'cap': 1}}
    ok(sc.check_card(card, doc) == [], 'a good card passes: %s' % sc.check_card(card, doc))
    ok(any('not a batch' in x for x in sc.check_card(dict(card, studio={'batch': 'zz', 'steps': ['clips']}), doc)), 'a card naming a missing batch fails')
    ok(any('steps' in x for x in sc.check_card(dict(card, studio={'batch': 'b', 'steps': ['clips', 'clips']}), doc)), 'a step listed twice fails')
    ok(any('has no job for it' in x for x in sc.check_card(dict(card, studio={'batch': 'b', 'steps': ['clips']}), {'batches': {'b': {'jobs': good_jobs()[:2]}}})), 'a step with no jobs fails')
    ok(any('only for a Tom card' in x for x in sc.check_card(dict(card, lane='claude'), doc)), 'studio on a Claude card fails')
    ok(any('cap' in x for x in sc.check_card(dict(card, studio={'batch': 'b', 'steps': ['clips'], 'cap': -1}), doc)), 'a negative cap fails')

# ---- 2. decide

def decide_test():
    j = job(3, 'clips', 'c')
    st = {1: 'done', 2: 'done'}
    ok(sg.decide(j, st, None) == 'make', 'nothing recorded and sources done: make')
    ok(sg.decide(j, st, {'rev': 1, 'state': 'done'}) == 'already', 'done at this rev: already')
    ok(sg.decide(j, st, {'rev': 1, 'state': 'failed', 'charged': True}) == 'held', 'charged failure: held')
    ok(sg.decide(j, st, {'rev': 1, 'state': 'failed', 'charged': False}) == 'make', 'uncharged failure: made again')
    ok(sg.decide(j, st, {'rev': 1, 'state': 'skipped'}) == 'make', 'skipped before: made again')
    ok(sg.decide(j, st, {'rev': 1, 'state': 'pending'}) == 'resume', 'pending: resume')
    ok(sg.decide(dict(j, rev=2), st, {'rev': 1, 'state': 'done'}) == 'make', 'a raised rev makes it again')
    ok(sg.decide(dict(j, rev=2), st, {'rev': 1, 'state': 'failed', 'charged': True}) == 'make', 'a raised rev frees a held job')
    d = sg.decide(j, {1: 'done', 2: 'failed'}, None)
    ok(isinstance(d, tuple) and d[0] == 'skip' and 'job 2 failed' in d[1], 'a source that failed: skip (%s)' % (d,))
    d = sg.decide(job(4, 'matte', 'm'), {1: 'done', 2: 'done', 3: 'skipped'}, None)
    ok(isinstance(d, tuple) and 'job 3 was skipped' in d[1], 'a job made from a skipped job is skipped too (%s)' % (d,))
    ok(sg.job_status({'jobs': [dict(j, rev=2)]}, {'3': {'rev': 1, 'state': 'done'}}) == {3: None}, 'a record of an older rev counts as not made')

# ---- 3. bodies and the parity job

def bodies_test():
    S = sg.Studio(type('A', (), {'dry_run': True, 'out': TMP})(), None, 'c', 'b', 'clips', KEY)
    pj = job(2, 'pictures', 'p', sources=[{'repo': 'art/raw/stage/a.png'}, {'job': 1}], seed=7)
    recs = {'1': {'url': 'https://v3b.fal.media/files/one.png'}}
    b = S.body_for(pj, S.urls_for(pj, recs))
    ok(b == {'aspect_ratio': '9:16', 'resolution': '1K', 'output_format': 'png', 'num_images': 1, 'prompt': 'Edit it.', 'seed': 7,
             'image_urls': [sg.raw_base() + '/art/raw/stage/a.png', 'https://v3b.fal.media/files/one.png']}, 'picture body is Nano Banana 2.1 edit at 1K, 9:16, PNG, 1 image, the seed: %s' % b)
    b = S.body_for(dict(pj, aspect='3:2'), S.urls_for(pj, recs))
    ok(b['aspect_ratio'] == '3:2' and b['resolution'] == '1K', 'a picture job with its own aspect sends that aspect, the rest locked: %s' % b)
    bad = sc.check_batch('t', {'jobs': [dict(job(1, 'pictures', 'a', sources=[{'repo': 'art/raw/stage/a.png'}]), aspect='7:3'), dict(job(2, 'clips', 'c', first={'repo': 'art/raw/a.png'}, last={'repo': 'art/raw/b.png'}), aspect='3:2')]})
    ok(sum('aspect is for a picture job only' in x for x in bad) == 2, 'an aspect outside fal\'s list, or on a clip, is refused: %s' % bad)
    cj = job(3, 'clips', 'c')
    recs = {'1': {'url': 'U1'}, '2': {'url': 'U2'}}
    b = S.body_for(cj, S.urls_for(cj, recs))
    ok(b == {'resolution': '768P', 'prompt_expansion_mode': 'disabled', 'prompt': 'Move.', 'image_url': 'U1', 'end_image_url': 'U2', 'duration': 2.0, 'seed': 1}, 'clip body is H3 Max 768P, expansion off, first and last frame, duration, seed 1: %s' % b)
    mj = job(4, 'matte', 'm')
    b = S.body_for(mj, S.urls_for(mj, {'3': {'url': 'CLIP'}}))
    ok(b == {'background_color': 'Transparent', 'output_container_and_codec': 'webm_vp9', 'preserve_audio': False, 'video_url': 'CLIP'}, 'matte body is Bria transparent, WebM VP9, no audio: %s' % b)
    ok(sg.ENDPOINT == {'pictures': 'google/nano-banana-2.1/edit', 'clips': 'minimax/h3-max/image-to-video', 'matte': 'bria/video/background-removal'}, 'the three endpoint ids')
    # the parity job is job 7 of the pilot
    md = open(ROOT + '/claude/studio/batch-00-pilot.md', encoding='utf-8').read()
    m = re.search(r'JOB 7\. File: (\S+)\nFirst frame \(public link\): (\S+)\nLast frame \(public link\): (\S+)\nLength: ([0-9.]+) seconds\nPrompt: (.+)\n', md)
    real = json.load(open(ROOT + '/data/studio-requests.json', encoding='utf-8'))['batches']['parity-h3']['jobs'][0]
    base = 'https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/'
    ok(bool(m), 'job 7 is in the pilot record')
    if m:
        ok(base + real['first']['repo'] == m.group(2) and base + real['last']['repo'] == m.group(3), 'parity job: same first and last frame as job 7')
        ok(real['prompt'] == m.group(5), 'parity job: the prompt is job 7\'s word for word')
        ok(real['duration'] == float(m.group(4)) and real['seed'] == 1 and real['step'] == 'clips', 'parity job: same length, seed 1, a clip job')
    ok(r2(real['est']) == 0.16 and r2(real['max']) == 0.22, 'parity job costs about $0.16 and at most $0.22')

# ---- stand-ins

def ff(*a):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y'] + list(a), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    assert r.returncode == 0, r.stdout
def make_assets():
    d = TMP + '/assets'; os.makedirs(d)
    ff('-f', 'lavfi', '-i', 'testsrc=size=96x168:rate=24:duration=2.3', '-pix_fmt', 'yuv420p', d + '/clip.mp4')
    ff('-f', 'lavfi', '-i', 'color=c=black@0.0:s=96x168:r=24:d=1,format=yuva420p,drawbox=x=30:y=40:w=36:h=90:color=red@1:t=fill', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuva420p', '-auto-alt-ref', '0', d + '/alpha.webm')
    ff('-f', 'lavfi', '-i', 'testsrc=size=96x168:rate=24:duration=1', '-c:v', 'libvpx-vp9', '-pix_fmt', 'yuv420p', d + '/opaque.webm')
    import random; random.seed(3)
    b = io.BytesIO(); im = Image.new('RGB', (72, 138)); im.putdata([(random.randrange(256), random.randrange(256), random.randrange(256)) for _ in range(72 * 138)]); im.save(b, 'JPEG', quality=95); open(d + '/pic.jpg', 'wb').write(b.getvalue())
    return d

class FalH(BaseHTTPRequestHandler):
    """A stand-in fal queue that checks every body against the model's schema."""
    def log_message(self, *a): pass
    def j(self, code, doc):
        b = json.dumps(doc).encode(); self.send_response(code); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b)
    def auth(self): return self.headers.get('Authorization') == 'Key ' + KEY
    def do_GET(self):
        base = 'http://127.0.0.1:%d' % self.server.server_port
        if self.path.startswith('/v1/models/pricing'):
            if not self.auth(): return self.j(401, {'error': 'bad key'})
            ep = self.path.split('endpoint_id=')[-1].replace('%2F', '/')
            return self.j(200, {'prices': [{'endpoint_id': ep, 'unit_price': FAL['price'][ep][0], 'unit': FAL['price'][ep][1], 'currency': 'USD'}]})
        if self.path.endswith('/status'):
            rid = self.path.split('/requests/')[1].split('/')[0]
            if FAL.get('slow'): return self.j(200, {'status': 'IN_PROGRESS'})
            return self.j(200, dict({'status': 'COMPLETED'}, **({'error': 'model failed'} if FAL['gone'].get(FAL['ep'].get(rid)) else {})))
        if '/requests/' in self.path:
            rid = self.path.rsplit('/', 1)[1]; ep = FAL['ep'][rid]
            if ep == 'google/nano-banana-2.1/edit': return self.j(200, {'images': [{'url': base + '/files/%s.jpg' % rid}]})
            return self.j(200, {'video': {'url': base + '/files/%s.%s' % (rid, 'webm' if ep.startswith('bria') else 'mp4'), 'content_type': 'video/x', 'file_name': 'x', 'file_size': 1}})
        if self.path.startswith('/files/'):
            rid, ext = self.path.split('/files/')[1].split('.')
            ep = FAL['ep'][rid]
            f = {'google/nano-banana-2.1/edit': 'pic.jpg', 'minimax/h3-max/image-to-video': 'clip.mp4'}.get(ep) or ('opaque.webm' if FAL.get('opaque') else 'alpha.webm')
            d = open(FAL['assets'] + '/' + f, 'rb').read()
            self.send_response(200); self.send_header('Content-Length', str(len(d))); self.end_headers(); self.wfile.write(d); return
        self.j(404, {})
    def do_POST(self):
        base = 'http://127.0.0.1:%d' % self.server.server_port
        n = int(self.headers.get('Content-Length') or 0); body = json.loads(self.rfile.read(n) or b'{}')
        if not self.auth(): return self.j(401, {'detail': 'bad key'})
        ep = self.path.strip('/')
        if FAL.get('mode') == 'refuse' and ep == FAL.get('mode_ep'): FAL['sent'].append({'ep': ep, 'refused': True}); return self.j(422, {'detail': 'prompt refused'})
        if FAL.get('mode') == 'shape' and ep == FAL.get('mode_ep'): FAL['sent'].append({'ep': ep, 'shape': True}); return self.j(422, {'detail': [{'loc': ['body', 'x'], 'msg': 'field required', 'type': 'value_error.missing'}]})
        want = {'google/nano-banana-2.1/edit': ({'prompt', 'image_urls', 'aspect_ratio', 'resolution', 'output_format', 'num_images', 'seed'}, set()),
                'minimax/h3-max/image-to-video': ({'prompt', 'image_url', 'end_image_url', 'resolution', 'prompt_expansion_mode', 'duration', 'seed'}, set()),
                'bria/video/background-removal': ({'video_url', 'background_color', 'output_container_and_codec', 'preserve_audio'}, set())}.get(ep)
        if want is None or set(body) != want[0]: FAL['sent'].append({'ep': ep, 'badshape': sorted(body)}); return self.j(422, {'detail': [{'loc': ['body'], 'msg': 'fields', 'type': 'x'}]})
        rid = 'r%d' % (len(FAL['sent']) + 1); FAL['ep'][rid] = ep
        FAL['sent'].append({'ep': ep, 'body': body, 'rid': rid})
        self.j(200, {'request_id': rid, 'status': 'IN_QUEUE', 'status_url': base + '/%s/requests/%s/status' % (ep, rid), 'response_url': base + '/%s/requests/%s' % (ep, rid)})

def fal_start(assets):
    FAL.clear(); FAL.update(sent=[], ep={}, gone={}, assets=assets, slow=False, opaque=False, mode=None, mode_ep=None,
                            price={'google/nano-banana-2.1/edit': (.04, 'image'), 'minimax/h3-max/image-to-video': (.08, 'second'), 'bria/video/background-removal': (.14, 'second')})
    srv = ThreadingHTTPServer(('127.0.0.1', 0), FalH); FAL['url'] = 'http://127.0.0.1:%d' % srv.server_port
    threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv

def raw_start(work):
    class Q(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=work))
    threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv

G = ('git', '-c', 'user.name=t', '-c', 'user.email=t@t')
def seed(tag, jobs=None, studio=None, extra_board=None):
    remote, work = TMP + '/remote-%s.git' % tag, TMP + '/work-%s' % tag
    sh('git', 'init', '-q', '--bare', '-b', 'main', remote)
    for d in ('data', 'art/raw/stage', 'art/raw/clips'): os.makedirs(work + '/' + d)
    Image.new('RGB', (72, 138), (200, 200, 200)).save(work + '/art/raw/stage/idle.png')
    shutil.copy(TMP + '/assets/clip.mp4', work + '/art/raw/clips/own.mp4')
    doc = {'version': 1, 'batches': {'e2e': {'title': 'T', 'cap': 1.0, 'jobs': jobs or good_jobs()}}}
    open(work + '/data/studio-requests.json', 'w', encoding='utf-8').write(sg.jdump(doc))
    card = {'id': 't-studio', 'lane': 'tom', 'col': 'up', 'ask': 'setup', 'title': 'Studio test', 'next': 'n', 'blocks': [], 'fyi': True, 'history': [],
            'studio': studio or {'batch': 'e2e', 'steps': ['pictures', 'clips', 'matte'], 'cap': 1.0, 'done_when_made': True}}
    open(work + '/data/board.json', 'w', encoding='utf-8').write(sg.jdump({'version': 1, 'cards': [card] + (extra_board or [])}))
    open(work + '/data/costs.json', 'w', encoding='utf-8').write(sg.jdump({'version': 1, 'services': [{'id': 'fal', 'name': 'fal'}], 'usage': []}))
    sh('git', 'init', '-q', '-b', 'main', cwd=work); sh('git', 'remote', 'add', 'origin', remote, cwd=work)
    sh(*G, 'add', '-A', cwd=work); sh(*G, 'commit', '-q', '-m', 'seed', cwd=work)
    r = sh('git', 'push', '-q', 'origin', 'main', cwd=work); assert r.returncode == 0, r.stdout
    return remote, work

def tap(work, step, extra=None):
    """What the board page's second tap writes (the commit is the page's)."""
    sh('git', 'fetch', '-q', 'origin', 'main', cwd=work); sh('git', 'reset', '-q', '--hard', 'origin/main', cwd=work)
    b = json.load(open(work + '/data/board.json', encoding='utf-8'))
    c = next(x for x in b['cards'] if x['id'] == 't-studio'); c['studio']['want'] = {'step': step, 'at': '2026-12-04T20:00:00Z'}
    open(work + '/data/board.json', 'w', encoding='utf-8').write(sg.jdump(b))
    sh(*G, 'add', '-A', cwd=work); sh(*G, 'commit', '-q', '-m', 'board: studio t-studio ' + step, cwd=work); r = sh('git', 'push', '-q', 'origin', 'main', cwd=work); assert r.returncode == 0, r.stdout

def run(work, out, raw, *args, key=KEY, env=None, repo=None):
    e = dict(os.environ, FAL_KEY=key, FAL_QUEUE=FAL['url'], FAL_API=FAL['url'], STUDIO_RAW_BASE=raw, STUDIO_REMOTE='origin', WANGEN_POLL='0.05', STUDIO_WAIT_MAX='20', COSTS_LOG_REPO=work, COSTS_LOG_REMOTE='origin')
    e.pop('GITHUB_RUN_ID', None)
    if env: e.update(env)
    if not key: e.pop('FAL_KEY')
    return sh(sys.executable, '-I', HERE + '/studiogen.py', '--repo', repo or work, '--out', out, *args, env=e)

def show(remote, path, ref='main'):
    r = sh('git', '--git-dir', remote, 'show', ref + ':' + path); return r.stdout
def jshow(remote, path, ref='main'):
    return json.loads(show(remote, path, ref))
def card(remote): return next(c for c in jshow(remote, 'data/board.json')['cards'] if c['id'] == 't-studio')
def branch_files(remote):
    r = sh('git', '--git-dir', remote, 'ls-tree', '-r', '--name-only', 'studiogen'); return r.stdout.split()
def pics(): return [s for s in FAL['sent'] if s['ep'].startswith('google')]
def sent_n(): return len(FAL['sent'])

def e2e():
    srv = fal_start(TMP + '/assets'); remote, work = seed('e2e'); rsrv = raw_start(work)
    raw = 'http://127.0.0.1:%d' % rsrv.server_port
    out = TMP + '/out-e2e'
    # a dry run: nothing sent, nothing changed
    r = run(work, TMP + '/o-dry', raw, '--card', 't-studio', '--step', 'pictures', '--dry-run'); print(r.stdout)
    ok(r.returncode == 0 and 'dry run' in r.stdout and not FAL['sent'], 'dry run lists the jobs and sends nothing')
    ok('Estimate $0.08' in r.stdout, 'dry run estimate for the two pictures is $0.08')
    ok(card(remote)['studio'].get('run') is None, 'a dry run changes nothing on main')
    # step 1: pictures
    tap(work, 'pictures'); r = run(work, out, raw); print(r.stdout[-1800:])
    ok(r.returncode == 0, 'pictures step exits 0')
    ok(KEY not in r.stdout, 'the key is never printed')
    ok(len(FAL['sent']) == 2 and all(s['ep'] == 'google/nano-banana-2.1/edit' for s in FAL['sent']), 'two picture requests went to Nano Banana 2.1 edit')
    b1, b2 = FAL['sent'][0]['body'], FAL['sent'][1]['body']
    ok(b1['image_urls'] == [raw + '/art/raw/stage/idle.png'] and b1['aspect_ratio'] == '9:16' and b1['resolution'] == '1K' and b1['output_format'] == 'png' and b1['seed'] == 1, 'job 1 body: repo link, 9:16, 1K, PNG, seed 1')
    ok(b2['image_urls'][0] == raw + '/art/raw/stage/idle.png' and b2['image_urls'][1].endswith('/files/r1.jpg'), 'job 2 is made from job 1\'s output link: %s' % b2['image_urls'])
    c = card(remote); s = c['studio']
    ok(s['want'] is False and s['run']['state'] == 'done' and s['run']['made'] == [1, 2], 'the card shows the run done with jobs 1 and 2: %s' % s['run'])
    ok(s['jobs']['1']['state'] == 'done' and s['jobs']['1']['w'] == 72 and s['jobs']['1']['file'] == 'results/e2e/pic-a.png' and s['jobs']['1']['url'].endswith('/files/r1.jpg') and s['jobs']['1']['seed'] == 1, 'job 1 on the card: done, size, file, link, seed: %s' % s['jobs']['1'])
    ok(abs(s['jobs']['1']['charge'] - .04) < 1e-9 and 'estimate' in s['jobs']['1']['charge_basis'], 'the charge is booked as an estimate: %s' % s['jobs']['1'].get('charge_basis'))
    ok(c['history'][-1]['t'].startswith('Studio run, make the pictures: made 2 jobs (1, 2)') and '—' not in c['history'][-1]['t'], 'history line says what was made: %s' % c['history'][-1]['t'])
    ok(c['col'] == 'up', 'the card stays open until every job is made')
    files = branch_files(remote)
    ok('index.json' in files and 'results/e2e/pic-a.png' in files and 'results/e2e/pic-b.png' in files, 'branch studiogen holds the index and both pictures: %s' % files)
    r = subprocess.run(['git', '--git-dir', remote, 'show', 'studiogen:results/e2e/pic-a.png'], stdout=subprocess.PIPE)
    ok(r.stdout[:8] == b'\x89PNG\r\n\x1a\n', 'a JPEG from fal is kept as a real PNG')
    cost = jshow(remote, 'data/costs.json')['usage']
    ok(len(cost) == 1 and cost[0]['service'] == 'fal' and abs(cost[0]['amount'] - .08) < 1e-9 and 'estimate' in cost[0]['what'], 'costs.json holds one fal row of $0.08: %s' % cost)
    ok(show(remote, 'data/board.json') and 'studio-gen' in sh('git', '--git-dir', remote, 'log', 'main', '--format=%s', '-8').stdout, 'the commits the job makes start with "board: studio-gen"')
    # a second tap of the same step sends nothing
    n0 = sent_n(); tap(work, 'pictures'); r = run(work, out, raw); print(r.stdout[-600:])
    ok(sent_n() == n0 and 'already' in r.stdout, 'a second tap sends nothing: both jobs are already made')
    ok(len(jshow(remote, 'data/costs.json')['usage']) == 1, 'and logs no second cost row')
    # step 2: clips, made from the pictures' outputs
    tap(work, 'clips'); r = run(work, out, raw); print(r.stdout[-1500:])
    ok(sent_n() == n0 + 1 and FAL['sent'][-1]['ep'] == 'minimax/h3-max/image-to-video', 'one clip request went to H3 Max')
    cb = FAL['sent'][-1]['body']
    ok(cb['image_url'].endswith('/files/r1.jpg') and cb['end_image_url'].endswith('/files/r2.jpg') and cb['duration'] == 2.0 and cb['seed'] == 1 and cb['resolution'] == '768P' and cb['prompt_expansion_mode'] == 'disabled' and cb['prompt'] == 'Move.', 'the clip is made from picture 1 and picture 2, 2.0 s, seed 1, 768P, expansion off: %s' % {k: v for k, v in cb.items()})
    j3 = card(remote)['studio']['jobs']['3']
    ok(j3['state'] == 'done' and j3['secs'] > 2.0 and j3['frames'] >= 48 and j3['fps'] == 24 and j3['w'] == 96 and j3['file'] == 'results/e2e/clip-ab.mp4', 'job 3 on the card: measured length, frames, fps, size: %s' % j3)
    ok(abs(j3['charge'] - r2(.08 * j3['secs'])) < .0001 or abs(j3['charge'] - .08 * j3['secs']) < .0001, 'clip charge is $0.08 times the seconds made: %s' % j3['charge'])
    # step 3: the matte
    tap(work, 'matte'); r = run(work, out, raw); print(r.stdout[-1500:])
    mb = FAL['sent'][-1]['body']
    ok(FAL['sent'][-1]['ep'] == 'bria/video/background-removal' and mb['video_url'].endswith('/files/r3.mp4') and mb['background_color'] == 'Transparent' and mb['output_container_and_codec'] == 'webm_vp9' and mb['preserve_audio'] is False, 'the matte is made from the clip link with the locked settings: %s' % mb)
    c = card(remote); j4 = c['studio']['jobs']['4']
    ok(j4['state'] == 'done' and j4['file'] == 'results/e2e/clip-ab-matte.webm' and j4['w'] == 96, 'job 4 done: %s' % j4)
    ok(c['col'] == 'done' and c.get('done'), 'the card closes when every job is made (done_when_made)')
    ok(len(jshow(remote, 'data/costs.json')['usage']) == 3, 'one cost row per run: three rows in all')
    idx = jshow(remote, 'index.json', 'studiogen')
    ok(sorted(idx['batches']['e2e']['jobs']) == ['1', '2', '3', '4'] and idx['batches']['e2e']['jobs']['3']['body']['image_url'].endswith('r1.jpg'), 'index.json keeps every job with its exact request body')
    srv.shutdown(); rsrv.shutdown()

# ---- failures

def fail_modes():
    srv = fal_start(TMP + '/assets'); remote, work = seed('fail'); rsrv = raw_start(work)
    raw = 'http://127.0.0.1:%d' % rsrv.server_port; out = TMP + '/out-fail'
    tap(work, 'pictures'); run(work, out, raw)
    # a matte that comes back black (no alpha) is FAILED, charged, kept as -FAILED, held
    tap(work, 'clips'); run(work, out, raw)
    FAL['opaque'] = True
    tap(work, 'matte'); r = run(work, out, raw); print(r.stdout[-900:])
    c = card(remote); j4 = c['studio']['jobs']['4']
    ok(r.returncode == 1 and j4['state'] == 'failed' and j4['charged'] is True and 'failed job' in j4['why'] and j4['file'].endswith('-FAILED.webm'), 'an opaque matte is a FAILED job, charged, kept as -FAILED: %s' % j4)
    ok(c['studio']['run']['state'] == 'failed' and c['col'] == 'up', 'the run is failed and the card stays open')
    n0 = sent_n(); tap(work, 'matte'); r = run(work, out, raw)
    ok(sent_n() == n0 and 'held' in r.stdout, 'a charged failure is not sent again until the rev is raised')
    b = jshow(remote, 'data/studio-requests.json')
    for j in b['batches']['e2e']['jobs']:
        if j['n'] == 4: j['rev'] = 2
    sh('git', 'fetch', '-q', 'origin', 'main', cwd=work); sh('git', 'reset', '-q', '--hard', 'origin/main', cwd=work)
    open(work + '/data/studio-requests.json', 'w', encoding='utf-8').write(sg.jdump(b)); sh(*G, 'add', '-A', cwd=work); sh(*G, 'commit', '-q', '-m', 'rev', cwd=work); sh('git', 'push', '-q', 'origin', 'main', cwd=work)
    FAL['opaque'] = False; tap(work, 'matte'); r = run(work, out, raw)
    ok(sent_n() == n0 + 1 and card(remote)['studio']['jobs']['4']['state'] == 'done' and card(remote)['studio']['jobs']['4']['rev'] == 2, 'a raised rev makes it again and it passes')
    srv.shutdown(); rsrv.shutdown()

    # a clip fal could not make: failed and charged, and the matte made from it is skipped
    srv = fal_start(TMP + '/assets'); remote, work = seed('gone'); rsrv = raw_start(work)
    raw = 'http://127.0.0.1:%d' % rsrv.server_port; out = TMP + '/out-gone'
    tap(work, 'pictures'); run(work, out, raw)
    FAL['gone']['minimax/h3-max/image-to-video'] = True
    tap(work, 'clips'); r = run(work, out, raw)
    j3 = card(remote)['studio']['jobs']['3']
    ok(j3['state'] == 'failed' and j3['charged'] is True and 'could not make' in j3['why'], 'a request fal accepted and could not make is a charged failure: %s' % j3)
    n0 = sent_n(); tap(work, 'matte'); r = run(work, out, raw); print(r.stdout[-500:])
    j4 = card(remote)['studio']['jobs']['4']
    ok(sent_n() == n0 and j4['state'] == 'skipped' and 'job 3 failed' in j4['why'], 'the matte of a failed clip is skipped and nothing is sent: %s' % j4)
    ok(len(jshow(remote, 'data/costs.json')['usage']) == 2, 'only the two runs that sent something logged a cost')
    srv.shutdown(); rsrv.shutdown()

    # a refusal and a shape error are not charged and are tried again
    srv = fal_start(TMP + '/assets'); remote, work = seed('refuse'); rsrv = raw_start(work)
    raw = 'http://127.0.0.1:%d' % rsrv.server_port; out = TMP + '/out-refuse'
    FAL.update(mode='refuse', mode_ep='google/nano-banana-2.1/edit')
    tap(work, 'pictures'); r = run(work, out, raw); print(r.stdout[-700:])
    j1 = card(remote)['studio']['jobs']['1']
    ok(j1['state'] == 'failed' and j1['charged'] is False and '422' in j1['why'], 'a refusal is a failed job that was not charged: %s' % j1)
    ok(not [x for x in jshow(remote, 'data/costs.json')['usage']], 'and nothing is logged as spent')
    j2 = card(remote)['studio']['jobs'].get('2', {})
    ok(j2.get('state') == 'skipped' and 'job 1 failed' in j2.get('why', ''), 'job 2, made from job 1, is skipped: %s' % j2)
    FAL.update(mode=None); n0 = sent_n(); tap(work, 'pictures'); run(work, out, raw)
    ok(sent_n() == n0 + 2 and card(remote)['studio']['jobs']['1']['state'] == 'done', 'the next tap tries it again: %d more requests' % (sent_n() - n0))
    FAL.update(mode='shape', mode_ep='minimax/h3-max/image-to-video'); tap(work, 'clips'); r = run(work, out, raw)
    j3 = card(remote)['studio']['jobs']['3']
    ok(j3['state'] == 'failed' and j3['charged'] is False and 'does not fit' in j3['why'], 'a body fal says does not fit is an uncharged failure that names the problem: %s' % j3)
    srv.shutdown(); rsrv.shutdown()

    # a refused key, an empty key, a missing tool and a missing source stop before anything is sent
    srv = fal_start(TMP + '/assets'); remote, work = seed('pre'); rsrv = raw_start(work)
    raw = 'http://127.0.0.1:%d' % rsrv.server_port; out = TMP + '/out-pre'
    tap(work, 'pictures'); r = run(work, out, raw, key='wrong-key')
    c = card(remote)
    ok(r.returncode == 1 and not FAL['sent'] and c['studio']['run']['state'] == 'failed' and 'refused the key' in json.dumps(c['studio']['run']), 'a refused key sends nothing and fails the run: %s' % r.stdout[-300:])
    ok('wrong-key' not in r.stdout, 'the refused key is not printed')
    tap(work, 'pictures'); r = run(work, out, raw, key='')
    ok(r.returncode == 1 and not FAL['sent'] and 'FAL_KEY' in json.dumps(card(remote)['studio']['run']), 'a missing key sends nothing and says so')
    tap(work, 'pictures'); r = run(work, out, raw, env={'STUDIO_FFMPEG': 'no-such-ffmpeg'})
    ok(r.returncode == 1 and not FAL['sent'] and 'ffmpeg is not installed' in json.dumps(card(remote)['studio']['run']), 'a missing ffmpeg sends nothing (a picture step too: the matte step needs it, so the preflight needs it once for the run)')
    # a missing repo source
    sh('git', 'fetch', '-q', 'origin', 'main', cwd=work); sh('git', 'reset', '-q', '--hard', 'origin/main', cwd=work)
    b = jshow(remote, 'data/studio-requests.json'); b['batches']['e2e']['jobs'][0]['sources'] = [{'repo': 'art/raw/stage/nope.png'}]
    open(work + '/data/studio-requests.json', 'w', encoding='utf-8').write(sg.jdump(b)); sh(*G, 'add', '-A', cwd=work); sh(*G, 'commit', '-q', '-m', 'x', cwd=work); sh('git', 'push', '-q', 'origin', 'main', cwd=work)
    tap(work, 'pictures'); r = run(work, out, raw)
    ok(r.returncode == 1 and not FAL['sent'] and 'not in the repo' in json.dumps(card(remote)['studio']['run']), 'a source that is not in the repo sends nothing and names the file')
    # a raw link that serves other bytes than main
    sh('git', 'fetch', '-q', 'origin', 'main', cwd=work); sh('git', 'reset', '-q', '--hard', 'origin/main', cwd=work)
    b = jshow(remote, 'data/studio-requests.json'); b['batches']['e2e']['jobs'][0]['sources'] = [{'repo': 'art/raw/stage/idle.png'}]
    open(work + '/data/studio-requests.json', 'w', encoding='utf-8').write(sg.jdump(b)); sh(*G, 'add', '-A', cwd=work); sh(*G, 'commit', '-q', '-m', 'y', cwd=work); sh('git', 'push', '-q', 'origin', 'main', cwd=work)
    stale = TMP + '/stale'; os.makedirs(stale + '/art/raw/stage'); Image.new('RGB', (72, 138), (1, 2, 3)).save(stale + '/art/raw/stage/idle.png')
    ssrv = raw_start(stale)
    tap(work, 'pictures'); r = run(work, out, 'http://127.0.0.1:%d' % ssrv.server_port)
    ok(r.returncode == 1 and not FAL['sent'] and 'different bytes' in json.dumps(card(remote)['studio']['run']), 'a public link that serves other bytes than main sends nothing')
    ssrv.shutdown()
    # the cap
    tap(work, 'pictures'); r = run(work, out, raw, '--cap', '0.05'); print(r.stdout[-700:])
    ok(len(pics()) == 1, 'a cap of $0.05 lets one picture through (the second would pass it): %d sent' % len(pics()))
    j2 = card(remote)['studio']['jobs'].get('2', {})
    ok(j2.get('state') == 'skipped' and 'cap' in j2.get('why', '') and j2.get('charged') is False, 'the job over the cap is skipped, not charged: %s' % j2)
    srv.shutdown(); rsrv.shutdown()

    # a request that is still being made is finished by the next run with no second send and no second charge
    srv = fal_start(TMP + '/assets'); remote, work = seed('slow'); rsrv = raw_start(work)
    raw = 'http://127.0.0.1:%d' % rsrv.server_port; out = TMP + '/out-slow'
    FAL['slow'] = True
    tap(work, 'pictures'); r = run(work, out, raw, env={'STUDIO_WAIT_MAX': '0.5'}); print(r.stdout[-600:])
    c = card(remote)
    ok(c['studio']['jobs']['1']['state'] == 'pending' and c['studio']['run']['state'] == 'partly' and c['studio']['run']['pending'] == [1], 'a job still at fal is saved as pending: %s' % c['studio']['run'])
    ok(len(jshow(remote, 'data/costs.json')['usage']) == 1, 'its booked price is logged once')
    FAL['slow'] = False; n0 = sent_n(); tap(work, 'pictures'); r = run(work, out, raw); print(r.stdout[-600:])
    ok(sent_n() == n0 + 1, 'the next tap finishes job 1 with no second request (job 2 is made): %d more' % (sent_n() - n0))
    ok(card(remote)['studio']['jobs']['1']['state'] == 'done', 'job 1 is done')
    ok(len(jshow(remote, 'data/costs.json')['usage']) == 2 and abs(sum(u['amount'] for u in jshow(remote, 'data/costs.json')['usage']) - .08) < .005, 'and it was not charged twice: %s' % [u['amount'] for u in jshow(remote, 'data/costs.json')['usage']])
    srv.shutdown(); rsrv.shutdown()

def workflow_test():
    t = open(ROOT + '/.github/workflows/studio-gen.yml', encoding='utf-8').read()
    ok(not re.search(r'^concurrency:', t, re.M), 'no concurrency at the top of the workflow (wanstuck1)')
    ok(re.search(r'^  gen:\n(?:.*\n)*?    concurrency:\n      group: studio-gen\n      cancel-in-progress: false', t, re.M) is not None, 'the job holds the concurrency group')
    ok('FAL_KEY: ${{ secrets.FAL_KEY }}' in t and 'COSTS_LOG_REPO: ${{ github.workspace }}' in t, 'the key is the repo secret and the cost log is on')
    ok('set -o pipefail' in t and 'command -v ffmpeg ffprobe' in t and 'libvpx-vp9' in t, 'pipefail, an ffmpeg check and the VP9 decoder check')
    ok("startsWith(github.event.head_commit.message, 'board: studio ')" in t, 'the job starts on the commit "board: studio ..."')
    ok('dry_run:' in t and "default: 'true'" in t.split('dry_run:')[1][:200], 'a by-hand run is a dry run by default')
    src = open(HERE + '/studiogen.py', encoding='utf-8').read()
    prefixes = set(re.findall(r"'(board: studio[^']*?)[ %']", src))
    ok(prefixes and all(p.startswith('board: studio-gen') for p in prefixes), 'every commit the runner makes starts with "board: studio-gen" (not "board: studio "): %s' % prefixes)
    ok(not 'board: studio-gen'.startswith('board: studio '), 'so the runner\'s own commits never start the job again')
    r = sh(sys.executable, ROOT + '/tools/workflow_check.py'); ok(r.returncode == 0, 'tools/workflow_check.py passes: ' + r.stdout[-200:])

if __name__ == '__main__':
    requests_test(); decide_test(); bodies_test()
    make_assets()
    e2e(); fail_modes(); workflow_test()
    print('FAILS:', fails)
    raise SystemExit(1 if fails else 0)
