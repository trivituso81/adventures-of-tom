# Rose's Prankster moves: make-it-yourself sheet (Tom's go, 2026-12-01 16:23)

Same method and settings as claude/lamby-lover-make-sheet.md, which follows claude/parts-flow-plan.md section 5a. Nothing here was generated or built by Claude. Prices are fal's published rates. Prankster is Rose's third Vibe (`rose_prank` in data/b3-kit-rose.js, spec in claude/battle-spec-v11.md). The four moves keep their game names and their rules; only the animation plans are new.

## 0. Calls made here (one line each; say so if you want one changed)

| # | Call | Why |
|---|---|---|
| 1 | Move names stay as they are in the game. | You haven't reviewed Prankster names yet. One candidate for a later review: "Backup-Lamby Bait & Switch" is long (rule: short, cute, says what happens). |
| 2 | Every move has a spoken line and the clip shows the mouth moving. Raspberry's line is the raspberry itself ("Pbbbbbt!"). | Your rule of 12-01. |
| 3 | Bait & Switch uses ONE held prop: Backup Lamby (white). Worn Lamby is not in this move. | Your one-held-prop rule (11-25). The spec's "tattered Lamby hides with Rose" is dropped. |
| 4 | Backup Lamby is held in the near hand and lobbed underhand; the far hand does the "shh" finger. | A thing that leaves the hand is drawn by the game (CLAUDE.md), so the clip ends with both hands empty. |
| 5 | Bait & Switch is two clips (turn 1 lob, turn 2 leap out). Whoopee-Cushion Trap is three clips (slide, brace, pose) with game-drawn parts between them. | One action per clip, never two body clips back to back in view. |
| 6 | The giant cushion, the bait lamb on the ground, ripples, poofs, text, shakes and flashes are all drawn by the game, never by a video. | Your rule: anything extra in a video is risk. |
| 7 | One new picture of Backup Lamby sitting up (B1) replaces the game's current bait picture. | The current one has no pink bow tie, so it would not match the lamb she throws. |

## 1. Order to make things in, and what it costs

| Step | Make | Why this order | Cost |
|---|---|---|---|
| 1 | Picture P1: Rose holding Backup Lamby | Only picture any clip needs | $0.06 |
| 2 | Clip 3: Bait & Switch, the lob | The risky one: does the lamb leave her hand and stay gone, and does the near hand hold it | $0.70 |
| 3 | If clip 3 works: clip 4, then clips 1, 2, 5, 6, 7 | These all start and end on the plain hero picture | $4.20 |
| 4 | Pictures B1 (Backup Lamby sitting) and R1 (sound rings) | Used only by the game's drawn effects | $0.12 |

First try of everything is about $5.10. If clip 3 shows a floating or second lamb, or the lamb comes back to her hand, stop and send me the first frame, last frame and the frame where it went wrong before making anything else.

## 2. Settings (the ones that worked in your run; send these to the fal assistant exactly)

| | Pictures | Videos |
|---|---|---|
| Model | `google/nano-banana-2.1/edit` | `alibaba/wan-3.0-prime/image-to-video` |
| Input | The attached picture, unchanged | First frame = the clip's first picture; last frame = the clip's last picture (listed per clip below) |
| Size | resolution 2K, aspect_ratio auto, png, 1 image | 720p, aspect 9:16, duration 5 s (the game tool cuts it to the on-screen length and speeds it up, free) |
| Other | safety_tolerance 4, thinking_level medium | audio off, thinking off, prompt expansion on, safety checker on |
| Seed | n/a | none set; write down the seed fal reports so a good take can be repeated |

The start picture for everything is Rose's approved hero picture (`art/clips/start/rose-hero.png`, 768x1376, flat magenta). She faces left, hands empty at her sides, pink bunny-print hoodie, flowered skirt, lilac leggings and sneakers, orange bow on a pink headband. Frames sent to the video model must be the same size and in the same place; send me the pictures and I resize them free (no new generation).

## 3. The hand rule for the whole vibe

Only one clip has a prop. In every other Prankster clip both hands are empty.

| Item | Hand | Look (canon) |
|---|---|---|
| Backup Lamby (Bait & Switch lob only) | Near hand (the hand closest to the viewer; Rose faces left, so it is the hand on the right side of the picture) | New: bright clean white fluffy wool, both ears perky, two matching shiny black button eyes, crisp bright pink bow tie |
| Far hand in that clip | Relaxed at her side, then the index finger goes to her lips for "shh" | |

Check on clip 3: Backup Lamby is in the near hand in the first frame, leaves the hand during the lob and does not come back, and both hands are empty in the last frame. He is a plush toy and is never called "tattered".

## 4. Pictures

### P1: Rose holding Backup Lamby (first picture of clip 3)
Attach `rose-hero.png`.
```
IMAGE EDIT REQUEST: ONE IMAGE. Return exactly one image, nothing else.

ATTACH: the start picture of the character (the reference). Nothing else.

WHAT THIS IS
The attached picture, kept identical: the same character, the same face, the same head size compared to the body, the same hair, the same clothes, shoes and accessories, the same colors, the same proportions, the same hand-drawn colored pencil and ink drawing style, the same facing, the same flat pure magenta (hex FF00FF) background, edge to edge. The character is exactly the same size and in exactly the same place in the picture as in the attached picture. Do not redesign, restyle or move anything.

ADD ONLY ONE THING
She holds one plush toy lamb in her near hand, held out in front of her at waist height, about as big as her head. It is BACKUP LAMBY: new, bright clean white fluffy wool, both ears perky, two matching shiny black button eyes, a crisp bright pink bow tie. The near hand is the hand closest to the viewer and the far hand is the other one. Her far hand hangs relaxed at her side, open and empty. The lamb is fully visible: not hidden behind her body, arm, head or hair. Only the near arm moves. Nothing else changes.

EDGES
Crisp, clean outlines all the way around the character and the lamb so the figure can be cut out from the flat background. No glow, no blur, no soft halo, no shadow on the ground, no text, no other props, no other people.

Family friendly for ages 6 and up.
```

### B1: Backup Lamby sitting up (the bait on the ground; replaces `art/raw/stage/rose-backuplamby.png`)
Attach P1 once it's approved, so the lamb matches. No Rose in it.
```
IMAGE EDIT REQUEST: ONE IMAGE. Return exactly one image, nothing else.

ATTACH: the picture of the girl holding a plush lamb (the reference, for the drawing style and the lamb's look). Nothing else.

Make one new picture: BACKUP LAMBY alone, the plush lamb from her hand (new: bright clean white fluffy wool, both ears perky, two matching shiny black button eyes, a crisp bright pink bow tie). Seen from the front, sitting upright on the ground on his stubby legs, facing the viewer. The same hand-drawn colored pencil and ink drawing style as the reference. Flat pure magenta (hex FF00FF) background, edge to edge, the lamb centered and filling most of the picture. Crisp, clean outlines all the way around so it can be cut out. No girl, no other objects, no glow, no blur, no shadow, no text.

Family friendly for ages 6 and up.
```

### R1: sound rings (the ripple of Supersonic Raspberry; the game never had a picture for it)
Attach `rose-hero.png` for the drawing style. The black background is on purpose: the game blends it in with additive light.
```
IMAGE EDIT REQUEST: ONE IMAGE. Return exactly one image, nothing else.

ATTACH: the picture of the girl (the reference, for the drawing style only). Nothing else.

Make one new picture of one object for a game: three round sound-wave rings in bright pink and white, one inside the other, thin and glowing. The same hand-drawn colored pencil and ink drawing style as the reference, soft shading, warm golden light from the upper left, no thick outlines. Seen from the front, perfectly round, centered with a wide empty margin on every side. Flat, solid pure black background with nothing else in the picture. No girl, no hands, no logos, no text.

Family friendly for ages 6 and up.
```

## 5. Videos: the shared head, then one motion per clip

Paste the head first, then the clip's MOTION. The length line is the tool's job (it writes it from the duration), so it is not typed here.
```
IMAGE TO VIDEO REQUEST: ONE SHORT ANIMATION CLIP.

WHAT THIS IS
A 2D sprite animation of the exact character in the attached first-frame image, preserving her exact face, proportions, hair, outfit, accessories, and hand-drawn colored pencil and ink caricature style throughout every frame.

CAMERA AND BACKGROUND
Locked static camera with zero movement. The character stays facing left with her feet planted on the exact same spot on a flat, solid pure magenta background with no shadows, lighting changes, or visual effects. Silent clip.
```
The mouth moves on the line (the voice is a game clip, recorded by you); the video itself stays silent. Every motion ends on the start stance and is held, because the last frame is a hard rule and the prompt only a suggestion. Every clip below starts and ends on the hero picture unless it says otherwise.

### Move 1: Sneaky Nose Boop (Basic, 4 s limit, plan about 2.6 s). Line "Boop!" (already in the game)

| # | Part | Made by | Seconds | What you see |
|---|---|---|---|---|
| 1 | tiptoe dash | game | 0.5 | Rose creeps over to the monster |
| 2 | boop | clip 1 | 1.5 | Rises on tiptoes, one finger taps the nose, says "Boop!"; hit freeze; BOOP! text |
| 3 | steal | game | 0.3 | A small speed arrow slides from the monster to Rose |
| 4 | dash home | game | 0.3 | Runs back |

Clip 1. First picture hero, last picture hero, 5 s.
```
MOTION: SNEAKY NOSE BOOP
She smiles a sly grin, rises onto her tiptoes with her eyes fixed on the monster in front of her, and smoothly extends her near arm straight forward at nose height, tapping the air once with a single extended index finger while shouting "Boop!" with her mouth open wide. Without repeating the tap, she pulls her arm back, settles onto flat feet and returns to her starting stance with both hands relaxed at her sides, and holds that pose for the rest of the clip.
```

### Move 2: Supersonic Raspberry (first skill, 5 s limit, plan about 5 s). Line "Pbbbbbt!" (new; you record it)

| # | Part | Made by | Seconds | What you see |
|---|---|---|---|---|
| 1 | blow | clip 2 | 3.0 | Fists on hips, leans toward the monster, cheeks puffed, tongue out, a long loud raspberry |
| 2 | rings | game, picture R1 | 0.5 | Three pink sound rings fly from her mouth to the monster |
| 3 | hit | game | 0.7 | PBBBBBT! text, screen shake, the monster is knocked back a little |
| 4 | pips | game | 0.5 | If it was winding up an act, a Composure pip cracks off (two on a Pet Peeve or Detonation) |
| 5 | settle | game | 0.3 | Rings fade |

Clip 2. First picture hero, last picture hero, 5 s.
```
MOTION: SUPERSONIC RASPBERRY
She plants both fists on her hips and leans her upper body forward toward the monster with her eyes fixed on it. She puffs both cheeks out wide, sticks her tongue out and blows one long, loud raspberry with her lips buzzing and her shoulders shaking. Without repeating it, she straightens up and returns to her starting stance with both hands relaxed at her sides, and holds that pose for the rest of the clip.
```

### Move 3: Backup-Lamby Bait & Switch (second skill, 7 s limit per turn, two turns). Lines "Shh, stay put, Lamby!" and "BOOOOO!" (both new; you record them)

| # | Part | Made by | Seconds | What you see |
|---|---|---|---|---|
| This turn | | | about 5.0 | |
| 1 | lob | clip 3 | 3.0 | Lobs Backup Lamby underhand a short way ahead, whispers the line, finger to her lips |
| 2 | flight | game | 0.7 | Backup Lamby arcs out and lands in front of her, upright (picture B1); a small bounce |
| 3 | hide | game | 0.8 | A puff of smoke, Rose is gone; SHHHH... text over the lamb |
| 4 | bait waits | game | 0.5 | Backup Lamby sits there with a blink; tag BAIT on him |
| Next turn, before she picks | | | about 5.5 | |
| 5 | pop in | game | 0.8 | Smoke puff behind the monster, Rose appears; the bait lamb hops away |
| 6 | scare | clip 4 | 2.5 | Crouches, then claws up and leans in, shouts "BOOOOO!" |
| 7 | hit and push | game | 1.0 | Standard Racket hit, BOOOOO! text, the monster slides back 35 ticks on the turn bar |
| 8 | home | game | 0.5 | Rose runs back, smoke fades |

Clip 3, the lob. First picture P1, last picture hero, 5 s. Backup Lamby leaves her hand and stays out of the picture; the game draws the flying lamb and the one sitting on the ground (the build session must add a white rule to `erase_thing`).
```
MOTION: BAIT AND SWITCH, THE BAIT
She holds white Backup Lamby in her near hand and her far hand hangs relaxed at her side. With a sneaky grin and her eyes fixed on the monster, she swings Backup Lamby back and lobs him underhand a short way forward, whispering "Shh, stay put, Lamby!" with her mouth open, then holds the index finger of her far hand up to her lips for one moment with a sly smile. Backup Lamby leaves her hand and does not come back. She ends in her starting stance with both hands empty and relaxed at her sides, and holds that pose for the rest of the clip.
```

Clip 4, the leap out. First picture hero, last picture hero, 5 s.
```
MOTION: BAIT AND SWITCH, THE LEAP OUT
Both of her hands are empty. She bends her knees into a low crouch, then straightens up fast and leans her whole body forward toward the monster with both arms raised and her fingers curled like claws, her eyes wide and her mouth open wide, shouting "BOOOOO!". Without repeating the scare, she returns to her starting stance with both hands empty and relaxed at her sides, and holds that pose for the rest of the clip.
```

### Move 4: Mega Whoopee-Cushion Trap (Capstone, 10 s, full screen). Lines "Everybody sit down!" and "Master of mischief!" (both new; you record them)

| # | Part | Made by | Seconds | What you see |
|---|---|---|---|---|
| 1 | lights down | game | 0.6 | The battle dims to a stage spotlight on Rose |
| 2 | slide | clip 5 | 2.4 | Crouches, pushes both palms along the floor, says "Everybody sit down!" |
| 3 | cushion crosses | game, existing whoopee picture | 1.4 | A giant pink whoopee cushion slides across the screen under every monster |
| 4 | brace | clip 6 | 1.4 | Hands over her ears, eyes squeezed shut, shoulders up |
| 5 | the blast | game | 2.2 | The monsters sit down on it, a tuba-sized PFFFFRT!, screen shake, white flash, monsters pop up and wobble back embarrassed; stances drop |
| 6 | pose | clip 7 | 1.6 | Proud chin-up pose, fists on hips, says "Master of mischief!"; MASTER OF MISCHIEF tag |
| 7 | lights up | game | 0.4 | The battle brightens again |

Clips 5, 6 and 7 are separated by game parts, so no two body clips ever play back to back.

Clip 5, the slide. First picture hero, last picture hero, 5 s.
```
MOTION: WHOOPEE CUSHION, THE SLIDE
Both of her hands are empty. She crouches low and pushes both palms forward and down along the floor, as if sliding a giant mat across the ground, with a sneaky giggling grin and her eyes fixed on the monsters in front of her, saying "Everybody sit down!" with her mouth open wide. Without repeating the push, she straightens up and returns to her starting stance with both hands relaxed at her sides, and holds that pose for the rest of the clip.
```

Clip 6, the brace. First picture hero, last picture hero, 5 s.
```
MOTION: WHOOPEE CUSHION, THE BRACE
Both of her hands are empty. She clamps both hands tightly over her ears, squeezes her eyes shut and scrunches up her face with her shoulders pulled up toward her ears, and holds the brace for one long moment. Then she lowers her hands and returns to her starting stance with both hands relaxed at her sides, and holds that pose for the rest of the clip.
```

Clip 7, the pose. First picture hero, last picture hero, 5 s.
```
MOTION: WHOOPEE CUSHION, THE POSE
Both of her hands are empty. She lifts her chin, puts both fists on her hips and grins a big proud cheeky grin with bright eyes, shouting "Master of mischief!" with her mouth open wide, and holds the proud pose for one moment. Then she lowers her fists and returns to her starting stance with both hands relaxed at her sides, and holds that pose for the rest of the clip.
```

## 6. What to send back

1. Each picture or video you keep, named as above (P1, B1, R1, clip 1 to clip 7), to the Sonnet thread that builds the moves. Send the fal seed and request id with each video.
2. For any video that misses, send the first and last pictures you sent and the frame where it went wrong. Do not reword the prompt first: the last picture decides, and hands are the usual cause.

## 7. Notes (for the next Claude session)

- Existing game pieces kept: the giant whoopee cushion picture (`art/raw/stage/rose-whoopee.png`, pink, seen from above) and the Capstone's cross, drop, flash, shake and text steps in `data/moves/move-mega-whoopee-cushion-trap.json`. The old one-clip bodies (`rose_boop`, `rose_raspberry`, `rose_baitswitch`, `rose_whoopee`, from the retired pipeline) stay until the baked parts replace them.
- Needs building: the Capstone's lights, brace and "monsters sit down on it" beats (the current set piece only slides and drops the cushion); Bait & Switch split into a this-turn part and a next-turn part with the smoke poofs; the new `rose-backuplamby` picture; `rose/ripple` has a prompt but no picture file in `art/`; a white `--erase` rule for Backup Lamby after the lob.
- Plans here are proposals Tom has not reviewed one at a time (CLAUDE.md "Designing a move"): his go on 12-01 16:23 is to make the assets himself, not to build them into the game. Build only when he sends the files and says go.
- Draft prompts still in `data/guide-anims.json` for these four moves are the old one-clip versions (index-finger tap, raspberry then arms crossed, crouch with worn Lamby, mat slide with a hold-nothing ending). This sheet replaces them when the Build tab plans are written.
- Old kit text says "tattered Lamby hides with Rose" (battle-spec-v11 and the Bait & Switch description in `data/b3-kit-rose.js`); the plan here has Backup Lamby only. If Tom agrees, reword the description in the same build.
