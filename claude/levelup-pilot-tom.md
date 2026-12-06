# Level-up pilot: Tom, Brush It Off (plan, 2026-12-05, levelupbeats1)

Card that wrote it: c-levelup-beats. Card that runs it: c-levelup-pilot (waits on Tom's Go on t-levelup-beats). Beat sheet: `claude/studio/beats/levelup-tom.json`. Process: `claude/animation-studio.md` sections 3, 5, 6 and 7 (the API route, a studio card, price first, two taps a step). Nothing on this page has been paid for.

## Price first

| Step (one studio tap each) | Jobs | Booked estimate | Most it can cost |
|---|---|---|---|
| Pictures | 1 peak picture, a Nano Banana 2.1 edit of `art/raw/stage/studio-tom-idle-grey.png` | $0.04 | $0.04 |
| Clips | 2 H3 Max clips: out 2.2 s, back 1.5 s (made about 1.625 s) | $0.31 | $0.41 (each clip may run about 0.7 s long) |
| Matte | 2 Bria cut-outs, one per passed clip | $0.54 | $0.71 |
| **Total** | 5 jobs | **$0.89** | **$1.16**, so the card's cap is **$1.20** |

A redo of any one job is a new priced line on the same card, only after Claude has looked at the frames and named the one change (two misses the same way is the stop-loss). The other eight people cost about $0.82 to $1.01 each on the first try (each also needs its own grey idle anchor, $0.04): about $8.21 for all nine.

## The body plan (from the sheet, 3.5 s on screen)

| Seconds | Plays | Source | Speed |
|---|---|---|---|
| 0 to 2.2 | Clip out: idle anchor to the peak picture. The brush (0 to 1.3), then the clip's own settle into the unbothered pose (1.3 to 2.2, the payoff). | job 2 | 1.0 (trim to 2.2 s if it runs long) |
| 2.2 to 3.5 | Clip back: peak picture to the idle anchor. | job 3 | about 1.25 (1.625 s made, 1.3 s shown; under the 4x limit) |

No hold picture, no mouth picture (silent), no prop, nothing the game draws for this move: the glow, sparkles and rings, the Lv step and the jingle belong to the level-up sequence of card c-levelup1. Joins: the first frame of clip out and the last frame of clip back are the idle anchor, and both meet Tom's idle video; the pilot measures that join (0.95 in outline, rule E30) once and writes it in the ledger (studio section 8).

## Hands

From the anchor (looked at 12-05): Tom faces left, the wristwatch is on his near arm. Move files say `near` and `far`; prompts name the visible mark (studio section 3: "hand nearer the viewer" raised the wrong arm, a visible mark did not).

| Sheet | Prompt words |
|---|---|
| far hand brushes the near shoulder | "the arm without the wristwatch", "the shoulder on the wristwatch side" |
| near hand stays at his side | "the wristwatch arm hangs relaxed at his side" |

## The jobs (written into `data/studio-requests.json` by the pilot session after Tom's Go, never before)

| # | Step | Name | From | To | Words (physical only, as the studio file says) |
|---|---|---|---|---|---|
| 1 | pictures | studio-tom-lvl-peak | idle anchor | | The arm without the wristwatch bent across his chest, its fingertips resting lightly on top of the shoulder on the wristwatch side. The wristwatch arm hangs relaxed at his side. Chin lifted a little, one brow raised, eyes half closed looking toward the left edge, lips closed in a dry half smile. Legs, feet, clothes and the flat grey background stay exactly as they are, with no shadow. |
| 2 | clips | studio-tom-lvl-out | idle anchor | job 1 | Locked camera, flat grey background, silent, feet planted on the same spot. 0.0 to 0.2 s he holds still. 0.2 to 1.3 s the arm without the wristwatch rises across his chest and brushes the top of the opposite shoulder twice with the backs of the fingers, the wristwatch arm stays at his side. 1.3 to 2.2 s he settles into the exact final frame and holds still. Mouth closed. Hands empty. |
| 3 | clips | studio-tom-lvl-back | job 1 | idle anchor | Same opening. 0.0 to 0.2 s he holds still. 0.2 to 1.2 s the arm without the wristwatch lowers to his side and his chin comes level. 1.2 to 1.5 s he settles into the exact final frame and holds still. Mouth closed. Hands empty. |
| 4 | matte | studio-tom-lvl-out-m | job 2 | | Transparent, WebM VP9 with alpha, no crop, no audio. |
| 5 | matte | studio-tom-lvl-back-m | job 3 | | Same. |

## Steps

| # | Claude (session c-levelup-pilot) | Tom | Paid |
|---|---|---|---|
| 1 | Writes jobs 1 to 5 with `est` and `max` (`studiocheck.estimate`), adds one Tom studio card (ask setup, `studio: {batch, steps: [pictures, clips, matte], cap: 1.2, done_when_made}`), runs `studiogen.py --check`, pushes. | | $0 |
| 2 | | Taps Make the pictures (price shown first, two taps). | $0.04 |
| 3 | `studiogen.py --pull`, fits and checks the picture (studio section 6: size, grey, foot row within 1 px of the anchor, nothing changed outside the arm and face), one literal line on head, brows, eyes, mouth and each hand, then whether it matches the sheet. | | $0 |
| 4 | | Taps Make the clips. | $0.31 |
| 5 | Extracts every frame, describes start, quarters, peak and end with 3x crops of face and hands, measures first and last frames against the pictures, foot row, the join to the idle. | | $0 |
| 6 | | Taps Cut out the clips. | $0.54 |
| 7 | Decodes, repairs only enclosed holes, keeps the raw matte beside it, writes #FF00FF frames, bakes with `tools/clip-bake/bake_clip.py --key exact` as Tom's `levelup` state, pinhole test. | | $0 |
| 8 | Wires it to the `levelup` state from c-levelup1 (if that card has not shipped, bakes and waits on it), records a real win with a Tom level-up at 951 x 648 and looks at the frames: idle in, brush, hold, idle out, no jump, ends with the jingle. Ledger row, docs/CHANGES.md, one Tom watch card. | Watches it once on the Duo, sideways. | $0 |

Then the batch of three, then the last five, each with its grey anchor first, nothing paid without his taps.
