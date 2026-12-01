#!/usr/bin/env python3
"""guideflow3: the Battle Guide worker (plan claude/guide-flow-plan.md sections 3.2 D6 to D8, D10, D11, D15, 6 and 7).

One run of the `guide-work` workflow runs this once per lane. It works through every queued row of its lane in tools/guidegen/store.py's queue.json,
`--pool` rows at the same time, keeps looking for new rows while it works, and leaves `--linger` seconds after the line is empty.
It exits 0 even when rows failed: a failed row is a row, not a failed run.

  python3 -I tools/guidegen/worker.py --lane pic|vid [--pool 4] [--linger 120] [--once] [--dry-run]

--once   work through what is queued and leave at once (tests).   --dry-run   treat every row as a dry row (nothing is called, nothing is saved).
Lane pic: kind picture (a start picture made on fal from the hero, measured, facing checked, mirrored when it faces left to right, kept on branch guidegen
as startpics/<who>-hero.png) and kind upload (a picture Tom painted: only the measured checks, used exactly as painted).
Lane vid (guideflow4): kind video, route wan: one family video on fal from the start picture, then at once tools/guidegen/make_take.py for that one video (marks, clip gate,
preview), the take and the mp4 kept on branch guidegen with keep.py and confirmed there, then the row is done. A row with `replay` (a stored mp4 on branch guidegen or wangen)
skips fal and runs the same checks for nothing. No daily limit; the limits that stay are the row's own cap (at most $1) and the price.
Environment: FAL_KEY, XAI_API_KEY, GH_TOKEN, GITHUB_REPOSITORY, GITHUB_RUN_ID, COSTS_LOG_REPO. Tests: python3 -I tools/guidegen/worker_test.py"""
import argparse, base64, copy, io, json, os, re, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'art-library'))
import store

BRANCH = 'guidegen'
PIC_CAP = 0.30
OWN_LINE = 'You uploaded your own picture for this person. Tap Go back to a generated picture first.'
# Picture wording that has no row in store.WORDS (X6 and X16 are written for videos); the same plain style, no em dash.
NO_PIC = ('The picture service returned no picture. Nothing was spent.', 'Tap Make another.')
NO_JUDGE = ('The picture was made but its facing could not be checked.', 'Tap Make another.')
TOO_SMALL = ('The figure is too small in the picture.', 'Make the figure fill more of the picture, then tap Upload my own.')
NO_HERO = ('There is no start picture recipe for this person yet.', 'Send a note to Claude from this sheet.')
BAD_PICTURE = ('That file could not be read as a picture.', 'Send a PNG or a JPEG, then tap Upload my own.')
NO_OWN_START = ('The start picture of this move is not in the game yet.', 'Make it on the move sheet (Make the start picture), approve it in the Art Library, then ask again.')
NO_START = ('There is no start picture for this person yet.', 'Make the start picture first.')
NOT_YET = ('This kind of video is not made by this line.', 'Send a note to Claude from this sheet.')
NO_XAI_RECIPE = ('There is no recipe for this monster video yet.', 'Send a note to Claude from this sheet.')
XAI_STOP = ('The video service refused the request.', 'Check the key and the balance at xAI, then tap Try again.')
NO_PROP_PROMPT = ('This picture has no prompt.', 'Send a note to Claude from this sheet.')
BAD_SETTINGS = ('A setting of this picture is not one the model accepts.', 'Open Settings for this one, tap Reset, then Make this picture again.')
BAD_VSETTINGS = ('A setting of this video is not one the model accepts.', 'Open Settings for this one, tap Reset, then Make this video again.')
NO_PART_PIC = ('A picture of this part is not in the game yet.', 'Make it in step 2 (Pictures), tap Use this one, wait for it to be ready, then tap Make this video again.')
NO_PART_PROMPT = ('This video has no prompt.', 'Send a note to Claude from this sheet.')
PART_CAP = 2.0                 # partsflow3: the most one part video may cost (a 5 s part at 1080p on Prime is $1.40); the price is shown on the button before the tap
XAI_CAP = 0.15                 # guideflow8 (D17): the most one monster video may cost
NO_REPLAY = ('The stored video for this free test was not found.', '')
VID_TEMPLATE = 'tom-idle'      # the proven Wan settings every Guide video copies (720p, 5 s, seed 81, first and last frame the start picture)


def take_seed(seed, take):
    """guideseed1 (Tom 2026-11-28: a new take "looks the same"): the seed fixes the performance, and every Guide video copied seed 81, so takes 2 to 6
    of Tom's idle were one performance five times (breath starts at video frame 19 to 27, the same nod, the blink near frame 75). Take 1 keeps the
    recipe's seed; take n uses seed + n - 1, so Make another gives a different performance and a take can be made again from its number."""
    return int(seed or 0) + max(0, int(take or 0) - 1)
VID_CAP = 1.0
CREDIT = re.compile(r'balance|credit|locked|payment|billing|exhausted', re.I)


def say(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def poll(): return float(os.environ.get('WORKER_POLL', '5'))
def dry_wait(): return float(os.environ.get('WORKER_DRYWAIT', '2'))
def backoff(): return float(os.environ.get('WORKER_BACKOFF', '30'))


# ---- reading and saving files on branch guidegen ----
def read_guidegen(path, branch=BRANCH):
    """The bytes of a file on branch guidegen (or another branch; through the blobs API when the contents answer is empty), or None when it is not there."""
    st, j = store._call('GET', 'contents/%s?ref=%s' % (path, branch))
    if st == 404: return None
    if st != 200: raise store.StoreError('read of %s failed: HTTP %s' % (path, st))
    c = j.get('content') or ''
    if not c and j.get('sha') and j.get('size', 1):
        st, b = store._call('GET', 'git/blobs/' + j['sha'])
        if st != 200: raise store.StoreError('blob read of %s failed: %s' % (path, st))
        c = b.get('content') or ''
    return base64.b64decode(c.replace('\n', '')) if c else b''


def keep_file(rel, data):
    """Save one file on branch guidegen with tools/guidegen/keep.py (never overwrites what another job added) and confirm it is there. True or False."""
    import keep
    d = tempfile.mkdtemp(prefix='guideput-')
    p = os.path.join(d, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(data)
    url = os.environ.get('GUIDE_KEEP_URL', '')
    try:
        rc = keep.main([d, '--msg', 'guidegen: %s [skip ci]' % rel] + (['--url', url] if url else []))
    except Exception as x:
        say('keep failed: %s' % str(x)[:200].replace(os.environ.get('GH_TOKEN', '\0'), '***')); return False
    if rc != 0: return False
    try: got = read_guidegen(rel)
    except store.StoreError: got = None
    return got == data


# ---- the checks ----
def reason(checks):
    """The words for a failed measured check: with a background that is not flat magenta, cut off at the edge, too small in the frame."""
    bad = {c['id'] for c in checks if not c['ok']}
    if 'magenta' in bad: return 'with a background that is not flat magenta'
    if bad & {'flat', 'inside'}: return 'cut off at the edge'
    return 'too small in the frame'


def prepare_upload(data):
    """(png bytes to measure and use, note). A PNG with no see-through pixels is used byte for byte; see-through pixels are blended onto flat magenta FF00FF
    (a pixel that is fully opaque keeps its colour exactly); any other format is decoded and saved as a PNG (lossless)."""
    from PIL import Image
    import numpy as np
    im = Image.open(io.BytesIO(data)); fmt = im.format
    has_alpha = im.mode in ('RGBA', 'LA', 'PA') or 'transparency' in im.info
    if has_alpha:
        rgba = np.asarray(im.convert('RGBA')).astype(np.float32); a = rgba[..., 3:4] / 255.0
        if (rgba[..., 3] < 255).any():
            out = rgba[..., :3] * a + np.array([255, 0, 255], np.float32) * (1 - a)
            b = io.BytesIO(); Image.fromarray(np.rint(out).astype(np.uint8), 'RGB').save(b, 'PNG', optimize=True)
            return b.getvalue(), 'The see-through background was filled with flat magenta.'
    if fmt == 'PNG': return data, ''
    b = io.BytesIO(); im.convert('RGB').save(b, 'PNG', optimize=True); return b.getvalue(), 'The picture was saved as a PNG without any change to its pixels.'


def own_active(doc, who):
    """True when the newest finished picture or upload of this person is one Tom uploaded."""
    done = [i for i in doc['items'].values() if i.get('who') == who and i.get('kind') in ('picture', 'upload') and i['state'] == 'done']
    if not done: return False
    return max(done, key=lambda i: (i.get('since') or '', i['id'])).get('kind') == 'upload'


# ---- guidevup1: a video Tom uploaded ----
VID_MAX_SEC = 12.0             # the page refuses longer files too; a battle move is 1 to 6 seconds
VID_MIN_SEC = 0.5
VID_MAX_H = 1280               # the tall Wan frame; a taller video is scaled down (the game cuts it to figRows anyway)
VID_MAX_FPS = 30
VID_MIN_TALL = 0.45            # looser than a start picture's 0.60: a wide (square) move frame leaves room for a reaching arm
BAD_VIDEO = ('That file could not be read as a video.', 'Send an MP4, MOV or WebM, then tap Upload my own video.')
VID_LONG = ('The video is longer than 12 seconds.', 'Cut it to the move itself, then tap Upload my own video.')
VID_SHORT = ('The video is shorter than half a second.', 'Send the whole move, then tap Upload my own video.')
VID_BG = ('The background is not one flat magenta.', 'Make the video on a plain magenta background (FF00FF), or send one with a see-through background, then tap Upload my own video.')
VID_EDGE = ('In the first picture the figure touches the edge of the frame.', 'Start the video with a little empty space around the person, then tap Upload my own video.')
VID_SMALL = ('The person is too small in the first picture.', 'Make the person fill more of the frame, then tap Upload my own video.')
VID_NONE = ('No person was found on the background.', 'Check the video shows the person on magenta, then tap Upload my own video.')


def probe_video(path):
    """{w, h, fps, dur, alpha, vp9} of the first video stream, or None when it is not a video."""
    import subprocess
    try:
        p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=codec_name,pix_fmt,width,height,r_frame_rate,avg_frame_rate,duration:stream_tags=alpha_mode:format=duration',
                            '-of', 'json', path], capture_output=True, text=True, timeout=60)
        j = json.loads(p.stdout or '{}')
    except Exception: return None
    st = (j.get('streams') or [None])[0]
    if not st or not st.get('width'): return None
    def rate(r):
        try: a, b = str(r).split('/'); return float(a) / float(b) if float(b) else 0.0
        except Exception: return 0.0
    fps = rate(st.get('avg_frame_rate')) or rate(st.get('r_frame_rate'))
    try: dur = float(st.get('duration') or (j.get('format') or {}).get('duration') or 0)
    except ValueError: dur = 0.0
    pf = st.get('pix_fmt') or ''
    alpha_tag = str((st.get('tags') or {}).get('alpha_mode') or (st.get('tags') or {}).get('ALPHA_MODE') or '') == '1'
    return {'w': int(st['width']), 'h': int(st['height']), 'fps': fps, 'dur': dur, 'vp9': st.get('codec_name') == 'vp9', 'vp8': st.get('codec_name') == 'vp8',
            'alpha': alpha_tag or bool(re.search(r'(^|[^a-z])(yuva|rgba|argb|bgra|abgr|gbrap|ya)', pf))}


def prepare_video(src, out, flip=False):
    """Writes `out`: H.264 MP4 on flat magenta, at most VID_MAX_FPS pictures a second and VID_MAX_H tall, even sides, flipped when asked, no sound.
    An opaque video keeps its pixels (only re-encoded); see-through pixels are laid over FF00FF. Returns None, or (why, do) for Tom."""
    import subprocess
    m = probe_video(src)
    if not m: return BAD_VIDEO
    if m['dur'] and m['dur'] > VID_MAX_SEC + 0.05: return VID_LONG
    if m['dur'] and m['dur'] < VID_MIN_SEC: return VID_SHORT
    sc = min(1.0, VID_MAX_H / float(m['h']))
    W = max(2, int(m['w'] * sc) // 2 * 2); H = max(2, int(m['h'] * sc) // 2 * 2)
    fps = min(VID_MAX_FPS, round(m['fps'])) if m['fps'] else VID_MAX_FPS
    chain = 'fps=%d,scale=%d:%d:flags=lanczos%s' % (fps, W, H, ',hflip' if flip else '')
    dec = (['-c:v', 'libvpx-vp9'] if m['vp9'] else ['-c:v', 'libvpx'] if m['vp8'] else []) if m['alpha'] else []
    if m['alpha']:
        fc = 'color=c=0xFF00FF:s=%dx%d:r=%d[bg];[0:v]format=rgba,%s[f];[bg][f]overlay=shortest=1:format=auto,format=yuv420p[v]' % (W, H, fps, chain)
    else:
        fc = '[0:v]%s,format=yuv420p[v]' % chain
    cmd = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y'] + dec + ['-i', src, '-filter_complex', fc, '-map', '[v]', '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-movflags', '+faststart', out]
    try: r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    except Exception: return BAD_VIDEO
    if r.returncode or not os.path.exists(out) or not os.path.getsize(out): say('ffmpeg: ' + (r.stderr or '')[-300:]); return BAD_VIDEO
    m2 = probe_video(out)
    if not m2: return BAD_VIDEO
    if m2['dur'] and m2['dur'] < VID_MIN_SEC: return VID_SHORT
    return None


def video_frame(path, t):
    """One picture of the video at t seconds, as PNG bytes (or None)."""
    import subprocess
    try: r = subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-ss', '%.3f' % max(0.0, t), '-i', path, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True, timeout=60)
    except Exception: return None
    return r.stdout or None


def measure_video(path, bg_near=None):
    """The start picture's free checks (tools/art-library/startpic.py measure) on the first, middle and last pictures: every one on flat magenta with a
    person on it; the first one with the whole person inside the frame and tall enough. (Reaching out of the frame later in the move is the clip gate's
    business, as for a generated take.) Returns None or (why, do)."""
    import startpic
    m = probe_video(path) or {'dur': 0}
    d = max(0.0, float(m.get('dur') or 0))
    for k, t in enumerate((0.0, d / 2, max(0.0, d - 0.1))):
        png = video_frame(path, t)
        if not png: return BAD_VIDEO
        r = startpic.measure(png, bg_near); bad = {c['id'] for c in r['checks'] if not c['ok']}
        if 'magenta' in bad: return VID_BG
        if 'figure' in bad: return VID_NONE
        if k == 0 and bad & {'flat', 'inside'}: return VID_EDGE
        if k == 0 and r.get('bbox') and (r['bbox'][3] - r['bbox'][1]) < VID_MIN_TALL * r['size'][1]: return VID_SMALL
    return None


WIDE = {'fit': '1080x1080', 'aspect_ratio': '1:1', 'resolution': '1080p'}   # wideframe1: Wan 3.0 accepts 1:1; 1080p keeps the figure as sharp as the tall 720x1280 frame


def frame_of(repo, anim_id):
    """The frame a move asks for in its spec: 'wide' or 'tall'. The saved draft is read first (Tom presses Make another before he presses Finished), then the live part."""
    if not anim_id: return 'tall'
    try:   # the file name is the Guide's slug (the index of data/moves/ names it; else the rule of tools/movebench/specwrite.py slug_of; not imported, so no other folder is put on the path)
        slug = None
        try: slug = json.load(open(os.path.join(repo, 'data', 'moves', 'index.json'), encoding='utf-8'))['anims'].get(anim_id, {}).get('slug')   # the small index (guide-anims.json is large and four rows start at once)
        except (OSError, ValueError, KeyError): pass
        d = json.load(open(os.path.join(repo, 'data', 'moves', (slug or re.sub(r'[:_]', '-', anim_id)) + '.json'), encoding='utf-8'))
    except (OSError, ValueError): return 'tall'
    for part in ('draft', 'live'):
        sec = d.get(part)
        if sec is not None: return 'wide' if (sec.get('body') or {}).get('frame') == 'wide' else 'tall'
    return 'tall'


def body_of(repo, anim_id):
    """The body section of a move's spec (the saved draft first, then the live part), or {}."""
    if not anim_id: return {}
    try:
        slug = None
        try: slug = json.load(open(os.path.join(repo, 'data', 'moves', 'index.json'), encoding='utf-8'))['anims'].get(anim_id, {}).get('slug')
        except (OSError, ValueError, KeyError): pass
        d = json.load(open(os.path.join(repo, 'data', 'moves', (slug or re.sub(r'[:_]', '-', anim_id)) + '.json'), encoding='utf-8'))
    except (OSError, ValueError): return {}
    for part in ('draft', 'live'):
        sec = d.get(part)
        if sec is not None: return sec.get('body') or {}
    return {}


def apply_expand(job, repo, anim_id):
    """idlestart1: a move whose spec says body.expand false is sent with Wan's prompt expansion off (the prompt reaches the video model word for word).
    Absent means on, the setting every other Guide video keeps."""
    if body_of(repo, anim_id).get('expand') is False:
        job['input'] = dict(job['input'], enable_prompt_expansion=False)
    return job


def apply_frame(job, repo, anim_id):
    if frame_of(repo, anim_id) != 'wide': return job
    job['fit'] = WIDE['fit']; job['frame_mode'] = 'wide'
    job['input'] = dict(job['input'], aspect_ratio=WIDE['aspect_ratio'], resolution=WIDE['resolution'])
    return job


class Worker:
    def __init__(self, lane, pool=4, linger=120, once=False, dry_run=False, alive=None, fal=None, judge_factory=None, jobs=None, repo=ROOT, run_id=None, xai=None):
        self.lane, self.pool, self.linger, self.once, self.dry_run = lane, pool, linger, once, dry_run
        self.run_id = int(run_id if run_id is not None else (os.environ.get('GITHUB_RUN_ID') or 0))
        self.alive = alive or self.github_alive
        self.repo = repo
        self.jobs = jobs
        self.key = os.environ.get('FAL_KEY', '')
        self.fal = fal
        self.xai = xai
        self.judge_factory = judge_factory
        self._judge = None
        self.stop_claim = False
        self.pause_until = 0.0   # X7: fal said it is busy; no new claim until then
        self.no_gate = bool(os.environ.get('GUIDE_NO_GATE'))   # tests: take checks without the clip gate
        self.lock = threading.RLock()
        self.spent = {'fal': 0.0, 'xai': 0.0, 'xaivid': 0.0}
        self.tmp = tempfile.mkdtemp(prefix='guidework-')

    # ---- GitHub: is a run still going? ----
    @staticmethod
    def github_alive(run_id):
        """True (queued or running), False (completed) or None (GitHub did not say)."""
        try:
            st, j = store._call('GET', 'actions/runs/%s' % run_id)
        except store.StoreError: return None
        if st != 200: return None
        return j.get('status') != 'completed'

    # ---- the services (made when first needed, so a dry run and an upload need no key) ----
    def get_fal(self):
        with self.lock:
            if self.fal is None:
                from falq import Fal
                self.fal = Fal(self.key, os.environ.get('FAL_QUEUE', 'https://queue.fal.run'), os.environ.get('FAL_API', 'https://api.fal.ai'))
            return self.fal

    def get_xai(self):
        """guideflow8: the same xAI client the clip-gen Action uses (tools/art-library/clipgen.py, class Xai: send, wait, download)."""
        with self.lock:
            if self.xai is None:
                import clipgen
                self.xai = clipgen.Xai(os.environ.get('XAI_API_KEY', ''), os.environ.get('XAI_BASE', 'https://api.x.ai'))
            return self.xai

    def get_judge(self):
        with self.lock:
            if self._judge is None:
                if self.judge_factory: self._judge = self.judge_factory()
                elif os.environ.get('XAI_API_KEY'):
                    import artqa
                    self._judge = artqa.Judge(os.environ['XAI_API_KEY'], os.environ.get('XAI_BASE', 'https://api.x.ai')); self._judge.pick()
            return self._judge

    def get_jobs(self):
        if self.jobs is None:
            self.jobs = json.load(open(os.path.join(self.repo, 'tools', 'art-library', 'wangen-jobs.json'), encoding='utf-8'))
        return self.jobs

    # ---- one row ----
    def fail_row(self, it, pair, **fields):
        why, do = pair
        try: store.set_state(it['id'], 'failed', actor='worker', why=why, do=do, **fields)
        except (store.Refused, store.StoreError) as x: say('could not mark %s failed: %s' % (it['id'], x))

    def fail_code(self, it, code, fmt=None, **fields):
        try: store.fail(it['id'], code, actor='worker', fmt=fmt or {}, **fields)
        except (store.Refused, store.StoreError) as x: say('could not mark %s failed: %s' % (it['id'], x))

    def handle(self, it):
        try:
            if it.get('dry') or self.dry_run: return self.run_dry(it)
            if it['kind'] == 'upload': return self.run_upload(it)
            if it['kind'] == 'picture': return self.run_picture(it)
            if it['kind'] == 'prop': return self.run_prop(it)
            if it['kind'] == 'video': return self.run_video(it)
            self.fail_row(it, ('This kind of request is not made by this line.', 'Send a note to Claude from this sheet.'))
        except Exception as x:   # a row that crashes the worker would hang as "making": it fails with the reason instead
            say('%s crashed: %r' % (it['id'], x))
            self.fail_row(it, ('The job hit an unexpected error: %s' % str(x)[:120].replace(os.environ.get('FAL_KEY', '\0'), '[key]'), 'Tap Try again.'))

    def run_dry(self, it):
        """Walks every state with two second waits; calls nothing, saves nothing, spends nothing."""
        say('%s dry run' % it['id'])
        time.sleep(dry_wait()); store.set_state(it['id'], 'checking', actor='worker')
        time.sleep(dry_wait())
        res = ({'n': it.get('take', 0), 'js': '', 'img': '', 'frames': 0, 'kb': 0, 'words': '', 'gate': None, 'dry': True} if it['kind'] == 'video'
               else {'path': '', 'fit': [], 'own': False, 'checks': [], 'main': False, 'dry': True} if it['kind'] == 'prop'
               else {'path': '', 'mirrored': False, 'own': False, 'checks': [], 'main': False, 'dry': True})
        store.set_state(it['id'], 'done', actor='worker', result=res, cost=0)

    # ---- an uploaded picture: measured checks only ----
    def run_upload(self, it):
        import startpic
        who = it.get('who') or ''; rel = it.get('upload') or ''
        if not rel: return self.fail_row(it, BAD_PICTURE)
        data = read_guidegen(rel)
        if not data: return self.fail_row(it, ('Your picture was not found on the server.', 'Tap Upload my own again.'))
        store.set_state(it['id'], 'checking', actor='worker')
        try: png, note = prepare_upload(data)
        except Exception: return self.fail_row(it, BAD_PICTURE)
        m = startpic.measure(png)
        if not m['ok']:
            bad = {c['id'] for c in m['checks'] if not c['ok']}
            if bad & {'magenta', 'figure'}: return self.fail_code(it, 'X13')
            if bad & {'flat', 'inside'}: return self.fail_code(it, 'X14')
            return self.fail_row(it, TOO_SMALL)
        out = 'startpics/%s-hero.png' % who
        if not (keep_file(out, png) or keep_file(out, png)): return self.fail_code(it, 'X16')
        checks = [dict(id=c['id'], ok=c['ok'], say=c['say']) for c in m['checks']]
        store.set_state(it['id'], 'done', actor='worker', result={'path': out, 'mirrored': False, 'own': True, 'checks': checks, 'main': False, 'note': note}, cost=0)

    # ---- a generated picture ----
    def row_fal(self, it, what, state, endpoint='google/nano-banana-2.1/edit'):
        """Write the fal request number on the row the moment fal accepts it (called from the ledger's save, before anything waits)."""
        p = state['pending'].get(what)
        if p and not state.get('_told'):
            state['_told'] = True
            store.set_fields(it['id'], actor='worker', fal={'endpoint': endpoint, 'request_id': p['rid'], 'status_url': p['status_url'], 'response_url': p['response_url'], 'est': p.get('est')})

    def run_fal(self, it, job, what, state, cap, resume):
        """One fal call (or the pick-up of the request the row already holds, no new charge). Returns (code, report, folder the file is in)."""
        import types, wangen
        out = os.path.join(self.tmp, it['id']); os.makedirs(out, exist_ok=True)
        ns = types.SimpleNamespace(out=out, repo=self.repo, dry_run=False, cap=cap, tell=None)
        state['_told'] = False
        old = it.get('fal') or {}
        if old.get('request_id') and resume and what not in state['pending']:
            state['pending'][what] = {'rid': old['request_id'], 'status_url': old['status_url'], 'response_url': old['response_url'], 'rev': job['rev'], 'est': old.get('est') or 0.15,
                                      'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}
            state['_told'] = True
        code, rep = wangen.run_one(what, job, ns, state, self.lock, lambda: self.row_fal(it, what, state, job.get('endpoint') or 'google/nano-banana-2.1/edit'), self.get_fal(), self.key, say)
        return code, rep, out

    def make_once(self, it, job, what, state, cap):
        """One fal picture call. Returns (png bytes or None, error text, code)."""
        code, rep, out = self.run_fal(it, job, what, state, cap, what.endswith('-a'))
        if rep.get('file'): return open(os.path.join(out, rep['file']), 'rb').read(), '', 0
        return None, rep.get('error') or 'no picture', code

    def run_picture(self, it):
        import startpic
        who = it.get('who') or ''
        doc, _ = store.load()
        if own_active(doc, who) and not it.get('force'): return self.fail_row(it, (OWN_LINE, ''))
        base = self.get_jobs().get('start-' + who)
        if not base: return self.fail_row(it, NO_HERO)
        cap = min(float(it.get('cap') or PIC_CAP), PIC_CAP)
        state = {'spent': 0.0, 'calls': [], 'pending': {}}
        job = copy.deepcopy(base); job['rev'] = 1
        est = float(job['est'])
        if est > cap + 1e-9: return self.fail_code(it, 'X22')
        judge = self.get_judge()
        png = None; rec = None; checks = []
        for attempt in 'ab':
            what = 'pic-%s-%s' % (re.sub(r'[^A-Za-z0-9_-]', '-', it['id']), 'a' if attempt == 'a' else 'b')
            data, err, code = self.make_once(it, job, what, state, cap)
            if data is None:
                if code == 3: return self.finish_failed_pic(it, state, ('X22',), cost=state['spent'])
                if CREDIT.search(err):
                    self.stop_claim = True
                    return self.finish_failed_pic(it, state, ('X5',), cost=state['spent'])
                return self.finish_failed_pic(it, state, None, pair=NO_PIC, cost=state['spent'])
            if attempt == 'a': store.set_state(it['id'], 'checking', actor='worker', cost=round(state['spent'], 4))
            out, rec = startpic.judge_picture(data, judge)
            checks = [dict(id=c['id'], ok=c['ok'], say=c['say']) for c in rec['checks']]
            if out is not None: png = out; break
            measured_bad = any(not c['ok'] for c in rec['checks'])
            if not measured_bad: return self.finish_failed_pic(it, state, None, pair=NO_JUDGE, cost=state['spent'])
            if attempt == 'b': return self.finish_failed_pic(it, state, ('X11', {'reason': reason(rec['checks'])}), cost=state['spent'])
            if state['spent'] + est > cap + 1e-9: return self.finish_failed_pic(it, state, ('X11', {'reason': reason(rec['checks'])}), cost=state['spent'])
            say('%s failed a measured check, one more try' % it['id'])
        rel = 'startpics/%s-hero.png' % who
        if not (keep_file(rel, png) or keep_file(rel, png)): return self.finish_failed_pic(it, state, ('X16',), cost=state['spent'])
        res = {'path': rel, 'mirrored': bool(rec.get('mirrored')), 'own': False, 'checks': checks, 'main': False}
        if rec.get('note'): res['note'] = rec['note']
        store.set_state(it['id'], 'done', actor='worker', result=res, cost=round(state['spent'], 4))
        with self.lock: self.spent['fal'] += state['spent']

    def finish_failed_pic(self, it, state, code, pair=None, cost=0):
        with self.lock: self.spent['fal'] += state['spent']   # a call fal never accepted was taken back off the ledger by run_one
        if pair is not None: self.fail_row(it, pair, cost=round(cost, 4))
        else: self.fail_code(it, code[0], fmt=code[1] if len(code) > 1 else None, cost=round(cost, 4))

    # ---- partsflow2: a picture of a character holding a prop, made or uploaded for the videos of one move ----
    def hero_bytes(self, who):
        """The standard start picture of a person: the newest on branch guidegen, else the one on main. None when there is none."""
        p = self.start_picture(who)
        return open(p, 'rb').read() if p else None

    def prop_settings(self, it):
        """The settings this picture is made with: the ones the row was saved with (the page resolved them: part, move, character, defaults), else the defaults of the file."""
        import defaults
        doc = defaults.load(os.path.join(self.repo, 'data', 'guide-defaults.json'))
        s = {k: v for k, v in (it.get('settings') or {}).items() if not k.startswith('_')} or {k: v for k, v in defaults.resolve('picture', it.get('who'), None, None, doc).items() if not k.startswith('_')}
        return s, defaults.bad_values(doc.get('allowed'), 'picture', s), defaults.picture_price(s, doc), doc

    def run_prop(self, it):
        import propfit, startpic
        who = it.get('who') or ''; pid = it.get('picture') or ''
        hero = self.hero_bytes(who)
        if not hero: return self.fail_row(it, NO_START)
        if it.get('upload'): return self.run_prop_upload(it, hero)
        prompt = (it.get('prompt') or '').strip()
        if not prompt: return self.fail_row(it, NO_PROP_PROMPT)
        s, bad, price, doc = self.prop_settings(it)
        if bad: return self.fail_row(it, BAD_SETTINGS)
        cap = min(float(it.get('cap') or PIC_CAP), PIC_CAP)
        if price > cap + 1e-9: return self.fail_code(it, 'X22')
        rid = re.sub(r'[^A-Za-z0-9_-]', '-', it['id'])
        pf = os.path.join(self.tmp, rid + '-prompt.txt'); open(pf, 'w', encoding='utf-8').write(prompt + '\n')
        hp = os.path.join(self.tmp, rid + '-hero.png'); open(hp, 'wb').write(hero)
        inp = {k: v for k, v in s.items() if k not in ('endpoint',)}
        job = {'rev': 1, 'kind': 'image', 'endpoint': s['endpoint'], 'est': price, 'prompt_file': pf, 'images': {'image_urls': [hp]}, 'input': inp}
        state = {'spent': 0.0, 'calls': [], 'pending': {}}
        what = 'prop-' + rid
        data, err, code = self.make_once(it, job, what, state, cap)
        if data is None:
            if code == 3: return self.finish_failed_pic(it, state, ('X22',), cost=state['spent'])
            if CREDIT.search(err):
                self.stop_claim = True
                return self.finish_failed_pic(it, state, ('X5',), cost=state['spent'])
            return self.finish_failed_pic(it, state, None, pair=NO_PIC, cost=state['spent'])
        store.set_state(it['id'], 'checking', actor='worker', cost=round(state['spent'], 4))
        req = {'endpoint': s['endpoint'], 'settings': s, 'prompt': prompt, 'est': price, 'request_id': (state['calls'][-1]['rid'] if state['calls'] else ''), 'charged': round(state['spent'], 4)}
        self.finish_prop(it, data, hero, req, own=False, spent=state['spent'])

    def run_prop_upload(self, it, hero):
        rel = it.get('upload') or ''
        data = read_guidegen(rel)
        if not data: return self.fail_row(it, ('Your picture was not found on the server.', 'Tap Upload my own again.'))
        store.set_state(it['id'], 'checking', actor='worker')
        try: png, note = prepare_upload(data)
        except Exception: return self.fail_row(it, BAD_PICTURE)
        self.finish_prop(it, png, hero, {'upload': rel, 'note': note}, own=True, spent=0.0)

    def finish_prop(self, it, png, hero, req, own, spent):
        """The free steps after a picture exists (made or uploaded): the whole picture set on the standard picture as one piece, the background made exactly magenta, the measured
        checks, kept on branch guidegen as startpics/<who>-<id>.png. Nothing is redrawn and nothing more is paid."""
        import propfit, startpic
        who = it.get('who') or ''; pid = it.get('picture') or ''
        try: fitted, rep = propfit.fit(png, hero)
        except Exception as x:
            with self.lock: self.spent['fal'] += spent
            return self.fail_row(it, ('The picture could not be set on the standard picture: %s.' % str(x)[:100], 'Make another or Upload my own.'), cost=round(spent, 4))
        m = startpic.measure(fitted)
        checks = [dict(id=c['id'], ok=c['ok'], say=c['say']) for c in m['checks']]
        with self.lock: self.spent['fal'] += spent
        if not m['ok']:
            bad = {c['id'] for c in m['checks'] if not c['ok']}
            if bad & {'magenta', 'figure'}: return self.fail_code(it, 'X13', cost=round(spent, 4))
            if bad & {'flat', 'inside'}: return self.fail_code(it, 'X14', cost=round(spent, 4))
            return self.fail_row(it, TOO_SMALL, cost=round(spent, 4))
        rel = 'startpics/%s-%s.png' % (who, pid)
        if not (keep_file(rel, fitted) or keep_file(rel, fitted)): return self.fail_code(it, 'X16', cost=round(spent, 4))
        res = {'path': rel, 'own': bool(own), 'checks': checks, 'fit': propfit.say_report(rep), 'fit_numbers': rep, 'main': False}
        store.set_state(it['id'], 'done', actor='worker', result=res, cost=round(spent, 4), request=req)

    # ---- a family video (guideflow4) ----
    def start_picture(self, who):
        """The path of the start picture to hand to fal: the newest one on branch guidegen (D10: usable the moment its row is done), else the one committed on main."""
        data = read_guidegen('startpics/%s-hero.png' % who) if who else None
        if data:
            p = os.path.join(self.tmp, 'start-%s.png' % who)
            part = '%s.%d.part' % (p, threading.get_ident()); open(part, 'wb').write(data); os.replace(part, p)   # four rows of one person read it at once: never a half-written file
            return p
        p = os.path.join(self.repo, 'art', 'clips', 'start', '%s-hero.png' % who)
        return p if who and os.path.exists(p) else None

    def run_video(self, it):
        import wangen
        rid = re.sub(r'[^A-Za-z0-9_-]', '-', it['id'])
        route = it.get('route') or 'wan'
        if route == 'own': return self.run_own_video(it)   # guidevup1: a video Tom made himself and uploaded
        if route not in ('wan', 'xai'): return self.fail_row(it, NOT_YET)
        if it.get('replay'):
            rel = it['replay']
            data = None
            for br in ('guidegen', 'wangen'):
                data = read_guidegen(rel, br)
                if data: break
            if not data: return self.fail_row(it, NO_REPLAY)
            p = os.path.join(self.tmp, rid + '-replay.mp4'); open(p, 'wb').write(data)
            store.set_state(it['id'], 'checking', actor='worker', cost=0)
            return self.finish_video(it, p, 0.0)
        if route == 'xai': return self.run_xai(it)
        if it.get('part'): return self.run_part_video(it)   # partsflow3: one part of a move, from its first and its last picture
        who = it.get('start') or it.get('who') or ''
        if it.get('startPic'):   # movebench13: a move's own start picture (Hero hands edited), made in the Art Library and baked to main
            frame = os.path.join(self.repo, it['startPic'])
            if not os.path.exists(frame): return self.fail_row(it, NO_OWN_START)
        else: frame = self.start_picture(who)
        if not frame: return self.fail_row(it, NO_START)
        base = self.get_jobs().get(VID_TEMPLATE)
        if not base: return self.fail_row(it, ('There is no video recipe for this line yet.', 'Send a note to Claude from this sheet.'))
        job = copy.deepcopy(base); job.update(rev=1, frame=frame); job.pop('pad', None)
        job['input'] = dict(job['input'], seed=take_seed(job['input'].get('seed'), it.get('take')))   # guideseed1: a new take is a new performance
        pf = os.path.join(self.tmp, rid + '-prompt.txt'); open(pf, 'w', encoding='utf-8').write((it.get('prompt') or '').strip() + '\n')
        if not (it.get('prompt') or '').strip(): return self.fail_row(it, ('This request has no prompt.', 'Send a note to Claude from this sheet.'))
        job['prompt_file'] = pf
        apply_frame(job, self.repo, it.get('anim'))   # wideframe1: a move that asks for room for a reaching arm gets a square 1080p frame
        apply_expand(job, self.repo, it.get('anim'))   # idlestart1: a move whose spec turns prompt expansion off
        cap = min(float(it.get('cap') or VID_CAP), VID_CAP)
        est = wangen.estimate(job)
        if est > cap + 1e-9: return self.fail_code(it, 'X22')   # X22
        return self.wan_attempts(it, job, cap, rid)

    def wan_attempts(self, it, job, cap, rid, request=None):
        """The paid call and its one automatic retry (nothing is charged for a call that made no video), then the checks and the save. Shared by a move's video and a part's video."""
        import wangen
        state = {'spent': 0.0, 'calls': [], 'pending': {}}
        what = 'vid-' + rid
        rep = {}
        for attempt in (1, 2):
            code, rep, out = self.run_fal(it, job, what, state, cap, attempt == 1)
            if rep.get('file'): break
            err = rep.get('error') or ''
            if code == 3: return self.finish_failed_vid(it, state, 'X22')
            if CREDIT.search(err):   # X5
                self.stop_claim = True
                return self.finish_failed_vid(it, state, 'X5')
            if re.search(r'\b429\b', err) and not (it.get('fal') or state['pending']):   # X7: too busy, nothing accepted: back in line, no try counted, wait a little
                try:
                    store.set_state(it['id'], 'queued', actor='worker')
                    self.pause_until = time.time() + backoff(); say('%s: fal is busy, back in line' % it['id'])
                    return
                except (store.Refused, store.StoreError) as x: say('could not put %s back in line: %s' % (it['id'], x))
            if attempt == 2: return self.finish_failed_vid(it, state, 'X6')   # X6: one automatic retry, then the words
            say('%s: no video (%s), one more try' % (it['id'], err[:120]))
        spent = float(state['spent'])
        store.set_state(it['id'], 'checking', actor='worker', cost=round(spent, 4))
        with self.lock: self.spent['fal'] += spent
        if request is not None: request = dict(request, request_id=(state['calls'][-1]['rid'] if state['calls'] else ''), charged=round(spent, 4))
        self.finish_video(it, os.path.join(out, rep['file']), spent, request=request)

    # ---- a part of a move (partsflow3): the same call as a move's video, with a first and a last picture and the settings of the defaults file ----
    def part_picture(self, who, pid):
        """The file of a picture of a character: the standard one (hero) is the newest start picture, any other is art/clips/start/<who>-<id>.png on main (Use this one put it there)."""
        if pid == 'hero': return self.start_picture(who)
        p = os.path.join(self.repo, 'art', 'clips', 'start', '%s-%s.png' % (who, pid))
        return p if os.path.exists(p) else None

    def video_settings(self, it):
        """The settings this video is made with: the ones the row was saved with (the page resolved them: part, move, character, defaults), else the file's defaults."""
        import defaults
        doc = defaults.load(os.path.join(self.repo, 'data', 'guide-defaults.json'))
        s = {k: v for k, v in (it.get('settings') or {}).items() if not k.startswith('_')} or {k: v for k, v in defaults.resolve('video', it.get('who'), None, None, doc).items() if not k.startswith('_')}
        return s, defaults.bad_values(doc.get('allowed'), 'video', s), doc

    def run_part_video(self, it):
        import wangen, defaults, partcheck, random
        who = it.get('who') or ''
        first, last = self.part_picture(who, it.get('first') or ''), self.part_picture(who, it.get('last') or '')
        if not first or not last: return self.fail_row(it, NO_PART_PIC)
        prompt = (it.get('prompt') or '').strip()
        if not prompt: return self.fail_row(it, NO_PART_PROMPT)
        S, bad, doc = self.video_settings(it)
        if bad: return self.fail_row(it, BAD_VSETTINGS)
        price = defaults.video_price(S, doc)
        cap = min(float(it.get('cap') or PART_CAP), PART_CAP)
        if price > cap + 1e-9: return self.fail_code(it, 'X22')
        rid = re.sub(r'[^A-Za-z0-9_-]', '-', it['id'])
        seed = int(it['seed']) if str(it.get('seed') or '').isdigit() and 0 <= int(it['seed']) <= 2147483647 else random.SystemRandom().randint(0, 2147483647)   # a new performance per take; recorded on the take
        pf = os.path.join(self.tmp, rid + '-prompt.txt'); open(pf, 'w', encoding='utf-8').write(prompt + '\n')
        W, H, wide = partcheck.frame_size(S['aspect_ratio'], S['resolution'])
        inp = {k: S[k] for k in ('resolution', 'aspect_ratio', 'duration', 'audio', 'enable_thinking', 'enable_prompt_expansion', 'enable_safety_checker')}; inp['seed'] = seed
        job = {'rev': 1, 'kind': 'video', 'endpoint': S['endpoint'], 'est_per_s': doc['prices']['video_per_second'][S['endpoint']], 'prompt_file': pf, 'frame': first, 'last_frame': last,
               'fit': '%dx%d' % (W, H), 'frame_fields': ['start_image_url', 'end_image_url'], 'input': inp}
        if wide: job['frame_mode'] = 'wide'
        req = {'endpoint': S['endpoint'], 'settings': S, 'seed': seed, 'prompt': prompt, 'first': it.get('first'), 'last': it.get('last'), 'est': price}
        return self.wan_attempts(it, job, cap, rid, request=req)

    # ---- a video Tom made himself (guidevup1): measured checks only, nothing is paid ----
    def run_own_video(self, it):
        """The uploaded file (branch guidegen, uploads/vid-...) is made playable the way a Wan take is (H.264, at most 30 pictures a second and 1280 tall,
        flipped when Tom ticked Flip it, a see-through background filled with flat magenta), its first, middle and last pictures are measured like an
        uploaded start picture, and then it runs the very same take checks as a generated video (finish_video: marks, the clip gate's measured checks,
        the preview). The take is free and says it was uploaded (route own)."""
        rel = it.get('replay') or ''
        if not re.match(r'^uploads/vid-[A-Za-z0-9_-]+\.(mp4|mov|webm|m4v)$', rel): return self.fail_row(it, BAD_VIDEO)
        data = read_guidegen(rel)
        if not data: return self.fail_row(it, ('Your video was not found on the server.', 'Tap Upload my own video again.'))
        store.set_state(it['id'], 'checking', actor='worker', cost=0)
        rid = re.sub(r'[^A-Za-z0-9_-]', '-', it['id'])
        src = os.path.join(self.tmp, rid + '-upload' + os.path.splitext(rel)[1]); open(src, 'wb').write(data)
        out = os.path.join(self.tmp, rid + '-own.mp4')
        pair = prepare_video(src, out, flip=bool(it.get('flip')))
        if pair: return self.fail_row(it, pair)
        pair = measure_video(out)
        if pair: return self.fail_row(it, pair)
        self.finish_video(it, out, 0.0, route='own')

    # ---- a monster video (guideflow8, D17): the same row, states and checks as a family video; only the call that makes the video differs ----
    def run_xai(self, it):
        """One monster video on xAI from the recipe on the row (`clip`: model, res, dur, start picture, figRows), through clipgen's own Xai client. xAI only says pending, so the
        request number is written on the row (`svc`) the moment xAI accepts it, before anything waits; a dead run is picked up from it with no second paid submit. One automatic retry,
        then X6. The most a try may cost is 0.15."""
        import clipgen
        c = it.get('clip') or {}
        if not (c.get('model') and c.get('res') and c.get('dur') and c.get('start')): return self.fail_row(it, NO_XAI_RECIPE)
        prompt = (it.get('prompt') or '').strip()
        if not prompt: return self.fail_row(it, ('This request has no prompt.', 'Send a note to Claude from this sheet.'))
        e = {'id': it['id'], 'clip': {k: c.get(k) for k in ('id', 'owner', 'kind', 'start', 'model', 'res', 'dur')}, 'prompt': prompt}
        est = clipgen.cost(e); cap = min(float(it.get('cap') or XAI_CAP), XAI_CAP)
        if est > cap + 1e-9: return self.fail_code(it, 'X22')
        sp = os.path.join(self.repo, c['start'])
        if not os.path.exists(sp): return self.fail_row(it, NO_START)
        png = open(sp, 'rb').read()
        xai = self.get_xai()
        rid = ((it.get('svc') or {}).get('request_id')) or None   # a request xAI already accepted (a dead run): wait for it, never send again
        spent = 0.0; data = None
        for attempt in (1, 2):
            try:
                if not rid:
                    rid = xai.send(e, prompt, png); spent += est
                    store.set_fields(it['id'], actor='worker', svc={'name': 'xai', 'request_id': rid}, cost=round(spent, 4))
                data = xai.download(xai.wait(rid, None))
                break
            except clipgen.Stop as x:   # the key was refused or the balance is gone: nothing more is claimed this run
                self.stop_claim = True
                with self.lock: self.spent['xaivid'] += spent
                say('%s: xAI refused: %s' % (it['id'], str(x)[:160]))
                return self.fail_row(it, XAI_STOP, cost=round(spent, 4))
            except clipgen.Gone:   # xAI could not make this one: the number is dead, the retry sends again
                say('%s: xAI could not make it (attempt %d)' % (it['id'], attempt))
                rid = None
                try: store.set_fields(it['id'], actor='worker', svc=None)
                except (store.Refused, store.StoreError) as x: say('could not clear the request number on %s: %s' % (it['id'], x))
                spent = 0.0 if attempt == 1 else spent
                if attempt == 2: return self.finish_failed_xai(it, spent, 'X6')
            except Exception as x:
                err = str(x)
                if CREDIT.search(err):
                    self.stop_claim = True; return self.finish_failed_xai(it, spent, None, pair=XAI_STOP)
                say('%s: xAI call failed (%s), attempt %d' % (it['id'], err[:120], attempt))
                if attempt == 2: return self.finish_failed_xai(it, spent, 'X6')   # a request number, if xAI gave one, stays on the row: Try again picks it up for nothing
        if data is None: return self.finish_failed_xai(it, spent, 'X6')
        rd = re.sub(r'[^A-Za-z0-9_-]', '-', it['id']); path = os.path.join(self.tmp, rd + '-xai.mp4'); open(path, 'wb').write(data)
        store.set_state(it['id'], 'checking', actor='worker', cost=round(spent, 4))
        with self.lock: self.spent['xaivid'] += spent
        self.finish_video(it, path, spent, route='xai')

    def finish_failed_xai(self, it, spent, code, pair=None):
        with self.lock: self.spent['xaivid'] += spent
        if pair is not None: self.fail_row(it, pair, cost=round(spent, 4))
        else: self.fail_code(it, code, cost=round(spent, 4))

    def finish_failed_vid(self, it, state, code):
        with self.lock: self.spent['fal'] += state['spent']
        self.fail_code(it, code, cost=round(state['spent'], 4))

    def part_checks(self, it, take, sd, video):
        """partsflow3: the free checks of a part's take (tools/guidegen/partcheck.py, plan section 6) on the pictures the part named, the next part's first picture and the move's phone memory.
        Returns (checks, join). Never raises: a check that cannot run says so on the take."""
        import partcheck
        try:
            who = it.get('who') or ''
            fp, lp = self.part_picture(who, it.get('first') or ''), self.part_picture(who, it.get('last') or '')
            if not fp or not lp: return [{'id': 'first', 'ok': None, 'say': 'A picture of this part is not in the game, so the position checks did not run.'}], None
            nxt = it.get('next') or {}
            np_ = self.part_picture(who, nxt.get('first') or '') if nxt.get('first') else None
            m = partcheck.probe(video) or {}
            asp, res = partcheck.aspect_res_of(m.get('w') or 720, m.get('h') or 1280)
            mem = None
            if take.get('img') and os.path.exists(os.path.join(sd, take['img'])):
                mem = partcheck.move_memory_mb(self.repo, it['anim'], it['part'], partcheck.atlas_mb(os.path.join(sd, take['img'])))
            try: limit = float((json.load(open(os.path.join(self.repo, 'data', 'guide-defaults.json'), encoding='utf-8')).get('limits') or {}).get('move_memory_mb') or partcheck.MEM_LIMIT_MB)
            except (OSError, ValueError): limit = partcheck.MEM_LIMIT_MB
            out = partcheck.run(video, open(fp, 'rb').read(), open(lp, 'rb').read(), asp, res, next_first_png=(open(np_, 'rb').read() if np_ else None), same_next=bool(nxt.get('same')),
                                hidden=bool(nxt.get('hidden')), speed=float(it.get('speed') or 1), memory=mem, limit_mb=limit, last_part=bool(it.get('lastPart')))
            return out['checks'], out['join']
        except Exception as x:
            return [{'id': 'first', 'ok': None, 'say': 'The checks of this part could not run (%s: %s). Look at the take yourself.' % (type(x).__name__, str(x)[:120])}], None

    def finish_video(self, it, path, spent, route=None, request=None):
        """The checks and the save for ONE video, right away: make_take (marks, clip gate with its 7 minute limit, preview), then the take and the mp4 are kept on guidegen and
        confirmed there. X9 when it hardly moves, X16 when the save fails twice, X10 (the gate holds it) is still done."""
        import make_take
        rid = re.sub(r'[^A-Za-z0-9_-]', '-', it['id'])
        rd = os.path.join(self.tmp, 'res-' + rid); sd = os.path.join(self.tmp, 'take-' + rid); os.makedirs(rd, exist_ok=True); os.makedirs(sd, exist_ok=True)
        key = store.akey(it)   # partsflow3: a part's takes are kept under `<animation id>#<part id>`
        row = {'anim': key, 'take': int(it.get('take') or 0), 'video': os.path.abspath(path), 'prompt': it.get('prompt') or '', 'promptRev': it.get('promptRev', 0), 'route': route or it.get('route') or 'wan',
               'cost': round(spent, 4), 'at': it.get('at'), 'note': it.get('note') or '', 'free': bool(it.get('replay') or it.get('part'))}   # a part's take never makes the xAI look check: its checks are free   # a replay (a stored video) is a free test: the clip gate's measured checks run, its xAI look check does not
        rf = os.path.join(rd, 'guide-results.json'); json.dump({'results': [row]}, open(rf, 'w'))
        args = ['--results', rf, '--state', sd, '--quiet'] + (['--no-gate'] if self.no_gate else [])
        make_take.main(args)
        tk = os.path.join(sd, 'takes.json')
        take = None
        if os.path.exists(tk):
            doc = json.load(open(tk, encoding='utf-8')); A = (doc.get('anims') or {}).get(key) or {}
            take = next((t for t in A.get('takes', []) if t['n'] == row['take']), None)
        if not take: return self.fail_row(it, ('The video came back but checking it did not finish.', 'Tap Try again.'), cost=round(spent, 4))
        if it.get('part'):   # partsflow3: the free checks and the record of the request go on the take before it is kept
            take['part'] = it['part']; take['first'] = it.get('first'); take['last'] = it.get('last')
            if take.get('video') and take['status'] in ('new', 'still'):
                take['checks'], take['join'] = self.part_checks(it, take, sd, os.path.join(sd, take['video']))
            if request: take['request'] = request
            open(tk, 'w', encoding='utf-8').write(json.dumps(doc, indent=1, ensure_ascii=False) + '\n')
        files = [take.get(k) for k in ('video', 'js', 'img') if take.get(k)]
        ok = False
        for _ in range(2):
            try: rc = self.keep_dir(sd, 'guidegen: %s take [skip ci]' % it['id'])
            except Exception as x: say('keep failed: %s' % str(x)[:200].replace(os.environ.get('GH_TOKEN', '\0'), '***')); rc = 1
            if rc == 0 and all(self.on_branch(f, os.path.join(sd, f)) for f in files): ok = True; break
        if not ok: return self.fail_code(it, 'X16', cost=round(spent, 4))
        if take['status'] == 'still': return self.fail_code(it, 'X9', cost=round(spent, 4))   # X9: the video is kept, the row says it hardly moves
        if take['status'] != 'new': return self.fail_row(it, ((take.get('why') or 'The video could not be checked.')[:160], 'Tap Try again.'), cost=round(spent, 4))
        res = {k: take.get(k) for k in ('js', 'img', 'frames', 'kb', 'words', 'gate', 'checks', 'join') if take.get(k) is not None}; res['n'] = take['n']
        store.set_state(it['id'], 'done', actor='worker', result=res, cost=round(spent, 4), **({'request': request} if request else {}))   # a part's row keeps the request too (the seed for Make it again)

    def keep_dir(self, d, msg):
        import keep
        url = os.environ.get('GUIDE_KEEP_URL', '')
        return keep.main([d, '--msg', msg] + (['--url', url] if url else []))

    def on_branch(self, rel, local):
        try: got = read_guidegen(rel)
        except store.StoreError: return False
        return got is not None and got == open(local, 'rb').read()

    # ---- the loop ----
    def lane_rows(self, doc, state):
        return [i for i in doc['items'].values() if i['lane'] == self.lane and i['state'] == state]

    def run(self):
        res = store.reap(self.alive)
        if res['requeued'] or res['failed']: say('reaper: back in line %s, failed %s' % (res['requeued'], res['failed']))
        last_reap = time.time(); futs = []; idle_since = None
        with ThreadPoolExecutor(max_workers=max(1, self.pool)) as ex:
            while True:
                futs = [f for f in futs if not f.done()]
                doc, _ = store.load()
                queued = self.lane_rows(doc, 'queued')
                free = self.pool - len(futs)
                if queued and free > 0 and not self.stop_claim and time.time() >= self.pause_until:
                    got = store.claim(self.lane, self.run_id, free)
                    for it in got: futs.append(ex.submit(self.handle, it)); say('claimed %s' % it['id'])
                    queued = [q for q in queued if q['id'] not in {g['id'] for g in got}]
                if time.time() - last_reap > 600:
                    store.reap(self.alive); last_reap = time.time()
                waiting = bool(queued) and not self.stop_claim   # (a row waiting out the X7 pause keeps the worker here)
                if futs or waiting: idle_since = None
                else:
                    if idle_since is None: idle_since = time.time()
                    if self.once or self.stop_claim or time.time() - idle_since >= self.linger: break
                time.sleep(min(poll(), 0.05) if self.once else poll())
        try:
            moved = store.archive()
            if moved: say('archived %d finished row(s)' % len(moved))
        except store.StoreError as x: say('archive skipped: %s' % x)
        self.log_cost()
        return 0

    def log_cost(self):
        rows = []
        if self._judge is not None: self.spent['xai'] = float(getattr(self._judge, 'spent', 0) or 0)   # one judge shared by the rows: its own total is the run's, counted once
        if self.spent['fal'] > 0: rows.append({'service': 'fal', 'amount': round(self.spent['fal'], 4), 'what': 'guide-work: ' + ('family videos' if self.lane == 'vid' else 'start pictures'), 'source': 'guide-work run'})
        if self.spent['xaivid'] > 0: rows.append({'service': 'xai', 'amount': round(self.spent['xaivid'], 4), 'what': 'guide-work: monster videos', 'source': 'guide-work run'})
        if self.spent['xai'] > 0: rows.append({'service': 'xai', 'amount': round(self.spent['xai'], 4), 'what': 'guide-work: start picture facing check', 'source': 'guide-work run'})
        if not rows: return
        try:
            import costlog; costlog.log_from_env(rows)
        except Exception as x: say('warning: could not log the spend: %s' % str(x)[:200])


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--lane', choices=['pic', 'vid'], required=True); ap.add_argument('--pool', type=int, default=4); ap.add_argument('--linger', type=float, default=120)
    ap.add_argument('--once', action='store_true'); ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args(argv)
    return Worker(a.lane, a.pool, a.linger, a.once, a.dry_run).run()


if __name__ == '__main__':
    sys.exit(main())
