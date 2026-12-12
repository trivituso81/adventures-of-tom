# bas turn 2 keyframes prep (Rose, Prankster Skill 4, Backup-Lamby Bait & Switch, turn 2, 7.0 s)

Tom's zip `bas2.zip`, 2026-12-11 17:50 (three raw Gemini files, blue SILLY tee). Free prep only. Script: `tools/polish/bas2_prep.py`. Card c-bas2kf1. Nothing paid, nothing run on fal or Bria. Turn 1 files (bas-A, bas-Aopen, bas-B, bas-C) are not touched.

## Mapping (by eye, from the pictures)

The zip's file order is not the order in the work order, so content decided it.

| Keyframe | Gemini file | What it shows |
|---|---|---|
| bas-D | `Gemini_Generated_Image_dt5cxxdt5cxxdt5c.jpeg` | leap-out: up on toes, knees bent, leaning forward, both claw hands up beside the face at shoulder height, angled brows, wide eyes, closed-lip grin, empty-handed |
| bas-Dopen | `Gemini_Generated_Image_dt5cxxdt5cxxdt5c(1).jpeg` | the same pose with the mouth open wide in a round shout, hands clear of the mouth |
| bas-E | `Gemini_Generated_Image_dt5cxxdt5cxxdt5c(2).jpeg` | giggle: flat feet, shoulders slightly raised, leaning slightly back, eyes gently shut, both hands over the mouth, empty-handed |

All three are 1530x2720 (exactly 2.125x to 720x1280), resized with a box filter; border grey within 14 levels snapped to exact #808080 (all four corners are #808080).

## Anchor and alignment

Anchor `art/raw/stage/studio-rose-silly-idle-grey.png` (read only): top 353, feet row 1097, height 745, measured feet x-centre 355.0. The order asks bas-E to a feet x-centre of 357.0, so 357.0 is the target for bas-E (the measured anchor is 2 px away from that).

| Frame | Before (top / feet / h / foot x) | Shift | After (top / feet / h / foot x) | Over the 6 px limit |
|---|---|---|---|---|
| bas-D | 357 / 1101 / 745 / 356.0 | dy -4 (lowest toe tip to 1097) | 353 / 1097 / 745 / 356.0 | no |
| bas-E | 356 / 1100 / 745 / 355.0 | dx +2, dy -3 | 353 / 1097 / 745 / 357.0 | no |

No frame needed more than 6 px, so nothing is reported as an exceedance and nothing was redrawn. The figure height is 745 px in both, the anchor's height.

## bas-Dopen: mouth and jaw only

The open picture registers to bas-D on the hair and forehead rows with dx 0, dy -4 (mean absolute difference 0.658 there, the same shift bas-D got). The open-versus-closed difference sits at rows 547 to 629, columns 247 to 389 (mouth, smile lines, chin and jaw edge); eyes, brows, hands and shirt do not differ. Mask: convex hull of that change, dilated 9 px, 4 px inner feather, 9,001 px, bbox x 243-393, y 543-633, hard outer edge. Checked twice:

- In the script, before saving: every pixel outside the mask equals bas-D (912,599 pixels), 0 pixels over 18 levels of open-versus-closed difference outside the mask, 0 pixels over 25 levels of residual against the open picture inside it.
- On the saved PNGs: 8,708 pixels differ between bas-D and bas-Dopen, bbox x 246-393, y 543-633, and 0 of them are outside the mask. So bas-Dopen is 100% identical to bas-D outside the mouth and jaw.

Zoom (closed, open, mask outline): `claude/studio/bas-turn2-mouth-zoom.jpg`. Side by side with the standing anchor, Turn 1's bas-C and a feet line at row 1097: `claude/studio/bas-turn2-keyframes-sheet.jpg`. What the sheet shows: the three new frames share the anchor's height and feet row; bas-D and bas-Dopen read as one pose with only the mouth changing; bas-E's hands cover the mouth and part of the shirt word, as asked.

## piccheck (`python3 -I tools/polish/piccheck.py <png> --anchor art/raw/stage/studio-rose-silly-idle-grey.png --feet 1097`), run on the files in the repo

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| bas-D | PASS | PASS | PASS | 1097 | PASS |
| bas-Dopen | PASS | PASS | PASS | 1097 | PASS |
| bas-E | PASS | PASS | PASS | 1097 | PASS |

## Prop audit (0 new props)

| Item | Result |
|---|---|
| Turn 1 reuse for the free bridge | PASS. `bas-C.png`, the raw C to standing bridge `art/raw/clips/bas-bridge4-C-stand-t1.mp4`, its matte `art/clips/bas4-C-stand-matte.webm`, the baked clip `rose_bas_b4` and the holds `rose_bas_holdc`, `rose_bas_stand` are all on main. The engine plays a part backward (`reverse: true`), so standing to bas-C costs $0.00. |
| Puff | PASS. `art/raw/stage/cathy-puff.png`, object `cathy/puff` in the move file. |
| BOOOOO! words and sound | Words step exists, line key `bait_boo` is in `data/lines.js` and the Voice Library index (no baked clip yet, so it is on the bake list). Sounds `pickup` and `thud` are audio only. |
| Monster jump and status | Kit row: status `lamby_hide` on self, then `BOOOOO!` later: heavy racket damage and push 35. The old steps jump the monster with `foe react knock px 18` and a freeze at the hit. |
| `bst-prop-backuplambysit.png` | Exists, but in `art/raw/keyframes/rose-lamby-lover/` (and `matted/`), not in `art/raw/stage/` where card c-basswap1 expects it. Not mine to move; flagged. |
| `art/raw/stage/rose-backuplamby.png` | Exists. |

## E12 ring check (Tom's eye E12: no ring, puff, ribbon, heart or pixel word drawn in code in a family move)

- Drawn sound rings: none. Neither turn of `data/moves/move-backup-lamby-bait-and-switch.json` has a `rings` step (also none of `poof`, `ribbon`, `heart`). Nothing to strip or exclude.
- The old turn 2 `BOOOOO!` words step has no `style: story`, so `loop.py facts` would count it as pixel words drawn in code. That is an E12 fault of the same family; it is fixed at wiring.
- Placement: the old step is `where: over:target`, which is ABOVE the monster, where the turn ribbon hides words. The plan is `where: foes_front` (the point beside the monster that the puffs already use; a `words` `where` without `over:` is the anchor itself) with `style: story`, 2.0 to 3.2 s (the line itself 2.0 to 3.0 s). Not changed yet: turn 2 is untouched until Tom's GO and the wiring card.
- Not this move, for the record: `move-supersonic-raspberry.json` and `move-mega-whoopee-cushion-trap.json` still carry `rings` steps.

## Bridges and cost

`claude/studio/bas-turn2-bridges.json`: bridge 0 free (Turn 1's bas4 played backward, 0.0 to 0.5 s), then three paid H3 Max bridges: C to D 1.5 to 1.9 s, D to E 3.2 to 3.6 s, E to standing 4.8 to 5.3 s. Prompts are Tom's wording from the order, verbatim, script-checked for zero left or right words and zero emotion words. minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion off, first and last frame locked, 0.92 s each.

| Item | Cost |
|---|---|
| 3 paid bridges, 0.92 s x $0.08 per second | $0.2208 ($0.0736 each; cap $0.23; worst case if billed on delivered length about $0.39) |
| Bria video mattes after QA, 3 clips | about $0.39 at the ledger rate ($0.13 each), about $0.14 at the list rate ($0.05 per second) |
| Order's headline total | about $0.61 |
| Plus Bria still cut-outs for bas-D, bas-Dopen, bas-E | $0.054 at list, not in the $0.61 |

The bas ledger is at $0.94, so there is no $2 alert at any step ($1.16 after the bridges, about $1.6 after mattes).

Spent: $0.00. Waits on Tom's explicit GO (card t-bas2-bridges-go).
