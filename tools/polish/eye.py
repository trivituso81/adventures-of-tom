#!/usr/bin/env python3
"""tools/polish/eye.py (polishloop1): Tom's eye, the one list of every note Tom has given on a family battle move as a checkable rule (tools/polish/toms-eye.json).
Process: claude/studio/polish-loop.md section 2.

  python3 tools/polish/eye.py check                 the list is whole: ids unique, every rule on a line with a check and a source, every line has a rule, no em dash
  python3 tools/polish/eye.py table                 the lines and rules as the two tables of polish-loop.md (--write puts them between the markers of that file)
  python3 tools/polish/eye.py card [--slot cap]     a blank scorecard (JSON) for a critic: one entry per line (L14 only for a Capstone)
  python3 tools/polish/eye.py add --line L7 --rule "..." --who Tom --when "2026-12-06 10:12" --move "Controller Toss" --words "his exact words" [--check looked]
                                                    a new note becomes a rule (next free id); then run table --write. Quote Tom exactly; a rule from anyone else says who.
"""
import argparse, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
EYE = os.path.join(HERE, 'toms-eye.json'); DOC = os.path.join(ROOT, 'claude', 'studio', 'polish-loop.md'); DASH = chr(0x2014)
def load(): return json.load(open(EYE, encoding='utf-8'))
def save(d): open(EYE, 'w', encoding='utf-8').write(json.dumps(d, indent=1, ensure_ascii=False) + '\n')
def check(d):
    E = []; lines = {l['id'] for l in d['lines']}; seen = set()
    if len(lines) != len(d['lines']): E.append('two lines share an id')
    if not (isinstance(d.get('bar'), int) and 1 <= d['bar'] <= 10): E.append('bar: a whole number from 1 to 10')
    if not (isinstance(d.get('rounds'), int) and 1 <= d['rounds'] <= 8): E.append('rounds: a whole number from 1 to 8')
    for r in d['rules']:
        i = r.get('id', '?')
        if i in seen: E.append(i + ': id used twice')
        seen.add(i)
        if not re.match(r'^E\d\d+$', str(i)): E.append('%s: an id is E and a number' % i)
        if r.get('line') not in lines: E.append('%s: line %r is not a line' % (i, r.get('line')))
        if r.get('check') not in ('measured', 'looked', 'sheet'): E.append(i + ': check is measured, looked or sheet')
        if r.get('check') == 'measured' and not r.get('tool'): E.append(i + ': a measured rule names its tool')
        if not (isinstance(r.get('rule'), str) and len(r['rule']) > 20): E.append(i + ': the rule in one or two sentences')
        s = r.get('source') or {}
        for k in ('who', 'when', 'move', 'words'):
            if not s.get(k): E.append('%s: source.%s is missing (where the rule came from)' % (i, k))
        if DASH in json.dumps(r, ensure_ascii=False): E.append(i + ': an em dash')
    for l in d['lines']:
        if not any(r.get('line') == l['id'] for r in d['rules']): E.append(l['id'] + ': a line with no rule')
        if DASH in json.dumps(l, ensure_ascii=False): E.append(l['id'] + ': an em dash')
    return E
def cell(s): return str(s).replace('|', '/').replace('\n', ' ')
def table(d):
    out = ['| Line | Name | What the critic asks | Rules |', '|---|---|---|---|']
    for l in d['lines']:
        out.append('| %s | %s%s | %s | %s |' % (l['id'], cell(l['name']), ' (Capstones only)' if l.get('only') == 'cap' else '', cell(l['asks']), ', '.join(r['id'] for r in d['rules'] if r['line'] == l['id'])))
    out += ['', '| Rule | Line | The rule | How it is checked | Where it came from |', '|---|---|---|---|---|']
    for r in d['rules']:
        s = r['source']; how = {'measured': 'measured: ' + r.get('tool', ''), 'looked': 'looked at on the frames', 'sheet': 'on the beat sheet'}[r['check']]
        out.append('| %s | %s | %s | %s | %s, %s, %s: "%s" |' % (r['id'], r['line'], cell(r['rule']), cell(how), cell(s['who']), cell(s['when']), cell(s['move']), cell(s['words'])))
    return '\n'.join(out)
def card(d, slot=None):
    return {'bar': d['bar'], 'saw': '', 'lines': [{'id': l['id'], 'name': l['name'], 'asks': l['asks'], 'rules': [r['id'] for r in d['rules'] if r['line'] == l['id']], 'score': None, 'frame': '', 'second': None, 'why': '', 'fix': ''} for l in d['lines'] if not l.get('only') or l['only'] == slot]}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('cmd', choices=['check', 'table', 'card', 'add']); ap.add_argument('--write', action='store_true'); ap.add_argument('--slot')
    for k in ('line', 'rule', 'who', 'when', 'move', 'words', 'check', 'tool'): ap.add_argument('--' + k)
    a = ap.parse_args(); d = load()
    if a.cmd == 'add':
        miss = [k for k in ('line', 'rule', 'who', 'when', 'move', 'words') if not getattr(a, k)]
        if miss: sys.exit('add needs --' + ', --'.join(miss))
        n = max(int(r['id'][1:]) for r in d['rules']) + 1; r = {'id': 'E%02d' % n, 'line': a.line, 'check': a.check or 'looked', 'rule': a.rule, 'source': {'who': a.who, 'when': a.when, 'move': a.move, 'words': a.words}}
        if a.tool: r['tool'] = a.tool
        d['rules'].append(r); E = check(d)
        if E: sys.exit('not added:\n  ' + '\n  '.join(E))
        save(d); print('added', r['id'], 'to', a.line, '- now run: python3 tools/polish/eye.py table --write'); return
    E = check(d)
    if a.cmd == 'check':
        if os.path.exists(DOC):
            t = open(DOC, encoding='utf-8').read(); m = re.search(r'<!-- eye:start -->\n(.*?)<!-- eye:end -->', t, re.S)
            if not m: E.append('polish-loop.md has no eye markers')
            elif m.group(1).strip() != table(d).strip(): E.append('polish-loop.md does not show this list: run python3 tools/polish/eye.py table --write')
        print('eye: %d lines, %d rules (%d from Tom), bar %d, %d rounds' % (len(d['lines']), len(d['rules']), sum(r['source']['who'] == 'Tom' for r in d['rules']), d['bar'], d['rounds']))
        print('FAILS:', E); sys.exit(1 if E else 0)
    if E: sys.exit('the list has faults:\n  ' + '\n  '.join(E))
    if a.cmd == 'table':
        if a.write:
            t = open(DOC, encoding='utf-8').read(); t2, n = re.subn(r'(<!-- eye:start -->\n).*?(<!-- eye:end -->)', lambda m: m.group(1) + table(d) + '\n' + m.group(2), t, flags=re.S)
            if not n: sys.exit('polish-loop.md has no eye markers')
            open(DOC, 'w', encoding='utf-8').write(t2); print('written into', os.path.relpath(DOC, ROOT))
        else: print(table(d))
    if a.cmd == 'card': print(json.dumps(card(d, a.slot), indent=1, ensure_ascii=False))
if __name__ == '__main__': main()
