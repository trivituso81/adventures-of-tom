# Batch 00: the pilot, Tom's Overhead-Bin Bag Bash (card c-studiopilot1)

Process: claude/animation-studio.md. This record is written as the batch runs: every fal reply's links and charges go in the moment the reply arrives (section 5, step 5).

Status: plan approved by Tom 2026-12-04 18:13 ("go"), with his line. Picture message sent.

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

Timeline (seconds on the Battle Lab clock at 1x):

| # | State | From | To | Sec | What plays | Game draws |
|---|---|---|---|---|---|---|
| 1 | Run in | | | 0 | none: he heaves from his home spot | |
| 2 | Hoist (stance entry) | 0.00 | 0.60 | 0.60 | clip 1 Idle to A at 2.50x | the HEAVY bag drops from above the screen 0.30 to 0.60 onto his hands, squash, `thump` |
| 2b | Hold A | 0.60 | 0.70 | 0.10 | clip 1 last frame (part pad) | bag held on his hands, drawn behind Tom |
| 3 | Heave (action) | 0.70 | 1.20 | 0.50 | clip 2 A to B at 4.00x | release at clip 2's first moving frame (about 0.75): bag flies across to the target 0.75 to 1.30, arc, half a spin; hit at 1.30 (`timing.contact`): freeze 80 ms, knock 18 px, small shake, `thud`; bag falls to the floor in front of the monster and fades by 1.70 |
| 4 | Spoken line | 1.20 | 4.35 | 3.15 | hold on B (clip 2's matted last frame); B and B_talk swapped while the line plays 1.45 to 4.05, ends closed | the line |
| 5 | Recovery | 4.35 | 5.00 | 0.65 | clip 3 B to Idle at 2.31x | nothing |
| 6 | Run home | | | 0 | none: he is home | |
| | Total | | | 5.00 | | |

Action plus line: 4.35 of 5.00 s.

Pictures (Nano Banana 2.1 edit, 1K, PNG, then the assistant's free fit and region paste):

| Name | Edited from | Change, in words | Region pasted back from the source |
|---|---|---|---|
| studio-tom-ffs2-A | @Tom_Idle_Grey | Both arms raised, both hands together a hand's width above the top of his hair, palms flat and facing up, elbows bent and pointing out to the sides. Face, legs and feet unchanged. | everything below the belt, and the face from the eyebrows to the chin |
| studio-tom-ffs2-B | studio-tom-ffs2-A | Both arms stretched straight out in the direction he faces, at shoulder height, hands open, palms facing forward, fingers spread; upper body tipped forward a little from the waist. Face: eyebrows level, eyes open and looking straight ahead, lips closed in a straight line. Legs and feet unchanged. | everything below the belt |
| studio-tom-ffs2-Btalk | studio-tom-ffs2-B | Mouth open in a relaxed oval, as if mid-word. Nothing else. | everything but the mouth |
| studio-carryon-heavy | the roller on #808080, by repo link | The purple tag becomes a bright yellow luggage tag about twice the size, same spot, reading HEAVY in bold black capitals. | done by Claude, not fal (the bag never goes back to fal): every pixel outside the tag from the original, with the original's transparency |

Clips (H3 Max image to video, 768P, 1 seed, prompt expansion off, no audio, first and last frame locked):

| # | Name | First | Last | Raw s | On screen s | Speed | Motion in one line |
|---|---|---|---|---|---|---|---|
| 1 | studio-tom-ffs2-hoist | @Tom_Idle_Grey | studio-tom-ffs2-A | 1.5 | 0.60 | 2.50 | both arms rise from his sides to the hands together above his head |
| 2 | studio-tom-ffs2-heave | studio-tom-ffs2-A | studio-tom-ffs2-B | 2.0 | 0.50 | 4.00 | both arms swing forward and down in one push to straight out at shoulder height, upper body tips forward |
| 3 | studio-tom-ffs2-settle | studio-tom-ffs2-B | @Tom_Idle_Grey | 1.5 | 0.65 | 2.31 | arms come down to his sides, he straightens up |

No part plays backward: the heave backward would lift his empty arms overhead again, so recovery is its own clip (12 cents).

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

Reply 2: (waiting)


## 3. Protocol numbers

| Measure | Value |
|---|---|
| Tom's pastes and copies | 1 (this card's prompt into the conversation) |

## 4. What was learned

(at the hand-off)
