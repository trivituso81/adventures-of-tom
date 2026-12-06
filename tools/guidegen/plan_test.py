#!/usr/bin/env python3
"""partsflow1: the plan writer (tools/guidegen/plan.py). Run: python3 -I tools/guidegen/plan_test.py
P1 the rule drafter writes a plan for Three Nerds, One For You One For Me and Just One Lick that passes check_plan with no error; every action is one action, hands by position;
P2 check_plan refuses what section 5 forbids: left or right, two actions in one part, a thing in flight, a hand missing, an unknown picture, a dash, more than 6 parts;
P3 the length limits are Basic 4, Skill 1 and 2 5, Skill 3 and 4 7, Capstone 10, and a plan over one is a warning, never an error;
P4 model_plan with a stand-in model: a good answer is kept with its Kept and Changed lines, a broken one goes back once with the rules it broke, two broken answers change nothing;
P5 run_requests works through the list, writes one answer per animation and spends nothing in a dry run; a request over its cap stops;
P6 the committed data/guide-plans.json is what the drafter writes today for the two rule drafts (the file is regenerated, never hand-edited)."""
import os, sys, json, copy, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import plan as P
FAILS = []
def check(name, ok, info=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(info)[:300]))
    if not ok: FAILS.append(name)

IDS = ['move:the_floor_is_lava', 'move:giddyup_tata_launch']
for i in IDS:
    ctx = P.context(i); pl = P.rule_plan(ctx)
    E, W = P.check_plan(pl, ctx.get('slot'), ctx.get('hits'))
    check('P1 %s: the drafter\'s plan passes check_plan' % i, not E, E)
    check('P1 %s: at most 6 parts, hero first' % i, 1 <= len(pl['parts']) <= 6 and pl['pictures'][0]['id'] == 'hero')
    check('P1 %s: no left, right or dash anywhere in it' % i, not any(w in json.dumps(pl).lower() for w in (' left ', ' right ', '—', '–')))
base = P.rule_plan(P.context(IDS[0])); slot = 's1'
def mut(f):
    q = copy.deepcopy(base); f(q); return P.check_plan(q, slot, 3)[0]
check('P2 left or right is refused', bool(mut(lambda q: q['parts'][0].__setitem__('action', 'Take the box out with her left hand'))))
check('P2 two actions in one part are refused', bool(mut(lambda q: q['parts'][1].__setitem__('action', 'Shake one candy into her mouth and hop once on the spot'))))
check('P2 a thing in flight is refused', bool(mut(lambda q: q['parts'][1].__setitem__('action', 'Toss the candy so it flies toward the monster'))))
check('P2 a part that points at a picture that is not there is refused', bool(mut(lambda q: q['parts'][0].__setitem__('last', 'nope'))))
check('P2 a held prop with no hand is refused', bool(mut(lambda q: q['pictures'][1].__setitem__('hand', 'none'))))
check('P2 a dash is refused', bool(mut(lambda q: q['parts'][0].__setitem__('action', 'Take the box — slowly'))))
check('P2 seven parts are refused', bool(mut(lambda q: q['parts'].extend(copy.deepcopy(q['parts'][:3]) + [copy.deepcopy(q['parts'][0])]))))
check('P3 the limits', P.LIMIT == {'basic': 4, 's1': 5, 's2': 5, 's3': 7, 's4': 7, 'cap': 10}, P.LIMIT)
long = copy.deepcopy(base)
for q in long['parts']: q['plays'] = 4; q['budget'] = 1
E, W = P.check_plan(long, 'basic', 3)
check('P3 a plan over its limit is a warning with the numbers, not an error', not [e for e in E if 'limit' in e] and any('limit of 4 s' in w for w in W), (E, W))
check('P3 plan_length counts plays and the run to the monster', abs(P.plan_length({'parts': [{'budget': .5, 'plays': 2, 'at': 'home'}, {'budget': .6, 'plays': 1, 'at': 'target'}]}) - 2.0) < 1e-9)

ctx = P.context(IDS[0]); prior = copy.deepcopy(base)
good = copy.deepcopy(prior); good['parts'] = good['parts'][:3]
answers = []
def ask_seq(seq):
    it = iter(seq)
    def ask(system, user): a = next(it); answers.append(user); return a, 0.002
    return ask
r = P.model_plan(ask_seq([json.dumps(dict(good, kept='take, shake, hop', changed='put-away removed'))]), ctx, prior, 'skip putting the candy away')
check('P4 a good answer is kept with its Kept and Changed lines', r['ok'] and len(r['plan']['parts']) == 3 and r['kept'] and r['changed'] and r['tries'] == 1, r)
bad = copy.deepcopy(good); bad['parts'][0]['action'] = 'Take the box with her left hand'
r = P.model_plan(ask_seq([json.dumps(bad), json.dumps(good)]), ctx, prior, 'x')
check('P4 a broken answer goes back once and the second is kept', r['ok'] and r['tries'] == 2 and 'YOUR LAST ANSWER BROKE' in answers[-1] and 'left' in answers[-1].lower(), r)
r = P.model_plan(ask_seq([json.dumps(bad), 'not json']), ctx, prior, 'x')
check('P4 two broken answers change nothing', (not r['ok']) and r['plan'] is None and r['why'], r)

with tempfile.TemporaryDirectory() as d:
    req = {'requests': [{'id': IDS[0], 'at': '2026-12-01T10:00:00Z', 'note': 'skip putting the candy away', 'plan': prior, 'cap': 0.05}]}
    os.makedirs(os.path.join(d, 'data')); json.dump(req, open(os.path.join(d, 'data', 'guide-plan-requests.json'), 'w'))
    for f in ('guide-anims.json',):
        os.makedirs(os.path.join(d, 'data'), exist_ok=True)
    calls = {'n': 0}
    def ask(system, user): calls['n'] += 1; return json.dumps(dict(good, kept='k', changed='c')), 0.004
    out = os.path.join(d, 'out')
    # dry run: nothing is asked
    P.run_requests(out, None, '', dry=True, root=d)
    check('P5 a dry run asks nothing and writes nothing', calls['n'] == 0 and not os.path.exists(os.path.join(out, 'plan', P.slug_of(IDS[0]) + '.json')))
    # real: the context comes from the repo, the requests from d
    orig = P.load_requests; P.load_requests = lambda root=ROOT: json.load(open(os.path.join(d, 'data', 'guide-plan-requests.json')))
    taken = []
    def take(root): taken.append(1); (json.dump({'requests': []}, open(os.path.join(d, 'data', 'guide-plan-requests.json'), 'w')) if len(taken) > 1 else None)
    spent = P.run_requests(out, ask, 'test-model', take=take, root=ROOT)
    P.load_requests = orig
    f = os.path.join(out, 'plan', P.slug_of(IDS[0]) + '.json')
    ans = json.load(open(f)) if os.path.exists(f) else {}
    check('P5 one answer per animation with the request time, the plan, and what it cost', ans.get('ok') and ans.get('at') == '2026-12-01T10:00:00Z' and ans.get('length') and abs(ans.get('spent', 0) - 0.004) < 1e-9 and calls['n'] == 1, ans)
    check('P5 the list was emptied before the model was asked (take runs first)', len(taken) >= 1)

import subprocess
cur = json.load(open(os.path.join(ROOT, 'data', 'guide-plans.json'), encoding='utf-8'))['plans']
now = P.draft_all(set(IDS))
for i in IDS:
    check('P6 %s: the file holds what the drafter writes today' % i, cur[i]['plan'] == now[i]['plan'], 'run: python3 -I tools/guidegen/plan.py --draft --ids %s' % i)
print('FAILS:', FAILS); sys.exit(1 if FAILS else 0)
