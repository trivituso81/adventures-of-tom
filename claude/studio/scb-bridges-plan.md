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
