# Tom's fresh guard (cards c-guardfresh1, t-guardfresh-paste, c-guardfresh2)

Written 2026-12-04 by the guardfresh1 session. Read by the bake session (c-guardfresh2).

## Why

- Tom's guard in the game is his own arms-crossed upload (`art/raw/clips/own-tom-guard-t1.mp4`, since guardtom2).
- The animator's first Tom rise and lower clips (a boxing stance like the other eight) had a beige ground patch between the feet. Two shape-based cleanups failed; a colour cleanup ate his shoes and outline and was undone in guardtom2.
- Rule from Tom (12-04 23:19): never remove artifacts by cutting pixels; make a fresh animation instead. A clip with a patch is redone, never cleaned.
- Tom's sneakers are white and cream, close to the beige of the old patch, which is why any colour cleanup cuts into them.

## Pictures made here (free, no generator)

| File | Size | How | Figure box |
|---|---|---|---|
| `art/raw/studio/guard/tom-start.png` | 720x1280 | The approved hero `art/clips/start/tom-hero.png` (on exact #FF00FF) scaled by 0.3109 with Lanczos and placed so the figure box matches Tom's studio anchor `art/raw/stage/studio-tom-idle-grey.png` | x 226 to 492, head top 334, feet 1102 (the other eight starts: top 332, feet 1096 to 1099) |
| `art/raw/studio/guard/tom-start-768x1344.png` | 768x1344 | tom-start scaled to 768x1365, bottom 21 rows removed (top aligned, the same fit as the other eight: their start feet x 768/720 land on their pose feet row) | x 241 to 524, top 356, feet 1175 (the other eight poses: feet 1171 to 1191) |

## The other eight, for comparison (facts measured 12-04)

- Start pictures 720x1280, pose pictures 768x1344, exact #FF00FF.
- The animator's delivered clips (Bobby checked): 720x1280, 24 fps, 56 pictures, H.264. First frame feet on row 1109 = the 768x1344 frame scaled by 720/768 (720x1260) with 10 rows of magenta added at the top and bottom.
- The pose: knees bent, feet a little wider, body turned toward the left edge, both fists up at the chin with the elbows tucked, a focused face.

## The message (one paste, three jobs, about $0.41)

Pictures first, then clips, in one message so Tom pastes once: job 1 is the pose picture, its free fit is written out step by step so the clips get two pictures of the same size and foot row (clip picture rule 6), and jobs 2 and 3 are skipped if job 1 fails. Background is #FF00FF, not the studio's #808080, because the card asks for it and the other eight were made and baked on magenta (`--key soft`). The exact text is on card t-guardfresh-paste (field `next`, after "MESSAGE TO PASTE:").

Prices (section 3 of claude/animation-studio.md): picture edit about $0.04; H3 Max $0.08 a second, a 2 s ask comes back 2.333 s, so about $0.19 a clip.

## What the bake session must do

On card c-guardfresh2 (prompt there). In short: download, check sizes and frames, crop and enlarge the feet of every frame of the pose picture and both clips, and bake nothing if a patch or shadow is anywhere.
