# Mystery Blind-Box Unbox: bridge plan and quote (gracekf1w, 2026-12-10)

Card c-gracekf1. Grace, Squishy Collector, Skill 4, 7.0 s. Data: `claude/studio/bbu-bridges.json` (prompts and exact inputs). Keyframes: `claude/studio/bbu-keyframes-prep.md`. **Quoted only. Nothing has been sent to fal and nothing is spent.**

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
