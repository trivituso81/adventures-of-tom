#!/usr/bin/env python3
"""partsflow2 test: python3 -I tools/guidegen/propfit_test.py
tools/guidegen/propfit.py: the prop picture prompt's four fields are filled from the plan by the tool, and a made or uploaded picture is set on the standard picture as ONE
piece (never redrawn, never stretched) with an exact magenta background. No network, no spend. Prints FAILS: []."""
import io, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'art-library'))
from PIL import Image, ImageDraw
import propfit, startpic
fails = []
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + ('' if ok else '  ' + str(detail)[:300]))
    if not ok: fails.append(name)
def png(im):
    b = io.BytesIO(); im.save(b, 'PNG'); return b.getvalue()
def fig(size, box, bg=(255, 0, 255), prop=None):
    im = Image.new('RGB', size, bg); d = ImageDraw.Draw(im)
    d.rectangle(box, fill=(60, 90, 40)); d.ellipse((box[0] + 40, box[1], box[2] - 40, box[1] + 120), fill=(200, 160, 120))
    if prop: d.rectangle(prop, fill=(250, 220, 40))
    return im
HERO = png(fig((848, 1264), (300, 150, 560, 1100)))

pic = {'who': 'rose', 'holds': 'a round swirl lollipop', 'hand': 'near', 'other_hand': 'stays open and empty'}
p = propfit.fill_prompt(pic)
check('P1 the four fields are filled from the plan: the prop, the hand, the other hand, the height', 'a round swirl lollipop' in p and 'near hand' in p and 'stays open and empty' in p and 'at chest height, in front of the body' in p, p[:400])
check('P2 no field is left unfilled', '{' not in p and '}' not in p, [x for x in p.split() if '{' in x])
check('P3 the hand is named by position, never left or right', ' left hand' not in p.lower() and ' right hand' not in p.lower(), p)
p2 = propfit.fill_prompt(dict(pic, who='tom', hand='far', height='at waist height'))
check('P4 a man is "he"/"his", the far hand and a given height are used', 'far hand' in p2 and 'at waist height' in p2 and ' his ' in p2.lower(), p2[:400])

big = png(fig((1016, 1520), (360, 180, 672, 1320), prop=(660, 600, 700, 700)))
out, rep = propfit.fit(big, HERO)
im = Image.open(io.BytesIO(out))
check('P5 the result has exactly the standard picture\'s size', im.size == (848, 1264), im.size)
check('P6 it was set as one piece (one scale for the whole picture, nothing redrawn)', rep['as_one_canvas'] is True and abs(rep['scale'] - 848 / 1016) < 0.01, rep)
m = startpic.measure(out)
check('P7 the background is exactly magenta and the measured checks pass', m['ok'], [c for c in m['checks'] if not c['ok']])
check('P8 the figure is the same height and stands on the same feet row as the standard picture', abs(rep['height_diff_pct']) < 3 and abs(rep['feet_row_diff']) < 12, rep)
paper = png(fig((848, 1264), (300, 150, 560, 1100), bg=(240, 230, 200)))
out2, rep2 = propfit.fit(paper, HERO)
check('P9 a paper-coloured background is made exactly magenta (a free step, no new picture)', startpic.measure(out2)['ok'] and rep2['bg_was_exact'] is False, rep2)
words = propfit.say_report(rep)
check('P10 the report is plain words, one line per thing done', isinstance(words, list) and words and all(isinstance(x, str) and x for x in words) and not any('—' in x for x in words), words)
print('\nFAILS:', fails); sys.exit(1 if fails else 0)
