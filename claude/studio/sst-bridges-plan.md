# Safety-Scissor Trim bridges (sst), 2026-12-11

Card c-sstbridge1. Tom (07:54) authorized up to $0.52 fal. Run 1: four H3 Max passes (minimax/h3-max/image-to-video, 768P, seed 1, expansion off, 0.92 s, first and last frame locked), $0.2944. Tom's QA (07:59): bridges 1, 2 and 4 PASS and are kept as t1; bridge 3 FAIL (scissors crossed her nose and mouth, frames 8 to 12). Retry of bridge 3 only, seed 2, his prompt word for word, $0.0736 (`sst-bridge3-B-C-t2.mp4`, strip `sst-bridge3-t2-strip.jpg`). Total spent on the bridges $0.368 of the $0.52. Records and request ids: `sst-bridges.json`. Sheet of run 1: `sst-bridges-raw-sheet.jpg`.

| Bridge | Window | Kept clip | Status |
|---|---|---|---|
| 1 gca-idle to sst-A | 0.0 to 0.5 s | sst-bridge1-stand-A-t1.mp4 | Tom PASS |
| 2 sst-A to sst-B | 0.5 to 1.7 s (three snips, forward and back) | sst-bridge2-A-B-t1.mp4 | Tom PASS |
| 3 sst-B to sst-C | 1.8 to 2.2 s | sst-bridge3-B-C-t2.mp4 | t2 waits on Tom |
| 4 sst-C to gca-idle | 4.0 to 5.0 s | sst-bridge4-C-stand-t1.mp4 | Tom PASS |

Bria matte quote (not run): four video mattes $0.1833 (worst $0.20 if each is billed as a full second), four stills (sst-A, sst-B, sst-C, sst-Copen) $0.072, total $0.2553.

Workflow rule (Tom 12-11): Gemini generates every keyframe and prop still; Claude never runs fal image generation (nano-banana-pro/edit). Claude does prep, alignment, fal video bridges, Bria matting and Battle 3 wiring.
