# Rose Prankster standard keyframes: prep (card c-stdanim-rose-prankster, 2026-12-11)

Source: the 14 Gemini pictures of Tom's `rose_prankster_poses.zip`, every one looked at and matched to a code by eye. Two are not part of the set and were left out: a Lamby sheep and a girl in a pink outfit holding a lamb. The zip has no idle anchor; the repo's `art/raw/stage/studio-rose-silly-idle-grey.png` (blue SILLY shirt, hands clasped) is the anchor. Prepped by `python3 -I tools/polish/std_prep.py <unzipped> art/raw/keyframes/standard/rose-prankster --who rose-prankster --anchor art/raw/stage/studio-rose-silly-idle-grey.png --map <json> --fit --xalign vic,cst,trd,giv,lvl --force-shift <all 12>`. Report: `claude/studio/std-roseprankster-prep-report.json`; sheet: `claude/studio/std-roseprankster-keyframes-sheet.jpg` (anchor first).

| Check | Result |
|---|---|
| Size and background | 1530 x 2720 JPEGs resized to 720 x 1280 PNG; border grey snapped to exactly #808080 (corners 128,128,128). |
| Scale | One factor for all 12 so the figure matches the anchor (745 px tall, feet row 1097). |
| Placement | Lowest sole on row 1097 in all 12 (measured 1097 or 1098); koa and kob rest on it. All moves are shifts after the one scale. |

| Code | Shows |
|---|---|
| grd | braced guard, fists up in front, knees bent wide, set brow |
| hit | recoil, eyes shut, mouth open, far arm out ahead, near arm flung back, front shoe lifted |
| ddg | low duck, knees wide, torso pitched down, fists low at the sides |
| koa | kneeling on both knees, rear shoe tucked, hands on the thighs, eyes closed |
| kob | seated, legs bent out in front, arms limp, hands in the lap |
| vic | standing cheer, both arms up in a V, small fists, big smile |
| lvl | near arm pumped straight up, far hand on the hip, open smile |
| runa | stride A: far fist forward, near arm back |
| runb | stride B: near arm across the shirt, far arm behind, opposite legs |
| giv | far arm out at chest height, open palm up, near arm at the waist |
| cst | widened stance, mouth open, both arms up with open curved hands |
| trd | hunched, half-lidded eyes, hands on the thighs above the knees |

Eye check: koa is kneeling and kob is seated (not swapped); runa and runb differ in arm and leg order. Nothing paid.
