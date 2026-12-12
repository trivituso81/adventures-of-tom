# lps bridges, run 1 (deedeekf2, 2026-12-11)

Tom GO in chat 18:41 ($0.1472, no Bria, no paid retry before he reviews). Each bridge run once, seed 1, minimax/h3-max/image-to-video, 768P, prompt expansion off, inputs exactly as in lps-bridges.json. Spend: 2 x $0.0736 = $0.1472 (ledger shows $0.14). Nothing else spent.

| Bridge | File | fal request | Result |
|---|---|---|---|
| lps1 standing to lps-A | art/raw/clips/lps-bridge1-stand-A-t1.mp4 | 01a26821-4f9d-75a0-a13c-5770ad9f7f5e | 768x1344, 22 pictures, 0.917 s |
| lps2 lps-A to lps-B | art/raw/clips/lps-bridge2-A-B-t1.mp4 | 01a26821-4f9d-7fe2-b765-70248bc70675 | 768x1344, 22 pictures, 0.917 s |

Strips: claude/studio/lps-bridge1-t1-strip.jpg, lps-bridge2-t1-strip.jpg (8 pictures a second).

## What the frames show
- B1: feet stay planted (feet x 396 in every picture). The syringe is not behind her back at the start: it appears low at her far side, needle pointing sideways, then swings up to shoulder height, barrel vertical, needle up, orange plunger, near-hand finger on the barrel, ending in the lps-A pose. Eyes close for about 2 of 8 sampled pictures mid-clip despite "no blinking". Motion is continuous (no doubled pictures).
- B2: near hand leaves the barrel and ends on her hip; deep lunge; syringe swings up then thrusts level, needle forward, orange plunger, clear barrel; brows down and lips pressed at the end. The feet slide right by about 50 px (396 to 446 of 768) between pictures 4 and 7, because lps-B stands about 72 px right of lps-A in the keyframes (feet x-centre 432 vs 360). Eyes close in about 1 of 8 sampled pictures. The syringe looks grey-barrelled in one mid picture. No doubled pictures.
- Not done: no Bria, no retry, no second seed.

## Bridge 1 retry t2 (deedeekf3, Tom GO in chat 12-11 18:49)
Tom's QA: bridge 2 t1 PASS (locked, no retry); bridge 1 t1 FAIL (syringe appeared low at her far thigh with a ghost smudge on frame 1, eyes shut mid-swing). One prompt-only retry with Tom's prompt, same keyframes and settings, seed 1. fal request 01a26828-2816-78f2-9dac-cbabcf258605, $0.0736 (ledger for the move now $0.21), file art/raw/clips/lps-bridge1-stand-A-t2.mp4, strip claude/studio/lps-bridge1-t2-strip.jpg (11 of 22 pictures).
Seen: 768x1344, 22 pictures. The syringe no longer appears low at her thigh: her far arm goes behind her hip (pictures 3 to 5), an open hand comes out blurred (picture 12), then the syringe is in the hand at shoulder height, needle up, orange plunger, near-hand finger on the barrel, ending in the lps-A pose. Her eyes are shut or nearly shut in about the first 12 pictures, then open for the last 10: the eyes problem was NOT fixed. Feet stay planted. No Bria, no further retry.
