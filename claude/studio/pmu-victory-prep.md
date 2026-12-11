# Tom's two shared animations: prep record (2026-12-10, builds pickmeup1b)

Cards: c-pickmeup1 (Pick-Me-Up) and c-victory-pilot (Tom's Victory; this is the "new Tom Victory card", which already existed with Tom's Go on t-victory-stances, so it was updated, not duplicated). Spent: $0.00. Sheets: claude/studio/beats/pick_me_up.json, claude/studio/beats/victory-tom.json (both `beatsheet.py check` print FAILS: []). Keyframe brief: claude/studio/tom-shared-keyframe-brief.md.

## Review against battle spec v12.1 and Tom's rules

| Check | Pick-Me-Up | Victory |
|---|---|---|
| Spec v12.1 | Pick-Me-Up is the shared revive command (4 Pep, revives at 25 percent HP, 7th row of MAIN, section 2.7). It has no Vibe slot in 2.8; it keeps its approved 5.0 s length. | A standard pose, not a spec move: 1.5 to 3 s, silent, held (levelup-plan.md). 2.0 s. |
| Never two people in one video (2.8) | Tom's clip holds only Tom. The sparkle is the thing that crosses; the fallen ally's own knock-out and idle videos swap under a flash. | One person. |
| One action per clip, start and end standing | One clip, anchor to hand out. The game plays it backward (`reverse`, free) to lower the hand, so he ends standing. | One clip, anchor to stance. Backward play is the level-up lead-in (free). |
| Zero painted poses | None. The only pictures are the clip's two end frames; neither is ever drawn in a fight. The mouth pictures pmu-A and pmu-Aopen are the held frames of the same pose, swapped by the engine (`lipsync`, reservecard1), not a painted stand-in. | None. |
| Zero code-drawn shapes | Removed the code-drawn green `glow` step from the draft move file. What remains: the painted sparkle picture, the approved painted `heal-cleanse` effect, a flash (colour wash that hides the video swap, not a shape), a hop of the ally's own video, a chime. | Nothing is drawn. |
| Line timing (E14) | Line moved from 0.3 s to 0.6 s with `late_why`: the mouth pictures only match once the hand is out. Ends closed at 1.8 s, before the sparkle leaves at 2.0 s. | Silent. |

## Outfits and anchor

Both anchor on `art/raw/stage/studio-tom-idle-grey.png` (navy NES tee, grey jeans, white sneakers, wristwatch). The repo shows one battle look for Tom: Vibe changes are held props, not outfits, and every other Tom keyframe brief anchors on the same file. These two moves are shared, so neither needs outfit variants. A second Tom anchor (`studio-tom-carryon-roller-grey.png`) exists in art/raw/stage; I did not open it and neither animation uses it. If Tom ever gets Vibe-specific battle outfits, both videos would have to be remade; nothing in the repo says that is planned.

## Sparkle: new Art Library entry

No existing painted sparkle fits. `prop-vfx-heal-cleanse` is an 8-frame emerald column on black (the burst, already used at the landing); `stage-tom-partystar` is a giant gold star for another move, still a draft on magenta. New entry `stage-tom-sparkle` (Props > Battle stage, 1:1, 384 px, flat #808080, prompt `tools/art-library/prompts/stage-tom-sparkle-v1.txt`), registered as a draft object in `data/moves/move-pick-me-up.json`; the live move is unchanged. Tom presses Generate then Approve; the art-bake Action cuts it. Tom card: t-pmu-sparkle.

## Prices (nothing paid; both need Tom's taps on a studio card)

Rates read from fal on 2026-12-10 with the connector's get_pricing: H3 Max (`minimax/h3-max/image-to-video`) $0.05 a second, Bria video background removal $0.14 a second. `google/nano-banana-2.1/edit` lists "1 unit, $1", which is not a per-picture price, and fal's estimate_cost timed out three times, so the picture stays at the repo's booked $0.04 (unverified). The repo books H3 Max at $0.08 a second (docs/STUDIO_API.md, from batch 1's billing). Both columns are shown; the approval number is the booked one, the higher of the two (the rule in STUDIO_API.md).

| Line | Pick-Me-Up | Victory |
|---|---|---|
| Pictures (Nano Banana 2.1 edit, 1K) | 2 x $0.04 = $0.08 | 1 x $0.04 = $0.04 |
| Clip, H3 Max 768P | 3.0 s: $0.24 booked, $0.15 at fal's list rate | 2.0 s: $0.16 booked, $0.10 at fal's list rate |
| Cut-out, Bria | 3.0 s x $0.14 = $0.42 | 2.0 s x $0.14 = $0.28 |
| **fal total (the studio card)** | **$0.74 booked, $0.65 at list rate** | **$0.48 booked, $0.42 at list rate** |
| Most it can cost (a clip may run 0.7 s long) | $0.89 booked | $0.63 booked |
| Card cap | $1.00 | $0.70 |
| Sparkle (Art Library, xAI, separate tap) | about $0.05 | none |

The $0.62 in the request does not match the rates: it is the old beat sheet's 0.08 + 0.50 + 0.04, where the clip and its cut-out were guessed at $0.50 together; the cut-out alone is $0.42. Victory's $0.48 matches. Pick-Me-Up all in, with the sparkle, is $0.79 booked.

## Update 12-10 (pickmeup1c): keyframes supplied

Tom supplied pmu-A, pmu-Aopen and vic-A. With the three pictures his, the quotes drop the $0.12 for pictures: Pick-Me-Up $0.66 (clip $0.24 plus cut-out $0.42, most $0.81, cap $1.00), Victory $0.44 (clip $0.16 plus cut-out $0.28, most $0.59, cap $0.70). The clip prices are exact from fal's estimate at $0.08 a second (my earlier $0.05 a second list reading was wrong for this input). Plan and QA: `claude/studio/pmu-victory-bridges-plan.md`.
