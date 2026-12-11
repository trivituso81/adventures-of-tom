#!/usr/bin/env python3
"""tools/polish/gss_wire.py (gracekf2d, card c-gracekf2, 2026-12-10): wire Grace's Ultra-Rare Golden Squishy Share (gss, live id colossal_diamond_gold_dumpling, Squishy Collector Capstone,
10.0 s after the engine's 1.5 s banner) onto Tom's own keyframe bridges (baked by tools/clip-bake/gss_bake.py). Writes the assembly of data/moves/move-colossal-diamond-gold-dumpling.json,
then run `python3 -I tools/movebench/bundle.py`. Plan: claude/studio/gss-bridges-plan.md. Tom 12-10 21:56 timeline:
  0.0 to 0.8   lift     standing to gss-A: the golden dumpling comes up from her hip to her chest (bridge 1, 10 pictures)
  0.8 to 3.5   held     gss-A / gss-Aopen: "Only two in the whole world. Be GENTLE." from 1.0 s for 2.4 s
  3.5 to 4.1   squeeze  both thumbs press the dumpling (bridge 2, 22 pictures)
  4.1 to 6.3   hold     the squeeze held (bridge 2's last picture)
  6.3 to 7.0   cheek    the dumpling goes to her cheek (bridge 3, 9 pictures)
  7.0 to 8.6   hug      the cheek hug held (bridge 3's last picture)
  8.6 to 10.0  lower    the dumpling goes down behind her hip, she stands (bridge 4, 34 pictures)
Game-drawn: the stage is dimmed with a spotlight on Grace from 0.0 s to 9.6 s; at 4.0 s a big golden light-copy of the dumpling rises from her squeeze, arcs over the family and lands on the chosen
member at 6.0 s, who glows (heal, cleanse, Pep) from 6.0 to 7.5 s. The real dumpling stays in her hands."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-colossal-diamond-gold-dumpling.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']
anc = json.load(open('/tmp/gssw/gss_anchors.json')) if os.path.exists('/tmp/gssw/gss_anchors.json') else {'squeeze': [10.9, 51.0]}
LINE = "grace|Only two in the whole world. Be GENTLE."
LI, HE, SQ, HO, CH, HU, LO = 417, 83, 917, 750, 375, 542, 1417    # baked clip lengths in ms
def P(i, clip, budget, ms, action, **k):
    r = {'id': i, 'clip': clip, 'budget': budget, 'at': 'home', 'pad': 0}
    if ms: r['speed'] = round(ms / (budget * 1000), 4)
    r.update(k); r['action'] = action; return r
parts = [
 P('lift', 'grace_gss_lift', 0.8, LI, "Standing pose to gss-A: she lifts the golden dumpling from her hip to her chest in both hands (bridge gss1, pictures 0 to 9 of 22; the still tail after 0.42 s is cut)."),
 {'id': 'held', 'clip': 'grace_gss_held', 'budget': 2.7, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 2.4, 'hold': 2.7, 'toggle': 0.1, 'skip': 0, 'trim': True,
              'windows': [[0.2, 0.55], [0.62, 0.85], [0.92, 1.18], [1.24, 1.52], [1.58, 1.95], [2.15, 2.3], [2.36, 2.6]]},
  'action': "gss-A held, the golden dumpling at her chest in both hands, a proud smile: Only two in the whole world. Be GENTLE. from 1.0 s for 2.4 s on the gss-A / gss-Aopen mouth swap, ending closed."},
 P('squeeze', 'grace_gss_squeeze', 0.6, SQ, "gss-A to gss-B: both thumbs press the golden dumpling at her chest (bridge gss2, all 22 pictures)."),
 P('hold', 'grace_gss_hold', 2.2, HO, "The squeeze held: gss2's last picture, thumbs pressed into the dumpling, 4.1 to 6.3 s while the game's golden copy flies to the chosen member."),
 P('cheek', 'grace_gss_cheek', 0.7, CH, "gss-B to gss-C: she lifts the dumpling to her cheek and tilts her head onto it (bridge gss3, pictures 0 to 8 of 22; the still tail after 0.38 s is cut)."),
 P('hug', 'grace_gss_hug', 1.6, HU, "The cheek hug held: gss3's last picture, 7.0 to 8.6 s, while the chosen member's glow plays."),
 P('lower', 'grace_gss_lower', 1.4, LO, "gss-C to standing: the dumpling goes down behind her hip, the arms come down and she stands (bridge gss4, pictures 0 to 33 of 39; the idle tail is cut)."),
]
GD = 'grace/gss_dumpling'
steps = [
 {'at': 0.0, 'do': 'dim', 'amount': 0.65, 'in': 0.3, 'solo': True},
 {'at': 0.0, 'do': 'spot', 'amount': 0.95, 'in': 0.3, 'rgb': '255,214,120'},
 {'at': 0.7, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 1.0, 'do': 'say', 'kind': 'colossal_diamond_gold_dumpling'},
 {'at': 3.7, 'do': 'sfx', 'sfx': 'boing'},
 {'at': 4.0, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'squeeze', 'h': 0.34, 'dur': 0.3, 'tint': '#ffe38a'},
 {'id': 'rise', 'at': 4.0, 'do': 'fly', 'asset': GD, 'from': 'squeeze', 'to': 'target', 'arc': 130, 'spin': 0, 'dur': 2.0, 'grow': [0.5, 1.0], 'blend': 'add'},
 {'at': 4.05, 'do': 'sfx', 'sfx': 'whoosh'},
 {'id': 'land', 'at': 6.0, 'do': 'glow', 'on': 'target', 'color': '#ffd24a', 'dur': 1.8},
 {'at': 6.2, 'do': 'glow', 'on': 'target', 'color': '#9ff5d0', 'dur': 1.6},
 {'at': 6.0, 'do': 'pop', 'asset': GD, 'on': 'target', 'hold': 0.6, 'squish': True, 'fade': 0.35},   # gracekf2e: the copy squishes on the ally, then dissolves over 0.35 s into the sparkles below
 {'at': 6.0, 'do': 'punch', 'zoom': 1.07, 'on': 'target', 'in': 0.08, 'hold': 0.1, 'out': 0.3},
 {'at': 6.0, 'do': 'paint', 'fx': 'racket-rings', 'on': 'target', 'h': 0.7, 'dur': 0.5, 'tint': '#ffd25a'},
 {'at': 6.06, 'do': 'paint', 'fx': 'racket-rings', 'on': 'target', 'h': 1.1, 'dur': 0.5, 'tint': '#fff2b0'},
 {'at': 6.0, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.6, 'dur': 0.45, 'tint': '#ffe38a'},
 {'at': 6.1, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.3, 'dur': 0.4, 'tint': '#fff6d0', 'dx': -34, 'dy': -22},
 {'at': 6.14, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.3, 'dur': 0.4, 'tint': '#ffe38a', 'dx': 36, 'dy': -10},
 {'at': 6.2, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.26, 'dur': 0.4, 'tint': '#fff6d0', 'dx': 4, 'dy': -44},
 {'at': 6.3, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.34, 'dur': 0.4, 'tint': '#ffe38a', 'dx': -18, 'dy': -20},
 {'at': 6.38, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.28, 'dur': 0.4, 'tint': '#fff6d0', 'dx': 24, 'dy': -34},
 {'at': 6.0, 'do': 'hop', 'on': 'target', 'px': 14, 'dur': 0.3},
 {'at': 6.5, 'do': 'hop', 'on': 'target', 'px': 9, 'dur': 0.28},
 {'at': 6.95, 'do': 'hop', 'on': 'target', 'px': 8, 'dur': 0.28},
 {'at': 6.0, 'do': 'sfx', 'sfx': 'boing'},
 {'at': 6.4, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'target', 'h': 0.95, 'dur': 1.3, 'tint': '#bfffe0'},
 {'at': 6.5, 'do': 'paint', 'fx': 'racket-rings', 'on': 'target', 'h': 0.6, 'dur': 0.6, 'tint': '#9ff5d0'},
 {'at': 7.0, 'do': 'paint', 'fx': 'racket-rings', 'on': 'target', 'h': 0.6, 'dur': 0.6, 'tint': '#ffd25a'},
 {'at': 7.5, 'do': 'paint', 'fx': 'racket-rings', 'on': 'target', 'h': 0.5, 'dur': 0.5, 'tint': '#9ff5d0'},
 {'at': 6.5, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.2, 'dur': 0.5, 'tint': '#fff2b0', 'dx': -22, 'dy': -20},
 {'at': 6.8, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.2, 'dur': 0.5, 'tint': '#bfffe0', 'dx': 20, 'dy': -50},
 {'at': 7.1, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.2, 'dur': 0.5, 'tint': '#fff2b0', 'dx': -12, 'dy': -80},
 {'at': 7.4, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.2, 'dur': 0.5, 'tint': '#bfffe0', 'dx': 18, 'dy': -100},
 {'at': 7.7, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'target', 'h': 0.2, 'dur': 0.5, 'tint': '#fff2b0', 'dx': -6, 'dy': -120},
 {'at': 6.3, 'do': 'sway', 'kind': 'bob', 'dur': 2.3, 'amp': 1.4, 'hz': 0.9, 'in': 0.4, 'out': 0.5},   # gracekf2e: Tom 12-10 22:27, a gentle happy bob on Grace through the cheek hug (battle only)
 {'at': 6.9, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'squeeze', 'h': 0.2, 'dur': 0.6, 'tint': '#ffe38a', 'dx': -14, 'dy': -30},
 {'at': 7.3, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'squeeze', 'h': 0.2, 'dur': 0.6, 'tint': '#fff2b0', 'dx': 16, 'dy': -55},
 {'at': 7.7, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'squeeze', 'h': 0.2, 'dur': 0.6, 'tint': '#ffe38a', 'dx': -8, 'dy': -80},
 {'at': 8.1, 'do': 'paint', 'fx': 'detonation-pops', 'on': 'squeeze', 'h': 0.2, 'dur': 0.6, 'tint': '#fff2b0', 'dx': 12, 'dy': -100},
 {'at': 9.6, 'do': 'dim', 'amount': 0, 'in': 0.4},
 {'at': 9.6, 'do': 'spot', 'amount': 0, 'out': 0.4},
]
objects = {GD: {'name': 'the golden light-copy of the dumpling', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.65, 'ar': 1.07}, 'entry': 'stage-grace-gss_dumpling',
                'words': "Tom's gss-prop-dumpling.png: the Ultra-Rare golden squishy dumpling, flown over the family as a glowing copy of itself"}}
L['assembly'] = {'assembling': False, 'budget': 10.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False},
  'stage': {'anchors': {'squeeze': anc['squeeze']}, 'objects': objects, 'steps': steps}}
L['timing'] = {'noHit': True, 'contact': {'step': 'land'}, 'budget': 10.0}
L['stage'] = {'steps': []}
L['effects'] = []   # the old setpiece_diamond_gold_dumpling is replaced by the staged move (Tom 11-30: set pieces kept only until a staged move exists)
L.pop('body', None)   # an assembly move has no single body clip (nsp)
d['rev'] = d.get('rev', 1) + 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-11T06:40:00Z', 'by': 'claude', 'what': "gracekf2e: polish (landing burst, rings, punch and 0.35 s fade, copy 0.65, ally glow and motes, Grace's sway and sparkles in the hold) on gracekf2d: assembly from Tom's keyframe bridges (lift, held with the spoken line from 1.0 s, squeeze, hold, cheek, hug, lower, 10.0 s) and the game-drawn golden light-copy flying to the chosen member (4.0 to 6.0 s), their glow 6.0 to 7.5 s.", 'build': 'gracekf2e'})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
print('wrote', p, 'rev', d['rev'], 'parts', round(sum(x['budget'] + x['pad'] for x in parts), 3), 's')
