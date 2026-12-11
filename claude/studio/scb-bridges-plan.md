# Sticker-Book Collage Bomb: bridge plan and quote (scbkf1, 2026-12-11)

Card c-scbkf1. Grace, Craft Artist, Skill 3 (`sticker_book_collage_bomb`, code scb), 7.0 s. Data: `claude/studio/scb-bridges.json` (prompts and exact inputs). Keyframes: `claude/studio/scb-keyframes-prep.md`. **Quoted only. Nothing run, nothing spent. ON HOLD (Tom 12-11 08:42): scbkf1 had swapped scb-A and scb-C; fixed in scbkf1b. Waits on Tom's OK of the corrected sheet, then his Go (t-scbbridge-go).** The prompts and the quote did not change: they already described A as the open book at the chest and C as the closed book; only the files were swapped.

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked on two different pictures, one pass per bridge, physical motion words only, no left or right word, no emotion metaphors, the book named once per prompt.

## Timeline (7.0 s)

| Seconds | Part | Source | Asked length | Cost |
| --- | --- | --- | --- | --- |
| 0.0 to 0.6 | Bridge 1: gca-idle to scb-A, book comes out from behind her back and opens at her chest | scb1, sped about 1.5x | 0.92 s (model minimum) | $0.0736 |
| 0.6 to 1.0 | Bridge 2: scb-A to scb-B, both arms thrust the open book toward the monsters in one hard shake | scb2, sped about 2.3x | 0.92 s (model minimum) | $0.0736 |
| 0.9 to 2.4 | Game blasts scb-prop-googly and scb-prop-star over the monster row | stage objects, free | none | free |
| 1.0 to 2.6 | Hold scb-B | still, free | none | free |
| 2.6 to 3.1 | Bridge 3: scb-B to scb-C, book back to her chest and snaps shut | scb3, sped about 1.8x | 0.92 s (model minimum) | $0.0736 |
| 3.1 to 5.8 | Hold scb-C; line "Everyone gets googly eyes!" (ElevenLabs Ivy) from 3.2 s for 1.6 s, scb-C / scb-Copen swapped by the engine | stills, free (the line is a voice take, priced separately) | none | free |
| 5.8 to 7.0 | Bridge 4: scb-C to gca-idle, closed book goes behind her back, arms return to her sides | scb4, played at about 1.0x | 1.2 s (its window) | $0.096 |

## Quote

| Item | Price |
| --- | --- |
| Bridges 1 to 3: 3 requests at 0.92 s, $0.08 a video second (fal estimate_cost on 12-11, confidence exact, list price before discounts) | $0.2208 ($0.0736 each) |
| Bridge 4: 1 request at 1.2 s (same endpoint and rate) | $0.096 |
| **Total for the four bridges** | **$0.3168** |
| Worst case if billed on delivered length (fal says output can run up to about 0.7 s longer: 1.62 s x 3 and 1.9 s) | $0.5408 |
| Spent on this move so far (ledger) | $0.00 |
| Bria matting | priced only after Tom has looked at the raw bridges; earlier moves of this length ran about $0.25 to $0.50 |

Each paid bridge becomes a row in `claude/studio/fal-spend.json` right after it is sent (`python3 tools/polish/spend.py add sticker_book_collage_bomb ...`); an ALERT prints above $2.

## Decisions (mine)

* Bridges 1 to 3 ask the model's 0.92 s minimum and are sped to their windows in the game (free, `parts[].speed`); the fastest is bridge 2 at about 2.3x, under the 4x limit. Bridge 4's window (1.2 s) is above the minimum, so it asks 1.2 s and needs no speed-up.
* The prompts name her hair only, not her clothes (the pictures hold the outfit, apron included).
* Both hands do the same job in every bridge, so no hand is named.

## Risks to know before Go

| Risk | Evidence | What I would do |
| --- | --- | --- |
| Bridge 1 has to bring the book out: the anchor's hands are empty | nsp 1 and smb 1 had props fall in from above; ovs 1 had the violin appear at her side | Run once. If the book falls in, pops in, or a second book appears, stop and report, no second seed on my own. |
| Bridge 4 has to make the book leave: scb-C holds it and gca-idle does not | measured | Run once. If the book stays at her side or becomes a second prop, stop and report. |
| scb-B's book is 44 px from the left edge of the canvas | measured | Matte and keep every bridge and still at the full 720x1280 frame, never cropped to the figure. |
| The line fits: 3.2 to 4.8 s is inside the hold on scb-C (3.1 to 5.8 s) | windows in your message | None needed. |

## Bria matte quote (scbkf3a, 2026-12-11 09:05)

Tom (08:56) passed all four raw bridges (t-scbbridge-look: All good). Endpoint `bria/video/background-removal/v3`, $0.05 a second (fal get_pricing, read live 12-11), Transparent webm_vp9, no crop, no audio. Bria stills `fal-ai/bria/background/remove`, $0.018 each. Nothing run.

Bria bills by video seconds, so a trim made BEFORE the matte lowers the price; the trim is free (cut by ffmpeg from the raw clip at 24 fps, same 768x1344 frame, nothing re-generated). Trims below were picked by measuring the change between frames and the distance to each end keyframe (settled means a change under about 0.6 and the distance at its floor of about 5).

| Bridge | Whole clip | Trimmed (recommended) | What is cut | Window |
|---|---|---|---|---|
| 1 standing to scb-A | 22 f, 0.917 s, $0.0458 | frames 1 to 17, 0.708 s, $0.0354 | settled hold 18 to 22 | 0.6 s, sped 1.18x |
| 2 scb-A to scb-B | 22 f, 0.917 s, $0.0458 | frames 1 to 14, 0.583 s, $0.0292 | settle and hold 15 to 22 (full reach at 10, still drifting to 14) | 0.4 s, sped 1.46x |
| 3 scb-B to scb-C | 22 f, 0.917 s, $0.0458 | frames 1 to 17, 0.708 s, $0.0354 | settled hold 18 to 22 | 0.5 s, sped 1.42x |
| 4 scb-C to standing | 39 f, 1.625 s, $0.0813 | frames 5 to 32, 1.167 s, $0.0583 | lead 1 to 4 (the closed-book still, near zero change; the motion starts at 6 and 7) and tail 33 to 39 (static) | 1.2 s, about 0.97x |

| Item | Count | Price |
|---|---|---|
| Video matte, four trimmed clips | 3.167 s | $0.1583 |
| Still cut-outs: scb-C, scb-Copen (the line's mouth swap), scb-prop-googly, scb-prop-star | 4 x $0.018 | $0.0720 |
| **Recommended total** | | **$0.2303** (matte list $0.1583, booked rounded up per clip $0.16) |
| Whole clips instead of trims | 4.375 s | $0.2188 + $0.072 = $0.2908 |

Cap to approve: $0.30 (covers the whole-clip worst case). scb-gca-idle already has a cut-out (`bridges/gca-idle-cut.png`), and the scb-B hold is the last matted picture of bridge 2, so no scb-A or scb-B still is bought. Move total after: $0.35 + $0.23 = about $0.58 (at most $0.65). Earlier ledger rows booked Bria at $0.14 a second; that was the old estimate, the live price is $0.05.

Where the trim happens: before the matte (it is what lowers the price). The bake then only re-times: bridge 2 and 3 end on their last matted picture and hold it, bridge 4 starts on the first picture of its trim, which is 0.0 to 0.2 change from the scb-C hold. Frames stay at the full 768x1344 and are scaled and registered back to 720x1280 in the bake (scb-B's book margin x 43 of 768 is never cropped).

Trimmed files (free, in `art/raw/clips/`): `scb-bridge1-stand-A-t1-trim17.mp4`, `scb-bridge2-A-B-t1-trim14.mp4`, `scb-bridge3-B-C-t1-trim17.mp4`, `scb-bridge4-C-stand-t1-trim28.mp4`.

## Matted, baked and wired (scbkf3, 2026-12-11)

Tom's Go (t-scbmatte-go, 09:02), cap $0.30. Spent $0.24 at list price: four video mattes $0.16 (3.167 s at $0.05, rounded up) and four still cut-outs $0.08 (4 x $0.018). Move total $0.59. Mattes in `art/raw/keyframes/grace-craft-artist/bridges/` (scb1-stand-A, scb2-A-B, scb3-B-C, scb4-C-stand, each `.mp4` and `-matte.webm`; stills `scb-C-cut.png`, `scb-Copen-cut.png`, `scb-prop-googly-cut.png`, `scb-prop-star-cut.png`). No warning came back on any job. Guardrails: (1) full 768 x 1344 kept, scb-B's book at x 45; (2) scb-Copen-cut is scb-C-cut with only the mouth hull from Copen, 0 pixels differ outside it; (3) no grey halo or missing interior alpha on the slippers, pages or googly eye (3x crops on magenta looked at). Wiring: `tools/clip-bake/scb_bake.py`, `tools/polish/scb_wire.py`. Open: the held-B-to-snap seam is 0.948 (bar .94 for that seam), the stickers' sizes and places were tuned once after the first recording (too small, one landed on the big monster's face).
