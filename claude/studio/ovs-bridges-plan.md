# Open-String Violin Screech: bridge plan and quote (ovskf1, 2026-12-11)

Card c-ovskf1. Grace, Craft Artist, Skill 2 (`open_string_violin_screech`, code ovs), 5.0 s. Data: `claude/studio/ovs-bridges.json` (prompts and exact inputs). Keyframes: `claude/studio/ovs-keyframes-prep.md`. **Ran once each on 12-11 08:22 after Tom's Go (c-ovskf2). Raw only: no matte, no bake, no wiring. Waits on Tom's QA (t-ovsbridge-qa).**

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge, physical motion words only, hands named by position (bangle hand, far hand, near and far sides; no left or right word), no emotion metaphors, the bow named once per prompt so no second bow is spawned.

## Timeline (5.0 s)

| Seconds | Part | Source | Cost |
| --- | --- | --- | --- |
| 0.0 to 0.7 | Bridge 1: gca-idle to ovs-A, violin and bow come out from behind her back, violin onto her shoulder | ovs1, 0.92 s clip at about 1.3x | $0.0736 |
| 0.7 to 1.2 | Bridge 2: ovs-A to ovs-B, one long draw, shoulders up, eyes shut, teeth clenched | ovs2, 0.92 s clip at about 1.8x | $0.0736 |
| 0.8 to 2.2 | Game rolls ovs-prop-screech across the monster row | stage object, free | free |
| 1.2 to 2.2 | Hold ovs-B | still, free | free |
| 2.2 to 2.7 | Bridge 3: ovs-B to ovs-C, shoulders drop, eyes open, violin and bow lowered to her sides | ovs3, 0.92 s clip at about 1.8x | $0.0736 |
| 2.7 to 4.2 | Hold ovs-C; line "I've only had six lessons, okay?" (ElevenLabs Ivy) from 2.8 s for 1.6 s, ovs-C / ovs-Copen swapped by the engine | stills, free (line is a voice take, priced separately) | free |
| 4.2 to 5.0 | Bridge 4: ovs-C to gca-idle, violin and bow tucked behind her back, empty hands to her sides | ovs4, 0.92 s clip at about 1.15x | $0.0736 |

## Quote

| Item | Price |
| --- | --- |
| 4 bridges at the model's 0.92 s minimum, $0.08 a video second (fal estimate_cost on 12-11, 4 requests, confidence exact, list price before discounts) | **$0.2944** ($0.0736 each) |
| Worst case if billed on delivered length (up to 1.62 s each) | $0.5184 |
| Spent on this move so far (ledger) | $0.00 |
| Bria matting | priced only after Tom has looked at the raw bridges |

Each paid bridge becomes a row in `claude/studio/fal-spend.json` right after it is sent (`python3 tools/polish/spend.py add open_string_violin_screech ...`), and an ALERT prints above $2.

## Decisions (mine)

* All four bridges ask the 0.92 s minimum and are sped or held to the window; the fastest is bridge 2 and 3 at about 1.8x, under the 4x limit and far over 8 pictures a second.
* The prompts name her hair only, not her clothes (the pictures hold the outfit). "What it holds" stands in for the bow after its one mention, so no sentence says "bow" twice.

## Risks to know before Go

| Risk | Evidence | What I would do |
| --- | --- | --- |
| The voice line runs past the start of bridge 4: line 2.8 to 4.4 s, bridge 4 starts 4.2 s on ovs-C (mouth closed) | windows in your message | Swap the mouth only from 2.8 to 4.2 s and let the last 0.2 s of audio finish over a closed mouth. No bridge changes. Tell me if you would rather start bridge 4 at 4.4 s (a 0.6 s window, about 1.5x). |
| Bridge 1 shows the violin and bow appearing: the anchor's hands are empty | the gbf and nsp bridges had props appear or fall in | Run once. If anything falls in, pops in, or a second bow appears, stop and report, no second seed on my own. |
| ovs-B's bow tip is 104 px from the left edge and the prop is 29 px | measured | Matte and keep every bridge at the full 720x1280 frame, never cropped to the figure. |

## Run 1 result (ovskf2, 12-11 08:22)

Four H3 Max passes, seed 1, 0.92 s, 768x1344, 22 frames at 24 fps, no retry. List price $0.2944 (ledger rows $0.07 each, $0.28 for the move). Files: `art/raw/clips/ovs-bridge1-stand-A-t1.mp4`, `ovs-bridge2-A-B-t1.mp4`, `ovs-bridge3-B-C-t1.mp4`, `ovs-bridge4-C-stand-t1.mp4`. Request ids are in `ovs-bridges.json`. Sheet: `ovs-bridges-raw-sheet.jpg`.

| Bridge | What I saw in the frames (Tom's eye decides) |
| --- | --- |
| 1 gca-idle to ovs-A | Ends on ovs-A. The violin shows up at her near side by frame 4 rather than from behind her back; the bow trails down in the far hand (frames 6 to 8) then goes up vertical (frame 12) before settling across the strings. One violin and one bow all the way. Eyes shut in frames 6 to 8, which the prompt did not ask for. |
| 2 ovs-A to ovs-B | Clean: one long draw to full reach, shoulders up, eyes shut, teeth clenched. One violin, one bow. |
| 3 ovs-B to ovs-C | **Possible fail.** The bow swings up across her face (closed eye and cheek) at frame 12, partly at 11 and 13, the same kind of miss as sst bridge 3; the violin looks stretched at frame 13 and bent at 14; eyes stay shut until 13. It ends clean on ovs-C. Zoom: `ovs-bridge3-zoom-f9-14.jpg`. No retry made (no second seed on my own). |
| 4 ovs-C to gca-idle | Clean: violin swings out, bow gone by frame 8, both tucked behind her back by frame 10, hands return empty, calm smile. No second bow. |

Bria matte, not run: four video mattes $0.1833, four stills (A, B, C, Copen) $0.072, total $0.2553 (carried from sst, same endpoints and clip length, not re-priced).

## Bridge 3 retry (ovskf2, 12-11 08:35)

Tom (08:28): bridges 1, 2 and 4 PASS; retry bridge 3 once, up to $0.10, with a rewritten motion prompt. One pass, seed 1, same pictures and settings, $0.0736 (move total $0.368 list, ledger $0.35). File `art/raw/clips/ovs-bridge3-B-C-t2.mp4`; sheets `ovs-bridge3-t2-strip.jpg`, `ovs-bridge3-t2-zoom-f8-13.jpg`. Changed: only the motion sentences (bow lifted off the strings, tip dropped below chin and chest, far arm straight down to hip, violin lowered straight down by the neck clear of the apron, mouth closes in a tight line).

What I saw: better, not clean. The bow no longer swings diagonally across her face, but it stands vertical in front of her face and cheek at frames 8 and 9, then drops clear by frame 10. The violin swings out horizontally at frame 10, its body hangs in front of her apron at frame 11, and it is small and garbled at the hand in frame 13. Ends on ovs-C. No matte spent, no second seed.

## Bridge 3 retry 2 (t3, 12-11 08:45)

Tom (08:35): t2 FAILS (bow across her eye and nose at f8-f9, upright beside her hair at f11-f12, a speck at f13). Retry once more up to $0.10 with seed 2 (his change) and a new slow, low-arc prompt. One pass, $0.0736 (move total $0.4416 list, ledger $0.42, still under the $2 alert). File `art/raw/clips/ovs-bridge3-B-C-t3.mp4`; sheets `ovs-bridge3-t3-strip.jpg`, `ovs-bridge3-t3-zoom-f7-17.jpg`.

What I saw: the best of the three. The bow never crosses her face; it swings outward and down at frames 8 and 9, lies roughly horizontal at hip height at frame 10 and hangs at her far side from frame 12. Eyes open from frame 11. Remaining flaw: at frame 10 the violin lies horizontal across her apron with its neck pointing out, and at frame 11 its body hangs low in front of her thigh before it settles at frame 13. No vanishing prop, no warp. Clean from frame 13 on. No matte spent.
