# ssr keyframes prep (Rose, Prankster Skill 1, Supersonic Raspberry, 5.0 s, remade 12-11)

Card c-rosekf23, thread anim-rose-1. Move id `supersonic_raspberry`, code `ssr`. Source: Tom's `eefc910f-ssr.zip`, 12-11 17:37 (three Gemini JPEGs, 1440x2560). Script: `python3 -I tools/polish/ssr_prep.py art/raw/stage/studio-rose-silly-idle-grey.png <zip folder> art/raw/keyframes/rose-prankster` (made from bas_prep.py). Anchor `art/raw/stage/studio-rose-silly-idle-grey.png` was read, never changed (Tom names it `.jpeg`; the repo has the PNG).

## Mapping (by eye; the file names in the brief, such as id-23bb-6-image.jpg, are not the names in the zip)

| Keyframe | Gemini file | What it shows |
|---|---|---|
| ssr-A | `Gemini_Generated_Image_ln1m63ln1m63ln1m.jpeg` | both hands beside her head, thumbs at her ears, fingers spread, slight forward lean, lips closed in a small smile |
| ssr-Aopen | `Gemini_Generated_Image_ln1m63ln1m63ln1m(1).jpeg` | same pose, open-mouth grin |
| ssr-B | `Gemini_Generated_Image_ln1m63ln1m63ln1m(2).jpeg` | same stance and hands, tongue tip out, eyes wide |

All three resized 1440x2560 to 720x1280 (exact 2x, box filter), border grey within 14 levels snapped to exact #808080 (four corners checked).

## Alignment

Correction to the brief: the figure height is **745 px** (the anchor's), not about 758. All three raw frames are 745 px tall already, so no scaling was needed.

| Frame | Before (top / feet / h / foot x) | Shift | After (top / feet / h / foot x) |
|---|---|---|---|
| anchor (read only) | 353 / 1097 / 745 / 355.0 | | |
| ssr-A | 357 / 1101 / 745 / 354.5 | dx 0, dy -4 | 353 / 1097 / 745 / 354.5 |
| ssr-B | 357 / 1101 / 745 / 354.0 | dy -4 | 353 / 1097 / 745 / 354.0 |
| ssr-Aopen | registered to ssr-A on the hair rows (dx 0, dy -4, mean abs diff 1.92) | | feet 1097 |

Shifts are rigid (no resampling), under the 6 px limit. Horizontal centre is 354.5 and 354.0 against the anchor's 355.0 (0.5 to 1.0 px); no dx shift was needed. Side by side with the anchor, a feet line and a centre line: `claude/studio/ssr-keyframes-sheet.jpg`.

## ssr-Aopen: mouth and jaw only

The open picture is a slight re-render, not a pure mouth edit: eyes, hand and hair strands differ from ssr-A (8,386 px over 18 levels outside the paste area, in x 185 to 504). None of that is taken. Only the lower face is pasted onto ssr-A: mask is the convex hull of the changed region inside x 258 to 350, y 562 to 632, dilated 9 px, 4 px inner feather, 3,639 px, bbox x 264-337, y 564-625. Outside the mask ssr-Aopen is **pixel-identical** to ssr-A (917,961 pixels asserted). Residual against the open picture inside the mask: 6 pixels over 25 levels. Zoom (closed, open, mask): `claude/studio/ssr-mouth-zoom.jpg`.

## piccheck (`--anchor art/raw/stage/studio-rose-silly-idle-grey.png --feet 1097`)

| Frame | ghost | bg | feet | feet row | verdict |
|---|---|---|---|---|---|
| ssr-A | PASS | PASS | PASS | 1097 | PASS |
| ssr-Aopen | PASS | PASS | PASS | 1097 | PASS |
| ssr-B | PASS | PASS | PASS | 1097 | PASS |

## Tom's eye E12 ring check of the old build (prankster2a)

**Rings exist.** The old Supersonic Raspberry (spec `data/moves/move-supersonic-raspberry.json`, live and assembly) flies the stage object `rose/ripple` (`art/raw/stage/rose-ripple.png`, prompt `tools/art-library/prompts/stage-rose-ripple-v1.txt`: "three round sound-wave rings, one inside the other") from Rose to the monster at the blow, twice in the move's life (step id `rings`, `hit: true`). The move file's own log calls it "three rings drawn by the game (stand-in picture until the real rings arrive)". That is concentric sound rings, which E12 forbids.

Substitution for the wiring session (nothing in the live spec is changed now: the new 5.0 s timeline replaces the assembly, and this build adds no video to the game):

| Old | New (no new prop, no new sound) |
|---|---|
| `rings` fly of `rose/ripple`, `hit: true`, twice | Removed, with the `rose/ripple` object. The two blasts (1.9 s and 3.2 s) are the hits. |
| `words` PBBBBBT, a plain shake | `words` PBBBBBT in storybook lettering (`style: story`) at each blast, `shake` with a decaying `curve`, a `punch` camera zoom on the monster, `foe` `knock` pushing it back from Rose, one `impact` frame on the first blast only. Directional, drawn by the engine's existing kit, no rings. |
| sounds | The existing `raspberry` effect (voice cue `rose|Pbbbbbt!`) and `whoosh`, as now. Her spoken tease "Nyah nyah!" is a new line, held and unbaked until Tom records it. |

If Tom wants a painted directional shockwave picture, that is one new prop and needs his word; none is planned.

## Bridges and cost

`claude/studio/ssr-bridges.json`. Two paid requests, minimax/h3-max/image-to-video, 768P, 0.92 s, seed 1, prompt expansion disabled, first and last frame locked, run once each on Tom's GO (his ssr message, 12-11 17:37). Prompts script-checked: zero left/right words, zero emotion words. The other two bridge slots of the timeline are the same clips played backward and, for 2.9 to 3.2 s, forward again, all free.

| Bridge | Window | First to last | Out | Cost |
|---|---|---|---|---|
| ssr1 | 0.0 to 0.5 s (reversed 4.4 to 5.0 s) | standing to ssr-A | `art/raw/clips/ssr-bridge1-stand-A-t1.mp4` | $0.0736 |
| ssr2 | 1.6 to 1.9 s (reversed 2.6 to 2.9 and 4.0 to 4.3; forward again 2.9 to 3.2) | ssr-A to ssr-B | `art/raw/clips/ssr-bridge2-A-B-t1.mp4` | $0.0736 |

Spent: **$0.1472** on fal (ledger `claude/studio/fal-spend.json`, move total $0.14, under the $2 alert). Bria mattes (about $0.26 for two) are NOT run: they wait on Tom's look at the raw clips.

## What the raw clips show (frames: `claude/studio/ssr-bridge1-t1-strip.jpg`, `ssr-bridge2-t1-strip.jpg`)

Both: 22 frames, 24 fps, 0.917 s, 768x1344, no overrun, nothing trimmed. Both start on their locked first picture and land on the locked last one, no extra props, no starburst, the SILLY tee and the shoes stay as drawn.

| Bridge | Good | Watch |
|---|---|---|
| ssr1 | Hands rise from the waist to the ears and the fingers spread by about frame 6; the held pose from frame 8 matches ssr-A | Her eyes close for roughly frames 2 to 4 (about 0.15 s), though the prompt said no blinking; her upper body turns away and back on the way up. At the 0.5 s window this is a quick blink |
| ssr2 | Tongue tip appears and the last frame matches ssr-B (eyes wide, tongue out) | Eyes close for roughly frames 2 to 4 again, and the forward lean is small because ssr-A and ssr-B are almost the same body; the change is mostly the face. The last frame shows no clearly puffed cheeks |

Same eye-closing miss as bas B3 and B4, which Tom accepted. No retry was made.
