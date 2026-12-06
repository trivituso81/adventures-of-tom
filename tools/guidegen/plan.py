#!/usr/bin/env python3
"""partsflow1: the plan writer of the Build tab (claude/parts-flow-plan.md sections 3, 5 and 8).

A plan is the parts list of one battle animation: one row per part, ONE action each, where it happens, how many times it plays, the picture it starts on and
the one it ends on; the pictures the move needs (which prop, which hand); and what the game draws by itself (hits, a thing that leaves the hand, effects).

  python3 -I tools/guidegen/plan.py --draft [--ids move:a,move:b] [--out FILE]        free: writes first drafts with rules from the move's own data (no model, no key)
  python3 -I tools/guidegen/plan.py --requests [--out DIR] [--model ID] [--dry-run]   the Rewrite button: works through data/guide-plan-requests.json
                                                                                      with an xAI text model (repo secret XAI_API_KEY), about a cent each

Data: data/guide-plans.json {"plans": {<animation id>: {rev, source, at, note, plan: {parts, pictures, engine, note}}}}. source: rule-draft, model-draft, or file (the plan
of a move whose file already has its parts; the test keeps the two in step). The page shows the plan; Tom's Approve writes assembly.plan in the move's draft.

Library: context, rule_plan, check_plan, plan_length, model_plan, run_requests
"""
import json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, 'tools', 'clip-gate'))

LIMIT = {'basic': 4, 's1': 5, 's2': 5, 's3': 7, 's4': 7, 'cap': 10}   # battle spec v12.1 section 2.8 (Tom 12-03), claude/animation-studio.md section 4: the length a move should run on screen at normal speed (a target as well as a limit)
SLOTW = {'basic': 'Basic', 's1': 'Skill 1', 's2': 'Skill 2', 's3': 'Skill 3', 's4': 'Skill 4', 'cap': 'Capstone'}
PRON = {'tom': ('he', 'his'), 'tnb': ('he', 'his'), 'boppy': ('he', 'his'), 'justin': ('he', 'his'), 'nara': ('it', 'its')}   # everyone else: she, her
SECS = {'prop': .5, 'eat': .6, 'toss': .6, 'jump': .6, 'hit': .45, 'act': .7}   # what a part is planned to show on screen, seconds (a body clip is 1.5 to 3 s of source; the cut keeps the action)
CLASSES = [
    ('prop', r'pull|take|bring|draw|grab|reach into|put'),
    ('toss', r'toss|throw|fling|flip|snap|break off|pass|hand|launch'),
    ('eat', r'eat|bite|shake|lick|chew|swallow|sip|drink|munch|chomp|nibble'),
    ('jump', r'crouch|leap|hop|jump|spring|bounce|land|cannonball'),
    ('hit', r'swing|whack|tackle|smack|punch|kick|slap|poke|bonk|hit|strike|ram|lunge|scrub|spray|squeeze|crush|clap|stomp|sweep|chop|clobber|bash|make'),
]
GENERIC = {'candy', 'toy', 'thing', 'piece'}
BAD = [r'\bleft\b', r'\bright\b', r'\bthen\b', r'\bafterwards?\b', r';', '—', '–']
BANNED = ['16-bit', '32-bit', 'snes', 'pixel art', 'retro', 'sprite', 'final fantasy']


def say(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
def jdump(d): return json.dumps(d, indent=1, ensure_ascii=False) + '\n'
def slug_of(anim_id): return re.sub(r'[^a-z0-9]+', '-', anim_id.lower()).strip('-')


# ---------------------------------------------------------------- what the move is
def kit_row(skill_id, root=ROOT):
    """(slot, hits) of a skill from data/b3-kit-*.js, or (None, 1)."""
    d = os.path.join(root, 'data')
    for f in sorted(os.listdir(d)):
        if not (f.startswith('b3-kit-') and f.endswith('.js')): continue
        t = open(os.path.join(d, f), encoding='utf-8').read()
        m = re.search(r'B3_SKILLS\.%s=\{(.*?)(?=\nB3_SKILLS\.|\Z)' % re.escape(skill_id), t, re.S)
        if m:
            row = m.group(1); s = re.search(r"slot:'(\w+)'", row); h = re.search(r'hits:(\d+)', row)
            return (s.group(1) if s else None), (int(h.group(1)) if h else 1)
    return None, 1


def context(anim_id, root=ROOT):
    """Everything the writer knows about one animation, from the game's own files."""
    g = json.load(open(os.path.join(root, 'data', 'guide-anims.json'), encoding='utf-8'))['anims'][anim_id]
    br = g.get('brief') or {}; skill = anim_id.split(':', 1)[1]
    slot, hits = kit_row(skill, root)
    held = None; mv = os.path.join(root, 'data', 'moves', 'move-%s.json' % re.sub(r'_', '-', skill))
    slug = br.get('slug') or ''
    p = os.path.join(root, 'data', 'moves', '%s.json' % slug) if slug else mv
    spec = {}
    if os.path.exists(p):
        d = json.load(open(p, encoding='utf-8')); spec = d.get('draft') or d.get('live') or {}
        held = (spec.get('start') or {}).get('held')
    motion = ''
    m = re.search(r'MOTION:[^\n]*\n(.*?)(?:\n\s*\n|\Z)', g.get('prompt') or '', re.S)
    if m: motion = ' '.join(m.group(1).split())
    return {'id': anim_id, 'name': br.get('name') or anim_id, 'who': g.get('owner') or br.get('owner'), 'slot': slot, 'limit': LIMIT.get(slot or '', 0), 'hits': hits, 'held': held,
            'desc': br.get('desc') or '', 'target': br.get('target') or '', 'motion': motion, 'spec': spec, 'video': bool(g.get('video'))}


# ---------------------------------------------------------------- rules that need no model
def base_verb(w):
    w = w.lower()
    if w in ('goes',): return 'go'
    if w.endswith(('ches', 'shes', 'sses', 'xes', 'zes')): return w[:-2]
    if w.endswith('ies'): return w[:-3] + 'y'
    if w.endswith('s') and not w.endswith('ss'): return w[:-1]
    return w


STEMS = '|'.join(rx for _, rx in CLASSES) + '|drop'


def is_verb(w):
    return bool(re.match(r'^(?:%s)' % STEMS, base_verb(w.strip(' ,').lower())))


def klass(clause):
    low = clause.lower().strip()
    w = re.findall(r"[a-z']+", low)
    if w and is_verb(w[0]):
        b = base_verb(w[0]) + ' ' + ' '.join(w[1:3])
        for name, rx in CLASSES:
            if re.match(r'^(?:%s)' % rx, b) or (name == 'jump' and b.startswith('drop')): return name
    best = None
    for name, rx in CLASSES:
        m = re.search(r'\b(?:%s)' % rx, low)
        if m and (best is None or m.start() < best[0]): best = (m.start(), name)
    return best[1] if best else 'act'


def split_clause(s):
    """Split one sentence into actions only where the next words start with an action verb (so "bending at the knees and hips with both feet planted" stays whole)."""
    bits = re.split(r'(,?\s+(?:and then|then|and)\s+)', s)
    out = [bits[0]]
    for k in range(1, len(bits), 2):
        nxt = bits[k + 1] if k + 1 < len(bits) else ''
        w = re.findall(r"[A-Za-z']+", nxt)
        if w and is_verb(w[0]): out.append(nxt)
        else: out[-1] += bits[k] + nxt
    return [c.strip(' ,') for c in out if c.strip(' ,')]


def clauses(motion):
    """The action sentences of a MOTION, one list entry per action: the carrying state and the return to the stance are dropped."""
    out = []
    for s in re.split(r'(?<=[.!?])\s+', motion):
        s = s.strip().rstrip('.!?')
        if not s: continue
        low = s.lower()
        if re.search(r"\b(other|free) hand (stays|remains|is)\b|starting relaxed stance$|stays completely still|^without |^(?:she|he|it) holds? (?:a|an|the) [^,]* in (?:one|her|his|its) hand$", low): continue
        s = re.sub(r'^(?:Holding [^,]+,\s*)', '', s)
        s = re.sub(r'^(?:She|He|It|They)\s+', '', s)
        for c in split_clause(s):
            c = re.sub(r'^(?:she|he|it|they)\s+', '', c, flags=re.I)
            if re.match(r'^(returns?|hops lightly back|lands on (her|his|its) feet in)\b', c.lower()): continue
            out.append(c)
    return out


def clean_action(c, pron):
    words = c.split()
    if words:
        v = words[0]
        if re.match(r'^[a-z]+(s|es)$', v.lower()) and v.lower() not in ('this', 'his', 'its', 'always'): words[0] = base_verb(v)
        words[0] = words[0][:1].upper() + words[0][1:]
    t = ' '.join(words)
    t = re.sub(r'\s*(?:to|on|toward|towards)\s+(?:her|his|its|the)\s+(?:left|right)\b', '', t)
    t = re.sub(r'\b(?:a|the) (?:second|third|next) ', 'one ', t)
    t = re.sub(r'\b(higher than the last|each (?:one )?higher|higher|highest of all|highest)\b', '', t)
    t = re.sub(r',?\s*without (?:repeating|jumping again)[^,.]*', '', t)
    if re.search(r'\b(toss|throw|fling|launch)', t.lower()):   # a thing that leaves the hand is drawn by the game: the part ends as it leaves (section 5)
        t = re.sub(r',?\s*out of (?:the )?(?:picture|frame|screen)', '', t)
        t = re.sub(r'\s+', ' ', t).strip(' ,')
        if 'leaves' not in t.lower(): t += ' (the part ends as it leaves the hand)'
    t = re.sub(r'\s+', ' ', t).strip(' ,')
    return t[:118]


def prop_id(held):
    ws = re.findall(r'[a-z]+', (held or '').lower())
    if ' of ' in (held or '').lower():
        i = ws.index('of'); ws = ws[i + 1:]
    ws = [w for w in ws if w not in GENERIC] or ws
    return ws[-1] if ws else 'prop'


def rule_plan(ctx):
    """A first draft from the move's own data: the sentences of its prompt's MOTION become parts (one kind of action each), a prop it holds is taken out first and put
    away last (unless it is used up), a hit goes to the monster, what leaves the hand is the game's. An action that comes back (a second hop) is the first one played
    again: the plan has at most 6 parts. Free; Tom reads it, edits it or taps Rewrite."""
    who = ctx['who']; he = PRON.get(who, ('she', 'her')); held = (ctx.get('held') or '').strip(); pid = prop_id(held) if held else None
    seq = []   # (class, text); neighbours of one class that are one movement merge (a crouch and a leap, a snap and a toss)
    for c in clauses(ctx['motion']):
        k = klass(c)
        if seq and seq[-1][0] == k and k in ('jump', 'toss', 'prop'):
            rest = re.sub(r'^[A-Za-z]+\s*', lambda m: base_verb(m.group(0).strip()) + ' ', c, count=1)
            seq[-1] = (k, seq[-1][1] + ' and ' + rest); continue
        seq.append((k, c))
    if not seq: seq = [('act', 'does its move')]
    interleaved = False; groups = {}
    for idx, (k, c) in enumerate(seq):
        groups.setdefault((k, base_verb((re.findall(r"[A-Za-z']+", c) or ['x'])[0])), []).append(idx)
    drop = set(); plays = {}
    for key, idxs in groups.items():
        if len(idxs) >= 2 and key[0] in ('eat', 'jump', 'hit', 'act', 'toss'):
            plays[idxs[0]] = min(4, len(idxs)); drop.update(idxs[1:])
            if idxs[-1] - idxs[0] != len(idxs) - 1: interleaved = True
    parts, used_up = [], False
    first_prop = bool(seq and seq[0][0] == 'prop')
    if held and not first_prop:
        parts.append({'id': 'take', 'action': 'Take the %s out of %s pocket with the near hand' % (re.sub(r'^(a|an|the) ', '', held), he[1]), 'at': 'home', 'plays': 1, 'first': 'hero', 'last': pid, 'budget': SECS['prop']})
    for idx, (k, c) in enumerate(seq):
        if idx in drop: continue
        a = clean_action(c, he)
        pidn = re.sub(r'[^a-z]+', '', (re.findall(r'[A-Za-z]+', a) or ['act'])[0].lower()) or 'act'
        while any(p['id'] == pidn for p in parts): pidn += 'x'
        eaten_all = k == 'eat' and re.search(r'\b(rest|whole|all)\b', a.lower())
        taking = k == 'prop' and idx == 0 and held
        first = 'hero' if taking else (pid if (held and not used_up) else 'hero')
        if eaten_all: used_up = True
        last = pid if (held and not used_up) else 'hero'
        n = plays.get(idx, 1)
        if n == 1 and k == 'hit':
            m = re.search(r'\b(twice|two|three|2|3)\b', a.lower()); n = {'twice': 2, 'two': 2, '2': 2, 'three': 3, '3': 3}.get(m.group(1), 1) if m else 1
        part = {'id': pidn, 'action': a, 'at': 'target' if k == 'hit' else 'home', 'plays': n, 'first': first, 'last': last, 'budget': SECS[k]}
        parts.append(part)
    steps = ((ctx.get('spec') or {}).get('stage') or {}).get('steps') or []
    ranged = any(isinstance(x, dict) and x.get('do') in ('fly', 'drop', 'rain', 'cross') for x in steps)   # the game draws something that reaches the monster, so she stays at home
    if ranged:
        for p in parts:
            if p['at'] == 'target' and not any(w in p['action'].lower() for w in ('whack', 'tackle', 'smack', 'punch', 'kick', 'slap', 'poke', 'bonk', 'strike')): p['at'] = 'home'
    if ctx.get('hits', 0) > 0 and not ranged and not any(p['at'] == 'target' for p in parts):
        cand = [p for p in parts if p['id'] not in ('take',) and not (p is parts[0] and first_prop)]
        (cand[-1] if cand else parts[-1])['at'] = 'target'
    if held and not used_up and parts:
        src = parts[0]['id'] if (parts[0]['id'] == 'take' or first_prop) else None
        if src:
            parts.append({'id': 'putaway', 'action': 'Put the %s back in %s pocket (the take-out played backward)' % (re.sub(r'^(a|an|the) ', '', held), he[1]), 'at': 'home', 'plays': 1,
                          'first': pid, 'last': 'hero', 'budget': parts[0]['budget'], 'reuse': src, 'reverse': True})
    if len(parts) > 6: parts = parts[:5] + [parts[-1]]
    pics = [{'id': 'hero', 'who': who, 'hand': 'none', 'file': 'art/clips/start/%s-hero.png' % who}]
    if held:
        pics.append({'id': pid, 'who': who, 'holds': re.sub(r'^an? ', 'a ', held)[:60], 'hand': 'near', 'other_hand': 'stays open and empty'})
    engine = []
    if ctx.get('hits'): engine.append('%d hit%s: the game works out each hit and draws what happens to the monster' % (ctx['hits'], '' if ctx['hits'] == 1 else 's'))
    if any(re.search(r'\b(toss|throw|fling|launch)', p['action'].lower()) for p in parts): engine.append('The thing that leaves her hand flies on its own: the game draws it, never the video')
    engine.append('The move\'s name on the screen, the sounds and the effects come from the Effects and sound tab')
    notes = []
    if interleaved: notes.append('An action that comes back plays again back to back as one part (a plan has at most 6 parts), so the order is not the same as the prompt\'s.')
    if re.search(r'\bhigher|highest', ctx['motion'], re.I) and any(p['plays'] > 1 for p in parts): notes.append('The prompt said each repeat is higher than the one before. One video plays the same height each time.')
    return {'parts': parts, 'pictures': pics, 'engine': engine, 'note': ' '.join(notes)}


# ---------------------------------------------------------------- the checks that run in code on every plan
def plan_length(plan):
    """On-screen seconds at normal speed: every part's seconds times its plays, and .4 for the run to the monster and back when any part is there."""
    t = sum(float(p.get('budget') or 0) * int(p.get('plays') or 1) for p in plan.get('parts') or [])
    if any(p.get('at') == 'target' for p in plan.get('parts') or []): t += .4
    return round(t, 2)


def one_action(text):
    """True when the words name one kind of action (a crouch and a leap are one jump; a snap and a toss are one throw)."""
    ks = {klass(c) for c in re.split(r',?\s+(?:and then|then|and)\s+(?=[a-z]+\b)', text.lower())}
    return len(ks - {'act'}) <= 1


def check_plan(plan, slot=None, hits=None):
    """-> (errors, warnings). Errors stop a plan; warnings are shown to Tom (the bar turns yellow over the limit)."""
    E, W = [], []
    if not isinstance(plan, dict): return ['the plan must be an object'], W
    parts = plan.get('parts'); pics = plan.get('pictures')
    if not isinstance(parts, list) or not 1 <= len(parts) <= 6: return ['a plan has 1 to 6 parts'], W
    if not isinstance(pics, list) or not pics or len(pics) > 8: return ['a plan lists its pictures (hero first, up to 8)'], W
    ids = [x.get('id') for x in pics if isinstance(x, dict)]
    if 'hero' not in ids: E.append('the hero picture is always there')
    for x in pics:
        if not isinstance(x, dict): E.append('a picture must be an object'); continue
        if x.get('holds') and x.get('hand') not in ('near', 'far'): E.append('picture %s holds a thing, so it names the near or far hand' % x.get('id'))
        if x.get('hand') in ('near', 'far') and not x.get('other_hand'): E.append('picture %s says what the other hand does' % x.get('id'))
        if sum(1 for y in pics if y.get('holds')) > 1 and False: E.append('one held prop')
    seen = set()
    for i, p in enumerate(parts):
        q = 'part %d' % (i + 1)
        if not isinstance(p, dict): E.append(q + ' must be an object'); continue
        pid = p.get('id')
        if not (isinstance(pid, str) and re.match(r'^[a-z0-9]+$', pid)): E.append(q + ': an id of letters and numbers'); continue
        if pid in seen: E.append(q + ': id used twice')
        a = p.get('action') or ''
        if not isinstance(a, str) or not 3 <= len(a) <= 120: E.append('%s: one action in plain words, 3 to 120 letters' % q); continue
        for rx in BAD:
            if re.search(rx, a, re.I): E.append('%s: "%s" is not allowed in an action (name hands near or far, say one action, no dashes)' % (q, rx.strip('\\b')))
        if any(b in a.lower() for b in BANNED): E.append(q + ': a banned style word')
        if not one_action(a): E.append('%s: two kinds of action in one part (two things to do is two parts)' % q)
        if re.search(r'\b(flies|flying|sails|bounces off|travels)\b', a.lower()): E.append('%s: a thing in flight is drawn by the game, so the part stops when it leaves the hand' % q)
        if p.get('at') not in ('home', 'target'): E.append(q + ': at is home or target')
        if not (isinstance(p.get('plays'), int) and 1 <= p['plays'] <= 4): E.append(q + ': plays is 1 to 4')
        for k in ('first', 'last'):
            if p.get(k) not in ids: E.append('%s: %s picture %s is not in the pictures' % (q, k, p.get(k)))
        if not (isinstance(p.get('budget'), (int, float)) and .3 <= p['budget'] <= 4): E.append(q + ': seconds on screen 0.3 to 4')
        if p.get('reuse') is not None and p['reuse'] not in seen: E.append('%s: reuse must name an earlier part' % q)
        seen.add(pid)
    if slot in LIMIT:
        L = plan_length(plan)
        if L > LIMIT[slot]: W.append('planned length %.1f s is over the %s limit of %d s (a limit, nothing is cut)' % (L, SLOTW[slot], LIMIT[slot]))
    return E, W


# ---------------------------------------------------------------- the model path (Rewrite)
SYSTEM = """You write the PLAN of ONE battle animation for a family role-playing game: the parts list that is made into short videos, one video per part.
You get the animation's facts, the current plan (JSON) and TOM'S NOTE. Make the SMALLEST CHANGE that carries his note and keep everything it does not name.

Rules (all of them):
1. 1 to 6 parts. Each part is ONE action of one video, shown once. Two things to do is two parts. A part has: id (letters and numbers), action (plain words, 3 to 120 letters, an order like "Take the lollipop out of her pocket"), at ("home" or "target": at the monster), plays (1 to 4), first and last (picture ids), budget (seconds on screen, 0.3 to 4), and optionally reuse (the id of an earlier part whose video it plays again) and reverse (true: that video played backward).
2. A part may reuse an earlier part's video (a second hop, putting a thing away). Reuse is free; a new video costs money, so prefer reuse for a repeat.
3. Name hands by position only: "near hand" is the one closest to the viewer, "far hand" is the other. Never say left or right. Every picture that holds a thing names the hand (hand: near or far) and says what the other hand does (other_hand).
4. A thing that leaves the hand (thrown, passed, bounced) is drawn by the game: the part stops when it leaves the hand and never shows the thing in flight. Hits, effects, damage and freezes are the game's too, listed in "engine".
5. Pictures: "hero" is the standard picture of the character and always exists. A move holds at most ONE prop. Pictures are {id, who, holds, hand, other_hand}. First and last pictures of a part are usually the same; the take-out part starts on hero and ends on the prop picture.
6. The planned length is the sum of budget x plays (+0.4 s when any part is at the monster). The length is Basic 4 s, Skill 1 and Skill 2 5 s, Skill 3 and Skill 4 7 s, Capstone 10 s after its 1 s banner. Aim for it; a plan over it is a warning.
7. No dashes, no style words (16-bit, 32-bit, SNES, pixel art, retro, sprite), no sound, no camera moves.

Reply with JSON only: {"parts": [...], "pictures": [...], "engine": ["what the game draws, one line each"], "note": "one line to Tom: what changed, or what you could not do and why", "changed": "what you changed", "kept": "what you kept"}"""


def parse(txt):
    t = (txt or '').strip()
    if t.startswith('```'): t = t.strip('`'); t = t[t.find('{'):]
    return json.loads(t[t.find('{'):t.rfind('}') + 1])


def user_text(ctx, prior, note):
    facts = {k: ctx[k] for k in ('name', 'who', 'desc', 'target', 'hits', 'held', 'motion') if ctx.get(k) not in (None, '')}
    facts['slot'] = SLOTW.get(ctx.get('slot'), ctx.get('slot')); facts['limit_seconds'] = ctx.get('limit')
    return 'ANIMATION FACTS:\n%s\n\nCURRENT PLAN:\n%s\n\nTOM\'S NOTE:\n%s\n' % (json.dumps(facts, indent=1, ensure_ascii=False), json.dumps(prior, indent=1, ensure_ascii=False), note)


def model_plan(ask, ctx, prior, note):
    """One Rewrite. -> {ok, plan, why, warn, spent, tries, kept, changed}. A broken answer goes back once with the rules it broke."""
    user = user_text(ctx, prior, note); spent = 0.0; why = []
    for tries in (1, 2):
        txt, cost = ask(SYSTEM, user if tries == 1 else user + '\n\nYOUR LAST ANSWER BROKE THESE RULES. Fix only those and send the whole JSON again:\n- ' + '\n- '.join(why))
        spent += cost
        try: d = parse(txt)
        except Exception as ex: why = ['the reply was not the JSON asked for (%s)' % type(ex).__name__]; continue
        plan = {k: d.get(k) for k in ('parts', 'pictures', 'engine')}; plan['note'] = str(d.get('note') or '')[:240]
        E, W = check_plan(plan, ctx.get('slot'), ctx.get('hits'))
        if not E: return {'ok': True, 'plan': plan, 'why': [], 'warn': W, 'spent': round(spent, 5), 'tries': tries, 'kept': str(d.get('kept') or ''), 'changed': str(d.get('changed') or '')}
        why = E
    return {'ok': False, 'plan': None, 'why': why, 'warn': [], 'spent': round(spent, 5), 'tries': 2, 'kept': '', 'changed': ''}


def file_plan(anim_id, actions, root=ROOT, why=''):
    """The plan of a move whose file already has its parts (Just One Lick: Tom made the pictures and videos himself). The parts' ids, order, place, plays and seconds are
    READ from the file; only the words (`actions`: {part id: action}) and the pictures are given. The Build tab shows it as an approved plan, and the test keeps it in step with the file."""
    ctx = context(anim_id, root); A = (ctx['spec'].get('assembly') or {})
    parts = []; prev = 'hero'
    held = ctx.get('held'); pid = prop_id(held) if held else None
    for q in A.get('parts') or []:
        a = actions[q['id']]
        first = prev; last = actions.get('_last', {}).get(q['id'], first)
        part = {'id': q['id'], 'action': a, 'at': q.get('at', 'home'), 'plays': q.get('plays', 1), 'first': first, 'last': last, 'budget': q['budget']}
        if q.get('reverse'): part['reverse'] = True
        parts.append(part); prev = last
    pics = [{'id': 'hero', 'who': ctx['who'], 'hand': 'none', 'file': 'art/clips/start/%s-hero.png' % ctx['who']}]
    if held: pics.append({'id': pid, 'who': ctx['who'], 'holds': held, 'hand': 'near', 'other_hand': 'stays open and empty'})
    return {'rev': 1, 'source': 'file', 'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'note': why, 'plan': {'parts': parts, 'pictures': pics, 'engine': [], 'note': ''}}


def load_plans(root=ROOT):
    p = os.path.join(root, 'data', 'guide-plans.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'plans': {}}


def draft_all(ids=None, root=ROOT):
    """Free first drafts for every family move that has no plan yet (or the ids named). -> {id: entry}"""
    g = json.load(open(os.path.join(root, 'data', 'guide-anims.json'), encoding='utf-8'))['anims']
    have = load_plans(root)['plans']; out = {}
    for k, a in g.items():
        if not k.startswith('move:') or a.get('route') != 'wan': continue
        if ids and k not in ids: continue
        if k in have and not ids: continue
        ctx = context(k, root); pl = rule_plan(ctx); E, W = check_plan(pl, ctx['slot'], ctx['hits'])
        out[k] = {'rev': 1, 'source': 'rule-draft', 'at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'note': '', 'plan': pl, 'errors': E, 'warnings': W, 'length': plan_length(pl)}
    return out


# ---------------------------------------------------------------- the Action: Tom's Rewrite notes
def load_requests(root=ROOT):
    p = os.path.join(root, 'data', 'guide-plan-requests.json')
    return json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {'requests': []}


def run_requests(out, ask, model, cap_default=0.05, dry=False, root=ROOT, take=None, keep=None, rounds=20):
    """Works through the request list until it is empty. Each request {id, at, note, plan, cap}: `plan` is the plan on screen when Tom wrote the note.
    The answer goes to OUT/plan/<slug>.json: {id, at, note, ok, plan, why, warn, kept, changed, spent, model, done}. Nothing else is paid for."""
    total = 0.0
    os.makedirs(os.path.join(out, 'plan'), exist_ok=True)
    for rnd in range(rounds):
        if take: take(root)
        doc = load_requests(root); reqs = [r for r in doc.get('requests') or [] if r.get('id') and (r.get('note') or '').strip() and isinstance(r.get('plan'), dict)]
        say('round %d: %d plan request(s) found' % (rnd + 1, len(reqs)))
        if not reqs: break
        for r in sorted(reqs, key=lambda r: r.get('at') or ''):
            if dry: say('dry run: would rewrite the plan of', r['id']); continue
            cap = min(float(r.get('cap') or cap_default), 0.25); tried = {'spent': 0.0}
            def capped(system, user, _a=ask, _t=tried, _c=cap):
                if _t['spent'] >= _c: raise RuntimeError('this request reached its cap of $%.2f' % _c)
                t, c = _a(system, user); _t['spent'] += c; return t, c
            try: ctx = context(r['id'], root); res = model_plan(capped, ctx, r['plan'], r['note'])
            except Exception as ex: res = {'ok': False, 'plan': None, 'why': ['the model did not answer: %s' % str(ex)[:200]], 'warn': [], 'spent': round(tried['spent'], 5), 'tries': 0, 'kept': '', 'changed': ''}
            res.update({'id': r['id'], 'at': r.get('at'), 'note': r['note'], 'model': model, 'done': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())})
            if res.get('plan'): res['length'] = plan_length(res['plan'])
            total += res['spent']
            open(os.path.join(out, 'plan', slug_of(r['id']) + '.json'), 'w', encoding='utf-8').write(jdump(res))
            say('%s: %s, $%.4f' % (r['id'], 'ok' if res['ok'] else 'CHECK THIS ONE', res['spent']))
        if keep and not dry: keep(out)
        if dry or not take: break
    say('spent $%.4f' % total)
    return total


def main(argv):
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument('--draft', action='store_true'); ap.add_argument('--requests', action='store_true'); ap.add_argument('--ids', default='')
    ap.add_argument('--out', default=''); ap.add_argument('--model', default=''); ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args(argv)
    ids = {x.strip() for x in a.ids.split(',') if x.strip()} or None
    if a.draft:
        res = draft_all(ids); p = a.out or os.path.join(ROOT, 'data', 'guide-plans.json')
        doc = load_plans(); doc['plans'].update(res)
        open(p, 'w', encoding='utf-8').write(jdump(doc)); say('wrote %d plan(s) to %s' % (len(res), p))
        for k, e in res.items(): say('%-40s %d parts, %.1f s%s' % (k, len(e['plan']['parts']), e['length'], '  ERRORS: ' + '; '.join(e['errors']) if e['errors'] else ''))
        return 0
    if a.requests:
        import reconcile as R, vision, subprocess
        out = a.out or 'guidegen-out'
        if a.dry_run: run_requests(out, None, '', dry=True); return 0
        key = os.environ.get('XAI_API_KEY', '')
        if not key: raise SystemExit('Repo secret XAI_API_KEY is empty or missing.')
        base = os.environ.get('XAI_BASE', 'https://api.x.ai'); x = vision.Xai(key, base); model = R.pick_text_model(x.models(), a.model or None)['id']
        _, ask = R.xai_ask(key, base, model)
        import gqueue as Q
        def take(root):   # empty the list on main BEFORE paying (the same rule as guide-reconcile)
            R.refresh(root); doc = load_requests(root); ats = {r.get('at') for r in doc.get('requests') or []}
            if ats: Q.take('data/guide-plan-requests.json', ats, root, 'origin', 'guide: plan requests taken [skip ci]')
        def keep(o): subprocess.run([sys.executable, '-I', os.path.join(HERE, 'keep.py'), o, '--msg', 'guidegen: plan answers [skip ci]'], check=False)
        run_requests(out, ask, model, take=take, keep=keep); return 0
    ap.print_help(); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
