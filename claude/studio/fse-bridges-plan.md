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
