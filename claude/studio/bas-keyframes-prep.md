# Backup-Lamby Bait & Switch (turn 1) keyframes: prep record (2026-12-11)

Card c-rosekf9, thread anim-rose-1. Move: Backup-Lamby Bait & Switch (live id `backup_lamby_bait_and_switch`), Rose, Prankster, Skill 4, 7.0 s, turn 1 only (turn 2 is Tom's kept leap-out video). Source: Tom's zip `bd350282-bas.zip`, six Gemini files at 1530x2720, not four. Script: `python3 -I tools/polish/bas_prep.py art/raw/stage/studio-rose-cozy-idle-grey.png <zip folder> art/raw/keyframes/rose-prankster` (made from rst_prep.py). No fal spend ($0.00).

## Which of the six files is which

| Gemini file | Kept as | What it shows |
|---|---|---|
| `Gemini_Generated_Image_uo37qjuo37qjuo37.jpeg` | bas-A | standing, both hands hold Backup Lamby at chest height facing her, eyes down on him, closed smile, lips together |
| `Gemini_Generated_Image_2z8y3n2z8y3n2z8y.jpeg` | bas-Aopen | the same pose, mouth open |
| `Gemini_Generated_Image_uo37qjuo37qjuo37(1).jpeg` | bas-B | lob follow-through, both arms forward at chest height, hands open and empty, leaning forward, closed smile |
| `Gemini_Generated_Image_uo37qjuo37qjuo37(2).jpeg` | bas-C | low crouch, index finger at closed lips, other hand on the knee |
| `Gemini_Generated_Image_jenezsjenezsjene.png` | not used | a second closed-mouth A. Same pose as bas-A (only 306 px differ, all in the mouth), but the lips are slightly parted and lopsided, so it does not read as "lips closed" |
| `Gemini_Generated_Image_mv1sntmv1sntmv1s.jpeg` | not used | a duplicate of bas-Aopen (no pixel differs by more than JPEG noise) |

The two unused files are not committed. If you meant the lopsided mouth for A, say so; it is a one-line change in MAP.

## Prep

1. All files resized to 720x1280 (box filter, an exact 2.125x); border-connected grey within 14 levels of #808080 snapped to exactly #808080 (all four corners (128,128,128) in each output).
2. bas-A: 1 px up, dx 0 (feet row 1098 to 1097, foot x-centre 357.0 against the anchor's 356.5). bas-B: 1 px up, 1 px in (x-centre 357.5 to 356.5). bas-C: 1 px up only (feet row 1098 to 1097). All inside the 6 px guard.
3. bas-Aopen composited mouth and jaw only onto bas-A. Registered on the bow and hair rows at dx 0, dy 1 up (the same shift A took; mean abs difference 0.681). The raw open picture is NOT a mouth-only edit of A: its brows and eyes also differ (1,767 px over 18 levels, x 245 to 377, rows 486 to 600). Those are not taken. Paste region is below the nose: 3,937 px mask, bbox x 268 to 346, y 567 to 630, 4 px inner feather. 917,663 pixels outside the mask asserted byte-identical to bas-A, so zero drift anywhere outside the mouth region (Lamby, hands and hair included). Inside the mask 1 px differs from the open picture by more than 25 levels. So bas-Aopen has bas-A's brows and eyes with the open mouth.

| File | Head top | Feet row | Height | Feet x-centre |
|---|---|---|---|---|
| studio-rose-cozy-idle-grey (anchor, read only) | 334 | 1097 | 764 | 356.5 |
| bas-A | 333 | 1097 | 765 | 357.0 |
| bas-Aopen | composite of A | 1097 | 765 | 357.0 |
| bas-B | 333 | 1097 | 765 | 356.5 |
| bas-C (crouch) | 454 | 1097 | 644 | 357.0 |

## Free checks

`python3 -I tools/polish/piccheck.py <png> --anchor art/raw/stage/studio-rose-cozy-idle-grey.png --feet 1097`: bas-A (measured row 1096), bas-Aopen (1096), bas-B (1097) and bas-C (1097) all PASS on ghost, bg and feet. No ghost blobs. Seen by eye on `claude/studio/bas-keyframes-sheet.jpg` (anchor and the four, red line at 1097) and `claude/studio/bas-mouth-zoom.jpg` (bas-A, bas-Aopen, and the mask outline at 4x): closed smile to open mouth, nothing else moved, no second or missing limb, Lamby untouched.

## Anchor check (before any bridge spend)

| Check | Finding |
|---|---|
| Numbers | The cozy anchor is feet 1097, height 764, foot x-centre 356.5. The four frames land on the same row and within 1 px of height and 0.5 px of centre. No standing-anchor mismatch in size or position. |
| Which file | `studio-rose-cozy-idle-grey.png` exists on main and is pixel-identical (0 px over 30 levels) to `studio-rose-idle-grey.png`, the pink hoodie first frame of her current battle idle video. |
| **Mismatch with Rose's Prankster idle** | The other three Prankster moves (snb, njb, rst) were made on `studio-rose-silly-idle-grey.png`: blue SILLY tee, tan trousers, teal sneakers, 745 px tall. bas is the pink bunny hoodie and 19 px taller (765). Turn 2's kept leap-out clip is the pink hoodie too, so the move agrees with itself but not with the rest of Prankster. I did not check which outfit the game plays as Prankster's idle in a fight. |
| What it means for the bridges | Bridges 1 and 4 start and end on a standing picture. The draft uses the cozy anchor for both (it matches the keyframes and turn 2). If Prankster should be the blue tee, the four keyframes must be remade before spend, so decide first. |

## Props (no new cutouts needed for two of three)

| Prop | File | Status |
|---|---|---|
| Backup Lamby in flight | `art/raw/stage/rose-backuplamby.png` | exists, reused |
| Puff of smoke | `art/raw/stage/cathy-puff.png` | exists, reused |
| Backup Lamby sitting | `bst-prop-backuplambysit.png` | **not in the repo.** Snuggle Tuck has only been briefed: there is no bst keyframe or prop file anywhere. So "zero new cutouts" is true for flight and puff but the sitting picture would be new work (one Gemini picture), or the game lands the flight picture instead. |

Line: "Shh, stay put, Lamby!" (`bait_lob`, Rose's own, already in data/lines.js) from 0.5 s for 1.4 s, so the mouth alternates bas-A and bas-Aopen on 0.5 to 1.9 s and ends closed. Nothing new is recorded.

## Bridges and cost

Draft `claude/studio/bas-bridges.json`: four requests on `minimax/h3-max/image-to-video`, 768P, seed 1, prompt expansion disabled, `image_url` and `end_image_url` locked, each ONE 0.92 s request (the engine speed-scales it to its window: 0.5, 0.4, 0.5, 0.6 s). Prompts are script-checked: zero left or right words, zero emotion words, hands named nose-side and ear-side (Tom's own words for bas-C), "Nothing falls from above, and there is no glow, flash or sparks" on bridge 1 (njb's buzzer dropped in from above).

| Bridge | From | To | Window |
|---|---|---|---|
| bas1-stand-A | cozy anchor | bas-A | 0.0 to 0.5 s |
| bas2-A-B | bas-A | bas-B | 2.1 to 2.5 s |
| bas3-B-C | bas-B | bas-C | 3.0 to 3.5 s |
| bas4-C-stand | bas-C | cozy anchor | 5.6 to 6.2 s |

fal `estimate_cost`, 4 requests, confidence exact: **$0.2944** ($0.0736 each, 0.92 s x $0.08 at 768P list price). `get_pricing` lists $0.05 a second for this endpoint, which would be $0.184 in all; the spend ledger has used the list figure for every earlier bridge, so I quote $0.2944. Suggested cap $0.30. Worst case $0.5184 if fal bills a 1.62 s overrun on every clip (earlier bridges delivered 0.917 s). Nothing run.

## Flags for the bridges (risks, not failures)

- Bridge 1: the anchor has clasped hands and no Lamby, so he has to appear in the hands (same class of risk as njb's buzzer, which entered from above).
- Bridge 2: Lamby has to leave the hands and the clip must end empty; the game erases him at the release (2.4 s) and flies the prop.
- Bridge 3 is the biggest change: height 765 to 644 px and a finger to the lips; both earlier crouch bridges (rst3, snb2) were the riskiest.
- bas-Aopen's open mouth is a broad smile shape, wider than "a small whisper shape". It works for the lip swap; say so if you want it smaller.
