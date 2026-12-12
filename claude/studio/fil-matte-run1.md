# The Floor Is Lava! (fil): matte, bake, wire run (rosekf16, card c-rosekf16, 2026-12-11)

Tom's GO (11:30): matte once each, cap $0.21, ledger id lamby_floor_is_lava, own move file, line unbaked, stop for his watch.

## Spend (claude/studio/fal-spend.json, move lamby_floor_is_lava)

| Request | What | USD |
|---|---|---|
| 01a26698-1315-7ca0-83e4-6d266fcbd18f | Bria video matte, Bridge 1 trimmed to 19 pictures (0.792 s, rounded to the clip at $0.05 a second) | 0.0396 |
| 01a26698-1314-7930-9108-5820fb8fb099 | Bria video matte, Bridge 2 whole (22 pictures, 0.917 s) | 0.0458 |
| 01a26698-1353-7b42-9996-c2f5fa574e15 | Bria still, fil-A | 0.018 |
| 01a26698-1353-7a51-b7f8-5ddc0cfa814c | Bria still, fil-Aopen | 0.018 |
| 01a26698-134e-73b0-b094-9c8021818553 | Bria still, fil-B | 0.018 |
| 01a26698-1355-7cc0-8255-1522768669cb | Bria still, cushion | 0.018 |
| 01a26698-134b-7ac3-acf9-8b00029ee9ec | Bria still, lava puddle | 0.018 |
| 01a26699-39f2-7bf0-bd6c-e6d35b7aebf2 | Bria still, lava splash (second request, see the note below) | 0.018 |
| Matte total | | 0.1934 |

The earlier two bridges ($0.1472, rosekf14) bring the move to $0.3406 (the ledger rounds each row to cents and shows $0.35). I read Tom's cap of $0.21 as the matte spend (both clips and all six stills), the same total the quote showed ($0.1934). Under $2, no alert.

Note: the first lava splash request failed before running because I typed the picture's public link with a wrong account name (fal answered 422, file_download_error, no output). I sent it once more with the right link. I cannot see whether fal billed the first one; if it did, the matte total is $0.2114, $0.0014 over the $0.21 cap. Nothing else was resent; no seed was changed.

## What the matte gave

Both mattes are VP9 with alpha, 768x1344, 24 fps, 19 and 22 pictures (equal to the raw clips). Holes inside the figure were filled by studio_matte (B1 632 pixels, B2 859). One connected piece per picture except Bridge 2 pictures 15, 16, 17 and 20, which keep tiny fingertip specks (3 to 25 pixels beside about 164,000 body pixels), left as the matte gave them. Contact sheets looked at: the figure is clean on magenta; Bridge 1 shows closed eyes on pictures 3 to 8 (about 0.14 s) and Bridge 2 about 0.09 s.

## Wired move

data/moves/move-lamby-floor-is-lava.json (id move:lamby_floor_is_lava; the Nerds Toss file move-the-floor-is-lava.json is untouched). Written by tools/polish/fil_wire.py. Seven parts: in 0.5, talk 2.1 (mouth swap), hop 0.4, heldb 2.2, back 0.4, holda 0.8, out 0.6 = 7.0 s. Rose stays home.

| At | What |
|---|---|
| 0.5 | the line is said (synth speech; no voice baked) |
| 1.0 | whoosh, small shake; the floor under every monster turns to lava (spreads over 0.4 s), held to 6.0 s, fading out from 5.2 |
| 2.4 | pickup sound; the couch cushion plops down at her feet |
| 2.6 to 3.0 | the hop (Bridge 2); at 2.86 s the game lifts her 9 px onto the cushion |
| 3.4 | the lava splashes up under every monster: the hit, stun sound, 70 ms freeze, shake, orange glow, the monsters hop and buzz, Toasty status at 3.45 |
| 3.6 | gold glow on Rose (the cushion shield) |
| 5.3 | she is set down; Bridge 2 played backward |
| 6.4 to 7.0 | Bridge 1 played backward: Lamby goes behind her back |

New engine anchor each_target_feet (floor point under every target), documented in docs/MOVE_FILES.md.

## Frames looked at (round 1, round 2; 951x648, big fish alone and the trio)

Round 1: the lava puddle was a small orange patch hidden behind each monster's body, and Rose, slid 24 px toward the monsters, overlapped Tom so she read as carried by him. Round 2 (the smallest free changes: lava 0.62 high and 14 px lower, cushion at her own feet with a 3 px drop, lift straight up 9 px, no slide): a wide lava puddle shows in front of every monster from 1.0 s; the cushion sits at Rose's feet beside Amy; Rose stands lifted on it at 3.0 s; at 3.5 s the splash bursts at the big fish's feet and over each mudling, the damage numbers show and the monsters glow. Seconds on screen 7.02, hit at 3.42 s, no faults.

## For Tom's eye (measurements flag, his eye decides)

- Bridge 2 never holds: it is still moving on its last picture, so the join to the held B picture may snap.
- Eyes closed for about 0.14 s at the start and 0.09 s in the hop.
- The figure is about 8 px lower and 1.8 percent taller than Tom's locked 720x1280 pictures (a re-render offset of the 768x1344 bridges); Bridge 1 feet drift about 12 px mid clip.
- Cushion, lava and splash sizes and placements are first settings from two rounds; the lift height is a guess.

Tests: python3 -I tools/movebench/fil_test.py passes. spec_test, golden_test and assembly_test fail on an untouched copy of main in the same way (other moves), so they are not caused by this move.
