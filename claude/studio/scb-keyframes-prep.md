# Sticker-Book Collage Bomb keyframes: prep record (2026-12-11, corrected by scbkf1b)

**Correction (scbkf1b, Tom 12-11 08:42):** build scbkf1 swapped scb-A and scb-C (my command passed the closed-book image as A and the open-book image as C). That is also why scbkf1 reported the supplied Copen as "not a mouth-only edit of C": its mouth had been pasted onto the open-book picture. Fixed below; every number in this file is from the corrected set.

Card c-scbkf1, thread anim-grace-1. Move: Sticker-Book Collage Bomb (`sticker_book_collage_bomb`, code scb), Grace, Craft Artist, Skill 3, 7.0 s. Source: Tom's zip `987cadb2-scb.zip`. Files: `art/raw/keyframes/grace-craft-artist/` (scb-A, scb-B, scb-C, scb-Copen, scb-prop-googly, scb-prop-star). Anchor: `art/raw/keyframes/grace-craft-artist/gca-idle.png`, which is the prepped `studio-grace-artist-idle-grey.jpeg` (gracekf4c; 720x1280, flat #808080, top 339, feet row 1095, height 757, feet x-centre 369.5; measured again, matches your numbers). Script: `python3 -I tools/polish/scb_prep.py ...` (a copy of ovs_prep.py with two props and a narrower mouth box, see below). No fal spend.

## What the zip held (differs from the message)

The zip held six JPEGs with Gemini names, not PNGs named scb-*. I matched them by what they show. `studio-grace-artist-idle-grey.jpeg` was not in the zip; the repo already holds it as gca-idle.png, which I used.

| Gemini file | Size | What it shows | Filed as |
|---|---|---|---|
| 70zbb....jpeg (no number) | 1440x2560 | standing, OPEN book angled three-quarters at chest height | scb-A |
| 70zbb...(1).jpeg | 1440x2560 | OPEN book thrust out toward the monsters, leaning | scb-B |
| 70zbb...(2).jpeg | 1440x2560 | standing, CLOSED teal book with a pink star flat against her chest, closed smile | scb-C |
| x32c9....jpeg | 1530x2720 | same as C, open smiling mouth | scb-Copen |
| x32c9...(1).jpeg | 1530x2720 | one puffy googly-eye sticker | scb-prop-googly |
| x32c9...(2).jpeg | 1530x2720 | one puffy pink star sticker | scb-prop-star |

All six are exactly 9:16.

## Prep

Box-filter resize to 720x1280 PNG; background connected to the border within 14 levels of grey snapped to exactly #808080 (all four corners (128,128,128) in all six files); figures shifted only, never resized.

| File | Head top | Feet row | Height | Feet x-centre | Shoe span | Head x-centre | Shift applied |
|---|---|---|---|---|---|---|---|
| gca-idle (anchor) | 339 | 1095 | 757 | 369.5 | 257 to 482 | 370.5 | none |
| scb-A | 340 | 1095 | 756 | 370.0 | 258 to 482 | 370.0 | dx +6, dy -5 (was feet row 1100, x 364.0) |
| scb-B | 340 | 1095 | 756 | 369.5 | 251 to 488 | 367.0 | dx -1, dy -5 (was feet row 1100, x 370.5) |
| scb-C | 339 | 1095 | 757 | 370.0 | 258 to 482 | 370.0 | dx +6, dy -5 (was feet row 1100, x 364.0) |
| scb-Copen | 339 | 1095 | 757 | 370.0 | 258 to 482 | 370.0 | registered on scb-C (dx +6, dy -5) |

Every shift is inside the 6 px limit. A and C needed the same shift and share the stance (same shoe span as the anchor within 1 px). B has a slightly wider stance (shoes 251 to 488) and its head is 3.5 px left of the anchor's.

## scb-Copen: mouth-only lock

Copen is a true twin of C (same closed book, same pose). Registered on C (dx +6, dy -5, forehead mean difference 4.7) it differs from C by a mean of 17 levels over the book and arms (179 pixels over the threshold, noise) and 16 over the legs (97 pixels), against 11,990 pixels in scbkf1's wrong pairing. Only the mouth is taken anyway.

* Box: rows 530 to 585, x 290 to 399 (mouth and chin only). Hull of the changes: x 299 to 369, y 534 to 567, 1,702 px, hard outer edge, 4 px feathered inside.
* Pixel lock result: 1,657 pixels differ from scb-C, all inside the hull; **0 pixels differ outside it** (the script asserts every pixel outside the hull is byte-identical to scb-C; counted again from the saved PNGs: changed pixels span x 299 to 369, y 534 to 567 only).
* Seen by eye on the sheet: closed-lip smile on C, open smiling mouth with teeth on Copen, eyes, brows, nose, cheeks, hair, book and hands identical.

## Props

| File | Content bbox | Margins l / r / t / b | Centre |
|---|---|---|---|
| scb-prop-googly | x 184 to 535, y 463 to 816 (352 x 354 px) | 184 / 184 / 463 / 463 | 359.5, 639.5 |
| scb-prop-star | x 170 to 548, y 455 to 824 (379 x 370 px) | 170 / 171 / 455 / 455 | 359.0, 639.5 |

Resized and background-snapped only (no shift, no paste). Both are centred and well inside the frame.

## Free checks

`python3 -I tools/polish/piccheck.py <pic> --anchor art/raw/keyframes/grace-craft-artist/gca-idle.png --feet 1095`: scb-A, scb-B, scb-C and scb-Copen PASS on ghost, background and feet row (piccheck reads the feet at 1094, inside tolerance). The two props PASS ghost and background; their feet line FAILs only because they hold no figure (same as every earlier prop).

## Seen by eye (`scb-keyframes-sheet.jpg`: gca-idle, A, B, C, Copen; feet line and anchor centre in red)

Same hair, tan paint-splattered apron with brushes in the pocket, grey t-shirt, dark leggings, white fluffy slippers and gold bangles in all five, so her clothes do not change across a bridge. A: standing, the open teal book angled three-quarters at chest height in both hands, small smile. B: arms out, the open cream-paged book (hearts, stars, googly eyes) thrust toward the monsters, lean slight. C: the closed teal book with a pink star flat against her chest, closed smile. Copen: C with an open smiling mouth. Notes for Tom's eye, not fixed: in B the lean is slight (the body stays near upright); the book's left edge is 44 px from the canvas edge, so a matte or clip box must not crop it.
