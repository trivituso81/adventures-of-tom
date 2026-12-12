# lbp keyframes prep (Rose, Lamby Lover Basic, Lamby Bop, 4.0 s)

Zip from Tom, 2026-12-11 (`0cb45782-lbp.zip`, four raw Gemini files, pink bunny hoodie). Free prep only. Script: `tools/polish/lbp_prep.py`. Nothing paid, nothing run on fal or Bria. Spent: $0.00. Card c-rosekf17. Move id in the game and the spend ledger: `pocket_pretzel_and_pat` (named Lamby Bop since 12-01).

## Mapping (by eye)

The names in Tom's mapping list (`6993246547853786087.jpg`, `7xjpgx2bd962.jpg` and so on) are not the zip's file names. The zip holds Gemini names, so each file was matched by what it shows, against Tom's four descriptions.

| Keyframe | Gemini file | Size | What it shows |
|---|---|---|---|
| lbp-A | `Gemini_Generated_Image_qqketzqqketzqqke.jpeg` | 1530x2720 | standing, feet together; Lamby hugged against her belly, his face toward the viewer; other hand hangs open at her side; closed smile |
| lbp-Aopen | `Gemini_Generated_Image_aioglsaioglsaiog.jpeg` | 1530x2720 | the same standing pose, mouth open (shouting "Lamby bop!") |
| lbp-B | `Gemini_Generated_Image_qqketzqqketzqqke(1).jpeg` | 1530x2720 | the lunge: leaning forward, front knee bent, one arm straight out ahead holding Lamby by a hind leg, the other arm out behind with an open palm |
| lbp-prop-heart | `Gemini_Generated_Image_aioglsaioglsaiog(1).jpeg` | 1530x2720 | one small plump glossy pink heart with a white highlight, centred |

All four go to 720x1280 PNG with a box filter (2.125x exact). Border-connected grey within 14 levels of #808080 is snapped to exact #808080; all four corners of every file are (128,128,128). The anchor is `art/raw/stage/studio-rose-cozy-idle-grey.png` (the picture Tom attached is byte-identical to the repo file, `cmp`): top 334, feet row 1097, height 764, foot x-centre 356.5. The outfit matches the anchor (bunny-print hoodie, cream floral skirt, pink leggings, pink sneakers, pink bow headband). Lamby is the faded grey-beige plush.

## Alignment

| Frame | Before (top / feet / h / foot x) | Shift | After (feet row / foot x) |
|---|---|---|---|
| lbp-A | 333 / 1098 / 766 / 356.5 | dx 0, dy -1 | 1097 / 356.5 |
| lbp-B | 334 / 1097 / 764 / 418.5 | none | 1097 / 418.5 |

lbp-A is a standing pose, so both the feet row (1097) and the feet x-centre (anchor 356.5) are locked; it needed only 1 px up. lbp-B is a lunge with a wide stance, so only the feet row is locked (it was already on 1097); its feet centre sits 62 px right of the anchor's because the stance is wide, which is the pose, not a drift. Heights 766 and 764 against the anchor's 764.

## lbp-Aopen: mouth and jaw only

The open picture is a separate Gemini generation, so it was registered to lbp-A on the bow, hair and forehead rows only (dx 0, dy -1, mean abs diff 0.673, no face used). Mask: convex hull of the changed mouth, chin and jaw region (search window x 262 to 349, rows 572 to 635, below the nose tip), dilated 9 px, 4 px inner feather, 4,180 px, bbox x 258-352, y 572-630. lbp-A and lbp-Aopen differ in 4,093 pixels, bbox x 258-352, y 572-630, and every pixel outside the mask is identical to lbp-A (917,420 checked). Residual inside the mask against the open picture: 8 pixels over 25.

Things to know, from the pictures:

1. **The beauty mark moves with the jaw.** The mark beside the lower lip is in both pictures: (283, 603) in lbp-A and 2 px right, 5 px lower (285, 608) in the open picture. Both positions are inside the mask, so the composite holds exactly one mark, the open picture's (asserted).
2. **The open picture's eyes and brows differ from lbp-A's.** Outside the mask the two pictures differ in 1,462 pixels over 18 after blur: the eyes and brows (rows 481 to 536, the open picture draws them a little wider), the cheek outline on the near side (x 249 to 260), and the nose (rows 562 to 571). None of it is used: those pixels stay lbp-A's, as Tom asked ("strictly mouth-only"). Zoom (closed, composite, composite with mask outline): `claude/studio/lbp-mouth-zoom.jpg`. All pictures with the feet line: `claude/studio/lbp-keyframes-sheet.jpg`.

Checked again on the saved files: `lbp_prep.py` reproduces all four PNGs byte for byte (`cmp`).

## piccheck (`python3 -I tools/polish/piccheck.py --anchor art/raw/stage/studio-rose-cozy-idle-grey.png --feet 1097 <png>`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| lbp-A | PASS | PASS | PASS | 1097 | PASS |
| lbp-Aopen | PASS | PASS | PASS | 1097 | PASS |
| lbp-B | PASS | PASS | PASS | 1097 | PASS |

The heart was resized and snapped only (not run through piccheck: it checks a figure). It is centred on the picture (bbox x 231-488, y 529-751, centre 359.5, 640).

## For Tom's eye (facts from the pictures, nothing redrawn, nothing blocks the bridges)

| Frame | What I see | Why it matters |
|---|---|---|
| lbp-A and lbp-B | In lbp-A the arm hugging Lamby is the one on the camera's side of her (the sleeve crosses her front, the other hand hangs open at the front of the picture). In lbp-B the arm holding Lamby leaves the shoulder on the picture's far side from the visible ear, and the open balance hand is the one on the ear side. By my reading that is the other arm | Rule 5 (same hand in every clip that shares a picture). Bridge 2 may show Lamby changing hands, or an arm crossing. The prompt names the lamb arm by its job, never by side, so the model can resolve it, and the locked last picture decides. Say so on the GO card if you want lbp-B remade instead |
| lbp-A | Lamby's head sits at about chest height and his body hangs to the hip, so he covers her belly and part of the skirt; his face is toward the viewer as briefed. The brief said belly height with the face well below her chin: it is, by about a head | Fine for the bridge; it is the line the mouth swap sits above |
| lbp-B | The held arm is straight out at about chest height, a little below the shoulder (the brief said shoulder height); Lamby hangs from a hind leg with his body flopped forward, whole, not cut off by the picture edge | Reads as the bop swing; the game lands the monster hit at 2.1 s |
| lbp-B | Her face is turned toward the viewer more than in the anchor and lbp-A; the stance is wide with the back heel up | Bridge 2 has to turn her torso toward the viewer as she lunges; the locked last picture decides how far |
| lbp-A, lbp-B | Body is the same size as the anchor (heights 766 and 764 against 764) and the head is the same size in all three, so no head resize was needed | Nothing to judge on head size |

## Timing work order (4.0 s, Basic)

| Time (s) | What the player sees | Made by | Cost |
|---|---|---|---|
| 0.0 to 0.5 | Lamby comes out from behind her back to her belly | Bridge 1, standing to lbp-A, ONE 0.92 s request played at 1.84x | paid |
| 0.5 to 1.8 | lbp-A held; lbp-Aopen swapped in for the line "Lamby bop!" 0.6 to 1.4, ending closed; the game slides Rose to the monster 1.5 to 1.8 | held pictures, the game | free |
| 1.8 to 2.1 | She leans in, steps into the lunge and swings Lamby forward in one bop; it lands at 2.1 | Bridge 2, lbp-A to lbp-B, ONE 0.92 s request played at 3.07x | paid |
| 2.1 to 2.7 | lbp-B held; the game bops the monster at 2.1 (short stop, small shake, squash), flies the heart from the monster in a high arc over everyone's heads to the most-hurt family member 2.25 to 2.95, PAT PAT over them from 2.4 | held picture, the game, lbp-prop-heart | free |
| 2.7 to 3.0 | Lamby swings back to her belly | Bridge 2 played backward | free |
| 3.0 to 3.5 | lbp-A held; the game slides Rose home 3.1 to 3.5; the member glows soft pink 3.0 to 4.0 (the 5 percent heal) | held picture, the game | free |
| 3.5 to 4.0 | Lamby goes behind her back and her hands come together at her waist | Bridge 1 played backward | free |

Segments add to 4.0 s (0.5 + 1.3 + 0.3 + 0.6 + 0.3 + 0.5 + 0.5). Bridge 2's window is only 0.3 s, so its 22 frames play at 3.07x, so the screen shows about 18 of them at 60 Hz and the landing frame must be kept; the wiring session checks that. Staging from the brief: no lamb or fleece in front of her chin while she speaks; the heart goes clear of Tom's head and she never reaches toward the family; the bop is a gentle plush flop on the monster's front, so it does not repeat Lamby Launch.

## Cost quote

`claude/studio/lbp-bridges.json` (also copied beside the keyframes), two requests on minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion disabled, first and last frame locked, each ONE 0.92 s clip. Prompts are script-checked: zero left or right words (hands named by distance from the camera, the lamb arm named by its job), zero emotion words, no negations, physical motion only.

| Item | Amount |
|---|---|
| fal `estimate_cost`, 2 requests (confidence exact: 0.92 s x $0.08) | $0.0736 each, **$0.1472 for both** |
| Suggested cap | $0.15 |
| Worst case if billed on delivered length (1.62 s each) | $0.2592 |
| One retry of either bridge, if Tom asks | $0.0736 |
| Bria matte, quoted separately after Tom's QA (about $0.13 per passed bridge plus the stills) | not included |
| Spent so far on `pocket_pretzel_and_pat` | $0.00 (alert at $2 per move) |

Risks: bridge 1's last picture shows the lamb already at her belly, so he must come from behind her back, not appear (the bas B1 lesson); bridge 2 may show the hand swap described above.

Waiting on Tom's GO. Not done: no fal request, no Bria, no line baked or generated, no retry, no second seed.
