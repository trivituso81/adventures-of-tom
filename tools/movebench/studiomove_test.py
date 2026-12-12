#!/usr/bin/env python3
"""movebench/studiomove_test.py (polishloop6h, card c-polishloop6): one test for a Gamer Geek studio assembly, driven by the table MOVES below
(Controller Toss has its own, ct_test.py; Konami Code konami_test.py). For the move named on the command line:
  S1 the parts in order with their clips, the schema passes, and their engine durations add to the move's seconds (each its planned seconds, 0.02 s);
  S2 every part at home with pad 0; every sped part with no cut shows at least 8 pictures a second and none is faster than 4 times;
  S3 the engine's own play (B3BENCH.golden): each video state starts on time, the hits at their seconds and none before, the line said on time,
     the flashes and step-outs on time, no fault;
  S4 the mouth: each lip sync part plays two pictures that differ only at the mouth (pixel-locked, rule E55); the line ends by the part after it;
  S5 seams with no pop (outline overlap on the baked frames, 0.95, or 0.90 against the idle video, whose first picture carries a ground shadow);
  S6 index.html loads the clips; the line is Tom's in data/lines.js; no animatic stand-in is left; every stage object has its picture;
  S7 the clips' picture counts and lengths, and their sizes on disk and decoded (printed).
Usage (repo root): python3 -I tools/movebench/studiomove_test.py cartridge_blow. Prints FAILS: [] when all pass."""
import os, sys, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import golden, schema
import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
MOVES = {
    'cartridge_blow': {
        'file': 'move-cartridge-blow.json', 'sec': 5.0, 'line': ('cartridge_blow', '1989 dust...', 2.5),
        'order': [('up', 'tom_cb_up'), ('blow', 'tom_cb_blow'), ('puff', 'tom_cb_blow'), ('lower', 'tom_cb_lower'), ('cough', 'tom_cb_cough'), ('talk', 'tom_cb_cough'), ('settle', 'tom_cb_settle')],
        'starts': [('cb up', 0.0), ('cb blow', 0.5), ('cb lower', 1.3), ('cb cough', 2.1), ('cb settle', 3.7)],
        'hits': [1.3], 'flashes': [0.0, 4.93], 'stepouts': [(0.0, 70), (4.93, 0)], 'fly': [0.7, 2.0],
        'seams': [('up end to the blow start', 'tom_cb_up', -1, 'tom_cb_blow', 0), ('the puff end to the lower start', 'tom_cb_blow', -1, 'tom_cb_lower', 0),
                  ('the lower end to the cough', 'tom_cb_lower', -1, 'tom_cb_cough', 0), ('the cough to the settle start', 'tom_cb_cough', 0, 'tom_cb_settle', 0), ('the settle talk copy keeps the settle outline (first)', 'tom_cb_settle_talk', 0, 'tom_cb_settle', 0), ('the settle talk copy keeps the settle outline (last)', 'tom_cb_settle_talk', -1, 'tom_cb_settle', -1)],
        'clips': [('tom_cb_settle_talk', 25, 1042), ('tom_cb_up', 23, 958), ('tom_cb_blow', 39, 1625), ('tom_cb_lower', 29, 1208), ('tom_cb_cough', 2, 83), ('tom_cb_settle', 25, 1042)],
        'lip': ['tom_cb_cough'], 'end_flash': True,
    },
    'four_player_couch_co_op': {
        'file': 'move-four-player-couch-co-op.json', 'sec': 7.0, 'line': ('four_player_couch_co_op', "Mario Party! Let\\'s go!", 0.15), 'line2': ('couch_party_star', "I\\'m the Party Star!", 3.5),
        'order': [('in', 'tom_cc_in'), ('hype', 'tom_cc_hype'), ('drop', 'tom_cc_drop'), ('mash1', 'tom_cc_mash'), ('mash2', 'tom_cc_mash'), ('mash3', 'tom_cc_mash'), ('pop', 'tom_cc_pop'), ('star', 'tom_cc_star'), ('out', 'tom_cc_out')],
        'starts': [('cc in', 0.0), ('cc hype', 0.3), ('cc drop', 1.4), ('cc mash', 1.82), ('cc pop', 3.4), ('cc star', 3.7), ('cc out', 5.4)],
        'hits': [3.5], 'flashes': [0.0, 3.4, 6.93],   # the 3.40 s flash hides the jump from the hunch into the V (cc-pop's frames 13 to 15 failed three times, batch-03.md)
        'stepouts': [(0.0, 70), (6.93, 0)], 'fly': [],
        'seams': [('in end to the hype', 'tom_cc_in', -1, 'tom_cc_hype', 0), ('hype to the drop start', 'tom_cc_hype', 0, 'tom_cc_drop', 0), ('drop end to the mash start', 'tom_cc_drop', -1, 'tom_cc_mash', 0),
                  ('pop end to the star', 'tom_cc_pop', -1, 'tom_cc_star', 0), ('star to the out start', 'tom_cc_star', 0, 'tom_cc_out', 0)],
        'clips': [('tom_cc_in', 15, 625), ('tom_cc_hype', 2, 83), ('tom_cc_drop', 13, 542), ('tom_cc_mash', 33, 1375), ('tom_cc_pop', 27, 1125), ('tom_cc_star', 2, 83), ('tom_cc_out', 39, 1625)],
        'lip': ['tom_cc_hype', 'tom_cc_star'], 'end_flash': True,
    },
    'winged_shell_lock_on': {
        'file': 'move-winged-shell-lock-on.json', 'sec': 7.0, 'line': ('winged_shell_lock_on', "Hold on! It\\'s paused! Nobody touch anything!", 0.15),
        'order': [('in', 'tom_ho_in'), ('hold', 'tom_ho_hold'), ('slam', 'tom_ho_slam'), ('guard', 'tom_ho_guard'), ('out', 'tom_ho_out')],
        'starts': [('ho in', 0.0), ('ho hold', 0.4), ('ho slam', 1.2), ('ho guard', 1.35), ('ho out', 5.8)],
        'hits': [1.25], 'flashes': [0.0, 6.93], 'stepouts': [(0.0, 70), (6.93, 0)], 'fly': [],
        'seams': [('in end to the hold', 'tom_ho_in', -1, 'tom_ho_hold', 0), ('hold to the slam start', 'tom_ho_hold', 0, 'tom_ho_slam', 0), ('slam end to the guard', 'tom_ho_slam', -1, 'tom_ho_guard', 0),
                  ('guard to the out start', 'tom_ho_guard', 0, 'tom_ho_out', 0)],
        'clips': [('tom_ho_in', 23, 958), ('tom_ho_hold', 2, 83), ('tom_ho_slam', 9, 375), ('tom_ho_guard', 2, 83), ('tom_ho_out', 39, 1625)],
        'lip': ['tom_ho_hold', 'tom_ho_guard'], 'end_flash': True,
    },
    'soup_dumpling_squeeze': {   # gracekf1c: Grace's Bao-Bun Squishy Pop (Squishy Collector Basic, 4.0 s), Tom's keyframe bridges bbp1 to bbp4
        'file': 'move-soup-dumpling-squeeze.json', 'sec': 4.0, 'who': 'grace', 'idle': 'grace_idle', 'line': ('soup_dumpling_squeeze', 'So satisfying!', 1.8),
        'order': [('lift', 'grace_bbp_lift'), ('squeeze1', 'grace_bbp_squeeze'), ('squeeze2', 'grace_bbp_squeeze'), ('squeeze3', 'grace_bbp_squeeze'), ('fling', 'grace_bbp_fling'), ('talk', 'grace_bbp_held'), ('lower', 'grace_bbp_lower')],
        'starts': [('bbp lift', 0.0), ('bbp squeeze', 0.5), ('bbp fling', 1.3), ('bbp held', 1.7), ('bbp lower', 3.1)],
        'hits': [1.9], 'flashes': [], 'stepouts': [], 'fly': [1.6],
        'seams': [('lift end to the squeeze start', 'grace_bbp_lift', -1, 'grace_bbp_squeeze', 0), ('squeeze end to the fling start', 'grace_bbp_squeeze', -1, 'grace_bbp_fling', 0),
                  ('fling end to the held', 'grace_bbp_fling', -1, 'grace_bbp_held', 0), ('held to the lower start', 'grace_bbp_held', 0, 'grace_bbp_lower', 0)],
        'clips': [('grace_bbp_lift', 11, 458), ('grace_bbp_squeeze', 11, 458), ('grace_bbp_fling', 20, 833), ('grace_bbp_held', 2, 83), ('grace_bbp_lower', 15, 625)],
        'lip': ['grace_bbp_held'], 'idle_loop': True,   # her idle loop runs on the battle clock (bclipLoopFrame), so the join is to whatever loop picture is current: the median over the loop is checked, the worst printed
    },
    'sparkle_gel_mochi_bounce': {   # gracekf1q: Grace's Sparkle-Gel Mochi Bounce (Squishy Collector Skill 2, 5.0 s), Tom's keyframe bridges 1a, 2 and 3; the white flash at 0.33 s hides the A0 to A swap
        'file': 'move-sparkle-gel-mochi-bounce.json', 'sec': 5.0, 'who': 'grace', 'idle': 'grace_idle', 'line': ('sparkle_gel_mochi_bounce', 'Did you guys SEE that?', 1.6),
        'order': [('reach', 'grace_smb_reach'), ('a0', 'grace_smb_a0'), ('a', 'grace_smb_a'), ('windup', 'grace_smb_windup'), ('follow', 'grace_smb_follow'), ('talk', 'grace_smb_held'), ('lower', 'grace_smb_lower')],
        'starts': [('smb reach', 0.0), ('smb a0', 0.2), ('smb a', 0.35), ('smb windup', 0.5), ('smb follow', 0.85), ('smb held', 1.14), ('smb lower', 4.1)],
        'hits': [1.45], 'flashes': [0.33], 'stepouts': [], 'fly': [0.2, 0.85, 1.0],
        'seams': [('reach end to the A0', 'grace_smb_reach', -1, 'grace_smb_a0', 0), ('A to the windup start', 'grace_smb_a', -1, 'grace_smb_windup', 0), ('windup end to the follow start', 'grace_smb_windup', -1, 'grace_smb_follow', 0),
                  ('follow end to the held', 'grace_smb_follow', -1, 'grace_smb_held', 0), ('held to the lower start', 'grace_smb_held', 0, 'grace_smb_lower', 0)],
        'clips': [('grace_smb_reach', 12, 500), ('grace_smb_a0', 2, 83), ('grace_smb_a', 2, 83), ('grace_smb_windup', 6, 250), ('grace_smb_follow', 17, 708), ('grace_smb_held', 2, 83), ('grace_smb_lower', 22, 917)],
        'lip': ['grace_smb_held'], 'idle_loop': True,
    },
    'needoh_stretch_pass': {   # gracekf1o: Grace's NeeDoh Stretch Pass (Squishy Collector Skill 1, 5.0 s), Tom's keyframe bridges nsp1a, nsp2, nsp3a, nsp4 and the stills nsp-B2, nsp-C, nsp-Copen; the snap from nsp-B2 to nsp-C (overlap 0.93) is Tom's order of 12-10 19:33, so that seam is not asserted
        'file': 'move-needoh-stretch-pass.json', 'sec': 4.65, 'who': 'grace', 'idle': 'grace_idle', 'line': ('needoh_stretch_pass', "Tag! You\\'re it!", 2.0),
        'order': [('reach', 'grace_nsp_reach'), ('stretch', 'grace_nsp_stretch'), ('gather', 'grace_nsp_gather'), ('beat', 'grace_nsp_beat'), ('talk', 'grace_nsp_held'), ('lower', 'grace_nsp_lower')],
        'starts': [('nsp reach', 0.0), ('nsp stretch', 0.5), ('nsp gather', 1.5), ('nsp beat', 1.72), ('nsp held', 1.82), ('nsp lower', 3.25)],
        'hits': [], 'flashes': [], 'stepouts': [], 'fly': [1.72],   # nspfix1: the flashes are small painted sparkles now (paint steps), no full-screen flash. The 0.44 s sparkle at her hands hides the cut from A0 (hands behind her) to A (the ball already in her hands): bridge 1b failed three times (claude/studio/nsp-tries.md)
        'seams': [('stretch end to the gather start', 'grace_nsp_stretch', -1, 'grace_nsp_gather', 0), ('gather end to the beat (the release flash is there)', 'grace_nsp_gather', -1, 'grace_nsp_beat', 0),
                  ('held to the lower start', 'grace_nsp_held', 0, 'grace_nsp_lower', 0)],
        'clips': [('grace_nsp_reach', 11, 458), ('grace_nsp_stretch', 22, 917), ('grace_nsp_gather', 21, 875), ('grace_nsp_beat', 1, 42), ('grace_nsp_held', 2, 83), ('grace_nsp_lower', 22, 917)],
        'lip': ['grace_nsp_held'], 'idle_loop': True,
    },
    'colossal_diamond_gold_dumpling': {   # gracekf2d: Grace's Ultra-Rare Golden Squishy Share (Squishy Collector Capstone, 10.0 s after the 1.5 s banner), Tom's keyframe bridges gss1 to gss4 and the stills gss-A, gss-Aopen; bridges trimmed to 0.42, 0.917, 0.38 and 1.417 s; two held clips (4.1 to 6.3 s, 7.0 to 8.6 s) are one picture repeated
        'file': 'move-colossal-diamond-gold-dumpling.json', 'sec': 10.0, 'banner': 1.5, 'who': 'grace', 'idle': 'grace_idle', 'line': ('colossal_diamond_gold_dumpling', 'Only two in the whole world. Be GENTLE.', 1.0),
        'order': [('lift', 'grace_gss_lift'), ('held', 'grace_gss_held'), ('squeeze', 'grace_gss_squeeze'), ('hold', 'grace_gss_hold'), ('cheek', 'grace_gss_cheek'), ('hug', 'grace_gss_hug'), ('lower', 'grace_gss_lower')],
        'starts': [('gss lift', 0.0), ('gss held', 0.8), ('gss squeeze', 3.5), ('gss hold', 4.1), ('gss cheek', 6.3), ('gss hug', 7.0), ('gss lower', 8.6)],
        'hits': [], 'flashes': [], 'stepouts': [], 'fly': [4.0],
        'seams': [('lift end to the held A', 'grace_gss_lift', -1, 'grace_gss_held', 0), ('held to the squeeze start', 'grace_gss_held', 0, 'grace_gss_squeeze', 0), ('squeeze end to the hold', 'grace_gss_squeeze', -1, 'grace_gss_hold', 0),
                  ('hold to the cheek start', 'grace_gss_hold', -1, 'grace_gss_cheek', 0), ('cheek end to the hug', 'grace_gss_cheek', -1, 'grace_gss_hug', 0), ('hug to the lower start', 'grace_gss_hug', -1, 'grace_gss_lower', 0)],
        'clips': [('grace_gss_lift', 10, 417), ('grace_gss_held', 2, 83), ('grace_gss_squeeze', 22, 917), ('grace_gss_hold', 18, 750), ('grace_gss_cheek', 9, 375), ('grace_gss_hug', 13, 542), ('grace_gss_lower', 34, 1417)],
        'lip': ['grace_gss_held'], 'idle_loop': True,
    },
    'sticker_book_collage_bomb': {   # scbkf3: Grace's Sticker-Book Collage Bomb (Craft Artist Skill 3, 7.0 s), Tom's keyframe bridges scb1 to scb4 (Bria mattes of the trims) and the stills scb-C, scb-Copen; B is held 1.0 to 2.6 s while the game throws the stickers
        'file': 'move-sticker-book-collage-bomb.json', 'sec': 7.0, 'who': 'grace', 'idle': 'grace_ca_idle', 'line': ('sticker_book_collage_bomb', 'Everyone gets googly eyes!', 3.2),
        'order': [('lift', 'grace_scb_lift'), ('shake', 'grace_scb_shake'), ('heldb', 'grace_scb_heldb'), ('snap', 'grace_scb_snap'), ('talk', 'grace_scb_held'), ('lower', 'grace_scb_lower')],
        'starts': [('scb lift', 0.0), ('scb shake', 0.6), ('scb heldb', 1.0), ('scb snap', 2.6), ('scb held', 3.1), ('scb lower', 5.8)],
        'hits': [1.25], 'flashes': [], 'stepouts': [], 'fly': [0.9, 1.0, 1.05, 1.1, 1.15, 1.2, 1.3, 1.4],
        'seams': [('lift end to the shake start', 'grace_scb_lift', -1, 'grace_scb_shake', 0), ('shake end to the held B', 'grace_scb_shake', -1, 'grace_scb_heldb', 0), ('held B to the snap start', 'grace_scb_heldb', -1, 'grace_scb_snap', 0),
                  ('snap end to the held C', 'grace_scb_snap', -1, 'grace_scb_held', 0), ('held to the lower start', 'grace_scb_held', 0, 'grace_scb_lower', 0)],
        'clips': [('grace_scb_lift', 17, 708), ('grace_scb_shake', 14, 583), ('grace_scb_heldb', 13, 542), ('grace_scb_snap', 17, 708), ('grace_scb_held', 2, 83), ('grace_scb_lower', 28, 1167)],
        'lip': ['grace_scb_held'], 'idle_loop': True,
        'seam_need': {'held B to the snap start': .94},   # scbkf3: the shake's last picture (bridge 2 stopped while still drifting) against the snap's first (the scb-B keyframe): 0.948, the best of the snap's pictures (frame 2 is 0.91); the snap's own neighbouring pictures overlap less than that, so it cannot read as a pop (Tom decides)
    },
    'crunchy_sugar_cube_pop': {   # gracekf3a: Grace's Crunchy Sugar-Cube Pop (Squishy Collector Skill 3, 7.0 s), Tom's keyframe bridges csp1, csp2 (the 12-picture trim, also played backward for the pullback), csp3 and the stills csp-C, csp-Copen; the punch's last picture is held 1.1 to 2.2 s as its own 9-picture clip (Tom 12-10 20:55; a pad stops at 0.5 s)
        'file': 'move-crunchy-sugar-cube-pop.json', 'sec': 7.0, 'who': 'grace', 'idle': 'grace_idle', 'line': ('crunchy_sugar_cube_pop', 'Crunchy ones are the BEST.', 3.1),
        'order': [('lift', 'grace_csp_lift'), ('punch', 'grace_csp_punch'), ('hit', 'grace_csp_hit'), ('pull', 'grace_csp_punch'), ('talk', 'grace_csp_held'), ('lower', 'grace_csp_lower')],
        'starts': [('csp lift', 0.0), ('csp punch', 0.6), ('csp hit', 1.1), ('csp held', 2.8), ('csp lower', 5.1)],
        'hits': [1.2], 'flashes': [], 'stepouts': [], 'fly': [],
        'seams': [('lift end to the punch start', 'grace_csp_lift', -1, 'grace_csp_punch', 0), ('the punch end to the held hit', 'grace_csp_punch', -1, 'grace_csp_hit', 0), ('the held hit to the pullback start (punch end)', 'grace_csp_hit', -1, 'grace_csp_punch', -1), ('the pullback end (punch start) to the held C', 'grace_csp_punch', 0, 'grace_csp_held', 0),
                  ('held to the lower start', 'grace_csp_held', 0, 'grace_csp_lower', 0)],
        'clips': [('grace_csp_lift', 14, 583), ('grace_csp_punch', 11, 458), ('grace_csp_hit', 9, 375), ('grace_csp_held', 2, 83), ('grace_csp_lower', 31, 1292)],
        'lip': ['grace_csp_held'], 'idle_loop': True,
    },
    'glitter_brush_flick': {   # gracekf4f: Grace's Glitter-Brush Flick (Craft Artist Basic, 4.0 s), Tom's keyframe bridges gbf1 (t2), gbf2 (t1), gbf3 (t2), all 22 pictures each, and the stills gbf-B, gbf-Bopen; the splat is game-drawn from the bristles at 0.85 s
        'file': 'move-glitter-brush-flick.json', 'sec': 4.0, 'who': 'grace', 'idle': 'grace_ca_idle', 'line': ('glitter_brush_flick', 'Do NOT smudge it!', 0.85),
        'order': [('reach', 'grace_gbf_reach'), ('flick', 'grace_gbf_flick'), ('talk', 'grace_gbf_held'), ('lower', 'grace_gbf_lower')],
        'starts': [('gbf reach', 0.0), ('gbf flick', 0.6), ('gbf held', 0.9), ('gbf lower', 3.1)],
        'hits': [1.05], 'flashes': [], 'stepouts': [], 'fly': [0.85],
        'seams': [('reach end to the flick start', 'grace_gbf_reach', -1, 'grace_gbf_flick', 0), ('flick end to the held B', 'grace_gbf_flick', -1, 'grace_gbf_held', 0), ('held B to the lower start', 'grace_gbf_held', 0, 'grace_gbf_lower', 0)],
        'clips': [('grace_gbf_reach', 22, 917), ('grace_gbf_flick', 22, 917), ('grace_gbf_held', 2, 83), ('grace_gbf_lower', 22, 917)],
        'lip': ['grace_gbf_held'], 'idle_loop': True,
    },
    'safety_scissor_trim': {   # sstmatte1: Grace's Safety-Scissor Trim (Craft Artist Skill 1, 5.0 s), Tom's keyframe bridges sst1, sst2, sst4 (t1) and sst3 (t2), the snip part a path of 52 pictures of bridge 2 (the blades shut at 0.8, 1.2, 1.6 s), the stills sst-C, sst-Copen; the zigzag is game-drawn on each snip
        'file': 'move-safety-scissor-trim.json', 'sec': 5.0, 'who': 'grace', 'idle': 'grace_ca_idle', 'line': ('safety_scissor_trim', 'Just a little off the top!', 2.3),
        'order': [('reach', 'grace_sst_reach'), ('snip', 'grace_sst_snip'), ('close', 'grace_sst_close'), ('talk', 'grace_sst_held'), ('lower', 'grace_sst_lower')],
        'starts': [('sst reach', 0.0), ('sst snip', 0.5), ('sst close', 1.8), ('sst held', 2.2), ('sst lower', 4.0)],
        'hits': [1.6], 'flashes': [], 'stepouts': [], 'fly': [],
        'seams': [('reach end to the snip start', 'grace_sst_reach', -1, 'grace_sst_snip', 0), ('snip end to the close start', 'grace_sst_snip', -1, 'grace_sst_close', 0), ('close end to the held C', 'grace_sst_close', -1, 'grace_sst_held', 0), ('held C to the lower start', 'grace_sst_held', 0, 'grace_sst_lower', 0)],
        'clips': [('grace_sst_reach', 22, 917), ('grace_sst_snip', 52, 2167), ('grace_sst_close', 22, 917), ('grace_sst_held', 2, 83), ('grace_sst_lower', 22, 917)],
        'lip': ['grace_sst_held'], 'idle_loop': True,
    },
    'open_string_violin_screech': {   # ovskf3: Grace's Open-String Violin Screech (Craft Artist Skill 2, 5.0 s), Tom's keyframe bridges ovs1, ovs2, ovs4 (t1) and ovs3 (t3), the stills ovs-B, ovs-C, ovs-Copen; the sound wave is game-drawn (rolls 0.8 to 2.2 s), the line is said from 2.8 s and C is held through 4.4 s so she never speaks with a closed mouth
        'file': 'move-open-string-violin-screech.json', 'sec': 5.0, 'who': 'grace', 'idle': 'grace_ca_idle', 'line': ('open_strings', "I've only had six lessons, okay?", 2.8),
        'order': [('reach', 'grace_ovs_reach'), ('draw', 'grace_ovs_draw'), ('holdb', 'grace_ovs_holdb'), ('close', 'grace_ovs_close'), ('talk', 'grace_ovs_held'), ('lower', 'grace_ovs_lower')],
        'starts': [('ovs reach', 0.0), ('ovs draw', 0.7), ('ovs holdb', 1.2), ('ovs close', 2.2), ('ovs held', 2.7), ('ovs lower', 4.4)],
        'hits': [1.5], 'flashes': [], 'stepouts': [], 'fly': [],
        'seams': [('reach end to the draw start', 'grace_ovs_reach', -1, 'grace_ovs_draw', 0), ('draw end to the B hold', 'grace_ovs_draw', -1, 'grace_ovs_holdb', 0), ('the B hold to the close start', 'grace_ovs_holdb', -1, 'grace_ovs_close', 0), ('close end to the held C', 'grace_ovs_close', -1, 'grace_ovs_held', 0), ('held C to the lower start', 'grace_ovs_held', 0, 'grace_ovs_lower', 0)],
        'clips': [('grace_ovs_reach', 22, 917), ('grace_ovs_draw', 22, 917), ('grace_ovs_holdb', 12, 500), ('grace_ovs_close', 22, 917), ('grace_ovs_held', 2, 83), ('grace_ovs_lower', 22, 917)],
        'lip': ['grace_ovs_held'], 'idle_loop': True,
    },
    'giant_bubble_gum_pop': {   # rosekf1f: Rose's Giant Bubble-Gum POP! (Candy Crusher Skill 1, 5.0 s), Tom's keyframe bridges gbp1 to gbp4 (still tails cut) and the stills gbp-C, gbp-Copen; A and B are held as 4 and 14 copies of a bridge's last picture (a pad stops at 0.5 s)
        'file': 'move-giant-bubble-gum-pop.json', 'sec': 5.0, 'who': 'rose', 'idle': 'rose_idle', 'line': ('giant_bubble_gum_pop', 'It was just ONE piece!', 3.5),
        'order': [('b1', 'rose_gbp_b1'), ('holda', 'rose_gbp_holda'), ('b2', 'rose_gbp_b2'), ('holdb', 'rose_gbp_holdb'), ('b3', 'rose_gbp_b3'), ('talk', 'rose_gbp_held'), ('b4', 'rose_gbp_b4')],
        'starts': [('gbp b1', 0.0), ('gbp holda', 0.6), ('gbp b2', 0.9), ('gbp holdb', 1.3), ('gbp b3', 3.0), ('gbp held', 3.4), ('gbp b4', 4.5)],
        'hits': [3.2], 'flashes': [], 'stepouts': [], 'fly': [1.3, 2.5],
        'seams': [('b1 end to the A hold', 'rose_gbp_b1', -1, 'rose_gbp_holda', 0), ('the A hold to the b2 start', 'rose_gbp_holda', -1, 'rose_gbp_b2', 0), ('b2 end to the B hold', 'rose_gbp_b2', -1, 'rose_gbp_holdb', 0),
                  ('the B hold to the b3 start', 'rose_gbp_holdb', -1, 'rose_gbp_b3', 0), ('b3 end to the held C', 'rose_gbp_b3', -1, 'rose_gbp_held', 0), ('held C to the b4 start', 'rose_gbp_held', 0, 'rose_gbp_b4', 0)],
        'clips': [('rose_gbp_b1', 17, 708), ('rose_gbp_holda', 4, 167), ('rose_gbp_b2', 13, 542), ('rose_gbp_holdb', 14, 583), ('rose_gbp_b3', 18, 750), ('rose_gbp_held', 2, 83), ('rose_gbp_b4', 16, 667)],
        'lip': ['rose_gbp_held'], 'idle_loop': True, 'idle_open': 'her battle idle video is still the pink hoodie, the candy outfit changes at the move start and end (Tom decides)',
    },
    'sheet_pan_bribe': {
        'file': 'move-sheet-pan-bribe.json', 'sec': 5.0, 'line': ('sheet_pan_bribe', "Don\\'t tell the others.", 1.57),
        'order': [('panout', 'tom_spb_panout'), ('launch', 'tom_spb_launch'), ('toss', 'tom_spb_toss'), ('whisper', 'tom_spb_hold'), ('stand', 'tom_spb_stand')],
        'starts': [('spb panout', 0.0), ('spb launch', 0.6), ('spb toss', 1.02), ('spb hold', 1.57), ('spb stand', 4.2)],
        'hits': [], 'flashes': [], 'stepouts': [], 'fly': [0.99],
        'seams': [('panout end to the launch start', 'tom_spb_panout', -1, 'tom_spb_launch', 0), ('launch end to the toss start', 'tom_spb_launch', -1, 'tom_spb_toss', 0), ('toss end to the hold', 'tom_spb_toss', -1, 'tom_spb_hold', 0), ('hold to the stand start', 'tom_spb_hold', 0, 'tom_spb_stand', 0)],
        'clips': [('tom_spb_panout', 15, 625), ('tom_spb_launch', 15, 625), ('tom_spb_toss', 15, 625), ('tom_spb_hold', 2, 83), ('tom_spb_stand', 15, 625)],
        'lip': ['tom_spb_hold'],
    },
    'strategy_guide_bookmark': {
        'file': 'move-strategy-guide-bookmark.json', 'sec': 5.0, 'line': ('strategy_guide_bookmark', 'Page forty-seven. Weak to... this!', 0.3),
        'order': [('up', 'tom_sg_up'), ('read', 'tom_sg_read'), ('pivot', 'tom_sg_pivot'), ('this', 'tom_sg_this'), ('stow', 'tom_sg_stow')],
        'starts': [('sg up', 0.0), ('sg read', 0.5), ('sg pivot', 2.2), ('sg this', 2.6), ('sg stow', 3.3)],
        'hits': [2.6], 'flashes': [0.0, 2.6, 4.93], 'stepouts': [(0.0, 70), (4.93, 0)], 'fly': [],
        'seams': [('up end to the read', 'tom_sg_up', -1, 'tom_sg_read', 0), ('read to the pivot start', 'tom_sg_read', 0, 'tom_sg_pivot', 0), ('pivot end to the this', 'tom_sg_pivot', -1, 'tom_sg_this', 0),
                  ('this to the stow start', 'tom_sg_this', 0, 'tom_sg_stow', 0)],
        'clips': [('tom_sg_up', 31, 1292), ('tom_sg_read', 2, 83), ('tom_sg_pivot', 19, 792), ('tom_sg_this', 2, 83), ('tom_sg_stow', 39, 1625)],
        'lip': ['tom_sg_read', 'tom_sg_this'], 'end_flash': True,
    },
}
MV = sys.argv[1] if len(sys.argv) > 1 else 'cartridge_blow'; M = MOVES[MV]; WHO = M.get('who', 'tom')   # gracekf1c: 'who' and 'idle' let a move of another family member use this test
fails = []
def check(m, c, extra=''):
    print(('ok   ' if c else 'FAIL ') + m + ('' if c else '  ' + str(extra)[:400]), flush=True)
    if not c: fails.append(m)
ID = 'move:' + MV; TICK = .017
spec = json.load(open(os.path.join(ROOT, 'data', 'moves', M['file']), encoding='utf-8'))
A = spec['live']['assembly']; parts = A['parts']; steps = A['stage']['steps']; objs = A['stage']['objects']
check('S1 the parts in order with their clips', [(p['id'], p['clip']) for p in parts] == M['order'], [(p['id'], p['clip']) for p in parts])
E, W = [], []; schema.check_assembly(A, 'assembly', schema.ctx(), E, W)
check('S1 the assembly passes the move file schema', not E, E)
CL = [c for c, n, d in M['clips']]
with sync_playwright() as pw:
    srv = golden.serve(); br = pw.chromium.launch(**golden.launch_kw()); pg = golden.boot(br, 'http://127.0.0.1:%d' % srv.server_address[1])
    g = pg.evaluate('(id)=>B3BENCH.golden(id)', ID)
    P = pg.evaluate("""(id)=>{ const R=msStageRow0(id).alt,out=[];
        for(const p of R.parts){ const base=BCLIPS[p.clip]; let V;
          if(p.lipsync) V=b3cLip(base,p.lipsync,null); else { const cv=b3cCut(base,p.cut||null),rv=p.reverse?b3cRev(cv):cv; V=b3cSpeed(rv,p.speed); }
          out.push({id:p.id,dur:V.dur/1000,pad:typeof p.pad==='number'?p.pad:.12,n:V.n,pps:V.n/(V.dur/1000)}); }
        return out; }""", ID)
    PIC = pg.evaluate("""(ks)=>{ const o={}; for(const k of ks){ const c=BCLIPS[k]; o[k]={n:c.n,src:c.src,rects:c.rects,w:c.w,h:c.h,k:c.k}; } return o; }""", CL + [M.get('idle', 'tom_idle')])
    br.close(); srv.shutdown()
t = 0.0
for p in P:
    b = [q for q in parts if q['id'] == p['id']][0]['budget']; d = p['dur'] + p['pad']
    check('S1 %s lasts its planned %.2f s (is %.3f)' % (p['id'], b, d), abs(d - b) <= .02, d); t += d
check('S1 the parts add to %.2f s (is %.3f)' % (M['sec'], t), abs(t - M['sec']) <= .01, t)
check('S2 every part at home with pad 0 (or the pad the move names)', all(p.get('at') == 'home' and p.get('pad') == M.get('pads', {}).get(p['id'], 0) for p in parts))
for p in parts:
    if 'speed' in p and not p.get('cut'):
        pp = [q for q in P if q['id'] == p['id']][0]
        check('S2 %s at %.2fx shows %.0f pictures a second (8 or more) and is not over 4 times' % (p['id'], p['speed'], pp['pps']), p['speed'] <= 4 and pp['pps'] >= 8, (p['speed'], pp['pps']))
OFF = M.get('banner', 0)   # gracekf2d: a Capstone's timeline starts after the engine's 1.5 s banner
segs = [(s['label'], s['a'] - TICK - OFF) for s in g['video']]
for lab, want in M['starts']:
    s = [x for x in segs if x[0].endswith(lab)]
    check('S3 %s starts at %.2f s (is %s)' % (lab, want, ['%.3f' % x[1] for x in s]), s and abs(s[0][1] - want) <= .04, segs)
hits = sorted(set(round(b['t'] - TICK, 2) for b in g['beats'] if b['b'] == 'hit'))   # a row move hits each monster on the same beat
check('S3 the hits at %s s and none before' % M['hits'], len(hits) == len(M['hits']) and all(abs(a - b) <= .05 for a, b in zip(hits, M['hits'])), g['beats'])
SS = [(s['do'], round(s['t'] - TICK - OFF, 2)) for s in g['stage']]
kind, text, at = M['line']
check('S3 the line is said at %.2f s' % at, any(d == 'say' and abs(b - at) <= .05 for d, b in SS), SS)
if M.get('line2'):
    k2, x2, a2 = M['line2']; check('S3 the second line is said at %.2f s' % a2, any(d == 'say' and abs(b - a2) <= .05 for d, b in SS), SS)
    check("S6 the second line is Tom's in data/lines.js (%s)" % k2, "%s:['%s']" % (k2, x2) in open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read())
for f in M['flashes']: check('S3 a white flash at %.2f s' % f, any(d == 'flash' and abs(b - f) <= .05 for d, b in SS), SS)
for f in M['fly']: check('S3 a flight leaves at %.2f s' % f, any(d == 'fly' and abs(b - f) <= .05 for d, b in SS), SS)
check('S3 the step-outs %s' % M['stepouts'], [(x['at'], x['px']) for x in steps if x['do'] == 'stepout'] == M['stepouts'])
check('S3 no fault in the play', not g.get('faults'), g.get('faults'))
def pics(cid):
    c = PIC[cid]; im = Image.open(os.path.join(ROOT, c['src'].split('?')[0])).convert('RGBA'); out = []
    for r in c['rects']:
        x, y, w, h, ox, oy = r[:6]; cell = Image.new('RGBA', (900, 600)); cell.paste(im.crop((x, y, x + w, y + h)), (450 - c['w'] * c['k'] // 2 + ox, 560 - c['h'] * c['k'] + oy)); out.append(cell)   # middles and feet lined up
    return out
def mask(im): return np.asarray(im)[..., 3] > 127
def iou(a, b): return float((a & b).sum()) / max(1, float((a | b).sum()))
for cid in M['lip']:
    H = pics(cid); h0, h1 = np.asarray(H[0]).astype(int), np.asarray(H[1]).astype(int)
    d = (np.abs(h0[..., :3] - h1[..., :3]).sum(2) > 90) & (h0[..., 3] > 200) & (h1[..., 3] > 200); ys, xs = np.where(d)
    fig = int(mask(H[0]).sum()); box = (np.percentile(ys, 98) - np.percentile(ys, 2) + 1) * (np.percentile(xs, 98) - np.percentile(xs, 2) + 1) if len(ys) else 0
    check('S4 %s: the two pictures differ only at the mouth (%d pixels changed, 96 percent in a %d px box, %.1f percent of the figure)' % (cid, d.sum(), box, 100.0 * box / fig), 0 < box < 0.20 * fig, (d.sum(), box, fig))   # a shouted open mouth moves the jaw and chin too
for i, p in enumerate(parts):
    if p.get('lipsync'):
        start = sum(q['budget'] for q in parts[:i]); end = start + p['budget']
        later = any(q.get('lipsync', {}).get('line') == p['lipsync']['line'] or q.get('talk', {}).get('line') == p['lipsync']['line'] for q in parts[i + 1:])   # or carried on by a later part's mouth-open copy   # a line split over two held poses (the Guide's "this!") is checked on its last part
        if not later: check('S4 the line of %s (%.1f s, %.2f s of it already said) ends by %.2f s' % (p['id'], p['lipsync']['sec'], p['lipsync'].get('skip', 0), end), p['lipsync']['sec'] - p['lipsync'].get('skip', 0) <= p['budget'] + 1e-6)
        check('S4 the lip sync of %s names one of the move\'s lines' % p['id'], p['lipsync']['line'] in [WHO + '|' + text.replace("\\'", "'")] + ([WHO + '|' + M['line2'][1].replace("\\'", "'")] if M.get('line2') else []), p['lipsync']['line'])
if M.get('end_flash'):   # the last part ends holding the prop; a white flash at the very end takes it away (rule E58), so the cut to the idle is hidden by design
    check('S5 a white flash covers the cut to the idle (at %.2f s or later)' % (M['sec'] - .1), any(d == 'flash' and b >= M['sec'] - .1 for d, b in SS), SS)
if M.get('idle_loop') and not M.get('end_flash'):   # gracekf1c: the join to the idle loop at any of its pictures
    c = PIC[M['idle']]; PIC[M['idle']] = c; last = mask(pics(parts[-1]['clip'])[-1]); vs = sorted(iou(last, mask(x)) for x in pics(M['idle']))
    med = vs[len(vs) // 2]; print('idle loop join: worst %.3f, median %.3f, best %.3f over %d pictures' % (vs[0], med, vs[-1], len(vs)))
    if M.get('idle_open'): print('NOTE S5 the join to the standing idle loop is OPEN, not checked (%s): median overlap %.3f' % (M['idle_open'], med))   # rosekf1f: Rose's battle idle video is still the pink hoodie, the move starts and ends on the candy outfit (Tom decides: claude/studio/rose-keyframe-brief.md)
    else: check('S5 seam no pop: the last part to the standing idle loop  median overlap %.3f (0.90 or more; worst %.3f)' % (med, vs[0]), med >= .9, (vs[0], med, vs[-1]))
for lab, a, ia, b, ib in M['seams'] + ([] if M.get('end_flash') or M.get('idle_loop') else [('the last part to the standing idle', parts[-1]['clip'], -1, M.get('idle', 'tom_idle'), 0)]):
    v = iou(mask(pics(a)[ia]), mask(pics(b)[ib])); need = .9 if b == M.get('idle', 'tom_idle') else M.get('seam_need', {}).get(lab, .95)   # scbkf3: a seam may carry a measured lower bar with a why in its move's entry
    check('S5 seam no pop: %s  overlap %.3f (%.2f or more)' % (lab, v, need), v >= need, v)
idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
check('S6 index.html loads the clips', all(('data/clips/%s.js' % c) in idx for c in CL))
lines = open(os.path.join(ROOT, 'data', 'lines.js'), encoding='utf-8').read()
check("S6 the line is Tom's in data/lines.js (%s)" % kind, "%s:['%s']" % (kind, text) in lines or '%s:["%s"]' % (kind, text) in lines)   # ovskf3: a line with an apostrophe is double quoted
check('S6 no animatic stand-in is left (no pose/ object or step)', not any(k.startswith('pose/') for k in objs) and not any(str(s.get('asset', '')).startswith('pose/') for s in steps))
for k in objs:
    f = os.path.join(ROOT, 'data', 'stage', k.replace('/', '-') + '.js')
    check('S6 the stage object %s has its picture' % k, os.path.exists(f) and ('data/stage/%s.js' % k.replace('/', '-')) in idx)
def clip(cid):
    js = open(os.path.join(ROOT, 'data', 'clips', cid + '.js'), encoding='utf-8').read()
    return json.loads(re.search(r'bclipDefine\("%s",(\{.*\})\);' % cid, js).group(1))
for cid, n, dur in M['clips']:
    dd = clip(cid); check('S7 %s has %d pictures and runs %d ms' % (cid, n, dur), dd['n'] == n and len(dd['rects']) == n and abs(dd['dur'] - dur) <= 1, (dd['n'], dd['dur']))
    kb = (os.path.getsize(os.path.join(ROOT, 'data', 'clips', cid + '.js')) + os.path.getsize(os.path.join(ROOT, 'art', 'clips', cid + '.webp'))) / 1024
    iw, ih = Image.open(os.path.join(ROOT, 'art', 'clips', cid + '.webp')).size; mb = iw * ih * 4 / 1048576.0
    print('size %s: %.0f KB on disk, %.1f MB decoded (packed picture %dx%d)' % (cid, kb, mb, iw, ih))
    check('S7 %s is under 700 KB on disk and under 24 MB decoded' % cid, kb < 700 and mb < 24, (kb, mb))
print('FAILS:', fails); sys.exit(1 if fails else 0)
