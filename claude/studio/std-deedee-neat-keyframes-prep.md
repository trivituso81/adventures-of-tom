# Deedee Neat Freak standard keyframes: prep (card c-stdanim-deedee-neat, 2026-12-11)

Source: the 12 Gemini pictures of Tom's `deedee_clean_poses.zip`, matched to codes by eye against Tom's visual map (every picture looked at). Prepped by `python3 -I tools/polish/std_prep.py <unzipped> art/raw/keyframes/standard/deedee-neat --who deedee-neat --fit --xalign vic,cst,trd --force-shift <all 12> --anchor art/raw/stage/studio-deedee-idle-grey.png --map <json>` (the new `--fit` and `--xalign` options of std_prep.py). Output: `art/raw/keyframes/standard/deedee-neat/` (`<code>.png` prepped, `<code>-raw.jpeg` the original). Sheet: `claude/studio/std-deedee-neat-keyframes-sheet.jpg` (red line = feet row 1097, cyan = feet centre 359.5, yellow = head top 336). Report: `claude/studio/std-deedee-neat-prep-report.json`. Nothing paid. Deedee's other Vibe folders are untouched (none existed).

Outfit: dusty-teal short-sleeve t-shirt, thin gold pendant, charcoal drawstring joggers, cream slip-ons.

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
| grd | Gemini_Generated_Image_ty1dmqty1dmqty1d.jpeg | guard, forearms crossed at chest and chin | 334, 764 | 356.0 |
| hit | Gemini_Generated_Image_ty1dmqty1dmqty1d(1).jpeg | recoil crouch, eyes shut, gasp, arms flung out | 336, 762 | 349.0 |
| ddg | Gemini_Generated_Image_ty1dmqty1dmqty1d(2).jpeg | dodge, front shoe on its toe, smile | 350, 748 | 355.5 |
| koa | Gemini_Generated_Image_nd3edqnd3edqnd3e.jpeg | kneeling on one knee, head bowed | 397, 701 | 355.0 |
| kob | Gemini_Generated_Image_nd3edqnd3edqnd3e(1).jpeg | seated flat, legs out, soles toward the viewer | 448, 650 | 249.0 |
| vic | Gemini_Generated_Image_nd3edqnd3edqnd3e(2).jpeg | hands clasped in front of the upper chest | 336, 762 | 359.5 |
| lvl | Gemini_Generated_Image_qnaw6sqnaw6sqnaw.jpeg | fists pumped at shoulder height, grin | 336, 762 | 359.5 |
| runa | Gemini_Generated_Image_qnaw6sqnaw6sqnaw(1).jpeg | far arm fist forward, near arm back | 345, 753 | 281.0 |
| runb | Gemini_Generated_Image_qnaw6sqnaw6sqnaw(2).jpeg | near arm fist across the chest, far arm low | 358, 740 | 239.5 |
| giv | Gemini_Generated_Image_9uvlod9uvlod9uvl.jpeg | far arm out, open palm up, near arm at the waist | 336, 762 | 359.5 |
| cst | Gemini_Generated_Image_9uvlod9uvlod9uvl(1).jpeg | both open hands raised below the chin, no effect | 336, 762 | 359.5 |
| trd | Gemini_Generated_Image_9uvlod9uvlod9uvl(3).jpeg | slumped, knees soft, hands on the thighs | 336, 762 | 359.5 |

## Flags for Tom's eye

- The zip has 13 files, not 12: the two cst pictures (Gemini_Generated_Image_9uvlod9uvlod9uvl(1).jpeg and (2).jpeg) are byte for byte identical. One is cst; the duplicate was not kept.
- ddg: the near arm bends in toward the hip and only the far arm is clearly out; the map asked for both arms bent out for balance. Eye call kept as ddg (it is the only dodge), flagged.
- **No Vibe idle picture exists.** `art/raw/stage/studio-deedee-neat-idle-grey.png` was not in the zip and is not in the repo; only the base `studio-deedee-idle-grey.png` (rust top and sand trousers, the 12-10 brief's decision of no Vibe outfits) exists. Alignment used that anchor's geometry (feet row 1097, centre 359.5, 762 px tall). Ten of the 15 clips start from the idle picture and the idle clip is one of the 15, so nothing can be paid for until the Vibe idle picture is supplied. This outfit overturns the brief's 'no Vibe outfits' decision (claude/studio/deedee-keyframe-brief.md, per-Vibe outfit locks), so each Vibe needs its own idle picture and idle video.
- Pixel shifts and the scale are listed above; nothing was redrawn.
