# Rose keyframe brief

Dec 11, 2026 · for Tom Rivituso · repo copy: `claude/studio/rose-keyframe-brief.md`

## What this brief is for

This brief lists every keyframe and prop picture still needed for Rose's battle moves. Gemini paints them one move at a time; Claude turns them into the animation. It covers the moves being made from keyframes: six Candy Crusher moves (its Basic, four Skills and its Capstone, Ice Cream Fling), three Lamby Lover moves, three Prankster moves, and the first turn of Backup-Lamby Bait & Switch (its second turn is Tom's own leap-out video and stays). That includes Rose's three Basic attacks, which were built on 12-01 from Tom's own clips and are now being remade from keyframes (12-10). Rose's other 6 moves built on 12-01 and 12-02 from Tom's own clips stay in the game untouched; they are listed in one table below so the split is plain.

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

Kept (built 12-01 and 12-02 from Tom's own clips; not in this brief, not remade). The three Basics that were in this table until 12-10, Chocolate Sharesies from 12-10 (rosekf1h), Ice Cream Fling from 12-10 (rosekf1i) and Nerds Toss from 12-11 (rosekf5), moved to the briefed table below; their old builds stay in the game until the new ones are wired:

| Vibe | Slot | Move (id) | Tom's clips it plays | Build |
| --- | --- | --- | --- | --- |
| Lamby Lover | Skill 1 | Lamby Launch (`tattered_lamby_boomerang`) | lamby-throw, lamby-tackle | cozyrosie2 |
| Lamby Lover | Skill 4 | Fort Lamby (`sofa_cushion_citadel`) | lamby-fort | cozyrosie3 |
| Lamby Lover | Capstone | Lamby Group Hug (`kingdom_of_ten_thousand_blankets`) | lamby-hug | lambyhug1 |
| Prankster | Skill 1 | Supersonic Raspberry (`supersonic_raspberry`) | prank-raspberry | prankster2a |
| Prankster | Skill 4 | Backup-Lamby Bait & Switch (`backup_lamby_bait_and_switch`), turn 2 only | prank-leapout | prankster2b |
| Prankster | Capstone | Mega Whoopee-Cushion Trap (`mega_whoopee_cushion_trap`) | prank-slide, prank-brace, prank-pose | whoopee1 |

Briefed here (no clip of Tom's):

| Vibe | Slot | Move (id) | Code | Why it is here |
| --- | --- | --- | --- | --- |
| Candy Crusher | Basic | Lollipop Whack (`lamb_tuck_ankle_tackle`) | lwh | Remade from keyframes 12-10; old build is Tom's jol-pull, jol-lick, jol-whack (movefile1) |
| Candy Crusher | Skill 1 | Giant Bubble-Gum POP! (`giant_bubble_gum_pop`) | gbp | New in spec v12.1, never animated |
| Candy Crusher | Skill 2 | Nerds Toss (`the_floor_is_lava`) | nts | Remade from keyframes 12-11 (Tom's zip); old build nerdstoss5 plays Tom's nerds-take and nerds-toss clips until the new one is wired |
| Candy Crusher | Skill 3 | Piping-Hot Cocoa Splash (`piping_hot_cocoa_splash`) | phc | New in spec v12.1, never animated |
| Candy Crusher | Skill 4 | Chocolate Sharesies (`giddyup_tata_launch`) | chs | Remade from keyframes 12-10 (Tom's zip); old build sharesiesbake plays Tom's share-ask and share-smack clips until the new one is wired |
| Candy Crusher | Capstone | Ice Cream Fling (`double_lamby_return_cart_blitz`) | icf | Remade from keyframes 12-10 (Tom's zip); old build icfbanner1 plays Tom's ic-take and ic-fling clips until the new one is wired |
| Lamby Lover | Basic | Lamby Bop (`pocket_pretzel_and_pat`) | lbp | Remade from keyframes 12-10; old build is Tom's lamby-bop (cozyrosie2) |
| Lamby Lover | Skill 2 | Backup-Lamby Snuggle Tuck (`backup_lamby_snuggle_tuck`) | bst | New in spec v12.1, never animated |
| Lamby Lover | Skill 3 | The Floor Is Lava! (`lamby_floor_is_lava`) | fil | New in spec v12.1, never animated |
| Prankster | Basic | Sneaky Nose Boop (`sneaky_nose_boop`) | snb | Remade from keyframes 12-10; old build is Tom's prank-boop (prankster2a) |
| Prankster | Skill 2 | Nana's Joy-Buzzer High-Five (`nanas_joy_buzzer_high_five`) | njb | New in spec v12.1, never animated |
| Prankster | Skill 3 | Rubber-Snake Toss (`rubber_snake_toss`) | rst | New in spec v12.1, never animated |
| Prankster | Skill 4 | Backup-Lamby Bait & Switch, turn 1 (the lob) | bas | Still the old video and a stand-in: Tom's lob video never arrived (ledger, card c-prankster2) |

## Rose character lock

**The anchor.** `art/raw/stage/studio-rose-candy-idle-grey.png` in `trivituso81/adventures-of-tom` (branch `main`). Public link to attach to Gemini: https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-rose-candy-idle-grey.png

It is Rose's base anchor from 12-10 (Tom's candy-outfit standing picture, normalised to the canvas below with nothing redrawn). It replaces `studio-rose-idle-grey.png` (the pink hoodie picture, the first frame of her current battle idle video), which stays on main for the kept moves.

| Measure (720 x 1280 canvas) | Value |
| --- | --- |
| Canvas | 720 x 1280 PNG, flat #808080 to every edge |
| Feet row (lowest shoe sole) | y 1097 |
| Top (top of her hair) | y 340 |
| Figure height | 758 px (the work order for the Basics said 764; the file measures 758 and every candy keyframe so far measures 758 to 759, so match the file, not 764) |
| Feet x-centre (the two shoes) | x 357.0 (shoes span x 265 to 449) |
| Figure x-centre (widest extent, ponytail included) | x 390 (figure spans x 218 to 562) |
| Head (top of hair to chin) | about one third of her height |

**Body and face.** A 6-year-old girl in the game's caricature proportions: a big head (about one third of her height), a small slim body, short legs. Big round dark eyes with dark upper lashes, light brown brows, rosy cheeks, a small button nose and a small closed-lip smile. Light brown hair with golden highlights pulled into a high ponytail that curls out behind her head, a few wisps by her cheek, parted on the side. A pink and white striped candy-wrapper hair tie on the ponytail. Her near ear shows through her hair. She stands with both hands clasped in front of her waist, feet a little apart, three-quarter view facing the viewer's left.

**Default outfit (every frame of every Vibe).**

| Item | Lock |
| --- | --- |
| Top | Short-sleeved lavender t-shirt with a round rainbow swirl lollipop picture on the chest, a pink bow on its stick |
| Bottom | Pastel rainbow-striped leggings, ankle length |
| Shoes | Lavender sneakers with one velcro strap and white soles |
| Hair | High ponytail with a pink and white striped candy-wrapper hair tie |
| Never | No hoodie, no skirt, no hairband, no logos, no other words, no jewellery, no bracelet, no watch, no backpack |

**The near-hand marker.** Rose wears nothing on either wrist, so she has no mark like Tom's watch or Grace's bangles. The clearest near-side mark is her **ear**: her near ear shows through her hair and her far ear never does. The sheets call the near hand (the one on the picture's right, closest to the viewer) the **ear-side hand**, and the far hand (the one on the picture's left, on the side her nose points to) the **nose-side hand**. Every keyframe says what both hands do. A prompt names the hand by the ear or the nose, never by left or right.

**Lamby and Backup Lamby** are props, written exactly so, with no other word in front of Lamby:

| Lamb | Look | Hand |
| --- | --- | --- |
| Lamby | Her old, much-loved plush lamb: faded grey-beige fleece, a little flat and matted from years of hugs, floppy ears, about the size of her torso | Ear-side hand |
| Backup Lamby | A brand-new plush lamb: bright white fluffy fleece, a soft pink nose, floppy ears, about the size of her torso | Nose-side hand, or both hands when it is the only prop |

Tom's Lamby Lover rule (12-01) puts Lamby in the near hand and Backup Lamby in the far hand. Decision (Claude's): the new Lamby Lover moves hold one lamb each, the one the move is about, because these keyframes allow at most one held prop. His four kept Lamby Lover moves keep both lambs.

## Per-Vibe outfit locks

| Vibe | Anchor | Why |
| --- | --- | --- |
| Candy Crusher | Base anchor `studio-rose-candy-idle-grey.png`. No Vibe anchor. | The treats are the costume. |
| Lamby Lover | Base anchor `studio-rose-candy-idle-grey.png`. No Vibe anchor. | The lambs are the costume. |
| Prankster | Base anchor `studio-rose-candy-idle-grey.png`. No Vibe anchor. | A prank works best in everyday clothes. |

Decision (Claude's): no Vibe outfits for Rose; one base anchor for all three Vibes. As of 12-10 that anchor is the candy outfit (Tom's picture). **Open, for Tom:** her battle idle video and her 9 kept moves still show the pink hoodie, so a move made from the candy anchor changes her clothes at its first and last frame until a candy-outfit idle video exists. If a Vibe outfit is wanted later, it needs a new empty-handed anchor `<vibe>-idle.png` AND a matching idle video first.

## Rules for every keyframe

Every keyframe is an edit of Rose's anchor: same canvas, same size, same spot, same look. The video model treats the first and last pictures as fixed, so any drift between keyframes becomes a jump on screen.

| Rule | Detail |
| --- | --- |
| Canvas | 720 x 1280 pixels (portrait 9:16), PNG. A JPEG or a bigger 9:16 picture is fine: Claude converts it. |
| Background | Flat solid grey #808080 to every edge. No floor, no shadow, no gradient, no vignette. |
| Start from the anchor | Edit `studio-rose-candy-idle-grey.png`. Keep her face, head size, body proportions, hair, hair tie, outfit and drawing style exactly. Change only what the pose needs. |
| Same size and spot | Her lowest foot stays on row 1097, she stays the anchor's 758 px tall and her feet stay on the same x (feet x-centre 357.0). A crouch, a lean or a hop pose bends the body; it never shrinks or moves the figure. fil-B is drawn standing on the grey: the game lifts her onto the cushion. |
| Whole body | Head to shoes in frame with a clear margin. Nothing cropped, including a flung arm, a dangling snake or a held lamb. |
| Facing | She faces the viewer's left in three-quarter view, toward the monsters, as in the anchor. Never turn her to face right. |
| Outfit | The default outfit in every frame (table above), hair tie included. |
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
| One figure size | Every keyframe keeps the anchor's 758 px height. |
| Kid-real moves only | Every move is something a real 6-year-old does or knows. |
| Write what should be seen | Name brows, eyes and mouth plainly; never a novelist's hint (an old Grace prompt's "tip of her tongue poking out in concentration" gave a girl sticking her tongue out). |
| An attack reads as an attack | Eyes on the monster, a wind-up, the body going toward it, a held hit pose. |
| No overlap with Tom's or Grace's moves | Checked in each entry: gbp is not Grace's squishy throws or Tom's Cartridge Blow; phc is not Tom's Starter Splash (she never leaves her spot and the cocoa crosses a whole row); bst is not Grace's golden squishy (a real lamb tossed in a lob, not a glowing light-copy); rst is not Grace's glue line; bas is not Grace's bao-bun fling or Rose's own Lamby Launch. |

## Delivery

| What | Where and how |
| --- | --- |
| Make | In Gemini, one move at a time: attach `studio-rose-candy-idle-grey.png` and this brief, ask for that move's keyframes and props by file name. |
| Send | Zip the approved pictures of one move and attach the zip to Claude in the chat with "Keyframes for <move code> attached" (for example "Keyframes for gbp attached"). No github.com upload. |
| Names in the zip | `<move code>-<frame>.png` (or .jpeg), for example `gbp-A.png`, `gbp-Copen.png`; props `<move code>-prop-<thing>.png`, for example `gbp-prop-bubble.png`. |
| Candy Crusher folder | `art/raw/keyframes/rose-candy-crusher/` |
| Lamby Lover folder | `art/raw/keyframes/rose-lamby-lover/` |
| Prankster folder | `art/raw/keyframes/rose-prankster/` |
| Keeping an old picture | Say so instead of sending it again. |

What Claude does with the zip (free, no spend):

1. **Resize:** every picture to 720 x 1280 PNG (box filter).
2. **Background:** the grey connected to the border, within 14 levels of #808080, snapped to exactly #808080.
3. **Auto-shift:** each figure keyframe is aligned to the anchor (feet row 1097, feet x-centre 357.0) by up to plus or minus 6 px on #808080. A picture more than 6 px off goes back to Tom with the measurement; nothing is redrawn. A wide stance, a lunge, a crouch or a one-foot pose aligns its feet row only.
4. **Mouth-only composite:** every `*open` picture is lined up to its closed twin on the upper face, then only its mouth and jaw are pasted onto the closed picture (hard outer edge, 4 px feather inside); every other pixel is identical to the closed picture, and the script asserts it.
5. **Props:** resized and background-snapped only.
6. **Check:** `python3 -I tools/polish/piccheck.py --anchor art/raw/stage/studio-rose-candy-idle-grey.png --feet 1097` on each figure (no ghost shapes, flat background, feet row) and a look at the whole set side by side. A picture that fails goes back to Tom with the reason; nothing is fixed by guessing. Record: `claude/studio/<code>-keyframes-prep.md`.
7. **Commit** the prepped PNGs to the Vibe's folder.

Then the paid steps, each quoted before any spend:

1. **Quote:** Claude writes `claude/studio/<code>-bridges.json` and a plan with each bridge's first frame, last frame, motion prompt and on-screen time, prices it with fal's estimate (H3 Max at 768P bills $0.0736 for a 0.92 s bridge, as measured on Grace's bbp and nsp), says the total in the chat and waits for Tom's OK.
2. **Bridges:** one pass per bridge on fal `minimax/h3-max/image-to-video`, 768P, seed 1, prompt expansion off, first and last frame locked to the two keyframes, physical motion words only (no left or right, no feelings). Every paid request is logged in `claude/studio/fal-spend.json`; Claude alerts Tom when one move passes $2.
3. **Tom's QA:** the raw bridges go to Tom before anything else is paid. A failed bridge gets one retry that changes only the prompt, quoted again; two misses the same way is a stop, and Tom supplies an extra keyframe instead.
4. **Cut-out:** a Bria matte of each bridge Tom passed (about $0.13 each), then the frames are picked and baked.
5. **Wire and test:** the move file is written from the timings below with the props, line and game-drawn effects; a test is added; the move is recorded in real fights at the iPhone Duo size (951 x 648) and scored by a separate critic.
6. **Reel:** BATTLE LAB, SOLO, Rose, then REEL plays every finished move of the Vibe in a row.

Rough cost: 37 paid bridges at $0.0736 ($2.72), plus a Bria cut-out each at about $0.13 ($4.81), so about $0.20 a bridge and about $7.53 for all thirteen entries, plus any retries (the three Basics are 7 bridges, about $1.43 with cut-outs). Repeated actions (wiggles, the hop down, the way back) reuse one bridge played forward and back for free.

## Master move table

| Vibe | Move | Code | Slot | Length |
| --- | --- | --- | --- | --- |
| Candy Crusher | Lollipop Whack | lwh | Basic | 4.0 s |
| Candy Crusher | Giant Bubble-Gum POP! | gbp | Skill 1 | 5.0 s |
| Candy Crusher | Nerds Toss | nts | Skill 2 | 5.0 s |
| Candy Crusher | Piping-Hot Cocoa Splash | phc | Skill 3 | 7.0 s |
| Candy Crusher | Chocolate Sharesies | chs | Skill 4 | 7.0 s |
| Candy Crusher | Ice Cream Fling | icf | Capstone | 10.0 s after the 1.5 s banner |
| Lamby Lover | Lamby Bop | lbp | Basic | 4.0 s |
| Lamby Lover | Backup-Lamby Snuggle Tuck | bst | Skill 2 | 5.0 s |
| Lamby Lover | The Floor Is Lava! | fil | Skill 3 | 7.0 s |
| Prankster | Sneaky Nose Boop | snb | Basic | 4.0 s |
| Prankster | Nana's Joy-Buzzer High-Five | njb | Skill 2 | 5.0 s |
| Prankster | Rubber-Snake Toss | rst | Skill 3 | 7.0 s |
| Prankster | Backup-Lamby Bait & Switch, turn 1 | bas | Skill 4 | 7.0 s (this turn; turn 2 is kept) |

The slot lengths: Basic 4.0 s, Skills 1 and 2 5.0 s, Skills 3 and 4 7.0 s, Capstone 10.0 s after the 1.5 s banner. A move that spans two turns gets the length per turn. Rose's three Basics are in this brief; of her Capstones only Ice Cream Fling is.

Totals: 44 keyframes and 15 prop pictures (Candy Crusher 21 and 6, Lamby Lover 9 and 6, Prankster 14 and 3), and 37 paid bridges (the three Basics add 10 keyframes, 2 prop pictures and 7 paid bridges: lwh 4, 0 and 3, lbp 3, 1 and 2, snb 3, 1 and 2; Chocolate Sharesies adds 3 keyframes, no prop pictures and 2 paid bridges; Ice Cream Fling adds 3 keyframes, no prop pictures and 3 paid bridges; Nerds Toss adds 3 keyframes, no prop pictures and 2 paid bridges).

## Candy Crusher

Rose's "Mom said one" Vibe: every move is her with a treat, and the amount always grows past one. Six moves, 21 keyframes, 6 prop pictures (the Basic's sugar burst already exists; the Capstone needs no new prop picture).

### Lollipop Whack (lwh), Basic, 4.0 s

Rose pulls a giant swirl lollipop out from behind her back, gives it one big lick, dashes at the monster and whacks it twice with the lollipop, shouting the move's name, then puts the lollipop away behind her back. Line (draft; the game has no spoken line for this move, only the words LOLLIPOP WHACK! on screen): "Lollipop WHACK!" from 2.7 s for 0.7 s (on the second whack).

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| lwh-A | Standing | Nose-side (far) hand holds a giant swirl lollipop by the bottom of its stick at chest height, the round rainbow swirl candy a little bigger than her face, turned toward the viewer (the one held prop, held the same way in every keyframe); ear-side hand loose at her side | Sly grin with closed lips, brows up a little, eyes open on the monster | Closed |
| lwh-B | The lick: standing, chin up | Nose-side hand raises the lollipop to her mouth with the swirl against her lips; ear-side hand loose at her side | Eyes open on the monster, her tongue touching the lollipop's candy, a sly look | Closed, tongue on the candy |
| lwh-C | The whack: leaning toward the monster, front knee bent | Nose-side arm swung forward at shoulder height, the lollipop held out at the end of it by the stick with the swirl toward the monster; ear-side hand on her hip | Fierce and determined: brows down, eyes fixed on the monster | Closed, lips pressed |
| lwh-Copen | Same as lwh-C | Same | Same | Open, shouting |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to lwh-A (paid) | The nose-side hand brings the lollipop out from behind her back up to her chest | 0.0 to 0.5 s |
| lwh-A to lwh-B (paid) | The nose-side hand lifts the lollipop to her mouth and she licks it once | 0.7 to 1.1 s |
| lwh-A to lwh-B, played backward (free) | The lollipop comes down from her mouth to her chest | 1.3 to 1.6 s |
| lwh-A to lwh-C (paid) | She leans in and swings the lollipop forward in one whack (first whack lands at 1.9 s) | 1.6 to 1.9 s |
| lwh-A to lwh-C, played backward (free) | The lollipop swings back to her chest | 2.1 to 2.4 s |
| lwh-A to lwh-C, played again forward (free) | The second whack (lands at 2.7 s) | 2.4 to 2.7 s |
| lwh-A to lwh-C, played backward (free) | The lollipop swings back to her chest | 3.4 to 3.65 s |
| lwh-A to standing (bridge 1 played backward, free) | The lollipop goes behind her back and her hands come together at her waist | 3.65 to 4.0 s |

The rest of the 4.0 s is held pictures: lwh-A 0.5 to 0.7 s, lwh-B 1.1 to 1.3 s, lwh-C 1.9 to 2.1 s, then lwh-C and lwh-Copen 2.7 to 3.4 s for the line. Three paid bridges; every other bridge is one of those played backward or again. No existing video is reused: the old build used Tom's jol-pull, jol-lick and jol-whack clips, which stay until this build replaces them. No run video is used either, because her hands are not free to run.

Hands (rosekf4a, Tom 12-10 23:28): in every lwh frame the nose-side (far) hand holds the lollipop and the ear-side (near) hand is loose or on her hip; lwh-A and lwh-B were remade to match lwh-C.

Props: none new. **Skip:** the sugar burst already exists (`art/raw/stage/rose-sugarburst.png`); the game pops it on the monster at each whack (1.9 s and 2.7 s, each a short stop, a small shake and a knock-back), with the words LOLLIPOP WHACK! over the monster from 2.7 s. The game slides Rose, still in her pose, from her spot to the monster during the backward bridge at 1.3 to 1.6 s (0.3 s) and slides her home 3.4 to 3.9 s. Staging: the lollipop is the one held prop and is the real object, a little oversized, with strong colours so it reads at her small size; nothing is in front of her mouth while she speaks (the line is on lwh-C, lollipop at arm's length); she whacks the monster's front, so it does not repeat Nerds Toss (a toss) or Chocolate Sharesies (a smack).

### Giant Bubble-Gum POP! (gbp), Skill 1, 5.0 s

Rose pops one big pink gumball in her mouth, blows a bubble bigger than her head, it drifts off her lips to the monster and POPS, gumming the ground at its feet; she hides her hands behind her back and looks innocent. Line (draft): "It was just ONE piece!" from 3.5 s for 1.0 s (a reaction after the pop).

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| gbp-A | Standing, chin up | Nose-side fingertips resting on her closed lips, having just popped a big pink gumball into her mouth (the gumball no longer shows); ear-side hand loose at her side | Cheeky grin with closed lips, cheeks round and full, brows up, eyes open on the monster | Closed, cheeks full |
| gbp-B | Blowing, leaning a little forward toward the monster, chin forward | Both hands in loose fists at her sides | Cheeks round, eyes gently closed (the classic blowing face) | Lips pushed out in a small round O |
| gbp-C | Standing straight | Both hands clasped behind her back | Innocent: brows up a little, eyes open on the viewer, small closed-lip smile | Closed |
| gbp-Copen | Same as gbp-C | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to gbp-A | The nose-side hand comes out from behind her back and pops a big pink gumball into her mouth | 0.0 to 0.6 s |
| gbp-A to gbp-B | The hand drops to her side as she leans forward into a blow | 0.9 to 1.3 s |
| gbp-B to gbp-C | She straightens up and puts both hands behind her back | 3.0 to 3.4 s |
| gbp-C to standing | Both hands come out from behind her back and clasp in front of her waist | 4.5 to 5.0 s |

Props: **gbp-prop-bubble** (a big round glossy pink bubble-gum bubble with soft white highlights), **gbp-prop-pop** (a painted burst of popped pink gum shreds and strings flying outward) and **gbp-prop-goo** (a flat puddle of stretchy pink gum with a few strings, lying in the floor's perspective, wide). The game grows the bubble at her lips 1.3 to 2.5 s to about 1.3 times her head, floats it off her lips to the monster, pops it at 3.2 s (the hit, a punch and the painted pop burst in front of the monster), and lays the goo on the ground around the monster's feet for the Bubble Gum status. Skip: nothing exists for this move. Staging: she says nothing while the bubble is at her lips; the gumball is small and shows only inside the first bridge, so it needs no picture.

### Nerds Toss (nts), Skill 2, 5.0 s

Rose takes a box of Nerds from behind her back, plucks one piece, tosses it at a monster and calls its flavour; she does it three times, three random monsters, each Nerd a different colour (grape, strawberry, lemon), and each landing is a candy pop, a freeze and a knock-back. Each hit is 25 percent harder on a Toasty or Dazzled monster (gold pop). Lines (the game's own, kept, read from `data/lines.js` on main): ★ "Have some Nerds!" as the box comes out (2.69 s clip), then ★ "Grape!", "Strawberry!" and "Lemon!" as each Nerd leaves (1.15, 1.57 and 1.49 s clips). The key `floor_is_lava` ("The floor is LAVA! Get on a cushion!") is not spoken in this move: it is Lamby Lover's, and this move has had no lava since nerdstoss2. Keyframes made by Tom 12-11 and prepped (rosekf5, `claude/studio/nts-keyframes-prep.md`); bridges quoted in `claude/studio/nts-bridges-plan.md`.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| nts-A | Standing | Ear-side (near) hand holds an open pastel pink-and-purple candy box at her lower chest (the one held prop, held the same way in every keyframe); nose-side (far) hand dips its fingers into the open top of the box | Closed-lip smile, brows slightly up, eyes open | Closed |
| nts-B | The toss follow-through: leaning forward in a stride, front knee bent | Nose-side arm straight out at shoulder height, fingers open and empty; ear-side hand keeps the box tucked against her waist | Eyes wide, a wide smile | A small open smile |
| nts-Bopen | Same as nts-B | Same | Same | Open wide, speaking the flavour (a mouth-only edit; Claude composites it) |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to nts-A | The ear-side hand brings the box out from behind her back to her lower chest as the nose-side hand dips into it | 0.0 to 0.55 s |
| nts-A to nts-B | She leans into the stride and the nose-side arm swings out in a tossing follow-through (release near the end; played forward again for the second and third toss, free) | 0.90 to 1.35 s, 1.85 to 2.30 s, 2.80 to 3.25 s |
| nts-B to nts-A (bridge 2 played backward) | The arm pulls back and the hand returns to the box, after each toss | 1.50 to 1.85 s, 2.45 to 2.80 s, 3.55 to 3.95 s |
| nts-A to standing (bridge 1 played backward) | The box goes behind her back and her hands clasp at her waist | 4.25 to 4.80 s |

Props: none new, no new prop pictures. **Reused verbatim from the live build (nerdstoss5, spec `data/moves/move-the-floor-is-lava.json`, mirrored in `data/move-specs.js`), none of them Rose's body:**

| Asset | Used for | Files |
| --- | --- | --- |
| `rose/nerdgrape`, `rose/nerdstrawberry`, `rose/nerdlemon` | The three Nerds that fly from the far hand to each monster | `art/raw/stage/rose-nerd{grape,strawberry,lemon}.png`, `art/stage/rose-nerd{grape,strawberry,lemon}.webp`, `data/stage/rose-nerd{grape,strawberry,lemon}.js` (entry `stage-rose-nerds`, prompt `tools/art-library/prompts/stage-rose-nerds-v1.txt`) |
| `rose/sugarburst`, the candy pop | The sparkle at the box and on each landing (violet, pink, yellow; gold and bigger on Toasty or Dazzled) | `art/raw/stage/rose-sugarburst.png`, `art/stage/rose-sugarburst.webp`, `data/stage/rose-sugarburst.js` |
| Sounds | pickup, whoosh, stun, ding | the game's own (`engine/audio.js`) |
| Lines | Rose's four | `data/lines.js`: `nerds_have`, `nerds_grape`, `nerds_strawberry`, `nerds_lemon`; audio `data/voice/rose.js` |

Replaced (Rose's own body clips): `rose_nerds_take` and `rose_nerds_toss` (`data/clips/rose-nerds-take.js`, `data/clips/rose-nerds-toss.js`, `art/clips/rose-nerds-take.webp`, `art/clips/rose-nerds-toss.webp`, from `art/raw/clips/own-rose-nerds-take-t1.mp4` and `own-rose-nerds-toss-t1.mp4`). They are purged only when the new move plays.

Skip: everything in the table above; there is no banner, floor prop, spill or other projectile on this move. Keep verbatim: the freeze, knock-back, shake and the 25 percent bonus, and the three Nerds' colours. Staging: three tosses as the live move has (bridge 2 played forward three times); the anchors `pocket`, `box` and `refill` are re-measured on nts-A and nts-B at wiring.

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

### Chocolate Sharesies (chs), Skill 4, 7.0 s

Rose holds out a bar of chocolate with one bite gone and asks Ms. Cathy for a snack, Ms. Cathy appears and tosses bars (one to the next ally, who glows IN ON IT), and Rose runs in and smacks the monster with her bar, so it covers it in melty chocolate. Line (the game's own, kept): "Miss Cathy, can I have a snack?" at 0.05 s, and "You get one too!" as the smack comes in. Keyframes made by Tom 12-10 and prepped (rosekf1h, `claude/studio/chs-keyframes-prep.md`); bridges quoted in `claude/studio/chs-bridges-plan.md`.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| chs-A | Standing | Nose-side (far) hand holds a half-unwrapped chocolate bar in a red wrapper, one bite gone, out at chest height (the one held prop, held the same way in every keyframe); ear-side hand loose at her side | Sweet, innocent asking face, eyes open | Closed |
| chs-Aopen | Same as chs-A | Same | Same | Open, speaking the line (a mouth-only edit; Claude composites it) |
| chs-B | The smack: leaning into a forward lunge, front knee bent | Nose-side arm swung straight forward at shoulder height holding the bar; ear-side hand on her hip | Playful, fierce, a little mischievous | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to chs-A | The nose-side hand brings the bar out from behind her back to chest height | 0.0 to 0.55 s, and again 3.62 to 4.15 s |
| chs-A to chs-B | She leans into the lunge and swings the bar forward | 4.55 to 5.14 s (hit at 5.14) |
| chs-B to chs-A (bridge 2 played backward) | She pulls back from the smack | 5.60 to 6.20 s |
| chs-A to standing (bridge 1 played backward) | The bar goes behind her back | 1.65 to 2.20 s and 6.20 to 7.00 s |

Props: none new. **Reused verbatim from the live build (sharesiesbake, spec `data/moves/move-giddyup-tata-launch.json`, mirrored in `data/move-specs.js`), none of them Rose's body:**

| Asset | Used for | Files |
| --- | --- | --- |
| Ms. Cathy's toss video (guest clip `cathy_share`) | She arrives in a puff, offers, tosses twice | `art/raw/clips/own-cathy-share-t1.mp4`; baked `data/clips/cathy-share.js` and `art/clips/cathy-share.webp` |
| `cathy/bar`, the chocolate bar she tosses | Two flights, one to the next ally, one to Rose | `art/raw/stage/cathy-bar.png` (cut from video frame 76), `art/stage/cathy-bar.webp`, `data/stage/cathy-bar.js` |
| `cathy/puff`, the puff of smoke | Her arrival and exit | `art/raw/stage/cathy-puff.png`, `art/stage/cathy-puff.webp`, `data/stage/cathy-puff.js` (Art Library entry `stage-cathy-puff`, prompt `tools/art-library/prompts/stage-cathy-puff-v1.txt`) |
| `rose/sugarburst`, the gold pop | Each catch and landing | `art/raw/stage/rose-sugarburst.png`, `art/stage/rose-sugarburst.webp`, `data/stage/rose-sugarburst.js` |
| `rose/chocosplat`, the melty chocolate splat with steam | On the smack | `art/raw/stage/rose-chocosplat.png`, `art/stage/rose-chocosplat.webp`, `data/stage/rose-chocosplat.js` (entry `stage-rose-chocosplat`, prompt `tools/art-library/prompts/stage-rose-chocosplat-v1.txt`) |
| Lines | Rose's two and Ms. Cathy's one (speech synthesis, she has no ElevenLabs voice) | `data/lines.js`: `share_ask`, `share_smack`, and `cathy: share_offer` ("Who wants chocolate?") |

Replaced (Rose's own body clips): `rose_share_ask` and `rose_share_smack` (`data/clips/rose-share-ask.js`, `data/clips/rose-share-smack.js`, `art/clips/rose-share-ask.webp`, `art/clips/rose-share-smack.webp`, from `art/raw/clips/own-rose-share-ask-t1.mp4` and `own-rose-share-smack-t1.mp4`). They are purged only when the new move plays.

Skip: everything in the table above. Keep verbatim: the timing (approach 0.3 s, return 0.3 s, hit `smack.hit` at 5.14 s), the glows, IN ON IT, POWER UP!, the sounds (whoosh, ding, pickup, stun), the shake and the knock-back. Staging: one decision at wiring, because Rose already holds a bar from chs-A, the second bar's flight into her hands and its catch pop would give her two (recommendation in `chs-bridges-plan.md`); the chocolate splat anchor is re-measured on chs-B.

### Ice Cream Fling (icf), Capstone, 10.0 s after the 1.5 s banner

Rose proudly brings out a giant ice cream cone from behind her back, shouts that it is for everybody, and flings it up and over the family at the monster: five scoops stack on its head, then the giant cone jams on top. Line (the game's own, kept): "Ice cream for EVERYBODY!" (`ice_cream_everybody`), starting where it does in the live build (the take.mouth mark). Keyframes made by Tom 12-10 and prepped (rosekf1i, `claude/studio/icf-keyframes-prep.md`); bridges quoted in `claude/studio/icf-bridges-plan.md`. The live build (icfbanner1) measures about 7.55 s, not 10.0; every effect, sound and line time stays as built.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| icf-A | Standing, chin level | Nose-side (far) hand holds a cone of three scoops with sprinkles and a cherry upright at chest height (the one held prop, held by the nose-side hand in every keyframe); ear-side hand loose at her side | Bright, proud grin, eyes open | Open smile |
| icf-B | The follow-through: standing tall, leaning a little forward | Nose-side arm out forward at shoulder height, palm open and up, empty (the cone has left); ear-side hand on her hip | Happy, proud grin, eyes open | Closed |
| icf-Bopen | Same as icf-B | Same | Same | Open, shouting (a mouth-only edit; Claude composites it) |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to icf-A (paid) | The nose-side hand brings the cone out from behind her back up to chest height | The take-out, to the live take.cone mark |
| icf-A to icf-B (paid) | She leans forward and swings the nose-side arm forward and upward in an underhand toss; the cone leaves her hand and the ear-side hand goes to her hip | Ends on the live release (fling.release) |
| icf-B to standing (paid) | She straightens up empty-handed and brings both hands together at her waist | From c6 plus 0.58 s to the end |

Three paid bridges. No repeated scoop or fling cycle exists in the live move (one take, one fling; the five scoops and the cone are drawn by the game), so no bridge is reused. No existing Rose video is reused: the old build used Tom's ic-take and ic-fling clips, which stay until this build replaces them.

Props: none new. **Reused verbatim from the live build (icfbanner1, spec `data/moves/move-double-lamby-return-cart-blitz.json`, mirrored in `data/move-specs.js`), none of them Rose's body:**

| Asset | Used for | Files |
| --- | --- | --- |
| Opening cut-in banner (1.5 s, bust and sound) | Every Capstone's banner, Rose's with her proud bust | `engine/b3-stage.js` (`b3gCapBanner`, `B3G_CAPBANNER`), `art/raw/stage/rose-proud.png`, `art/stage/rose-proud.webp`, `data/stage/rose-proud.js`, banner sound in `engine/audio.js` |
| Sundae Stack and its counts | Five scoops that squash and stack on the monster, the count beside it, the giant cone jam | `engine/b3-sundae.js`; `rose-icfvanilla`, `rose-icfstrawberry`, `rose-icfchocolate`, `rose-icfmint`, `rose-icfbday` (`art/raw/stage/<name>.png`, `art/stage/<name>.webp`, `data/stage/<name>.js`) |
| Cherry-topped cone cutouts | The flying cone and the giant cone | `rose-cone` and `rose-icfcone` (same three paths each) |
| Impact bursts | Each landing | `rose-sugarburst` and `rose-icfsplat` (same three paths each) |
| Spotlight, dim, wash, camera and exit | Dusk over the others, pink spotlight, step out, 1.35 caster zoom, the 40 px whip, the fade at c6 plus 0.58 | the stage steps of the spec file (`dim`, `spot`, `stepout`, `cam`, `wash`, `flash`, `shake`) |
| Sounds and music | Truck jingle, pickup, thud, jump whistle, splat, banner | music track `icecream_truck`; sfx `pickup`, `thud`, `jumpWhistle`, `splat`, `banner` |
| Lines | Rose's line and the game's words | `data/lines.js` `ice_cream_everybody`; the words "1 scoop!" to "5 scoops!" and "...and the cone!" are drawn by the game |

Replaced (Rose's own body clips): `rose_ic_take` and `rose_ic_fling` (`data/clips/rose-ic-take.js`, `data/clips/rose-ic-fling.js`, `art/clips/rose-ic-take.webp`, `art/clips/rose-ic-fling.webp`, from `art/raw/clips/own-rose-ic-take-t1.mp4` and `own-rose-ic-fling-t1.mp4`), and the held-scoop tint table `data/clips/rose-ic-tint.js`, which is keyed to those clips' frames. They are purged only when the new move plays.

Skip: everything in the table above. Keep verbatim: the timing (six hits, 0.38 s apart, the 130 ms freeze on the cone), the camera, the washes, the sounds, the shake and the numbers. Staging: icf-A's cone has three scoops and a cherry, the live held tower five scoops, so the tint table is re-derived at wiring; the line's live time falls on the A hold, so icf-Bopen shows on the B hold.

## Lamby Lover

Rose and her lambs, all comfort and pillow forts, no food. Three moves, 9 keyframes, 6 prop pictures (2 more pictures already exist and are reused).

### Lamby Bop (lbp), Basic, 4.0 s

Rose pulls Lamby out from behind her back, announces the bop, dashes up and bops the monster with Lamby, and a tiny cozy heart flies from the monster to the most-hurt family member; she dashes home and puts Lamby away behind her back. Line ★ "Lamby bop!" (`lamby_bop` in data/lines.js) from 0.6 s for 0.8 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| lbp-A | Standing | Ear-side hand grips Lamby by the middle at belly height so his face is toward the viewer, well below her chin (the one held prop, Lamby only, held the same way in every keyframe); nose-side hand open at her side | Sweet mischievous smile, brows up a little, eyes open on the monster | Closed |
| lbp-Aopen | Same as lbp-A | Same | Same | Open, a happy "Lamby bop!" shape |
| lbp-B | The bop: leaning toward the monster, front knee bent | Ear-side arm swung forward at shoulder height holding Lamby by one hind leg, his body flopped forward at the end of it; nose-side arm out to the side for balance | Gleeful: brows up, eyes open and fixed on the monster | Closed, a big smile |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to lbp-A (paid) | The ear-side hand brings Lamby out from behind her back up to her middle | 0.0 to 0.5 s |
| lbp-A to lbp-B (paid) | She leans in and swings Lamby forward in one bop (lands at 2.1 s) | 1.8 to 2.1 s |
| lbp-A to lbp-B, played backward (free) | Lamby swings back to her middle | 2.7 to 3.0 s |
| lbp-A to standing (bridge 1 played backward, free) | Lamby goes behind her back and her hands come together at her waist | 3.5 to 4.0 s |

The rest of the 4.0 s is held pictures: lbp-A and lbp-Aopen 0.5 to 1.8 s (the line 0.6 to 1.4 s), lbp-B 2.1 to 2.7 s, lbp-A again 3.0 to 3.5 s. Two paid bridges. No existing video is reused: the old build used Tom's lamby-bop clip, which stays until this build replaces it.

Prop: **lbp-prop-heart** (one small plump glossy pink heart with a soft white highlight, whole, centred). The game bops the monster at 2.1 s (a short stop, a small shake, a squash), flies the heart from the monster in a high arc above everyone's heads to the most-hurt family member 2.25 to 2.95 s, and glows that member soft pink 3.0 to 4.0 s (the tiny 5 percent heal), with the words PAT PAT over them from 2.4 s. The game slides Rose, still in lbp-A, to the monster 1.5 to 1.8 s and home 3.1 to 3.5 s. **Skip:** Backup Lamby: he is not held (one prop per keyframe, and the Lamby Lover rule above gives each move one lamb) and the heart is the only thing he used to do; **Backup Lamby in flight** and **sitting** pictures are not needed. Staging: no lamb or fleece in front of her chin while she speaks; the heart goes clear of Tom's head and she never reaches toward the family; the bop is a gentle plush flop on the monster's front, so it does not repeat Lamby Launch (a hammer throw of Lamby).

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
| fil-A | Standing, knees a little bent, leaning toward the monsters | Ear-side hand holds Lamby against her chest; nose-side arm points straight out and down at the floor in front of the monsters, at hip height | Excited and bossy: brows up, eyes wide open, on the floor ahead | Closed |
| fil-Aopen | Same as fil-A | Same | Same | Open, shouting |
| fil-B | A hop pose: up on her toes, knees bent, both feet together (drawn on the grey at row 1097; the game lifts her onto the cushion) | Ear-side hand holds Lamby against her chest; nose-side arm out to the side at shoulder height for balance | Thrilled grin, eyes open, on the monsters | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to fil-A | The ear-side hand brings Lamby out from behind her back to her chest as the nose-side arm points down at the floor ahead | 0.0 to 0.5 s |
| fil-A to fil-B | She crouches and hops straight up, landing on her toes with both feet together (the game sets her on the cushion at the landing, 3.0 s) | 2.6 to 3.0 s |
| fil-A to fil-B, played backward | She hops back down into the pointing pose (the game sets her back on the grass) | 5.2 to 5.6 s |
| fil-A to standing (bridge 1 played backward) | Lamby goes behind her back and her pointing arm comes down | 6.4 to 7.0 s |

Props: **fil-prop-lava** (a wide puddle of bright orange-red pretend lava with round bubbles and a darker crust at the edge, lying flat in the floor's perspective), **fil-prop-lavasplash** (a painted burst of orange lava blobs splashing up) and **fil-prop-cushion** (a fat square couch cushion, soft blue with piped edges and a button in the middle, lying flat on the floor, seen from a low three-quarter angle). The game turns the floor under the monster row into the lava on "LAVA!" (1.0 s, it spreads from the middle in 0.4 s), drops the cushion beside her feet at 2.4 s, splashes the lava up on every monster in the row at 3.4 s (the hit, Sizzle, the monsters hop, Toasty), glows the cushion soft gold under her as her pillow shield 3.6 to 4.4 s (see-through, she stays visible), fades the lava 5.2 to 6.0 s and the cushion by 6.4 s. Skip: Lamby needs no picture of his own (he never leaves her hand). The old cushion pictures are whoopee cushions or an upright pillow, so the flat couch cushion is new (Tom's eye E69: a thing she stands on lies flat under her feet). Staging: Lamby is held at her chest, not at full reach on her near side, where the fourth member stands.

## Prankster

Rose the giggling prankster with Nana's tricks: every prank is a real toy prank a 6-year-old pulls. Four entries, 14 keyframes, 3 prop pictures (the other pictures already exist and are reused).

### Sneaky Nose Boop (snb), Basic, 4.0 s

Rose tiptoes over to the monster, boops its nose with one finger and says "Boop!", and a small speed arrow slides from the monster to her (she steals 10 percent Speed); then she tiptoes home. Line ★ "Boop!" (`boop` in data/lines.js) from 1.8 s for 0.5 s (as the finger lands).

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| snb-A | Sneaking: knees a little bent, leaning slightly toward the monster (as approved 12-11 her feet stay flat on the ground, not on her toes) | Ear-side hand raised in front of her at shoulder height, elbow bent close to her body, one index finger pointing forward and the other fingers curled; nose-side hand loose at her side. No prop | Sly grin with closed lips, brows up, eyes open on the monster | Closed |
| snb-B | The boop: leaning forward, feet flat on the ground as in snb-A (approved 12-11) | Ear-side arm straight out forward at shoulder height, index finger pointing forward, the other fingers curled; nose-side hand loose at her side | Delighted: brows up, eyes open on the monster, a big grin | Closed |
| snb-Bopen | Same as snb-B | Same | Same | Open, a round "Boop!" |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to snb-A (paid) | She rises onto her toes, leans in and brings one finger up in front of her | 0.0 to 0.5 s |
| snb-A to snb-B (paid) | The arm extends straight forward and the finger taps (lands at 1.8 s) | 1.5 to 1.8 s |
| snb-A to snb-B, played backward (free) | The arm pulls back and the finger comes in to her chest | 2.6 to 2.9 s |
| snb-A to standing (bridge 1 played backward, free) | She settles onto flat feet and her hands come together at her waist | 3.4 to 4.0 s |

The rest of the 4.0 s is held pictures: snb-A 0.5 to 1.5 s, snb-B and snb-Bopen 1.8 to 2.6 s (the line 1.8 to 2.3 s), snb-A again 2.9 to 3.4 s. Two paid bridges. No existing video is reused: the old build used Tom's prank-boop clip, which stays until this build replaces it.

Prop: **snb-prop-speedarrow** (a small glossy pink and white double chevron arrow pointing to the picture's right, whole, centred; the game turns it to point at Rose). The game slides Rose, still in snb-A, to the monster in a slow creeping slide 0.6 to 1.5 s and home 2.9 to 3.4 s; at 1.8 s the boop lands (a short stop and a squash on the monster) with the words BOOP! over it, and the speed arrow slides from the monster to Rose 2.0 to 2.4 s with a soft pink glow on her. Skip: nothing else exists for this move; the old build's ribbon is not used. Staging: one finger, not a palm, so it does not repeat the Joy-Buzzer High-Five; the finger points at the monster's nose, and the game sets how far she slides so a tall monster and a small one both get booted on the nose; no prop in her hands.

### Nana's Joy-Buzzer High-Five (njb), Skill 2, 5.0 s

Rose runs up to the monster, shows the viewer the joy buzzer hidden in her palm, offers a high five, BZZZT, the monster jolts, a buff pops off it and flies to the family, and Rose shows off the buzzer again. Lines (drafts): "Up top!" from 1.0 s for 0.5 s, then "Gotcha!" from 2.5 s for 0.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| njb-A | Standing | Nose-side hand palm up at chest height, showing a joy buzzer in the palm toward the viewer (a round silver joy buzzer with a red button in the middle, a little bigger than a real one, filling her palm); ear-side hand cupped beside it, hiding it from the monster | Sneaky big grin, brows up, eyes open on the viewer | Closed |
| njb-Aopen | Same as njb-A | Same | Same | Open |
| njb-B | The high five: leaning toward the monster, front knee bent | Nose-side arm stretched forward at shoulder height, palm flat and open toward the monster (the buzzer pressed in the palm, out of sight); ear-side hand on her hip | Bright innocent smile, eyes open on the monster | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to njb-A | The nose-side hand comes out from behind her back palm up with the buzzer as the ear-side hand cups beside it | 0.45 to 0.95 s (after her run video brings her to the monster, 0.0 to 0.45 s) |
| njb-A to njb-B | The nose-side arm swings forward and slaps her open palm out at the monster (contact 1.85 s) | 1.5 to 1.85 s |
| njb-A to njb-B, played backward | The arm pulls back and the palm turns up to show the buzzer again | 2.0 to 2.4 s |
| njb-A to standing (bridge 1 played backward) | The buzzer goes behind her back and her hands come together at her waist | 3.6 to 4.1 s (then her run video takes her home, 4.1 to 4.5 s) |

Prop: **njb-prop-zap** (a painted burst of crackling yellow electric zigzags, a cartoon buzz). The game puts it at her palm on the monster at 1.85 s with a short stop and a shake (the hit, Racket, Buzzed), then a buff it stole pops off the monster and arcs high over the family's heads to a family member 2.0 to 2.9 s. Skip: her run video exists; the buff icons are the game's own. Staging: she says "Up top!" in the pose that sets it up, before the slap; the buzzer is one held prop, small, so it is drawn a little oversized; the slap is a palm on the monster's front, not a punch, so it does not repeat Sneaky Nose Boop (one finger on the nose).

### Rubber-Snake Toss (rst), Skill 3, 7.0 s

Rose dangles a floppy rubber snake, wiggles it like it is alive, flings it low across the floor at the monster row and shouts SNAKE; the monsters leap back in fright and drop their guard, and she tells them it is fake. Lines (drafts): "SNAAAKE!" from 3.0 s for 0.8 s, then "It's FAKE!" from 4.4 s for 0.7 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| rst-A | Standing | Nose-side hand holds a long rubber snake by the tail at chest height, the snake hanging down to her knees (a floppy toy rubber snake, bright green with yellow stripes, a little longer than her arm); ear-side hand loose at her side | Sneaky grin, brows up, eyes open on the monsters | Closed |
| rst-A2 | Same body as rst-A | The nose-side hand a little lower and nearer her body, the snake curled up in an S shape | Same | Closed |
| rst-B | Follow-through of a low fling: crouched, knees bent, leaning toward the monsters | Nose-side arm swung forward and low at knee height, hand open and empty; ear-side hand on her knee | Excited: brows up, eyes wide open, on the floor ahead | Closed |
| rst-Bopen | Same as rst-B | Same | Same | Open, shouting |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to rst-A | The nose-side hand brings the snake out from behind her back and lets it dangle | 0.0 to 0.6 s |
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
| bas-C | Hiding: crouched down low, knees bent deep, head ducked a little | Nose-side index finger pressed to her closed lips (shh); ear-side hand on her knee | Sneaky: brows up, eyes open, peeking at the monsters | Closed |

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
| Lollipop Whack | "Lollipop WHACK!" | 2.7 s, 0.7 s | Draft (no spoken line in data/lines.js; the game shows the words LOLLIPOP WHACK!) |
| Lamby Bop | "Lamby bop!" | 0.6 s, 0.8 s | ★ Rose's own line (`lamby_bop` in data/lines.js) |
| Sneaky Nose Boop | "Boop!" | 1.8 s, 0.5 s | ★ Rose's own line (`boop` in data/lines.js) |
| Giant Bubble-Gum POP! | "It was just ONE piece!" | 3.5 s, 1.0 s | Draft |
| Nerds Toss | "Have some Nerds!", then "Grape!", "Strawberry!", "Lemon!" | About 0.0 s (2.69 s clip), then at each Nerd (about 2.2 s, 2.5 s, 3.2 s on the live build; 1.15, 1.57, 1.49 s clips) | ★ Rose's own lines (`nerds_have`, `nerds_grape`, `nerds_strawberry`, `nerds_lemon` in data/lines.js). The key `floor_is_lava` in that file is Lamby Lover's, not this move's |
| Piping-Hot Cocoa Splash | "HOT! Hot hot hot!" | 2.8 s, 1.2 s | Draft |
| Ice Cream Fling | "Ice cream for EVERYBODY!" | Live time (take.mouth), kept | ★ Rose's own line (`ice_cream_everybody` in data/lines.js) |
| Backup-Lamby Snuggle Tuck | "You can borrow Backup Lamby!" | 0.6 s, 1.4 s | Draft |
| The Floor Is Lava! | "The floor is LAVA! Get on a cushion!" | 0.5 s, 2.0 s | ★ Rose's own line (`floor_is_lava` in data/lines.js) |
| Nana's Joy-Buzzer High-Five | "Up top!" then "Gotcha!" | 1.0 s, 0.5 s; 2.5 s, 0.6 s | Drafts |
| Rubber-Snake Toss | "SNAAAKE!" then "It's FAKE!" | 3.0 s, 0.8 s; 4.4 s, 0.7 s | Drafts |
| Backup-Lamby Bait & Switch, turn 1 | "Shh, stay put, Lamby!" | 0.5 s, 1.4 s | ★ Rose's own line (`bait_lob` in data/lines.js) |

A draft line goes into the game only after Tom approves it, wired to its move in the same change (no unused voice).

## After delivery

Once a move's zip is in the chat, Claude takes the move the rest of the way (the Delivery steps above). Tom's next look is the raw bridges of that move, then the Vibe's reel in the game.
