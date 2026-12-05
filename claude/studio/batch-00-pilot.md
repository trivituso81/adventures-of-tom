# Batch 00: the pilot, Tom's Overhead-Bin Bag Bash (card c-studiopilot1)

Process: claude/animation-studio.md. This record is written as the batch runs: every fal reply's links and charges go in the moment the reply arrives (section 5, step 5).

Status: plan sent to Tom 2026-12-04, waiting for his go.

## 1. The plan (as sent; marked approved when Tom says go)

| Item | Plan |
|---|---|
| Move | Overhead-Bin Bag Bash (`overhead_bin_bag_bash`), Tom, Frequent Flier Skill 2, 2 Pep, standard Clobber, then Bag Bashed (Attack -20%, 2 turns). Overpep (bowl across a row) is Stage B, not built. |
| Slot and length | Skill 2: 5.00 s (section 4) |
| Type | 2, a heaved thing. The bag is never in a body video: it drops from above onto his raised hands (the overhead bin), and the game throws it. |
| Spoken line | The move has none (`line:null` in data/b3-kit-tom.js, nothing in data/lines.js). Proposed: "Items may have shifted." (6 syllables, 1.8 s at 0.3 s a syllable). Tom words it. |
| Bag | 05-carryon-roller of the Zone One bundle (to be stage object `tom/carryon` when zoneone1 ships; the repo's current `tom/carryon` is the older silver ZONE 1 picture, not this one). Not in the repo yet. A yellow HEAVY tag is added by one picture edit only if the roller has none. |
| Anchor | @Tom_Idle_Grey in the fal library. Tom's idle and run videos measure feet at row 1101, top 332, 770 px tall in their first and last frames (12-04); the anchor is measured at the picture check. |
| Hand names | "the forward arm" (nearer the viewer, no watch) and "the wristwatch arm" (the trailing one). Both arms move together in this move. |

Timeline (seconds on the Battle Lab clock at 1x):

| # | State | From | To | Sec | What plays | Game draws |
|---|---|---|---|---|---|---|
| 1 | Run in | 0.00 | 0.55 | 0.55 | run video, approach `run` | dust puff at 0.50 on `stand_feet` |
| 2 | Hoist (stance entry) | 0.55 | 1.15 | 0.60 | clip 1 Idle to A at 2.50x | bag drops from above the screen 0.85 to 1.15 onto his hands, squash, `thump` |
| 2b | Hold A | 1.15 | 1.25 | 0.10 | clip 1 last frame (part pad) | bag held on his hands |
| 3 | Heave (action) | 1.25 | 1.75 | 0.50 | clip 2 A to B at 4.00x | release at clip 2's first moving frame (about 1.30): bag flies to the target 1.30 to 1.70, arc, half a spin; hit at 1.70 (`timing.contact`): freeze 80 ms, knock 18 px, small shake, `thud`; bag falls to the floor in front of the monster and fades by 2.10 |
| 4 | Spoken line | 1.75 | 3.85 | 2.10 | hold on B (clip 2's matted last frame); B and B_talk swapped while the line plays 1.95 to 3.75, ends closed | the line (speech synthesis until Tom records it) |
| 5 | Recovery | 3.85 | 4.50 | 0.65 | clip 3 B to Idle at 2.31x | nothing |
| 6 | Run home | 4.50 | 5.00 | 0.50 | run video back, idle | dust puff at 4.92 on `self_feet` |
| | Total | | | 5.00 | | |

Action plus line: 3.30 of 5.00 s.

Pictures (Nano Banana 2.1 edit, 1K, PNG, then the assistant's free fit and region paste):

| Name | Edited from | Change, in words | Region pasted back from the source |
|---|---|---|---|
| studio-tom-ffs2-A | @Tom_Idle_Grey | Both arms raised, both hands together a hand's width above the top of his hair, palms flat and facing up, elbows bent and pointing out to the sides. Face, legs and feet unchanged. | everything below the belt, and the face from the eyebrows to the chin |
| studio-tom-ffs2-B | studio-tom-ffs2-A | Both arms stretched straight out in the direction he faces, at shoulder height, hands open, palms facing forward, fingers spread; upper body tipped forward a little from the waist. Face: eyebrows level, eyes open and looking straight ahead, lips closed in a straight line. Legs and feet unchanged. | everything below the belt |
| studio-tom-ffs2-Btalk | studio-tom-ffs2-B | Mouth open in a relaxed oval, as if mid-word. Nothing else. | everything but the mouth |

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
| J1 | run video | clip 1 (anchor) | anchor against run video frame 0 and 38 |
| J2 | clip 1 | clip 2 (A) | both locked to picture A |
| J3 | clip 2 | hold B | the same frame (the hold is clip 2's own last frame) |
| J4 | hold B | clip 3 (picture B) | clip 3's first frame against clip 2's last |
| J5 | clip 3 (anchor) | run video home | anchor against run video frame 0 |
| J6 | B | B_talk | differ only inside the mouth |

The throw handoff (type 2): the release frame is clip 2's first frame that differs from its start by motion (measured, not guessed). At that frame the bag sits on his palms, drawn behind Tom, upright, at the size it has in Zone One; from there the game flies it. His hands are empty in every frame of every clip, so the bag never shows twice, and no clip plays backward.

Shared: the bag picture with Zone One Blockade; the anchor, idle and run videos with every Tom move.

Cost (the assistant's quoted prices; a clip may come back up to 0.7 s longer):

| Line | Count | Price | Planned |
|---|---|---|---|
| Pictures | 3 | $0.04 | $0.12 |
| Clips | 5.0 s | $0.08 a second | $0.40 (up to $0.57) |
| Matte | 5.0 s | $0.05 a second | $0.25 (up to $0.36) |
| HEAVY tag edit, only if needed | 1 | $0.04 | $0.04 |
| Total | | | $0.81 (up to $1.09) |
| With 30 percent redo allowance | | | $1.05 (up to $1.42) |
| Cap | | | $2.50 |

## 2. Jobs, links and charges

(filled in as each fal reply arrives)

## 3. Protocol numbers

| Measure | Value |
|---|---|
| Tom's pastes and copies | 1 (this card's prompt into the conversation) |

## 4. What was learned

(at the hand-off)
