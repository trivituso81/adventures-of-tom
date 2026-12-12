# Deedee Registered Nut (School Nurse) standard keyframes: prep (card c-stdanim-deedee-nurse, 2026-12-11)

Source: the 12 Gemini pictures of Tom's `deedee_nurse_poses.zip`, matched to codes by eye against Tom's visual map (every picture looked at). Prepped by `python3 -I tools/polish/std_prep.py <unzipped> art/raw/keyframes/standard/deedee-nurse --who deedee-nurse --fit --xalign vic,cst,trd --force-shift <all 12> --anchor art/raw/stage/studio-deedee-idle-grey.png --map <json>` (the new `--fit` and `--xalign` options of std_prep.py). Output: `art/raw/keyframes/standard/deedee-nurse/` (`<code>.png` prepped, `<code>-raw.jpeg` the original). Sheet: `claude/studio/std-deedee-nurse-keyframes-sheet.jpg` (red line = feet row 1097, cyan = feet centre 359.5, yellow = head top 336). Report: `claude/studio/std-deedee-nurse-prep-report.json`. Nothing paid. Deedee's other Vibe folders are untouched (none existed).

Outfit: white lab coat over slate-blue scrubs, maroon stethoscope, SCHOOL NURSE badge on the near side, cream slip-ons.

## What the zip pictures needed

| Check | Result |
|---|---|
| Size and background | 1530 x 2720 JPEGs (9:16), resized to 720 x 1280 PNG (box filter); border grey snapped to exactly #808080 (corners 128,128,128). |
| Scale | The standing figures are 1,008 px tall (head top 199, feet 1207), about 2% smaller than the other two sets; the only Deedee anchor is 762 px tall (feet row 1097). A pure shift would have left her about a third bigger than the anchor, so every frame of this set was scaled by ONE factor, **0.7552** (anchor height over the median upright height), then placed. This is the clip rule 6 resize (same size as the start picture), done once, no redraw. The raw JPEGs are kept next to each PNG. |
| Placement | Feet row (lowest sole) set to 1097 in all 12; feet centre set to 359.5 in the upright poses vic, cst, trd, giv, lvl (the wide stances, lean, run strides and the floor poses keep their own centre). All moves are pure shifts after the one scale. |
| Ground contact | koa (kneeling) and kob (sitting) were drawn floating; their lowest point (back foot or knee, sole of the near sneaker) now rests on row 1097. Eye check on the sheet: both touch the line. |
| Run strides | runa and runb checked at full size: runa far fist high, near arm back, apron tie or coat flap trailing; runb near fist across the chest. Both strides are airborne as drawn (lowest foot on row 1097). |

## Pictures

| Code | Zip file | Shows | Final top, height | Feet x-centre |
|---|---|---|---|---|
| grd | Gemini_Generated_Image_g3y3g5g3y3g5g3y3.jpeg | guard, forearms crossed at chest and chin | 336, 762 | 356.5 |
| hit | Gemini_Generated_Image_g3y3g5g3y3g5g3y3(1).jpeg | recoil crouch, eyes shut, gasp, arms flung out | 336, 762 | 349.5 |
| ddg | Gemini_Generated_Image_g3y3g5g3y3g5g3y3(2).jpeg | dodge, front shoe on its toe, smile | 337, 761 | 355.0 |
| koa | Gemini_Generated_Image_10nkhj10nkhj10nk.jpeg | kneeling on one knee, head bowed | 451, 647 | 366.0 |
| kob | Gemini_Generated_Image_10nkhj10nkhj10nk(1).jpeg | seated flat, legs out, soles toward the viewer | 448, 650 | 259.0 |
| vic | Gemini_Generated_Image_jfo449jfo449jfo4.jpeg | hands clasped in front of the upper chest | 336, 762 | 359.5 |
| lvl | Gemini_Generated_Image_ml41jaml41jaml41.jpeg | fists pumped at shoulder height, grin | 336, 762 | 359.5 |
| runa | Gemini_Generated_Image_ml41jaml41jaml41(1).jpeg | far arm fist forward, near arm back | 346, 752 | 272.5 |
| runb | Gemini_Generated_Image_ml41jaml41jaml41(2).jpeg | near arm fist across the chest, far arm low | 357, 741 | 253.0 |
| giv | Gemini_Generated_Image_ki8j07ki8j07ki8j.jpeg | far arm out, open palm up, near arm at the waist | 337, 761 | 360.0 |
| cst | Gemini_Generated_Image_ki8j07ki8j07ki8j(1).jpeg | both open hands raised below the chin, no effect | 337, 761 | 360.0 |
| trd | Gemini_Generated_Image_ki8j07ki8j07ki8j(2).jpeg | slumped, knees soft, hands on the thighs | 336, 762 | 360.0 |

## Flags for Tom's eye

- No mismatch with the visual map in any of the 12 pictures. koa: head bowed low, near hand on the raised front thigh. kob: seated flat, coat hem fanned on the floor, both soles toward the viewer.
- Naming: the repo calls this Vibe Registered Nut (id deedee_nurse); Tom's brief and the badge say School Nurse. The folder slug is deedee-nurse.
- **No Vibe idle picture exists.** `art/raw/stage/studio-deedee-nurse-idle-grey.png` was not in the zip and is not in the repo; only the base `studio-deedee-idle-grey.png` (rust top and sand trousers, the 12-10 brief's decision of no Vibe outfits) exists. Alignment used that anchor's geometry (feet row 1097, centre 359.5, 762 px tall). Ten of the 15 clips start from the idle picture and the idle clip is one of the 15, so nothing can be paid for until the Vibe idle picture is supplied. This outfit overturns the brief's 'no Vibe outfits' decision (claude/studio/deedee-keyframe-brief.md, per-Vibe outfit locks), so each Vibe needs its own idle picture and idle video.
- Pixel shifts and the scale are listed above; nothing was redrawn.
