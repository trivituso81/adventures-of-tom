"""Refreshes script-studio/reference-vault/ from the repo's own docs. Run from anywhere: python3 tools/script-studio/sync_vault.py

Seven files are straight copies (world-state-facts.md is hand-written in claude/ and is the required hard-lock note; relationship-dynamics.md and delivery-lenses.json are the two Stage 4 reference files of stage4pipe1). Two are built from the closest repo docs (the studio expects one file for each):
  canon-and-characters.md    = docs/CANON.md + claude/canon-addendum.md
  workshop-and-map-spec.md   = claude/script-workshop-plan.md + docs/SCRIPT_EDITOR.md + docs/MAP_SIZES.md
                               + a "Playable maps" table built from data/script-index.json (the map ids Stage 2 may use)
To use a hand-written version instead, drop a file with that name into script-studio/reference-vault/ and stop running this script for that name.
"""
import os, sys, json, re
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'script-studio', 'reference-vault')
os.makedirs(OUT, exist_ok=True)

def rd(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as f:
        return f.read().rstrip() + '\n'

def wr(name, text):
    with open(os.path.join(OUT, name), 'w', encoding='utf-8') as f:
        f.write(text)
    print('wrote', name, len(text), 'chars')

for name in ('comedy-bible.md', 'battle-spec-v11.md', 'bestiary-v11.md', 'story-thread.md', 'world-state-facts.md', 'relationship-dynamics.md', 'delivery-lenses.json'):
    wr(name, rd('claude/' + name))

def combo(title, note, parts):
    out = ['# ' + title, '', note, '']
    for rel in parts:
        out += ['---', '', '<!-- source: %s -->' % rel, '', rd(rel)]
    return '\n'.join(out)

wr('canon-and-characters.md', combo('Canon and Characters',
   'Built by tools/script-studio/sync_vault.py from docs/CANON.md, then claude/canon-addendum.md. Where the addendum disagrees with the first part, the addendum wins.',
   ['docs/CANON.md', 'claude/canon-addendum.md']))

def playable_maps():
    """The playable map list the Step Outline (Stage 2) reads: every map id of the game with its room name, its region and
    the chapters whose built scenes play there. The app parses the table rows, so keep the four columns."""
    idx = json.load(open(os.path.join(ROOT, 'data', 'script-index.json'), encoding='utf-8'))
    names = idx['mapNames']
    used = {}
    for sc in idx['scenes'].values():
        if not isinstance(sc, dict): continue
        m = sc.get('map') or (sc.get('recipe') or {}).get('map')
        ch = sc.get('chapter')
        if m and ch is not None:
            n = 21 if str(ch) == 'ns' else ch
            used.setdefault(m, set()).add(n)
    src = {'Long Island': rd('data/maps-le.js'), 'Los Angeles': rd('data/maps-la.js')}
    def region(mid):
        for name, text in src.items():
            if re.search(r"\bid:\s*'%s'" % re.escape(mid), text): return name
        return ''
    out = ['## Playable maps', '',
           'Built by tools/script-studio/sync_vault.py from data/script-index.json. The Step Outline (Stage 2) may only use a map id from this table. One scene row plays in one map room. "Chapters" lists the chapters whose built scenes play there (21 is the bonus chapter).', '',
           '| Map ID | Room name | Region | Chapters |', '|---|---|---|---|']
    for mid, name in names.items():
        chs = ', '.join(str(c) for c in sorted(used.get(mid, [])))
        out.append('| `%s` | %s | %s | %s |' % (mid, name.replace('|', '/'), region(mid), chs))
    return '\n'.join(out) + '\n'

wr('workshop-and-map-spec.md', combo('Workshop and Map Spec',
   'Built by tools/script-studio/sync_vault.py from claude/script-workshop-plan.md, docs/SCRIPT_EDITOR.md and docs/MAP_SIZES.md, then the Playable maps table (the map ids Stage 2 may use).',
   ['claude/script-workshop-plan.md', 'docs/SCRIPT_EDITOR.md', 'docs/MAP_SIZES.md']) + '\n---\n\n' + playable_maps())
