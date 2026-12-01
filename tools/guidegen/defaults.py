#!/usr/bin/env python3
"""partsflow2: the settings the Battle Guide uses to make a picture or a video (plan claude/parts-flow-plan.md section 5a).

data/guide-defaults.json holds the defaults (Tom's own fal run of 2026-12-01), one block per character, and the values each setting may take (`allowed`).
A setting is looked up part, then move, then character, then the file's defaults, and the first one found wins (field by field, so a move may change only the
resolution). The Settings screen of the Battle Guide edits the file; the Build tab's "Settings for this one" panel edits the move's `assembly.settings` or a
part's `settings` in the move file. Nothing here calls a service or spends money.

  python3 -I tools/guidegen/defaults.py check            the file is well formed and every default is a value its model accepts
  python3 -I tools/guidegen/defaults.py show <picture|video> [who]

Library: load, resolve, bad_values, picture_price, video_price, check_file
Tests: python3 -I tools/guidegen/defaults_test.py"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
FILE = os.path.join(ROOT, 'data', 'guide-defaults.json')
KINDS = ('picture', 'video')


def load(path=None):
    return json.load(open(path or FILE, encoding='utf-8'))


def bad_values(allowed, kind, vals):
    """Plain-word errors for every value of `vals` (a picture or video settings block) that is not one the model accepts. An unknown setting is an error too."""
    out = []; al = (allowed or {}).get(kind) or {}
    if not isinstance(vals, dict): return ['%s settings must be an object' % kind]
    for k, v in vals.items():
        if k not in al: out.append('%s: not a %s setting' % (k, kind)); continue
        a = al[k]
        if isinstance(a, dict):
            if isinstance(v, bool) or not isinstance(v, int) or not a['min'] <= v <= a['max']: out.append('%s: a whole number from %s to %s' % (k, a['min'], a['max']))
        elif v not in a or (isinstance(v, bool) != any(isinstance(x, bool) for x in a)):
            out.append('%s: one of %s' % (k, ', '.join(json.dumps(x) if isinstance(x, bool) else str(x) for x in a)))
    return out


def resolve(kind, who=None, move=None, part=None, doc=None):
    """The settings to use: {name: value}, plus `_from` {name: 'part'|'move'|'character'|'default'} saying where each came from. `move` is the move's
    assembly.settings ({picture: {...}, video: {...}} or None), `part` a part's settings (video values) or None."""
    doc = doc or load()
    layers = [('part', part or {}), ('move', ((move or {}).get(kind)) or {}), ('character', (((doc.get('characters') or {}).get(who or '') or {}).get(kind)) or {}), ('default', doc['defaults'][kind])]
    out, src = {}, {}
    for name in doc['defaults'][kind]:
        for label, layer in layers:
            if name in layer and layer[name] is not None:
                out[name] = layer[name]; src[name] = label; break
    out['_from'] = src
    return out


def picture_price(s, doc=None):
    """What one picture edit costs at these settings, dollars (fal's published rate; the charge recorded on the take is what counts)."""
    doc = doc or load(); t = doc['prices']['picture']
    return float(t.get(s.get('thinking_level') or 'medium', t['medium'])[s.get('resolution') or '2K'])


def video_price(s, doc=None):
    doc = doc or load(); t = doc['prices']['video_per_second']
    return round(float(t[s['endpoint']][s['resolution']]) * float(s['duration']), 4)


def check_file(doc):
    """Errors of the defaults file itself."""
    E = []
    if doc.get('v') != 1: E.append('v must be 1')
    for k in KINDS:
        d = (doc.get('defaults') or {}).get(k)
        if not isinstance(d, dict): E.append('defaults.%s is missing' % k); continue
        E += ['defaults.%s.%s' % (k, x) for x in bad_values(doc.get('allowed'), k, d)]
        for name in (doc.get('allowed') or {}).get(k, {}):
            if name not in d: E.append('defaults.%s.%s is missing' % (k, name))
        for who, c in ((doc.get('characters') or {}).items()):
            if not isinstance(c, dict) or set(c) - set(KINDS): E.append('characters.%s: only picture and video blocks' % who); continue
            if k in c: E += ['characters.%s.%s.%s' % (who, k, x) for x in bad_values(doc.get('allowed'), k, c[k])]
    try:
        for res in ('1K', '2K', '4K'):
            for lv in ('medium', 'minimal', 'high'): picture_price({'resolution': res, 'thinking_level': lv}, doc)
        for ep, t in doc['prices']['video_per_second'].items():
            if ep not in doc['allowed']['video']['endpoint']: E.append('prices: %s is not an allowed video endpoint' % ep)
            for r in doc['allowed']['video']['resolution']:
                if r not in t: E.append('prices: %s has no price for %s' % (ep, r))
        for ep in doc['allowed']['video']['endpoint']:
            if ep not in doc['prices']['video_per_second']: E.append('prices: no price for %s' % ep)
    except (KeyError, TypeError, ValueError) as x:
        E.append('prices: %r' % x)
    return E


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if a[:1] == ['check']:
        E = check_file(load())
        for e in E: print('FAIL', e)
        print('guide-defaults.json: %s' % ('%d problem(s)' % len(E) if E else 'ok'))
        return 1 if E else 0
    if a[:1] == ['show'] and len(a) > 1 and a[1] in KINDS:
        print(json.dumps(resolve(a[1], a[2] if len(a) > 2 else None), indent=1)); return 0
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main())
