# Pipeline 2.0 bake-off, run 1: H3 Max against H3 Max Turbo (pipev2bake, 2026-12-11)

**Tom's verdict (12-11 22:46, card t-pipev2-turbo-verdict): YES.** "Gate 5 visual audit PASSED (all 3 Turbo pairs matched or beat H3 Max on literal frames)." Tier 1 is Turbo, and wider than this run tested: guard, guardidle, victory, give, cast, tired, and the first pass of a custom move's bridge (tier1turbo1; the routing is in `claude/studio/standard-animations-brief.md`).

Card c-pipev2bake. Tom's APPROVE: 12-11 22:07 ("$0.3312 exact hard ceiling ... zero retries, zero Bria/matting spend"). Batch file: `claude/studio/pipev2-bakeoff.json`. Raw numbers: `claude/studio/pipev2-bakeoff/metrics.json`.

## What was run

| Fact | Value |
|---|---|
| Requests | 6, each sent ONCE through `tools/studio/fal_dispatch.py` (plan, reserve, sent, complete, telemetry, release). `MAX_SAME_PAIR_RUNS = 1`. No retry, no second seed |
| Settings | 0.92 s asked, 768P, seed 1, prompt expansion off, first and last frame locked, the same 40-word prompt for both models of a pair, no left or right word |
| Pictures | uploaded from the repo at commit cb8420b and checked byte for byte against the files the dispatcher hashed |
| Delivered | every clip 768 x 1344, 24 pictures a second, 22 pictures, 0.917 s |
| Matte | Stage 0 only (free, local). Nothing was sent to BiRefNet or Bria: the quote carries no matte allowance |
| Booked in the ledger | 3 x $0.0736 + 3 x $0.0368 = $0.3312 at list price, shard `art/ledger/spend/20261212_062133_bake-20261211-2215_pipev2_bakeoff.jsonl` |
| fal balance (the costs-sync Action in dry-run mode; it reads whole cents) | $32.61 at 10:18 pm before, $32.30 at 10:21 pm and again at 10:26 pm after: down $0.31, give or take one cent of rounding. That is under the $0.3312 list quote; fal's estimate says account discounts apply at billing |
| Session and lease | `bake-20261211-2215`; lease released |

## The six clips

| File | fal request id |
|---|---|
| `art/raw/clips/pipev2-bakeoff/pair1-tom-max.mp4` | 01a268e8-94e1-7b71-bb2f-b9161587cedd |
| `art/raw/clips/pipev2-bakeoff/pair1-tom-turbo.mp4` | 01a268e8-94e1-7e33-b4a8-1968d60e880d |
| `art/raw/clips/pipev2-bakeoff/pair2-rose-max.mp4` | 01a268e8-951d-7743-abe9-a14e1131e016 |
| `art/raw/clips/pipev2-bakeoff/pair2-rose-turbo.mp4` | 01a268e8-951c-77c1-8b1d-696b15220c93 |
| `art/raw/clips/pipev2-bakeoff/pair3-deedee-max.mp4` | 01a268e8-94e1-7e33-b4a8-1959109fa47e |
| `art/raw/clips/pipev2-bakeoff/pair3-deedee-turbo.mp4` | 01a268e8-951a-7a71-a3a0-3a96e38dbace |

Download address of each: `https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/clips/pipev2-bakeoff/<file name>`.

## Metrics ($0.00)

| Pair | Model | Exact prompt used | Start / end RMSE | Foot drift px (start / end) | Face SSIM mid-clip vs start / end picture; gate occlusion | Outline sharpness (ratio to Max) | Stage 0 halo % | Mass % (lowest to highest) | Max jump % | Gate status |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 Tom Star Baker | H3 Max | Locked camera, flat grey background. The man brings both hands from behind his back holding a giant glass jar of bubbly cream sourdough starter up to his chest, tilted forward. Brows high, eyes on the jar, a giant proud grin. | 8.08 / 7.90 | 1 / 1 | 0.551 / 0.713; not covered (0 frames, lowest match 0.63) | 13,229 (1.000) | 2.10 | 100.0 to 109.2 | 2.70 | ESCALATE_BIREFNET_V2 (halo), reported, not sent |
| 1 Tom Star Baker | H3 Max Turbo | Locked camera, flat grey background. The man brings both hands from behind his back holding a giant glass jar of bubbly cream sourdough starter up to his chest, tilted forward. Brows high, eyes on the jar, a giant proud grin. | 8.06 / 7.80 | 1 / 1 | 0.560 / 0.792; not covered (0 frames, lowest match 0.63) | 13,240 (1.001) | 1.69 | 99.7 to 109.4 | 3.98 | ESCALATE_BIREFNET_V2 (halo), reported, not sent |
| 2 Rose Prankster | H3 Max | Locked camera, flat grey background. Her hands unclasp. The nose-side hand dips to her hip, then lifts to chest height holding a round silver buzzer with a red button in its palm. The ear-side hand cups beside it. Feet planted. | 7.20 / 6.91 | 1 / 1 | 0.356 / 0.343; not covered (0 frames, lowest match 0.62) | 7,293 (1.000) | 0.29 | 99.8 to 103.2 | 2.38 | PASS |
| 2 Rose Prankster | H3 Max Turbo | Locked camera, flat grey background. Her hands unclasp. The nose-side hand dips to her hip, then lifts to chest height holding a round silver buzzer with a red button in its palm. The ear-side hand cups beside it. Feet planted. | 7.27 / 6.89 | 1 / 1 | 0.373 / 0.361; not covered (0 frames, lowest match 0.65) | 6,903 (0.947) | 0.28 | 99.8 to 105.1 | 2.79 | PASS |
| 3 Deedee Registered Nut | H3 Max | Locked camera, flat grey background. The person raises both forearms and crosses them in an X in front of the chest, a clear grey gap between hands and face, nose, mouth and both eyes visible. Chin tucks, knees bend slightly. | 7.36 / 6.69 | 1 / 1 | 0.257 / 0.301; not covered (0 frames, lowest match 0.49) | 6,853 (1.000) | 0.13 | 99.9 to 107.2 | 3.05 | PASS |
| 3 Deedee Registered Nut | H3 Max Turbo | Locked camera, flat grey background. The person raises both forearms and crosses them in an X in front of the chest, a clear grey gap between hands and face, nose, mouth and both eyes visible. Chin tucks, knees bend slightly. | 7.39 / 6.67 | 1 / 0 | 0.391 / 0.486; not covered (0 frames, lowest match 0.53) | 6,848 (0.999) | 0.10 | 100.0 to 107.6 | 3.74 | PASS |

How each number is taken:

| Column | Measure |
|---|---|
| Start / end RMSE | the gate's check a: the clip's first picture against the start PNG and its last against the end PNG, over every pixel that is figure in either, 2 px along the outline left out, both blurred 1.2 px (limit 9.0) |
| Foot drift | lowest figure row of the clip's picture against the PNG's (limit 4 px) |
| Face SSIM | the eye-nose-mouth box found in the start picture, followed through the clip; the box at picture 12 of 22 compared (structural similarity, grey, 11 px Gaussian window) with the same box of the start PNG, and with the end PNG at the place the track ends. A face that changes expression on purpose lowers it; read it Turbo against Max |
| Gate occlusion | the gate's check e: frames in a row whose face match is under 0.30 (2 or more fail) |
| Outline sharpness | variance of the 3 x 3 Laplacian of the grey picture over the pixels within 3 px of the figure's outline, mean over the 22 pictures; the ratio is Turbo over Max |
| Stage 0 halo | check d after halofix1: share of the outer 3 px of the free cut-out that reads backdrop grey on BOTH swatches (limit 1.5%) |
| Mass, max jump | check b: opaque area against the straight line from first to last picture (82% to 118%), and the largest change between two pictures (limit 4.0%) |

## What the frames show (looked at: `claude/studio/pipev2-bakeoff/sheet_pair1.jpg` to `sheet_pair3.jpg` and the three zooms)

| Pair | Both models | Turbo against Max |
|---|---|---|
| 1 Tom Star Baker | Stands, then the jar fades in low at his hip as a see-through shape (pictures 3 to 5), rises to his chest by picture 8 and is held with a grin to the end. His eyes are shut on pictures 4 to 6. The label is garbled until about picture 7 and reads BREADY MERCURY from 8 on | Turbo's jar is a little more see-through on pictures 3 and 4. Otherwise the same |
| 2 Rose Prankster | Hands unclasp, head bows with eyes shut (pictures 8 to 14), a hand goes to her hip, the red buzzer appears there on picture 12 and is in her palm at chest height by 15; eyes open at 15 | Turbo shows a blurred red smear at the hip on pictures 11 and 12 before the buzzer forms; Max shows it whole on 12 |
| 3 Deedee Registered Nut | Eyes shut from about picture 4 to 7. One open hand swings out wide to the side on picture 8. On pictures 10 and 11 the forearms pass in front of her mouth and nose (on Max her fists still hide the mouth on 12), with a see-through smear of an arm over her cheek on 11. The X sits below her chin from picture 13, face clear, to the end | Turbo covers her face a little less: the nose and mouth part of the face box never matches below 0.44, against 0.25 on Max |

## Verdict by the written rule

The rule (`pass_rule` of the batch file): Turbo passes when, on all three pairs, its clip passes the QA gate wherever the H3 Max clip does and Tom's eye sees no loss.

| Pair | H3 Max at the gate | Turbo at the gate | Turbo no worse |
|---|---|---|---|
| 1 | not passed: halo 2.10% | not passed: halo 1.69% | yes |
| 2 | PASS | PASS | yes |
| 3 | PASS | PASS | yes |

The gate half of the rule is met. Differences that are real but small: Turbo's largest picture-to-picture change is higher on all three pairs (3.98% against 2.70%, 2.79% against 2.38%, 3.74% against 3.05%), and on pair 1 it sits 0.02 under the 4.0% limit; its outline is as sharp on pairs 1 and 3 and 5% softer on pair 2. The eye half of the rule is Tom's (card t-pipev2-turbo-verdict); Tier 1 changes in the brief only after he says so.

## Two things the gate got wrong on these clips (facts, nothing changed)

| Check | What happened | Evidence |
|---|---|---|
| d) halo, pair 1 | Both Tom clips read over 1.5% and get ESCALATE_BIREFNET_V2. The counted pixels are neutral grey things of the picture itself, not backdrop left in the edge: the glass rim of the jar (grey glass round a cream inside) and the edges of his grey shoes. Over the dark swatch the cut-out looks right | `zoom_pair1_halo.jpg`; on the worst Max picture 116 of the 209 counted pixels lie in the jar's rows and 57 in the shoes' rows; before the jar appears the clips read 0.61% (Max) and 0.38% (Turbo) |
| e) face corridor, pair 3 | By eye the forearms cover Deedee's mouth and nose on pictures 10 and 11 in both models (and her mouth on 12 on Max), against the prompt ("nose, mouth and both eyes visible"). The check says not covered: the whole face box never matches below 0.49 (limit 0.30) because her eyes stay in view | `zoom_pair3.jpg`; whole box lowest 0.49 Max, 0.52 Turbo; the nose and mouth part of the box alone reads as low as 0.25 on Max and 0.44 on Turbo (pictures 7 to 10; a changed expression lowers it too, so it is a pointer, not yet a check) |

Nothing was sent up the matting ladder for pair 1: the bake-off quote has no matte allowance, and by eye the cut-out is not at fault.
