# Rose's Lamby Lover moves: make-it-yourself sheet (Tom's go, 2026-12-01 15:16)

Everything here follows the approved plans in claude/cozy-rosie-plan.md and the settings of Tom's own fal run (claude/parts-flow-plan.md section 5a). Nothing was generated or built by Claude. Prices are fal's published rates.

## 0. Order to make things in, and what it costs

| Step | Make | Why this order | Cost |
|---|---|---|---|
| 1 | Picture P1: Rose holding both lambs | Every clip starts from it | $0.06 |
| 2 | Clip 1: Lamby Bop | The test the plan asks for before anything else (open question 11: does the video model keep two held lambs without swapping hands?) | $0.70 |
| 3 | If clip 1 keeps both lambs in the right hands: picture P2, then clips 2 to 5 | Same method for the rest | $0.06 + $2.80 |
| 4 | Pictures O1, O2, O3 (lamb pillow, Lamby, Backup Lamby) | Used only by the game's Fort Lamby and Group Hug effects | $0.18 |

First try of everything is about $3.80. If clip 1 swaps hands or merges the lambs, stop and send me the first and last frames before making anything else.

## 1. Settings (the ones that worked in your run; send these to the fal assistant exactly)

| | Pictures | Videos |
|---|---|---|
| Model | `google/nano-banana-2.1/edit` | `alibaba/wan-3.0-prime/image-to-video` |
| Input | The attached picture, unchanged | First frame = the clip's first picture; last frame = the clip's last picture (listed per clip below) |
| Size | resolution 2K, aspect_ratio auto, png, 1 image | 720p, aspect 9:16, duration 5 s (the game tool cuts it to the on-screen length and speeds it up, free) |
| Other | safety_tolerance 4, thinking_level medium | audio off, thinking off, prompt expansion on, safety checker on |
| Seed | n/a | none set; write down the seed fal reports so a good take can be repeated |

The start picture for everything is Rose's approved hero picture (`art/clips/start/rose-hero.png`, 768x1376, flat magenta). Frames sent to the video model must be the same size and in the same place; send me the pictures and I resize them free (no new generation).

## 2. The rule for the whole vibe: which hand holds what (decided here, same in every picture and clip)

| Item | Hand | Look (canon) |
|---|---|---|
| Lamby | Near hand (the hand closest to the viewer; Rose faces left, so it is the hand on the right side of the picture) | Old and well loved: dingy grey-beige matted wool, faded square patch on the tummy, one ear worn thin and droopy, one button eye a different color from the other, faded pink bow tie loose and crooked |
| Backup Lamby | Far hand (the other hand) | New: bright clean white fluffy wool, both ears perky, two matching shiny black button eyes, crisp bright pink bow tie |

Check on every result: Lamby (grey, patched) is in the near hand and Backup Lamby (white) in the far hand, in the first frame, the last frame and all the way between. A swap or a merged blob is a miss. Both lambs are always shown as plush toys: never called "tattered".

## 3. Pictures

### P1: Rose holding both lambs (first and last picture of clips 1, 4 and 5, first picture of clip 2)
Attach `rose-hero.png`.
```
IMAGE EDIT REQUEST: ONE IMAGE. Return exactly one image, nothing else.

ATTACH: the start picture of the character (the reference). Nothing else.

WHAT THIS IS
The attached picture, kept identical: the same character, the same face, the same head size compared to the body, the same hair, the same clothes, shoes and accessories, the same colors, the same proportions, the same hand-drawn colored pencil and ink drawing style, the same facing, the same flat pure magenta (hex FF00FF) background, edge to edge. The character is exactly the same size and in exactly the same place in the picture as in the attached picture. Do not redesign, restyle or move anything.

ADD ONLY TWO THINGS
She holds two plush toy lambs, one in each hand, held out in front of her at waist height a little apart from each other, each about as big as her head. In her near hand she holds LAMBY: old and well loved, dingy grey-beige matted wool, a faded square patch on the tummy, one ear worn thin and droopy, one button eye a different color from the other, a faded pink bow tie that is loose and crooked. In her far hand she holds BACKUP LAMBY: new, bright clean white fluffy wool, both ears perky, two matching shiny black button eyes, a crisp bright pink bow tie. The near hand is the hand closest to the viewer and the far hand is the other one. Both lambs are fully visible: neither is hidden behind her body, arm, head, hair or the other lamb, and they never look alike or merge into one shape. Only the two arms move. Nothing else changes.

EDGES
Crisp, clean outlines all the way around the character and the lambs so the figure can be cut out from the flat background. No glow, no blur, no soft halo, no shadow on the ground, no text, no other props, no other people.

Family friendly for ages 6 and up.
```

### P2: Rose holding only Backup Lamby (last picture of clip 2, first and last of clip 3)
Attach the approved P1 (not the hero), so the size and place carry over.
```
IMAGE EDIT REQUEST: ONE IMAGE. Return exactly one image, nothing else.

ATTACH: the picture of the character holding two plush lambs (the reference). Nothing else.

WHAT THIS IS
The attached picture, kept identical: the same character, the same face, the same head size compared to the body, the same hair, the same clothes, shoes and accessories, the same colors, the same proportions, the same hand-drawn colored pencil and ink drawing style, the same facing, the same flat pure magenta (hex FF00FF) background, edge to edge. The character is exactly the same size and in exactly the same place in the picture as in the attached picture. Do not redesign, restyle or move anything.

CHANGE ONLY ONE THING
Remove LAMBY (the grey-beige patched lamb) from her near hand. Her near hand is now open and empty, hanging relaxed at her side. BACKUP LAMBY (the bright white lamb) stays exactly as it is in her far hand. The near hand is the hand closest to the viewer and the far hand is the other one. Nothing else changes.

EDGES
Crisp, clean outlines all the way around the character and the lamb so the figure can be cut out from the flat background. No glow, no blur, no soft halo, no shadow on the ground, no text, no other props, no other people.

Family friendly for ages 6 and up.
```

### O1, O2, O3: three game-drawn pictures (no Rose in them)
Attach the approved P1 for each, so the lambs match. Each is one picture on flat magenta; the game scales them.

O1, the lamb pillow (pillow rain of Fort Lamby; the two giant lookouts are this same picture scaled up):
```
IMAGE EDIT REQUEST: ONE IMAGE. Return exactly one image, nothing else.

ATTACH: the picture of the girl holding two plush lambs (the reference, for the drawing style and the lamb's look). Nothing else.

Make one new picture: a single plump square-ish pillow made to look like BACKUP LAMBY: bright clean white fluffy wool, perky ears, two shiny black button eyes, a crisp bright pink bow tie, seen from the front, sitting upright. The same hand-drawn colored pencil and ink drawing style as the reference. Flat pure magenta (hex FF00FF) background, edge to edge, the pillow centered and filling most of the picture. Crisp, clean outlines all the way around so it can be cut out. No girl, no other objects, no glow, no blur, no shadow, no text.

Family friendly for ages 6 and up.
```

O2, Lamby with arms wide (a lamb spirit of Lamby Group Hug):
```
IMAGE EDIT REQUEST: ONE IMAGE. Return exactly one image, nothing else.

ATTACH: the picture of the girl holding two plush lambs (the reference, for the drawing style and the lamb's look). Nothing else.

Make one new picture: LAMBY alone, the plush lamb from her near hand (old and well loved: dingy grey-beige matted wool, a faded square patch on the tummy, one ear worn thin and droopy, one button eye a different color from the other, a faded pink bow tie loose and crooked). Seen from the front, standing upright on two stubby legs, both stubby arms stretched wide open as if about to give a big hug, a happy open mouth. The same hand-drawn colored pencil and ink drawing style as the reference. Flat pure magenta (hex FF00FF) background, edge to edge, the lamb centered and filling most of the picture. Crisp, clean outlines all the way around so it can be cut out. No girl, no other objects, no glow, no blur, no shadow, no text.

Family friendly for ages 6 and up.
```

O3, Backup Lamby with arms wide: the same prompt as O2 with the lamb line replaced by:
```
BACKUP LAMBY alone, the plush lamb from her far hand (new: bright clean white fluffy wool, both ears perky, two matching shiny black button eyes, a crisp bright pink bow tie).
```

## 4. Videos: the shared head, then one motion per clip

Paste the head first, then the clip's MOTION. The length line is the tool's job (it writes it from the duration), so it is not typed here.
```
IMAGE TO VIDEO REQUEST: ONE SHORT ANIMATION CLIP.

WHAT THIS IS
A 2D sprite animation of the exact character in the attached first-frame image, preserving her exact face, proportions, hair, outfit, accessories, and hand-drawn colored pencil and ink caricature style throughout every frame.

CAMERA AND BACKGROUND
Locked static camera with zero movement. The character stays facing left with her feet planted on the exact same spot on a flat, solid pure magenta background with no shadows, lighting changes, or visual effects. Silent clip.
```
The mouth moves on the line (the voice is a game clip); the video itself stays silent. Every motion ends on the start stance and is held, because the last frame is a hard rule and the prompt only a suggestion.

### Move 1: Lamby Bop (Basic, 4 s limit, plan about 2.5 s). Line "Lamby bop!"

| # | Part | Made by | Seconds | What you see |
|---|---|---|---|---|
| 1 | dash to the monster | game | 0.4 | Runs over holding both lambs |
| 2 | bop | clip clip 1 | 1.2 | Shouts the line, bops with Lamby while raising Backup Lamby; hit freeze |
| 3 | glow | game | 0.3 | Lamby glows on the hit, the glow streaks to Backup Lamby |
| 4 | heart | game | 0.4 | A heart flies from Backup Lamby to the most hurt family member, who glows (small heal) |
| 5 | dash home | game | 0.4 | Runs back |

Clip 1. First picture P1, last picture P1, 5 s.
```
MOTION: LAMBY BOP
She holds worn Lamby in her near hand and white Backup Lamby in her far hand. With her eyes fixed on the monster in front of her and a determined grin, she shouts "Lamby bop!" with her mouth open wide, raises Backup Lamby high in her far hand, and bops Lamby forward and down once in her near hand, her whole body leaning into the bop. Without repeating the bop, she returns to her starting stance holding both lambs in the same hands and holds that pose for the rest of the clip.
```

### Move 2: Lamby Launch (first skill, 5 s per turn, two turns). Lines "Get 'em Lamby!" and "Give him back!"

| # | Part | Made by | Seconds | What you see |
|---|---|---|---|---|
| This turn | | | about 3.2 | |
| 1 | throw | clip 2 | 2.5 | Lamby by one leg, swung twice over her head, released; Backup Lamby stays in the far hand |
| 2 | flight and bonk | game | 0.4 | The thrown Lamby flies to the monster; light hit |
| 3 | drop | game | 0.3 | Lamby flops at the monster's feet; tag LAMBY DROPPED |
| Next turn, before she picks | | | about 2.2 | |
| 4 | dash | game | 0.4 | Runs over |
| 5 | tackle | clip 3 | 1.2 | Two grabs at the ground; the dropped Lamby disappears as her hand reaches it |
| 6 | shield glow | game | 0.3 | Small shield on Rose |
| 7 | dash home | game | 0.4 | Runs back |

Clip 2, the throw. First picture P1, last picture P2, 5 s. Lamby leaves her hand and stays out of the picture; the game draws the flying and dropped Lamby from a frame of this video.
```
MOTION: LAMBY LAUNCH, THE THROW
She holds worn Lamby in her near hand and white Backup Lamby in her far hand. She grips Lamby by one leg in her near hand, swings him in a big circle over her head twice, then lets go and throws him forward toward the monster, shouting "Get 'em Lamby!" with her mouth open wide, a fierce grin and her eyes fixed on the monster, her whole body following the throw. Lamby leaves her hand and does not come back. Backup Lamby stays in her far hand the whole time. She ends in her starting stance with her near hand open and empty and Backup Lamby in her far hand, and holds that pose for the rest of the clip.
```

Clip 3, the tackle. First picture P2, last picture P2, 5 s.
```
MOTION: LAMBY LAUNCH, THE TACKLE
Her near hand is empty and she holds white Backup Lamby in her far hand. Shouting "Give him back!" with her mouth open wide, a fierce grin and her eyes fixed on the ground in front of the monster, she leans her whole body forward over her planted feet and reaches her near hand out to grab twice in a row, then straightens up. Backup Lamby stays in her far hand the whole time. She ends in her starting stance with her near hand empty and open, and holds that pose for the rest of the clip.
```

### Move 3: Fort Lamby (second skill, 7 s limit, plan about 7 s). Line "Let's build a pillow fort, Lambys!"

| # | Part | Made by | Seconds | What you see |
|---|---|---|---|---|
| 1 | hush | game | 0.4 | Battle dims, a low hum |
| 2 | call | clip 4 | 2.4 | Both lambs raised high, the line |
| 3 | glow | game | 0.6 | The lambs glow |
| 4 | pillow rain | game, picture O1 | 1.8 | The glow bursts into lamb pillows that land one by one around each family member |
| 5 | fort rises | game, picture O1 | 0.8 | A pillow wall rises around the family, two giant lamb pillows on top as lookouts |
| 6 | shields | game | 0.6 | Shield on each family member |
| 7 | settle | game | 0.5 | The fort sinks; a FORT tag on each |

Clip 4. First picture P1, last picture P1, 5 s.
```
MOTION: FORT LAMBY
She holds worn Lamby in her near hand and white Backup Lamby in her far hand. With a big proud grin, she raises both lambs high above her head at once and shouts "Let's build a pillow fort, Lambys!" with her mouth open wide, looking up at them. Without repeating the raise, she lowers both lambs back to her starting stance, each in the same hand as before, and holds that pose for the rest of the clip.
```

### Move 4: Lamby Group Hug (Capstone, 10 s, full screen). Line "Group hug, Lambys!"

| # | Part | Made by | Seconds | What you see |
|---|---|---|---|---|
| 1 | lights down | game | 0.6 | Warm dusk over the whole screen, a heartbeat |
| 2 | squeeze | clip 5 | 2.4 | The line, then both lambs squeezed to her chest |
| 3 | charge | game | 0.8 | Gold pulses and sparkles |
| 4 | lift off | game, pictures O2 and O3 | 1.0 | Two lamb spirits rise from her arms, fly toward the viewer and grow |
| 5 | the big hug | game, pictures O2 and O3 | 2.0 | The two giant lambs, hoof in hoof, arms wide, fill the screen; light rays, swell, flash |
| 6 | hearts | game | 1.4 | Hearts stream to every family member at once: heals, shields, debuffs puff away |
| 7 | home | game | 1.2 | The lambs shrink back into her arms |
| 8 | lights up | game | 0.6 | HUG tag |

Clip 5. First picture P1, last picture P1, 5 s.
```
MOTION: LAMBY GROUP HUG
She holds worn Lamby in her near hand and white Backup Lamby in her far hand. With a huge happy smile she shouts "Group hug, Lambys!" with her mouth open wide, then squeezes both lambs to her chest with both arms, closes her eyes and rocks side to side once. Without repeating the squeeze, she lowers her arms and returns to her starting stance holding both lambs in the same hands as before, and holds that pose for the rest of the clip.
```
The effect itself (plan, option B "Big Squeeze"): every family member heals 30% and is cleansed and shielded for 20% of their HP; at the start of Rose's next turn a warm wave hits every monster. Numbers are confirmed with `node tools/b3-sim.js` when it is built.

## 5. What to send back

1. Each picture or video you keep, named as above (P1, P2, O1, O2, O3, clip 1 to clip 5), to the Sonnet thread that builds the move. Send the fal seed and request id with each video.
2. For any video that misses, send the first and last pictures you sent and the frame where it went wrong. Do not reword the prompt first: the last picture decides, and hands are the usual cause.

## 6. Notes (for the next Claude session)

- Calls made here: two lambs in two named hands (one shared start picture P1, as the plan says); clip 3 ends on P2 (hand empty) because the game draws the retrieval; the lamb pillow, Lamby and Backup Lamby are three standalone pictures (O1 to O3) instead of cutting lambs out of the clips, which are held in hands in every clip and cannot be cut clean.
- The plan has two lambs and the one-held-prop rule of 2026-11-25 says one: clip 1 is the test. If it fails, the next change is one lamb per clip with the other lamb worn flat on the belt, not a new method.
- `data/guide-prompts.json` still holds the first drafts of the four main clip prompts (`move:pocket_pretzel_and_pat`, `move:tattered_lamby_boomerang`, `move:sofa_cushion_citadel`, `move:kingdom_of_ten_thousand_blankets`). Fort Lamby's draft (sets both lambs on the ground and pats them) disagrees with the approved plan (both lambs raised high); this sheet follows the plan. Replace the drafts with these motions when the Build tab plans are written.
- A thrown thing is drawn by the game (CLAUDE.md "A thing that leaves the hand is drawn by the game"): clip 2 needs `--erase` of Lamby after release and a stage object cut from a frame of the same video; Lamby is grey-beige, so `erase_thing` needs a new color rule.
