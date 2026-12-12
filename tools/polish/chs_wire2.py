#!/usr/bin/env python3
"""tools/polish/chs_wire2.py (rosekf1k, card c-rosekf1, 2026-12-11): free polish pass 3 on Chocolate Sharesies, edits data/moves/move-giddyup-tata-launch.json in place (run once, then
`python3 -I tools/movebench/bundle.py`). Round 3 bugs: the splat sat on Rose (anchor `bar` moved toward the monster's body, scale back to 1.0 from the 1.3 of rosekf1i) and the
storybook POWER UP! overlapped the +20% ATK pill (the callout lifted by `dy`). Nothing else changes (Ms. Cathy, bar, glows, sounds, lines, 6.98 s)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-giddyup-tata-launch.json')
d = json.load(open(p, encoding='utf-8')); st = d['live']['assembly']['stage']
st['anchors']['bar'] = [44.0, 50.0]
for s in st['steps']:
    if s.get('do') == 'pop' and s.get('asset') == 'rose/chocosplat': s['scale'] = 1.0
    if s.get('do') == 'words' and s.get('text') == 'POWER UP!': s['dy'] = -46
assert not [s for s in st['steps'] if s.get('do') in ('impact', 'paint', 'flash')], 'this move draws no white overlay of its own'
d['rev'] += 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T08:50:00Z', 'by': 'claude', 'what': 'rosekf1k: splat anchor moved onto the monster (bar [44.0, 50.0], scale 1.0), POWER UP! lifted 46 px clear of the +20% ATK pill'})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('rev', d['rev'])
