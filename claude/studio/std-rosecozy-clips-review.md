# Rose Cozy standard clips: raw review (stdanim3c, 2026-12-11)

Fifteen H3 Max 768P clips, one try each, seed 1, prompt expansion off, first and last frame locked. Raw on #808080, not matted. Spend $2.064 under `std_rose_cozy`, no Bria. Job ids: `claude/studio/std-rosecozy-jobs.json`. Sheets: `std-rosecozy-raw-sheet.jpg` (14 frames per clip), `std-rosecozy-levelup-detail.jpg`, `std-rosecozy-runab-detail.jpg`, `std-rosecozy-runba-detail.jpg`, `std-rosecozy-give-detail.jpg`.

Anchor: `art/raw/stage/studio-rose-cozy-idle-grey.png` is 720x1280 on #808080, feet row 1097, foot centre 356.5, matching the 12 keyframes (feet 1097, centres 321 to 380 by pose). No shift was needed.

Measured (outline overlap of the clip's first and last frame with the keyframe sent, 1.00 is identical): every clip 0.95 to 0.96 at both ends (ko1 end and ko2 start 0.96, ko2 end 0.95). Feet row steady at the start and end of every clip.

| Clip | Frames, length | Seen in the frames |
|---|---|---|
| idle | 107, 4.46 s | Slow breath, one blink, ends as it began. |
| guard | 39, 1.63 s | Forearms rise into the crossed guard, holds. |
| guardidle | 107, 4.46 s | Held guard with a breath and a blink. |
| hit | 22, 0.99 s | Duck back with the hands up, eyes shut. |
| dodge | 22, 0.99 s | Leans back, arms swing out, ends on the lean. |
| ko1 | 39, 1.63 s | Drops onto both knees, head bows. |
| ko2 | 39, 1.63 s | Kneeling to sitting, legs slide out, leans back on the hands. |
| victory | 56, 2.33 s | Hand on hip, grin, holds. |
| levelup | 39, 1.63 s | Both fists rise to about the top of the head, big cheer (frames 14 to 22: fists at hair-top height, not clearly above it). |
| runstart | 22, 0.99 s | Idle into a run stride. |
| runab | 22, 0.99 s | Clean stride, near arm bent, no duplicated limbs seen. |
| runba | 22, 0.99 s | Clean stride back. |
| give | 39, 1.63 s | Far arm reaches out palm up, empty hand, smile; the near arm stays down. |
| cast | 39, 1.63 s | Wide stance, both arms thrust forward, palms out. |
| tired | 107, 4.46 s | Hands on knees, breaths, ends as it began. |

Things to look at in the sheets, the eye call is Tom's:
- Length: H3 Max rounds up to 0.99, 1.63, 2.33 and 4.46 s, the same overrun as Rose Candy. The bake trims to the plan lengths.
- The background is not perfectly flat in a few frames (ko1 and levelup around the first third show a slightly darker grey). The matte removes it.
- koa and kob were swapped before any spend: Cozy koa is kneeling and kob is sitting, as Candy's. ko1 and ko2 use them in that order.
- The runab and runba prompts still say "running in place" (the approved Candy text); the keyframe fix for runb is in the keyframe prompt only.
