# gsp bridges, run 1 (Grace, Good-Scrunchie Pirouette, Skill 4, 7.0 s)

Card c-gspkf2, 2026-12-11. Tom said Go on t-gspbridge-go (11:46, cap $0.45) after two text fixes: "black ballet slippers" became "dark purple ballet slippers" in all three prompts, and in gsp3 "her feet stay planted in place" became "her feet step smoothly back apart into her standing stance". Words check re-run: zero "left" or "right", zero emotion words, durations 0.92, 1.0 and 1.4 s, seed 1, prompt expansion disabled, first and last frames locked. Each bridge ran once on `minimax/h3-max/image-to-video` (768P). No retry, no second seed, no Bria.

## Clips

| Bridge | File | First to last | Requested | Delivered | Window | Played at | Quote (exact) | Request id |
|---|---|---|---|---|---|---|---|---|
| gsp1 | `art/raw/clips/gsp-bridge1-stand-A-t1.mp4` | gpf-idle to gsp-A | 0.92 s | 22 frames, 0.917 s | 0.6 s | 1.53x | $0.0736 | 01a266a5-5f27-7f91-a441-28d63cb02e56 |
| gsp2 | `art/raw/clips/gsp-bridge2-A-B-t1.mp4` | gsp-A to gsp-B | 1.0 s | 39 frames, 1.625 s | 1.0 s | 1.63x | $0.08 | 01a266a5-5f27-73b1-85df-1f72009e8e4a |
| gsp3 | `art/raw/clips/gsp-bridge3-B-stand-t1.mp4` | gsp-B to gpf-idle | 1.4 s | 39 frames, 1.625 s | 1.4 s | 1.16x | $0.112 | 01a266a5-5f28-7660-9b65-306b3b19db42 |

All three are 768x1344 at 24 fps (the figure is read at 720x1280 for the checks below). Ledger: $0.26 for the move (`tools/polish/spend.py report`, rounded to cents), quote total $0.2656, cap $0.45, under the $2 alert. Billing is the exact quote; the delivered lengths are longer than requested for gsp2 and gsp3 (the model may run up to 0.7 s long), so the real fal bill may differ from the quote if it bills on delivered length (worst case in the quote was $0.4336).

## What the frames show (sheets: `claude/studio/gsp-bridge-1-stand-A-t1-sheet.jpg`, `gsp-bridge-2-A-B-t1-sheet.jpg`, `gsp-bridge-3-B-stand-t1-sheet.jpg`)

| Check | gsp1 | gsp2 | gsp3 |
|---|---|---|---|
| First picture matches its keyframe | yes (figure, grey and pose) | yes | yes |
| Last picture matches its keyframe | yes: scrunchie in the fist at chest height, same face and pose | yes: feet together, arms open, feet x-centre 344 against gsp-B's 343.5 | yes: standing, feet apart, feet x-centre 369.5, nothing in her hands |
| The motion asked for | hands go behind her back, the scrunchie comes out and up to chest height, once | one full turn on one foot (front, side, back, side, front) in about 0.9 s of the 1.6 s, arms open, feet together, ends facing gsp-B's way | arms lower, scrunchie goes out of view behind her, feet step apart by about frame 19 of 39, then still |
| Second scrunchie or lost scrunchie | none | none, kept in the far hand through the whole turn | none, scrunchie leaves behind her back |
| Hold at the end | still from about frame 13 of 22 | still from about frame 31 of 39 | still from about frame 22 of 39 |

fg-only mean absolute difference to the locked keyframes is 12.4 to 13.4 for all six end pictures (the video grey is 123 against 128, so a general level difference sits inside that number; outline and features match by eye).

## Flags for Tom's look

- **Eyes closed.** From the sheets (every 2nd or 3rd picture, so approximate): gsp1 about frames 5 to 9 of 22; gsp2 for most of the turn, about frames 7 to 28 of 39 (a serene smile with closed eyes while she spins); gsp3 about frames 25 to 34 of 39 (a slow blink while she holds the standing pose). gsp-B's keyframe has her eyes open, looking up. The last pictures have the eyes open as locked.
- **gsp2 timing.** The turn takes about frames 10 to 31 (0.9 s of video); frames 1 to 9 are the wind-up (arms drop, small plie) and 31 to 39 are a held finish. Played into the 1.0 s window the clip runs 1.63x, so the engine can instead trim the held finish and the first frames (free, no new video) to play closer to 1.0x.
- **gsp3 timing.** The arms are down and the feet apart by about frame 19; frames 22 to 39 are a held standing pose with the slow blink. The clip is 1.625 s for a 1.4 s window (1.16x), or it can be trimmed to the movement.
- **gsp1 path.** The scrunchie hand goes behind her back (frames 3 to 5), the scrunchie appears at her hip, swings out to the side (frame 7) and then rises to chest height; no second scrunchie.
- **Canvas.** The model's canvas is 768x1344 (aspect 0.571) against our 720x1280 (0.5625); resizing to 720x1280 for the checks changes the figure by about 1.6 percent vertically (feet row reads 1103 to 1104 against 1095). The bake handles this the way earlier moves did.
- **Background.** Raw grey is 123, not 128; the matte step takes the figure out, so this is expected before Bria.

## Not done

No Bria matte, no quote for it yet, no trim, no bake, no wiring, no voice. Next card c-gspkf3 quotes the matte after Tom's look.
