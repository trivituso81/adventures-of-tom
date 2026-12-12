# TNB keyframe brief

Dec 10, 2026 · for Tom Rivituso · repo copy: `claude/studio/tnb-keyframe-brief.md`

## What this brief is for

This brief lists every keyframe and prop picture needed for all three of TNB's battle Vibes: Ceramicist (6 moves), Longboarder (6 moves) and Pizza King (6 moves). Gemini paints them one move at a time; Claude turns them into the animation. None of TNB's 18 moves plays a clip Tom made himself, so all 18 are briefed. Two moves still play old art-factory drafts (Center the Bowl and the Colossal Speckled-Clay Planter); this set retires them, it does not patch them.

**The game.** The Adventures of Tom is a phone RPG starring Tom's real family, painted in a realistic caricature style: an oversized head, a slim body, soft shading and warm light from the upper left. TNB is Tom's boyfriend: 5 ft 10, a potter, a longboarder who rides the LA Metro instead of driving, a wardrobe runner on film sets, a server at a Michelin-star restaurant, and a man with strong opinions about pizza (he makes his own, likes a cheap slice and a fancy pie, Chicago and New York both). Super chill and laid-back: in a fight his calm in front of impossible things is the joke. He reacts late and small, and he loves a pun.

**How a battle move is built.** A move is a short timeline, 4 to 10 seconds long:

1. **Keyframes:** still pictures of TNB in each key pose of the move. These are what this brief asks for.
2. **Bridges:** a video model animates between two keyframes. The first and last frame of each bridge video are the two keyframes, exactly. Each bridge is one action, about 0.92 s as made, then sped up or slowed in the game (never faster than about 4 times). A bridge can also be played backward for free.
3. **What the game draws:** anything that leaves TNB's hands or is not part of his body: a flying lump of clay, a kiln, a potter's wheel, an e-bike, a self-driving car, a train, a pizza in flight, a rope of cheese, bursts, glows. The game draws these over the video from separate prop pictures. They never appear in a keyframe except while held.
4. **Mouths:** when TNB speaks in a held pose, the game swaps two pictures of that pose, mouth closed and mouth open. The open picture differs from the closed one at the mouth only.
5. **Travel:** when TNB runs to a monster, the game carries him with his own run video. When he rides his longboard to a monster, the game slides his riding keyframe across the field (a rider stands still on a rolling board). Every keyframe stays on the anchor's spot; a bridge never travels.

**How to read a move entry.** Each move has:

- the story in one line, its length and its spoken line with its start time and length (★ marks TNB's own line from the game, word for word; every other line is a draft until Tom approves it);
- a table of keyframes, each with a file name, the pose, the hands and prop, the face and the mouth;
- a table of bridges: which keyframe to which, the one action, and when it shows on screen;
- the prop pictures to paint separately, and what already exists and is skipped;
- staging constraints and earlier notes, so the new keyframes avoid known problems.

**Standing** means TNB's own standing pose, the anchor below. Every TNB move starts and ends on it, empty-handed: every held prop comes out from behind his back in the first bridge and goes back behind his back in the last one. Three small things come out of a pocket instead (the test tile, his phone and his TAP card, see the rules).

## Kept and briefed: the split

Kept (a clip Tom made himself, `art/raw/clips/own-tnb-*.mp4`, wired in a move's assembly): **none.** Tom's own TNB videos are his standard poses only (idle, run, hit, dodge, knocked out, victory); no move file of his has an assembly. All 18 moves are briefed here.

| Vibe | Slot | Move (id) | Code | Plays today |
| --- | --- | --- | --- | --- |
| Ceramicist | Basic | Wheel-Thrown Lump (`wheel_thrown_lump`) | wtl | His stand-in strike video |
| Ceramicist | Skill 1 | Bisque-Shard Sling (`bisque_shard_sling`) | bss | Nothing of its own (new in spec v12.1) |
| Ceramicist | Skill 2 | Center the Bowl (`center_the_bowl`) | ctb | Old art-factory draft `pf_tnb_cer_s1`, retired by this set |
| Ceramicist | Skill 3 | Stoneware Slip Splash (`stoneware_slip_splash`) | sss | Nothing of its own (new in spec v12.1) |
| Ceramicist | Skill 4 | Three-AM Kiln Firing (`three_am_kiln_firing`) | tak | His stand-in cast video |
| Ceramicist | Capstone | Colossal Speckled-Clay Planter (`grand_amphora_masterpiece`) | scp | Old art-factory draft `pf_tnb_cer_cap` and the code-drawn Greek amphora, retired by this set |
| Longboarder | Basic | Longboard Push & Carve (`longboard_push_and_carve`) | lpc | His stand-in strike video |
| Longboarder | Skill 1 | E-Bike Tag-Along (`e_bike_tag_along`) | ebt | His stand-in give video |
| Longboarder | Skill 2 | Metro TAP-Card Hop (`metro_tap_card_hop`) | mth | Nothing of its own (new in spec v12.1) |
| Longboarder | Skill 3 | Crosswalk Kickturn Spray (`crosswalk_kickturn_spray`) | cks | Nothing of its own (new in spec v12.1) |
| Longboarder | Skill 4 | Waymo Tailgate Rescue (`waymo_tailgate_rescue`) | wtr | His stand-in cast video and the code-drawn SUV, retired by this set |
| Longboarder | Capstone | Baxter Hill Longboard Express (`baxter_hill_longboard_express`) | bhe | His stand-in cast video and the code-drawn train, retired by this set |
| Pizza King | Basic | Fridge-Light Cold Slice (`flashlight_under_chin`) | fcs | His stand-in cast video |
| Pizza King | Skill 1 | You Gotta Fold It (`flying_popcorn_jump_scare`) | ygf | His stand-in throw video |
| Pizza King | Skill 2 | Pizza-Wheel Slice Cut (`pizza_wheel_slice_cut`) | pwc | Nothing of its own (new in spec v12.1) |
| Pizza King | Skill 3 | Chicago Cheese Pull (`dont_go_in_the_basement`) | ccp | His stand-in cast video |
| Pizza King | Skill 4 | Brick-Oven Peel Toss (`brick_oven_peel_toss`) | bpt | Nothing of its own (new in spec v12.1) |
| Pizza King | Capstone | Compliments of the Chef (`act_three_mask_reveal`) | cot | His stand-in cast video |

No code clashes with Grace's (bbp, nsp, smb, csp, bbu, gss, gbf, sst, ovs, scb, bgt, mpm, jhc, fse, hip, srb, gsp, tte), Rose's (gbp, phc, bst, fil, njb, rst, bas), Deedee's (wsp, tls, wfh, tbb, lyf, pws, lps, dmb, asw, ccm, wbt, tmb, wst, tlp, wam, wop, bcs, fsd) or Tom's studio codes (ct, cc, sg, ho, kc, ss, spb, pdw, ptb, hdb, tts).

## TNB character lock

**The anchor.** `art/raw/stage/studio-tnb-idle-grey.png` in `trivituso81/adventures-of-tom` (branch `main`). Public link to attach to Gemini: https://raw.githubusercontent.com/trivituso81/adventures-of-tom/main/art/raw/stage/studio-tnb-idle-grey.png

It is the first frame of his battle idle video (`art/raw/clips/own-tnb-idle-t1.mp4`, the idle the game plays), keyed from magenta onto flat #808080 by `tools/clip-bake/grace_anchor.py` with nothing moved or scaled. His own videos are 730 px wide (everyone else's are 720), so the tool cuts 5 px of magenta screen off each side and nothing of him: the anchor's x is the video's x minus 5. The tool reproduces the file byte for byte. `piccheck --feet 1103` PASS (no ghost shapes, flat border, feet row).

| Measure (720 x 1280 canvas) | Value |
| --- | --- |
| Canvas | 720 x 1280 PNG, flat #808080 to every edge |
| Feet row (lowest boot sole) | y 1103 |
| Top (top of his hair) | y 328 |
| Figure height | 776 px |
| Feet x-centre (the two boots) | x 338.5 (boots span x 215 to 462) |
| Figure x-centre (widest extent) | x 356.5 (figure spans x 215 to 498) |
| Head (top of hair to chin) | about 0.32 of his height (bearded chin near y 575) |

**Body and face.** A man in his thirties in the game's caricature proportions: a big head (about a third of his height), a slim body. Long, wavy, honey-brown hair to his shoulders, swept back off his forehead, tucked behind his near ear and falling loose over his far ear. A short full beard and moustache a shade darker than his hair. Blue-grey eyes, straight brows, a straight nose, a small relaxed closed-lip smile. He stands relaxed, feet a little apart, both arms hanging loose at his sides with the hands softly curled, three-quarter view facing the viewer's left, chin level.

**Default outfit (every frame of every Vibe).**

| Item | Lock |
| --- | --- |
| Shirt | Plum-purple and dark brown buffalo-check flannel shirt, buttoned, untucked, two chest pockets with button flaps, sleeves rolled up to just below the elbows |
| Under it | A dark charcoal t-shirt showing at the open collar |
| Jeans | Faded brown-taupe straight jeans, front pockets and back pockets, the hems turned up once at the ankle |
| Boots | Tan leather lace-up work boots with darker brown soles |
| Never | No hat, beanie, helmet, glasses, apron, watch, bracelet, ring, necklace, logos or words |

**The near-hand marker.** TNB wears nothing on either wrist or hand (no watch, bracelet or ring), so he has no mark like Tom's watch or Grace's bangles. The clearest near-side mark is his **ear**: his near ear shows, with his hair tucked behind it, and his far ear is hidden under his hair. The sheets call the near hand (the one on the picture's right, closest to the viewer) the **ear-side hand**, as Rose's sheets do, and the other one the **far hand**. Every keyframe says what both hands do. A prompt names the hand by the ear side, never by left or right: write "the hand on the side of his visible ear".

## Per-Vibe outfit locks

| Vibe | Anchor | Why |
| --- | --- | --- |
| Ceramicist | Base anchor `studio-tnb-idle-grey.png`. No Vibe anchor. | The clay is the costume; no potter's apron. |
| Longboarder | Base anchor `studio-tnb-idle-grey.png`. No Vibe anchor. | The longboard is the costume; no helmet. |
| Pizza King | Base anchor `studio-tnb-idle-grey.png`. No Vibe anchor. | The pizza is the costume; no apron, no server's jacket. |

Decision (Claude's): no Vibe outfits for TNB. Every move starts and ends on his battle idle video, which is in the flannel shirt and taupe jeans; an apron or a helmet would change his clothes on screen at both ends of every move (Star Baker has exactly this open problem: Tom's apron has no idle video). If a Vibe outfit is wanted later, it needs a new empty-handed anchor `<vibe>-idle.png` AND a matching idle video first.

## Rules for every keyframe

Every keyframe is an edit of TNB's anchor: same canvas, same size, same spot, same look. The video model treats the first and last pictures as fixed, so any drift between keyframes becomes a jump on screen.

| Rule | Detail |
| --- | --- |
| Canvas | 720 x 1280 pixels (portrait 9:16), PNG. A JPEG or a bigger 9:16 picture is fine: Claude converts it. |
| Background | Flat solid grey #808080 to every edge. No floor, no shadow, no gradient, no vignette. |
| Start from the anchor | Edit `studio-tnb-idle-grey.png`. Keep his face, head size, body proportions, hair, beard, outfit and drawing style exactly. Change only what the pose needs. |
| Same size and spot | His lowest boot stays on row 1103, he stays 776 px tall and centred on the same x (feet x-centre 338.5). A crouch, a lean or a lunge bends the body; it never shrinks or moves the figure. On the longboard the board's wheels sit on row 1103 and he stands on the deck, a little higher; he keeps his 776 px body size. |
| Whole body | Head to boots in frame with a clear margin. Nothing cropped, including the longboard, a bucket, a peel or a tray. |
| Facing | He faces the viewer's left in three-quarter view, toward the monsters, as in the anchor. Never turn him to face right, not even on the board. |
| Outfit | The default outfit in every frame (table above). |
| Arms | No arms raised above his head: his head is a third of his height, so a hand above it looks wrong. Every reach, point and wave stays at shoulder height or lower. |
| Props | At most one held prop per keyframe (a pizza in its pan or on its peel or tray is one prop), clearly separate from the body, held the same way in every keyframe of the move. A prop is the real object at a size an adult holds and uses the real way, a little oversized at most. Its working part (the pizza wheel's blade, the bucket's mouth, the slice's tip, the phone's screen) faces the viewer and the monsters. |
| Where a prop comes from | Every held prop comes out from behind his back in the first bridge and is big enough to have been hidden there. Tom's blowtorch, pot lid and sheet pan, and Grace's bao bun, came out from behind the back first time; Grace's small NeeDoh and mochi balls fell into the picture from above three times (`claude/studio/nsp-tries.md`). Three small things come out of a pocket instead: the test tile (bss) from his near back jeans pocket, his phone (ebt) from his near front jeans pocket, and his TAP card (mth) from his far chest pocket. If an entrance still misses twice the same way, the game covers it with a 0.1 s flash and the move starts on keyframe A (Tom's choice for Grace's smb). |
| Faces | Eyes open unless the entry says shut. Clear, warm, easy-going faces in the painted look, the way a real laid-back man makes the face: never cartoonish, manic, scary or smug, never half-closed or sleepy eyes. A surprised face is subtle: brows up a little, eyes a little wider. |
| Mouth | Nothing held in front of his mouth or beard while he speaks. |
| Mouth pairs | Where an entry lists a talk picture (for example wtl-A and wtl-Aopen), the open one is a mouth-only edit: every pixel outside the mouth and jaw identical to the closed one. Claude composites it either way. |
| A hand in a pocket | Where an entry puts a hand in his front jeans pocket, the hand is in to the knuckles, the thumb outside, and the pocket stays where it is on the anchor. |
| Never in a keyframe | Motion lines, blur, sparkles, steam, smoke, sprayed clay, light beams, glows, words, a second copy of a prop, the thing he sends once it leaves the hand, any other person, any vehicle, any floor or setting. |

**Prop pictures** (the things the game draws) follow the same canvas and grey background: one object per file, centred, whole, painted in the same warm painted style as TNB, never a pencil sketch or flat cartoon. The object fills most of the canvas; the game scales it. Label art is original, never a copied brand label or logo. A thing the game lays on the ground (a puddle of clay, a crosswalk, a pizza, a potter's wheel) is painted lying in the floor's perspective, seen from a low three-quarter angle. A vehicle is painted whole, side-on with a slight three-quarter turn, wheels on a level line, no road under it. A backdrop fills the whole canvas edge to edge. A painted sign's words are spelled exactly as the entry writes them (this set has none).

## Staging constraints for TNB (from the real fight)

Measured with `node tools/b3_lineup_test.js --table` (engine/b3-book.js; the party Grace, Tom, Rose, TNB, and his chapter 2 to 4 party Tom, TNB, Nara).

| Constraint | What it means for his keyframes |
| --- | --- |
| His place in the line | With Grace, Tom and Rose, TNB stands fourth and last in the slanted line, in Deedee's place: the nearest to the viewer and the farthest from the monsters (centre x 880, feet at row 512 at 951 x 648). Nobody stands in front of him and he is drawn over everyone; 100% of him shows. With Tom and Nara he stands second (centre x 803, feet at row 474): Nara stands in front of his near side and covers his near boot, and Tom's head is above his shoulder-height reach. |
| His size | About 228 px tall at the iPhone Duo size (951 x 648); Rose is 130 px, Tom 231 px, Deedee 211 px. A held prop must read at that size: a little oversized, a clear shape and colour. |
| Rose is right in front of his far side | Rose stands just ahead of TNB toward the monsters (her box ends where his begins). Because he is taller than Deedee, Rose's head is at his hip-to-chest height. Anything he holds out on his far side at hip, waist or chest height covers Rose's face. A reach toward the monsters goes at shoulder height (just above Rose's head) or low at knee height; at hip, waist and chest height his hands stay close to his body. |
| His near side is the screen's edge | Only about 30 px of screen lie beyond his near side. Anything at reach on his near side is cut off by the edge of the screen. Near-side hands stay close to his body. |
| Things sent to the family | A thing he sends to a family member (the kiln's heat, the clay shield, the e-bike, the tap glow) is game-drawn; anything that flies travels in a high arc above everyone's heads, clear of Tom's head. He never reaches toward the family. |
| No touching | Two family members never touch. Nothing is handed from hand to hand. |
| Running and riding in | Six moves need contact. Four run in with his own run video (0.45 s in, 0.38 s home): fcs, ygf, pwc and the Capstone cot. Two ride in on his longboard (lpc, cks): the game slides his riding keyframe across the field, then his run video takes him home with the board put away. Every other move plays at his spot and stays there (no step forward, Tom's eye E51). |
| Nothing on a monster's body | A monster's head moves inside its video, so clay, slip, light, cheese or a pizza lands in front of it or on the ground line at its feet, never stuck on it. A touch (a splat, a slap, the pie in the face) is a moment of contact, never left on it. |
| Set pieces | A kiln, a potter's wheel, the planter, an e-bike, the self-driving car and the crosswalk stand on the open grass between the family and the monsters, or under the person they are for, never in front of the family's legs (sheet lessons 18 and 19). A big piece comes in from the far grass (it grows as it comes) or from above, never through the family. |
| No arms over his head | See the rules above. |
| Food only in Pizza King | Only fcs, ygf, pwc, ccp, bpt and cot hold food. Ceramicist holds clay and potter's things (clay is not food); Longboarder holds his board, his phone and his TAP card. |
| One figure size | Every keyframe keeps the anchor's 776 px height. |
| Real things, used the real way | A bucket is swung by its handle and bottom, a pizza wheel rolls on the pie, a New York slice is folded lengthwise, a peel launches with a forward push and snap back, a tray is carried flat on the fingertips (Tom's eye E66 to E68). |
| Write what should be seen | Name brows, eyes and mouth plainly; never a novelist's hint, and never "squint", "smug", "stoned" or "sleepy" (Tom's eye E55, E76). His chill is in an easy grin and loose shoulders, not in his eyelids. |
| An attack reads as an attack | Eyes on the monster, the body going toward it, a held hit pose. |
| No overlap with the family's moves | Checked in each entry. The family already has three "pop it straight up to a family member" moves (Grace's NeeDoh, Rose's Backup Lamby, Grace's golden squishy) and Deedee sends things by blowing, bouncing, flipping and steam, so TNB's support moves put something under or beside the person (a potter's wheel, an e-bike, a tap glow) instead of sending an object up. Tom owns doors that shut (Suite Door Slide), a car that skids in (Million Miler Perk) and bread and baking (Star Baker). |

## Delivery

| What | Where and how |
| --- | --- |
| Make | In Gemini, one move at a time: attach `studio-tnb-idle-grey.png` and this brief, ask for that move's keyframes and props by file name. |
| Send | Zip the approved pictures of one move and attach the zip to Claude in the chat with "Keyframes for <move code> attached" (for example "Keyframes for wtl attached"). No github.com upload. |
| Names in the zip | `<move code>-<frame>.png` (or .jpeg), for example `wtl-A.png`, `wtl-Aopen.png`; props `<move code>-prop-<thing>.png`, for example `wtl-prop-lump.png`. |
| Ceramicist folder | `art/raw/keyframes/tnb-ceramicist/` |
| Longboarder folder | `art/raw/keyframes/tnb-longboarder/` |
| Pizza King folder | `art/raw/keyframes/tnb-pizza-king/` |
| Keeping an old picture | Say so instead of sending it again. A picture another move reuses (lpc-A in cks and bhe, ctb-prop-wheel in scp, bss-prop-heat in tak, ebt-prop-beep in mth, ebt-prop-ebike in bhe, pwc-prop-sizzle in bpt) is painted once. |

What Claude does with the zip (free, no spend):

1. **Resize:** every picture to 720 x 1280 PNG (box filter).
2. **Background:** the grey connected to the border, within 14 levels of #808080, snapped to exactly #808080.
3. **Auto-shift:** each figure keyframe is aligned to the anchor (feet row 1103, feet x-centre 338.5) by up to plus or minus 6 px on #808080. A picture more than 6 px off goes back to Tom with the measurement; nothing is redrawn. A wide stance, a lunge, a crouch or a one-foot pose aligns its feet row only; a pose on the longboard aligns by the wheels' lowest row.
4. **Mouth-only composite:** every `*open` picture is lined up to its closed twin on the upper face, then only its mouth and jaw are pasted onto the closed picture (hard outer edge, 4 px feather inside); every other pixel is identical to the closed picture, and the script asserts it.
5. **Props:** resized and background-snapped only.
6. **Check:** `python3 -I tools/polish/piccheck.py --anchor art/raw/stage/studio-tnb-idle-grey.png --feet 1103` on each figure (no ghost shapes, flat background, feet row) and a look at the whole set side by side. A picture that fails goes back to Tom with the reason; nothing is fixed by guessing. Record: `claude/studio/<code>-keyframes-prep.md`.
7. **Commit** the prepped PNGs to the Vibe's folder.

Then the paid steps, each quoted before any spend:

1. **Quote:** Claude writes `claude/studio/<code>-bridges.json` and a plan with each bridge's first frame, last frame, motion prompt and on-screen time, prices it with fal's estimate (H3 Max at 768P bills $0.0736 for a 0.92 s bridge, as measured on Grace's bbp and nsp), says the total in the chat and waits for Tom's OK.
2. **Bridges:** one pass per bridge on fal `minimax/h3-max/image-to-video`, 768P, seed 1, prompt expansion off, first and last frame locked to the two keyframes, physical motion words only (no left or right, no feelings). Every paid request is logged in `claude/studio/fal-spend.json`; Claude alerts Tom when one move passes $2.
3. **Tom's QA:** the raw bridges go to Tom before anything else is paid. A failed bridge gets one retry that changes only the prompt, quoted again; two misses the same way is a stop, and Tom supplies an extra keyframe instead.
4. **Cut-out:** a Bria matte of each bridge Tom passed (about $0.13 each), then the frames are picked and baked.
5. **Wire and test:** the move file is written from the timings below with the props, line and game-drawn effects; a test is added; the move is recorded in real fights at the iPhone Duo size (951 x 648) and scored by a separate critic. TNB's own videos are 730 px wide and the bridges 720: a bridge joins his idle or run video 5 px in from the video's left edge (anchor x plus 5 is video x), so nothing jumps at the join.
6. **Reel:** BATTLE LAB, SOLO, TNB, then REEL plays every finished move of the Vibe in a row.

Rough cost: 56 paid bridges at $0.0736, plus a Bria cut-out each at about $0.13, so about $0.20 a bridge and about $11.40 for all 18 moves, plus any retries. Repeated actions (cones, cuts, sways, dusting, bites and every way back) reuse one bridge played forward and back for free, and the Longboarder's drop onto the board is made once and used by three moves.

## Master move table

| Vibe | Move | Code | Slot | Length |
| --- | --- | --- | --- | --- |
| Ceramicist | Wheel-Thrown Lump | wtl | Basic | 4.0 s |
| Ceramicist | Bisque-Shard Sling | bss | Skill 1 | 5.0 s |
| Ceramicist | Center the Bowl | ctb | Skill 2 | 5.0 s |
| Ceramicist | Stoneware Slip Splash | sss | Skill 3 | 7.0 s |
| Ceramicist | Three-AM Kiln Firing | tak | Skill 4 | 7.0 s |
| Ceramicist | Colossal Speckled-Clay Planter | scp | Capstone | 10.0 s after the 1.5 s banner |
| Longboarder | Longboard Push & Carve | lpc | Basic | 4.0 s |
| Longboarder | E-Bike Tag-Along | ebt | Skill 1 | 5.0 s |
| Longboarder | Metro TAP-Card Hop | mth | Skill 2 | 5.0 s |
| Longboarder | Crosswalk Kickturn Spray | cks | Skill 3 | 7.0 s |
| Longboarder | Waymo Tailgate Rescue | wtr | Skill 4 | 7.0 s |
| Longboarder | Baxter Hill Longboard Express | bhe | Capstone | 10.0 s after the 1.5 s banner |
| Pizza King | Fridge-Light Cold Slice | fcs | Basic | 4.0 s |
| Pizza King | You Gotta Fold It | ygf | Skill 1 | 5.0 s |
| Pizza King | Pizza-Wheel Slice Cut | pwc | Skill 2 | 5.0 s |
| Pizza King | Chicago Cheese Pull | ccp | Skill 3 | 7.0 s |
| Pizza King | Brick-Oven Peel Toss | bpt | Skill 4 | 7.0 s |
| Pizza King | Compliments of the Chef | cot | Capstone | 10.0 s after the 1.5 s banner |

The slot lengths: Basic 4.0 s, Skills 1 and 2 5.0 s, Skills 3 and 4 7.0 s, Capstone 10.0 s after the 1.5 s banner. The game already makes every Capstone's banner from TNB's bust (`art/stage/tnb-bust.webp`); its 10 seconds start after the banner.

Totals: 65 keyframes and 44 prop pictures (Ceramicist 22 and 19, Longboarder 19 and 12, Pizza King 24 and 13), and 56 paid bridges (Ceramicist 20, Longboarder 15, Pizza King 21).

Where to start: Ceramicist is the Vibe TNB has when he joins in chapter 2 (Longboarder opens at chapter 5, Pizza King at chapter 12), and its Basic Wheel-Thrown Lump (wtl) needs only three pictures of him and three paid bridges.

## Ceramicist

TNB at his wheel: every tool is a real potter's thing (wet grey clay, a bisque test tile, a slip bucket, a kiln, a potter's wheel), used the real way. No food. Six moves, 22 keyframes, 19 prop pictures.

### Wheel-Thrown Lump (wtl), Basic, 4.0 s

TNB holds up a lump of wet clay, warns the monster, and pushes it at the monster in a two-handed pass from the shoulders; it splats on the monster and slumps to the grass at its feet, slowing it down. Line ★ "Heads up! Handmade!" from 0.7 s for 1.1 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| wtl-A | Standing | Both hands cup a lump of wet grey clay at chest height, close to his body (a round lump about the size of a cantaloupe, smooth with a wet shine and a few finger marks) | Easy grin: brows up, eyes open on the monster | Closed |
| wtl-Aopen | Same as wtl-A | Same | Same | Open |
| wtl-B | Follow-through of a two-handed pass from the shoulders, leaning toward the monster | Both arms pushed straight out at shoulder height toward the monster, hands open and empty, palms forward | Pleased: brows up a little, eyes open on the monster, a small grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to wtl-A | Both hands bring the clay lump out from behind his back to his chest | 0.0 to 0.6 s |
| wtl-A to wtl-B | Both hands lift the lump to his shoulders and push it forward, and the hands open (release 2.0 s; erased from the clip there) | 1.85 to 2.1 s |
| wtl-B to standing | Both arms come down and hang at his sides | 3.2 to 4.0 s |

Props: **wtl-prop-lump** (the same lump of wet grey clay, in flight), **wtl-prop-splat** (a painted splat burst of wet grey clay) and **wtl-prop-puddle** (a flat slumped puddle of wet grey clay lying on the grass). The game flies the lump in a flat arc from his hands to the monster 2.0 to 2.3 s, puts the splat in front of the monster's front at 2.3 s (the hit, a punch, Wet Clay), drops the lump to the grass at its feet as the puddle 2.4 s, and fades it by 3.6 s. Skip: nothing exists for this move. Staging: the push is at shoulder height, just above Rose's head; this is not Grace's Bao-Bun Squishy Pop (an underhand fling of a squishy) or Rose's Nerds Toss: a heavy two-handed push of wet clay that slumps where it lands.

### Bisque-Shard Sling (bss), Skill 1, 5.0 s

TNB pulls a warm bisque test tile out of his back pocket and skips it low across the grass like a stone; it smacks the monster's shins and shatters, and the kiln heat off the shards drifts over the family to whoever is hurt worst. Line ★ "Catch! That one was a second anyway." in two parts: "Catch!" from 0.7 s for 0.4 s, then "That one was a second anyway." from 2.3 s for 1.6 s (a "second" is a potter's flawed piece).

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| bss-A | Wind-up for a low sidearm skip, knees bent, weight on his back foot | Ear-side hand holds a flat square test tile pinched between thumb and fingers beside his near hip, held flat like a skipping stone (pale peach unglazed clay with a band of glossy blue glaze across one end, about the size of his whole hand); far hand loose at his side | Focused and easy: brows level, eyes open on the monster, a small grin | Closed |
| bss-Aopen | Same as bss-A | Same | Same | Open, a quick call |
| bss-B | Follow-through of the skip, bent forward, leaning toward the monster | Ear-side arm swept forward low across his body at knee height toward the monster, the hand open and empty; far hand on his knee | Pleased: brows up, eyes open on the monster, an easy grin | Closed |
| bss-Bopen | Same as bss-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to bss-A | The ear-side hand slips into his back jeans pocket and comes out with the tile, low beside his hip, as his knees bend | 0.0 to 0.6 s |
| bss-A to bss-B | The ear-side arm sweeps forward low and skips the tile across the grass (release 1.4 s; erased from the clip there) | 1.15 to 1.45 s |
| bss-B to standing | He straightens up and his arms hang at his sides | 4.2 to 5.0 s |

Props: **bss-prop-tile** (the same test tile, flat, in flight), **bss-prop-shards** (a painted burst of peach clay shards with glowing orange-hot edges) and **bss-prop-heat** (a soft drifting shimmer of warm orange kiln heat, see-through; tak uses it too). The game skips the tile once on the grass at 1.65 s and smacks it into the monster's shins at 1.85 s (the hit, a punch, the shards burst at its feet, Toasty); the heat rises off the shards and drifts in a high arc above everyone's heads to the family member with the lowest HP 2.0 to 2.8 s, with their heal glow 2.8 to 3.4 s. Skip: nothing exists for this move. Staging: the only Ceramicist prop that comes from a pocket (a back pocket is behind his back, so the eye accepts it); the throw stays at knee height, under Rose's face; this is not Grace's Crunchy Sugar-Cube Pop (a punch) or Deedee's Bleach Blitz (a spray): a stone skipped along the ground.

### Center the Bowl (ctb), Skill 2, 5.0 s

TNB crouches into a potter's centering stance at his spot; a potter's wheel appears under the chosen family member and, as his cupped hands rise, a wall of wet clay rises around them and firms into a clay shield, clearing Toasty and Bleed. Line (draft): "Stay centered, buddy." from 3.2 s for 1.1 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| ctb-A | Centering: knees bent, leaning forward, elbows tucked against his thighs | Both hands cupped together around an empty space at waist height close in front of him, thumbs touching, as if around a spinning lump of clay | Calm focus: brows level, eyes open looking down at his hands, a small easy smile | Closed |
| ctb-Aopen | Same as ctb-A | Same | Same | Open |
| ctb-A2 | Same body as ctb-A | Both cupped hands raised a hand's width higher, still close in front of his chest, the cup narrowed into a cone (coning up) | Same | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to ctb-A | He bends his knees, leans forward and cups both hands together at his waist | 0.0 to 0.6 s |
| ctb-A to ctb-A2 | Both cupped hands rise slowly and narrow (played forward, back, forward, back: two cones) | 1.3 to 2.9 s |
| ctb-A to standing (bridge 1 played backward) | He straightens up and his arms hang at his sides | 4.3 to 5.0 s |

Props: **ctb-prop-wheel** (a round grey potter's wheel head with its splash pan, lying on the ground in the floor's perspective, clean; scp uses it too) and **ctb-prop-wall** (a wide ring of wet grey clay like the wall of a big bowl, seen from the front, drawn a little see-through). The game sets the wheel down under the chosen family member's feet with a soft thump at 0.7 s and spins it; the clay wall rises round them from the feet to the waist 1.3 to 2.9 s in time with his coning hands, firms with a glossy flash at 2.9 s (the clay shield, see-through, so they stay visible), and the cleared Toasty and Bleed show at 3.0 s; the wheel stops and fades 3.6 to 4.2 s. The wall shows again when the shield soaks a hit (Tom's eye E40). Skip: the old art-factory draft `pf_tnb_cer_s1` is retired by this move. Staging: no held prop at all; his cupped hands stay close to his body at waist and chest height; the wheel appears under the person, it never flies there; this is not Deedee's Warm-Blanket Ward (blankets flipped over everyone) or Rose's Snuggle Tuck: a shield that rises from a wheel under their feet.

### Stoneware Slip Splash (sss), Skill 3, 7.0 s

TNB swings a full bucket of wet clay slip back and forth twice and lets it fly; the grey slip arcs high over the field and slaps down on a whole monster row, drenching it and cutting its Defense; he takes in how much slip that was. Line (draft): "Whoa. That's a lot of slip." from 3.6 s for 1.5 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| sss-A | Standing, knees soft | Both hands hold a white five-gallon plastic bucket at waist height close in front of him, the ear-side hand on its wire handle and the far hand under its bottom, the bucket tipped a little toward the viewer so the thick grey slip inside shows | Easy grin: brows up, eyes open on the monsters | Closed |
| sss-A2 | Back-swing, knees bent, weight on his back foot | Same hold, the bucket swung back low beside his near knee | Focused: brows level, eyes open on the monsters, lips pressed together in a grin | Closed |
| sss-B | Follow-through of an underhand bucket toss, standing tall, leaning toward the monsters | Both arms swung up and forward to shoulder height, the empty bucket tipped mouth-forward toward the monsters, same hands | Impressed: brows up, eyes a little wider, a small surprised smile | Closed |
| sss-Bopen | Same as sss-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to sss-A | Both hands bring the bucket out from behind his back to his waist | 0.0 to 0.7 s |
| sss-A to sss-A2 | He swings the bucket back low (played forward, back, forward: two practice swings and the real back-swing) | 1.2 to 2.4 s |
| sss-A2 to sss-B | Both arms swing the bucket forward and up to shoulder height (the slip leaves the bucket at 2.7 s; erased from the clip there) | 2.4 to 2.75 s |
| sss-B to standing | The empty bucket goes behind his back and his arms hang down | 5.9 to 6.7 s |

Props: **sss-prop-sheet** (a wide flying sheet of thick grey liquid clay slip with drips trailing, side view), **sss-prop-splat** (a painted heavy splash of grey slip) and **sss-prop-pool** (a wide grey puddle of slip lying on the grass). The game throws the sheet in a high arc over the field from the bucket's mouth 2.7 to 3.2 s and slaps it down on the chosen row at 3.2 s (the hit, a punch, the splash in front of each monster, Drenched and Slip-Splashed); the slip pools on the grass at their feet 3.3 to 4.6 s and fades by 6.0 s. Skip: the old battle's slip bucket icon (`art/props/tnb/slip_bucket.webp`) is not reused. Staging: the bucket stays close to his body at waist height and the swing ends at shoulder height, just above Rose's head; the slip comes down on the row from above, so this is not Rose's Cocoa Splash (a wave rolling along the ground) or Deedee's Bleach Blitz (a low spray).

### Three-AM Kiln Firing (tak), Skill 4, 7.0 s

The battle goes dark blue like three in the morning; TNB points at the monster row and tells it to hold still; a huge kiln drops over the whole row, glows orange, its cone bends over, and it lifts away with the monsters toasted; the warmth rolls back over the family, who get stronger, and he dusts his hands off. Line ★ "Cone six! Hold still, you're getting fired!" from 0.7 s for 2.3 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| tak-A | Standing, weight easy on one leg | Far arm pointed straight at the monster row at shoulder height, index finger out; ear-side hand in his front jeans pocket | Easy grin: brows up, eyes open on the row | Closed |
| tak-Aopen | Same as tak-A | Same | Same | Open |
| tak-B | Standing | Both hands together at chest height, palms flat, brushing against each other (dusting clay off his hands) | Satisfied: brows level, eyes open on the row, a small easy smile | Closed |
| tak-B2 | Same body as tak-B | Same, the palms slid past each other the other way | Same | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to tak-A | The far arm comes up and points at the row as the ear-side hand slides into his front pocket | 0.0 to 0.6 s |
| tak-A to tak-B | The pointing arm comes down and both hands meet at his chest, the ear-side hand coming out of his pocket | 4.6 to 5.0 s |
| tak-B to tak-B2 | His palms brush past each other (played forward and back twice: two brushes) | 5.0 to 5.8 s |
| tak-B to standing | His hands come apart and his arms hang at his sides | 6.3 to 7.0 s |

Props: **tak-prop-kiln** (a big round top-loading electric kiln: brushed steel walls with metal bands, a lid on top, a small peephole plug and a control box on its side, standing on the ground, three-quarter view), **tak-prop-cone** (a single slender orange pyrometric cone standing on a small white clay pad), **tak-prop-conebent** (the same cone bent over with its tip down touching the pad) and **tak-prop-heat** (a painted burst of orange heat shimmer and small sparks). Reused: bss-prop-heat. The game dims the battle to a dark night blue 0.0 to 0.6 s; the kiln drops from above over the whole row on "fired" at 2.8 s (a thump and a shake), as wide as the row, the cone standing on its lid; it glows orange at its seams and peephole 3.3 to 4.3 s and the cone bends over at 4.0 s (cone six: done); at 4.3 s it lifts away and the burst flashes on each monster (the hit, a punch, Toasty); 4.6 to 5.4 s the warm shimmer drifts high over everyone's heads to the family (Kiln Glow on each) and every clay shield on them flashes glossy (Fired Glaze); the night lifts 5.6 to 6.2 s. Skip: the old battle's kiln and cone icons (`art/props/tnb/brick_kiln.webp`, `kiln_cone.webp`) are not reused. Staging: his point is at shoulder height, just above Rose's head; the kiln comes from above, never through the family; this is not Tom's Pastry Torch (a flame from his hand) or Five-Hundred-Degree Boule (a heat wave from a lifted lid): a whole kiln put over the monsters.

### Colossal Speckled-Clay Planter (scp), Capstone, 10.0 s after the banner

The battle goes to the warm light of a pottery studio at night; a giant potter's wheel lands on the grass in front of the family, a mountain of speckled clay drops on it, and as TNB's cupped hands rise it throws itself into a colossal planter; a kiln flash fires it, and he steps back, hands on hips, and takes it in. Line (draft): "...Okay. That's a big pot." from 4.7 s for 1.5 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| scp-A | Standing, leaning a little forward, knees soft | Both hands cupped together at waist height close in front of him, thumbs touching | Calm focus: brows level, eyes open looking ahead at the wheel, a small smile | Closed |
| scp-A2 | Same body as scp-A, standing a little taller | Both cupped hands raised to shoulder height in front of him, still close together | Wonder: brows up, eyes a little wider, looking up ahead, a small open-lipped smile | Closed |
| scp-B | Standing tall, leaning back a little | Both hands on his hips | Impressed and calm: brows up, eyes open looking up ahead, a slow proud grin | Closed |
| scp-Bopen | Same as scp-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to scp-A | His hands come together and cup at his waist as he leans forward a little | 0.8 to 1.4 s |
| scp-A to scp-A2 | Both cupped hands rise slowly from his waist to his shoulders | 2.0 to 3.6 s |
| scp-A2 to scp-B | His hands come down to his hips and he leans back a little | 4.0 to 4.5 s |
| scp-B to standing | His hands come off his hips and his arms hang at his sides | 9.2 to 10.0 s |

Props: **scp-prop-lump** (a huge mound of wet speckled tan stoneware clay), **scp-prop-planter** (a colossal wide stoneware planter with a thick rolled rim, oatmeal-tan clay with dark brown iron speckles and a glossy celadon-green glaze dripping down from the rim, standing on the ground, three-quarter view), **scp-prop-cracked** (the same planter with a web of bright gold seams across it) and **scp-prop-shards** (a painted burst of big speckled planter shards with gold edges). Reused: ctb-prop-wheel, drawn big. The full-screen experience (Tom's eye E25): the battle dims to a warm amber studio light and its panels fade 0.0 to 0.8 s; the wheel lands on the open grass between the family and the monsters 0.5 to 1.1 s and the mound drops on it with a thump and a shake 1.1 to 1.5 s; the wheel spins 1.5 to 4.0 s and the planter rises out of the mound from the bottom up 2.0 to 3.6 s, in time with his hands; a white-orange kiln flash fills the screen at 3.7 s and the planter stands glossy and fired; the wheel fades out from under it and it settles with a thump 6.4 to 7.0 s; the monsters' row shakes a little at its size; the battle comes back 8.0 to 9.0 s with the planter standing in front of the family. **The later moment** (Tom's eye E33): each of the next 2 monster attacks hits the planter instead of the family (a dust burst on it, and after the first it shows cracked with gold seams); the second one, or the end of its 4th round, bursts it: the battle dims for 0.8 s, the planter shatters along its gold seams and the shards fly over every monster (the heavy Clobber and Razzle hit, 2 Composure pips off each, a punch, a 0.5 s slow motion); TNB stays in his idle and says nothing (his mouth could not move). Skip: his Capstone banner (the game makes it from his bust); the old art-factory draft `pf_tnb_cer_cap` and the code-drawn Greek amphora (`art/vfx/amphora.webp`, a black-figure amphora, not his planter) are retired by this move. Staging: the planter stands on the open grass clear of the family and the monsters (Tom's eye E27); his raised hands stay at shoulder height; this is not Grace's Masterpiece Portrait (an easel he paints) or Rose's Fort Lamby: a giant pot that guards and then bursts.

## Longboarder

TNB the car-free Angeleno: his longboard, his phone, his TAP card, the Metro, an e-bike, a self-driving car, and the steepest street in Echo Park. No food. Six moves, 19 keyframes, 12 prop pictures.

**The board.** One longboard in every Longboarder keyframe: a long natural-maple pintail deck about as long as his legs, a dark grip strip on top, black trucks and bright orange wheels. On the board his feet stand across the deck, front boot near the nose and back boot near the tail, the nose pointing toward the monsters; his body stays in the anchor's three-quarter view facing the viewer's left. Paint it once in lpc-A and keep it identical.

### Longboard Push & Carve (lpc), Basic, 4.0 s

TNB drops his longboard and steps on, rolls up to the monster calling his carves, and leans into a hard carve whose nose clips the monster's feet, then steps off and puts the board away. Line ★ "Carve left! Carve right! Carve THROUGH!" from 0.6 s for 2.1 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| lpc-A | Riding stance on the board (see the board above), knees soft | Both arms loose and a little out from his sides for balance, hands open, close to his body | Cruising grin: brows up, eyes open on the monster | Closed |
| lpc-Aopen | Same as lpc-A | Same | Same | Open |
| lpc-B | The carve: knees deeply bent, leaning hard toward the monster, the board tipped up on its edge under him | Far hand trailing low beside the board near the grass; ear-side arm out behind him at waist height for balance | Thrilled: brows down, eyes open on the monster, a big grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to lpc-A | The board drops from behind his back flat onto the grass under his feet and he steps up onto it (cks and bhe use this bridge too) | 0.0 to 0.45 s |
| lpc-A to lpc-B | He crouches and leans into a hard carve (the board's nose clips the monster's feet, the hit, 2.95 s) | 2.7 to 2.95 s |
| lpc-A to lpc-B, played backward | He straightens up on the board | 3.05 to 3.3 s |
| lpc-A to standing (bridge 1 played backward) | He steps off and the board goes up behind his back | 3.3 to 3.62 s (then his run video takes him home, 3.62 to 4.0 s) |

Prop: **lpc-prop-bump** (a painted burst of grass bits and dust at ground level). The game slides lpc-A across the field to the monster 0.45 to 1.15 s (a ride, Tom's eye E37: he stands still on a rolling board, so the picture slides) and he stops in front of it; the mouth swaps through the line 0.6 to 2.7 s; at 2.95 s the burst shows at the monster's feet (the hit, a light Clobber, a punch). Skip: his run video exists; the old battle's small longboard icon (`art/props/tnb/longboard.webp`) is not reused. Staging: the line is said riding in and ends just before the carve; the board's nose touches the ground line at the monster's feet, never its body.

### E-Bike Tag-Along (ebt), Skill 1, 5.0 s

TNB slides his phone out and unlocks a rental e-bike; it rolls in by itself from the far grass and parks behind the chosen family member with its headlight on, clearing their bad effects and powering them up; he gives a thumbs-up. Line (draft): "Ride's on me." from 2.9 s for 0.9 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| ebt-A | Standing | Ear-side hand holds his phone up at shoulder height close beside his near shoulder, the screen turned toward the viewer, thumb on the screen (a plain black smartphone, a little oversized, no logo); far hand hangs loose | Easy grin: brows up, eyes open on the phone | Closed |
| ebt-B | Standing | Ear-side hand in a thumbs-up at chest height close to his body (the phone gone); far hand hangs loose | Warm: brows up, eyes open on the viewer, an easy grin | Closed |
| ebt-Bopen | Same as ebt-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to ebt-A | The ear-side hand slides his phone out of his front jeans pocket and holds it up beside his shoulder | 0.0 to 0.6 s |
| ebt-A to ebt-B | The phone goes back into his front pocket and the hand comes up in a thumbs-up | 2.4 to 2.8 s |
| ebt-B to standing | His hand comes down and his arms hang at his sides | 4.3 to 5.0 s |

Props: **ebt-prop-ebike** (a rental e-bike standing on its kickstand, white frame with lime-green trim, a front basket, a small round headlight, a battery on the down tube, side view with a slight three-quarter turn, original, no logo or words; bhe uses it too) and **ebt-prop-beep** (a small painted burst of turquoise light, like a phone's or a card reader's beep; mth uses it too). The game puts the beep on his phone with a chime at 0.8 s; the e-bike rolls in by itself from the far grass, growing as it comes, 1.0 to 2.2 s and parks on the grass just behind the chosen family member (drawn behind them); its headlight beeps on at 2.3 s; their glow, the cleared debuffs, Fresh Ride and E-Bike show 2.4 to 3.2 s; the e-bike fades 3.6 to 4.4 s. It shows again beside each member when Baxter Hill doubles the E-Bike buff (Tom's eye E40). Skip: nothing exists for this move. Staging: one of the three small pocket props (if its entrance misses twice, the game's 0.1 s flash covers it and the move starts on ebt-A); his near hand stays close to his body (the screen edge is near); the e-bike comes from the far grass, never through the family.

### Metro TAP-Card Hop (mth), Skill 2, 5.0 s

TNB takes his TAP card out of his shirt pocket, calls the next stop like a train operator and taps the card in the air; a tap glow lights under the chosen family member, the Metro door chime plays, and they hop to the other row and come up the turn bar. Line ★ "Next stop, you! Doors closing!" in two parts: "Next stop, you!" from 0.7 s for 0.9 s, then "Doors closing!" from 2.2 s for 0.8 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| mth-A | Standing | Far hand holds his TAP card up at shoulder height, the card's face toward the viewer (a plain turquoise plastic transit card with a white stripe, a little oversized, no words or logo); ear-side hand in his front jeans pocket | Easy grin: brows up, eyes open on the viewer | Closed |
| mth-Aopen | Same as mth-A | Same | Same | Open, calling out |
| mth-B | The tap: standing, leaning a little forward | Far arm reached forward at shoulder height, the card held flat out as if tapping a reader; ear-side hand in his front pocket | Pleased: brows up, eyes open looking ahead, an easy grin | Closed |
| mth-Bopen | Same as mth-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to mth-A | The far hand takes the TAP card out of his far chest pocket and holds it up at his shoulder as the ear-side hand slides into his front pocket | 0.0 to 0.6 s |
| mth-A to mth-B | The far arm reaches forward and taps the card in the air (tap at 2.0 s) | 1.7 to 2.0 s |
| mth-A to mth-B, played backward | The card comes back up to his shoulder | 3.3 to 3.6 s |
| mth-A to standing (bridge 1 played backward) | The card goes back into his chest pocket and his hands come down to his sides | 4.3 to 5.0 s |

Prop: **mth-prop-ring** (a flat ring of soft turquoise light lying on the ground in the floor's perspective, painted). Reused: ebt-prop-beep. The game puts the beep on the card with a reader's chirp at 2.0 s; the three-note Metro door chime plays under "Doors closing!" 2.3 to 3.0 s; the ring lights under the chosen family member's feet at 2.6 s; the engine swaps their row 3.0 to 3.6 s and Tap And Go shows at 3.6 s. Skip: nothing exists for this move. Staging: the card is a small pocket prop (the flash fallback applies); his reach is at shoulder height, just above Rose's head; no doors are drawn (Tom's Suite Door Slide owns doors that shut), only the chime.

### Crosswalk Kickturn Spray (cks), Skill 3, 7.0 s

A crosswalk paints itself onto the grass in front of a monster row; TNB drops his board, rolls up to it and throws a powerslide that sprays grit and sparkles across the whole row, pushing them back; then he stands up and pops the board's nose up and gives them a tip. Line (draft): "Look both ways next time." from 3.2 s for 1.3 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| cks-B | The powerslide: knees deeply bent, body leaning back away from the monsters, the board turned sideways across his path and skidding | Far hand down near the grass in front of him; ear-side arm out at waist height for balance, close to his body | Thrilled: brows up, eyes wide open on the row, a big grin | Closed |
| cks-C | Standing tall on the board's tail, the nose lifted up off the grass toward the monsters | Both arms hang loose at his sides, hands open | Cool and easy: brows up a little, eyes open on the row, an easy grin | Closed |
| cks-Copen | Same as cks-C | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to lpc-A (lpc's bridge 1, already paid for) | The board drops from behind his back and he steps on | 0.0 to 0.45 s |
| lpc-A to cks-B | He crouches and throws the board sideways into a powerslide (the spray leaves the wheels at 1.5 s) | 1.25 to 1.6 s |
| cks-B to cks-C | He stands up, the board straightens and he steps on its tail so the nose pops up | 2.6 to 3.0 s |
| cks-C to standing | He steps off, the board flips up and goes behind his back, and his arms hang at his sides | 6.0 to 6.6 s (then his run video takes him home, 6.6 to 6.98 s) |

Props: **cks-prop-crosswalk** (a wide zebra crosswalk of bold white painted stripes, lying flat on the ground in the floor's perspective) and **cks-prop-spray** (a low painted fan of grit, grass bits and glittering sparkles, side view). Reused: lpc-A. The game paints the crosswalk onto the grass in front of the chosen row 0.2 to 0.8 s; it slides lpc-A across the field to the crosswalk's near end 0.45 to 1.2 s; the spray fans out low across the row 1.5 to 1.9 s and at 1.9 s each monster takes the hit (Clobber and Razzle, a punch, Dazzled) and is shoved back a step as its turn chip slides 15 ticks back; the crosswalk fades 4.8 to 5.6 s. Skip: lpc-A and lpc's first bridge; his run video. Staging: the slide stops on the crosswalk, in front of the row, never on a monster; he never turns to face right (the "kickturn" is the nose pop, not a spin); this is not his own Push & Carve (a carve that clips one monster) but a sideways skid that sprays a row.

### Waymo Tailgate Rescue (wtr), Skill 4, 7.0 s

TNB sticks out his thumb like hailing a ride; a self-driving car rolls in by itself from the far grass and stops between the family and the monsters; its roof sensor spins and flashes across every monster, blinding them, then its tailgate pops open and warm light gets the chosen family member back on their feet. Line (draft): "Nobody's driving it. Cool." from 2.3 s for 1.4 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| wtr-A | Standing, weight easy on one leg | Far arm held out at shoulder height, hand in a fist with the thumb up (hailing a ride); ear-side hand in his front jeans pocket | Easy grin: brows up, eyes open looking ahead at the far grass | Closed |
| wtr-Aopen | Same as wtr-A | Same | Same | Open |
| wtr-B | Standing, relaxed | Both hands in his front jeans pockets | Mildly impressed: brows up a little, eyes open on the car, a small smile | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to wtr-A | The far arm comes out with the thumb up as the ear-side hand slides into his front pocket | 0.0 to 0.6 s |
| wtr-A to wtr-B | The far arm comes down and the hand slides into his other front pocket | 3.8 to 4.2 s |
| wtr-B to standing | Both hands come out of his pockets and his arms hang at his sides | 6.3 to 7.0 s |

Props: **wtr-prop-suv** (a white electric SUV with a tall domed sensor on its roof and small black sensor pods at the front corners and on the mirrors, nobody inside, tailgate shut, side view with a slight three-quarter turn, original, no logo or words), **wtr-prop-suvopen** (the same SUV with its rear tailgate swung up open and warm light inside) and **wtr-prop-sweep** (a painted wide fan of white-blue light, like a sensor sweep). The game rolls the SUV in by itself from the far grass, growing as it comes, 0.6 to 2.2 s, and stops it on the open grass between the family and the monsters; the roof sensor spins 2.6 to 3.3 s; at 3.4 s the sweep flashes across every monster (the hit, a standard Razzle, a punch, Blind on each); at 4.3 s it swaps to the open-tailgate picture and the chosen family member gets their glow 4.4 to 5.2 s (a knocked-out member stands back up at 40% HP, anyone else shares HP with the healthiest); at 5.4 s the tailgate shuts and the SUV rolls off into the far grass 5.6 to 6.4 s, shrinking, and fades. Skip: the code-drawn SUV of the old set piece (`setpiece_waymo_and_la_metro`, `art/vfx/driverless-suv.webp`, a generic car with a pink roof light) is retired by this move. Staging: his thumb is at shoulder height, just above Rose's head; nobody gets out of the car, so this is not Tom's Million Miler Perk (a Porsche that skids in and Tom steps out); the car stops clear of everyone (Tom's eye E27).

### Baxter Hill Longboard Express (bhe), Capstone, 10.0 s after the banner

The battle gives way to the top of Baxter Street in Echo Park; TNB drops his board and tucks low as the whole street pours up past him and a Metro train races alongside; at the bottom the train and a rush of glittering wind blast across every monster; he stands up and throws a shaka. Line ★ "Bombing the hill! No brakes! Never brakes!" from 1.7 s for 2.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| bhe-A | The hill-bomb tuck on the board: crouched low, knees deeply bent, chest down toward his knees, chin forward | Both arms tucked in close to his body, hands near his knees | Thrilled: brows up, eyes wide open looking ahead, a wide grin | Closed |
| bhe-Aopen | Same as bhe-A | Same | Same | Open, a big shout |
| bhe-B | Standing tall on the board, chin up | Far hand in a loose shaka at shoulder height (thumb and little finger out, the other fingers curled); ear-side arm hangs loose | Cool and pleased: brows up a little, eyes open on the monsters, an easy grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to lpc-A (lpc's bridge 1, already paid for) | The board drops from behind his back and he steps on | 0.6 to 1.1 s |
| lpc-A to bhe-A | He crouches down into a low tuck | 1.1 to 1.5 s |
| lpc-A to bhe-A, played backward | He stands up out of the tuck | 6.0 to 6.4 s |
| lpc-A to bhe-B | The far hand comes up in a shaka at his shoulder | 6.5 to 6.9 s |
| lpc-A to bhe-B, played backward | The shaka comes down | 8.6 to 9.0 s |
| lpc-A to standing (lpc's bridge 1 played backward) | He steps off and the board goes up behind his back | 9.3 to 9.8 s |

Props: **bhe-prop-hill** (a steep sunny residential street in Echo Park, Los Angeles, seen from the top as it plunges down between small hillside houses and palm trees, the city haze far below, painted wide as a backdrop, no words), **bhe-prop-train** (a two-car light-rail train, silver-white with a dark window band and a gold-yellow stripe, a pantograph on its roof, side view, original, no logo or words) and **bhe-prop-rush** (a painted wide rush of glittering wind, dust and sparkles, side view). Reused: lpc-A, ebt-prop-ebike. The full-screen experience (Tom's eye E25): the battle dims and its panels fade 0.0 to 0.8 s and the hill fills the background behind everyone 0.5 to 1.3 s; 1.5 to 5.2 s the street pours upward past him (the backdrop slides, so he is going down) with a steady small camera shake while he holds the tuck, and the train runs alongside behind the family 2.0 to 5.0 s; the train's horn at 5.0 s; at 5.2 s the train and the rush sweep across every monster (the heavy Razzle hit, a punch, Dazzled, then a 0.5 s slow motion after the line has ended); 6.9 to 7.7 s every family member with an E-Bike buff gets their e-bike flashing beside them again with a glow (doubled) and the Super Tag Team gauge jumps 20%; the backdrop fades and the battle comes back 8.0 to 9.0 s. Skip: his Capstone banner (the game makes it from his bust); the code-drawn train of the old set piece and the old train pictures (`art/vfx/metro-train.webp`, `art/props/tnb/light_rail_train.webp`) are retired by this move. Staging: he never leaves his spot (the world moves, not him); his shaka is at shoulder height, just above Rose's head; no line is said during the slow motion.

## Pizza King

**DO NOT PAINT THIS SECTION (2026-12-11).** Pizza King is being replaced by a skill games Vibe (card c-tnbgames1, proposal claude/tnb-skill-games-proposal.md). Skip fcs, ygf, pwc, ccp, bpt and cot. Ceramicist and Longboarder are not affected.

TNB and pizza: the cold slice from the fridge at 2 AM, the New York fold, the pizza wheel, the Chicago cheese pull, the brick-oven peel, and a fancy pie served with Michelin manners. The only Vibe with food. Every move is about the pizza itself. Six moves, 24 keyframes, 13 prop pictures.

### Fridge-Light Cold Slice (fcs), Basic, 4.0 s

TNB runs up to the monster in the cold glow of an open fridge, holds up a leftover slice, defends cold pizza, and the fridge light flares in the monster's face; he takes a bite and heads home. Line (draft): "Cold pizza is still pizza." from 1.0 s for 1.3 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| fcs-A | Standing, facing the monster up close | Far hand holds a cold leftover slice of pepperoni pizza by its crust at shoulder height, tip pointing at the monster, the cheese set firm and the pepperoni flat (cold); ear-side hand in his front jeans pocket | Easy grin: brows up, eyes open on the monster | Closed |
| fcs-Aopen | Same as fcs-A | Same | Same | Open |
| fcs-B | The bite, chin tucked a little | Far hand holds the slice's tip at his mouth, a bite taken; ear-side hand in his front pocket | Content: brows up, eyes open on the monster, cheeks full | Closed, biting |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to fcs-A | The far hand brings the slice out from behind his back up to his shoulder as the ear-side hand slides into his front pocket | 0.45 to 0.95 s (after his run video brings him to the monster, 0.0 to 0.45 s) |
| fcs-A to fcs-B | He lifts the slice to his mouth and takes a bite (played forward, then back: a bite and the slice lowered) | 2.6 to 3.2 s |
| fcs-A to standing (bridge 1 played backward) | The slice goes behind his back and his arms hang down | 3.25 to 3.62 s (then his run video takes him home, 3.62 to 4.0 s) |

Props: **fcs-prop-glow** (a tall soft slab of cold white-blue fridge light with the faint shapes of fridge shelves in it, see-through) and **fcs-prop-flash** (a painted burst of cold white-blue light). The game fades the fridge glow in behind him as the slice comes out 0.45 to 0.95 s, with a fridge hum; at 2.4 s the glow flares forward and the flash bursts in front of the monster's face (the hit, a light Razzle, a punch, Dazzled); the glow fades as the slice goes away 3.25 to 3.6 s. Skip: his run video exists; the old battle's flashlight icon (`art/props/tnb/flashlight.webp`) is not reused. Staging: the slice is at shoulder height and clear of his mouth while he speaks; the bite comes after the line.

### You Gotta Fold It (ygf), Skill 1, 5.0 s

TNB runs up holding a big New York slice whose tip flops down limp, explains the rule, folds it lengthwise so it stands up stiff, and slaps the monster with it; it is left Greased. Line (draft, the move's own name): "You gotta fold it." from 1.1 s for 1.0 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| ygf-A | Standing, facing the monster up close | Far hand holds a huge New York slice by its crust at chest height, flat, its tip flopping down limp (thin crust, red sauce, melted mozzarella, a shine of orange grease); ear-side hand in his front jeans pocket | Patient teacher: brows up, eyes open on the monster, an easy grin | Closed |
| ygf-Aopen | Same as ygf-A | Same | Same | Open |
| ygf-B | Same body as ygf-A | Same hand, the slice folded in half lengthwise into a stiff trough, its tip standing straight out at the monster | Proud: brows up, eyes open on the monster, a big grin | Closed |
| ygf-C | The slap: lunging toward the monster, front knee bent | Far arm swung forward at shoulder height, the folded slice slapping forward at the monster; ear-side hand in his pocket | Fierce and happy: brows down, eyes open on the monster, teeth showing in a grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to ygf-A | The far hand brings the slice out from behind his back to his chest as the ear-side hand slides into his front pocket | 0.45 to 1.0 s (after his run video, 0.0 to 0.45 s) |
| ygf-A to ygf-B | His fingers fold the slice in half lengthwise and its tip stands up stiff | 2.15 to 2.45 s |
| ygf-B to ygf-C | He lunges and slaps the folded slice forward (the hit, 2.85 s) | 2.6 to 2.85 s |
| ygf-C to standing | He pulls back, the slice goes behind his back and his arms hang down | 3.6 to 4.17 s (then his run video takes him home, 4.17 to 4.55 s) |

Props: **ygf-prop-slap** (a painted splat burst of orange grease drops and a crumb or two of crust) and **ygf-prop-grease** (a shiny puddle of orange grease lying on the ground). The game puts the splat in front of the monster's face at 2.85 s (the hit, a Racket hit with a loud slap, a punch, Greased) and lays the grease on the grass at its feet 2.9 to 4.4 s. **The later moment** (Tom's eye E33): when the Greased monster next attacks, the grease shows under its feet and its swing slides off (a miss or a weak hit, Greased shown as it acts). Skip: his run video exists. Staging: the fold is one-handed, the New York way; the slap is at shoulder height and the monster is touched only at the moment of contact.

### Pizza-Wheel Slice Cut (pwc), Skill 2, 5.0 s

TNB runs up with a big pizza wheel; a hot whole pie lands flat on the grass at the monster's feet; he announces his standard, bends and rolls four quick cuts through it, and the pie sizzles into eight even slices, toasting the monster. Line (draft): "Eight even slices. Every time." from 1.0 s for 1.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| pwc-A | Standing, facing the monster up close | Far hand holds a big pizza wheel at chest height, close to his body, its round steel blade toward the viewer (a steel blade as big as a saucer on a chunky wooden handle); ear-side hand in his front jeans pocket | Confident and easy: brows up, eyes open on the monster, a grin | Closed |
| pwc-Aopen | Same as pwc-A | Same | Same | Open |
| pwc-B | Bent forward toward the monster, knees bent | Far arm reaching down, the wheel's blade on the grass in front of the monster's feet; ear-side hand on his knee | Focused: brows level, eyes open on the blade, lips pressed together in a grin | Closed |
| pwc-B2 | Same body as pwc-B | Same, the wheel rolled forward a forearm's length along the ground (the cut) | Same | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to pwc-A | The far hand brings the pizza wheel out from behind his back to his chest as the ear-side hand slides into his front pocket | 0.45 to 0.9 s (after his run video, 0.0 to 0.45 s) |
| pwc-A to pwc-B | He bends forward and sets the blade on the ground as the ear-side hand comes out of his pocket to his knee | 2.6 to 2.9 s |
| pwc-B to pwc-B2 | He rolls the wheel forward along the ground (played forward, back, forward, back: four cuts) | 2.9 to 3.9 s |
| pwc-A to pwc-B, played backward, then bridge 1 played backward | He straightens up, then the wheel goes behind his back and his arms hang down | 4.0 to 4.25 s, 4.25 to 4.6 s (then his run video takes him home, 4.6 to 4.98 s) |

Props: **pwc-prop-pie** (a whole hot pizza, round, bubbling mozzarella, red sauce, pepperoni, a golden crust, uncut, lying flat on the ground in the floor's perspective), **pwc-prop-cut** (the same pizza cut into eight even slices) and **pwc-prop-sizzle** (a painted burst of steam and orange sparks; bpt uses it too). The game drops the pie flat onto the grass at the monster's feet with a soft slap and steam 0.9 to 1.2 s; on the last cut at 3.85 s it swaps to the cut pie and the sizzle bursts at the monster's feet and in front of it (the hit, Sizzle and Clobber, a punch, Toasty and Eight Even Slices); the pie fades 4.2 to 4.8 s. Skip: his run video exists. Staging: the pie lies on the ground line at the monster's feet, never on it; this is not Grace's Safety-Scissor Trim (snips in the air at a monster): a wheel rolled through a pie on the ground.

### Chicago Cheese Pull (ccp), Skill 3, 7.0 s

TNB holds out a Chicago deep-dish in its pan, lifts out a slice with a long string of cheese, admires it, and flicks it at the monsters; the cheese stretches into a long rope across every monster and snaps tight, slowing them all and bumping the next family member up the turn bar. Line (draft): "Look at that pull." from 1.8 s for 1.0 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| ccp-A | Standing | Ear-side hand holds a round Chicago deep-dish pizza in its dark steel pan flat at chest height, close to his body (a tall golden crust edge, chunky red tomato sauce on top, one slice already cut); far hand pinches the crust of the cut slice | Proud: brows up, eyes open on the viewer, a big grin | Closed |
| ccp-B | Same, standing tall | Same, the far hand has lifted the slice up to shoulder height in front of his far shoulder, below his chin, a thick string of melted cheese stretched from the slice down to the pan | Delighted: brows up, eyes open on the cheese, a big grin | Closed |
| ccp-Bopen | Same as ccp-B | Same | Same | Open |
| ccp-C | The flick, leaning toward the monsters | Far arm flicked out toward the monsters at shoulder height, the slice tipped toward them; ear-side hand still holds the pan at his chest | Eager: brows up, eyes open on the row, a grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to ccp-A | Both hands bring the deep-dish out from behind his back to his chest, the far hand on the cut slice | 0.0 to 0.7 s |
| ccp-A to ccp-B | The far hand lifts the slice slowly up out of the pan and the cheese stretches | 1.0 to 1.6 s |
| ccp-B to ccp-C | The far arm flicks the slice out toward the monsters (the cheese string leaves the slice at 2.95 s; erased from the clip there) | 2.7 to 3.0 s |
| ccp-C to ccp-A | The slice comes back down into the pan | 3.8 to 4.2 s |
| ccp-A to standing (bridge 1 played backward) | The deep-dish goes behind his back and his arms hang down | 6.2 to 6.9 s |

Props: **ccp-prop-string** (a long drooping rope of melted mozzarella cheese, stretched, side view) and **ccp-prop-snap** (a painted burst of stringy cheese strands snapping). The game flies the rope from the slice's tip out across the front of every monster 2.95 to 3.5 s, sagging between them over the ground line; at 3.5 s it snaps tight with a twang and the snap bursts in front of each (the hit, a Racket hit, a punch, Strung Up); at 3.8 s the next family member due to act moves 20 ticks up the turn bar; the cheese sags and fades 4.6 to 5.4 s. Skip: nothing exists for this move. Staging: the pan stays at his chest close to his body; the slice is lifted below his chin so his mouth is clear for the line; this is not Grace's NeeDoh Stretch Pass (a squishy pulled apart between two hands and popped up): one slice lifted from a pan and its cheese sent across the monsters.

### Brick-Oven Peel Toss (bpt), Skill 4, 7.0 s

TNB shows off a blistered pizza fresh from a brick oven on his wooden peel, then launches it the way a pizzaiolo does; it sails spinning in a high arc and slams flat across a monster row, scorching it and making every bad effect on them last longer; then he warns them, too late, that it is hot. Line (draft): "Careful. That's like nine hundred degrees." from 3.9 s for 2.0 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| bpt-A | Standing | Both hands hold a wooden pizza peel level at shoulder height, the wide flat blade a forearm's length in front of him with a whole Neapolitan pizza on it (a puffy crust with dark blistered spots, red sauce, white mozzarella, green basil leaves); the ear-side hand on the end of the handle at his chest, the far hand under the blade's neck | Proud and easy: brows up, eyes open on the viewer, a grin | Closed |
| bpt-B | The launch: leaning toward the monsters | Same hands, the peel pushed forward at shoulder height and snapped back, the blade empty and level | Easy and pleased: brows up a little, eyes open on the row, an easy grin | Closed |
| bpt-Bopen | Same as bpt-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to bpt-A | Both hands bring the peel with the pizza out from behind his back up to his shoulders | 0.0 to 0.8 s |
| bpt-A to bpt-B | Both arms push the peel forward and snap it back (the pizza leaves the blade at 2.6 s; erased from the clip there) | 2.3 to 2.65 s |
| bpt-B to standing | The peel goes behind his back and his arms hang down | 6.0 to 6.8 s |

Prop: **bpt-prop-pizza** (the same Neapolitan pizza, flat, seen from a low three-quarter angle, as it flies). Reused: pwc-prop-sizzle. The game sails the pizza off the peel spinning flat in a high arc over the field 2.6 to 3.3 s and slams it flat across the chosen row at 3.3 s (the heavy hit, Sizzle and Clobber, the sizzle burst on each, a punch, a 0.3 s stop); the debuff icons on each monster glow at 3.6 s (each lasts 1 more turn); the pizza lies across the row's ground line and fades 4.5 to 5.3 s. Skip: the old battle's brick kiln icon is not reused. Staging: the peel is held at shoulder height and close (a medium peel, its handle about a forearm long), so it passes just above Rose's head; the warning is said calm, in the launch pose; this is not Tom's Five-Hundred-Degree Boule (a loaf in a pot and a heat wave) or Sheet-Pan Bribe: a pizza launched off a peel like a frisbee.

### Compliments of the Chef (cot), Capstone, 10.0 s after the banner

The battle dims to the candlelight of a fancy pizza restaurant; TNB the Michelin server runs up to the monster, presents a perfect pizza on a silver tray with a polite bow, and serves it, face first; the pizza slides down to the grass and he wishes it a good meal. Lines (drafts): "Compliments of the chef." from 2.0 s for 1.4 s, then "Enjoy." from 6.4 s for 0.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| cot-A | Standing tall like a waiter, facing the monster up close | Far hand carries a round silver serving tray flat at shoulder height on its fingertips, beside his far shoulder and clear of his face, a whole Margherita pizza on it (puffy blistered crust, red sauce, white mozzarella, basil); ear-side arm folded across his waist | Polite server's smile: brows up, eyes open on the monster | Closed |
| cot-Aopen | Same as cot-A | Same | Same | Open |
| cot-B | A small polite bow from the waist, head dipped | Same, the tray kept level at shoulder height | Polite: brows up, eyes open looking down, a small smile | Closed |
| cot-C | The serve: lunging toward the monster, front knee bent | Far arm pushed straight forward at shoulder height, the tray tipped up on edge so the pizza faces the monster, pressed forward; ear-side hand on his hip | Fierce and delighted: brows down, eyes open on the monster, teeth showing in a grin | Closed |
| cot-D | Standing tall | Both hands hold the empty tray flat against his chest | Polite and satisfied: brows up, eyes open on the monster, a warm closed-lip smile, a small nod | Closed |
| cot-Dopen | Same as cot-D | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to cot-A | The far hand brings the tray with the pizza out from behind his back up beside his shoulder as the ear-side arm folds across his waist | 1.3 to 1.9 s (after his run video, 0.8 to 1.25 s) |
| cot-A to cot-B | He bends into a small polite bow, the tray level | 3.5 to 3.9 s |
| cot-B to cot-C | He straightens and pushes the tray forward, tipping it up so the pizza meets the monster's face (contact, the hit, 4.85 s) | 4.5 to 4.85 s |
| cot-C to cot-D | He pulls the empty tray back flat against his chest with both hands and nods | 5.8 to 6.2 s |
| cot-D to standing | The tray goes behind his back and his arms hang down | 8.0 to 8.6 s (then his run video takes him home, 8.6 to 8.98 s) |

Props: **cot-prop-room** (a dim, warm fine-dining pizza restaurant: candlelit tables with white tablecloths, a domed brick oven glowing in the back, painted wide as a backdrop, no words), **cot-prop-splat** (a painted splat burst of red sauce and melted cheese) and **cot-prop-flop** (the whole pizza lying face-down on the grass, crust up, a little sauce spreading, in the floor's perspective). The full-screen experience (Tom's eye E25): the battle dims and its panels fade 0.0 to 0.8 s and the restaurant fills the background; he runs to the monster 0.8 to 1.25 s; at 4.85 s the splat bursts on the monster's face (the heavy Racket hit, a punch, then a 0.5 s slow motion 5.0 to 5.5 s; on a monster with 2 or more debuffs a second, bigger splat and 2 Composure pips off it); the pizza slides down off its front and lands face-down at its feet 5.6 to 6.4 s, never left on it; the pizza fades 7.4 s and the battle comes back 8.6 to 9.6 s. Skip: his Capstone banner (the game makes it from his bust); his run video. Staging: the tray is beside his far shoulder and clear of his face while he speaks; at the monster there is no family member in front of him; this is not Deedee's Wooden-Spoon Taste Test (a spoon smack) or Rose's Chocolate Sharesies: a whole pie served into the face with a waiter's manners.

## TNB's new lines

| Move | Line | Start, length | Source |
| --- | --- | --- | --- |
| Wheel-Thrown Lump | "Heads up! Handmade!" | 0.7 s, 1.1 s | ★ TNB's own line (`mug_toss` and `basic` in data/lines.js) |
| Bisque-Shard Sling | "Catch! That one was a second anyway." | 0.7 s, 0.4 s; 2.3 s, 1.6 s (the throw falls between) | ★ TNB's own line (`mug_toss` and `basic` in data/lines.js) |
| Center the Bowl | "Stay centered, buddy." | 3.2 s, 1.1 s | Draft |
| Stoneware Slip Splash | "Whoa. That's a lot of slip." | 3.6 s, 1.5 s | Draft |
| Three-AM Kiln Firing | "Cone six! Hold still, you're getting fired!" | 0.7 s, 2.3 s | ★ TNB's own line (`kiln` in data/lines.js) |
| Colossal Speckled-Clay Planter | "...Okay. That's a big pot." | 4.7 s, 1.5 s | Draft |
| Longboard Push & Carve | "Carve left! Carve right! Carve THROUGH!" | 0.6 s, 2.1 s | ★ TNB's own line (`carve` in data/lines.js) |
| E-Bike Tag-Along | "Ride's on me." | 2.9 s, 0.9 s | Draft |
| Metro TAP-Card Hop | "Next stop, you! Doors closing!" | 0.7 s, 0.9 s; 2.2 s, 0.8 s (the tap falls between) | ★ TNB's own line (`metro` and `metro_tap` in data/lines.js) |
| Crosswalk Kickturn Spray | "Look both ways next time." | 3.2 s, 1.3 s | Draft |
| Waymo Tailgate Rescue | "Nobody's driving it. Cool." | 2.3 s, 1.4 s | Draft |
| Baxter Hill Longboard Express | "Bombing the hill! No brakes! Never brakes!" | 1.7 s, 2.6 s | ★ TNB's own line (`bomb` in data/lines.js) |
| Fridge-Light Cold Slice | "Cold pizza is still pizza." | 1.0 s, 1.3 s | Draft |
| You Gotta Fold It | "You gotta fold it." | 1.1 s, 1.0 s | Draft (the move's own name) |
| Pizza-Wheel Slice Cut | "Eight even slices. Every time." | 1.0 s, 1.6 s | Draft (Eight Even Slices is the status it leaves) |
| Chicago Cheese Pull | "Look at that pull." | 1.8 s, 1.0 s | Draft |
| Brick-Oven Peel Toss | "Careful. That's like nine hundred degrees." | 3.9 s, 2.0 s | Draft (the warning comes too late on purpose) |
| Compliments of the Chef | "Compliments of the chef." then "Enjoy." | 2.0 s, 1.4 s; 6.4 s, 0.6 s | Drafts |

A draft line goes into the game only after Tom approves it, wired to its move in the same change (no unused voice). The ★ lines are already in the game word for word; their lengths above are estimates until the take is measured.

## After delivery

Once a move's zip is in the chat, Claude takes the move the rest of the way (the Delivery steps above). Tom's next look is the raw bridges of that move, then the Vibe's reel in the game.
