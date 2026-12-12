# Supersonic Raspberry (ssr): matte, bake, wire run (rosekf25, card c-rosekf25, 2026-12-11)

Tom's GO (17:52): both bridges passed QA, Bria v3 matting approved (about $0.26), E12: no concentric rings, no new shockwave prop; both blasts carried by the PBBBBBT lettering, a decaying shake, a camera punch on the monster, a knock-back and the existing raspberry and whoosh sounds.

## Spend (claude/studio/fal-spend.json, move supersonic_raspberry)

| Request | What | USD |
|---|---|---|
| 01a267f5-d303-78d2-81ec-9fed93e70782 | Bria video matte, Bridge 1 whole (22 pictures, 0.917 s) | 0.0458 |
| 01a267f5-d303-7290-a131-fd4f8b2f5356 | Bria video matte, Bridge 2 whole (22 pictures, 0.917 s) | 0.0458 |
| 01a267f5-d303-7321, d302-78a2, d304-7453 | Bria stills ssr-A, ssr-Aopen, ssr-B ($0.018 each) | 0.054 |
| 01a267ff-e0f4-7300, e0f9-7da3 | Bria video mattes of both bridges again, with background_color Transparent | 0.0917 |
| Matte total | | 0.2373 |

The earlier two bridges ($0.1472, rosekf23) bring the move to $0.3845 (the ledger rounds each row to cents and shows $0.38). Under the $2 alert, and the matte spend stays under the $0.26 Tom approved.

**My miss, said plainly:** the first two video requests left out `background_color: Transparent`. The endpoint's default is Black, so both came back as opaque black mattes (the game drew Rose in a black box in the first recording). I saw it in the real fight frames, resent both once with Transparent (new request ids above) and logged them. The first pair is kept on disk only as spend history; the files at art/raw/clips/ssr-bridge*-matte.webm are the second pair. Future matte prompts must name background_color Transparent.

## What the matte gave

Both mattes are VP9 with alpha, 768x1344, 24 fps, 22 pictures. Holes inside the figure filled by studio_matte (702 pixels in all), 83 gap holes left alone. Baked by tools/clip-bake/ssr_bake.py into rose_ssr_in (bridge 1), rose_ssr_lean (bridge 2), rose_ssr_helda (A and A open, two pictures for the mouth swap) and rose_ssr_heldb (B, two copies). The three still cut-outs are art/raw/keyframes/rose-prankster/ssr-A-cut.png, ssr-Aopen-cut.png, ssr-B-cut.png (A open takes A's outline; they differ by 15 pixels).

## Wired move (rev 5)

data/moves/move-supersonic-raspberry.json, written by tools/polish/ssr_wire.py (replaces the old two-clip build, its code-drawn rings and the rose/ripple prop). Ten parts, 5.0 s, Rose stays home:

| At | What |
|---|---|
| 0.0 to 0.5 | in: bridge 1 forward at 1.83x, standing to A |
| 0.5 to 1.6 | talk: A and A open mouth swap; "Nyah nyah!" said at 0.7 s (new line, speech synthesis, unbaked); a small bob (sway, 0.8 percent, 3 a second) from 0.7 s |
| 1.6 to 1.9 | lean: bridge 2 forward at 3.06x, A to B; whoosh at 1.65 |
| 1.9 to 2.6 | heldb. BLAST 1 at 1.9: line "Pbbbbbt!" with its existing raspberry sound, one white impact frame, 70 ms freeze, PBBBBBT in storybook lettering (size 3), shake 5 for 0.5 s (jolt, decays), camera punch 1.12 on the monster, knock-back 14 px. This is the hit (damage) |
| 2.6 to 2.9 | back: bridge 2 backward; whoosh at 2.95 |
| 2.9 to 3.2 | lean2: bridge 2 forward again |
| 3.2 to 4.0 | heldb2. BLAST 2 at 3.2, bigger and cosmetic: Pbbbbbt! again, PBBBBBT size 4, shake 7 for 0.6 s, punch 1.2, knock-back 22 px. No second damage number, no impact frame |
| 4.0 to 4.3 | back2: bridge 2 backward |
| 4.3 to 4.4 | holda: A held |
| 4.4 to 5.0 | out: bridge 1 backward at 1.53x, A to standing |

New line in data/lines.js: `ssr_tease:['Nyah nyah!']` (Rose). Not baked (no ElevenLabs); the unused-voice audit is unchanged from main (same two older findings, none new).

## Purged

Old clips data/clips/rose_prank_raspberry.js and rose-raspberry.js with their pictures, the raw video art/raw/clips/own-rose-prank-raspberry-t1.mp4, the ripple (data/stage/rose-ripple.js, art/stage/rose-ripple.webp, art/raw/stage/rose-ripple.png, its prompt), the Wan jobs rose-raspberry and stage-rose-ripple and prompt wan-rose-raspberry-v1.txt, their script tags, and the Battle Guide entries (rebuilt with node tools/guidegen/build_map.js). Kept on purpose: data/video-history.json, art/video-history/rose-raspberry-*.webp (the record of the paid tries) and the raspberry sound.

## Frames looked at (round 1; 951x648, the Big One alone and the trio)

First recording: Rose drew inside a black rectangle (the Black matte, above); fixed by the Transparent resend. Second recording (the one sent): Rose stands in A with thumbs at her ears from about 0.5 s, the lean in to B at 1.6 to 1.9, blast 1 shows from about 2.0 s (a white frame, the damage number, PBBBBBT, the Big One thrown back with its mouth open), blast 2 at 3.2 s shows PBBBBBT larger, a bigger punch and a longer knock-back, and she is standing again by 5.0 s. No rings anywhere. Seconds on screen 5.02, no faults, 37 to 42 frames a second.

## For Tom's eye (measurements flag, his eye decides)

- On the Big One the first PBBBBBT overlaps the "18 DAMAGE" number (the word sits over the monster's head, the number above it). Left as drawn; a one-line move of the word is free.
- The hit shows about 0.1 s after the 1.9 s mark in the film (the engine's own delay; the golden test reads the step at 1.92 s).
- The finger wiggle is a small vertical bob of the whole figure, not a side-to-side jiggle (the kit has no side-to-side sway; a free change if you want a different one).
- Eyes close for about 0.15 s in both bridges (the known raw miss Tom accepted); bridge 2's lean is small.
- Blast 2 has no second damage number and no second impact frame on purpose (one hit move); say if you want a second hit.
- Rose's bridge frames are 768x1344 and the stills 720x1280 (the figure is a few pixels off between a held picture and a bridge end; the join is by outline).

Tests: python3 -I tools/movebench/ssr_test.py passes (S1 to S6); kit_test, eye check, spend_test, purge_test, lbp_test, fil_test and build_map --check pass; assembly_test fails on an untouched main in the same way (Just One Lick, unrelated).
