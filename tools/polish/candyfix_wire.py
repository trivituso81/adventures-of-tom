#!/usr/bin/env python3
"""tools/polish/candyfix_wire.py (candyfix1, card c-candyfix1, 2026-12-11): Tom's six notes on Rose's Candy Crusher moves, free changes to their move files.
Tom (12-11 14:08): "lollipop whack - start her voiceclip 1 second earlier / bubble gum pop - she shrinks for this animation, size her up she she's the same size as her idle pose.
make the bubble twice as big / nerds toss - she shrinks ... size her up / hot cocoa - make the wave 3 times as big / chocolate sharesies - she shrinks ... also she shouldnt be holding
the chocolate until after ms cathy throws it to her and she catches it / ice cream - she shrinks ... also she has a strange pause before the animation begins".

  Size      gbp, nts, chs and icf were baked with --fig-rows 83 (the old painted Rose); her candy idle, lwh and phc are 99. The four bake scripts now use 99 (rebaked), so every anchor
            and hand point in those move files (rows left of her middle, rows above her feet) is scaled by 99/83.
  lwh       the line (say) starts 1.0 s before the second whack's hit; the clip's WHACK (1.33 s into it) now lands about 0.3 s after the hit, while the mouth swap plays.
  gbp       the bubble is drawn twice as big (size h .456 -> .912); its big-bubble centre moves one new radius (40.2 rows) out from her lips so its edge still touches them.
  phc       the cocoa wave is drawn 3x (size h .6 -> 1.8); it starts from `wave_from` and ends 39 px higher, so its bottom edge rides the ground where the old one did.
  chs       Rose asks with empty hands (her gbp C pose, hands behind her back, on the gbp-C / gbp-Copen mouth swap, in and out on gbp bridge 4), Ms. Cathy's second toss now throws a
            bar that flies to Rose's hip, shrinking to the size she holds it at (grow 1 to .45), and lands on picture 4 of chs bridge 1, where the bar first shows in her hand (the catch); the rest plays 0.543 s later. 6.88 s.
  icf       the cone comes out at the clip's own speed (0.542 s, was 1.0) and is held 0.25 s (was 1.583): the 2 s still before the wind-up is gone; every later step moves 1.791 s earlier.
Then run `python3 -I tools/movebench/bundle.py`. Run once: it reads the files as candyfix1 found them (each change checks the old value first)."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
K = 99 / 83
AT = '2026-12-11T23:30:00Z'
sc = lambda v: [round(v[0] * K, 1), round(v[1] * K, 1)]

def load(name): p = os.path.join(ROOT, 'data', 'moves', f'move-{name}.json'); return p, json.load(open(p, encoding='utf-8'))

def save(p, d, what):
    d['rev'] = d.get('rev', 1) + 1; d['log'].append({'rev': d['rev'], 'at': AT, 'by': 'claude', 'what': what})
    json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n'); print('wrote', os.path.basename(p), 'rev', d['rev'])

def part(A, pid): return next(x for x in A['parts'] if x['id'] == pid)

def total(A): return round(sum(x['budget'] + x.get('pad', 0) for x in A['parts']), 3)

# ---- Lollipop Whack: the line 1 s earlier
p, d = load('lamb-tuck-ankle-tackle'); st = d['live']['assembly']['stage']['steps']
say = next(s for s in st if s['do'] == 'say'); assert say['at'] == 'whack2.hit', say
say['at'] = {'step': 'whack2.hit', 'plus': -1.0}
save(p, d, "candyfix1: Tom 12-11 14:08 \"start her voiceclip 1 second earlier\": the line starts 1.0 s before the second whack's hit")

# ---- Giant Bubble-Gum POP!: her size, the bubble twice as big
p, d = load('giant-bubble-gum-pop'); A = d['live']['assembly']; S = A['stage']
assert S['objects']['rose/gbp_bubble']['size'] == {'h': 0.456} and S['anchors']['lips'] == [12.8, 56.6]
S['objects']['rose/gbp_bubble']['size'] = {'h': 0.912}
lips = sc(S['anchors']['lips']); RADIUS = round(19.0 * K * 2, 1)   # the old radius in 83-row units, in 99-row units, twice as big
S['anchors'] = {'lips': lips, 'bubble_big': [round(lips[0] + RADIUS, 1), lips[1]]}
save(p, d, "candyfix1: Tom 12-11 14:08: rebaked at her idle size (99 rows, was 83; anchors x99/83) and the bubble twice as big (h .912, its centre one new radius out from her lips)")

# ---- Nerds Toss: her size
p, d = load('the-floor-is-lava'); L = d['live']; S = L['assembly']['stage']
assert L['body']['hand'] == [28.2, 75.9]
L['body']['hand'] = sc(L['body']['hand']); S['anchors'] = {k: sc(v) for k, v in S['anchors'].items()}
save(p, d, "candyfix1: Tom 12-11 14:08: rebaked at her idle size (99 rows, was 83); hand and anchors x99/83")

# ---- Piping-Hot Cocoa Splash: the wave 3x
p, d = load('piping-hot-cocoa-splash'); S = d['live']['assembly']['stage']
assert S['objects']['rose/phc_wave']['size'] == {'h': 0.6, 'ar': 1.776}
S['objects']['rose/phc_wave']['size'] = {'h': 1.8, 'ar': 1.776}
w = next(s for s in S['steps'] if s.get('asset') == 'rose/phc_wave'); assert w['from'] == 'self_feet' and w['dy'] == -6
# Rose's sprite: 0.7394 px a row, her height H 65.1 px (b3gH). The old wave (.6 H, 39 px) sat centred on the ground line; the new one (1.8 H, 117 px) is lifted by the 39 px its half grew,
# so its bottom edge stays where the old one's was; it starts 98 rows (72 px) in front of her so its back edge leaves from her, not over her.
S['anchors']['wave_from'] = [98.0, 52.8]; w['from'] = 'wave_from'; w['dy'] = -45
save(p, d, "candyfix1: Tom 12-11 14:08 \"make the wave 3 times as big\": rose/phc_wave h .6 -> 1.8, lifted so its bottom rides the ground (from wave_from, dy -45)")

# ---- Chocolate Sharesies: her size, and no bar in her hand until she catches Ms. Cathy's
p, d = load('giddyup-tata-launch'); A = d['live']['assembly']; S = A['stage']
assert [x['id'] for x in A['parts'][:2]] == ['ask', 'talk'] and total(A) == 6.34
talk0 = part(A, 'talk'); lip = dict(talk0['lipsync']); assert lip['skip'] == 0.5
B4 = 667   # rose_gbp_b4, 16 pictures
lip['skip'] = 0.45; lip['hold'] = 2.543
new = [
 {'id': 'in', 'clip': 'rose_gbp_b4', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(B4 / 500, 4), 'reverse': True,
  'action': 'Standing to C: her hands go behind her back, a closed-lip smile (gbp bridge 4 played backward). No bar yet.'},
 {'id': 'talk', 'clip': 'rose_gbp_held', 'budget': 2.543, 'at': 'home', 'pad': 0, 'lipsync': lip,
  'action': 'C held, hands behind her back, empty-handed: Miss Cathy, can I have a snack? on the gbp-C / gbp-Copen mouth swap (the line starts at 0.05 s), ending closed.'},
 {'id': 'out', 'clip': 'rose_gbp_b4', 'budget': 0.5, 'at': 'home', 'pad': 0, 'speed': round(B4 / 500, 4),
  'action': 'C to standing: her hands come out from behind her back and clasp at her waist (gbp bridge 4) while Ms. Cathy throws her the bar.'},
 {'id': 'catch', 'clip': 'rose_chs_b1', 'budget': 0.55, 'at': 'home', 'pad': 0, 'speed': 1.1364, 'marks': {'catch': {'pic': 4}},
  'action': 'The catch: Ms. Cathy\'s bar lands at her hip on picture 4, where the bar first shows in her far hand, and she brings it up to chest height (chs bridge 1, pictures 0 to 14).'},
]
A['parts'] = new + A['parts'][2:]
SHIFT = round(total(A) - 6.34, 3)   # 0.543: everything from the smack on
for s in S['steps']:
    if isinstance(s['at'], (int, float)) and s['at'] >= 3.55: s['at'] = round(s['at'] + SHIFT, 3)
S['anchors'] = {k: sc(v) for k, v in S['anchors'].items()}
S['anchors']['catch'] = [16.3, 34.8]   # the bar's middle on picture 5 of the rebaked rose_chs_b1 (it first shows on picture 4)
i = next(n for n, s in enumerate(S['steps']) if s.get('id') == 'toss2')
S['steps'][i + 1:i + 1] = [
 {'id': 'bar2', 'at': {'step': 'toss2', 'plus': 0.76}, 'do': 'fly', 'asset': 'cathy/bar', 'from': 'guest_hand', 'to': 'catch', 'dur': 0.38, 'arc': 30, 'spin': 1, 'grow': [1.0, 0.45]},
 {'at': {'step': 'toss2', 'plus': 0.76}, 'do': 'sfx', 'sfx': 'whoosh'},
 {'at': 'catch.catch', 'do': 'sfx', 'sfx': 'pickup'},
]
save(p, d, "candyfix1: Tom 12-11 14:08 \"she shouldnt be holding the chocolate until after ms cathy throws it to her and she catches it\": she asks empty-handed (gbp C pose and mouth swap), Ms. Cathy's second toss flies a bar to her hip, landing on picture 4 of chs bridge 1 (the catch); rebaked at her idle size (99 rows, anchors x99/83); %.2f s" % total(A))
print('chs: total %.3f s, bar2 lands %.3f s (toss1 1.6 + 0.95 + 0.76 + 0.38), catch part starts %.3f s, its picture 4 at %.3f s' % (total(A), 1.6 + .95 + .76 + .38, 3.543, 3.543 + 0.167 / 1.1364))

# ---- Ice Cream Fling: her size, no pause before the wind-up
p, d = load('double-lamby-return-cart-blitz'); A = d['live']['assembly']; S = A['stage']
b1, ha = part(A, 'b1'), part(A, 'holda'); assert b1['budget'] == 1.0 and ha['budget'] == 1.583
old = b1['budget'] + ha['budget']; b1['budget'] = 0.542; b1['speed'] = 1.0; ha['budget'] = 0.25; ha['speed'] = round(542 / 250, 4)
SHIFT = round(b1['budget'] + ha['budget'] - old, 3)   # -1.791
for s in S['steps']:
    if isinstance(s['at'], (int, float)) and s['at'] >= old: s['at'] = round(s['at'] + SHIFT, 3)
S['anchors'] = {k: sc(v) for k, v in S['anchors'].items()}
if S.get('setpiece') and S['setpiece'].get('dur'): S['setpiece']['dur'] = round(S['setpiece']['dur'] + SHIFT, 2)
save(p, d, "candyfix1: Tom 12-11 14:08 \"she has a strange pause before the animation begins\": the cone comes out at real speed (0.542 s) and is held 0.25 s (was 1.0 + 1.583 s); every later step %.3f s earlier; rebaked at her idle size (99 rows, anchors x99/83); %.2f s" % (SHIFT, total(A)))
