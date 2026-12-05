# Batch 00: the pilot, Tom's Overhead-Bin Bag Bash (card c-studiopilot1)

Process: claude/animation-studio.md. This record is written as the batch runs: every fal reply's links and charges go in the moment the reply arrives (section 5, step 5).

Status: finished 2026-12-04 23:3x. Plan approved 18:13; the move approved 22:45; mattes made and checked; sources in the repo. Next: wiring (c-studiowire1).

## 1. The plan (approved 12-04 18:13)

Tom's go came with his line, "Oops I think I went over the weight limit again" (written with a comma and a full stop: "Oops, I think I went over the weight limit again."), and the roller picture. Two changes after the go, both free and made by Claude: (1) the line is 13 syllables, so the run in and run home are dropped (Tom heaves from his home spot; a thrown bag needs no run) and the 1.05 s go to the line; (2) the roller has a purple tag, not the yellow HEAVY tag of the spec, so picture job 4 makes the HEAVY version, from a repo link (the link-as-source test of section 9).

| Item | Plan |
|---|---|
| Move | Overhead-Bin Bag Bash (`overhead_bin_bag_bash`), Tom, Frequent Flier Skill 2, 2 Pep, standard Clobber, then Bag Bashed (Attack -20%, 2 turns). Overpep (bowl across a row) is Stage B, not built. |
| Slot and length | Skill 2: 5.00 s (section 4) |
| Type | 2, a heaved thing. The bag is never in a body video: it drops from above onto his raised hands (the overhead bin), and the game throws it. |
| Spoken line | Tom's: "Oops, I think I went over the weight limit again." 13 syllables: 2.6 s at 0.2 s a syllable (the pace of "Reserved." in Reserve Card Flex), 3.9 s at the file's 0.3 count. Planned at 2.6 s; a longer recording lengthens state 4 only (section 4), and the total is checked when the line is baked. Until then it plays through speech synthesis. |
| Bag | 05-carryon-roller of the Zone One bundle, attached by Tom: 720x1280 transparent PNG in the same frame as Tom, bag at x 275 to 443, handle top row 793, wheels row 1101 (308 px tall, Tom 770). Grey hard shell, purple tag. Kept as `art/raw/stage/studio-tom-carryon-roller.png` and on #808080 as `-grey.png` (the source of job 4). The HEAVY version (job 4) becomes the stage object for this move; Zone One keeps the purple one. |
| Anchor | @Tom_Idle_Grey in the fal library. Tom's idle and run videos measure feet at row 1101, top 332, 770 px tall in their first and last frames (12-04); the anchor is measured at the picture check. |
| Hand names | "the forward arm" (nearer the viewer, no watch) and "the wristwatch arm" (the trailing one). Both arms move together in this move. |

Timeline (seconds on the Battle Lab clock at 1x; revised 12-04 19:25 with the brace picture A2):

| # | State | From | To | Sec | What plays | Game draws |
|---|---|---|---|---|---|---|
| 1 | Run in | | | 0 | none: he heaves from his home spot | |
| 2 | Brace | 0.00 | 0.50 | 0.50 | clip 1 Idle to A2 at 3.00x | the HEAVY bag drops from above the screen 0.15 to 0.50 onto the floor in front of his hands, squash, `thump` |
| 2b | Hold A2 | 0.50 | 0.60 | 0.10 | clip 1 last frame (part pad) | the bag stands in front of him, drawn in front of Tom |
| 3 | Shove | 0.60 | 1.10 | 0.50 | clip 2 A2 to B at 4.00x | release at clip 2's first moving frame (about 0.68): the bag flies to the target, arc, half a spin; hit at about 1.15 (`timing.contact`): freeze 80 ms, knock 18 px, small shake, `thud`; the bag falls to the floor in front of the monster and fades by 1.55 |
| 4 | Spoken line | 1.10 | 4.35 | 3.25 | hold on B (clip 2's matted last frame); B and B_talk swapped while the line plays 1.35 to 3.95, ends closed | the line |
| 5 | Recovery | 4.35 | 5.00 | 0.65 | clip 3 B to Idle at 2.31x | nothing |
| 6 | Run home | | | 0 | none: he is home | |
| | Total | | | 5.00 | | |

Pictures (Nano Banana 2.1 edit, 1K, PNG, then the assistant's free fit and region paste):

| Name | Edited from | Change, in words | Region pasted back from the source |
|---|---|---|---|
| studio-tom-ffs2-A2 (A was arms overhead: redone 12-04, Tom: "very weird looking") | the anchor, by repo link | Both hands in front of his belly at waist height, palms forward toward the left edge, fingers spread, elbows bent close to his sides. Face, legs and feet unchanged. | Claude: everything but the arms, hands and shirt front |
| studio-tom-ffs2-B | studio-tom-ffs2-A | Both arms stretched straight out in the direction he faces, at shoulder height, hands open, palms facing forward, fingers spread; upper body tipped forward a little from the waist. Face: eyebrows level, eyes open and looking straight ahead, lips closed in a straight line. Legs and feet unchanged. | everything below the belt |
| studio-tom-ffs2-Btalk | studio-tom-ffs2-B | Mouth open in a relaxed oval, as if mid-word. Nothing else. | everything but the mouth |
| studio-carryon-heavy | the roller on #808080, by repo link | The purple tag becomes a bright yellow luggage tag about twice the size, same spot, reading HEAVY in bold black capitals. | done by Claude, not fal (the bag never goes back to fal): every pixel outside the tag from the original, with the original's transparency |

Clips (H3 Max image to video, 768P, 1 seed, prompt expansion off, no audio, first and last frame locked):

| # | Name | First | Last | Raw s | On screen s | Speed | Motion in one line |
|---|---|---|---|---|---|---|---|
| 1 | studio-tom-ffs2-brace | the anchor | studio-tom-ffs2-A2 | 1.5 | 0.50 | 3.00 | hands come up from his sides to in front of his belly |
| 2 | studio-tom-ffs2-shove | studio-tom-ffs2-A2 | studio-tom-ffs2-B | 2.0 | 0.50 | 4.00 | both arms shove forward, upper body tips forward |
| 3 | studio-tom-ffs2-settle | studio-tom-ffs2-B | the anchor | 1.5 | 0.65 | 2.31 | arms come down to his sides, he straightens up |

No part plays backward: the shove backward would pull his empty arms back as if catching something, so recovery is its own clip (12 cents). Clips planned: 5.0 s, about $0.40.

Joins (each measured at the clip check):

| Join | Last frame of | First frame of | Expected |
|---|---|---|---|
| J1 | idle video | clip 1 (anchor) | anchor against idle video frame 72 |
| J2 | clip 1 | clip 2 (A) | both locked to picture A |
| J3 | clip 2 | hold B | the same frame (the hold is clip 2's own last frame) |
| J4 | hold B | clip 3 (picture B) | clip 3's first frame against clip 2's last |
| J5 | clip 3 (anchor) | idle video | anchor against idle video frame 0 |
| J6 | B | B_talk | differ only inside the mouth |

The throw handoff (type 2): the release frame is clip 2's first frame that differs from its start by motion (measured, not guessed). At that frame the bag sits on his palms, drawn behind Tom, upright, at the size it has in Zone One; from there the game flies it. His hands are empty in every frame of every clip, so the bag never shows twice, and no clip plays backward.

Shared: the roller picture with Zone One Blockade (this move uses its HEAVY version); the anchor, idle and run videos with every Tom move.

Cost (the assistant's quoted prices; a clip may come back up to 0.7 s longer):

| Line | Count | Price | Planned |
|---|---|---|---|
| Pictures | 3 | $0.04 | $0.12 |
| Clips | 5.0 s | $0.08 a second | $0.40 (up to $0.57) |
| Matte | 5.0 s | $0.05 a second | $0.25 (up to $0.36) |
| HEAVY tag edit (needed: the roller has a purple tag) | 1 | $0.04 | $0.04 |
| Total | | | $0.81 (up to $1.09) |
| With 30 percent redo allowance | | | $1.05 (up to $1.42) |
| Cap | | | $2.50 |

## 2. Jobs, links and charges

### Step 2: the picture message (sent to Tom 12-04, 512 words, one copy block)

```
PICTURE LIST: Tom, Overhead-Bin Bag Bash. 4 picture jobs. Pictures only: make no video, no background removal, no magenta copy, no zip.

Run the whole list without asking. Run each job exactly once. If a job fails, write FAILED and the reason, skip every job made from it, and go on with the jobs that do not depend on it. These settings replace your saved rules for this list; tell me any saved rule of yours that changed a job.

Settings for every job: Nano Banana 2.1 edit, 1K, PNG, 1 image, output 720x1280, background flat #808080 with no shadow. Save each result to the library under its file name.

JOB 1. File: studio-tom-ffs2-A.png
Source: @Tom_Idle_Grey
Prompt: Raise both arms above his head. Both hands meet side by side a hand's width above the top of his hair, palms flat and facing up, fingers together, hands empty. Both elbows bent and pointing out to the sides. The wristwatch stays on the wristwatch arm. His face, legs and feet stay exactly as they are.
Free after the edit: scale and move the figure so it has the same scale as the source and the feet sit on the same pixel row (do not stretch it to the same height). Then copy back from the source every pixel below the waistband of the jeans and every pixel of the face from the eyebrows to the chin.

JOB 2. File: studio-tom-ffs2-B.png
Source: the result of job 1
Prompt: Both arms stretched straight out in the direction he faces, at shoulder height, hands open and empty, palms facing forward, fingers spread. Upper body tipped forward a little from the waist. Eyebrows level, eyes open and looking straight ahead, lips closed in a straight line. His legs and feet stay exactly as they are.
Free after the edit: the same scale and foot row fit as job 1. Then copy back from the job 1 picture every pixel below the waistband of the jeans.

JOB 3. File: studio-tom-ffs2-Btalk.png
Source: the result of job 2
Prompt: Open his mouth in a relaxed oval, as if mid-word. Change nothing else.
Free after the edit: the same fit as job 1. Then copy back from the job 2 picture every pixel except the mouth and the skin right around it.

JOB 4. File: studio-carryon-heavy.png
Source (a public link, use it as the input picture): https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-tom-carryon-roller-grey.png
Prompt: Replace the small purple luggage tag hanging from the top of the suitcase with a bright yellow luggage tag about twice its size, hanging from the same spot, with the word HEAVY printed on it in bold black capitals. Change nothing else.
No fit and no copy back for this job. If you cannot open the link, write FAILED and say exactly why.

REPLY FORMAT: one line per job, in order: job number, file name, permanent link, model, settings, seed, prompt as sent, size made, charge. Then one line per free step you did (job, what was done). Then the total charge. Then any saved rule of yours that changed a job, or "none".
```

Reply 1 (Tom pasted it back 12-04 18:28): nothing ran, $0. The assistant stopped instead of running the list:
- No library item @Tom_Idle_Grey in this fal account; the only Tom is @tom (2 reference pictures, unknown which). So job 1 would fail and jobs 2 and 3 with it.
- Job 4's GitHub link opened (720x1280, grey, the purple tag visible): the fal chat takes a picture by a public repo link.
- The account is set to ask before paid runs, and "run the whole list without asking" did not override it.
- Nano Banana takes no pixel size: 1K at 9:16 is close to 720x1280, so every result needs a resize.
- It asked whether a resize counts as a fit, whether to paste back around the tag, whether to add the grey background to the prompts, and warned that a forward lean with the legs pasted back can leave a line at the waist, and that "the way he faces" could read as toward the camera.
- Seeds are not reported unless set. Price is by tokens, known only after the run. No saved models or output settings.

What changed because of it (Claude, free):
- The anchor: built from the new hero (art/clips/start/tom-hero.png, keyed off magenta, edges unmixed, scaled to 770 px, feet on row 1101, left edge x 226, on #808080) and pushed as `art/raw/stage/studio-tom-idle-grey.png`. Laid over the idle video's first frame it matches with no ghost (top 332 or 333, feet 1101, x 226 to 491).
- Since links work, Claude does every fit and region paste itself (section 9, last question; section 1's first Change row is reversed). The clip message will give the fitted pictures by repo link.
- The forward lean stays; Claude's paste for B keeps only the knees down, so the waist is free.
- "The way he faces" became "toward the left edge of the picture, the way his face is turned" (picture space, not a hand name).
- Seed 1 set; the message itself is the OK to run.

### Step 2, second message (sent to Tom 12-04, 422 words, one copy block)

```
Answers, and the list again in full. This message is my OK to run all 4 jobs now, without asking again.

Answers: The grey idle picture is now a public link (job 1's source below); do not use @tom. Do no resize, no fit and no copy back on any job: give me each picture exactly as the model makes it, and I do all fitting myself. Use seed 1 for every job and report it. Run each job exactly once. If a job fails, write FAILED and the reason, skip every job made from it, and go on with the rest.

Settings for every job: Nano Banana 2.1 edit, 1K, 9:16, PNG, 1 image, seed 1. Pictures only: no video, no background removal, no magenta copy, no zip. Save each result to the library under its file name.

JOB 1. File: studio-tom-ffs2-A.png
Source (public link, use it as the input picture): https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-tom-idle-grey.png
Prompt: Raise both arms above his head. Both hands meet side by side a hand's width above the top of his hair, palms flat and facing up, fingers together, hands empty. Both elbows bent and pointing out to the sides. The wristwatch stays on the wristwatch arm. His face, legs, feet and the flat grey background stay exactly as they are, with no shadow.

JOB 2. File: studio-tom-ffs2-B.png
Source: the result of job 1
Prompt: Both arms stretched straight out toward the left edge of the picture, the way his face is turned, at shoulder height, hands open and empty, palms facing forward, fingers spread. Upper body tipped forward a little from the waist. Eyebrows level, eyes open and looking straight ahead, lips closed in a straight line. His legs, feet and the flat grey background stay exactly as they are, with no shadow.

JOB 3. File: studio-tom-ffs2-Btalk.png
Source: the result of job 2
Prompt: Open his mouth in a relaxed oval, as if mid-word. Change nothing else.

JOB 4. File: studio-carryon-heavy.png
Source (public link, use it as the input picture): https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-tom-carryon-roller-grey.png
Prompt: Replace the small purple luggage tag hanging from the top of the suitcase with a bright yellow luggage tag about twice its size, hanging from the same spot, with the word HEAVY printed on it in bold black capitals. Change nothing else.

REPLY FORMAT: one line per job, in order: job number, file name, permanent link, model, settings, seed, prompt as sent, size made in pixels, charge. Then the total charge. Then any saved rule or account setting of yours that changed a job, or "none".
```

Reply 2 (Tom pasted it back 12-04 18:50, with a zip and two pictures he downloaded himself; not needed, Claude downloads the links): all 4 jobs ran once, no stop.

| Job | File (as asked) | Link | Made | Charge |
|---|---|---|---|---|
| 1 | studio-tom-ffs2-A.png | https://v3b.fal.media/files/b/0ab5259b/NxzwTQlqM6DLFaUgs2Bwl_PJJuz7n3.png | 768x1376 | not reported |
| 2 | studio-tom-ffs2-B.png | https://v3b.fal.media/files/b/0ab5259f/0Yz6OUC7fxwqalkvxx6mG_MLvD87CD.png | 768x1376 | not reported |
| 3 | studio-tom-ffs2-Btalk.png | https://v3b.fal.media/files/b/0ab525a3/ola02KHCBRYHTpDKfK6TJ_Y3cIUP3n.png | 768x1376 | not reported |
| 4 | studio-carryon-heavy.png | https://v3b.fal.media/files/b/0ab5259b/JOttwLzXFcXt8qEBZnLnM_IA6p5cvO.png | 768x1376 | not reported |

Model google/nano-banana-2.1/edit, 1K, 9:16, PNG, seed 1 sent (the model does not report the seed used). Charges: the assistant cannot report Nano Banana charges (billed by tokens; they show only in fal billing). The two GitHub pictures were copied to fal storage before use. The zip's file names came back changed (`01-tom-picture-list-job1-ffs2-a.png`, `02-tom-picture-list-job4-carryon-heavy.png`, and only 2 of 4 pictures); the reply's own names were exact. All 4 links downloaded on the first try.

Claude's checks:
- Size: 768x1376 is a plain stretch of the 720x1280 input (matched on unchanged regions: x 1.0665 to 1.0695, y 1.075 to 1.0775, offset under 3 px), so the fit is a resize back to 720x1280.
- B: feet on row 1102 (anchor 1101: inside 1 px), top 335 (anchor 333; the lean). Arms straight out toward the left edge at shoulder height, both palms forward, fingers spread, watch on the wristwatch arm; brows low and level, eyes looking ahead and to the left, lips closed, beard as the anchor. Legs laid over the anchor show no ghost; 10 to 14 percent of leg pixels differ by more than 30 levels (redrawn texture), so the anchor is pasted back from row 900 down with a 30-row blend: no seam in the 3x crop.
- B_talk: the model also moved the eyes (the assistant saw it too) and redrew every pixel a little. Only the mouth is taken (an ellipse at x 327, y 541, 44 by 26 px, blended); 4,166 pixels differ from B, all in the mouth. Mouth open in an oval, upper teeth and tongue showing.
- HEAVY bag: a big yellow tag tilted on the top corner of the shell, HEAVY in black capitals, readable. The rest of the bag was redrawn too (17,305 pixels differ), so only the tag box (rows 870 to 977, x 309 to 396) is taken from the edit; the rest and the transparency are the original's.
- A: arms raised in an arch over his head, both hands meeting above the hair, arms longer than his body allows. Tom (18:50): "The arms overhead pose is distorted, i dont think his arms can reach. do we have to do this pose? its very weird looking." Verdict: redo, by a different pose, not a reworded one (the big caricature head leaves no room for arms overhead).

Saved, fitted: `art/raw/stage/studio-tom-ffs2-B-t1.png`, `studio-tom-ffs2-Btalk-t1.png`, `studio-carryon-heavy-t1.png` (transparent).

The plan change (Claude, after Tom's note; nothing paid is lost but A): the bag drops from above onto the floor in front of him (the overhead bin), his hands rest on its back at waist height, and he shoves it at the monster with both arms (B, already made). The bag leaves at the first frame the hands move, so it leads the hands the way a pushed thing does. Clip 1 becomes "brace" (idle to A2), same length and speed.

### Step 2, redo message (sent to Tom 12-04, one copy block)

```
One picture to redo. This message is my OK to run it now, without asking again. Run it exactly once. Give it to me exactly as the model makes it: no resize, no fit, no copy back.

Settings: Nano Banana 2.1 edit, 1K, 9:16, PNG, 1 image, seed 1. Picture only: no video, no background removal, no zip. Save the result to the library under its file name.

JOB 5. File: studio-tom-ffs2-A2.png
Source (public link, use it as the input picture): https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-tom-idle-grey.png
Prompt: Both hands raised in front of his belly at the height of his waist, palms facing forward toward the left edge of the picture, fingers spread, elbows bent and close to his sides, hands empty. The wristwatch stays on the wristwatch arm. His face, legs, feet and the flat grey background stay exactly as they are, with no shadow.

REPLY FORMAT: one line: job number, file name, permanent link, model, settings, seed, prompt as sent, size made in pixels, charge. Then any saved rule or account setting of yours that changed the job, or "none".
```

Reply 3 (Tom pasted it back 12-04 19:12, with the picture attached): job 5 ran once.

| Job | File | Link | Made | Charge |
|---|---|---|---|---|
| 5 | studio-tom-ffs2-A2.png | https://v3b.fal.media/files/b/0ab52642/qe8dklb9A8fPthxuqS7nX_dBChbJn7.png | 768x1376 | not reported |

Claude's check: fitted, feet on row 1101, top 334. The forward hand is open at waist height with its palm toward the left edge; the wristwatch hand is turned in flat against his belly (the assistant saw it too). It reads as a man explaining something, not bracing to push, and both hands sit about 80 px above the bag's handle top (row 793), so no hand would touch the bag. Verdict: not used.

Decision (Claude, no third try of a brace picture, by the stop-loss spirit): the move needs no brace picture at all. Section 2 allows one clip from the idle picture to the peak picture for states 2 and 3 when there is no prop and no in-between pose worth approving. The shove clip runs from the idle picture to B: his hands come up from his sides and shove forward through the bag; the bag stands still on the floor until the frame his forward hand reaches its back edge (the release mark, measured from the clip), then flies. Nothing needs tracking. Picture A and A2 are dropped; the brace clip and its hold are gone.

Tom (19:20), before pasting the clip message: "looks like he's getting ready to push to me". Tom's eye decides: A2 is used as the brace picture, and the no-brace decision above is withdrawn. A2 fitted (feet 1101, top 334), the anchor pasted back from row 900 down and on the head (a blended ellipse), saved as `art/raw/stage/studio-tom-ffs2-A2-t1.png`. The forward hand sits about 50 to 80 px above the bag's handle top: the bag leaves at the first frame the hands move, so they never need to touch it. Three clips again: brace (idle to A2), shove (A2 to B), settle (B to idle).

### Step 3: the clip message (sent to Tom 12-04 19:2x, one copy block; his paste is also his go on A2, B, B_talk and the bag)

```
CLIP LIST: Tom, Overhead-Bin Bag Bash. 3 clip jobs. This message is my OK to run all 3 now, without asking again. Run each job exactly once. If a job fails, write FAILED and the reason and go on with the others. Do not remove backgrounds, do not run anything twice, do not make extra versions.

Settings for every job: H3 Max image to video, 768P, 9:16, 1 seed (seed 1), prompt expansion off, no audio. First frame and last frame both locked to the pictures given. Use the pictures exactly as linked: no crop, no resize, no edit. Save each result to the library under its file name.

JOB 6. File: studio-tom-ffs2-brace-t1.mp4
First frame (public link): https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-tom-idle-grey.png
Last frame (public link): https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-tom-ffs2-A2-t1.png
Length: 1.5 seconds
Prompt: Locked camera, flat grey background, silent. His feet stay planted on the same spot. 0.0 to 0.3 s: he stands still. 0.3 to 1.0 s: he lifts both hands from his sides to in front of his belly, palms open, into the pose of the final frame. 1.0 to 1.5 s: he settles into the exact final frame and holds still. Mouth closed the whole time. Hands empty.

JOB 7. File: studio-tom-ffs2-shove-t1.mp4
First frame (public link): https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-tom-ffs2-A2-t1.png
Last frame (public link): https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-tom-ffs2-B-t1.png
Length: 2.0 seconds
Prompt: Locked camera, flat grey background, silent. His feet stay planted on the same spot. 0.0 to 0.3 s: he holds still. 0.3 to 1.0 s: he pushes both arms forward in one strong shove, palms open, his upper body tipping forward, into the pose of the final frame. 1.0 to 2.0 s: he settles into the exact final frame and holds still. Mouth closed the whole time. Hands empty.

JOB 8. File: studio-tom-ffs2-settle-t1.mp4
First frame (public link): https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-tom-ffs2-B-t1.png
Last frame (public link): https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-tom-idle-grey.png
Length: 1.5 seconds
Prompt: Locked camera, flat grey background, silent. His feet stay planted on the same spot. 0.0 to 0.3 s: he holds still. 0.3 to 1.0 s: he lowers both arms to his sides and straightens his upper body. 1.0 to 1.5 s: he settles into the exact final frame and holds still. Mouth closed the whole time. Hands empty.

REPLY FORMAT: one line per job, in order: job number, file name, permanent link, model, settings, seed, prompt as sent, length made in seconds, frame size and frame rate, charge. Then the total charge. Then any saved rule or account setting of yours that changed a job, or "none".
```

Reply 4 (Tom pasted it back 12-04 19:31): all 3 clips ran once, none failed, no stop.

| Job | File | Link | Asked | Made | Charge |
|---|---|---|---|---|---|
| 6 | studio-tom-ffs2-brace-t1.mp4 | https://v3b.fal.media/files/b/0ab526e8/CRp62HzSKmDW97MQRJc4X_minimax-h3.mp4 | 1.5 s | 1.625 s, 39 frames, 768x1344, 24 fps | not reported |
| 7 | studio-tom-ffs2-shove-t1.mp4 | https://v3b.fal.media/files/b/0ab526e8/zKkdz5feKUkQRDwMAb--9_minimax-h3.mp4 | 2.0 s | 2.333 s, 56 frames, 768x1344, 24 fps | not reported |
| 8 | studio-tom-ffs2-settle-t1.mp4 | https://v3b.fal.media/files/b/0ab526e9/kXddbhA4A9i5xx6vIVjD5_minimax-h3.mp4 | 1.5 s | 1.625 s, 39 frames, 768x1344, 24 fps | not reported |

Model minimax/h3-max/image-to-video, seed 1. The assistant: no audio-off setting (every clip has a sound track; clip 7's is audible, which does not matter, the game never plays it), no aspect setting (9:16 came from the pictures), GitHub pictures copied to fal storage first. All 3 links downloaded on the first try. Saved as `art/raw/clips/studio-tom-ffs2-<part>-t1.mp4`.

Claude's checks (every frame extracted):
- Geometry: 768x1344 is the 720x1280 picture scaled by 1.0667 and cropped 10.5 rows top and bottom (a plain resize back put the feet at 1108). Fit: scale to 720x1260 and pad 10 rows. Then the feet sit on row 1101 in every frame of all 3 clips (no slide), top 328 to 351 (the dip of the shove).
- First and last frames against their pictures: 4.0 to 4.3 percent of pixels differ (compression and grain; Reserve Card Flex measured 2.6 at 720 px). Background 123 to 124, not 128 (as section 9 says of clips); corner variation under 1.3 levels, no blotches seen.
- Brace (39 frames): f1 to f8 the idle, still. f9 to f16 both hands rise from his sides to in front of his belly, forward hand open toward the left edge, wristwatch hand turned in at the belly, as A2. f17 to f39 holds A2 with drift under 0.2 levels a frame. Face as the anchor throughout, mouth closed. Clean.
- Shove (56 frames): f1 to f15 holds A2. f16 to f18 his eyes close and his head dips (a blink). f19 to f22 he gathers: both hands pulled up to his chest, torso turned a little away so the controller on his shirt is hidden, knees bent, eyes half closed looking down (the wind-up). f23 to f26 both arms drive out toward the left edge, eyes open, brows low and level, mouth closed; the arms reach about 10 px past B at f24 to f26. f27 to f56 settles into B and holds. Hands empty in every frame. Clean; flagged only for Tom's eye: the blink and the wind-up last 7 frames.
- Settle (39 frames): f1 to f8 holds B. f9 to f18 the arms drop to his sides and he straightens; a blink at f13 with the head tipped down. f19 to f39 the idle, still. Clean.
- The action sits in the middle third of every clip; the rest is still frames. So the parts are cut, not sped up: brace f7 to f25 (19 frames in 0.50 s, 1.58x), shove f11 to f35 (25 frames in 0.50 s, 2.08x), settle f6 to f25 (20 frames in 0.65 s, 1.28x). Every part plays close to its own speed; nothing near the 4x line.
- Release mark: shove frame 23, the first frame the hands move toward the target after the gather (at f15, the first moving frame, the hands go back, not forward). On the clock: 0.60 + (23 - 11) / 25 x 0.50 = 0.84 s.
- Joins (outline overlap, the reservecard rule is 0.95; pixels differing): anchor (the idle video's picture) to brace f7: 0.976, 4.6%; brace f25 to shove f11: 0.992, 1.6%; shove f35 (the hold) to settle f6: 0.990, 2.0%; settle f25 to the anchor: 0.984, 4.2%. A mask by difference from the grey misses the grey jeans; the measure fills the outline first.
- Preview: `bagbash-preview.mp4` sent to Tom (18 s: the move at 1x, then at half speed, a rough bag drawn by Claude to judge the heave, B and B_talk swapped every 0.12 s while the line plays).

### Step 4: the matte message (given to Tom with the preview; to be sent only if the preview passes)

```
MATTE LIST: Tom, Overhead-Bin Bag Bash. 3 background-removal jobs. This message is my OK to run all 3 now, without asking again. Run each job exactly once. If a job fails, write FAILED and the reason and go on with the others. Do not make any new video, picture or extra version.

Settings for every job: Bria Video Background Removal v3. Whole clip, no trim, no crop, no resize. Background: transparent. Output: WebM, VP9, with an alpha channel. No audio. Save each result to the library under its file name. If a result has no alpha channel, or comes back with a black or colored background instead of a transparent one, write FAILED for it and say what came back.

JOB 9. File: studio-tom-ffs2-brace-t1-matte.webm
Source: https://v3b.fal.media/files/b/0ab526e8/CRp62HzSKmDW97MQRJc4X_minimax-h3.mp4

JOB 10. File: studio-tom-ffs2-shove-t1-matte.webm
Source: https://v3b.fal.media/files/b/0ab526e8/zKkdz5feKUkQRDwMAb--9_minimax-h3.mp4

JOB 11. File: studio-tom-ffs2-settle-t1-matte.webm
Source: https://v3b.fal.media/files/b/0ab526e9/kXddbhA4A9i5xx6vIVjD5_minimax-h3.mp4

REPLY FORMAT: one line per job, in order: job number, file name, permanent link, model, settings, length in seconds, frame size and frame rate, whether it has an alpha channel, charge. Then the total charge. Then any saved rule or account setting of yours that changed a job, or "none".
```

Tom (20:04), instead of the matte reply: two new pictures he made himself (a new push frame and its talk frame, both 768x1376 on grey), with "Please fit these two new pictures the same way you fitted studio-tom-ffs2-A2-t1.png ... Name them studio-tom-ffs2-B-t1.png and studio-tom-ffs2-Btalk-t1.png." Done 12-04 20:1x, replacing the earlier B and B_talk at the same paths (git keeps the old ones; the shove and settle clips of reply 4 were locked to the old B):
- Both are the same fal stretch of a 720x1280 picture (matched on the legs: x 1.0695, y 1.075, offset under 1 px), so the fit is a resize back to 720x1280; the figure keeps the anchor's scale.
- B: feet on row 1101, top 334, flat 128 grey (corner variation 0.37). Arms straight out toward the left edge, both palms forward, fingers spread, watch on the wristwatch arm; brows low, eyes to the left, lips closed. The anchor pasted back from row 900 down with a 30-row blend: no seam in the 3x crop.
- B_talk: Tom's talk frame redrew 10,075 pixels besides the mouth, so only its mouth is taken (an ellipse round the changed blob, y 532 to 552, x 305 to 346, blended) and put on the new B: 2,965 pixels differ from B, all at the mouth. Mouth open, upper teeth and tongue showing.

The matte message above is withdrawn: its shove and settle clips end and start on the old B, so the new B would never be seen. Clip redo message for those two (sent to Tom 12-04 20:1x, one copy block; brace is unchanged):

```
CLIP REDO: Tom, Overhead-Bin Bag Bash. 2 clip jobs, made again because the push picture changed. This message is my OK to run both now, without asking again. Run each job exactly once. If a job fails, write FAILED and the reason and go on with the other. Do not remove backgrounds, do not run anything twice, do not make extra versions.

Settings for every job: H3 Max image to video, 768P, 9:16, 1 seed (seed 1), prompt expansion off, no audio. First frame and last frame both locked to the pictures given. Use the pictures exactly as linked, fetched fresh from the links (the push picture at the same link is new): no crop, no resize, no edit. Save each result to the library under its file name.

JOB 12. File: studio-tom-ffs2-shove-t2.mp4
First frame (public link): https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-tom-ffs2-A2-t1.png
Last frame (public link): https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-tom-ffs2-B-t1.png
Length: 2.0 seconds
Prompt: Locked camera, flat grey background, silent. His feet stay planted on the same spot. 0.0 to 0.3 s: he holds still. 0.3 to 1.0 s: he pushes both arms forward in one strong shove, palms open, his upper body tipping forward, into the pose of the final frame. 1.0 to 2.0 s: he settles into the exact final frame and holds still. Mouth closed the whole time. Hands empty.

JOB 13. File: studio-tom-ffs2-settle-t2.mp4
First frame (public link): https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-tom-ffs2-B-t1.png
Last frame (public link): https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-tom-idle-grey.png
Length: 1.5 seconds
Prompt: Locked camera, flat grey background, silent. His feet stay planted on the same spot. 0.0 to 0.3 s: he holds still. 0.3 to 1.0 s: he lowers both arms to his sides and straightens his upper body. 1.0 to 1.5 s: he settles into the exact final frame and holds still. Mouth closed the whole time. Hands empty.

REPLY FORMAT: one line per job, in order: job number, file name, permanent link, model, settings, seed, prompt as sent, length made in seconds, frame size and frame rate, charge. Then the total charge. Then any saved rule or account setting of yours that changed a job, or "none".
```

Reply 5 (Tom pasted it back 12-04 20:17, with a zip he downloaded; not needed): both clips ran once, none failed.

| Job | File | Link | Asked | Made | Charge |
|---|---|---|---|---|---|
| 12 | studio-tom-ffs2-shove-t2.mp4 | https://v3b.fal.media/files/b/0ab527fd/jMk8Q83Cs7NAdrSZpT3cy_minimax-h3.mp4 | 2.0 s | 2.333 s, 56 frames, 768x1344, 24 fps | not reported |
| 13 | studio-tom-ffs2-settle-t2.mp4 | https://v3b.fal.media/files/b/0ab527fd/ABFIblA3rcLZ9c07bziim_minimax-h3.mp4 | 1.5 s | 1.625 s, 39 frames, 768x1344, 24 fps | not reported |

The zip's names came back changed again (`01-tom-clip-redo-job12-shove.mp4`, `02-tom-clip-redo-job13-settle.mp4`); the reply's names were exact. Both links downloaded on the first try. Saved as `art/raw/clips/studio-tom-ffs2-shove-t2.mp4` and `-settle-t2.mp4`.

Claude's checks (every frame, same fit as reply 4):
- Feet on row 1101 in every frame of both; first and last frames differ from their pictures by 3.9 to 4.2 percent; background 124 to 125, corner variation under 0.6.
- Shove t2: f1 to f9 holds A2. f10 to f18 the gather: the wristwatch hand comes up to his chest, the forward hand rises open, his head tips down and his eyes half close (f15 to f18). f19 to f23 both arms drive out toward the left edge, eyes open, brows low, mouth closed. f24 on settles into the new B and holds. No blink, no twist hiding the shirt this time, hands empty. Clean.
- Settle t2: f1 to f5 holds B. f6 to f19 the arms drop and he straightens, a blink at f13. f20 on the idle. Clean.
- Cuts: shove t2 f6 to f30 (25 frames in 0.50 s, 2.08x), settle t2 f4 to f25 (22 frames in 0.65 s, 1.41x); brace t1 f7 to f25 as before. Release mark: shove t2 frame 19, at 0.60 + (19 - 6) / 25 x 0.50 = 0.86 s.
- Joins: brace f25 to shove f6 0.986 (2.4%); shove f30, the hold, to settle f4 0.990 (1.7%; settle f6 was 0.934 because the arms already move there, so the cut starts at f4); settle f25 to the anchor 0.984 (4.2%); the hold against the new B picture 0.982.
- Preview 2 sent to Tom (`bagbash-preview-2.mp4`, same layout as the first).

### Step 4: the matte message (given with preview 2; to be sent only if it passes)

```
MATTE LIST: Tom, Overhead-Bin Bag Bash. 3 background-removal jobs. This message is my OK to run all 3 now, without asking again. Run each job exactly once. If a job fails, write FAILED and the reason and go on with the others. Do not make any new video, picture or extra version.

Settings for every job: Bria Video Background Removal v3. Whole clip, no trim, no crop, no resize. Background: transparent. Output: WebM, VP9, with an alpha channel. No audio. Save each result to the library under its file name. If a result has no alpha channel, or comes back with a black or colored background instead of a transparent one, write FAILED for it and say what came back.

JOB 14. File: studio-tom-ffs2-brace-t1-matte.webm
Source: https://v3b.fal.media/files/b/0ab526e8/CRp62HzSKmDW97MQRJc4X_minimax-h3.mp4

JOB 15. File: studio-tom-ffs2-shove-t2-matte.webm
Source: https://v3b.fal.media/files/b/0ab527fd/jMk8Q83Cs7NAdrSZpT3cy_minimax-h3.mp4

JOB 16. File: studio-tom-ffs2-settle-t2-matte.webm
Source: https://v3b.fal.media/files/b/0ab527fd/ABFIblA3rcLZ9c07bziim_minimax-h3.mp4

REPLY FORMAT: one line per job, in order: job number, file name, permanent link, model, settings, length in seconds, frame size and frame rate, whether it has an alpha channel, charge. Then the total charge. Then any saved rule or account setting of yours that changed a job, or "none".
```

Tom (20:24), on preview 2: "his hands never touch the luggage. how can we fix this? i think the luggage needs to be much bigger / longer", then "actually it would be funny if it were comically big". Fixed in the plan, free (the bag is the game's stage object, so its size and place cost nothing):
- Size: 3.0 times its picture's own scale in Tom's frame: the shell top reaches his eyes and the handle stands above his head (about 925 px against Tom's 770). Tried 1.7, 1.9, 2.1, 2.6 and 3.0 on A2 and shove frames 16, 18, 19, 21.
- Place: the back of the shell at x 172 of Tom's frame, wheels on his foot row 1101, drawn behind Tom, so both palms rest on its back at A2 (his forward fingertips are at x 152, rows 674 to 757).
- Release: shove t2 frame 17 (forward fingertips back at x 145 after the gather, about to drive), at 0.60 + (17 - 6) / 25 x 0.50 = 0.82 s; the bag leads his hands from there.
- Flight: low (120 px arc) and heavy, tipping forward about 35 degrees, landing on the monster at 1.30 (the hit), then toppling and fading by 1.75. A bigger squash on the drop (0.50 to 0.62) and a bigger shake at both the drop and the hit.
- At 3x the bag picture (169 by 309 px) is enlarged; Tom is drawn at about a third of his frame on the phone, so the bag shows near its own pixel size. If it reads soft in the game, a larger bag picture is one picture edit.
- Preview 3 sent to Tom (`bagbash-preview-3.mp4`). The clips and the matte message are unchanged.

Tom (20:31), on preview 3: "i think it should slide until it hits the enemies then the tumble begins". Changed in the plan, free:
- From the release (shove t2 frame 17, 0.82 s) the bag slides upright on its wheels along the floor line, slowing a little but still fast when it arrives; its leading edge stops at the monster's near edge at 1.30 (the hit: freeze, knock, `thud`, the bigger shake).
- Then it tumbles forward over its front bottom corner onto the monster: 95 degrees in 0.40 s, speeding up as it falls, a second smaller shake when it lands flat (about 1.66), then it fades by 2.10.
- In the engine this is a `cross` along the floor lane with `stop` at the target, then a turn about the bag's front bottom corner. If the stage has no turn about a corner, the wiring session adds one (one new step, no change to the move's rules). Nothing is stuck on the monster's body: the bag moves on the ground line and falls over the monster's spot.
- Preview 4 sent to Tom (`bagbash-preview-4.mp4`, a wider stage so the slide reads). The clips and the matte message are unchanged.

Tom (20:35): "the luggage gets slightly lighter after it falls, can you lighten it before it falls. and it should always overlap Tom, right now his hands appear above it when they should be behind (z dimension I mean)". Changed, free:
- The bag picture is lightened 18 percent toward white everywhere but the yellow tag (shell average 100, 88, 82 before; 128, 118, 113 after), so it has the lighter look from the start: `art/raw/stage/studio-carryon-heavy-t2.png` (transparent; t1 kept). This is the move's stage object.
- Drawing order: the bag is drawn in front of Tom the whole time, so his palms are behind it at the brace (his forward fingertips at x 152 sit 20 px behind its back edge at x 172).
- Preview 5 sent to Tom (`bagbash-preview-5.mp4`). The clips and the matte message are unchanged.

Tom (20:42): "it shouldnt start moving until his arms are fully extended"; (20:43) "it needs to land a little lower it should be below toms position by a bit". Changed, free:
- Release moved to shove t2 frame 22, his arms at full reach (forward fingertips at x 42, the furthest of the clip; f21 is 46): 0.60 + (22 - 6) / 25 x 0.50 = 0.92 s. The bag stands still until then.
- So that his hands meet it at full reach, the back of the shell now stands at x 62 of Tom's frame (his fingertips 20 px behind it, the bag in front). At the brace his hands are about 90 px short of it; they reach it at the end of the shove.
- The bag's floor line is 30 px below Tom's feet (row 1131 of his frame, about 4 percent of his height), so it stands a little in front of him; it slides and tumbles on that line.
- The hit stays at 1.30 (the slide is 0.38 s now), the line at 1.35.
- Preview 6 sent to Tom (`bagbash-preview-6.mp4`). The clips and the matte message are unchanged.

Tom (20:50), with a paused frame of preview 6 marked with two arrows (toward him, and down): "youre not understading, i need you to make sure the luggage lands closer to him and down further." What went wrong: Claude placed the bag by its widest point (the middle of the shell), but his hands meet it near the top of the shell, where the rounded back edge sits further from him; at full reach his fingertips only grazed it, and 30 px lower did not read as lower. Changed, free:
- The bag now lands (from the drop) 55 px deeper toward him, measured at hand height: the back edge at hand height is 164 px of the picture, times 3, placed 55 px past his fingertips at full reach (fingertips at x 43 to 74 of his frame, rows 560 to 640). Drawn in front of him, so his fingers disappear behind its back edge when his arms are out (checked on the rendered frame at 0.91 s).
- Its floor line is 90 px below his feet (row 1191 of his frame, about 12 percent of his height).
- Release, hit and line times unchanged (0.92, 1.30, 1.35).
- Preview 7 sent to Tom (`bagbash-preview-7.mp4`).

Tom (20:55), on preview 7: "you moved it down enough but still not close enough to him". Changed, free: the bag's back edge at hand height now stands 130 px past his fingertips at full reach (x 175 of his frame), so both hands are behind the bag up to the wrists when his arms are out, and his forward hand already meets it at the brace. It still clears his front shoe (x 226). Floor line unchanged (90 px below his feet). Preview 8 sent (`bagbash-preview-8.mp4`).

Tom (21:17), on preview 8: "It needs to be a little bit closer so that at least most of his hand that's closest to the viewer is covered". The hand nearest the viewer at full reach is the wristwatch hand (fingers at x 150 to 235 of his frame, the watch at x 230 to 258, rows 620 to 660). Changed, free: the bag's back edge at hand height moves 50 px closer, to x 225, so that hand is covered up to the watch at full reach (checked on the frame at 0.91 s; only the heel of the hand by the watch shows). The edge now meets the tip of his front shoe, behind the bag. Preview 9 sent (`bagbash-preview-9.mp4`).

Tom (21:24), on preview 9: "There's a shadow artifact between his feet before he raises his hands up. Can you get rid of it? Also, can we shift his speech forward so that he starts speaking sooner in the animation? Preferably as soon as he pushes". Done, free:
- The shadow: a tan floor shadow between his shoes in Tom's idle video, which the preview's rough key kept. The game's baked idle (`tom_idle`, from own-tom-idle-t1.mp4) has none (checked on its first picture), so nothing changes in the game; the preview now takes his feet from the grey anchor, which matches the idle video exactly.
- The line: the shove part now ends at full reach, shove t2 frame 24 (0.60 to 0.98, 19 frames, 2.08x), and the hold starts there, so the line starts at 0.98, right as the bag sets off (release 0.92). The hold frame is shove t2 frame 24 (arms 2 px short of B), and B_talk is that frame with the talk mouth (checked: the mouth sits right). The line has 0.98 to 4.35 (3.37 s) before the settle; it is planned at 2.6 s and a longer recording fits up to 0.26 s a syllable. The hit (1.30) lands while he talks.
- Timeline now: brace 0.00 to 0.50, hold A2 to 0.60, shove 0.60 to 0.98 (release 0.92), line and hold 0.98 to 4.35 (hit 1.30, tumble to 1.70, fade to 2.10), settle 4.35 to 5.00.
- Preview 10 sent (`bagbash-preview-10.mp4`).

Tom (21:31): "All right, let's record the voice for it now so I can hear it altogether". Done (studiopilot1s, a game change):
- `data/lines.js`: tom `bag_bash: ['Oops, I think I went over the weight limit again.']`.
- `data/moves/move-overhead-bin-bag-bash.json` (new, rev 1): only a `say` step, kind `bag_bash`, at 0.98 s; every other field of the move keeps its default, so the move plays as before plus the line by speech synthesis. Checked in the bench's stub fight: `say('tom','bag_bash')` fires once, at about 1.0 s, no page error. `data/move-specs.js` rebundled.
- The board's voice job (voiceboard1) makes dialogue lines only (`wanted()` skips battle lines), so the take is made in the Voice Library: Tom card t-bagbashvoice (ask voice, link `b|tom|...`), which also blocks c-studiowire1. A kept take plays on his phone at once; the session fetches it from branch `voicetake` for the preview.
- `unused_voice.py`: checks 1, 2 and 5 at 0; checks 3 and 4 show one Rose line each, the same before this change.

Tom (22:11): "can he start talking as soon as the bag starts falling"; asked which fall, he chose the drop from above (0.15 s), knowing the mouth stays shut until the hold (the brace and shove clips were made mouth closed). Done: the say step moved to 0.15 s (move file rev 2).
Tom (22:22) exported his kept take (`local-clips-pending_11_.json`: 3 clips, Bag Bash plus newer takes of "Do you take AmEx?" and "Zone One on-ly."); merged with merge-local.js into data/voice/tom.js (3 added), Voice Library index rebuilt. His script: "Oops! [sarcastic, fast] I think I went over the weight limit again." The take is 3.00 s with speech to 2.72 s, so the line runs 0.15 to 2.87 s; the mouth moves on the hold from 0.98 to 2.87, then the hold stays closed to 4.35. Wiring note for c-studiowire1: the line starts during the brace, before the lipsync part; the lipsync windows start at the hold. Preview 12 sent with his voice (`bagbash-preview-12.mp4`, the 1x half only).

Tom (22:35), on preview 12: "his mouth needs to start moving as soon as he says oops". Done in the preview, free; it needs one new thing in the game (below):
- His voice in the take (envelope at 10 ms, open above 4 percent of the peak): "Oops" at 0.04 to 0.21 s of the take, then speech on and off to 2.65 s. With the line at 0.15 s the mouth is open from 0.19 s.
- While the brace and shove clips play (0.15 to 0.98), the open mouth of B_talk is pasted onto each video frame where the voice is loud, moved to where his mouth is in that frame: found by matching the closed mouth and chin box (x 285 to 370, rows 515 to 570) of the anchor and of B in a 40 px search. Brace frames move 0 to 1 px; shove frames 6 to 14 move up to 10 px; shove 15 to 18 (head dipped, match error over 19) keep the mouth closed, 4 frames, about 0.08 s; shove 19 to 24 move 27 px down and left, back to 3 px. Checked on the rendered frames: the open mouth sits on his face in brace and shove frames. The table is `claude/studio/batch-00-mouthtrack.json`, the script `claude/studio/batch-00-mouthtrack.py`.
- On the hold (0.98 to 2.87) the mouth now follows the same voice envelope instead of a fixed 0.12 s flip.
- Preview 13 sent (`bagbash-preview-13.mp4`, voice on the 1x half).
- For the game (c-studiowire1): the engine's `lipsync` swaps two stills on a hold only. This move needs the mouth on moving clips too: bake a second, mouth-open copy of brace f7 to f25 and shove f6 to f24 (the matte frames, the mouth pasted by the table) and have the part swap between the two copies frame for frame by the line's envelope (data/lipsync.js). One new field on a part, no change to the move's rules.

Reply 6 (Tom pasted it back 12-04 23:14, with the three .webm files attached; not needed): all 3 mattes ran once, none failed.

| Job | File | Link (permanent) | Made | Charge |
|---|---|---|---|---|
| 14 | studio-tom-ffs2-brace-t1-matte.webm | https://v3b.fal.media/files/b/0ab52b9d/FV6muJIhHxzFvX-soMUFa_studio-tom-ffs2-brace-t1-matte.webm | 1.624 s, 768x1344, 24 fps, alpha | not reported |
| 15 | studio-tom-ffs2-shove-t2-matte.webm | https://v3b.fal.media/files/b/0ab52b9e/u8j2wnDqgiA2p4DA2JOKr_studio-tom-ffs2-shove-t2-matte.webm | 2.333 s, 768x1344, 24 fps, alpha | not reported |
| 16 | studio-tom-ffs2-settle-t2-matte.webm | https://v3b.fal.media/files/b/0ab52b9d/PpDn4yDQOSbr5zBpMuPfi_studio-tom-ffs2-settle-t2-matte.webm | 1.624 s, 768x1344, 24 fps, alpha | not reported |

Claude's checks and the frames for the game:
- Decoded with `ffmpeg -c:v libvpx-vp9` (ALPHA_MODE 1): 39, 56 and 39 RGBA frames; fitted as the clips (scale to 720x1260, pad 10 rows): feet on row 1101, top 335.
- Alpha: 85 percent fully clear, 11 percent fully solid, 3.3 percent soft, all of it on the outline (hair, fingers). The grey jeans: no soft or see-through pixels inside them. Enclosed see-through areas up to 1,161 px are the real gap between the wristwatch arm and the body (brace and settle), kept. Looked at on a dark and a light background at 1x and 3x: clean.
- Repair: only holes under 40 px, ringed by solid body, where the clip shows the body: 2 holes, 6 px (brace frame 1) and 30 px (settle frame 21), both at x 456, row 821 (his wrist by the hip), filled from the clip. 36 and 175 px of small enclosed gaps where the clip shows background were kept. The untouched mattes are kept as `art/raw/clips/studio-tom-ffs2-<part>-matte.webm`.
- Game sources (lossless #FF00FF, hard edges, for `bake_clip.py --key exact`; no figure pixel is exactly the key colour): `art/raw/clips/studio-tom-ffs2-brace-t1.mov` (39 frames), `studio-tom-ffs2-shove-t2.mov` (56), `studio-tom-ffs2-settle-t2.mov` (39); mouth-open copies for the parts that play while he talks, `studio-tom-ffs2-brace-t1-talk-f7-f25.mov` (19 frames, all with the mouth) and `studio-tom-ffs2-shove-t2-talk-f6-f24.mov` (19 frames; 15 with the mouth, frames 15 to 18 unchanged); the hold pictures `studio-tom-ffs2-hold-t1-closed.png` (shove t2 frame 24) and `-open.png` (the same frame with the talk mouth, moved by the table).
- Exact key check (the game's own `key_exact` on every frame, the pinhole test's method): no pinholes in the jeans; the only enclosed holes left are the kept real gaps; the hold pictures have none. Note: `tools/movebench/pinhole_test.py` names Reserve Card Flex's files only, so it was run in its method on these files (`claude/studio/` does not hold the script; the check is in this record).
- Joins on the final cuts: brace f25 to shove f6 0.986 (2.4%), the hold (shove f24) to settle f4 0.959 (3.9%), settle f25 to the idle 0.984, the idle to brace f7 0.976.

## 2b. The move as approved (12-04 22:45, Tom: "ok looks good lets finish this move")

| Part | Seconds | Source | Frames | Speed | Notes |
|---|---|---|---|---|---|
| brace | 0.00 to 0.50 | studio-tom-ffs2-brace-t1.mov | 7 to 25 (19) | 1.58x | no run in; the bag drops 0.15 to 0.50 |
| hold A2 | 0.50 to 0.60 | brace frame 25 | pad | | |
| shove | 0.60 to 0.98 | studio-tom-ffs2-shove-t2.mov | 6 to 24 (19) | 2.08x | release mark frame 22 (0.92 s, full reach) |
| line hold | 0.98 to 4.35 | studio-tom-ffs2-hold-t1-closed.png / -open.png | lipsync | | line from 0.15; mouth by the take's envelope |
| settle | 4.35 to 5.00 | studio-tom-ffs2-settle-t2.mov | 4 to 25 (22) | 1.41x | no run home |
| total | 5.00 | | | | |

The line: tom.bag_bash, "Oops, I think I went over the weight limit again.", Tom's take (script "Oops! [sarcastic, fast] I think I went over the weight limit again.", 3.00 s, speech to 2.72 s) merged in data/voice/tom.js; said at 0.15 s (data/moves/move-overhead-bin-bag-bash.json rev 2). While the brace and shove play (0.15 to 0.98) the mouth comes from the talk copies, frame for frame, wherever the voice is loud (envelope at 10 ms, open above 4 percent of the peak, flipping every 0.09 s); then on the hold the two hold pictures swap the same way, ending closed.

The bag: `art/raw/stage/studio-carryon-heavy-t2.png` (transparent, the roller in a 720x1280 frame at x 275 to 443, rows 793 to 1101, lightened 18 percent except the tag). Drawn at 3.0 times that size relative to Tom's frame, always in front of Tom. Its floor line is row 1191 of Tom's frame (90 px below his feet). Its back edge at hand height (column 164 of the bag's crop, times 3) is at x 225 of Tom's frame, so at full reach his near (wristwatch) hand is covered up to the watch. It drops from above the screen 0.15 to 0.50 (falling faster as it goes), squashes 0.50 to 0.62 with a `thump` and a 6 px shake; stands still until 0.92; slides upright on its wheels to the monster's near edge, slowing a little, arriving at 1.30 (the hit: freeze 80 ms, knock 18 px, `thud`, 10 px shake); tumbles forward 95 degrees about its front bottom corner over 0.40 s, speeding up, with a 7 px shake as it lands (about 1.66); fades out 1.70 to 2.10. Zone One's `roll` step (keys of x, y, rot, alpha) may carry the drop, the slide and the tumble; a turn about a corner rather than the centre may need one new field.

## 3. Protocol numbers

| Measure | Value |
|---|---|
| Messages Tom pasted into the fal chat | 7 (pictures twice, the redo of A, clips, the clip redo, the matte twice: the first matte message was withdrawn unsent) |
| Replies Tom copied back | 6, plus 4 sets of files he downloaded and attached (not needed: Claude downloads every link) |
| Pastes per move | about 13 to fal and back, against about 25 round trips on Reserve Card Flex |
| Jobs run from one message without stopping | 4 pictures, 3 clips, 3 mattes, once each message said it was the OK |
| File names | exact in every reply; changed in every zip |
| Links that failed to download | 0 of 13 |
| Clips of 1.5 to 2 s | held up (1.625 and 2.333 s made) |
| Bria decodes here | yes, with clean edges and 36 px repaired in all |
| Picture by repo link | yes (4 links, every one taken) |
| Jobs paid | 5 pictures, 5 clips (1 shove and 1 settle made again after Tom's new push picture), 3 mattes |
| Charges | not reported by the assistant for any job (Nano Banana bills by tokens); planned at about $0.81 for one clean pass, about $1.20 with the redo. Read the real total in fal billing. |
| Time | 17:40 to 23:14, about 5.5 hours of conversation, most of it free retiming and placing of the game-drawn bag (13 previews) |
| Stops by the stop-loss | none (the overhead pose and the brace picture missed different ways; the brace picture was kept by Tom's eye) |

## 4. What was learned

| Lesson | Rule it leaves |
|---|---|
| The fal account had no @Tom_Idle_Grey | The anchor is a repo picture given by link, made by Claude from the hero at the idle video's scale |
| "Run without asking" did not override the account's ask-first setting | Every message says it is the OK to run now |
| fal stretches pictures to 768x1376 and makes clips at 768x1344 (scale and crop) | Claude fits both back; never resize a clip non-uniformly |
| Arms overhead on a big-headed caricature looked distorted | Poses that need long reach (overhead) are avoided; check proportions in the plan |
| Claude read the brace picture as "explaining"; Tom saw "getting ready to push" | Tom's eye decides a pose; measurements only flag |
| Tom made his own push picture mid-batch | The next clip that ends or starts on a changed picture is remade; the earlier matte message is withdrawn |
| Most of the conversation was placing the game-drawn bag | Show a rough game-drawn object in the first preview, sized and placed by the edge where the hands meet it, drawn in front of the body, standing a little in front of the feet |
| Tom wanted the line from the first beat and the mouth with it | Plan the line from the first beat when he asks; mouth-open copies of moving frames, placed by a tracked table, cover the clips made with the mouth closed |
| Charges never came back | Read the batch's spend in fal billing; keep the cap as a plan, not a live meter |
