#!/usr/bin/env python3
"""movebench/zoneone_test.py (polishloop2, card c-polishloop2; was zoneone1 and zonewall2): Tom's Baggage Blockade (move zone_one_blockade) as his overpacking design of 12-05 14:36,
staged by the polish loop (claude/studio/beats/zone_one_blockade.json, log claude/studio/polish/zone_one_blockade.md).
  S1 the parts: one stand-in part (a 3.5 s cut of his idle, tom_idle) until the shrug clip is made; run in 0.45 s, run home 0.38 s (rule E23), 0.4 s tail: 4.75 s of clock, 5.0 s on screen with the 0.25 s hold;
  S2 the engine's own play (B3BENCH.golden) runs in, stands, runs home within 0.04 s of that plan;
  S3 the assembly passes the move file schema; no palm and no fist guard clip is named anywhere in the move (Tom: remove the gate-agent palm gesture);
  S4 the line: say overpacked at 1.05 s, "I may have overpacked." and the counter's "See? This is why I pack extra." are in data/lines.js, and the old Zone One on-ly. line is gone;
  S5 the wall: four bags drop in from above one on each word (duffel 1.2, red suitcase 1.5, carry-on 1.8, tan weekender 2.35 s on overpacked) at the sheet's sizes, and only the tan weekender carries the counter
     (fly from the top of the wall to the attacker and back, a knock, a jolt and the line), with no pixel words, ribbon or rings anywhere in the move;
  S6 the polish: a jolt on each landing, a punch and a hard jolt on the payoff, one 0.25 s hold at 2.7 s, after the line;
  S7 the purge: the palm, guard and hold clips are gone from data/clips, art/clips and index.html.
Usage (repo root): python3 -I tools/movebench/zoneone_test.py. Prints FAILS: [] when all pass."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
from playwright.sync_api import sync_playwright
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:300]), flush=True)
    if not c: fails.append(m)
ID = 'move:zone_one_blockade'
raw = open(os.path.join(ROOT, 'data', 'moves', 'move-zone-one-blockade.json'), encoding='utf-8').read(); spec = json.loads(raw)
A = spec['live']['assembly']; parts = A['parts']; T = A['timing']; S = A['stage']
# S1, S3
check('one stand-in part: a cut of his idle, at his spot', [(p['id'], p['clip'], p['at']) for p in parts] == [('stand', 'tom_idle', 'home')], [(p['id'], p['clip']) for p in parts])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('the assembly passes the move file schema', not E, E)
check('no palm or fist guard clip is named in the move (the one tom_zob_ clip is the counter\'s smug mouth pair, polishloop5)', not any(x in raw for x in ('tom_zob_guard', 'tom_zob_palm', 'tom_zob_hold')))
A_ = spec['live']['answer']
check('the counter\'s line See? This is why I pack extra. is said on the smug pair (tom_zob_smug: two stills, mouth closed and open) that follows the loudness of his take (polishloop5, round 3 L4 and L5)', A_.get('clip') == 'tom_zob_smug' and A_.get('lipsync', {}).get('line') == 'tom|See? This is why I pack extra.' and os.path.exists(os.path.join(ROOT, 'data', 'clips', 'tom_zob_smug.js')) and 'B3LIP["tom|See? This is why I pack extra."]' in open(os.path.join(ROOT, 'data', 'lipsync.js'), encoding='utf-8').read(), A_)
check('Tom stays at his spot (Tom 12-05 21:17, rule E51: no step forward), and the pile is drawn in the mover layer so Grace, standing in front of him, covers it (rule E39)', T.get('approach') == 'stay' and not T.get('forward') and all(b.get('layer') == 'mover' for b in S['lasting'] if b.get('do') == 'place'), T)
check('no run in or run home: the stand part is 4.0 s, a 0.25 s pad and a 0.5 s tail, 4.75 s of clock as before (polishloop5c)', not T.get('approachSec') and not T.get('returnSec') and T['tailSec'] == .5 and A['parts'][0]['pad'] == .25 and A['parts'][0]['budget'] == 4.0 and A['parts'][0]['at'] == 'home', T)
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    dur = pg.evaluate("()=>{ const p=msStageRow('move:zone_one_blockade').parts[0]; return b3cCut(BCLIPS[p.clip],p.cut).dur/1000; }")
    br.close(); srv.shutdown()
check('the stand lasts 3.5 s (is %.3f)' % dur, abs(dur - 3.5) <= .03, dur)
# S2
segs = [(s['label'], s['a'] - .017, s['b'] - .017) for s in g['video']]
check('the real play: his idle at his spot, no run in or run home (rule E51)', [s[0] for s in segs] == ['tom idle'], [s[0] for s in segs])
exp = [(0, 4.25)]   # the 3.5 s stand at speed 0.875 (4.0 s) and its 0.25 s pad; the 0.5 s tail follows
for (lab, a, b), (ea, eb) in zip(segs, exp): check('%s plays %.2f to %.2f (is %.3f to %.3f)' % (lab, ea, eb, a, b), abs(a - ea) <= .04 and abs(b - eb) <= .04, (a, b))
check('the engine says the move runs 4.75 s of clock (len %.3f), 5.0 s on screen with the hold' % g['len'], abs(g['len'] - 4.75) <= .06, g['len'])
check('no fault in the play', not g.get('faults'), g.get('faults'))
# S4
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check('Tom\'s two new lines are in data/lines.js and Zone One on-ly. is gone', "overpacked:['I may have overpacked.']" in lines and "pack_extra:['See? This is why I pack extra.']" in lines and 'Zone One on-ly.' not in lines and 'zone_one:' not in lines)
st = S['steps']
check('the line is said at 1.05 s, as the first bag starts to fall', [(x['at'], x['kind']) for x in st if x['do'] == 'say'] == [(1.05, 'overpacked')])
# S5
bags = S['lasting']; want = [('tom/bagduffel', .05, .5), ('tom/redsuitcase', .35, .75), ('tom/carryon', .65, .6), ('tom/bagtan', 1.2, .55)]
got = sorted([(b['asset'], b['enter']['delay'], S['objects'][b['asset']]['size']['h']) for b in bags], key=lambda x: x[1])   # polishfix1: the list is in drawing order (a natural pile, back to front); the drop order is by delay
pile = {b['asset']: b['offset'] for b in bags}
check('the bags overlap in a pile (rule E49, Tom 12-05 18:26): back to front carry-on, red suitcase, blue duffel, then the tan weekender lying on the blue one', [b['asset'] for b in bags] == ['tom/carryon', 'tom/redsuitcase', 'tom/bagduffel', 'tom/bagtan'] and pile['tom/bagtan'][1] > 0 and pile['tom/redsuitcase'][0] - pile['tom/carryon'][0] < 38 and pile['tom/bagduffel'][0] - pile['tom/redsuitcase'][0] < 58, pile)
check('four bags drop from above, one on each word (I, may, have, overpacked), at the sheet\'s sizes', got == want and all(b['enter']['from'] == 'above' and b['enter']['at'] == .85 and b['enter']['dur'] == .3 for b in bags), got)
th = [b for b in bags if b.get('then')]
check('only the tan weekender carries the counter: from the top of the wall to the attacker and back, his line, and when it lands a painted burst, a knock and a jolt (no code ball or squares: spark false, polishloop4)', len(th) == 1 and th[0]['asset'] == 'tom/bagtan' and th[0]['then']['do'] == 'fly' and th[0]['then']['from'] == 'wall_top' and th[0]['then']['to'] == 'attacker' and th[0]['then']['back'] == {'to': 'wall_top'} and [a['do'] for a in th[0]['then']['also']] == ['paint', 'foe', 'shake', 'sfx', 'say'] and th[0]['then']['also'][4]['kind'] == 'pack_extra' and th[0]['then'].get('spark') is False and all(a.get('after') == th[0]['then']['dur'] for a in th[0]['then']['also'][:4]), th[0].get('then') if th else None)
alls = st + [a for b in th for a in b['then']['also']]
check('no pixel words, ribbon, rings, puff or heart anywhere in the move (rule E12)', not any(x['do'] in ('words', 'ribbon', 'rings', 'poof', 'heart') for x in alls))
# S6
check('a jolt on each landing (1.2, 1.5, 1.8 s), a punch and a hard jolt on the payoff (2.35 s)', [x['at'] for x in st if x['do'] == 'shake'] == [1.2, 1.5, 1.8, 2.35] and [x['at'] for x in st if x['do'] == 'punch'] == [2.35])
check('one 0.25 s hold at 2.7 s, after the line (1.05 to about 2.65 s)', [(x['at'], x['sec']) for x in st if x['do'] == 'beat'] == [(2.7, .25)])
# S7
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
gone = [p for p in ('data/clips/tom_zob_guard.js', 'data/clips/tom_zob_palm.js', 'data/clips/tom_zob_hold.js', 'art/clips/tom_zob_guard.webp', 'art/clips/tom_zob_palm.webp', 'art/clips/tom_zob_hold.webp') if os.path.exists(os.path.join(ROOT, p))]
check('the palm, guard and hold clips are purged (files and index.html)', not gone and not any(x in idx for x in ('tom_zob_guard', 'tom_zob_palm', 'tom_zob_hold')), gone)
print('FAILS:', fails); sys.exit(1 if fails else 0)
