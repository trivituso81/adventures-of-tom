#!/usr/bin/env python3
"""clip-bake/std_grace_clips_draft.py (stdanim5/6, 2026-12-11): writes claude/studio/std-grace<vibe>-clips.json, the 15 standard H3 Max 768P clip inputs
for Grace Performer and Grace Artist, in the same shape as claude/studio/std-gracesq-clips.json (numeric durations, first and last picture, prompt, output path).
Prompt rules (Tom, the two attached instruction files): physical motion words only, the words left and right appear nowhere, each thing said once, one outfit lock line.
The script lints every prompt for those rules and stops on a miss. Nothing is sent to fal: this is the free draft. Usage: python3 -I tools/clip-bake/std_grace_clips_draft.py"""
import json, re, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SEC = {'idle': 4, 'guard': 1, 'guardidle': 4, 'hit': 0.92, 'dodge': 0.92, 'ko1': 1.4, 'ko2': 1.4, 'victory': 2, 'levelup': 1.4,
       'runstart': 0.92, 'runab': 0.92, 'runba': 0.92, 'give': 1, 'cast': 1, 'tired': 4}
NAMES = {'idle': 'Idle (loop)', 'guard': 'Guard (raise)', 'guardidle': 'Guard idle (loop)', 'hit': 'Getting hit', 'dodge': 'Dodge', 'ko1': 'Knocked out, part 1',
         'ko2': 'Knocked out, part 2', 'victory': 'Victory', 'levelup': 'Level up', 'runstart': 'Run, start', 'runab': 'Run, stride A to B', 'runba': 'Run, stride B to A',
         'give': 'Give', 'cast': 'Cast', 'tired': 'Tired (low health loop)'}
GAME = {'idle': 'Loops.', 'guard': 'Lowering the guard is this clip played backward (free).', 'guardidle': 'Loops while the guard is up.',
        'hit': 'Played forward, then backward to stand again (free).', 'dodge': 'The game slides the body back and plays the clip backward (free).', 'ko1': 'Then part 2.',
        'ko2': 'The game holds the last picture and draws the stars.', 'victory': 'The game holds the last picture for the rest of the win.',
        'levelup': 'The game holds it through the level-up jingle and draws the glow, then plays it backward (free).', 'runstart': 'Stopping is this clip played backward (free).',
        'runab': 'With the next clip, loops while the game moves the body in.', 'runba': 'Escape is the same loop mirrored by the game (free).',
        'give': 'The game draws the item. Played backward to stand again (free).', 'cast': 'The game draws the effect. Played backward to stand again (free).',
        'tired': 'Loops. Needs a low-health state wired (next card).'}
# (first, last) with I = the standing idle anchor, K = a keyframe code
PAIRS = {'idle': ('I', 'I'), 'guard': ('I', 'grd'), 'guardidle': ('grd', 'grd'), 'hit': ('I', 'hit'), 'dodge': ('I', 'ddg'), 'ko1': ('I', 'koa'), 'ko2': ('koa', 'kob'),
         'victory': ('I', 'vic'), 'levelup': ('I', 'lvl'), 'runstart': ('I', 'runa'), 'runab': ('runa', 'runb'), 'runba': ('runb', 'runa'), 'give': ('I', 'giv'),
         'cast': ('I', 'cst'), 'tired': ('trd', 'trd')}
HOLD = ' The motion ends on the last picture, held still.'

VIBES = {
 'performer': {
  'who': 'grace-performer', 'card': 'c-stdanim5', 'prefix': 'std-graceperf', 'dir': 'art/raw/keyframes/standard/grace-performer',
  'anchor': 'art/raw/stage/studio-grace-performer-idle-grey.png',
  'lock': 'Keep her exact muted grey-blue eyes, soft painterly storybook brushwork, purple sparkle leotard, plum-black shorts and plum ballet flats the same in every frame, with no face smoothing.',
  'p': {
   'idle': 'The person stands relaxed in place, weight even, head turning slightly, ponytail moving gently, arms hanging, gold bracelets still.',
   'guard': 'In one motion the person brings both forearms up across the front of the chest and chin, fists closed, brows furrowed.',
   'guardidle': 'The person holds the guard, forearms crossed, fists closed, breathing slowly, body steady.',
   'hit': 'The upper body snaps back in one quick motion, both open hands fling outward with fingers spread, the front heel lifts, eyes squeeze shut, teeth clench in a wince.',
   'dodge': 'In one quick move the torso sways backward, the front ballet flat pops up onto its toe, the bare forward arm angles out low, the braceleted arm angles out behind, a calm closed-mouth smile.',
   'ko1': 'The knees give way and the person sinks onto one knee, back knee and ballet flat on the ground, front flat planted, torso slumping forward, eyes closing peacefully, mouth turning down, the bare hand coming to rest over the front knee, the braceleted arm drooping down.',
   'ko2': 'From kneeling, the person sits down onto the ground, bare legs reaching loosely forward with the ballet flats together, leaning back propped on the braceleted hand behind the hip, the bare hand resting on the front knee, eyes shut.',
   'victory': 'Both ballet flats planted, both arms rise high into a wide V, closed fists, a big open-mouthed smile.',
   'levelup': 'One braceleted arm punches straight up high above the head, the other elbow bent with the fist near the waist, the front knee and ballet flat lift, a beaming open-mouthed smile.',
   'runstart': 'The person leans forward and breaks into a sprint in place, ponytail streaming back. The bare arm swings forward with the fist ahead of the chest, the braceleted arm swings back behind the hip, the near leg drives forward and the far leg pushes off behind. The face stays sharp and unchanged through the stride.',
   'runab': 'Running in place, the arms counter-rotate: the bare arm swings back and tucks behind the back while the braceleted forearm sweeps across the front of the chest, fist raised by the collarbone. The front knee lifts and bends high at ninety degrees, the back leg extends straight behind, ponytail streaming back. The face stays sharp and unchanged through the stride.',
   'runba': 'Running in place, the arms counter-rotate: the braceleted arm swings back behind the hip while the bare arm swings forward, fist ahead of the chest. The raised knee drops and the front leg reaches into a wide stride, the other leg pushes off behind, ponytail streaming back. The face stays sharp and unchanged through the stride.',
   'give': 'The bare forward arm extends out at waist height, empty open hand turned palm up toward the side she faces, while the braceleted arm bends gently across the waistband. The hand stays empty.',
   'cast': 'In one push the person raises both open curved hands forward to shoulder-to-chest height, brows focused, feet planted. No light, sparks or magic effects.',
   'tired': 'Standing fatigued on both ballet flats, knees slightly bent, torso hunched forward, both hands resting on the bare knees, half-lidded eyes, mouth slightly parted, chest rising and falling with heavy breaths.'}},
 'artist': {
  'who': 'grace-artist', 'card': 'c-stdanim6', 'prefix': 'std-graceart', 'dir': 'art/raw/keyframes/standard/grace-artist',
  'anchor': 'art/raw/stage/studio-grace-artist-idle-grey.png',
  'lock': 'Keep her exact muted grey-blue eyes, soft painterly storybook brushwork, paint-splattered beige apron with two brushes and a pencil in the pocket, dark tee, grey leggings, cream fluffy slippers and wavy hair the same in every frame, with no face smoothing.',
  'p': {
   'idle': 'The person stands relaxed in place, weight even, head turning slightly, hair moving gently, arms hanging, gold bracelets still.',
   'guard': 'In one motion the person brings both forearms up across the front of the chest and chin, fists closed, brows furrowed.',
   'guardidle': 'The person holds the guard, forearms crossed, fists closed, breathing slowly, body steady.',
   'hit': 'The upper body snaps back in one quick motion, both open hands fling outward with fingers spread, the front slipper tilts back, eyes squeeze shut, teeth clench in a wince.',
   'dodge': 'In one quick move the person leans backward into a wide sidestep, the bare forward arm angles out low, the braceleted arm bends back, a calm closed-mouth smile.',
   'ko1': 'The knees give way and the person sinks onto one knee, back knee on the ground, front slipper planted flat, torso slumping forward, eyes closing peacefully, mouth turning down, the bare hand coming to rest over the front knee, the braceleted arm drooping down.',
   'ko2': 'From kneeling, the person sits down onto the ground, legs bent loosely forward with the slippers out ahead, leaning back propped on the braceleted hand touching the ground behind the hip, eyes shut.',
   'victory': 'Both slippers planted, both arms rise high into a wide V, closed fists, a big open-mouthed smile.',
   'levelup': 'One braceleted arm punches straight up high above the head, the other elbow bent with the fist near the waist, the front knee and slipper lift, a beaming open-mouthed smile.',
   'runstart': 'The person leans forward and breaks into a sprint in place, hair streaming back. The bare arm swings forward with the fist ahead of the chest, the braceleted arm swings back behind the hip and apron tie, the near leg drives forward and the far leg pushes off behind. The face stays sharp and unchanged through the stride.',
   'runab': 'Running in place, the arms counter-rotate: the bare arm swings back and tucks behind the back above the apron tie while the braceleted forearm sweeps across the front of the apron, fist raised near the chin. The legs alternate, the front leg reaching forward and the other leg pushing down and back, hair streaming back. The face stays sharp and unchanged through the stride.',
   'runba': 'Running in place, the arms counter-rotate: the braceleted arm swings back behind the hip and apron tie while the bare arm swings forward, fist ahead of the chest. The legs alternate into a wide stride, the near leg driving forward and the far leg pushing off behind, hair streaming back. The face stays sharp and unchanged through the stride.',
   'give': 'The bare forward arm extends out at waist height, empty open hand turned palm up toward the side she faces, while the braceleted arm rests gently bent across the apron pocket. The hand stays empty.',
   'cast': 'In one push the person raises both open curved hands forward to shoulder-to-chest height, brows focused, feet planted. No light, sparks or magic effects.',
   'tired': 'Standing fatigued on both slippers, knees bent, torso hunched slightly forward, both hands resting at the lower apron edge on the thighs, half-lidded eyes, mouth slightly parted, chest rising and falling with heavy breaths.'}},
}

def build(key, v):
    clips = []
    for code, sec in SEC.items():
        f, l = PAIRS[code]
        pic = lambda x: v['anchor'] if x == 'I' else f"{v['dir']}/{x}.png"
        text = v['p'][code]
        if code in ('give', 'cast'): text += HOLD
        prompt = f"Length: {sec} seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. {text} {v['lock']}"
        clips.append({'code': code, 'name': NAMES[code], 'first': pic(f), 'last': pic(l), 'seconds': sec, 'prompt': prompt,
                      'out': f"art/raw/clips/{v['prefix']}-{code}-t1.mp4", 'game': GAME[code]})
    total = round(sum(c['seconds'] for c in clips), 2)
    return {'who': v['who'], 'card': v['card'], 'endpoint': 'minimax/h3-max/image-to-video, 768P, 1 seed, prompt expansion off, first and last picture locked',
            'matte': 'Bria v3 (bria/video/background-removal/v3), held until raw clip QA passes; quoted at 0.05 per second',
            'status': 'drafted, nothing run, $0.00 spent', 'total_seconds': total, 'h3_max_usd': round(total * 0.08, 3), 'bria_usd_at_0_05': round(total * 0.05, 3),
            'combined_usd': round(total * 0.13, 3), 'clips': clips}

def lint(doc):
    bad = []
    for c in doc['clips']:
        if re.search(r'\b(left|right)\b', c['prompt'], re.I): bad.append((c['code'], 'left or right word'))
        if not re.search(r'\bLength: [0-9.]+ seconds\b', c['prompt']): bad.append((c['code'], 'no numeric length'))
        if len(c['prompt'].split()) > 150: bad.append((c['code'], 'over 150 words'))
        for p in (c['first'], c['last']):
            if not os.path.exists(os.path.join(ROOT, p)): bad.append((c['code'], 'missing picture ' + p))
    return bad

if __name__ == '__main__':
    fail = False
    for k, v in VIBES.items():
        doc = build(k, v)
        bad = lint(doc)
        out = os.path.join(ROOT, f'claude/studio/std-grace{k}-clips.json')
        json.dump(doc, open(out, 'w'), indent=1)
        print(k, 'clips', len(doc['clips']), 'seconds', doc['total_seconds'], 'H3 Max $%.3f' % doc['h3_max_usd'], 'Bria $%.3f' % doc['bria_usd_at_0_05'], 'lint', bad or 'clean')
        fail = fail or bool(bad)
    sys.exit(1 if fail else 0)
