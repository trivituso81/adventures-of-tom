# Pick-Me-Up and Victory bridges: plan and price (2026-12-10). QUOTED, NOT RUN (pickmeup1c)

Cards c-pickmeup1 and c-victory-pilot; Tom's approval cards t-pmu-go and t-vic-go. Exact inputs: `claude/studio/pmu-victory-bridges.json`. Beat sheets: `claude/studio/beats/pick_me_up.json` and `victory-tom.json`. Keyframes: `art/raw/keyframes/tom-shared/` (checked and fixed this session, see the QA table).

Method (Animation Studio): `minimax/h3-max/image-to-video`, 768P, first and last frame locked on two different pictures, prompt expansion disabled, seed 1, one pass per bridge, physical motion words only (no left or right, no emotion metaphors). Then the Bria cut-out, only if the clip passes.

| Bridge | First frame | Last frame | Motion | Length | On screen |
|---|---|---|---|---|---|
| PMU | studio-tom-idle-grey.png | pmu-A.png | head tilts down, the wristwatch hand lifts out palm up, held | 3.0 s | 0.0 to 3.0 s, then the game plays it backward (free) 3.0 to 3.9 s |
| VIC | studio-tom-idle-grey.png | vic-A.png | arms fold, chin lifts, held | 2.0 s | 0.0 to 2.0 s, then the last picture is held; played backward (free) as the level-up lead-in |

The mouth stills (pmu-A closed, pmu-Aopen open) are game-swapped pictures, not a video, so they cost nothing.

## Keyframe QA (free, this session)

| Check | pmu-A | pmu-Aopen | vic-A |
|---|---|---|---|
| Received as | 1530 x 2720 JPEG | 1530 x 2720 JPEG | 1530 x 2720 JPEG |
| Resized to 720 x 1280 PNG | yes | yes | yes |
| Background | flat exact #808080 (was about 124 with JPEG noise; 87 percent of pixels are exactly 128 now) | same | same |
| Feet row | 1101, shifted up 1 px to match the anchor (1101) | same | same |
| Head top / foot x range | 334 / 248 to 474 (anchor 335 / 248 to 475) | same | same |
| Mouth composite | n/a | mouth and jaw box (x 280 to 392, y 500 to 602, 10 px feather) taken from the open picture; every pixel outside the box is identical to pmu-A (checked) | n/a |
| Broken pose or visual error | none: hand out palm up, far hand at his side, no prop, watch on the extended hand | none: only mouth and jaw differ | none: arms folded, watch visible, brow raised, calm smile |

The open-mouth picture as received also had wider eyes than pmu-A; the composite keeps pmu-A's eyes and brows. The files were not on main when checked; this session saved the fixed PNGs into `art/raw/keyframes/tom-shared/`.

## Price (fal estimate_cost, exact for the clips; Bria is not covered by the estimate tool, so its listed $0.14 a second is used)

| | Pick-Me-Up (c-pickmeup1) | Victory (c-victory-pilot) |
|---|---|---|
| H3 Max clip at $0.08 a second | 3.0 s = $0.24 | 2.0 s = $0.16 |
| Bria cut-out at $0.14 a second | 3.0 s = $0.42 | 2.0 s = $0.28 |
| **Quote (pictures are Tom's, so $0.00 for them)** | **$0.66** | **$0.44** |
| Most it can cost (a clip may run up to 0.7 s over, and then so does its cut-out) | $0.81 | $0.59 |
| Cap | $1.00 | $0.70 |
| Sparkle (Art Library, xAI, separate) | about $0.05 | none |

The $0.12 for the three Nano Banana pictures is out of both quotes. The two tests are a clip then a cut-out; Claude checks the clip's real frames before paying for the cut-out and stops if the clip failed. Pick-Me-Up spend so far $0.00; Victory $0.00.

## After Tom's go

1. Run the clip once through the fal connector (inputs exactly as in the json), save to `art/raw/clips/`, log it with `python3 tools/polish/spend.py add <move> <usd> "<what>" --endpoint minimax/h3-max/image-to-video --n 1`.
2. Check first and last frames against the keyframes, feet row, hands and face, with a contact sheet.
3. Only if it passes, run the Bria cut-out and log it. If it fails, stop and show Tom the frames (two misses the same way is the stop-loss).
4. Bake and wire in a later push (Pick-Me-Up: reverse and lipsync parts; Victory: bake with `--key exact`, off `B3_VICTORY_WAITING`).
