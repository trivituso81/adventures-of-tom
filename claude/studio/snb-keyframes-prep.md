# Sneaky Nose Boop keyframes: prep record (2026-12-11)

Card c-rosekf6, thread anim-rose-1. Move: Sneaky Nose Boop (live id `sneaky_nose_boop`), Rose, Prankster, Basic, 4.0 s. Source: Tom's zip `ffd01000-snb.zip` (four Gemini JPEGs, 1530x2720) and, in a second message, the Silly standing anchor (a JPEG, 1530x2720). Tom confirmed the file mapping on 12-11; from now on he attaches raw downloads and Claude names, preps and commits them. Script: `python3 -I tools/polish/snb_prep.py <anchor> <zip folder> <out folder>` (made from bbp_prep.py). No fal spend.

| Gemini file | Kept as |
|---|---|
| `Gemini_Generated_Image_jpf9pjjpf9pjjpf9.jpeg` | snb-A |
| `Gemini_Generated_Image_jpf9pjjpf9pjjpf9(1).jpeg` | snb-B |
| `Gemini_Generated_Image_ocftgbocftgbocft.jpeg` | snb-Bopen |
| `Gemini_Generated_Image_jpf9pjjpf9pjjpf9(2).jpeg` | snb-prop-speedarrow |
| attached image `studio-rose-silly-idle-grey.jpeg` | `art/raw/stage/studio-rose-silly-idle-grey.png` |

Prep: resized to 720x1280 PNG (box filter); background connected to the border within 14 levels of grey snapped to exactly #808080 (all four corners (128,128,128) in all five files).

| File | Head top row | Feet row | Height | Feet x-centre | Shift applied |
|---|---|---|---|---|---|
| studio-rose-silly-idle-grey (anchor) | 353 | 1097 | 745 | 355.0 | 3 px up (lowest sole was row 1100), dx 0 |
| snb-A | 353 | 1097 | 745 | 354.5 | 3 px up (was 1100), dx 0 |
| snb-B | 353 | 1097 | 745 | 355.0 | 3 px up (was 1100), dx 0 |
| snb-Bopen | composite | 1097 | 745 | 355.0 | registered to snb-B on the upper face at dx 0, dy 3 up (the same 3 px) |

All shifts are inside the 6 px limit. Heights are identical (745 px) across the anchor and the three figures, so no scaling was needed.

snb-Bopen is a mouth-and-jaw-only composite onto snb-B: mask 7,341 px, box x 242 to 384, y 556 to 630 (the convex outline of every change in the face box, the lips and the chin line), hard outer edge, 4 px feathered inside it. The other 914,259 pixels are byte-identical to snb-B (asserted by the script). Residual against the open picture inside the mask: 0 px over 25 levels. In the raw pair B and Bopen differ only inside x 247 to 380, y 562 to 626 (nothing above row 450 or below 700).

snb-prop-speedarrow (a glossy pink and white double chevron, no person) was only resized and background-snapped; content spans x 118 to 598, y 452 to 827. It points to the picture's right.

Free checks (`piccheck.py <png> --anchor art/raw/stage/studio-rose-silly-idle-grey.png --feet 1097`): the anchor, snb-A, snb-B and snb-Bopen PASS (ghost, bg, feet; piccheck measures row 1097 on A and 1096 on the anchor, B and Bopen, inside its 2 px tolerance). snb-prop-speedarrow passes ghost and bg; its feet line does not apply (no figure).

Seen by eye on the side-by-side sheet `claude/studio/snb-keyframes-sheet.jpg` (anchor, A, B, Bopen, prop, feet line at 1097) and a close-up of B beside Bopen:
- Anchor: standing in profile, hands clasped at her waist, knees nearly straight, feet flat.
- A: the far (nose-side) arm is raised in front of her at shoulder height, elbow bent, one index finger pointing forward; the near (ear-side) arm hangs loose at her side; knees bent a little; both feet flat on the ground; closed smile.
- B: the far arm straight out forward at shoulder height with the index finger pointing; the near arm loose; knees straighter than A; both feet flat; closed smile.
- Bopen: B with the mouth open (teeth and tongue visible), the jaw following; nothing else changed.
- No broken pose, no drift, no ghost shapes, no second or missing limb.

Notes for the next steps:
- The brief's table says "up on her toes" for A and B. The approved frames have both soles flat, so the bridge prompts say flat feet (Tom, 12-11). The brief row is annotated.
- A is not the exact reverse of the brief's "ear-side hand raised": the arm that points is the far (nose-side) arm in all three poses, as Tom stated.
- The finger in A is already forward at shoulder height, so bridge 1 is mostly the arm rising and the knees bending, and bridge 2 is the elbow straightening. Both are small moves; each clip is sped to its 0.3 to 0.5 s window in the game.
