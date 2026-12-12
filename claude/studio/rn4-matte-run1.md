# Registered Nut asw, ccm, wbt, tmb: matte, bake and wire (deedeekf7, card c-deedeekf7, 2026-12-11)

Tom's QA in chat 20:37: 11 of 13 raw bridges pass; ccm2 (cups across her eye, brow, nose bridge, forehead 0.38 to 0.50 s) and wbt2 (stack across cheek and mouth, near hand across chin and lower lip) fail and become free canvas transitions. Bria cap $0.56. No re-roll of any pair.

## Spend (fal, this card)

Every passed clip was cut to its moving pictures first (free), then matted once with bria/video/background-removal/v3 at $0.05 a second, transparent WebM.

| Move | Bridge | Pictures sent | Seconds | Bria v3 | fal request |
|---|---|---|---|---|---|
| asw | asw1-idle-A | 16 | 0.667 | $0.0333 | 01a2688f-1f9d-7e20 |
| asw | asw2-A-B | 14 | 0.583 | $0.0292 | 01a2688f-1fd5-7e13 |
| asw | asw3-B-B2 | 12 | 0.500 | $0.0250 | 01a2688f-1f9d-73b3 |
| ccm | ccm1-idle-A | 14 | 0.583 | $0.0292 | 01a2688f-1f9d-7c83 |
| ccm | ccm3-B-idle | 18 | 0.750 | $0.0375 | 01a2688f-1f9c-7412 |
| wbt | wbt1-idle-A | 14 | 0.583 | $0.0292 | 01a2688f-1fd6-7ab0 |
| wbt | wbt3-B-idle | 16 | 0.667 | $0.0333 | 01a2688f-1f9c-7141 |
| tmb | tmb1-idle-A | 13 | 0.542 | $0.0271 | 01a2688f-1f9c-7993 |
| tmb | tmb2-A-B | 9 | 0.375 | $0.0188 | 01a2688f-2257-7932 |
| tmb | tmb3-B-C | 12 | 0.500 | $0.0250 | 01a2688f-226e-7140 |
| tmb | tmb4-C-idle | 14 | 0.583 | $0.0292 | 01a2688f-22a7-7b52 |
| | **Bria total** | 152 | 6.333 | **$0.3168** (cap $0.56) | |

ccm2 and wbt2: $0.00 (not matted, not re-rolled). Stills and the seven props: $0.00 (holds are the mattes' own pictures; props cut out locally from their flat #808080).

Per move, H3 Max (deedeekf6) plus Bria (this card): asw $0.2208 + $0.0875 = $0.3083; ccm $0.2208 + $0.0667 = $0.2875; wbt $0.2208 + $0.0625 = $0.2833; tmb $0.2944 + $0.1001 = $0.3945. **Grand total $1.2736** (H3 Max $0.9568, Bria v3 $0.3168). No move near the $2 alert.

## What was made (free)

- `tools/clip-bake/rn4_bake.py`: 23 body clips (`data/clips/deedee_<code>_<part>.js`, `art/clips/`). Holds are the matte's own last (or first) picture, so every hold meets its clip at 0.99 to 1.00 outline overlap. Mouth-open holds: only the mouth box of Tom's open keyframe pasted onto the hold (`claude/studio/rn4-mouths.jpg`).
- The two canvas transitions: `deedee_ccm_bump` (A dips 4 and 9 px, B snaps 10 px up and settles) and `deedee_wbt_flip` (A dips 5, 11, 14 px from the hips up, B snaps 9 px up and settles), 6 pictures each, a vertical warp of the holds (`ccm-canvas-bump-sheet.jpg`, `wbt-canvas-flip-sheet.jpg`).
- Seven props as stage objects (`data/stage/deedee-<code>_<name>.js`): asw swipe, ccm cup, wbt folded and wrap, tmb moon, wave and beam; the light props keep their glow as transparency.
- `tools/polish/rn4_wire.py`: the four move files. Engine: anchors `fam_N`, `famhead_N`, `tgt_N`, `tgtfeet_N` (one cup per family member, one blanket per target; a missing one draws nothing). Schema: assembly `timing.late` (the engine already read it) so the Capstone's damage shows with the wave at 5.3 s.
- Lines: `bundle_up` is now "Bundle up! Warm beats cold." (Tom 20:20); new `swab_cold` "Hold still. This'll be cold." and `cherry_hatch` "Down the hatch, everybody! It's cherry!" (the zip drafts; speech synthesis until baked); tmb speaks the baked `moonshot`; `moon_and_back` had no clip and no caller left and was removed.

## Timing changes from the zip specs, with reasons

1. tmb: the baked "I love you to the moon... AND BACK!" has a 0.75 s pause, not 1.1 s. It is said at 1.3 s so "I love you to the moon..." runs 1.7 to 3.1 s; bridge 2 plays in the pause (3.2 to 3.8 s) and "AND BACK!" lands 3.85 to 4.6 s instead of 4.3 s.
2. ccm cups leave at 2.93 s and wbt blankets at 2.67 s: the snap picture of each canvas transition.
3. asw swipe streak sits 26 px in front of the target's middle (the `target_near` anchor put it on the second monster in the three-monster fight).

## Checks

`python3 -I tools/movebench/rn4_test.py` FAILS: [] (schema, part speeds, the engine's own play with no fault, every step at its second, clips and props loaded, lines). Recorded at 951 x 648 in the trio fight: `claude/studio/<move id>-rn4-reel-sheet.jpg`.
