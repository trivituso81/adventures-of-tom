# Mystery Blind-Box Unbox: bridge plan and quote (gracekf1w, 2026-12-10)

Card c-gracekf1. Grace, Squishy Collector, Skill 4, 7.0 s. Data: `claude/studio/bbu-bridges.json` (prompts and exact inputs). Keyframes: `claude/studio/bbu-keyframes-prep.md`. Quoted at $0.2592. **Raw bridges made 12-10 21:05 on Tom's Go (gracekf1x), $0.2767 booked at delivered length; not matted.**

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked to the prepped keyframes, one pass per bridge.

## Timeline (7.0 s)

| Seconds | Part | Source | Cost |
| --- | --- | --- | --- |
| 0.0 to 0.6 | Bridge 1: the box comes out from behind her back up beside her cheek in the bangle hand while the far hand rises to wave at shoulder height | bbu1, standing to bbu-A, 0.92 s clip at about 1.53x | $0.0736 |
| 0.6 to 2.0 | Hold bbu-A; line "Hi guys! Unboxing time!" from 0.7 s for 1.3 s | bbu-A / bbu-Aopen mouth swap, voice Ivy | free (voice not recorded yet) |
| 2.0 to 2.4 | Bridge 2: both hands bring the box to her chest and tear the top open, flaps bent back, open top tipped toward the monsters; burst at 2.4 s | bbu2, bbu-A to bbu-B, 0.92 s clip at about 2.3x | $0.0736 |
| 2.4 to 5.6 | Hold bbu-B; spinning fan of bbu-prop-holocard from the box opening over the monster row; one golden card flips to the family member with the least Pep | bbu-B still plus game-drawn cards | free |
| 5.6 to 7.0 | Bridge 3: the box goes behind her back, both arms come down to her sides | bbu3, bbu-B to standing, asked at 1.4 s so it plays at 1.0x | $0.112 |

Decisions (mine): bridges 1 and 2 ask the model's minimum 0.92 s because their windows (0.6 s and 0.4 s) are shorter than it can make, so they are sped up. Bridge 2 at about 2.3x is the fastest of the three; it is the hard one to judge before the clip exists. Bridge 3 is asked at its 1.4 s window so its two-step motion plays at real speed.

## Quote (exact)

| Item | Price |
| --- | --- |
| Bridge 1, 0.92 s at $0.08 a second | $0.0736 |
| Bridge 2, 0.92 s | $0.0736 |
| Bridge 3, 1.4 s | $0.112 |
| **3 unique bridges (fal estimate_cost, confidence exact, list price)** | **$0.2592** |
| Worst case if billed on delivered length (up to 0.7 s longer each: 1.62, 1.62, 2.1 s) | $0.4272 |
| Spent on this move so far (ledger `claude/studio/fal-spend.json`) | $0.00 |

Each paid bridge becomes a row in `claude/studio/fal-spend.json` right after it is sent (`python3 tools/polish/spend.py add mystery_blind_box_unbox ...`). `spend.py` prints ALERT, and the reply says so first, if the move passes $2 total. The three bridges bring it to about $0.26.

## Prompts

Physical motion words only, zero left or right words (bangle hand, far hand, toward the viewer, toward the monsters), zero emotion metaphors. Full text in `bbu-bridges.json`.

## After the Go

Make the three bridges once each, book the real cost, save the raw clips and send them for Tom's look. Bria matting is quoted and run only after he approves the raw bridges.

## Raw bridges (gracekf1x, 2026-12-10)

Made once each on Tom's Go (approved up to $0.43), seed 1, 768P, prompt expansion off. Delivered 0.917 s (22 pictures), 0.917 s (22) and 1.625 s (39) at 24 fps. Billed at delivered length: $0.0733 + $0.0733 + $0.13 = $0.2767 (ledger rows $0.07, $0.07, $0.13; move total $0.27, under the $2 alert). Files: `art/raw/clips/bbu-bridge1-idle-A-t1.mp4`, `bbu-bridge2-A-B-t1.mp4`, `bbu-bridge3-B-idle-t1.mp4`. Contact sheets: `claude/studio/bbu-bridge1-sheet.jpg`, `-2-`, `-3-`.

| Bridge | What the frames show | Verdict |
| --- | --- | --- |
| 1 standing to bbu-A | Standing pictures 0 to 3; the box appears low at her near hip in picture 4 (not out from behind her back, as in bbp and csp bridge 1); pictures 5 to 7 the box is a shapeless lilac blob and in 7 floats just off the hand; a proper cube with the question mark is by her cheek from 8 and the far hand waves from 8; bbu-A reached by 9 and held to 21; eyes shut in a smile 4 to 8; feet row 1157 to 1159 | Usable. The flaw is the blob in pictures 5 to 7, about 0.12 s on screen at 1.53x. |
| 2 bbu-A to bbu-B | Starts on bbu-A (wave); box up over her mouth 2 to 3; box at her chest, closed, 4 to 13 with several repeated pictures (a stutter); the top opens and the flaps bend back 14 to 17; open box tipped toward the monsters with the open happy mouth 17 to 21 on bbu-B; one box, no duplicate; eyes shut 3, 4 and 11 to 13; feet row 1158 to 1159 | Passes. The tear is the last third of the clip, so at 2.3x it reads as a quick snap; a free trim of the closed-box hold would give the tear more of the 0.4 s. |
| 3 bbu-B to standing | Starts on bbu-B; the box slides down and tilts 1 to 9; carried low along her far leg 10 to 17 and out of sight behind the hip by 19; hand on hip 19 to 24 with eyes shut in a smile; both arms hang at her sides, hands empty, from 26; standing held 26 to 38 (0.54 s); feet row 1157 to 1158 | Passes. Free trim of the standing hold fits the 1.4 s window at 1.0x. |

Measured: each first and last picture matches its keyframe (outline overlap 0.958 to 0.965, the same as the keyframes' own resize baseline); feet drift 1 to 2 px.

Next: Tom's look (t-bbubridge-look). The Bria matte is quoted only after he approves, and run only after his Go.

## Tom's look and the Bria quote (gracekf1z, 2026-12-10 21:20)

Tom (21:14): "All 3 bbu raw bridges pass visual QA. Keep Bridge 1 as-is (no retry needed for the brief 0.12 s box rotation). Please quote Bria matting for all 3 bridges and wait for my Go before spending."

| Item | Quote |
| --- | --- |
| Endpoint | `bria/video/background-removal`, $0.14 per second (unit price; fal gives no total estimate), whole clip, transparent, WebM VP9, no audio |
| Seconds | 0.917 + 0.917 + 1.625 = 3.459 s |
| Cost | $0.13 + $0.13 + $0.23 = **$0.484** (ledger rows by cent). Move total after: $0.754, under the $2 alert |
| Run | Nothing is run until Tom's Go |

Free trims Tom asked for, applied at bake after matting (frame numbers from my read of the raw frames at 24 fps, to be confirmed on the matted frames):
- Bridge 1: keep frames 0 to 11 (about 0.50 s), drop the static bbu-A hold; spread over 0.0 to 0.6 s.
- Bridge 2: drop the closed-box hold (frames about 5 to 12) and the trailing hold; keep the chest drop and rip (about 0.54 to 0.67 s, frames 13 to 16 and the open settle) so it fills 2.0 to 2.4 s into the burst.
- Bridge 3: keep frames 0 to 24 (about 1.05 s), drop the standing hold; spread over 5.6 to 7.0 s.
