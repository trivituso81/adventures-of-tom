# Fort Lamby (flb): matte, bake and wire, run 1 (rosekf30, card c-rosekf30, 2026-12-11)

Tom's GO on t-flb-matte-go: up to $0.16 for the Bria mattes. Everything below is free after the matte. No voice was baked or generated, no retry, no second seed.

## Spend (Bria, one request each, all COMPLETED)
| Item | Request | List price |
|---|---|---|
| Bridge 1, first 19 pictures (0.792 s) video matte | 01a26813-30c9-74a3-85b2-a1d971eea097 | $0.0396 |
| Bridge 2 retry, first 16 pictures (0.667 s) video matte | 01a26813-30c8-77c2-bb44-c58fddd059f4 | $0.0333 |
| flb-A still cut-out | 01a26813-30ca-7cd1-9622-13f55932c659 | $0.018 |
| flb-Aopen still cut-out | 01a26813-30c9-7413-9483-e560b426bda4 | $0.018 |
| flb-B still cut-out | 01a26813-30c8-7a80-8a47-4179624b99d6 | $0.018 |
| This stage | | $0.1269 (cap $0.16) |
| Move total (bridges $0.1472, retry $0.0736, matte $0.1269) | | about $0.3477 list, ledger $0.34 (under the $2 alert) |

## What was baked and wired
`tools/clip-bake/flb_bake.py` keyed the mattes onto magenta and baked five clips: rose_flb_in (19 pictures), rose_flb_sit (16), rose_flb_helda (A and Aopen, the mouth swap), rose_flb_holda, rose_flb_heldb (two copies each). `tools/polish/flb_wire.py` replaced the one part on Tom's own old clip with seven parts on his locked timeline (0.0 in, 0.5 to 3.1 talk, 3.1 sit, 3.6 B held, 5.4 sit backward, 5.9 A held, 6.4 in backward, ends 7.0). The line `lamby_fort` is word for word, at 0.5 s for its whole 2.51 s, the mouth following the baked line's loudness (envelope written by `lipsync_env.py`, free). Only the `say` step moved (to 0.5 s); the cozyrosie3 props, effects, sounds and tags are unchanged. Tom's old clip rose_lamby_fort was purged.

## Frames looked at (951 x 648, real time, one big monster and a trio, no errors, 45 frames a second)
The keyed contact sheets of `in` and `sit`, and the four strip pages of the recording. Figure is clean on the key; Lamby is hugged in the sit; the far hand ends on the knee.

## Flags for Tom's eye (measurements flag, his eye decides)
- Bridge 1: eyes closed for about 12 of 19 pictures; the feet drift a little.
- Bridge 2 retry: still steppy (10 of 21 near-duplicate steps in the raw clip); eyes close mid-sit; the head leans about 53 px forward on the way down.
- The baked sit clip loses the sneaker bottoms below the standing feet line for pictures 2 to 13 (the bake printed this).
- The trimmed bridge 2 ends on picture 16, not on flb-B's exact picture, so the join into the held B at 3.6 s is the place to look.
- Rose is small on screen: the family stands close together, and from 4.5 s the cushion wall covers her legs and the FORT! and SHIELD tags overlap each other (all cozyrosie3 pieces, left as they were on purpose).
