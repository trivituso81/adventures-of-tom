# fil keyframes prep (Rose, Lamby Lover Skill 3, The Floor Is Lava!, 7.0 s)

Zip from Tom, 2026-12-11 (`8a16016a-fil.zip`, six raw Gemini files, pink bunny hoodie). Free prep only. Script: `tools/polish/fil_prep.py`. Nothing paid, nothing run on fal or Bria. Spent: $0.00. Card c-rosekf14.

## Mapping (by eye, matches Tom's list exactly)

| Keyframe | Gemini file | Size | What it shows |
|---|---|---|---|
| fil-A | `Gemini_Generated_Image_j2ls1pj2ls1pj2ls.jpeg` | 1530x2720 | knees a little bent, leaning forward; Lamby against her chest in the ear-side hand; nose-side arm pointing straight out and down at the floor ahead; mouth closed |
| fil-Aopen | `Gemini_Generated_Image_a5qnvqa5qnvqa5qn.jpeg` | 1530x2720 | same pointing pose, mouth wide open, shouting |
| fil-B | `Gemini_Generated_Image_j2ls1pj2ls1pj2ls(1).jpeg` | 1530x2720 | hop pose, knees bent, feet close together, Lamby against her chest, nose-side arm out to the side, grin |
| fil-prop-cushion | `Gemini_Generated_Image_a5qnvqa5qnvqa5qn(1).jpeg` | 1530x2720 | fat square pastel blue couch cushion, piped edges, centre tufted button, low three-quarter, lying flat |
| fil-prop-lava | `Gemini_Generated_Image_a5qnvqa5qnvqa5qn(2).jpeg` | 1530x2720 | wide puddle of bubbling orange-red lava, darker crust border, lying flat |
| fil-prop-lavasplash | `Gemini_Generated_Image_fy3mudfy3mudfy3m.jpeg` | 1530x2720 | painted upward burst of orange-red lava blobs and droplets |

All six go to 720x1280 PNG with a box filter (2.125x exact). Border-connected grey within 14 levels of #808080 is snapped to exact #808080; all four corners of every file are (128,128,128). The outfit matches the anchor (bunny-print hoodie, cream floral skirt, pink leggings, pink sneakers, pink bow headband). Lamby is the faded grey-beige plush. The anchor is `art/raw/stage/studio-rose-cozy-idle-grey.png` as Tom named it (the brief's per-Vibe table still says the candy anchor for Lamby Lover; Tom's work order wins, same as bst): top 334, feet row 1097, height 764, foot x-centre 356.5.

## Alignment (feet row only, bent-knee and hop poses)

| Frame | Before (top / feet / h / foot x) | Shift | After (feet row / foot x) |
|---|---|---|---|
| fil-A | 336 / 1098 / 763 / 357.0 | dx 0, dy -1 | 1097 / 357.0 |
| fil-B | 333 / 1098 / 766 / 373.0 | dx 0, dy -1 | 1097 / 373.0 |

Both are 1 px from row 1097, inside the 6 px limit, so no clamp was needed. No x shift by design: a bent-knee or hop pose has no stable feet x-centre (fil-B's feet sit 16.5 px right of the anchor's centre, fil-A's 0.5 px). Heights 763 and 766 against the anchor's 764.

## fil-Aopen: mouth and jaw only

The open picture is a separate Gemini generation, so it was registered to fil-A on the bow, hair and forehead rows only (dx 0, dy -1, mean abs diff 0.733, no face used). Mask: convex hull of the changed mouth, chin and jaw region (search window x 262 to 349, rows 576 to 639, below the nostril line), dilated 9 px, 4 px inner feather, 4,643 px, bbox x 258-353, y 572-636. Outside the mask fil-Aopen is pixel-identical to fil-A (916,957 pixels checked, `outside_mask_identical_to_A` true). Residual inside the mask against the open picture: 11 pixels over 25.

Two things differ from bst, flagged:

1. **The beauty mark moves with the jaw.** Rose's mark beside the lower lip is in BOTH pictures here (bst's open picture had lost it). It sits at (284.0, 606.5) in fil-A and 3.7 px right, 5.2 px lower (287.7, 611.7) in the open picture, because the jaw drops when the mouth opens. Both positions are inside the mask, so the composite holds exactly one mark, the open picture's (asserted: 1 mark in the composite). My first version carved the mark out like bst did and left a notch in the wrong place; the diff map showed why, so the carve is gone.
2. **First mask reached the nose.** The window was moved to start below the nostril line. What still differs outside the mask is 1 px outline noise only (nose bridge, left cheek edge): 460 px over 18 after blur, 141 px over 40 unblurred, all in thin outline lines, none in the mouth, chin or jaw. They stay fil-A's, so a short step of about 1 px can show where the jaw outline meets the cheek outline at the mask edge. Zoom (closed, composite, composite with mask outline): `claude/studio/fil-mouth-zoom.jpg`. All six pictures and the anchor side by side with the feet line: `claude/studio/fil-keyframes-sheet.jpg`.

Checked again on the saved files: `fil_prep.py` reproduces all six PNGs byte for byte (`cmp`), fil-A and fil-Aopen differ in 4,578 pixels, bbox x 258-353, y 572-636, and 0 of them are outside the mask.

## piccheck (`python3 -I tools/polish/piccheck.py --anchor art/raw/stage/studio-rose-cozy-idle-grey.png --feet 1097 <png>`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| fil-A | PASS | PASS | PASS | 1097 | PASS |
| fil-Aopen | PASS | PASS | PASS | 1097 | PASS |
| fil-B | PASS | PASS | PASS | 1097 | PASS |

The three props were resized and snapped only (no alignment, no cut-out, not run through piccheck: it checks a figure).

## For Tom's eye (facts from the pictures, nothing redrawn, nothing blocks the bridges)

| Frame | What I see | Why it matters |
|---|---|---|
| fil-B | The open hand is about 85 px (about 11% of her height) below shoulder level, roughly chest height; the brief says shoulder height | Reads as a balance arm, only lower than briefed |
| fil-B | Feet are close together but staggered about half a foot; the heels are only slightly lifted, so "up on her toes" reads weakly | The hop's landing frame; the game lifts her onto the cushion anyway |
| fil-B | The grin shows a little teeth; the brief and your description say closed-lip | The bridge 2 prompt says her lips close and curve upward; the locked last picture wins if they disagree |
| fil-A, fil-B | The face is more frontal and the stance wider than the anchor's near-profile standing pose | Bridge 1 has to turn her from the anchor's near-profile toward the viewer; the locked last picture decides how far |

## Bridges and cost

`claude/studio/fil-bridges.json`, two requests on minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion disabled, first and last frame locked, each ONE 0.92 s clip the engine speed-scales to its window:

| Bridge | From to | Action | On screen | Free reuse |
|---|---|---|---|---|
| B1 | standing to fil-A | Lamby comes from behind her back to her chest as the pointing arm swings out and down at the floor | 0.0 to 0.5 s | played backward 6.4 to 7.0 s |
| B2 | fil-A to fil-B | she crouches and hops straight up, landing on her toes with both feet together | 2.6 to 3.0 s | played backward 5.2 to 5.6 s |

Prompts are script-checked: zero left or right words (hands are named by distance from the camera), zero emotion words, physical motion only, no negations (the bas B1 prompt's "nothing falls, no glow" came back as a falling lamb and a starburst). Held, free and game-drawn: fil-A with fil-Aopen swapped in for the line "The floor is LAVA! Get on a cushion!" (`floor_is_lava`, already in `data/lines.js`; 0.5 s for 2.0 s; no voice generated here), fil-B held 3.0 to 5.2 s, lava, cushion and splash drawn by the game.

fal `estimate_cost`, 2 requests: $0.0736 each, **$0.1472 for two**, confidence exact (0.92 s x $0.08, list price before account discounts); this is before the Bria matte (about $0.13 per passed bridge, quoted separately after Tom's QA). `get_pricing` still lists $0.05 per second, which would be $0.092; the ledger has used the $0.08 list figure for every bridge, so this file does too. Suggested cap $0.15, worst case $0.2592 if billed on delivered length. Ledger: `lamby_floor_is_lava` has $0.00 (the ledger id `the_floor_is_lava` is Nerds Toss, $0.35, not this move). Risks: B1's last picture shows her mouth closed and the lamb already at her chest, so the lamb must come from behind her back, not appear; B2 must land on both feet at the locked fil-B pose with the lamb still held.

Waiting on Tom's GO. Not done: no fal request, no Bria, no line baked or generated, no retry, no second seed.
