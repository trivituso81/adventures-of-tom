#!/usr/bin/env python3
"""What fal has cost for each battle move (falspend1, Tom 2026-12-08 09:41).

Tom: "You may use fal.ai connector going forward, but you must keep track of
how much you have spent for a given ability and alert me when it exceeds $2".

The ledger is claude/studio/fal-spend.json: one row per paid fal request,
written by the session that sent it.

  python3 tools/polish/spend.py add <move> <usd> "<what>" [--endpoint E] [--n N]
  python3 tools/polish/spend.py report          # total per move, over-limit marked
  python3 tools/polish/spend.py check <move>    # exit 3 when the move is over the limit
  python3 tools/polish/spend.py price <endpoint> [n]   # price of n results

`add` prints ALERT when the move's total goes over LIMIT, and OVER on every
later add for that move. The session then tells Tom in its reply (and adds
the Tom fyi card the rule in CLAUDE.md names, once per move).
"""
import json, os, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LEDGER = os.path.join(ROOT, 'claude', 'studio', 'fal-spend.json')
LIMIT = 2.00
# fal list prices (get_pricing, 2026-12-08). A new endpoint is added here
# before its first paid use.
PRICES = {
    'fal-ai/nano-banana': 0.039,           # per picture, text-to-image (fal pricing 2026-12-10)
    'fal-ai/nano-banana-pro/edit': 0.15,   # per picture
    'fal-ai/flux-pro/v1/fill': 0.05,       # per megapixel, about one per 720x1280
    'bria/video/background-removal/v3': 0.05, # per second of delivered video: THE matting default for every standard set (Tom 2026-12-11 10:27); v1 below is not to be used
    'bria/video/background-removal': 0.14, # per second of delivered video (Rose precedent, 2026-12-11)
    'minimax/h3-max/image-to-video': 0.08, # per second of video at 768P (estimate_cost 2026-12-10): a 0.92 s clip is 0.0736, a 1.6 s clip 0.128
}


def load(path=LEDGER):
    if not os.path.exists(path):
        return {'about': 'fal spend per battle move (tools/polish/spend.py)', 'limit': LIMIT, 'rows': []}
    with open(path) as f:
        return json.load(f)


def save(d, path=LEDGER):
    with open(path, 'w') as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
        f.write('\n')


def totals(d):
    t = {}
    for r in d['rows']:
        t[r['move']] = round(t.get(r['move'], 0) + r['usd'], 2)
    return t


def add(d, move, usd, what, endpoint='', n=1, at=None):
    before = totals(d).get(move, 0)
    d['rows'].append({'at': at or datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'),
                      'move': move, 'usd': round(float(usd), 2), 'what': what,
                      'endpoint': endpoint, 'n': n})
    after = round(before + float(usd), 2)
    lim = d.get('limit', LIMIT)
    if before <= lim < after:
        return after, 'ALERT'
    if after > lim:
        return after, 'OVER'
    return after, 'ok'


def main(argv):
    if not argv:
        print(__doc__); return 2
    cmd = argv[0]
    d = load()
    lim = d.get('limit', LIMIT)
    if cmd == 'add':
        move, usd, what = argv[1], float(argv[2]), argv[3]
        ep = argv[argv.index('--endpoint') + 1] if '--endpoint' in argv else ''
        n = int(argv[argv.index('--n') + 1]) if '--n' in argv else 1
        total, state = add(d, move, usd, what, ep, n)
        save(d)
        msg = f'{move}: ${total:.2f} spent on fal'
        if state == 'ALERT':
            msg = f'ALERT {msg}, now over the ${lim:.2f} limit: tell Tom'
        elif state == 'OVER':
            msg = f'OVER {msg} (limit ${lim:.2f}, Tom already alerted)'
        print(msg); return 0
    if cmd == 'report':
        t = totals(d)
        for m in sorted(t, key=lambda k: -t[k]):
            print(f"{m:28s} ${t[m]:6.2f}{'  OVER $%.2f' % lim if t[m] > lim else ''}")
        print(f"{'all moves':28s} ${sum(t.values()):6.2f}"); return 0
    if cmd == 'check':
        v = totals(d).get(argv[1], 0)
        print(f'{argv[1]}: ${v:.2f}'); return 3 if v > lim else 0
    if cmd == 'price':
        n = int(argv[2]) if len(argv) > 2 else 1
        print(f'{PRICES[argv[1]] * n:.2f}'); return 0
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
