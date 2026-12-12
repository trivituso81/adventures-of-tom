# Deedee keyframe brief

Dec 10, 2026 · for Tom Rivituso · repo copy: `claude/studio/deedee-keyframe-brief.md`

## What this brief is for

This brief lists every keyframe and prop picture needed for all three of Deedee's battle Vibes: Neat Freak (6 moves), Registered Nut (6 moves) and Home Cook (6 moves). Gemini paints them one move at a time; Claude turns them into the animation. None of Deedee's 18 moves plays a clip Tom made himself, so all 18 are briefed. Four moves still play old generated videos (Windex Spritz, Wet-Floor Hazard, the Vacuum Ram and the Power-Washer Capstone); this set retires them, it does not patch them.

**The game.** The Adventures of Tom is a phone RPG starring Tom's real family, painted in a realistic caricature style: an oversized head, a slim body, soft shading and warm light from the upper left. Deedee is Tom's mother: 5 ft 5, a retired registered nurse of forty years (Tom calls her a "registered nut"), a neat freak, a baker of apple muffins, the host of Sunday dinner, fond of a glass of wine now and then. Kind, loving and firm, with a Long Island accent. She calls Grace and Rose "girls" and says "to the moon and back".

**How a battle move is built.** A move is a short timeline, 4 to 10 seconds long:

1. **Keyframes:** still pictures of Deedee in each key pose of the move. These are what this brief asks for.
2. **Bridges:** a video model animates between two keyframes. The first and last frame of each bridge video are the two keyframes, exactly. Each bridge is one action, about 0.92 s as made, then sped up or slowed in the game (never faster than about 4 times). A bridge can also be played backward for free.
3. **What the game draws:** anything that leaves Deedee's hands or is not part of her body: a spray of mist, water, smoke, a bandage, little cups, blankets, a moon, a dinner table, words, bursts, glows. The game draws these over the video from separate prop pictures. They never appear in a keyframe except while held.
4. **Mouths:** when Deedee speaks in a held pose, the game swaps two pictures of that pose, mouth closed and mouth open. The open picture differs from the closed one at the mouth only.
5. **Travel:** when Deedee runs to a monster, the game carries her with her own run video. Every keyframe stays on the anchor's spot; a bridge never travels.

**How to read a move entry.** Each move has:

- the story in one line, its length and its spoken line with its start time and length (★ marks Deedee's own line from the game, word for word; every other line is a draft until Tom approves it);
- a table of keyframes, each with a file name, the pose, the hands and prop, the face and the mouth;
- a table of bridges: which keyframe to which, the one action, and when it shows on screen;
- the prop pictures to paint separately, and what already exists and is skipped;
- staging constraints and earlier notes, so the new keyframes avoid known problems.

**Standing** means Deedee's own standing pose, the anchor below. Every Deedee move starts and ends on it, empty-handed: every held prop comes out from behind her back in the first bridge and goes back behind her back in the last one (one small prop comes out of her trouser pocket instead, see the rules).

## Kept and briefed: the split

Kept (a clip Tom made himself, `art/raw/clips/own-deedee-*.mp4`, wired in a move's assembly): **none.** Tom's own Deedee videos are her standard poses only (idle, run, hit, dodge, knocked out, victory); no move file of hers has an assembly. All 18 moves are briefed here.

| Vibe | Slot | Move (id) | Code | Plays today |
| --- | --- | --- | --- | --- |
| Neat Freak | Basic | Windex Spritz (`windex_spritz`) | wsp | Old WAN video `deedee_windex`, retired by this set |
| Neat Freak | Skill 1 | Twisted-Towel Laundry Snap (`twisted_towel_laundry_snap`) | tls | Nothing of its own (new in spec v12.1) |
| Neat Freak | Skill 2 | Wet-Floor Hazard (`wet_floor_hazard`) | wfh | Old WAN video `deedee_wetfloor`, retired by this set |
| Neat Freak | Skill 3 | Toilet-Brush Bleach Blitz (`toilet_brush_bleach_blitz`) | tbb | Nothing of its own (new in spec v12.1) |
| Neat Freak | Skill 4 | "Lift Your Feet!" Vacuum Ram (`hand_me_my_glasses_scrub`) | lyf | Old WAN scrub video `deedee_scrub`, retired by this set |
| Neat Freak | Capstone | Power-Washer Suds Tsunami (`fifty_year_dust_tsunami`) | pws | Old art-factory draft `pf_deedee_nf_cap`, retired by this set |
| Registered Nut | Basic | "Little Pinch!" Syringe Poke (`little_pinch_syringe_poke`) | lps | Her stand-in strike video |
| Registered Nut | Skill 1 | Deedee Makes It Better (`deedee_makes_it_better`) | dmb | Her stand-in give video |
| Registered Nut | Skill 2 | Alcohol-Swab Wipe (`alcohol_swab_wipe`) | asw | Nothing of its own (new in spec v12.1) |
| Registered Nut | Skill 3 | Cherry-Cup Liquid Medicine (`cherry_cup_liquid_medicine`) | ccm | Nothing of its own (new in spec v12.1) |
| Registered Nut | Skill 4 | Warm-Blanket Triage Ward (`bring_a_jacket_ward`) | wbt | Her stand-in give video |
| Registered Nut | Capstone | To the Moon & Back (`to_the_moon_and_back`) | tmb | Her stand-in give video |
| Home Cook | Basic | Wooden-Spoon Taste Test (`wooden_spoon_taste_test`) | wst | Her stand-in strike video |
| Home Cook | Skill 1 | Tupperware Leftover Pack (`tupperware_leftover_pack`) | tlp | Nothing of its own (new in spec v12.1) |
| Home Cook | Skill 2 | Warm Apple Muffins (`warm_apple_muffins`) | wam | Her stand-in give video |
| Home Cook | Skill 3 | Wine O'Clock Pour (`wine_o_clock_pour`) | wop | Her stand-in cast video |
| Home Cook | Skill 4 | Broiled-Until-Certain Salmon (`broiled_until_certain_salmon`) | bcs | Nothing of its own (new in spec v12.1) |
| Home Cook | Capstone | Full-House Sunday Dinner (`full_house_sunday_dinner`) | fsd | Her stand-in cast video |

No code clashes with Grace's (bbp, nsp, smb, csp, bbu, gss, gbf, sst, ovs, scb, bgt, mpm, jhc, fse, hip, srb, gsp, tte), Rose's (gbp, phc, bst, fil, njb, rst, bas) or Tom's studio codes (ct, cc, sg, ho, kc, ss, spb, pdw, ptb, hdb, tts).

## Deedee character lock

**The anchor.** `art/raw/stage/studio-deedee-idle-grey.png` in `trivituso81/adventures-of-tom` (branch `main`). Public link to attach to Gemini: https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-deedee-idle-grey.png

It is the first frame of her battle idle video (`art/raw/clips/own-deedee-idle-t1.mp4`, the idle the game plays), keyed from magenta onto flat #808080 by `tools/clip-bake/grace_anchor.py` with nothing moved or scaled, so every keyframe made from it lines up with her idle exactly. The tool reproduces the file byte for byte. `piccheck --feet 1097` PASS (no ghost shapes, flat border, feet row).

| Measure (720 x 1280 canvas) | Value |
| --- | --- |
| Canvas | 720 x 1280 PNG, flat #808080 to every edge |
| Feet row (lowest shoe sole) | y 1097 |
| Top (top of her hair) | y 336 |
| Figure height | 762 px |
| Feet x-centre (the two shoes) | x 359.5 (shoes span x 248 to 471) |
| Figure x-centre (widest extent) | x 359.5 (figure spans x 238 to 481) |
| Head (top of hair to chin) | about 0.3 of her height (chin near y 565) |

**Body and face.** A woman in her seventies in the game's caricature proportions: a big head (about 0.3 of her height), a slim body, slim bare arms. Warm brown eyes with dark lashes, light brown brows, soft laugh lines at the corners of her eyes and a few fine lines on her forehead, rosy cheeks, a small rounded nose, a small warm closed-lip smile. A chin-length straight bob of light brown hair with golden highlights, side part, the hair tucked behind her near ear. A small silver hoop earring on her near ear; her far ear is hidden under her hair. She stands relaxed, feet a little apart, both arms hanging loose at her sides with the hands softly curled, three-quarter view facing the viewer's left, chin a little up.

**Default outfit (every frame of every Vibe).**

| Item | Lock |
| --- | --- |
| Top | Sleeveless rust-red top with a small notched V neckline and a scattered tiny dark speckle print, loose and untucked |
| Bottom | Light sand-beige straight trousers with slant front pockets on both hips, the hems turned up once at the ankle |
| Shoes | White canvas slip-on sneakers with white soles |
| Jewellery | Three thin layered gold necklaces at her collarbone; a small silver hoop earring on the near ear |
| Never | No apron, no scrubs, no cardigan, no reading glasses, no watch, no bracelet, no ring, no logos, no words |

**The near-hand marker.** Deedee wears nothing on either wrist or hand (no watch, bracelet or ring), so she has no mark like Tom's watch or Grace's bangles. The clearest near-side mark is her **silver hoop earring**: it shows on her near ear and her far ear is hidden under her hair. The sheets call the near hand (the one on the picture's right, closest to the viewer) the **earring-side hand**, and the other one the **far hand**. Every keyframe says what both hands do. A prompt names the hand by the earring side, never by left or right. (Write "the hand on the side of her hoop earring", never "the earring hand": a model may put an earring in it.)

## Per-Vibe outfit locks

| Vibe | Anchor | Why |
| --- | --- | --- |
| Neat Freak | Base anchor `studio-deedee-idle-grey.png`. No Vibe anchor. | The cleaning tools are the costume. |
| Registered Nut | Base anchor `studio-deedee-idle-grey.png`. No Vibe anchor. | The nurse's things are the costume; no scrubs. |
| Home Cook | Base anchor `studio-deedee-idle-grey.png`. No Vibe anchor. | The food is the costume; no apron. |

Decision (Claude's): no Vibe outfits for Deedee. Every move starts and ends on her battle idle video, which is in the rust top and sand trousers; scrubs or an apron would change her clothes on screen at both ends of every move (Star Baker has exactly this open problem: his apron has no idle video). If a Vibe outfit is wanted later, it needs a new empty-handed anchor `<vibe>-idle.png` AND a matching idle video first.

## Rules for every keyframe

Every keyframe is an edit of Deedee's anchor: same canvas, same size, same spot, same look. The video model treats the first and last pictures as fixed, so any drift between keyframes becomes a jump on screen.

| Rule | Detail |
| --- | --- |
| Canvas | 720 x 1280 pixels (portrait 9:16), PNG. A JPEG or a bigger 9:16 picture is fine: Claude converts it. |
| Background | Flat solid grey #808080 to every edge. No floor, no shadow, no gradient, no vignette. |
| Start from the anchor | Edit `studio-deedee-idle-grey.png`. Keep her face, head size, body proportions, hair, earring, necklaces, outfit and drawing style exactly. Change only what the pose needs. |
| Same size and spot | Her lowest foot stays on row 1097, she stays 762 px tall and centred on the same x (feet x-centre 359.5). A crouch, a lean or a lunge bends the body; it never shrinks or moves the figure. |
| Whole body | Head to shoes in frame with a clear margin. Nothing cropped, including a long handle, a hose or a held tray. |
| Facing | She faces the viewer's left in three-quarter view, toward the monsters, as in the anchor. Never turn her to face right. |
| Outfit | The default outfit in every frame (table above), earring and necklaces included. |
| Arms | No arms raised above her head: her head is a third of her height, so a hand above it looks wrong. Every reach, toast and ring stays at shoulder height or lower. |
| Props | At most one held prop per keyframe, clearly separate from the body, held the same way in every keyframe of the move. A prop is the real object at a size an adult holds and uses the real way, a little oversized at most. Its working part (the spray nozzle, the syringe's needle, the tray's cups, the tin's muffins) faces the viewer and the monsters. |
| Where a prop comes from | Every held prop comes out from behind her back in the first bridge and is big enough to have been hidden there. Tom's blowtorch, pot lid and sheet pan, and Grace's bao bun, came out from behind the back first time; Grace's small NeeDoh and mochi balls fell into the picture from above three times (`claude/studio/nsp-tries.md`). The one small prop here (the alcohol swab, asw) comes out of her near trouser pocket instead. If an entrance still misses twice the same way, the game covers it with a 0.1 s flash and the move starts on keyframe A (Tom's choice for Grace's smb). |
| Faces | Eyes open unless the entry says shut. Clear, warm faces in the painted look, the way a real grandmother makes the face: never cartoonish, manic, scary or smug, never half-closed eyes. A surprised face is subtle: brows up a little, eyes a little wider. |
| Mouth | Nothing held in front of her mouth or chin while she speaks. |
| Mouth pairs | Where an entry lists a talk picture (for example lps-A and lps-Aopen), the open one is a mouth-only edit: every pixel outside the mouth and jaw identical to the closed one. Claude composites it either way. |
| Never in a keyframe | Motion lines, blur, sparkles, steam, smoke, mist, water in the air, glows, words, a second copy of a prop, the thing she sends once it leaves the hand, any other person, any floor or setting. |

**Prop pictures** (the things the game draws) follow the same canvas and grey background: one object per file, centred, whole, painted in the same warm painted style as Deedee, never a pencil sketch or flat cartoon. The object fills most of the canvas; the game scales it. Label art is original, never a copied brand label. A thing the game lays on the ground (a wet shine, suds, a baking dish, a dinner table) is painted lying in the floor's perspective, seen from a low three-quarter angle. A painted sign's words are spelled exactly as the entry writes them.

## Staging constraints for Deedee (from the real fight)

Measured with `node tools/b3_lineup_test.js --table` (engine/b3-book.js, the default party Grace, Tom, Rose, Deedee).

| Constraint | What it means for her keyframes |
| --- | --- |
| Her place in the line | Deedee stands fourth and last in the slanted line: the nearest to the viewer and the farthest from the monsters (centre x 877, feet at row 512 at 951 x 648). Nobody stands in front of her and she is drawn over everyone; 100% of her shows. |
| Her size | About 211 px tall at the iPhone Duo size (951 x 648); Rose is 130 px, Tom 231 px. A held prop must read at that size: a little oversized, a clear shape and colour. |
| Rose is right behind her far side | Rose stands just behind Deedee's far side (Rose's box ends where Deedee's begins) and Rose's head is at Deedee's chest and shoulder height. Anything Deedee holds out on her far side at chest height covers Rose's face. Far-side reach goes low (waist height or below, clear of Rose's face) or briefly at shoulder height and up (just above Rose's head); never a long hold at chest height on her far side. |
| Her near side is the screen's edge | Only about 36 px of screen lie beyond her near side. Anything at reach on her near side is cut off by the edge of the screen. Near-side hands stay close to her body. |
| Things sent to the family | A thing she sends to a family member (the bandage, the cherry cups, the blankets, the leftovers, the muffin steam) is game-drawn and travels in a high arc above everyone's heads, clear of Tom's head. She never reaches toward the family. |
| No touching | Two family members never touch. Nothing is handed from hand to hand. |
| Running in | Six moves (wsp, tls, lyf, lps, asw, wst: the three Basics, the snap, the ram and the swab) need contact, so the game runs her to the monster with her own run video (0.45 s in, 0.38 s home) and plays the keyframes there. Every other move plays at her spot and stays there (no step forward). |
| Nothing on a monster's body | A monster's head moves inside its video, so a spray, a splash, smoke or a slip lands in front of it or on the ground line at its feet, never stuck on it. A touch (a poke, a wipe, a smack) is a moment of contact, never left on it. |
| No arms over her head | See the rules above. |
| Food only in Home Cook | Only wst, tlp, wam, wop, bcs and fsd hold food or drink. Neat Freak holds cleaning tools; Registered Nut holds nurse's things (the cherry medicine is medicine, not food). |
| One figure size | Every keyframe keeps the anchor's 762 px height. |
| Real things, used the real way | A spray bottle sprays from the nozzle, a mop mops the floor, a syringe is tapped and pressed, a wine glass is held by the stem (Tom's eye E66 to E68). |
| Write what should be seen | Name brows, eyes and mouth plainly; never a novelist's hint, and never "squint" or "smug" (Tom's eye E55, E76). |
| An attack reads as an attack | Eyes on the monster, the body going toward it, a held hit pose. |
| No overlap with Tom's, Grace's or Rose's moves | Checked in each entry. The family already has three "pop it straight up to a family member" moves (Grace's NeeDoh, Rose's Backup Lamby, and Grace's golden squishy's light), so Deedee sends things another way: blown off her palm, flipped over her shoulder, bounced off a tray, flipped up from her waist, or as steam. |

## Delivery

| What | Where and how |
| --- | --- |
| Make | In Gemini, one move at a time: attach `studio-deedee-idle-grey.png` and this brief, ask for that move's keyframes and props by file name. |
| Send | Zip the approved pictures of one move and attach the zip to Claude in the chat with "Keyframes for <move code> attached" (for example "Keyframes for lps attached"). No github.com upload. |
| Names in the zip | `<move code>-<frame>.png` (or .jpeg), for example `lps-A.png`, `lps-Aopen.png`; props `<move code>-prop-<thing>.png`, for example `lps-prop-pinch.png`. |
| Neat Freak folder | `art/raw/keyframes/deedee-neat-freak/` |
| Registered Nut folder | `art/raw/keyframes/deedee-registered-nut/` |
| Home Cook folder | `art/raw/keyframes/deedee-home-cook/` |
| Keeping an old picture | Say so instead of sending it again. |

What Claude does with the zip (free, no spend):

1. **Resize:** every picture to 720 x 1280 PNG (box filter).
2. **Background:** the grey connected to the border, within 14 levels of #808080, snapped to exactly #808080.
3. **Auto-shift:** each figure keyframe is aligned to the anchor (feet row 1097, feet x-centre 359.5) by up to plus or minus 6 px on #808080. A picture more than 6 px off goes back to Tom with the measurement; nothing is redrawn. A wide stance, a lunge, a crouch or a one-foot pose aligns its feet row only.
4. **Mouth-only composite:** every `*open` picture is lined up to its closed twin on the upper face, then only its mouth and jaw are pasted onto the closed picture (hard outer edge, 4 px feather inside); every other pixel is identical to the closed picture, and the script asserts it.
5. **Props:** resized and background-snapped only. A painted sign's words are read letter by letter.
6. **Check:** `python3 -I tools/polish/piccheck.py --anchor art/raw/stage/studio-deedee-idle-grey.png --feet 1097` on each figure (no ghost shapes, flat background, feet row) and a look at the whole set side by side. A picture that fails goes back to Tom with the reason; nothing is fixed by guessing. Record: `claude/studio/<code>-keyframes-prep.md`.
7. **Commit** the prepped PNGs to the Vibe's folder.

Then the paid steps, each quoted before any spend:

1. **Quote:** Claude writes `claude/studio/<code>-bridges.json` and a plan with each bridge's first frame, last frame, motion prompt and on-screen time, prices it with fal's estimate (H3 Max at 768P bills $0.0736 for a 0.92 s bridge, as measured on Grace's bbp and nsp), says the total in the chat and waits for Tom's OK.
2. **Bridges:** one pass per bridge on fal `minimax/h3-max/image-to-video`, 768P, seed 1, prompt expansion off, first and last frame locked to the two keyframes, physical motion words only (no left or right, no feelings). Every paid request is logged in `claude/studio/fal-spend.json`; Claude alerts Tom when one move passes $2.
3. **Tom's QA:** the raw bridges go to Tom before anything else is paid. A failed bridge gets one retry that changes only the prompt, quoted again; two misses the same way is a stop, and Tom supplies an extra keyframe instead.
4. **Cut-out:** a Bria matte of each bridge Tom passed (about $0.13 each), then the frames are picked and baked.
5. **Wire and test:** the move file is written from the timings below with the props, line and game-drawn effects; a test is added; the move is recorded in real fights at the iPhone Duo size (951 x 648) and scored by a separate critic.
6. **Reel:** BATTLE LAB, SOLO, Deedee, then REEL plays every finished move of the Vibe in a row.

Rough cost: 57 paid bridges at $0.0736, plus a Bria cut-out each at about $0.13, so about $0.20 a bridge and about $11.60 for all 18 moves, plus any retries. Repeated actions (spritzes, swishes, scrubs, rams, wipes, rings, swirls, flaps and every way back) reuse one bridge played forward and back for free.

## Master move table

| Vibe | Move | Code | Slot | Length |
| --- | --- | --- | --- | --- |
| Neat Freak | Windex Spritz | wsp | Basic | 4.0 s |
| Neat Freak | Twisted-Towel Laundry Snap | tls | Skill 1 | 5.0 s |
| Neat Freak | Wet-Floor Hazard | wfh | Skill 2 | 5.0 s |
| Neat Freak | Toilet-Brush Bleach Blitz | tbb | Skill 3 | 7.0 s |
| Neat Freak | "Lift Your Feet!" Vacuum Ram | lyf | Skill 4 | 7.0 s |
| Neat Freak | Power-Washer Suds Tsunami | pws | Capstone | 10.0 s after the 1.5 s banner |
| Registered Nut | "Little Pinch!" Syringe Poke | lps | Basic | 4.0 s |
| Registered Nut | Deedee Makes It Better | dmb | Skill 1 | 5.0 s |
| Registered Nut | Alcohol-Swab Wipe | asw | Skill 2 | 5.0 s |
| Registered Nut | Cherry-Cup Liquid Medicine | ccm | Skill 3 | 7.0 s |
| Registered Nut | Warm-Blanket Triage Ward | wbt | Skill 4 | 7.0 s |
| Registered Nut | To the Moon & Back | tmb | Capstone | 10.0 s after the 1.5 s banner |
| Home Cook | Wooden-Spoon Taste Test | wst | Basic | 4.0 s |
| Home Cook | Tupperware Leftover Pack | tlp | Skill 1 | 5.0 s |
| Home Cook | Warm Apple Muffins | wam | Skill 2 | 5.0 s |
| Home Cook | Wine O'Clock Pour | wop | Skill 3 | 7.0 s |
| Home Cook | Broiled-Until-Certain Salmon | bcs | Skill 4 | 7.0 s |
| Home Cook | Full-House Sunday Dinner | fsd | Capstone | 10.0 s after the 1.5 s banner |

The slot lengths: Basic 4.0 s, Skills 1 and 2 5.0 s, Skills 3 and 4 7.0 s, Capstone 10.0 s after the 1.5 s banner. The game already makes every Capstone's banner from Deedee's bust (`art/stage/deedee-bust.webp`); its 10 seconds start after the banner.

Totals: 68 keyframes and 33 prop pictures (Neat Freak 24 and 12, Registered Nut 20 and 9, Home Cook 24 and 12), and 57 paid bridges (Neat Freak 20, Registered Nut 18, Home Cook 19).

Where to start: Registered Nut is the Vibe Deedee starts the game with (chapter 1; Neat Freak opens at chapter 5), and its Basic "Little Pinch!" Syringe Poke (lps) needs only three pictures and two paid bridges.

## Neat Freak

Deedee who just mopped: every tool is a real household cleaning tool, used the real way, and every move leaves something spotless. No food. Six moves, 24 keyframes, 12 prop pictures.

### Windex Spritz (wsp), Basic, 4.0 s

Deedee runs up to the monster, spots a smudge on it, tells it to hold still and spritzes it twice with glass cleaner, then runs home. Line ★ "Hold still! You've got a smudge!" from 0.9 s for 1.4 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| wsp-A | Standing, leaning a little toward the monster | Far hand holds a spray bottle of blue glass cleaner at chest height, nozzle toward the monster, index finger on the trigger (a clear plastic bottle of bright blue liquid with a white trigger sprayer, a little bigger than a real one, a plain original label); earring-side hand on her hip | Firm and focused: brows down a little, eyes open on the monster, lips pressed in a firm line | Closed |
| wsp-Aopen | Same as wsp-A | Same | Same | Open |
| wsp-B | The spritz, leaning toward the monster | Far arm pushed straight out at shoulder height, the bottle aimed at the monster, index finger squeezing the trigger; earring-side hand on her hip | Satisfied: brows level, eyes open on the monster, a small firm smile | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to wsp-A | The far hand brings the spray bottle out from behind her back and aims it at the monster as the earring-side hand goes to her hip | 0.45 to 0.9 s (after her run video brings her to the monster, 0.0 to 0.45 s) |
| wsp-A to wsp-B | The far arm pushes the bottle forward and the finger squeezes the trigger (first spritz 2.6 s) | 2.35 to 2.6 s |
| wsp-A to wsp-B, played backward, then forward again | The arm pulls back, then pushes forward for a second spritz (3.1 s) | 2.6 to 3.1 s |
| wsp-A to standing (bridge 1 played backward) | The bottle goes behind her back and her arms hang down | 3.1 to 3.62 s (then her run video takes her home, 3.62 to 4.0 s) |

Prop: **wsp-prop-mist** (a painted cone of fine blue glass-cleaner mist and droplets, side view). The game puts it at the nozzle and on the monster's face on each spritz; the first one is the hit (2.6 s, a punch and the painted mist in front of the monster's face, Windexed); the second is mist only. Skip: her run video exists. The old WAN video `deedee_windex` is retired by this move. Staging: the line is said in the aiming pose, before the spritz; the bottle is one held prop and stays in her hand.

### Twisted-Towel Laundry Snap (tls), Skill 1, 5.0 s

Deedee runs up with a bath towel twisted into a rope and snaps it at the monster like a locker-room towel flick: a speed buff comes off and the monster slows down. Line (draft): "Towels go in the HAMPER!" from 1.0 s for 1.2 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| tls-A | Standing | Both hands hold a bath towel twisted tight into a rope, pulled taut between her hands at chest height (a soft white bath towel with a pale blue stripe at each end) | Stern: brows down, eyes open on the monster, lips pressed together | Closed |
| tls-Aopen | Same as tls-A | Same | Same | Open, scolding |
| tls-B | Wind-up, weight on her back foot | Far hand holds one end of the twisted towel drawn back past her far hip, the towel hanging down in a loop; earring-side hand lets go and rests on her hip | Determined: brows down, eyes open on the monster, a firm closed-lip smile | Closed |
| tls-C | Follow-through of the snap, leaning toward the monster | Far arm whipped forward at waist height, the towel's tip flicked out straight toward the monster; earring-side hand on her hip | Satisfied: brows up a little, eyes open on the monster, a small firm smile | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to tls-A | Both hands bring the twisted towel out from behind her back and pull it taut at her chest | 0.45 to 1.0 s (after her run video, 0.0 to 0.45 s) |
| tls-A to tls-B | The earring-side hand lets go and the far hand draws the towel back past her hip | 2.3 to 2.6 s |
| tls-B to tls-C | The far arm whips forward and snaps the towel's tip at the monster (snap 2.85 s) | 2.6 to 2.85 s |
| tls-C to standing | The towel goes behind her back and her arms hang down | 3.6 to 4.17 s (then her run video takes her home, 4.17 to 4.55 s) |

Prop: **tls-prop-snap** (a painted crack burst of white water droplets and flying lint at the towel's tip). The game puts it at the towel's tip on the monster at 2.85 s (the hit, a punch, a short stop), takes one Evasion or Speed buff off the monster first, then shows Slow. Skip: her run video exists. Staging: the towel stays in her hand (its tip reaches the monster because she has run up to it); the snap is at waist height, a towel flick, not Grace's overhand brush flick or Rose's lollipop whack.

### Wet-Floor Hazard (wfh), Skill 2, 5.0 s

Deedee mops the floor in front of her with two big swishes; a wet shine runs across the grass under the monsters and a yellow wet-floor sign clacks down in front of them; later, the next monster that charges in slips. Line ★ "I just mopped! Watch your step!" from 2.2 s for 1.6 s (her reaction after the mopping).

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| wfh-A | Mopping, bent a little forward, knees soft | Both hands on a string mop held diagonally across her body (far hand low on the pole at waist height, earring-side hand higher at chest height), the white cotton mop head on the floor in front of her far foot (a real string mop with a blue pole) | Focused: brows level, eyes open on the floor ahead, lips pressed together | Closed |
| wfh-A2 | Same body as wfh-A | Same hands, the mop head swished across to the floor in front of her earring-side foot | Same | Closed |
| wfh-B | Standing straight | Far hand holds the mop upright beside her far side, the mop head on the floor beside her far foot; earring-side hand on her hip | Proud and firm: brows up a little, eyes open on the monsters, a firm smile | Closed |
| wfh-Bopen | Same as wfh-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to wfh-A | Both hands bring the mop out from behind her back, pole first, and set the mop head on the floor in front of her far foot | 0.0 to 0.6 s |
| wfh-A to wfh-A2 | She swishes the mop head across the floor (played forward, back, forward, back: two full swishes) | 0.6 to 1.8 s |
| wfh-A to wfh-B | She straightens up and stands the mop upright beside her far side | 1.8 to 2.2 s |
| wfh-B to standing | The mop goes behind her back and her arms hang down | 4.3 to 4.9 s |

Props: **wfh-prop-shine** (a wide, flat sheen of soapy water lying on the floor in the floor's perspective, pale blue with a few suds and a bright highlight), **wfh-prop-sign** (the classic yellow folding A-frame wet-floor sign, standing upright, three-quarter view, with the slipping-person picture and the words CAUTION and WET FLOOR) and **wfh-prop-splash** (a painted splash of water drops kicked up from the floor). The game spreads the shine from her mop head across the grass to under the monster row 1.0 to 1.8 s, drops the sign upright on the grass in front of the row at 2.6 s with a clack, and fades both by 4.6 s. **The later moment** (Tom's eye E33): when one of the next 2 monsters charges in for a melee attack, the shine shows under its feet and the sign pops in beside it, the painted splash and its hit video play at contact (a light Clobber fall), and both fade; Deedee stays in her idle and says nothing (her mouth could not move). Skip: the old WAN video `deedee_wetfloor` is retired by this move. Staging: the mop head stays low and close to her feet, so it never covers Rose; this is not Rose's Floor Is Lava (a thin wet shine and a sign, a slip later, no lava and no splash at once).

### Toilet-Brush Bleach Blitz (tbb), Skill 3, 7.0 s

Deedee whips out a toilet brush, scrubs the air in two quick circles like scrubbing a bowl, then sweeps it low and flings a spray of bleach water across a whole monster row, which fizzes clean and loses Defense. Line (draft): "That's what bleach is for!" from 4.0 s for 1.2 s (a reaction after the hit).

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| tbb-A | Standing, leaning a little forward | Far hand holds a toilet brush at waist height in front of her, bristles down and toward the monsters (a white plastic toilet brush with a round head of white bristles, a little bigger than a real one); earring-side hand on her hip | Firm and satisfied: brows level, eyes open on the monsters, a firm closed-lip smile | Closed |
| tbb-Aopen | Same as tbb-A | Same | Same | Open |
| tbb-A2 | Same body as tbb-A | Same hand, the brush head moved round to the other side of a small circle (the scrub) | Same | Closed |
| tbb-B | Follow-through of a low sweep: knees bent, leaning toward the monsters | Far arm swept forward and low at knee height, the brush pointing at the monster row; earring-side hand on her knee | Eager: brows up, eyes wide open on the row ahead | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to tbb-A | The far hand brings the toilet brush out from behind her back to waist height as the earring-side hand goes to her hip | 0.0 to 0.6 s |
| tbb-A to tbb-A2 | The brush scrubs round in a small circle (played forward and back, twice: two scrubs) | 0.6 to 1.8 s |
| tbb-A to tbb-B | She bends her knees and sweeps the brush forward and low toward the row (the spray leaves the bristles at 2.45 s) | 2.1 to 2.5 s |
| tbb-A to tbb-B, played backward | She straightens up and brings the brush back to waist height | 3.4 to 3.8 s |
| tbb-A to standing (bridge 1 played backward) | The brush goes behind her back and her arms hang down | 6.3 to 7.0 s |

Props: **tbb-prop-spray** (a painted low fan of bleach-water droplets with small white suds, side view) and **tbb-prop-fizz** (a low drift of fizzing white foam bubbles lying on the ground). The game flies the spray low across the field from the bristles to the chosen row 2.45 to 3.2 s; at 3.2 s each monster in the row gets the spray burst in front of it (the hit, Drenched, Bleached) and foam fizzes on the ground at their feet 3.2 to 4.4 s. Skip: nothing exists for this move. Staging: the low sweep is at knee height, under Rose's head; this is not Grace's Glitter-Brush Flick (one-handed overhand flick at shoulder height, splatter on one monster) or Rose's Cocoa Splash (a wave rolling along the ground from a tipped mug).

### "Lift Your Feet!" Vacuum Ram (lyf), Skill 4, 7.0 s

Deedee runs up behind a cordless stick vacuum and rams it back and forth at the monster's feet; every buff gets sucked off into the vacuum, then a last hard shove clobbers it. Line (draft, the move's own name): "Lift your feet!" from 1.0 s for 0.8 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| lyf-A | Standing, leaning a little forward | Both hands on the handle of a cordless stick vacuum at waist and chest height, the floor head on the ground in front of her feet toward the monster (a slim upright stick vacuum, bright purple with a clear dust cup and a flat floor head, about as tall as her waist) | Firm: brows down, eyes open on the monster's feet, lips pressed together | Closed |
| lyf-Aopen | Same as lyf-A | Same | Same | Open, a sharp shout |
| lyf-B | The ram: lunging toward the monster, front knee bent | Both arms pushed straight out at waist height, the vacuum's floor head shoved far forward along the ground | Fierce: brows down, eyes open on the monster, teeth showing in a determined grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to lyf-A | Both hands bring the stick vacuum out from behind her back, floor head first, and set it on the ground in front of her | 0.45 to 1.0 s (after her run video, 0.0 to 0.45 s) |
| lyf-A to lyf-B | She lunges and shoves the vacuum's floor head forward along the ground (played forward and back three times: three rams, 1.9 to 3.7 s) | 1.9 to 3.7 s |
| lyf-A to lyf-B, the last ram | One more forward shove, harder (the hit, 4.3 s), held | 4.0 to 4.3 s |
| lyf-A to lyf-B, played backward | She pulls the vacuum back to her feet and straightens | 5.0 to 5.4 s |
| lyf-A to standing (bridge 1 played backward) | The vacuum goes behind her back and her arms hang down | 5.6 to 6.2 s (then her run video takes her home, 6.2 to 6.58 s) |

Prop: **lyf-prop-bump** (a painted thump burst of dust and lint at floor level). The game pops each buff the monster has off it on the rams (one per ram from 2.2 s) and sucks it in a short curve into the vacuum's floor head; the last ram at 4.3 s is the hit (a heavy Clobber, a punch, a stop and the painted thump at the monster's feet); with no buff to take it shows Vacuumed. Skip: her run video exists; the buff icons are the game's own. The old WAN scrub video `deedee_scrub` is retired by this move. Staging: the floor head stays on the ground line at the monster's feet, never on its body; this is not Tom's Overweight Bag Bash (one shove of a bag that tumbles onto the monster) but three short rams along the floor. The vacuum is the one long prop that has to come from behind her back; if its entrance misses twice, the flash fallback applies.

### Power-Washer Suds Tsunami (pws), Capstone, 10.0 s after the banner

The battle dims; Deedee hoists a pressure-washer gun, braces, and a hard jet of water hits the monsters' floor and swells into a towering wall of soap suds that crashes over every monster and scrubs them clean; the suds drain away and she is satisfied. Lines (Tom 2026-12-11): "Stand back, everybody!" from 0.8 s for 1.1 s, then "All clean!!" from 8.3 s for 0.8 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| pws-A | Standing | Both hands hold a pressure-washer spray gun at waist height, the short black lance pointing down at the grass ahead (a bright yellow pistol-grip spray gun with a black lance about as long as her forearm and a black hose hanging from the grip down behind her leg); earring-side hand on the grip, far hand on the lance | Eager grin: brows up, eyes open on the monsters | Closed |
| pws-Aopen | Same as pws-A | Same | Same | Open, calling out |
| pws-B | Braced: feet planted wide, knees bent, leaning back a little | Both hands grip the gun at waist height, the lance still pointing down at the grass ahead, earring-side index finger squeezing the trigger | Fierce and thrilled: brows down, eyes wide open on the monsters, teeth showing in a grin | Closed |
| pws-C | Same braced stance as pws-B | Both hands at waist height, the lance swept up to point level at the monsters | Same | Closed |
| pws-D | Standing straight | Earring-side hand holds the gun down at her side, lance pointing at the ground; far hand on her hip | Proud and satisfied: brows up a little, eyes open on the monsters, a big closed-lip smile | Closed |
| pws-Dopen | Same as pws-D | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to pws-A | Both hands bring the spray gun out from behind her back, lance first, and hold it at waist height | 0.0 to 0.7 s |
| pws-A to pws-B | She plants her feet wide, bends her knees and squeezes the trigger (the jet fires at 2.6 s) | 2.1 to 2.6 s |
| pws-B to pws-C | The lance sweeps up from the grass to level as the jet climbs | 3.4 to 4.0 s |
| pws-B to pws-C, played backward | The lance lowers to the grass as the water stops | 6.6 to 7.1 s |
| pws-B to pws-D | She stands up straight, lowers the gun to her side and puts her far hand on her hip | 7.4 to 8.0 s |
| pws-D to standing | The gun goes behind her back and her arms hang down | 9.3 to 10.0 s |

Props: **pws-prop-jet** (a long, straight, hard jet of white water spray, side view), **pws-prop-wave** (a towering wall of white soap suds and foamy water, wide, curling at the top, painted big), **pws-prop-suds** (a low, wide drift of soap foam and bubbles lying on the ground) and **pws-prop-burst** (a painted splash burst of water and suds). The full-screen experience (Tom's eye E25): the battle dims and its panels fade 0.0 to 0.8 s; at 2.6 s the jet shoots from the lance to the grass in front of the monsters (a shake); 3.6 to 5.0 s the jet climbs and the suds rise into the towering wave behind the monsters, filling the top of the screen; at 5.2 s the wave crashes over every monster (the heavy hit, a punch, the burst on each, a 0.5 s slow motion); 5.4 to 6.4 s every buff washes off every monster and anything the monsters left on the family's floor bubbles away; 6.4 to 7.6 s the suds drain into the foam drift and fade; the battle comes back 8.0 to 9.0 s. Skip: her Capstone banner (the game makes it from her bust). The old art-factory draft `pf_deedee_nf_cap` is retired by this move. Staging: her hands stay at waist height and the lance is thin, so it crosses Rose's body only as a thin line and never her face; no line is said during the slow motion; this is not Rose's Cocoa Splash (a wave rolling from a mug along one row) but a full-screen wall of suds over everyone.

## Registered Nut

Deedee the retired registered nurse of forty years: brisk, firm and kind, every tool a real nurse's thing, every heal sent with a nurse's care. No food. Six moves, 21 keyframes, 9 prop pictures.

### "Little Pinch!" Syringe Poke (lps), Basic, 4.0 s

Deedee runs up to the monster holding a big syringe like a nurse checking it, warns it, and gives it a quick jab. Line (Tom 2026-12-11) "Just a little pinch!" from 0.95 s for 1.2 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| lps-A | Standing straight | Far hand holds a big syringe upright at shoulder height, needle up (a clear plastic syringe with an orange plunger and a short silver needle, a little bigger than a real one); the earring-side index finger touches the barrel the way a nurse taps it | Brisk and professional: brows up a little, eyes open on the syringe, a small firm smile | Closed |
| lps-Aopen | Same as lps-A | Same | Same | Open |
| lps-B | The poke: leaning toward the monster, front knee bent | Far arm thrust forward at chest height, the syringe level, needle toward the monster; earring-side hand on her hip | Focused: brows down a little, eyes open on the monster, lips pressed together | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to lps-A | The far hand brings the syringe out from behind her back up to her shoulder, needle up, and the earring-side finger comes up to the barrel | 0.45 to 0.95 s (after her run video, 0.0 to 0.45 s) |
| lps-A to lps-B | She lunges and jabs the syringe forward at the monster (the hit, 3.05 s) | 2.8 to 3.05 s |
| lps-A to lps-B, played backward | She pulls back and the syringe comes up to her shoulder | 3.1 to 3.35 s |
| lps-A to standing (bridge 1 played backward) | The syringe goes behind her back and her arms hang down | 3.35 to 3.62 s (then her run video takes her home, 3.62 to 4.0 s) |

Prop: **lps-prop-pinch** (a small painted burst of white light, a sharp quick pinch). The game puts it at the needle's tip on the monster's front at 3.05 s (the hit, a punch, Pinched). Skip: her run video exists. Staging: the line is said in the pose that sets it up and ends just before the jab; if the picture or video model refuses the needle, the syringe is drawn with its orange cap on.

### Deedee Makes It Better (dmb), Skill 1, 5.0 s

Deedee puts her hands on her hips and gives the hurt family member the nurse's once-over, then kisses her palm and blows; a big bandage floats off her palm and over the family to them, and they are healed and cleaned up. Line ★ "Registered nut, reporting. Let me see that." from 0.5 s for 2.1 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| dmb-A | Standing, chin tucked a little | Both hands on her hips | Caring and firm: brows up a little, eyes open on the viewer, a firm kind smile | Closed |
| dmb-Aopen | Same as dmb-A | Same | Same | Open |
| dmb-B | Standing, chin up | Earring-side hand held flat in front of her chin, palm up; far hand on her hip | Warm: eyes open looking up over her palm, lips pushed out in a soft blow | Closed, lips pushed out |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to dmb-A | Both hands come up to her hips | 0.0 to 0.5 s |
| dmb-A to dmb-B | The earring-side hand comes off her hip, she kisses her palm and holds it flat under her chin, then blows across it (the bandage leaves the palm at 3.35 s) | 2.7 to 3.35 s |
| dmb-B to standing | Both arms come down and hang at her sides | 4.4 to 5.0 s |

Prop: **dmb-prop-bandage** (a big adhesive bandage, pastel pink with small white dots and paler pink end tabs, flat, original, no brand). The game floats it up off her palm at 3.35 s and in a high arc above everyone's heads to the chosen family member by 4.2 s, lays it on them for 0.6 s (drawn small on the arm or shoulder, never over the face), with their heal glow and the cleared debuffs, then fades it; All Better shows when something was cleared. Skip: nothing exists for this move. Staging: no held prop at all; her near hand stays in front of her chin (the screen edge is close on her near side); the kiss is a kiss, never a drawn heart (Tom's eye E12); the bandage is blown off a palm, not popped straight up like Grace's NeeDoh or Rose's Backup Lamby.

### Alcohol-Swab Wipe (asw), Skill 2, 5.0 s

Deedee runs up, pulls an alcohol swab out of her pocket and wipes the monster down like a spot before a shot: a buff comes off and its Attack drops. Line (draft): "Hold still. This'll be cold." from 1.0 s for 1.3 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| asw-A | Standing | Earring-side hand holds a square white alcohol swab pad pinched between thumb and fingers at chest height, the pad's flat face toward the monster (about the size of her palm, a little oversized); far hand on her hip | Brisk: brows up a little, eyes open on the monster, a firm small smile | Closed |
| asw-Aopen | Same as asw-A | Same | Same | Open |
| asw-B | Leaning toward the monster | Earring-side arm reached forward at chest height across her body, the pad pressed flat forward (the wipe, at contact); far hand on her hip | Focused: brows level, eyes open on the pad, lips pressed together | Closed |
| asw-B2 | Same body as asw-B | Same arm, the pad moved a hand's width lower (the end of one wipe) | Same | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to asw-A | The earring-side hand slips into her trouser pocket and comes up pinching the swab at her chest as the far hand goes to her hip | 0.45 to 1.0 s (after her run video, 0.0 to 0.45 s) |
| asw-A to asw-B | She leans in and presses the swab forward (contact, the hit, 2.8 s) | 2.5 to 2.8 s |
| asw-B to asw-B2 | The swab wipes down (played forward, back, forward: three wipes) | 2.8 to 3.6 s |
| asw-A to asw-B, played backward | She leans back and the swab comes back to her chest | 3.7 to 4.0 s |
| asw-A to standing (bridge 1 played backward) | The swab goes back into her pocket and her arms hang down | 4.0 to 4.55 s (then her run video takes her home, 4.55 to 4.93 s) |

Prop: **asw-prop-swipe** (a painted wet streak of clear alcohol with a faint clean shine, flat, side view). The game lays the streak in front of the monster's front at each wipe for 0.3 s (never left on it), pops one buff off at 3.0 s, and shows Swabbed. Skip: her run video exists. Staging: the only small prop in the set, so it comes from her pocket (the eye accepts a pocket); if its entrance misses twice the same way, the game's 0.1 s flash covers it and the move starts on asw-A. This is not her own Windex Spritz (a spray from a bottle at arm's length) but a pad pressed and wiped.

### Cherry-Cup Liquid Medicine (ccm), Skill 3, 7.0 s

Deedee brings out a tray of little medicine cups of cherry syrup, tells everybody to drink up, and bounces the tray: the four cups hop up and sail over the family, one to each member, who drink and are healed and cleared of Slow, Fatigue and Bleed. Line (draft): "Down the hatch, everybody! It's cherry!" from 0.7 s for 1.9 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| ccm-A | Standing | Both hands hold a small white plastic hospital tray level at chest height, tilted a little toward the viewer, with four little clear plastic medicine cups of bright red cherry syrup standing on it in a row | Warm nurse's smile: brows up, eyes open on the viewer | Closed |
| ccm-Aopen | Same as ccm-A | Same | Same | Open |
| ccm-B | Standing tall | Both hands hold the tray level a little higher at chest height, the tray empty (the cups are gone) | Bright smile, eyes open looking up | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to ccm-A | Both hands bring the tray out from behind her back up to her chest, cups on it | 0.0 to 0.6 s |
| ccm-A to ccm-B | Both hands give the tray one quick upward bounce (the cups leave the tray at 3.1 s; they are erased from the clip there) | 2.8 to 3.2 s |
| ccm-B to standing | The empty tray goes behind her back and her arms hang down | 5.6 to 6.3 s |

Prop: **ccm-prop-cup** (one little clear plastic medicine cup with measuring lines, full of bright red cherry syrup, side view). The game hops four cups up off the tray at 3.1 s and arcs one to each family member above everyone's heads by 4.2 s; each cup tips over above its member's head and fades, with their heal glow and the cleared statuses 4.2 to 5.2 s. Skip: nothing exists for this move. Staging: the tray stays at her chest, centred, never at reach; the cups bounce off a tray, not popped from palms; this is medicine, not food.

### Warm-Blanket Triage Ward (wbt), Skill 4, 7.0 s

Deedee brings out two warm folded hospital blankets, tells the family to bundle up, and flips the stack up from her waist; the blankets split in the air, sail over the family to the two who need them and wrap round them from the waist down, warm and glowing. Line (Tom 2026-12-11): "Bundle up!" from 0.7 s for 0.8 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| wbt-A | Standing | Both hands hold a stack of two folded white hospital blankets at chest height (thick white cotton thermal blankets with a waffle weave and a thin blue stripe along one edge) | Warm and firm: brows up a little, eyes open on the viewer, a kind smile | Closed |
| wbt-Aopen | Same as wbt-A | Same | Same | Open |
| wbt-B | Follow-through of an underhand flip from the waist, leaning back a little | Both arms swung up to chest height in front of her, elbows soft, hands open and empty, palms up | Bright and pleased: eyes open looking up, a big smile | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to wbt-A | Both hands bring the folded blankets out from behind her back up to her chest | 0.0 to 0.6 s |
| wbt-A to wbt-B | Both hands dip the stack to her waist and flip it up and away in one underhand toss (release 2.8 s; erased from the clip there) | 2.5 to 2.9 s |
| wbt-B to standing | Both arms come down and hang at her sides | 6.0 to 6.7 s |

Props: **wbt-prop-folded** (one folded white thermal hospital blanket with a waffle weave and a thin blue stripe) and **wbt-prop-wrap** (the same blanket wrapped round in a soft open tube, seen from the front, the way a blanket is tucked round someone's legs and hips). The game flies two folded blankets up from her hands at 2.8 s; they split apart and sail high over everyone's heads, one to the chosen member and one to the member with the least HP, 2.8 to 4.0 s; each unfolds into the wrap round its member from the waist down, drawn a little see-through so they stay visible, with a warm glow 4.0 to 5.0 s, and fades by 6.0 s; the wrap shows again on each regen tick and when it holds a knock-out at 1 HP (Tom's eye E40). Skip: nothing exists for this move. Staging: the toss is an underhand flip from her waist; this is not Rose's Backup-Lamby Snuggle Tuck (one lilac lamb-print blanket settling behind the shoulders like a cape, with a lamb popped from her palms): Deedee's are white hospital blankets tucked from the waist down, two at once.

### To the Moon & Back (tmb), Capstone, 10.0 s after the banner

Night falls over the battle and a huge full moon rises over the monsters; Deedee reaches for it and says "I love you to the moon and back!", then brings her hands back to her heart, and the moon sends a warm wave of moonlight over every monster while a beam lifts the chosen family member back up. Line (Tom 2026-12-11) "I love you to the moon and back!" in one piece, from 1.7 s for 2.0 s, said in tmb-A (it ends before the bridge to tmb-B).

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| tmb-A | Standing tall, chin up | Both arms reach forward and up toward the sky above the monsters at shoulder height (never above her head), palms open | Joyful: brows up, eyes open looking up at the sky ahead, a wide warm smile | Closed |
| tmb-Aopen | Same as tmb-A | Same | Same | Open |
| tmb-B | Standing, shoulders hunched happily, head tilted a little | Both hands pressed flat over her heart, one over the other | Overjoyed: eyes shut, a huge smile | Closed |
| tmb-C | Standing | Both hands clasped together at her chest | Tender and proud: brows up, eyes open on the viewer, a warm closed-lip smile | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to tmb-A | Both arms rise forward and up to shoulder height, palms open | 1.0 to 1.6 s |
| tmb-A to tmb-B | Both arms come back and both hands press flat over her heart | 3.9 to 4.3 s |
| tmb-B to tmb-C | Her hands come off her heart and clasp together at her chest as her head straightens | 6.0 to 6.4 s |
| tmb-C to standing | Her hands come apart and her arms hang at her sides | 9.3 to 10.0 s |

Props: **tmb-prop-moon** (a huge glowing full moon, warm golden white, with soft craters), **tmb-prop-wave** (a wide, low, rolling wave of warm golden moonlight, painted like soft glowing light) and **tmb-prop-beam** (a soft column of warm white moonlight, see-through). The full-screen experience (Tom's eye E25): the battle dims to night and its panels fade 0.0 to 1.0 s; the moon rises over the monsters' side of the sky 0.5 to 2.5 s and brightens 3.3 to 3.9 s; as her hands reach her heart it flares (4.6 s) and the moonlight wave rolls down over every monster at 5.0 s (the heavy Sizzle hit, 2 Composure off each, a punch, then a 0.5 s slow motion after the line has ended); the beam falls on the chosen member 5.6 to 7.2 s (a knocked-out member stands back up, anyone else heals to full); the moon sets and the battle comes back 8.0 to 9.2 s. Skip: her Capstone banner (the game makes it from her bust). Staging: her reaching arms are at shoulder height, just above Rose's head, during the moon's rise only; the whole line is said in tmb-A and ends before the bridge into tmb-B; this is not Rose's Lamby Group Hug (a hug with her lambs) or Grace's golden squishy (a light-copy sent to one member): it is the moon-and-back gesture and a wave from the moon.

## Home Cook

Deedee's kitchen: apple muffins, Sunday dinner, leftovers for everyone to take home, and a glass of wine at five. The only Vibe with food or drink. Six moves, 24 keyframes, 12 prop pictures.

### Wooden-Spoon Taste Test (wst), Basic, 4.0 s

Deedee runs up with a wooden spoon of sauce, tastes it, decides it needs salt, and smacks the monster with the spoon; a family member gets a sample. Line (draft): "Mmm. Needs salt!" from 1.55 s for 0.9 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| wst-A | Standing | Far hand holds a long wooden spoon at chest height, bowl up, a little red sauce in the bowl (a plain long-handled wooden spoon, a little bigger than a real one); earring-side hand cupped under the bowl to catch drips | Considering: brows up a little, eyes open on the spoon, lips pressed together | Closed |
| wst-Aopen | Same as wst-A | Same | Same | Open |
| wst-A2 | The taste, chin tucked | Far hand holds the spoon's bowl at her lips; earring-side hand cupped under it | Eyes gently closed, cheeks soft | Closed, lips on the spoon |
| wst-B | The smack: leaning toward the monster | Far arm swung forward and down at chest height, the spoon's bowl smacking toward the monster; earring-side hand on her hip | Firm: brows down, eyes open on the monster, lips pressed together | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to wst-A | The far hand brings the wooden spoon out from behind her back to her chest as the earring-side hand cups under it | 0.45 to 0.9 s (after her run video, 0.0 to 0.45 s) |
| wst-A to wst-A2 | She lifts the spoon to her lips and tastes | 0.9 to 1.15 s |
| wst-A to wst-A2, played backward | She lowers the spoon to her chest | 1.3 to 1.55 s |
| wst-A to wst-B | She smacks the spoon forward and down at the monster (the hit, 2.75 s) | 2.5 to 2.75 s |
| wst-A to wst-B, played backward | The spoon comes back to her chest | 2.95 to 3.2 s |
| wst-A to standing (bridge 1 played backward) | The spoon goes behind her back and her arms hang down | 3.2 to 3.62 s (then her run video takes her home, 3.62 to 4.0 s) |

Props: **wst-prop-smack** (a painted splat burst of red sauce drops) and **wst-prop-sample** (a small white bowl of spaghetti in red sauce, one serving, three-quarter view). The game puts the splat on the monster's front at 2.75 s (the hit, a punch, Sizzle), and sends the sample bowl in a high arc over everyone's heads to a random family member 2.9 to 3.8 s, where it shows Stuffed and fades. Skip: her run video exists. Staging: she says the line after the taste with the spoon down at her chest, never at her mouth.

### Tupperware Leftover Pack (tlp), Skill 1, 5.0 s

Deedee holds up a container of lasagna, insists someone take it, and flips it back over her shoulder without looking; it sails over the family and lands at the chosen member's feet, healing, shielding and filling them up. Line (draft): "Take it! I made too much." from 0.7 s for 1.3 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| tlp-A | Standing | Both hands hold a clear plastic food container with a bright blue snap-on lid at chest height, tilted toward the viewer, a thick slice of lasagna visible inside | Warm and insistent: brows up, eyes open on the viewer, a big smile | Closed |
| tlp-Aopen | Same as tlp-A | Same | Same | Open |
| tlp-B | Standing tall, chin up | Earring-side hand raised beside her near shoulder (no higher than her ear), palm open facing back, having flipped the container back over her shoulder; far hand on her hip | Knowing and proud: brows up a little, eyes open on the monsters, a big closed-lip smile | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to tlp-A | Both hands bring the container out from behind her back up to her chest | 0.0 to 0.6 s |
| tlp-A to tlp-B | The earring-side hand takes the container and flips it up and back over her near shoulder as the far hand goes to her hip (release 2.7 s; erased from the clip there) | 2.4 to 2.75 s |
| tlp-B to standing | Both arms come down and hang at her sides | 3.4 to 4.0 s |

Prop: **tlp-prop-container** (the same clear container with the blue lid and lasagna inside, lid shut, three-quarter view). The game flies it from her near shoulder at 2.7 s in a high arc above everyone's heads to the chosen family member, lands it on the grass at their feet with a soft thud at 3.7 s, and shows their heal glow, a see-through shield and Stuffed 3.7 to 4.5 s, then fades it. Skip: nothing exists for this move. Staging: her raised hand stays beside her near shoulder, inside the screen edge; the toss is a flip over her shoulder without looking, not a pop straight up.

### Warm Apple Muffins (wam), Skill 2, 5.0 s

Deedee shows off a tin of fresh apple muffins, warns that they're hot, and blows on them; the warm cinnamon steam drifts over the whole family and fills everyone up. Line ★ "Fresh apple muffins! Careful, it's HOT!" from 0.6 s for 2.0 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| wam-A | Standing | Both hands hold a metal six-cup muffin tin at chest height on a folded red-and-white checked dish towel, tilted toward the viewer so the six golden domed apple muffins with cinnamon-sugar tops show | Proud: brows up, eyes open on the muffins, a big smile | Closed |
| wam-Aopen | Same as wam-A | Same | Same | Open |
| wam-B | Head bent a little toward the tin | Same hands, the tin at chest height | Eyes gently closed, cheeks round (the classic blowing face) | Lips pushed out in a small round blow |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to wam-A | Both hands bring the muffin tin out from behind her back up to her chest | 0.0 to 0.6 s |
| wam-A to wam-B | She bends her head toward the muffins and blows | 2.7 to 3.0 s |
| wam-A to wam-B, played backward | She lifts her head and opens her eyes | 3.6 to 3.9 s |
| wam-A to standing (bridge 1 played backward) | The tin goes behind her back and her arms hang down | 4.3 to 4.9 s |

Props: **wam-prop-steam** (soft curls of warm steam with a faint golden glow, wide) and **wam-prop-burn** (a small painted burst of cinnamon-orange sparks). The game rises the steam off the tin as she blows 3.0 to 3.6 s and drifts it high above everyone's heads over the whole family 3.3 to 4.2 s; each member's heal glow and Stuffed show 4.0 to 4.6 s. **The later moment** (Tom's eye E33): when a monster hits a Stuffed family member up close, the burst flares at the contact point on the monster's front (a light Sizzle burn); Deedee is not on screen for it. Skip: nothing exists for this move. Staging: the muffins never leave the tin (no second copy of a muffin); the tin stays at her chest.

### Wine O'Clock Pour (wop), Skill 3, 7.0 s

Deedee holds up a glass of red wine, says it's five o'clock somewhere, swirls it, and raises it in a toast at the monsters; the wine leaps out in a big arc and rains down on a monster row; she takes a sip of what's left. Line ★ "Just one glass! It's five o'clock somewhere!" from 0.6 s for 2.2 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| wop-A | Standing | Far hand holds a big round red-wine glass by the stem at chest height, half full of deep red wine; earring-side hand resting on her hip | Cheerful: brows up, eyes open on the glass, a warm smile | Closed |
| wop-Aopen | Same as wop-A | Same | Same | Open |
| wop-A2 | Same body as wop-A | Same hand, the glass moved round a small circle, the wine climbing one side of the bowl (the swirl) | Same | Closed |
| wop-B | The toast, leaning a little toward the monsters | Far arm raised forward at shoulder height (not above her head), the glass tipped toward the monsters; earring-side hand on her hip | Merry: brows up, eyes open on the monsters, a big smile | Closed |
| wop-C | The sip, chin tucked a little | Far hand holds the glass's rim at her lips; earring-side hand on her hip | Eyes gently closed, content | Closed, lips on the rim |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to wop-A | The far hand brings the wine glass out from behind her back to her chest as the earring-side hand goes to her hip | 0.0 to 0.6 s |
| wop-A to wop-A2 | She swirls the glass in a small circle (played forward and back twice: two swirls) | 2.9 to 3.9 s |
| wop-A to wop-B | She raises the glass forward in a toast (the wine leaves the rim at 4.3 s; the prompt keeps the wine inside the glass) | 4.0 to 4.35 s |
| wop-A to wop-B, played backward | The glass comes back to her chest | 5.0 to 5.35 s |
| wop-A to wop-C | She lifts the glass to her lips and sips | 5.5 to 5.8 s |
| wop-A to wop-C, played backward, then bridge 1 played backward | She lowers the glass, then it goes behind her back and her arms hang down | 6.0 to 6.25 s, 6.3 to 6.9 s |

Props: **wop-prop-arc** (a long painted arc of red wine and droplets, side view) and **wop-prop-splash** (a painted shower of red wine drops falling). The game throws the arc from the rim at 4.3 s high over the field to the chosen monster row, and rains the splash down on each monster in it at 5.0 s (the light Drench hit, Tipsy); the family member with the least Pep gets their Pep glow at 5.2 s. Skip: nothing exists for this move. Staging: the toast is at shoulder height, just above Rose's head, for under a second; this is not Rose's Cocoa Splash (a mug jerked from her lips, the cocoa rolling along the ground as a wave): the wine flies up from a toast and rains down from above.

### Broiled-Until-Certain Salmon (bcs), Skill 4, 7.0 s

A blackened salmon in its baking dish appears smoking on the grass in front of Deedee; the smoke alarm beeps; she insists it isn't burnt and flaps her dish towel at the smoke, which rolls across a monster row and toasts it. Line (draft): "It's not burnt. It's well done!" from 1.0 s for 1.8 s (Well Done is the status it leaves).

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| bcs-A | Standing | Both hands hold a red-and-white checked dish towel by two corners at chest height, the towel hanging open in front of her waist | Firm and a little defensive: brows up, eyes open on the grass ahead, a firm closed-lip smile | Closed |
| bcs-Aopen | Same as bcs-A | Same | Same | Open |
| bcs-B | Leaning toward the monsters | Both arms swing the towel forward and down to waist height, the towel billowing out flat toward the monsters | Determined: brows down, eyes open on the smoke ahead, lips pressed together | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to bcs-A | Both hands bring the dish towel out from behind her back and hold it open by two corners | 0.3 to 0.9 s |
| bcs-A to bcs-B | Both arms flap the towel forward and down (played forward and back three times: three flaps) | 3.0 to 4.6 s |
| bcs-A to standing (bridge 1 played backward) | The towel goes behind her back and her arms hang down | 6.2 to 6.9 s |

Props: **bcs-prop-salmon** (an oval glass baking dish holding a blackened, overcooked salmon fillet with two lemon slices, lying on the ground in the floor's perspective, three-quarter view), **bcs-prop-smoke** (a big, soft, rolling cloud of dark grey smoke) and **bcs-prop-sizzle** (a painted burst of orange sparks and smoke wisps). The game fades the dish in on the open grass in front of her behind a puff of its smoke at 0.2 s, with a smoke-alarm beep 0.8 to 2.0 s; each flap pushes the smoke cloud farther across the field until it rolls over the chosen monster row at 4.4 s (the hit, the sizzle burst on each, Toasty and Well Done); Stuffed family members get their crit glow at 5.0 s; the dish and smoke fade 5.6 to 6.2 s. Skip: nothing exists for this move. Staging: the flaps go down to waist height, under Rose's face; the dish stands on the open grass between the family and the monsters, clear of both (Tom's eye E27); this is not Tom's Five-Hundred-Degree Boule (a heat wave from a lifted pot lid) or her own Laundry Snap (a twisted bath towel snapped at a monster): a checked dish towel flapping smoke.

### Full-House Sunday Dinner (fsd), Capstone, 10.0 s after the banner

The battle goes warm and golden; Deedee rings a dinner bell, a long Sunday dinner table lands on the grass with one extra place set, and she calls everyone to the table; the whole family glows for two rounds of Sunday dinner. Line ★ "Dinner's ready! Nobody leaves this table hungry!" in two parts: "Dinner's ready!" from 2.7 s for 0.8 s, then "Nobody leaves this table hungry!" from 4.0 s for 1.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| fsd-A | Standing | Far hand holds a small brass dinner bell by its wooden handle at shoulder height beside her far shoulder (not above her head), the bell's mouth down; earring-side hand on her hip | Joyful: brows up, eyes open looking ahead, a big smile | Closed |
| fsd-Aopen | Same as fsd-A | Same | Same | Open |
| fsd-A2 | Same body as fsd-A | Same hand, the bell tipped the other way (the ring) | Same | Closed |
| fsd-B | Standing, presenting | Earring-side hand swept out in front of her at waist height, palm up, toward the table ahead; far hand holds the bell down at her side | Warm and proud: brows up, eyes open on the table ahead, a big smile | Closed |
| fsd-Bopen | Same as fsd-B | Same | Same | Open |
| fsd-C | Standing, shoulders up happily | Both hands clasped at her chest around the bell's handle | Content: eyes gently closed, a proud warm smile | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to fsd-A | The far hand brings the bell out from behind her back up to her shoulder as the earring-side hand goes to her hip | 0.3 to 0.9 s |
| fsd-A to fsd-A2 | She rings the bell with a flick of the wrist (played forward and back three times: three rings) | 1.0 to 2.6 s |
| fsd-A to fsd-B | The bell comes down to her side as the earring-side hand sweeps out palm up toward the table | 3.6 to 4.0 s |
| fsd-B to fsd-C | Both hands come together and clasp at her chest | 6.0 to 6.4 s |
| fsd-C to standing | Her hands come apart, the bell goes behind her back and her arms hang down | 9.3 to 10.0 s |

Props: **fsd-prop-table** (a long dinner table with a white tablecloth, seen from a low three-quarter angle: a roast, a pan of lasagna, a bowl of gumbo, a plate of apple muffins, a pitcher, plates and glasses at every place, and one extra place setting at the end nearest the viewer's left with its own empty plate) and **fsd-prop-light** (a soft pool of warm golden kitchen light, see-through). The full-screen experience (Tom's eye E25): the battle dims to a warm golden light and its panels fade 0.0 to 0.8 s; a bell sound on each ring; the table drops from above onto the open grass between the family and the monsters 1.6 to 2.4 s with a thump and settles; the light pools under each family member with their Sunday Dinner glow 5.8 to 7.0 s; the table lifts away and the battle comes back 8.0 to 9.2 s. The extra place is the one Deedee always sets (Sets the table, with one extra place). Skip: her Capstone banner (the game makes it from her bust). Staging: the table stops clear of the family and the monsters (Tom's eye E27) and is brought from above, never through the family (sheet lessons 18 and 19); the ring is beside her far shoulder, just above Rose's head; her presenting hand stays low (waist height).

## Deedee's new lines

| Move | Line | Start, length | Source |
| --- | --- | --- | --- |
| Windex Spritz | "Hold still! You've got a smudge!" | 0.9 s, 1.4 s | ★ Deedee's own line (`basic` in data/lines.js) |
| Twisted-Towel Laundry Snap | "Towels go in the HAMPER!" | 1.0 s, 1.2 s | Draft |
| Wet-Floor Hazard | "I just mopped! Watch your step!" | 2.2 s, 1.6 s | ★ Deedee's own line (`mop` and `wet_floor` in data/lines.js) |
| Toilet-Brush Bleach Blitz | "That's what bleach is for!" | 4.0 s, 1.2 s | Draft |
| "Lift Your Feet!" Vacuum Ram | "Lift your feet!" | 1.0 s, 0.8 s | Draft (the move's own name) |
| Power-Washer Suds Tsunami | "Stand back, everybody!" then "All clean!!" | 0.8 s, 1.1 s; 8.3 s, 0.8 s | Tom 2026-12-11 (`stand_back`, `all_clean` in data/lines.js since ddlines2, need takes) |
| "Little Pinch!" Syringe Poke | "Just a little pinch!" | 0.95 s, 1.2 s | Tom 2026-12-11 (in data/lines.js since ddlines2, needs a take) |
| Deedee Makes It Better | "Registered nut, reporting. Let me see that." | 0.5 s, 2.1 s | ★ Deedee's own line (`registered_nut` in data/lines.js) |
| Alcohol-Swab Wipe | "Hold still. This'll be cold." | 1.0 s, 1.3 s | Draft |
| Cherry-Cup Liquid Medicine | "Down the hatch, everybody! It's cherry!" | 0.7 s, 1.9 s | Draft |
| Warm-Blanket Triage Ward | "Bundle up!" | 0.7 s, 0.8 s | Tom 2026-12-11 (in data/lines.js since ddlines2, needs a take) |
| To the Moon & Back | "I love you to the moon and back!" | 1.7 s, 2.0 s (one piece, in tmb-A) | Tom 2026-12-11 (in data/lines.js since ddlines2, needs a take) |
| Wooden-Spoon Taste Test | "Mmm. Needs salt!" | 1.55 s, 0.9 s | Draft |
| Tupperware Leftover Pack | "Take it! I made too much." | 0.7 s, 1.3 s | Draft |
| Warm Apple Muffins | "Fresh apple muffins! Careful, it's HOT!" | 0.6 s, 2.0 s | ★ Deedee's own line (`crisp` in data/lines.js) |
| Wine O'Clock Pour | "Just one glass! It's five o'clock somewhere!" | 0.6 s, 2.2 s | ★ Deedee's own line (`wine` in data/lines.js) |
| Broiled-Until-Certain Salmon | "It's not burnt. It's well done!" | 1.0 s, 1.8 s | Draft |
| Full-House Sunday Dinner | "Dinner's ready! Nobody leaves this table hungry!" | 2.7 s, 0.8 s; 4.0 s, 1.6 s (the pause falls on a bridge) | ★ Deedee's own line (`dinner` in data/lines.js) |

Since ddlines2 a skill's `line` field (data/b3-kit-deedee.js) speaks its line when the move starts, until its stage has its own `say` step: when a move is built, put a `say` step at the line's time and the field stops speaking. A draft line goes into the game only after Tom approves it, wired to its move in the same change (no unused voice). The ★ lines are already in the game word for word; their lengths above are estimates until the take is measured.

## After delivery

Once a move's zip is in the chat, Claude takes the move the rest of the way (the Delivery steps above). Tom's next look is the raw bridges of that move, then the Vibe's reel in the game.
