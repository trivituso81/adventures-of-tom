# lgh keyframes prep (Rose, Lamby Lover Capstone, Lamby Group Hug, move id kingdom_of_ten_thousand_blankets, 10.0 s after the 1.5 s banner, 12-11 remake)

Zip `682af68d-lgh.zip`, 2026-12-11 17:41. Free prep only. Script: `tools/polish/lgh_prep.py`. Nothing paid, nothing run on fal or Bria.

## Mapping (by eye; the attached order did not match the zip)

The zip holds 7 files, not 5, and their order is not A, B, C, Aopen, Copen, so every file was matched by what it shows. Three are closed-eye B candidates.

| Keyframe | Gemini file (`Gemini_Generated_Image_6bbp9z6bbp9z6bbp...`) | What it shows |
|---|---|---|
| lgh-A | `(4).jpeg` | flat-footed chest hug, eyes open, closed smile |
| lgh-Aopen | `.jpeg` (no suffix) | same pose, mouth open (a clean twin: only rows 543 to 633 differ) |
| lgh-B | `(5).jpeg` | flat-footed squeeze, chin on Lamby's head, eyes shut, closed smile |
| lgh-C | `(2).jpeg` | on tiptoes (heels lifted), Lamby held forward at chest height, eyes open, closed smile |
| lgh-Copen | `(6).jpeg` | tiptoes, Lamby forward, mouth open (NOT a clean twin, see below) |
| not used | `(1).jpeg`, `(3).jpeg` | the other two B candidates |

B choice: `(5)` is the only one where her chin sits on Lamby's head and Lamby's face is unchanged from lgh-A. `(1)` has Lamby's eyes shut (the prop changed). `(3)` has her chin beside Lamby's head, not on it. All seven are 1530x2720 (exact 2.125x to 720x1280), box filter, border grey within 14 levels snapped to exact #808080.

## Update 12-11 17:55 (Tom's three free prep fixes, lghprep1a; this replaces the older notes where they differ)

| Fix | What was done | Result |
|---|---|---|
| lgh-A centred | clamp removed for lgh-A only: full shift dx -11, dy -1 (lgh-Aopen follows it, registered at dx -11, dy -1). lgh-B and lgh-C unchanged (byte for byte). | lgh-A foot x-centre 356.5 = the anchor's (dx 0), feet row 1097. lgh-Aopen: mask 4543 px, 917,057 px outside it identical to lgh-A. |
| lgh-Copen replaced | Tom's second attachment of 12-11 17:55 (`Gemini_Generated_Image_yzyjkbyzyjkbyzyj.jpeg`), resized, grey snapped, mouth only composited onto lgh-C (ellipse centre 306,581, semi-axes 50 x 19, 10 px inside the figure, 4 px feather, 2944 px; 918,656 px outside it identical to lgh-C). | The chin speck is gone; at 3x zoom one faint dot is still visible just left of the mouth (`lgh-mouth-zoom.jpg`). |
| lgh-prop-giantlamby | Tom's first attachment (`..yzyj1.jpeg`): standalone worn grey-beige Lamby, arms open. 720x1280, border grey snapped to exact #808080, not shifted (rows 333 to 1070). | `art/raw/keyframes/rose-lamby-lover/lgh-prop-giantlamby.png`. Not run through Bria and not baked; it is the raw prop for the 2.0 to 4.0 s crowd. |

Mapping note: Tom numbered the two pictures the other way round (Image 1 = Copen, Image 2 = giant Lamby); by content the first shown is the standalone Lamby and the second is Rose holding Lamby, so each went where it belongs.

Flag, still true: the new Rose-with-Lamby picture is NOT a pixel-locked twin of lgh-C. It measures almost exactly like the old one (the same head turn and tilt, jaw, eyes and Lamby differ from lgh-C: 5,000 to 7,500 px differ per 30 rows below the nose against 0 for lgh-A and lgh-Aopen). Only its mouth is used, so lgh-Copen is lgh-C with a new mouth, and the head pose is lgh-C's.

Disposition: `data/lines.js` and `tools/lambyhug_test.py` untouched (the 3.63 s `lamby_hug` clip and the 2 failing deck checks wait for the Battle 3 wiring pass). piccheck (`--anchor art/raw/stage/studio-rose-cozy-idle-grey.png --feet 1097`) PASS on all five: lgh-A 1097, lgh-B 1096, lgh-C 1096, lgh-Aopen 1097, lgh-Copen 1096.

The giant-Lamby flag below is now partly answered: the raw standing prop exists, but it is unmatted and unbaked.

## Anchor

`art/raw/stage/studio-rose-cozy-idle-grey.png` (pink bunny-and-lamb hoodie, cream floral skirt, pink leggings, velcro sneakers, bow headband). Tom's attached copy is byte-identical to the repo file (`cmp`). Top 334, feet row 1097, foot x-centre 356.5. It is the standing endpoint of bridge 1 and the piccheck anchor. Read only, never rewritten.

## Alignment

| Frame | Before (top / feet / h / foot x) | Shift applied | After (feet row, foot x) |
|---|---|---|---|
| lgh-A | 333 / 1098 / 766 / 367.5 | dx -11, dy -1 (12-11 17:55: clamp removed; was dx -6) | 1097, 356.5 |
| lgh-B | 343 / 1098 / 756 / 357.0 | dx 0, dy -1 | 1097, 357.0 |
| lgh-C | 333 / 1098 / 766 / 366.5 | dx 0, dy -1 (feet row only) | 1097, 366.5 |

Flags:
- lgh-A needs dx -11 to match the anchor's foot x-centre, 5 px past the 6 px limit, so it was clamped to -6 and its feet sit 5 px right of the anchor's. lgh-C is feet row only (no limit was set for it); its foot x is 10 px right of the anchor's.
- lgh-B is 10 px shorter than lgh-A (top 343 vs 333): that is the chin tuck, not a scale change.
- C: tiptoes lift her heels but the lowest shoe tip is already the lowest row, so a 1 px shift put it on row 1097.

## Open mouths: mouth only onto the closed picture

| Pair | Method | Result |
|---|---|---|
| lgh-A + lgh-Aopen | open picture registered on the hair rows (dx -6, dy -1, mean abs diff 0.81), convex hull of the mouth and jaw difference below the nose, dilated 9 px, 4 px inner feather, 4543 px | every pixel outside the mask identical to lgh-A (917,057 checked); 0 differing pixels over 18 elsewhere in the head rows; 2 px over 25 inside the mask. Clean. |
| lgh-C + lgh-Copen | one ellipse (centre 306,583, semi-axes 50 x 21) around the closed smile and the open mouth, open picture shifted 5 right and 5 up, kept 10 px inside the figure so the face outline is never touched, 4 px inner feather, 3900 px | every pixel outside the mask identical to lgh-C (917,700 checked). Inside the mask 131 px differ from the open picture by more than 25. |

Flag, lgh-Copen: the raw `(6)` is not a mouth-only twin of `(2)`. Her head is turned and tilted down (eyes look down at Lamby, the jaw line and chin sit lower and further left), Lamby is held lower and further left, and the body differs (its lowest row is 8 px lower at 720 scale). A hull of the differences would have dragged the jaw in and broken the face outline, so only the mouth is taken, and the jaw is not (the closed picture's jaw stays). Looking at the zoom (`claude/studio/lgh-mouth-zoom.jpg`): the open mouth sits well in the face; one small dark speck remains just below and left of the mouth (a fragment of the open picture's jaw line inside the ellipse). Three ellipse sizes were tried; this one has the least. If Tom sees it in the bridges or the game, the fix is a fresh `lgh-Copen` from Gemini that is a strict mouth-only twin of lgh-C, not more masking.

## piccheck (`--anchor art/raw/stage/studio-rose-cozy-idle-grey.png --feet 1097`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| lgh-A | PASS | PASS | PASS | 1097 | PASS |
| lgh-B | PASS | PASS | PASS | 1096 | PASS |
| lgh-C | PASS | PASS | PASS | 1096 | PASS |
| lgh-Aopen | PASS | PASS | PASS | 1097 | PASS |
| lgh-Copen | PASS | PASS | PASS | 1096 | PASS |

Pictures: `art/raw/keyframes/rose-lamby-lover/lgh-*.png`. Sheet with the feet line: `claude/studio/lgh-keyframes-sheet.jpg`. Mouth zoom: `claude/studio/lgh-mouth-zoom.jpg`.

## Old build (lambyhug1, remake rule of 12-11): what is kept

| Piece | Where | State |
|---|---|---|
| 1.5 s Capstone banner and sound | `B3G_CAPBANNER` (engine/b3-stage.js), bust `rose/proud` | present, kept |
| Giant lambs | stage cutouts `rose/lambylunge` (brown, shaggy) and `rose/backuplunge` (white), `art/raw/stage/*.png`, `art/stage/*.webp`, `data/stage/*.js` | present, but see the flag below |
| Hearts | `heart` step in engine/b3-stage.js (two arcs to the family at 3.6 s and 4.6 s) | present, kept |
| Heal, cleanse, shield marks and VFX | `rose/quiltbadge` shield badge, storybook pills, `rose/fleeceburst`, heal 30%, cleanse, shield 20% in `data/b3-kit-rose.js` | present, kept |
| Old body video | `rose_lamby_hug` (3.0 s) in the move's assembly | replaced by the lgh bridges |
| Spoken lines | `data/lines.js`, Rose, key `lamby_hug` | see the line flag below |

FLAG, missing giant Lamby cutout: the repo has no separate giant Lamby cutout for the crowd beat. The two lambs the old build draws are the lunging poses (arms out, mid-leap), drawn at 0.69 times the tallest monster; they are not standing or hugging lambs, and `rose/lambylunge` is a brown shaggy Lamby while the keyframes' Lamby is a worn grey-beige plush. The only grey-beige Lamby cutout, `rose-lamby.png` (seated, front-facing), is a held-prop size. If the 2.0 to 4.0 s crowd should be giant standing or hugging Lambys that match the keyframe Lamby, that cutout has to be made (Art Library) before the move is wired; nothing was made or paid here.

FLAG, line `lamby_hug`: Rose's group in `data/lines.js` has the key twice. Line 50 is `Group hug, Lambys!`, line 51 is `A hug from Lamby AND Backup Lamby!`; the later one wins at run time, and it is the baked clip in `data/voice/rose.js`, 3.63 s long. The 0.6 to 1.9 s window is 1.3 s, so the kept baked line does not fit. Nothing was changed (a baked line is never edited; a new short key would need a new bake). No second line exists, so the 6.0 to 7.1 s line is the draft `Lamby loves you!` (not added to lines.js: nothing plays it yet, No unused voice rule).

Other facts: `python3 -I tools/lambyhug_test.py` already fails 2 checks on main before this change ("the move is on Rose's deck", portrait and landscape); not touched. `unused_voice.py` is unchanged by this push.

## Bridges and cost

`claude/studio/lgh-bridges.json`, three requests, each one 0.92 s clip the engine speed-scales: B1 standing to A (0.0 to 0.5 s, backward free 9.4 to 10.0 s), B2 A to B (2.2 to 2.6 s, backward free 8.1 to 8.5 s), B3 B to C (5.3 to 5.7 s, backward free 7.6 to 8.0 s). minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion off, first and last frame locked. Tom's three motion sentences are word for word; each prompt is a fixed camera and outfit sentence, a start-state sentence, his motion sentence and a feet or hold sentence (125 to 126 words). Script-checked: zero left or right words, zero emotion words, zero negations; arms and hands are Tom's ear-side and nose-side. fal estimate_cost: $0.0736 each, **$0.2208 for three**, confidence exact (0.92 s x $0.08, list price); cap $0.23, worst case $0.3888 if billed on delivered length. No Bria matte is quoted or included until the raw bridges pass visual QA.

Spent: $0.00. Waiting on Tom's GO.
