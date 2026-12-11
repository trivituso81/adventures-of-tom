# Boppy keyframe brief

Dec 10, 2026 · for Tom Rivituso · repo copy: `claude/studio/boppy-keyframe-brief.md`

## What this brief is for

This brief lists every keyframe and prop picture needed for all three of Boppy's battle Vibes: The Dep (6 moves), Pepper Boss (6 moves) and Boat Angler (6 moves). Gemini paints them one move at a time; Claude turns them into the animation. None of Boppy's 18 moves plays a clip Tom made himself, so all 18 are briefed. Twelve moves still play generic stand-in videos and six have nothing of their own yet; this set replaces them all and retires his old Battle 2 icons and the code-drawn set pieces of three moves.

**The game.** The Adventures of Tom is a phone RPG starring Tom's real family, painted in a realistic caricature style: an oversized head, a slim body, soft shading and warm light from the upper left. Boppy is Tom's dad: 5 ft 7, a retired Rikers assistant deputy warden, the 1970 college cross-country champion, a pepper grower, a Long Island Sound skiff fisherman, married to Deedee for 51 years, and a sweet, fun-loving joker who complains about his stomach and about everybody walking too fast. In a fight he is warm and loud and a little dramatic: the joke is a retired warden with gold teeth taking a monster fight as seriously as a lockdown.

**How a battle move is built.** A move is a short timeline, 4 to 10 seconds long:

1. **Keyframes:** still pictures of Boppy in each key pose of the move. These are what this brief asks for.
2. **Bridges:** a video model animates between two keyframes. The first and last frame of each bridge video are the two keyframes, exactly. Each bridge is one action, about 0.92 s as made, then sped up or slowed in the game (never faster than about 4 times). A bridge can also be played backward for free.
3. **What the game draws:** anything that leaves Boppy's hands or is not part of his body: seeds, flakes, the thrown jar, a lure and its line, a falling sinker, a slosh of seawater, a leaping fish, a boat, the gate, a padlock, a cellblock or a garden backdrop, a cone of fire, bursts and glows. The game draws these over the video from separate prop pictures. They never appear in a keyframe except while held.
4. **Mouths:** when Boppy speaks in a held pose, the game swaps two pictures of that pose, mouth closed and mouth open. The open picture differs from the closed one at the mouth only.
5. **Travel:** when Boppy runs to a monster, the game carries him with his own run video. Every keyframe stays on the anchor's spot; a bridge never travels.

**How to read a move entry.** Each move has:

- the story in one line, its length and its spoken line with its start time and length (★ marks Boppy's own line from the game, word for word; every other line is a draft until Tom approves it);
- a table of keyframes, each with a file name, the pose, the hands and prop, the face and the mouth;
- a table of bridges: which keyframe to which, the one action, and when it shows on screen (a row marked "the game" is his run video or his idle, not a paid bridge);
- the prop pictures to paint separately, what the game does with them, and what already exists and is skipped;
- staging constraints and earlier notes, so the new keyframes avoid known problems.

**Standing** means Boppy's own standing pose, the anchor below. Every Boppy move starts and ends on it, empty-handed: every held prop comes out from behind his back in the first bridge and goes back behind his back in the last one. His standard poses already exist as videos Tom made (idle, run, hit, dodge, knocked out and victory, which plays as his level-up until the Thumbs in Pockets stance is made, and a guard rise and lower), so nothing else has to be made before a move.

## Kept and briefed: the split

Kept (a clip Tom made himself, `art/raw/clips/own-boppy-*.mp4`, wired in a move's assembly): **none.** Tom's own Boppy videos are his standard poses only; no move file of his has an assembly. All 18 moves are briefed here.

| Vibe | Slot | Move (id) | Code | Plays today |
| --- | --- | --- | --- | --- |
| The Dep | Basic | Warden's Nightstick Rap (`wardens_nightstick_rap`) | wnr | His stand-in strike video |
| The Dep | Skill 1 | Brass-Keyring Jingle (`brass_keyring_jingle`) | bkj | Nothing of its own (new in spec v12.1) |
| The Dep | Skill 2 | "Nobody Gets Past Me!" (`nobody_gets_past_me`) | ngp | His stand-in cast video |
| The Dep | Skill 3 | Cellblock Roll-Call Whistle (`cellblock_roll_call_whistle`) | rcw | Nothing of its own (new in spec v12.1) |
| The Dep | Skill 4 | 1970 Cross-Country Story (`cross_country_story_1970`) | xcs | His stand-in cast video |
| The Dep | Capstone | Warden's Iron Gate (`wardens_iron_gate`) | wig | His stand-in cast video, plus the code-drawn set piece `setpiece_rikers_iron_gates` (painted gates already) |
| Pepper Boss | Basic | Seeds of Trouble (`seeds_of_trouble`) | sot | His stand-in strike video |
| Pepper Boss | Skill 1 | "It's Nothing, It's Fine" Chomp (`its_nothing_its_fine_chomp`) | nif | His stand-in cast video |
| Pepper Boss | Skill 2 | Crushed-Flake Finger Flick (`crushed_flake_finger_flick`) | cff | Nothing of its own (new in spec v12.1) |
| Pepper Boss | Skill 3 | 1989 Pickle-Jar Bomb (`pickle_jar_bomb_1989`) | pjb | His stand-in throw video |
| Pepper Boss | Skill 4 | Back-Porch Scoville Dare (`back_porch_scoville_dare`) | bsd | Nothing of its own (new in spec v12.1) |
| Pepper Boss | Capstone | The Ghost One That Looks Back (`the_ghost_one_that_looks_back`) | gpl | His stand-in cast video, plus the code-drawn set piece `setpiece_sentient_ghost_pepper` (painted pepper already) |
| Boat Angler | Basic | Choppy-Water Cast (`choppy_water_cast`) | cwc | His stand-in throw video |
| Boat Angler | Skill 1 | Lead-Sinker Boat Slam (`lead_sinker_boat_slam`) | lsb | His stand-in strike video |
| Boat Angler | Skill 2 | Chum-Bucket Wake Splash (`chum_bucket_wake_splash`) | cbw | Nothing of its own (new in spec v12.1) |
| Boat Angler | Skill 3 | Trophy Striper Haul (`trophy_striper_haul`) | tsh | His stand-in throw video, plus the code-drawn set piece `setpiece_cattail_pier_leviathan` |
| Boat Angler | Skill 4 | Twin-Throttle Sound Swell (`twin_throttle_sound_swell`) | tsw | Nothing of its own (new in spec v12.1) |
| Boat Angler | Capstone | Long Island Sound Leviathan (`long_island_sound_leviathan`) | lsl | His stand-in cast video, plus the code-drawn set piece `setpiece_cattail_pier_leviathan` |

No code clashes with Grace's (bbp, nsp, smb, csp, bbu, gss, gbf, sst, ovs, scb, bgt, mpm, jhc, fse, hip, srb, gsp, tte), Rose's (gbp, phc, bst, fil, njb, rst, bas, lwh, lbp, snb), Deedee's (wsp, tls, wfh, tbb, lyf, pws, lps, dmb, asw, ccm, wbt, tmb, wst, tlp, wam, wop, bcs, fsd), TNB's (wtl, bss, ctb, sss, tak, scp, lpc, ebt, mth, cks, wtr, bhe, fcs, ygf, pwc, ccp, bpt, cot), Olivia's (hmq, otq, csl, ifc, tsr, lbx, bws, cbl, dbd, lnt, jbb, mgk, rsr, btb, cdu, jts, drp, rcf), Nara's (wbf, csn, jso, vcb, dpb, dlm, gcs, bsl, rtw, nto, ppb, ssi, uns, fkn, wpe, oyp, vcc, epd, nid, nrn) or Tom's studio codes (ct, cc, sg, ho, kc, ss, spb, pdw, ptb, hdb, tts).

## Boppy character lock

**The anchor.** `art/raw/stage/studio-boppy-idle-grey.png` in `trivituso81/adventures-of-tom` (branch `main`). Public link to attach to Gemini: https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-boppy-idle-grey.png

It is the first frame of his battle idle video (`art/raw/clips/own-boppy-idle-t1.mp4`, the idle the game plays), keyed from magenta onto flat #808080 by `tools/clip-bake/grace_anchor.py` with nothing moved or scaled. His video is 720 px wide, so no crop was needed and the anchor's x is the video's x. `piccheck --feet 1097` PASS (no ghost shapes, flat border, feet row). Frame 0 of a video is a little soft, has a faint pink fringe along the edges and a faint floor-shadow smear between the shoes; Gemini should repaint to the same look and never copy the fringe or the smear.

| Measure | Value |
| --- | --- |
| Canvas | 720 x 1280, flat #808080 |
| Feet row (his lowest shoe) | 1097 (the soft outer edge of the shoe reaches row 1099) |
| Top of his cap | row 332 |
| Height | 766 px (768 px counting the soft edge) |
| Feet x-centre | 346.5 (both shoes from x 244 to 449) |
| Figure x-centre | 358.5 (figure from x 228 to 489) |
| Head | top of cap to chin about 0.32 of his height |
| Real height | 5 ft 7 (`data/heights.json`) |

**Body and face.** Realistic caricature of an older man: oversized head, slim body, soft shading, warm light from the upper left. Thick white moustache, white-grey hair tufts at the sides and around the ear under the cap, big brown eyes under deep forehead and cheek wrinkles, a warm, lined, kind face. He stands relaxed in three-quarter view facing the viewer's left, head turned left, arms hanging.

**Default outfit.**

| Part | Look |
| --- | --- |
| Cap | Slate-grey baseball cap with the cream cursive words Paso Robles in two lines on the front, the brim toward the monsters. The cap's lettering is part of his look: keep it exactly as painted in every frame, never respell or restyle it |
| Vest | Brown quilted puffer vest with a front zip (the pull at the chest) and two zipped diagonal hand pockets, one on each side |
| Shirt | Slate-blue long-sleeve henley with a short button placket |
| Sunglasses | Dark sunglasses hooked into the henley's neckline at the chest centre (not worn on his face); a held prop at chest height may cover them |
| Legs and shoes | Faded blue-grey jeans; taupe-grey trail sneakers with cream laces and thick cream soles |
| Hands | Bare: no watch, bracelet or ring |

**Near-hand marker.** He wears no jewellery, so the marker is the zipped vest pocket on the near side (the picture's right side, the side that shows his ear). "Pocket-side hand" is the near hand, the one closest to the viewer; "far hand" is the other. This brief never says left or right for his hands (he faces left, so left and right flip with the view). The near pocket is also a working part of one move: Seeds of Trouble (sot) digs the seeds out of it.

## Per-Vibe outfit locks

| Vibe | Anchor | Why |
| --- | --- | --- |
| The Dep | Base anchor `studio-boppy-idle-grey.png`. No Vibe anchor. | The nightstick, the keyring, the whistle and the key are the costume; no warden's uniform. |
| Pepper Boss | Base anchor `studio-boppy-idle-grey.png`. No Vibe anchor. | The pepper, the jar and the seeds from his own pocket are the costume; no apron or gloves. |
| Boat Angler | Base anchor `studio-boppy-idle-grey.png`. No Vibe anchor. | The rod, the tackle box and the bucket are the costume; no waders, vest or captain's hat (his Paso Robles cap stays on). |

Decision (Claude's): no Vibe outfits for Boppy. Every move starts and ends on his battle idle video, which is in the cap, the vest and the jeans; a uniform or waders would change his clothes on screen at both ends of every move. If a Vibe outfit is wanted later, it needs a new empty-handed anchor `<vibe>-idle.png` and a matching idle video first.

## Rules for every keyframe

Every keyframe is an edit of Boppy's anchor: same canvas, same size, same spot, same look. The video model treats the first and last pictures as fixed, so any drift between keyframes becomes a jump on screen.

| Rule | Detail |
| --- | --- |
| Canvas | 720 x 1280 pixels (portrait 9:16), PNG. A JPEG or a bigger 9:16 picture is fine: Claude converts it. |
| Background | Flat solid grey #808080 to every edge. No floor, no shadow, no gradient, no vignette. |
| Start from the anchor | Edit `studio-boppy-idle-grey.png`. Keep his face, head size, body proportions, moustache, hair, cap and its lettering, vest, henley, sunglasses, jeans, shoes and drawing style exactly. Change only what the pose needs. |
| Same size and spot | His lowest shoe stays on row 1097, he stays 766 px tall and centred on the same x (feet x-centre 346.5). A lean, a stance or a crouch bends the body; it never shrinks or moves the figure. |
| Whole body | Head to shoes in frame with a clear margin. Nothing cropped, including a rod, a bucket or any prop. |
| Facing | He faces the viewer's left in three-quarter view, toward the monsters, as in the anchor. Never turn him to face right. |
| Outfit | The default outfit in every frame (table above). |
| Arms | No arms raised above his head: his head is about a third of his height, so a hand above it looks wrong. Every reach, point and spread stays at shoulder height or lower; a hand may touch the cap's brim at forehead height. A rod's tip may rise above his head; his arms never do. |
| Props | At most one held prop per keyframe (a keyring with its keys, a rod with its reel and a tackle box each count as one thing), clearly separate from the body, held the same way in every keyframe of the move. A prop is the real object at a size a man holds and uses the real way, a little oversized at most. Its working part (the whistle, the pepper, the jar's tag, the rod's tip) faces the viewer and the monsters. |
| Where a prop comes from | Every held prop comes out from behind his back in the first bridge and is big enough to have been hidden there: a nightstick, a keyring, a whistle, a key, a pepper, a spice jar, a Mason jar, a rod, a tackle box and a bucket all fit behind a back. A thing that simply appears in the first keyframe falls in from above on screen (`claude/studio/nsp-tries.md`); if an entrance still misses twice the same way, the game covers it with a 0.1 s flash and the move starts on keyframe A. The one exception is the seeds: they come out of his near vest pocket, which he is already wearing. |
| Faces | Eyes open unless the entry says shut. Clear, warm faces in the painted look, the way a real sweet older man makes the face: never cartoonish, manic, scary or gruff, never smug, never half-closed or sleepy eyes. A surprised face is subtle: brows up a little, eyes a little wider (the shouts in ngp, wig and gpl are the one place for a wide mouth). His energy is a big warm grin and bright eyes. |
| Mouth | Nothing held in front of his mouth or chin while he speaks. The whistle in rcw-B and the pepper in nif-B are at his mouth only in silent frames. |
| Mouth pairs | Where an entry lists a talk picture (for example ngp-A and ngp-Aopen), the open one is a mouth-only edit: every pixel outside the mouth and jaw identical to the closed one, the moustache included. Claude composites it either way. |
| Hands | Real hands with five fingers; a pinch, a point or a grip shows exactly what the entry names, and no more. |
| Never in a keyframe | Motion lines, blur, sparkles, steam, light beams, glows, words (except the cap's own lettering and the tag number 1989 on the jar), a second copy of a prop, the thing he sends once it leaves his hand, any other person, any boat, any fish, any floor or setting. |

**Prop pictures** (the things the game draws) follow the same canvas and grey background: one object per file, centred, whole, painted in the same warm painted style as Boppy, never a pencil sketch or flat cartoon. The object fills most of the canvas; the game scales it. Label art is original, never a copied brand label or logo. A thing the game lays on the ground (a line, a wake) is painted lying in the floor's perspective, seen from a low three-quarter angle. A backdrop fills the whole canvas edge to edge. The only painted words are the number 1989 on the jar's tag, spelled exactly that way; every other sign and screen carries no readable words.

## Staging constraints for Boppy (from the real fight)

Measured with `node tools/b3_lineup_test.js --table` (engine/b3-book.js) at 951 x 648, the iPhone Duo unfolded sideways. Boppy is only in one measured party, Tom, Grace, Rose and Boppy; the numbers below are for that party. He is also in some Battle Lab fights with the same four, and a full party can have any four.

| Constraint | What it means for his keyframes |
| --- | --- |
| His place in the line | He stands fourth and last in the slanted line (the nearest to the viewer and the farthest from the monsters): centre x 880, feet at row 512 (row 474 in the Back row). Nobody stands in front of him and he is drawn over everyone; 100% of him shows. |
| His size | About 218 px tall at the iPhone Duo size; Tom is 231 px, Grace 163, Rose 130, Justin 247, TNB 228, Olivia 221, Amy and Deedee 211, Nara 137. His box is about 87 px wide (0.4 of his height). A held prop must read at that size: a little oversized, a clear shape and colour. |
| Rose is directly in front of him | Rose stands just ahead of him toward the monsters (centre x 821, feet row 487, 25 px higher on screen) and her head reaches about his chest, overlapping his far side. Anything he holds out on his far side at chest height covers her head for as long as it is out. Reaches toward the monsters are short (under 0.4 s) and at shoulder height; held poses stay close to his body; his pinches, jars and keys are held at chest height close to him. |
| His near side is the screen's edge | Only about 28 px of screen lie beyond his near side. Anything at reach on his near side is cut off by the edge. Near-side hands and hip arms stay close to his body. |
| Things sent to the family | A thing he sends to the family (the chevrons of tsw) is game-drawn and flies in a high arc above everyone's heads. He never reaches toward the family. Everything else he sends goes to the monsters. |
| No touching | Two family members never touch. Nothing is handed from hand to hand. |
| Running in | Three moves need contact: wnr (a rap on the shin), bkj (a keyring whip) and lsb (a tackle-box swing). They run in with his own run video (0.45 s in, 0.38 s home). Every other move plays at his spot and stays there (no step forward, Tom's eye E51). |
| Nothing on a monster's body | A monster's head moves inside its video, so seeds, flakes, a sinker, a stamp or a slosh land in front of it or on the ground line at its feet, never stuck on it. A touch is a moment of contact, never left on it. |
| Set pieces | The gate, the posts, the tape, the wake, the skiff and the backdrops stand on the open grass between the family and the monsters or along the far edge behind the monsters, never in front of the family's legs. A big piece comes from above or from the far side, never through the family. |
| No arms over his head | See the rules above. |
| Food only in Pepper Boss | Only nif (a pepper he bites), sot, cff, pjb, bsd and gpl show peppers, seeds, flakes or pickles. The Dep holds gear and Boat Angler holds fishing gear; chum is bait, not food. |
| Gear only in its Vibe | Rods and boat gear only in Boat Angler (the Canon Lock in battle spec v12.1, section 4.7). Nightstick, keyring, whistle and key only in The Dep. |
| One figure size | Every keyframe keeps the anchor's 766 px height. |
| Real things, used the real way | A nightstick is held by its grip, a keyring by its ring, a whistle blown from the lips, a rod gripped by its handle and reel, a bucket carried by its handle and a jar held by its base (Tom's eye E66 to E68). |
| Write what should be seen | Name brows, eyes and mouth plainly; never a novelist's hint, and never "squint", "smug" or "sleepy" (Tom's eye E55, E76). Surprise sits between plain and staring (E79). |
| An attack reads as an attack | Eyes on the monster, the body going toward it, a held hit pose. |
| Jokes about him | The stomach, "not feeling good" and "everybody walks too fast" are his own complaints in his own voice. Nothing in a pose or a line doubts that his health complaints are real. No joke about his late mother. He exaggerates the size of the fish; he never catches nothing. He is sweet and fun-loving, a joker and a complainer, never gruff, dry or sarcastic. His real name and "deary" never appear. |
| No overlap with the family's moves | Checked in each entry. Boppy owns the nightstick, the keyring, the whistle, the jail key and the gate, the 1970 story, peppers and pickles, the rod, the boat, the tackle box and the bucket. Deedee owns spray, swabs, blankets and Home Cook; TNB owns clay, boards and pizza; Olivia owns the microphone, the phone, her kids and the speed rope; Nara owns the bowl, the ball and the squirrel; Grace owns squishies and glitter; Rose owns Lamby; Tom owns doors, bread and baking. |

## Delivery

| What | Where and how |
| --- | --- |
| Make | In Gemini, one move at a time: attach `studio-boppy-idle-grey.png` and this brief, ask for that move's keyframes and props by file name. |
| Send | Zip the approved pictures of one move and attach the zip to Claude in the chat with "Keyframes for <move code> attached" (for example "Keyframes for wnr attached"). No github.com upload. |
| Names in the zip | `<move code>-<frame>.png` (or .jpeg), for example `wnr-A.png`, `wnr-Copen.png`; props `<move code>-prop-<thing>.png`, for example `wnr-prop-line.png`. |
| The Dep folder | `art/raw/keyframes/boppy-the-dep/` |
| Pepper Boss folder | `art/raw/keyframes/boppy-pepper-boss/` |
| Boat Angler folder | `art/raw/keyframes/boppy-boat-angler/` |
| Keeping an old picture | Say so instead of sending it again. The pictures lsl reuses (tsh-A, tsh-Aopen, tsh-B, tsh-C, tsh-D and tsh-Dopen) are painted once, with tsh, and delivered in the Boat Angler folder. |

What Claude does with the zip (free, no spend):

1. **Resize:** every picture to 720 x 1280 PNG (box filter).
2. **Background:** the grey connected to the border, within 14 levels of #808080, snapped to exactly #808080.
3. **Auto-shift:** each figure keyframe is aligned to the anchor (feet row 1097, feet x-centre 346.5) by up to plus or minus 6 px on #808080. A picture more than 6 px off goes back to Tom with the measurement; nothing is redrawn. A wide stance, a lunge or a lean aligns its feet row only (the ngp stance and the pjb wind-up are aligned by the standing foot).
4. **Mouth-only composite:** every `*open` picture is lined up to its closed twin on the upper face, then only its mouth, jaw and moustache are pasted onto the closed picture (hard outer edge, 4 px feather inside); every other pixel is identical to the closed picture, and the script asserts it.
5. **Props:** resized and background-snapped only.
6. **Check:** `python3 -I tools/polish/piccheck.py --anchor art/raw/stage/studio-boppy-idle-grey.png --feet 1097` on each figure (no ghost shapes, flat background, feet row) and a look at the whole set side by side. A picture that fails goes back to Tom with the reason; nothing is fixed by guessing. Record: `claude/studio/<code>-keyframes-prep.md`.
7. **Commit** the prepped PNGs to the Vibe's folder.

Then the paid steps, each quoted before any spend:

1. **Quote:** Claude writes `claude/studio/<code>-bridges.json` and a plan with each bridge's first frame, last frame, motion prompt and on-screen time, prices it with fal's estimate (H3 Max at 768P bills $0.0736 for a 0.92 s bridge, as measured on Grace's bbp and nsp), says the total in the chat and waits for Tom's OK.
2. **Bridges:** one pass per bridge on fal `minimax/h3-max/image-to-video`, 768P, seed 1, prompt expansion off, first and last frame locked to the two keyframes, physical motion words only (no left or right, no feelings). Every paid request is logged in `claude/studio/fal-spend.json`; Claude alerts Tom when one move passes $2.
3. **Tom's QA:** the raw bridges go to Tom before anything else is paid. A failed bridge gets one retry that changes only the prompt, quoted again; two misses the same way is a stop, and Tom supplies an extra keyframe instead.
4. **Cut-out:** a Bria matte of each bridge Tom passed (about $0.13 each), then the frames are picked and baked. In pjb the jar is erased from the clip from the release frame.
5. **Wire and test:** the move file is written from the timings below with the props, line and game-drawn effects; a test is added; the move is recorded in real fights at the iPhone Duo size (951 x 648) and scored by a separate critic. His own run video is 720 px wide like the bridges, so a bridge joins it at the same x with no shift.
6. **Reel:** BATTLE LAB, SOLO, Boppy, then REEL plays every finished move of the Vibe in a row.

Rough cost: 73 paid bridges at $0.0736, plus a Bria cut-out each at about $0.13, so about $0.20 a bridge and about $14.60 for all 18 moves, plus any retries. Repeated actions (the jingles, the counts, the strides, the nudges) reuse one bridge played forward and back for free, and lsl reuses four of tsh's bridges.

## Master move table

| Vibe | Move | Code | Slot | Length |
| --- | --- | --- | --- | --- |
| The Dep | Warden's Nightstick Rap | wnr | Basic | 4.0 s |
| The Dep | Brass-Keyring Jingle | bkj | Skill 1 | 5.0 s |
| The Dep | "Nobody Gets Past Me!" | ngp | Skill 2 | 5.0 s |
| The Dep | Cellblock Roll-Call Whistle | rcw | Skill 3 | 7.0 s |
| The Dep | 1970 Cross-Country Story | xcs | Skill 4 | 7.0 s |
| The Dep | Warden's Iron Gate | wig | Capstone | 10.0 s after the 1.5 s banner |
| Pepper Boss | Seeds of Trouble | sot | Basic | 4.0 s |
| Pepper Boss | "It's Nothing, It's Fine" Chomp | nif | Skill 1 | 5.0 s |
| Pepper Boss | Crushed-Flake Finger Flick | cff | Skill 2 | 5.0 s |
| Pepper Boss | 1989 Pickle-Jar Bomb | pjb | Skill 3 | 7.0 s |
| Pepper Boss | Back-Porch Scoville Dare | bsd | Skill 4 | 7.0 s |
| Pepper Boss | The Ghost One That Looks Back | gpl | Capstone | 10.0 s after the 1.5 s banner |
| Boat Angler | Choppy-Water Cast | cwc | Basic | 4.0 s |
| Boat Angler | Lead-Sinker Boat Slam | lsb | Skill 1 | 5.0 s |
| Boat Angler | Chum-Bucket Wake Splash | cbw | Skill 2 | 5.0 s |
| Boat Angler | Trophy Striper Haul | tsh | Skill 3 | 7.0 s |
| Boat Angler | Twin-Throttle Sound Swell | tsw | Skill 4 | 7.0 s |
| Boat Angler | Long Island Sound Leviathan | lsl | Capstone | 10.0 s after the 1.5 s banner |

The slot lengths: Basic 4.0 s, Skills 1 and 2 5.0 s, Skills 3 and 4 7.0 s, Capstone 10.0 s after the 1.5 s banner. The game already makes every Capstone's banner from Boppy's bust (`art/stage/boppy-bust.webp`); its 10 seconds start after the banner.

Totals: 84 keyframes and 21 prop pictures (The Dep 27 and 5, Pepper Boss 31 and 7, Boat Angler 26 and 9), and 73 paid bridges (The Dep 24, Pepper Boss 26, Boat Angler 23).

Where to start: The Dep is the Vibe Boppy starts with, and its Basic Warden's Nightstick Rap (wnr) needs only 4 pictures of him, 1 prop picture and 4 paid bridges.

## The Dep

Boppy the retired Rikers warden: a nightstick, a keyring, a whistle, a jail key and a gate are his real warden's gear, and a 1970 cross-country story is his boast. No food and no fishing gear in this Vibe. Six moves, 27 keyframes, 5 prop pictures. Folder `art/raw/keyframes/boppy-the-dep/`.

### Warden's Nightstick Rap (wnr), Basic, 4.0 s

Boppy runs up to the monster, draws a polished wooden warden's nightstick from behind his back and raps it across the monster's shin, then grins and rubs his own stomach; a painted white line appears on the grass at the monster's feet and a painted burst pops at the hit. Line ★ "Hah! Still got it. Ooh. My stomach." from 1.5 s for 1.8 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| wnr-A | Standing, weight on his back foot, leaning toward the monster, knees a little bent | Near hand holds a wooden warden's nightstick (about two feet long, dark polished wood, a leather wrist loop on the grip) cocked back low at hip height, the tip pointing back and down; far hand loose at his side | Set and ready: brows level and drawn down a little, eyes open on the monster, lips pressed | Closed |
| wnr-B | Follow-through of the rap, leaning forward onto his front foot | Near arm swung forward and down, the nightstick's tip at about knee height toward the monster; far hand loose at his side | Pleased: brows up a little, eyes open on the monster, a small tight grin | Closed |
| wnr-C | Standing upright, weight easy, shoulders loose | Nightstick hanging down in the near hand against his thigh; far hand flat on his belly | A grin that wobbles: brows up in the middle a little, eyes open, a wide grin | Closed |
| wnr-Copen | Same as wnr-C | Same | Same | Open, short words |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game, not a bridge) | His own run video carries him to the monster and, at the end, home (0.45 s in, 0.38 s home) | 0.0 to 0.45 s, and 3.62 to 4.0 s |
| standing to wnr-A | The nightstick comes out from behind his back into the near hand, low at his hip, as he leans toward the monster | 0.45 to 0.8 s |
| wnr-A to wnr-B | The near arm swings forward and down and the stick raps the shin (hit 1.05 s) | 0.8 to 1.1 s |
| wnr-B to wnr-C | The arm comes back so the stick hangs against his thigh and the far hand drops to his belly | 1.1 to 1.4 s |
| wnr-C to standing | The nightstick goes behind his back and he straightens up | 3.3 to 3.62 s |

Props: **wnr-prop-line** (a painted straight white chalk line lying on the ground in the floor's perspective, slightly worn and uneven, running edge to edge across the canvas). The game lays the line on the grass at the monster's feet at 1.05 s (the hit, a light Clobber punch, with the Back Behind The Line pill), pops its existing painted burst on the shin and fades the line by 2.2 s. Skip: the painted `art/vfx/clobber-impact` already exists and is used as is; the old Battle 2 icons in `art/props/boppy` (the cap swat and others) are flat low-res icons and stay retired. Staging: he runs in, so the held pose is at the monster; the stick stays low at hip and knee height, never above his shoulder; the far hand on his belly keeps the set clear of Rose's head. Not Brass-Keyring Jingle (a swung ring): a low rap with one stick.

### Brass-Keyring Jingle (bkj), Skill 1, 5.0 s

Boppy runs up to the monster, dangles a big brass warden's keyring in front of its face and jingles it twice, then whips it across at the monster; painted sound rings ring out of the keys and the monster's guard drops. Line (draft): "Jingle, jingle. Eyes on the keys!" from 0.95 s for 1.7 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| bkj-A | Standing, a little forward, head tilted toward the monster | Near hand holds a big brass keyring by its ring out in front of his chest (a ring as wide as a hand, six big old brass keys hanging down from it), the keys facing the viewer; far hand on his belt | Bright and teasing, warm: brows up, eyes open on the monster, a big friendly grin | Closed |
| bkj-Aopen | Same as bkj-A | Same | Same | Open, a short phrase |
| bkj-A2 | Same body as bkj-A | Near arm pushed a hand's width further out, the keys swung forward and out from the ring; far hand on his belt | Same | Closed |
| bkj-B | Follow-through of the whip, leaning forward onto his front foot | Near arm swung across toward the monster at waist height, the ring at the end of the arm and the keys flying out level; far hand on his belt | Pleased: brows up a little, eyes open on the monster, a bigger grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game, not a bridge) | His own run video carries him to the monster and, at the end, home (0.45 s in, 0.38 s home) | 0.0 to 0.45 s, and 4.62 to 5.0 s |
| standing to bkj-A | The keyring comes out from behind his back and dangles in front of his chest | 0.45 to 0.95 s |
| bkj-A to bkj-A2 | The keys swing a hand's width out and back (played forward and back: two jingles) | 2.6 to 3.3 s |
| bkj-A to bkj-B | The near arm whips across toward the monster (hit 3.65 s) | 3.35 to 3.7 s |
| bkj-B to standing | The keyring goes behind his back and he straightens up | 3.9 to 4.62 s |

No new prop pictures. The game rings the painted `art/vfx/racket-rings` out of the keys at 2.8 s and on the monster at 3.65 s (the hit, a punch, Clobber and Racket, with the Defense Down pill, and its Guard Stance ends). Skip: the painted `racket-rings` and `clobber-impact` exist; the old key ring icon `art/props/boppy/key_ring` is retired. Staging: he runs in; the keyring is held at chest height close to his body for the line and swings only at waist height. Not Warden's Nightstick Rap (a stick): a dangled ring and a sound.

### "Nobody Gets Past Me!" (ngp), Skill 2, 5.0 s

Boppy plants his feet, puts his fists on his hips and bellows that nobody gets past him; a gold tether snaps from each monster to him and a see-through shield glows around him, and he folds his arms like a warden. Line ★ "Nobody gets past me! NOBODY!" from 0.7 s for 2.2 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| ngp-A | Wide stance, feet well apart, chest out, chin lifted, facing the monsters | Both fists on his hips, elbows out to the sides; nothing held | Stern but warm: brows drawn down a little, eyes open and level on the monsters, lips pressed | Closed |
| ngp-Aopen | Same as ngp-A | Same | Same | Open, shouting (a wide open mouth, teeth showing) |
| ngp-B | Same wide stance, shoulders back | Arms folded across his chest, hands tucked under the arms | Steady and pleased: brows level, eyes open on the monsters, a small closed-lip smile | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to ngp-A | His feet slide apart into a wide stance and both fists go to his hips | 0.0 to 0.6 s |
| ngp-A to ngp-B | Both arms come in and fold across his chest | 3.0 to 3.7 s |
| ngp-B to standing | The arms unfold and hang and his feet come back together | 4.3 to 5.0 s |

No new prop pictures. The game snaps the taunt tethers from every monster to him at 3.0 s and wraps his see-through shield (`art/vfx/shield-ward`) around him at 3.2 s (the Nobody Gets Past Me pill). Skip: the taunt tether and `shield-ward` already exist. Staging: a wide stance aligns the feet row only; the move plays at his spot, no step forward (Tom's eye E51); the fists on his hips keep his arms close to his body. Not Warden's Iron Gate (a set piece): a stance and a shout.

### Cellblock Roll-Call Whistle (rcw), Skill 3, 7.0 s

Boppy counts the monsters' heads out loud, pointing along the row, then blows a big brass whistle at them; painted sound rings sweep the row and a pair of velvet-rope posts stand across it so they have to line up in single file. Line ★ "Headcount, again. Nobody move while I count." from 0.7 s for 2.8 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| rcw-A | Standing, head up, facing the monsters | Near hand holds a big silver-brass whistle (about as long as a hand, a red cord looped over his fingers) at chest height close to his body; far arm out at shoulder height pointing at the monster row, first finger extended | Counting: brows level, eyes open on the monsters, mouth set | Closed |
| rcw-Aopen | Same as rcw-A | Same | Same | Open, mid-word |
| rcw-A2 | Same body as rcw-A | Whistle the same; the far arm points a hand's width further along and a little lower (counting the next head) | Same | Closed |
| rcw-A2open | Same as rcw-A2 | Same | Same | Open, mid-word |
| rcw-B | Standing, chest out, chin lifted | Near hand brings the whistle to his lips; far hand held out flat at shoulder height, palm toward the monsters (stop) | Blasting: brows up a little, eyes slightly wider than normal and open on the monsters, cheeks round around the whistle | Whistle in the mouth (this is the one held prop at the mouth: he is not speaking) |
| rcw-C | Standing tall, shoulders back | Whistle hanging on its cord from the near fist at his belt; far hand on his hip | Pleased: brows level and raised a little, eyes open on the monsters, a closed-lip broad smile | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to rcw-A | The whistle comes out from behind his back to his chest and the far arm points at the monsters | 0.0 to 0.6 s |
| rcw-A to rcw-A2 | The far finger sweeps along the row a hand's width (played forward, back, forward: three counts) | 1.6 to 2.6 s |
| rcw-A2 to rcw-B | The whistle rises to his lips and the far hand opens to a flat stop (the blast lands at 4.4 s) | 3.5 to 4.2 s |
| rcw-B to rcw-C | The whistle drops to his belt and the far hand goes to his hip | 5.2 to 5.9 s |
| rcw-C to standing | The whistle goes behind his back and his arms hang at his sides | 6.2 to 7.0 s |

Props: **rcw-prop-stanchions** (a painted pair of brass queue posts with a sagging red velvet rope between them, side-on with a slight three-quarter turn, standing on a level base line, whole). The game sweeps the painted `racket-rings` along the monster row at 4.4 s (the hit, a Racket wave, with the Single File pill) and stands the posts across the row at 4.6 s; they fade by 6.4 s. Skip: nothing exists for this move. Staging: the whistle is held at chest height close to his body and is not at his mouth while he speaks (Tom's eye E61); it reaches his lips only for the silent blast; the counting arm is at shoulder height and brief, so it only crosses Rose's head for a moment. Not Brass-Keyring Jingle (a dangled ring): a count and a blast.

### 1970 Cross-Country Story (xcs), Skill 4, 7.0 s

Boppy tells his 1970 cross-country story and acts it out, pumping his arms like a runner up the final hill and finishing with his chest thrown forward; a painted finish tape stretches at the monster's feet and both of them slow down. Lines ★ "In nineteen seventy, before everybody walked so fast..." from 0.7 s for 2.4 s, then "Nineteen seventy! Up the hills, and nobody caught me!" from 3.4 s for 2.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| xcs-A | Standing, facing the monster, head up | Both elbows bent at his waist, fists loose, as if about to run; nothing held | Reminiscing: brows up a little, eyes open and bright on the monster, a warm small smile | Closed |
| xcs-Aopen | Same as xcs-A | Same | Same | Open, mid-word |
| xcs-A2 | Same body, the torso swayed a little forward | Arms pumped: near elbow forward and far elbow back, fists at waist height | Same | Closed |
| xcs-B | Chest thrown forward, chin lifted, a long stride with his weight on the front foot | Both arms swept back and down at hip height, fists open (the finish-line lean) | Triumphant: brows up, eyes bright and open, a big open grin | Closed |
| xcs-Bopen | Same as xcs-B | Same | Same | Open, mid-word |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to xcs-A | His elbows bend and his fists come up to his waist | 0.0 to 0.6 s |
| xcs-A to xcs-A2 | The arms pump one way and back (played forward and back twice: four strides) | 3.1 to 4.3 s |
| xcs-A2 to xcs-B | He throws his chest forward and sweeps both arms back into the finish lean (hit 4.7 s) | 4.3 to 4.8 s |
| xcs-B to standing | His chest comes back, the arms come forward and hang | 6.0 to 7.0 s |

Props: **xcs-prop-tape** (a painted finish-line tape: a white cloth tape with red edges stretched between two short wooden posts, side-on with a slight three-quarter turn, whole). The game stretches the tape across the grass at the monster's feet at 4.4 s and breaks it at 4.7 s (the hit, a Racket punch, with the Slow, Stuck In The Story and Fatigue pills on the monster and Slow on him); it fades by 6.2 s. Skip: the old Battle 2 icons `art/props/boppy/1970_card` and `finish_arch` stay retired; the painted `racket-rings` exist. Staging: no held prop; the pump stays at waist height and the move stays at his spot (Tom's eye E51); the story is his own sweet boast, never aimed at anyone in the family. Not Nobody Gets Past Me (a stance): a story acted out with the arms.

### Warden's Iron Gate (wig), Capstone, 10.0 s after the 1.5 s banner

The battle dims into a dark cellblock. Boppy holds up a huge brass jail key, shouts lockdown and turns it; a brass-and-iron gate thunders down in front of the family, a padlock clamps shut on it, and he folds his arms like a warden, family first. Lines ★ "Lockdown! The deputy warden says nobody gets out!" from 0.8 s for 2.7 s, then "Everybody slow down. My family goes first!" from 7.0 s for 2.0 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| wig-A | Standing, feet a little apart, chest out, facing the monsters | Near hand holds a big old brass jail key (as long as his hand, a round bow and one chunky toothed bit) up at shoulder height pointing at the monsters; far hand on his hip | Grave and warm: brows level and drawn together a little, eyes open on the monsters, lips pressed | Closed |
| wig-Aopen | Same as wig-A | Same | Same | Open, shouting |
| wig-B | Same stance | Near arm pushed straight out at shoulder height, the key turned a quarter turn as if locking a door; far fist clenched at his side | Fierce but warm: brows drawn down a little, eyes open on the monsters, lips pressed | Closed |
| wig-C | Standing tall, feet apart, shoulders back | Arms folded across his chest, the key gone | Steady and kind: brows level and raised a little, eyes open, a closed-lip smile | Closed |
| wig-Copen | Same as wig-C | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to wig-A | The key comes out from behind his back to shoulder height and his feet move apart | 0.0 to 0.7 s |
| wig-A to wig-B | The arm pushes straight out and the key turns (the gate slams at 4.2 s) | 3.5 to 4.1 s |
| wig-B to wig-C | The key goes behind his back and both arms fold across his chest | 6.0 to 6.8 s |
| wig-C to standing | The arms unfold and hang and his feet come together | 9.0 to 10.0 s |

Props: **wig-prop-cellblock** (a painted dim cellblock corridor backdrop: a tall stone wall with rows of barred cell doors and a few hanging lamps, dark blue-grey with warm lamp pools, no words or numbers, filling the whole canvas edge to edge), **wig-prop-padlock** (a huge painted brass padlock with its shackle closed, side-on with a slight three-quarter turn, whole, centred). After the 1.5 s banner the game dims the battle and fades the cellblock in at 0.2 s, drops the existing painted brass-and-iron gates (`art/vfx/iron-gates`) in front of the family at 4.2 s in 480 ms with a 6 px shake (the party takes 40% less from all-foe attacks for 2 rounds), clamps the padlock on them at 4.7 s, and fades everything out by 9.4 s. Skip: the painted `art/vfx/iron-gates` exists and stays (Tom's eye E50); the old Battle 2 icon `art/props/boppy/jail_cell_door` is retired. Staging: a full-screen experience (Tom's eye E25): the dim, the cellblock and the music are the game's; the gates stand in front of the family and never cover a family member; his arms stay at shoulder height or lower. Not Nobody Gets Past Me (a stance): a key turned and a gate dropped.

## Pepper Boss

Boppy in his back garden: a pocket of seeds, a red pepper, a flake jar, the prized 1989 pickle jar and the forbidden ghost pepper. This is the only Vibe with food. The stomach jokes are his own complaints in his own voice. Six moves, 31 keyframes, 7 prop pictures. Folder `art/raw/keyframes/boppy-pepper-boss/`.

### Seeds of Trouble (sot), Basic, 4.0 s

Boppy digs into his vest pocket for homegrown chili seeds, pinches a few and flicks them at the monster; a little spray of painted seeds hits it and leaves it toasty. Line ★ "Seeds of trouble. I grew these myself." from 0.7 s for 1.7 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| sot-A | Standing, leaning a little toward the monster | Near hand pushed into the near zipped vest pocket up to the wrist, the elbow bent back; far hand loose at his side | Proud: brows up a little, eyes open and bright on the monster, a warm grin | Closed |
| sot-Aopen | Same as sot-A | Same | Same | Open, mid-word |
| sot-B | Same body | Near hand drawn out of the pocket and held at chest height close to his body, thumb and first two fingers pinched together (nothing visible between them), palm toward the monster; far hand loose | Mischievous but warm: brows up, eyes open on the monster, a small grin | Closed |
| sot-C | Leaning forward onto his front foot | Near arm straight out toward the monster at shoulder height, the fingers sprung open flat; far hand loose | Pleased: brows up a little, eyes open on the monster, a bigger grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to sot-A | The near hand goes into the near vest pocket as he leans toward the monster | 0.0 to 0.5 s |
| sot-A to sot-B | The hand comes out of the pocket and the fingers pinch together | 2.4 to 2.9 s |
| sot-B to sot-C | The arm snaps out toward the monster and the fingers spring open (hit 3.15 s) | 2.9 to 3.2 s |
| sot-C to standing | The arm comes back and hangs at his side | 3.3 to 4.0 s |

Props: **sot-prop-seeds** (a painted flick of a dozen pale-gold chili seeds fanned out in a loose spray, whole, centred). The game flicks the seeds from his fingers to the front of the monster at 3.15 s (the hit, a light Sizzle punch, with Toasty) and bursts the painted `art/vfx/pepper-flame` on it. Skip: the painted `pepper-flame` exists; nothing else exists for this move. Staging: the pocket dip is close to his body and the flick is a short reach at shoulder height; the move plays at his spot. Not Crushed-Flake Finger Flick (a jar and a pinch): a pocket pinch of seeds.

### "It's Nothing, It's Fine" Chomp (nif), Skill 1, 5.0 s

Boppy holds up a raw red pepper, says it is nothing, bites it, and fans his mouth while blaming the humidity; a painted ring of low flames wraps around him and he heals. Lines (draft): "It's nothing." from 0.7 s for 0.8 s, then "It's fine. It's the humidity." from 3.1 s for 1.5 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| nif-A | Standing, head up, facing the monster | Near hand holds a fat red garden hot pepper (hand-long, glossy, a green stem) by its stem at chest height close to his body; far hand on his belt | Innocent and bright: brows up a little, eyes open, a small closed smile | Closed |
| nif-Aopen | Same as nif-A | Same | Same | Open, two short words |
| nif-B | Same body, head tipped back a little | Near hand brings the pepper to his mouth, mid-bite; far hand loose at his side | Eyes closed, cheeks working | Closed around the pepper (he is chewing, not speaking) |
| nif-C | Standing, shoulders a little hunched | Pepper lowered to chest height in the near hand; far hand fanning at chin height, palm toward his mouth | A brave grin that wobbles: cheeks a little pink, brows up in the middle, eyes open, a wide grin | Closed |
| nif-Copen | Same as nif-C | Same | Same | Open, mid-word |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to nif-A | The pepper comes out from behind his back to his chest | 0.0 to 0.6 s |
| nif-A to nif-B | The pepper rises to his mouth and he takes a bite | 1.5 to 2.1 s |
| nif-B to nif-C | The pepper comes down to his chest and the far hand rises to fan his mouth | 2.6 to 3.1 s |
| nif-C to standing | The pepper goes behind his back and his arms hang at his sides | 4.6 to 5.0 s |

Props: **nif-prop-aura** (a painted ring of low red-orange flames, see-through, drawn like a heat halo around an empty middle, whole, centred). The game wraps the flame ring around Boppy at 3.2 s (Spiced Up for 3 turns) with the painted emerald heal (`art/vfx/heal-cleanse`) over him, and fades both by 4.6 s. Skip: the painted `heal-cleanse` exists; the old Battle 2 icon `art/props/boppy/cayenne_pepper` is retired. Staging: food is allowed here because this is the Pepper Boss Vibe; the pepper is at his chest for the first line and reaches his mouth only while he chews, never while he speaks (Tom's eye E61). The stomach complaints are his own voice; nothing doubts them. Not Seeds of Trouble (seeds flicked): a pepper eaten.

### Crushed-Flake Finger Flick (cff), Skill 2, 5.0 s

Boppy takes a pinch of crushed habanero flakes from a spice jar and snaps them at the monster's eyes; a painted spray of orange-red flakes lands in front of it and the heat jumps to its neighbours. Line (draft): "Pinch of flakes. Eyes open!" from 0.7 s for 1.5 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| cff-A | Standing, leaning a little toward the monster | Far hand holds a small glass spice jar (hand-high, a red flip-top lid open, orange-red crushed flakes showing at the top) at chest height close to his body; near hand pinching over the jar's open top, thumb and first two fingers together | Careful and proud: brows level, eyes down on the jar, a small smile | Closed |
| cff-Aopen | Same as cff-A | Same | Same | Open, short words |
| cff-B | Same body | Near hand lifted away from the jar and held out toward the monster at chest height, the fingers pinched; far hand still holds the jar at his chest | Mischievous but warm: brows up, eyes open on the monster, a small grin | Closed |
| cff-C | Leaning forward onto his front foot | Near arm straight out at shoulder height toward the monster, the fingers sprung open flat; far hand holds the jar at his chest | Pleased: brows up a little, eyes open on the monster, a bigger grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to cff-A | The jar comes out from behind his back into the far hand at his chest and the near fingers go to its top | 0.0 to 0.6 s |
| cff-A to cff-B | The pinching hand lifts away from the jar toward the monster | 2.3 to 2.8 s |
| cff-B to cff-C | The arm snaps out and the fingers spring open (hit 3.15 s) | 2.9 to 3.2 s |
| cff-C to standing | The jar goes behind his back and his arms hang at his sides | 4.2 to 5.0 s |

Props: **cff-prop-flakes** (a painted spray of crushed orange-red pepper flakes, a loose fan of flat chips, whole, centred). The game flings the flakes from his fingers to the front of the monster at 3.15 s (the hit, a heavy Sizzle punch, with Toasty) and sparks the painted `art/vfx/pepper-flame` on its neighbours at 3.4 s. Skip: the painted `pepper-flame` exists; nothing else exists for this move. Staging: the jar stays at chest height close to his body and not at his mouth while he speaks; the flick is a short reach at shoulder height. Not Seeds of Trouble (a pocket pinch, one flick): a jar, a pinch and a heavier hit.

### 1989 Pickle-Jar Bomb (pjb), Skill 3, 7.0 s

Boppy lovingly holds the 1989 jar of pickled peppers he has saved for years, winds up and hurls it over the monsters; it bursts in a fireball of brine, and he stares at his empty hands, sorry about his good jar. Lines (draft): "Nineteen eighty-nine! I've been saving this!" from 0.6 s for 2.0 s, then "That was my good jar." from 5.0 s for 1.4 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| pjb-A | Standing, head turned toward the monster | Both hands hold a big old glass Mason jar at chest height close to his body, the near hand under its base and the far hand steadying its side (the jar about as tall as a dinner plate is wide, packed with red pickled peppers in brine, the lid on, a paper tag on the front with the number 1989, the tag toward the viewer) | Loving: brows up in the middle a little, eyes open and soft on the jar, a small smile | Closed |
| pjb-Aopen | Same as pjb-A | Same | Same | Open, a short phrase |
| pjb-B | Wound up, leaning back onto his back foot | Near arm cocked back at shoulder height holding the jar by its base; far arm out toward the monsters at shoulder height, pointing | Determined: brows drawn down a little, eyes open on the monsters, lips pressed | Closed |
| pjb-C | Release: leaning forward onto his front foot | Near arm thrown forward at shoulder height, fingers open, the hand empty (the jar is gone from it); far arm back at his side | Brows up, eyes slightly wider than normal on the monsters, a small open mouth | Closed |
| pjb-D | Standing, weight back, shoulders dropped | Both hands hanging empty at belly height, fingers loose | Sorry: brows up and together in the middle, eyes open on where the jar went, the mouth a small round O | Closed |
| pjb-Dopen | Same as pjb-D | Same | Same | Open, a short phrase |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to pjb-A | The jar comes out from behind his back into both hands at his chest | 0.0 to 0.5 s |
| pjb-A to pjb-B | He winds up: the near arm cocks back with the jar and the far arm points | 2.6 to 3.2 s |
| pjb-B to pjb-C | The near arm throws forward and the jar leaves the hand (release 3.4 s) | 3.2 to 3.5 s |
| pjb-C to pjb-D | The arm comes down and he settles back, staring at his empty hands | 4.4 to 5.0 s |
| pjb-D to standing | His hands hang at his sides and he straightens up | 6.4 to 7.0 s |

Props: **pjb-prop-jar** (the same jar as in pjb-A, painted whole on its own: red pickled peppers in brine, the lid on, the paper tag with the number 1989, tilted a little as if flying; it must match the keyframe's jar exactly), **pjb-prop-burst** (a painted round burst of red pickle brine and orange fire with a few red pepper bits, whole, centred). The video shows the jar only until it leaves his hand: Claude erases it from the clip from the release frame (Tom's standing rule that a thing leaving the hand is drawn by the game; a glass jar with red peppers is a new erase case, so Claude adds the rule and looks at the sheet before any paid step). The game flies the jar in a high arc over the family's heads to the monster row from 3.4 s, bursts it on all foes at 4.4 s (the hit, a Sizzle blast, Toasty upgraded to Five-Alarm Burn) and fades the burst by 5.6 s. Skip: the painted `art/vfx/pepper-flame` exists; nothing else exists for this move. Staging: the jar is held close to his body at chest height; the throw is a shoulder-height reach under 0.4 s; the flight is a high arc above everyone's heads, never through the family; he sends it to the monsters, not to a family member. Not Crushed-Flake Finger Flick (a pinch): a thrown jar.

### Back-Porch Scoville Dare (bsd), Skill 4, 7.0 s

Boppy holds out a red pepper to the monster and dares it to try one, nudging it closer and beckoning; then he shrugs, the pepper gone, as the monster's face goes up in heat. Lines ★ "Grew this one myself! Eat up, slimy!" from 0.7 s for 2.0 s, then "Mild for company. I checked this time." from 4.5 s for 2.0 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| bsd-A | Standing, leaning a little toward the monster | Near arm half out at chest height holding a fat red garden hot pepper by its stem, offering it to the monster; far hand on his belly | Friendly: brows up, eyes open on the monster, a big sweet grin | Closed |
| bsd-Aopen | Same as bsd-A | Same | Same | Open, a short phrase |
| bsd-A2 | Same body as bsd-A | Near arm pushed a hand's width further out, the pepper nearer the monster; far hand held out at waist height, palm up, fingers curling (come on) | Same | Closed |
| bsd-B | Standing, shoulders raised in a shrug | The pepper gone; both hands out at hip height, palms up | Innocent: brows up, eyes open on the monster, a small sweet closed-lip smile | Closed |
| bsd-Bopen | Same as bsd-B | Same | Same | Open, a short phrase |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to bsd-A | The pepper comes out from behind his back and his near arm offers it toward the monster | 0.0 to 0.6 s |
| bsd-A to bsd-A2 | The pepper nudges a hand's width toward the monster as the far hand beckons (played forward, back, forward: three nudges) | 2.7 to 3.8 s |
| bsd-A2 to bsd-B | The pepper goes behind his back as both hands open at his hips and his shoulders shrug (the heat lands at 4.4 s) | 3.8 to 4.4 s |
| bsd-B to standing | His hands drop and hang at his sides | 6.5 to 7.0 s |

No new prop pictures. The game bursts the painted `art/vfx/sizzle-wave` and `pepper-flame` in front of the monster at 4.4 s (the hit, a heavy Sizzle and Racket punch, Toasty and the Dared pill). Skip: the painted `sizzle-wave` and `pepper-flame` exist. Staging: the pepper is held at chest height close to his body and the beckoning hand stays at waist height; the dare never reaches toward a family member; the move plays at his spot. Not It's Nothing, It's Fine Chomp (he eats it): he offers it and walks away from it.

### The Ghost One That Looks Back (gpl), Capstone, 10.0 s after the 1.5 s banner

The battle dims into his dark back garden. Boppy holds out an open, empty palm and the forbidden ghost pepper from the back garden floats up over it, its face looking back at him; he shoves his hands at the monsters, the pepper roars a cone of fire across them, and he clutches his stomach. Line ★ "Ghost pepper! Nobody stop me! Ohh, somebody stop me." from 0.8 s for 4.0 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| gpl-A | Standing, head tipped down toward his near hand, shoulders a little hunched | Near hand held out in front of his chest, palm up, fingers open and empty (nothing in it; the game puts the pepper there); far hand at his side | Wary respect: brows up and together a little, eyes open and down on the palm, lips slightly parted | Closed |
| gpl-Aopen | Same as gpl-A | Same | Same | Open, a short phrase |
| gpl-B | Leaning forward onto his front foot, chest out | Both arms pushed forward at shoulder height, hands open, palms toward the monsters | Brows up, eyes slightly wider than normal on the monsters, lips pressed | Closed |
| gpl-Bopen | Same as gpl-B | Same | Same | Open, shouting |
| gpl-C | Bent a little at the waist, weight back | Both hands flat on his belly, elbows in | A comic wince: brows up in the middle, eyes open and sad, lips pressed | Closed |
| gpl-Copen | Same as gpl-C | Same | Same | Open, mid-word |
| gpl-D | Standing tall, chest out | Both hands on his belt; nothing held | Steady: brows level, eyes open on the monsters, a closed-lip smile | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to gpl-A | The near hand comes up to his chest, palm up, and his head tips toward it | 0.0 to 0.7 s |
| gpl-A to gpl-B | Both arms push forward toward the monsters (the cone roars from 2.6 s) | 1.9 to 2.5 s |
| gpl-B to gpl-C | His hands come back to his belly and he doubles over a little | 3.4 to 4.0 s |
| gpl-C to gpl-D | He straightens up and his hands move to his belt | 5.2 to 5.9 s |
| gpl-D to standing | His hands drop and hang at his sides | 7.4 to 8.2 s |
| standing idle (the game's own idle video, not a bridge) | He stands on his battle idle while the fire fades and the party returns | 8.2 to 10.0 s |

Props: **gpl-prop-garden** (a painted dim back-garden backdrop at night: rows of tall pepper plants with red fruits, a wooden fence and a single porch-lamp pool of warm light, deep blue-black, no words, filling the whole canvas edge to edge), **gpl-prop-cone** (a painted roaring cone of ghostly red-orange fire, wide at one end, pale smoky edges with a few white-hot cores, see-through at the edges, whole). After the 1.5 s banner the game dims the battle and fades the garden in at 0.2 s, floats the existing painted ghost pepper (`art/vfx/ghost-pepper`, the pepper with a face) up over his palm at 1.0 s, swells it, roars the cone across every monster from 2.6 s (the hit on all foes, a heavy Sizzle blast, Composure down), ticks the burns twice at 6.0 s and 6.5 s with the painted `pepper-flame`, and fades everything out by 9.4 s. Skip: the painted `art/vfx/ghost-pepper` exists and stays (Tom's eye E50); the old Battle 2 icons `art/props/boppy/fa_ghost` and `fa_fire` are retired. Staging: a full-screen experience (Tom's eye E25): the dim, the garden and the music are the game's; the pepper floats off his palm and the cone goes toward the monsters, never through the family; both hands push forward at shoulder height briefly. His belly clutch is his own comic complaint, in his own voice. Not Wardens Iron Gate (a set piece): a pepper and a cone of fire.

## Boat Angler

Boppy on his Long Island Sound skiff: a short boat rod, a tackle box, a chum bucket and the throttle. Rods and boat gear appear only in this Vibe. Six moves, 26 keyframes, 9 prop pictures. Folder `art/raw/keyframes/boppy-boat-angler/`.

### Choppy-Water Cast (cwc), Basic, 4.0 s

Boppy casts a boat rod at the monster, snaps it back to set the hook and twists, then clutches his stomach; a painted lure flies out, hooks the monster and drags it forward. Line ★ "Set the hook! Ooh, too much twisting. My stomach!" from 1.2 s for 2.4 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| cwc-A | Standing, weight on his back foot, leaning back, facing the monsters | Near hand grips a short heavy boat rod (about three and a half feet, dark graphite, a cork grip and a chunky reel under it) at hip height, the rod tip pointing back over his shoulder at about 60 degrees up; far hand on the rod's butt at his belt | Ready: brows level, eyes open on the monsters, mouth set | Closed |
| cwc-B | Leaning forward onto his front foot | Near arm out toward the monster at chest height, the rod pointing forward and up at about 45 degrees; far hand on the rod's butt at his belt | Delighted: brows up, eyes open on the monsters, a bright grin | Closed |
| cwc-C | Leaning back hard, weight on his back foot | The rod pulled up and back and bent in a curve, both hands on it (near hand at the reel, far hand at the butt) | Straining but warm: brows drawn down a little, eyes open on the monsters, teeth together in a grin | Closed |
| cwc-Copen | Same as cwc-C | Same | Same | Open, shouting |
| cwc-D | Standing, bent a little forward at the waist | Rod hanging down in the near hand along his leg, the tip pointing down; far hand flat on his belly | A wince-grin: brows up in the middle, eyes open, a wide grin | Closed |
| cwc-Dopen | Same as cwc-D | Same | Same | Open, mid-word |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to cwc-A | The rod comes out from behind his back into both hands and he leans back to cast | 0.0 to 0.45 s |
| cwc-A to cwc-B | The near arm snaps forward and the rod swings out (the lure leaves at 0.7 s) | 0.45 to 0.75 s |
| cwc-B to cwc-C | He pulls the rod up and back and it bends (hook set 1.4 s) | 1.2 to 1.5 s |
| cwc-C to cwc-D | The rod comes down along his leg and the far hand goes to his belly | 2.3 to 2.8 s |
| cwc-D to standing | The rod goes behind his back and he straightens up | 3.6 to 4.0 s |

Props: **cwc-prop-lure** (a painted silver fishing lure with a red tail and a treble hook, side-on, large and whole, centred). The game draws the fishing line from the rod tip, flies the lure from 0.7 s to the monster, hooks it at 1.4 s (the hit, a light Drench punch, Drenched) and pulls a back-row monster to the front, with the painted `art/vfx/drench-splash` at the hit. Skip: the painted `drench-splash` exists; the old Battle 2 icons `art/props/boppy/fishing_rod` and `bobber` are retired. Staging: rods and boat gear appear only in this Vibe (the Canon Lock); the rod is the longest prop in this brief and its tip stays fully inside the canvas in every frame; the cast points forward and up at chest height and the rod rises above Rose's head, never through it. Not Lead-Sinker Boat Slam (a swung box): a cast and a hook.

### Lead-Sinker Boat Slam (lsb), Skill 1, 5.0 s

Boppy runs up to the monster, swings a heavy steel tackle box at it and a lead sinker crashes down with it, then warns it to mind his good sinkers. Line (draft): "Mind my good sinkers!" from 2.4 s for 1.2 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| lsb-A | Wind-up, weight on his back foot, leaning back, facing the monster | Near hand holds a steel-grey tackle box (about a foot and a half long, orange latches, a carry handle) by its handle, hanging back behind his hip; far arm out toward the monster at waist height for balance | Determined: brows level, eyes open on the monster, mouth set | Closed |
| lsb-B | Follow-through, leaning forward onto his front foot | Near arm swung forward and across at waist height, the box at the end of the arm out toward the monster; far hand on his belt | Pleased: brows up a little, eyes open on the monster, a small grin | Closed |
| lsb-Bopen | Same as lsb-B | Same | Same | Open, short words |

| Bridge | The one action | On screen |
| --- | --- | --- |
| run video (the game, not a bridge) | His own run video carries him to the monster and, at the end, home (0.45 s in, 0.38 s home) | 0.0 to 0.45 s, and 4.62 to 5.0 s |
| standing to lsb-A | The tackle box comes out from behind his back to hang at his hip and he leans back to wind up | 0.45 to 1.05 s |
| lsb-A to lsb-B | The near arm swings the box forward and across (hit 2.3 s) | 2.0 to 2.35 s |
| lsb-B to standing | The box goes behind his back and he straightens up | 3.6 to 4.5 s |

Props: **lsb-prop-sinker** (a painted heavy lead fishing sinker: a dull grey teardrop with a metal loop at the top, side-on, large, whole, centred). The game drops the sinker on the monster at 2.3 s with a painted burst (the hit, a Clobber punch, 25% harder against a Drenched or hooked foe) and fades it by 3.0 s. Skip: the painted `clobber-impact` exists; nothing else exists for this move. Staging: he runs in; the box swings at waist height, never overhead; the tackle box is gear, not food. Not Choppy-Water Cast (a cast rod): a swung tackle box.

### Chum-Bucket Wake Splash (cbw), Skill 2, 5.0 s

Boppy sloshes a bucket of ripe chum water out at the monster row and pinches his nose; a painted arc of salty grey-green water drenches the row. Line (draft): "Chum's away! Stand back!" from 0.7 s for 1.5 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| cbw-A | Standing, weight on his back foot, facing the monsters | Near hand holds a white five-gallon bucket by its rope-and-wood handle at hip height close to his body, the open mouth toward the monsters; far hand on his thigh | Ready and mischievous but warm: brows up, eyes open on the monsters, a big grin | Closed |
| cbw-Aopen | Same as cbw-A | Same | Same | Open, short words |
| cbw-B | Leaning forward onto his front foot | Near arm swung forward at waist height, the bucket tipped mouth-first toward the monsters; far hand on his thigh | Pleased: brows up, eyes open on the monsters, a big grin | Closed |
| cbw-C | Standing, leaning away from the bucket | Bucket hanging in the near hand at his side; far hand pinching his own nose (thumb and first finger on the bridge of the nose) | Brows up, eyes shut, mouth closed in a grimace | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to cbw-A | The bucket comes out from behind his back to hang at his hip | 0.0 to 0.6 s |
| cbw-A to cbw-B | The near arm swings the bucket forward and tips it (the splash lands at 2.55 s) | 2.2 to 2.6 s |
| cbw-B to cbw-C | The bucket drops to his side and the far hand goes to his nose | 3.4 to 4.0 s |
| cbw-C to standing | The bucket goes behind his back and his arms hang at his sides | 4.4 to 5.0 s |

Props: **cbw-prop-slosh** (a painted arc of grey-green salty seawater sloshing out sideways, with a spray of droplets and see-through edges, no fish or food in it, whole). The game flies the slosh from the bucket's mouth across the monster row at 2.55 s (the hit, a standard Drench sweep, Drenched and Evasion down) with the painted `art/vfx/drench-splash` on every monster in the row, and fades them by 3.8 s. Skip: the painted `drench-splash` exists; nothing else exists for this move. Staging: chum is bait for the monsters, not food for him; the bucket stays at hip height close to his body; nothing is stuck on a monster, the water lands in front of it and on the ground at its feet. Not Lead-Sinker Boat Slam (a swung box): a sloshed bucket.

### Trophy Striper Haul (tsh), Skill 3, 7.0 s

Boppy hooks something huge, leans back and hauls with all his might, then heaves; a giant striped bass leaps up over the monsters and slams down on the row, and he holds his hands apart to show how big it was. Line ★ "Big one! Biggest one! Somebody get the camera!" from 0.8 s for 3.2 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| tsh-A | Leaning back onto his back foot, facing the monsters | Both hands on a short heavy boat rod (about three and a half feet, dark graphite, a cork grip and a chunky reel under it) (near hand at the reel, far hand on the butt) at hip height, the rod bent in a hard curve toward the monsters, the tip pointing forward and down at about 20 degrees | Straining but warm: brows drawn down a little, eyes open on the monsters, teeth together in a grin | Closed |
| tsh-Aopen | Same as tsh-A | Same | Same | Open, shouting |
| tsh-B | Leaning back even further | Rod hauled up toward his chest and bent, the tip pointing forward and up at about 50 degrees; both hands on it as before | Straining: brows up, eyes open on the monsters, a wide open grin of effort | Closed |
| tsh-Bopen | Same as tsh-B | Same | Same | Open, shouting |
| tsh-C | The heave: leaning forward onto his front foot | Rod swept forward and up at about 60 degrees and straight (the weight is gone), both arms out in front of him at chest height | Bright: brows up, eyes open on the monsters, a big open grin | Closed |
| tsh-D | Standing, chest out | The rod gone behind his back; both hands held out apart at chest height, palms facing each other about as far apart as his shoulders are wide (the size of the fish) | Delighted: brows up, eyes bright and open, a very big grin | Closed |
| tsh-Dopen | Same as tsh-D | Same | Same | Open, mid-word (used by lsl) |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to tsh-A | The rod comes out from behind his back into both hands and bends as he sets his feet and leans back | 0.0 to 0.7 s |
| tsh-A to tsh-B | He hauls the rod up and back and leans further back | 2.0 to 2.6 s |
| tsh-B to tsh-C | He heaves the rod forward and up and leans onto his front foot (the fish slams at 4.8 s) | 4.0 to 4.4 s |
| tsh-C to tsh-D | The rod goes behind his back and both hands spread apart at chest height | 5.2 to 5.9 s |
| tsh-D to standing | His hands drop and hang at his sides | 6.4 to 7.0 s |

Props: **tsh-prop-striper** (a painted big striped bass leaping, side-on with a slight three-quarter turn: dark stripes along a silver-green flank, mouth open, tail up, whole, filling most of the canvas). The game arcs the striper from the end of the line high over the monster row from 4.4 s and slams it down at 4.8 s (the hit, a Drench and Clobber blow on one row, or all foes at Tally 2 or more) with the painted `drench-splash`, and fades it by 6.0 s. Skip: the painted `art/vfx/pier-leviathan` (pilings and a folding chair under a leaping fish) is not used by this move and its code-drawn set piece `setpiece_cattail_pier_leviathan` is retired for both tsh and lsl, because the fish cannot be lifted off the pilings; the old Battle 2 icons `giant_catfish`, `folding_chair` and `fishing_rod` stay retired. Staging: the rod is bent and the tip can rise above his head, but both arms stay below his head; the rod tip stays inside the canvas; the fish is a high arc above everyone's heads to the monsters. Not Choppy-Water Cast (a first cast): a haul and a big fish.

### Twin-Throttle Sound Swell (tsw), Skill 4, 7.0 s

Boppy grips two throttles and shoves them forward, shouting for everyone to hold their hats; a painted boat wake foams across the grass, the family jumps forward on the turn bar and a sea-spray bubble wraps around him. Line (draft): "Hold your hats!" from 0.8 s for 1.0 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| tsw-A | Knees a little bent, planted stance, facing the monsters | Both fists closed around two unseen upright levers at belt height in front of him, elbows bent, the fists close together; nothing held | Alert and happy: brows up a little, eyes open on the monsters, a small grin | Closed |
| tsw-Aopen | Same as tsw-A | Same | Same | Open, shouting |
| tsw-B | Leaning forward onto his front foot | Both fists pushed forward to full arm's length at belt height, the same levers pushed ahead | Thrilled: brows up, eyes open, a big open-mouth grin | Closed |
| tsw-C | Standing, shoulders hunched, braced into the wind | Near hand holds the front of his cap's brim at forehead height; far hand on his hip | Eyes closed, brows up, a big grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to tsw-A | His knees bend and both fists come up to belt height as if gripping the levers | 0.0 to 0.6 s |
| tsw-A to tsw-B | Both fists push forward to full arm's length (the wake starts at 2.7 s) | 2.0 to 2.7 s |
| tsw-B to tsw-C | The near hand goes up to his cap's brim and he hunches against the wind | 4.2 to 4.9 s |
| tsw-C to standing | The hand comes down from the cap and his arms hang at his sides | 6.0 to 7.0 s |

Props: **tsw-prop-wake** (a painted white boat wake: two long curling foam trails spreading in a V with spray, lying on the ground in the floor's perspective, whole, edge to edge on the canvas), **tsw-prop-spray** (a painted see-through dome of blue-white sea spray: droplets and foam arcs forming a bubble, whole, centred). The game foams the wake across the open grass from his side toward the monsters from 2.7 s to 5.0 s, streams the painted `art/vfx/timeline-chevrons` in a high arc above everyone's heads to the family (everyone moves 15 ticks up the turn bar) and wraps the spray dome around him at 3.0 s (the 25% shield) until 6.0 s. Skip: the painted `timeline-chevrons` exist; nothing else exists for this move. Staging: both fists stay at belt height, below Rose's head; the cap hold is at forehead height and his arm stays below the top of his head; the wake lies on the open grass and the chevrons fly above heads, nothing reaches toward a family member. Not Long Island Sound Leviathan (a surging boat): a throttle shoved forward.

### Long Island Sound Leviathan (lsl), Capstone, 10.0 s after the 1.5 s banner

The battle dims into the Sound at dusk. Boppy spreads his arms to show how big the fish was, grabs the rod and tells the kids to stand back; his boat surges across the far water, a whale-sized fish breaches onto every monster, and this time it really was that big. Lines ★ "Told you the fish was THIS big! Stand back, kids!" from 0.9 s for 2.7 s, then "It was THIS big! I told you it was THIS big!" from 6.6 s for 2.4 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| lsl-E | Standing, chest out, chin lifted | Both arms out to the sides at shoulder height, hands open, palms forward, wider than his body (the THIS big spread); nothing held | Proud and warm: brows up, eyes bright and open, a big grin | Closed |
| lsl-Eopen | Same as lsl-E | Same | Same | Open, shouting |
| tsh-A, tsh-Aopen, tsh-B, tsh-C, tsh-D, tsh-Dopen | Reused from Trophy Striper Haul (painted once, with tsh) | Rod bent and hauled, then the heave, then the hands apart | See tsh | See tsh |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to lsl-E | His arms rise from his sides and spread wide at shoulder height | 0.0 to 0.7 s |
| lsl-E to tsh-A | His arms come in, the rod comes out from behind his back into both hands and bends, and he leans back | 1.9 to 2.6 s |
| tsh-A to tsh-B | Reused tsh bridge: he hauls the rod up and back | 3.6 to 4.3 s |
| tsh-B to tsh-C | Reused tsh bridge: he heaves the rod forward (the leviathan breaches at 5.2 s) | 5.0 to 5.4 s |
| tsh-C to tsh-D | Reused tsh bridge: the rod goes behind his back and both hands spread apart at chest height | 6.5 to 7.2 s |
| tsh-D to standing | Reused tsh bridge: his hands drop and hang at his sides | 9.0 to 10.0 s |

Props: **lsl-prop-skiff** (a painted center-console fishing skiff: white hull with a blue stripe, a console, a rod holder and an outboard motor, side-on with a slight three-quarter turn, whole, no lettering), **lsl-prop-leviathan** (a painted whale-sized striped bass breaching: huge dark stripes along a silver-green flank, mouth open, diving down toward the lower part of the canvas, whole, no pilings or boat in the picture), **lsl-prop-sound** (a painted Long Island Sound backdrop at dusk: calm grey-blue water to a distant low shoreline, a pale orange sky edge, no boats, no words, filling the whole canvas edge to edge). After the 1.5 s banner the game dims the battle and fades the Sound in at 0.2 s, surges the skiff across the far water behind the monsters from 0.8 s to 5.0 s, breaches the leviathan onto every monster at 5.2 s (the hit on all foes, a heavy Drench blast, 25% harder per Tally spent, Composure down) with the painted `drench-splash`, and fades everything out by 9.4 s. The picture reused from tsh is the same figure keyframes, so the first and last pictures of every reused bridge are unchanged. Skip: the code-drawn `setpiece_cattail_pier_leviathan` is retired by this move; the painted `art/vfx/pier-leviathan` stays unused; tsh-A, tsh-Aopen, tsh-B, tsh-C, tsh-D, tsh-Dopen and their four bridges are reused, not made again. Staging: a full-screen experience (Tom's eye E25): the dim, the Sound, the skiff and the music are the game's; the skiff crosses the far water behind the monsters and never comes through the family; his spread arms are at shoulder height and brief. Not Trophy Striper Haul (a big catch on one row): a boat and a leviathan on every monster.

## Boppy's new lines

| Move | Line | Start, length | Source |
| --- | --- | --- | --- |
| Warden's Nightstick Rap | "Hah! Still got it. Ooh. My stomach." | 1.5 s, 1.8 s | ★ Boppy's own line (`basic` in data/lines.js) |
| Brass-Keyring Jingle | "Jingle, jingle. Eyes on the keys!" | 0.95 s, 1.7 s | Draft |
| "Nobody Gets Past Me!" | "Nobody gets past me! NOBODY!" | 0.7 s, 2.2 s | ★ Boppy's own line (`roar` in data/lines.js) |
| Cellblock Roll-Call Whistle | "Headcount, again. Nobody move while I count." | 0.7 s, 2.8 s | ★ Boppy's own line (`headcount_again` in data/lines.js) |
| 1970 Cross-Country Story | "In nineteen seventy, before everybody walked so fast..." then "Nineteen seventy! Up the hills, and nobody caught me!" | 0.7 s, 2.4 s; 3.4 s, 2.6 s | ★ Boppy's own lines (`nineteen_seventy`, `xc_ult` in data/lines.js) |
| Warden's Iron Gate | "Lockdown! The deputy warden says nobody gets out!" then "Everybody slow down. My family goes first!" | 0.8 s, 2.7 s; 7.0 s, 2.0 s | ★ Boppy's own lines (`lockdown`, `everybody_waits` in data/lines.js) |
| Seeds of Trouble | "Seeds of trouble. I grew these myself." | 0.7 s, 1.7 s | ★ Boppy's own line (`seeds_of_trouble` in data/lines.js) |
| "It's Nothing, It's Fine" Chomp | "It's nothing." then "It's fine. It's the humidity." | 0.7 s, 0.8 s; 3.1 s, 1.5 s | Draft |
| Crushed-Flake Finger Flick | "Pinch of flakes. Eyes open!" | 0.7 s, 1.5 s | Draft |
| 1989 Pickle-Jar Bomb | "Nineteen eighty-nine! I've been saving this!" then "That was my good jar." | 0.6 s, 2.0 s; 5.0 s, 1.4 s | Draft |
| Back-Porch Scoville Dare | "Grew this one myself! Eat up, slimy!" then "Mild for company. I checked this time." | 0.7 s, 2.0 s; 4.5 s, 2.0 s | ★ Boppy's own lines (`hotpepper`, `mild_for_company` in data/lines.js) |
| The Ghost One That Looks Back | "Ghost pepper! Nobody stop me! Ohh, somebody stop me." | 0.8 s, 4.0 s | ★ Boppy's own line (`ghost` in data/lines.js) |
| Choppy-Water Cast | "Set the hook! Ooh, too much twisting. My stomach!" | 1.2 s, 2.4 s | ★ Boppy's own line (`cast` in data/lines.js) |
| Lead-Sinker Boat Slam | "Mind my good sinkers!" | 2.4 s, 1.2 s | Draft |
| Chum-Bucket Wake Splash | "Chum's away! Stand back!" | 0.7 s, 1.5 s | Draft |
| Trophy Striper Haul | "Big one! Biggest one! Somebody get the camera!" | 0.8 s, 3.2 s | ★ Boppy's own line (`bigcatch` in data/lines.js) |
| Twin-Throttle Sound Swell | "Hold your hats!" | 0.8 s, 1.0 s | Draft |
| Long Island Sound Leviathan | "Told you the fish was THIS big! Stand back, kids!" then "It was THIS big! I told you it was THIS big!" | 0.9 s, 2.7 s; 6.6 s, 2.4 s | ★ Boppy's own lines (`fish_ult`, `gotaway` in data/lines.js) |

A draft line goes into the game only after Tom approves it, wired to its move in the same change (no unused voice). The ★ lines are already in the game word for word; their lengths above are estimates until the take is measured. Boppy's other canon lines (`praise`, the `dc` and `tombo` lines, `greet`, `join`, `pepper`, `recliner`, `cap_swat`, `patient_angler`, `grumble`, `hurt`, `low`, `ko`, `win`, `trackstar`, `five_alarm_jar` and the rest) belong to retired moves, Tombos or his standard moments and are not used here; `five_alarm_jar` repeats the `ghost` text.

## After delivery

Once a move's zip is in the chat, Claude takes the move the rest of the way (the Delivery steps above). Tom's next look is the raw bridges of that move, then the Vibe's reel in the game.
