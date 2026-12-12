#!/usr/bin/env python3
"""Tests for tools/polish/spend.py (falspend1)."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import spend

d = {'limit': 2.0, 'rows': []}
assert spend.add(d, 'm', 1.50, 'a') == (1.5, 'ok')
assert spend.add(d, 'm', 0.50, 'b') == (2.0, 'ok'), 'exactly $2 is not over'
assert spend.add(d, 'm', 0.15, 'c') == (2.15, 'ALERT'), 'crossing alerts once'
assert spend.add(d, 'm', 0.15, 'd') == (2.3, 'OVER')
assert spend.add(d, 'x', 0.15, 'e') == (0.15, 'ok'), 'moves count apart'
assert spend.totals(d) == {'m': 2.3, 'x': 0.15}
p = tempfile.mktemp(suffix='.json')
spend.save(d, p)
assert spend.load(p)['rows'][-1]['what'] == 'e'
real = spend.load()
assert all({'at', 'move', 'usd', 'what'} <= set(r) for r in real['rows']), 'ledger rows have their fields'
print('spend ok')
