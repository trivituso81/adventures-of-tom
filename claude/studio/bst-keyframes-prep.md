# bst keyframes prep (Rose, Lamby Lover Skill 2, Backup-Lamby Snuggle Tuck, 5.0 s)

Zip from Tom, 2026-12-11 (`4ed33889-bst.zip`, five raw Gemini files, pink bunny hoodie). Free prep only. Script: `tools/polish/bst_prep.py`. Nothing paid, nothing run on fal or Bria. Spent: $0.00.

## Mapping (by eye, matches Tom's list)

| Keyframe | Gemini file | Size | What it shows |
|---|---|---|---|
| bst-A | `Gemini_Generated_Image_8frzs58frzs58frz.jpeg` | 1440x2560 | standing in the bunny hoodie, both hands hold white Backup Lamby at chest height, closed smile, eyes down on him |
| bst-Aopen | `Gemini_Generated_Image_6cwwil6cwwil6cww.jpeg` | 1530x2720 | same pose, mouth open speaking |
| bst-B | `Gemini_Generated_Image_8frzs58frzs58frz(1).jpeg` | 1440x2560 | standing tall, chin up, both hands open and empty with the palms up, closed smile, looking up |
| bst-prop-blanket | `Gemini_Generated_Image_6cwwil6cwwil6cww(1).jpeg` | 1530x2720 | pastel lilac fleece blanket, small white lamb print, rumpled, three-quarter |
| bst-prop-backuplambysit | `Gemini_Generated_Image_6cwwil6cwwil6cww(2).jpeg` | 1530x2720 | white plush Backup Lamby sitting upright, legs out in front, three-quarter |

All five go to 720x1280 PNG with a box filter (2.0x and 2.125x exact). Border-connected grey within 14 levels of #808080 is snapped to exact #808080; all four corners of every file are (128,128,128). The outfit matches the anchor (bunny print on the hoodie checked at 3x on A and B).

## Anchor

`art/raw/stage/studio-rose-cozy-idle-grey.png` (byte for byte the file Tom attached): top 334, feet row 1097, height 764, foot x-centre 356.5.

## Alignment

| Frame | Before (top / feet / h / foot x) | Shift | After (feet row / foot x) |
|---|---|---|---|
| bst-A | 335 / 1098 / 764 / 356.5 | dx 0, dy -1 | 1097 / 356.5 |
| bst-B | 332 / 1098 / 767 / 357.0 | dx 0, dy -1 | 1097 / 357.0 |

Both are inside the 6 px limit, so no clamp was needed. bst-B's foot x-centre is 0.5 px from the anchor, below the one-pixel step, so dx stays 0.

## bst-Aopen: mouth and jaw only

The open picture is a separate Gemini generation at another size, so it was registered to bst-A on the bow, hair and forehead rows only (dx 0, dy -1, mean abs diff 1.83, no face used). Mask: convex hull of the changed mouth region (rows 572 to 626, columns 270 to 345), dilated 9 px, 4 px inner feather, 2,591 px, bbox x 272-336, y 576-629. It stays off the hair, the lamb's wool and the eyes. Outside the mask bst-Aopen is pixel-identical to bst-A (919,009 pixels checked, `outside_mask_identical_to_A` true). Residual inside the mask against the open picture: 0 pixels over 25.

One decision, flagged: Rose's beauty mark beside the lower lip (284, 605) is in bst-A and missing from the open picture, and the mask reached it. I carved a 6 px circle out of the mask so it stays bst-A's; without that the mark would blink out whenever she speaks. It is the one place the composite is not a plain mouth-and-jaw paste. Zoom (closed, open, mask outline): `claude/studio/bst-mouth-zoom.jpg`. All six pictures side by side with the feet line: `claude/studio/bst-keyframes-sheet.jpg`.

## piccheck (`--anchor art/raw/stage/studio-rose-cozy-idle-grey.png --feet 1097`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| bst-A | PASS | PASS | PASS | 1096 | PASS |
| bst-Aopen | PASS | PASS | PASS | 1096 | PASS |
| bst-B | PASS | PASS | PASS | 1096 | PASS |

## Props

`bst-prop-blanket.png` and `bst-prop-backuplambysit.png` were resized and snapped only (no alignment, no cut-out). The sitting Backup Lamby is the one the bas wiring was waiting for (card c-rosekf11 swaps it in). `art/raw/stage/rose-backuplamby.png` (Backup Lamby in flight) already exists and was skipped.

## Bridges and cost

`claude/studio/bst-bridges.json`, three requests on minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion disabled, first and last frame locked, each ONE 0.92 s clip the engine speed-scales to its window:

| Bridge | From to | Action | On screen |
|---|---|---|---|
| B1 | standing to bst-A | both hands bring Backup Lamby out from behind her back up to her chest | 0.0 to 0.6 s |
| B2 | bst-A to bst-B | both hands lift and pop Backup Lamby straight up out of her palms (release 2.4 s, erased from the clip there) | 2.1 to 2.5 s |
| B3 | bst-B to standing | both hands come down and clasp in front of her waist | 3.4 to 3.9 s |

Prompts are script-checked: zero left or right words, zero emotion words, physical motion only, and no negations at all (the bas B1 prompt's "nothing falls, no glow" came back as a falling lamb and a starburst, so this set says only what to see). Spoken line (draft, not in `data/lines.js`, no voice generated): "You can borrow Backup Lamby!" at 0.6 s for 1.4 s.

fal `estimate_cost`, 3 requests: $0.0736 each, **$0.2208 for three**, confidence exact (0.92 s x $0.08, list price before account discounts). `get_pricing` still lists $0.05 per second, which would be $0.138; the ledger has used the $0.08 list figure for every bridge, so this file does too. Suggested cap $0.23, worst case $0.3888 if billed on delivered length. Risks: B2 must show the lamb leaving both palms and rising out of the top of the picture (the lamb must not stay in the hands); B1 starts from empty hands and the lamb must come from behind her back; B3 ends on the standing anchor with the hands clasped.

Waiting on Tom's GO. Not done: no Bria, no line baked or generated, no retry, no second seed.
