# Registered Nut bridges, run 1 (asw, ccm, wbt, tmb; deedeekf6, 2026-12-11)

Tom GO in chat 20:20 (cap $1.05, one run per start and end pair, stop on any billing error, no Bria, no per-move watch cards). All 13 submitted at once on minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion disabled, first and last frame locked, inputs exactly as in each `<code>-bridges.json`. Every job completed; no billing error. Spend: 13 x $0.0736 = **$0.9568** (asw $0.2208, ccm $0.2208, wbt $0.2208, tmb $0.2944). Bria: $0.00.

Measured on all 13: 768 x 1344, 22 pictures at 24 fps; feet row 1159 to 1161 and feet x-centre 384 in every picture (no drift).

| Move | Bridge | Clip | fal request | Claude QA | What the frames show |
|---|---|---|---|---|---|
| asw | asw1-idle-A | art/raw/clips/asw1-idle-A-t1.mp4 | 01a2687d-91d6-7a60-9bca-d0cc4cb4d249 | PASS | Feet locked. Near hand goes to the coat pocket and comes up pinching the white pad by picture 10; far hand settles on the hip; ends on asw-A. Eyes shut pictures 4 to 8. |
| asw | asw2-A-B | art/raw/clips/asw2-A-B-t1.mp4 | 01a2687d-919c-7ef1-a25e-71cce9ae8b5f | PASS, check | Pad passes across the chest pictures 6 to 10 and ends in the far hand, arm out, near hand on hip, on asw-B. At picture 10 the pad is close to chin height. Eyes shut pictures 6 to 10. No visible forward lean (the keyframes have none either). |
| asw | asw3-B-B2 | art/raw/clips/asw3-B-B2-t1.mp4 | 01a2687d-91da-7f53-ae2b-8229af5348b7 | PASS | Extended arm lowers about a hand width from picture 10; torso and hip hand steady. Eyes shut pictures 6 to 8. |
| ccm | ccm1-idle-A | art/raw/clips/ccm1-idle-A-t1.mp4 | 01a2687d-91d2-7361-af47-edf12ca124b3 | PASS | Tray with four red cups comes from low at her side (not clearly from behind her back) pictures 6 to 10 and settles level at chest height on ccm-A. Eyes shut pictures 6 to 8. |
| ccm | ccm2-A-B | art/raw/clips/ccm2-A-B-t1.mp4 | 01a2687d-91dc-7430-8492-852c1a6436cd | PASS, check | Tray bounces at picture 8; the four cups lift off, cross in front of her face at picture 10 and leave the top of the picture by 14; empty tray held level to the end. Cups are erased from picture 8 on when baked (the game flies them), which also removes the face crossing. |
| ccm | ccm3-B-idle | art/raw/clips/ccm3-B-idle-t1.mp4 | 01a2687d-91d5-7710-ba26-39e90fa87694 | PASS | Empty tray tips down and goes behind her far side pictures 4 to 8, then gone; arms hang at her sides from picture 12. Eyes shut pictures 6 to 10. |
| wbt | wbt1-idle-A | art/raw/clips/wbt1-idle-A-t1.mp4 | 01a2687d-91d8-78d0-ae61-a09b3d7e6f9a | PASS, check | Blankets come from her near hip, look like a loose draped bundle at picture 6, then become the folded two-layer stack at chest height by picture 10. Eyes shut pictures 6 to 8. |
| wbt | wbt2-A-B | art/raw/clips/wbt2-A-B-t1.mp4 | 01a2687d-91dc-7440-9915-2cfc01b36bdf | CHECK | No dip to the waist: she raises the stack straight up to head height at picture 10 and the blankets fade out near the top corner by picture 12 (they do not fly clear). Her hands pass at chin and cheek height at pictures 10 to 12, which breaks the hands-below-chin rule for about 2 pictures. Ends palms up on wbt-B. Eyes shut pictures 2 to 8. Blankets erased from picture 10 when baked. |
| wbt | wbt3-B-idle | art/raw/clips/wbt3-B-idle-t1.mp4 | 01a2687d-9568-7800-a54b-c0db54c2d3e5 | PASS | Open hands lower, arms hang at sides from picture 10. Eyes shut pictures 6 to 8. |
| tmb | tmb1-idle-A | art/raw/clips/tmb1-idle-A-t1.mp4 | 01a2687d-955d-72a0-830a-622fc48c004f | PASS | Arms open out to chest height, palms up, from picture 6; ends on tmb-A. Eyes shut pictures 2 to 4. |
| tmb | tmb2-A-B | art/raw/clips/tmb2-A-B-t1.mp4 | 01a2687d-955b-7e23-93bc-efbe483ce417 | PASS | Arms draw in, hands press flat on the chest well below the chin from picture 6; eyes close and stay closed. Hands never near the face. |
| tmb | tmb3-B-C | art/raw/clips/tmb3-B-C-t1.mp4 | 01a2687d-9584-71e3-b33a-e716f4a7e025 | PASS | Hands slide down and clasp at the chest, eyes open from picture 10; ends on tmb-C. |
| tmb | tmb4-C-idle | art/raw/clips/tmb4-C-idle-t1.mp4 | 01a2687d-95d8-73d3-9fdf-f2c6226c2ae0 | PASS | Hands unclasp and arms lower to the sides by picture 10. Eyes shut pictures 2 to 6. |

Strips (every second picture): `claude/studio/<bridge>-t1-strip.jpg`.

Across the set: a blink of 2 to 4 sampled pictures mid-clip in 11 of 13 (the same as lps). At game speed (1.15x to 3.45x) a blink lasts about 0.05 to 0.15 s.

Not done: no retry of any pair, no second seed, no Bria. Tom QA card: t-rn4-bridges-qa.
