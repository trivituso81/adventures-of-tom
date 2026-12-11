# Rose standard keyframes: prep record (2026-12-11)

Card c-stdanim2 (part stdanim2a). Source: Tom's zip `0c5f7c66-poses.zip`. No fal spend. Script: `python3 -I tools/polish/std_prep.py <folder> art/raw/keyframes/standard/rose --who rose` (from chs_prep.py). Only the prepped PNGs are kept in `art/raw/keyframes/standard/rose/`; the JPEGs are not. Sheet with the feet line (red) and the anchor's x line (blue): `claude/studio/std-rose-keyframes-sheet.jpg`.

## What was in the zip

Twelve JPEGs, 1530x2720 (9:16), with Gemini file names, none named grd, hit, ... (the work order said `rose-stdanim-keyframes.zip` with coded files). Matched by eye to the twelve poses. **Low confidence: runa and runb.** The two run pictures are nearly the same stride. They differ in the arms: in one the near arm crosses the shirt graphic (taken as runb) and in the other the shirt graphic is clear with a fist forward on the far side (taken as runa). Both were made before the new occlusion prompts (step 2), so check this pair first.

## Prep

Resized to 720x1280 PNG (box filter). The JPEG background is about 119, not 128, so the grey was snapped from each picture's own border median (within 14 levels) to exactly #808080, plus enclosed flat gaps of 300 px or more. Aligned to the anchor (`studio-rose-candy-idle-grey`: head top 340, feet row 1097, feet x-centre 357.0, 758 px tall) by up to 6 px: standing frames (giv, lvl) feet row and x; wide stance, lean, run and tired frames feet row only; kneel and sit (koa, kob) not shifted. A frame more than 6 px off is not shifted and goes back to Tom with the measurement.

| Frame | Zip file | Head top | Feet row before | Height | Feet x-centre | Shift | Feet row after |
|---|---|---|---|---|---|---|---|
| grd | q8wbv2q8wbv2q8wb(3).jpeg | 341 | 1101 | 761 | 338.5 | dy -4 | 1097 |
| hit | q8wbv2q8wbv2q8wb(4).jpeg | 342 | 1098 | 757 | 295.5 | dy -1 | 1097 |
| ddg | q8wbv2q8wbv2q8wb(5).jpeg | 340 | 1097 | 758 | 340.0 | dy +0 | 1097 |
| koa | 2rtrf32rtrf32rtr.jpeg | 506 | 1101 | 596 | 372.5 | none (kneel/sit, lower by design) | 1101 |
| kob | modmz3modmz3modm(1).jpeg | 432 | 1060 | 629 | 242.5 | none (kneel/sit, lower by design) | 1060 |
| vic | d4hu8od4hu8od4hu.jpeg | 341 | 1104 | 764 | 345.0 | NOT applied (over 6 px) | 1104 |
| lvl | d4hu8od4hu8od4hu(1).jpeg | 340 | 1098 | 759 | 357.0 | dy -1 | 1097 |
| runa | qn354iqn354iqn35.jpeg | 340 | 1094 | 755 | 258.5 | dy +3 | 1097 |
| runb | qn354iqn354iqn35(1).jpeg | 341 | 1085 | 745 | 242.5 | NOT applied (over 6 px) | 1085 |
| giv | 5zqwvd5zqwvd5zqw(1).jpeg | 340 | 1098 | 759 | 357.0 | dy -1 | 1097 |
| cst | 5zqwvd5zqwvd5zqw(2).jpeg | 341 | 1098 | 758 | 370.5 | dy -1 | 1097 |
| trd | modmz3modmz3modm.jpeg | 361 | 1111 | 751 | 368.5 | NOT applied (over 6 px) | 1111 |

Not shifted (over 6 px): **vic** (7 px low), **trd** (14 px low), **runb** (12 px high). Nothing was redrawn.

## Free checks

`python3 -I tools/polish/piccheck.py <pic> --anchor art/raw/stage/studio-rose-candy-idle-grey.png --feet 1097`: all twelve PASS ghost (no ghost shapes) and bg (flat #808080 at the border). Feet PASS on grd, hit, ddg, lvl, runa, giv, cst. Feet FAIL on koa (1100) and kob (1060) because kneeling and sitting sit lower by design, and on vic (1103), runb (1084) and trd (1111), the three over 6 px.

## Seen by eye

Side by side with the anchor: same face, hair, outfit and painting on all twelve; one prop-free pose each; nothing cropped, margins clear. grd: forearms crossed in an X, knees bent, firm mouth. hit: jolted back, eyes shut, teeth clenched, hands up. ddg: far lean back, arms swung back, round mouth. koa: on both knees sitting back on the heels, hands on thighs, eyes shut. kob: sitting, legs out toward her nose, leaning back on both hands, head tilted. vic: fists on hips, closed grin. lvl: both bent arms with fists at shoulder height, open-mouth cheer (matches the no-arms-above-head rule). giv: far (nose-side) arm reaching forward at chest height palm up, near arm hanging (matches the far-side staging rule). cst: both arms forward at chest height, wide stance. trd: bent forward, hands on knees, eyes up, mouth open. The two run frames are the weak pair: the same stride with a different arm in front, and the legs do not swap.

## Decision for Tom

vic, trd and runb are each a pure up or down move of the same figure (no resize, no redraw). Shifting them by the measured amount (vic -7, trd -14, runb +12) is free. The four clips that end on or start from them (victory, tired, run A to B, run B to A) are marked `hold_until_tom_answers` in `std-rose-clips.json`.
