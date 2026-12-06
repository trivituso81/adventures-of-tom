#!/usr/bin/env python3
"""studioapi1 (2026-12-04, card c-studioapi1): the Animation Studio's own fal run. It replaces the fal chat: Tom taps one button per step on a studio
card of the board, and this job makes the step's pictures, clips or mattes with the repo's own fal key. Run by the GitHub Action `studio-gen`
(.github/workflows/studio-gen.yml); the queue code is falq.py (shared with wangen.py and artgen.py, never copied) and the git helper is artgen.Repo.

  python3 -I tools/art-library/studiogen.py [--card ID] [--step pictures|clips|matte] [--cap 1.0] [--dry-run] [--out DIR] [--repo DIR]
  python3 -I tools/art-library/studiogen.py --check                 (the request file and every studio card pass the checks; exit 1 if not)
  python3 -I tools/art-library/studiogen.py --pull --out DIR        (a Claude session: fetch branch studiogen and list every result)
  python3 -I tools/art-library/studiogen.py --save-only --out DIR   (only saves the output folder to branch studiogen)

The request file is data/studio-requests.json: batches of NUMBERED jobs, written by the Claude session of a batch after Tom approved the plan and the
earlier step was checked (a step's button shows only when the file holds jobs of that step). A job has a step, a name, its sources and its words:
  pictures  Nano Banana 2.1 edit (google/nano-banana-2.1/edit), 1K, 9:16, PNG, 1 image, seed (default 1). sources: [repo link or earlier job output, ...]
  clips     MiniMax H3 Max image to video (minimax/h3-max/image-to-video), 768P, prompt_expansion_mode disabled, seed (default 1), duration in seconds,
            first and last frame (two different pictures). H3 Max has no audio switch and no aspect setting: the clip follows the first picture.
  matte     Bria Video Background Removal (bria/video/background-removal), background Transparent, WebM VP9 (alpha), no audio. source: a clip job or a repo mp4.
A source is {"repo": "art/raw/..."} (the public raw link on main) or {"job": n} (that job's output, n lower than this job). These settings are fixed in
this file (LOCKED); a job can change only its words, sources, seed, duration, name and rev, and a picture job its `aspect` (polishloop4: one of
fal's ratios, for a stage picture that must keep its source's shape, such as the last frame of a clip whose first frame is wide).

A run does the jobs of one step in number order, each once. A job already done at its rev is never made again; a job that fal accepted and then failed
is held until the rev is raised (a session looks at it first, so nothing is paid twice by accident); a job fal turned down before taking it is tried
again on the next tap. A job whose source job did not finish is skipped, and so is every job made from it. A request fal accepted is saved as pending
the moment it is accepted and finished by the next run without a new charge. Nothing is sent before the preflight passes: the key, the tools
(ffmpeg, ffprobe, the VP9 decoder for a matte), every repo source (it is in the repo and its public link serves the same bytes), the pushes.
A matte that comes back without a see-through background (a black or colored one, or no alpha channel) is a FAILED job.

Results are saved the moment they arrive in OUT/results/<batch>/<name>.<ext> and OUT/index.json, pushed to branch `studiogen` (never merged, never served)
after each job, and written on the card (studio.jobs: link, file, settings, seed, charge) as each job finishes. fal reports no charge: the charge booked is
the higher of the planned unit price and fal's own price (read before the first send) times what was made, written as an estimate and logged with
tools/costlog.py (one row per run, COSTS_LOG_REPO). Money: the cap (--cap, the card's studio.cap or the batch's) is checked before each send.

Env: FAL_KEY (never printed), FAL_QUEUE and FAL_API (test stand-ins), STUDIO_RAW_BASE (the address of the repo's files on main; test stand-in),
STUDIO_FFMPEG and STUDIO_FFPROBE (tool names), STUDIO_WAIT_MAX (seconds to wait for one request; default falq's 20 minutes), STUDIO_REMOTE (git remote),
GITHUB_SERVER_URL, GITHUB_REPOSITORY, GITHUB_RUN_ID, WANGEN_POLL (seconds between status checks)."""
import os, sys, re, json, time, argparse, datetime, subprocess, shutil, hashlib, io
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import falq
sys.path.insert(0, os.path.join(HERE, '..'))
from studiocheck import *   # STEPS, STEP_NAME, EXT, PRICE, CLIP_EXTRA, REQ_FILE, estimate, source_specs, deps, check_batch, check_doc, check_card (no dependencies)
import costlog   # costs2: the one writer of data/costs.json
import artgen    # Repo: the git helper (sync, update_board, branch_save, branch_restore); never copied

ENDPOINT = {'pictures': 'google/nano-banana-2.1/edit', 'clips': 'minimax/h3-max/image-to-video', 'matte': 'bria/video/background-removal'}
LOCKED = {
    'pictures': {'aspect_ratio': '9:16', 'resolution': '1K', 'output_format': 'png', 'num_images': 1},
    'clips': {'resolution': '768P', 'prompt_expansion_mode': 'disabled'},
    'matte': {'background_color': 'Transparent', 'output_container_and_codec': 'webm_vp9', 'preserve_audio': False}}
BRANCH = 'studiogen'


def say(*a):
    print(time.strftime('%H:%M:%S'), *a, flush=True)


def money(x):
    return '$%.2f' % x


def jdump(doc):
    return json.dumps(doc, indent=1, ensure_ascii=False) + '\n'


def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def run_url():
    r, i = os.environ.get('GITHUB_REPOSITORY'), os.environ.get('GITHUB_RUN_ID')
    return '%s/%s/actions/runs/%s' % (os.environ.get('GITHUB_SERVER_URL', 'https://github.com'), r, i) if r and i else ''


def raw_base():
    return (os.environ.get('STUDIO_RAW_BASE') or 'https://raw.githubusercontent.com/%s/main' % (os.environ.get('GITHUB_REPOSITORY') or 'trivituso81/adventures-of-tom')).rstrip('/')


def job_status(batch, recs):
    """{job number: state} at each job's current rev (a record of an older rev counts as not made)."""
    out = {}
    for j in batch['jobs']:
        r = recs.get(str(j['n']))
        out[j['n']] = r.get('state') if r and r.get('rev') == j.get('rev', 1) else None
    return out


WHY = {'failed': 'failed', 'skipped': 'was skipped', 'pending': 'is still being made at fal', None: 'has not been made yet'}


def decide(j, status, rec):
    """What a run does with job j: 'already' (done at this rev), 'held' (fal took it and it failed: a session raises the rev), 'resume' (accepted, not finished),
    ('skip', why) when a job it is made from did not finish, else 'make'. status is job_status(), updated by the run as jobs finish."""
    if rec and rec.get('rev') == j.get('rev', 1):
        st = rec.get('state')
        if st == 'done': return 'already'
        if st == 'failed' and rec.get('charged'): return 'held'
        if st == 'pending': return 'resume'
    for m in deps(j):
        if status.get(m) != 'done': return ('skip', 'job %d %s' % (m, WHY.get(status.get(m), 'has not finished')))
    return 'make'


# ---- tools and files

def ffbin(kind):
    return os.environ.get('STUDIO_FFMPEG' if kind == 'ffmpeg' else 'STUDIO_FFPROBE') or kind


def probe(path):
    """{w, h, fps, secs, frames, alpha_tag} of a video, or None when it cannot be read."""
    p = subprocess.run([ffbin('ffprobe'), '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,r_frame_rate,nb_read_frames,duration:stream_tags=alpha_mode:format=duration', '-of', 'json', path],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if p.returncode: return None
    try:
        d = json.loads(p.stdout); s = d['streams'][0]
        num, den = (s.get('r_frame_rate') or '0/1').split('/'); fps = float(num) / float(den or 1)
        frames = int(s.get('nb_read_frames') or 0)
        secs = float(s.get('duration') or (d.get('format') or {}).get('duration') or 0) or (frames / fps if fps else 0)
        return {'w': int(s['width']), 'h': int(s['height']), 'fps': round(fps, 3), 'secs': round(secs, 3), 'frames': frames, 'alpha_tag': (s.get('tags') or {}).get('alpha_mode') == '1'}
    except Exception: return None


def check_alpha(path, info):
    """None when the matte has a see-through background, else why not. The decoder is libvpx-vp9 (the built in one drops alpha). Fails when no alpha channel came
    back, or the corners are not fully transparent (Bria fills the background with black unless told otherwise), or almost nothing is see-through."""
    w, h = info['w'], info['h']
    p = subprocess.run([ffbin('ffmpeg'), '-v', 'error', '-c:v', 'libvpx-vp9', '-i', path, '-frames:v', '1', '-pix_fmt', 'rgba', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode or len(p.stdout) < w * h * 4: return 'the matte could not be decoded with the VP9 alpha decoder (%s)' % p.stderr.decode('utf-8', 'replace')[-120:].strip()
    a = p.stdout[3::4][:w * h]
    corners = [a[0], a[w - 1], a[(h - 1) * w], a[h * w - 1]]
    clear = a.count(0) / float(w * h)
    if max(corners) > 8:
        rgb = p.stdout[0:3]
        return 'came back with a %s background and no alpha (corner alpha %d, corner color %d,%d,%d): a black or colored background or an alpha fallback is a failed job' % ('black' if max(rgb) < 24 else 'colored', max(corners), rgb[0], rgb[1], rgb[2])
    if clear < .2: return 'almost nothing is see-through (%d percent): the background was not removed' % round(clear * 100)
    return None


def to_png(data):
    """The picture as a real PNG (fal may send a JPEG or a WebP) and its size, or None."""
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(data)); size = im.size
        if im.format == 'PNG': return data, size
        b = io.BytesIO(); im.convert('RGBA' if 'A' in im.mode else 'RGB').save(b, 'PNG'); return b.getvalue(), size
    except Exception: return None


def blob_sha(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()


def load_requests(repo):
    try: return json.load(open(os.path.join(repo.root, REQ_FILE), encoding='utf-8'))
    except Exception: return {'batches': {}}


def load_index(out):
    try: return json.load(open(os.path.join(out, 'index.json'), encoding='utf-8'))
    except Exception: return {'batches': {}}


def save_index(out, idx):
    f = os.path.join(out, 'index.json')
    json.dump(idx, open(f + '.tmp', 'w', encoding='utf-8'), indent=1, ensure_ascii=False); os.replace(f + '.tmp', f)


def recs_of(idx, bid):
    return idx.setdefault('batches', {}).setdefault(bid, {}).setdefault('jobs', {})


COMPACT = ('n', 'name', 'step', 'rev', 'state', 'url', 'file', 'endpoint', 'settings', 'seed', 'charge', 'charge_basis', 'secs', 'w', 'h', 'fps', 'frames', 'why', 'at', 'charged')


def compact(r):
    return {k: r[k] for k in COMPACT if k in r and r[k] is not None}


# ---- the run

class Studio:
    def __init__(self, a, repo, card_id, batch_id, step, key):
        self.a, self.repo, self.cid, self.bid, self.step, self.key = a, repo, card_id, batch_id, step, key
        self.spend = 0.0
        self.live = {}   # endpoint -> (unit price, unit) read from fal before the first send
        self.fal = None
        self.stop = None   # a reason that ends the whole run (the key was refused)
        self.rep = {'card': card_id, 'batch': batch_id, 'step': step, 'state': 'done', 'made': [], 'failed': [], 'skipped': [], 'held': [], 'pending': [], 'already': [], 'spent': 0.0, 'cap': 0.0, 'estimate': 0.0, 'dry_run': a.dry_run}

    # -- sources
    def src_url(self, spec, recs):
        if 'repo' in spec: return '%s/%s' % (raw_base(), spec['repo'])
        return (recs.get(str(spec['job'])) or {}).get('url')

    def urls_for(self, j, recs):
        out = {}
        for role, x in source_specs(j): out[role] = self.src_url(x, recs)
        return out

    def body_for(self, j, urls):
        s = j['step']
        if s == 'pictures':
            b = dict(LOCKED[s], prompt=j['prompt'], image_urls=[urls['source %d' % (i + 1)] for i in range(len(j['sources']))], seed=j.get('seed', 1))
            if j.get('aspect') in ASPECTS: b['aspect_ratio'] = j['aspect']
        elif s == 'clips': b = dict(LOCKED[s], prompt=j['prompt'], image_url=urls['first'], end_image_url=urls['last'], duration=float(j['duration']), seed=j.get('seed', 1))
        else: b = dict(LOCKED[s], video_url=urls['source'])
        return b

    def unit(self, step):
        lv = self.live.get(ENDPOINT[step])
        base = PRICE[step]
        if lv and ((step == 'pictures' and lv[1] in ('image', 'images')) or (step != 'pictures' and (lv[1] or '').startswith('second'))): base = max(base, lv[0])
        return base

    def cost_max(self, j):
        s = j['step']
        if s == 'pictures': return self.unit(s)
        secs = float(j['duration'] if s == 'clips' else j['secs'])
        return round(self.unit(s) * (secs + CLIP_EXTRA), 4)

    # -- preflight: every check that can fail runs BEFORE the first paid request
    def preflight(self, todo, recs):
        bad = []
        if not self.key: return ['repo secret FAL_KEY is empty or missing']
        for kind in ('ffmpeg', 'ffprobe'):
            p = subprocess.run([ffbin(kind), '-version'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT) if shutil.which(ffbin(kind)) else None
            if p is None or p.returncode: bad.append('the tool %s is not installed on this runner' % kind)
        if any(j['step'] == 'matte' for j in todo) and not bad:
            p = subprocess.run([ffbin('ffmpeg'), '-hide_banner', '-decoders'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            if p.returncode or 'libvpx-vp9' not in p.stdout: bad.append('ffmpeg has no libvpx-vp9 decoder, so a matte\'s alpha channel cannot be checked')
        try:
            import PIL   # noqa: F401
        except Exception: bad.append('the Python package pillow is not installed')
        if bad: return bad
        p = self.repo.git('push', '--dry-run', self.repo.remote, 'HEAD:main', check=False)
        if p.returncode: bad.append('the push to main would fail: ' + p.stdout[-200:])
        p = self.repo.git('push', '--dry-run', '--force', self.repo.remote, 'HEAD:refs/heads/' + BRANCH, check=False)
        if p.returncode: bad.append('the push to branch %s would fail: %s' % (BRANCH, p.stdout[-200:]))
        self.fal = falq.Fal(self.key, os.environ.get('FAL_QUEUE', 'https://queue.fal.run'), os.environ.get('FAL_API', 'https://api.fal.ai'))
        for st in sorted({j['step'] for j in todo}, key=STEPS.index):
            try: self.live[ENDPOINT[st]] = self.fal.price(ENDPOINT[st])   # free call; also proves the key and the endpoint id before anything is sent
            except falq.Stop as x: bad.append(str(x)[:200]); break
        for j in todo:   # every source: a repo picture exists on main and its public link serves the same bytes; an earlier job's output has a link
            for role, x in source_specs(j):
                if 'job' in x:
                    if not (recs.get(str(x['job'])) or {}).get('url') and not any(t['n'] == x['job'] for t in todo): bad.append('job %d: %s is job %d, which has no result yet' % (j['n'], role, x['job']))
                    continue
                pth = x['repo']
                if not self.repo.has(pth): bad.append('job %d: %s %s is not in the repo (main)' % (j['n'], role, pth)); continue
                import requests
                try:
                    r = requests.get('%s/%s' % (raw_base(), pth), timeout=60)
                    want = self.repo.git('rev-parse', 'HEAD:' + pth, check=False).stdout.strip()
                    if r.status_code != 200: bad.append('job %d: the public link of %s answers %d (fal could not fetch it)' % (j['n'], pth, r.status_code))
                    elif want and blob_sha(r.content) != want: bad.append('job %d: the public link of %s serves different bytes than main (a cached older copy; try again in a few minutes)' % (j['n'], pth))
                except Exception as e: bad.append('job %d: the public link of %s could not be read (%s)' % (j['n'], pth, str(e)[:100]))
        return bad

    # -- one job
    def settle_file(self, j, recs_all, data, kind_ext):
        d = os.path.join(self.a.out, 'results', self.bid); os.makedirs(d, exist_ok=True)
        rel = 'results/%s/%s.%s' % (self.bid, j['name'], kind_ext)
        open(os.path.join(self.a.out, rel), 'wb').write(data)
        return rel

    def result_url(self, j, res):
        s = j['step']
        if s == 'pictures': return falq.image_url(res)
        return ((res.get('video') or {}).get('url'))

    def run_job(self, j, rec_all, idx, status, resume):
        """Makes (or finishes) one job. Returns its record. Raises falq.KeyRefused to end the run."""
        recs = rec_all
        n, s = j['n'], j['step']
        old = recs.get(str(n))
        rec = dict(old) if (resume and old) else {'n': n, 'name': j['name'], 'step': s, 'rev': j.get('rev', 1), 'endpoint': ENDPOINT[s], 'seed': j.get('seed', 1) if s != 'matte' else None, 'at': now_iso(), 'run': run_url()}
        if not resume:
            urls = self.urls_for(j, recs); body = self.body_for(j, urls)
            rec.update(settings={k: v for k, v in body.items() if k not in ('prompt', 'image_urls', 'image_url', 'end_image_url', 'video_url')}, sources=urls, prompt=j.get('prompt'), body=body)
            c_max = self.cost_max(j)
            if self.spend + c_max > self.cap + 1e-9:
                return dict(rec, state='skipped', why='the spend cap of %s would be passed (%s spent, this job up to %s): not sent, nothing charged' % (money(self.cap), money(self.spend), money(c_max)), charged=False)
            self.spend += c_max   # booked until the result says what was made
            try: pend = self.fal.send(ENDPOINT[s], body)
            except falq.KeyRefused: self.spend -= c_max; raise
            except falq.Stop as x:   # fal turned it down or did not take it: nothing charged, the job can be tried again
                self.spend -= c_max; return dict(rec, state='failed', why=str(x)[:300], charged=False)
            rec.update(state='pending', pend=pend, charged=True, booked=c_max, why='')
            recs[str(n)] = rec; save_index(self.a.out, idx)   # accepted: kept at once, so a run that dies is finished by the next one without a second charge
            try: self.repo.branch_save(self.a.out, 'studiogen: job %d accepted [skip ci]' % n)
            except Exception as e: say('warning: ' + str(e)[:200])
        else:   # accepted by an earlier run, which already booked and logged it: nothing is added to this run's spend
            say('job %d: finishing the request fal already has (no new charge)' % n)
        pend = rec['pend']
        try:
            res = self.fal.wait(pend)
            url = self.result_url(j, res)
            if not url: raise falq.Gone('the answer has no %s: %s' % ('picture' if s == 'pictures' else 'video', json.dumps(res)[:200]))
            data = self.fal.download(url)
        except falq.KeyRefused: raise
        except falq.Gone as x:
            return dict(rec, state='failed', why=str(x)[:300], charged=True, charge=round(float(rec.get('booked') or 0), 4), charge_basis='fal accepted the request and could not make it: the planned price is kept as the charge (fal billing has the real one)')
        except falq.Stop as x:   # not ready in time, or the download failed: the request is kept
            return dict(rec, state='pending', why=str(x)[:300], charged=True)
        rec['url'] = url
        r = self.accept(j, rec, data)
        if r.get('state') == 'done' and not resume: self.spend += float(r['charge']) - float(rec.get('booked') or 0)   # the booked maximum becomes what was made
        return r

    def accept(self, j, rec, data):
        """The result has arrived: look at it, keep it, book what it cost. A result that is not usable is kept next to the others as -FAILED and the job fails (it was charged)."""
        s = j['step']; ext = EXT[s]
        booked = float(rec.get('booked') or 0)
        def fail(why, data_, ext_=ext):
            rel = self.settle_file(dict(j, name=j['name'] + '-FAILED'), None, data_, ext_)
            return dict(rec, state='failed', why=why, file=rel, charged=True, charge=round(booked, 4), charge_basis='the planned price is kept as the charge (fal billing has the real one)')
        if s == 'pictures':
            got = to_png(data)
            if not got: return fail('the result is not a picture this job can read', data, 'bin')
            data, (w, h) = got
            rel = self.settle_file(j, None, data, ext)
            return dict(rec, state='done', file=rel, w=w, h=h, charged=True, charge=round(self.unit(s), 4), charge_basis=self.basis(s, 'one picture'), why='')
        tmp = os.path.join(self.a.out, '.tmp-' + j['name'] + '.' + ext); open(tmp, 'wb').write(data)
        try: info = probe(tmp)
        finally: pass
        if not info or not info['secs']:
            os.remove(tmp); return fail('the result is not a video ffprobe can read', data, ext)
        if s == 'matte':
            why = check_alpha(tmp, info)
            if why:
                os.remove(tmp); return fail('FAILED: ' + why, data, ext)
        os.remove(tmp)
        rel = self.settle_file(j, None, data, ext)
        secs = info['secs']
        return dict(rec, state='done', file=rel, w=info['w'], h=info['h'], fps=info['fps'], secs=secs, frames=info['frames'], charged=True,
                    charge=round(self.unit(s) * secs, 4), charge_basis=self.basis(s, '%.3f s' % secs), why='')

    def basis(self, s, what):
        return 'estimate, %s: the higher of the planned unit price and fal\'s own (%s) times %s. fal reports no charge; fal billing has the real one.' % (money(self.unit(s)), money(PRICE[s]), what)


def card_text(rep, spent):
    bits = []
    if rep['made']: bits.append('made %d job%s (%s)' % (len(rep['made']), '' if len(rep['made']) == 1 else 's', ', '.join(str(x) for x in rep['made'])))
    if rep['already']: bits.append('%d already made' % len(rep['already']))
    if rep['pending']: bits.append('%d still being made at fal: tap again to finish it with no new charge' % len(rep['pending']))
    if rep['failed']: bits.append('%d failed (%s)' % (len(rep['failed']), '; '.join('job %s: %s' % (f['n'], f['why'][:90]) for f in rep['failed'])))
    if rep['held']: bits.append('%d held until a session raises its rev (%s)' % (len(rep['held']), ', '.join(str(x) for x in rep['held'])))
    if rep['skipped']: bits.append('%d skipped (%s)' % (len(rep['skipped']), '; '.join('job %s: %s' % (f['n'], f['why'][:90]) for f in rep['skipped'])))
    return 'Studio run, %s: %s. Booked about %s (an estimate: fal reports no charge).' % (STEP_NAME.get(rep['step'], rep['step']).lower(), '; '.join(bits) or 'nothing to make', money(spent))


def card_of(b, cid):
    return next(x for x in b['cards'] if x['id'] == cid)


def do_card(a, repo, cid, key):
    board = repo.load_board()
    card = next((c for c in board['cards'] if c['id'] == cid), None)
    if card is None: raise SystemExit('no card %s on the board' % cid)
    st = card.get('studio') or {}
    step = a.step or (st.get('want') or {}).get('step')
    doc = load_requests(repo)
    batch = (doc.get('batches') or {}).get(st.get('batch'))
    S = Studio(a, repo, cid, st.get('batch'), step, key)
    rep = S.rep
    url = run_url()
    # ---- the request must be sound before anything else
    problems = check_card(card, doc) if batch else ['the card names batch %r, which %s does not have' % (st.get('batch'), REQ_FILE)]
    if batch: problems += check_batch(st['batch'], batch)
    if step not in STEPS: problems.append('no step asked (the tap saves studio.want.step)')
    elif batch and step not in (st.get('steps') or []): problems.append('this card does not offer the step %s' % step)
    if problems:
        why = '; '.join(problems)[:600]
        rep['state'] = 'failed'; rep['failed'].append({'n': '*', 'why': why}); say('FAILED before anything was sent:', why)
        if not a.dry_run:
            def bad(b):
                c = card_of(b, cid); s = c.setdefault('studio', {}); s['want'] = False
                s['run'] = {'state': 'failed', 'step': step, 'at': now_iso(), 'run': url, 'made': [], 'failed': rep['failed'], 'skipped': [], 'spent': 0}
                artgen.touch(c, 'Studio run failed before anything was sent (nothing charged): ' + why[:300])
            repo.update_board('board: studio-gen failed %s' % cid, bad)
        return rep
    for j in batch['jobs']: j.setdefault('rev', 1)
    os.makedirs(a.out, exist_ok=True)
    if not a.dry_run: repo.branch_restore(a.out)
    idx = load_index(a.out); recs = recs_of(idx, st['batch'])
    status = job_status(batch, recs)
    jobs = sorted([j for j in batch['jobs'] if j['step'] == step], key=lambda j: j['n'])
    plan, todo, est, mx, sim = [], [], 0.0, 0.0, dict(status)
    for j in jobs:
        d = decide(j, sim, recs.get(str(j['n'])))
        plan.append((j, d))
        if d in ('make', 'resume'):
            todo.append(j)
            if d == 'make': est += estimate(j)[0]; mx += estimate(j)[1]
            sim[j['n']] = 'done'   # for the plan only: a job made from it is planned too
    cap = a.cap or (float(st['cap']) if isinstance(st.get('cap'), (int, float)) and st['cap'] > 0 else 0) or (float(batch['cap']) if isinstance(batch.get('cap'), (int, float)) else 0) or max(1.0, 2 * mx)
    S.cap = cap; rep['cap'] = cap; rep['estimate'] = round(est, 2)
    say('card %s, batch %s, step %s: %d jobs of this step, %d to make. Estimate %s (at most %s) of the %s cap.' % (cid, st['batch'], step, len(jobs), len(todo), money(est), money(mx), money(cap)))
    for j, d in plan:
        e, m_ = estimate(j)
        say('  job %d %s: %s%s' % (j['n'], j['name'], d if isinstance(d, str) else 'skip (%s)' % d[1], '  about %s (at most %s)' % (money(e), money(m_)) if d == 'make' else ''))
    if a.dry_run: say('dry run: nothing sent'); return rep
    rep['already'] = [j['n'] for j, d in plan if d == 'already']

    def mark_running(b):
        c = card_of(b, cid); s = c.setdefault('studio', {})
        s['want'] = False; s['run'] = {'state': 'running', 'step': step, 'at': now_iso(), 'run': url, 'n': len(todo), 'est': round(est, 2)}
    repo.update_board('board: studio-gen running %s' % cid, mark_running)   # FIRST: a second tap cannot pay twice

    def put_job(r):
        def fn(b): card_of(b, cid).setdefault('studio', {}).setdefault('jobs', {})[str(r['n'])] = compact(r)
        try: repo.update_board('board: studio-gen job %d %s [skip ci]' % (r['n'], cid), fn)
        except Exception as x: say('warning: could not write the job on the card: ' + str(x)[:200])

    def finish(settle=True):
        rep['spent'] = round(S.spend, 4)
        if settle and S.spend > 0:
            ids = rep['made'] + [f['n'] for f in rep['failed'] if f['n'] != '*'] + rep['pending']
            row = {'service': 'fal', 'amount': round(S.spend, 4),
                   'what': 'Animation Studio %s (batch %s: jobs %s) made by the studio-gen Action. A booked estimate: fal reports no charge.' % (step, st['batch'], ', '.join(str(x) for x in ids)),
                   'source': 'studio-gen run' + (' ' + url if url else '')}
            if url: row['run'] = url
            try: costlog.log_usage(repo.root, [row], remote=repo.remote, msg='costs: studio-gen spend logged [skip ci]')
            except Exception as x: say('warning: could not log the spend: ' + str(x)[:200])
        if rep['failed'] and not rep['made'] and not rep['pending']: rep['state'] = 'failed'
        elif rep['failed'] or rep['pending']: rep['state'] = 'partly'
        def fin(b):
            c = card_of(b, cid); s = c.setdefault('studio', {})
            s['want'] = False
            s['run'] = {'state': rep['state'], 'step': step, 'at': now_iso(), 'run': url, 'made': rep['made'], 'already': rep['already'], 'failed': rep['failed'], 'skipped': rep['skipped'], 'held': rep['held'], 'pending': rep['pending'], 'spent': rep['spent'], 'cap': cap}
            artgen.touch(c, card_text(rep, rep['spent']))
            if s.get('done_when_made') and rep['state'] == 'done' and not rep['skipped'] and not rep['held']:   # the tap was the whole job: the card closes, and whatever waits on it starts
                allj = [j for j in batch['jobs'] if j['step'] in (st.get('steps') or [])]
                got = s.get('jobs') or {}
                if all((got.get(str(j['n'])) or {}).get('state') == 'done' and (got.get(str(j['n'])) or {}).get('rev') == j['rev'] for j in allj):
                    c['col'] = 'done'; c['done'] = datetime.date.today().isoformat()
                    artgen.touch(c, 'Done: every job of this card is made. The results are on branch studiogen.')
        try: repo.update_board('board: studio-gen %s %s' % (rep['state'], cid), fin)
        except Exception as x: say('warning: could not write the run on the card: ' + str(x)[:200])
        try: repo.branch_save(a.out)
        except Exception as x: say('warning: ' + str(x)[:200])
        say('DONE. made %d, skipped %d, failed %d, held %d, pending %d, booked about %s' % (len(rep['made']), len(rep['skipped']), len(rep['failed']), len(rep['held']), len(rep['pending']), money(S.spend)))
        return rep

    bad = S.preflight(todo, recs) if todo else []
    if bad:
        for b in bad: say('preflight:', b)
        rep['failed'].append({'n': '*', 'why': '; '.join(bad)[:500]}); rep['state'] = 'failed'
        return finish(False)
    say('preflight ok')
    falq.POLL_MAX_S = float(os.environ.get('STUDIO_WAIT_MAX') or falq.POLL_MAX_S)
    try:
        for j in jobs:
            n = j['n']
            d = decide(j, status, recs.get(str(n)))
            if d == 'already': continue
            if d == 'held':
                rep['held'].append(n); status[n] = 'failed'; say('job %d: held (fal took it and it failed; a session raises the rev first)' % n); continue
            why = S.stop if S.stop else (d[1] if isinstance(d, tuple) else None)
            if why:
                if d == 'resume': rep['pending'].append(n); continue   # accepted earlier: stays as it is
                r = {'n': n, 'name': j['name'], 'step': step, 'rev': j['rev'], 'state': 'skipped', 'why': why, 'charged': False, 'at': now_iso()}
                recs[str(n)] = r; status[n] = 'skipped'; rep['skipped'].append({'n': n, 'why': why}); save_index(a.out, idx); put_job(r); say('job %d: skipped (%s)' % (n, why)); continue
            say('job %d %s: %s' % (n, j['name'], 'making' if d == 'make' else 'finishing'))
            try: r = S.run_job(j, recs, idx, status, d == 'resume')
            except falq.KeyRefused as x:
                S.stop = 'fal refused the key; nothing more was sent in this run'; rep['failed'].append({'n': n, 'why': str(x)[:300]}); status[n] = 'failed'; continue
            recs[str(n)] = r; status[n] = r['state']; save_index(a.out, idx)
            try: repo.branch_save(a.out, 'studiogen: job %d %s [skip ci]' % (n, r['state']))
            except Exception as x: say('warning: ' + str(x)[:200])
            put_job(r)
            if r['state'] == 'done': rep['made'].append(n); say('job %d: done (%s, booked %s)' % (n, r.get('file'), money(r.get('charge') or 0)))
            elif r['state'] == 'pending': rep['pending'].append(n); say('job %d: still at fal (%s)' % (n, r.get('why')))
            elif r['state'] == 'skipped': rep['skipped'].append({'n': n, 'why': r['why']}); say('job %d: skipped (%s)' % (n, r['why']))
            else: rep['failed'].append({'n': n, 'why': r['why']}); say('job %d: FAILED (%s)' % (n, r['why']))
    finally:
        finish()
    return rep


def pull(a, repo):
    if not repo.branch_restore(a.out): say('no branch %s yet: nothing has been made' % BRANCH); return 1
    idx = load_index(a.out)
    for bid, b in sorted((idx.get('batches') or {}).items()):
        if a.batch and bid != a.batch: continue
        say('batch %s' % bid)
        for n, r in sorted((b.get('jobs') or {}).items(), key=lambda kv: int(kv[0])):
            say('  job %s %s rev %s %s %s %s seed %s booked %s%s' % (n, r.get('name'), r.get('rev'), r.get('state'), r.get('file') or '', r.get('url') or '', r.get('seed'), money(r.get('charge') or 0), ('  WHY: ' + r['why']) if r.get('why') else ''))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--card', default=''); ap.add_argument('--step', default=''); ap.add_argument('--cap', type=float, default=0.0); ap.add_argument('--batch', default='')
    ap.add_argument('--dry-run', action='store_true'); ap.add_argument('--save-only', action='store_true'); ap.add_argument('--check', action='store_true'); ap.add_argument('--pull', action='store_true')
    ap.add_argument('--out', default=os.path.join(os.getcwd(), 'studiogen-out')); ap.add_argument('--repo', default=os.path.abspath(os.path.join(HERE, '..', '..')))
    a = ap.parse_args()
    repo = artgen.Repo(a.repo, os.environ.get('STUDIO_REMOTE', 'origin')); repo.branch = BRANCH
    if a.check:
        doc = load_requests(repo); bad = check_doc(doc)
        board = repo.load_board()
        for c in board['cards']:
            if 'studio' in c: bad += check_card(c, doc)
        for b in bad: print('BAD', b)
        print('studio requests ok' if not bad else 'studio requests FAIL'); return 1 if bad else 0
    os.makedirs(a.out, exist_ok=True)
    if a.pull: return pull(a, repo)
    if a.save_only:
        if os.path.exists(os.path.join(a.out, 'index.json')): repo.branch_save(a.out); say('saved branch ' + BRANCH)
        return 0
    if not a.dry_run:
        if repo.git('status', '--porcelain', check=False).stdout.strip() and not os.environ.get('CI'): raise SystemExit('The repo working copy is not clean; studiogen resets it to main, so it will not run here.')
        repo.sync()
    board = repo.load_board()
    cards = [c for c in board['cards'] if (c['id'] == a.card if a.card else (c.get('studio') or {}).get('want'))]
    if a.card and not cards: raise SystemExit('no card %s on the board' % a.card)
    if not cards: say('no card asks for a studio step: nothing to do'); return 0
    key = os.environ.get('FAL_KEY', '')
    reps = [do_card(a, repo, c['id'], key) for c in cards]
    json.dump(reps if len(reps) != 1 else reps[0], open(os.path.join(a.out, 'studio-report.json'), 'w'), indent=1)
    return 0 if all(r.get('state') != 'failed' for r in reps) else 1


if __name__ == '__main__':
    sys.exit(main())
