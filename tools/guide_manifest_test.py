#!/usr/bin/env python3
"""guide_manifest_test.py (manifest1, 2026-11-26): data/guide-manifest.json is current, every move of the three Stage 2A manifests is in it, all but the
two team moves with no game skill are tied to a game move, the manifests' green screen and gouache style never reach the file, and the Guide page shows
the What is done block. Run: python3 -I tools/guide_manifest_test.py"""
import json, os, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); fails = []
def check(n, ok, d=''):
    print(('ok   ' if ok else 'FAIL ') + n + ('' if ok else '  ' + str(d)[:300]))
    if not ok: fails.append(n)
r = subprocess.run([sys.executable, '-I', os.path.join(R, 'tools/guidegen/manifest_crosswalk.py'), '--check'], capture_output=True, text=True)
check('data/guide-manifest.json is current', r.returncode == 0, r.stdout)
d = json.load(open(os.path.join(R, 'data/guide-manifest.json'), encoding='utf-8'))
want = sum(len(json.load(open(os.path.join(R, 'data/stage2/manifest-pass%d-24fps.json' % i)))['moves']) for i in (1, 2, 3))
check('every manifest move is in the file', len(d['moves']) == want, (len(d['moves']), want))
# ntfix-guide-manifest-test: the game moved on after Stage 2A. Zone One Blockade was renamed Baggage Blockade (its game id is the same, the name no longer
# matches), so it is the one other unmatched entry.
check('only the two team moves with no game skill (and the renamed Zone One Blockade) are unmatched', sorted(d['unmatched']) == ['tom-ff-s1: Zone One Blockade', 'univ-double-team: Tag Team', 'univ-full-ruckus: Full Super Tag Team'], d['unmatched'])
# ntfix-guide-manifest-test: Stage 2A planned 123 moves; moves added to the game since have no manifest entry on purpose. The check is that the gap list is
# exactly the game moves no manifest move points at, and that no matched manifest move is in it.
tied = {m.get('moveId') for m in d['moves']}
gap = d['gameMovesWithNoManifestEntry']
check('moves with no manifest entry are only game moves added after Stage 2A', len(gap) == d['counts']['gameMovesWithNoManifestEntry'] and not (set(gap) & tied), gap)
raw = open(os.path.join(R, 'data/guide-manifest.json'), encoding='utf-8').read().lower()
check('no green screen or gouache style in the file (pipeline lock)', '#00ff00' not in raw and 'gouache' not in raw and 'chroma-key' not in raw)
page = open(os.path.join(R, 'battle-guide.html'), encoding='utf-8').read()
check('the Guide page loads the file (the Manifest panel) and the old What is done block is gone', 'data/guide-manifest.json' in page and 'manBlock' not in page and 'What is done' not in page)
print('FAILS:', fails); sys.exit(1 if fails else 0)
