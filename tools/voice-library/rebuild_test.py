#!/usr/bin/env python3
"""Tests for tools/voice-library/rebuild.py (voiceauto1) and the voice-index Action. No game run, no network."""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rebuild
ROOT = rebuild.ROOT
fails = []
def ok(cond, name):
    print(('PASS ' if cond else 'FAIL ') + name)
    if not cond: fails.append(name)

base = {'made': '2026-11-19', 'items': [{'t': 'd', 'v': 'tom', 'x': 'Hi.', 's': '[calm] Hi.', 'c': [1], 'w': 'opening'}]}
same_new_date = {'made': '2026-11-20', 'items': [dict(base['items'][0])]}
a, r = rebuild.compare(base, same_new_date)
ok(not a and not r, 'a new date stamp alone is not a change')

added = {'made': '2026-11-20', 'items': base['items'] + [{'t': 'd', 'v': 'sal', 'x': 'Head outside.', 'c': [1], 'w': 'opening'}]}
a, r = rebuild.compare(base, added)
ok(a == ['sal: Head outside.'] and not r, 'a new scene line shows as added')

a, r = rebuild.compare(added, base)
ok(r == ['sal: Head outside.'] and not a, 'a line taken out of the game shows as removed')

script = {'made': '2026-11-20', 'items': [dict(base['items'][0], s='[warm] Hi.')]}
a, r = rebuild.compare(base, script)
ok(a and r, 'a changed script counts as a change')

a, r = rebuild.compare(None, base)
ok(a == ['tom: Hi.'], 'no committed index yet: every line is new')

wf = open(os.path.join(ROOT, '.github', 'workflows', 'voice-index.yml'), encoding='utf8').read()
ok('branches: [main]' in wf, 'the Action runs on pushes to main')
for p in ["'data/**'", "'engine/**'", "'!data/voice-index.json'", "'!data/board.json'", "'!data/build-history.js'"]:
    ok(p in wf, 'the Action path filter has ' + p)
ok('tools/voice-library/rebuild.py' in wf, 'the Action runs rebuild.py')
ok(re.search(r'git add data/voice-index\.json tools/voice-library/harvest\.json tools/voice-library/battle-scripts\.json', wf) is not None,
   'the Action commits only the three list files')
ok('concurrency' in wf and 'workflow_dispatch' in wf, 'the Action has a concurrency group and a manual start')
for f in rebuild.OUTS:
    ok(f in open(os.path.join(HERE, 'rebuild.py'), encoding='utf8').read(), 'rebuild.py restores ' + f + ' when nothing changed')

# ---- perftriggers1 (3): pushes that touch only the Art Library's record files do not start the Action. GitHub's rule: a push starts the run when at least one changed file
# matches a pattern and the last pattern that matches it is not a "!" one.
import fnmatch
PATHS = re.findall(r"^      - '([^']+)'", wf.split('paths:')[1].split('workflow_dispatch')[0], re.M)
def _rx(g): return re.compile('^' + re.escape(g).replace(r'\*\*', '\0').replace(r'\*', '[^/]*').replace('\0', '.*') + '$')
def starts(files):
    def hit(f):
        r = False
        for g in PATHS:
            neg = g.startswith('!'); 
            if _rx(g[1:] if neg else g).match(f): r = not neg
        return r
    return any(hit(f) for f in files)
RECORDS = ['data/art-prompts.json', 'data/art-requests.json', 'data/clip-requests.json', 'data/art-ingame.json', 'data/costs.json']
ok(not starts(['data/art-prompts.json']), 'an Art Library approval record (data/art-prompts.json) does not start the Action')
ok(all(not starts([f]) for f in RECORDS), 'none of the Art Library record files starts the Action')
ok(not starts(RECORDS), 'all the record files together do not start it')
ok(not starts(['data/board.json', 'data/build-history.js', 'data/voice-index.json']), 'the files that were already excluded still do not start it')
ok(starts(['data/lines.js']) and starts(['data/voice/tom.js']) and starts(['data/scenes-ch3.js']), 'a change to the game words or a baked clip starts the Action')
ok(starts(['engine/feel.js']) and starts(['index.html']) and starts(['tools/voice-library/make-index.js']) and starts(['tools/clip-audit/harvest.js']), 'engine, index.html and the voice tools still start it')
ok(starts(RECORDS + ['data/lines.js']), 'a push with a record file and a real input starts it')
ok(not starts(['art/raw/props/x-v1.png']), 'the picture file of an approval does not start it')
# no script of the rebuild names a record file (a future read of one must also remove it from the filter)
chain = ['rebuild.py', 'battle-scripts.py', 'harvest.py', 'make-index.js', os.path.join('..', 'battle-baker', 'build.py'), os.path.join('..', 'battle-baker', 'dump.js'), os.path.join('..', 'clip-audit', 'harvest.js')]
named = [(c, r) for c in chain for r in RECORDS if os.path.exists(os.path.join(HERE, c)) and os.path.basename(r) in open(os.path.join(HERE, c), encoding='utf8', errors='replace').read()]
ok(not named, 'no script of the rebuild names an Art Library record file ' + str(named))

print('FAILS', fails)
sys.exit(1 if fails else 0)
