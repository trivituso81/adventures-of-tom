# Batch 2: Frequent Flier after Tom's reel (12-05)

Cards: t-polish3-pics (pictures, made 12-06 02:11 UTC, $0.56 booked), t-polish4-make (one picture again and five clips), c-polishloop4 (this record, the checks), c-polishloop5 (the clips checked, the last step, wiring). Jobs: `data/studio-requests.json` batch-02. Process: claude/animation-studio.md sections 5 to 7, claude/studio/polish-loop.md.

## Pictures (jobs 1 to 14, Nano Banana 2.1 edit, 1K, seed 1)

Pulled with `studiogen.py --pull --out tools/shots/polish/batch-02`. Every picture came back 768x1376 (the locked 9:16).

**Fit (Tom's six, free).** `python3 -I tools/clip-bake/studio_fit.py pose <raw> art/raw/stage/studio-tom-idle-grey.png <out>` (new, polishloop4): scaled by 1280/1376, centred on 720x1280 #808080, shift search found 0,0 for all three poses, feet row 1102 (anchor 1102); rows 900 and below are the anchor's pixels exactly; above, only the changed region is new; background flat 128 where it touches the edge. The talk pictures: `studio_fit.py talk`, the base picture with only a feathered mouth box from the talk picture (boxes: shrug 264 497 409 599, smug 271 498 391 598, mic 285 501 385 600); 0 pixels differ outside the box. Filed as `art/raw/stage/studio-tom-{bb-shrug,bb-shrugtalk,bb-smug,bb-smugtalk,fc-mic,fc-mictalk}.png`.

**Props** are kept as made (`art/raw/stage/studio-prop-{redsuitcase,hoteldoor,dndhanger,gatedesk,stampprint}.png`); the cut-out is made by `bake_stage.py` when they are wired. Their backgrounds are not pure magenta (the suitcase and staircase pictures kept a pinkish red of their source, about 235,39,129): a key that reads the corner colour (`flat`, `flatkey`) is needed, not the exact magenta key.

**Critic** (a fresh general-purpose agent, brief and pages in `tools/shots/polish/batch-02/critic/`, card `card-filled.json`; it described each picture before reading its prompt):

| # | Picture | Score | What it saw, in short |
|---|---|---|---|
| 1 | shrug | 8 | Sheepish guilty shrug, worried brows, sideways glance, crooked smile; same Tom. |
| 2 | shrug, mouth open | 9 | Only the mouth differs. |
| 3 | smug | 7 | Half-lidded eyes and closed smirk read smug; the raised brow barely shows. |
| 4 | smug, mouth open | 9 | Only the mouth differs. |
| 5 | microphone | 8 | Black handheld microphone in the near hand at the mouth, both brows up, no crossed arms; the resting hand is at hip height (the desk will sit there). |
| 6 | microphone, mouth open | 9 | Only the mouth differs. |
| 7 | red suitcase | 7 | Whole solid red hard-shell case; the background is the source's pinkish red, not #FF00FF. |
| 8 | hotel door | 8 | Classic dark wood panel door, brass lever, number plate. |
| 9 | DO NOT DISTURB hanger | 7 | The classic red hanger with hole and slit; flatter, more like a vector graphic than the painted look. |
| 10 | gate agent desk | 7 | A counter with a screen and desk microphone, not a podium; reads a little like a generic check-in counter. |
| 11 | rubber stamp | 9 | One red ink, uneven, speckled, tilted. |
| 12 | staircase, landed | 7 | A normal airplane staircase with a red carpet; drawn more like a technical line drawing. |
| 13 | staircase, folded up | 2 | The same picture as 12 (0.6 percent of pixels differ): the model ignored "folded up". |
| 14 | Tom getting out of the car | 2 | Tall 9:16, the car larger and cropped at both ends: it cannot be the last frame of a clip whose first frame is the wide whole car. |

**What was done about the two that failed (one change each):**

| # | Change | Paid |
|---|---|---|
| 13 | Made free from picture 12 (the critic's own fix): picture 12 keyed by its corner colour and put on pure #FF00FF, both frames widened to 840x1376 (72 px on the left), and the folded frame is the same pixels tipped up 15 degrees on the staircase's front end (pivot at its lower left), so the clip shows the staircase swing down onto its rear wheels. `art/raw/stage/studio-clip-airstairs-up.png` and `-down.png`. | $0 |
| 14 | Job 14 at rev 2: the picture job names its own aspect, 3:2 (new: `aspect` on a picture job, one of fal's ratios, `studiocheck.ASPECTS`; tested in `studiogen_test.py`), the car source is the clip's own first frame (`studio-clip-car-open.png`), and the man is the aviator picture of the next part (`studio-tom-mmt-A-t2.png`) so the hand-off to his step-out part keeps the sunglasses. | $0.04 |

**The car frames (free).** The three car pictures of the move are keyed (`bake_stage` magentafill) and put on one 1248x832 canvas of pure #FF00FF: `studio-clip-car-open.png` (the open-door picture as it is), `studio-clip-car-side.png` (the side picture scaled 1.234 across and 1.213 up so its front, rear, roof and wheels sit exactly on the open-door car), `studio-clip-car-far.png` (the three-quarter front picture at 0.32, far away at the upper right).

## Clips (jobs 15 to 19, H3 Max, 768P, seed 1, first and last frame on two different pictures)

| # | Clip | First, last | Asked | Background | Cut-out |
|---|---|---|---|---|---|
| 15 | shrug up (played backward to come down) | idle grey, shrug | 1.5 s | grey | Bria (next card) |
| 16 | microphone up (played backward at the end) | idle grey, microphone | 1.5 s | grey | Bria (next card) |
| 17 | car arrives and skids to a stop side-on | car far, car side | 2.0 s | magenta | free key (`bake_stage --kind obj`) |
| 18 | rear door swings open | car side, car open | 1.0 s | magenta | free key |
| 19 | staircase slams down onto its wheels | staircase tipped up, landed | 1.5 s | magenta | free key |

**12-05 19:17:** Tom tapped the picture step (job 14 rev 2 made, $0.04; a fresh critic scored it 8: the car unchanged in size and place, Tom in aviators stepping out) and then I did this, which closed t-polish4-make before its clips ran. The clips moved to t-polish4-clips with job 20 added: Tom getting out of the car, from `studio-clip-car-open.png` to `studio-clip-car-tomout.png` (the picture scaled as one piece to 1248x832), 1.5 s, magenta, cut out free. Six clips about $0.72, at most $1.08, cap $1.10.

First plan: $0.64 with the picture, at most $0.94 (a clip may run 0.7 s longer), cap $0.95 on t-polish4-make. Still to come on c-polishloop5's card: Tom getting out of the car (car open to job 14 rev 2) once that picture passes, and the Bria cut-outs of 15 and 16 once those clips pass.

## Wired free (polishloop4, before the clips)

Baked with `bake_stage.py` (`--tag polishloop4`), each cropped to its solid pixels first where the flood key left a faint band (desk, hanger, stamp: the `-crop.png` sources):

| Asset | From | Key | Size | Where |
|---|---|---|---|---|
| tom/hoteldoor, tom/hoteldoorm | job 8, and the same mirrored with its number plate put back the right way round | flat | 1.15 of Tom | Suite Door Slide's two doors (left mirrored, the levers meet at the seam) and the door on a redirected hit |
| tom/dndhanger | job 9 | flatkey | 0.4 | drops onto the left door's lever at 3.55 s, swings, rides out with the door |
| tom/gatedesk | job 10 | flatkey | 0.56 (counter top at his waist) | Flight Canceled, mover layer (behind Rose and Deedee) |
| tom/stampprint | job 11 | flatkey | 0.9 | Flight Canceled's stamp on the monsters |
| tom/redsuitcase | job 7 | flatkey | 0.75 | Baggage Blockade's pile, in place of the HEAVY roller |

Purged: `tom/suitedoor`, `tom/podium`, `tom/noflying`, `tom/bagred` (their baked files and script tags; the Art Library sources in `art/raw/stage/` stay).

## Clips checked (polishloop5)

Pulled with `studiogen.py --pull`, every frame extracted (`tools/shots/polish/batch-02/clips/`), measured and looked at with 3x crops, then scored by a fresh critic on one contact sheet (`tools/shots/polish/batch-02/clipcritic/`, card `card-filled.json`).

| # | Clip | Made | Critic | Verdict |
|---|---|---|---|---|
| 15 | shrug up | 1.625 s, feet steady | 7 | passes; Bria cut-out is job 24 (t-polish5-fix) |
| 16 | microphone up | 1.625 s | 4 | the microphone appears out of nothing at his hip and bends while rising; job 21 makes a first picture with it in his hand at his side |
| 17 | car arrives | 2.33 s | 4 | the paint turns hatched and the TOM card pops in (the far and side pictures are two styles); job 22 makes the far car from the side car |
| 18 | rear door opens | 1.625 s | 5 | the door turns bronze while shut; the open door repainted black free (`studio-clip-car-openb.png`, `-tomoutb.png`) |
| 19 | staircase lands | 1.625 s | 7 | passes |
| 20 | Tom gets out | 1.625 s | 6 | he fades in out of the empty seat; job 23 seats him behind the open door, as the door clip's last and his clip's first picture |

The clips of 16, 17, 18 and 20 are written again (rev 2) after jobs 21 to 23 pass a critic; then the microphone's cut-out.

## Wired (polishloop5, from the clips as made)

| Asset | From | Key | Size | Where |
|---|---|---|---|---|
| tom/carclip | clips 17 (every 2nd frame to 32), 18 (10 to 26) and 20 (6 to 30, and 38) on one canvas, 42 pictures (`art/raw/stage/tom-carclip.mp4`) | magentafill | 0.88 of Tom (Tom getting out is 0.88 of his own height; his own clip takes over behind a flash) | Million Miler Perk: arrives 0.86 to 2.20 s, door 3.85 to 4.25 s, Tom out 4.30 to 5.00 s, the empty open car from 5.02 s |
| tom/stairsclip | clip 19 mirrored (frames 0, 4 to 22, 30, 38), 13 pictures | magentaholes (the body-clip key, small enclosed holes refilled) | 1.45 | slides in tipped up from 2.6 s, swings down, wheels on the monsters' floor line at 3.6 s |
| tom_zob_smug | jobs 3 and 4, cut out free from the flat grey (the background is exactly 128, the jeans are not) | exact | Tom's clip size | Baggage Blockade's counter: the two stills on See? This is why I pack extra. |

Purged: `tom/porsche`, `tom/porschefront`, `tom/porscheopen`, `tom/airstairs`, and again `tom/podium`, `tom/noflying`, `tom/bagred` (the art-bake Action had baked them back at 03:50 UTC because their Art Library entries were still approved; the six entries are removed from `data/art-prompts.json` so it cannot happen again; the sources in `art/raw/` stay).

## Tom's notes of 21:17 (polishloop5c)

| Thing | Change |
|---|---|
| Suite doors | `tom/suitedoor` (the Art Library picture of 12-04) restored byte for byte from git; `tom/hoteldoor`, `tom/hoteldoorm` purged (sources stay in art/raw). Job 8's hotel door is no longer used. |
| Rubber stamp | `tom/stampprint` purged: Flight Canceled has no stamp (rule E52). Job 11 is no longer used. |
| Getting out of the car | Free end picture `studio-clip-car-tomstand.png`: `studio-clip-car-openb.png` with Tom's step-out clip's first picture (`studio-tom-mmt-A-t2.png`, cut from the flat grey) pasted standing at the open door, 1/0.83 of the car's height (so with the car drawn at h 1.0 Tom is his own size and the car is as big as today). Clip 20 rev 2 goes from job 23 (Tom seated) to it; job 23's size reference is now this picture. |

## Round 5 after Tom's notes (polishloop5d, 2026-12-06)

t-polish5-fix (jobs 21 to 24) had not been tapped: jobs 21 to 24 are not made, so the pictures, the four rev 2 clips, the microphone cut-out and the car rebake wait. Suite Door Slide r5 STOP (lowest 3, L9) and Overweight Bag Bash r5 STOP (lowest 3, L8 and L9); details in claude/studio/polish-loop.md section 10 and the two logs.

