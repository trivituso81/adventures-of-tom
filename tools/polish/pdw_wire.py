#!/usr/bin/env python3
"""tools/polish/pdw_wire.py (pdwbake1, card c-polishloop7): wire Proofing-Drawer Warmth (Star Baker Skill 2, 5.0 s) onto Tom's own keyframe bridges pdw1 and pdw2, free.
Writes data/moves/move-proofing-drawer-warmth.json (assembly and stage from the beat sheet claude/studio/beats/proofing_drawer_warmth.json), then run `python3 -I tools/movebench/bundle.py`.
Timeline (5.0 s): hook 0 to 0.5 (clip 1, A reached), tug 0.5 to 1.0 (clip 2, the drawer springs open at 0.7), a closed beat 1.0 to 1.15, the line "Prepare to be stretch and folded!" 1.15 to 1.95 on the
pdw-B / pdw-Bopen mouth swap (the last word lands on the steam at 1.9), the cosy hold to 3.6 while the steam wraps the monster, then clip 2 and clip 1 played backward 3.6 to 5.0 (0.8 s, 0.6 s).
Clips (tools/clip-bake/pdw_bake.py): hook 12 pictures = 500 ms, tug 13 = 542 ms, sigh 2 (mouth closed, open). The drawer is drawn behind Tom so his hooked hand and arm are over its handle.
Anchors are [rows left of the middle, rows above the feet] on the 99 row figure: latch = the hooked hand in picture A (measured on the keyed frame: 24.9 left, 49.6 up)."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CAL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pdw_cal.json'))) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pdw_cal.json')) else {}
sp = lambda k, d: CAL.get(k, d)
LINE = "tom|Prepare to be stretch and folded!"
HOLD = {'n': 2, 'lo': 0, 'hi': 0, 'parts': [{'from': 0, 'to': 0, 'speed': 1, 'hold': 20}]}   # one closed picture held (the engine needs 2 or more entries in a cut)
parts = [
 {'id': 'hook', 'clip': 'tom_pdw_hook', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': sp('hook', 1.0), 'action': 'Standing pose to A: he bends and hooks the drawer latch with the hand that wears the wristwatch while the drawer slides in (clip 1).'},
 {'id': 'tug', 'clip': 'tom_pdw_tug', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': sp('tug', 1.084), 'action': 'A to B: one short tug straight back, he rocks back and clasps both hands at his chest (clip 2); the drawer springs open by itself at 0.7 s.'},
 {'id': 'beat', 'clip': 'tom_pdw_sigh', 'budget': 0.15, 'at': 'home', 'pad': 0, 'cut': HOLD, 'speed': sp('beat', 1.0), 'action': 'B held, mouth closed, for the beat before the line.'},
 {'id': 'talk', 'clip': 'tom_pdw_sigh', 'budget': 0.8, 'at': 'home', 'pad': 0, 'lipsync': {'line': LINE, 'sec': 0.8, 'hold': 0.8, 'toggle': 0.1, 'skip': 0, 'trim': True}, 'action': "B held: the cosy sigh; Prepare to be stretch and folded! on the mouth swap, ending closed; the last word lands on the steam at 1.9 s."},
 {'id': 'cosy', 'clip': 'tom_pdw_sigh', 'budget': 1.65, 'at': 'home', 'pad': 0, 'cut': HOLD, 'speed': sp('cosy', 1.0), 'action': 'B held, mouth closed, while the steam wraps the monster.'},
 {'id': 'close', 'clip': 'tom_pdw_tug', 'budget': 0.8, 'at': 'home', 'pad': 0, 'speed': sp('close', 0.678), 'reverse': True, 'action': 'B to A: clip 2 played backward; the drawer rolls shut at his touch.'},
 {'id': 'stand', 'clip': 'tom_pdw_hook', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': sp('stand', 0.833), 'reverse': True, 'action': 'A to standing: clip 1 played backward as the drawer slides out.'},
]
LH = 99.0
def obj(name, h, ar, words, ent): return {'name': name, 'kind': 'prop', 'bg': 'alpha', 'size': {'h': h, 'ar': ar}, 'words': words, 'entry': ent}
DH = 0.74
objects = {
 'tom/proof_drawer': obj('Proofing drawer shut', DH, 1.012, 'a waist-high stainless steel proofing drawer with a glowing amber window and a long handle', 'stage-tom-proof-drawer'),
 'tom/proof_drawer_open': obj('Proofing drawer open', DH, 1.129, 'the same proofing drawer sprung open, warm amber light inside', 'stage-tom-proof-drawer-open'),
 'tom/dough_balls': obj('Rising dough balls', 0.25, 1.342, 'three oversized round pale dough balls', 'stage-tom-dough-balls'),
 'tom/proof_steam': obj('Proofing steam', 0.9, 1.016, 'a soft cosy cloud of warm white proofing steam tinged amber', 'stage-tom-proof-steam'),
}
HX, HY = 25.0, 47.5                      # the hooked hand in picture A
W_SHUT, W_OPEN = DH * LH * 1.012, DH * LH * 1.129
CLEAR = 8.0                              # pdwfix1 (Tom 12-10 16:47): about 14 screen pixels of room between the open front and his legs
STEP = 130                               # pdwfix1: Tom steps this far out of the line into the open grass (0.4 s), and back from 3.6 s
CAVITY = (0.55, 0.56, 0.74)              # the open drawer's tray: its middle across the open picture, and the bottom and top of the opening as shares of the drawer's height
HANDLE = 0.654                           # the handle's middle, from the picture's left edge (share of the width)
X_SHUT = HX + (HANDLE - 0.5) * W_SHUT    # rows left of the middle where the shut drawer's middle stands so its handle meets the hand
X_OPEN = X_SHUT - (W_OPEN - W_SHUT) / 2 + CLEAR  # the open picture is wider on Tom's side: the cabinet body stays where it was, then CLEAR rows further out so the open front keeps its distance from his legs
RY = 1.0
def roll(at, asset, rest, keys, **kw):
    d = {'at': at, 'do': 'roll', 'asset': asset, 'rest': [round(rest[0], 1), rest[1]], 'keys': keys}; d.update(kw); return d
steps = [
 roll(0.0, 'tom/proof_drawer', (X_SHUT, RY), [{'t': 0, 'x': -130, 'y': 0, 'a': 1}, {'t': 0.4, 'x': 0, 'y': 0, 'a': 1, 'ease': 'out'}, {'t': 0.7, 'x': 0, 'y': 0, 'a': 1}, {'t': 0.72, 'x': 0, 'y': 0, 'a': 0}]),
 {'at': 0.0, 'do': 'stepout', 'px': STEP, 'in': 0.4},
 {'at': 4.3, 'do': 'stepout', 'px': 0, 'in': 0.7},   # pdwfix2: he walks back only after the drawer has faded out where it stood
 {'at': 0.4, 'do': 'sfx', 'sfx': 'bump'},
 {'at': 0.4, 'do': 'shake', 'dur': 0.1, 'amp': 2, 'curve': 'jolt'},
 roll(0.7, 'tom/proof_drawer_open', (X_OPEN, RY), [{'t': 0, 'x': 0, 'y': 0, 'a': 1}, {'t': 3.3, 'x': 0, 'y': 0, 'a': 1}, {'t': 3.32, 'x': 0, 'y': 0, 'a': 0}]),
 roll(0.7, 'tom/dough_balls', (X_OPEN - (CAVITY[0] - 0.5) * W_OPEN - 2, RY + (CAVITY[1] - 0.02) * DH * LH), [{'t': 0, 'x': 0, 'y': 0, 'a': 1, 'sx': 0.45, 'sy': 0.45}, {'t': 1.2, 'x': 0, 'y': 0, 'a': 1, 'sx': 0.6, 'sy': 0.6, 'ease': 'out'}, {'t': 2.7, 'x': 0, 'y': 0, 'a': 1, 'sx': 0.78, 'sy': 0.78, 'ease': 'smooth'}, {'t': 3.3, 'x': 0, 'y': 0, 'a': 1, 'sx': 0.78, 'sy': 0.78}, {'t': 3.32, 'x': 0, 'y': 0, 'a': 0}]),
 roll(3.6, 'tom/proof_drawer', (X_SHUT, RY), [{'t': 0, 'x': 0, 'y': 0, 'a': 1}, {'t': 0.4, 'x': 0, 'y': 0, 'a': 1}, {'t': 0.7, 'x': 0, 'y': 0, 'a': 0, 'sx': 0.85, 'sy': 0.85, 'ease': 'in'}, {'t': 0.72, 'x': 0, 'y': 0, 'a': 0}]),
 {'at': 0.7, 'do': 'sfx', 'sfx': 'vapor'},
 {'id': 'steam', 'at': 0.7, 'do': 'fly', 'asset': 'tom/proof_steam', 'from': 'drawer_top', 'to': 'target', 'arc': 30, 'dur': 1.15, 'grow': [0.45, 1.0]},
 {'at': 1.15, 'do': 'say', 'kind': 'proofing_drawer_warmth'},
 {'at': 1.85, 'do': 'pop', 'asset': 'tom/proof_steam', 'on': 'target', 'hold': 1.55},
 {'at': 1.88, 'do': 'paint', 'fx': 'sizzle-wave', 'on': 'target', 'h': 0.6, 'dur': 0.7, 'tint': '#ffb14a'},
 {'at': 1.9, 'id': 'hit', 'do': 'freeze', 'ms': 60},
 {'at': 1.9, 'do': 'shake', 'dur': 0.5, 'amp': 4, 'curve': 'rumble'},
 {'at': 1.9, 'do': 'punch', 'zoom': 1.08, 'on': 'target', 'in': 0.12, 'hold': 0.3, 'out': 0.5},
 {'at': 1.95, 'do': 'status'},
 {'at': 2.0, 'do': 'words', 'text': 'OVEN TEMP UP', 'where': 'over:self', 'style': 'pill', 'hold': 1.4},
 {'at': 4.0, 'do': 'sfx', 'sfx': 'bump'},
]
if __name__ == '__main__':
    d0 = json.load(open(os.path.join(ROOT, 'claude', 'studio', 'drafts', 'proofing_drawer_warmth.draft.json'), encoding='utf-8')); L = d0['live']
    L['assembly'] = {'assembling': False, 'budget': 5.0, 'parts': parts,
      'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [1.9]},
      'stage': {'anchors': {'latch': [HX, HY], 'drawer_top': [round(X_OPEN - (CAVITY[0] - 0.5) * W_OPEN, 1), round(RY + CAVITY[2] * DH * LH, 1)]}, 'objects': objects, 'steps': steps}}
    L['timing'] = {'budget': 5.0, 'impactMs': 1900, 'hitStop': 3}
    L['stage'] = {'steps': [{'at': 0.5, 'do': 'sfx', 'sfx': 'bump'}]}
    p = os.path.join(ROOT, 'data', 'moves', 'move-proofing-drawer-warmth.json')
    old = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else None
    rev = (old['rev'] + 1) if old else 1; log = old['log'] if old else [{'rev': 1, 'at': '2026-12-10T22:00:00Z', 'by': 'claude', 'what': 'written from the beat sheet draft'}]
    if old is None: log = [{'rev': 1, 'at': '2026-12-10T22:00:00Z', 'by': 'claude', 'what': 'pdwbake1: assembly built from Tom\'s keyframe bridges pdw1 and pdw2 (hook 12 pictures, tug 13, sigh 2 with the mouth swap; the return plays them backward)'}]
    else: log.append({'rev': rev, 'at': '2026-12-10T22:30:00Z', 'by': 'claude', 'what': 'pdwbake1: wire adjusted'})
    d = {'v': 1, 'id': 'move:proofing_drawer_warmth', 'rev': rev, 'draft': None, 'finished': None, 'log': log, 'live': L}
    json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
