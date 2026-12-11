#!/usr/bin/env python3
"""tools/polish/fc_wire.py (fcmic1, card t-polish5-fix): wire Flight Canceled's microphone (Tom, Skill 4, 6.1 s) into data/moves/move-gate-podium-mic-change.json, free.
Only assembly.parts changes (the stage steps, the desk, the board, the sound waves and the kit row stay); then run `python3 -I tools/movebench/bundle.py`.
Timeline (the line still starts at 2.0 s and the boom is still at 5.3 s): ahem 0 to 0.5 (sped up), cross 0.5 to 1.25 (the X sign), uncross 1.25 to 1.55 (the settle clip fast: arms down to the standing pose),
micup 1.55 to 2.0 (the microphone clip frames 0 to 14, forward), talk 2.0 to 5.5 (the two microphone pictures, the mouth swap follows the baked take), settle 5.5 to 6.1 (the microphone clip backward)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if __name__ == '__main__':
    p = os.path.join(ROOT, 'data', 'moves', 'move-gate-podium-mic-change.json')
    d = json.load(open(p, encoding='utf-8')); A = d['live']['assembly']
    ids = [x['id'] for x in A['parts']]; assert ids in (['ahem', 'cross', 'talk', 'settle'], ['ahem', 'cross', 'uncross', 'micup', 'talk', 'settle']), ids
    old = {x['id']: x for x in A['parts']}
    ahem, cross, talk = old['ahem'], old['cross'], old['talk']
    if 'uncross' in old: ahem['speed'] = 3.25; cross['speed'] = 2.1667   # already rewired: only re-set
    else: ahem.update(budget=0.5, speed=3.25); cross.update(budget=0.75, speed=round(1.4773 * 1.1 / 0.75, 4))
    ahem['action'] = 'His forward fist rises to his mouth in a throat clear, fast, while the podium slides in.'
    cross['action'] = 'Both forearms cross in front of his chest in an X, the cancel sign, while the split-flap board flips to CANCELED.'
    uncross = {'id': 'uncross', 'clip': 'tom_fcx_settle', 'budget': 0.3, 'at': 'home', 'pad': 0, 'speed': 5.4167, 'action': 'The X comes apart: his arms come down to the standing pose (the settle clip, fast).'}
    micup = {'id': 'micup', 'clip': 'tom_fc_micup', 'budget': 0.45, 'at': 'home', 'pad': 0, 'speed': 1.3889, 'action': 'The microphone comes up to his mouth in the far hand (the passed mic clip, frames 0 to 14); the desk covers his hands below the belt.'}
    talk['clip'] = 'tom_fc_mic'; talk['action'] = 'He holds the microphone at his mouth and makes the announcement with a smug face: the line on the two microphone pictures, mouth closed at the end. The announcement booms on terminal.'
    settle = {'id': 'settle', 'clip': 'tom_fc_micup', 'budget': 0.6, 'at': 'home', 'pad': 0, 'speed': 1.0417, 'reverse': True, 'marks': {'go': {'f': 0}}, 'action': 'The microphone comes down: the mic clip played backward, while the podium slides out.'}
    A['parts'] = [ahem, cross, uncross, micup, talk, settle]; A['budget'] = 6.1
    if d['log'][-1]['what'].startswith('fcmic1'): d['log'].pop(); d['rev'] -= 1
    d['rev'] += 1
    d['log'].append({'rev': d['rev'], 'at': '2026-12-10T22:30:00-08:00', 'by': 'claude', 'what': 'fcmic1 (card t-polish5-fix): Flight Canceled gets the microphone: the X comes apart (settle clip fast), the mic comes up (tom_fc_micup, forward), the line is said on the two microphone pictures (tom_fc_mic, mouth swap), the mic clip plays backward at the end. Line at 2.0 s and boom at 5.3 s unchanged. Bria cut-out $0.23.'})
    json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
