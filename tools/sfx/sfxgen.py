#!/usr/bin/env python3
"""sfxclips1 (2026-12-02): makes the ElevenLabs sound effects of data/sfx-clips.js (sfx/<id>.mp3) with the repo secret ELEVENLABS_API_KEY.

  python3 -I tools/sfx/sfxgen.py [--dry-run] [--ids a,b] [--force] [--cap-secs 60] [--repo DIR] [--no-push]

What is made: every id of data/sfx-clips.js whose file is missing or whose rev (`v`) is above the rev in sfx/manifest.json ({"sounds": {id: {rev, secs, bytes, made}}}).
`--ids` limits it, `--force` makes the listed (or all) ids again. Each sound is one POST /v1/sound-generation (model eleven_text_to_sound_v2, the registry's text,
duration_seconds and prompt_influence, mp3_44100_128). Cost: ElevenLabs lists 20 to 40 credits per second when the length is set; this script plans with 40.
After the files are written it adds a docs/CHANGES.md entry, runs bump_tags.py for the build `sfx-<run>`, commits and pushes to main (against a main that moved, it starts again
on the newest main, up to 4 times). A dry run (the default for the workflow when started by hand) sends nothing and changes nothing.
Env: ELEVENLABS_API_KEY (never printed), ELEVENLABS_BASE (test stand-in), COSTS_LOG_REPO (costs2), GITHUB_RUN_NUMBER.
Test: python3 tools/sfx_test.py"""
import os, sys, re, json, time, argparse, subprocess, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
BASE = os.environ.get('ELEVENLABS_BASE', 'https://api.elevenlabs.io').rstrip('/')
MODEL = 'eleven_text_to_sound_v2'
CREDITS_PER_SEC = 40
BOT = ['-c', 'user.name=github-actions[bot]', '-c', 'user.email=41898282+github-actions[bot]@users.noreply.github.com']


def say(*a):
    print(time.strftime('%H:%M:%S'), 'sfxgen:', *a, flush=True)


def load_registry(root):
    s = open(os.path.join(root, 'data', 'sfx-clips.js'), encoding='utf-8').read()
    i = s.index('const SFX_CLIPS=') + len('const SFX_CLIPS=')
    reg = json.loads(re.sub(r';\s*$', '', s[i:].strip()))
    for k, e in reg.items():
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', k): raise ValueError('bad sound id %r (letters, digits and _ only)' % k)
        if not str(e.get('text', '')).strip(): raise ValueError('%s: the text is empty' % k)
        if not 0.5 <= float(e.get('secs', 0)) <= 22: raise ValueError('%s: secs must be 0.5 to 22' % k)
        if not 0 <= float(e.get('influence', -1)) <= 1: raise ValueError('%s: influence must be 0 to 1' % k)
        if int(e.get('v', 0)) < 1: raise ValueError('%s: v must be 1 or more' % k)
    return reg


def load_manifest(root):
    p = os.path.join(root, 'sfx', 'manifest.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'sounds': {}}


def todo(root, reg, man, ids=None, force=False):
    out = []
    for k, e in reg.items():
        if ids and k not in ids: continue
        have = man['sounds'].get(k)
        if force or not have or int(have.get('rev', 0)) < int(e['v']) or not os.path.exists(os.path.join(root, 'sfx', k + '.mp3')): out.append(k)
    return out


def generate(key, e):
    import requests
    body = {'text': e['text'], 'duration_seconds': float(e['secs']), 'prompt_influence': float(e['influence']), 'model_id': MODEL}
    last = ''
    for attempt in range(4):
        r = requests.post(BASE + '/v1/sound-generation?output_format=mp3_44100_128', timeout=300,
                          headers={'xi-api-key': key, 'Content-Type': 'application/json', 'Accept': 'audio/mpeg'}, data=json.dumps(body))
        if r.status_code == 200 and r.content: return r.content
        last = 'HTTP %d %s' % (r.status_code, r.text[:160].replace(key, '***'))
        if r.status_code in (429, 409, 500, 502, 503): time.sleep(3 + attempt * 4); continue
        break
    raise RuntimeError(last)


def git(root, *a, check=True):
    p = subprocess.run(['git', '-C', root] + list(a), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if check and p.returncode: raise RuntimeError('git %s: %s' % (a[0], p.stdout[-300:]))
    return p


def changes_entry(build, made, credits):
    d = datetime.date.today().isoformat()
    return ('## %s (%s): ElevenLabs sound effects made: %s\n\n'
            'The sfx job made %d sound effect file%s (%s) with the ElevenLabs sound-generation API, about %d credits. They play in battle (`sfx` steps, `b3Sfx`) and as cues of '
            'spoken lines (data/voice-cues.js); until a file loads the synthesized sound of the same name plays. Facts: docs/SFX_CLIPS.md.\n\n') % (build, d, ', '.join(made), len(made), '' if len(made) == 1 else 's', ', '.join(made), credits)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--ids', default='')
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--cap-secs', type=float, default=60)
    ap.add_argument('--repo', default=ROOT)
    ap.add_argument('--no-push', action='store_true', help='test only: commit but do not push')
    a = ap.parse_args()
    root = a.repo
    reg = load_registry(root)
    man = load_manifest(root)
    ids = [x for x in a.ids.split(',') if x] or None
    if ids:
        bad = [x for x in ids if x not in reg]
        if bad: say('no such sound in data/sfx-clips.js:', ', '.join(bad)); return 2
    want = todo(root, reg, man, ids, a.force)
    secs = sum(float(reg[k]['secs']) for k in want)
    say('%d sound%s to make, %.1f seconds, about %d credits (cap %.0f seconds)' % (len(want), '' if len(want) == 1 else 's', secs, round(secs * CREDITS_PER_SEC), a.cap_secs))
    for k in want: say('  would make' if a.dry_run else '  will make', k, '(%.1f s, rev %s): %s' % (reg[k]['secs'], reg[k]['v'], reg[k]['text'][:70]))
    if a.dry_run: say('dry run: nothing was sent, nothing was changed'); return 0
    if not want: say('nothing to make'); return 0
    if secs > a.cap_secs: say('over the cap of %.0f seconds: nothing was sent' % a.cap_secs); return 2
    key = os.environ.get('ELEVENLABS_API_KEY', '').strip()
    if not key: say('Repo secret ELEVENLABS_API_KEY is empty or missing.'); return 2
    os.makedirs(os.path.join(root, 'sfx'), exist_ok=True)
    made, failed = [], []
    for k in want:
        try:
            b = generate(key, reg[k])
        except Exception as ex:
            say('FAILED', k, str(ex)[:200]); failed.append(k); continue
        open(os.path.join(root, 'sfx', k + '.mp3'), 'wb').write(b)
        man['sounds'][k] = {'rev': int(reg[k]['v']), 'secs': reg[k]['secs'], 'bytes': len(b), 'made': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
        made.append(k); say('made', k, '%d bytes' % len(b))
    if not made: say('nothing was made'); return 1
    json.dump(man, open(os.path.join(root, 'sfx', 'manifest.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(os.path.join(root, 'sfx', 'manifest.json'), 'a').write('\n')
    credits = round(sum(float(reg[k]['secs']) for k in made) * CREDITS_PER_SEC)
    try:
        sys.path.insert(0, os.path.join(root, 'tools')); import costlog
        costlog.log_from_env([{'service': 'elevenlabs', 'amount': credits, 'unit': 'credits', 'what': 'sound effects: ' + ', '.join(made), 'source': 'sfx-gen'}])
    except Exception as ex:
        say('cost log skipped:', str(ex)[:120])
    build = 'sfx-%s' % (os.environ.get('GITHUB_RUN_NUMBER') or int(time.time()))
    chp = os.path.join(root, 'docs', 'CHANGES.md')
    open(chp, 'w', encoding='utf-8').write(changes_entry(build, made, credits) + open(chp, encoding='utf-8').read())
    subprocess.run([sys.executable, os.path.join(root, 'tools', 'art-library', 'bump_tags.py'), build], cwd=root, check=False)
    git(root, 'add', '-A')
    git(root, *BOT, 'commit', '-q', '-m', 'sfx: %d sound effect%s made (%s)' % (len(made), '' if len(made) == 1 else 's', build))
    if a.no_push: say('committed (no push)'); return 0 if not failed else 1
    for attempt in range(4):
        if git(root, 'push', 'origin', 'HEAD:main', check=False).returncode == 0: say('pushed', build); return 0 if not failed else 1
        say('push refused; rebasing on the newest main'); git(root, 'fetch', '-q', '--depth', '50', 'origin', 'main', check=False)
        if git(root, *BOT, 'rebase', 'origin/main', check=False).returncode: git(root, 'rebase', '--abort', check=False); break
        time.sleep(3 + attempt * 3)
    say('could not push'); return 1


if __name__ == '__main__':
    sys.exit(main())
