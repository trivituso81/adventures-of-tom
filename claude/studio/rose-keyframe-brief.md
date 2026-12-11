# Rose keyframe brief

Dec 10, 2026 · for Tom Rivituso · repo copy: `claude/studio/rose-keyframe-brief.md`

## What this brief is for

This brief lists every keyframe and prop picture still needed for Rose's battle moves. Gemini paints them one move at a time; Claude turns them into the animation. It covers only the moves that have no clip of Tom's: two Candy Crusher moves, two Lamby Lover moves, two Prankster moves, and the first turn of Backup-Lamby Bait & Switch (its second turn is Tom's own leap-out video and stays). Rose's 12 moves built on 12-01 and 12-02 from Tom's own clips stay in the game untouched; they are listed in one table below so the split is plain.

**The game.** The Adventures of Tom is a phone RPG starring Tom's real family, painted in a realistic caricature style: an oversized head, a slim body, soft shading and warm light from the upper left. Rose is Tom's niece: 6 years old, 3 ft 4, silly and jumpy, she loves sneaking up to say "Boo!", and she has two lambs: Lamby (old, worn and much loved) and Backup Lamby (brand new). She calls Tom "Tata".

**How a battle move is built.** A move is a short timeline, 4 to 10 seconds long:

1. **Keyframes:** still pictures of Rose in each key pose of the move. These are what this brief asks for.
2. **Bridges:** a video model animates between two keyframes. The first and last frame of each bridge video are the two keyframes, exactly. Each bridge is one action, about 0.92 s as made, then sped up or slowed in the game (never faster than about 4 times). A bridge can also be played backward for free.
3. **What the game draws:** anything that leaves Rose's hands or is not part of her body: a bubble, a wave of cocoa, a blanket, lava, a flying snake, a zap, words, bursts, glows. The game draws these over the video from separate prop pictures. They never appear in a keyframe except while held.
4. **Mouths:** when Rose speaks in a held pose, the game swaps two pictures of that pose, mouth closed and mouth open. The open picture differs from the closed one at the mouth only.
5. **Travel:** when Rose runs to a monster or hops onto a cushion, the game carries her. Every keyframe stays on the anchor's spot; a bridge never travels.

**How to read a move entry.** Each move has:

- the story in one line, its length and its spoken line with its start time and length (★ marks Rose's own line from the game, word for word; every other line is a draft until Tom approves it);
- a table of keyframes, each with a file name, the pose, the hands and prop, the face and the mouth;
- a table of bridges: which keyframe to which, the one action, and when it shows on screen;
- the prop pictures to paint separately, and what already exists and is skipped;
- staging constraints and earlier notes, so the new keyframes avoid known problems.

**Standing** means Rose's own standing pose, the anchor below. Every Rose move starts and ends on it, empty-handed: every held prop comes out from behind her back in the first bridge and goes back behind her back in the last one.

## Kept and briefed: the split

Kept (built 12-01 and 12-02 from Tom's own clips; not in this brief, not remade):

| Vibe | Slot | Move (id) | Tom's clips it plays | Build |
| --- | --- | --- | --- | --- |
| Candy Crusher | Basic | Lollipop Whack (`lamb_tuck_ankle_tackle`) | jol-pull, jol-lick, jol-whack | movefile1 |
| Candy Crusher | Skill 2 | Nerds Toss (`the_floor_is_lava`) | nerds-take, nerds-toss | nerdstoss5 |
| Candy Crusher | Skill 4 | Chocolate Sharesies (`giddyup_tata_launch`) | share-ask, share-smack | sharesiesbake |
| Candy Crusher | Capstone | Ice Cream Fling (`double_lamby_return_cart_blitz`) | ic-take, ic-fling | icfbanner1 |
| Lamby Lover | Basic | Lamby Bop (`pocket_pretzel_and_pat`) | lamby-bop | cozyrosie2 |
| Lamby Lover | Skill 1 | Lamby Launch (`tattered_lamby_boomerang`) | lamby-throw, lamby-tackle | cozyrosie2 |
| Lamby Lover | Skill 4 | Fort Lamby (`sofa_cushion_citadel`) | lamby-fort | cozyrosie3 |
| Lamby Lover | Capstone | Lamby Group Hug (`kingdom_of_ten_thousand_blankets`) | lamby-hug | lambyhug1 |
| Prankster | Basic | Sneaky Nose Boop (`sneaky_nose_boop`) | prank-boop | prankster2a |
| Prankster | Skill 1 | Supersonic Raspberry (`supersonic_raspberry`) | prank-raspberry | prankster2a |
| Prankster | Skill 4 | Backup-Lamby Bait & Switch (`backup_lamby_bait_and_switch`), turn 2 only | prank-leapout | prankster2b |
| Prankster | Capstone | Mega Whoopee-Cushion Trap (`mega_whoopee_cushion_trap`) | prank-slide, prank-brace, prank-pose | whoopee1 |

Briefed here (no clip of Tom's):

| Vibe | Slot | Move (id) | Code | Why it is here |
| --- | --- | --- | --- | --- |
| Candy Crusher | Skill 1 | Giant Bubble-Gum POP! (`giant_bubble_gum_pop`) | gbp | New in spec v12.1, never animated |
| Candy Crusher | Skill 3 | Piping-Hot Cocoa Splash (`piping_hot_cocoa_splash`) | phc | New in spec v12.1, never animated |
| Lamby Lover | Skill 2 | Backup-Lamby Snuggle Tuck (`backup_lamby_snuggle_tuck`) | bst | New in spec v12.1, never animated |
| Lamby Lover | Skill 3 | The Floor Is Lava! (`lamby_floor_is_lava`) | fil | New in spec v12.1, never animated |
| Prankster | Skill 2 | Nana's Joy-Buzzer High-Five (`nanas_joy_buzzer_high_five`) | njb | New in spec v12.1, never animated |
| Prankster | Skill 3 | Rubber-Snake Toss (`rubber_snake_toss`) | rst | New in spec v12.1, never animated |
| Prankster | Skill 4 | Backup-Lamby Bait & Switch, turn 1 (the lob) | bas | Still the old video and a stand-in: Tom's lob video never arrived (ledger, card c-prankster2) |

## Rose character lock

**The anchor.** `art/raw/stage/studio-rose-idle-grey.png` in `trivituso81/adventures-of-tom` (branch `main`). Public link to attach to Gemini: https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-rose-idle-grey.png

It is the first frame of her battle idle video (`art/raw/clips/own-rose-idle-t1.mp4`, the idle the game plays), keyed from magenta onto flat #808080 by `tools/clip-bake/grace_anchor.py` with nothing moved or scaled, so every keyframe made from it lines up with her idle exactly. `piccheck` PASS (no ghost shapes, flat border, feet row 1097).

| Measure (720 x 1280 canvas) | Value |
| --- | --- |
| Canvas | 720 x 1280 PNG, flat #808080 to every edge |
| Feet row (lowest shoe sole) | y 1097 |
| Top (tip of the hair bow) | y 334 |
| Figure height | 764 px |
| Feet x-centre (the two shoes) | x 356.5 (shoes span x 264 to 449) |
| Figure x-centre (widest extent) | x 354.5 (figure spans x 212 to 497) |
| Head (top of hair to chin) | about one third of her height (chin near y 618) |

**Body and face.** A 6-year-old girl in the game's caricature proportions: a big head (about one third of her height), a small slim body, short legs. Big round grey-blue eyes with dark upper lashes, light brown brows, rosy cheeks, a small button nose, a small closed-lip smile, and a small dark beauty mark below the far corner of her mouth. Shoulder-length straight light-brown hair with golden highlights, parted on the side. A pink hairband with a pink bow and a small cream flower cluster on the far side of her head. Her near ear shows through her hair. She stands with both hands clasped in front of her waist, feet a little apart, three-quarter view facing the viewer's left.

**Default outfit (every frame of every Vibe).**

| Item | Lock |
| --- | --- |
| Top | Pink zip-up hoodie with a white bunny print and a few small hearts, ribbed cuffs and waistband, zipped up, hood down behind her neck |
| Bottom | Short cream two-tier ruffled skirt with a tiny orange and pink flower print |
| Legs | Pale pink tights |
| Shoes | Pink sneakers with one velcro strap and white soles |
| Hair | Pink hairband with a pink bow and a small cream flower cluster on the far side |
| Never | No gingham dress (the battle idle wears the hoodie), no logos, no words, no jewellery, no bracelet, no watch, no backpack |

**The near-hand marker.** Rose wears nothing on either wrist (no bracelet, watch or band, and her two hoodie cuffs are the same), so she has no mark like Tom's watch or Grace's bangles. The clearest near-side mark is her **ear**: her near ear shows through her hair and her far ear never does. The sheets call the near hand (the one on the picture's right, closest to the viewer) the **ear-side hand**, and the far hand the **bow-side hand** (the side of her hairband's bow and cream flower). Every keyframe says what both hands do. A prompt names the hand by the ear or the bow, never by left or right.

**Lamby and Backup Lamby** are props, written exactly so, with no other word in front of Lamby:

| Lamb | Look | Hand |
| --- | --- | --- |
| Lamby | Her old, much-loved plush lamb: faded grey-beige fleece, a little flat and matted from years of hugs, floppy ears, about the size of her torso | Ear-side hand |
| Backup Lamby | A brand-new plush lamb: bright white fluffy fleece, a soft pink nose, floppy ears, about the size of her torso | Bow-side hand, or both hands when it is the only prop |

Tom's Lamby Lover rule (12-01) puts Lamby in the near hand and Backup Lamby in the far hand. Decision (Claude's): the new Lamby Lover moves hold one lamb each, the one the move is about, because these keyframes allow at most one held prop. His four kept Lamby Lover moves keep both lambs.

## Per-Vibe outfit locks

| Vibe | Anchor | Why |
| --- | --- | --- |
| Candy Crusher | Base anchor `studio-rose-idle-grey.png`. No Vibe anchor. | The treats are the costume. |
| Lamby Lover | Base anchor `studio-rose-idle-grey.png`. No Vibe anchor. | The lambs are the costume. |
| Prankster | Base anchor `studio-rose-idle-grey.png`. No Vibe anchor. | A prank works best in everyday clothes. |

Decision (Claude's): no Vibe outfits for Rose. Every move starts and ends on her battle idle video, which is in the default outfit; a Vibe outfit would change her clothes on screen at both ends of every move (Star Baker has exactly this open problem: his apron has no idle video). Her 12 kept moves are in the same everyday clothes. If a Vibe outfit is wanted later, it needs a new empty-handed anchor `<vibe>-idle.png` AND a matching idle video first.

## Rules for every keyframe

Every keyframe is an edit of Rose's anchor: same canvas, same size, same spot, same look. The video model treats the first and last pictures as fixed, so any drift between keyframes becomes a jump on screen.

| Rule | Detail |
| --- | --- |
| Canvas | 720 x 1280 pixels (portrait 9:16), PNG. A JPEG or a bigger 9:16 picture is fine: Claude converts it. |
| Background | Flat solid grey #808080 to every edge. No floor, no shadow, no gradient, no vignette. |
| Start from the anchor | Edit `studio-rose-idle-grey.png`. Keep her face, head size, body proportions, hair, hairband, outfit and drawing style exactly. Change only what the pose needs. |
| Same size and spot | Her lowest foot stays on row 1097, she stays 764 px tall and centred on the same x (feet x-centre 356.5). A crouch, a lean or a hop pose bends the body; it never shrinks or moves the figure. fil-B is drawn standing on the grey: the game lifts her onto the cushion. |
| Whole body | Head to shoes in frame with a clear margin. Nothing cropped, including a flung arm, a dangling snake or a held lamb. |
| Facing | She faces the viewer's left in three-quarter view, toward the monsters, as in the anchor. Never turn her to face right. |
| Outfit | The default outfit in every frame (table above), hairband and bow included. |
| Arms | No arms raised above her head: her head is a third of her height, so a hand above it looks wrong. Every reach, point and toss stays at shoulder height or lower. |
| Props | At most one held prop per keyframe, clearly separate from the body, held the same way in every keyframe of the move. A prop is the real object at a size a 6-year-old holds and uses the real way, a little oversized at most. Its working part (the mug's cocoa, the buzzer's face) faces the viewer. |
| Faces | Eyes open unless the entry says shut. Clear, warm faces in the painted look, the way a real child makes the face: never cartoonish, manic, scary or smug, never half-closed eyes. A surprised face is subtle: brows up a little, eyes a little wider. |
| Mouth | Nothing held in front of her mouth or chin while she speaks. |
| Mouth pairs | Where an entry lists a talk picture (for example bst-A and bst-Aopen), the open one is a mouth-only edit: every pixel outside the mouth and jaw identical to the closed one. Claude composites it either way. |
| Never in a keyframe | Motion lines, blur, sparkles, steam, smoke, glows, words, a second copy of a prop, the thing she throws once it leaves the hand, any other person, any floor or setting. |

**Prop pictures** (the things the game draws) follow the same canvas and grey background: one object per file, centred, whole, painted in the same warm painted style as Rose, never a pencil sketch or flat cartoon. The object fills most of the canvas; the game scales it. Label art is original, never a copied brand label. A thing the game lays on the ground (lava, gum, a cushion) is painted lying flat in the floor's perspective, seen from a low three-quarter angle.

## Staging constraints for Rose (from the real fight)

| Constraint | What it means for her keyframes |
| --- | --- |
| She is the smallest | At the iPhone Duo size (951 x 648) Rose stands about 130 px tall, the smallest in the family. A held prop must read at that size: a little oversized, a clear shape and colour, held away from her body. |
| Her place in the line | In the real fight formation (Grace, Tom, Rose, then the fourth member, one slanted line) Rose stands third: Tom stands just behind her on her far side (her head reaches his hips), and the fourth member stands just in front of her on her near side, drawn over her near edge. Anything she holds out at full reach on her near side is partly hidden. Keep held props at her chest or on her far side, toward the monsters. |
| Things sent to the family | A thing she sends to a family member (Backup Lamby and the blanket in Snuggle Tuck, the stolen buff in the Joy-Buzzer High-Five) is game-drawn and travels in a high arc above everyone's heads, clear of Tom's head. She never reaches toward the family. |
| No touching | Two family members never touch. Nothing is handed from hand to hand. |
| Nothing on a monster's body | A monster's head moves inside its video, so gum, lava, a snake or a lamb lands on the ground line in front of it, never stuck on it. |
| No arms over her head | See the rules above. A toss goes straight up out of her palms at shoulder height (the game carries it higher). |
| No food outside Candy Crusher | Only gbp and phc hold food. Lamby Lover and Prankster hold no food, sweet or snack. |
| One figure size | Every keyframe keeps the anchor's 764 px height. |
| Kid-real moves only | Every move is something a real 6-year-old does or knows. |
| Write what should be seen | Name brows, eyes and mouth plainly; never a novelist's hint (an old Grace prompt's "tip of her tongue poking out in concentration" gave a girl sticking her tongue out). |
| An attack reads as an attack | Eyes on the monster, a wind-up, the body going toward it, a held hit pose. |
| No overlap with Tom's or Grace's moves | Checked in each entry: gbp is not Grace's squishy throws or Tom's Cartridge Blow; phc is not Tom's Starter Splash (she never leaves her spot and the cocoa crosses a whole row); bst is not Grace's golden squishy (a real lamb tossed in a lob, not a glowing light-copy); rst is not Grace's glue line; bas is not Grace's bao-bun fling or Rose's own Lamby Launch. |

## Delivery

| What | Where and how |
| --- | --- |
| Make | In Gemini, one move at a time: attach `studio-rose-idle-grey.png` and this brief, ask for that move's keyframes and props by file name. |
| Send | Zip the approved pictures of one move and attach the zip to Claude in the chat with "Keyframes for <move code> attached" (for example "Keyframes for gbp attached"). No github.com upload. |
| Names in the zip | `<move code>-<frame>.png` (or .jpeg), for example `gbp-A.png`, `gbp-Copen.png`; props `<move code>-prop-<thing>.png`, for example `gbp-prop-bubble.png`. |
| Candy Crusher folder | `art/raw/keyframes/rose-candy-crusher/` |
| Lamby Lover folder | `art/raw/keyframes/rose-lamby-lover/` |
| Prankster folder | `art/raw/keyframes/rose-prankster/` |
| Keeping an old picture | Say so instead of sending it again. |

What Claude does with the zip (free, no spend):

1. **Resize:** every picture to 720 x 1280 PNG (box filter).
2. **Background:** the grey connected to the border, within 14 levels of #808080, snapped to exactly #808080.
3. **Auto-shift:** each figure keyframe is aligned to the anchor (feet row 1097, feet x-centre 356.5) by up to plus or minus 6 px on #808080. A picture more than 6 px off goes back to Tom with the measurement; nothing is redrawn. A wide stance, a lunge, a crouch or a one-foot pose aligns its feet row only.
4. **Mouth-only composite:** every `*open` picture is lined up to its closed twin on the upper face, then only its mouth and jaw are pasted onto the closed picture (hard outer edge, 4 px feather inside); every other pixel is identical to the closed picture, and the script asserts it.
5. **Props:** resized and background-snapped only.
6. **Check:** `python3 -I tools/polish/piccheck.py --anchor art/raw/stage/studio-rose-idle-grey.png --feet 1097` on each figure (no ghost shapes, flat background, feet row) and a look at the whole set side by side. A picture that fails goes back to Tom with the reason; nothing is fixed by guessing. Record: `claude/studio/<code>-keyframes-prep.md`.
7. **Commit** the prepped PNGs to the Vibe's folder.

Then the paid steps, each quoted before any spend:

1. **Quote:** Claude writes `claude/studio/<code>-bridges.json` and a plan with each bridge's first frame, last frame, motion prompt and on-screen time, prices it with fal's estimate (H3 Max at 768P bills $0.0736 for a 0.92 s bridge, as measured on Grace's bbp and nsp), says the total in the chat and waits for Tom's OK.
2. **Bridges:** one pass per bridge on fal `minimax/h3-max/image-to-video`, 768P, seed 1, prompt expansion off, first and last frame locked to the two keyframes, physical motion words only (no left or right, no feelings). Every paid request is logged in `claude/studio/fal-spend.json`; Claude alerts Tom when one move passes $2.
3. **Tom's QA:** the raw bridges go to Tom before anything else is paid. A failed bridge gets one retry that changes only the prompt, quoted again; two misses the same way is a stop, and Tom supplies an extra keyframe instead.
4. **Cut-out:** a Bria matte of each bridge Tom passed (about $0.13 each), then the frames are picked and baked.
5. **Wire and test:** the move file is written from the timings below with the props, line and game-drawn effects; a test is added; the move is recorded in real fights at the iPhone Duo size (951 x 648) and scored by a separate critic.
6. **Reel:** BATTLE LAB, SOLO, Rose, then REEL plays every finished move of the Vibe in a row.

Rough cost: 23 paid bridges at $0.0736, plus a Bria cut-out each at about $0.13, so about $0.20 a bridge and about $4.60 for all seven entries, plus any retries. Repeated actions (wiggles, the hop down, the way back) reuse one bridge played forward and back for free.

## Master move table

| Vibe | Move | Code | Slot | Length |
| --- | --- | --- | --- | --- |
| Candy Crusher | Giant Bubble-Gum POP! | gbp | Skill 1 | 5.0 s |
| Candy Crusher | Piping-Hot Cocoa Splash | phc | Skill 3 | 7.0 s |
| Lamby Lover | Backup-Lamby Snuggle Tuck | bst | Skill 2 | 5.0 s |
| Lamby Lover | The Floor Is Lava! | fil | Skill 3 | 7.0 s |
| Prankster | Nana's Joy-Buzzer High-Five | njb | Skill 2 | 5.0 s |
| Prankster | Rubber-Snake Toss | rst | Skill 3 | 7.0 s |
| Prankster | Backup-Lamby Bait & Switch, turn 1 | bas | Skill 4 | 7.0 s (this turn; turn 2 is kept) |

The slot lengths: Basic 4.0 s, Skills 1 and 2 5.0 s, Skills 3 and 4 7.0 s, Capstone 10.0 s after the 1.5 s banner. A move that spans two turns gets the length per turn. None of Rose's Basics or Capstones is in this brief.

Totals: 25 keyframes and 13 prop pictures (Candy Crusher 8 and 6, Lamby Lover 6 and 5, Prankster 11 and 2), and 23 paid bridges.

## Candy Crusher

Rose's "Mom said one" Vibe: every move is her with a treat, and the amount always grows past one. Two moves, 8 keyframes, 6 prop pictures.

### Giant Bubble-Gum POP! (gbp), Skill 1, 5.0 s

Rose pops one big pink gumball in her mouth, blows a bubble bigger than her head, it drifts off her lips to the monster and POPS, gumming the ground at its feet; she hides her hands behind her back and looks innocent. Line (draft): "It was just ONE piece!" from 3.5 s for 1.0 s (a reaction after the pop).

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| gbp-A | Standing, chin up | Bow-side fingertips resting on her closed lips, having just popped a big pink gumball into her mouth (the gumball no longer shows); ear-side hand loose at her side | Cheeky grin with closed lips, cheeks round and full, brows up, eyes open on the monster | Closed, cheeks full |
| gbp-B | Blowing, leaning a little forward toward the monster, chin forward | Both hands in loose fists at her sides | Cheeks round, eyes gently closed (the classic blowing face) | Lips pushed out in a small round O |
| gbp-C | Standing straight | Both hands clasped behind her back | Innocent: brows up a little, eyes open on the viewer, small closed-lip smile | Closed |
| gbp-Copen | Same as gbp-C | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to gbp-A | The bow-side hand comes out from behind her back and pops a big pink gumball into her mouth | 0.0 to 0.6 s |
| gbp-A to gbp-B | The hand drops to her side as she leans forward into a blow | 0.9 to 1.3 s |
| gbp-B to gbp-C | She straightens up and puts both hands behind her back | 3.0 to 3.4 s |
| gbp-C to standing | Both hands come out from behind her back and clasp in front of her waist | 4.5 to 5.0 s |

Props: **gbp-prop-bubble** (a big round glossy pink bubble-gum bubble with soft white highlights), **gbp-prop-pop** (a painted burst of popped pink gum shreds and strings flying outward) and **gbp-prop-goo** (a flat puddle of stretchy pink gum with a few strings, lying in the floor's perspective, wide). The game grows the bubble at her lips 1.3 to 2.5 s to about 1.3 times her head, floats it off her lips to the monster, pops it at 3.2 s (the hit, a punch and the painted pop burst in front of the monster), and lays the goo on the ground around the monster's feet for the Bubble Gum status. Skip: nothing exists for this move. Staging: she says nothing while the bubble is at her lips; the gumball is small and shows only inside the first bridge, so it needs no picture.

### Piping-Hot Cocoa Splash (phc), Skill 3, 7.0 s

Rose shows off a giant mug of cocoa heaped with marshmallows, takes one big slurp, it is way too hot, she jumps and the cocoa sloshes out in a steaming wave across the whole monster row, then she hugs her mug again like nothing happened. Line (draft): "HOT! Hot hot hot!" from 2.8 s for 1.2 s (the reaction to the slurp).

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| phc-A | Standing | Both hands hold a big mug of hot cocoa at chest height (a chunky pastel pink mug, a little bigger than a real mug, brown cocoa to the brim and a heap of small white marshmallows piled above the rim), mug turned three-quarters so the cocoa and marshmallows show | Delighted wide grin, eyes open, on the mug | Closed |
| phc-B | The slurp, chin tucked | Both hands hold the mug up at her lips, tipped a little toward her | Eyes gently closed, cheeks round | Closed, lips on the rim |
| phc-C | Too hot: up on her toes, shoulders up, leaning a little toward the monsters | Both arms pushed straight out at chest height toward the monsters, the mug tipped forward toward them | Surprised: brows up, eyes a little wider, on the mug | Closed, lips pressed tight |
| phc-Copen | Same as phc-C | Same | Same | Open, a round "HOT!" |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to phc-A | Both hands bring the mug out from behind her back up to her chest | 0.0 to 0.6 s |
| phc-A to phc-B | Both hands lift the mug to her lips | 1.3 to 1.7 s |
| phc-B to phc-C | She jerks the mug away from her lips and out toward the monsters, rising onto her toes (the slosh leaves the rim at 2.6 s) | 2.3 to 2.7 s |
| phc-C to phc-A | She brings the mug back to her chest and settles onto her flat feet | 4.4 to 4.9 s |
| phc-A to standing (bridge 1 played backward) | The mug goes behind her back and her hands come together at her waist | 6.4 to 7.0 s |

Props: **phc-prop-steam** (soft white steam curls rising), **phc-prop-wave** (a low, long wave of brown cocoa with small marshmallows bobbing in it, side view) and **phc-prop-splash** (a painted burst of cocoa drops and marshmallows). The game rises the steam from the mug 0.6 to 2.3 s; at 2.6 s a splash leaves the rim, lands on the grass in front of her and rolls as the wave across the monster row's floor; it hits every monster in the row at 3.3 s (the hit, the splash bursts and a puff of steam at each, Toasty), then sinks away by 4.4 s; Cocoa Rush shows on Rose at 5.0 s (her turn icon jumps forward). Skip: nothing exists for this move. Staging: she stays at her spot (no step forward); the wave travels on the ground line, never over a body.

## Lamby Lover

Rose and her lambs, all comfort and pillow forts, no food. Two moves, 6 keyframes, 5 prop pictures (2 more pictures already exist and are reused).

### Backup-Lamby Snuggle Tuck (bst), Skill 2, 5.0 s

Rose lends Backup Lamby to whoever needs him: she pops him straight up, the game sails him over the family with a fleece blanket to the chosen member, the blanket settles round their shoulders and Backup Lamby sits at their feet. Line (draft): "You can borrow Backup Lamby!" from 0.6 s for 1.4 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| bst-A | Standing | Both hands hold Backup Lamby at chest height, his face toward the viewer | Warm caring smile, brows up a little, eyes open, looking down at Backup Lamby | Closed |
| bst-Aopen | Same as bst-A | Same | Same | Open |
| bst-B | Standing tall, chin up | Both hands open and empty at shoulder height in front of her, palms up, having popped Backup Lamby straight up | Hopeful bright smile, eyes open, looking up | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to bst-A | Both hands bring Backup Lamby out from behind her back up to her chest | 0.0 to 0.6 s |
| bst-A to bst-B | Both hands lift and pop Backup Lamby straight up out of her palms (release 2.4 s; erased from the clip there) | 2.1 to 2.5 s |
| bst-B to standing | Both hands come down and clasp in front of her waist | 3.4 to 3.9 s |

Props: **bst-prop-blanket** (a soft fleece blanket spread open, pastel lilac with a small white lamb print, gently rumpled) and **bst-prop-backuplambysit** (Backup Lamby sitting upright on his bottom, legs out in front, three-quarter view; bas reuses it). The game flies Backup Lamby up from her hands at 2.4 s and in a high arc over the family's heads to the chosen member by 3.4 s, unfolding the blanket beside him in the air from 2.8 s; the blanket settles behind the member's shoulders like a cape, drawn see-through so they stay visible, with their heal glow and the cleared debuff 3.4 to 4.4 s; Backup Lamby lands sitting beside their feet on the monster side and stays there while the member is Snuggled. Skip: **Backup Lamby in flight** already exists (`art/raw/stage/rose-backuplamby.png`). Staging: she never reaches toward the family (the toss is straight up); Backup Lamby is the one held prop.

### The Floor Is Lava! (fil), Skill 3, 7.0 s

Rose shouts that the floor is lava, the monsters' floor turns into bubbling pretend lava, she hops onto a couch cushion with Lamby, the lava splashes the whole row and her cushion keeps her safe. Line ★ "The floor is LAVA! Get on a cushion!" from 0.5 s for 2.0 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| fil-A | Standing, knees a little bent, leaning toward the monsters | Ear-side hand holds Lamby against her chest; bow-side arm points straight out and down at the floor in front of the monsters, at hip height | Excited and bossy: brows up, eyes wide open, on the floor ahead | Closed |
| fil-Aopen | Same as fil-A | Same | Same | Open, shouting |
| fil-B | A hop pose: up on her toes, knees bent, both feet together (drawn on the grey at row 1097; the game lifts her onto the cushion) | Ear-side hand holds Lamby against her chest; bow-side arm out to the side at shoulder height for balance | Thrilled grin, eyes open, on the monsters | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to fil-A | The ear-side hand brings Lamby out from behind her back to her chest as the bow-side arm points down at the floor ahead | 0.0 to 0.5 s |
| fil-A to fil-B | She crouches and hops straight up, landing on her toes with both feet together (the game sets her on the cushion at the landing, 3.0 s) | 2.6 to 3.0 s |
| fil-A to fil-B, played backward | She hops back down into the pointing pose (the game sets her back on the grass) | 5.2 to 5.6 s |
| fil-A to standing (bridge 1 played backward) | Lamby goes behind her back and her pointing arm comes down | 6.4 to 7.0 s |

Props: **fil-prop-lava** (a wide puddle of bright orange-red pretend lava with round bubbles and a darker crust at the edge, lying flat in the floor's perspective), **fil-prop-lavasplash** (a painted burst of orange lava blobs splashing up) and **fil-prop-cushion** (a fat square couch cushion, soft blue with piped edges and a button in the middle, lying flat on the floor, seen from a low three-quarter angle). The game turns the floor under the monster row into the lava on "LAVA!" (1.0 s, it spreads from the middle in 0.4 s), drops the cushion beside her feet at 2.4 s, splashes the lava up on every monster in the row at 3.4 s (the hit, Sizzle, the monsters hop, Toasty), glows the cushion soft gold under her as her pillow shield 3.6 to 4.4 s (see-through, she stays visible), fades the lava 5.2 to 6.0 s and the cushion by 6.4 s. Skip: Lamby needs no picture of his own (he never leaves her hand). The old cushion pictures are whoopee cushions or an upright pillow, so the flat couch cushion is new (Tom's eye E69: a thing she stands on lies flat under her feet). Staging: Lamby is held at her chest, not at full reach on her near side, where the fourth member stands.

## Prankster

Rose the giggling prankster with Nana's tricks: every prank is a real toy prank a 6-year-old pulls. Three entries, 11 keyframes, 2 prop pictures (the other pictures already exist and are reused).

### Nana's Joy-Buzzer High-Five (njb), Skill 2, 5.0 s

Rose runs up to the monster, shows the viewer the joy buzzer hidden in her palm, offers a high five, BZZZT, the monster jolts, a buff pops off it and flies to the family, and Rose shows off the buzzer again. Lines (drafts): "Up top!" from 1.0 s for 0.5 s, then "Gotcha!" from 2.5 s for 0.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| njb-A | Standing | Bow-side hand palm up at chest height, showing a joy buzzer in the palm toward the viewer (a round silver joy buzzer with a red button in the middle, a little bigger than a real one, filling her palm); ear-side hand cupped beside it, hiding it from the monster | Sneaky big grin, brows up, eyes open on the viewer | Closed |
| njb-Aopen | Same as njb-A | Same | Same | Open |
| njb-B | The high five: leaning toward the monster, front knee bent | Bow-side arm stretched forward at shoulder height, palm flat and open toward the monster (the buzzer pressed in the palm, out of sight); ear-side hand on her hip | Bright innocent smile, eyes open on the monster | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to njb-A | The bow-side hand comes out from behind her back palm up with the buzzer as the ear-side hand cups beside it | 0.45 to 0.95 s (after her run video brings her to the monster, 0.0 to 0.45 s) |
| njb-A to njb-B | The bow-side arm swings forward and slaps her open palm out at the monster (contact 1.85 s) | 1.5 to 1.85 s |
| njb-A to njb-B, played backward | The arm pulls back and the palm turns up to show the buzzer again | 2.0 to 2.4 s |
| njb-A to standing (bridge 1 played backward) | The buzzer goes behind her back and her hands come together at her waist | 3.6 to 4.1 s (then her run video takes her home, 4.1 to 4.5 s) |

Prop: **njb-prop-zap** (a painted burst of crackling yellow electric zigzags, a cartoon buzz). The game puts it at her palm on the monster at 1.85 s with a short stop and a shake (the hit, Racket, Buzzed), then a buff it stole pops off the monster and arcs high over the family's heads to a family member 2.0 to 2.9 s. Skip: her run video exists; the buff icons are the game's own. Staging: she says "Up top!" in the pose that sets it up, before the slap; the buzzer is one held prop, small, so it is drawn a little oversized; the slap is a palm on the monster's front, not a punch, so it does not repeat Sneaky Nose Boop (one finger on the nose).

### Rubber-Snake Toss (rst), Skill 3, 7.0 s

Rose dangles a floppy rubber snake, wiggles it like it is alive, flings it low across the floor at the monster row and shouts SNAKE; the monsters leap back in fright and drop their guard, and she tells them it is fake. Lines (drafts): "SNAAAKE!" from 3.0 s for 0.8 s, then "It's FAKE!" from 4.4 s for 0.7 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| rst-A | Standing | Bow-side hand holds a long rubber snake by the tail at chest height, the snake hanging down to her knees (a floppy toy rubber snake, bright green with yellow stripes, a little longer than her arm); ear-side hand loose at her side | Sneaky grin, brows up, eyes open on the monsters | Closed |
| rst-A2 | Same body as rst-A | The bow-side hand a little lower and nearer her body, the snake curled up in an S shape | Same | Closed |
| rst-B | Follow-through of a low fling: crouched, knees bent, leaning toward the monsters | Bow-side arm swung forward and low at knee height, hand open and empty; ear-side hand on her knee | Excited: brows up, eyes wide open, on the floor ahead | Closed |
| rst-Bopen | Same as rst-B | Same | Same | Open, shouting |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to rst-A | The bow-side hand brings the snake out from behind her back and lets it dangle | 0.0 to 0.6 s |
| rst-A to rst-A2 | The hand jiggles and the snake wriggles (played forward and back: three wiggles) | 0.7 to 2.5 s |
| rst-A to rst-B | She crouches and flings the snake forward low along the ground (release 2.9 s; erased from the clip there) | 2.6 to 3.0 s |
| rst-B to standing | She straightens up and her hands come together in front of her waist | 5.4 to 5.9 s |

Prop: **rst-prop-snake** (the same green and yellow rubber snake, side view, curled in an S, whole). The game flies it low from her hand to the monster row 2.9 to 3.6 s, flipping it to its mirror on every few frames so it flops in the air, and lands it lying on the ground among the monsters at 3.6 s (the hit, Racket: a camera punch and a shake, the monsters jump back on the turn bar, their guard pills drop at 4.0 s); it lies there and fades 6.2 to 6.8 s. Skip: nothing exists for this move. Staging: the snake flies low over the grass, under everyone's heads but never through the family (they stand behind her); it does not repeat Grace's glue line (a flying, flopping toy, not a line on the floor).

### Backup-Lamby Bait & Switch, turn 1 (bas), Skill 4, 7.0 s (this turn)

Rose whispers to Backup Lamby, lobs him to sit in front of the monster as bait, then crouches and hides so no monster can aim at her; next turn she leaps out from behind it (turn 2, Tom's own leap-out video, kept). Line ★ "Shh, stay put, Lamby!" from 0.5 s for 1.4 s (her line as written in the game: she calls Backup Lamby Lamby here).

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| bas-A | Standing | Both hands hold Backup Lamby at chest height, his face toward her | Sneaky whisper face: brows up, eyes open, looking down at Backup Lamby, lips pressed together | Closed |
| bas-Aopen | Same as bas-A | Same | Same | Open, a small whisper shape |
| bas-B | Follow-through of a two-handed underhand lob, leaning a little toward the monster | Both arms swung forward to chest height toward the monster, hands open and empty | Sneaky grin, eyes open, on the monster | Closed |
| bas-C | Hiding: crouched down low, knees bent deep, head ducked a little | Bow-side index finger pressed to her closed lips (shh); ear-side hand on her knee | Sneaky: brows up, eyes open, peeking at the monsters | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to bas-A | Both hands bring Backup Lamby out from behind her back up to her chest | 0.0 to 0.5 s |
| bas-A to bas-B | Both arms swing Backup Lamby down and forward in one underhand lob (release 2.4 s; erased from the clip there) | 2.1 to 2.5 s |
| bas-B to bas-C | She drops into a low crouch and puts a finger to her lips | 3.0 to 3.5 s |
| bas-C to standing | She stands up and her hands come together in front of her waist | 5.6 to 6.2 s |

Props: none new. The game flies Backup Lamby in a low arc from her hands and lands him sitting on the grass in front of the monster at 3.0 s (a soft thud), where he stays while she hides; "SHHHH..." in storybook letters over her 3.6 to 4.8 s; a puff of smoke at 4.8 s, and from 5.0 s she is drawn see-through until her next turn. Skip: **Backup Lamby in flight** (`art/raw/stage/rose-backuplamby.png`), **Backup Lamby sitting** (bst-prop-backuplambysit, painted for Snuggle Tuck), **the puff of smoke** (`art/raw/stage/cathy-puff.png`) and all of turn 2 (Tom's leap-out video, its puff and BOOOOO!). Staging: no finger at her lips while she speaks (the line is in bas-A, the shh comes after); the lob is two-handed and gentle, so it does not repeat Grace's one-handed bao-bun fling or Rose's own Lamby Launch (a hammer throw of Lamby at a monster). The ledger's "sound rings" belong to turn 2's BOOOOO!, which is kept; drawn rings are off the table anyway (Tom's eye E12).

## Rose's new lines

| Move | Line | Start, length | Source |
| --- | --- | --- | --- |
| Giant Bubble-Gum POP! | "It was just ONE piece!" | 3.5 s, 1.0 s | Draft |
| Piping-Hot Cocoa Splash | "HOT! Hot hot hot!" | 2.8 s, 1.2 s | Draft |
| Backup-Lamby Snuggle Tuck | "You can borrow Backup Lamby!" | 0.6 s, 1.4 s | Draft |
| The Floor Is Lava! | "The floor is LAVA! Get on a cushion!" | 0.5 s, 2.0 s | ★ Rose's own line (`floor_is_lava` in data/lines.js) |
| Nana's Joy-Buzzer High-Five | "Up top!" then "Gotcha!" | 1.0 s, 0.5 s; 2.5 s, 0.6 s | Drafts |
| Rubber-Snake Toss | "SNAAAKE!" then "It's FAKE!" | 3.0 s, 0.8 s; 4.4 s, 0.7 s | Drafts |
| Backup-Lamby Bait & Switch, turn 1 | "Shh, stay put, Lamby!" | 0.5 s, 1.4 s | ★ Rose's own line (`bait_lob` in data/lines.js) |

A draft line goes into the game only after Tom approves it, wired to its move in the same change (no unused voice).

## After delivery

Once a move's zip is in the chat, Claude takes the move the rest of the way (the Delivery steps above). Tom's next look is the raw bridges of that move, then the Vibe's reel in the game.
