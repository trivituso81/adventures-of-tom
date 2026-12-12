# Standard battle animations: keyframe and video prompts (stdanim1, 2026-12-10; Path B 3-Vibe Mega-Batch, stdanimpathb, 2026-12-11; v2.0 three-tier routing, pipev2, 2026-12-11; Tier 1 locked on Turbo, tier1turbo1, 2026-12-11)

Card c-stdanim1. Tom (12-10 23:51): "animation creation prompts for each of the following idle, guard, guard idle, getting hit, dodge, knocked out, battle victory, level up, running in, give, cast and any other common animations i missed".

## v2.0 at a glance (pipev2, card c-pipev2, Tom 2026-12-11)

Tom (12-11 19:57): "upgrade our pipeline to v2.0 ... Replace the 45-clip Bria-default ($10.70/char) rule with v2.0 3-Tier routing". This file is Path B v2.0. Where it differs from Path B v1.0 (commit 0368478) it wins. The 12 keyframes, the opposite-stride runb wording and the five guardrails are unchanged.

pipev2fix1 (card c-pipev2fix1, Tom 12-11 21:09): the cut-out is a three-stage ladder (section 5), Tier 0 is approved (his ruling is quoted under the routing table), and these rules are mandatory for every session (CLAUDE.md, "Animation pipeline 2.0").

tier1turbo1 (card c-tier1turbo1, Tom 12-11 22:46): the bake-off passed ("Gate 5 visual audit PASSED (all 3 Turbo pairs matched or beat H3 Max on literal frames)"), so Tier 1 is H3 Max Turbo now, and it is wider than the bake-off's four states: guard and cast move to it, and so does the first pass of a custom move's bridge. `tools/studio/fal_dispatch.py` routes and refuses by this table.

route3lock1 (card c-route3lock1, Tom 12-12 00:55): after his watch of the Tier 0 reel the routing changed. Tier 0 keeps the dodge (one crisp picture) and two clips played backward (guard_out, runstop); the hit and the level up are Tier 1 bridges again and ko2 is a Tier 2 bridge. A Vibe is 14 bridges, 13 for Tom. The tables below are the new ones.

| What | v1.0 (0368478) | v2.0 |
|---|---|---|
| Videos per Vibe | 15 on H3 Max, 25.8 s asked | 14 bridges (13 for a Vibe of Tom, who has no level up), each asked at exactly 0.92 s; the dodge costs nothing (Tier 0) |
| Routing | one endpoint for everything | Tier 0, $0.00: the dodge as one picture, and two clips played backward. Tier 1 H3 Max Turbo, $0.04 a second (8 states, and a custom bridge's first pass). Tier 2 H3 Max, $0.08 a second (6 states, and one fallback for a custom bridge that failed Tier 1 QA) |
| Length | 0.92 to 4 s asked | 0.92 s always (the least the endpoints make). The game slows a clip, never below 0.55x |
| Bridge prompts | 40 to 70 words, with lists of what not to do | 40 words or fewer, positive geometry only, no left or right |
| Cut-out | Bria v3 on every clip that passed, $0.05 a second | A three-stage ladder: Stage 0 local, $0.00. Stage 1 the hosted BiRefNet, about $0.002 a clip, only for a clip whose Stage 0 cut-out fails the QA gate. Stage 2 Bria v3 only for a clip whose Stage 1 cut-out fails too |
| QA | outline overlap, anchor, bounds, drift, then the eye | six deterministic checks, then the eye |
| Quote | one for clips, a second for Bria | ONE ceiling: bridges, plus Stage 1 on every clip, plus Stage 2 on at most 15% of the clips |
| Spend safety | balance read before a batch | one run per picture pair, caps, locks, balance leases, a sharded ledger, a WIP cap |
| Price of a 3-Vibe kit | about $10.70 | ceiling $2.8590 (bridges $2.2080) |

The tools are in `tools/studio/`. Tom's prompt named `scripts/`; the repo test `tools/partsflow_purge_test.py` forbids that folder and the old art factory's QA file name, so the gate is `preexec_gate_v2.py` and nothing is in `scripts/`.

| Tool | What it does | Test |
|---|---|---|
| `tools/studio/local_matte_v2.py` | the Stage 0 cut-out, $0.00, and the same protections again on a Stage 1 mask | `python3 -I tools/studio/local_matte_test.py` |
| `tools/studio/preexec_gate_v2.py` | the QA gate (six checks, the decision at each step of the matting ladder, one telemetry row a clip) | `python3 -I tools/studio/preexec_gate_test.py` |
| `tools/studio/fal_dispatch.py` | the one door for every paid fal request | `python3 -I tools/studio/fal_dispatch_test.py` |
| `tools/studio/compile_ledger.py` | adds up the ledger under `art/ledger/` | the same test |
| `tools/studio/std_prompts_test.py` | this file, `std-prompts/` and `prompts.json` say the same thing | itself |
| `tools/studio/bake_tier0.py` | bakes a Vibe's Tier 0 dodge picture from its keyframe, $0.00 | `python3 -I tools/tier0_test.py` |
| `tools/studio/ko_join.py` | finds the pictures a baked knock-out clip holds where ko1 meets ko2, so the game skips them (`B3C_KO_JOIN`), $0.00 | `python3 -I tools/studio/ko_join.py --check` |

## How it works (the Animation Studio method, claude/animation-studio.md)

| Step | Who | Tool | Rule |
|---|---|---|---|
| Keyframes | Tom (his own since 12-10, keyframe-brief.md) | Nano Banana 2.1 edit, attach the person's grey idle `art/raw/stage/studio-<who>-idle-grey.png` | 720 x 1280 PNG, flat #808080. Same prompts for every person; the attached picture carries who it is. |
| Quote and locks | Claude | `tools/studio/fal_dispatch.py plan`, then `reserve` after Tom's go | One ceiling quote for the whole person. One run per picture pair. Section 2 of Path B. |
| Videos | Claude after Tom's go | Tier 1 `minimax/h3-max-turbo/image-to-video`, Tier 2 `minimax/h3-max/image-to-video`, as the dispatcher routes them; 768P, prompt expansion off, seed 1, first and last frame locked | One action per clip, asked at 0.92 s. |
| Cut-out | Claude | Stage 0 `tools/studio/local_matte_v2.py`, $0.00 | Stage 1 `fal-ai/birefnet/v2/video`, about $0.002 a clip, then Stage 2 `bria/video/background-removal/v3`, $0.05 a second, each only on the gate's say and only through the dispatcher. |
| QA | Claude | `tools/studio/preexec_gate_v2.py` | Six checks on every clip before Tom sees anything. Section 3 of Path B. |
| Bake and wire | Claude | `tools/clip-bake/bake_clip.py --key exact --step 1`, then `std-prompts/wiring-template.json` | Replaces the person's old clip for that state only after Tom says swap. |

## Fixed specs (every set, every Vibe)

| Spec | Value |
|---|---|
| Frame | 9:16, 720 x 1280 PNG keyframes, flat mid-grey #808080 to every edge |
| Standing anchor | every keyframe's feet row and feet x-centre within +/- 6 px of the person's (or Vibe's) grey idle anchor; a picture outside is shifted whole (never redrawn) before any clip is paid |
| Bridges | 768P, seed 1, prompt expansion off, first and last frame locked on the two keyframes, one action per clip. Tier 2 `minimax/h3-max/image-to-video`, Tier 1 `minimax/h3-max-turbo/image-to-video` |
| Quantum | every bridge is asked at exactly 0.92 s (`duration` 0.92, the least both endpoints make): 22 pictures at 24 a second. The length is in `duration` only, not in the prompt |
| Slow-down floor | the game may play a clip at 0.55x at the slowest (1.67 s for one pass). A loop then holds its standing picture |
| Bridge prompts | 40 words or fewer; positive geometry (say where things are, never a list of what must not happen); no "left" or "right" |
| Directions | never "left" or "right" in any prompt: near (closest to the viewer) and far (farthest from the viewer), or foreground and background |
| Matte | Stage 0 local and free on every clip; Stage 1 the hosted `fal-ai/birefnet/v2/video` at about $0.002 a clip only when Stage 0 fails the gate's matte checks; Stage 2 `bria/video/background-removal/v3` at $0.05 a second only when Stage 1 fails them too, inside the 15% allowance of the quote |

Upload keyframes to `art/raw/keyframes/standard/<who>/<code>.png` (for example `art/raw/keyframes/standard/tom/grd.png`). `idle` means the grey idle picture itself.

Grey idle pictures exist for Tom, Grace, Rose, Deedee, Boppy, TNB and Olivia. Amy, Justin, Bobby and Ilan need one first. Nara is a dog: these prompts are for people.

## Keyframes (12 per person)

| Code | Animation | Prompt file |
|---|---|---|
| grd | Guard | `std-prompts/key-grd.txt` |
| hit | Getting hit | `std-prompts/key-hit.txt` |
| ddg | Dodge | `std-prompts/key-ddg.txt` |
| koa | Knocked out, part 1 (kneel) | `std-prompts/key-koa.txt` |
| kob | Knocked out, part 2 (down) | `std-prompts/key-kob.txt` |
| vic | Victory | `std-prompts/key-vic.txt` |
| lvl | Level up | `std-prompts/key-lvl.txt` |
| runa | Run, stride A | `std-prompts/key-runa.txt` |
| runb | Run, stride B | `std-prompts/key-runb.txt` |
| giv | Give | `std-prompts/key-giv.txt` |
| cst | Cast | `std-prompts/key-cst.txt` |
| trd | Tired (low health) | `std-prompts/key-trd.txt` |

**Run keyframes use foreground and background limbs (stdanim2, 2026-12-11).** Nano Banana Pro drew both run strides with the same arm and leg order, so the two frames read as one pose. Runa and runb now say which limb is in front by depth, never by left or right: runa has the foreground arm back behind the hip (shirt clear), the background arm forward at chest height and the foreground leg striding forward over the front of the background leg; runb has the foreground arm swung far forward across the chest covering part of the shirt graphic, the background arm tucked out of sight, the foreground leg kicked back and the background leg striding forward. The two strides therefore swap which arm and leg is in front. Rose Cozy (12-11) confirmed the fix for a left-facing character that drew runb as a copy of runa: drop "running in place" and say counter-rotated shoulders, the near arm bent across the front of the torso at the zipper line and the far arm tucked behind the back (`key-runb.txt` now says it).

v2.0 uses all 12 keyframes. ddg is shown as a picture by the game (Tier 0). hit, kob and lvl are the last picture of a bridge again (Tom 12-12 00:55, after his watch).

## Three-tier routing: the 15 states (v2.0)

| State | Tier | Pictures | Asked | Price | Speed in the game | What the player sees | Prompt file |
|---|---|---|---|---|---|---|---|
| idle | 2 | idle to idle | 0.92 s | $0.0736 | 0.55x | One breath in 1.67 s, then the standing picture held 2.33 s: a 4.0 s loop (tools/idle_loop.py, --seq). | `std-prompts/vid-idle.txt` |
| guard | 1 | idle to grd | 0.92 s | $0.0368 | 0.92x | The rise in 1.0 s. Lowering the guard is this clip played backward at 1.25x (0.73 s, Tier 0). | `std-prompts/vid-guard.txt` |
| guardidle | 1 | grd to grd | 0.92 s | $0.0368 | 0.55x | One breath in 1.67 s, then the guard picture held 2.33 s: a 4.0 s loop while the guard is up. | `std-prompts/vid-guardidle.txt` |
| hit | 1 | idle to hit | 0.92 s | $0.0368 | 1x | The flinch in 0.92 s, then the idle video again. | `std-prompts/vid-hit.txt` |
| dodge | 0 | ddg | none | $0.00 | | ONE picture and Canvas: the frame the dodge starts the dodge keyframe replaces the idle video, whole and opaque (no cross-fade, no ghost); it lunges 26 px to the side in 0.12 s, holds 0.35 s, comes home in 0.45 s, and the idle video is back the frame it is home. 0.92 s in all. | none |
| ko1 | 2 | idle to koa | 0.92 s | $0.0736 | 0.66x | The kneel in 1.4 s. Then ko2, with no hold between the two. | `std-prompts/vid-ko1.txt` |
| ko2 | 2 | koa to kob | 0.92 s | $0.0736 | 0.66x | The fall to the floor in 1.4 s, baked after ko1 as ONE knock-out clip. The game skips the pictures held where the two meet (`B3C_KO_JOIN`) and holds the last picture. Getting up is the clip backward. | `std-prompts/vid-ko2.txt` |
| victory | 1 | idle to vic | 0.92 s | $0.0368 | 0.76x | Settles in 1.2 s; the game holds the last picture for the rest of the win. | `std-prompts/vid-victory.txt` |
| levelup | 1 | idle to lvl | 0.92 s | $0.0368 | 0.55x | The cheer in 1.67 s, played in the person's turn of the level-up sequence inside the glow the game draws. Skipped for Tom: his own level-up video stays. | `std-prompts/vid-levelup.txt` |
| runstart | 2 | idle to runa | 0.92 s | $0.0736 | 1x | 0.92 s. Stopping (runstop, Tier 0) is this clip played backward (free). | `std-prompts/vid-runstart.txt` |
| runab | 2 | runa to runb | 0.92 s | $0.0736 | 1x | 0.92 s. With the next clip, loops while the game moves the body in. | `std-prompts/vid-runab.txt` |
| runba | 2 | runb to runa | 0.92 s | $0.0736 | 1x | 0.92 s. Escape is the same loop mirrored by the game (free). | `std-prompts/vid-runba.txt` |
| give | 1 | idle to giv | 0.92 s | $0.0368 | 0.92x | The reach in 1.0 s. The game draws the item. Played backward to stand again (free). | `std-prompts/vid-give.txt` |
| cast | 1 | idle to cst | 0.92 s | $0.0368 | 0.92x | The thrust in 1.0 s. The game draws the effect. Played backward to stand again (free). | `std-prompts/vid-cast.txt` |
| tired | 1 | trd to trd | 0.92 s | $0.0368 | 0.55x | One heavy breath in 1.67 s, then the tired picture held 2.33 s: a 4.0 s loop. It needs a low-health state wired. | `std-prompts/vid-tired.txt` |

Per Vibe: 6 Tier 2 bridges ($0.4416) and 8 Tier 1 bridges ($0.2944), $0.7360 in all. A Vibe of Tom has no level up: 13 bridges, $0.6992. Lowering the guard (guard_out) and stopping a run (runstop) are Tier 0 too: the guard and runstart clips played backward.

**The routing is locked (Tom, 2026-12-12 00:55, card c-route3lock1, after his watch of the Tier 0 reel).** His words: "Tier 0 ($0.00): guard_out (reversed guard), runstop (reversed runstart), ddg (crisp 1-frame cut still + lateral lunge, zero alpha crossfade). Tier 1 Turbo ($0.04/s h3-max-turbo 768P, 0.92s): guard, guardidle, hit, vic, lvl (levelup, skipped for Tom), giv, cst, trd, plus default first pass for 0.92s upper-body/prop custom bridges. Tier 2 H3 Max ($0.08/s h3-max 768P, 0.92s): ko1, ko2, runstart, runab, runba, idle, plus single-shot fallback for a failed custom bridge (separate quote + GO)." It replaces his routing of 12-11 22:46 (card t-pipev2-turbo-verdict, after the bake-off: "Gate 5 visual audit PASSED (all 3 Turbo pairs matched or beat H3 Max on literal frames)"), in which the hit, ko2 and the level up were Tier 0 stills. After the reel he took them back out: they are video again.

| Tier | Endpoint | Standard states | Custom (named) moves |
|---|---|---|---|
| 0 | none, $0.00 | guard_out (the guard clip backward), runstop (the runstart clip backward), dodge (one picture, hard cuts, a lateral lunge) | |
| 1 | `minimax/h3-max-turbo/image-to-video`, $0.0368 a bridge | guard, guardidle, hit, victory, levelup (not for Tom), give, cast, tired | the first pass of every 0.92 s bridge |
| 2 | `minimax/h3-max/image-to-video`, $0.0736 a bridge | ko1, ko2, runstart, runab, runba, idle | ONE fallback for a bridge whose Tier 1 clip failed QA |

Two calls made where his words leave room, each the smallest reading. **"Skipped for Tom"**: a Vibe of Tom has no level-up bridge (his own level-up video stays), and the dispatcher refuses one whose clip code starts `tom_`. A **whole-body custom bridge** (a run, a jump, a fall) takes the same path as an upper-body one, Turbo first. **runstop** is not a clip of its own: the game plays runstart backward. No kit has its runstart wired yet, so nothing plays a run stop today.

**The dispatcher enforces it.** A standard or custom job may leave `endpoint` out and the dispatcher fills it. A standard state asked on the other endpoint is refused, and so is a batch that asks to buy a Tier 0 state or a level up for Tom. For a custom bridge, H3 Max is cleared once and only when the ledger holds the Turbo job of that very picture pair, made, with a FAIL from QA: the gate's FAIL (a fault of the video) or the eye's, recorded with `fal_dispatch.py verdict <job_key> "FAIL (<why>)"`. A cut-out that fails is not a Tier 1 failure; it goes up the matting ladder. The fallback is a job in a batch like any other, with its own quote and Tom's go, and `MAX_SAME_PAIR_RUNS = 1` makes it single-shot. A standard Tier 1 state has no fallback: a new try needs a changed keyframe.

**Tier 0 is approved (Tom, 2026-12-11 21:09, card t-tier0-rule).** His ruling: "The standing rule ('never use painted images for main party characters in battle') bans painterly portraits/illustrations, NOT matte-extracted studio-anchor Nano Banana keyframes on #808080. Tier 0 ($0.00 matte-extracted studio-anchor keyframes + Battle 3 Canvas procedural motion for hit, ddg, ko2, guard_out, and lvl) is APPROVED." That ruling approved five states.

**Narrowed by Tom after his watch (2026-12-12 00:55, card c-tier0fix1).** "Remove hit, ko2, and lvl (levelup) from Tier 0 playback so they always play real bridged video animations. Keep ONLY guard_out (reversed guard), runstop (reversed runstart), and ddg (dodge) in Tier 0." So the one still the game may show in a fight is the person's own dodge keyframe (an edit of the studio grey idle anchor, cut out by `tools/studio/local_matte_v2.py`). The ban on painted portraits and illustrations in a fight stays, and so does everything else in CLAUDE.md "No painted poses in battle": every other state and every named move is video, no cutout rig, no sprite sheet, and a video that misses is never replaced by a still. Lowering the guard and stopping a run are videos played backward.

**Tier 0 is built (tier0std1, narrowed by tier0fix1).** `engine/b3-tier0.js` plays two states. The dodge is ONE picture: the frame the dodge starts it replaces the idle video, whole and opaque; it lunges 26 px to the side in 0.12 s (fast first, slowing), holds 0.35 s, comes home in 0.45 s (slow first, quickening), and the idle video is back the frame it is home. Tom: "completely delete ALL alpha crossfade blending between idle and ddg ... Use crisp 1-frame hard cuts into and out of ddg.png paired with snappy ease-out lateral lunge and crisp ease-in return (zero overlapping semi-transparent pose sprites on top of each other)". One sprite of the person is drawn on every frame. guard_out is the guard video's rise played backward, eased, 1.25 times as fast as the rise plays. runstop has nothing to play until a kit wires its runstart.

**The knock-out is one continuous clip (tier0fix1).** Tom: "chain ko1 (idle -> koa) directly into ko2 (koa -> kob) with ZERO hold/freeze gap between kneeling and collapsing to the floor". The two bridges are baked one after the other, and the first holds the kneel to its end (6 to 9 pictures on the nine kits made so far). `tools/studio/ko_join.py` names the pictures that repeat the one before them and the game skips them (`B3C_KO_JOIN`, `b3cKoJoin`). In every fight, not behind the review switch.

| Step for a kit | How |
|---|---|
| Bake the dodge picture | `python3 -I tools/studio/bake_tier0.py <owner> <owner>_<vibe>_std_t0 --idle <grey idle anchor> --keys <folder with ddg.png>`: the keyframe is cut out by the free Stage 0 and baked with the kit's own `--fig-rows`, so the picture is the same size and stands on the same spot as the videos. $0.00 |
| Wire it | add the clip's script tag to index.html and the Vibe's row to `B3C_TIER0` (data/b3-clips.js): `<vibe id>:{clip:'<owner>_<vibe>_std_t0'}`. The knock-out is one baked clip, ko1 then ko2: run `python3 -I tools/studio/ko_join.py <owner>_<vibe>_std_ko` and add its row to `B3C_KO_JOIN` |
| Check it | `python3 -I tools/tier0_test.py` (in a real fight: the dodge is one opaque sprite on every frame, cut in and out in one frame; the knock-out shows no held picture; zero errors) and `python3 -I tools/video_only_test.py` |

A row with `review: true` plays only while the review switch is on (`&tier0=1` on a reel link, `b3t0Review(true)`). Deedee's Registered Nut is that row today: her dodge video and her guard's own lowering stay in every story fight until Tom says swap.

**Why 0.92 s.** It is the schema minimum of both endpoints, so it is the cheapest clip there is ($0.0736 on H3 Max, $0.0368 on Turbo), and `fal_dispatch.py` refuses a bridge asked at any other length. fal says a clip can come back up to about 0.7 s longer than asked; every 0.92 s request so far came back at 0.917 s (22 pictures). Longer on screen is the game's work: bake every picture (`--step 1`), then slow the clip. At the 0.55x floor a clip still shows 13 pictures a second, above the game's floor of 8 (`B3C_MINPPS`).

## Free from existing clips (no new video)

| Animation | From |
|---|---|
| Lower guard | guard played backward at 1.25x (0.73 s) |
| Get up (Pick-Me-Up) | the knock-out clip (ko1 then ko2) played backward |
| Stop running | runstart played backward |
| Escape | run loop mirrored (`b3cMirror`) |
| Recover from give and cast | each played backward |

Not in this set on purpose: a generic attack (every named move gets its own clips, CLAUDE.md), status poses (asleep, dizzy), talking mouths.

## Path B v2.0: the 3-Vibe Mega-Batch (stdanimpathb, Tom 2026-12-11; v2.0 pipev2, Tom 2026-12-11)

Tom (12-11 19:16): lock in "our Path B 3-Vibe Mega-Batch workflow for all remaining standard battle animation sets". Path B is the default for every person and Vibe still without a set (list at the end). Tom (12-11 19:57) upgraded it to v2.0: sections 2 to 6 below are new, section 1 is as it was.

### 1. Prompt guardrails for the five codes that failed most

Already written into the prompt files in `std-prompts/` and the full text below (12-11). A session that edits one of these prompts keeps its guardrail.

| Code | Where | Guardrail |
|---|---|---|
| runb | keyframe, and the run bridges runstart, runab, runba | Limbs named only by body side and depth (near leg, far leg, near arm, far arm), never left or right. Stride B is the opposite phase of stride A: near leg extended behind with toes down, far leg driven forward with knee bent and foot flat, near arm bent across the front of the torso, far arm bent behind the torso. A clear grey gap between the knees and between the feet; the legs never touch, overlap or cross. Each run bridge adds: the knees and feet stay clearly apart. |
| trd | keyframe | Mild comic exhaustion only: slumped shoulders, heavy-lidded tired eyes, a small sighing frown, natural skin tone. Forbidden: horror or zombie face, hollow or dark eyes, stretched or distorted features. |
| ko1 | bridge | A straight vertical collapse on the spot into the kneel, the head above the hips on the same centre line (upright to slumped). Forbidden: spinning, turning, cartwheeling, falling to the side, arms sweeping across the face. |
| guard | keyframe and bridge | Keyframe: forearms crossed at chest and chin level with a clear grey gap between the hands and the face; nose, mouth and both eyes stay visible; the hands never clip through or cover the face. Bridge (Tom 12-12 00:35, guardfix1): the elbows stay tucked low at rib level, the forearms fold straight inward from the waist across the lower sternum, and the hands stay below collarbone height the whole way, so the mouth and nose are in view on every picture. |
| cast | keyframe and bridge | Channeling hands held forward and out from the torso, below the jawline and clear of the face; fingers never merge into the face. |

Decision (stdanimpathb): Tom's runb sample line ("near leg driven forward, far leg extended behind, near arm bent behind torso, far arm swung forward past chest") is the same limb layout as stride A (`key-runa.txt`: near arm back, far arm forward, near leg forward). Written as given, runb would copy runa and the runab and runba bridges would have nothing to move between, the failure stdanim2 fixed. So runb keeps the swapped phase proven on Rose Cozy, in Tom's body-side wording with his knee and foot separation.

v2.0 note: a guardrail's "Forbidden" list is what QA rejects and what a keyframe prompt may say. A BRIDGE prompt says the same thing as positive geometry (ko1: "the head stays above the hips on one upright centre line, arms low beside the thighs"; guard: "hands strictly below collarbone height throughout the entire motion"; cast: "hands below the jawline and forward of the torso"; the run bridges: "the knees and feet stay clearly apart").

### 2. The dispatcher: quote, locks and balance (replaces the pre-flight balance gate of v1.0)

Every paid fal request goes through `tools/studio/fal_dispatch.py`. It sends nothing and holds no key; it decides whether a request may be sent and records what happened in `art/ledger/` on main, where every session and Action sees it.

| Step | Command | What happens |
|---|---|---|
| 1 | the session writes ONE batch file for the person | 42 bridges (14 a Vibe; for Tom 39, 13 a Vibe), each with its state, its two pictures, 0.92 s, 768P, seed 1 and its prompt. The dispatcher fills the tier and the endpoint |
| 2 | `python3 -I tools/studio/fal_dispatch.py plan <batch.json>` | the ceiling quote and every refusal reason. Nothing is written |
| 3 | Tom's go for that exact ceiling | nothing is paid without it |
| 4 | read the fal balance, then `reserve <batch.json> --session <id> --balance <usd>` | the locks and the lease are pushed, or the batch is refused whole |
| 5 | send each SEND row once; `sent <job_key> --request-id <id>` at once; `complete <job_key> --cost <usd> --out <file>` when the clip is saved | REUSE rows cost $0.00. A RECOVER row is read from fal by its request id and never sent again |
| 6 | after the batch's commit: `telemetry <batch_id> <rows.jsonl>`, then `release --session <id>` | the lease is cleared |

| Guarantee | Rule |
|---|---|
| One run per picture pair | `MAX_SAME_PAIR_RUNS = 1` for (sha256 of the start picture, sha256 of the end picture, endpoint id). A pair that ran is reused at $0.00, whatever its prompt. A new try needs a changed picture, which is a new pair, a new quote and a new go. No blind re-roll |
| Hard caps | $0.16 a clip (its bridge plus its own Stage 1 and Stage 2 matte allowance: $0.0736 + $0.002 + $0.081 = $0.1566 at the worst) and $0.45 a custom move (what the ledger already holds for the move plus the batch). A standard kit has the clip cap only |
| Tier routing | the endpoint of every standard state and of every custom bridge is set by Tom's routing (12-12 00:55). The wrong endpoint, a Tier 0 state in a batch, a level up for Tom, and H3 Max for a custom bridge whose Turbo clip has not failed QA are refused |
| Idempotent | `art/ledger/jobs/<job_key>.json` on origin/main is read before every send: COMPLETED is reused, IN_FLIGHT younger than 15 minutes stops the batch, otherwise an IN_FLIGHT lock is pushed first |
| Balance leases | `art/ledger/leases/<session_id>.json` holds what a session reserved. A batch goes ahead only when live fal balance less the other sessions' active leases is at least the ceiling x 1.10 |
| Sharded logs | spend only in `art/ledger/spend/<YYYYMMDD_HHMMSS>_<session_id>_<move_or_char>.jsonl`, telemetry in `art/ledger/telemetry/<batch_id>.jsonl` (14 fields a clip). Append-only, one file per session and move |
| WIP cap | no new paid quote while 6 custom moves (one Vibe) or one full 3-Vibe standard kit are WIRED_UNSIGNED. The refusal prints the one reel Tom watches |
| The matting ladder | the two paid matte steps are cleared by `escalate --stage 1` and `escalate --stage 2`, with the same job lock, lease and spend shard as a bridge, and paid only from the allowance of the session's own lease. Stage 2 is refused unless the ledger holds a COMPLETED Stage 1 job of the same clip and the gate's report of the Stage 1 cut-out says ESCALATE_BRIA_V3 |

Facts a session needs:

- **The balance.** The fal connector's `check_account_status` says only ready or blocked. The dollar figure comes from the `costs-sync` Action run by hand with `dry_run` true (it reads fal with the repo's admin key, prints it and writes nothing), or from the newest fal row of `balances` in `data/costs.json` less what was spent since.
- **Spend is in the shards only** (Tom 12-11: "write spend exclusively to art/ledger/spend/"; CLAUDE.md "Animation pipeline 2.0"). `complete` books a video or matting request in its shard and nowhere else; no `spend.py add` for it. Pictures keep `tools/polish/spend.py` and `claude/studio/fal-spend.json`. `python3 -I tools/studio/compile_ledger.py` adds both into one total per move and prints ALERT for a move over $2.00 (CLAUDE.md, "Pictures on fal": the reply says so).
- **The WIP count starts with v2.0.** `art/ledger/wip/` is empty on 12-11; watch cards opened before v2.0 stay on the board and are not counted. A kit is counted from `fal_dispatch.py wip wire` to `wip sign --words "<Tom's words>"`. Only Tom's own words sign.
- **The reel link (reellink1, built 12-11).** The dispatcher prints ONE link and the Battle Lab plays it: `battle-lab.html?reel=std_<char>&vibes=<a>,<b>,<c>` for a kit (for each Vibe: the standard states shown one after another, each named in a label over the fighter, then the Vibe's moves, then the next Vibe in a fight of its own) or `battle-lab.html?reel=batch_<id>&moves=<m1>,<m2>,...` for custom moves (exactly those moves, grouped by the Vibe each belongs to). After the last one the fight is the player's. The link carries its own Vibes and moves, so `wip wire --id` of a custom move must be the move's skill id as the game knows it. `&tier0=1` turns the Tier 0 review switch on. `index.html?go=reel&i=<vibe id>` still opens one Vibe's reel.

### 3. QA: the gate, then the watch groups

`python3 -I tools/studio/preexec_gate_v2.py check <clip.mp4> --start <start.png> --end <end.png> --code <code> --batch <id> --cost <usd>` runs checks a to e on one cut-out of a clip. `python3 -I tools/studio/preexec_gate_v2.py ladder <clip.mp4> --start <start.png> --end <end.png> --code <code> [--mask <Stage 1 mask>] [--bria <Stage 2 matte.webm>]` runs the whole matting ladder as far as the results on hand allow and prints the dispatcher command that clears the next paid step. The gate sends nothing. Check f runs after the bake, before the push (`smoke <manifest.json>`).

| Check | Pass | A failure is |
|---|---|---|
| a) Endpoint lock | first frame against the start picture and last frame against the end picture: foreground RMSE 9.0 or less, foot baseline within 4 px | the video (bridge) |
| b) Mass | opaque area of every frame within 82% to 118% of the straight line from first to last; no frame-to-frame jump of 4.0% or more | the video |
| c) Debris and webbing | no floating opaque island of 20 to 400 px outside a named prop zone; every enclosed backdrop gap has mean alpha under 0.15 | debris: the video. Webbing: the matte |
| d) Dual-swatch halo | the cut-out over #0a0a12 and over #f5f0e6: at most 1.5% of the outer 3 px reads as neutral backdrop grey on BOTH swatches (halofix1: a border pixel is residual #808080 only when it is grey over the dark and over the light one). gatefind1: a grey that is the picture's own is not counted: grey Stage 0 itself locks as interior grey (backdrop-coloured in the raw frame but closed in, like see-through glass behind its outline), and a grey of the locked start or end picture's own border (a glass rim, grey shoes), matched by colour. Backdrop the flood reaches is never set aside, so a cut-out made too wide still reads 19% to 46% | the matte |
| e) Face corridor | the eye-nose-mouth box of the start picture is followed through the clip and never covered for 2 frames or more. gatefind1: the NOSE AND MOUTH have a box of their own, placed under the two eyes of the start and end pictures and followed from both: covered when it matches neither picture (under 0.50) and the change came abruptly (it matches the frame before under 0.65), or matches under 0.30 however it came; 2 frames or more fails. A mouth that opens wide arrives smoothly and is not a cover. When no pair of eyes is found (a profile, shut eyes) the box is not placed, the report says so, and `--mouth-box x0,y0,x1,y1` gives it by hand | the video |
| f) Battle 3 smoke | the game loads headless with 0 console errors and 0 missing files; each baked clip's length on screen within 0.15 s of plan; a talking mouth really swaps to its `*open` picture and ends closed | the wiring |

| Verdict | When | What happens |
|---|---|---|
| PASS | no check failed | bake, wire |
| ESCALATE_BIREFNET_V2 (exit 3) | the Stage 0 cut-out failed ONLY matte measures: silhouette erosion above 3.5%, enclosed webbing above 0.15 alpha, boundary chatter above 2.2% or a flicker island under 64 px, halo above 1.5%, an island only the cut-out detached. Or it passed and neural edge refinement was asked for by name (`--request-neural`) | the Stage 1 quote is printed (about $0.002, `fal-ai/birefnet/v2/video`). `fal_dispatch.py escalate --stage 1 --gate-report <report>` clears it from the batch's allowance; the mask comes back, `local_matte_v2.py matte <clip> <outdir> --refine frames:<mask>` runs Stage 0's interior-grey protection and despill again, and the gate runs again on that folder |
| ESCALATE_BRIA_V3 (exit 4) | the Stage 1 cut-out ALSO failed matte measures | the Stage 2 quote is printed (delivered seconds x $0.05). `fal_dispatch.py escalate --stage 2 --gate-report <report>` clears it when the ledger holds the completed Stage 1 job and the 15% allowance has room; past the allowance Tom gets a new quote. Bria v3 is never reached any other way |
| FAIL (bridge) | a, b, debris or e failed | never re-rolled. A changed keyframe makes a new pair; the three-fails rule and the stop-loss count per clip |
| FAIL (matte) | a Stage 2 matte failed the matte measures (there is no Stage 3) | Tom sees the clip with the measure that failed |

**Every guard clip but one fails the nose-and-mouth check (gatefind1 replay, 12-11).** Of the 8 guard clips made so far, 7 put a hand or forearm over the mouth on the way up: both bake-off clips, Deedee Home Cook, Neat Freak and both Registered Nut takes, and Rose Prankster's accepted one (her crossed hands hide her mouth on pictures 11 to 13). Grace Craft Artist's is clean. The clips in the game stay; the gate judges new clips. A failed bridge is never re-rolled.

**Tom's answer (12-12 00:35, card t-guardcross): the prompt changes, the gate does not.** His words: "Keep preexec_gate_v2.py mouth/nose occlusion thresholds STRICT (0.50 match, 0.65 step) for all new v2.0 clips; previously approved clips on main remain grandfathered." So the two numbers stay as they are for every new clip, and the guard clips already in the game stay in the game. The guard bridge prompt is rewritten to his geometry (guardfix1, `std-prompts/vid-guard.txt`): "elbows stay tucked low at rib level as both forearms fold horizontally straight inward from the waist across the lower sternum, keeping both hands strictly below collarbone height throughout the entire motion while chin tucks slightly and knees bend", cut to 40 words with every part of the geometry kept. Two facts for the session that buys the first guard clip with it. No clip has been made with this wording yet, so it is unproven. And the grd keyframe (`key-grd.txt`, not changed) ends with the fists at chin level, either side of the jaw: the last picture is a hard lock and the prompt only steers the way there, so the hands rise the last few centimetres at the end of the clip. If the first new guard clip still fails the nose-and-mouth check, it is not re-rolled (`MAX_SAME_PAIR_RUNS = 1`); the next smallest change is the picture, a grd keyframe with the X at chest height, and that is Tom's call.

How the measures are taken (so a number can be checked by hand): the RMSE is over every pixel that is figure in either picture, 2 px along the outline left out, both blurred 1.2 px first (an H.264 frame is softer than its PNG; unblurred, a locked clip reads 10 to 12). A floating island counts when it is 3 px thick somewhere and lasts 2 frames or is 64 px or more; one that lives a single frame and is smaller is flicker. Chatter is the change of the cut-out between two frames that the figure's own outline did not make. The numbers are in one table, `LIMITS` in the tool; change one only on a replay, and say so in docs/CHANGES.md.

Evidence that changed one number: Tom's 4.0% jump limit fails accepted run, knock-out, hit and dodge clips (4.9% to 10.1% in the Rose Prankster set), because an arm or leg leaving the body adds outline area in one frame with no change of mass. Those codes (hit, dodge, ko1, ko2, runstart, runab, runba) use 12% (`MASS_JUMP_FAST`); every other code keeps 4.0%. The replay table is at the end of this file.

After the gate, Claude still looks at the real frames (7 or more a clip) in this order, and Tom's single watch follows it:

| Watch group | Clips | What happens |
|---|---|---|
| A: look first | ko1, ko2, hit, levelup, cast, guard, runstart, runab, runba, plus any clip the gate flagged | Claude extracts and looks at the frames of every group A clip and writes a verdict per clip |
| B: cleared by the gate | idle, guardidle, victory, give, tired | spot-checked by eye only if the gate flagged it (then it is group A) |

### 4. The Mega-Batch: one handoff per person (default)

| Step | One of each for the whole person |
|---|---|
| Handoff | Tom sends all 3 Vibes' keyframes at once: raw images or 3 zips, unrenamed. Claude identifies each Vibe and code from the pictures. |
| Prep | ONE combined prep commit: all three Vibes' keyframes checked, anchored (+/- 6 px), saved to `art/raw/keyframes/standard/<who>-<vibe>/`, the batch file written. |
| Quote | ONE combined ceiling quote for the 42 bridges: bridges, plus Stage 1 on every clip (42 x $0.002), plus Stage 2 on at most 15% of the clips (7 of 42), through the dispatcher. ONE go from Tom. |
| Clips | one run, each bridge once. |
| Cut-out and QA | Stage 0 on all 33 and the gate on all 33; Stage 1 only on what the gate sends up, then the gate again; Stage 2 only on what fails again, inside the allowance. Release the lease after the last matte step, not before. |
| Ship | ONE combined push to main: bake, the templated wiring of all three Vibes, check f, smoke test, one docs/CHANGES.md heading. `wip wire` the kit. ONE Tom watch card for the person (all three Vibes, one reel), no separate per-move or per-Vibe watch cards. |

Nothing is paid without Tom's go; the stop-loss (two misses the same way) and the three-fails rule still hold per clip. A Vibe whose keyframes are missing from the handoff is named on the prep card and the other two go ahead.

### 5. Matte: the three-stage ladder

| Stage | What | Cost | When |
|---|---|---|---|
| 0 `stage0_local` | `tools/studio/local_matte_v2.py --refine none`: frame hash dedup, four-corner flood fill of #808080 within Delta-E 8 (interior grey locked at alpha 1.0), despill over alpha 0.08 to 0.95 | $0.00 | every clip |
| 1 `stage1_birefnet_v2` | the hosted `fal-ai/birefnet/v2/video` (MIT BiRefNet; model Portrait, mask output on) makes a mask. It goes back through `local_matte_v2.py --refine frames:<mask>`: the flood outline, the interior-grey protection and the despill are Stage 0's own, and the mask decides only the enclosed gaps Stage 0 could not call and the near-backdrop pixels of the 6 px band. Then the gate again | about $0.002 a clip (fal bills $0.000575 a compute second and gives no request estimate, so each run's real cost is what gets booked; a run over $0.006 prints a warning) | ONLY when the Stage 0 cut-out fails a matte check of the gate, or neural edge refinement is asked for by name |
| 2 `stage2_bria_v3` | `bria/video/background-removal/v3` (Transparent, webm_vp9), judged by the same gate with `--matte <matte.webm>` | $0.05 a second delivered | ONLY when the Stage 1 cut-out ALSO fails a matte check. The dispatcher refuses it otherwise |

Never Bria RMBG 3.0 weights (non-commercial). A fault of the video itself (endpoint lock, mass, debris, a covered face) is a FAIL at whatever stage it is seen and is never sent up the ladder. When the mask was only asked for (Stage 0 had passed) and its cut-out fails, the passing Stage 0 cut-out stands: Bria v3 is for a clip both stages failed.

Stage 0 (`python3 -I tools/studio/local_matte_v2.py matte <clip.mp4> <outdir> --keyed`), $0.00:

| Step | What it does |
|---|---|
| a) Dedup | every frame is keyed by the sha256 of its pixels; a frame seen before (a static hold, a `*open` mouth-swap still, a prop cut-out) is matted once and stored once as a single PNG. A lossy hold (codec noise only) reuses the last matted picture |
| b) Flood | flood fill inward from all four corners through pixels within Delta-E 8 of the border median (#808080). Grey that no corner reaches (grey clothes, grey props) stays at alpha 1.0. One measured addition: a pixel whose lightness is the backdrop's and whose colour is only a bleed from the figure beside it (H.264 stores colour at half resolution) is backdrop |
| c) Gaps and the band | Stage 0: an enclosed grey area is cut only when it is as flat and as light as the backdrop AND walled by clearly coloured figure; the 6 px band along the outline is solved from colour. With a Stage 1 mask (MIT BiRefNet only): Stage 0's gap cuts stand, the mask adds the gaps walled by grey (only when their lightness is the backdrop's: a shaded or textured grey area is never cut, whatever the mask says), and it decides the band pixels within Delta-E 20 of the backdrop that the backdrop can reach (a grey fringe, the haze round soft hair). Nothing deeper than the band is touched |
| d) Despill | every pixel with alpha 0.08 to 0.95 is un-premultiplied against the backdrop, so no #808080 is left in an edge pixel to show as a halo over the dark Battle 3 backgrounds |

Where the neural mask comes from (`--refine`):

| Mode | Cost | When |
|---|---|---|
| `none` (Stage 0; what `auto` picks in an 8 GB container) | $0.00 | no mask. Passed the benchmark below on all 6 clips |
| `frames:<mask video or folder>` (Stage 1) | about $0.002 a clip | the `mask_video` of the hosted `fal-ai/birefnet/v2/video`, cleared by `fal_dispatch.py escalate --stage 1` |
| `onnx` (Stage 1 at no cost) | $0.00 | a local BiRefNet ONNX on a machine with 16 GB or more. It refuses to start with less than 14 GB free |

Measured 12-11 in the 8 GB, 2 core session container: onnxruntime on CPU passed 6 GB on ONE 1024 x 1024 frame with BiRefNet_lite (214 MB of weights) and was stopped; the full BiRefNet-portrait (928 MB) cannot run there. The weights are `onnx-community/BiRefNet-portrait-ONNX` and `onnx-community/BiRefNet_lite-ONNX` (MIT), kept out of the repo in `~/.cache/aot/`.

Not yet run for real: no hosted BiRefNet request has been sent (pipev2fix1 spent $0.00). The ladder is proven with mocked sends in the three tool tests, and the Stage 1 code path was replayed on three stored clips with each clip's stored Bria matte standing in for the mask (replay evidence below). The first real Stage 1 run shows the real cost and the real mask.

### 6. Templated 3-Vibe wiring

`claude/studio/std-prompts/wiring-template.json` is the wiring of ONE Vibe's standard states: the clip id pattern `<owner>_<vibe>_std_<state>`, the kind and speed of each baked clip, and what the Tier 0 dodge takes. A kit is that template stamped three times into `B3C_VIBE_STATE` (`data/b3-clips.js`), one push, one test in the pattern of `tools/stdroseprankster_test.py`, then check f with the kit's clip ids. After the push: `python3 -I tools/studio/fal_dispatch.py wip wire --kind std_kit --id std_<char> --char <char> --vibes <a>,<b>,<c> --batch <batch id>`.

### Who still needs a set (12-11)

| Person | Vibes with no standard set | Before keyframes |
|---|---|---|
| Tom | Gamer Geek (his own 13 clips wait on his keyframes, t-stdanim-keys) | nothing |
| Grace | Squishy Collector (15 raw clips made, waiting on Tom's QA and Bria, c-stdanim4) | nothing |
| Rose | Candy Crusher has no Vibe set of its own: it plays her base standard clips (stdanim2c) | nothing |
| Amy | Fitness Queen, Classroom Boss, SuperMom | a grey idle anchor |
| Justin | Basement Boss, Live Wire, Armchair Ref | a grey idle anchor |
| TNB | Ceramicist, Longboarder, Pizza King | anchor exists (studio-tnb-idle-grey.png) |
| Boppy | The Dep, Pepper Boss, Boat Angler | anchor exists (studio-boppy-idle-grey.png) |
| Olivia | Rope Champ, Working Mom, News Anchor | anchor exists (studio-olivia-idle-grey.png) |
| Nara | Attached Pup, Guard Dog, Picky Princess | these prompts are for people; a dog set needs its own prompts |

Done: Tom Frequent Flier and Star Baker (9 states wired; victory and levelup not wired), Grace Stage Performer and Craft Artist, Rose Lamby Lover and Prankster, Deedee Home Cook, Neat Freak and Registered Nut. Bobby and Ilan are not installed yet.

## Price per person (v2.0; fal list prices checked 2026-12-11)

| Line | One Vibe | 3-Vibe kit |
|---|---|---|
| 12 keyframes (Tom's, Nano Banana at about $0.04) | about $0.48 | about $1.44 |
| 6 Tier 2 bridges, H3 Max, 0.92 s at $0.08 a second ($0.0736 each): idle, ko1, ko2, runstart, runab, runba | $0.4416 | $1.3248 |
| 8 Tier 1 bridges, H3 Max Turbo, 0.92 s at $0.04 a second ($0.0368 each): guard, guardidle, hit, victory, levelup, give, cast, tired | $0.2944 | $0.8832 |
| 3 Tier 0 states (guard_out, runstop, dodge) | $0.00 | $0.00 |
| Stage 0 cut-out, all 14 | $0.00 | $0.00 |
| Stage 1 allowance: the hosted BiRefNet on every clip at $0.002 (14, 42) | $0.0280 | $0.0840 |
| Stage 2 allowance: Bria v3 on at most 15% of the clips (3 of 14, 7 of 42), each at its worst length 1.62 s ($0.081) | $0.2430 | $0.5670 |
| **Claude's fal ceiling** | **$1.0070** | **$2.8590** |
| Balance that must be free (ceiling x 1.10) | $1.1077 | $3.1449 |

A kit whose every clip passes Stage 0 costs its bridges only ($2.2080). A Vibe of Tom has no level up: 13 bridges, $0.6992, ceiling $0.8872; his 3-Vibe kit is 39 bridges, $2.0976, ceiling $2.6616. Before Tom's watch of 12-12 the ceiling was $0.7728 a Vibe and $2.2374 a kit (the hit, ko2 and the level up as Tier 0 stills, 11 bridges a Vibe). Before his verdict of 12-11 22:46 it was $0.8464 a Vibe and $2.4582 a kit (four states on Turbo), and $0.9936 and $2.8998 with none; v1.0 was about $3.56 a Vibe and about $10.70 a kit.

A custom move: each 0.92 s bridge is $0.0368 on its first pass (Turbo). The one H3 Max fallback of a bridge that failed Tier 1 QA is $0.0736 more, quoted on its own. The caps are unchanged: $0.16 a request with its matte allowance, $0.45 a move with what the ledger already holds for it.

Existing clips (stdposes11, Tom's own uploads) stay in the game until a new one passes and Tom says swap.

## The bake-off that gated Tier 1 (run 12-11, passed: Tom's YES at 22:46)

**Result.** Six clips, each once, $0.3312 booked (pipev2bake; report `claude/studio/pipev2-bakeoff-run1.md`, clips in `art/raw/clips/pipev2-bakeoff/`). At the gate Turbo passed wherever H3 Max passed: pairs 2 and 3 PASS on both, pair 1 missed only the halo count on both (2.10% and 1.69%). Largest picture-to-picture change, Max against Turbo: 2.70 and 3.98, 2.38 and 2.79, 3.05 and 3.74 (limit 4.0). Tom's eye (12-11 22:46): "Gate 5 visual audit PASSED (all 3 Turbo pairs matched or beat H3 Max on literal frames)." Tier 1 is Turbo from that message on. What follows is the quote as it was written before the run.

Three pairs, each made once on both endpoints at 0.92 s, 768P, seed 1, prompt expansion off, first and last frame locked: 3 x $0.0736 + 3 x $0.0368 = **$0.3312** (no matte allowance, `"matte_allowance": false`: the raw clips are cut out with the free Stage 0 and judged by the gate and by eye; a clip the gate would send up the ladder is reported, not sent). Balance needed free: $0.3643.

| Pair | First | Last |
|---|---|---|
| Tom Star Baker, sb-idle to ss-A | `art/raw/keyframes/star-baker/sb-idle.png` | `art/raw/keyframes/star-baker/ss-A.png` |
| Rose Prankster, njb idle to A | `art/raw/stage/studio-rose-silly-idle-grey.png` | `art/raw/keyframes/rose-prankster/njb-A.png` |
| Deedee, idle to guard | `art/raw/stage/studio-deedee-nurse-idle-grey.png` | `art/raw/keyframes/standard/deedee-nurse/grd.png` |

The batch file is `claude/studio/pipev2-bakeoff.json`. The rule was: Turbo passes when, on all three pairs, its clip passes the gate wherever the H3 Max clip does and Tom's eye sees no loss. Both halves were met.

## Replay evidence (2026-12-11, $0.00)

Stage 0 against the Bria matte of the same clip (`local_matte_v2.py bench`; refine none):

| Clip | Frames | Matted once | Outline IoU mean | IoU worst | Area vs Bria | Halo local % | Halo Bria % | Edge change local % | Edge change Bria % | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| std-roseprankster-guard-t1 | 39 | 30 | 0.985 | 0.982 | +0.3% | 0.21 | 0.41 | 3.92 | 3.72 | PASS |
| std-tom-ff-guard-t1 | 39 | 34 | 0.990 | 0.987 | -0.4% | 0.34 | 1.27 | 4.12 | 4.03 | PASS |
| std-graceart-runab-t1 | 22 | 22 | 0.981 | 0.973 | +0.4% | 0.02 | 0.26 | 24.32 | 24.38 | PASS |
| std-rosecozy-ko1-t1 | 39 | 32 | 0.990 | 0.987 | +0.2% | 0.07 | 0.05 | 4.82 | 4.74 | PASS |
| std-tom-baker-cast-t1 | 39 | 23 | 0.983 | 0.971 | -0.0% | 0.52 | 1.11 | 4.19 | 4.16 | PASS |
| std-graceperf-victory-t1 | 56 | 27 | 0.977 | 0.965 | +1.2% | 0.06 | 0.03 | 3.45 | 3.45 | PASS |

What the frames showed: on Rose the local cut-out keeps a few more fine hair strands than Bria and drops the same grey haze; on Tom it keeps his grey sweatpants whole (the first version of the gap rule punched holes in them, which is why a gap must be walled by coloured figure). The local outline is a touch more stepped than Bria's at full size; the game draws it at under half size.

The gate on 24 stored clips with Stage 0 mattes (Rose Prankster's 15 accepted clips, and Deedee's ko1, guard, cast, run and idle takes):

| Result | Clips | Which |
|---|---|---|
| PASS | 18 | 14 of Rose Prankster's 15, Deedee Home Cook ko1 t1, cast t1 and t2, runab |
| ESCALATE (halo) | 2 | Deedee Registered Nut guard t2 (2.46%) and idle (1.93%). Looked at again on 12-11 (pipev2fix1): the pixels that are counted lie along her dark trousers, not her hair, and they are counted over the light swatch only (see the next table) |
| FAIL (mass) | 4 | two takes that were rejected by eye: Deedee Home Cook ko1 t2 (rises to 121% before the kneel) and Deedee Registered Nut guard t1 (arms flung out, jump 4.55%). Two accepted clips just over Tom's limits: Rose Prankster ko1 (118.4% against 118%) and Deedee Home Cook guard t1 (jump 4.31% against 4.0%) |
| Face corridor | 0 wipes | no stored clip has a covered face; the check is proven on a drawn clip in the test |

Bria's own accepted mattes, put through the same gate, read halo 1.7% to 2.7% on the Rose Prankster clips (Stage 0: 0.9% to 1.3%).

### The ladder, replayed at $0.00 (pipev2fix1, 2026-12-11)

No hosted BiRefNet mask exists yet, so each clip's stored Bria matte stood in for the Stage 1 mask. It shows what the Stage 1 code does with a real neural mask; it does not show what BiRefNet's own mask will be.

| Clip | Stage 0 to Stage 1 outline IoU, mean and worst | Area change, mean and worst | Gaps cut, Stage 0 then Stage 1 | What the frames show |
|---|---|---|---|---|
| std-tom-ff-guard-t1 | 0.9985, 0.9969 | -0.07%, -0.25% | 0, 0 | no visible change; the grey sweatpants stay whole |
| std-roseprankster-guard-t1 | 0.9935, 0.9890 | -0.63%, -1.05% | 54, 72 | the grey haze beside her hair that Stage 0 kept is gone; face, shirt, trousers and shoes untouched |
| std-deedee-nurse-guard-t2 | 0.9906, 0.9838 | -0.89%, -1.57% | 11, 22 | a thin trim along hair, sleeve and shoe edges; nothing missing |

**The halo check, corrected by halofix1 (Tom 2026-12-11 22:07, card t-halofix-go: count a border pixel "ONLY when it reads as neutral grey on BOTH the dark swatch (#0a0a12) AND the light swatch (#f5f0e6)").** Until then the halo share was the larger of two readings, over the dark swatch and over the light one, and on stored clips nearly all of it came from the light swatch alone:

| Cut-out | Old count (either swatch) | Dark swatch | Light swatch | Decides now: grey on BOTH swatches |
|---|---|---|---|---|
| Deedee Registered Nut guard t2, Stage 0 | 2.46% | 0.18% | 2.46% | 0.10% |
| Deedee Registered Nut idle t1, Stage 0 | 1.93% | 0.22% | 1.93% | 0.05% |
| Rose Prankster guard t1, Stage 0 | 1.16% | 0.58% | 1.16% | 0.21% |
| Tom Flannel guard t1, Stage 0 | 2.56% | 0.72% | 2.56% | 0.72% |
| the stored Bria mattes of those four clips, accepted and in the game | 5.11%, 3.56%, 2.66%, 7.53% | 0.19% to 0.52% | 2.66% to 7.53% | 0.05% to 0.46% |
| a matte made 2 px too wide on purpose (a real ring of backdrop grey), three clips | 38.7% to 70.6% | the same | the same | 38.7% to 70.6% |

What it means: a semi-transparent edge pixel of dark clothing turns mid-grey over a light background, and the old count took that for backdrop grey. A real grey ring reads the same on both swatches and is caught either way. The gate now decides by the both-swatches share (`max_pct` of check d); the 1.5% limit and every other number are unchanged, and the dark, light and either readings are still in every report. The replay of the old and new count on 26 stored clips is in docs/CHANGES.md, "halofix1".

## Full prompt text

### Keyframe grd: Guard

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: both forearms raised and crossed in an X in front of the chest at chin level, hands in loose fists, with a clear gap of grey between the hands and the face so the nose, mouth and both eyes stay fully visible, elbows tucked in, chin lowered, knees slightly bent with the feet a little wider apart, eyes open and alert looking ahead, mouth closed in a firm line.
```

### Keyframe hit: Getting hit

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: the upper body jolted back, leaning away from the direction the person faces, shoulders hunched up, head ducked a little toward the chest, eyes squeezed shut, teeth clenched in a grimace, both hands raised in front of the chest with the fingers spread, weight on the back foot.
```

### Keyframe ddg: Dodge

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: a quick lean back, the upper body tilted far back away from the direction the person faces, weight on the back foot with the front foot up on its toes, both arms swung back behind the hips for balance, eyebrows raised, eyes open, mouth in a small round "oh".
```

### Keyframe koa: Knocked out, part 1 (kneel)

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: the person has sunk down onto both knees, sitting back on the heels, both hands resting on the thighs, shoulders slumped, head bowed, eyes shut, mouth slightly open. The body is lower only because they kneel.
```

### Keyframe kob: Knocked out, part 2 (down)

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: the person sits on the ground with both legs stretched out in front toward the direction they face, leaning back on both hands planted on the ground behind the hips, head tilted to one side, eyes shut, mouth open in a sleepy sigh. The body is lower only because they sit.
```

### Keyframe vic: Victory

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: standing tall with both fists planted on the hips and the elbows out, chest puffed out, chin lifted a little, eyes bright, a big closed-mouth grin.
```

### Keyframe lvl: Level up

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: both arms thrown straight up above the head with the fists closed, chest lifted, head tipped back a little, eyes bright, mouth wide open in a happy cheer, both feet flat on the ground.
```

### Keyframe runa: Run, stride A

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: running in place, mid stride, with the limbs layered by depth. The foreground arm (the arm closest to the viewer) is swung back behind the hip with the elbow bent, leaving the shirt and its graphic completely clear. The background arm (the arm farthest from the viewer) is swung forward with the elbow bent and the fist at chest height. The foreground leg strides forward with its foot flat on the ground, overlapping the front of the background leg, which is stretched back with only its toes on the ground. The body leans forward toward the direction the person faces, eyes looking ahead, mouth closed.
```

### Keyframe runb: Run, stride B

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: a mid-stride run with the shoulders counter-rotated against the hips, so it reads as a different pose from the other stride. The near arm (closest to the viewer) is bent and swung across the front of the torso with the fist at the zipper or shirt-front line, covering part of the chest. The far arm (farthest from the viewer) is bent behind the torso, out of sight. The near leg is extended behind, with only its toes on the ground. The far leg is driven forward, its knee bent and its foot flat on the ground. A clear gap of grey shows between the two knees and between the two feet: the legs do not touch, overlap or cross. The body leans forward toward the direction the person faces, eyes looking ahead, mouth closed.
```

### Keyframe giv: Give

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: the arm closer to the viewer reaching forward toward the direction the person faces at chest height, palm up, fingers open, the hand empty; the other arm hanging relaxed at the side; the upper body leaning forward a little; eyes on the open hand; a warm smile.
```

### Keyframe cst: Cast

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: both arms stretched straight forward toward the direction the person faces at chest height, palms facing outward with the fingers spread, both hands held out in front of the body, below the jawline and clear of the face, feet set wide with the front knee bent, the upper body leaning in, eyes looking straight ahead, eyebrows lowered in concentration, mouth closed.
```

### Keyframe trd: Tired (low health)

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: mild, comic tiredness. The upper body bent forward a little with both hands resting on the knees, shoulders slumped, head lowered a little with the eyes still looking ahead, heavy-lidded tired eyes, a small sighing frown, natural skin tone. The face keeps its normal shape and colour: not a horror or zombie face, no hollow or dark eyes, no stretched or distorted features.
```

### Video idle: Idle (loop) (Tier 2, first idle, last idle, 39 words)

```
Locked camera, flat grey background. The person stands relaxed, arms hanging, and takes one slow, deep breath: chest and shoulders rise gently, then settle. One blink at the midpoint. Shoes stay planted. The clip ends exactly as it began.
```

### Video guard: Guard (raise) (Tier 1, first idle, last grd, 40 words)

```
Locked camera, flat grey background. Elbows stay tucked low at rib level as both forearms fold horizontally straight inward from the waist across the lower sternum, hands strictly below collarbone height throughout the entire motion. Chin tucks slightly, knees bend.
```

### Video guardidle: Guard idle (loop) (Tier 1, first grd, last grd, 39 words)

```
Locked camera, flat grey background. The person holds the guard, forearms crossed in front of the chest, and takes one slow breath: shoulders rise gently, then settle. One blink at the midpoint. The clip ends exactly as it began.
```

### Video hit: Getting hit (Tier 1, first idle, last hit, 37 words)

```
Locked camera, flat grey background. The upper body snaps back in one quick jolt: the shoulders hunch, the head ducks, the eyes squeeze shut and both hands come up in front of the chest. Shoes stay planted.
```

### State dodge: Dodge (Tier 0, no video)

Picture: ddg. ONE picture and Canvas: the frame the dodge starts the dodge keyframe replaces the idle video, whole and opaque (no cross-fade, no ghost); it lunges 26 px to the side in 0.12 s, holds 0.35 s, comes home in 0.45 s, and the idle video is back the frame it is home (`engine/b3-tier0.js`). 0.92 s in all.

### Video ko1: Knocked out, part 1 (Tier 2, first idle, last koa, 38 words)

```
Locked camera, flat grey background. The knees fold and the person sinks straight down on the spot onto both knees. The head stays above the hips on one upright centre line, arms low beside the thighs, eyes closing.
```

### Video ko2: Knocked out, part 2 (Tier 2, first koa, last kob, 34 words)

```
Locked camera, flat grey background. From kneeling, the person sits down onto the ground, the legs sliding out in front, and leans back onto both hands, the head tipping to one side, eyes shut.
```

Baked after ko1 as ONE knock-out clip; `tools/studio/ko_join.py` then names the pictures held where the two meet and the game skips them.

### Video victory: Victory (Tier 1, first idle, last vic, 36 words)

```
Locked camera, flat grey background. The person plants both fists on the hips, puffs out the chest, stands tall and lifts the chin as a big grin spreads, then holds the pose still. Shoes stay planted.
```

### Video levelup: Level up (Tier 1, first idle, last lvl, 34 words)

```
Locked camera, flat grey background. The person throws both arms straight up above the head with the fists closed and cheers, mouth wide open, chest lifting. One throw of the arms. Shoes stay planted.
```

Skipped for Tom: his own level-up video stays, and the dispatcher refuses a level up whose clip code starts `tom_`.

### Video runstart: Run, start (Tier 2, first idle, last runa, 37 words)

```
Locked camera, flat grey background. The person leans forward and breaks into a run on the spot: the leg nearer the viewer steps forward, arms swinging into a running stride. The knees and feet stay clearly apart.
```

### Video runab: Run, stride A to B (Tier 2, first runa, last runb, 37 words)

```
Locked camera, flat grey background. Running on the spot, one stride: the back leg swings forward, the front leg pushes back, and the arms swap their swing with elbows bent. The knees and feet stay clearly apart.
```

### Video runba: Run, stride B to A (Tier 2, first runb, last runa, 37 words)

```
Locked camera, flat grey background. Running on the spot, one stride: the back leg swings forward, the front leg pushes back, and the arms swap their swing with elbows bent. The knees and feet stay clearly apart.
```

### Video give: Give (Tier 1, first idle, last giv, 38 words)

```
Locked camera, flat grey background. The person leans forward a little and reaches out the arm nearer the viewer at chest height, opening the empty hand palm up, with a warm smile, then holds still. Shoes stay planted.
```

### Video cast: Cast (Tier 1, first idle, last cst, 39 words)

```
Locked camera, flat grey background. The person steps into a wide stance, leans in and thrusts both arms straight forward at chest height, palms out, fingers spread, hands below the jawline and forward of the torso, eyes fixed ahead.
```

### Video tired: Tired (loop, low health) (Tier 1, first trd, last trd, 40 words)

```
Locked camera, flat grey background. Bent forward with both hands resting on the knees, the person takes one heavy breath: back and shoulders rise, then fall. One blink. Hands stay on the knees. The clip ends exactly as it began.
```
