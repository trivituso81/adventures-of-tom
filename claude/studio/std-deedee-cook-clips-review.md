# Deedee Home Cook raw H3 Max clips: QA review (2026-12-11)

Card c-stdanim-deedee-cook, GO card t-stdanim-deedee-cook-go. 15 requests to minimax/h3-max/image-to-video, 768P, seed 1, prompt expansion off, first and last frame locked, one pass, no retries. All 15 completed. Saved as art/raw/clips/std-deedee-cook-<code>-t1.mp4 (768x1344). Job ids: std-deedee-cook-jobs.json. Bria v3 held, $0.00.

| clip | asked s | delivered s | first-frame overlap | last-frame overlap |
|---|---|---|---|---|
| idle | 4.0 | 4.46 | 0.96 | 0.96 |
| guard | 1.0 | 1.62 | 0.96 | 0.96 |
| guardidle | 4.0 | 4.46 | 0.96 | 0.96 |
| hit | 0.92 | 0.92 | 0.96 | 0.95 |
| dodge | 0.92 | 0.92 | 0.96 | 0.95 |
| ko1 | 1.4 | 1.62 | 0.96 | 0.96 |
| ko2 | 1.4 | 1.62 | 0.96 | 0.95 |
| victory | 2.0 | 2.33 | 0.96 | 0.96 |
| levelup | 1.4 | 1.62 | 0.96 | 0.96 |
| runstart | 0.92 | 0.92 | 0.96 | 0.95 |
| runab | 0.92 | 0.92 | 0.95 | 0.96 |
| runba | 0.92 | 0.92 | 0.96 | 0.95 |
| give | 1.0 | 1.62 | 0.96 | 0.96 |
| cast | 1.0 | 1.62 | 0.96 | 0.96 |
| tired | 4.0 | 4.46 | 0.96 | 0.96 |

Delivered 30.04 s (asked 25.8). Overlap is outline IoU of the video's first and last frame against the keyframe sent (1.00 identical; Rose Cozy precedent 0.95 to 0.96). Every clip is 0.95 to 0.96.

## By eye (7 frames per clip)

Face, hair, rose top, floral apron and tan pants hold in all 15. No clip leaves the person.

| clip | what the frames show | flag |
|---|---|---|
| idle | breath and one blink, loops to start | none |
| guard | arm swings wide at frame 3, then crosses into the guard; a faint lighter rectangle shows on the grey around frame 3 | watch: rectangle, may matter for Bria |
| guardidle | arms stay crossed, one blink | none |
| hit | snap back, mouth open, arms out, ends flinching | none |
| dodge | knees bend, small smile, both arms out for balance | none |
| ko1 | figure rises taller at frame 3 before dropping onto one knee; ends kneeling, head bowed | watch: pre-kneel rise, faint rectangle at frame 3 |
| ko2 | kneeling to sitting, legs out, head down, ends sitting | none |
| victory | hands come together under the chin, broad smile, holds | none |
| levelup | both fists lift to shoulder height, grin | none |
| runstart | leans in and breaks into a run; apron tie trails | runstart: check mid-stride size against idle |
| runab | alternating strides, in place | runab: stride phase should be checked in motion |
| runba | alternating strides, in place | runba: same, and runba must join runab at runa |
| give | far arm extends with open palm, near hand at the waist, hand empty | none |
| cast | only the near hand rises, open, in the last frames; the other hand stays low | watch: prompt asked for both hands |
| tired | slumped, two heavy breaths, one blink | none |

Measurements flag, Tom's eye decides. The reel for Tom's eye is the two labeled sheets sent in the reply.

## Re-run t2 (ko1 and cast, tightened prompts), 2026-12-11

Spend $0.192. cast: both hands now rise and end open, matches cst.png. PASS by eye.
ko1: prompt now says hips sink straight down with no hop, but frame 3 still stands taller than frame 2 before the kneel. Second miss the same way on Home Cook ko1, so no third try. Sheet: std-deedee-cook-qa-rerun.png.
