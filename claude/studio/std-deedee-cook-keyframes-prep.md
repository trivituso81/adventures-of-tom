# Deedee Home Cook standard keyframes: prep (card c-stdanim-deedee-cook, 2026-12-11)

Source: the 12 Gemini pictures of Tom's `deedee_cook_poses.zip`, matched to codes by eye against Tom's visual map (every picture looked at). Prepped by `python3 -I tools/polish/std_prep.py <unzipped> art/raw/keyframes/standard/deedee-cook --who deedee-cook --fit --xalign vic,cst,trd --force-shift <all 12> --anchor art/raw/stage/studio-deedee-idle-grey.png --map <json>` (the new `--fit` and `--xalign` options of std_prep.py). Output: `art/raw/keyframes/standard/deedee-cook/` (`<code>.png` prepped, `<code>-raw.jpeg` the original). Sheet: `claude/studio/std-deedee-cook-keyframes-sheet.jpg` (red line = feet row 1097, cyan = feet centre 359.5, yellow = head top 336). Report: `claude/studio/std-deedee-cook-prep-report.json`. Nothing paid. Deedee's other Vibe folders are untouched (none existed).

Outfit: dusty-rose textured blouse with rolled sleeves, cream floral apron with a tied bow and a front pocket holding a wooden spoon and a wire whisk, tan cuffed pants, cream slip-ons.

## What the zip pictures needed

| Check | Result |
|---|---|
| Size and background | 1530 x 2720 JPEGs (9:16), resized to 720 x 1280 PNG (box filter); border grey snapped to exactly #808080 (corners 128,128,128). |
| Scale | The standing figures are 1,028 px tall (head top 175, feet 1202); the only Deedee anchor is 762 px tall (feet row 1097). A pure shift would have left her about a third bigger than the anchor, so every frame of this set was scaled by ONE factor, **0.7412** (anchor height over the median upright height), then placed. This is the clip rule 6 resize (same size as the start picture), done once, no redraw. The raw JPEGs are kept next to each PNG. |
| Placement | Feet row (lowest sole) set to 1097 in all 12; feet centre set to 359.5 in the upright poses vic, cst, trd, giv, lvl (the wide stances, lean, run strides and the floor poses keep their own centre). All moves are pure shifts after the one scale. |
| Ground contact | koa (kneeling) and kob (sitting) were drawn floating; their lowest point (back foot or knee, sole of the near sneaker) now rests on row 1097. Eye check on the sheet: both touch the line. |
| Run strides | runa and runb checked at full size: runa far fist high, near arm back, apron tie or coat flap trailing; runb near fist across the chest. Both strides are airborne as drawn (lowest foot on row 1097). |

## Pictures

| Code | Zip file | Shows | Final top, height | Feet x-centre |
|---|---|---|---|---|
| grd | Gemini_Generated_Image_4oqspv4oqspv4oqs.jpeg | guard, forearms crossed at chest and chin | 350, 748 | 356.5 |
| hit | Gemini_Generated_Image_4oqspv4oqspv4oqs(1).jpeg | recoil crouch, eyes shut, gasp, arms flung out | 335, 763 | 353.0 |
| ddg | Gemini_Generated_Image_4oqspv4oqspv4oqs(2).jpeg | dodge, front shoe on its toe, smile | 336, 762 | 365.5 |
| koa | Gemini_Generated_Image_2emegl2emegl2eme.jpeg | kneeling on one knee, head bowed | 347, 751 | 360.0 |
| kob | Gemini_Generated_Image_2emegl2emegl2eme(1).jpeg | seated flat, legs out, soles toward the viewer | 467, 631 | 325.0 |
| vic | Gemini_Generated_Image_2emegl2emegl2eme(2).jpeg | hands clasped in front of the upper chest | 336, 762 | 359.5 |
| lvl | Gemini_Generated_Image_t4a0yxt4a0yxt4a0(3).jpeg | fists pumped at shoulder height, grin | 336, 762 | 359.5 |
| runa | Gemini_Generated_Image_t4a0yxt4a0yxt4a0(4).jpeg | far arm fist forward, near arm back | 361, 737 | 278.5 |
| runb | Gemini_Generated_Image_t4a0yxt4a0yxt4a0(5).jpeg | near arm fist across the chest, far arm low | 352, 746 | 243.0 |
| giv | Gemini_Generated_Image_i1dhd1i1dhd1i1dh.jpeg | far arm out, open palm up, near arm at the waist | 336, 762 | 359.5 |
| cst | Gemini_Generated_Image_i1dhd1i1dhd1i1dh(1).jpeg | both open hands raised below the chin, no effect | 336, 762 | 359.5 |
| trd | Gemini_Generated_Image_i1dhd1i1dhd1i1dh(2).jpeg | slumped, knees soft, hands on the thighs | 336, 762 | 359.5 |

## Flags for Tom's eye

- No mismatch with the visual map in any of the 12 pictures. runa shows the trailing apron tie behind the back hip; giv shows the spoon-pocket (nose) side arm out, palm up, and the near arm resting at the apron bow.
- **No Vibe idle picture exists.** `art/raw/stage/studio-deedee-cook-idle-grey.png` was not in the zip and is not in the repo; only the base `studio-deedee-idle-grey.png` (rust top and sand trousers, the 12-10 brief's decision of no Vibe outfits) exists. Alignment used that anchor's geometry (feet row 1097, centre 359.5, 762 px tall). Ten of the 15 clips start from the idle picture and the idle clip is one of the 15, so nothing can be paid for until the Vibe idle picture is supplied. This outfit overturns the brief's 'no Vibe outfits' decision (claude/studio/deedee-keyframe-brief.md, per-Vibe outfit locks), so each Vibe needs its own idle picture and idle video.
- Pixel shifts and the scale are listed above; nothing was redrawn.
