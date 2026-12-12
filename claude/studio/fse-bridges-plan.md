# Five-Six-Seven-Eight!: bridge plan and quote (fsekf1, 2026-12-11)

Card c-fsekf1. Grace, Stage Performer, Skill 1 (`five_six_seven_eight`, code fse), 5.0 s, 0 prop files. Data: `claude/studio/fse-bridges.json` (also `art/raw/keyframes/grace-stage-performer/fse-bridges.json`; prompts and exact inputs). Keyframes: `claude/studio/fse-keyframes-prep.md`. **Quote only. Nothing is spent until Tom taps Go on t-fsebridge-go.**

Endpoint `minimax/h3-max/image-to-video`: 768P, seed 1, prompt expansion off, first and last frame locked, one pass per bridge, physical motion words only. A script check found zero "left" or "right" in the prompts and none of the feeling words I listed.

## Timeline (5.0 s)

| Seconds | Part | Source | Cost |
| --- | --- | --- | --- |
| 0.0 to 0.45 | Her existing run video brings her to the monster | existing, free | free |
| 0.45 to 0.7 | Bridge 1: gpf-idle to fse-A, both hands rise in front of her chest, palms facing each other | fse1, 0.92 s clip at about 3.7x | $0.0736 |
| 0.7 to 1.8 | Bridge 2: fse-A to fse-B, both hands clap together at chest height; played forward, back, forward, back, forward: claps at 0.9, 1.3, 1.7 s (a pass is 0.2 s) | fse2, one clip reused forward and back, trimmed to the clap at the bake | $0.0736 |
| 0.7 to 2.2 | Line "Five, six, seven, EIGHT!" (ElevenLabs Ivy) from 0.7 s for 1.5 s: one word per clap (0.9, 1.3, 1.7 s), fse-B / fse-Bopen swapped on each count word, EIGHT at 2.2 s on the kick (fse-C is already open) | stills, free (the line is a voice take, not recorded) | free |
| 1.8 to 2.2 | Bridge 3: fse-B to fse-C, far leg swings straight up and forward to chest height while both arms open straight out to her sides at shoulder height; contact at 2.2 s | fse3, 0.92 s clip at about 2.3x | $0.0736 |
| 2.2 | Hit: the game draws the painted hit burst | engine, free | free |
| 2.2 to 3.0 | Hold fse-C; the game swaps the turn bar with the next monster | stills, free | free |
| 3.0 to 3.9 | Bridge 4: fse-C to gpf-idle, kicked leg lowers to standing, both arms lower to her sides | fse4, 0.92 s clip at about 1.0x | $0.0736 |
| 3.9 to 4.0 | Standing | gpf-idle, free | free |
| 4.0 to 4.4 | Her existing run video takes her home | existing, free | free |
| 4.4 to 5.0 | Standing at home | gpf-idle, free | free |

Props: none. The game draws the painted hit burst and the turn-bar swap; no prop file is made.

## Quote

| Item | Price |
| --- | --- |
| 4 bridges at the model's 0.92 s minimum, $0.08 a video second (fal estimate_cost on 12-11, 4 requests, confidence exact, list price before discounts) | **$0.2944** ($0.0736 each) |
| Worst case if billed on delivered length (up to 1.62 s each; estimate_cost, exact) | $0.5184 |
| Spent on this move so far (ledger) | $0.00 |
| Bria matting (4 video mattes, plus stills A, B, Bopen, C), only after Tom has looked at the raw bridges | not re-priced; about $0.26 by the jhc and ovs numbers (about $0.046 a bridge video at $0.05 a second, $0.018 a still) |

Each paid bridge becomes a row in `claude/studio/fal-spend.json` right after it is sent (`python3 tools/polish/spend.py add five_six_seven_eight ...`); an ALERT prints above $2.

## Is the standing anchor or an idle video wired?

* **The still is wired and enough for the bridges.** `art/raw/keyframes/grace-stage-performer/gpf-idle.png` already exists (from jhc, pixel-identical to the anchor you attached after the standard prep) and is the first frame of bridge 1 and the last frame of bridge 4, as in jhc.
* **No performer idle video exists.** `data/clips/` has the everyday-clothes `grace-idle` and the Craft Artist `grace_ca_idle` (the only vibe idle, set in `B3C_VIBE_STATE`), nothing for Stage Performer. The bridges do not need one. When the move is wired, the stills before and after it show gpf-idle, and the existing run video (everyday clothes) carries her in and out, exactly as jhc plans. A looping leotard idle for the whole Vibe is a separate wiring question; say if you want it.

## Risks to know before Go

| Risk | Evidence | What I would do |
| --- | --- | --- |
| Bridge 2: a pass of 0.2 s is short. A 0.92 s clip played whole would need 4.6x, over the 4x limit | arithmetic on the windows | The clap occupies only part of the clip; trim to open hands to contact at the bake (free). If the clap fills the clip, stop and report before any retry. |
| Bridge 3 is a one-leg kick: the model may turn her to face the camera, lift the wrong foot, kick above chest height or add a limb | the sst and ovs bridges had limbs misbehave mid-motion; jhc bridge 2 had a hair mass over her | Run once. If it breaks, stop and report, no second seed on my own. |
| Closed eyes mid-motion on 2 of 3 jhc bridges (not asked for) | jhc raw look | Noted, not prompted around; Tom's eye decides. |
| fse-A shows teeth where the brief says closed mouth | seen in the frame | Not redrawn. |

## Decisions (mine)

* All four bridges ask the 0.92 s minimum and are sped or trimmed to their windows; the fastest is bridge 1 at about 3.7x.
* The prompts name her leotard, shorts and ponytail once and nothing else about her. Both hands act together, so no prompt names one hand; the kick names legs by near and far (the brief's words), and says "forward" for the way she faces.
* One pass per bridge, no extra seeds, no Bria until you have looked at the raw clips.

## Run 1 result (2026-12-11, Tom's Go on t-fsebridge-go)

Four requests, one each, seed 1, 0.92 s asked, delivered 768x1344, 22 frames, 24 fps (0.917 s). No retry, no second seed, no Bria. Booked: 4 rows in `claude/studio/fal-spend.json` (the tool rounds a row to the cent: $0.28 logged; list price 4 x $0.0736 = $0.2944). Files: `art/raw/clips/fse-bridge{1-stand-A,2-A-B,3-B-C,4-C-stand}-t1.mp4`; contact sheets `claude/studio/fse-bridge-<n>-t1-sheet.jpg` (all 22 frames, the locked first and last picture beneath); hands zoom of bridge 2 `claude/studio/fse-bridge2-clap-zoom.jpg`.

| Bridge | What the frames show (Claude's look; Tom's eye decides) | Bake plan (free) |
| --- | --- | --- |
| 1 stand to A | Arms swing out and up in a wide arc, eyes shut frames 4 to 8, hands meet at the chest by frame 10, hold to 21. Ends on fse-A's pose, palms touching. | Use frames 0 to 10 into the 0.25 s window, about 1.7x. |
| 2 A to B | Palms meet at frame 5 (0.21 s), open at 8, meet at 11, hold. The clap does not fill the clip, so the stop condition did not trigger. Small motion. | Frames 0 to 5 at about 1x per 0.2 s pass; reversed copy for the back pass. |
| 3 B to C | Kick holds: near leg planted, far leg up and forward, arms out, no extra limb, faces the viewer's left. Not asked for: a knee dip with eyes shut before the kick. | Frames 0 to 13 into the 0.4 s window, about 1.45x. |
| 4 C to stand | Leg lowers, knee dip (eyes shut frames 7 to 12), arms lower, standing from frame 13, ends on the idle pose. | Frames 0 to 14 into the 0.9 s window, about 0.65x, then hold the last frame. |

First and last frame closeness to the locked pictures is the same on all four (mean difference about 14 grey levels, about 5,500 to 6,000 differing figure pixels, the size of the 768x1344 re-encode against the 720x1280 pictures), so no clip is an outlier. Eyes shut mid-motion on 1, 3 and 4 (as on jhc), not prompted around.

Bria v3 quote for later, not run: four video mattes 4 x 0.917 s x $0.05 = about $0.18, plus four stills (A, B, Bopen, C) about $0.07 at the earlier still rate; about $0.25 in all.


## Matted, baked and wired (fsekf3, 12-11)

Tom 10:40: bridges OK, matte all four up to $0.25; bake timing: bridge 1 frames 0 to 10 into 0.25 s, bridge 2 frames 0 to 5 at about 1x per 0.2 s pass with a reversed copy for the back passes, bridge 3 frames 0 to 13 into 0.4 s, bridge 4 frames 0 to 14 at about 1x then the settled picture held.

| Step | What was done | Spend |
| --- | --- | --- |
| Trim | The four raw clips cut for free to Tom's ranges (11, 6, 14, 15 pictures = 1.917 s) so Bria bills only those seconds; kept as art/raw/keyframes/grace-stage-performer/bridges/fse<n>-<from>-<to>.mp4 | $0 |
| Matte | bria/video/background-removal/v3, one request per trim, no warnings: 01a2666b-06f0 (bridge 1), 06f2 (2), 06b6 (3), 06ee (4); results kept as fse<n>-<from>-<to>-matte.webm | $0.0958 at list ($0.05 a second), $0.12 as booked (rounded to the cent per row) |
| Stills | None cut out. Whole clips plus four stills would have been $0.2553, over the cap; every hold is a matted bridge picture | $0 |
| Total for the move | Bridges $0.28 + mattes $0.12 | $0.40 booked (below the $2 alert) |

Decode and check: tools/clip-bake/studio_matte.py repaired holes (219, 0, 22 and 0 pixels filled), the keyed frames were looked at on a contact sheet: no grey halo, ponytail, hands and both slippers whole, the kicked foot not cut at any frame. Baked by tools/clip-bake/fse_bake.py: grace_fse_stand (11 pictures), _clap (6), _clapo (the same six with fse-Bopen's mouth pasted on by mouthpaste.py, scores 0.95 to 0.97), _holdb (3) and _holdbo, _kick (14), _holdc (8 copies of picture 13), _land (15), _holdi (5 copies of picture 14).

Timeline (tools/polish/fse_wire.py; the file's header has it by the second): run in 0 to 0.45, stand 0.45 to 0.70, five clap passes 0.70 to 1.70 (the palms meet at 0.9, 1.3, 1.7), B held to 1.80, kick to 2.20, C held 2.20 to 3.00 with the hit at 2.2, landing 3.00 to 3.625, settled picture held to 4.10, run home 4.10 to 4.50, standing hold to 5.00.

Deviations from the bake notes, in order of size: (1) the run home starts at 4.1 s, not 4.0, because `tailSec` is capped at 0.5 s, so the settled picture is held 0.475 s instead of about 0.28 s (the blink stays quick: the landing clip itself plays at 1x); (2) the count-word mouth swap is on the clap passes and B held only: the kick is a closed-eye dip and the mouth opens by itself from its picture 9, so EIGHT (1.95 to 2.2 s) shows the open mouth only from about 2.1 s; (3) C is held 0.8 s with the mouth open (a look item).

Tests: python3 -I tools/movebench/fse_test.py (hit at 2.2 s with freeze, ding, squash, shake, punch-in and the painted burst; claps tick at 0.9, 1.3, 1.7; parts add to 5.000 s; talk copies match their clips; line wired, no recording), node tools/b3-sim.js check (6,333 checks, the swap by up to 25 ticks is covered), python3 tools/smoke.py. Recorded at 951x648 once the move was final (tools/shots/polish/five_six_seven_eight/r2, big fight in real time at 49 frames a second; the trio fight played the move but failed the real-time check on this sandbox's two cores in three tries, stall 0.14 s and 0.22 s, so it is not kept as evidence). No critic round was run (the builder never scores it). No Ivy recording and no ElevenLabs spend: the line is in data/lines.js and the computer voice reads it until Tom's voice batch.

## Fixes after Tom's first watch (fsekf4, 12-11 11:20)

Tom's Something is wrong on t-fsewatch: burst on the monster's hat, EIGHT mouth late. Fixed free: burst on `stand_feet` (dx -38, dy -34, h .6); `reachTall` px -20 on a tall monster (Grace 20 px farther back); `grace_fse_kicko` (open mouth on kick pictures 0 to 9) as the kick's talk. Critic round 1: FIX, lowest 0 (no recording), pace 5, outfit pop 4 and 5 (pink run clips against purple kick clips); handed to Tom on t-fselock. Spend $0 (move total still $0.40).
