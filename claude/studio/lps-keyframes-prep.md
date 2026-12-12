# lps keyframes prep (Deedee, Registered Nut Basic, "Little Pinch!" Syringe Poke, 4.0 s)

Tom's zip, 2026-12-11 18:08 (six raw Gemini pictures, not four). Free prep only. Script: `tools/polish/lps_prep.py`. Nothing paid, nothing run on fal or Bria. Card c-deedeekf1 (build deedeekf1a).

## Mapping (by eye, against Tom's visual map)

| Keyframe | Upload (display order) | What it shows |
|---|---|---|
| lps-A | 4th, `...379n0t2.jpeg` | standing, far hand holds the clear syringe with the orange plunger upright at shoulder height, needle up; near-hand index finger touches the barrel; eyes on the syringe, closed-lip smile. The near forearm covers the ID badge (occluded, not removed). |
| lps-Aopen | 1st, `...379n0t5.jpeg` | the same idea with the mouth open (a different take: bigger syringe, different grip, wide eyes); only its mouth and jaw are used |
| lps-B | 3rd, `...379n0t3.jpeg` | the poke: wide lunge, far arm straight forward at chest height, syringe level with the needle forward, near hand on her hip, brows down, lips closed |
| lps-prop-pinch | 6th, `...379n0t.jpeg` | one centred painted burst of white light with pointed rays on flat grey, no figure |

Not used (two alternates, not in the repo): the 2nd (standing, grey thumb flange with numbers, badge visible) and the 5th (lunge, orange liquid with a grey numbered flange). Both carry a different syringe from the orange-plunger one in A, Aopen and B. Say so if you want either kept.

## Why a scale step (a flag, not a surprise)

All five figure pictures are 1530 x 2720 and were made from the raw nurse JPEG, whose figure is 1,008 px tall once resized to 720 x 1280 (head top 200, feet 1207). The prepped nurse anchor `art/raw/stage/studio-deedee-nurse-idle-grey.png` is 762 px tall (top 336, feet row 1097). A shift of at most 6 px cannot close that, so every figure was scaled by ONE factor, **0.755** (anchor height 761 over the JPEG's 1,008), in a single resample from the source, then placed. This is the same step the standard nurse poses took (0.7552, `std-deedee-nurse-keyframes-prep.md`) and clip rule 6; nothing was redrawn. The brief's `.jpeg` anchor is not in the repo (only the PNG), so the PNG was the anchor.

## Alignment (after the scale)

| Frame | Before the shift (top / feet / h / foot x) | Shift | After (top / feet / h / foot x) |
|---|---|---|---|
| lps-A | 464 / 1225 / 762 / 350.0 | dx +10, dy -128 | 336 / 1097 / 762 / 360.0 |
| lps-B | 464 / 1215 / 752 / 422.0 | dx +10 (A's), dy -118 (feet row only) | 346 / 1097 / 752 / 432.0 |

The anchor measures top 337, feet 1097, 761 px, foot x-centre 360.0 with the same function; the brief's 336 / 762 / 359.5 are the same figure by a pixel. lps-A lands on the anchor's feet row and centre exactly. lps-B (the lunge) was aligned on the feet row only; its foot x-centre (432) is far from the anchor's because the stance is wide, and its head top is 10 px lower (the lunge sheds height). The prop was only resized and background-snapped.

## lps-Aopen: mouth and jaw only

Same scale and placement as lps-A, registered to lps-A on the hair rows (extra dx 0, dy 0, mean abs diff 1.08). Mask: the changed region inside rows 524 to 590, columns 280 to 425 (below the nose: mouth, smile line, chin), convex hull, dilated 9 px, 4 px inner feather, 7,401 px, bbox x 286-419, y 521-593. **Outside the mask lps-Aopen is pixel-identical to lps-A** (905,480 px checked, asserted). The raw open picture also differs outside the mask (wide eyes, raised brows, a different hand and syringe); none of that is taken. Residual inside the mask against the open picture: 15 pixels over 25. Zoom: `claude/studio/lps-mouth-zoom.jpg` (closed, open registered, composite, mask). The first mask (rows 500 to 600) reached the cheeks and was tightened.

## piccheck (`--anchor art/raw/stage/studio-deedee-nurse-idle-grey.png --feet 1097`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| lps-A | PASS | PASS | PASS | 1096 | PASS |
| lps-Aopen | PASS | PASS | PASS | 1096 | PASS |
| lps-B | PASS | PASS | PASS | 1096 | PASS |

The prop has no figure, so piccheck was not run on it. Corners of all four are exactly #808080. No painted words are read: the only letters are the locked SCHOOL NURSE badge, visible in lps-B and the anchor. Side by side with the anchor (red line = feet row 1097, cyan = feet centre, yellow = head top): `claude/studio/lps-keyframes-sheet.jpg`.

## Flags for Tom's eye

- lps-A and lps-Aopen: the near forearm covers the ID badge (only a pink edge shows). The outfit lock is kept; the badge is hidden, not removed. Bridge 1 ends on this.
- The syringe is the same orange-plunger syringe in A, Aopen and B (clear barrel, orange plunger, short silver needle).
- lps-B face: brows down, lips closed, eyes on the needle tip, as briefed.
- The prop is cream and yellow-white with pointed rays, a painted burst; the game places it at the needle's tip on the monster's front at 3.05 s.

## Bridges and cost

`claude/studio/lps-bridges.json`, two paid requests, each one 0.92 s clip the engine speed-scales: B1 standing to A (0.45 to 0.95 s, 1.84x), B2 A to B (2.8 to 3.05 s, 3.68x, the hit at 3.05 s). The other two moves are these clips played backward, free (B2 reversed 3.1 to 3.35 s, B1 reversed 3.35 to 3.62 s). minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion disabled, first and last frame locked. Prompts script-checked: zero left or right words, zero emotion words, hands named near and far. fal estimate (estimate_cost, 2 requests): **$0.1472 total, $0.0736 each, confidence exact**; cap $0.15, worst case about $0.26 if billed on 1.62 s. Bria matte after Tom's QA, about $0.13 each, quoted again first. Risks: B1 must show the syringe coming from behind her back; B2 is a big pose change in 0.92 s (feet slide apart, deep lunge), the syringe must stay the same one and end level, the near hand must end on her hip.

Line `nurse`, "Retired registered nurse! Little pinch!", 0.95 s for 1.8 s, alternating lps-A and lps-Aopen, ending closed; it ends at 2.75 s, before the jab.

Spent: $0.00. Waiting on Tom's GO (t-lps-bridges-go).
