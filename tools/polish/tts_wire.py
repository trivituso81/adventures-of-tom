#!/usr/bin/env python3
"""tools/polish/tts_wire.py (kfttsx3, card c-polishloop7): wire Three-Tier Showstopper Cake (Star Baker's Capstone, 10.0 s after the 1.5 s banner) onto Tom's own keyframe bridges, free.
Writes the assembly and stage of data/moves/move-three-tier-showstopper.json, then run `python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js.
Timeline (kfttsx4 changed: bow at 6.8, return done by 9.4, step out 0 to 0.5 and home 9.4 to 9.9, undim from 9.65; claude/studio/beats/three_tier_showstopper.json; Tom 12-10 17:01): 0 to 2.2 the first picture of bridge 1 held (the cake rolls in on the dark stage), 2.2 to 3.2 bridge 1 (idle to A, arms wide;
833 ms played in 1.0 s), 3.2 to 5.05 A held (cake stops at 3.0, erupts 3.2), 5.05 to 6.35 the line "Cake for everyone!" on the tts-A / tts-Aopen mouth swap while the slices fly, 6.35 to 7.4 A held,
7.4 to 8.8 bridge 2 (A to the bow; 958 ms played in 1.4 s), 8.8 to 9.4 bridge 2 backward, 9.4 to 10.0 bridge 1 backward. The cake and the slice are the game's (cake-cart, tom/cake_slice).
Every held part is a cut of one picture; its speed makes the whole number of pictures fill the budget to the millisecond."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'data', 'moves', 'move-three-tier-showstopper.json')
d = json.load(open(p, encoding='utf-8')); L = d['live']
LINE = 'tom|Cake for everyone!'
REV, BOW, PRES = 833, 958, 83   # clip lengths in ms (tom_tts_reveal 20 pictures, tom_tts_bow 23, tom_tts_present 2)
def held(pid, clip, n, dur, budget, action):
    tick = 42; m = round(budget * 1000 / tick)   # b3cCutTick: the clips are baked at 24 pictures a second, 42 ms apart; m = round(budget * 1000 / tick)   # pictures: the first plus m - 1 repeats; pictures: the first plus m - 1 repeats
    return {'id': pid, 'clip': clip, 'budget': budget, 'at': 'home', 'pad': 0, 'speed': round(m * tick / (budget * 1000), 4),
            'cut': {'n': n, 'lo': 0, 'hi': 0, 'parts': [{'from': 0, 'to': 0, 'speed': 1, 'hold': m - 1}]}, 'action': action}
parts = [
 held('stand', 'tom_tts_reveal', 20, REV, 2.2, 'His standing pose held (breathing, see sway) while he steps into the open lane and the cake rises into the spotlight.'),
 {'id': 'reveal', 'clip': 'tom_tts_reveal', 'budget': 1.0, 'at': 'home', 'pad': 0, 'speed': round(REV / 1000 / 1.0, 4), 'action': 'Standing to A: both arms swing wide, palms up, as the cake stops (bridge 1).'},
 held('show', 'tom_tts_present', 2, PRES, 1.85, 'A held, the showman grin, breathing and bouncing through the golden eruption and the slow motion.'),
 {'id': 'talk', 'clip': 'tom_tts_present', 'budget': 1.3, 'at': 'home', 'pad': 0, 'lipsync': {'line': LINE, 'sec': 1.3, 'hold': 1.3, 'toggle': 0.1, 'skip': 0, 'trim': True}, 'action': 'A held; Cake for everyone! on the mouth swap from 5.05 s, ending closed, while the slices fly.'},
 held('show2', 'tom_tts_present', 2, PRES, 0.45, 'A held, the grin, as the last slice lands.'),
 {'id': 'bow', 'clip': 'tom_tts_bow', 'budget': 1.4, 'at': 'home', 'pad': 0, 'speed': round(BOW / 1000 / 1.4, 4), 'action': 'A to B: the deep happy bow under STAR BAKER! (bridge 2) with a lean of 5 degrees about the feet.'},
 {'id': 'rise', 'clip': 'tom_tts_bow', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(BOW / 1000 / 0.6, 4), 'reverse': True, 'action': 'B to A: bridge 2 played backward.'},
 {'id': 'down', 'clip': 'tom_tts_reveal', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': round(REV / 1000 / 0.6, 4), 'reverse': True, 'action': 'A to standing: bridge 1 played backward; he is on the standing pose by 9.4 s.'},
 held('home', 'tom_tts_reveal', 20, REV, 0.6, 'The standing pose held, 0.25 s or more before the lights come back.'),
]
draft = json.load(open(os.path.join(ROOT, 'claude', 'studio', 'drafts', 'three_tier_showstopper.draft.json'), encoding='utf-8'))['live']['assembly']; D = draft['stage']
S = lambda at, do, **k: dict({'at': at, 'do': do}, **k)
steps = [
 S(0.0, 'takeover', bars=0.12, **{'in': 0.5}), S(0.0, 'dim', amount=0.5, **{'in': 0.4}),
 S(0.0, 'spot', radial=True, amount=0.95, rgb='255,226,150', cx=330, cy=175, r=205, **{'in': 0.8}),
 S(0.0, 'stepout', px=110, **{'in': 0.5}),
 S(0.0, 'sway', kind='bob', dur=2.2, amp=0.9, hz=0.7), S(3.2, 'sway', kind='bob', dur=3.15, amp=1.3, hz=0.9), S(7.3, 'sway', kind='pitch', dur=1.2, deg=5, **{'in': 0.4, 'out': 0.5}),
 S(0.6, 'roll', asset='tom/cake_cart', on='floor', rest=[-16, 30], keys=[
     {'t': 0, 'x': 0, 'y': -55, 'a': 0, 'sx': 0.75, 'sy': 0.75}, {'t': 0.6, 'x': 0, 'y': -45, 'a': 1, 'sx': 0.75, 'sy': 0.75}, {'t': 2.4, 'x': 0, 'y': 0, 'a': 1, 'sx': 0.75, 'sy': 0.75, 'ease': 'out'},
     {'t': 7.6, 'x': 0, 'y': 0, 'a': 1, 'sx': 0.75, 'sy': 0.75}, {'t': 8.3, 'x': 0, 'y': 0, 'a': 0, 'sx': 0.75, 'sy': 0.75}]),
 S(3.0, 'shake', dur=0.4, amp=4, curve='rumble'), S(3.0, 'sfx', sfx='bump'),
 S(3.2, 'punch', zoom=1.1, on='cake_mid', hold=0.5, out=0.6, **{'in': 0.1}), S(3.2, 'sfx', sfx='fanfare'),
 S(3.2, 'paint', fx='detonation-pops', on='cake_top', h=1.1, dur=1.1, tint='#ffc93c'), S(3.35, 'paint', fx='detonation-pops', on='fw_l', h=0.9, dur=0.9, tint='#ffdf7a'),
 S(3.5, 'paint', fx='detonation-pops', on='fw_r', h=0.9, dur=0.9, tint='#ffb347'), S(3.65, 'paint', fx='detonation-pops', on='fw_hi', h=0.8, dur=0.9, tint='#fff0b0'),
 S(3.3, 'sprinkles', embers=True, n=70, dur=1.2, cx=322, spread=80, y0=190, rise=150), S(4.0, 'sprinkles', embers=True, n=50, dur=1.0, cx=322, spread=100, y0=190, rise=140),
 S(3.3, 'slow', rate=0.4, sec=0.5),
 S(5.05, 'say', kind='three_tier_showstopper'),
]
for k, (who, g) in enumerate((('grace_mid', 5.05), ('rose_mid', 5.35), ('deedee_mid', 5.65), ('self', 5.95))):   # Tom's own slice lands last, after the line, so his glow never whites out his mouth
    steps += [S(g, 'fly', asset='tom/cake_slice', **{'from': 'cake_mid', 'to': who, 'arc': 50, 'spin': 0.5, 'dur': 0.3}), S(g, 'hop', on='self', px=8, dur=0.3)]
    steps.append(S(round(g + 0.3, 2) if who != 'self' else 6.4, 'paint', fx='heal-cleanse', on=who, h=0.9 if who != 'self' else 0.6, dur=0.8, **({} if who != 'self' else {'tint': '#ffe9a8'})))
steps += [S(5.35, 'sfx', sfx='heal', id='hit'), S(5.4, 'status'),
 S(6.8, 'words', text='STAR BAKER!', where='over:self', size=2.4, hold=2.2, style='story', color='#ffd84a'),
 S(7.9, 'sprinkles', embers=True, n=40, dur=0.9, cx=322, spread=50, y0=215, rise=90),
 S(9.4, 'stepout', px=0, **{'in': 0.5}),
 S(9.65, 'takeover', end=True, out=0.35), S(9.65, 'dim', amount=0, out=0.35), S(9.65, 'spot', amount=0, **{'in': 0.35})]
objs = dict(D['objects']); objs = {k: v for k, v in objs.items() if not k.startswith('pose/')}
objs['tom/cake_cart'] = dict(objs.pop('cake-cart'), entry='stage-tom-cake_cart')
STEP = 110   # kfttsx4: anchors are measured from where Tom stands NOW (he is stepped out STEP px at 0 s), so every x loses STEP
anchors = {k: [v[0] - STEP, v[1]] for k, v in dict(D['anchors'], cake_top=[179, 108], cake_mid=[179, 68], fw_l=[198, 118], fw_r=[190, 98], fw_hi=[179, 140]).items()}
L['assembly'] = {'assembling': False, 'budget': 10.0, 'parts': parts, 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False},
                 'stage': {'anchors': anchors, 'objects': objs, 'steps': steps}}
L['timing'] = {'budget': 10.0, 'noHit': True, 'impactMs': 5350}
L['effects'] = []   # the cake is the stage's own roll of cake-cart now; the old set piece would draw a second one
L['stage'] = {'steps': [{'at': 3.0, 'do': 'sfx', 'sfx': 'bump'}]}
d['rev'] += 1
d['log'].append({'rev': d['rev'], 'at': '2026-12-10T18:00:00Z', 'by': 'claude', 'what': "kfttsx3: assembly built from Tom's two bridges (tools/polish/tts_wire.py), the animatic pose stand-ins removed, the line Cake for everyone! on the mouth swap from 5.05 s, four slices from 5.05 s, the cake leaves 8.8 to 9.6 s"})
json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
