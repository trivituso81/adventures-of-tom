#!/usr/bin/env python3
"""tools/polish/rn4_wire.py (deedeekf7, card c-deedeekf7, 2026-12-11): wire Deedee's four Registered Nut moves onto the clips baked by tools/clip-bake/rn4_bake.py, free.
Writes data/moves/move-alcohol-swab-wipe.json, move-cherry-cup-liquid-medicine.json, move-bring-a-jacket-ward.json and move-to-the-moon-and-back.json (rev + 1 when one exists),
then run `python3 -I tools/movebench/bundle.py` and `node tools/guidegen/build_map.js`.

Timelines are Tom's zip specs (12-11 20:04, locked 20:20 and 20:37), move seconds:
  asw 5.0 s  run in 0 to 0.45; b1 0.45 to 1.0; A with the line "Hold still. This'll be cold." 1.0 to 2.5; b2 2.5 to 2.8 (the hit at 2.8); three wipes forward, back, forward 2.8 to 3.6 with the swipe streak
             in front of the monster for 0.3 s on each; back to B 3.6 to 3.7; b2 backward 3.7 to 4.0; b1 backward 4.0 to 4.55; run home to 4.93.
  ccm 7.0 s  b1 0 to 0.6; A with "Down the hatch, everybody! It's cherry!" 0.6 to 2.8 (said at 0.7); the free canvas tray bump 2.8 to 3.05 (Tom 20:37, replaces bridge 2); four cups leave the tray at
             the snap (2.93 s), arc high over heads and tip above each family member at 4.2 s (heal and clear); B held to 5.6; b3 5.6 to 6.35.
  wbt 7.0 s  b1 0 to 0.6; A with "Bundle up! Warm beats cold." 0.6 to 2.5 (said at 0.7, 1.6 s; Tom 20:20); the free canvas low-waist dip 2.5 to 2.75 (Tom 20:37, replaces bridge 2); the two folded
             blankets leave her hands at the snap (2.67 s) and fly to the two targets, landing at 3.7 s, where each wraps round its target from the waist down, warm; B held to 6.0; b3 6.0 to 6.67.
  tmb 10.0 s after the 1.5 s banner (the engine's)  night falls and the panels fade 0 to 1.0; the moon rises over the monsters 0.5 to 2.5 and brightens 3.3 to 3.9; b1 1.0 to 1.6; the baked line
             "I love you to the moon... AND BACK!" said at 1.3 s so "I love you to the moon..." runs 1.7 to 3.1 s on A and "AND BACK!" 3.85 to 4.6 s on B (its own pause, 0.75 s, holds bridge 2 at 3.2 to 3.8;
             Tom's 4.3 s needed a 1.1 s pause the recording does not have); flare 4.6; the wave rolls over every monster at 5.0 (heavy Sizzle hit at 5.3, 0.5 s slow motion after the line); the beam falls on
             the chosen family member 5.6 to 7.2; b3 5.6 to 6.1; C held; the moon sets and the battle returns 8.0 to 9.2; b4 9.3 to 10.0."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NOW = '2026-12-12T05:30:00Z'

def windows(t0, t1, on=.13, off=.09):
    out, t = [], t0
    while t + on <= t1: out.append([round(t, 2), round(t + on, 2)]); t += on + off
    return out

def part(i, clip, secs, frames, **kw):
    q = {'id': i, 'clip': clip, 'budget': round(secs, 4), 'pad': 0}
    if 'lipsync' not in kw and frames: q['speed'] = round(frames / 24 / secs, 4)
    q.update(kw); return q

def save(slug, mid, live, what):
    p = os.path.join(ROOT, 'data', 'moves', f'move-{slug}.json')
    d = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'v': 1, 'id': f'move:{mid}', 'rev': 0, 'draft': None, 'finished': None, 'live': {}, 'log': []}
    d['live'] = live; d['rev'] += 1; d.setdefault('log', []).append({'rev': d['rev'], 'at': NOW, 'by': 'claude', 'what': what})
    json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n'); print('wrote', p, 'rev', d['rev'])

def obj(key, name, h, ar, words):
    return {'name': name, 'kind': 'prop', 'bg': 'alpha', 'size': {'h': h, 'ar': ar}, 'entry': 'stage-' + key.replace('/', '-'), 'words': words}

# ---------------- asw: Alcohol-Swab Wipe (Skill 2, 5.0 s, a standard Drench hit on one monster) ----------------
T = 'target'
asw = [part('b1', 'deedee_asw_b1', .55, 16, at=T, first='hero', action='Standing to A: the near hand comes out of the coat pocket pinching the white swab pad, the far hand to her hip (bridge asw1, pictures 1 to 16).'),
       part('talk', 'deedee_asw_helda', 1.5, 0, at=T, lipsync={'line': "deedee|Hold still. This'll be cold.", 'sec': 1.5, 'hold': 1.5, 'toggle': .1, 'skip': 0, 'windows': windows(0, 1.3)},
            action='A held, the mouth swapping with the line "Hold still. This\'ll be cold." (1.0 to 2.3 s), ending closed.'),
       part('swab', 'deedee_asw_b2', .3, 14, at=T, action='A to B: the pad passes across her chest below the chin to the far hand, pressed out at the monster (bridge asw2, pictures 1 to 14).'),
       part('wipe1', 'deedee_asw_wipe', .267, 12, at=T, marks={'hit': {'f': 0}}, action='B to B2: the first downward wipe; the hit lands as it starts (2.8 s).'),
       part('wipe2', 'deedee_asw_wipe', .267, 12, at=T, reuse='wipe1', reverse=True, action='B2 to B: the wipe played back up.'),
       part('wipe3', 'deedee_asw_wipe', .266, 12, at=T, reuse='wipe1', action='B to B2: the third wipe.'),
       part('lift', 'deedee_asw_wipe', .1, 12, at=T, reuse='wipe1', reverse=True, action='B2 back to B, the arm up again (3.6 to 3.7 s).'),
       part('unswab', 'deedee_asw_b2', .3, 14, at=T, reuse='swab', reverse=True, action='B to A: bridge asw2 played backward (3.7 to 4.0 s).'),
       part('away', 'deedee_asw_b1', .55, 16, at=T, reuse='b1', reverse=True, action='A to standing: bridge asw1 played backward, the pad back in the pocket (4.0 to 4.55 s).')]
WIPES = [2.8, 3.067, 3.333]
asw_steps = [{'at': .2, 'do': 'sfx', 'sfx': 'whoosh'}, {'at': 1.0, 'do': 'say', 'kind': 'swab_cold'}, {'at': 2.5, 'do': 'sfx', 'sfx': 'whoosh'}]
for i, t in enumerate(WIPES):
    st = {'at': 'wipe1.hit', 'do': 'pop', 'asset': 'deedee/asw_swipe', 'on': 'target', 'dx': 26, 'dy': 0, 'hold': .2, 'fade': .1, 'grow': [.85, 1.05]}
    if i: st['at'] = t
    else: st['id'] = 'hit'
    asw_steps.append(st)
asw_steps += [{'at': 'wipe1.hit', 'do': 'words', 'text': 'Swabbed!', 'where': 'target', 'dx': 0, 'dy': -80, 'size': 2.2, 'style': 'story', 'hold': .6, 'color': '#bfefff'},
              {'at': 'wipe1.hit', 'do': 'foe', 'react': 'squash', 'sy': .92, 'sx': 1.04, 'dy': 2, 'dur': .25},
              {'at': 'wipe1.hit', 'do': 'freeze', 'ms': 60, 'for_hit': 1},
              {'at': 'wipe1.hit', 'do': 'sfx', 'sfx': 'bump'}, {'at': 3.067, 'do': 'sfx', 'sfx': 'whoosh'}, {'at': 3.333, 'do': 'sfx', 'sfx': 'whoosh'},
              {'at': 3.0, 'do': 'status', 'all': True}]
save('alcohol-swab-wipe', 'alcohol_swab_wipe', {
    'timing': {'budget': 5.0, 'contact': {'step': 'hit'}, 'impactMs': 2800, 'hitStop': 2},
    'effects': [],
    'assembly': {'assembling': False, 'budget': 5.0, 'parts': asw,
                 'timing': {'approach': 'run', 'approachSec': .45, 'returnSec': .38, 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': ['wipe1.hit'], 'standoff': 40, 'plant': True},
                 'stage': {'anchors': {'pad': [30.0, 55.0]},
                           'objects': {'deedee/asw_swipe': obj('deedee/asw_swipe', "Tom's asw-prop-swipe: a wet clear alcohol streak", .55, .281, "Tom's asw-prop-swipe.png: a tall wet translucent wipe streak with droplets, cut out locally (no Bria)")},
                           'steps': asw_steps}},
    'stage': {'steps': []}},
    "deedeekf7: Alcohol-Swab Wipe on Tom's keyframes and three passed bridges (Bria v3): run in, the swab out of the pocket, the line on A, the pass across, three wipes (forward, back, forward) with the swipe streak in front of the monster for 0.3 s each, the hit at 2.8 s, back the same way and run home, 4.93 s.")

# ---------------- ccm: Cherry-Cup Liquid Medicine (Skill 3, 7.0 s, a party heal and clear) ----------------
H = 'home'
ccm = [part('b1', 'deedee_ccm_b1', .6, 14, at=H, first='hero', action='Standing to A: both hands bring the white tray of four red cups from her side to chest height (bridge ccm1, pictures 1 to 14).'),
       part('talk', 'deedee_ccm_helda', 2.2, 0, at=H, lipsync={'line': "deedee|Down the hatch, everybody! It's cherry!", 'sec': 2.2, 'hold': 2.2, 'toggle': .1, 'skip': 0, 'windows': windows(.1, 2.0)},
            action='A held, the mouth swapping with "Down the hatch, everybody! It\'s cherry!" (0.7 to 2.6 s), ending closed.'),
       part('bump', 'deedee_ccm_bump', .25, 6, at=H, action='Free canvas tray bump (Tom 20:37, replaces bridge ccm2): A dips, then B snaps up past rest and settles; the game launches the cups at the snap.'),
       part('heldb', 'deedee_ccm_heldb', 2.55, 2, at=H, speed=round(2 / 2.55, 4), action='B held: the empty tray, watching the cups land.'),
       part('b3', 'deedee_ccm_b3', .75, 18, at=H, action='B to standing: the empty tray goes behind her back (bridge ccm3, pictures 1 to 18).')]
ccm_steps = [{'at': .7, 'do': 'say', 'kind': 'cherry_hatch'}, {'at': 2.93, 'do': 'sfx', 'sfx': 'whoosh'}]
for i in range(4):
    st = {'at': 2.93 + i * .04, 'do': 'fly', 'asset': 'deedee/ccm_cup', 'from': 'tray', 'to': f'famhead_{i}', 'dur': 1.26 - i * .04, 'arc': 110 + i * 10, 'top': True, 'rot0': 0, 'rot1': 25}
    ccm_steps.append(st)
for i in range(4):
    st = {'at': 4.2, 'do': 'pop', 'asset': 'deedee/ccm_cup', 'on': f'famhead_{i}', 'dy': -6, 'rot': 110, 'hold': .45, 'fade': .2, 'top': True}
    if i == 0: st['id'] = 'land'
    ccm_steps.append(st)
ccm_steps += [{'at': 4.2, 'do': 'sfx', 'sfx': 'heal'},
              {'at': 4.25, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'family', 'h': 1.05, 'dur': .9, 'alpha': .35},
              {'at': 4.25, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'family', 'h': 1.3, 'dur': .9, 'tint': '#ff6b6b', 'alpha': .3, 'back': True},
              {'at': {'step': 'land'}, 'do': 'status', 'all': True}]
save('cherry-cup-liquid-medicine', 'cherry_cup_liquid_medicine', {
    'timing': {'budget': 7.0, 'noHit': True, 'contact': {'step': 'land'}, 'impactMs': 4200, 'hitStop': 0},
    'effects': [], 'body': {'clip': 'deedee_ccm_heldb', 'motion': 'give', 'hand': [14.0, 41.0]},
    'assembly': {'assembling': False, 'budget': 7.0, 'parts': ccm,
                 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [4.2]},
                 'stage': {'anchors': {'tray': [14.0, 43.0]},
                           'objects': {'deedee/ccm_cup': obj('deedee/ccm_cup', "Tom's ccm-prop-cup: a clear medicine cup of red cherry syrup", .09, .865, "Tom's ccm-prop-cup.png: one clear plastic medicine cup with graduations, full of red syrup, cut out locally (no Bria)")},
                           'steps': ccm_steps}},
    'stage': {'steps': []}},
    "deedeekf7: Cherry-Cup Liquid Medicine on Tom's keyframes, two passed bridges (Bria v3) and a free canvas tray bump in place of bridge 2 (Tom 20:37): the tray, the line, the bump, four cups off the tray at the snap over every head, tipped above each family member at 4.2 s with the heal glow and the clear, back to standing, 6.35 s.")

# ---------------- wbt: Warm-Blanket Triage Ward (Skill 4, 7.0 s, the pick and the most hurt) ----------------
wbt = [part('b1', 'deedee_wbt_b1', .6, 14, at=H, first='hero', action='Standing to A: both hands bring the two folded blankets to chest height (bridge wbt1, pictures 1 to 14).'),
       part('talk', 'deedee_wbt_helda', 1.9, 0, at=H, lipsync={'line': 'deedee|Bundle up! Warm beats cold.', 'sec': 1.9, 'hold': 1.9, 'toggle': .1, 'skip': 0, 'windows': windows(.1, 1.7)},
            action='A held, the mouth swapping with "Bundle up! Warm beats cold." (0.7 to 2.3 s, Tom 20:20), ending closed.'),
       part('flip', 'deedee_wbt_flip', .25, 6, at=H, action='Free canvas low-waist dip (Tom 20:37, replaces bridge wbt2): A dips low, then B snaps up past rest and settles; the game launches the blankets at the snap.'),
       part('heldb', 'deedee_wbt_heldb', 3.25, 2, at=H, speed=round(2 / 3.25, 4), action='B held: empty hands open, palms up, watching the blankets wrap.'),
       part('b3', 'deedee_wbt_b3', .667, 16, at=H, action='B to standing (bridge wbt3, pictures 1 to 16).')]
wbt_steps = [{'at': .7, 'do': 'say', 'kind': 'bundle_up'}, {'at': 2.67, 'do': 'sfx', 'sfx': 'whoosh'}]
for i in range(2):
    wbt_steps.append({'at': 2.67 + i * .06, 'do': 'fly', 'asset': 'deedee/wbt_folded', 'from': 'hands', 'to': f'tgt_{i}', 'dur': 1.05 - i * .06, 'arc': 150 + i * 30, 'top': True, 'rot0': -10, 'rot1': 8, 'wob': 6})
wbt_steps += [{'id': 'land', 'at': 3.7, 'do': 'pop', 'asset': 'deedee/wbt_wrap', 'on': 'tgtfeet_0', 'sit': True, 'hold': 1.4, 'fade': .3, 'grow': [.7, 1.0], 'top': True},
              {'at': 3.7, 'do': 'pop', 'asset': 'deedee/wbt_wrap', 'on': 'tgtfeet_1', 'sit': True, 'hold': 1.4, 'fade': .3, 'grow': [.7, 1.0], 'top': True},
              {'at': 3.7, 'do': 'sfx', 'sfx': 'heal'},
              {'at': 3.75, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'each_target', 'h': 1.2, 'dur': 1.1, 'tint': '#ffc65a', 'alpha': .35, 'back': True},
              {'at': {'step': 'land'}, 'do': 'status', 'all': True}]
save('bring-a-jacket-ward', 'bring_a_jacket_ward', {
    'timing': {'budget': 7.0, 'noHit': True, 'contact': {'step': 'land'}, 'impactMs': 3700, 'hitStop': 0},
    'effects': [], 'body': {'clip': 'deedee_wbt_heldb', 'motion': 'give', 'hand': [20.0, 46.0]},
    'assembly': {'assembling': False, 'budget': 7.0, 'parts': wbt,
                 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'hits': [3.7]},
                 'stage': {'anchors': {'hands': [22.0, 48.0]},
                           'objects': {'deedee/wbt_folded': obj('deedee/wbt_folded', "Tom's wbt-prop-folded: a folded white waffle blanket with a blue stripe", .16, 1.293, "Tom's wbt-prop-folded.png (two folded layers, Tom 20:20), cut out locally (no Bria)"),
                                       'deedee/wbt_wrap': obj('deedee/wbt_wrap', "Tom's wbt-prop-wrap: the blanket wrapped into an open soft tube", .42, .576, "Tom's wbt-prop-wrap.png: the same blanket as a waist-down wrap, cut out locally (no Bria)")},
                           'steps': wbt_steps}},
    'stage': {'steps': []}},
    "deedeekf7: Warm-Blanket Triage Ward on Tom's keyframes, two passed bridges (Bria v3) and a free canvas low-waist dip in place of bridge 2 (Tom 20:37): the blankets, the line \"Bundle up! Warm beats cold.\" (Tom 20:20), the dip and snap, two folded blankets off her hands to the pick and the most hurt, each wrapped from the waist down at 3.7 s with a warm glow, back to standing, 6.67 s.")

# ---------------- tmb: To the Moon & Back (Capstone, 10.0 s after the banner) ----------------
LINE = 'deedee|I love you to the moon... AND BACK!'
tmb = [part('b1', 'deedee_tmb_b1', .6, 13, at=H, first='hero', start=1.0, action='Standing to A: both arms open out to chest height, palms up (bridge tmb1, pictures 1 to 13), 1.0 to 1.6 s.'),
       part('talka', 'deedee_tmb_helda', 1.6, 0, at=H, lipsync={'line': LINE, 'sec': 1.6, 'hold': 1.6, 'toggle': .1, 'skip': .3, 'trim': True}, action='A held: "I love you to the moon..." (1.7 to 3.1 s), ending closed.'),
       part('b2', 'deedee_tmb_b2', .6, 9, at=H, action='A to B in the line\'s own pause: hands to the heart, eyes closing (bridge tmb2, pictures 1 to 9), 3.2 to 3.8 s.'),
       part('talkb', 'deedee_tmb_heldb', 1.8, 0, at=H, lipsync={'line': LINE, 'sec': 1.8, 'hold': 1.8, 'toggle': .1, 'skip': 2.5, 'trim': True}, action='B held: "AND BACK!" (3.85 to 4.6 s), ending closed; the wave goes out at 5.0 s.'),
       part('b3', 'deedee_tmb_b3', .5, 12, at=H, action='B to C: hands clasp at the chest, eyes open (bridge tmb3, pictures 1 to 12), 5.6 to 6.1 s.'),
       part('heldc', 'deedee_tmb_heldc', 3.2, 2, at=H, speed=round(2 / 3.2, 4), action='C held while the beam lifts the chosen one and the moon sets.'),
       part('b4', 'deedee_tmb_b4', .7, 14, at=H, action='C to standing (bridge tmb4, pictures 1 to 14), 9.3 to 10.0 s.')]
moon_keys = [{'t': 0, 'x': 0, 'y': -60, 'a': 0}, {'t': 2.0, 'x': 0, 'y': 105, 'a': 1, 'ease': 'out'}, {'t': 7.5, 'x': 0, 'y': 112, 'a': 1, 'ease': 'smooth'}, {'t': 8.7, 'x': 0, 'y': -40, 'a': 0, 'ease': 'in'}]
tmb_steps = [{'at': 0, 'do': 'takeover', 'bars': .12, 'in': .6},
             {'at': 0, 'do': 'dim', 'amount': .55, 'in': 1.0, 'solo': True},
             {'at': .5, 'do': 'sfx', 'sfx': 'charge'},
             {'at': .5, 'do': 'roll', 'asset': 'deedee/tmb_moon', 'on': 'foes_floor', 'rest': [0, 0], 'keys': moon_keys},
             {'at': 1.3, 'do': 'say', 'kind': 'moonshot'},
             {'at': 3.3, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'foes_body', 'dy': -130, 'h': 1.8, 'dur': .7, 'tint': '#fff2c4', 'alpha': .45, 'back': True},
             {'at': 4.6, 'do': 'flash', 'on': 'anchor', 'anchor': 'heart', 'r': .4, 'color': '#fff6d6', 'dur': .12},
             {'at': 5.0, 'do': 'sfx', 'sfx': 'whoosh'},
             {'id': 'wave', 'at': 5.0, 'do': 'fly', 'asset': 'deedee/tmb_wave', 'from': 'self_front', 'to': 'screen_left', 'dy': -30, 'dur': .9, 'arc': 0, 'sizes': [[0, .7], [.5, 1.15], [1, 1.25]], 'top': True},
             {'id': 'hit', 'at': 5.3, 'do': 'sfx', 'sfx': 'bump'},
             {'at': 5.3, 'do': 'foe', 'react': 'squash', 'sy': .86, 'sx': 1.08, 'dy': 4, 'dur': .4},
             {'at': 5.3, 'do': 'shake', 'amp': 6, 'dur': .35},
             {'at': 5.3, 'do': 'slow', 'rate': .5, 'sec': .5},
             {'at': 5.6, 'do': 'pop', 'asset': 'deedee/tmb_beam', 'on': 'target_feet', 'sit': True, 'hold': 1.6, 'fade': .3, 'grow': [.6, 1.0], 'blend': 'lighter', 'top': True},
             {'id': 'lift', 'at': 6.0, 'do': 'sfx', 'sfx': 'heal'},
             {'at': 6.0, 'do': 'paint', 'fx': 'heal-cleanse', 'on': 'target', 'h': 1.3, 'dur': 1.0, 'tint': '#fff2c4', 'alpha': .4, 'back': True},
             {'at': 6.0, 'do': 'hop', 'on': 'target', 'px': 10, 'dur': .35},
             {'at': {'step': 'lift'}, 'do': 'status', 'all': True},
             {'at': 8.0, 'do': 'dim', 'amount': 0, 'out': 1.2},
             {'at': 9.2, 'do': 'takeover', 'end': True, 'out': .4}]
save('to-the-moon-and-back', 'to_the_moon_and_back', {
    'timing': {'budget': 10.0, 'contact': {'step': 'hit'}, 'impactMs': 5300, 'hitStop': 4},
    'effects': [], 'body': {'clip': 'deedee_tmb_heldc', 'motion': 'give', 'hand': [0.0, 50.0]},
    'assembly': {'assembling': False, 'budget': 10.0, 'parts': tmb,
                 'timing': {'approach': 'stay', 'settle': 0, 'tailSec': 0, 'spark': False, 'late': 'hit'},
                 'stage': {'anchors': {'heart': [2.0, 58.0]},
                           'objects': {'deedee/tmb_moon': obj('deedee/tmb_moon', "Tom's tmb-prop-moon: a glowing golden full moon", .8, .995, "Tom's tmb-prop-moon.png, its glow kept as transparency (cut out locally, no Bria)"),
                                       'deedee/tmb_wave': obj('deedee/tmb_wave', "Tom's tmb-prop-wave: a rolling wave of golden moonlight", .7, 2.157, "Tom's tmb-prop-wave.png, translucent (cut out locally, no Bria)"),
                                       'deedee/tmb_beam': obj('deedee/tmb_beam', "Tom's tmb-prop-beam: a column of warm white moonlight", 1.7, .266, "Tom's tmb-prop-beam.png, translucent (cut out locally, no Bria)")},
                           'steps': tmb_steps}},
    'stage': {'steps': []}},
    "deedeekf7: To the Moon & Back on Tom's keyframes and four passed bridges (Bria v3), after the engine's 1.5 s banner: night and the takeover, the moon rising over the monsters, arms open with \"I love you to the moon...\", hands to the heart in the line's pause, \"AND BACK!\", a flare, the moonlight wave over every monster (the hit at 5.3 s, 0.5 s slow motion), the beam on the chosen one, the moon setting and the battle back, 10.0 s.")
