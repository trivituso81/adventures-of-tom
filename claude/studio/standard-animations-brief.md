# Standard battle animations: keyframe and video prompts (stdanim1, 2026-12-10)

Card c-stdanim1. Tom (12-10 23:51): "animation creation prompts for each of the following idle, guard, guard idle, getting hit, dodge, knocked out, battle victory, level up, running in, give, cast and any other common animations i missed".

## How it works (the Animation Studio method, claude/animation-studio.md)

| Step | Who | Tool | Rule |
|---|---|---|---|
| Keyframes | Tom (his own since 12-10, keyframe-brief.md) | Nano Banana 2.1 edit, attach the person's grey idle `art/raw/stage/studio-<who>-idle-grey.png` | 720 x 1280 PNG, flat #808080. Same prompts for every person; the attached picture carries who it is. |
| Videos | Claude after Tom's go | `minimax/h3-max/image-to-video`, 768P, prompt expansion off, seed 1, first and last frame locked | One action per clip. Length is in the prompt and in `duration`. |
| Cut-out | Claude, only after a clip passes | `bria/video/background-removal/v3` | |
| Bake | Claude | `tools/clip-bake/bake_clip.py --key exact` | Replaces the person's old clip for that state only after Tom says swap. |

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

## Price per person (booked rates, docs/STUDIO_API.md)

| Line | Cost |
|---|---|
| 12 keyframes (Tom's, Nano Banana at about $0.04) | about $0.48 |
| 15 clips, 25.8 s at $0.08 a second | $2.06 |
| 15 cut-outs at $0.14 a second | $3.61 |
| **Claude's fal total** | **$5.67**, at most about $7.30 if clips run long |

Existing clips (stdposes11, Tom's own uploads) stay in the game until a new one passes and Tom says swap. Pilot: Tom (the height baseline), then the rest.

## Full prompt text

### Keyframe grd: Guard

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: both forearms raised and crossed in an X in front of the chest and chin, hands in loose fists, elbows tucked in, chin lowered, knees slightly bent with the feet a little wider apart, eyes open and alert looking ahead, mouth closed in a firm line.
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
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: a mid-stride run with the shoulders counter-rotated against the hips, so it reads as a different pose from the other stride. The arm closest to the viewer is bent and swung across the front of the torso with the fist at the zipper or shirt-front line, covering part of the chest. The arm farthest from the viewer is tucked behind the back, out of sight. The leg closest to the viewer is kicked back, with only its toes on the ground. The leg farthest from the viewer strides forward with its foot flat on the ground. The body leans forward toward the direction the person faces, eyes looking ahead, mouth closed.
```

### Keyframe giv: Give

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: the arm closer to the viewer reaching forward toward the direction the person faces at chest height, palm up, fingers open, the hand empty; the other arm hanging relaxed at the side; the upper body leaning forward a little; eyes on the open hand; a warm smile.
```

### Keyframe cst: Cast

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: both arms stretched straight forward toward the direction the person faces at chest height, palms facing outward with the fingers spread, feet set wide with the front knee bent, the upper body leaning in, eyes looking straight ahead, eyebrows lowered in concentration, mouth closed.
```

### Keyframe trd: Tired (low health)

```
Edit the attached picture of a person on a flat grey background. Keep the person exactly as they are: face, hair, head size, body proportions, clothes, painting style, scale, and the spot they stand on, facing the same way. The background stays flat solid grey #808080 to every edge. The whole body stays in frame from head to shoes, raised arms and hands included, with a clear margin. Portrait 9:16. New pose: the upper body bent forward with both hands resting on the knees, shoulders slumped, head lowered with the eyes still looking ahead, mouth open, catching breath.
```

### Video idle: Idle (loop) (first idle, last idle)

```
Length: 4 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. The person stands relaxed in place, arms hanging loosely, and takes one slow, deep breath: the chest and shoulders rise gently, then fall. They blink once, halfway through. Nothing else moves. The clip ends exactly as it began.
```

### Video guard: Guard (raise) (first idle, last grd)

```
Length: 1 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. The person raises both forearms and crosses them in an X in front of the chest, tucks the chin and bends the knees slightly. The motion ends on the last picture, held still.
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
Length: 1.4 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. The knees give way and the person sinks straight down onto both knees, sitting back on the heels, the shoulders slumping and the head bowing as the eyes close. The motion ends on the last picture, held still.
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
Length: 0.92 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. The person leans forward and breaks into a run in place on the same spot: the leg closer to the viewer steps forward and the arms swing into a running stride. The motion ends on the last picture.
```

### Video runab: Run, stride A to B (first runa, last runb)

```
Length: 0.92 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. Running in place on the same spot, one stride: the back leg swings forward and the front leg pushes back, and the arms swap their swing with the elbows bent. The motion ends on the last picture.
```

### Video runba: Run, stride B to A (first runb, last runa)

```
Length: 0.92 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. Running in place on the same spot, one stride: the back leg swings forward and the front leg pushes back, and the arms swap their swing with the elbows bent. The motion ends on the last picture.
```

### Video give: Give (first idle, last giv)

```
Length: 1 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. The person leans forward a little and reaches out the arm closer to the viewer at chest height, opening the hand palm up, with a warm smile. The hand stays empty. The motion ends on the last picture, held still.
```

### Video cast: Cast (first idle, last cst)

```
Length: 1 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. In one push the person steps into a wide stance, leans in and thrusts both arms straight forward at chest height, palms out and fingers spread, eyes fixed ahead. The motion ends on the last picture, held still.
```

### Video tired: Tired (loop, low health) (first trd, last trd)

```
Length: 4 seconds. Locked camera, flat grey background, silent, shoes stay on the same spot. Bent forward with both hands on the knees, the person takes two heavy breaths: the back and shoulders rise and fall. They blink once. The hands stay on the knees. The clip ends exactly as it began.
```
