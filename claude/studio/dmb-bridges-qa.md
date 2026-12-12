# Deedee Makes It Better (dmb): raw bridge clips, first look (card c-deedeekf1, 2026-12-11)

Three H3 Max 768P bridges, seed 1, expansion off, each made once, prompts word for word from `claude/studio/dmb-bridges.json`. $0.0736 each, $0.2208 in all, logged in `claude/studio/fal-spend.json` (dmb total $0.22). No Bria. Clips: `art/raw/clips/dmb-bridge1-idle-A-t1.mp4`, `dmb-bridge2-A-B-t1.mp4`, `dmb-bridge3-B-idle-t1.mp4`. Frame strips (all 22 frames, 0.04 s apart): `claude/studio/dmb-bridge1-idle-A-t1-strip.jpg`, `dmb-bridge2-A-B-t1-strip.jpg`, `dmb-bridge3-B-idle-t1-strip.jpg`.

## Measured (free checks)

| Check | Bridge 1 idle to A | Bridge 2 A to B | Bridge 3 B to idle |
|---|---|---|---|
| Frames, size | 22 at 24 fps, 768 x 1344 | same | same |
| First frame vs its keyframe (mean pixel difference, 0 px offset) | 2.1 | 1.8 | 1.7 |
| Last frame vs its keyframe | 1.8 | 1.7 | 2.1 |
| Feet row drift across the clip | 1159 to 1161 | 1159 to 1160 | 1159 to 1161 |
| Feet x drift | 1 px | 0.5 px | 1.5 px |

Geometry: the video is the 720 x 1280 keyframe scaled uniformly by 1.0667 and cropped 10.5 px off the top and bottom (the figure loses nothing). Undo it with a scale of 0.9375 and 10 px of padding each side; with that undone the first and last frames sit on their keyframes at 0 px offset. The video grey is (125,125,125), not (128,128,128): the bake or matte step snaps it. Both are free steps, nothing to regenerate.

## What the frames show (every strip looked at)

| Bridge | Motion as it plays | Misses or risks |
|---|---|---|
| 1 idle to A (0.0 to 0.5 s on screen, clip sped 1.84x) | Both hands come up from her sides and are on her hips by frame 9 (0.38 s); the chin tucks a little; a held pose from frame 9 to the end (0.5 s of still). Badge side and far side are right; the last frame is dmb-A. | She blinks, eyes shut frames 3 to 6 (0.12 to 0.25 s, about 0.07 s on screen after the speed-up). |
| 2 A to B (2.7 to 3.35 s, sped 1.42x) | Near hand leaves the hip frame 1, crosses the chest frames 2 to 3, reaches her lips frame 4, and is held against her lips frames 5 to 13 (0.21 to 0.54 s). It lowers to a flat palm-up under the chin frames 14 to 16; the lips are pushed forward from frame 16; far hand stays on her hip all the way. Last frame is dmb-B. | **The kiss reads as a hand held over her mouth for about 0.33 s, not a quick kiss to the palm** (no moment shows her lips on a palm and the hand turning). The hold is about 0.23 s on screen. This is the one to judge by eye. |
| 3 B to idle (4.4 to 5.0 s, sped 1.53x) | Near hand lowers across the front of her coat, passing her stomach, frames 2 to 7; eyes closed frames 4 to 7; arms hang by frame 10 (0.42 s) and the smile is closed from frame 9; still to the end (12 frames, 0.5 s). Last frame is the idle. | Another blink while the arm drops. The motion is done by about 0.42 s, so about half of the clip is a held standing pose (fine at the 0.6 s window). |

## Verdict

None of the three is a failure by the checks (right hands, no left or right errors, no drawn hearts, no prop, no drift, first and last frames match). Bridge 2 is the one that might not read as "a brief palm kiss": a call for Tom's eye, not a miss. Nothing is retried (one try each, as ordered). Next: Tom's look on card t-dmb-bridges-qa. A Bria matte quote is held until he answers.

## Bridge 2 retry t2 (Tom's GO 12-11 18:42, prompt-only, $0.0736)

Tom's QA of t1: bridges 1 and 3 PASS, bridge 2 FAIL (badge-side hand flat over mouth and nose base, frames 5 to 13, 0.33 s). Retry: Tom's revised physical-motion prompt (word for word in `dmb-bridges.json`, bridge 2 `t2`), same seed 1, same first and last frames, expansion off. Clip `art/raw/clips/dmb-bridge2-A-B-t2.mp4`, strip `claude/studio/dmb-bridge2-A-B-t2-strip.jpg`. 22 frames, 768 x 1344. First and last frames match dmb-A and dmb-B (mean difference 1.9 and 1.7). Spend logged: dmb total $0.2944, no alert. Bridge 1, bridge 3, t1 stay as they are.

What the frames show (all 22 looked at): frames 1 to 4 the near hand leaves the hip and crosses the chest; frame 5 to 6 the hand is at the lower chest and her eyes are shut; frames 7 to 16 the hand is flat over her mouth and nose with eyes shut (10 frames, 0.42 s); frames 17 to 22 the hand drops to palm-up under the chin, lips puckered, eyes open and glancing up; far hand stays on the hip throughout. Verdict: **same failure as t1, a little longer** (10 frames covered against 9, and now the eyes are shut from frame 5). The prompt words "without covering her nose or holding over her mouth" did not change it. The end pose, the far hand and the eye glance are right.

Two misses the same way, so I stop (stop-loss). No third try was made and no Bria. What I think is going on: both clips make the same move, hand to mouth and hold, because the model has no way to show a palm kiss in under one second between these two locked frames. A change of method would be needed rather than more wording, for example a plan where the palm kiss is two shorter bridges through a middle keyframe (hand an inch from the lips, palm facing her), which is a new picture (paid) and needs Tom's go.

## Middle keyframe and the two half-bridges (Tom's GO 12-11 18:54, $0.1472)

Tom confirmed bridge 2 t2 FAIL and supplied the middle picture. Bridge 2 (single hop) is retired; t1 and t2 stay in the repo for reference only. Bridges 1 and 3 are untouched and passed.

**dmb-M.png (free, $0).** Tom's Gemini picture saved as `art/raw/keyframes/deedee-registered-nut/dmb-M.png` (raw next to it as `dmb-M-raw.jpeg`; `tools/polish/dmb_prep_m.py`). Same one factor as dmb-A and dmb-B, 0.7542 about the feet (the raw figure measures 1,009 px tall, as A at 1,009 and B at 1,008), then the same shift dx +14, dy -110. Feet row 1097 and feet x 360.0 are the anchor's; figure top 338, height 760. `piccheck.py --feet 1097`: ghost PASS, background PASS, feet PASS (feet row 1096, as A and B). Side by side with A and B (`claude/studio/dmb-AMB-sheet.jpg`): same size and position, far hand on the hip, near hand under the puckered lips with the palm angled toward her mouth, nose and both eyes clear.

**Made once each, H3 Max 768P, seed 1, expansion off, prompts word for word from Tom** (in `dmb-bridges.json`). Logged: $0.0736 each, dmb total $0.4416, no alert beyond the $2 line. Uploads: dmb-M sent to fal storage from the shell, size verified.

| Check | 2a A to M | 2b M to B |
|---|---|---|
| Clip | `art/raw/clips/dmb-bridge2a-A-M-t1.mp4` | `art/raw/clips/dmb-bridge2b-M-B-t1.mp4` |
| Frames | 22 at 24 fps, 768 x 1344 | same |
| First frame vs its keyframe | 1.9 (A) | 1.7 (M) |
| Last frame vs its keyframe | 1.7 (M) | 1.7 (B) |

**What the frames show (all 22 of each looked at).**

| Bridge | Frames | Motion |
|---|---|---|
| 2a A to M | 1 to 4 | Near hand leaves the hip. Eyes close frames 4 to 9. |
| | 5 to 9 | Hand crosses the lower chest and rises over the badge; eyes shut. |
| | 10 to 11 | Hand arrives beneath her lips, eyes open again. |
| | 12 to 22 | Held at the middle picture (11 frames, about 0.46 s): hand under the lips, fingers by the chin, **nose and both eyes clear; the mouth is not covered**. |
| 2b M to B | 1 to 7 | Palm lowers from under the lips, turning flat, fingers forward; lips stay puckered. Eyes shut frames 5 to 9. |
| | 8 to 22 | Flat palm-up under the chin, eyes open and glancing up over the palm (the end picture held for about 0.6 s). Far hand on the hip all through. |

Verdict from the frames: no hand over the mouth or nose in either clip, the thing that failed t1 and t2. Far hand, feet, coat, stethoscope and badge are steady; first and last frames land on their keyframes. Two risks for Tom's eye: (1) each clip has a blink of 5 to 6 frames (0.2 to 0.25 s of the clip) while the hand moves; (2) the move happens early and the rest is a hold: 2a is done by frame 11 (0.46 s), 2b by frame 8 (0.33 s). Tom's targets (0.35 s and 0.30 s on screen) would need 2.6x and 3.1x, above the 2.3x ceiling in `dmb-bridges.json`. Free fix if Tom passes them: play only the moving part of each clip (2a frames 1 to 12, 2b frames 1 to 9) at about 1.4x to 1.0x; nothing is regenerated. It also keeps the blink to about 0.1 s on screen.

Nothing else was done: no Bria, no bake, no wiring.
