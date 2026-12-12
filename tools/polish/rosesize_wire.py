#!/usr/bin/env python3
"""tools/polish/rosesize_wire.py (rosesize1, card c-rosesize1, 2026-12-11): Rose's Lamby Lover and Prankster moves rebaked at her idle size.
Tom (12-11 20:33): "there are similar issues for the other vibes for Rose - scan through each move for each vibe and enesure each animation is scaled to the size of the idle animation".
Her three idles (candy, cozy, prank) are 99 rows tall; these moves were baked at 90 rows (lbp, lgh, fil, ssr, wct, flb) or 83 rows (bas and its turn 2, bst, rst, snb, njb, and the two Lamby Launch
videos). The bake scripts now use 99. A body point in a move file (body.hand, stage anchors: rows left of her middle, rows above her feet) is scaled by 99 / the old rows, so a thrown or popped
thing still leaves her hand. Run once (each move checks its old values first), then `python3 -I tools/movebench/bundle.py`."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AT = '2026-12-12T04:45:00Z'
MOVES = {   # move file: (old rows, the clips' bake)
    'pocket-pretzel-and-pat': (90, 'lbp'), 'kingdom-of-ten-thousand-blankets': (90, 'lgh'), 'lamby-floor-is-lava': (90, 'fil'), 'supersonic-raspberry': (90, 'ssr'),
    'mega-whoopee-cushion-trap': (90, 'wct'), 'sofa-cushion-citadel': (90, 'flb'),
    'backup-lamby-bait-and-switch': (83, 'bas and bas2'), 'backup-lamby-snuggle-tuck': (83, 'bst'), 'rubber-snake-toss': (83, 'rst'), 'sneaky-nose-boop': (83, 'snb'),
    'nanas-joy-buzzer-high-five': (83, 'njb'), 'tattered-lamby-boomerang': (83, 'Lamby Launch throw and tackle'),
}
for name, (old, what) in MOVES.items():
    p = os.path.join(ROOT, 'data', 'moves', f'move-{name}.json'); d = json.load(open(p, encoding='utf-8')); L = d['live']; K = 99 / old; sc = lambda v: [round(v[0] * K, 1), round(v[1] * K, 1)]
    done = []
    if (L.get('body') or {}).get('hand'): L['body']['hand'] = sc(L['body']['hand']); done.append('hand')
    for sec in [L.get('assembly') or {}] + ([L['assembly']['later']] if (L.get('assembly') or {}).get('later') else []):
        an = (sec.get('stage') or {}).get('anchors')
        if an: sec['stage']['anchors'] = {k: sc(v) for k, v in an.items()}; done.append('anchors ' + ', '.join(an))
    if not done: print(name, 'no body points: file left as it is (its clips are rebaked; Tom\'s finished mark stays)'); continue
    d['rev'] = d.get('rev', 1) + 1
    d['log'].append({'rev': d['rev'], 'at': AT, 'by': 'claude', 'what': "rosesize1: Tom 12-11 20:33: %s rebaked at her idle size (99 rows, was %d)%s" % (what, old, '; ' + ' and '.join(done) + ' x99/%d' % old)})
    json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')
    print(name, 'rev', d['rev'], done or '-')
