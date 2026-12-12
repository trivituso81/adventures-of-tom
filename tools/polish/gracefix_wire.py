#!/usr/bin/env python3
"""tools/polish/gracefix_wire.py (gracefix1, card c-gracefix1, 2026-12-11): Tom's QA list on Grace's moves, the parts that cost nothing.
Writes the live sections of data/moves/move-*.json for Safety-Scissor Trim, Open-String Violin Screech, Sticker-Book Collage Bomb, Bedazzle-Gun Glue Trap,
Masterpiece Portrait Makeover, Jazz-Hands Cartwheel, Five-Six-Seven-Eight!, Hip-Hop Isolation Pop and Good-Scrunchie Pirouette. Then run
`python3 -I tools/movebench/bundle.py` to rebuild data/move-specs.js.
Rules this applies (Tom 12-11, also recorded as eye rules E79 and E80):
  E80  the line starts with the attack (the part that holds the pose with the mouth swap begins within 0.3 s of the hit), and the game-drawn effects run on through the whole line,
       not only up to the hit: more of the move's seconds are attack effects.
  E81  a mover who goes to the monster does it in the move's own motion (a cartwheel crosses the field cartwheeling; scissors walk up with the reach), never a pop in.
Idempotent: it sets whole step lists it owns (every step it adds has id starting 'gf_') and removes the earlier ones first."""
import json, os, sys, copy
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NOW = '2026-12-12T05:30:00Z'


def load(n):
    p = os.path.join(ROOT, 'data', 'moves', 'move-%s.json' % n)
    return p, json.load(open(p, encoding='utf-8'))


def save(p, d, what):
    L = d['live']; d['rev'] = d['rev'] + 1
    d.setdefault('log', []).append({'rev': d['rev'], 'at': NOW, 'by': 'claude', 'what': what})
    json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); open(p, 'a').write('\n')


def part(A, pid): return next(x for x in A['parts'] if x['id'] == pid)


def steps(A): return A['stage']['steps']


def drop(A, pred):
    A['stage']['steps'] = [s for s in steps(A) if not pred(s)]


def own(s): return str(s.get('id', '')).startswith('gf_')


def step_at(A, at, do, **kw):
    s = {'at': at, 'do': do}; s.update(kw); steps(A).append(s); return s


def retime_say(A, kind, at):
    for s in steps(A):
        if s['do'] == 'say' and s.get('kind') == kind: s['at'] = at; return
    raise SystemExit('no say ' + kind)


def mark_talk(A):
    t = part(A, 'talk'); t.setdefault('marks', {})['go'] = {'f': 0.0}


# ---------------------------------------------------------------- Safety-Scissor Trim
def sst():
    p, d = load('safety-scissor-trim'); A = d['live']['assembly']; drop(A, own)
    part(A, 'close')['speed'] = 6.0            # B to C closes in 0.06 s: the line begins right after the third snip (was 0.4 s of waiting)
    mark_talk(A)
    step_at(A, 0.0, 'stepout', px=190, **{'in': 0.5}, id='gf_in')   # she walks up to the monster with the scissors coming out (Tom: "she should approach the enemy")
    # the line starts with the last snip; the effects go on through the whole line
    retime_say(A, 'safety_scissor_trim', 'talk.go')
    for i, (t, dy, dx) in enumerate(((2.05, -22, -16), (2.35, 14, 18), (2.65, -4, -2), (2.95, 22, 12))):
        step_at(A, t, 'pop', asset='grace/sst_snip', on='target', dy=dy, dx=dx, id='gf_pop%d' % i)
        step_at(A, t, 'sfx', sfx='pickup', id='gf_sfx%d' % i)
        step_at(A, t + .04, 'paint', fx='detonation-pops', on='target', h=0.22, dur=0.35, tint='#ffd34d', dx=dx * 2, dy=dy, id='gf_pt%d' % i)
    step_at(A, 3.4, 'stepout', px=0, **{'in': 0.5}, id='gf_out')
    save(p, d, 'gracefix1: she steps up to the monster, the line starts at the last snip and four more snips and sparks run through it (Tom 12-11 QA)')


# ---------------------------------------------------------------- Open-String Violin Screech
def ovs():
    p, d = load('open-string-violin-screech'); A = d['live']['assembly']; drop(A, own)
    part(A, 'holdb')['speed'] = 1.0            # the held screech is one half second, not a one second wait
    mark_talk(A)
    retime_say(A, 'open_strings', 'talk.go')
    # an amateur violin plays under the draw and the held screech (ElevenLabs sound 'violinScreech', data/sfx-clips.js; the synthesized squeak plays until its file is made)
    step_at(A, 0.62, 'sfx', sfx='violinScreech', id='gf_violin')
    save(p, d, 'gracefix1: the amateur violin sound (violinScreech) plays from the draw and the line starts when the held screech ends (Tom 12-11 QA)')


# ---------------------------------------------------------------- Sticker-Book Collage Bomb
def scb():
    p, d = load('sticker-book-collage-bomb'); A = d['live']['assembly']; drop(A, own)
    part(A, 'heldb')['speed'] = 1.0            # the held thrust is the clip's own half second (was stretched to 1.5 s)
    part(A, 'talk')['lipsync']['hold'] = 3.4   # she holds the pose while the stickers go on landing
    mark_talk(A)
    retime_say(A, 'sticker_book_collage_bomb', 'talk.go')
    # the first flights leave with the thrust; later flights, pops and thumps keep landing through the whole line
    drop(A, lambda s: s['do'] in ('pop',) and s.get('asset', '').startswith('grace/scb_'))
    drop(A, lambda s: s['do'] == 'sfx' and s['at'] in (1.85, 2.6))
    k = 0
    for t in (1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0, 3.25):
        asset = 'grace/scb_googly' if k % 2 == 0 else 'grace/scb_star'
        step_at(A, t, 'fly', asset=asset, **{'from': 'book', 'to': 'target'}, dur=0.34, dy=(-18, 10, -6, 16, -12, 6)[k % 6], id='gf_fly%d' % k)
        step_at(A, t + .34, 'pop', asset=asset, on='each_target', dx=(-36, 36, 0, -20, 24)[k % 5], dy=(36, 40, 30, 44, 34)[k % 5], hold=0.9, fade=0.4, id='gf_pop%d' % k)
        step_at(A, t + .34, 'sfx', sfx='splat' if k % 3 == 0 else 'bump', id='gf_sfx%d' % k)
        k += 1
    save(p, d, 'gracefix1: the line starts with the thrust, not after it, and stickers keep flying and landing through the whole line (Tom 12-11 QA)')


# ---------------------------------------------------------------- Bedazzle-Gun Glue Trap
def bgt():
    p, d = load('bedazzle-gun-glue-trap'); A = d['live']['assembly']; drop(A, own)
    A['stage'].setdefault('anchors', {})['nozzle'] = [26, 34]
    # a stream of glue leaves the nozzle and lands in a line from the monsters back toward her; the glue line then settles under it
    for k, dx in enumerate((8, 56, 104, 152, 200, 248, 296, 344)):
        t = 0.78 + k * 0.1
        step_at(A, t, 'fly', asset='grace/bgt_glue', **{'from': 'nozzle', 'to': 'foes_floor'}, arc=40 + 6 * (k % 3), dur=0.32, scale=0.16, dx=dx, id='gf_glob%d' % k)
        step_at(A, t, 'sfx', sfx='glueSquirt' if k % 2 == 0 else 'vapor', id='gf_sq%d' % k)
    for s in steps(A):   # the long glue line (a roll that grew from a small shape at her feet) now fades in on the landing line, same place and size
        if s['do'] == 'roll' and s.get('asset') in ('grace/bgt_glue', 'grace/bgt_shadow'):
            ks = s['keys']; full_sx = ks[1]['sx']; end_a = ks[1]['a']
            for q in ks[:2]: q['sx'] = full_sx; q['x'] = '118%'
            ks[0]['a'] = 0.0; ks[1]['t'] = 1.5; ks[1]['ease'] = 'in'; ks[1]['a'] = end_a
            s['at'] = 0.7
    save(p, d, 'gracefix1: a stream of glue leaves the nozzle and lands along the floor before the glue line settles on it (Tom 12-11 QA)')


# ---------------------------------------------------------------- Masterpiece Portrait Makeover
def mpm():
    p, d = load('masterpiece-portrait-makeover'); A = d['live']['assembly']; drop(A, own)
    for s in steps(A):   # the easel faces Grace, not the monster
        if s['do'] == 'roll' and s.get('asset', '').startswith('grace/mpm_') and s['asset'] != 'grace/mpm_glitter': s['flip'] = True
    # a capstone finish: the portrait lands, the screen goes white for two frames, paint and glitter burst over every monster, confetti rains and gold rises
    t = 5.5
    step_at(A, t, 'sprinkles', n=110, dur=1.7, id='gf_spr')
    step_at(A, t + .3, 'sprinkles', n=50, dur=1.6, embers=True, cx=300, spread=200, y0=240, rise=190, id='gf_ember')
    step_at(A, 5.8, 'impact', frames=2, style='white', id='gf_imp')
    step_at(A, 5.9, 'paint', fx='drench-splash', on='each_foe', h=0.9, dur=0.8, tint='#ff7ac8', id='gf_drench1')
    step_at(A, 6.05, 'paint', fx='drench-splash', on='each_foe', h=0.7, dur=0.8, tint='#5ee0d6', dx=-30, dy=-20, id='gf_drench2')
    step_at(A, 6.2, 'paint', fx='drench-splash', on='each_foe', h=0.6, dur=0.8, tint='#ffd34d', dx=34, dy=-34, id='gf_drench3')
    step_at(A, 6.0, 'paint', fx='razzle-arc', on='each_foe', h=0.9, dur=0.6, id='gf_arc')
    step_at(A, 6.3, 'sfx', sfx='whoosh', id='gf_w1')
    step_at(A, 6.5, 'sfx', sfx='fanfare', id='gf_fan')
    step_at(A, 6.6, 'shake', dur=0.5, id='gf_shake')
    step_at(A, 6.8, 'glow', on='each_foe', color='#ff8fd0', dur=1.2, id='gf_glow')
    for s in steps(A):
        if s['do'] == 'punch' and s['at'] == 5.8: s['zoom'] = 1.28; s['hold'] = 0.9
    save(p, d, 'gracefix1: the easel is flipped to face Grace and the finish is bigger: white flash, three paint splashes and an arc on every monster, confetti and rising gold (Tom 12-11 QA)')


# ---------------------------------------------------------------- Jazz-Hands Cartwheel
def jhc():
    p, d = load('jazz-hands-cartwheel'); L = d['live']; A = L['assembly']; drop(A, own)
    for q in A['parts']: q['at'] = 'home'
    A['timing'].update({'approach': 'stay', 'approachSec': 0, 'returnSec': 0})
    A['timing'].pop('reachTall', None)
    # she cartwheels across the field (the launch, apex, exit and land clips play while she slides), then stands at the monster for the line and goes home on the lower clip
    step_at(A, 0.0, 'stepout', px=200, **{'in': 0.66}, id='gf_in')
    step_at(A, 2.5, 'stepout', px=0, **{'in': 0.55}, id='gf_out')
    save(p, d, 'gracefix1: she cartwheels across the field to the monster (the cartwheel clips play while she travels) instead of running a short step (Tom 12-11 QA)')


def main():
    for f in (sst, ovs, scb, bgt, mpm, jhc): f(); print('ok', f.__name__)


if __name__ == '__main__': main()


def sounds_only():
    # fse: a real clap on each of the five claps, a kick swoosh, then the hit
    p, d = load('five-six-seven-eight'); A = d['live']['assembly']; drop(A, own)
    for s in steps(A):
        if s['do'] == 'sfx' and s.get('sfx') == 'select': s['sfx'] = 'danceClap'
        if s['do'] == 'sfx' and s.get('sfx') == 'whoosh': s['sfx'] = 'kickWhoosh'
    for i, t in enumerate((0.55, 1.1)): step_at(A, t, 'sfx', sfx='danceClap', id='gf_c%d' % i)
    step_at(A, 2.3, 'sfx', sfx='kickWhoosh', id='gf_k2')
    save(p, d, 'gracefix1: claps and kick have their own sounds, more of them (Tom 12-11 QA)')
    # hip: a snare hit with each pop and a beat under the dance
    p, d = load('hip-hop-isolation-pop'); A = d['live']['assembly']; drop(A, own)
    for s in steps(A):
        if s['do'] == 'sfx' and s.get('sfx') == 'ding': s['sfx'] = 'hipHit'
    step_at(A, 0.1, 'sfx', sfx='hipBeat', id='gf_b1'); step_at(A, 2.3, 'sfx', sfx='hipBeat', id='gf_b2')
    save(p, d, 'gracefix1: a hip hop hit on each pop and a beat under it; the dance itself needs new video keyframes from Tom (QA 12-11)')
    # gsp: shimmer instead of ding
    p, d = load('good-scrunchie-pirouette'); A = d['live']['assembly']; drop(A, own)
    for s in steps(A):
        if s['do'] == 'sfx' and s.get('sfx') == 'ding': s['sfx'] = 'scrunchieShimmer'
    save(p, d, 'gracefix1: a shimmer sound on the scrunchie instead of a ding (Tom 12-11 QA)')


if __name__ == '__main__' and '--sounds' in sys.argv: sounds_only()
