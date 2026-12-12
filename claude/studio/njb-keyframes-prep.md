# Nana's Joy-Buzzer High-Five keyframes: prep record (2026-12-11)

Card c-rosekf7, thread anim-rose-1. Move: Nana's Joy-Buzzer High-Five (live id `nanas_joy_buzzer_high_five`), Rose, Prankster, Skill 2, 5.0 s. Source: Tom's zip `71b769a0-njb.zip` (four Gemini JPEGs, 1530x2720, no njb names). Script: `python3 -I tools/polish/njb_prep.py art/raw/stage/studio-rose-silly-idle-grey.png <zip folder> <out folder>` (made from snb_prep.py). No fal spend ($0.00).

Anchor note: Tom's message named `studio-rose-silly-idle-grey.jpeg`. The repo has only the prepped PNG `art/raw/stage/studio-rose-silly-idle-grey.png` (made from that JPEG on 12-11, rosekf6); it was used as the anchor and not changed. piccheck accepts an `--anchor` path but never opens it, so the .jpeg path in the command ran as written.

The zip files carry Gemini names, so the mapping was chosen by eye from the pictures (closed vs open mouth, pose, prop). Tell me if any pair is wrong.

| Gemini file | Kept as | What it shows |
|---|---|---|
| `Gemini_Generated_Image_aia5hbaia5hbaia5.jpeg` | njb-A | standing, silver buzzer with red button palm up at chest, other hand cupped beside it, closed smile |
| `Gemini_Generated_Image_4fmcgg4fmcgg4fmc.jpeg` | njb-Aopen | the same pose, mouth open (teeth, tongue) |
| `Gemini_Generated_Image_aia5hbaia5hbaia5(1).jpeg` | njb-B | lunge: front foot forward, rear leg stretched back, one arm out with open palm, other hand on hip, closed smile |
| `Gemini_Generated_Image_aia5hbaia5hbaia5(2).jpeg` | njb-prop-zap | yellow electric zigzag burst, no person |

## Prep

1. All four resized to 720x1280 PNG (box filter); border-connected grey within 14 levels snapped to exactly #808080 (all four corners (128,128,128) in all four files).
2. njb-A aligned to the anchor: 3 px up (feet row was 1100), dx 0 (feet x-centre 354.5 vs anchor 355.0). Inside the 6 px limit. njb-B (lunge) aligned on the feet row only: it already sat on 1097, so no shift (dx and dy 0).
3. njb-Aopen composited onto njb-A mouth-only: registered on the upper face (hair, brow, eye rows) at dx 0, dy 3 up (the same shift as A; mean abs difference 0.50). Mask 4,595 px, box x 252 to 352, y 565 to 627, hard outer edge, 4 px inner feather. 917,005 pixels outside the mask asserted byte-identical to njb-A. In the raw pair, no difference over 18 levels exists outside the mask (0 px). Residual against the open picture inside the mask: 1 px over 25 levels.
4. njb-prop-zap resized and snapped only (content x 51 to 668, y 332 to 961).

| File | Head top | Feet row | Height | Feet x-centre |
|---|---|---|---|---|
| anchor (read only) | 353 | 1097 | 745 | 355.0 |
| njb-A | 353 | 1097 | 745 | 354.5 |
| njb-Aopen | composite of A | 1097 | 745 | 354.5 |
| njb-B | 357 | 1097 | 741 | 377.0 |

## Free checks

`python3 -I tools/polish/piccheck.py <png> --anchor art/raw/stage/studio-rose-silly-idle-grey.jpeg --feet 1097`: anchor, njb-A, njb-Aopen and njb-B PASS (ghost, bg, feet; piccheck measures row 1096 on A and Aopen, 1097 on B, inside its 2 px tolerance). njb-prop-zap was not run through the feet check (no figure).

## Seen by eye

Side-by-side sheet `claude/studio/njb-keyframes-sheet.jpg` (anchor, A, Aopen, B, prop, feet line at 1097) and a close-up of A beside Aopen.
- A: buzzer in the far hand, palm up at chest height, near hand cupped beside it; knees slightly bent; both soles flat; closed smile; eyes open on the viewer.
- Aopen: A with the mouth open; the mouth sits where the closed smile was and nothing else moved.
- B: far arm out forward with an open, upright palm (the hand is a little above shoulder height, not exactly level), near hand on hip, front knee bent, rear leg stretched back, both soles on the ground, closed smile. The buzzer is not visible in B.
- No broken pose, no ghost shape, no second or missing limb.

## Flags for the bridges (risks, not failures)

- The anchor has both hands clasped at the waist and no buzzer, so bridge 1 has the buzzer appear in the hand. The brief said it comes from behind her back; the anchor cannot show that.
- Bridge 2 (A to B) is a larger change than any snb bridge: the stance widens into a lunge (feet x-centre moves from 354.5 to 377.0, height 745 to 741), an arm sweeps out, the other hand drops to the hip, and the buzzer disappears into the palm. snb bridge 2 failed twice on a much smaller change, so the stop-loss rule applies if this one misses.
- Because the stance changes, the bridge 2 prompt does not say "feet planted in place"; it says both feet stay flat.
- The brief's table says "sneaky big grin, brows up" for A. The approved picture shows a closed smile, so the prompts say "closed in a smile".
