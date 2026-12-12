#!/usr/bin/env python3
"""tools/polish/tte_wire.py (ttewire1, card c-ttewire1, 2026-12-11): wire Grace's Triple-Threat Encore Finale (tte, live id grand_jete_spotlight_finale, Stage Performer Capstone, 10.0 s after the 1.5 s banner)
onto Tom's four keyframe bridges (baked by tools/clip-bake/tte_bake.py), free. Writes data/moves/move-grand-jete-spotlight-finale.json, adds the spoken line to data/lines.js, then run
`python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js.
Timeline (10.0 s, from claude/studio/grace-keyframe-brief.md, Grace is lifted for the leap and stays on the monster until 8.4 s):
  0.0 to 0.6   stand    standing (gpf-idle held) while the battle dims and the curtains open
  0.6 to 1.2   b1       bridge 1, standing to A (the spotlight is on her from 0.6 s)
  1.2 to 3.4   holda    A on two stills (mouth closed, open): "And now... my FINALE!" from 1.3 s for 1.8 s
  3.4 to 4.2   b2       bridge 2, A to B: the leap, the hit lands on the last picture at 4.2 s
  4.2 to 5.6   holdb    B held (split-leap in the air); the step back to open floor starts at 5.1 s
  5.6 to 6.4   b3       bridge 3, B to C: the curtsy (the retry clip)
  6.4 to 8.4   holdc    C held (round 6: 2.0 s) while the roses rain down to the ground at her feet and the applause plays
  8.4 to 9.2   b4       bridge 4, C to standing
  9.2 to 9.6   glide    her Stage Performer standing picture, carried back to her spot by the stepout (no run clip: grace_run is her default outfit)
  9.6 to 9.8   stand3   standing on her spot while the curtains close and the light comes back up
The parts add to 9.8 s (round 6); the short slow at the hit (0.4 s at half speed) adds 0.2 s on screen, so the move runs 10.0 s on screen (measured 10.02 s by the clock in tools/polish/record.py).
Game-drawn: the curtain panels (tte_curtain, mirrored) swing in from 0.0 s and close from 9.2 s; the reused srb spotlight (grace/srb_spot) lights her from 0.6 s; the rose rain (grace/tte_rose) falls around her feet 6.4 to 8.4 s with a fanfare for the applause;
the hit at 4.2 s lands on every monster (the rules give the damage). The frame pictures are the keyframes; the clip speeds fit each picture run to its budget (speed = clip ms / budget ms)."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-grand-jete-spotlight-finale.json')
LINES = os.path.join(ROOT, 'data', 'lines.js')
ID = 'move:grand_jete_spotlight_finale'
LINE_KEY = 'tte_intro'; LINE_TEXT = 'And now... my FINALE!'
LINE = 'grace|' + LINE_TEXT
HIT = 4.2
GOLD = '#ffe9a8'
SPOT = 'grace/srb_spot'; CURT = 'grace/tte_curtain'; ROSE = 'grace/tte_rose'
W = lambda ms, budget_ms: round(ms / budget_ms, 4)   # the speed that plays a clip of `ms` in a part of `budget_ms`

parts = [
 {'id': 'stand', 'clip': 'grace_tte_stand', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': W(792, 600), 'action': 'Standing: the gpf-idle picture held while the battle dims and the curtains open (bridge 1 picture 0).'},
 {'id': 'b1', 'clip': 'grace_tte1', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': W(917, 600), 'action': 'Standing to A: bridge 1, all 22 pictures; the near hand and the far arm open to the pose.'},
 {'id': 'holda', 'clip': 'grace_tte_holda', 'budget': 2.2, 'at': 'home', 'pad': 0,
  'lipsync': {'line': LINE, 'sec': 1.8, 'hold': 2.2, 'toggle': 0.1, 'skip': 0, 'trim': True, 'windows': [[0.1, 0.28], [0.3, 0.45], [0.5, 0.6], [0.64, 0.78], [0.8, 0.92], [0.94, 1.08], [1.2, 1.36], [1.4, 1.55], [1.6, 1.8]]},
  'action': 'A held: And now... my FINALE! from 1.3 s on the tte-A / tte-Aopen mouth swap, ending closed.'},
 {'id': 'b2', 'clip': 'grace_tte2', 'budget': 0.8, 'at': 'home', 'pad': 0, 'speed': W(917, 800), 'action': 'A to B: bridge 2, the leap onto the monster; the hit lands on its last picture.'},
 {'id': 'holdb', 'clip': 'grace_tte_holdb', 'budget': 1.4, 'at': 'home', 'pad': 0, 'speed': W(1417, 1400), 'action': 'B held: the split-leap in the air (the last picture of bridge 2 held).'},
 {'id': 'b3', 'clip': 'grace_tte3', 'budget': 0.8, 'at': 'home', 'pad': 0, 'speed': W(917, 800), 'action': 'B to C: bridge 3, the curtsy (the retry clip; its arms lower steadily).'},
 {'id': 'holdc', 'clip': 'grace_tte_holdc', 'budget': 2.0, 'at': 'home', 'pad': 0, 'speed': W(2000, 2000), 'action': 'C held (round 6): the tte-C curtsy (the last picture of bridge 3, grace_tte_holdc, 48 pictures over 2.0 s) held from 6.4 to 8.4 s while the roses rain down and the applause plays.'},
 {'id': 'b4', 'clip': 'grace_tte4', 'budget': 0.8, 'at': 'home', 'pad': 0, 'speed': W(917, 800), 'action': 'C to standing: bridge 4, she straightens and her arms come down.'},
 {'id': 'glide', 'clip': 'grace_tte_stand', 'budget': 0.4, 'at': 'home', 'pad': 0, 'speed': W(792, 400), 'action': 'Glide home: her Stage Performer standing picture, carried back to her spot by the stepout in 0.4 s (no run clip: grace_run is her default outfit).'},
 {'id': 'stand3', 'clip': 'grace_tte_stand', 'budget': 0.2, 'at': 'home', 'pad': 0, 'speed': W(792, 200), 'action': 'Standing on her spot, solid, while the curtains close (round 6: 0.2 s, 9.6 to 9.8).'},
]
steps = [
 {'at': 0.0, 'do': 'takeover', 'bars': 0.12, 'in': 0.05},   # round4: the panels go at frame 0 (no 1.5 s flash of the HUD)   # ttepolish3: the party cards, the Double Team bar and the top HUD fade out for the whole Capstone
 {'at': 0.0, 'do': 'dim', 'amount': 0.6, 'in': 0.05},
 {'id': 'curtl', 'at': 0.0, 'do': 'pop', 'asset': CURT, 'on': 'screen_center', 'dx': -200, 'hold': 8.0},
 {'id': 'curtr', 'at': 0.0, 'do': 'pop', 'asset': CURT, 'on': 'screen_center', 'dx': 200, 'flip': True, 'hold': 8.0, 'under': True},   # round5: drawn behind the people, so it never covers Deedee's face
 {'id': 'curtl2', 'at': 7.9, 'do': 'pop', 'asset': CURT, 'on': 'screen_center', 'dx': -200, 'hold': 1.3},   # round5: starts 0.1 s before the first pair ends, so the curtains never blink out at 8.0 s; opaque until 9.2 s
 {'id': 'curtr2', 'at': 7.9, 'do': 'pop', 'asset': CURT, 'on': 'screen_center', 'dx': 200, 'flip': True, 'hold': 1.3, 'under': True},
 {'at': 0.0, 'do': 'pop', 'asset': SPOT, 'on': 'self_feet', 'hold': 8.0, 'blend': 'add', 'fade': 0.4},   # round4: the spotlight is on her from frame 0
 {'at': 0.6, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 1.3, 'do': 'say', 'kind': LINE_KEY},
 {'at': 3.4, 'do': 'sfx', 'sfx': 'whoosh'},
 {'id': 'rain', 'at': 6.4, 'do': 'rain', 'on': 'self', 'assets': [ROSE], 'n': 18, 'dur': 1.4, 'blend': 'normal', 'nodust': True, 'flank': 70, 'rise': -150, 'feet': True, 'until': 2.2},   # round6: each rose falls to the ground line at her feet (feet), starts 150 px above them past her sides (flank 70), lies there and fades 8.4 to 8.6 s (until 2.2)   # round4: past her sides onto her feet, never over her head
 {'at': 6.4, 'do': 'sfx', 'sfx': 'fanfare'},   # no applause sound exists yet: the fanfare stands in until one is made
 {'id': 'hit', 'at': HIT, 'do': 'freeze', 'ms': 125},   # round4: a 3-frame hit-stop at 24 a second
 {'at': HIT, 'do': 'foe', 'react': 'squash', 'sy': 0.72, 'sx': 1.14, 'dy': 14, 'dur': 0.5},   # round4: the monster recoils back from the blow
 {'at': HIT, 'do': 'sfx', 'sfx': 'thud'},
 {'at': HIT, 'do': 'punch', 'zoom': 1.3, 'on': 'targets', 'in': 0.06, 'hold': 0.5, 'out': 0.5},   # round4: a real camera push to the impact
 {'at': HIT, 'do': 'shake', 'dur': 0.8, 'amp': 10, 'axis': 'y', 'curve': 'rumble'},   # round4: a strong shake
 {'at': HIT, 'do': 'slow', 'rate': 0.5, 'sec': 0.4},
 {'at': HIT, 'do': 'paint', 'fx': 'clobber-impact', 'on': 'each_target', 'h': 1.0, 'dur': 0.6},   # round5: the painted impact burst other moves use (art/vfx/clobber-impact.webp), at about the monster's head size; no ring, no tint
 {'at': 3.4, 'do': 'stepout', 'px': 60, 'py': -40, 'in': 0.2},    # round4: the leap carries her across the field in a parabola to the monster (contact range, px 200, the schema cap)
 {'at': 3.7, 'do': 'stepout', 'px': 130, 'py': -60, 'in': 0.2},   # round6: landing offset pulled back 30 px so the feet plant clear of monster 2
 {'at': 4.0, 'do': 'stepout', 'px': 160, 'py': -30, 'in': 0.15},
 {'at': 4.2, 'do': 'stepout', 'px': 170, 'py': 0, 'in': 0.1},   # round6: 170 px (was 200, the schema cap): the feet land on open grass in front of the target
 {'at': 5.1, 'do': 'stepout', 'px': 40, 'py': 0, 'in': 0.5},   # round6: the step back starts at 5.1 s and is clear of the monsters before bridge 3 (5.6 s)   # round5: after the hit settles she steps 160 px back from the monster onto open floor for the curtsy stance (clock 5.2 to 5.6)
 {'at': 9.2, 'do': 'stepout', 'px': 0, 'py': 0, 'in': 0.4},   # round6: the glide home runs 9.2 to 9.6 s   # round4: the glide home from the monster (she stays there from 4.2 s through the curtsy)
 {'at': 9.8, 'do': 'dim', 'amount': 0, 'out': 0.2},
 {'at': 9.8, 'do': 'takeover', 'end': True, 'out': 0.2},
]
objects = {
 SPOT: {'name': 'the spotlight cone', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 2.0, 'ar': 0.5}, 'entry': 'stage-grace-srb_spot',
        'words': "Tom's srb spotlight, reused: a warm cone of light that widens downward"},
 CURT: {'name': 'red velvet curtain', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 2.2, 'ar': 0.38}, 'entry': 'stage-grace-tte_curtain',
        'words': 'one red velvet theater curtain panel with a gold tassel tie'},
 ROSE: {'name': 'red rose', 'kind': 'prop', 'bg': 'alpha', 'size': {'h': 0.8, 'ar': 0.54}, 'entry': 'stage-grace-tte_rose',
        'words': 'one long-stemmed red rose'},
}
live = {'timing': {'lift': True, 'budget': 10.0, 'contact': {'step': 'hit'}, 'impactMs': int(HIT * 1000), 'hitStop': 3}, 'effects': [],
 'assembly': {'assembling': False, 'budget': 10.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [HIT]},
              'stage': {'anchors': {}, 'objects': objects, 'steps': steps}}, 'stage': {'steps': []}}
old = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'log': []}
rev = old.get('rev', 1) + 1
d = {'v': 1, 'id': ID, 'rev': rev, 'live': live, 'draft': old.get('draft'), 'finished': old.get('finished'),
 'log': old.get('log', []) + [{'rev': rev, 'at': '2026-12-11T13:00:00Z', 'by': 'claude', 'what': "ttewire1: Triple-Threat Encore Finale on Tom's keyframe bridges tte1 to tte4 (stills tte-A / tte-Aopen, tte-B and tte-C held), the srb spotlight and the curtain and rose props (ten parts, 10.0 s: stand, bridge 1, A held with the line from 1.3 s, bridge 2 leap with the hit at 4.2 s, B held, bridge 3 curtsy, C held with the rose rain, bridge 4, stand). The old generic body clip is removed; the line is read by the computer voice, no recording."}]}
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a', encoding='utf-8').write('\n')

# the spoken line: add it once to data/lines.js (the same table as showstopper_intro)
src = open(LINES, encoding='utf-8').read()
if LINE_KEY not in src:
    anchor = "showstopper_laaa:['Laaaa!'],"
    assert src.count(anchor) == 1, 'anchor for the new line not found exactly once'
    src = src.replace(anchor, anchor + f"{LINE_KEY}:['{LINE_TEXT}'],")
    open(LINES, 'w', encoding='utf-8').write(src)
print('wrote', p, 'rev', rev, 'parts', round(sum(x['budget'] for x in parts), 3), 's')
