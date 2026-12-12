# flb keyframes prep (Rose, Lamby Lover Skill 4, Fort Lamby, 7.0 s)

Zip from Tom, 2026-12-11 (`a5e1871b-flm.zip`, six raw Gemini files) plus one standing frame sent at 17:54. Free prep only. Script: `tools/polish/flb_prep.py`. Nothing paid, nothing run on fal or Bria. Spent: $0.00. Card c-rosekf26.

## Mapping (Tom's 17:54 note, confirmed against the pictures)

| Keyframe | Source file | Size | What it shows |
|---|---|---|---|
| flb-A | `Gemini_Generated_Image_3ketry3ketry3ket.jpeg` (the standing frame sent at 17:54) | 1530x2720 | standing; near (ear-side) arm hugs the worn grey-beige Lamby against her chest; far (nose-side) hand out in front, open palm up, about shoulder to upper-chest height; mouth closed, smiling |
| flb-Aopen | `Gemini_Generated_Image_3a489k3a489k3a48.jpeg` (zip) | 1530x2720 | the same standing pose, mouth open |
| flb-B | `Gemini_Generated_Image_3a489k3a489k3a48(2).jpeg` (zip) | 1530x2720 | sitting cross-legged, upright; near arm hugs Lamby; far hand on her knee; closed-lip smile |

Left out, as Tom said: `3a489k3a489k3a48(1).jpeg` (a second sitting frame, lowest row 970) and the three `t4a0yxt4a0yxt4a0` files (an older woman in an apron, not Rose). The raw Gemini files are not committed (same as fil, bst, lbp).

All three go to 720x1280 PNG with a box filter (2.125x exact). Border-connected grey within 14 levels of #808080 is snapped to exact #808080; all four corners of every file are (128,128,128). The outfit matches the anchor (bunny-print hoodie, cream floral skirt, pink leggings, pink sneakers, pink bow headband with the cream fluffy accent). The anchor is `art/raw/stage/studio-rose-cozy-idle-grey.png` as Tom named it: top 334, feet row 1097, height 764, foot x-centre 356.5. It was read, never rewritten.

## Alignment (lowest row only, no x shift)

| Frame | Before (top / lowest / h / foot x) | Shift | After (top / lowest / h) | Limit |
|---|---|---|---|---|
| flb-A | 333 / 1099 / 767 / 356.0 | dx 0, dy -2 | 331 / 1097 / 767 | 6 px |
| flb-B | 465 / 1113 / 649 / 318.0 | dx 0, dy -16 (Tom approved 12-11) | 449 / 1097 / 649 | 16 px |

flb-A is 2 px off, inside the 6 px limit. flb-B was 16 px below the row, past the 6 px limit; the script stops past a limit, so its limit was raised to exactly the 16 px Tom approved. The shift is a whole-picture move on flat grey, nothing redrawn. flb-B has no x shift by design: a seated cross-legged figure has no stable feet x-centre (its lowest row spans x 318 centre against the anchor's 356.5, the legs go further to the viewer's left). Heights 767 and 649 (seated) against the anchor's 764.

## flb-Aopen: mouth and jaw only

The open picture is a separate Gemini generation. It was registered to flb-A on the bow, hair and forehead rows only (dx 0, dy -2, mean abs diff 1.121, no face used). Mask: convex hull of the changed mouth, chin and jaw region (search window x 240 to 399, rows 566 to 649, below the nostril line), dilated 9 px, 4 px inner feather, hard outer edge, 8,213 px, bbox x 246-395, y 563-647. Outside the mask flb-Aopen is pixel-identical to flb-A (913,387 pixels checked, `outside_mask_identical_to_A` true). Residual inside the mask against the open picture: 0 pixels over 25.

Facts to know:

1. **The whole jaw line moves, so the mask is wide.** Opening the mouth drops the jaw, so the chin outline also differs, as a long arc from the cheek to the chin. The mask has to cover the arc, which is why it is 8,213 px (fil's was 4,643). Zoom (closed, composite, composite with the mask outline): `claude/studio/flb-mouth-zoom.jpg`. Nothing outside the mask differs by more than 18 after blur, and nothing by more than 40 unblurred (0 pixels each), so no outline noise is left outside, unlike fil.
2. **The beauty mark moves with the jaw.** Rose's mark is in both pictures: (280.5, 599.5) in flb-A and (283.0, 605.5) in the open picture, 2.5 px right and 6.0 px lower. Both are inside the mask, so the composite holds exactly one mark, the open picture's (asserted). The open picture's mark is lighter, so the mark finder's darkness limit was relaxed from 95 to 110 for both pictures.

Checked again on the saved files: `flb_prep.py` reproduces all three PNGs byte for byte (`cmp`, scratch run against the repo run), flb-A and flb-Aopen differ in 7,933 pixels, bbox x 249-395, y 563-647, and 0 of them are outside the mask. All three together with the anchor and the feet line: `claude/studio/flb-keyframes-sheet.jpg`.

## piccheck (`python3 -I tools/polish/piccheck.py --anchor art/raw/stage/studio-rose-cozy-idle-grey.png --feet 1097 <png>`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| flb-A | PASS | PASS | PASS | 1096 | PASS |
| flb-Aopen | PASS | PASS | PASS | 1096 | PASS |
| flb-B | PASS | PASS | PASS | 1096 | PASS |

(piccheck reads the lowest row with more than 3 pixels as 1096; the script reads 1097. Both are inside its 2 px allowance.)

## Props and line (cozyrosie3 read, nothing changed)

| Item | Finding |
|---|---|
| Path | cozyrosie3 drew the fort from separate game-drawn props, not inside Tom's video. `data/moves/move-sofa-cushion-citadel.json` has one body part `call` (clip `rose_lamby_fort`, Tom's own) and lasting objects `rose/cushionwall` and `rose/lambypillow`. So `fil-prop-cushion` and `bst-prop-blanket` are not needed, and 0 new props are made. |
| Kept as is | `art/stage/rose-cushionwall.webp`, `art/stage/rose-lambypillow.webp` (Tom's note says `art/`; they live in `art/stage/`), the dim, the family glow, the pillow rain, the wall and lookout pillows, the shield glow, the FORT! and +25% MAX HP SHIELD tags, the sounds (charge, ding, thud, heal). |
| Line | `lamby_fort` in `data/lines.js`: "Let's build a pillow fort, Lambys!" kept word for word. It already has a baked clip in `data/voice/rose.js`. |

## For Tom's eye (facts from the pictures, nothing redrawn, nothing blocks the bridges)

| Item | What I see | Why it matters |
|---|---|---|
| Line length | The baked line is 2.51 s. The plan gives it 0.6 to 2.0 s (1.4 s). Started at 0.6 s it ends at about 3.1 s, past the mouth window and into bridge 2 (2.4 to 2.9 s). | Not a bridge issue. Decision for the wiring: open the mouth window to about 0.6 to 3.1 s, or let the line run on while she sits. |
| flb-B face | The face turns more toward the viewer than in flb-A (A is near profile, B is closer to three-quarter front). | Bridge 2 has to turn her head as she sits; the locked last picture decides how far. |
| flb-A hand | The open palm is at about shoulder to upper-chest height, a little higher than "chest height". | Reads as a presenting hand. |
| flb-B size | The seated figure is 649 px tall, with the legs reaching 38 px left of the anchor's foot x-centre. | Fine for a seated pose; the game sets the position. |

## Bridges and cost

`claude/studio/flb-bridges.json`, two requests on minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion disabled, first and last frame locked, each ONE 0.92 s clip the engine speed-scales to its window (about 1.84x):

| Bridge | From to | Action | On screen | Free reuse |
|---|---|---|---|---|
| B1 | standing to flb-A | Lamby comes out from behind her back to her chest as the far arm extends with an open upturned palm; feet stay planted | 0.0 to 0.5 s | played backward 6.4 to 7.0 s |
| B2 | flb-A to flb-B | she bends her knees and lowers straight down to sit cross-legged on the ground line, Lamby still hugged, far hand lowering to her knee | 2.4 to 2.9 s | played backward 5.4 to 5.9 s |

Held, free and game-drawn: flb-A with flb-Aopen swapped in for the line 0.5 to 2.4 s, flb-B 2.9 to 5.4 s, flb-A 5.9 to 6.4 s; the fort wall, pillows and effects are the cozyrosie3 game-drawn ones. Prompts are script-checked: zero left or right words (hands are named by distance from the camera), zero emotion words, no negations, physical motion only (154 and 167 words).

fal `estimate_cost`, 2 requests, 12-11: $0.0736 each, **$0.1472 for two**, confidence exact (0.92 s x $0.08, list price before account discounts). Suggested cap $0.15, worst case $0.2592 if billed on delivered length. **Bria matte, estimated after QA: about $0.146** (list rates from `get_pricing`: video $0.05 per second, stills $0.018 each; two bridge mattes at the full 0.92 s $0.092 plus three stills $0.054; no prop stills; a trim only lowers it; cap if each clip rounds up to 1 s: $0.154). That is not a fal quote, since the video endpoint has no estimate. About $0.293 for the move in all. Ledger: no `sofa_cushion_citadel` row yet, $0.00.

Risks: B1's last picture shows the plush already at her chest, so it must come from behind her back, not appear; B2 must sit straight down (no hop, no spin) with the plush still hugged and the far hand on the knee.

Waiting on Tom's GO. Not done: no fal request, no Bria, no line baked or generated, no retry, no second seed.

## Update 12-11 18:16 (rosekf29): flb-B moved 34 px

Tom asked for flb-B to be shifted sideways on flat #808080 so Rose lines up with flb-A before the bridge 2 retry. flb-B.png is now the 12-11 prep shifted 34 px toward the picture's left edge (feet row unchanged at 1097; the columns that came in are #808080; box centre 325.5 against flb-A 326.5). `flb_prep.py` carries it as `DX`. piccheck PASS on all three pictures. Details in `flb-bridges-run2.md`.
