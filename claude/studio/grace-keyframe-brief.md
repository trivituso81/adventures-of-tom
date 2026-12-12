# Grace keyframe brief

Dec 10, 2026 · for Tom Rivituso · repo copy: `claude/studio/grace-keyframe-brief.md`

## What this brief is for

This brief lists every keyframe and prop picture needed for all three of Grace's battle Vibes: Squishy Collector (6 moves), Craft Artist (6 moves) and Stage Performer (6 moves). Gemini paints them one move at a time; Claude turns them into the animation. None of Grace's 18 moves has been made by this process yet. The old Grace clips (NeeDoh Stretch Pass, Glitter-Brush Flick, Crunchy Sugar-Cube Pop, the old dumpling and squeeze clips) are retired by this set, not patched.

**The game.** The Adventures of Tom is a phone RPG starring Tom's real family, painted in a realistic caricature style: an oversized head, a slim body, soft shading and warm light from the upper left. Grace is Tom's niece: 9 years old, 4 ft 2, bright and bossy, a gymnast and dancer, a squishy collector, an artist who loves to bedazzle, in her first year of violin, and she makes pretend YouTube videos for fun.

**How a battle move is built.** A move is a short timeline, 4 to 10 seconds long:

1. **Keyframes:** still pictures of Grace in each key pose of the move. These are what this brief asks for.
2. **Bridges:** a video model animates between two keyframes. The first and last frame of each bridge video are the two keyframes, exactly. Each bridge is one action, about 1.5 seconds as made, then sped up or slowed in the game (never faster than about 4 times).
3. **What the game draws:** anything that leaves Grace's hands or is not part of her body: a thrown squishy, glitter, stickers, glue, light, sound waves, curtains, words, bursts, glows. The game draws these over the video from separate prop pictures. They never appear in a keyframe except while held.
4. **Mouths:** when Grace speaks in a held pose, the game swaps two pictures of that pose, mouth closed and mouth open. The open picture differs from the closed one at the mouth only.
5. **Travel:** when Grace cartwheels, runs or leaps to a monster, the game carries her across the field. Every keyframe stays on the anchor's spot; a bridge never travels.

**How to read a move entry.** Each move has:

- the story in one line, its length and its spoken line (a draft until Tom approves it; Grace's voice is the ElevenLabs voice Ivy);
- a table of keyframes, each with a file name, the pose, the hands and prop, the face and the mouth;
- a table of bridges: which keyframe to which, the one action, and when it shows on screen;
- the prop pictures to paint separately;
- staging constraints and earlier notes, so the new keyframes avoid known problems.

**Standing** means Grace's own standing pose, the anchor below. Every Grace move starts and ends on it, empty-handed: every held prop comes out from behind her back in the first bridge and goes back behind her back in the last one (her outfit has no pockets).

## Grace character lock

**The anchor.** `art/raw/stage/studio-grace-idle-grey.png` in `trivituso81/adventures-of-tom` (branch `main`). Public link to attach to Gemini: https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-grace-idle-grey.png

It is the first frame of her battle idle video (`art/raw/clips/own-grace-idle-t1.mp4`, the idle the game plays), keyed from magenta onto flat grey with nothing moved or scaled, so every keyframe made from it lines up with her idle exactly.

| Measure (720 x 1280 canvas) | Value |
| --- | --- |
| Canvas | 720 x 1280 PNG, flat #808080 to every edge |
| Feet row (lowest shoe sole) | y 1095 |
| Top of hair | y 344 |
| Figure height | 752 px |
| Feet x-centre (the two shoes) | x 369.5 (shoes span x 282 to 457) |
| Figure x-centre (widest extent) | x 357 (figure spans x 200 to 514) |
| Head (top of hair to chin) | about one third of her height |

**Body and face.** A 9-year-old girl in the game's caricature proportions: a big head (about one third of her height), slim body, thin arms and legs. Big round blue-grey eyes with dark upper lashes, light brown brows, soft rosy cheeks, a small rounded nose, a small closed-lip smile. Long wavy light-brown hair with golden highlights, side part, falling well past her shoulders with a few strands in front. A small dark stud earring on the visible ear. She stands relaxed, feet a little apart, arms loose at her sides, three-quarter view facing the viewer's left.

**Default outfit (every frame of every Vibe).**

| Item | Lock |
| --- | --- |
| Top | Loose pale pink short-sleeved crew-neck t-shirt with a soft lavender flower print, untucked |
| Bottom | Ankle-length dark plum-brown leggings with a small pale pink and lilac flower print |
| Shoes | Chunky cream sneakers with one velcro strap across the top and white laces |
| Accessories | Three thin gold bangles on the near wrist; a small dark stud earring |
| Never | No logos, no words, no hoodie, no keychain, no hair tie, no jewellery beyond the bangles and the earring |

**The near-hand marker (Grace's wristwatch).** The near hand is the one on the picture's right, closest to the viewer; it wears the three thin gold bangles, so the sheets call it the **bangle hand**. The far hand is the other. Every keyframe says what both hands do. A prompt names the hand by the bangles, never by left or right: in Tom's sets a visible mark worked where "the hand nearer the viewer" did not.

## Per-Vibe outfit locks

| Vibe | Anchor | Why |
| --- | --- | --- |
| Squishy Collector | Base anchor `studio-grace-idle-grey.png`. No Vibe anchor. | The squishies are the costume. |
| Craft Artist | Base anchor `studio-grace-idle-grey.png`. No Vibe anchor. | Same reason. |
| Stage Performer | Base anchor `studio-grace-idle-grey.png`. No Vibe anchor. | Same reason. A 9-year-old dances in her everyday clothes. |

Decision (Claude's): no Vibe outfits for Grace. Every move starts and ends on her battle idle video, which is in the default outfit; a Vibe outfit would change her clothes on screen at both ends of every move. Star Baker has exactly this open problem (his apron has no idle video). If a Vibe outfit is wanted later, it needs a new empty-handed anchor `<vibe>-idle.png` AND a matching idle video first.

## Rules for every keyframe

Every keyframe is an edit of Grace's anchor: same canvas, same size, same spot, same look. The video model treats the first and last pictures as fixed, so any drift between keyframes becomes a jump on screen.

| Rule | Detail |
| --- | --- |
| Canvas | 720 x 1280 pixels (portrait 9:16), PNG. A JPEG or a bigger 9:16 picture is fine: Claude converts it. |
| Background | Flat solid grey #808080 to every edge. No floor, no shadow, no gradient, no vignette. |
| Start from the anchor | Edit `studio-grace-idle-grey.png`. Keep her face, head size, body proportions, hair, outfit and drawing style exactly. Change only what the pose needs. |
| Same size and spot | Her lowest foot stays on row 1095, she stays 752 px tall and centred on the same x (feet x-centre 369.5). A crouch, a lean or a lunge bends the body; it never shrinks or moves the figure. The one exception is jhc-B (upside down): her hands are on row 1095 instead of her feet. |
| Whole body | Head to shoes in frame with a clear margin. Nothing cropped, including a flung arm, a kicked leg or a held prop. |
| Facing | She faces the viewer's left in three-quarter view, toward the monsters, as in the anchor. Never turn her to face right. |
| Outfit | The default outfit in every frame (table above), bangles included. |
| Arms | No arms raised above her head: her head is a third of her height, so a hand above it looks wrong. Jazz hands, reveals and cheers stay at shoulder height. |
| Props | At most one held prop per keyframe, clearly separate from the body, held the same way in every keyframe of the move. A prop is the real object at a size a 9-year-old holds and uses the real way, a little oversized at most. Its working part (the box opening, the brush bristles, the scissor blades) faces the monster and the viewer. |
| Faces | Eyes open unless the entry says shut. Clear, warm faces in the painted look, the way a real child makes the face: never cartoonish, manic, scary or smug, never half-closed eyes. A surprised face is subtle: brows up a little, eyes a little wider. |
| Mouth | Nothing held in front of her mouth or chin while she speaks. |
| Mouth pairs | Where an entry lists a talk picture (for example bbp-C and bbp-Copen), the open one is a mouth-only edit: every pixel outside the mouth and jaw identical to the closed one. Claude composites it either way. |
| Never in a keyframe | Motion lines, blur, sparkles, glitter in the air, smoke, glows, words, a second copy of a prop, the thing she throws once it leaves the hand, any other person, any floor or setting. |

**Prop pictures** (the things the game draws) follow the same canvas and grey background: one object per file, centred, whole, painted in the same warm painted style as Grace, never a pencil sketch or flat cartoon. The object fills most of the canvas; the game scales it. Label art is original, never a copied brand label.

## Staging constraints for Grace (from the real fight)

| Constraint | What it means for her keyframes |
| --- | --- |
| Tom stands just behind her | In the real fight formation the family stands in one slanted line and Tom is drawn over Grace's near side (the picture's right). Anything she holds out on her near side at full reach, or keeps behind her back, is partly hidden. Keep held props at her chest or on her far side, toward the monsters. |
| Things sent to the family | A thing she sends to a family member (NeeDoh Stretch Pass, the golden squishy's light) is game-drawn and travels in a high arc above everyone's heads. She never reaches toward the family. |
| No touching | Two characters never touch. Nothing is handed from hand to hand. |
| One figure size | An earlier set of Grace clips changed size between idle and guard (fixed by gracefit1). Every keyframe keeps the anchor's 752 px height. |
| Kid-real moves only | Every move is something a real 9-year-old does or knows (a "heel click" was rejected). |
| Write what should be seen | An old Grace prompt with "the tip of her tongue poking out in concentration" gave a girl sticking her tongue out. Never write tongue, and never a novelist's hint: name brows, eyes and mouth plainly. |
| An attack reads as an attack | The old Crunchy Sugar-Cube Pop video "doesn't come across like an attack move at all": eyes on the monster, a wind-up, the body going toward it, a held hit pose. |

## Delivery

| What | Where and how |
| --- | --- |
| Make | In Gemini, one move at a time: attach `studio-grace-idle-grey.png` and this brief, ask for that move's keyframes and props by file name. |
| Send | Zip the approved pictures of one move and attach the zip to Claude in the chat with "Keyframes for <move code> attached" (for example "Keyframes for bbp attached"). No github.com upload. |
| Names in the zip | `<move code>-<frame>.png` (or .jpeg), for example `bbp-A.png`, `bbp-Copen.png`; props `<move code>-prop-<thing>.png`, for example `bbp-prop-bun.png`. |
| Squishy Collector folder | `art/raw/keyframes/grace-squishy-collector/` |
| Craft Artist folder | `art/raw/keyframes/grace-craft-artist/` |
| Stage Performer folder | `art/raw/keyframes/grace-stage-performer/` |
| Keeping an old picture | Say so instead of sending it again. |

What Claude does with the zip (free, no spend):

1. **Resize:** every picture to 720 x 1280 PNG (box filter).
2. **Background:** the grey connected to the border, within 14 levels of #808080, snapped to exactly #808080.
3. **Auto-shift:** each figure keyframe is aligned to the anchor (feet row 1095, feet x-centre 369.5) by up to plus or minus 6 px. A picture more than 6 px off goes back to Tom with the measurement; nothing is redrawn. A wide stance, a lunge, a one-foot pose or the upside-down jhc-B aligns its feet (or hands) row only.
4. **Mouth-only composite:** every `*open` picture is lined up to its closed twin on the upper face, then only its mouth and jaw are pasted onto the closed picture (hard outer edge, 4 px feather inside); every other pixel is identical to the closed picture, and the script asserts it.
5. **Props:** resized and background-snapped only.
6. **Check:** `piccheck` (no ghost shapes, flat background, feet row) and a look at the whole set side by side. A picture that fails goes back to Tom with the reason; nothing is fixed by guessing. Record: `claude/studio/<code>-keyframes-prep.md`.
7. **Commit** the prepped PNGs to the Vibe's folder.

Then the paid steps, each quoted before any spend:

1. **Quote:** Claude writes `claude/studio/<code>-bridges.json` and a plan with each bridge's first frame, last frame, motion prompt and on-screen time, prices it with fal's estimate (H3 Max bills about $0.08 per second delivered; a bridge is about $0.08 to $0.13), says the total in the chat and waits for Tom's OK.
2. **Bridges:** one pass per bridge on fal `minimax/h3-max/image-to-video`, 768P, seed 1, prompt expansion off, first and last frame locked to the two keyframes, physical motion words only (no left or right, no feelings). Every paid request is logged in `claude/studio/fal-spend.json`; Claude alerts Tom when one move passes $2.
3. **Tom's QA:** the raw bridges go to Tom before anything else is paid. A failed bridge gets one retry that changes only the prompt, quoted again.
4. **Cut-out:** a Bria matte of each bridge Tom passed (about $0.13 each), then the frames are picked and baked.
5. **Wire and test:** the move file is written from the timings below with the props, line and game-drawn effects; a test is added; the move is recorded in real fights at the iPhone Duo size (951 x 648) and scored by a separate critic.
6. **Reel:** BATTLE LAB, SOLO, Grace, then REEL plays every finished move of the Vibe in a row.

Rough cost: each move has 3 or 4 bridges, about $0.25 a bridge with its cut-out, so about $0.75 to $1.00 a move and about $16 for all 18 (64 bridges). Repeated actions (squeezes, snips, claps, strokes) reuse one bridge played forward and back for free.

## Master move table

| Vibe | Move | Code | Slot | Length |
| --- | --- | --- | --- | --- |
| Squishy Collector | Bao-Bun Squishy Pop | bbp | Basic | 4.0 s |
| Squishy Collector | NeeDoh Stretch Pass | nsp | Skill 1 | 5.0 s |
| Squishy Collector | Sparkle-Gel Mochi Bounce | smb | Skill 2 | 5.0 s |
| Squishy Collector | Crunchy Sugar-Cube Pop | csp | Skill 3 | 7.0 s |
| Squishy Collector | Mystery Blind-Box Unbox | bbu | Skill 4 | 7.0 s |
| Squishy Collector | Ultra-Rare Golden Squishy Share | gss | Capstone | 10.0 s |
| Craft Artist | Glitter-Brush Flick | gbf | Basic | 4.0 s |
| Craft Artist | Safety-Scissor Trim | sst | Skill 1 | 5.0 s |
| Craft Artist | Open-String Violin Screech | ovs | Skill 2 | 5.0 s |
| Craft Artist | Sticker-Book Collage Bomb | scb | Skill 3 | 7.0 s |
| Craft Artist | Bedazzle-Gun Glue Trap | bgt | Skill 4 | 7.0 s |
| Craft Artist | Masterpiece Portrait Makeover | mpm | Capstone | 10.0 s |
| Stage Performer | Jazz-Hands Cartwheel | jhc | Basic | 4.0 s |
| Stage Performer | Five-Six-Seven-Eight! | fse | Skill 1 | 5.0 s |
| Stage Performer | Hip-Hop Isolation Pop | hip | Skill 2 | 5.0 s |
| Stage Performer | Showstopper Ringmaster Belt | srb | Skill 3 | 7.0 s |
| Stage Performer | Good-Scrunchie Pirouette | gsp | Skill 4 | 7.0 s |
| Stage Performer | Triple-Threat Encore Finale | tte | Capstone | 10.0 s |

Every Capstone opens with the 1.5 s banner the game already makes; its 10 seconds start after the banner.

Totals: 66 keyframes and 18 prop pictures (Squishy Collector 22 and 6, Craft Artist 22 and 9, Stage Performer 22 and 3), and 64 paid bridges.

## Squishy Collector

Grace as a proud squishy collector: every squishy is a real kind of squishy a kid owns, held carefully and shown off like treasure. Six moves, 22 keyframes, 6 prop pictures.

### Bao-Bun Squishy Pop (bbp), Basic, 4.0 s

Grace squeezes a bao-bun squishy flat twice, flings it underhand, it bounces off the monster and puffs back up. Line: "So satisfying!" from 1.8 s for 1.0 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| bbp-A | Standing | Both hands cup the bao-bun squishy at chest height (a round soft white steamed-bun squishy with a pinched top and a small pink smiley face, about grapefruit size), smiley face toward the viewer | Eager bright grin, eyes open, on the bun | Closed |
| bbp-B | Standing, shoulders lifted, elbows a little out | Palms pressed flat together at chest height, the bun squashed flat between them, bulging out at the sides | Concentrating grin with teeth showing, eyes open, on the bun | Closed |
| bbp-C | Follow-through of an underhand fling, leaning a little forward | Far arm swung forward and up to chest height toward the monster, hand open and empty; bangle hand back beside her hip for balance | Delighted: brows up, eyes open, on the monster, big smile | Closed |
| bbp-Copen | Same as bbp-C | Same | Same | Open, a happy round "so" |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to bbp-A | Both hands come out from behind her back holding the bun up to her chest | 0.0 to 0.5 s |
| bbp-A to bbp-B | Both palms press together and squash the bun flat (played forward, back, forward: two squeezes) | 0.5 to 1.3 s |
| bbp-B to bbp-C | The far arm swings the bun down and forward in one underhand fling to chest height and the hand opens (release at full reach, 1.6 s; the bun is erased from the clip there) | 1.3 to 1.7 s |
| bbp-C to standing | Both arms come down to her sides | 3.1 to 4.0 s |

Prop: **bbp-prop-bun**, the same bao-bun squishy, round and plump. The game flies it from her far hand, squashes it on the monster, bounces it off and puffs it back to full size.

### NeeDoh Stretch Pass (nsp), Skill 1, 5.0 s

Grace stretches a NeeDoh long like taffy, snaps it back and pops it straight up, and the game sails it over the family to the one she picks, who jumps up the turn bar. Line: "Tag! You're it!" from 2.0 s for 1.1 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| nsp-A | Standing | Both hands hold the NeeDoh at chest height (a round squishy stress ball, translucent teal, about orange size) | Bright grin, eyes open, on the NeeDoh | Closed |
| nsp-B | The stretch, standing tall | Both hands pulled apart at chest height, the NeeDoh stretched long between them like taffy, about her shoulder width, thinning in the middle | Effortful happy grin, teeth showing, eyes open, on the stretch | Closed |
| nsp-C | The pop, standing tall | Both hands open and empty at shoulder height in front of her, palms up, having popped it straight up | Excited: brows up, eyes open, looking up | Closed |
| nsp-Copen | Same as nsp-C | Same | Same | Open, calling out |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to nsp-A | Both hands come out from behind her back with the NeeDoh to her chest | 0.0 to 0.5 s |
| nsp-A to nsp-B | Both hands pull slowly apart, stretching the NeeDoh long | 0.5 to 1.5 s |
| nsp-B to nsp-C | Both hands snap together and push up, popping the NeeDoh straight up out of her palms (release 1.75 s; erased from the clip there) | 1.5 to 1.9 s |
| nsp-C to standing | Both arms come down to her sides | 3.6 to 5.0 s |

Prop: **nsp-prop-needoh**, the same teal NeeDoh, round. The game flies it from her hands in a high arc over the family's heads to the chosen member and lands it with a soft squish and their glow. Earlier note: the old NeeDoh clip had the ball leave her hand inside the video, so it was cut at the video's edge; this set hands it to the game at the release frame.

### Sparkle-Gel Mochi Bounce (smb), Skill 2, 5.0 s

Grace slams a glitter-gel mochi squishy at the ground, it bounces far higher than she expects and bonks the monster on the forehead. Line: "Did you guys SEE that?" from 1.6 s for 1.4 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| smb-A | Wind-up, weight on the back foot | Far hand holds the mochi squishy raised beside her far shoulder, ready to throw down (a clear round gel squishy about tennis-ball size, full of pink and gold glitter); bangle hand loose at her side | Determined grin, eyes open, on the ground in front of her | Closed |
| smb-B | Follow-through of a hard throw at the ground, bent a little forward | Far arm stretched down and forward to knee height, hand open and empty; bangle hand back for balance | Surprised and thrilled: brows up a little, eyes a little wider, looking up toward the monster | Closed |
| smb-Bopen | Same as smb-B | Same | Same | Open, an excited shout |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to smb-A | The far hand comes out from behind her back with the squishy and rises to her shoulder | 0.0 to 0.5 s |
| smb-A to smb-B | The far arm throws the squishy hard straight down at the ground in front of her (release 0.85 s; erased from the clip there) | 0.5 to 0.9 s |
| smb-B to standing | She straightens up and both arms come down to her sides | 4.1 to 5.0 s |

Prop: **smb-prop-mochi**, the same glitter-gel squishy. The game bounces it off the ground at 1.0 s, arcs it up to the monster's forehead at 1.45 s (the hit), then lets it drop and fade.

### Crunchy Sugar-Cube Pop (csp), Skill 3, 7.0 s

Grace punches a crunchy sugar-cube squishy at the monster and crushes it in her fist with a huge CRUNCH that stops the move it was winding up. Line: "Crunchy ones are the BEST." from 2.9 s for 1.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| csp-A | Standing | Both hands hold the crunchy squishy at chest height, showing it to the viewer (a pastel pink cube squishy with a sparkly crunchy sugar-crystal coating, about the size of a baseball) | Eager grin, eyes open, on the monster | Closed |
| csp-B | The crunch: lunge toward the monster, front knee bent | Far arm punched straight out at shoulder height toward the monster, fist clenched hard around the cube, the cube squashed and bulging between her fingers; bangle hand in a fist at her ribs | Fierce, determined: brows down, eyes open on the monster, teeth clenched in a grin | Closed |
| csp-C | Same body as csp-A (face-only edit of csp-A) | Same as csp-A | Proud and pleased: big open-eyed smile | Closed |
| csp-Copen | Same as csp-C | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to csp-A | Both hands come out from behind her back with the cube to her chest | 0.0 to 0.6 s |
| csp-A to csp-B | She lunges and punches the cube out at the monster, squeezing it in her fist (crunch at 1.1 s) | 0.6 to 1.1 s |
| csp-A to csp-B, played backward | The arm pulls back and both hands hold the cube at her chest; then the face swaps to csp-C | 2.2 to 2.8 s |
| csp-C to standing | The cube goes behind her back and her arms come down to her sides | 5.4 to 7.0 s |

Prop: **csp-prop-crunch**, a painted burst of sparkly pink sugar crystals and crumbs flying outward. The game puts it at her fist and on the monster at 1.1 s, with the hit punch, while the monster's wind-up is cancelled and it is pushed back on the turn bar. The cube itself never leaves her hand. Earlier note: Tom rejected the old Sugar-Cube Pop video because "it doesn't come across like an attack move at all"; csp-B must read as a punch.

### Mystery Blind-Box Unbox (bbu), Skill 4, 7.0 s

Grace opens her YouTube unboxing, rips the blind box open at the monsters, and a shower of shiny holo cards blasts the whole row. Line: "Hi guys! Unboxing time!" from 0.7 s for 1.3 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| bbu-A | Standing, presenting to the viewer like a video host | Bangle hand holds the blind box up beside her cheek (a pastel lilac cardboard cube box, about the size of a mug, a big white question mark on the front, front toward the viewer); far hand waving at the viewer at shoulder height | Big bright on-camera smile, eyes open, looking at the viewer | Closed |
| bbu-Aopen | Same as bbu-A | Same | Same | Open |
| bbu-B | The rip: leaning toward the monsters | Both hands hold the box at chest height, its top torn open and flaps bent back, the open top tipped toward the monsters; far hand gripping a torn flap | Thrilled: eyes open and a little wider, on the box opening | Open, a happy gasp |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to bbu-A | The box comes out from behind her back up to her cheek and the far hand comes up to wave | 0.0 to 0.6 s |
| bbu-A to bbu-B | Both hands bring the box down to her chest and tear its top open toward the monsters (burst at 2.4 s) | 2.0 to 2.4 s |
| bbu-B to standing | The box goes behind her back and her arms come down to her sides | 5.6 to 7.0 s |

Prop: **bbu-prop-holocard**, one shiny holographic trading card (rainbow foil, an original sparkly star design, no brand). The game blasts a spinning fan of them from the box opening over the monster row at 2.4 s, and one golden card flips to the family member with the least Pep.

### Ultra-Rare Golden Squishy Share (gss), Capstone, 10.0 s

The stage dims and Grace presents her limited-edition Sparkling Diamond Gold Dumpling Squishy; she lets one family member squeeze it by sending a big golden light-copy of it over to them, then hugs the real one. Line: "Only two in the whole world. Be GENTLE." from 1.0 s for 2.4 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| gss-A | Standing tall, presenting a treasure | Both hands hold the Sparkling Diamond Gold Dumpling Squishy up at chest height toward the viewer (a gold dumpling squishy with pleated top, diamond-shaped sparkles and a small smiling face, about grapefruit size) | Awed and proud: brows up, eyes open and shining, warm smile | Closed |
| gss-Aopen | Same as gss-A | Same | Same | Open |
| gss-B | Standing | Both thumbs press gently into the dumpling, which squishes a little in her hands at chest height | Joyful, eyes open, on the dumpling, big smile | Closed |
| gss-C | The hug: shoulders hunched happily | Both hands hold the dumpling against her cheek on her far side, head tilted onto it | Blissful big smile, eyes shut | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to gss-A | Both hands come out from behind her back with the dumpling up to her chest | 0.0 to 0.8 s |
| gss-A to gss-B | Both thumbs press gently into the dumpling | 3.5 to 4.1 s |
| gss-B to gss-C | Both hands lift the dumpling to her cheek and her head tilts onto it | 6.3 to 7.0 s |
| gss-C to standing | The dumpling goes behind her back and her arms come down to her sides | 8.6 to 10.0 s |

Prop: **gss-prop-dumpling**, the same gold dumpling squishy, round and whole. The game uses it big and glowing: a golden light-copy rises from her squeeze at 4.0 s, floats over the family to the chosen member by 6.0 s, and their heal, cleanse and Pep glow plays 6.0 to 7.5 s, with the battle dimmed and a spotlight on Grace from the banner. The real squishy never leaves her hands. Staging: gss-C keeps the dumpling on her far side so Tom's figure does not cover it.

## Craft Artist

Grace as a serious young artist and bedazzler: every tool is a real kids' craft tool, every result sparkles. Six moves, 22 keyframes, 9 prop pictures.

### Glitter-Brush Flick (gbf), Basic, 4.0 s

Grace flicks a paintbrush loaded with pink glitter paint and splatters the monster. Line: "Do NOT smudge it!" from 1.1 s for 1.3 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| gbf-A | Wind-up, weight on the back foot | Far hand holds a fat paintbrush (wooden handle, bristles loaded with pink glitter paint) cocked back beside her far shoulder, bristles up; bangle hand on her hip | Focused grin, eyes open, on the monster | Closed |
| gbf-B | Follow-through of the flick, leaning forward | Far arm whipped forward at shoulder height toward the monster, brush pointing at it, bristles forward; bangle hand on her hip | Bossy and pleased: brows up, eyes open on the monster, a firm smile | Closed |
| gbf-Bopen | Same as gbf-B | Same | Same | Open, telling it off |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to gbf-A | The brush comes out from behind her back up to her shoulder | 0.0 to 0.6 s |
| gbf-A to gbf-B | The far arm whips the brush forward in one flick (splatter leaves the bristles at 0.85 s) | 0.6 to 0.9 s |
| gbf-B to standing | The brush goes behind her back and her arms come down to her sides | 3.1 to 4.0 s |

Prop: **gbf-prop-splat**, a painted splash of pink glitter paint drops. The game flies it from the bristles to the monster at 0.85 to 1.05 s and leaves the Dazzled status. Earlier note: the old Glitter-Brush Flick clip had the paint leave inside the video (card c-throwstage2); here the paint is the game's from the flick.

### Safety-Scissor Trim (sst), Skill 1, 5.0 s

Grace snips at the monster with kids' safety scissors like a hair stylist, and its shield falls away in zigzag pieces. Line: "Just a little off the top!" from 2.3 s for 1.5 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| sst-A | Standing, reaching toward the monster | Far hand holds kids' safety scissors (bright blue plastic handles, short rounded silver blades) out at shoulder height toward the monster, blades open; bangle hand on her hip | Concentrating: brows knit, eyes open on the monster, lips pressed together | Closed |
| sst-B | Same as sst-A | Same, blades closed (the snip) | Same | Closed |
| sst-C | Standing | Far hand holds the scissors up beside her cheek, blades closed and pointing up, away from her face; bangle hand on her hip | Proud stylist smile, eyes open, on the monster | Closed |
| sst-Copen | Same as sst-C | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to sst-A | The scissors come out from behind her back and the far arm reaches out toward the monster | 0.0 to 0.5 s |
| sst-A to sst-B | The blades snip shut (played forward and back for three snips: 0.8, 1.2, 1.6 s) | 0.5 to 1.7 s |
| sst-B to sst-C | The far arm brings the scissors up beside her cheek | 1.8 to 2.2 s |
| sst-C to standing | The scissors go behind her back and her arms come down to her sides | 4.0 to 5.0 s |

Prop: **sst-prop-snip**, a painted zigzag cut line, white with a pink edge. The game draws one across the monster on each snip; the shield or buff falls off on the third.

### Open-String Violin Screech (ovs), Skill 2, 5.0 s

Grace saws her bow across an open string, a horrible screech rolls over every monster, and she defends herself. Line: "I've only had six lessons, okay?" from 2.8 s for 1.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| ovs-A | Playing position, standing tall | The violin (a small child's violin, warm brown wood) rests on her near shoulder under her jaw, its scroll pointing toward the monster; bangle hand holds its neck; far hand holds the bow resting on the strings near the bridge | Serious, eyes open, on the strings | Closed |
| ovs-B | The screech, shoulders scrunched up | Same hold, the far arm drawn out to full stretch, the bow at its tip on the strings | Wincing hard: eyes squeezed shut, teeth clenched | Closed |
| ovs-C | Standing | Bangle hand holds the violin down at her side by its neck; far hand holds the bow down at her other side | Defensive: brows pinched together, eyes open on the viewer, a pouty frown | Closed |
| ovs-Copen | Same as ovs-C | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to ovs-A | The violin and bow come out from behind her back and the violin settles onto her shoulder | 0.0 to 0.7 s |
| ovs-A to ovs-B | The far arm draws the bow across the strings in one long stroke (screech 0.8 to 2.2 s) | 0.7 to 1.2 s |
| ovs-B to ovs-C | The violin comes down off her shoulder to her side | 2.2 to 2.7 s |
| ovs-C to standing | Violin and bow go behind her back and her arms come down to her sides | 4.2 to 5.0 s |

Prop: **ovs-prop-screech**, one painted jagged sound wave, sour green and purple. The game sends copies rolling slowly over every monster from 0.8 to 2.2 s. Staging: the violin and bow are one instrument and count as one held prop; if a bridge spawns a second bow or drops it, that bridge is retried with the bow named once.

### Sticker-Book Collage Bomb (scb), Skill 3, 7.0 s

Grace shakes her open sticker book at the monster row and a storm of puffy stickers plasters them, googly eyes and all. Line: "Everyone gets googly eyes!" from 3.2 s for 1.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| scb-A | Standing | Both hands hold her sticker book open at chest height, pages turned three-quarters to the viewer and the monsters, full of puffy stickers (hearts, stars, googly eyes) | Excited grin, eyes open, on the monsters | Closed |
| scb-B | The shake: leaning toward the monsters | Both arms push the open book out toward the monsters at chest height, pages facing them | Fierce happy grin, eyes open on the monsters | Closed |
| scb-C | Standing | Both hands hold the book shut flat against her chest | Proud and bossy, eyes open on the monsters, big smile | Closed |
| scb-Copen | Same as scb-C | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to scb-A | The book comes out from behind her back and opens at her chest | 0.0 to 0.6 s |
| scb-A to scb-B | Both arms thrust the open book toward the monsters in one hard shake (stickers fly at 0.9 s) | 0.6 to 1.0 s |
| scb-B to scb-C | The book comes back to her chest and snaps shut | 2.6 to 3.1 s |
| scb-C to standing | The book goes behind her back and her arms come down to her sides | 5.8 to 7.0 s |

Props: **scb-prop-googly** (one puffy googly-eye sticker, white with a black pupil) and **scb-prop-star** (one puffy pink star sticker). The game blasts a storm of both from the book over the row at 0.9 to 2.4 s; stickers land on the ground line and in the air in front of each monster, never stuck to its body.

### Bedazzle-Gun Glue Trap (bgt), Skill 4, 7.0 s

Grace sweeps her bedazzle gun along the monsters' floor and leaves a sparkling line of hot glue and rhinestones. Line: "Careful! It's still wet!" from 2.1 s for 1.5 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| bgt-A | Aiming, leaning a little forward | Both hands hold the bedazzle gun at chest height (a chunky pink plastic craft glue gun with a clear glue stick in the back and a small rhinestone hopper on top), nozzle pointing down at the floor in front of the monsters, trigger showing | Focused, eyes open, on the floor ahead | Closed |
| bgt-B | End of the sweep, leaning further forward | Same hold, the gun swung lower and nearer, nozzle pointing down at the floor close in front of her | Proud grin, eyes open, on the monsters | Closed |
| bgt-Bopen | Same as bgt-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to bgt-A | The glue gun comes out from behind her back up to her chest, nozzle down | 0.0 to 0.6 s |
| bgt-A to bgt-B | The nozzle sweeps slowly in one arc along the floor | 0.6 to 2.0 s |
| bgt-B to standing | The gun goes behind her back and she straightens up, arms at her sides | 4.6 to 6.0 s |

Prop: **bgt-prop-glue**, a long wavy line of clear shiny hot glue lying flat in the floor's perspective, studded with pink, teal and silver rhinestones. The game draws it along the monsters' floor as she sweeps (0.7 to 2.0 s); the rhinestones twinkle 6.0 to 7.0 s.

### Masterpiece Portrait Makeover (mpm), Capstone, 10.0 s

The stage dims, an easel stands between Grace and the monster, she paints its portrait, turns the canvas round to show a sparkly glamour version, and the monster is blasted with a glitter makeover. Line: "Hold that pose. Perfect, don't move." from 0.8 s for 2.0 s, then "Ta-da!" at 5.5 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| mpm-A | Standing at the easel, side-on to it | Far hand holds a fat paintbrush up at chest height toward the monster; bangle hand on her hip | Serious artist: brows a little knit, eyes open on the monster | Closed |
| mpm-Aopen | Same as mpm-A | Same | Same | Open |
| mpm-B | Painting, leaning toward the easel | Far arm reached forward at chest height, brush bristles touching where the canvas stands; bangle hand on her hip | Concentrating smile, eyes open, on the canvas | Closed |
| mpm-C | The reveal | Both arms flung open at shoulder height, palms up toward the easel, brush still in the far hand | Huge proud smile, eyes open on the viewer | Open, "Ta-da!" |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to mpm-A | The brush comes out from behind her back up to her chest | 0.0 to 0.6 s |
| mpm-A to mpm-B | The far arm reaches forward and dabs the brush on the canvas (played forward and back: four strokes) | 2.9 to 5.0 s |
| mpm-B to mpm-C | Both arms fling open wide at shoulder height | 5.0 to 5.5 s |
| mpm-C to standing | The brush goes behind her back and her arms come down to her sides | 8.6 to 10.0 s |

Props: **mpm-prop-easel** (a wooden kids' easel with a blank white canvas, three-quarter view, canvas toward the viewer), **mpm-prop-portrait** (the finished canvas: a child's bright painting of a smiling blob monster with long lashes, rosy cheeks, a pink bow and glitter, in a kid's paint style) and **mpm-prop-glitterblast** (a painted burst of pink, gold and silver glitter). The game stands the easel on the open grass between Grace and the monster from 0.3 s, swaps the canvas to the portrait as it turns round at 5.4 s, and blasts the glitter on the monster at 5.8 s (the heavy hit, punch and slow), then the easel fades out by 9.0 s. The easel never stands in front of a family member.

## Stage Performer

Grace as a dancer and recital star in her everyday clothes: every move is a real dance or gymnastics move a 9-year-old learns in class, done with total confidence. Six moves, 22 keyframes, 3 prop pictures.

### Jazz-Hands Cartwheel (jhc), Basic, 4.0 s

Grace cartwheels across the field, her feet sweep over the monster's head at the top, and she lands in jazz hands. Line: "Ta-Ta, are you WATCHING?" from 1.0 s for 1.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| jhc-B | Mid-cartwheel, upside down, side-on to the viewer | Both hands flat on the floor at row 1095, arms straight, body upside down with legs in a wide V straight up, hair hanging down | Focused grin, eyes open | Closed |
| jhc-C | The landing, feet apart, knees a little bent | Both hands up beside her face at shoulder height, fingers spread wide (jazz hands), palms toward the viewer | Big showtime smile, eyes open on the viewer | Closed |
| jhc-Copen | Same as jhc-C | Same | Same | Open, calling out |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to jhc-B | She kicks into a cartwheel: hands go down to the floor and her legs swing up into a V | 0.0 to 0.5 s (the game carries her to the monster; her feet pass over its head at 0.5 s, the hit) |
| jhc-B to jhc-C | Her legs come over and she lands on her feet, hands springing up into jazz hands | 0.5 to 0.9 s |
| jhc-C to standing | Her hands come down to her sides | 2.9 to 3.3 s (then her run video takes her home, 3.3 to 3.7 s) |

Props: none; the game draws the painted hit burst and the Airborne status. Staging: jhc-B is the one keyframe whose hands, not feet, are on row 1095; her legs must stay inside the frame with a margin.

### Five-Six-Seven-Eight! (fse), Skill 1, 5.0 s

Grace counts herself in like a dance teacher, clapping each count, and kicks the monster on EIGHT. Line: "Five, six, seven, EIGHT!" from 0.7 s for 1.5 s, one word a clap, EIGHT on the kick.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| fse-A | Standing tall | Both hands apart at chest height, palms facing each other, ready to clap | Bright focused smile, eyes open on the monster | Closed |
| fse-B | Same as fse-A | Palms clapped together at chest height | Same | Closed |
| fse-Bopen | Same as fse-B | Same | Same | Open (the game pastes it on each count word) |
| fse-C | High kick toward the monster, standing on the near leg | Far leg kicked straight up and forward toward the monster at chest height; both arms out to the sides at shoulder height for balance | Fierce joyful grin, eyes open on the monster | Open, shouting |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to fse-A | Both hands come up in front of her chest | 0.45 to 0.7 s (after her run video brings her to the monster, 0.0 to 0.45 s) |
| fse-A to fse-B | One clap (played forward and back for three claps: 0.9, 1.3, 1.7 s) | 0.7 to 1.8 s |
| fse-B to fse-C | One high kick forward (contact at 2.2 s) | 1.8 to 2.2 s |
| fse-C to standing | The leg comes down and her arms come to her sides | 3.0 to 3.9 s (then her run video takes her home, 4.0 to 4.4 s) |

Props: none; the game draws the painted hit burst and the turn-bar swap with the next monster. Staging: fse-C must keep the kicked foot inside the frame with a margin; the kick is at chest height, not over her head.

### Hip-Hop Isolation Pop (hip), Skill 2, 5.0 s

From her spot, Grace hits three hip-hop moves on three beats, a chest pop, an arm wave and a sneaker stomp, and each beat lands on the monster. Line: "Pop! Wave! STOMP!" one word on each pose (0.6 s, 1.3 s, 2.2 s).

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| hip-A | Chest pop: chest pushed forward, shoulders back, knees a little bent | Both elbows bent down by her sides, fists loose | Cool confident grin, eyes open on the monster | Open, "Pop!" |
| hip-B | Arm wave, standing tall | Both arms straight out to the sides at shoulder height, the far wrist bent down at the end of the wave | Same, eyes open | Open, "Wave!" |
| hip-C | The stomp landing: far foot stamped down in front, knees bent, leaning toward the monster | Far arm pointing straight at the monster at shoulder height; bangle hand on her hip | Big proud grin, eyes open on the monster | Closed |
| hip-Copen | Same as hip-C | Same | Same | Open, "STOMP!" |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to hip-A | Her chest pops forward and her elbows snap down (beat 1 at 0.6 s) | 0.2 to 0.6 s |
| hip-A to hip-B | A wave rolls from the bangle hand through both shoulders to the far hand (beat 2 at 1.4 s) | 0.7 to 1.4 s |
| hip-B to hip-C | The far knee lifts high and stamps down as the far arm points at the monster (beat 3 at 2.2 s) | 1.5 to 2.2 s |
| hip-C to standing | She straightens up and her arms come down to her sides | 3.8 to 5.0 s |

Props: none; the game draws a painted beat burst on the monster on each beat, a ground shake on the stomp, and the Ruckus and Defense pills. She stays at her spot (no step forward).

### Showstopper Ringmaster Belt (srb), Skill 3, 7.0 s

Grace announces the show into her hairbrush microphone like a ringmaster, then belts one huge note while spotlights sweep the monster row. Line: "Ladies and gentlemen... and MONSTERS!" from 0.7 s for 2.0 s, then a belted "Laaaa!" from 3.3 s for 1.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| srb-A | Presenting, standing tall | Bangle hand holds a pink paddle hairbrush like a microphone at chest height, bristle head up toward her chin but below it; far arm sweeping out toward the monsters at shoulder height, palm up | Big showbiz smile, brows up, eyes open on the viewer | Closed |
| srb-Aopen | Same as srb-A | Same | Same | Open |
| srb-B | The belt: leaning back, chest up, chin up | Same hairbrush hold at chest height; far arm flung out wide at shoulder height | Full voice: eyes open and bright, brows up | Open wide, singing |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to srb-A | The hairbrush comes out from behind her back to her chest and the far arm sweeps out | 0.0 to 0.6 s |
| srb-A to srb-B | She leans back, lifts her chin and flings the far arm out wide | 2.8 to 3.3 s |
| srb-B to standing | The hairbrush goes behind her back and she straightens up, arms at her sides | 5.6 to 7.0 s |

Prop: **srb-prop-spotlight**, a painted cone of warm golden spotlight with soft edges. The game sweeps two over the monster row during the belt (3.3 to 4.9 s, Dazzled) and moves Grace up the turn bar. Staging: the hairbrush stays below her mouth so the mouth swap reads (a prop at the mouth while she speaks is a fault).

### Good-Scrunchie Pirouette (gsp), Skill 4, 7.0 s

Grace shows off her lucky scrunchie, spins one perfect pirouette and finishes poised, with a golden shimmer and an earlier next turn. Line: "My good scrunchie." from 0.7 s for 1.1 s, then "Never fails." from 3.4 s for 0.9 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| gsp-A | Standing | Far hand holds up a fluffy lavender velvet scrunchie at chest height toward the viewer, fingers through it; bangle hand at her side | Earnest and serious, eyes open on the scrunchie | Closed |
| gsp-Aopen | Same as gsp-A | Same | Same | Open |
| gsp-B | Ballet finish: feet together, standing tall, chin up | Both arms open to the sides at shoulder height, softly rounded; scrunchie in the far hand | Proud warm smile, eyes open on the viewer | Closed |
| gsp-Bopen | Same as gsp-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to gsp-A | The far hand comes out from behind her back holding up the scrunchie | 0.0 to 0.6 s |
| gsp-A to gsp-B | She rises onto one foot and spins one full turn in place, arms opening to the sides as she stops | 1.9 to 2.9 s |
| gsp-B to standing | The far hand goes behind her back and her arms come down to her sides | 5.6 to 7.0 s |

Props: none; the game draws the golden Poise shimmer around her (2.9 to 5.4 s) and her turn icon jumping forward. Staging: the spin is the riskiest bridge in the set (a video model may turn her the wrong way or blur her face); gsp-A and gsp-B are both facing the viewer's left, so the spin must end where it started.

### Triple-Threat Encore Finale (tte), Capstone, 10.0 s

Red velvet curtains open on a spotlit Grace; she announces her finale, leaps across the stage onto the monster, and curtsies as roses rain down and the curtains close. Line: "And now... my FINALE!" from 1.3 s for 1.8 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| tte-A | Dramatic opening pose, standing tall, chin up | Far arm stretched out toward the monster at shoulder height, palm up; bangle hand pressed flat on her chest | Grand and earnest: brows up, eyes open on the viewer, big smile | Closed |
| tte-Aopen | Same as tte-A | Same | Same | Open |
| tte-B | The landing: deep lunge toward the monster, front knee bent, back leg long | Both arms flung out wide at shoulder height | Fierce joyful grin, eyes open on the monster | Closed |
| tte-C | The curtsy: one foot crossed behind the other, both knees bent, head dipped a little | Both hands hold out the hem of her t-shirt at her hips | Sweet proud smile, eyes open | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to tte-A | The far arm stretches out and the bangle hand comes to her chest | 0.6 to 1.2 s |
| tte-A to tte-B | One big leap up with legs split in the air, landing in a deep lunge on the same spot (the game carries her to the monster; landing hit at 4.2 s) | 3.4 to 4.2 s |
| tte-B to tte-C | She draws her back foot in behind the front one and dips into a curtsy | 5.6 to 6.4 s |
| tte-C to standing | She straightens up and her arms come down to her sides | 8.4 to 9.2 s (then her run video takes her home, 9.2 to 9.6 s) |

Props: **tte-prop-curtain** (one red velvet theater curtain panel with a gold tassel tie; the game mirrors it for the other side) and **tte-prop-rose** (one long-stemmed red rose). The game dims the battle, swings the curtains open 0.0 to 1.0 s with **srb-prop-spotlight** on Grace (reused, not painted again), lands the heavy hit with a punch, a short slow and a painted burst at 4.2 s, rains roses around her feet with applause 6.4 to 8.2 s, and closes the curtains 9.2 to 10.0 s. Staging: the split in tte-A to tte-B is a small leap so her legs stay inside the frame; it is not a bow (Tom's Three-Tier Showstopper Cake ends in a bow).

## After delivery

Once a move's zip is in the chat, Claude takes the move the rest of the way (the Delivery steps above). Tom's next look is the raw bridges of that move, then the Vibe's reel in the game.
