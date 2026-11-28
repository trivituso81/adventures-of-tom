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
