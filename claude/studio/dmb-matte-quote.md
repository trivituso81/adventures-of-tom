# Deedee Makes It Better (dmb) Bria matte quote, bake and wiring plan (2026-12-11, card c-deedeekf1)

Quote only. Nothing paid, Bria spend $0.00. Waits for Tom's GO (card t-dmb-matte-go). All four bridges passed raw QA (Tom 19:00): bridge 1 and bridge 3 at 18:42, bridges 2a and 2b at 19:00.

## What Bria runs on: the trimmed moving segments, cut free by the tool first

A matte of a trimmed clip is a different request from the whole clip, so the tool cuts the frames and sends the trimmed file. Two trims are Tom's (19:00), two are mine, read from the per-picture change (mean pixel difference to the clip's last picture, face and body area):

| Bridge | Clip | Pictures sent | Raw seconds | Window on screen | Speed | Who set the trim |
|---|---|---|---|---|---|---|
| 1 idle to A | `dmb-bridge1-idle-A-t1.mp4` | 1 to 16 | 0.667 | 0.0 to 0.5 s | 1.33x | Claude: the hands are still settling until picture 14 (change to the last picture 3.7 at 14, 1.9 at 15, 1.3 at 16), then it is a hold |
| 2a A to M | `dmb-bridge2a-A-M-t1.mp4` | 1 to 12 | 0.500 | 2.70 to 3.05 s | 1.43x | Tom |
| 2b M to B | `dmb-bridge2b-M-B-t1.mp4` | 1 to 11 | 0.458 | 3.05 to 3.35 s | 1.53x | Tom |
| 3 B to idle | `dmb-bridge3-B-idle-t1.mp4` | 1 to 15 | 0.625 | 4.40 to 5.00 s | 1.04x | Claude: change to the last picture 1.9 at 14 and 1.2 at 15, then a hold |

All four speeds are well under the 2.3x ceiling. If Tom wants different trims for 1 or 3, say so with the GO. The held stretches are not lost: the game holds dmb-A, dmb-B and the standing picture as stills there.

## The quote (list prices, fal get_pricing 12-11: v3 $0.05 a second, background remove $0.018 a picture)

| Item | Basis | Cost |
|---|---|---|
| Bridge 1, 16 pictures (0.667 s) | bria/video/background-removal/v3 | $0.0333 |
| Bridge 2a, 12 pictures (0.500 s) | same | $0.0250 |
| Bridge 2b, 11 pictures (0.458 s) | same | $0.0229 |
| Bridge 3, 15 pictures (0.625 s) | same | $0.0313 |
| Video subtotal (2.25 s) | | $0.1125 |
| Stills: dmb-A, dmb-Aopen, dmb-B, dmb-prop-bandage | fal-ai/bria/background/remove, 4 x $0.018 | $0.0720 |
| **Total at list price** | | **$0.1845** |
| Cap if each clip is billed as a whole second | 4 x $0.05 + $0.072 | $0.272, ask for **$0.28** |

- Not run through Bria: dmb-M (it is only the join of 2a and 2b, never held or played alone), the standing picture (already matted in the game).
- Replaces the $0.39 I quoted on 12-11 for whole clips at the v1 rate. v3 only; v1 is not to be used. Whole untrimmed clips would be $0.1833 for video (about $0.26 in all).
- The video endpoint has no price estimate tool, so the fal bill is not read back; each run is logged as a row in `claude/studio/fal-spend.json` at list price. dmb so far: $0.4416. With the matte at list: about $0.6261, under the $2 alert.
- Not included: voice, a retry of any bridge or matte, any second seed.

## Planned bake (free, after the matte; pattern of `tools/clip-bake/bst_bake.py`, new `tools/clip-bake/dmb_bake.py`)

1. Download the four mattes and four stills; check the real frames (no halo, no clipped hand or hair, first and last pictures still on their keyframes).
2. Bake each trimmed bridge into the game's packed clip format and the stills into stage pictures: `b1`, `b2a`, `b2b`, `b3`; holds `holda` (dmb-A and dmb-Aopen for the mouth swap), `holdb` (dmb-B) and the standing picture; the bandage as a stage object (`dmb-prop-bandage`).
3. Check every join by outline overlap (the rule is 0.95 or better): standing to b1, b1 to holda, holda to b2a, b2a to b2b (the dmb-M join), b2b to holdb, holdb to b3, b3 to standing. A join below 0.95 is reported, not hidden.

## Planned wiring (free; `tools/polish/dmb_wire.py`, writes `data/moves/move-deedee-makes-it-better.json`)

| Time | What plays |
|---|---|
| 0.0 to 0.5 s | b1 at 1.33x: standing to both hands on her hips |
| 0.5 to 2.6 s | holda: the line "Registered nut, reporting. Let me see that." from 0.5 s, A and A-open swapped by the engine while it plays, ending closed |
| 2.6 to 2.7 s | holda, closed |
| 2.70 to 3.05 s | b2a at 1.43x: near hand rises to under her lips |
| 3.05 to 3.35 s | b2b at 1.53x: palm lowers flat under her chin |
| 3.35 s | the bandage leaves the palm, drawn by the game (`hand` point on the palm, `release` mark at 3.35 s) |
| 3.35 to 4.20 s | the bandage flies in a high arc above the family to the chosen member (`fly` step, `hand` to `target`); holdb held |
| 4.20 to 4.80 s | lands small on the arm or shoulder, never over the face; heal glow and cleared debuffs on the target (`timing.contact` at 4.2 s); All Better shows when something was cleared; then it fades |
| 4.40 to 5.00 s | b3 at 1.04x: arms come down to her sides, ends on the standing picture |

Checks before it reaches you: recorded in real time at 951 x 648 in a real fight (one big monster, three small), measured, scored by a separate agent per `claude/studio/polish-loop.md`; the animatic checks (stand-ins) pass first. No painted pose in battle, no breathing in code.

Two things this plan does NOT do without a separate tap from Tom: the voice of the line (paid, ElevenLabs) and any extra video. If the line already has a baked voice for Deedee the say step uses it; otherwise the move plays silent until Tom taps Generate on the voice card.
