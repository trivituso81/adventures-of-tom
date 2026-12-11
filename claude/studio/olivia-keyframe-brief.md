# Olivia keyframe brief

Dec 10, 2026 · for Tom Rivituso · repo copy: `claude/studio/olivia-keyframe-brief.md`

## What this brief is for

This brief lists every keyframe and prop picture needed for all three of Olivia's battle Vibes: News Anchor (6 moves), Working Mom (6 moves) and Rope Champ (6 moves). Gemini paints them one move at a time; Claude turns them into the animation. None of Olivia's 18 moves plays a clip Tom made himself, so all 18 are briefed. Twelve moves still play generic stand-in videos and six have nothing of their own yet; this set replaces them all and retires her old Battle 2 icons and code-drawn set pieces.

**The game.** The Adventures of Tom is a phone RPG starring Tom's real family, painted in a realistic caricature style: an oversized head, a slim body, soft shading and warm light from the upper left. Olivia is Tom's cousin: 5 ft 8, a TV journalist for LivNews, a mom of two (Lachlan, 4, and Isla, 1, with her 6 ft 4 husband Michael), a former jump-rope champion who is still competitive with her brother Bobby, and a woman who fact-checks everything. In a fight she is brisk, quick and funny: the joke is a professional on the clock, in the middle of a monster fight, with kids' snacks in her bag.

**How a battle move is built.** A move is a short timeline, 4 to 10 seconds long:

1. **Keyframes:** still pictures of Olivia in each key pose of the move. These are what this brief asks for.
2. **Bridges:** a video model animates between two keyframes. The first and last frame of each bridge video are the two keyframes, exactly. Each bridge is one action, about 0.92 s as made, then sped up or slowed in the game (never faster than about 4 times). A bridge can also be played backward for free.
3. **What the game draws:** anything that leaves Olivia's hands or is not part of her body: a flying question mark, a spotlight rig, a banner, a studio backdrop, a helicopter, a stamp, a snack pouch, a juice-box geyser, a cameo of Lachlan or of Michael, a rope sweeping the grass, bleachers and pyro, bursts and glows. The game draws these over the video from separate prop pictures. They never appear in a keyframe except while held.
4. **Mouths:** when Olivia speaks in a held pose, the game swaps two pictures of that pose, mouth closed and mouth open. The open picture differs from the closed one at the mouth only.
5. **Travel:** when Olivia runs to a monster, the game carries her with her own run video. Every keyframe stays on the anchor's spot; a bridge never travels.

**How to read a move entry.** Each move has:

- the story in one line, its length and its spoken line with its start time and length (★ marks Olivia's own line from the game, word for word; every other line is a draft until Tom approves it);
- a table of keyframes, each with a file name, the pose, the hands and prop, the face and the mouth;
- a table of bridges: which keyframe to which, the one action, and when it shows on screen (a row marked "the game" is her run video, not a paid bridge);
- the prop pictures to paint separately, what the game does with them, and what already exists and is skipped;
- staging constraints and earlier notes, so the new keyframes avoid known problems.

**Standing** means Olivia's own standing pose, the anchor below. Every Olivia move starts and ends on it, empty-handed: every held prop comes out from behind her back in the first bridge and goes back behind her back in the last one.

## Kept and briefed: the split

Kept (a clip Tom made himself, `art/raw/clips/own-olivia-*.mp4`, wired in a move's assembly): **none.** Tom's own Olivia videos are her standard poses only (idle, run, hit, dodge, knocked out, victory) and a guard rise and lower; no move file of hers has an assembly. All 18 moves are briefed here.

| Vibe | Slot | Move (id) | Code | Plays today |
| --- | --- | --- | --- | --- |
| News Anchor | Basic | Hot-Mic Question (`hot_mic_question`) | hmq | Her stand-in strike video |
| News Anchor | Skill 1 | On-The-Record Quote (`on_the_record_quote`) | otq | Nothing of its own (new in spec v12.1) |
| News Anchor | Skill 2 | Camera-Crew Spotlight (`camera_crew_spotlight`) | csl | Her stand-in cast video |
| News Anchor | Skill 3 | "Is This Real?" Fact-Check (`is_this_real_fact_check`) | ifc | Her stand-in cast video |
| News Anchor | Skill 4 | Teleprompter Speed-Read (`teleprompter_speed_read`) | tsr | Nothing of its own (new in spec v12.1) |
| News Anchor | Capstone | LivNews Breaking Exclusive (`livnews_breaking_exclusive`) | lbx | Her stand-in cast video |
| Working Mom | Basic | Baby-Wipe Swipe (`baby_wipe_swipe`) | bws | Her stand-in video |
| Working Mom | Skill 1 | Color-Coded Calendar Block (`color_coded_calendar_block`) | cbl | Nothing of its own (new in spec v12.1) |
| Working Mom | Skill 2 | Diaper-Bag Snack Drop (`diaper_bag_snack_drop`) | dbd | Her stand-in cast video |
| Working Mom | Skill 3 | "Lachlan, NO!" Tackle (`lachlan_no_tackle`) | lnt | Nothing of its own (new in spec v12.1) |
| Working Mom | Skill 4 | Organic Juice-Box Bomb (`cool_mist_humidifier`) | jbb | Her stand-in cast video (the id is an old humidifier name) |
| Working Mom | Capstone | "Michael, Grab the Kids!" (`michael_grab_the_kids`) | mgk | Her stand-in cast video |
| Rope Champ | Basic | Rusty Speed-Rope Snap (`rusty_speed_rope_snap`) | rsr | Her stand-in strike video |
| Rope Champ | Skill 1 | "Better Than Bobby!" Hype (`better_than_bobby_hype`) | btb | Her stand-in video |
| Rope Champ | Skill 2 | Criss-Cross Double-Under (`criss_cross_double_under`) | cdu | Her stand-in strike video |
| Rope Champ | Skill 3 | Jump-Rope Tripwire Sweep (`jump_rope_tripwire_sweep`) | jts | Nothing of its own (new in spec v12.1) |
| Rope Champ | Skill 4 | Dutch-Rope Relay Pass (`dutch_rope_relay_pass`) | drp | Nothing of its own (new in spec v12.1) |
| Rope Champ | Capstone | Regional Championship Freestyle (`regional_championship_freestyle`) | rcf | Her stand-in cast video, plus the old code `setpiece_gym_bleachers_and_ruckus_crest` |

No code clashes with Grace's (bbp, nsp, smb, csp, bbu, gss, gbf, sst, ovs, scb, bgt, mpm, jhc, fse, hip, srb, gsp, tte), Rose's (gbp, phc, bst, fil, njb, rst, bas), Deedee's (wsp, tls, wfh, tbb, lyf, pws, lps, dmb, asw, ccm, wbt, tmb, wst, tlp, wam, wop, bcs, fsd), TNB's (wtl, bss, ctb, sss, tak, scp, lpc, ebt, mth, cks, wtr, bhe, fcs, ygf, pwc, ccp, bpt, cot) or Tom's studio codes (ct, cc, sg, ho, kc, ss, spb, pdw, ptb, hdb, tts).

## Olivia character lock

**The anchor.** `art/raw/stage/studio-olivia-idle-grey.png` in `trivituso81/adventures-of-tom` (branch `main`). Public link to attach to Gemini: https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-olivia-idle-grey.png

It is the first frame of her battle idle video (`art/raw/clips/own-olivia-idle-t1.mp4`, the idle the game plays), keyed from magenta onto flat #808080 by `tools/clip-bake/grace_anchor.py` with nothing moved or scaled. Her video is 720 px wide, so the anchor's x is the video's x. `piccheck --feet 1097` PASS (no ghost shapes, flat border, feet row). Frame 0 of a video is a little soft and has a faint pink fringe at the hair tips; Gemini should repaint to the same look, not copy the fringe.

| Measure | Value |
| --- | --- |
| Canvas | 720 x 1280, flat #808080 |
| Feet row (her lowest shoe) | 1097 |
| Top of her hair | row 334 |
| Height | 764 px |
| Feet x-centre | 358.5 (both shoes from x 258 to 459) |
| Figure x-centre | 358.5 (figure from x 216 to 501) |
| Head | top of hair to chin about 0.27 of her height |

**Body and face.** Realistic caricature of an adult woman: oversized head, slim body, soft shading, warm light from the upper left. Long wavy honey-blonde hair past the shoulders with an off-centre part; large brown eyes with lashes; arched brown brows; a big warm toothy smile; rosy cheeks. She stands relaxed in three-quarter view facing the viewer's left, head turned left, arms hanging.

**Default outfit.**

| Part | Look |
| --- | --- |
| Top | Cream cable-knit cardigan with four round gold-tone buttons, ribbed crew neckline, hem and cuffs, gathered sleeves |
| Skirt | Dusty-pink A-line skirt with dark maroon-brown leopard spots, above the knee |
| Legs and shoes | Bare legs; cream canvas slip-on sneakers with outlined soles |
| Jewellery | A small gold hoop earring in the near ear (the picture's right side); a fine gold chain necklace with tiny star charms |
| Hands | Bare: no watch, bracelet or ring |

**Near-hand marker.** The gold hoop earring is on the near side (the picture's right). "Earring-side hand" is the near hand, the one closest to the viewer; "far hand" is the other. This brief never says left or right for her hands (she faces left, so left and right flip with the view).

## Per-Vibe outfit locks

| Vibe | Anchor | Why |
| --- | --- | --- |
| News Anchor | Base anchor `studio-olivia-idle-grey.png`. No Vibe anchor. | The microphone, the tablet and the magnifying glass are the costume; no blazer. |
| Working Mom | Base anchor `studio-olivia-idle-grey.png`. No Vibe anchor. | The diaper bag and the juice box are the costume; no apron, no tote on her shoulder at rest. |
| Rope Champ | Base anchor `studio-olivia-idle-grey.png`. No Vibe anchor. | The speed rope is the costume; no tracksuit or champion's jacket. |

Decision (Claude's): no Vibe outfits for Olivia. Every move starts and ends on her battle idle video, which is in the cardigan and the leopard skirt; a blazer or a tracksuit would change her clothes on screen at both ends of every move. If a Vibe outfit is wanted later, it needs a new empty-handed anchor `<vibe>-idle.png` and a matching idle video first.

## Rules for every keyframe

Every keyframe is an edit of Olivia's anchor: same canvas, same size, same spot, same look. The video model treats the first and last pictures as fixed, so any drift between keyframes becomes a jump on screen.

| Rule | Detail |
| --- | --- |
| Canvas | 720 x 1280 pixels (portrait 9:16), PNG. A JPEG or a bigger 9:16 picture is fine: Claude converts it. |
| Background | Flat solid grey #808080 to every edge. No floor, no shadow, no gradient, no vignette. |
| Start from the anchor | Edit `studio-olivia-idle-grey.png`. Keep her face, head size, body proportions, hair, earring, necklace, outfit and drawing style exactly. Change only what the pose needs. |
| Same size and spot | Her lowest shoe stays on row 1097, she stays 764 px tall and centred on the same x (feet x-centre 358.5). A crouch, a lean or a lunge bends the body; it never shrinks or moves the figure. |
| Whole body | Head to shoes in frame with a clear margin. Nothing cropped, including a rope, a bag or a prop. |
| Facing | She faces the viewer's left in three-quarter view, toward the monsters, as in the anchor. Never turn her to face right. |
| Outfit | The default outfit in every frame (table above). |
| Arms | No arms raised above her head: her head is over a quarter of her height, so a hand above it looks wrong. Every reach, point, wave and count stays at shoulder height or lower. A rope loop may pass behind her at head height; her arms never go up there. |
| Props | At most one held prop per keyframe (a speed rope with its two grips counts as one thing, as does a bag or a tablet), clearly separate from the body, held the same way in every keyframe of the move. A prop is the real object at a size an adult holds and uses the real way, a little oversized at most. Its working part (the microphone's head, the magnifying glass's lens, the phone's screen, the bag's mouth) faces the viewer and the monsters. |
| Where a prop comes from | Every held prop comes out from behind her back in the first bridge and is big enough to have been hidden there: a microphone, a magnifying glass, a tablet, a phone, a baby wipe, a juice box, a speed rope and the diaper bag all fit behind a back. A small or a big thing that simply appears in the first keyframe falls in from above on screen (`claude/studio/nsp-tries.md`); if an entrance still misses twice the same way, the game covers it with a 0.1 s flash and the move starts on keyframe A. |
| Faces | Eyes open unless the entry says shut. Clear, warm, quick faces in the painted look, the way a real brisk professional mom makes the face: never cartoonish, manic, scary or smug, never half-closed or sleepy eyes. A surprised face is subtle: brows up a little, eyes a little wider (the shouts in lnt and mgk are the one place for a wide mouth). |
| Mouth | Nothing held in front of her mouth or chin while she speaks. |
| Mouth pairs | Where an entry lists a talk picture (for example hmq-A and hmq-Aopen), the open one is a mouth-only edit: every pixel outside the mouth and jaw identical to the closed one. Claude composites it either way. |
| Hands | Real hands with five fingers; a counting hand or an air-quote hand shows exactly the fingers the entry names, and no more. |
| Never in a keyframe | Motion lines, blur, sparkles, steam, light beams, glows, words (except the two painted banners, which are prop pictures), a second copy of a prop, the thing she sends once it leaves her hand, any other person (Lachlan, Isla, Michael and Bobby are game-drawn cameos), any vehicle, any floor or setting. |

**Prop pictures** (the things the game draws) follow the same canvas and grey background: one object per file, centred, whole, painted in the same warm painted style as Olivia, never a pencil sketch or flat cartoon. The object fills most of the canvas; the game scales it. Label art is original, never a copied brand label or logo. A thing the game lays on the ground (a rope, a dust cloud) is painted lying in the floor's perspective, seen from a low three-quarter angle. A vehicle is painted whole, side-on with a slight three-quarter turn. A backdrop fills the whole canvas edge to edge. A painted sign's words are spelled exactly as the entry writes them (ON THE RECORD, FAKE and BREAKING); the other signs and screens carry no readable words. A cameo of a person is painted whole, in the warm painted look of the family art, with the likeness of the reference named in its entry.

## Staging constraints for Olivia (from the real fight)

Measured with `node tools/b3_lineup_test.js --table` (engine/b3-book.js) at 951 x 648. Olivia is only in the one measured party, Tom, Amy, Justin and Olivia; the numbers below are for that party.

| Constraint | What it means for her keyframes |
| --- | --- |
| Her place in the line | She stands fourth and last in the slanted line (the nearest to the viewer and the farthest from the monsters): centre x 883, feet at row 512 (row 474 if she is in the Back row). Nobody stands in front of her and she is drawn over everyone; 100% of her shows, while the others show about 70%. |
| Her size | About 221 px tall at the iPhone Duo size; Tom is 231 px, Justin 247, Amy and Deedee 211, TNB 228 and Rose 130. Her box is about 86 px wide (0.39 of her height). A held prop must read at that size: a little oversized, a clear shape and colour. |
| Justin is right in front of her far side | Justin (the tallest) stands just ahead of her toward the monsters; his feet are 25 px higher on screen, so his face is just above her head. Anything she holds out on her far side at shoulder or chest height covers his neck, chest and near arm for as long as it is out. Reaches toward the monsters are short (under 0.4 s) and at shoulder height; held poses stay close to her body. |
| Her near side is the screen's edge | Only about 25 to 30 px of screen lie beyond her near side. Anything at reach on her near side is cut off by the edge. Near-side hands and a hip arm stay close to her body. |
| Things sent to the family | A thing she sends to a family member (the invite, the snacks, the relay baton, the shimmer) is game-drawn and flies in a high arc above everyone's heads. She never reaches toward the family. |
| No touching | Two family members never touch. Nothing is handed from hand to hand. A kid on her hip is a game-drawn cameo layer, not a person in a keyframe. |
| Running in | Seven moves need contact: hmq, bws (foe version), lnt, rsr, cdu, drp and the Capstone rcf, which run in with her own run video (0.45 s in, 0.38 s home). Every other move plays at her spot and stays there (no step forward, Tom's eye E51). |
| Nothing on a monster's body | A monster's head moves inside its video, so a question mark, a stamp, a splat, a slash or juice lands in front of it or on the ground line at its feet, never stuck on it. A touch is a moment of contact, never left on it. |
| Set pieces | A camera rig, a geyser, a rope wave and the bleachers stand on the open grass between the family and the monsters or along the far edge behind the monsters, never in front of the family's legs. A big piece comes from above or from the far side, never through the family. |
| No arms over her head | See the rules above. |
| Food only in Working Mom | Only dbd (snack pouches and a sippy cup) and jbb (a juice box) show food or drink. The other Working Mom moves hold a wipe and a phone; News Anchor holds a mic, a glass and a tablet; Rope Champ holds a rope. |
| One figure size | Every keyframe keeps the anchor's 764 px height. |
| Real things, used the real way | A magnifying glass is held by its handle, a speed rope is held by its two grips and swung from the wrists, a diaper bag is carried by its straps and dug into from the top (Tom's eye E66 to E68). |
| Write what should be seen | Name brows, eyes and mouth plainly; never a novelist's hint, and never "squint", "smug" or "sleepy" (Tom's eye E55, E76). Her energy is in her brisk, bright eyes and a quick grin. |
| An attack reads as an attack | Eyes on the monster, the body going toward it, a held hit pose. |
| No overlap with the family's moves | Checked in each entry. Olivia owns the microphone and news graphics, the phone and calendar, her kids as cameos and the speed rope. Deedee owns spray, swabs, blankets and Home Cook; TNB owns clay, boards and pizza; Grace owns squishies and glitter; Rose owns Lamby; Tom owns doors, bread and baking. |

## Delivery

| What | Where and how |
| --- | --- |
| Make | In Gemini, one move at a time: attach `studio-olivia-idle-grey.png` and this brief, ask for that move's keyframes and props by file name. |
| Send | Zip the approved pictures of one move and attach the zip to Claude in the chat with "Keyframes for <move code> attached" (for example "Keyframes for hmq attached"). No github.com upload. |
| Names in the zip | `<move code>-<frame>.png` (or .jpeg), for example `hmq-A.png`, `hmq-Aopen.png`; props `<move code>-prop-<thing>.png`, for example `hmq-prop-qmark.png`. |
| News Anchor folder | `art/raw/keyframes/olivia-news-anchor/` |
| Working Mom folder | `art/raw/keyframes/olivia-working-mom/` |
| Rope Champ folder | `art/raw/keyframes/olivia-rope-champ/` |
| Keeping an old picture | Say so instead of sending it again. A picture another move reuses (btb-prop-glow in cdu, cdu-prop-slash in rcf, cdu-A, cdu-Aopen and cdu-B in rcf) is painted once. |

What Claude does with the zip (free, no spend):

1. **Resize:** every picture to 720 x 1280 PNG (box filter).
2. **Background:** the grey connected to the border, within 14 levels of #808080, snapped to exactly #808080.
3. **Auto-shift:** each figure keyframe is aligned to the anchor (feet row 1097, feet x-centre 358.5) by up to plus or minus 6 px on #808080. A picture more than 6 px off goes back to Tom with the measurement; nothing is redrawn. A wide stance, a lunge, a crouch or a one-foot pose aligns its feet row only (the jts crouch and the rcf knee lift are aligned by the standing foot).
4. **Mouth-only composite:** every `*open` picture is lined up to its closed twin on the upper face, then only its mouth and jaw are pasted onto the closed picture (hard outer edge, 4 px feather inside); every other pixel is identical to the closed picture, and the script asserts it. A shout picture with no closed twin (lnt-A, mgk-A, mgk-B) is checked, not composited.
5. **Props:** resized and background-snapped only.
6. **Check:** `python3 -I tools/polish/piccheck.py --anchor art/raw/stage/studio-olivia-idle-grey.png --feet 1097` on each figure (no ghost shapes, flat background, feet row) and a look at the whole set side by side. A picture that fails goes back to Tom with the reason; nothing is fixed by guessing. Record: `claude/studio/<code>-keyframes-prep.md`.
7. **Commit** the prepped PNGs to the Vibe's folder.

Then the paid steps, each quoted before any spend:

1. **Quote:** Claude writes `claude/studio/<code>-bridges.json` and a plan with each bridge's first frame, last frame, motion prompt and on-screen time, prices it with fal's estimate (H3 Max at 768P bills $0.0736 for a 0.92 s bridge, as measured on Grace's bbp and nsp), says the total in the chat and waits for Tom's OK.
2. **Bridges:** one pass per bridge on fal `minimax/h3-max/image-to-video`, 768P, seed 1, prompt expansion off, first and last frame locked to the two keyframes, physical motion words only (no left or right, no feelings). Every paid request is logged in `claude/studio/fal-spend.json`; Claude alerts Tom when one move passes $2.
3. **Tom's QA:** the raw bridges go to Tom before anything else is paid. A failed bridge gets one retry that changes only the prompt, quoted again; two misses the same way is a stop, and Tom supplies an extra keyframe instead.
4. **Cut-out:** a Bria matte of each bridge Tom passed (about $0.13 each), then the frames are picked and baked.
5. **Wire and test:** the move file is written from the timings below with the props, line and game-drawn effects; a test is added; the move is recorded in real fights at the iPhone Duo size (951 x 648) and scored by a separate critic. Her own run video is 720 px wide like the bridges, so a bridge joins it at the same x with no shift.
6. **Reel:** BATTLE LAB, SOLO, Olivia, then REEL plays every finished move of the Vibe in a row.

Rough cost: 62 paid bridges at $0.0736, plus a Bria cut-out each at about $0.13, so about $0.20 a bridge and about $12.40 for all 18 moves, plus any retries. Repeated actions (the air quotes, the sways, the cross-over flurry, the rope turns and every way back) reuse one bridge played forward and back for free, and rcf reuses cdu's first two bridges.

## Master move table

| Vibe | Move | Code | Slot | Length |
| --- | --- | --- | --- | --- |
| News Anchor | Hot-Mic Question | hmq | Basic | 4.0 s |
| News Anchor | On-The-Record Quote | otq | Skill 1 | 5.0 s |
| News Anchor | Camera-Crew Spotlight | csl | Skill 2 | 5.0 s |
| News Anchor | "Is This Real?" Fact-Check | ifc | Skill 3 | 7.0 s |
| News Anchor | Teleprompter Speed-Read | tsr | Skill 4 | 7.0 s |
| News Anchor | LivNews Breaking Exclusive | lbx | Capstone | 10.0 s after the 1.5 s banner |
| Working Mom | Baby-Wipe Swipe | bws | Basic | 4.0 s |
| Working Mom | Color-Coded Calendar Block | cbl | Skill 1 | 5.0 s |
| Working Mom | Diaper-Bag Snack Drop | dbd | Skill 2 | 5.0 s |
| Working Mom | "Lachlan, NO!" Tackle | lnt | Skill 3 | 7.0 s |
| Working Mom | Organic Juice-Box Bomb | jbb | Skill 4 | 7.0 s |
| Working Mom | "Michael, Grab the Kids!" | mgk | Capstone | 10.0 s after the 1.5 s banner |
| Rope Champ | Rusty Speed-Rope Snap | rsr | Basic | 4.0 s |
| Rope Champ | "Better Than Bobby!" Hype | btb | Skill 1 | 5.0 s |
| Rope Champ | Criss-Cross Double-Under | cdu | Skill 2 | 5.0 s |
| Rope Champ | Jump-Rope Tripwire Sweep | jts | Skill 3 | 7.0 s |
| Rope Champ | Dutch-Rope Relay Pass | drp | Skill 4 | 7.0 s |
| Rope Champ | Regional Championship Freestyle | rcf | Capstone | 10.0 s after the 1.5 s banner |

The slot lengths: Basic 4.0 s, Skills 1 and 2 5.0 s, Skills 3 and 4 7.0 s, Capstone 10.0 s after the 1.5 s banner. The game already makes every Capstone's banner from Olivia's bust (`art/stage/olivia-bust.webp`); its 10 seconds start after the banner.

Totals: 66 keyframes and 39 prop pictures (News Anchor 23 and 16, Working Mom 21 and 14, Rope Champ 22 and 9), and 62 paid bridges (News Anchor 21, Working Mom 20, Rope Champ 21).

Where to start: News Anchor is the Vibe Olivia starts with, and its Basic Hot-Mic Question (hmq) needs only three pictures of her and three paid bridges.

## News Anchor

Olivia on the clock: every tool is a real newsroom thing (a handheld mic, a camera crew, a magnifying glass, a tablet), used the real way. No food. Six moves, 23 keyframes, 16 prop pictures.

### Hot-Mic Question (hmq), Basic, 4.0 s

Olivia runs up to the monster, cocks a live LivNews microphone back by her shoulder, asks one hard question, and jabs the mic at its face; a painted question mark and a camera flash pop at the hit. Line ★ "SOURCE?" from 1.0 s for 0.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| hmq-A | Standing, weight on her back foot, leaning toward the monster, elbow bent | Near hand holds a handheld news microphone cocked back beside her shoulder (black grip, silver mesh head, a small blank red cube flag under the head), pointed at the monster; far hand loose at her side | Sharp and ready: brows level and drawn a little together, eyes open on the monster, mouth set | Closed |
| hmq-Aopen | Same as hmq-A | Same | Same | Open, one short word |
| hmq-B | Follow-through of the jab, leaning forward onto her front foot | Near arm straight out toward the monster at shoulder height with the mic at the end of it, the head of the mic forward; far hand on her hip | Pleased and pointed: brows up a little, eyes open on the monster, a small tight grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game, not a bridge) | Her own run video carries her to the monster and, at the end, home (0.45 s in, 0.38 s home) | 0.0 to 0.45 s, and 3.62 to 4.0 s |
| standing to hmq-A | The mic comes out from behind her back into her near hand beside her shoulder as she leans forward | 0.45 to 1.0 s |
| hmq-A to hmq-B | The near arm snaps straight out and the mic jabs forward (hit 2.05 s) | 1.8 to 2.1 s |
| hmq-B to standing | The arm comes back, the mic goes behind her back, and she straightens up | 3.0 to 3.6 s |

Props: **hmq-prop-qmark** (a big painted red question mark, glossy, a little cracked at the edges, whole, centred), **hmq-prop-flash** (a painted camera flash: a white and pale-yellow starburst with a few flat flare points, whole, centred). The game puts the question mark in front of the monster at 2.05 s (the hit, a punch, No Evasion) and pops the flash over the mic at 2.05 s; both fade by 2.8 s. Skip: the old Battle 2 mic icon `art/props/olivia/mic` is retired (flat low-res icon). Staging: the jab is a quick shoulder-height reach (under 0.4 s), so it only crosses Justin's chest for a moment; the held pose stays close to her body. Not Deedee's Windex Spritz (a spray) or Grace's Glitter-Brush Flick: a microphone shoved forward.

### On-The-Record Quote (otq), Skill 1, 5.0 s

Olivia asks a quick question, then makes air quotes at the monster and points at it; a painted lower-third banner flashes in and a pair of big quotation marks smack it. Line ★ "Quick question." from 0.7 s for 0.8 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| otq-A | Standing, a little forward, head tilted toward the monster | Both hands up at chest height close to her body, first two fingers of each hand crooked in air quotes, palms toward the monster; nothing held | Raised brows, eyes open on the monster, a patient half-smile | Closed |
| otq-Aopen | Same as otq-A | Same | Same | Open, a short question |
| otq-B | Standing, leaning toward the monster | Near arm pointing straight out at shoulder height, first finger extended at the monster; far hand on her hip | Pleased: brows up a little, eyes open on the monster, a small grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to otq-A | Both hands rise to her chest and the fingers crook into air quotes | 0.0 to 0.6 s |
| otq-A to otq-B | The air quotes close (the fingers curl in twice) and the near arm points at the monster (hit 2.4 s) | 1.8 to 2.5 s |
| otq-B to standing | Her arm comes down and hangs at her side | 4.2 to 5.0 s |

Props: **otq-prop-banner** (a painted TV lower-third banner: a wide dark-navy bar with a thin red stripe above it, and the words ON THE RECORD in clean white capital letters, spelled exactly that way; edge to edge on the canvas), **otq-prop-quotes** (a pair of big painted quotation marks, glossy red with a white rim, side by side, whole, centred). The game slides the banner in across the bottom of the screen at 1.5 s, flies the quotation marks from her hands to the monster at 2.4 s (the hit, a punch, Quoted), and slides the banner out by 4.0 s. Skip: nothing exists for this move. The banner is lettered by the generator and spelled exactly as above (Tom's eye E38, E45). Staging: no held prop; her hands stay at chest height close to her body, and the point is a short reach at shoulder height. Not Hot-Mic Question (a prop jab): a gesture and a sign.

### Camera-Crew Spotlight (csl), Skill 2, 5.0 s

Olivia snaps her fingers for her crew and points at the monster; a studio camera rig drops onto the far grass and blasts a blinding beam at it, with a flare that splashes light on every monster. Line (draft): "Cameras on this one." from 0.8 s for 1.0 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| csl-A | Standing, head turned toward the monster, near shoulder lifted | Near hand held up at shoulder height beside her head, thumb and middle finger together in a finger snap; far hand on her hip | Confident and easy: brows up a little, eyes open on the monster, a small grin | Closed |
| csl-Aopen | Same as csl-A | Same | Same | Open |
| csl-B | Standing, leaning a little toward the monster | Near arm pointing straight out at shoulder height, first finger extended; far hand on her hip | Pleased: brows up a little, eyes open on the monster, a bigger grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to csl-A | The near hand rises to her shoulder and snaps (the snap lands at 1.0 s) | 0.0 to 0.6 s |
| csl-A to csl-B | The snapping hand drops and the arm points at the monster (point at 1.6 s) | 1.3 to 1.8 s |
| csl-B to standing | Her arm comes down and hangs at her side | 4.2 to 5.0 s |

Props: **csl-prop-rig** (a painted studio camera rig: a tall tripod with a big round spotlight head and a small shoulder camera beside it, side-on with a slight three-quarter turn, whole, legs on a level line), **csl-prop-beam** (a painted cone of blinding white-gold light, wide at one end, see-through and soft at the edges, whole), **csl-prop-flare** (a painted starburst lens flare, white with pale gold rays, whole, centred). The game drops the rig onto the open grass between the family and the monster from above at 1.4 s, fires the beam at the monster 1.8 s (the hit, Dazzled), pops the flare on it and a small flare on every other monster at 2.0 s (the splash), and lifts the rig away by 4.2 s. Skip: the old code-drawn `art/vfx/spotlight-rig` and `spotlight-beams` are retired. Staging: the rig stands on open grass and comes from above, never through the family; the point is at shoulder height and short. Not Rose's Backup Lamby (a thing sent up to a family member): a set piece that lights the monsters.

### "Is This Real?" Fact-Check (ifc), Skill 3, 7.0 s

Olivia holds up a big magnifying glass, says she is checking, studies the monster, then chops her hand flat across her chest and calls it fake; a painted FAKE stamp slams onto it with a curl of receipts. Lines ★ "Hold still, I'm checking." from 0.8 s for 1.5 s, then "Too many fingers. Fake." from 4.6 s for 1.7 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| ifc-A | Standing, leaning a little toward the monster | Near hand holds a big magnifying glass out in front of her chest (round glass about the size of a dinner plate, brass-coloured rim, short black handle), the glass facing the monster; far hand on her hip | Studying: brows drawn together a little, eyes open on the monster, mouth closed | Closed |
| ifc-Aopen | Same as ifc-A | Same | Same | Open |
| ifc-A2 | Same body as ifc-A | The magnifying glass held a hand's width further out and tilted slightly, as if peering at something small; far hand on her hip | Same | Closed |
| ifc-B | Standing upright, chin lifted | The magnifying glass lowered to her hip in the near hand; far hand chopping flat sideways across her chest at chest height, fingers together, palm down | Firm: brows level, eyes open on the monster, a small flat smile | Closed |
| ifc-Bopen | Same as ifc-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to ifc-A | The magnifying glass comes out from behind her back and rises to her chest as she leans in | 0.0 to 0.6 s |
| ifc-A to ifc-A2 | The glass pushes out a hand's width and tilts (played forward, back, forward: two peers) | 2.3 to 3.9 s |
| ifc-A2 to ifc-B | The glass drops to her hip and the far hand chops across her chest (the chop lands at 4.5 s) | 4.0 to 4.5 s |
| ifc-B to standing | The glass goes behind her back and her arms hang at her sides | 6.2 to 7.0 s |

Props: **ifc-prop-stamp** (a painted rubber-stamp print: the word FAKE in big red capital letters, spelled exactly that way, with a ragged, uneven ink edge inside a rough red rectangle, whole, centred), **ifc-prop-receipts** (a long painted curl of cash-register receipt paper with grey scribbled lines and no readable words, whole), **ifc-prop-glint** (a painted white lens glint: a soft bright disc with four thin points, whole, centred). The game puts the glint over the glass at 2.6 s, slams the FAKE stamp onto the monster's front at 4.7 s (the hit, a punch, with the Exposed or inverted-buff effect) and unrolls the receipts around its feet at 4.8 s; all fade by 6.4 s. Skip: nothing exists for this move. The stamp looks like a real rubber-stamp print (Tom's eye E45). Staging: she holds the glass close to her body at chest height; the chop crosses her own chest, not Justin. Not Teleprompter Speed-Read (a tablet): a magnifier and a stamp.

### Teleprompter Speed-Read (tsr), Skill 4, 7.0 s

Olivia reads a breaking-news bulletin off a tablet at top speed, swaying with each headline, then jabs a finger at the monsters; a painted red ticker sweeps the row and gold chevrons pull her and an ally forward on the turn bar. Line (draft): "Breaking news, breaking news, and some more breaking news!" from 0.8 s for 3.4 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| tsr-A | Standing, head down toward the screen, leaning a little forward | Both hands hold a flat tablet at chest height close to her body, its back toward the viewer; nothing else in her hands | Reading: brows level, eyes open and down on the tablet, a small eager smile | Closed |
| tsr-Aopen | Same as tsr-A | Same | Same | Open, mid-word |
| tsr-A2 | Same body, swayed forward at the waist | The tablet pushed a hand's width further out, still at chest height | Same | Closed |
| tsr-B | Standing upright, chin lifted | Tablet tucked under her far arm against her ribs; near arm pointing at the monsters at shoulder height, first finger extended | Pleased: brows up a little, eyes open on the monster, a small grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to tsr-A | The tablet comes out from behind her back into both hands at her chest | 0.0 to 0.6 s |
| tsr-A to tsr-A2 | She sways forward at the waist and the tablet pushes out (played forward and back: four sways, one per headline) | 3.3 to 4.7 s |
| tsr-A2 to tsr-B | The tablet goes under her arm and the near arm points at the monsters (point at 5.0 s) | 4.7 to 5.2 s |
| tsr-B to standing | The tablet goes behind her back and her arms hang at her sides | 6.2 to 7.0 s |

Props: **tsr-prop-ticker** (a painted red-and-white news ticker bar: a long red bar with a white strip and scrolling grey dashes in place of words (no readable lettering), edge to edge on the canvas), **tsr-prop-chevrons** (a stream of painted gold chevron arrows pointing left, see-through, overlapping like a speed trail, whole). The game sweeps the ticker across the monster row from the right at 4.8 to 5.6 s (the hit, a sweep, Slow), and streams the chevrons in a high arc above everyone's heads to the chosen ally 5.0 to 6.0 s with a gold glow on her and the ally. Skip: nothing exists for this move. Staging: the tablet stays at chest height close to her body (nothing at her mouth); the ally trail is an arc above heads; this is not Grace's Five-Six-Seven-Eight (a dance cue): reading, not dancing.

### LivNews Breaking Exclusive (lbx), Capstone, 10.0 s after the 1.5 s banner

The battle dims and a news studio fills the screen. Olivia goes live with a mic, sweeps her arm over the monsters, a BREAKING banner slams in and a chopper searchbeam rakes the field; she finishes with a proud pose. Lines ★ "LivNews, we're live." from 0.8 s for 1.5 s, then "Chat, look at this thing." from 4.6 s for 1.7 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| lbx-A | Standing, chin lifted, facing the monsters | Near hand holds a news microphone at chest height close to her body (black grip, silver mesh head, a small blank red cube flag); far hand on her hip | Bright and ready: brows up, eyes open, a big warm grin | Closed |
| lbx-Aopen | Same as lbx-A | Same | Same | Open |
| lbx-B | Standing, leaning a little toward the monsters, chest out | Mic in the near hand held out at shoulder height toward the monsters; far arm swept out sideways at shoulder height, palm up, presenting them | Delighted: brows up, eyes wide open on the monsters, a big grin | Closed |
| lbx-Bopen | Same as lbx-B | Same | Same | Open |
| lbx-C | Standing tall, shoulders back, chin up | Mic lowered to her waist in the near hand; far hand on her hip | Proud: brows level and raised a little, eyes open, a closed-lip broad smile | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to lbx-A | The mic comes out from behind her back to her chest | 0.0 to 0.6 s |
| lbx-A to lbx-B | The mic arm rises to shoulder height and the far arm sweeps out sideways, presenting the monsters | 2.4 to 3.6 s |
| lbx-B to lbx-C | Both arms come down: the mic to her waist, the far hand to her hip (played slowly) | 6.6 to 8.0 s |
| lbx-C to standing | The mic goes behind her back and her arms hang at her sides | 9.0 to 10.0 s |

Props: **lbx-prop-studio** (a painted dark news-studio backdrop: deep blue and charcoal with a bank of blank grey screens and soft light pools, no words or logos, filling the whole canvas edge to edge), **lbx-prop-banner** (a painted red breaking-news banner: a wide red bar with a white stripe and the word BREAKING in big white capital letters, spelled exactly that way; edge to edge on the canvas), **lbx-prop-chopper** (a painted news helicopter, side-on with a slight three-quarter turn, white with a red stripe and no lettering, whole), **lbx-prop-searchbeam** (a painted white-gold searchlight cone, wide at one end, see-through and soft at the edges, whole). After the 1.5 s banner the game dims the battle and fades the studio backdrop in at 0.2 s, slams the BREAKING banner in at 3.6 s, flies the chopper across the top of the screen from the right at 4.2 s with the searchbeam raking every monster 4.4 to 7.4 s (the hit on all foes, a blast, Resistances stepped down), and fades everything out by 9.4 s with the party back on screen. Skip: the old code-drawn `art/vfx/news-chopper` and the `setpiece_michael_sprint_and_chopper` code are retired by this move. Staging: a full-screen experience (Tom's eye E25): the dim, the backdrop and the music are the game's; she stays at her spot; the chopper flies across the top and never crosses the family; the arm sweep is at shoulder height and brief. Not Michael, Grab the Kids (a cameo run): a studio takeover.

## Working Mom

Olivia the mom: a baby wipe, a phone, a diaper bag, a juice box; Lachlan and Michael only as game-drawn cameos. Food only here. Six moves, 21 keyframes, 14 prop pictures.

### Baby-Wipe Swipe (bws), Basic, 4.0 s

Olivia pulls a cold baby wipe out and swats it at a sticky monster with one hand (she runs in for a foe); the same swipe cleans a hurt ally from her spot, with a painted shimmer. Line (draft): "Hold still, you're sticky." from 1.0 s for 1.2 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| bws-A | Standing, a little forward, wrist cocked back | Near hand holds a single white baby wipe by one corner at hip-to-chest height, the wipe hanging damp and flat; far hand on her hip | Patient: brows level, eyes open on the monster, a small tight smile | Closed |
| bws-Aopen | Same as bws-A | Same | Same | Open |
| bws-B | Follow-through of a sideways swat, leaning forward | Near arm swept forward at chest height, the wipe still held by its corner and trailing flat; far hand on her hip | Pleased: brows up a little, eyes open on the monster, a small grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game, a foe version only) | Her run video carries her to a foe and home; an ally version plays at her spot | 0.0 to 0.45 s, and 3.62 to 4.0 s |
| standing to bws-A | The wipe comes out from behind her back in her near hand as she leans forward | 0.45 to 1.0 s |
| bws-A to bws-B | The wrist snaps and the arm swats forward across her body (hit 2.3 s) | 2.1 to 2.4 s |
| bws-B to standing | The wipe goes behind her back and her arm hangs at her side | 3.0 to 3.6 s |

Props: **bws-prop-splat** (a painted cold-water splat: a pale blue burst with glossy droplets, whole, centred), **bws-prop-sparkle** (a painted shimmer of small white and pale-gold sparkles in a soft cloud, see-through, whole, centred). On a foe the game puts the splat in front of the monster at 2.3 s (the hit, Drenched). On an ally the shimmer drifts over the chosen family member 2.3 to 3.2 s with their heal glow. The ally version needs no run. Skip: the old `art/props/olivia/baby_wipe` icon is retired. Staging: the swat is at chest height and close to her body; for an ally the swat is aimed at the air in front of her and the shimmer is game-drawn on them; nobody is touched. Not Deedee's Alcohol-Swab Wipe (a nurse's swab): a mom's wipe.

### Color-Coded Calendar Block (cbl), Skill 1, 5.0 s

Olivia taps her phone, says the ally is booked, and holds up a flat stop palm; a painted calendar invite flies over to the chosen family member and a see-through grid of colored squares closes around them as a shield. Line (draft): "Sorry, you're booked." from 0.8 s for 1.2 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| cbl-A | Standing, head down a little toward the phone | Near hand holds a smartphone at chest height close to her body, screen toward the viewer, thumb on the screen; far hand loose at her side | Efficient: brows level, eyes open and down on the phone, a small smile | Closed |
| cbl-Aopen | Same as cbl-A | Same | Same | Open |
| cbl-B | Standing upright, chin lifted | Phone lowered to her waist in the near hand; far hand held out at shoulder height, palm forward and flat like a stop sign | Firm and warm: brows level, eyes open on the monster side, a small smile | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to cbl-A | The phone comes out from behind her back to her chest and her thumb taps it | 0.0 to 0.6 s |
| cbl-A to cbl-B | The phone lowers and the far hand comes up flat at shoulder height (block lands at 2.3 s) | 1.8 to 2.4 s |
| cbl-B to standing | The phone goes behind her back and her arms hang at her sides | 4.2 to 5.0 s |

Props: **cbl-prop-invite** (a painted calendar invite card: a small white card with a row of colored bars (red, blue, green, yellow) and a grid of small squares, no readable words, whole, centred), **cbl-prop-shield** (a painted see-through shield made of a grid of rounded colored squares in red, blue, green and yellow, tall and rounded at the top, drawn a little see-through so the person behind stays visible). The game flies the invite in a high arc above everyone's heads to the chosen ally 1.6 to 2.2 s, forms the shield around them 2.3 s with a soft chime flash, and fades it by 4.2 s; it shows again when the shield soaks a hit (Tom's eye E40). Skip: nothing exists for this move. Staging: the invite goes in an arc above heads; her stop palm is at shoulder height and brief; the phone stays at chest height; it is not Tom's Suite Door Slide (a door that shuts): a shield of colored squares.

### Diaper-Bag Snack Drop (dbd), Skill 2, 5.0 s

Olivia digs through a big diaper bag, finds snacks, and hands them out one each: small painted snack pouches and sippy cups arc over to every family member. Lines ★ "Hang on, I've got snacks." from 0.7 s for 1.3 s, then "Everybody gets one. ONE." from 2.8 s for 1.5 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| dbd-A | Standing, leaning forward, head down toward the bag | Near hand holds a big quilted diaper bag open at hip height (soft tote, a bottle pocket on the side, shoulder straps hanging); far hand reaches into it up to the wrist | Hunting: brows drawn together a little, eyes open and down on the bag, a hopeful half-smile | Closed |
| dbd-Aopen | Same as dbd-A | Same | Same | Open |
| dbd-B | Standing upright, chin lifted, leaning a little toward the family side | Bag held out low at her hip in the near hand, its mouth open and empty; far hand held up at shoulder height with the first finger raised (one) | Playfully firm: brows up a little, eyes open, a small grin | Closed |
| dbd-Bopen | Same as dbd-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to dbd-A | The bag swings out from behind her back to her hip and her far hand dips into it | 0.0 to 0.6 s |
| dbd-A to dbd-B | She straightens, lifts out her hand and raises one finger (the handout begins at 3.2 s) | 2.0 to 2.7 s |
| dbd-B to standing | The bag goes behind her back and her arms hang at her sides | 4.3 to 5.0 s |

Props: **dbd-prop-pouch** (a small painted toddler snack pouch: a soft pastel pouch with a spout and a cartoon fruit picture, no real brand or words, whole), **dbd-prop-cup** (a painted toddler sippy cup with two handles and a soft spout lid, pastel blue and white, whole). The game lifts one pouch or cup out of the bag at 3.0 s for each family member and flies each in a small high arc above heads to its person, one after the other 3.2 to 4.0 s, with each one's heal glow as it lands (12% HP, plus Mom Prep bonus). Skip: the old icons `art/props/olivia/diaper_bag` and `snack_pouch` are retired. Staging: the bag stays at her hip, the pointing finger at shoulder height; the snacks arc above heads and are tiny single-serve kids' snacks (a pouch, a cup) with no cooked food, so this stays apart from Deedee's Home Cook; food is allowed only in her Working Mom Vibe.

### "Lachlan, NO!" Tackle (lnt), Skill 3, 7.0 s

A small cameo of four-year-old Lachlan toddles toward the monsters; Olivia gasps, scoops him onto her hip in one mom-reflex sweep, then runs in shoulder first through the whole monster row with him on her hip, trading its front and back. Lines ★ "LACHLAN, NO!" from 0.9 s for 1.0 s, then "Got him. Got him. We're fine." from 2.8 s for 2.2 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| lnt-A | Standing, leaning forward, off-balance as if about to lunge | Both hands out low in front of her at waist height, fingers spread, as if about to grab something small just ahead of her; nothing held | Alarmed but warm: brows up and drawn together, eyes wide open, mouth open | Open (this is the shout) |
| lnt-B | Standing, one hip pushed out to the near side, upright | Near arm curved at hip height as if holding a toddler seated on her hip, hand flat against that side; far arm curved around in front of it as if steadying him; nothing in the arms | Relieved and firm: brows level, eyes open on the monster, a small smile | Closed |
| lnt-Bopen | Same as lnt-B | Same | Same | Open |
| lnt-C | Leaning hard toward the monsters, far shoulder leading, knees bent | Near arm still curved at her hip as if holding a toddler; far arm bent with the elbow forward at chest height for the shoulder-first barrel | Determined: brows drawn together, eyes open on the monsters, a fierce set grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game) | Her run video carries her to the front of the row and, at the end, home | 2.9 to 3.35 s, and 6.62 to 7.0 s |
| standing to lnt-A | She lunges: both hands snap out low in front of her and she leans in | 0.0 to 0.6 s |
| lnt-A to lnt-B | She straightens in one sweeping scoop, the near arm curving at her hip | 0.7 to 1.6 s |
| lnt-B to lnt-C | She turns and drops her far shoulder forward, ready to barrel (the barrel hit lands at 4.0 s) | 3.35 to 3.9 s |
| lnt-C to standing | She straightens up and her arms hang at her sides | 6.0 to 6.62 s |

Props: **lnt-prop-toddling** (a painted four-year-old boy, Lachlan, toddling side-on facing left, mid-step, short blond hair, a plain green t-shirt and little shorts, whole, with the face and look of `art/raw/characters/lachlan-ref-v1.png` but no copyrighted shirt art), **lnt-prop-hip** (the same boy seated sideways as if held on a hip, legs dangling, one arm out as if around someone's neck, facing left, whole, smaller scale, the same clothes). The game draws the toddling cameo walking in from her near side 0.2 to 0.8 s, puts the hip cameo on her hip at 1.6 s (it rides with her through the run and the barrel), and drops it away at 6.4 s as she runs home. The barrel hits the row 4.0 s (a clobber hit, row push). Skip: the old `art/raw/characters/olivia-ab-lachlan-no-v2.png` is a Battle 2 sheet and is retired; it is used only as a likeness reference. Staging: no other person is ever in a keyframe: Lachlan is a game-drawn cameo layer and she only mimes holding him; the near arm is close to her body (only about 25 to 30 px of screen lie beyond her near side); the barrel is carried by her run video.

### Organic Juice-Box Bomb (jbb), Skill 4, 7.0 s

Olivia shakes a 100% organic berry-apple juice box with a tiny straw, winds up, and hurls it; it erupts in a sticky juice geyser over the monsters while a cool pink shimmer settles over the family. Line (draft): "Juice box! Everybody duck!" from 0.8 s for 1.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| jbb-A | Standing, leaning a little forward, elbows in | Both hands hold a juice box at chest height close to her body (a pastel box with a berry and apple picture, a bendy straw stuck in the top), shaking it | Mischievous but warm: brows up, eyes wide open on the box, a big grin | Closed |
| jbb-Aopen | Same as jbb-A | Same | Same | Open |
| jbb-B | Follow-through of a hurl, leaning toward the monsters | Near arm thrown out forward at shoulder height, hand open and empty; far arm back for balance at hip height | Pleased: brows up, eyes open on the monsters, a big grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to jbb-A | The juice box comes out from behind her back into both hands and shakes at her chest | 0.0 to 0.6 s |
| jbb-A to jbb-B | She winds up and hurls the box (release 2.9 s; erased from the clip there) | 2.5 to 3.0 s |
| jbb-B to standing | Her arms come down and hang at her sides | 6.2 to 7.0 s |

Props: **jbb-prop-box** (the same pastel juice box with the bendy straw, in flight, whole), **jbb-prop-geyser** (a tall painted geyser of sticky pink-purple berry juice with foamy bubbles, side-on, whole, a wide base and a spreading top), **jbb-prop-shimmer** (a painted cool pink-and-white shimmer of tiny droplets, see-through, whole, wide). The game flies the box from her hand in an arc to the middle of the monster row 2.9 to 3.4 s, erupts the geyser on the grass among them at 3.4 s (the hit on all foes, Drenched), drops the juice as a splash over each monster's feet 3.6 s, and settles the shimmer over the whole family 4.0 to 5.5 s (the damage reduction). Skip: the old Battle 2 humidifier art and `drench-splash` are retired; the spoken `marine_layer` ("It's sixty-two degrees.") is the humidifier's line and is not used here. Staging: the hurl is a short reach at shoulder height; the geyser stands on the open grass among the monsters, never through the family; the shimmer is see-through; food only here in Working Mom (a juice box is a drink for kids).

### "Michael, Grab the Kids!" (mgk), Capstone, 10.0 s after the 1.5 s banner

Olivia shouts for her husband; a cameo of 6'4" Michael sprints across the field with a kid on each arm and startles every monster back, while a warm glow heals the party; she thanks him. Lines ★ "MICHAEL!" from 0.7 s for 0.7 s, then "MICHAEL, HANDLE THIS!" from 2.0 s for 1.6 s, then "Thank you, honey." from 7.0 s for 1.4 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| mgk-A | Standing, leaning toward the near side, alarmed | Both arms out sideways at shoulder height, hands open, as if calling to someone behind her; nothing held | Alarmed but warm: brows up and drawn together, eyes wide open, mouth wide open in a shout | Open (this is the shout) |
| mgk-B | Standing, turning a little toward the near side | Near arm pointing back toward the near side of the screen at shoulder height, first finger extended; far hand on her hip | Pleading: brows drawn up in the middle, eyes open, mouth open | Open (a second shout) |
| mgk-C | Standing upright, relieved, shoulders dropped | Both hands clasped together at her chest, near hand over far hand | Relieved: brows soft and raised a little, eyes open and warm, a gentle smile | Closed |
| mgk-Copen | Same as mgk-C | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to mgk-A | She flings both arms out sideways and calls over her shoulder | 0.0 to 0.6 s |
| mgk-A to mgk-B | She turns and the near arm points back (played slowly) | 1.2 to 2.0 s |
| mgk-B to mgk-C | Both arms come in and her hands clasp at her chest as she relaxes | 4.0 to 5.0 s |
| mgk-C to standing | Her hands unclasp and her arms hang at her sides | 8.8 to 10.0 s |

Props: **mgk-prop-michael-a** (a painted six-foot-four man, Michael, sprinting side-on facing left, one foot forward, a small kid tucked on each arm (a blond boy in a green t-shirt and a toddler girl in an orange dress with a bow), baseball cap, t-shirt and jeans, whole, with the look of `art/raw/characters/michael-hero-ref-v1.png`), **mgk-prop-michael-b** (the same figure in the other half of the stride, the other foot forward, whole), **mgk-prop-glow** (a painted soft green-and-gold healing glow, a wide see-through oval of light with a few small white motes, whole). After the 1.5 s banner the game dims the battle, slides Michael across the field from her near side 2.4 to 5.2 s alternating the two stride pictures (he runs past in front of the monsters, in front of the family's feet, never through anyone), startles every monster back 25 ticks at 4.0 s, washes the party in the glow 5.2 to 7.0 s (heal 20% HP, cleanse), and lets him run off at 6.0 s. Skip: the old `art/raw/characters/michael-hero-ref-v1.png` and the code `setpiece_michael_sprint_and_chopper` are retired; the first is a likeness reference only. Staging: no other person is in a keyframe; Michael and the kids are a game-drawn cameo layer with their real heights; her arms are out at shoulder height, never overhead; her lines never say Michael is always holding the kids.

## Rope Champ

Olivia the former jump-rope champion: one speed rope with two grips is her only prop. Bleachers and pyro are the game's. Six moves, 22 keyframes, 9 prop pictures.

### Rusty Speed-Rope Snap (rsr), Basic, 4.0 s

Olivia runs in and cracks a speed rope like a whip at the monster; a painted crack flash goes off at the hit. Line ★ "I was a champion, you know." from 1.0 s for 1.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| rsr-A | Standing, weight on her back foot, ready | Both hands hold the handles of a thin black-and-red speed rope with wooden grips, the rope hanging in a loose U down toward the ground in front of her feet; hands at hip height close to her body | Proud and a little rusty: brows up, eyes open on the monster, a half-grin | Closed |
| rsr-Aopen | Same as rsr-A | Same | Same | Open |
| rsr-B | Follow-through of a whip crack, leaning forward | Near arm thrown straight out toward the monster at shoulder height holding one grip, the rope snapped out almost straight toward the monster; far hand holds the other grip at her hip | Pleased: brows up, eyes open on the monster, a big grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game) | Her run video carries her to the monster and home | 0.0 to 0.45 s, and 3.62 to 4.0 s |
| standing to rsr-A | The rope and grips come out from behind her back into both hands at her hips | 0.45 to 1.0 s |
| rsr-A to rsr-B | The near arm whips out and the rope snaps straight (the crack lands at 2.9 s) | 2.7 to 3.0 s |
| rsr-B to standing | The rope goes behind her back and her arms hang at her sides | 3.1 to 3.6 s |

Props: **rsr-prop-crack** (a painted whip-crack flash: a sharp white-and-pale-yellow starburst with a few short flat spikes, whole, centred). The game pops the crack flash at the tip of the rope at 2.9 s (the hit, a punch) and puts a small Cadence pip on her; the flash fades by 3.4 s. Skip: the old `art/props/olivia/du_whip` icon is retired. Staging: the snap is a short shoulder-height reach; the rope is one held prop (a rope and its two grips are one thing), always with a grip in each hand while it is out; this is not Hot-Mic Question: a whip crack with a rope.

### "Better Than Bobby!" Hype (btb), Skill 1, 5.0 s

Olivia counts off the things she beats her brother Bobby at, one finger at a time, then plants her fists on her hips; a warm gold glow settles on her. Lines ★ "Jump rope. Grades. Parallel parking." from 0.7 s for 2.2 s, "Cooking. Mario Kart." from 2.9 s for 1.3 s, then "Sorry, Bobby." from 4.2 s for 0.7 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| btb-A | Standing, chin up, a little forward | Near hand held up at chest height close to her body, counting on its fingers (three fingers up); far hand on her hip; nothing held | Pleased with herself: brows up, eyes open, a big grin | Closed |
| btb-Aopen | Same as btb-A | Same | Same | Open |
| btb-A2 | Same body | Near hand at chest height with two fingers up as if counting two more; far hand on her hip | Same | Closed |
| btb-A2open | Same as btb-A2 | Same | Same | Open |
| btb-B | Standing tall, chest out, chin up | Both fists planted on her hips, elbows out | Proud: brows level and raised a little, eyes open, a closed-lip broad smile | Closed |
| btb-Bopen | Same as btb-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to btb-A | The near hand rises to her chest and counts three fingers | 0.0 to 0.6 s |
| btb-A to btb-A2 | The fingers change as she counts two more | 2.2 to 3.0 s |
| btb-A2 to btb-B | Both fists come down onto her hips | 3.3 to 3.9 s |
| btb-B to standing | Her fists open and her arms hang at her sides | 4.4 to 5.0 s |

Props: **btb-prop-glow** (a painted warm gold glow: a tall soft see-through oval of golden light with a few small bright motes, whole, centred; cdu uses it too). The game warms the gold glow around her at 4.1 s (Crit Rate up) and ticks up a Cadence pip with the glow, and her next turn slides forward on the bar; the glow fades by 5.0 s. Skip: nothing exists for this move. No Bobby cameo: only her lines. Staging: her counting hand stays at chest height close to her body (nothing at her mouth); nobody else is drawn; no arms overhead.

### Criss-Cross Double-Under (cdu), Skill 2, 5.0 s

Olivia runs in and whirls her speed rope in a criss-cross flurry that slashes the monster over and over; a rhythm glow settles on her. Line ★ "There it is!" from 1.0 s for 0.9 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| cdu-A | Standing, ready, knees a little bent | Both hands hold the grips of the speed rope at her hips, the rope hanging in a loose U behind her heels, arms apart | Focused and happy: brows level, eyes open on the monster, a big grin | Closed |
| cdu-Aopen | Same as cdu-A | Same | Same | Open |
| cdu-B | Standing, knees bent, a little forward | Both arms crossed in front of her at waist height with a grip in each hand, the rope swung round her at head height behind her, both feet on the ground | Intent: brows drawn together a little, eyes open on the monster, a fierce grin | Closed |
| cdu-C | Standing tall, arms thrown wide | Both arms out sideways at hip height with a grip in each hand, the rope hanging in a loose U in front of her feet | Triumphant: brows up, eyes open, a big open grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game) | Her run video carries her to the monster and home | 0.0 to 0.45 s, and 4.62 to 5.0 s |
| standing to cdu-A | The rope and grips come out from behind her back into both hands at her hips | 0.45 to 1.0 s |
| cdu-A to cdu-B | The arms cross and the rope swings round (played forward, back, forward, back, forward: the flurry, one cross per hit) | 2.0 to 3.8 s |
| cdu-B to cdu-C | The arms fly wide to her sides | 3.8 to 4.2 s |
| cdu-C to standing | The rope goes behind her back and her arms hang at her sides | 4.3 to 4.62 s |

Props: **cdu-prop-slash** (a painted set of three pale-gold diagonal slash marks with white cores, whole, centred). The game lands a slash on the monster at each crossing (2.4, 2.8, 3.2, 3.6 s; more with Cadence), builds the glow (btb-prop-glow, evasion and attack up) around her at 4.0 s, and adds Cadence pips; the splash version spreads slashes across the row. Skip: the old `art/props/olivia/du_whip` is retired. Staging: her arms cross at waist height close to her body; the rope loop passes at head height behind her but her arms never go overhead; her feet stay on the ground (a hop is a game squash, not a keyframe).

### Jump-Rope Tripwire Sweep (jts), Skill 3, 7.0 s

Olivia crouches and flicks her speed rope low along the grass; a long painted rope sweeps through the monster row and trips it, while dust rolls off the ground. Line (draft): "Oops. Watch the rope." from 3.0 s for 1.3 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| jts-A | Crouching low, knees bent, leaning toward the monsters | Both hands hold the grips of the speed rope low at knee height close to her body, the rope pulled taut along the ground toward the monsters | Focused: brows level, eyes open on the monsters, a small sly grin | Closed |
| jts-Aopen | Same as jts-A | Same | Same | Open |
| jts-B | Crouched low, body turned, sweeping | Near arm swept low across the front of her body at knee height with the grip, the rope whipped out low along the ground; far hand on her knee | Pleased: brows up a little, eyes open on the monsters, a small grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to jts-A | She drops into a low crouch and the rope comes out from behind her back along the ground | 0.0 to 0.7 s |
| jts-A to jts-B | The near arm sweeps low across and the rope whips out along the grass (sweep at 2.2 s) | 1.9 to 2.4 s |
| jts-B to standing | She straightens up and the rope goes behind her back | 5.8 to 7.0 s |

Props: **jts-prop-wave** (a long painted speed rope lying in a rippling S curve along the ground, seen from a low three-quarter angle in the floor's perspective, black and red with a few wood grips, whole), **jts-prop-dust** (a low painted rolling cloud of dust along the ground, tan and soft, side-on, whole). The game rolls the long rope in a low wave along the grass through the whole monster row 2.2 to 3.2 s (the hit on the row, Slow, trips them) and rolls the dust along it; both fade by 4.5 s. Skip: nothing exists for this move. Staging: the rope runs low along the ground, under everyone's feet, and never reaches the family (it runs toward the monsters only); this is not Grace's Open-String Violin Screech (a sound blast): a low rope sweep.

### Dutch-Rope Relay Pass (drp), Skill 4, 7.0 s

Olivia turns the rope in big loops at her side, calls out the turn-in cue, then runs in and slams it down on the monster; a painted gold relay trail arcs over to a chosen ally and speeds them up. Line (draft): "Jump in, I've got the turn." from 1.0 s for 1.5 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| drp-A | Standing, one foot back, a little forward | Near hand holds a grip out to her side at hip height, the rope swung in a wide open loop at her near side, far hand at her hip holding the other grip | Encouraging: brows up, eyes open on the monster, a warm grin | Closed |
| drp-Aopen | Same as drp-A | Same | Same | Open |
| drp-A2 | Same body | Both arms out wide at hip height in a big sweep, the rope loop swung out wider on both sides | Same | Closed |
| drp-B | Leaning forward onto her front foot, knees bent | Both hands together low in front of her at waist height with both grips, the rope slammed straight down and forward toward the monster | Fierce: brows drawn together, eyes open on the monster, teeth shown in a hard grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game) | Her run video carries her to the monster and home | 3.0 to 3.45 s, and 6.62 to 7.0 s |
| standing to drp-A | The rope and grips come out from behind her back and she starts the loop at her side | 0.0 to 0.7 s |
| drp-A to drp-A2 | Her arms sweep wide as the loop swings out (played forward, back, forward: two turns) | 2.6 to 3.0 s |
| drp-A2 to drp-B | Both hands come together low and she slams the rope forward and down (hit 4.2 s) | 3.45 to 4.3 s |
| drp-B to standing | The rope goes behind her back and she straightens up | 6.2 to 6.62 s |

Props: **drp-prop-baton** (a painted twist of glowing gold rope-light, a short rope curve with a bright core and trailing motes, whole, centred), **drp-prop-slam** (a painted ground-slam burst: a flat splash of dust and white shock lines from a rope hit, whole, centred). The game lands the slam burst on the monster at 4.2 s (the hit, a heavy clobber), then flies the gold baton in a high arc above everyone's heads from her to the chosen ally 4.4 to 5.4 s, with the speed glow on the ally at 5.4 s and on her turn bar slot. Skip: nothing exists for this move. Staging: the second rope player of a double-Dutch is never drawn; the passing baton arcs above heads; the loop is at hip height with arms wide but never overhead; she runs to the monster for the slam.

### Regional Championship Freestyle (rcf), Capstone, 10.0 s after the 1.5 s banner

The battle dims and gym bleachers rise behind the monsters as pyro fountains flare. Olivia runs in and tears through a championship freestyle: criss-cross flurries, a knee-lift trick and a finishing slam. Line (draft): "Judges, take notes." from 0.9 s for 1.2 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| rcf-C | Standing, one knee lifted high in front of her, balanced on the other foot | Both hands hold the grips at hip height out to her sides, the rope swung in a loose loop around her | Showing off: brows up, eyes open on the monster, a big grin | Closed |
| rcf-D | Leaning forward onto her front foot, knees bent, after a slam | Both hands together low in front of her at waist height with both grips, the rope slapped straight down and forward | Fierce and triumphant: brows drawn together a little, eyes open on the monster, a hard grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game) | Her run video carries her to the monster and home | 1.5 to 1.95 s, and 9.62 to 10.0 s |
| standing to cdu-A (reused from cdu, played at 1.95 s) | The rope comes out from behind her back; `cdu-A` and `cdu-Aopen` are the pictures, no new ones | 1.95 to 2.5 s |
| cdu-A to cdu-B (reused from cdu) | The criss-cross flurry, played forward and back for four crossings | 2.5 to 5.2 s |
| cdu-B to rcf-C | She lifts one knee and swings the rope around her in a showy loop | 5.2 to 6.4 s |
| rcf-C to rcf-D | She plants her foot and slams the rope down in front of her (final hit 8.4 s) | 7.6 to 8.5 s |
| rcf-D to standing | The rope goes behind her back and she straightens up | 8.8 to 9.62 s |

Props: **rcf-prop-bleachers** (painted gym bleachers: a wide side-on wooden bank of seats with a crowd of dark soft silhouettes in warm gym light, no words, lying along the far horizon, whole, edge to edge on the canvas), **rcf-prop-pyro** (a painted pair of tall pyro fountains: two columns of white-gold sparks with orange cores shooting upward, standing side by side, whole). After the 1.5 s banner the game dims the battle and raises the bleachers behind the monsters from 0.1 s (they stay low, along the far edge), fires the pyro at 0.8 s, lands the slashes with cdu's `cdu-prop-slash` at each crossing 3.2 to 5.2 s, lands the knee-lift flourish at 6.4 s, the final slam burst with `drp-prop-slam` at 8.4 s (a clobber with a Composure break), and fades everything out by 9.4 s. Skip: the old code-drawn `art/vfx/gym-bleachers`, `gym-pyro` and `jumbotron` and the `setpiece_gym_bleachers_and_ruckus_crest` code are retired by this move; the three cdu pictures (`cdu-A`, `cdu-Aopen`, `cdu-B`) and their bridges are reused. Staging: a full-screen experience (Tom's eye E25): the dim, the bleachers and the music are the game's; the bleachers sit at the far side behind the monsters and never come through the family; the knee lift keeps both hands at hip height, never overhead.

## Olivia's new lines

| Move | Line | Start, length | Source |
| --- | --- | --- | --- |
| Hot-Mic Question | "SOURCE?" | 1.0 s, 0.6 s | ★ Olivia's own line (`basic` in data/lines.js) |
| On-The-Record Quote | "Quick question." | 0.7 s, 0.8 s | ★ Olivia's own line (`fact_check_open`) |
| Camera-Crew Spotlight | "Cameras on this one." | 0.8 s, 1.0 s | Draft |
| "Is This Real?" Fact-Check | "Hold still, I'm checking." then "Too many fingers. Fake." | 0.8 s, 1.5 s; 4.6 s, 1.7 s | ★ Olivia's own lines (`is_this_real_hold`, `is_this_real`) |
| Teleprompter Speed-Read | "Breaking news, breaking news, and some more breaking news!" | 0.8 s, 3.4 s | Draft |
| LivNews Breaking Exclusive | "LivNews, we're live." then "Chat, look at this thing." | 0.8 s, 1.5 s; 4.6 s, 1.7 s | ★ Olivia's own lines (`livnews_live`, `livnews_live_chat`) |
| Baby-Wipe Swipe | "Hold still, you're sticky." | 1.0 s, 1.2 s | Draft |
| Color-Coded Calendar Block | "Sorry, you're booked." | 0.8 s, 1.2 s | Draft |
| Diaper-Bag Snack Drop | "Hang on, I've got snacks." then "Everybody gets one. ONE." | 0.7 s, 1.3 s; 2.8 s, 1.5 s | ★ Olivia's own lines (`snack_bag_dig`, `snack_bag`) |
| "Lachlan, NO!" Tackle | "LACHLAN, NO!" then "Got him. Got him. We're fine." | 0.9 s, 1.0 s; 2.8 s, 2.2 s | ★ Olivia's own lines (`lachlan_no`, `lachlan_no_got`) |
| Organic Juice-Box Bomb | "Juice box! Everybody duck!" | 0.8 s, 1.6 s | Draft (the old `marine_layer` line is the humidifier's and is not used) |
| "Michael, Grab the Kids!" | "MICHAEL!" then "MICHAEL, HANDLE THIS!" then "Thank you, honey." | 0.7 s, 0.7 s; 2.0 s, 1.6 s; 7.0 s, 1.4 s | ★ Olivia's own lines (`michael_1`, `michael`, `michael_thanks`) |
| Rusty Speed-Rope Snap | "I was a champion, you know." | 1.0 s, 1.6 s | ★ Olivia's own line (`double_under_ready`) |
| "Better Than Bobby!" Hype | "Jump rope. Grades. Parallel parking." then "Cooking. Mario Kart." then "Sorry, Bobby." | 0.7 s, 2.2 s; 2.9 s, 1.3 s; 4.2 s, 0.7 s | ★ Olivia's own lines (`better_than_bobby_a`, `_b`, `better_than_bobby`) |
| Criss-Cross Double-Under | "There it is!" | 1.0 s, 0.9 s | ★ Olivia's own line (`double_under`) |
| Jump-Rope Tripwire Sweep | "Oops. Watch the rope." | 3.0 s, 1.3 s | Draft |
| Dutch-Rope Relay Pass | "Jump in, I've got the turn." | 1.0 s, 1.5 s | Draft |
| Regional Championship Freestyle | "Judges, take notes." | 0.9 s, 1.2 s | Draft |

A draft line goes into the game only after Tom approves it, wired to its move in the same change (no unused voice). The ★ lines are already in the game word for word; their lengths above are estimates until the take is measured. Olivia's other canon lines (`double_under_trip`, the old `story_time` lines, `inverted_pyramid`, `hurt`, `low`, `ko`, `win`) belong to retired moves or her standard moments and are not used here.

## After delivery

Once a move's zip is in the chat, Claude takes the move the rest of the way (the Delivery steps above). Tom's next look is the raw bridges of that move, then the Vibe's reel in the game.
