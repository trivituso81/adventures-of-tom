#!/usr/bin/env python3
"""tools/polish/flb_style.py (rosekf31, card c-rosekf31, Tom 2026-12-11 20:29): Fort Lamby's look. Free, no generation, no new picture.
Tom: "the pillows that fall from the sky are super duper teeny tiny, they should be pillows of medium, large, and extra large sizes. replace the old school bit looking sfx with something more modern and high tech.
same with the font - make it match other status effects of similar types."
  pillows   rose/lambypillow is the MEDIUM pillow (h .40 of Rose's height, was .22) and two more objects on the same picture are LARGE (.62) and EXTRA LARGE (.90); the rain drops nine, three of each size, in a mixed order
  old sfx   the rain's pixel dust bursts (nodust) and the two flat white glows (replaced by painted effects: the shield ward and the heal cleanse the other support moves use, Snuggle Tuck and Konami Code)
  font      FORT! is storybook lettering (style story, as Snuggle Tuck, Power Up and Star Baker), one over Rose, not four over the family; the +25% MAX HP SHIELD line is dropped (the fight's own SHIELD pills say it and it sat on them)
Changes nothing else: timeline, clips, line, sounds, the wall, the status. Run `python3 -I tools/movebench/bundle.py` afterwards."""
import json, os, copy
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-sofa-cushion-citadel.json')
d = json.load(open(p, encoding='utf-8')); S = d['live']['assembly']['stage']
O = S['objects']; base = O['rose/lambypillow']
base['size'] = {'h': 0.40}; base['name'] = 'Lamb pillow (medium)'
for k, nm, h in (('rose/lambypillow_l', 'Lamb pillow (large)', 0.62), ('rose/lambypillow_xl', 'Lamb pillow (extra large)', 0.90)):
    o = copy.deepcopy(base); o['name'] = nm; o['size'] = {'h': h}; O[k] = o
# the two bigger pillows are the same painted pillow under their own key (a stage object has one size), so each gets a one-line data file that points at the same picture
src = open(os.path.join(ROOT, 'data', 'stage', 'rose-lambypillow.js'), encoding='utf-8').read().split('\n')
line = [l for l in src if l.startswith('b3gDefine(')][0]
for sfx in ('l', 'xl'):
    open(os.path.join(ROOT, 'data', 'stage', 'rose-lambypillow_%s.js' % sfx), 'w', encoding='utf-8').write("'use strict';\n// data/stage/rose-lambypillow_%s.js: the same picture as rose/lambypillow under its own key, so the Fort Lamby rain can drop a larger pillow (written by tools/polish/flb_style.py, rosekf31).\n%s\n" % (sfx, line.replace('"rose/lambypillow"', '"rose/lambypillow_%s"' % sfx)))
new = []
for s in S['steps']:
    if s.get('do') == 'rain':
        s['assets'] = ['rose/lambypillow_l', 'rose/lambypillow', 'rose/lambypillow_xl']; s.pop('asset', None); s['n'] = 9; s['nodust'] = True
    if s.get('do') == 'glow':   # the flat white glows become painted light
        if s['at'] == 2.1: new.append({'at': 2.1, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'family', 'h': 1.2, 'dur': 0.9, 'tint': '#ffe9b0', 'alpha': 0.85}); continue
        if s['at'] == 5.2: new.append({'at': 5.2, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'family', 'h': 1.2, 'dur': 1.0, 'tint': '#bfe0ff', 'alpha': 0.85}); continue
    if s.get('do') == 'words':
        if s['text'] != 'FORT!': continue   # the fight's own SHIELD +36 and FORT pills already say it, and the stat line sat on top of them
        s['style'] = 'story'; s['where'] = 'over:carrier'; s['dy'] = -34
    new.append(s)
    if s.get('do') == 'status': new.append({'at': 4.5, 'do': 'paint', 'fx': 'shield-ward', 'on': 'family', 'h': 1.1, 'dur': 0.9, 'tint': '#bfe0ff', 'alpha': 0.9})
S['steps'] = new
d['rev'] = d.get('rev', 0) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T20:45:00-08:00', 'by': 'claude', 'what': "rosekf31 (Tom 12-11 20:29): the falling lamb pillows are medium, large and extra large (h .40, .62, .90 of Rose's height, nine drops, was .22 teeny); the pixel dust bursts and the two flat glows are replaced by the painted shield ward and heal cleanse; FORT! is storybook lettering over Rose (as Snuggle Tuck and Power Up), not pixel letters over each of the four; the +25% MAX HP SHIELD line is dropped, the fight's SHIELD pills say it. Timeline, clips, line, sounds, wall and status unchanged."})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('rev', d['rev'])
