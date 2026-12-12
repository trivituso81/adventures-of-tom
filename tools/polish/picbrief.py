#!/usr/bin/env python3
"""The critic's packet for one studio picture (polish-loop.md 5a step 2, Tom's eye E73; polish6check2o).

  python3 -I tools/polish/picbrief.py --pic <fitted.png> --id cb-P --move "Cartridge Blow" \
      --words "<what the picture must show, from the sheet>" --tom "<Tom's exact words for this move>" \
      [--failed a.png b.png ...] [--passed c.png ...] [--anchor art/raw/stage/studio-tom-idle-grey.png] --out DIR

Run piccheck.py first (a FAIL there never reaches a critic). Writes DIR/brief.md, DIR/eye.md (every line of
Tom's eye as a yes or no question), copies the pictures in, and leaves DIR/card.json for the critic to fill.
The critic is started fresh with: "Read <DIR>/brief.md and do exactly what it says. Reply with the path only."
Two critics, each its own packet copy (DIR/c1, DIR/c2); both must PASS.
"""
import argparse, json, os, shutil, subprocess, sys

LINES = [
    ('P1', 'Same man as the grey anchor: face, head size against his body, hair, beard, outfit, shoes, painted look.'),
    ('P2', 'Face natural and warm, the way a real person makes it; readable at phone size; never cartoonish, manic, sly or scary (E65, E54). Never judge which way the eyes point (E78). Surprise sits between plain and staring: brows up a little, eyes slightly wider than normal with a thin line of white above the irises, never staring with white all round (E79).'),
    ('P3', 'The prop is the real object a player knows at a glance, original label art, no copied brand words (E67, E72).'),
    ('P4', 'The prop is a size a person holds in the hands, oversized only a little (E66).'),
    ('P5', 'The prop is held and used the real way the words say (E68, E71).'),
    ('P6', 'Hands, arms and legs natural: right number of fingers, joints that bend the real way, nothing growing out of a prop (E21).'),
    ('P7', 'Clean: no ghost, halo, seam, smudge, pasted look, stray shadow or second copy of anything (E13).'),
    ('P8', 'The picture shows what the words for it say, read from the whole picture at phone size.'),
]

ap = argparse.ArgumentParser()
ap.add_argument('--pic', required=True)
ap.add_argument('--id', required=True)
ap.add_argument('--move', required=True)
ap.add_argument('--words', required=True)
ap.add_argument('--tom', required=True)
ap.add_argument('--failed', nargs='*', default=[])
ap.add_argument('--passed', nargs='*', default=[])
ap.add_argument('--anchor', default='art/raw/stage/studio-tom-idle-grey.png')
ap.add_argument('--out', required=True)
ap.add_argument('--feet', default='1102')
a = ap.parse_args()

here = os.path.dirname(os.path.abspath(__file__))
os.makedirs(a.out, exist_ok=True)
r = subprocess.run([sys.executable, '-I', os.path.join(here, 'piccheck.py'), a.pic, '--anchor', a.anchor, '--out', a.out, '--feet', a.feet],
                   capture_output=True, text=True)
print(r.stdout.strip())
if r.returncode:
    sys.exit('piccheck FAIL: fix the picture before any critic sees it')
shutil.copy(a.anchor, os.path.join(a.out, 'anchor.png'))
def copies(lst, tag):
    out = []
    for i, f in enumerate(lst, 1):
        n = '%s%d%s' % (tag, i, os.path.splitext(f)[1])
        shutil.copy(f, os.path.join(a.out, n)); out.append(n)
    return out
failed = copies(a.failed, 'failed')
passed = copies(a.passed, 'passed')

d = json.load(open(os.path.join(here, 'toms-eye.json')))
rules = d if isinstance(d, list) else d.get('rules', [])
with open(os.path.join(a.out, 'eye.md'), 'w') as f:
    f.write('# Tom\'s eye: every note Tom has given, as a rule\n\nAnswer each as yes (the picture keeps it), no (it breaks it) or n/a (it cannot apply to a still picture or to this move).\n\n')
    for x in rules:
        f.write('- %s: %s\n' % (x['id'], x['rule']))

card = {'id': a.id, 'saw_full': '', 'saw_zoom': '', 'eye_no': [], 'lines': {k: {'score': None, 'why': ''} for k, _ in LINES},
        'verdict': '', 'fix': ''}
json.dump(card, open(os.path.join(a.out, 'card.json'), 'w'), indent=1)

lines = '\n'.join('| %s | %s |' % l for l in LINES)
brief = f"""# Critic brief: one picture, {a.move} ({a.id})

You are a fresh critic. You have not seen how this picture was planned or made, and you owe its maker nothing. Judge only what you see. Tom, who owns the game, has failed earlier versions; your job is to stop a bad picture before it reaches him.

The picture is of Tom, a hand-painted caricature (big head, slim body) in a warm painted look, on flat grey. A video model will later move him from this picture to the next, so the pose, face and prop must already be right.

## Look in this order (do not skip, do not reorder)

1. Open `full.png`: the WHOLE picture at the size Tom sees it on his phone. Write in `saw_full` what a person sees at a glance: what he is doing, his face, what he holds. If the action reads as something else (kissing, hugging, looking at the back of a thing), say so plainly.
2. Open `zoom.png` (the upper body, larger). Write in `saw_zoom` what you see literally: head angle, brows, eyes, mouth, each hand (name them "the wristwatch hand" and "the other hand"), the prop (what it is, its size against his body, which way each end faces), anything odd.
3. Open `anchor.png`: the same man standing, the reference for face, head size, outfit and look.
4. Earlier versions of this picture that FAILED: {', '.join(failed) or 'none'}. Do not pass a picture that repeats their fault.
5. Pictures of this move that already passed: {', '.join(passed) or 'none'}. A prop must be the same object in every picture of one move.
6. Read `eye.md` and list in `eye_no` the id of every rule the picture breaks (only the noes).

## What this picture must show (from the approved sheet)

{a.words}

## Tom's own words about this move

{a.tom}

## Score each line 0 to 10 (7 or more means it can be used as it is)

| Line | What |
|---|---|
{lines}

`verdict` is PASS only when every line is 7 or more and `eye_no` is empty; otherwise FAIL, and `fix` is the ONE smallest change that would fix the lowest line. Write each `why` as what is literally in the picture, not a feeling.

Fill `card.json` in this folder and write it as `card-filled.json` beside it. Reply with that path only.
"""
open(os.path.join(a.out, 'brief.md'), 'w').write(brief)
print('packet', a.out)
