# Masterpiece Portrait Makeover: bridge plan and quote (mpmkf1, 2026-12-11)

Card c-mpmkf1. Grace, Craft Artist, Capstone (`masterpiece_portrait_makeover`, code mpm), 10.0 s after the 1.5 s Capstone banner. Data: `claude/studio/mpm-bridges.json` (prompts and exact inputs). Keyframes: `claude/studio/mpm-keyframes-prep.md`. **Ran once each on 12-11 after Tom's Go (09:47, c-mpmkf2). Raw only: no matte, no bake, no wiring. Waits on Tom's QA (t-mpmbridge-qa).**

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge, physical joint and prop motion words only (no left or right word, no emotion words), hands named by position (near bangle hand, far hand), the brush named once per prompt.

## Timeline (10.0 s)

| Seconds | Part | Source | Cost |
| --- | --- | --- | --- |
| 0.0 to 0.6 | Bridge 1: gca-idle to mpm-A, far hand brings the fat paintbrush from behind her back to chest height, near bangle hand onto hip | mpm1, 0.92 s clip at about 1.53x | $0.0736 |
| 0.3 to 9.0 | Game stands mpm-prop-easel on open grass (never over a family member), fades out by 9.0 s | stage object, free | free |
| 0.6 to 2.9 | Hold mpm-A; line "Hold that pose. Perfect. Don't move." from 0.8 to 2.8 s, mpm-A / mpm-Aopen swapped by the engine | stills, free (line is a voice take, priced separately) | free |
| 2.9 to 5.0 | Bridge 2: mpm-A to mpm-B, far arm extends and dabs forward, body leans; played forward and back for 4 dabs (7 passes of 0.3 s, ends on mpm-B), game draws the strokes | mpm2, 0.92 s clip at about 3.07x | $0.0736 |
| 5.0 to 5.5 | Bridge 3: mpm-B to mpm-C, both arms swing wide to shoulder height, palms up, brush gripped, head turns to the viewer, mouth opens wide | mpm3, 0.92 s clip at about 1.84x | $0.0736 |
| 5.4 | Game swaps the easel canvas to mpm-prop-portrait | free | free |
| 5.5 to 8.6 | Hold mpm-C, "Ta-da!" at 5.5 s; game blasts mpm-prop-glitterblast on the monster at 5.8 s (heavy hit, punch and slow) | stills and stage, free | free |
| 8.6 to 10.0 | Bridge 4: mpm-C to gca-idle, far arm lowers the brush behind her back, arms return relaxed to her sides | mpm4, 1.4 s clip at 1.0x | $0.112 |

## Quote

| Item | Price |
| --- | --- |
| 3 bridges at the model's 0.92 s minimum ($0.0736 each, $0.2208) plus bridge 4 at 1.4 s ($0.112); $0.08 a video second (fal estimate_cost on 12-11, confidence exact, list price before discounts) | **$0.3328** |
| Worst case if billed on delivered length (up to +0.7 s each) | $0.5568 |
| Cheaper option: bridge 4 at 0.92 s too, slowed to about 0.66x (not recommended: the settle would run at about 16 pictures a second) | $0.2944 |
| Spent on this move so far (ledger) | $0.00 |
| Bria matting | $0.00 now; priced only after the raw bridges pass your visual QA |

Each paid bridge becomes a row in `claude/studio/fal-spend.json` right after it is sent (`python3 tools/polish/spend.py add masterpiece_portrait_makeover ...`); an ALERT prints above $2.

## Decisions (mine)

* Bridges 1 to 3 ask the 0.92 s minimum and are sped to their windows (1.53x, 3.07x, 1.84x, all under 4x). Bridge 4 asks 1.4 s so the settle plays at 1.0x, the same choice the bgt plan made.
* The four dabs are 7 passes of the one bridge 2 clip (forward, back, forward, back, forward, back, forward) so the run ends on mpm-B where bridge 3 starts. The engine already plays a clip backward (`reverse: true`, docs/MOVE_FILES.md).
* Prompts describe the face only by its mouth and head turn (physical), so the brow and smile come from the two pictures.

## Risks to know before Go

| Risk | Evidence | What I would do |
| --- | --- | --- |
| Bridge 1: the anchor's hands are empty and the brush must appear from behind her back | earlier bridges (nsp 1, smb 1) had props fall in from above | Run once. If the brush falls in, pops in, or a second brush appears, stop and report, no second seed on my own. |
| Bridge 2 played at about 3.07x and in reverse | planned in the work order | If the backward passes read wrong, play it forward only, 4 passes of 0.525 s (about 1.75x). Free. |
| mpm-C has an open mouth and is held 3.1 s | no closed-mouth C picture | Leave it; flagged. A closed-mouth mpm-C is one more Gemini picture. |
| The glitter hit at 5.8 s is near "Ta-da!" at 5.5 s | timeline from the work order | Polish rule: no beat or slow while a line is spoken. Check the length of the Ta-da take when wired. |
| Keep every matte and bridge at the full 720x1280 frame | Tom 12-10 23:14; mpm-A's brush tip is about 100 px from the left edge | Never crop to the figure. |

## Battle 3 wiring (after raw bridge QA and Bria matting)

1.5 s Capstone banner, stage dim, mpm-prop-easel on open grass from 0.3 s, mpm-A / mpm-Aopen mouth swap for the line (0.8 to 2.8 s), four brush strokes (2.9 to 5.0 s), reveal (5.0 to 5.5 s), canvas swapped to mpm-prop-portrait at 5.4 s, "Ta-da!" at 5.5 s, mpm-prop-glitterblast heavy hit with punch and slow at 5.8 s, easel faded out by 9.0 s. Pattern: `tools/polish/gbf_wire.py` and `claude/studio/gbf-bridges-plan.md`.

## Run 1 result (mpmkf2, 12-11)

Four H3 Max passes, seed 1, no retry. Files: `art/raw/clips/mpm-bridge1-stand-A-t1.mp4`, `mpm-bridge2-A-B-t1.mp4`, `mpm-bridge3-B-C-t1.mp4`, `mpm-bridge4-C-stand-t1.mp4` (768x1344, 24 fps; 22, 22, 22 and 39 pictures). Request ids are in `mpm-bridges.json`. Booked $0.3328 (list price; move total $0.33, under the $2 alert). Strips: `mpm-bridge1-t1-strip.jpg` to `mpm-bridge4-t1-strip.jpg`, zooms `mpm-bridge1-t1-zoom-f5-14.jpg`, `mpm-bridge4-t1-zoom-f15-39.jpg`. Every first and last picture matches its locked keyframe as closely as the others (mean difference about 5 levels of 255 in all eight, so none is an outlier).

| Bridge | What I saw in the frames (Tom's eye decides) |
| --- | --- |
| 1 gca-idle to mpm-A | Ends on mpm-A. The bangle hand goes onto the hip by picture 4. The far hand crosses to the apron pocket (pictures 9 and 10), comes up beside her face and the brush is in it at picture 13: it is not brought from behind her back. One brush in the hand. Eyes shut in pictures 5 to 10, which the prompt did not ask for. |
| 2 mpm-A to mpm-B | Ends on mpm-B. **Possible miss.** Pictures 3 to 9: the brush swings up beside her face and her eyes shut (6 to 9) before the arm reaches forward at 10; pictures 10 to 22 hold still. There is no forward dab, so played forward and back seven times the strokes would repeat the swing up beside her face. |
| 3 mpm-B to mpm-C | Ends on mpm-C. Arms fold in toward her face (pictures 5 to 9, eyes shut 6 to 9), then both swing wide with the brush gripped in the far hand; one brush all the way; pictures 11 to 22 hold still. |
| 4 mpm-C to gca-idle | Ends on gca-idle. Arms lower, the brush goes down by her far leg (15 to 17) and behind her far hip (bristle tip visible at 23 to 26), gone from picture 27. One brush. Eyes shut 16 to 22. Pictures 27 to 39 are a held settle. Delivered 1.625 s against the 1.4 s window (about 1.16x in the game). |

Bria matte, not run (Tom: $0.00 until all four pass his QA): rough estimate only, about $0.22 for four video mattes (105 pictures, carried from the sst and scb rates) plus $0.126 for seven stills (mpm-A, Aopen, B, C and the three props at $0.018), about $0.35 in all; priced exactly before any run.

## Bridge 2 retry t2 (mpmkf2, 12-11)

Tom's QA of run 1 (t-mpmbridge-qa): bridges 1, 3, 4 PASS; bridge 2 FAILS (at 0.167 s her eyes shut and the brush comes up beside her cheek, then she freezes from 0.333 s). Retry: his rewritten prompt word for word (eyes open, brush stays at chest height, never toward the face), same two pictures, seed 1, 0.92 s, one pass, $0.0736 booked (move total $0.39, no alert). File `art/raw/clips/mpm-bridge2-A-B-t2.mp4` (22 pictures, 768x1344), strip `mpm-bridge2-t2-strip.jpg`, request `01a2663d-7c8e-76f3-8668-4319ca8b4d19`. First and last pictures match their keyframes as before.

What the frames show: **the same miss.** Pictures 1 and 2 hold the start pose; 3 to 7 the brush lifts up beside her cheek and temple and her eyes shut (4 to 6); 8 and 9 the arm reaches forward; 10 to 22 hold still with the brush straight out. The prompt's "never lifts toward her face" did not change the route. Cause I think: the start picture A has the brush up near her face and the end picture B has it straight out; the model rotates the brush up and round between them, and the last 13 pictures are a hold because the move finishes early.

Second miss the same way, so: stop-loss. No third pass. Options are on t-mpmb2-look.

## Bridge 2 split passes 2a and 2b (mpmkf3, 12-11)

Tom (10:02, t-mpmb2-look): middle picture approved; bridges 1, 3, 4 stay locked as passed. Gemini made `mpm-mid2` (brush half way out at mid-chest below her chin, eyes open, closed-lip smile). Prep (free): `tools/polish/mpm_mid_prep.py`, box resize to 720x1280, grey snapped, shifted +6 px x and -5 px y (inside the 6 px limit; feet row 1095, x-centre 370.0 against 369.5, height 759), piccheck PASS, corners exact grey. Files: `art/raw/keyframes/grace-craft-artist/mpm-mid2.png`, A / mid2 / B side by side checked by eye (same outfit, hair, slippers; mid2's face is more open than A's).

Run: one pass each, seed 1, 768P, 0.92 s, expansion off, Tom's two prompts word for word. `art/raw/clips/mpm-bridge2a-A-mid2-t1.mp4` (request 01a26646-4d38-7421-b6ee-b41495d42b8c) and `mpm-bridge2b-mid2-B-t1.mp4` (01a26646-4d39-7273-b51a-1e718f0506e3), 22 pictures each at 768x1344, $0.0736 each booked (move total $0.53, no alert). First and last pictures match their keyframes as closely as before (mean difference 4.9 to 5.3 of 255). Strips: `mpm-bridge2a-t1-strip.jpg`, `mpm-bridge2b-t1-strip.jpg`.

What the frames show (Tom's eye decides): both clips still contain the same detour in their middle. 2a: pictures 1 to 3 brush out at the hand, 4 to 10 the brush goes up beside her cheek with her eyes shut (6 to 10), 11 to 22 it comes down and out and holds. 2b: pictures 1 to 3 the brush is out at chest height, 4 to 9 it rises beside her cheek with her eyes shut (6 to 9), 10 to 22 it returns out and holds. The two clips end on the right pictures. If Tom's QA fails them, this is the fourth and fifth miss of bridge 2 and every try is in the table below.

### Bridge 2: every try

| Try | Pictures | Prompt change | What it did | Plan after |
| --- | --- | --- | --- | --- |
| t1 | A to B | first prompt | Brush swings up beside her cheek, eyes shut (3 to 9), reaches out at 10, then freezes (10 to 22). Tom: FAIL. | Rewrite: eyes open, brush stays at chest height. |
| t2 | A to B | Tom's rewrite | Same: brush beside her cheek, eyes shut (4 to 6), reach at 8 and 9, freeze 10 to 22. | Stop. Add a middle picture so each clip has a shorter way to go. |
| 2a | A to mid2 | new, two clips | Brush still rises beside her cheek, eyes shut 6 to 10, then down and out. | Waits on Tom. |
| 2b | mid2 to B | new, two clips | Starts out at chest height, then rises beside her cheek 4 to 9, eyes shut, returns. | Waits on Tom. |

Pattern across all four: the model inserts the same lift of the brush to her face with the eyes shut about a third of the way in, whatever the prompt says and whatever the pictures are. It does not look like a prompt problem or a picture problem alone.

## Bria quote for the matte (mpmkf3, 12-11): priced, NOT run, $0.00 spent

Tom (10:18, answer on t-mpmb2split-qa: "Use only the held part"). Locked audit verdicts:

| Bridge | File | Verdict |
| --- | --- | --- |
| 1 stand to A | `mpm-bridge1-stand-A-t1.mp4` | PASS (matte) |
| 3 B to C | `mpm-bridge3-B-C-t1.mp4` | PASS (matte) |
| 4 C to stand | `mpm-bridge4-C-stand-t1.mp4` | PASS (matte) |
| 2 t1, 2 t2, 2a, 2b | all four bridge 2 clips | FAILED, retired, never video-matted, no further spend |

Engineering call (Tom): the painting window 2.9 to 5.0 s has no video. Battle 3 draws the four dabs from the matted stills `mpm-mid2` and `mpm-B` (a forward dab between them, game-drawn canvas strokes and sparkles) and lands on `mpm-B` at 5.0 s, where bridge 3 begins. Spend so far on the move: $0.53 (bridges 1 to 4 t1, bridge 2 t2, 2a, 2b).

Prices read from fal (`get_pricing`, 12-11; the estimator does not cover these two endpoints, so list price times exact length):

* `bria/video/background-removal/v3`: $0.05 per second, output webm_vp9, transparent background.
* `fal-ai/bria/background/remove`: $0.018 per picture.

| Item | Quantity | Price | Subtotal |
| --- | --- | --- | --- |
| Video matte bridge 1 (0.917 s, 22 pictures) | 1 | 0.917 s x $0.05 | $0.0459 |
| Video matte bridge 3 (0.917 s, 22 pictures) | 1 | 0.917 s x $0.05 | $0.0459 |
| Video matte bridge 4 (1.625 s, 39 pictures) | 1 | 1.625 s x $0.05 | $0.0813 |
| Still cut-outs: mpm-A, mpm-Aopen, mpm-mid2, mpm-B, mpm-C, mpm-prop-easel, mpm-prop-portrait, mpm-prop-glitterblast | 8 | $0.018 | $0.1440 |
| gca-idle | 0 | already matted (`art/raw/keyframes/grace-craft-artist/bridges/gca-idle-cut.png`, 720x1280 with transparency) | $0.0000 |
| **Total** | | | **$0.3169** (about $0.32) |

Worst case if each clip is billed as whole seconds (1 + 1 + 2 s): $0.2000 + $0.1440 = $0.3440. Cap to approve: $0.35. Move total after the matte: $0.53 + $0.32 = about $0.85 (at most $0.88), under the $2 alert. One pass each, no retry; a matte that fails its check is a Tom card, not a second try.

Not bought: any bridge 2 matte, any retry, any image generation (Gemini made every picture). After a Go: matte, bake, wire (banner 1.5 s, easel from 0.3 s, line with the A/Aopen swap 0.8 to 2.8 s, painting 2.9 to 5.0 s from the stills, canvas swap to the portrait at 5.4 s, "Ta-da!" at 5.5 s, glitterblast at 5.8 s, easel gone by 9.0 s), then test and record.


## Built (mpmkf4, 2026-12-11)

Tom's Go (10:25, t-mpmbria-go): up to $0.35. One Bria pass each, all 11 jobs accepted and completed, none retried.

| Job | Request id | Booked |
| --- | --- | --- |
| Video matte bridge 1 (0.917 s) | 01a2665b-7a05-7593-8e9f-0b507a7d70db | $0.0459 |
| Video matte bridge 3 (0.917 s) | 01a2665b-7abb-73a2-a907-569a63eaff0b | $0.0459 |
| Video matte bridge 4 (1.625 s) | 01a2665b-7aae-7472-94dc-a517c9e9dd5a | $0.0813 |
| Eight still cut-outs (A, Aopen, mid2, B, C, easel, portrait, glitterblast) | 01a2665b-7a9b..., 7aa7..., 7ab0..., 7af7..., 7a99..., 7dca..., 7da3..., 7da4... | $0.1440 |
| **Matte total** | | **$0.3171** (cap $0.35) |

Move total on fal: $0.85 (the bridges $0.5328 plus the matte $0.3171), no $2 alert. Saved under `art/raw/keyframes/grace-craft-artist/bridges/` as `mpm1-stand-A`, `mpm3-B-C`, `mpm4-C-stand` (`.mp4`, `-matte.webm`) and `<still>-cut.png`.

Baked by `tools/clip-bake/mpm_bake.py`, wired by `tools/polish/mpm_wire.py` (six parts, 10.0 s: reach 0.0 to 0.6, hold A with the line from 0.8 s, painting 2.9 to 5.0 s from the mid2 and B stills with no video, close 5.0 to 5.5, Ta-da held 5.5 to 8.6, lower 8.6 to 10.0). Props: the blank easel, the same easel with the portrait fitted over its canvas (the swap at 5.4 s is a cross-fade between the two, so it is clean), the glitter blast. Four paint dabs (game-drawn splash pictures in pink, teal, gold, lilac) land on the canvas at 3.16, 3.69, 4.21 and 4.74 s, the beat each time Grace is on B. The glitter blast flies in from 5.5 s and hits every monster at 5.8 s with a punch, slow motion 0.4x for 0.5 s, shake and glow.

Recorded at 951 x 648, one big monster and the trio, 10.32 s on screen (clock 10.02 s): `tools/shots/polish/masterpiece_portrait_makeover/r3/`. The first recordings showed no Grace: a main-branch engine bug (the `else if(!fm)` that sets the mover's home was swallowed by a comment in `b3gPlan`) that upstream fixed in the meantime; after rebasing onto it she draws.

## Fixes (mpmkf5, 2026-12-11, $0.00)

Tom's note on t-mpmsignoff: mattes, lipsync, mpm-C hold and bridges 1, 3, 4 pass; fix three Canvas things. Done free: easel at `MPM_EX` 45 (brush meets the canvas edge), four bold staying dabs (`tools/clip-bake/mpm_dabs.py`, easel states `grace/mpm_d1` to `d4`), lean into each stroke, 0.25 s canvas turn at 5.4 s, glow box fixed in `b3gDrawGlows`, anchor `each_foe` for the glitter, burst and glow. No fal spend: the move total stays $0.85.
