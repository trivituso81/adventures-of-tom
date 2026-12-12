# Bedazzle-Gun Glue Trap: bridge plan and quote (bgtkf1, 2026-12-11)

Card c-bgtkf1. Grace, Craft Artist, Skill 4 (`bedazzle_gun_glue_trap`, code bgt), 7.0 s. Data: `claude/studio/bgt-bridges.json` (prompts and exact inputs). Keyframes: `claude/studio/bgt-keyframes-prep.md`. **Quoted only. Nothing run, nothing spent. Waits on Tom's Go (t-bgtbridge-go).**

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked on two different pictures, one pass per bridge, physical motion words only, no left or right word, no emotion metaphors, the gun named once per prompt.

## Timeline (7.0 s)

| Seconds | Part | Source | Asked length | Cost |
| --- | --- | --- | --- | --- |
| 0.0 to 0.6 | Bridge 1: gca-idle to bgt-A, gun comes out from behind her back up to chest height, nozzle down | bgt1, sped about 1.53x | 0.92 s (model minimum) | $0.0736 |
| 0.6 to 2.0 | Bridge 2: bgt-A to bgt-B, gun sweeps slowly across the floor in front of her, she leans further forward | bgt2, played at 1.0x | 1.4 s (its window) | $0.1120 |
| 0.7 to 2.0 | Game draws bgt-prop-glue in floor perspective along the sweep path; it stays and its rhinestones twinkle until 7.0 s | stage object, free | none | free |
| 2.0 to 4.6 | Hold bgt-B; line "Careful! It's still wet!" (ElevenLabs Ivy) from 2.1 s for 1.5 s (ends 3.6 s), bgt-B / bgt-Bopen swapped by the engine, glue glistens | stills, free (the line is a voice take, priced separately) | none | free |
| 4.6 to 6.0 | Bridge 3: bgt-B to gca-idle, gun goes behind her back, she straightens up, arms at her sides | bgt3, played at 1.0x | 1.4 s (its window) | $0.1120 |
| 6.0 to 7.0 | Hold gca-idle; prop still twinkling | still, free | none | free |

## Quote

| Item | Price |
| --- | --- |
| Bridge 1: 1 request at 0.92 s, $0.08 a video second (fal estimate_cost on 12-11, confidence exact, list price before discounts) | $0.0736 |
| Bridges 2 and 3: 2 requests at 1.4 s (same endpoint and rate, confidence exact) | $0.2240 ($0.112 each) |
| **Total for the three bridges** | **$0.2976** |
| Worst case if billed on delivered length (fal says output can run up to about 0.7 s longer: 1.62 s = $0.1296, 2.1 s = $0.168 twice) | $0.4656 |
| Cheaper option, not recommended: all three at 0.92 s, bridges 2 and 3 slowed to about 0.66x in the game | $0.2208 |
| Spent on this move so far (ledger) | $0.00 |
| Bria matting | priced only after Tom has looked at the raw bridges |

Each paid bridge becomes a row in `claude/studio/fal-spend.json` right after it is sent (`python3 tools/polish/spend.py add bedazzle_gun_glue_trap ...`); an ALERT prints above $2.

## Decisions (mine)

* Bridge 1 asks the model's 0.92 s minimum and is sped up to its 0.6 s window in the game (free, `parts[].speed`, about 1.53x, under the 4x limit). Bridges 2 and 3 have windows of 1.4 s, above the minimum, so they ask 1.4 s and play at 1.0x. Tom asked for a slow sweep; slowing a 0.92 s clip to fill 1.4 s would save $0.0768 but run the motion at about 16 pictures a second, so I did not choose it.
* The line, 2.1 to 3.6 s, sits inside the hold on bgt-B (2.0 to 4.6 s), clear of both bridges. No flag.
* The prop twinkles until 7.0 s as you wrote. The brief said 6.0 to 7.0 s; I followed your message.
* The prompts name her hair only, not her clothes (the pictures hold the outfit, apron included). Both hands do the same job, so no hand is named.

## Risks to know before Go

| Risk | Evidence | What I would do |
| --- | --- | --- |
| Bridge 1 has to bring the gun out: the anchor's hands are empty | nsp 1 and smb 1 had props fall in from above; ovs 1 had the violin appear at her side | Run once. If the gun falls in, pops in, or a second gun appears, stop and report, no second seed on my own. |
| Bridge 3 has to make the gun leave: bgt-B holds it and gca-idle does not | measured | Run once. If the gun stays at her side or becomes a second prop, stop and report. |
| Bridge 2 changes her face as well as the arc: bgt-A is serious with a closed mouth, bgt-B is a proud smile | pictures | The prompt names the grin once. Judged on the raw clip. |
| The gun reaches x 103 of 720 in bgt-A and x 120 in bgt-B (the left edge of the figure) | measured on the prepped pictures | Keep every bridge and still at the full 720x1280 frame, never cropped. |
