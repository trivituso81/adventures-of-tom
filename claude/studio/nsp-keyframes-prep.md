# NeeDoh Stretch Pass keyframes: prep record (2026-12-10)

Card c-gracekf1, thread anim-grace-1. Move: NeeDoh Stretch Pass (live id `move:needoh_stretch_pass`), Grace, Squishy Collector, Skill 1, 5.0 s. Source: Tom's zip `e1422779-nsp.zip` (nsp-A, nsp-B, nsp-C, nsp-Copen, nsp-prop-needoh). They are JPEG (figures 1530x2720, prop 1440x2560), not PNG. Only the prepped PNGs are kept, in `art/raw/keyframes/grace-squishy-collector/`. Anchor: `art/raw/stage/studio-grace-idle-grey.png`. Script: `python3 -I tools/polish/nsp_prep.py <zip folder> <out folder>` (a copy of bbp_prep.py with the names changed; nothing else changed). No fal spend.

Prep: resized to 720x1280 PNG (box filter); background connected to the border within 14 levels of grey snapped to exactly #808080 (all four corners (128,128,128) in all five files); figures auto-shifted to the anchor by at most 6 px; the prop was only resized and snapped.

| File | Head top row | Feet row | Height | Feet x-centre | Figure x span | Shift applied |
|---|---|---|---|---|---|---|
| studio-grace-idle-grey (anchor) | 344 | 1095 | 752 | 369.5 | 200 to 514 | none |
| nsp-A | 343 | 1095 | 753 | 369.5 | 199 to 515 | none (dx 0, dy 0) |
| nsp-B | 343 | 1095 | 753 | 369.5 | 137 to 535 | none |
| nsp-C | 343 | 1095 | 753 | 369.5 | 138 to 539 | none |
| nsp-Copen | composite | 1095 | 753 | 369.5 | 138 to 539 | none (registered to nsp-C on the upper face at dx 0, dy 0) |

All three were already on the anchor's feet row and x-centre, so no shift was needed. Head is one row higher and height one pixel taller than the anchor (753 vs 752).

nsp-Copen is a mouth-and-jaw-only composite onto nsp-C: mask x 272 to 395, y 525 to 607 (6,456 px), the convex outline of every change in the face box, hard outer edge, 4 px feathered inside it. The other 915,144 pixels are byte-identical to nsp-C (asserted by the script, result True).

nsp-prop-needoh (the NeeDoh alone, no person) was only resized and background-snapped; content spans x 126 to 593, y 410 to 869. Round, translucent teal, painted style.

Free checks (`piccheck.py --anchor art/raw/stage/studio-grace-idle-grey.png --feet 1095`): nsp-A, nsp-B, nsp-C, nsp-Copen PASS (ghost, bg, feet; piccheck measures 1094, inside tolerance). nsp-prop-needoh passes ghost and bg; its feet line does not apply (no figure).

Seen by eye on a side-by-side sheet with the feet line and an upper-body close-up: A holds the teal ball at chest height with both hands, bangle hand under it, bright grin; B has the hands pulled apart at chest height with the NeeDoh stretched long and thin in the middle, toothy grin; C has both hands open, empty, palms up out to the sides at shoulder height, brows up, eyes looking up; Copen is C with the mouth open and the jaw following. Nothing broken, no drift, nothing cropped (every figure is at least 137 px from both edges).

Measurements to know, not problems:
- nsp-B's stretched NeeDoh runs wider than her shoulders (the brief said about shoulder width; the hands span x 137 to 535).
- nsp-C's hands are held out to the sides at shoulder height, not in front of her as the brief says. The last frame is the hard rule (clip picture rule 1), so bridge 3 and bridge 4 prompts describe what C shows.
- nsp-A's ball is held at her far side with the bangle hand supporting, so bridge 1 says the far hand holds its side.

Notes for the next steps:
- The NeeDoh is translucent teal and her skin and shirt are warm, so erasing it after the release (1.75 s on screen) can use a teal colour rule with a new `erase_thing` colour, plus the nsp-C figure outline as a safety check; decided at the bake, free, looked at on the sheet.
- The old NeeDoh clip (`art/raw/clips/own-grace-needoh-stretch-pass-t2.mp4`, `wan-grace-needoh-stretch-pass-v1.mp4`) is retired by this set when the new move is wired, not before.
