#!/usr/bin/env python3
"""movebench/pacing_edit.py (animpace1): the one way this card's free retiming changes a move file. It changes `live` only, raises `rev` by one, adds a `log` line by claude,
keeps the file's formatting, and never touches `draft` or `finished`. After a batch, run python3 -I tools/movebench/bundle.py to rewrite data/move-specs.js.

  from pacing_edit import edit
  edit('move-winged-shell-lock-on', lambda live: ..., 'animpace1d: what changed and why')   # the function changes `live` in place and returns True when it changed something
"""
import json, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))

def path_of(name): return os.path.join(ROOT, 'data', 'moves', name if name.endswith('.json') else name + '.json')

def edit(name, fn, what, at=None):
    p = path_of(name); d = json.load(open(p, encoding='utf-8')); before = json.dumps(d['live'], sort_keys=True)
    fn(d['live'])
    if json.dumps(d['live'], sort_keys=True) == before: return False
    d['rev'] = int(d.get('rev') or 0) + 1
    d.setdefault('log', []).append({'rev': d['rev'], 'at': at or time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'by': 'claude', 'what': what})
    open(p, 'w', encoding='utf-8').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n'); return True

def steps_of(live, which=None):
    """Every stage step list of a move: the assembly's own, its set piece, its later part and each `on` row (the same shape)."""
    out = []; A = live.get('assembly') or {}
    for name, X in [('assembly', A), ('later', A.get('later') or {})] + [('on:' + k, v) for k, v in (A.get('on') or {}).items()]:
        st = (X.get('stage') or {})
        if isinstance(st.get('steps'), list): out.append((name, st['steps']))
        if isinstance((st.get('setpiece') or {}).get('steps'), list): out.append((name + '.setpiece', st['setpiece']['steps']))
    if isinstance((live.get('stage') or {}).get('steps'), list): out.append(('stage', live['stage']['steps']))
    return out
