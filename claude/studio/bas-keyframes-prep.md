# bas keyframes prep (Rose, Prankster Skill 4, Backup-Lamby Bait & Switch, turn 1, 7.0 s)

Second zip, 2026-12-11 10:08 (`6983ceb4-bas.zip`, blue SILLY tee). Tom's first zip (pink bunny hoodie) was the wrong set and was replaced; its frames are gone from the repo. Free prep only. Script: `tools/polish/bas_prep.py`. Nothing paid, nothing run on fal or Bria.

## Mapping (by eye)

| Keyframe | Gemini file | What it shows |
|---|---|---|
| bas-A | `Gemini_Generated_Image_j6pgtyj6pgtyj6pg.jpeg` | standing, both hands hold white Backup Lamby at chest height facing her, eyes down on him, lips closed |
| bas-Aopen | `Gemini_Generated_Image_gk3qubgk3qubgk3q.jpeg` | same pose, small open mouth |
| bas-B | `Gemini_Generated_Image_j6pgtyj6pgtyj6pg(1).jpeg` | lob follow-through, wide stance, both arms forward at chest height, hands open and empty, mouth open in a grin |
| bas-C | `Gemini_Generated_Image_j6pgtyj6pgtyj6pg(2).jpeg` | deep crouch, nose-side index finger at closed lips, ear-side hand on knee |

All four are 1530x2720 (exact 2.125x to 720x1280), resized with a box filter, border grey within 14 levels snapped to exact #808080.

## Anchor

`art/raw/stage/studio-rose-silly-idle-grey.png` (the repo has only the PNG; Tom names it `.jpeg`, and piccheck never opens the anchor, so the `.jpeg` path in his command works): top 353, feet row 1097, height 745, foot x-centre 355.0. Same blue SILLY tee as the frames, so there is no outfit mismatch this time.

## Alignment

| Frame | Before (top / feet / h / foot x) | Shift | After (feet row) |
|---|---|---|---|
| bas-A | 357 / 1100 / 744 / 354.5 | dx 0, dy -3 | 1097 |
| bas-B | 358 / 1099 / 742 / 393.0 | dy -2 (feet row only) | 1097 |
| bas-C | 363 / 1104 / 742 / 356.0 | dy -6 (feet row only) | 1098 |

Exception to flag: bas-C needs -7 px to hit row 1097, which is 1 px over the 6 px limit, so it was clamped to -6 and its feet sit at row 1098 (1 px low). Piccheck passes it. The crouch sheds height, so the matched feet are the thing that matters; I did not push past the limit. bas-B's foot x-centre (393) is far from the anchor's because the arms are extended and the lob stance is wide; only its feet row was aligned, as asked.

## bas-Aopen: mouth and jaw only

Open image registered to bas-A on the hair rows (dx 0, dy -3, mean abs diff 0.58 on hair, no face used). The open-versus-closed difference sits at rows 542 to 626, columns 250 to 376 (the mouth, cheek crease and jaw line). Mask: convex hull of the changed region, dilated 9 px, 4 px inner feather, 4119 px, bbox x 264-356, y 567-630. Outside the mask bas-Aopen is pixel-identical to bas-A (917,481 pixels checked, `outside_mask_identical_to_A` true). Eyes, brows, Lamby, hands and shirt are bas-A's. Residual inside the mask against the open picture: 0 pixels over 25. Zoom: `claude/studio/bas-mouth-zoom.jpg` (closed, open, mask outline). Side by side with the anchor and a feet line: `claude/studio/bas-keyframes-sheet.jpg`.

## piccheck (`--anchor art/raw/stage/studio-rose-silly-idle-grey.jpeg --feet 1097`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| bas-A | PASS | PASS | PASS | 1096 | PASS |
| bas-Aopen | PASS | PASS | PASS | 1096 | PASS |
| bas-B | PASS | PASS | PASS | 1096 | PASS |
| bas-C | PASS | PASS | PASS | 1098 | PASS |

## Props (no new cutouts)

`art/raw/stage/rose-backuplamby.png` (flight) exists. `art/raw/stage/cathy-puff.png` exists. `bst-prop-backuplambysit.png` does NOT exist anywhere in the repo (Snuggle Tuck has no keyframes or props yet), so Backup Lamby sitting is not ready; until it is, the game lands the flight picture. Spoken line "Shh, stay put, Lamby!" from 0.5 s for 1.4 s (`bait_lob`), with no finger at her lips while she speaks (bas-C starts at 3.0 s).

## Bridges and cost

`claude/studio/bas-bridges.json`, four requests, each one 0.92 s clip the engine speed-scales: B1 stand to A (0.0-0.5 s), B2 A to B (2.1-2.5 s, release at 2.4 s), B3 B to C (3.0-3.5 s), B4 C to stand (5.6-6.2 s). minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion disabled, first and last frame locked. Prompts script-checked: zero left/right words, zero emotion words (the shirt's printed word SILLY is not an emotion word), hands named nose-side and ear-side. fal estimate: $0.0736 each, **$0.2944 for four**, confidence exact at list price (0.92 s x $0.08); cap $0.30, worst case about $0.52. Risks: B2 must show the lamb leaving both hands and flying out of frame (the biggest risk); B3 is a large pose change in 0.92 s; B4 must end with both hands together at the waist.

Spent: $0.00. Waiting on Tom's GO.
