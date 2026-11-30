#!/usr/bin/env python3
"""kidsize1: every video-only family member (B3_VIDEO_ONLY in data/b3-clips.js) is drawn in the new battle at real height next to Tom.
On screen height = the standing figure of the idle video (median trimmed frame height / k, in rows) x the battle scale, and the battle scale of
these members is BATTLE_SIZE in data/battle-size.js (their sprite's own scale is 1). Real heights: data/heights.json. Tolerance 3%."""
import json, os, re, statistics, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
rd = lambda f: open(os.path.join(R, f), encoding='utf-8').read()
size = {k: float(v) for k, v in re.findall(r'(\w+):(\d*\.?\d+)', re.search(r'const BATTLE_SIZE=\{([^}]*)\}', rd('data/battle-size.js')).group(1))}
inch = json.loads(rd('data/heights.json'))['inches']
who = re.findall(r"'(\w+)'", re.search(r'const B3_VIDEO_ONLY=\[([^\]]*)\]', rd('data/b3-clips.js')).group(1))
def rows(i):
    d = json.loads(re.search(r'bclipDefine\("[^"]+",(\{.*\})\);', rd('data/clips/%s-idle.js' % i), re.S).group(1))
    return statistics.median(r[3] for r in d['rects']) / d['k']
ppi = rows('tom') * size['tom'] / inch['tom']
bad = 0
for i in who:
    px, want = rows(i) * size[i], inch[i] * ppi
    ok = abs(px / want - 1) <= .03
    bad += not ok
    print('%-7s %5.1f px, real height wants %5.1f px  %s' % (i, px, want, 'ok' if ok else 'FAIL'))
print('battle heights', 'ok' if not bad else 'FAIL'); sys.exit(1 if bad else 0)
