# wct keyframes prep (Rose, Prankster Capstone, Mega Whoopee-Cushion Trap, remade, 10.0 s after the kept 1.5 s banner)

Zip 2026-12-11 (`e7a412c7-wct.zip`, five Gemini files with raw names). Free prep only. Script: `tools/polish/wct_prep.py`. Nothing paid, nothing run on fal or Bria. Card c-rosekf24.

## Mapping (by eye)

| Keyframe | Gemini file (`Gemini_Generated_Image_3hg8j43hg8j43hg8...`) | What it shows |
|---|---|---|
| wct-A | `.jpeg` (no suffix) | crouched low, both hands hold the flat pink whoopee cushion at knee height, neck of the cushion toward the viewer's left, closed-lip grin |
| wct-B | `(1).jpeg` | still crouched, leaning further forward, both arms forward and low, hands open and empty, big grin looking down ahead |
| wct-C | `(2).jpeg` | standing, knees slightly bent, shoulders up, both hands pressed over her ears, eyes shut tight, huge grin |
| wct-D | `(3).jpeg` | standing tall, both hands on hips, chin slightly up, eyes open, closed-lip cheeky grin |
| wct-Dopen | `(4).jpeg` | same body, outfit and face as D, mouth open |

All five are 1530x2720 (exact 2.125x to 720x1280), resized with a box filter, border-connected grey within 14 levels of #808080 snapped to exact #808080. All four corners of every output are exactly #808080.

## Anchor

`art/raw/stage/studio-rose-silly-idle-grey.png` (read only): top 353, feet row 1097, height 745, foot x-centre 355.0. Same blue SILLY tee as every frame, so no outfit mismatch.

## Alignment (limit 6 px; nothing exceeded it, nothing flagged)

| Frame | Before (top / feet / h / foot x) | Shift | After |
|---|---|---|---|
| wct-A (crouch, feet row only) | 437 / 1101 / 665 / 358.0 | dy -4 | feet 1097 |
| wct-B (crouch, feet row only) | 490 / 1102 / 613 / 358.5 | dy -5 | feet 1097 |
| wct-C (standing, row and x) | 358 / 1100 / 743 / 354.5 | dx 0, dy -3 | feet 1097, x 354.5 (0.5 px from the anchor) |
| wct-D (standing, row and x) | 356 / 1100 / 745 / 354.5 | dx 0, dy -3 | feet 1097, x 354.5 (0.5 px from the anchor) |

C and D came with the same 745 px height and the same foot x as the anchor (within 0.5 px), so no pose frame was more than 6 px off and none is flagged. The crouched frames shed height by design (665 and 613 px), only their feet row was aligned.

## wct-Dopen: mouth and jaw only

Open picture registered to wct-D on the hair rows (dx 0, dy -3, mean abs diff 0.25 on hair, no face used). Mask: convex hull of the changed region below the nose, dilated 9 px, 4 px inner feather, 6248 px, bbox x 254-389, y 565-629. **Outside the mask wct-Dopen is pixel-identical to wct-D (915,352 pixels checked, `outside_mask_identical_to_D` true, asserted in the script and re-checked on the saved PNGs).** Eyes, brows, nose, hair, hands and shirt are wct-D's. Residual inside the mask against the open picture: 15 pixels over 25. Zoom: closed, open source, composite and mask outline looked at, seam not visible, mole and chin line follow the open jaw.

Note for the record: the open source picture also differs from D above the mask (rows 554 to 588, 170 px over 18 on the nose-to-lip line). Those pixels are not taken on purpose; only the mouth and jaw are.

## piccheck (`python3 -I tools/polish/piccheck.py <pic> --anchor art/raw/stage/studio-rose-silly-idle-grey.png --feet 1097`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| wct-A | PASS | PASS | PASS | 1096 | PASS |
| wct-B | PASS | PASS | PASS | 1095 | PASS |
| wct-C | PASS | PASS | PASS | 1096 | PASS |
| wct-D | PASS | PASS | PASS | 1096 | PASS |
| wct-Dopen | PASS | PASS | PASS | 1096 | PASS |

Side by side with the anchor and a feet line: `claude/studio/wct-keyframes-sheet.jpg` (looked at: feet line sits on the soles in all five).

## whoopee1 audit (existing build, nothing changed)

| Item | State |
|---|---|
| Mega cushion pictures | EXIST as separate cutouts: `rose-cushion3q` (inflated, star), `rose-cushionflat` (burst), `rose-tubaburst` (rings and notes), baked in `data/stage/`. Drawn by `engine/b3-whoopee.js`. Note: the inflated one is plump (not flat) and its nozzle points right. |
| **Small whoopee cushion** | **MISSING as a cutout. It exists only inside the keyframe wct-A (and in Tom's old video).** `art/raw/stage/rose-whoopee.png` is an older, different top-down picture that was never baked. It must be made before wiring the 1.9 to 2.6 s floor slide. Cheapest route: cut it from wct-A.png itself (free); a new painted picture is the fallback. |
| 1.5 s banner | KEPT (`B3G_CAPBANNER`, `rose/proud` bust, added by the engine to every Capstone) |
| Banner sound | KEPT (`b3Sfx('banner')` in `b3gCapBannerShow`, plus any `B3G_CAPBANNER.vo` entry for this move id; unchanged) |
| Toot sound | KEPT (`whoopeeFart`, ElevenLabs, `data/sfx-clips.js`) |
| Toot cloud or burst | KEPT (`rose/tubaburst`) |
| Monsters' bounce | KEPT (sit beat 14 px lift and settle; blast sit-pancake 1.34 x .62 then jolt .86 x 1.18) |
| Words | KEPT ("Whoopee Trap!" callout pill) |
| Hit | KEPT (Racket hit on every foe, hit stop 2.8) |
| Status | KEPT (Embarrassed on non-bosses, Shamed plus one Composure pip on bosses; pills 0.18 and 0.22 s apart) |
| Old build length | 6.8 s Capstone; the remake is 10.0 s after the banner, so every beat time in the move file moves (done at wiring, not now) |
| Drawn code to drop at wiring | the move file's `rings` step (`rose/ripple`-style rings, step at 2.4 s): Tom's polish rule says no rings drawn in code |

## Spoken line check

`whoopee1` HAS an existing spoken line: `whoopee_sit`, "Everybody sit down!" (in `data/lines.js` and `data/voice-index.json`, played by the move file's `say` step at `slide.say`). It is kept word for word. "Excuse YOU!" is NOT in the repo, so per Tom's rule ("unless whoopee1 has an existing line") it stays an unwired draft, 7.3 to 8.2 s, pending Tom's approval. "Master of mischief!" (named in the old make sheet) is not in the repo either and is not used. Consequence: wct-A has no open-mouth picture, so "Everybody sit down!" plays on the closed-lip picture unless an open mouth for A is made; wct-Dopen is ready but has no approved line.

## Bridges and cost

`claude/studio/wct-bridges.json`, five requests, each one 0.92 s clip the engine speed-scales to its window: B1 stand to A (0.0-0.6 s), B2 A to B (1.6-2.0 s, release at 1.9 s), B3 B to C (3.4-3.8 s), B4 C to D (6.8-7.2 s), B5 D to stand (9.4-10.0 s). minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion disabled, first and last frame locked. Prompts are Tom's exact text, script-checked: zero left/right words, zero emotion words.

| Item | USD |
|---|---|
| 5 H3 Max 768P bridges at $0.0736 (0.92 s x $0.08 list) | 0.3680 |
| Bria matte estimate, after raw bridge QA (Tom's figure, not priced by a tool) | about 0.65 |
| Total | about 1.02 |
| Worst case on the bridges if billed on delivered length | about 0.65 |

Spent: $0.00. Waits on Tom's GO (card t-wct-bridges-go).

## Risks to look at in the raw clips

1. B1: the cushion appears from behind her back while the first picture shows clasped hands; the bas bridge 1 invented a falling object and a starburst. Watch for invented objects and glow.
2. B2: the cushion must leave her hands and the clip must end empty-handed. The release erase in `tools/clip-bake/bake_clip.py` knows lime, white and lamby only, not pink, so the erase at 1.9 s needs a new rule or a manual cutout at the matte step.
3. B3: a large pose change in 0.92 s.
4. B5: wct-D has hands on hips and the anchor has them together at the waist; the hands must travel there.
