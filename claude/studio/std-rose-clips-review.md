# Rose standard clips: first pass (stdanim2b, 2026-12-11)

Tom's go on t-stdanim-rose-go. One H3 Max 768P try each, seed 1, first and last frame locked. The candy idle was reused from main (rose-candy-idle-t1, 2.33 s, baked as body:rose:idle), so no new idle was made or matted.

## Free prep first
| Keyframe | Shift | Feet row now |
|---|---|---|
| vic | -7 px | 1096 |
| trd | -14 px | 1097 |
| runb | +12 px | 1096 |
| koa | -4 px | 1096 |

piccheck: ghost, background and feet pass on all 12 (kob at its sitting row 1060). Run order confirmed on a zoomed crop: runa has the shirt graphic clear (near arm back); runb has the near forearm across the lollipop shirt.

## Results (frames extracted and looked at)
| Clip | Seconds | First and last frame vs keyframe | Verdict |
|---|---|---|---|
| guard | 1.63 | 5.1 / 5.2 | pass |
| guardidle | 4.46 | 5.2 / 5.2 | pass |
| hit | 0.92 | 5.0 / 5.1 | pass |
| dodge | 0.92 | 5.0 / 5.2 | pass |
| ko1 | 1.63 | 5.0 / 5.0 | pass |
| ko2 | 1.63 | 4.9 / 5.2 | pass |
| victory | 2.33 | 5.6 / 5.6 | pass |
| levelup | 1.63 | 5.0 / 5.3 | FAIL: both fists and forearms go above the head from about frame 11 to 16 (Rose rule: no arms above the head) |
| runstart | 0.92 | 5.0 / 5.2 | pass |
| runab | 0.92 | 5.2 / 5.1 | pass: legs pass together near the middle, then the stride reverses, ends on runb |
| runba | 0.92 | 5.0 / 5.2 | pass: same, ends on runa |
| give | 1.63 | 5.6 / 5.7 | pass: far arm reaches palm up, near arm hangs |
| cast | 1.63 | 5.1 / 5.7 | pass |
| tired | 4.46 | 5.8 / 5.7 | pass |

A diff of about 5 is the scale and compression offset every clip shows against its keyframe (the existing idle clip shows 5.7), so it means "same picture". Background stays flat in every clip (border median shift 1 or less).

## Matting
Bria (webm_vp9, Transparent) on the 13 passing clips only. Levelup was not matted. Composited mid frames over magenta look clean (no halo, shoes and ponytail intact).

## Spend (std_rose)
H3 Max 14 clips, 21.8 s requested: $1.72 (billed at 0.08 per second). Bria 13 clips, 23.96 s delivered: $3.354. Total $5.07, over the $2 alert line. Idle reused: $0.

## Watch when baking
ko2 ends sitting with the lowest point at 1060, 37 px above the ground line (that is the keyframe, not a drift). Check the ko2 landing against the ko1 knees in the game.
