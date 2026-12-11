# Piping-Hot Cocoa Splash: bridge plan and quote (rosekf2, 2026-12-10)

Card c-rosekf2. Rose, Candy Crusher, Skill 3, 7.0 s. Data: `claude/studio/phc-bridges.json` (prompts and exact inputs). Keyframes: `claude/studio/phc-keyframes-prep.md`. Nothing run, nothing spent.

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge, 0.92 s each (the model's minimum). Every window is shorter, so each clip is sped to its window in the game (free).

## Timeline (7.0 s)

| Seconds | Part | Source | Cost |
|---|---|---|---|
| 0.0 to 0.6 | Bridge 1: hands unclasp, go behind her back, come out with the mug and lift it to chest height | phc1, standing to phc-A, about 1.53x | $0.0736 |
| 0.6 to 1.3 | Hold phc-A. Steam (phc-prop-steam) starts at the mug at 0.6 s and rises to 2.3 s | still plus game prop | free |
| 1.3 to 1.7 | Bridge 2: both hands lift the mug to her lips | phc2, phc-A to phc-B, about 2.3x | $0.0736 |
| 1.7 to 2.3 | Hold phc-B (the slurp) | still | free |
| 2.3 to 2.7 | Bridge 3: mug jerks away from her lips and out, she rises onto her toes; cocoa leaves the rim at 2.6 s | phc3, phc-B to phc-C, about 2.3x | $0.0736 |
| 2.7 to 4.4 | Hold phc-C. "HOT! Hot hot hot!" 2.8 to 4.0 s on the phc-C / phc-Copen mouth swap. Wave rolls along the monster row's ground line from 2.8 s, hits every monster at 3.3 s (phc-prop-splash bursts, steam puff, damage numbers, Toasty), fades and sinks by 4.4 s | stills plus game props | free |
| 4.4 to 4.9 | Bridge 4: mug back to her chest, she settles onto flat feet | phc4, phc-C to phc-A, about 1.84x | $0.0736 |
| 4.9 to 6.4 | Hold phc-A. Cocoa Rush applies to Rose at 5.0 s, turn icon jumps forward | still plus game | free |
| 6.4 to 7.0 | Bridge 5: bridge 1 played backward, ends on the standing picture | phc1 reversed, about 1.53x | $0.00 |

Rose never leaves her spot. The wave travels on the ground line and never over a body.

## Quote

| Item | Price |
|---|---|
| 4 paid bridges at 0.92 s (fal estimate_cost re-run today, confidence exact) | **$0.2944** |
| Bridge 5 (reverse of bridge 1) | $0.00 |
| Worst case if billed on delivered length (up to 1.62 s each) | $0.52 |
| Bria matting of the 4 clips after QA (about $0.13 each, quoted again before it runs) | about $0.52 |
| Spent on this move so far (ledger) | $0.00 |

## Prompt discipline

Physical joint and head motion words only. No left or right, no emotion label (checked by a script). Both hands do every action, so no hand is named.

## Risks (mine, from the pictures)

- **Bridge 1 does not match your wording.** Your plan says the mug comes out from behind her back, but the standing picture has her hands clasped in front of her waist with no mug. I wrote it as: hands unclasp, both arms swing back behind her, both hands come back out holding the mug. The mug has to appear from nothing inside 0.92 s, so this is the bridge most likely to miss. Bridge 5 reversed then shows the mug vanishing behind her back and the hands clasping, as you specified.
- phc-C shows the mug level, not tipped, so bridge 3 ends on a level mug and the slosh is purely game-drawn.
- phc-prop-wave must be regenerated before the move can be wired (card t-phc-wave). It does not block the bridges.
