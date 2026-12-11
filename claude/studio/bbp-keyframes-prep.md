# Bao-Bun Squishy Pop keyframes: prep record (2026-12-10)

Card c-gracekf1, thread anim-grace-1. Move: Bao-Bun Squishy Pop (live id `soup_dumpling_squeeze`), Grace, Squishy Collector, Basic, 4.0 s. Source: Tom's zip `f927bff5-bbp.zip` (bbp-A, bbp-B, bbp-C, bbp-Copen, bbp-prop-bun). They are JPEG 1530x2720, not PNG. Only the prepped PNGs are kept, in `art/raw/keyframes/grace-squishy-collector/`. Anchor: `art/raw/stage/studio-grace-idle-grey.png`. Script: `python3 -I tools/polish/bbp_prep.py <zip folder> <out folder>` (made from tts_prep.py). No fal spend.

Canon (Tom, 2026-12-10): the bun is sparkling pink in bbp-A, bbp-B and bbp-prop-bun, on purpose. The brief's "white" is replaced for bbp.

Prep: resized to 720x1280 PNG (box filter); background connected to the border within 14 levels of grey snapped to exactly #808080 (all four corners (128,128,128) in all five files).

| File | Head top row | Feet row | Height | Feet x-centre | Shift applied |
|---|---|---|---|---|---|
| studio-grace-idle-grey (anchor) | 344 | 1095 | 752 | 369.5 | none |
| bbp-A | 345 | 1095 | 751 | 369.5 | 1 px down (was 1094), dx 0 |
| bbp-B | 345 | 1095 | 751 | 369.5 | 1 px down (was 1094), dx 0 |
| bbp-C | 343 | 1095 | 753 | 369.5 | none (stance unchanged: shoe span 282 to 457, same as the anchor) |
| bbp-Copen | composite | 1095 | 753 | 369.5 | none (registered to bbp-C on the upper face at dx 0, dy 0) |

bbp-Copen is a mouth-and-jaw-only composite onto bbp-C: mask x 276 to 391, y 534 to 613 (6,515 px), the convex outline of every change in the face box (the lips and the chin line, which drops about 8 px when the mouth opens), hard outer edge, 4 px feathered inside it. The other 915,085 pixels are byte-identical to bbp-C (asserted by the script). The first try took the lips only (2,337 px) and left the closed-mouth chin line under the open mouth; widened before commit. Residual against the open picture inside the face: 0 px over 25 levels.

bbp-prop-bun (the bun alone, no person) was only resized and background-snapped; content spans x 136 to 582, y 437 to 841.

Free checks (`piccheck.py --anchor art/raw/stage/studio-grace-idle-grey.png --feet 1095`): bbp-A, bbp-B, bbp-C, bbp-Copen PASS (ghost, bg, feet; piccheck measures 1094, inside tolerance). bbp-prop-bun passes ghost and bg; its feet line does not apply (no figure).

Seen by eye on a side-by-side sheet with the feet line and arm close-ups: A cups the sparkling pink bun at chest height, bangle hand under it, smiley face toward the viewer, grin; B has the palms pressed flat together with the bun squashed between them and bulging a little at the sides, a toothy grin; C has the far arm out with the hand open and empty, bangle hand by her hip, delighted face; Copen is C with the mouth open in a round "so" and the jaw following. No broken pose, no drift.

Notes for the next steps:
- bbp-C's far arm is at shoulder height, not chest height as the brief says. The last frame is the hard rule (clip picture rule 1), so bridge 3's prompt says shoulder height.
- Erasing the bun from bridge 3 after the release: the bun is pink like her t-shirt, so `bake_clip.py --erase` by colour (lime is the only known colour) would eat the shirt. The bake will instead clear every pixel outside bbp-C's figure outline (dilated a few px) from the release frame on: a new rule in `erase_thing`, free, checked on the sheet.
- Bridge 2's squash is modest (B's bun is a thin bulge), so the two squeezes read as a press of the palms more than a big squash; the game's prop squash on the monster carries the joke.
