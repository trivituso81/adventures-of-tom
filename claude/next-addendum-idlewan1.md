# idlewan1: Art Factory battle idle on the approved Wan recipe (2026-11-28)

## What was done
`battle_idle` in the Art Factory now uses the recipe of the approved Tom idle (job `tom-idle`): the prompt of `tools/art-library/prompts/wan-tom-idle-v1.txt` read from the file word for word (backdrop words, facing and he/his changed per character; no `style_lock`), `alibaba/wan-3.0/image-to-video`, 5 s, 720p, 9:16, the same picture as start and end frame, prompt expansion on, seed 81, audio off, no negative prompt. `models.video_idle` is Wan 3.0. `PIPELINE_LOCK.json` and `qa_gate_v2.py` were not touched (they hold no idle model or length); `verify_lock.py` passes. The prompt is read from its file because it contains the word "sprite", which the lock forbids in `scripts/`. Test: `python3 -I tools/idle_recipe_test.py`.

## The one take (run 46183334380, commit 1c5628a, about $0.50)
Measured on `art-factory/staging/tom/battle_idle/raw_alpha.webm` (150 frames, 30 fps, 720x1280, the cut-out video), figure height 998 px.

| Check | Limit | Result |
|---|---|---|
| Top of the head, highest to lowest | at most 0.4 percent of figure height (4 px) | 0.70 percent (7 px; 0.60 to 0.70 at every alpha threshold from 16 to 250, so not edge noise). FAIL |
| Longest motionless stretch | at most 1 second | 0.17 s (frame to frame change under 1.0). Pass |

Shape: the head top sits at row 172, rises about 6 px to 166 over frames 24 to 48, and settles back by frame 60, then holds near 171 to 172. It is a slow bob, not a flutter.

Baseline for the approved clip (`art/raw/clips/wan-tom-idle-v1.mp4`, measured differently: figure found by distance from the magenta, no cut-out): head top range 5 px of 1238 = 0.40 percent, median frame change 0.59. The new take's median frame change is 1.80. The two numbers are not strictly comparable (different mask, matting jitter adds to the new one), so this is a hint, not a proof.

## Stop-loss
The take misses the pass line, so the work stopped here: no second take, no new prompt text. Nothing was shown to Tom as finished.

## What I think is going wrong
Same prompt, model, seed, length, frames and negative prompt as the approved idle. Two things still differ that the recipe does not cover: (1) the picture sent. The approved job sends a 720x1280 frame (hero figure filling the height on its flat background, built by `fit_frame` in `tools/art-library/wangen.py`); the Art Factory sends `prep_video_source`: a cut-out of the hero on a grey canvas of about 1152x1651 (ratio 0.70) while asking for 9:16, so the model re-frames it and the figure is a different size and place in the video. (2) The measure: the Art Factory keeps only the cut-out video, so the head top is read from the matte, which adds jitter the approved clip's measure did not have.

## Recommended next step (one change)
In `generate_video_item` send the battle idle the frame the approved job sends (the hero picture fitted to 720x1280 the way `fit_frame` does, no cut-out canvas), change nothing else, and also keep the raw Wan video beside `raw_alpha.webm` so the head top is measured on the video the model made, with the same method used on the approved clip. Then one take (about $0.50) and the same two checks. Card `c-idlewan2` holds the prompt.

## Battle Guide takes 5 and 6 (2026-11-28 13:00, measured after Tom: "He's still almost sighing instead of breathing normally")

The Battle Guide makes its idle with the approved recipe and the approved 720x1280 frame, from the new hero. Shoulder line on the raw videos (the row where the body first reaches 80 percent of the torso width, 10 pictures a second, percent of figure height):

| Video | Shoulder lift | Shape |
|---|---|---|
| In the game (`art/raw/clips/wan-tom-idle-v1.mp4`, old hero) | 0.81 percent (10 px of 1240) | up and down inside about 0.6 s, then still |
| Take 5 (`takes/body-tom-idle/t5.mp4` on guidegen) | 1.49 percent | up over about 1 s, a wobble on the way down |
| Take 6 (`t6.mp4`) | 1.82 percent (22 px of 1212) | rises frames 23 to 50, held to frame 64, down by frame 86: a sigh |

So the recipe (model, prompt, seed, frame size) is not what makes the sigh: every video is ONE breath in 5 seconds, and with the new hero that breath comes out twice as big and held. Four misses on two tools (Art Factory on Kling, Art Factory on Wan, takes 5 and 6): stop-loss. No new prompt.

Recommended change of method (card c-idlerecut, waits on Tom's card t-idlerecut-decide): no new video; cut take 6 from frame 22 to 32 (10 px, 0.83 percent, the size of the approved breath), every frame, forward then backward, paced to about 4 seconds a breath. It is the Mudling idle's method (claude/animation-tool-test-exam.md: "calm paced stretch", Tom: "PERFECT"). Limits: take 6 has no blink, and the idle plays slower than the video (Tom's native speed order of 2026-11-25 names the Art Factory pipeline files; this cut is `tools/clip-bake/bake_clip.py`, but it is his call, so it is on the decide card). A preview (take 6 as made beside the recut) was sent to Tom in the chat; it is not in the repo.
