# Standard battle animations: keyframe and video prompts (stdanim1, 2026-12-10; Path B 3-Vibe Mega-Batch, stdanimpathb, 2026-12-11)

Card c-stdanim1. Tom (12-10 23:51): "animation creation prompts for each of the following idle, guard, guard idle, getting hit, dodge, knocked out, battle victory, level up, running in, give, cast and any other common animations i missed".

## How it works (the Animation Studio method, claude/animation-studio.md)

| Step | Who | Tool | Rule |
|---|---|---|---|
| Keyframes | Tom (his own since 12-10, keyframe-brief.md) | Nano Banana 2.1 edit, attach the person's grey idle `art/raw/stage/studio-<who>-idle-grey.png` | 720 x 1280 PNG, flat #808080. Same prompts for every person; the attached picture carries who it is. |
| Videos | Claude after Tom's go | `minimax/h3-max/image-to-video`, 768P, prompt expansion off, seed 1, first and last frame locked | One action per clip. Length is in the prompt and in `duration`. |
| Cut-out | Claude, only after a clip passes | `bria/video/background-removal/v3`, $0.05 a second | |
| Bake | Claude | `tools/clip-bake/bake_clip.py --key exact` | Replaces the person's old clip for that state only after Tom says swap. |

## Fixed specs (every set, every Vibe)

| Spec | Value |
|---|---|
| Frame | 9:16, 720 x 1280 PNG keyframes, flat mid-grey #808080 to every edge |
| Standing anchor | every keyframe's feet row and feet x-centre within +/- 6 px of the person's (or Vibe's) grey idle anchor; a picture outside is shifted whole (never redrawn) before any clip is paid |
| Bridges | `minimax/h3-max/image-to-video`, 768P, seed 1, prompt expansion off, first and last frame locked on the two keyframes, one action per clip, length in the prompt and in `duration` |
| Directions | never "left" or "right" in any prompt: near (closest to the viewer) and far (farthest from the viewer), or foreground and background |
| Matte | `bria/video/background-removal/v3` at $0.05 a second, the default for every standard set, only after a clip passes QA |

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

## Videos (15 per person, 25.8 s)

| Clip | Animation | First | Last | Seconds | Then the game | Prompt file |
|---|---|---|---|---|---|---|
| idle | Idle (loop) | idle | idle | 4 | Loops. | `std-prompts/vid-idle.txt` |
| guard | Guard (raise) | idle | grd | 1 | Lowering the guard is this clip played backward (free). | `std-prompts/vid-guard.txt` |
| guardidle | Guard idle (loop) | grd | grd | 4 | Loops while the guard is up. | `std-prompts/vid-guardidle.txt` |
| hit | Getting hit | idle | hit | 0.92 | Played forward, then backward to stand again (free). | `std-prompts/vid-hit.txt` |
| dodge | Dodge | idle | ddg | 0.92 | The game slides the body back and plays the clip backward (free). | `std-prompts/vid-dodge.txt` |
| ko1 | Knocked out, part 1 | idle | koa | 1.4 | Then part 2. | `std-prompts/vid-ko1.txt` |
| ko2 | Knocked out, part 2 | koa | kob | 1.4 | The game holds the last picture and draws the stars. Getting up (Pick-Me-Up) is part 2 then part 1 played backward (free). | `std-prompts/vid-ko2.txt` |
| victory | Victory | idle | vic | 2 | The game holds the last picture for the rest of the win. | `std-prompts/vid-victory.txt` |
| levelup | Level up | idle | lvl | 1.4 | The game holds it through the level-up jingle and draws the glow, then plays it backward (free). | `std-prompts/vid-levelup.txt` |
| runstart | Run, start | idle | runa | 0.92 | Stopping is this clip played backward (free). | `std-prompts/vid-runstart.txt` |
| runab | Run, stride A to B | runa | runb | 0.92 | With the next clip, loops while the game moves the body in. | `std-prompts/vid-runab.txt` |
| runba | Run, stride B to A | runb | runa | 0.92 | Escape is the same loop mirrored by the game (free). | `std-prompts/vid-runba.txt` |
| give | Give | idle | giv | 1 | The game draws the item. Played backward to stand again (free). | `std-prompts/vid-give.txt` |
| cast | Cast | idle | cst | 1 | The game draws the effect. Played backward to stand again (free). | `std-prompts/vid-cast.txt` |
| tired | Tired (loop, low health) | trd | trd | 4 | Loops. New for the game: it needs a low-health state wired (next card). | `std-prompts/vid-tired.txt` |

## Free from existing clips (no new video)

| Animation | From |
|---|---|
| Lower guard | guard played backward |
| Get up (Pick-Me-Up) | ko2 then ko1 played backward |
| Stop running | runstart played backward |
| Escape | run loop mirrored (`b3cMirror`) |
| Recover from hit, dodge, give, cast | each played backward |

Not in this set on purpose: a generic attack (every named move gets its own clips, CLAUDE.md), status poses (asleep, dizzy), talking mouths.

## Path B: the 3-Vibe Mega-Batch (stdanimpathb, Tom 2026-12-11)

Tom (12-11 19:16): lock in "our Path B 3-Vibe Mega-Batch workflow for all remaining standard battle animation sets". Path B is the default for every person and Vibe still without a set (list at the end). The fixed specs above, the 15-clip table and the free-from-existing table do not change.

### 1. Prompt guardrails for the five codes that failed most

Already written into the prompt files in `std-prompts/` and the full text below (12-11). A session that edits one of these prompts keeps its guardrail.

| Code | Where | Guardrail |
|---|---|---|
| runb | keyframe, and the run bridges runstart, runab, runba | Limbs named only by body side and depth (near leg, far leg, near arm, far arm), never left or right. Stride B is the opposite phase of stride A: near leg extended behind with toes down, far leg driven forward with knee bent and foot flat, near arm bent across the front of the torso, far arm bent behind the torso. A clear grey gap between the knees and between the feet; the legs never touch, overlap or cross. Each run bridge adds: the knees and feet stay clearly apart. |
| trd | keyframe | Mild comic exhaustion only: slumped shoulders, heavy-lidded tired eyes, a small sighing frown, natural skin tone. Forbidden: horror or zombie face, hollow or dark eyes, stretched or distorted features. |
| ko1 | bridge | A straight vertical collapse on the spot into the kneel, the head above the hips on the same centre line (upright to slumped). Forbidden: spinning, turning, cartwheeling, falling to the side, arms sweeping across the face. |
| guard | keyframe and bridge | Forearms crossed at chest and chin level with a clear grey gap between the hands and the face; nose, mouth and both eyes stay visible; the hands never clip through or cover the face. |
| cast | keyframe and bridge | Channeling hands held forward and out from the torso, below the jawline and clear of the face; fingers never merge into the face. |

Decision (stdanimpathb): Tom's runb sample line ("near leg driven forward, far leg extended behind, near arm bent behind torso, far arm swung forward past chest") is the same limb layout as stride A (`key-runa.txt`: near arm back, far arm forward, near leg forward). Written as given, runb would copy runa and the runab and runba bridges would have nothing to move between, the failure stdanim2 fixed. So runb keeps the swapped phase proven on Rose Cozy, in Tom's body-side wording with his knee and foot separation.

### 2. Pre-flight fal balance gate (before every batch)

1. Before job 1 of any H3 Max 768P or Bria v3 batch, add up the exact quote for every clip of every Vibe in the handoff (`python3 tools/polish/spend.py price <endpoint> <n>`; H3 Max at $0.08 a second of requested length, Bria v3 at $0.05 a second of delivered length).
2. Read the fal balance (fal connector `check_account_status`, or `show_credits`).
3. The balance must cover 100% of the quote plus a 10% retake buffer (quote x 1.10).
4. Short: stop before job 1, launch nothing, and report the quote, the buffer, the balance and the shortfall in dollars on one Tom card (ask setup: add fal credits). Nothing is half-run.
5. Write the quote, buffer and balance read in the batch record next to the job ids.

### 3. Risk-tiered QA for a 3-Vibe batch

Automated checks on every raw clip, before any eye check:

| Check | Pass |
|---|---|
| Start and end anchor parity | outline overlap of the clip's first frame against its first keyframe and its last frame against its last keyframe, 0.95 or more (as in std-deedee-cook-clips-review.md) |
| Standing anchor | feet row and feet x-centre of the first and last frame within +/- 6 px of the anchor (seated and kneeling ends: the ko keyframe's own feet line) |
| Pixel bounds | no figure pixel touches the frame edge in any frame; the whole body, hands included, stays inside the frame with a margin |
| Drift | the feet do not wander off the anchor mid-clip (run clips: the planted foot) |

The report has two tiers:

| Tier | Clips | What happens |
|---|---|---|
| Tier 1: Manual watch required | ko1, cast, guard, runstart, runab, runba, plus any clip of any code that fails an automated check above | Claude extracts and looks at the real frames of every Tier 1 clip (7 or more per clip) and writes a verdict per clip; these are the clips Tom's single watch should look at first. |
| Tier 2: Auto-cleared low risk | hit, dodge (ddg), give (giv), tired (trd), victory (vic), levelup (lvl) | Cleared by the automated checks alone; spot-checked by eye only if a check flagged it (then it moves to Tier 1). |

idle, guardidle and ko2 are not named by Tom: they follow the automated checks, and a flag moves them to Tier 1.

### 4. The Mega-Batch: one handoff per person (default)

| Step | One of each for the whole person |
|---|---|
| Handoff | Tom sends all 3 Vibes' keyframes at once: raw images or 3 zips, unrenamed. Claude identifies each Vibe and code from the pictures. |
| Prep | ONE combined prep commit: all three Vibes' keyframes checked, anchored (+/- 6 px), saved to `art/raw/keyframes/standard/<who>-<vibe>/`, clip inputs written. |
| Clips | ONE consolidated H3 Max 768P quote for all 45 clips, through the balance gate, ONE go from Tom, one run. |
| QA | ONE risk-tiered QA pass across all 45 clips (section 3). |
| Matte | ONE consolidated Bria v3 quote ($0.05 a second) for every clip that passed, through the balance gate, ONE go. |
| Ship | ONE combined push to main: bake, wire each Vibe's states in `B3C_VIBE_STATE`, smoke test, one docs/CHANGES.md heading. ONE Tom watch card for the person (all three Vibes), no separate per-move or per-Vibe watch cards. |

Nothing is paid without Tom's go; the stop-loss (two misses the same way) and the three-fails rule still hold per clip. A Vibe whose keyframes are missing from the handoff is named on the prep card and the other two go ahead.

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

## Price per person (booked rates, docs/STUDIO_API.md)

| Line | Cost |
|---|---|
| 12 keyframes (Tom's, Nano Banana at about $0.04) | about $0.48 |
| 15 clips, 25.8 s at $0.08 a second | $2.06 |
| 15 cut-outs, Bria v3 at $0.05 a second (delivered length, about 30 s) | about $1.50 |
| **Claude's fal total** | **about $3.56** per Vibe, about $10.70 for a 3-Vibe Mega-Batch, plus the 10% retake buffer the balance gate holds |

Existing clips (stdposes11, Tom's own uploads) stay in the game until a new one passes and Tom says swap. Pilot: Tom (the height baseline), then the rest.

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

### Video idle: Idle (loop) (first idle, last idle)

```
Length: 4 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. The person stands relaxed in place, arms hanging loosely, and takes one slow, deep breath: the chest and shoulders rise gently, then fall. They blink once, halfway through. Nothing else moves. The clip ends exactly as it began.
```

### Video guard: Guard (raise) (first idle, last grd)

```
Length: 1 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. The person raises both forearms and crosses them in an X in front of the chest at chin level, the hands staying clear of the face so the nose and eyes stay visible, tucks the chin and bends the knees slightly. The motion ends on the last picture, held still.
```

### Video guardidle: Guard idle (loop) (first grd, last grd)

```
Length: 4 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. The person holds the guard, forearms crossed in front of the chest, and takes one slow breath: the shoulders rise gently, then fall. They blink once, halfway through. The arms stay crossed. The clip ends exactly as it began.
```

### Video hit: Getting hit (first idle, last hit)

```
Length: 0.92 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. The upper body snaps back in one quick jolt: the shoulders hunch, the head ducks, the eyes squeeze shut and both hands come up in front of the chest. The motion ends on the last picture, held still.
```

### Video dodge: Dodge (first idle, last ddg)

```
Length: 0.92 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. In one quick move the person leans far back away from the direction they face, swinging both arms back behind the hips, eyebrows going up. The motion ends on the last picture, held still.
```

### Video ko1: Knocked out, part 1 (first idle, last koa)

```
Length: 1.4 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. The knees give way and the person sinks straight down on the spot onto both knees, sitting back on the heels, the head staying above the hips on the same upright centre line while the shoulders slump and the head bows as the eyes close. No spin, no turn, no fall to the side; the arms stay low and never sweep across the face. The motion ends on the last picture, held still.
```

### Video ko2: Knocked out, part 2 (first koa, last kob)

```
Length: 1.4 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. From kneeling, the person sits down onto the ground, the legs sliding out in front, and leans back onto both hands, the head tipping to one side, eyes shut. The motion ends on the last picture, held still.
```

### Video victory: Victory (first idle, last vic)

```
Length: 2 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. The person plants both fists on the hips, puffs out the chest, stands tall and lifts the chin as a big grin spreads. They settle into the last picture by 1.2 seconds and hold still.
```

### Video levelup: Level up (first idle, last lvl)

```
Length: 1.4 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. The person throws both arms straight up above the head with the fists closed and cheers, mouth wide open, chest lifting. One throw of the arms. The motion ends on the last picture, held still.
```

### Video runstart: Run, start (first idle, last runa)

```
Length: 0.92 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. The person leans forward and breaks into a run in place on the same spot: the leg closer to the viewer steps forward and the arms swing into a running stride. The knees and feet stay clearly apart; the legs never touch or cross. The motion ends on the last picture.
```

### Video runab: Run, stride A to B (first runa, last runb)

```
Length: 0.92 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. Running in place on the same spot, one stride: the back leg swings forward and the front leg pushes back, and the arms swap their swing with the elbows bent. The knees and feet stay clearly apart; the legs never touch or cross. The motion ends on the last picture.
```

### Video runba: Run, stride B to A (first runb, last runa)

```
Length: 0.92 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. Running in place on the same spot, one stride: the back leg swings forward and the front leg pushes back, and the arms swap their swing with the elbows bent. The knees and feet stay clearly apart; the legs never touch or cross. The motion ends on the last picture.
```

### Video give: Give (first idle, last giv)

```
Length: 1 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. The person leans forward a little and reaches out the arm closer to the viewer at chest height, opening the hand palm up, with a warm smile. The hand stays empty. The motion ends on the last picture, held still.
```

### Video cast: Cast (first idle, last cst)

```
Length: 1 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. In one push the person steps into a wide stance, leans in and thrusts both arms straight forward at chest height, palms out and fingers spread, the hands staying below the jawline and away from the face, eyes fixed ahead. The motion ends on the last picture, held still.
```

### Video tired: Tired (loop, low health) (first trd, last trd)

```
Length: 4 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. Bent forward with both hands on the knees, the person takes two heavy breaths: the back and shoulders rise and fall. They blink once. The hands stay on the knees. The clip ends exactly as it began.
```
