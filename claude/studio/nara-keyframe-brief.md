# Nara keyframe brief

Dec 10, 2026 · for Tom Rivituso · repo copy: `claude/studio/nara-keyframe-brief.md`

## First: what Tom has to decide or do

**Nara has no battle idle video and no run video, so no Nara move can play yet.** Every move starts and ends on her standing idle and travels with her run, so those two come first: one idle (a breath in and out) and one run (a bound), each made as one paid bridge from the anchor. Tom's first job is to make the three pictures for them in Gemini (`nid-B`, `nrn-A`, `nrn-B`, listed in the section 'First: her idle and run' below), send them as a zip with the words **Keyframes for nid and nrn attached**, and OK the two bridges when Claude quotes them (about $0.40 with the cut-outs). Only after that does the first move (Startled Water-Bowl Flip, `wbf`) make sense.

Decisions already made by Claude (one line each, change any of them for free before pictures are made):

- Her anchor is **764 px tall**, like Olivia's and Rose's. All anchors are 752 to 776 px whatever the person's real height (Rose is 40 in and is 764). The game sets her real size on screen from `data/heights.json` (42 in, 0.59 of Tom), so the anchor's pixel size does not encode her height.
- Her **near-side marker** is the brass buckle of her brown leather collar on the side nearest the viewer. She wears no tag, bandana or coat mark. The brief says 'buckle-side' and 'near', never left or right.
- **No Vibe outfits.** She wears only her collar in every Vibe: a dog has no costume, so every move starts and ends on the one anchor.
- Her **run is a bound** (a gather-and-stretch gallop), never upright and never a walk cycle. One bridge forward, the same bridge backward for free.
- **Props she carries** are picked up from beside her far side and carried in her teeth; the first bridge shows the head dipping behind her body and coming back with it. Food shows only in her Picky Princess Vibe (a water bowl is a drink, not food).
- **No mouth pictures** except where a bark or a howl needs a wide-open mouth; she has no spoken line, so every line below is a game sound, not a word.

## What this brief is for

This brief lists every keyframe and prop picture needed for all three of Nara's battle Vibes: Attached Pup (6 moves), Guard Dog (6 moves) and Picky Princess (6 moves), plus the three pictures for her idle and run. Gemini paints them one move at a time; Claude turns them into the animation. None of Nara's 18 moves plays a clip Tom made himself (no `art/raw/clips/own-nara-*.mp4` exists and no move file of hers has an assembly), so all 18 are briefed.

**The game.** The Adventures of Tom is a phone RPG starring Tom's real family, painted in a realistic caricature style: an oversized head, a slim body, soft shading and warm light from the upper left. Nara is the Labradoodle of Tom's cousin Olivia and Olivia's husband Michael: a 7-year-old, 40 lb black dog with big brown eyes who barks and whines but never says a word. She loves tennis balls and chicken jerky, has separation anxiety, shakes like a wet mop and does the puppy-dog eyes better than anyone alive. Her arch-nemesis is Chairman Cheeks, a squirrel in a top hat and monocle. She is the smallest and lowest figure in the line (about 137 px tall at the iPhone Duo size; Tom is 231), so her moves must read at that size: big shapes, clear poses.

**How a battle move is built.** A move is a short timeline, 4 to 10 seconds long:

1. **Keyframes:** still pictures of Nara in each key pose of the move. These are what this brief asks for.
2. **Bridges:** a video model animates between two keyframes. The first and last frame of each bridge video are the two keyframes, exactly. Each bridge is one action, about 0.92 s as made, then sped up or slowed in the game (never faster than about 4 times). A bridge can also be played backward for free.
3. **What the game draws:** anything that leaves her mouth or is not part of her body: water, a splash, a kibble bowl sliding, a squirrel, a vacuum cleaner, a porch rail, a door, a cushion, a chair, a pie, sound bursts and glows. The game draws these over the video from separate prop pictures. They never appear in a keyframe except while carried in her teeth.
4. **Mouths:** where an entry lists an `open` picture (a bark or a howl), the game swaps two pictures of that pose, mouth closed and mouth open. The open picture differs from the closed one at the mouth only.
5. **Travel:** when she runs to a monster or along a line, the game carries her with her own run video. Every keyframe stays on the anchor's spot; a bridge never travels.

**How to read a move entry.** Each move has: the story in one line, its length, and its sound cue with its start time and length (★ marks a sound line that is already in `data/lines.js`, word for word; every other cue is a draft until Tom approves it; Nara never speaks a word); a table of keyframes (file name, the pose, the paws and prop, the face, the mouth); a table of bridges (which keyframe to which, the one action, when it shows on screen; a row marked 'the game' is her run video, not a paid bridge, and a row marked free replays an earlier bridge backward); the prop pictures to paint separately, what the game does with them, and what already exists and is skipped; and the staging constraints.

**Standing** means her own standing pose, the anchor below. Every Nara move starts and ends on it, empty-mouthed: anything she carries is picked up from beside her far side in the first bridge and set down out of sight the same way in the last.

## Kept and briefed: the split

Kept (a clip Tom made himself, `art/raw/clips/own-nara-*.mp4`, wired in a move's assembly): **none.** There are no Nara clips of any kind yet. All 18 moves are briefed here.

| Vibe | Slot | Move (id) | Code | Plays today |
| --- | --- | --- | --- | --- |
| Attached Pup | Basic | Startled Water-Bowl Flip (`startled_water_bowl_flip`) | wbf | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Attached Pup | Skill 1 | Clingy Shin-Lean (`clingy_shin_lean`) | csn | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Attached Pup | Skill 2 | Jittery Shake-It-Off (`jittery_shake_it_off`) | jso | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Attached Pup | Skill 3 | Vacuum-Cleaner Bolt! (`vacuum_cleaner_bolt`) | vcb | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Attached Pup | Skill 4 | Doorbell Panic Bark (`doorbell_panic_bark`) | dpb | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Attached Pup | Capstone | "Don't Leave Me!" Meltdown (`dont_leave_me_meltdown`) | dlm | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Guard Dog | Basic | Grip-Chicken Snap (`grip_chicken_snap`) | gcs | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Guard Dog | Skill 1 | Backyard Squirrel Lunge (`backyard_squirrel_lunge`) | bsl | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Guard Dog | Skill 2 | Relentless Tug-of-War (`relentless_tug_of_war`) | rtw | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Guard Dog | Skill 3 | "No Take, Only Throw!" (`no_take_only_throw`) | nto | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Guard Dog | Skill 4 | Porch-Rail Perimeter Bark (`porch_rail_perimeter_bark`) | ppb | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Guard Dog | Capstone | Stunt-Double Squirrel Intercept (`stunt_double_squirrel_intercept`) | ssi | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Picky Princess | Basic | Unimpressed Sniff (`unimpressed_sniff`) | uns | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Picky Princess | Skill 1 | Floor-Kibble Nose Shove (`floor_kibble_nose_shove`) | fkn | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Picky Princess | Skill 2 | Weaponized Puppy Eyes (`weaponized_puppy_eyes`) | wpe | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Picky Princess | Skill 3 | "Only Off Your Plate" (`only_off_your_plate`) | oyp | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Picky Princess | Skill 4 | Velvet-Cushion Claim (`velvet_cushion_claim`) | vcc | Nothing of her own yet (the old Battle 2 code only, retired by this set) |
| Picky Princess | Capstone | Eighth-Chair Pie-Crust Decree (`eighth_chair_pie_crust_decree`) | epd | Nothing of her own yet (the old Battle 2 code only, retired by this set) |

No code clashes with Grace's (bbp, nsp, smb, csp, bbu, gss, gbf, sst, ovs, scb, bgt, mpm, jhc, fse, hip, srb, gsp, tte), Rose's (gbp, phc, bst, fil, njb, rst, bas, lwh, lbp, snb), Deedee's (wsp, tls, wfh, tbb, lyf, pws, lps, dmb, asw, ccm, wbt, tmb, wst, tlp, wam, wop, bcs, fsd), TNB's (wtl, bss, ctb, sss, tak, scp, lpc, ebt, mth, cks, wtr, bhe, fcs, ygf, pwc, ccp, bpt, cot), Olivia's (hmq, otq, csl, ifc, tsr, lbx, bws, cbl, dbd, lnt, jbb, mgk, rsr, btb, cdu, jts, drp, rcf) or Tom's studio codes (ct, cc, sg, ho, kc, ss, spb, pdw, ptb, hdb, tts). The two standard codes are nid (idle) and nrn (run).

## Nara character lock

**The anchor.** `art/raw/stage/studio-nara-idle-grey.png` in `trivituso81/adventures-of-tom` (branch `main`). Public link to attach to Gemini: https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-nara-idle-grey.png

It is her approved Hero picture (`art-factory/refs/nara.png`) cut out and set on flat #808080 with nothing redrawn (the Direct-Hero rule, `tools/clip-bake/hero_anchor.py`, built on `tools/movebench/herolock.py`'s idea): scaled as one piece, no pixel of the figure repainted. She has no idle video, so this anchor comes from the picture, not from a video frame. `piccheck --feet 1097` PASS (no ghost shapes, flat border, feet row). A few tiny pink speckles remain on the brow and ear tufts from the magenta background; Gemini should repaint to the same look and not copy them.

| Measure | Value |
| --- | --- |
| Canvas | 720 x 1280, flat #808080 |
| Feet row (her lowest paw) | 1097 |
| Top of her head | row 334 |
| Height | 764 px |
| Feet x-centre | 295.5 (her four paws span x 184 to 407) |
| Figure x-centre | 359.0 (figure from x 110 to 608, nose at the viewer's left, tail behind her) |
| Real size | `data/heights.json` lists her at 42; the game scales her to about 137 design px against Tom's 231, a clip scale of about 0.179 of this anchor |

**Body and face.** Realistic caricature of a Labradoodle: a black-brown curly coat with tan highlights in the fur, a big round head and a soft fluffy muzzle, big warm dark-brown eyes, floppy curly ears, a pink tongue out in a relaxed pant, a curly tail. She stands relaxed on all four paws in three-quarter view facing the viewer's left, her head turned left toward the monsters. She is a dog: she walks and runs on four paws, never stands upright on two, and her paws are paws (no fingers, no hands). She has no mouth pictures for speech because she never speaks.

**Default look.**

| Part | Look |
| --- | --- |
| Coat | Black-brown curly Labradoodle coat with tan highlights; fluffy face and legs; curly tail |
| Collar | A brown leather collar with a brass buckle, on her neck; no tag, no bandana, no coat mark |
| Paws | Four dark paws with small pale pads; no shoes, no bandages |
| Face | Big warm dark-brown eyes, soft black nose, tongue out in the anchor (a relaxed pant) |

**Near-paw marker.** The brass collar buckle is on the near side, the side closest to the viewer. 'Near' is the side that shows the buckle: near fore paw, near hind paw and near ear are on that side; 'far' is the other side. This brief never says left or right for her paws (she faces left, so left and right flip with the view).

## Per-Vibe outfit locks

| Vibe | Anchor | Why |
| --- | --- | --- |
| Attached Pup | Base anchor `studio-nara-idle-grey.png`. No Vibe anchor. | Her water bowl, the vacuum, the doorbell and the door are things in the world; she wears nothing. |
| Guard Dog | Base anchor `studio-nara-idle-grey.png`. No Vibe anchor. | The rope, the tennis ball, the porch rail and the lanyard are things in the world (the lanyard is drawn by the game over her chest); she wears nothing. |
| Picky Princess | Base anchor `studio-nara-idle-grey.png`. No Vibe anchor. | The kibble bowl, the plate, the cushion, the chair and the crown are things in the world; she wears nothing. |

Decision (Claude's): no Vibe outfits for Nara. Every move starts and ends on her battle idle video, which shows the collar and nothing else; a costume would change her on screen at both ends of every move. If a Vibe outfit is wanted later, it needs a new empty-mouthed anchor `<vibe>-idle.png` and a matching idle video first.

## Rules for every keyframe

Every keyframe is an edit of Nara's anchor: same canvas, same size, same spot, same look. The video model treats the first and last pictures as fixed, so any drift between keyframes becomes a jump on screen.

| Rule | Detail |
| --- | --- |
| Canvas | 720 x 1280 pixels (portrait 9:16), PNG. A JPEG or a bigger 9:16 picture is fine: Claude converts it. |
| Background | Flat solid grey #808080 to every edge. No floor, no shadow, no gradient, no vignette. |
| Start from the anchor | Edit `studio-nara-idle-grey.png`. Keep her face, head size, body proportions, coat colour and curls, collar and drawing style exactly. Change only what the pose needs. |
| Same size and spot | Her lowest paw stays on row 1097, she stays 764 px tall when standing and centred on the same x (figure x-centre 359.0, feet x-centre 295.5). A crouch, a lean, a lie-down or a pounce bends the body; it never shrinks or moves the figure. An airborne pose (a pounce, a bound) is aligned by the x-centre only and may lift her lowest paw. |
| Whole body | Nose to tail tip and all four paws in frame with a clear margin. Nothing cropped, including a rope, a bowl or a ball. |
| Facing | She faces the viewer's left in three-quarter view, toward the monsters, as in the anchor. Never turn her to face right. A head turned down and back beside her far shoulder while she picks something up is the one exception, and only in the bridge, never in a keyframe. |
| Outfit | The default look in every frame: her collar and nothing else. No bandana, no tag, no coat. |
| Paws | Four paws on or near the ground. Never stand her up on two legs. A rear-up (epd, dpb) is a bounce with both fore paws only a hand's width off the ground or resting on a ledge at 45% of her height, and never above her head. |
| Props | At most one carried prop per keyframe, gripped in her teeth by an edge, big enough to read at her size and a clear shape and colour. A prop is the real object at a size a 40 lb dog can carry and uses the real way, a little oversized at most (a steel water bowl by its rim, a braided rope by one end, a tennis ball in her teeth). The working part of a prop faces the monsters. |
| Where a prop comes from | She carries a prop only where the entry says so. It lies beside her on her far side behind her body, out of sight: in the first bridge her head dips down and back beside her far shoulder behind her body and comes back with the prop gripped in her teeth, the muzzle hiding the grab. A small prop that simply appears in the first keyframe falls in from above (`claude/studio/nsp-tries.md`); if an entrance still misses twice the same way, the game covers it with a 0.1 s flash and the move starts on keyframe A. Nothing is ever handed to her: a plate or a cushion is a game picture. |
| Faces | Eyes open unless the entry says shut. Clear, warm faces in the painted look, the way a real dog makes the face: brows (the fur ridges over the eyes), eyes, mouth and ears named plainly. Never cartoonish, manic, scary or sleepy, never half-closed eyes. A surprised or scared face is subtle: brows up a little, eyes a little wider (a thin line of white above the dark irises, never staring). |
| Mouth | Closed unless the entry says open. The anchor pants with the tongue out; a move's resting picture has the mouth closed unless it says otherwise. Nothing held in front of her eyes. |
| Mouth pairs | Where an entry lists an open picture (for example wbf has none; csn-A and csn-Aopen), the open one is a mouth-only edit: every pixel outside the mouth and jaw identical to the closed one. Claude composites it either way. |
| Paws and claws | Real dog paws with the usual toes and small pads; no human hands, no fingers. |
| Never in a keyframe | Motion lines, blur, sparkles, steam, light beams, glows, words (except the painted lanyard in ssi, which is a prop picture), a second copy of a prop, the thing she sends once it leaves her mouth, any other person or animal (Chairman Cheeks, Lachlan and Tom are game-drawn), any vehicle, any floor or setting. |

**Prop pictures** (the things the game draws) follow the same canvas and grey background: one object per file, centred, whole, painted in the same warm painted style as Nara, never a pencil sketch or flat cartoon. The object fills most of the canvas; the game scales it. A thing the game lays on the ground (a bowl, a plate, a cushion, a rope) is painted lying in the floor's perspective, seen from a low three-quarter angle. A backdrop fills the whole canvas edge to edge. A painted sign's words are spelled exactly as the entry writes them (HORSE STUNT DOUBLE); other signs and screens carry no readable words. Label art is original, never a copied brand label or logo. A painted effect (a splash, a sound burst, a glint) is a painted picture, never a ring or a heart drawn in code.

## Staging constraints for Nara (from the real fight)

Measured with `node tools/b3_lineup_test.js --table` (engine/b3-book.js) at 951 x 648. Nara is only in two measured parties, Tom, TNB and Nara, and Tom and Nara; the numbers below are for those.

| Constraint | What it means for her keyframes |
| --- | --- |
| Her place in the line | With Tom and TNB she stands third and last in the slanted line, nearest the viewer and farthest from the monsters: centre x 860, feet at row 512 (row 474 if she is in the Back row). With Tom alone she stands at x 793. Nobody stands in front of her, she is drawn over the others and 100% of her shows. |
| Her size | About 137 px tall and about 87 px wide at the iPhone Duo size; Tom is 231 px, TNB 228, Grace 163 and Rose 130. She is the smallest figure and her head is large for her height, so a held prop must read at that size: a clear shape and colour, a little oversized. |
| TNB is just ahead of her | TNB (228 px) stands just ahead of her toward the monsters, with his feet about 38 px higher on screen; his legs are at her face. Anything she carries out on her far side covers his legs for as long as it is out. Everything she carries stays low and close to her body, and nothing she does reaches above her own head. |
| Her near side is the screen's edge | Only about 25 to 30 px of screen lie beyond her near side (more in the Back row). Her near-side paws and anything near them stay close to her body. |
| Things sent to the family | Anything she sends to a family member (the plate of food, the glow, the buff) is game-drawn and flies in a high arc above everyone's heads. She never reaches toward the family. |
| No touching | Two family members never touch. Nothing is handed from hand to paw. A plate, a bowl or a cushion is a game picture beside her. |
| Running in | Seven moves need contact: csn, vcb, gcs, bsl, nto, ssi and, with a run along a line, ppb. They use her own run video. Every other move plays at her spot and stays there (no step forward, Tom's eye E51). |
| Nothing on a monster's body | A monster's head moves inside its video, so a splash, a smear, a stamp or a bite burst lands in front of it or on the ground line at its feet, never stuck on it. A touch is a moment of contact, never left on it. |
| Set pieces | A vacuum cleaner, a porch rail, a door, a cushion, a chair and a pie stand on the open grass between the family and the monsters or behind the monsters, never in front of the family's legs. A big piece comes from above or from the far side, never through the family. |
| No arms over her head | She has no arms: nothing of hers goes above her own head. A rear-up keeps both fore paws below her head. |
| Food only in Picky Princess | Only fkn (kibble), oyp (table food) and epd (pie crust) show food. A water bowl (wbf) is a drink; a tennis ball (nto) and a rope (rtw) are toys. The Pup and Guard Dog moves never show a treat, a chicken strip or a bone. |
| One figure size | Every keyframe keeps the anchor's 764 px standing height. |
| Real things, used the real way | A bowl is gripped by its rim, a rope by one end, a ball in the teeth, a cushion circled on, a chair's seat rested on with the fore paws (Tom's eye E66 to E68). |
| Write what should be seen | Name brows, eyes, ears, mouth and tail plainly; never a novelist's hint, and never 'squint', 'smug' or 'sleepy' (Tom's eye E55, E76). Her energy is in her big eyes and her tail. Do not judge which way her eyes point (E78). |
| An attack reads as an attack | Eyes on the monster, the body going toward it, a held hit pose. |
| No overlap with the family's moves | Checked in each entry. Nara owns water, shaking, barking, tugging, balls, the squirrel and the cushion; Olivia owns the microphone and the speed rope; Deedee owns spray, swabs and blankets; TNB owns clay, boards and pizza; Grace owns squishies and glitter; Rose owns Lamby; Tom owns doors, bread and baking. |

## Delivery

| What | Where and how |
| --- | --- |
| Make | In Gemini, one move at a time: attach `studio-nara-idle-grey.png` and this brief, ask for that move's keyframes and props by file name. Start with the idle and run (codes nid and nrn), then `wbf`. |
| Send | Zip the approved pictures of one move and attach the zip to Claude in the chat with 'Keyframes for <move code> attached' (for example 'Keyframes for nid and nrn attached', then 'Keyframes for wbf attached'). No github.com upload. |
| Names in the zip | `<move code>-<frame>.png` (or .jpeg), for example `wbf-A.png`, `csn-Aopen.png`; props `<move code>-prop-<thing>.png`, for example `wbf-prop-splash.png`. |
| Attached Pup folder | `art/raw/keyframes/nara-pup/` |
| Guard Dog folder | `art/raw/keyframes/nara-guard/` |
| Picky Princess folder | `art/raw/keyframes/nara-princess/` |
| Idle and run folder | `art/raw/keyframes/nara-pup/` (nid, nrn) |
| Keeping an old picture | Say so instead of sending it again. A picture another move reuses (jso-prop-spray in dlm, dpb-prop-burst in ppb) is painted once. |

What Claude does with the zip (free, no spend):

1. **Resize:** every picture to 720 x 1280 PNG (box filter).
2. **Background:** the grey connected to the border, within 14 levels of #808080, snapped to exactly #808080.
3. **Auto-shift:** each figure keyframe is aligned to the anchor (feet row 1097, feet x-centre 295.5) by up to plus or minus 6 px on #808080. A picture more than 6 px off goes back to Tom with the measurement; nothing is redrawn. A crouch, a lie-down, a rear-up or a play-bow aligns its lowest paw row only; an airborne pose (the pounces and the bound) is aligned by the x-centre only.
4. **Mouth-only composite:** every `*open` picture is lined up to its closed twin on the upper face, then only its mouth and jaw are pasted onto the closed picture (hard outer edge, 4 px feather inside); every other pixel is identical to the closed picture, and the script asserts it.
5. **Props:** resized and background-snapped only.
6. **Check:** `python3 -I tools/polish/piccheck.py <picture> --anchor art/raw/stage/studio-nara-idle-grey.png --feet 1097` on each figure (no ghost shapes, flat background, feet row) and a look at the whole set side by side. A picture that fails goes back to Tom with the reason; nothing is fixed by guessing. Record: `claude/studio/<code>-keyframes-prep.md`.
7. **Commit** the prepped PNGs to the Vibe's folder.

Then the paid steps, each quoted before any spend:

1. **Quote:** Claude writes `claude/studio/<code>-bridges.json` and a plan with each bridge's first frame, last frame, motion prompt and on-screen time, prices it with fal's estimate (H3 Max at 768P bills $0.0736 for a 0.92 s bridge), says the total in the chat and waits for Tom's OK.
2. **Bridges:** one pass per bridge on fal `minimax/h3-max/image-to-video`, 768P, seed 1, prompt expansion off, first and last frame locked to the two keyframes, physical motion words only (no left or right, no feelings). Every paid request is logged in `claude/studio/fal-spend.json`; Claude alerts Tom when one move passes $2.
3. **Tom's QA:** the raw bridges go to Tom before anything else is paid. A failed bridge gets one retry that changes only the prompt, quoted again; two misses the same way is a stop, and Tom supplies an extra keyframe instead.
4. **Cut-out:** a Bria matte of each bridge Tom passed (about $0.13 each), then the frames are picked and baked.
5. **Wire and test:** the move file is written from the timings below with the props, sound cue and game-drawn effects; a test is added; the move is recorded in real fights at the iPhone Duo size (951 x 648) and scored by a separate critic. Her own run video is 720 px wide like the bridges, so a bridge joins it at the same x with no shift.
6. **Reel:** BATTLE LAB, SOLO, Nara, then REEL plays every finished move of the Vibe in a row.

Rough cost: 57 paid bridges at $0.0736 (2 of them are her idle and run), plus a Bria cut-out each at about $0.13, so about $0.20 a bridge and about $11.40 for the idle, the run and all 18 moves, plus any retries. Bridges played backward cost nothing (every way home that is marked free, the repeated barks, the repeated pounces and the shake).

## First: her idle and run (before any move)

She has no idle video and no run video. Every other bridge in this brief joins her standing idle at both ends and her run carries her to a monster, so these two are made first. Each is one paid bridge from the anchor, and the game plays each one forward and backward for a seamless loop.

Pictures to paint (3):

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| nid-B | Idle breath in: standing as in the anchor, chest lifted a few pixels, head a few pixels lower and tilted a little, ears settled | All four paws exactly where they are in the anchor (feet row 1097), tail tip lifted a few pixels | The anchor's face: warm, relaxed, mouth open with the tongue out | Open, panting, as in the anchor |
| nrn-A | Bound, gather: the back arched and all four paws bunched together under her belly, head low and forward | All four paws gathered under her (aligned by the x-centre only) | Eyes open and bright, ears back | Open, panting |
| nrn-B | Bound, stretch: body long and flat, front paws reaching far forward and hind paws stretched far back, head low and forward, in the air | All four paws off the ground (aligned by the x-centre only); the whole figure stays inside the 720 px canvas with a clear margin | Eyes open and bright, ears streaming back | Open, panting |

| Bridge | The one action | On screen |
| --- | --- | --- |
| anchor to nid-B (idle) | She breathes in: the chest lifts and the head dips a little. The game plays it forward and backward as a loop | Loop, about 2 s a breath |
| nrn-A to nrn-B (run) | The bound: the body unrolls from gathered to stretched. The game plays it forward and backward as a loop and moves her along the ground | Loop, about 0.4 s a bound |

No props. The idle is her pant in the anchor; the run is a bound, never upright and never a walk. After these two she can play any move below. Her victory, level-up, hit, dodge and knock-out standard poses are separate cards and not in this brief.

## Master move table

| Vibe | Move | Code | Slot | Length |
| --- | --- | --- | --- | --- |
| Attached Pup | Startled Water-Bowl Flip | wbf | Basic | 4.0 s |
| Attached Pup | Clingy Shin-Lean | csn | Skill 1 | 5.0 s |
| Attached Pup | Jittery Shake-It-Off | jso | Skill 2 | 5.0 s |
| Attached Pup | Vacuum-Cleaner Bolt! | vcb | Skill 3 | 7.0 s |
| Attached Pup | Doorbell Panic Bark | dpb | Skill 4 | 7.0 s |
| Attached Pup | "Don't Leave Me!" Meltdown | dlm | Capstone | 10.0 s after the 1.5 s banner |
| Guard Dog | Grip-Chicken Snap | gcs | Basic | 4.0 s |
| Guard Dog | Backyard Squirrel Lunge | bsl | Skill 1 | 5.0 s |
| Guard Dog | Relentless Tug-of-War | rtw | Skill 2 | 5.0 s |
| Guard Dog | "No Take, Only Throw!" | nto | Skill 3 | 7.0 s |
| Guard Dog | Porch-Rail Perimeter Bark | ppb | Skill 4 | 7.0 s |
| Guard Dog | Stunt-Double Squirrel Intercept | ssi | Capstone | 10.0 s after the 1.5 s banner |
| Picky Princess | Unimpressed Sniff | uns | Basic | 4.0 s |
| Picky Princess | Floor-Kibble Nose Shove | fkn | Skill 1 | 5.0 s |
| Picky Princess | Weaponized Puppy Eyes | wpe | Skill 2 | 5.0 s |
| Picky Princess | "Only Off Your Plate" | oyp | Skill 3 | 7.0 s |
| Picky Princess | Velvet-Cushion Claim | vcc | Skill 4 | 7.0 s |
| Picky Princess | Eighth-Chair Pie-Crust Decree | epd | Capstone | 10.0 s after the 1.5 s banner |

The slot lengths: Basic 4.0 s, Skills 1 and 2 5.0 s, Skills 3 and 4 7.0 s, Capstone 10.0 s after the 1.5 s banner. The game already makes every Capstone's banner from Nara's bust (`art/stage/nara-bust.webp`); its 10 seconds start after the banner.

Totals: 54 keyframes (3 for her idle and run) and 31 prop pictures (Attached Pup 17 and 10, Guard Dog 18 and 10, Picky Princess 16 and 11), and 57 paid bridges (idle and run 2, Attached Pup 16, Guard Dog 20, Picky Princess 19).

Where to start: after the idle and run, Attached Pup's Basic Startled Water-Bowl Flip (wbf) needs only two pictures of her, one prop picture of splash, one of puddle and three paid bridges.

## Attached Pup

Nara at her most Nara: a nervous, clingy, jittery dog who loves her people and is afraid of the vacuum. Water, shaking, barking and a hiding spot are her costume. No food. Six moves. 17 keyframes, 10 prop pictures, 16 paid bridges. Folder `art/raw/keyframes/nara-pup/`.

### Startled Water-Bowl Flip (wbf), Basic, 4.0 s

A noise startles Nara. She grabs her steel water bowl by the rim, whips her head and flings the water at the monster in one jerk, then drops the bowl behind her. Her line is a startled yelp-bark, a sound and never a word. Sound cue (a game sound, never a spoken word): ★ "Arf! Arf!" from 1.9 s for 0.7 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| wbf-A | Standing braced, weight back on her hind paws, head turned down and low beside her near fore paw | A big round steel water bowl (silver, a little dented, a painted blue band round the rim) gripped by its rim in her teeth, bowl tilted up toward the monster, rim at her chest height. All four paws on the ground | Startled but readable: ears up and forward, brows raised a little, big brown eyes open on the monster | Closed on the rim |
| wbf-B | Head whipped forward and up, neck stretched, front half of her body lifted a little, hind paws planted | The same bowl still gripped by the rim, tipped open end toward the monster, held out at the height of her head. Nothing else in the picture | Eyes open on the monster, brows up a little | Closed on the rim |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to wbf-A | She turns her head down and back beside her far shoulder behind her body, then brings it back with the bowl gripped in her teeth and braces | 0.3 to 1.4 s |
| wbf-A to wbf-B | The head whips up and forward and the bowl tips open toward the monster (hit 2.0 s) | 1.8 to 2.1 s |
| wbf-B to standing | The head dips down and back behind her far shoulder, the bowl is set down out of sight, and the head comes back up empty-mouthed as she straightens | 2.9 to 3.8 s |

Props: **wbf-prop-splash** (a painted fan of water thrown forward, a big glossy blue-white arc with a few separate droplets, whole, centred), **wbf-prop-puddle** (a painted flat puddle lying on the ground in the floor's perspective, low three-quarter angle, with a small ripple edge). The game draws the water leaving the bowl at the hit (2.0 s) as a splash arc over the monster's front and leaves the puddle on the grass at its feet, never stuck on its body; the monster is Drenched. The water is a drink, not food. The bowl never leaves her mouth, so it needs no erase. Skip: The old Battle 2 `happy_puddle` water-ring icon and puddle code are retired by this set. Staging: She plays at her spot (no step forward). The whip is a short move at head height, so the bowl crosses nobody. TNB stands just ahead of her toward the monsters and stays clear because the bowl is held low and close. Not Deedee's Windex Spritz (a spray) or Grace's Glitter-Brush Flick: a metal bowl in a dog's teeth.

### Clingy Shin-Lean (csn), Skill 1, 5.0 s

Nara trots up to the monster, presses her whole body against its shin, looks up with wet eyes and refuses to move. The monster gets a slimy, wet lean. Line is a clingy whine-woof, a sound. Sound cue (a game sound, never a spoken word): ★ "Awoo... ruff!" from 1.3 s for 1.5 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| csn-A | Leaning hard sideways, weight shifted onto her hind paws and far side, the whole body tipped a little toward the monster as if resting against a leg | All four paws on the ground, near fore paw stretched a little forward and flat. Nothing in her mouth | Soft and pleading: brows tipped up in the middle a little, big brown eyes open and looking up toward the monster | Closed, a little wobbly |
| csn-Aopen | Same as csn-A | Same | Same | Open a little, a long whine, tongue behind the teeth |
| csn-B | Slumped, sitting down heavily on her haunches while still tipped toward the monster, head tilted back | Both fore paws flat on the ground in front of her, tail low and curled round her | Wide, wet, hopeful eyes looking up, brows tipped up in the middle | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game, not a bridge) | Her own run video carries her to the monster's shin and, at the end, home (0.5 s in, 0.5 s home) | 0.0 to 0.5 s, and 4.5 to 5.0 s |
| standing to csn-A | She leans her whole body sideways into the monster's shin and tilts her head up | 0.5 to 1.4 s |
| csn-A to csn-B | She sags down onto her haunches, still leaning, and the head tilts back (hit 2.6 s) | 2.2 to 2.9 s |
| csn-B to standing | She pushes herself up and stands square again | 3.8 to 4.5 s |

Props: **csn-prop-drool** (a painted glossy wet smear on a shin-height patch, translucent pale blue-grey with a bright highlight and two drips, whole, centred). The game lays the wet smear in front of the monster's shin at the hit (2.6 s, a light Drench) and fades it by 3.6 s; it is never on the monster's body. The Evasion glow on her and the next ally is game-drawn. Skip: Nothing already made. The old `not_leaving` Battle 2 shake icon is retired. Staging: She runs in with her own run video (contact), so the lean is at the monster, not at her spot. TNB stands just ahead of her in the line and is not touched; the game-drawn pull on the next ally is a painted glow above his head. Not Rose's Lamby moves or Olivia's Baby-Wipe Swipe (a wipe in a hand): a dog leaning her body on a leg.

### Jittery Shake-It-Off (jso), Skill 2, 5.0 s

Nara crouches wide, winds up, then shakes her whole body from nose to tail like a wet dog. A cloud of water sprays at every monster at once. Line is a shaking-chatter sound. Sound cue (a game sound, never a spoken word): ★ "Brr-ruff!" from 1.0 s for 0.9 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| jso-A | Crouched wide: hind paws spread, front paws spread, belly low, shoulders bunched | All four paws flat, nothing in her mouth | Eyes shut tight and a scrunched face, the way a real dog braces to shake: brows lowered a little | Closed |
| jso-B | Mid-shake: the whole body twisted hard toward the monster, ears flying out, head turned down and away, tail whipped round | Paws planted, body blurred by the twist only in the pose, not by drawn blur | Eyes shut, cheeks flapping | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to jso-A | She drops into a wide crouch and braces | 0.3 to 1.0 s |
| jso-A to jso-B | The body whips into the twist of the shake (hit 1.9 s) | 1.7 to 2.0 s |
| jso-B to jso-A (free: played backward) | The twist snaps back the other way and settles (the same bridge played backward, free); then she holds the shake pose for the wet cloud | 2.0 to 2.5 s |
| jso-A to standing (free: played backward) | She straightens, shakes out her ears once and stands square | 3.7 to 4.5 s |

Props: **jso-prop-spray** (a painted wide fan of water droplets and a soft mist cloud thrown outward, blue-white with bright highlights, whole, centred). The game draws the spray as a wide cloud that sweeps over all the monsters from 1.9 s to 3.0 s, in front of them and on the ground line at their feet, never stuck on their bodies; all foes are Drenched, she is cleansed and her Evasion rises. The last bridge reuses the first one played backward, so only three bridges are made and two are free. Skip: The old Battle 2 `doodle_fluff` and `shake_everyone` code icons are retired. Staging: She plays at her spot. The shake keeps her body inside her own width (about 87 px wide on screen), so it does not touch TNB. Not Deedee's sprays or Grace's glitter: water thrown from a dog's coat.

### Vacuum-Cleaner Bolt! (vcb), Skill 3, 7.0 s

A vacuum cleaner roars to life behind her. Nara bolts in terror straight through the monsters' row, scattering their feet and the dust, then dives behind Tom's legs and peeks out. Her line is a panicked yelp-run, a sound. Sound cue (a game sound, never a spoken word): ★ "Arf arf arf arf!" from 0.9 s for 1.3 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| vcb-A | Flattened away from the sound: crouched low, shoulders down, body coiled to bolt, head turned forward toward the monsters | Tail clamped between her hind paws, ears pinned flat back, all paws ready | Wide, round, scared eyes: brows tipped up in the middle, eyes open a little wider than normal (white a thin line above the iris, never staring) | Closed |
| vcb-Aopen | Same as vcb-A | Same | Same | Open, a panicked bark |
| vcb-B | Hiding: lying flat on her belly, chin on the ground, front paws crossed under her chin, only her eyes and the top of her head lifted | Tail tucked, ears flat | Big eyes looking up, brows tipped up | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to vcb-A | She flinches and drops into a coiled crouch | 0.3 to 1.1 s |
| run video (the game, not a bridge) | Her own run video carries her through the monsters' row (the hit lands as she crosses, 2.8 s) and back to her spot (about 2.0 s each way) | 1.5 to 3.5 s, and 4.5 to 5.7 s |
| standing to vcb-B | She drops flat on her belly behind Tom's legs and tucks her paws under her chin | 5.7 to 6.4 s |
| vcb-B to standing (free: played backward) | She stands up and shakes off the scare | 6.4 to 7.0 s |

Props: **vcb-prop-vacuum** (a painted upright vacuum cleaner, deep red body with a clear dust bin and a black hose, side-on with a slight three-quarter turn, whole, centred), **vcb-prop-dust** (a painted rolling cloud of dust and fluff, grey-tan with a few crumbs, whole, centred). The game draws the vacuum cleaner behind her from 0.5 s to 1.4 s, roaring (a game-drawn shake of the picture; a vacuum is a thing, not food), and drags the dust cloud across the monsters' feet at 2.8 s (a light Clobber on the whole row, accuracy down). She hides at Tom's feet in the game: the game draws Tom's legs over her, so vcb-B stays on her own spot. vcb-B to standing plays vcb-B's bridge backward, free. Skip: The old Battle 2 `puddle` oops icon and the old code-drawn vacuum are retired. Staging: She runs through the foe row (contact) with her own run video, so her path crosses only monsters. TNB and Tom are not touched: the game puts her behind Tom at 5.7 s and draws his legs in front of her, which hides her lower body, so her face and the top of her head must read on their own. Not Grace's squishy moves or Deedee's rolling things: a scared dog bolting through a row.

### Doorbell Panic Bark (dpb), Skill 4, 7.0 s

A doorbell rings. Nara freezes, then erupts in a string of frantic barks at the monster, front paws bouncing off the ground, until the barking shoves it back. Her line is the stranger-alert growl and barks, a sound. Sound cue (a game sound, never a spoken word): ★ "Grrrr... ARF! ARF! ARF!" from 1.0 s for 2.6 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| dpb-A | Frozen: standing stiff and tall, head up, neck stretched toward the monster, ears pricked forward, tail straight out behind her | All four paws planted square | Intense but warm: brows level, big eyes open on the monster, a clear alert face | Closed |
| dpb-Aopen | Same as dpb-A | Same | Same | Open wide, mid-bark, tongue curled up |
| dpb-B | The big bark: her front half bounced up, both fore paws a hand's width off the ground, head thrown up and forward, chest out | Hind paws planted, fore paws off the ground (not above her head) | Eyes open on the monster, brows level and pushed together a little | Open wide, mid-bark |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to dpb-A | She snaps from relaxed to stiff and tall, head up and ears pricked | 0.3 to 0.9 s |
| dpb-A to dpb-B | The front half bounces up off the ground in a loud bark (hits at 2.2 s, 3.3 s and 4.4 s: the same bridge played three times forward and back, free after the first) | 2.0 to 5.0 s |
| dpb-B to standing (free: played backward) | She settles back down onto all four paws and shakes out her ears (dpb-A to dpb-B played backward, then standing to dpb-A played backward) | 5.8 to 6.6 s |

Props: **dpb-prop-bell** (a painted brass doorbell button in a small round plate, glowing warm yellow, no words, whole, centred), **dpb-prop-burst** (a painted jagged sound burst, white and pale yellow with a thick golden edge, no words, whole, centred). The game draws the doorbell button high in the air above her from 0.0 s to 0.9 s with a game-drawn ding, then draws the sound burst in front of the monster at each bark (a heavy Racket) and slides the monster back 25 ticks. dpb-A to dpb-B is the only bridge that moves her; the other barks replay it. The way home plays the two bridges backward. Skip: The old Battle 2 `stranger_alert` code is retired. Staging: She plays at her spot. The barks lift her fore paws only a little, so she stays inside her own width and never reaches TNB. Not Olivia's Hot-Mic Question (a mic pointed at the face) or Rose's Lamby moves: a dog's loud barking.

### "Don't Leave Me!" Meltdown (dlm), Capstone, 10.0 s after the 1.5 s banner

The front door closes with Tom on the other side of it (game-drawn). Nara sits and howls at the ceiling, collapses in a heap with her paws over her ears, then explodes into the biggest full-body shake of her life. A storm of water and howls knocks every monster: the screen dims for it, then returns. Sound cue (a game sound, never a spoken word): ★ "Awoooo! AWOOOOOO! Arf arf arf!" from 1.0 s for 4.6 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| dlm-A | Sitting on her haunches, front paws flat in front of her, back straight, head thrown back with her muzzle pointing up | Fore paws flat on the ground, tail curled round her | Eyes open and wet, brows tipped up in the middle | Closed |
| dlm-Aopen | Same as dlm-A | Same | Same | Open wide in a howl, lips in a round O |
| dlm-B | Collapsed flat on her belly, hind paws sprawled behind her, front paws over the back of her head, head on the ground | Both fore paws over her ears | Eyes shut, brows tipped up in the middle | Closed |
| dlm-C | Full-body shake at its peak, as in jso-B but bigger: the whole body twisted, ears flying out, head turned down and away, tail whipped round | All paws planted | Eyes shut tight, cheeks flapping | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to dlm-A | She sits down on her haunches and tilts her head back | 0.3 to 1.0 s |
| dlm-A to dlm-B | The howl runs out and she flops down flat with her paws over her head | 5.0 to 5.8 s |
| dlm-B to dlm-C | She leaps up from the floor into the biggest shake (hit 8.0 s) | 7.3 to 8.0 s |
| dlm-C to standing | The twist settles and she stands square, panting | 9.0 to 10.0 s |

Props: **dlm-prop-door** (a painted front door, closed, deep teal with a brass knob and a small dog-flap, three-quarter view, whole, centred), **dlm-prop-spray** (a painted huge fan of water droplets and mist, blue-white with bright highlights, wider than jso-prop-spray, whole, centred). Full-screen: the game dims the battle behind the 1.5 s banner (Nara's bust), draws the door closing at 0.0 s, plays music and flashes, draws the huge spray over every monster at 8.0 s (heavy Drench and Racket, Toasty and Dazzled go off) and returns clean. The two howl stretches are held poses (Aopen/A mouth swap), not bridges. Skip: The old Battle 2 `dont_leave_me` howl icon is retired. Staging: At her spot. A Capstone covers the screen: the family is dimmed and she is the only figure lit. The howl pose needs a clear 150 px above her head for the sound burst the game draws. Not Tom's or any other Capstone: a dog's own meltdown.

## Guard Dog

Nara on duty: she watches the yard, guards a ball and chases squirrels. A rope, a ball and a porch rail are her toys. No food. Six moves. 18 keyframes, 10 prop pictures, 20 paid bridges. Folder `art/raw/keyframes/nara-guard/`.

### Grip-Chicken Snap (gcs), Basic, 4.0 s

Nara runs up to the monster, crouches, and snaps her jaws on its shin with a shake of the head, then lets go. No food is shown: the chicken in the move's name is only the move's name. Her line is a short growl and a snap. Sound cue (a game sound, never a spoken word): "Grr-rrf!" from 1.0 s for 0.7 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| gcs-A | Crouched low, hind paws gathered, front paws wide, chest to the ground, head thrust forward and a little up | All four paws on the ground, ready to spring | Eyes open and locked on the monster, brows level and drawn together a little | Open wide, mouth ready to bite, tongue curled up |
| gcs-B | The snap: head and neck stretched forward at shin height, jaws closed hard, body stretched behind | Hind paws planted, fore paws forward and flat, nothing in her mouth | Eyes open on the monster | Closed (jaws snapped shut) |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game, not a bridge) | Her own run video carries her to the monster and, at the end, home (0.5 s in, 0.5 s home) | 0.0 to 0.5 s, and 3.5 to 4.0 s |
| standing to gcs-A | She drops into a crouch and opens her jaws | 0.5 to 1.2 s |
| gcs-A to gcs-B | The jaws snap shut on the shin and the head shakes once (hit 2.0 s) | 1.7 to 2.1 s |
| gcs-B to standing | She lets go, backs off and stands square | 2.8 to 3.5 s |

Props: **gcs-prop-snap** (a painted bite burst: a small ring of pale-yellow teeth marks with a flat white flash, no words, whole, centred). The game draws the bite burst on the ground line in front of the monster's shin at 2.0 s (a light Clobber; she heals 5% when the monster has a debuff, drawn as a small painted green glow over her). Nothing is held, so no prop entrance is needed. Skip: The old Battle 2 `jump_up` icon is retired. Staging: She runs in (contact), so the bite is at the monster. TNB stands just ahead of her in the line; the run video goes round him in the game. Not Tom's door slam or Rose's lick: a dog's bite.

### Backyard Squirrel Lunge (bsl), Skill 1, 5.0 s

Nara spots a squirrel behind the monster, locks on, then launches in a flying lunge over the monster's front row and skids to a stop. Line is an excited bark-scream, a sound. Sound cue (a game sound, never a spoken word): ★ "Arf arf arf arf!" from 0.8 s for 1.2 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| bsl-A | Frozen in a point: one fore paw lifted, body leaning forward, head low and level, nose and tail in one straight line | Near fore paw raised, the other three paws planted | Every muscle focused: brows level, big eyes open on the monster, ears pricked forward | Closed |
| bsl-Aopen | Same as bsl-A | Same | Same | Open wide in a sharp bark |
| bsl-B | The pounce: body stretched long and low, both fore paws reaching forward and down, hind half still lifted, head thrust forward | Fore paws forward, hind paws behind and just off the ground (aligned by the x-centre only) | Eyes open and bright on the monster | Open, excited |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game, not a bridge) | Her own run video carries her to the monster and home (0.5 s in, 0.5 s home) | 0.0 to 0.5 s, and 4.4 to 5.0 s |
| standing to bsl-A | She snaps from relaxed into the frozen point | 0.5 to 1.1 s |
| bsl-A to bsl-B | She launches forward into the stretched pounce and lands (hit 2.2 s) | 1.8 to 2.5 s |
| bsl-B to standing | She skids to a stop, stands up and shakes off the dust | 3.2 to 4.4 s |

Props: **bsl-prop-squirrel** (a painted fluffy grey squirrel with a big curly tail, sitting up on its haunches holding an acorn, side-on, whole, centred), **bsl-prop-mark** (a painted gold paw-print stamp with a thick ink edge, one colour, whole, centred). The game puts the squirrel on the grass behind the monster from 0.0 s to 1.8 s (a squirrel is a thing she sees, not a person), pulls a back-row foe forward at 2.2 s and stamps the paw print in front of the monster (it marks My Toy); the print is a rubber-stamp print (Tom's eye E45). bsl-B to standing plays part of the first bridge backward, free. Skip: The old Battle 2 `squirrel` icon is retired. Staging: She runs in with her run video (contact). The squirrel stays behind the monsters, never in front of the family. Not Olivia's Rope Champ lunges or Grace's pounces: a dog's squirrel chase.

### Relentless Tug-of-War (rtw), Skill 2, 5.0 s

Nara clamps on a braided rope that stretches toward the monster, plants her paws and tugs back with everything she has, shaking her head. The monster loses its footing and its guard. Her line is a growl, a sound. Sound cue (a game sound, never a spoken word): "Grrr-rrr! Hff!" from 1.3 s for 1.6 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| rtw-A | Braced low and leaning back, all four paws dug in, hindquarters down, head forward and a little up | A thick braided rope (cream and red strands, a knot at each end) gripped by one end in her teeth, the rope straight out in front of her toward the monster at mouth height, ending in free air at about a quarter of her height from her nose | Fierce and joyful: brows level, eyes open on the monster | Closed on the rope |
| rtw-B | Mid-shake: neck twisted hard to the side, body twisting with it, ears flapping, paws still dug in | The same rope held the same way, now jerked sideways | Eyes open, brows lowered a little | Closed on the rope |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to rtw-A | She turns her head down and back beside her far shoulder behind her body, comes back with the rope in her teeth, and drops into a braced lean | 0.3 to 1.3 s |
| rtw-A to rtw-B | She heaves backward and whips her head side to side (the pull lands at 2.3 s and again at 3.0 s) | 1.8 to 3.2 s |
| rtw-B to standing | The head comes back up, the rope is dropped behind her far shoulder out of sight, and she stands square | 3.8 to 4.8 s |

Props: **rtw-prop-wave** (a painted slack length of the same braided rope lying on the ground in the floor's perspective, low three-quarter angle, whole, centred). The game draws the far end of the rope reaching to the monster's front paw at 1.3 s (the rope is a game picture over the video's free end), stripping its stance at 2.3 s (-25% Attack and Defense) and drops a slack rope on the ground at its feet at 3.0 s. The rope in her teeth stays in the video from its first frame; the game draws only the far end. Skip: The old Battle 2 `tug` icon is retired. Staging: At her spot, braced; she does not step forward. The rope goes toward the monster along the ground line and does not cross TNB. Not Rose's Lamby tug or Deedee's wipes: a rope in a dog's teeth.

### "No Take, Only Throw!" (nto), Skill 3, 7.0 s

Nara grabs Lachlan's gold tennis ball in her teeth and guards it from the monster, growling, until it stops reaching for it. Then she flicks her head and throws the ball at its face, snatching a buff from it. Her line is a muffled growl and a bark, a sound. Sound cue (a game sound, never a spoken word): "Mmrrf... ARF!" from 1.2 s for 1.8 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| nto-A | Proud stance, chest out, head high and level, tail up | A bright gold-yellow tennis ball with a curved white seam gripped in her teeth, ball clearly visible in front of her muzzle | Proud and bright: brows level, big eyes open on the monster | Closed round the ball |
| nto-B | Guarding: crouched low, shoulders down, head low and tucked to her chest, weight on her hind paws | The same ball clamped in her teeth, hidden a little by her chest, fore paws spread to cover it | Eyes open on the monster, brows lowered a little | Closed round the ball |
| nto-C | The throw: head flicked up and forward, neck stretched, front half lifted | Empty mouth open just after the release, no ball in the picture | Eyes open and on the monster | Open wide |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game, not a bridge) | Her own run video carries her to the monster and home (0.5 s in, 0.5 s home) | 0.0 to 0.5 s, and 6.4 to 7.0 s |
| standing to nto-A | She turns her head down and back beside her far shoulder behind her body, comes back with the ball in her teeth and puffs up her chest | 0.5 to 1.8 s |
| nto-A to nto-B | She crouches low over the ball and tucks her head, guarding it | 2.0 to 3.2 s |
| nto-B to nto-C | She flicks her head up and forward and the ball leaves her mouth (hit 5.0 s) | 4.6 to 5.1 s |
| nto-C to standing | She closes her mouth, backs off and stands square | 5.6 to 6.4 s |

Props: **nto-prop-ball** (a painted gold-yellow tennis ball with a curved white seam, slightly fuzzy, whole, centred). After release the game draws the ball (nto-prop-ball) flying from her mouth to the monster at 5.0 s and the clip's copy of the ball is erased from that frame on (`--erase`, the colour is chosen when the move is prepped; Tom's eye E58 and CLAUDE.md 'A thing that leaves the hand is drawn by the game'). The buff steal is a game-drawn painted glow flying from the monster to her. nto-C has no ball so the erase is only the video's last frames. Skip: The old Battle 2 `tennis_ball_fetch` ball icon is retired. Staging: She runs in (contact). The ball is a game picture in the air, high above the monster's front, not on its body. TNB is not touched. Not Grace's squishy ball (NeeDoh): a gold tennis ball in a dog's mouth.

### Porch-Rail Perimeter Bark (ppb), Skill 4, 7.0 s

Nara patrols the porch railing like a guard: she trots the line barking at the monster, stops, plants her paws and delivers one huge bark. The monster slows and she settles into a counter-bite stance. Her line is the stranger-alert bark, a sound. Sound cue (a game sound, never a spoken word): ★ "Grrrr... ARF! ARF! ARF!" from 2.0 s for 2.6 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| ppb-A | Planted wide, front paws apart, head thrust forward and up, chest out | All four paws square, tail straight out | Intense but warm: brows level, big eyes open on the monster | Closed |
| ppb-Aopen | Same as ppb-A | Same | Same | Open wide, mid-bark |
| ppb-B | Counter-bite stance: weight on her haunches, head low and level, front paws spread a little, ready to spring | All four paws on the ground | Eyes open and locked on the monster, brows level | Closed, jaws set |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game, not a bridge) | Her own run video trots her along the game's rail line, back and forth (0.5 s out, 1.0 s each way) | 0.0 to 2.0 s |
| standing to ppb-A | She stops short and plants her paws wide, her head thrust up | 2.0 to 2.6 s |
| ppb-A to ppb-B | She drops from the big bark into a crouched, ready stance | 4.4 to 5.2 s |
| ppb-B to standing (free: played backward) | She straightens and stands square | 6.2 to 7.0 s |

Props: **ppb-prop-rail** (a painted wooden porch railing, white-painted top rail and balusters, a short length on a low base, three-quarter view, whole, centred), **ppb-prop-burst** (a painted jagged sound burst, pale yellow with a golden edge, no words, whole, centred). The game lays the rail picture on the open grass between the family and the monsters, along the ground line, from 0.0 s to 6.0 s, so she trots 'along the porch'; she barks over it at 3.0 s, the burst lands in front of the monster (a row hit, Clobber and Racket, -15% Speed) and the game sets her counter-bite stance. The last bridge plays the second one backward, free. Skip: The old Battle 2 `stranger_alert` code is retired. Staging: The rail stands on the open grass in the middle of the field and never in front of the family's legs. She moves only along it and never crosses TNB. Not Olivia's Rope Champ tripwire sweep (a rope): a dog barking over a rail.

### Stunt-Double Squirrel Intercept (ssi), Capstone, 10.0 s after the 1.5 s banner

A squirrel in a top hat and monocle (Chairman Cheeks, game-drawn) dashes past the monster. Nara flashes a HORSE STUNT DOUBLE lanyard and intercepts it with three tremendous pounces that pierce through any shield. The screen dims for the stunt and returns clean. Sound cue (a game sound, never a spoken word): ★ "ARF! ARF ARF! AROOOOO! ARF!" from 0.8 s for 4.2 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| ssi-A | Coiled to spring: chest to the ground, hind paws gathered under her, head up and level, eyes locked | All four paws on the ground, ready | Pure focus: brows level, big eyes open on the monster | Closed |
| ssi-Aopen | Same as ssi-A | Same | Same | Open wide, a hard bark |
| ssi-B | Pounce 1, in the air: body stretched long, fore paws forward and down, hind paws behind and lifted | No paw on the ground (aligned by the x-centre only) | Eyes open, bright | Open, excited |
| ssi-C | Touchdown skid: chest low to the ground, fore paws spread, head up, mid-slide | All four paws on the ground, dust implied only by the pose | Eyes open, bright | Closed |
| ssi-D | Triumph: standing tall on all four, chest out, head up, tail high | All four paws on the ground | Bright and proud: eyes open, a happy open face | Open, a big pant with the tongue out |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game, not a bridge) | Her own run video carries her between the three pounces (about 0.5 s each leg) | 1.5 to 6.0 s in short legs |
| standing to ssi-A | She drops into a coil | 0.3 to 1.0 s |
| ssi-A to ssi-B | She launches into the pounce (the three pounces play it again, free) | 1.8 to 2.4 s |
| ssi-B to ssi-C | She lands and skids | 2.4 to 3.0 s |
| ssi-C to ssi-D | She stands up proud from the skid | 7.0 to 8.2 s |
| ssi-D to standing | She lowers her head, stands square and calms | 9.0 to 10.0 s |

Props: **ssi-prop-cheeks** (a painted chubby grey squirrel in a tiny black top hat and a gold monocle, mid-dash side-on with its tail up, whole, centred), **ssi-prop-lanyard** (a painted lanyard and ID card, dark blue strap and a white card with the words HORSE STUNT DOUBLE in bold black capitals, spelled exactly, whole, centred), **ssi-prop-park** (a painted park lawn edge, a big oak trunk and a few fallen leaves, fills the whole canvas edge to edge, no words). Full-screen: the banner (Nara's bust) for 1.5 s, the battle dimmed behind the park backdrop, music and flashes. The game draws Cheeks dashing past the monster, flashes the lanyard over her chest at 1.0 s (she wears nothing in the keyframes) and pierces shields on the three hits. ssi-B repeats three times with the game turning her and moving her, free after the first. Skip: The old Battle 2 `squirrel_ult` code is retired. Staging: She runs between the pounces with her run video (contact). The squirrel stays on the open grass among the monsters, never in front of the family. Not Rose's, Olivia's or Grace's Capstones: a dog and a squirrel in a park.

## Picky Princess

Nara at the table: she is picky and she knows it. A kibble bowl, a plate, a velvet cushion and the eighth chair are her stage. This is the only Vibe with food. Six moves. 16 keyframes, 11 prop pictures, 19 paid bridges. Folder `art/raw/keyframes/nara-princess/`.

### Unimpressed Sniff (uns), Basic, 4.0 s

Nara sniffs at the monster, wrinkles her nose and turns her head away with her chin up: it is not up to her standards. The monster is Snubbed. Her line is a sniff and a small woof. Sound cue (a game sound, never a spoken word): ★ "Snff. Wuff!" from 1.2 s for 1.4 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| uns-A | Standing still, head extended forward and a little low, nose pointing at the monster | All four paws square | Curious: brows level, big eyes open on the monster, nostrils flared | Closed |
| uns-B | The snub: chin lifted, head turned away toward the screen's edge, neck long and chest out | All four paws square | Calm and plain: brows level, eyes open and looking off to the side | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to uns-A | Her head comes forward and her nose twitches | 0.3 to 1.1 s |
| uns-A to uns-B | The head lifts and turns away with the chin up (hit 2.2 s) | 1.8 to 2.5 s |
| uns-B to standing | The head comes back round and she stands square | 3.2 to 4.0 s |

Props: **uns-prop-snub** (a painted pale-pink and white curl, like a puff of disdain: a soft rounded cloud with three small stars of tilted sparkle, no words, whole, centred). The game draws the puff in front of the monster at 2.2 s, a light Racket; the monster is Snubbed. Nothing is held. Skip: The old Battle 2 `food_inspector` icon is retired. Staging: She plays at her spot and does not step forward. The turned head faces the screen's edge, not TNB. Not Olivia's Hot-Mic Question or Rose's Lamby: a dog's turned nose.

### Floor-Kibble Nose Shove (fkn), Skill 1, 5.0 s

Nara sniffs a bowl of plain kibble, wrinkles her nose and shoves it across the ground with her snout straight into the monster's shins. A debuff moves onto it. Her line is a whine, a sniff and a small woof. Sound cue (a game sound, never a spoken word): ★ "Whine... Snff. Wuff?" from 0.9 s for 1.8 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| fkn-A | Head lowered to the ground in front of her fore paws, nose pressed forward on a bowl that is not in the picture, hindquarters up a little | All four paws on the ground | Sniffing and unimpressed: brows level, eyes open and looking down, nostrils flared | Closed |
| fkn-B | The shove: neck stretched forward and low, nose driving forward, front paws stepping forward, head down | All four paws on the ground (fore paws forward) | Eyes open, brows lowered a little | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to fkn-A | She drops her head to the ground and sniffs | 0.3 to 1.2 s |
| fkn-A to fkn-B | Her nose shoves forward along the ground and the front half follows (hit 2.4 s) | 2.0 to 2.6 s |
| fkn-B to standing | She lifts her head and stands square, chin up | 3.6 to 4.6 s |

Props: **fkn-prop-bowl** (a painted round ceramic dog bowl in a warm cream with a pink paw-print band, filled with brown kibble, low three-quarter angle lying on the ground, whole, centred), **fkn-prop-kibble** (a painted scatter of a dozen brown kibble pieces spilling across the ground, low three-quarter angle, whole, centred). The game draws the bowl on the ground in front of her nose from 0.0 s (her keyframes never show it; her nose stops at its rim), slides it across the ground along the ground line into the monster's shins at 2.4 s and scatters the kibble in front of it. A debuff is moved onto the monster. Food is allowed here (Princess). Skip: The old Battle 2 `counter_surfer` icon is retired. Staging: At her spot. The bowl slides on the ground line between her and the monster and does not cross TNB. Not TNB's pizza or Deedee's Home Cook: a dog's kibble.

### Weaponized Puppy Eyes (wpe), Skill 2, 5.0 s

Nara sits and gazes at the monster with the biggest, wettest, most soulful eyes in the world. It cannot resist and loses its nerve. Her line is a whimper and a whine. Sound cue (a game sound, never a spoken word): ★ "Whimper. Whiiine? Wuff." from 0.8 s for 2.4 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| wpe-A | Standing square, head tilted to one side, chin tucked a little, a deep soulful look up at the monster | All four paws square | The puppy eyes: brows tipped up high in the middle, huge dark glossy eyes wide open (a thin line of white above the irises) looking up | Closed, a tiny whimper |
| wpe-Aopen | Same as wpe-A | Same | Same | Open a little, a soft whine |
| wpe-B | Lowered: head down, chin almost on the ground, front paws together in front of her, rear end up | Fore paws together, hind paws planted | Eyes up from under her brows, brows tipped up | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to wpe-A | Her head tilts and her chin tucks as the eyes go wide | 0.3 to 0.9 s |
| wpe-A to wpe-B | She drops her head and lowers her front half, looking up (hit 2.8 s) | 2.2 to 3.0 s |
| wpe-B to standing (free: played backward) | She lifts her head and stands square | 4.0 to 5.0 s |

Props: **wpe-prop-glint** (a painted soft glint: a bright white-gold four-point star with a halo, glossy, whole, centred). The game draws the glints over her eyes at 0.9 s, and a painted soft-light wash over the monster at 2.8 s as it loses its nerve (the stare is a debuff: -1 Composure). wpe-B to standing plays wpe-A to wpe-B backward, free. Skip: The old Battle 2 `puppy_eyes` icon is retired. Staging: She plays at her spot, close to her body; the stare faces the monster, not TNB. Not Rose's Lamby or Grace's cute poses: a dog's stare.

### "Only Off Your Plate" (oyp), Skill 3, 7.0 s

Nara sits up politely at the table's edge. A plate of warm table food is set beside her by an ally (game-drawn, high over everyone). She sniffs it, eats her fill, licks her lips and looks very pleased with herself. Her line is a happy snuffling and munching, as a game sound. Sound cue (a game sound, never a spoken word): "Snff snff. Mnf mnf. Mmf!" from 1.6 s for 3.0 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| oyp-A | Sitting politely upright on her haunches, front paws straight and flat in front of her, chin up, tail curled round her | Fore paws flat on the ground, hind paws tucked under her | Polite and hopeful: brows tipped up a little, big brown eyes open and looking up | Closed |
| oyp-B | Eating: head lowered to the ground level of her fore paws, neck down, body leaning forward on her haunches | Both fore paws flat on the ground, head down beside them | Eyes open and happy, brows relaxed | Closed, chewing |
| oyp-C | Licking her lips: sitting tall again, chin up, tongue curled over her nose | Fore paws flat | Contented and pleased: eyes open and bright | Open, tongue out over her nose |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to oyp-A | She sits down politely on her haunches and looks up | 0.3 to 1.2 s |
| oyp-A to oyp-B | Her head dips down to the plate and she eats (hit 4.0 s) | 2.4 to 3.4 s |
| oyp-B to oyp-C | Her head comes up and her tongue licks round her nose | 5.0 to 5.8 s |
| oyp-C to standing | She stands up and shakes out her ears | 6.2 to 7.0 s |

Props: **oyp-prop-plate** (a painted white dinner plate with warm sliced roast chicken, a spoonful of mashed potato and green beans, low three-quarter angle lying on the ground, whole, centred), **oyp-prop-steam** (a painted soft curl of steam, white-grey, translucent, whole, centred). The game draws the plate dropping in a high arc over everyone's heads onto the grass beside her at 1.2 s (the plate is never handed to her), a painted steam curl over it, and it is gone when she finishes. The ally shares warm table food: a game-drawn glow flies from the plate to the ally (the buff). Food is allowed here (Princess). Skip: The old Battle 2 `counter_surfer` icon is retired. Staging: She sits at her spot; the plate lands on the grass beside her (on her far side, between her and TNB), low and flat, and does not cover his legs. Not TNB's pizza or Deedee's Home Cook: a dog sharing a plate.

### Velvet-Cushion Claim (vcc), Skill 4, 7.0 s

Nara hops onto the best velvet cushion in the room, circles it three times and curls up with a long happy sigh, looking very pleased with herself. The whole party feels cosier. Her line is a long contented sigh, a sound. Sound cue (a game sound, never a spoken word): "Hhhhhf... mmm." from 4.6 s for 1.6 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| vcc-A | The circle: body curved into a tight C, hind paws and fore paws turning, head bent round toward her tail, treading | All four paws on the ground, one fore paw lifted | Busy and absorbed: eyes open, brows relaxed | Closed |
| vcc-B | Curled up asleep: lying on her belly in a tight ring, nose tucked into her tail, chin resting on her hind paws | All four paws tucked under her | Eyes shut, a peaceful face | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to vcc-A | She hops up and starts to circle and tread | 0.8 to 2.0 s |
| vcc-A to vcc-B | She finishes the third circle and sinks down into a curl | 3.4 to 4.6 s |
| vcc-B to standing | She wakes, stretches and stands up | 6.0 to 7.0 s |

Props: **vcc-prop-cushion** (a painted velvet cushion, deep plum with gold tassels at the corners, lying flat on the ground in the floor's perspective at a low three-quarter angle, big enough for a 40 lb dog to curl on, whole, centred), **vcc-prop-glow** (a painted soft warm glow, gold and rose, a wide round cloud of light, whole, centred). The game draws the cushion landing flat on the grass under her spot at 0.4 s (a soft thing dropped from above, not in her keyframes) and lifts her by its thickness while she is on it. The party buff is the warm glow drawn over the family at 4.6 s. vcc-A and vcc-B stay at row 1097 (the cushion sits under her). Skip: The old Battle 2 `shake` icon is retired. Staging: She plays at her spot. The cushion is under her and low, so it never covers the family's legs. Not Rose's Lamby blankets or Deedee's blankets: a dog's velvet cushion.

### Eighth-Chair Pie-Crust Decree (epd), Capstone, 10.0 s after the 1.5 s banner

At the family table there is always an eighth chair, and it is Nara's. She rears up, paws on the seat, and barks a decree: nobody eats until she has Deedee's pie crust. The dimmed screen shows a golden pie crust and a crown over her chair, then returns clean. Her line is a long whine ending in a proud howl and two barks. Sound cue (a game sound, never a spoken word): ★ "Whine... Snff snff. AROOOOO! ARF! ARF!" from 0.8 s for 4.2 s.

| File | Pose | Paws and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| epd-A | Reared up: hind paws on the ground, front paws up and resting flat on a ledge at about 45% of her height (row 750), chest out, head up | Both fore paws resting on a seat that the game draws behind them; they never go above her head | Imperious and warm: brows level, big eyes open on the monster, chin up | Closed |
| epd-Aopen | Same as epd-A | Same | Same | Open wide in a proud bark |
| epd-B | Regal sit: sitting tall on her haunches, back straight, chin raised, chest out | Fore paws flat and together, tail curled round her | Proud and bright: eyes open, a calm warm face | Closed |
| epd-C | Happy play-bow: front half down, chest low, rear up, tail high | Fore paws stretched forward, hind paws planted | Eyes open and bright | Open, a big pant |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to epd-A | She rears up and plants her front paws on the seat | 0.3 to 1.2 s |
| epd-A to epd-B | She drops back down and settles into a regal sit | 4.8 to 5.8 s |
| epd-B to epd-C | She breaks into a happy play-bow (hit 7.5 s) | 7.0 to 7.8 s |
| epd-C to standing | She stands up and calms down | 9.0 to 10.0 s |

Props: **epd-prop-chair** (a painted wooden dining chair with a plush rose-pink seat cushion, side-on with a slight three-quarter turn, whole, centred), **epd-prop-pie** (a painted golden-brown pie crust on a white plate, a lattice top with a little steam, low three-quarter angle, whole, centred), **epd-prop-crown** (a painted small gold crown with red jewels, whole, centred). Full-screen: the banner (Nara's bust) for 1.5 s, the battle dimmed, music and flashes. The game draws the chair behind her from 0.0 s so her front paws rest on its seat at row 750 in epd-A, drops the crown over the chair at 1.0 s and slides the pie in at 7.5 s, then returns. Food is allowed here (Princess). Skip: The old Battle 2 `pack_ult` code is retired. Staging: She plays at her spot; the chair stands behind her far side, never in front of the family's legs. The crown is above her head, clear of TNB. Not Deedee's Home Cook or Rose's Lamby Capstone: a dog's own chair and pie crust.

## Nara's new sound cues and lines

Nara never speaks a word: her lines are barks, whines, sniffs and growls that the game makes as sound effects (the voice index marks every `battle|nara` line as a generated sound). Every cue below is a sound, not a spoken word. Her old canon lines with real words in them (Up, Ball, Zoom, Mine, Shake shake, Don't go, SQUIRREL, Oops, Chomp) are not used.

| Move | Cue | Start, length | Source |
| --- | --- | --- | --- |
| Startled Water-Bowl Flip | "Arf! Arf!" | 1.9 s, 0.7 s | ★ Nara's own line (`jump_up` in data/lines.js, word for word: two short barks as the head whips) |
| Clingy Shin-Lean | "Awoo... ruff!" | 1.3 s, 1.5 s | ★ Nara's own line (`not_leaving` in data/lines.js, word for word, a long whine ending in a soft woof) |
| Jittery Shake-It-Off | "Brr-ruff!" | 1.0 s, 0.9 s | ★ Nara's own line (`shake_everyone` in data/lines.js, word for word) |
| Vacuum-Cleaner Bolt! | "Arf arf arf arf!" | 0.9 s, 1.3 s | ★ Nara's own line (`tennis_ball_fetch` in data/lines.js, word for word, four fast barks (the other Battle 2 lines for this move are not used)) |
| Doorbell Panic Bark | "Grrrr... ARF! ARF! ARF!" | 1.0 s, 2.6 s | ★ Nara's own line (`stranger_alert` in data/lines.js, word for word; a low growl, then three loud barks) |
| "Don't Leave Me!" Meltdown | "Awoooo! AWOOOOOO! Arf arf arf!" | 1.0 s, 4.6 s | ★ Nara's own line (`dont_leave_me` in data/lines.js, word for word; a long howl, a longer howl, three barks) |
| Grip-Chicken Snap | "Grr-rrf!" | 1.0 s, 0.7 s | Draft: A short growl and a sharp snap as a game sound, no spoken word (draft, Tom to approve) |
| Backyard Squirrel Lunge | "Arf arf arf arf!" | 0.8 s, 1.2 s | ★ Nara's own line (`tennis_ball_fetch` in data/lines.js, word for word (the old `squirrel` line has the word SQUIRREL and is not used)) |
| Relentless Tug-of-War | "Grrr-rrr! Hff!" | 1.3 s, 1.6 s | Draft: A growling tug and a puffed breath as a game sound, no spoken word (the old line has the word Mine and is not used; draft, Tom to approve) |
| "No Take, Only Throw!" | "Mmrrf... ARF!" | 1.2 s, 1.8 s | Draft: A muffled growl around the ball, then one clear bark as the ball flies (draft, Tom to approve) |
| Porch-Rail Perimeter Bark | "Grrrr... ARF! ARF! ARF!" | 2.0 s, 2.6 s | ★ Nara's own line (`stranger_alert` in data/lines.js, word for word (the old Battle 2 line for this move is the same)) |
| Stunt-Double Squirrel Intercept | "ARF! ARF ARF! AROOOOO! ARF!" | 0.8 s, 4.2 s | ★ Nara's own line (`squirrel_ult` in data/lines.js, word for word) |
| Unimpressed Sniff | "Snff. Wuff!" | 1.2 s, 1.4 s | ★ Nara's own line (`food_inspector` in data/lines.js, word for word) |
| Floor-Kibble Nose Shove | "Whine... Snff. Wuff?" | 0.9 s, 1.8 s | ★ Nara's own line (`just_one_bite` in data/lines.js, word for word) |
| Weaponized Puppy Eyes | "Whimper. Whiiine? Wuff." | 0.8 s, 2.4 s | ★ Nara's own line (`puppy_eyes` in data/lines.js, word for word) |
| "Only Off Your Plate" | "Snff snff. Mnf mnf. Mmf!" | 1.6 s, 3.0 s | Draft: Eager sniffing, munching and a happy sound as a game sound, no spoken word (the old line has the word Chomp and is not used; draft, Tom to approve) |
| Velvet-Cushion Claim | "Hhhhhf... mmm." | 4.6 s, 1.6 s | Draft: A long contented sigh as a game sound, no spoken word (draft, Tom to approve) |
| Eighth-Chair Pie-Crust Decree | "Whine... Snff snff. AROOOOO! ARF! ARF!" | 0.8 s, 4.2 s | ★ Nara's own line (`pack_ult` in data/lines.js, word for word) |

A draft cue goes into the game only after Tom approves it, wired to its move in the same change (no unused voice). The ★ lines are already in the game word for word; their lengths above are estimates until the take is measured. Her other canon lines (`join`, `greet`, `hurt`, `low`, `ko`, `win` and the Tombo lines) belong to standard moments and are not used here.

## After delivery

Once a move's zip is in the chat, Claude takes the move the rest of the way (the Delivery steps above). Tom's next look is the raw bridges of that move, then the Vibe's reel in the game.
