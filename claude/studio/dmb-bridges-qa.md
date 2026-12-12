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
