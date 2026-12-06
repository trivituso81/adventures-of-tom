# Victory pilot: Tom, Arms Folded (plan, 2026-12-05, victoryswap1)

Card that wrote it: c-victoryswap. Card that runs it: c-victory-pilot (waits on Tom's Go on t-victory-stances). Sheet: `claude/studio/beats/victory-tom.json`. Process: `claude/animation-studio.md` sections 3, 5, 6 and 7 (the API route: a studio card, price first, two taps a step). Nothing on this page has been paid for.

Why: Tom (12-05 23:05): "move all the current victory animations into the level up animations, they are better suited for it. then we should just redo all the victory animations to be generic proud stances for each character". The old victory videos become the level-up videos (card c-levelup-swap); every person gets a new victory video: one move from the idle into a proud stance, held.

## Price first

| Step (one studio tap each) | Jobs | Booked estimate | Most it can cost |
|---|---|---|---|
| Pictures | 1 stance picture, a Nano Banana 2.1 edit of `art/raw/stage/studio-tom-idle-grey.png` | $0.04 | $0.04 |
| Clips | 1 H3 Max clip, idle anchor to the stance picture, 2.0 s | $0.16 | $0.22 (a clip may run about 0.7 s long) |
| Matte | 1 Bria cut-out | $0.28 | $0.38 |
| **Total** | 3 jobs | **$0.48** | **$0.64**, so the card's cap is **$0.70** |

The other eight cost about $0.52 each on the first try (each needs its own grey idle anchor first, $0.04): about $4.64 for all nine. A redo is a new priced line on the same card, only after Claude has looked at the frames and named the one change; two misses the same way is the stop-loss.

## The body plan (from the sheet)

| Seconds | Plays | Source |
|---|---|---|
| 0 to 1.2 | From the idle, he folds his arms and lifts his chin | the clip |
| 1.2 to 2.0 | He settles into the stance; the game holds the clip's last picture for the rest of the win | the clip |

No prop, no mouth picture (silent), nothing the game draws for it. The first frame meets Tom's idle video (join measured once, 0.95 in outline, rule E30). The last frame is also where his level-up starts from: the level-up sequence plays this clip backward to the idle before his level-up video (card c-levelup-swap), so the backward play is checked too. The Capstone banner uses the victory video's picture (capvictory1), so the banner gets the new stance.

## Hands

Tom faces left and the wristwatch is on his near arm (looked at on the anchor, 12-05). Sheets say near and far; prompts name the visible mark (studio section 3).

| Sheet | Prompt words |
|---|---|
| far hand tucked under the near elbow | "the hand without the wristwatch tucked under the elbow of the wristwatch arm" |
| near hand resting on the far upper arm | "the wristwatch hand resting on the other upper arm" |

## The jobs (written into `data/studio-requests.json` by the pilot session after Tom's Go, never before)

| # | Step | Name | From | To | Words |
|---|---|---|---|---|---|
| 1 | pictures | studio-tom-vic-stance | idle anchor | | Arms folded across his chest: the hand without the wristwatch tucked under the elbow of the wristwatch arm, the wristwatch hand resting on the other upper arm. Chin lifted a little, one brow slightly raised, eyes half closed looking toward the left edge, lips closed in a calm satisfied smile. Legs, feet, clothes and the flat grey background stay exactly as they are, with no shadow. |
| 2 | clips | studio-tom-vic-in | idle anchor | job 1 | Locked camera, flat grey background, silent, feet planted on the same spot. 0.0 to 0.2 s he holds still. 0.2 to 1.2 s he folds his arms across his chest and lifts his chin a little. 1.2 to 2.0 s he settles into the exact final frame and holds still. Mouth closed. Hands empty. |
| 3 | matte | studio-tom-vic-in-m | job 2 | | Transparent, WebM VP9 with alpha, no crop, no audio. |

## Steps

| # | Claude (session c-victory-pilot) | Tom | Paid |
|---|---|---|---|
| 1 | Writes jobs 1 to 3 with `est` and `max` (`studiocheck.estimate`), adds one Tom studio card (ask setup, `studio: {batch, steps: [pictures, clips, matte], cap: 0.7, done_when_made}`), runs `studiogen.py --check`, pushes. | | $0 |
| 2 | | Taps Make the pictures (price first, two taps). | $0.04 |
| 3 | Pulls and checks the picture (studio section 6), one literal line on head, brows, eyes, mouth and each hand, then whether it matches the sheet. | | $0 |
| 4 | | Taps Make the clips. | $0.16 |
| 5 | Extracts every frame, describes them, measures first and last against the pictures, foot row, the join to the idle, the clip played backward. | | $0 |
| 6 | | Taps Cut out the clips. | $0.28 |
| 7 | Bakes it as Tom's `victory` state with `tools/clip-bake/bake_clip.py --key exact` (after c-levelup-swap has moved the old one to `levelup`), pinhole test, records a won fight at 951 x 648 and looks at the frames. Ledger row, docs/CHANGES.md, one Tom watch card. | Watches a win once on the Duo, sideways. | $0 |

Then a batch of three, then the last five, each with its grey anchor first, nothing paid without his taps.
