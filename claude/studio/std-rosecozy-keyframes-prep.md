# Rose Cozy standard keyframes: prep (stdanim3a, 2026-12-11)

Source: the 12 Gemini pictures in Tom's zip rose_cozy_poses.zip, matched to codes by eye (facing left, hoodie, skirt, bow headband). Prepped by `python3 -I tools/polish/std_prep.py <unzipped> art/raw/keyframes/standard/rose-cozy --who rose --map <json> --force-shift trd,runb,koa,vic,runa`. Output: `art/raw/keyframes/standard/rose-cozy/`. Sheet: `claude/studio/std-rose-cozy-keyframes-sheet.jpg`. Nothing paid. The Rose Candy folder `art/raw/keyframes/standard/rose/` is untouched.

| Code | Zip picture shows | Moved to feet row 1097 | Final top, height |
|---|---|---|---|
| grd | arms crossed up, chin down | 3 px up | 331, 767 |
| hit | wince, hands up, stepping back | 2 px up | 359, 739 |
| ddg | leaning back, arms out, surprised | 1 px up | 332, 766 |
| koa | kneeling, head down (matched wrongly as kob at first, swapped before any spend) | none (sits at its own row, 1098) | 413, 686 |
| kob | sitting back, legs out, eyes shut | 65 px down (the picture floated; shoes and hands now rest on the floor row) | 432, 666 |
| vic | hand on hip, smiling | 9 px up | 324, 774 |
| lvl | cheer, fists up | 2 px up, 4 px across | 331, 767 |
| runa | near arm back, far fist forward | 11 px down | 344, 754 |
| runb | near arm across the front torso, far arm tucked | 13 px down | 347, 751 |
| giv | far arm out palm up, near arm hanging | 1 px up | 333, 765 |
| cst | both palms out, wide stance | 2 px up | 331, 767 |
| trd | hands on knees, tired | 12 px up | 361, 737 |

All 12 are 720 x 1280 PNG with #808080 corners. Shifts are pure moves, no resize and no redraw. koa, vic, trd, runa and runb were over the 6 px rule and were moved anyway (the same call as Rose Candy); each is a whole-picture move.

## Missing: the Cozy idle anchor

`art/raw/stage/studio-rose-cozy-idle-grey.png` was not in the zip and is not in the repo. Alignment used the Candy anchor's geometry (feet row 1097, x-centre 357, 758 px tall), which the Cozy standing poses match within 2 to 3 px. Ten of the 15 clips start from the idle and the idle loop is one of the 15, so nothing can be paid for until Tom supplies it.
