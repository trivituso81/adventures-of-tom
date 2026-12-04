#!/usr/bin/env python3
"""manifest_crosswalk.py (card c-rosestage, 2026-11-26): ties every move of the three Stage 2A manifests to its game move, and every effect the
moves name to an asset of the Stage 2C VFX library, then writes data/guide-manifest.json for the Battle Guide's Manifest panel.
Inputs: data/stage2/manifest-pass{1,2,3}-24fps.json, data/stage2/vfx-library-v11.json, the game's data/b3-*.js (through
tools/guidegen/build_map.js), the stage sections of the move specs (data/move-specs.js). Nothing here spends money. The manifests' stylePrefix and negativePrompt (a green screen and
"gouache") are NOT copied: the pipeline lock bans them (CLAUDE.md), only the motion text and the engine spec are used.
Run: python3 -I tools/guidegen/manifest_crosswalk.py [--check]"""
import json, os, re, subprocess, sys, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
J = lambda p: json.load(open(os.path.join(ROOT, p), encoding='utf-8'))
OUT = os.path.join(ROOT, 'data', 'guide-manifest.json')
# the game's names win where a manifest name differs in more than punctuation (Tom: the game is canon)
RENAMED = {'rose-sr-cap': 'double_lamby_return_cart_blitz', 'nara-ap-s2': 'vacuum_cleaner_bolt', 'boppy-ba-s1': 'lead_sinker_boat_slam',
           'rose-sr-basic': 'lamb_tuck_ankle_tackle', 'rose-sr-s1': 'the_floor_is_lava', 'rose-sr-s2': 'giddyup_tata_launch',
           'rose-cr-basic': 'pocket_pretzel_and_pat', 'rose-cr-s1': 'tattered_lamby_boomerang', 'rose-cr-s2': 'sofa_cushion_citadel', 'rose-cr-cap': 'kingdom_of_ten_thousand_blankets',
           # v12kitsa: the game renamed these moves (spec v12.1 7.1 to 7.3) and kept their ids
           'tom-ff-cap': 'tarmac_porsche_transfer', 'grace-sc-basic': 'soup_dumpling_squeeze', 'grace-sc-cap': 'colossal_diamond_gold_dumpling', 'deedee-nf-s2': 'hand_me_my_glasses_scrub', 'deedee-nf-cap': 'fifty_year_dust_tsunami', 'tnb-cer-cap': 'grand_amphora_masterpiece', 'tom-gg-s2': 'winged_shell_lock_on', 'deedee-rn-s2': 'bring_a_jacket_ward', 'olivia-wm-s2': 'cool_mist_humidifier', 'grace-sp-cap': 'grand_jete_spotlight_finale', 'tnb-sk-basic': 'flashlight_under_chin', 'tnb-sk-s1': 'flying_popcorn_jump_scare', 'tnb-sk-s2': 'dont_go_in_the_basement', 'tnb-sk-cap': 'act_three_mask_reveal', 'justin-ar-cap': 'jumbotron_instant_replay'}
# candycrusher (Tom 2026-11-30, Set C Mom Said One, claude/candycrusher-proposals.md): Rose's first Vibe is Candy Crusher and its four moves are new
# treats. The manifests (pipeline files) keep the old words; these rows take the game's name and Vibe, the Set C steps as the motion and the treat
# effects instead. Timing, beats and library assets stay the manifest's. `reworded` tells the Battle Guide test the effects were replaced on purpose.
REWORDED = {
    'rose-sr-basic': {'motion': 'Rose licks a lollipop once and lunges at the monster, then licks it a second time and lunges again.',
                      'effects': ['vfx_lollipop_lick_sparkle', 'vfx_clobber_double_dust_star']},
    'rose-sr-s1': {'motion': 'Rose eats one Nerd from the box and jumps on a monster, then a second and a third, each jump higher than the one before.',
                   'effects': ['vfx_nerds_pop_burst', 'vfx_clobber_3hit_pops']},
    'rose-sr-s2': {'motion': 'Rose tosses a piece of chocolate to the next family member (their Attack goes up), eats the rest, then jumps, curls into a ball and lands on the monster.',
                   'effects': ['vfx_ally_atk_up_ring', 'vfx_chocolate_piece_toss', 'vfx_clobber_sizzle_burst']},
    'rose-sr-cap': {'motion': 'Rainbow sprinkles pour onto Rose\'s ice cream cone, she takes one huge bite, bounces from monster to monster six times, then lands and stands still with a guilty smile.',
                    'effects': ['vfx_rainbow_sprinkle_pour', 'vfx_rainbow_sprinkle_trail', 'vfx_clobber_6hit_escalating_stars']},
}
def norm(s):
    s = re.sub(r"['\u2018\u2019`]", '', s)   # straight and curly apostrophes are the same letter: Don't = Don\u2019t
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()
js = "const B=require(%r);const G=B.loadGame();process.stdout.write(JSON.stringify({S:G.SKILLS,V:G.VIBES,ST:Object.fromEntries(Object.entries(G.SPECS).filter(([k,v])=>k.indexOf('move:')===0&&v.stage).map(([k,v])=>[k.slice(5),{body:{clip:(v.body||{}).clip}}])),SP:Object.fromEntries(Object.entries(G.SPECS).filter(([k,v])=>k.indexOf('move:')===0).map(([k,v])=>[k.slice(5),(v.body||{}).clip||null])),F:G.FOES}));" % os.path.join(ROOT, 'tools', 'guidegen', 'build_map.js')
G = json.loads(subprocess.run(['node', '-e', js], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
skills = {k: s for k, s in G['S'].items() if not s.get('soon') and ((s.get('vibe') and (G['V'].get(s['vibe']) or {}).get('owner')) or s.get('common'))}   # the three team moves (Pick-Me-Up, Double Team, Full Family Ruckus) are common skills
by_name = {norm(s['name']): k for k, s in skills.items()}

def shown(name):   # v12kits (spec 7.5): the pipeline manifests keep the old words; the Guide shows the new names. Ids keep the old ones.
    for a, b in (('FAMILY RUCKUS', 'SUPER TAG TEAM'), ('Family Ruckus', 'Super Tag Team'), ('DOUBLE TEAM', 'TAG TEAM'), ('Double Team', 'Tag Team')): name = name.replace(a, b)
    return name

lib = {a['id']: a for a in J('data/stage2/vfx-library-v11.json')['assets']}
used_by = {}
for a in lib.values():
    for m in a['usedBy']: used_by.setdefault(m, []).append(a['id'])
# movebench4: the contact moment, hit stop, shake and effect settings of a move are in its spec (data/moves/<slug>.json, engine/b3-spec.js), not in this file.
moves, unmatched = [], []
for p in ('pass1', 'pass2', 'pass3'):
    for m in J('data/stage2/manifest-%s-24fps.json' % p)['moves']:
        gid = RENAMED.get(m['id']) or by_name.get(norm(m['name']))
        e = m['engineSpec']; w = m['wanClip']
        motion = w['positivePrompt'].split(']', 1)[1].strip() if ']' in w['positivePrompt'] else w['positivePrompt']
        sk = skills.get(gid) if gid else None
        row = G['ST'].get(gid) if gid else None
        fx = [re.split(r'\s*[\(\[]|\s+(?:OR|/)\s+', v)[0].strip() for v in e['vfxPrimitives']]
        rec = {'manifestId': m['id'], 'pass': p, 'owner': m['character'], 'vibe': m['vibe'], 'tier': m['tier'], 'name': shown(m['name']), 'moveId': gid,
               'seconds': w['durationSec'], 'frames': w['numFrames'], 'beatsSec': e['beatsSec'], 'contactSec': e['contactTriggerSec'], 'hitStopFrames': e['hitStopFrames'],
               'motion': motion, 'effects': fx, 'libraryAssets': used_by.get(m['id'], []), 'counterClip': bool(m.get('reactiveCounterClip')),
               'check': {'inManifest': True, 'inGame': bool(sk),
                         'staged': bool(row),
                         'clipWired': bool(sk and G['SP'].get(gid)),   # movebench12: the move's spec names a video (body.clip); a staged move's stage plays over that same video
                         'effectsBuilt': bool(m['id'] in used_by) and all(lib[a]['buildStatus'] != 'todo' for a in used_by.get(m['id'], [])),
                         'sfxWired': False}}          # no SFX files exist; the library names hooks only
        rw = REWORDED.get(m['id'])
        if rw and sk:
            rec.update(name=sk['name'], vibe=(G['V'].get(sk.get('vibe')) or {}).get('name', rec['vibe']), motion=rw['motion'], effects=list(rw['effects']), reworded=True)
        moves.append(rec)
        if not gid: unmatched.append(m['id'] + ': ' + shown(m['name']))
mi = {m['moveId'] for m in moves if m['moveId']}
not_in_manifest = sorted(k for k in skills if k not in mi)
assets = [{'id': a['id'], 'name': shown(a['name']), 'category': a['category'], 'status': a['buildStatus'], 'sfx': a.get('sfxHook', ''), 'usedBy': a['usedBy']} for a in lib.values()]
no_lib = sorted({e for m in moves for e in m['effects']} )
doc = {'about': 'Written by tools/guidegen/manifest_crosswalk.py. The manifests give each move its motion text, timing, effects and sound hooks; the game gives its id. Style and negative prompt of the manifests are left out on purpose (pipeline lock).',
       'counts': {'manifestMoves': len(moves), 'matched': len(moves) - len(unmatched), 'gameFamilyMoves': len(skills), 'gameMovesWithNoManifestEntry': len(not_in_manifest), 'libraryAssets': len(lib), 'effectNamesUsed': len(no_lib)},
       'unmatched': unmatched, 'gameMovesWithNoManifestEntry': not_in_manifest, 'moves': moves, 'assets': assets}
s = json.dumps(doc, indent=1, ensure_ascii=False) + '\n'
if '--check' in sys.argv:
    cur = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    print('data/guide-manifest.json is current' if cur == s else 'data/guide-manifest.json is OLD: run python3 tools/guidegen/manifest_crosswalk.py'); sys.exit(0 if cur == s else 1)
open(OUT, 'w', encoding='utf-8').write(s)
print(json.dumps(doc['counts']), 'unmatched:', unmatched, 'no manifest:', len(not_in_manifest))
