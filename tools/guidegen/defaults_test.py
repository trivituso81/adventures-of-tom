#!/usr/bin/env python3
"""partsflow2 test: python3 -I tools/guidegen/defaults_test.py
data/guide-defaults.json (plan section 5a): the file is well formed, every default is a value its model accepts, the lookup order is part, move, character, defaults,
a bad value is named in plain words, and the prices match the table of section 5a. No network, no spend. Prints FAILS: []."""
import copy, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import defaults as D
fails = []
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(detail)[:300]))
    if not ok: fails.append(name)

doc = D.load()
check('D1 the file passes its own check', D.check_file(doc) == [], D.check_file(doc))
p, v = doc['defaults']['picture'], doc['defaults']['video']
check('D2 the picture defaults are Tom\'s own fal run: 2K, auto shape, png, safety 4, thinking medium', (p['resolution'], p['aspect_ratio'], p['output_format'], p['safety_tolerance'], p['thinking_level']) == ('2K', 'auto', 'png', '4', 'medium'), p)
check('D3 the video defaults are Wan 3.0 prime, 5 s, 720p, 9:16, no sound, expansion on', (v['endpoint'], v['duration'], v['resolution'], v['aspect_ratio'], v['audio'], v['enable_prompt_expansion']) == ('alibaba/wan-3.0-prime/image-to-video', 5, '720p', '9:16', False, True), v)
r = D.resolve('picture', doc=doc)
check('D4 with nothing set every value comes from the defaults', set(r['_from'].values()) == {'default'} and r['resolution'] == '2K', r)
d2 = copy.deepcopy(doc); d2['characters'] = {'rose': {'picture': {'resolution': '1K'}}}
r = D.resolve('picture', 'rose', None, None, d2)
check('D5 a character\'s value beats the default, field by field', r['resolution'] == '1K' and r['_from']['resolution'] == 'character' and r['thinking_level'] == 'medium' and r['_from']['thinking_level'] == 'default', r)
r = D.resolve('picture', 'rose', {'picture': {'resolution': '4K'}}, None, d2)
check('D6 a move\'s value beats the character\'s', r['resolution'] == '4K' and r['_from']['resolution'] == 'move', r)
r = D.resolve('video', 'rose', {'video': {'duration': 4}}, {'duration': 3}, d2)
check('D7 a part\'s value beats the move\'s', r['duration'] == 3 and r['_from']['duration'] == 'part', r)
check('D8 another person is not changed by rose\'s block', D.resolve('picture', 'grace', None, None, d2)['resolution'] == '2K')
check('D9 a value the model does not accept is named in plain words', any('resolution' in e for e in D.bad_values(doc['allowed'], 'picture', {'resolution': '8K'})), D.bad_values(doc['allowed'], 'picture', {'resolution': '8K'}))
check('D10 an unknown setting is an error', D.bad_values(doc['allowed'], 'picture', {'colour': 'red'}) != [])
check('D11 a video length outside 2 to 30 is an error, a whole number inside is fine', D.bad_values(doc['allowed'], 'video', {'duration': 31}) != [] and D.bad_values(doc['allowed'], 'video', {'duration': 7}) == [])
check('D12 true for a yes or no setting passes, the word "yes" does not', D.bad_values(doc['allowed'], 'video', {'audio': True}) == [] and D.bad_values(doc['allowed'], 'video', {'audio': 'yes'}) != [])
d3 = copy.deepcopy(doc); d3['defaults']['picture']['resolution'] = '8K'
check('D13 a bad default makes the file fail its check', any('resolution' in e for e in D.check_file(d3)))
d4 = copy.deepcopy(doc); del d4['defaults']['picture']['thinking_level']
check('D14 a missing default makes the file fail its check', any('thinking_level' in e for e in D.check_file(d4)))
d5 = copy.deepcopy(doc); d5['characters'] = {'rose': {'picture': {'resolution': '9K'}}}
check('D15 a bad character value makes the file fail its check', any('rose' in e for e in D.check_file(d5)))
t = doc['prices']['picture']
check('D16 one picture costs what fal publishes: $0.0613 at 2K medium (the default), $0.0415 at 1K, $0.1354 at 4K, more with high thinking', abs(D.picture_price(p, doc) - 0.0613) < 1e-9 and abs(D.picture_price({'resolution': '1K', 'thinking_level': 'medium'}, doc) - 0.0415) < 1e-9 and abs(D.picture_price({'resolution': '4K', 'thinking_level': 'medium'}, doc) - 0.1354) < 1e-9 and D.picture_price({'resolution': '2K', 'thinking_level': 'high'}, doc) > D.picture_price(p, doc), t)
check('D17 a 5 second video at the defaults has a price', D.video_price(v, doc) > 0, D.video_price(v, doc))
check('D18 partsflow3: the file holds the phone memory limit of a move (megabytes, measured) and the part checks read it', isinstance((doc.get('limits') or {}).get('move_memory_mb'), (int, float)) and 10 <= doc['limits']['move_memory_mb'] <= 100, doc.get('limits'))
print('\nFAILS:', fails); sys.exit(1 if fails else 0)
