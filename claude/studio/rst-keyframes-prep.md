# Rubber-Snake Toss keyframes: prep record (2026-12-11)

Card c-rosekf8, thread anim-rose-1. Move: Rubber-Snake Toss (live id `rubber_snake_toss`), Rose, Prankster, Skill 3, 7.0 s. Source: Tom's zip `29f8c548-rst.zip` (five Gemini JPEGs, 1530x2720). Script: `python3 -I tools/polish/rst_prep.py art/raw/stage/studio-rose-silly-idle-grey.png <zip folder> art/raw/keyframes/rose-prankster` (made from njb_prep.py). No fal spend ($0.00).

Anchor note: Tom named `studio-rose-silly-idle-grey.jpeg`. The repo has only the prepped PNG `art/raw/stage/studio-rose-silly-idle-grey.png`; it was the anchor for alignment and was not changed. piccheck takes an `--anchor` path but never opens it, so the .jpeg path ran as written.

Mapping correction: in my first reply (before the repo was attached) I wrote the table with two files swapped (A and the prop). The prep script's size check caught it. The correct mapping, as implemented, is below; it matches what Tom confirmed by description (A = standing with the snake hanging straight, prop = the snake alone).

| Gemini file | Kept as | What it shows |
|---|---|---|
| `Gemini_Generated_Image_n1mop5n1mop5n1mo.jpeg` | rst-A | standing, far hand holds the snake tail at chest height, snake hanging straight down |
| `Gemini_Generated_Image_v4sffdv4sffdv4sf.jpeg` | rst-A2 | same body, hand lower and nearer the body, snake in an S-curl |
| `Gemini_Generated_Image_n1mop5n1mop5n1mo(1).jpeg` | rst-B | low crouch, far arm forward and low with an empty open hand, near hand on the knee, closed mouth |
| `Gemini_Generated_Image_v4sffdv4sffdv4sf(1).jpeg` | rst-Bopen | the crouch with the mouth open, shouting |
| `Gemini_Generated_Image_v4sffdv4sffdv4sf(2).jpeg` | rst-prop-snake | the green and yellow snake alone, curled in an S |

## Prep

1. All five resized to 720x1280 PNG (box filter); border-connected grey within 14 levels snapped to exactly #808080 (all four corners (128,128,128) in all five files).
2. rst-A and rst-A2 aligned to the anchor: 3 px up (feet row 1100), dx 0 (feet x-centre 355.0 and 354.5 against 355.0).
3. rst-B: its soles sat on row 1111, 14 px below the anchor's 1097, at the same size (height 749 against 745). Aligned by a rigid 14 px shift up, no resampling, dx 0 (x-centre 377.5 is the crouch's own). This is outside the 6 px guard of the other keyframe preps; the script allows 16 px for rst-B only, and the reason is the rule that first and last pictures share size and position.
4. rst-Bopen composited onto rst-B mouth-only. Registered on the upper face at dx 0, dy 14 up (mean abs difference 1.13). The raw open picture is NOT a mouth-only edit of B: its brows and eyes are wider and its hair strands differ (2,465 px over 18 levels above row 580, in x 228 to 346, rows 477 to 580). Those are not taken. The paste region is below the nose only (rows 578 to 651, x 250 to 385): 6,047 px mask, bbox x 246 to 380, y 576 to 643, 4 px inner feather. 915,553 pixels outside the mask asserted byte-identical to rst-B. Residual against the open picture inside the mask: 0 px over 25 levels. So rst-Bopen has rst-B's eyes and brows with the open mouth.
5. rst-prop-snake resized and snapped only (content x 157 to 565, y 363 to 933, so nothing touches an edge).

| File | Head top | Feet row | Height | Feet x-centre |
|---|---|---|---|---|
| anchor (read only) | 353 | 1097 | 745 | 355.0 |
| rst-A | 353 | 1097 | 745 | 355.0 |
| rst-A2 | 353 | 1097 | 745 | 354.5 |
| rst-B | 349 | 1097 | 749 | 377.5 |
| rst-Bopen | composite of B | 1097 | 749 | 377.5 |

## Free checks

`python3 -I tools/polish/piccheck.py <png> --anchor art/raw/stage/studio-rose-silly-idle-grey.jpeg --feet 1097`: rst-A (row 1096), rst-A2 (1097), rst-B (1097) and rst-Bopen (1097) all PASS on ghost, bg and feet. rst-prop-snake has no figure and was not run through the feet check.

## Seen by eye

Sheet `claude/studio/rst-keyframes-sheet.jpg` (anchor, A, A2, B, Bopen, prop; red line at 1097) and a 4x close-up of the mouth of B against Bopen. A: snake held by the tail at chest height, hanging to the shin; A2: the hand lower, the snake in an S; B: crouch, far hand open and empty, near hand on the knee; Bopen: open mouth, nothing else moved. No ghost shape, no second or missing limb.

## Flags for the bridges (risks, not failures)

- The anchor has both hands clasped at the waist and no snake, so bridge 1 has the snake appear in the far hand (it cannot come from behind her back in the anchor).
- Bridge 3 ends with an empty hand while its first frame holds the snake: the model has to let go of it; the game erases it from the clip at the release and flies the prop.
- rst-B's x-centre is 22 px right of the anchor's (the crouch); bridges 3 and 4 move her across that.
