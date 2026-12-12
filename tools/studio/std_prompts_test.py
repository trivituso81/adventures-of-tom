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
T = {t: sorted(c for c, v in V.items() if v['tier'] == t) for t in (0, 1, 2)}; BR = [c for c in V if V[c]['tier'] > 0]
check('Tier 0 is hit, dodge, ko2, levelup (stills and Canvas, no video, no prompt file)', T[0] == ['dodge', 'hit', 'ko2', 'levelup'] and all(V[c]['prompt'] is None and not os.path.exists(os.path.join(SP, 'vid-%s.txt' % c)) for c in T[0]), T[0])
check('Tier 1 (H3 Max Turbo, locked by Tom 12-11 22:46) is guard, guardidle, victory, give, cast, tired', T[1] == ['cast', 'give', 'guard', 'guardidle', 'tired', 'victory'] and all(V[c]['endpoint'] == 'minimax/h3-max-turbo/image-to-video' for c in T[1]), T[1])
check('the bake-off gate is gone from prompts.json: no endpoint_until_bakeoff_passes, and Tom\'s lock is on file', not any('endpoint_until_bakeoff_passes' in v for v in P['videos']) and P.get('routing_locked', {}).get('card') == 't-pipev2-turbo-verdict' and 'after the bake-off passes' not in json.dumps(P['tiers']))
check('Tier 2 (H3 Max) is idle, ko1, runstart, runab, runba', T[2] == ['idle', 'ko1', 'runab', 'runba', 'runstart'] and all(V[c]['endpoint'] == 'minimax/h3-max/image-to-video' for c in T[2]), T[2])
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import fal_dispatch as FD
check('the dispatcher routes every state as prompts.json says (tier and endpoint) and holds the same Tier 0 states, with guard_out',
      all(FD.STD_TIER[c] == V[c]['tier'] and FD.TIER_ENDPOINT[V[c]['tier']] == V[c]['endpoint'] for c in BR) and sorted(set(FD.TIER0_STATES) - {'guard_out'}) == T[0] and 'guard_out' in FD.TIER0_STATES)
rows = {m.group(1): int(m.group(2)) for m in re.finditer(r'^\| (\w+) \| (\d) \| ', brief, re.M)}
heads = {c: [l for l in brief.split('\n') if l.startswith('### Video %s:' % c)] for c in BR}
check('the brief\'s routing table and its prompt headings give every state the tier of prompts.json', all(rows.get(c) == V[c]['tier'] for c in V) and all(len(heads[c]) == 1 and ('(Tier %d, first' % V[c]['tier']) in heads[c][0] for c in BR), rows)
check('the brief prices a Vibe at the routed figures (bridges $0.5888, ceiling $0.7728, kit $2.2374) and no longer says Tier 1 waits for the bake-off',
      all(x in brief for x in ('$0.5888', '**$0.7728**', '**$2.2374**', '$0.8501', '$2.4611')) and not any(x in brief for x in ('only after the bake-off passes', 'until the bake-off passes', 'Tier 1 is gated on the bake-off')))
check('the brief quotes Tom\'s routing and says how the one fallback is cleared', 'plus default first pass for 0.92s upper-body/prop custom move bridges' in brief and 'single-shot fallback escalation only if a complex custom bridge fails Tier 1 QA' in brief and 'FAIL (<why>)' in brief)
B = [c for c in V if V[c]['tier'] > 0]
check('every bridge prompt is the same in its file, in prompts.json and in the brief', all(txt('vid-%s.txt' % c) == V[c]['prompt'] and V[c]['prompt'] in brief for c in B))
check('every bridge is asked at exactly 0.92 s and never slowed below 0.55x', all(V[c]['seconds'] == 0.92 and 0.55 <= V[c]['speed'] <= 1.0 for c in B))
check('every bridge prompt is 40 words or fewer', all(len(V[c]['prompt'].split()) <= 40 for c in B), {c: len(V[c]['prompt'].split()) for c in B})
BAN = re.compile(r"\b(left|right)\b", re.I); NEG = re.compile(r"\b(no|not|never|none|without|don't|doesn't|cannot|can't|nor|neither|avoid|forbidden)\b", re.I)
check('no bridge prompt says left or right', not any(BAN.search(V[c]['prompt']) for c in B))
check('bridge prompts are positive geometry: no "no", "not", "never" or "without"', not any(NEG.search(V[c]['prompt']) for c in B), {c: NEG.findall(V[c]['prompt']) for c in B if NEG.search(V[c]['prompt'])})
check('no keyframe prompt says left or right', not any(BAN.search(k['prompt']) for k in K.values()))
check('the guardrails are in the bridges as geometry: ko1 upright centre line, guard hands below the collarbone, cast clear of the face, run legs apart',
      'head stays above the hips on one upright centre line' in V['ko1']['prompt'] and 'hands strictly below collarbone height throughout the entire motion' in V['guard']['prompt'] and 'below the jawline' in V['cast']['prompt']
      and all('knees and feet stay clearly apart' in V[c]['prompt'] for c in ('runstart', 'runab', 'runba')))
# guardfix1 (Tom 2026-12-12 00:35, card t-guardcross): the guard bridge folds the forearms in low; the gate's two mouth numbers stay strict; runb is not touched
gp = V['guard']['prompt']
check('guardfix1: the guard bridge carries Tom\'s geometry: elbows tucked low at rib level, forearms fold horizontally straight inward from the waist across the lower sternum, chin tucks slightly, knees bend',
      all(x in gp for x in ('Elbows stay tucked low at rib level', 'both forearms fold horizontally straight inward from the waist across the lower sternum', 'Chin tucks slightly, knees bend.')) and gp.startswith('Locked camera, flat grey background.'), gp)
check('guardfix1: it is exactly 40 words, the old upward wording is gone from the three live copies, and the grd keyframe is unchanged (fists at chin level, a clear gap of grey)',
      len(gp.split()) == 40 and V['guard']['words'] == 40 and 'raises both forearms' not in gp and 'raises both forearms and crosses them in an X in front of the chest, a clear grey gap' not in brief
      and 'crossed in an X in front of the chest at chin level' in K['grd']['prompt'] and 'clear gap of grey between the hands and the face' in K['grd']['prompt'], len(gp.split()))
check('guardfix1: the brief records Tom\'s answer: the gate stays strict at 0.50 and 0.65 for new clips, approved clips are grandfathered, the wording is unproven',
      'Keep preexec_gate_v2.py mouth/nose occlusion thresholds STRICT (0.50 match, 0.65 step) for all new v2.0 clips; previously approved clips on main remain grandfathered.' in brief and 'No clip has been made with this wording yet' in brief)
import preexec_gate_v2 as G
check('guardfix1: the gate\'s nose-and-mouth numbers are the strict ones (0.50 match, 0.65 step)', G.LIMITS['mouth_ncc'] == 0.50 and G.LIMITS['mouth_step'] == 0.65)
check('runstop is on the $0.00 line (Tom 12-12 00:35): prompts.json and the brief say runstart played backward, and the dispatcher refuses to buy one',
      'runstop' in P['tiers']['0'] and 'runstart clip played backward' in P['tiers']['0'] and 'and runstop, which is runstart played backward' in brief and FD.FREE_REVERSED == {'runstop': 'runstart'} and 'runstop' not in FD.STD_TIER)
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
WT = {s['state']: s['tier'] for s in W['states']}
check('the wiring template labels each state with its routed tier (guard and cast are Tier 1 now)', all(WT[c] == V[c]['tier'] for c in WT if c in V) and WT['guard'] == 1 and WT['cast'] == 1 and WT['ko'] == 2 and WT['run'] == 2, WT)
check('the wiring template covers every state once and bakes every picture', sorted(s['state'] for s in W['states']) == sorted(['idle', 'guard', 'guardidle', 'hit', 'dodge', 'ko', 'victory', 'levelup', 'run', 'give', 'cast', 'tired']) and W['bake']['step'] == 1 and W['clip_id'] == '<owner>_<vibe>_std_<state>')
print('FAILS:', fails)
sys.exit(1 if fails else 0)
