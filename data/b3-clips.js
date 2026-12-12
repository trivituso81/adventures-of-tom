'use strict';
// data/b3-clips.js — which family members are video-only (movebench12: the table of which clip shows which body state, B3_BODY_CLIPS, and the clip a move or an act names in its row, anim and wind, are gone: each animation's
// spec names its own video, data/moves/*.json body.clip, read by engine/b3-spec.js; the Battle Guide's USE THIS ONE writes it, tools/guidegen/use_take.py).
// A monster's state with no clip shows the painted frame that B3_BODY (engine/b3-play.js) names.
// wanch2a (2026-11-21): the painted body states (the painted guard, fidget, hit, dodge, knock-out, get up, run and victory poses) were purged; Tom's rule "NO PAINTED POSES IN BATTLE" (CLAUDE.md).
// B3_VIDEO_ONLY (idea-tomgrace, Tom 2026-11-21: "For Tom Grace and Rose and Deedee ensure that no old painted frames are ever used in battle.
// Only new video animations"): these family members never show a painted battle frame. Any
// moment that has no video of its own shows one of their videos instead (b3cStandIn, engine/b3-clips.js): a reaching move (strike, cast,
// throw, give) plays their give video, a dodge slides their idle video, a knock-out whose video is not loaded yet holds the deepest wince
// of their hit video, dimmed, with stars; everything else is the idle, guard or victory video. Until a video is loaded they are not drawn at all.
const B3_VIDEO_ONLY=['tom','grace','rose','deedee'];
// gbfopenc, stdanim3 (Tom 2026-12-11, cards c-gbfopen, c-stdanim3): a Vibe may have its own clip for a body state, so a move that starts and ends in that Vibe's outfit meets the idle with no outfit pop.
// Vibe id (the unit's main Vibe) to {state: clip id}. A state not listed keeps the owner's body spec clip (data/moves/body-<owner>-<state>.json). Grace's Craft Artist (grace_craft, stdanim5w) keeps its approved apron idle grace_ca_idle and has the other 10 standard states of the Animation Studio (grace_art_std_*; grace_art_std_idle, runstart and tired are baked and not wired), her Performer (grace_stage, stdanim5w) has 11 (grace_perf_std_*; runstart and tired baked, not wired); Tom's Frequent Flier and Star Baker
// have the 13 standard clips of the Animation Studio; Rose's Lamby Lover (rose_cozy, stdanim3e) and Prankster (rose_prank, stdanim3f) have 11 each (idle, hit, dodge, ko, guard, guardidle, run, give, cast, levelup, victory; runstart and tired baked, not wired). For Tom's two: (idle, guard, guardidle, hit, dodge, ko, run, give, cast; runstart and tired are baked and not wired; victory and levelup stay Tom's own).
const B3C_VIBE_STATE={
  deedee_cook:{idle:'deedee_cook_std_idle',hit:'deedee_cook_std_hit',dodge:'deedee_cook_std_dodge',ko:'deedee_cook_std_ko',guard:'deedee_cook_std_guard',guardidle:'deedee_cook_std_guardidle',run:'deedee_cook_std_run',give:'deedee_cook_std_give',cast:'deedee_cook_std_cast',levelup:'deedee_cook_std_levelup',victory:'deedee_cook_std_victory'},
  deedee_neat:{idle:'deedee_neat_std_idle',hit:'deedee_neat_std_hit',dodge:'deedee_neat_std_dodge',ko:'deedee_neat_std_ko',guard:'deedee_neat_std_guard',guardidle:'deedee_neat_std_guardidle',run:'deedee_neat_std_run',give:'deedee_neat_std_give',cast:'deedee_neat_std_cast',levelup:'deedee_neat_std_levelup',victory:'deedee_neat_std_victory'},
  deedee_nurse:{idle:'deedee_nurse_std_idle',hit:'deedee_nurse_std_hit',dodge:'deedee_nurse_std_dodge',ko:'deedee_nurse_std_ko',guard:'deedee_nurse_std_guard',guardidle:'deedee_nurse_std_guardidle',run:'deedee_nurse_std_run',give:'deedee_nurse_std_give',cast:'deedee_nurse_std_cast',levelup:'deedee_nurse_std_levelup',victory:'deedee_nurse_std_victory'},
  grace_craft:{idle:'grace_ca_idle',hit:'grace_art_std_hit',dodge:'grace_art_std_dodge',ko:'grace_art_std_ko',guard:'grace_art_std_guard',guardidle:'grace_art_std_guardidle',run:'grace_art_std_run',give:'grace_art_std_give',cast:'grace_art_std_cast',levelup:'grace_art_std_levelup',victory:'grace_art_std_victory'},
  grace_stage:{idle:'grace_perf_std_idle',hit:'grace_perf_std_hit',dodge:'grace_perf_std_dodge',ko:'grace_perf_std_ko',guard:'grace_perf_std_guard',guardidle:'grace_perf_std_guardidle',run:'grace_perf_std_run',give:'grace_perf_std_give',cast:'grace_perf_std_cast',levelup:'grace_perf_std_levelup',victory:'grace_perf_std_victory'},
  tom_flier:{idle:'tom_ff_std_idle',guard:'tom_ff_std_guard',guardidle:'tom_ff_std_guardidle',hit:'tom_ff_std_hit',dodge:'tom_ff_std_dodge',ko:'tom_ff_std_ko',run:'tom_ff_std_run',give:'tom_ff_std_give',cast:'tom_ff_std_cast'},
  tom_baker:{idle:'tom_sb_std_idle',guard:'tom_sb_std_guard',guardidle:'tom_sb_std_guardidle',hit:'tom_sb_std_hit',dodge:'tom_sb_std_dodge',ko:'tom_sb_std_ko',run:'tom_sb_std_run',give:'tom_sb_std_give',cast:'tom_sb_std_cast'},
  rose_cozy:{idle:'rose_cozy_std_idle',hit:'rose_cozy_std_hit',dodge:'rose_cozy_std_dodge',ko:'rose_cozy_std_ko',guard:'rose_cozy_std_guard',guardidle:'rose_cozy_std_guardidle',run:'rose_cozy_std_run',give:'rose_cozy_std_give',cast:'rose_cozy_std_cast',levelup:'rose_cozy_std_levelup',victory:'rose_cozy_std_victory'},
  rose_prank:{idle:'rose_prank_std_idle',hit:'rose_prank_std_hit',dodge:'rose_prank_std_dodge',ko:'rose_prank_std_ko',guard:'rose_prank_std_guard',guardidle:'rose_prank_std_guardidle',run:'rose_prank_std_run',give:'rose_prank_std_give',cast:'rose_prank_std_cast',levelup:'rose_prank_std_levelup',victory:'rose_prank_std_victory'}};
// tier0std1, tier0fix1 (cards c-tier0std1, c-tier0fix1): the Vibes whose dodge and guard lowering are Tier 0: no video bought. Tom after his watch (2026-12-12 00:55): "Keep ONLY guard_out (reversed guard),
// runstop (reversed runstart), and ddg (dodge) in Tier 0"; the hit, the knock-out and the level up are video in every fight. The dodge is the person's own dodge keyframe picture, cut in and out whole and
// moved sideways by the game (engine/b3-tier0.js); lowering the guard is the guard video's rise played backward. Vibe id to {clip: the two pictures baked by tools/studio/bake_tier0.py (stand, ddg),
// states: which of dodge and guard_out (left out: both), review: true = played only while the review switch is on (b3t0Review; the Battle Lab's ?tier0=1 and tools/tier0_test.py)}.
// Deedee's Registered Nut is the review row: her kit's dodge video and its own guard lowering stay in every story fight until Tom says swap (brief: "Existing clips stay in the game until a new one passes and Tom says swap").
const B3C_TIER0={deedee_nurse:{clip:'deedee_nurse_std_t0',review:true}};
// tier0fix1 (Tom 2026-12-12 00:55: "chain ko1 (idle -> koa) directly into ko2 (koa -> kob) with ZERO hold/freeze gap"): the pictures of a kit's knock-out clip that repeat the one before them (the kneel held at the
// end of the first bridge, and a repeated picture here and there), which the game skips (b3cKoJoin, engine/b3-clips.js). Clip id to {n: its picture count, drop: [first, last] ranges}. Written by
// python3 -I tools/studio/ko_join.py <clip id>, never by hand; python3 -I tools/studio/ko_join.py --check fails when a row is not what the measure gives. A new kit's knock-out clip gets its row when it is baked.
const B3C_KO_JOIN={
  deedee_nurse_std_ko:{n:39,drop:[[14,19]]},
  deedee_cook_std_ko:{n:39,drop:[[14,19],[32,35]]},
  deedee_neat_std_ko:{n:39,drop:[[12,19]]},
  rose_prank_std_ko:{n:39,drop:[[13,19]]},
  rose_cozy_std_ko:{n:39,drop:[[14,19],[33,33]]},
  grace_art_std_ko:{n:39,drop:[[14,20],[23,23]]},
  grace_perf_std_ko:{n:39,drop:[[12,19],[21,21],[33,33]]},
  tom_ff_std_ko:{n:39,drop:[[14,19]]},
  tom_sb_std_ko:{n:39,drop:[[11,19]]}};
// levelup1 (Tom 2026-12-05 22:39: "each character who levels up will perform a level up animation while their level up music plays"): `levelup` is a standard body state beside victory,
// body:<owner>:levelup, played once on the battle screen while the victory card runs its level-up sequence (engine/feel.js b7ShowCard, engine/b3-play.js b3LvBegin). The states, in the order the Battle Guide lists them:
// levelupswap1: the family members whose new proud-stance victory video is not baked yet; their victory state shows their levelup clip (engine/b3-clips.js b3cVictoryFallback). Remove an id when that person's victory is baked; delete this list with the fallback when it is empty.
const B3_VICTORY_WAITING=['grace','deedee','boppy','tnb','amy','justin','olivia'];
const B3_STD_STATES=['idle','guard','guardidle','hit','dodge','ko','victory','levelup','run'];
// A person with no levelup video (Ilan, Bobby, Nara, anyone before their video is made) keeps the idle loop and gets the glow the game draws (b3LvGlow); a painted still is never used (CLAUDE.md "No painted poses in battle").
// Their turn in the sequence lasts the level-up jingle, or this many seconds when no jingle plays (sound off, not loaded).
const B3_LEVELUP_GLOW=1.8;
