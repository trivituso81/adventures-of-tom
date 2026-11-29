#!/usr/bin/env python3
"""idlestart1: a move's spec can turn Wan's prompt expansion off for its Battle Guide videos (body.expand false).
Fails when: a move with expand false is not sent with enable_prompt_expansion false; a move without the field is not left on; the saved draft does not win over
the live part; the spec check accepts anything but false; the template every Guide video copies (job tom-idle) is changed.
Usage: python3 -I tools/guidegen/expand_test.py   Prints FAILS: [] when all pass."""
import copy, json, os, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'guidegen')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'art-library')); sys.path.insert(0, os.path.join(ROOT, 'tools', 'movebench'))
import worker as W
fails = []
def check(n, ok, d=''):
    print(('ok   ' if ok else 'FAIL ') + n, '' if ok else d, flush=True)
    if not ok: fails.append(n)
def repo(specs):
    r = tempfile.mkdtemp(); os.makedirs(os.path.join(r, 'data', 'moves'))
    json.dump({'anims': {a: {'slug': a.replace(':', '-')} for a in specs}}, open(os.path.join(r, 'data', 'moves', 'index.json'), 'w'))
    for a, d in specs.items(): json.dump(dict({'v': 1, 'id': a}, **d), open(os.path.join(r, 'data', 'moves', a.replace(':', '-') + '.json'), 'w'))
    return r
base = json.load(open(os.path.join(ROOT, 'tools', 'art-library', 'wangen-jobs.json'), encoding='utf-8'))[W.VID_TEMPLATE]
check('E1 the template every Guide video copies keeps prompt expansion on', base['input'].get('enable_prompt_expansion') is True, base['input'])
r = repo({'body:x:idle': {'live': {'body': {'clip': 'x_idle', 'expand': False}}, 'draft': None},
          'body:x:hit': {'live': {'body': {'clip': 'x_hit'}}, 'draft': None},
          'body:x:dodge': {'live': {'body': {'expand': False}}, 'draft': {'body': {}}}})
job = W.apply_expand(copy.deepcopy(base), r, 'body:x:idle')
check('E2 a move with expand false is sent with prompt expansion off, every other setting the same', job['input']['enable_prompt_expansion'] is False and {k: v for k, v in job['input'].items() if k != 'enable_prompt_expansion'} == {k: v for k, v in base['input'].items() if k != 'enable_prompt_expansion'}, job['input'])
check('E3 the template itself is not changed by it', base['input']['enable_prompt_expansion'] is True)
check('E4 a move without the field keeps it on', W.apply_expand(copy.deepcopy(base), r, 'body:x:hit')['input']['enable_prompt_expansion'] is True)
check('E5 the saved draft wins over the live part', W.apply_expand(copy.deepcopy(base), r, 'body:x:dodge')['input']['enable_prompt_expansion'] is True)
check('E6 no anim id, or a move with no spec file, keeps it on', W.apply_expand(copy.deepcopy(base), r, None)['input']['enable_prompt_expansion'] is True and W.apply_expand(copy.deepcopy(base), r, 'body:y:idle')['input']['enable_prompt_expansion'] is True)
live = json.load(open(os.path.join(ROOT, 'data', 'moves', 'body-tom-idle.json'), encoding='utf-8'))
check('E7 Tom\'s idle spec turns it off (idle-history try 9)', W.apply_expand(copy.deepcopy(base), ROOT, 'body:tom:idle')['input']['enable_prompt_expansion'] is False, live.get('live'))
src = open(os.path.join(ROOT, 'tools', 'guidegen', 'worker.py'), encoding='utf-8').read()
check('E8 run_video applies it after the frame', src.index('apply_frame(job, self.repo') < src.index('apply_expand(job, self.repo'))
sch = open(os.path.join(ROOT, 'tools', 'movebench', 'schema.py'), encoding='utf-8').read()
check('E9 the spec check knows the field and allows only false', "'expand'" in sch and "b['expand'] is not False" in sch)
import specwrite
r2 = repo({'body:z:idle': {'rev': 1, 'live': {'body': {'clip': 'z_idle'}}, 'draft': None, 'finished': None, 'log': []}})
specwrite._bundle = lambda root: None
specwrite.set_expand(r2, 'body:z:idle', False); d = json.load(open(os.path.join(r2, 'data', 'moves', 'body-z-idle.json')))
ok1 = d['live']['body'] == {'clip': 'z_idle', 'expand': False} and d['rev'] == 2
specwrite.set_expand(r2, 'body:z:idle', True); d = json.load(open(os.path.join(r2, 'data', 'moves', 'body-z-idle.json')))
check('E10 set_expand writes false, and on removes the field, each a logged rev', ok1 and d['live']['body'] == {'clip': 'z_idle'} and d['rev'] == 3 and 'prompt expansion on' in d['log'][-1]['what'], d)
print('\nFAILS:', fails); sys.exit(1 if fails else 0)
