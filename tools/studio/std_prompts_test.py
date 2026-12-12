#!/usr/bin/env python3
"""pipev2 test: the standard animations brief (claude/studio/standard-animations-brief.md v2.0), the prompt files in claude/studio/std-prompts/ and prompts.json
say the same thing, and the rules Tom locked hold: bridges of 40 words or fewer in positive geometry with no left or right, every bridge asked at 0.92 s, the three
tiers, and the opposite-stride runb wording (stdanim2, kept by stdanimpathb and pipev2). No network, $0.00.
Run (repo root): python3 -I tools/studio/std_prompts_test.py     prints FAILS: [] when all pass"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SP = os.path.join(ROOT, 'claude', 'studio', 'std-prompts')
fails = []
def check(name, ok, extra=''):
    print(('ok   ' if ok else 'FAIL ') + name + ((' ' + str(extra)[:300]) if (extra != '' and not ok) else ''), flush=True)
    if not ok: fails.append(name)
P = json.load(open(os.path.join(SP, 'prompts.json'), encoding='utf-8')); brief = open(os.path.join(ROOT, 'claude', 'studio', 'standard-animations-brief.md'), encoding='utf-8').read()
txt = lambda n: open(os.path.join(SP, n), encoding='utf-8').read().strip()
K = {k['code']: k for k in P['keyframes']}; V = {v['code']: v for v in P['videos']}

check('prompts.json is v2.0: quantum 0.92 s, slow-down floor 0.55', P.get('version') == '2.0' and P.get('quantum_s') == 0.92 and P.get('slow_floor') == 0.55)
check('12 keyframes and 15 states', len(K) == 12 and len(V) == 15, (len(K), len(V)))
check('every keyframe prompt is the same in its file, in prompts.json and in the brief', all(txt('key-%s.txt' % c) == k['prompt'].strip() and k['prompt'].strip() in brief for c, k in K.items()))
T = {t: sorted(c for c, v in V.items() if v['tier'] == t) for t in (0, 1, 2)}
check('Tier 0 is hit, dodge, ko2, levelup (stills and Canvas, no video, no prompt file)', T[0] == ['dodge', 'hit', 'ko2', 'levelup'] and all(V[c]['prompt'] is None and not os.path.exists(os.path.join(SP, 'vid-%s.txt' % c)) for c in T[0]), T[0])
check('Tier 1 (H3 Max Turbo, after the bake-off) is guardidle, victory, give, tired', T[1] == ['give', 'guardidle', 'tired', 'victory'] and all(V[c]['endpoint'] == 'minimax/h3-max-turbo/image-to-video' and V[c]['endpoint_until_bakeoff_passes'] == 'minimax/h3-max/image-to-video' for c in T[1]), T[1])
check('Tier 2 (H3 Max) is idle, guard, cast, ko1, runstart, runab, runba', T[2] == ['cast', 'guard', 'idle', 'ko1', 'runab', 'runba', 'runstart'] and all(V[c]['endpoint'] == 'minimax/h3-max/image-to-video' for c in T[2]), T[2])
B = [c for c in V if V[c]['tier'] > 0]
check('every bridge prompt is the same in its file, in prompts.json and in the brief', all(txt('vid-%s.txt' % c) == V[c]['prompt'] and V[c]['prompt'] in brief for c in B))
check('every bridge is asked at exactly 0.92 s and never slowed below 0.55x', all(V[c]['seconds'] == 0.92 and 0.55 <= V[c]['speed'] <= 1.0 for c in B))
check('every bridge prompt is 40 words or fewer', all(len(V[c]['prompt'].split()) <= 40 for c in B), {c: len(V[c]['prompt'].split()) for c in B})
BAN = re.compile(r"\b(left|right)\b", re.I); NEG = re.compile(r"\b(no|not|never|none|without|don't|doesn't|cannot|can't|nor|neither|avoid|forbidden)\b", re.I)
check('no bridge prompt says left or right', not any(BAN.search(V[c]['prompt']) for c in B))
check('bridge prompts are positive geometry: no "no", "not", "never" or "without"', not any(NEG.search(V[c]['prompt']) for c in B), {c: NEG.findall(V[c]['prompt']) for c in B if NEG.search(V[c]['prompt'])})
check('no keyframe prompt says left or right', not any(BAN.search(k['prompt']) for k in K.values()))
check('the guardrails are in the bridges as geometry: ko1 upright centre line, guard and cast clear of the face, run legs apart',
      'head stays above the hips on one upright centre line' in V['ko1']['prompt'] and 'clear grey gap between hands and face' in V['guard']['prompt'] and 'below the jawline' in V['cast']['prompt']
      and all('knees and feet stay clearly apart' in V[c]['prompt'] for c in ('runstart', 'runab', 'runba')))
# the opposite-stride run keyframes (the wording corrected in stdanimpathb): stride B is the other phase of stride A
a, b = K['runa']['prompt'], K['runb']['prompt']
check('runa: the limb nearest the viewer has its arm BACK and its leg FORWARD', 'foreground arm (the arm closest to the viewer) is swung back behind the hip' in a and 'foreground leg strides forward' in a)
check('runb is the OPPOSITE stride: near arm across the front of the torso, far arm behind, near leg extended behind, far leg driven forward',
      'near arm (closest to the viewer) is bent and swung across the front of the torso' in b and 'far arm (farthest from the viewer) is bent behind the torso' in b and 'near leg is extended behind' in b and 'far leg is driven forward' in b)
check('runb keeps its guardrail: a clear gap of grey between the knees and between the feet, legs that do not touch, overlap or cross', 'clear gap of grey shows between the two knees and between the two feet' in b and 'do not touch, overlap or cross' in b)
check('the brief still carries the stdanimpathb decision on runb (opposite phase kept, with the reason)', 'runb keeps the swapped phase proven on Rose Cozy' in brief and 'Stride B is the opposite phase of stride A' in brief)
check('the brief is v2.0 and names the tools where they live', 'v2.0' in brief.split('\n')[0] and all(t in brief for t in ('tools/studio/local_matte_v2.py', 'tools/studio/preexec_gate_v2.py', 'tools/studio/fal_dispatch.py', 'tools/studio/compile_ledger.py')))
check('the brief no longer makes Bria the default, and has no em dash', 'the default for every standard set, only after a clip passes QA' not in brief and '—' not in brief)
W = json.load(open(os.path.join(SP, 'wiring-template.json')))
check('the wiring template covers every state once and bakes every picture', sorted(s['state'] for s in W['states']) == sorted(['idle', 'guard', 'guardidle', 'hit', 'dodge', 'ko', 'victory', 'levelup', 'run', 'give', 'cast', 'tired']) and W['bake']['step'] == 1 and W['clip_id'] == '<owner>_<vibe>_std_<state>')
print('FAILS:', fails)
sys.exit(1 if fails else 0)
