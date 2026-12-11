# Gamer Geek and Star Baker keyframe brief

Dec 10, 2026 · @Thomas Rivituso

## What this brief is for

This brief lists every keyframe needed for Tom's two remaining battle Vibes, Gamer Geek (6 moves) and Star Baker (6 moves), so a person or another AI can paint them. Claude then turns the keyframes into the animation.

**The game.** The Adventures of Tom is a phone RPG starring Tom's real family, painted in a realistic caricature style: an oversized head, a slim body, soft shading and warm light from the upper left. Tom is 5 ft 11, has short brown hair and a beard, and wears a navy T-shirt with a small NES controller print, grey jeans, white sneakers and a black wristwatch.

**How a battle move is built.** A move is a short timeline, 4 to 10 seconds long:

1. **Keyframes:** still pictures of Tom in each key pose of the move. These are what this brief asks for.
2. **Bridges:** a video model animates between two keyframes. The first and last frame of each bridge video are the two keyframes, exactly. Each bridge is one action, about 1.5 seconds as made, then sped up or slowed in the game.
3. **What the game draws:** anything that leaves Tom's hands or is not part of his body: a thrown object, a cloud, a flame, a star, words, bursts, glows. The game draws these over the video from separate prop pictures. They never appear in a keyframe except while held.
4. **Mouths:** when Tom speaks in a held pose, the game swaps two pictures of that pose, mouth closed and mouth open. The open picture differs from the closed one at the mouth only.

**How to read a move entry.** Each move has:

- the story in one line, its length and its spoken line;
- a table of keyframes, each with a file name, the pose, the hands and prop, the face and the mouth;
- a table of bridges: which keyframe to which, the one action, and how long it shows on screen;
- the prop pictures to paint separately;
- what the last critic said was wrong, so the new keyframes fix it.

Standing means Tom's own standing pose, which already exists: `art/raw/stage/studio-tom-idle-grey.png`. A keyframe called S is the standing pose with the move's prop in hand.

## Rules for every keyframe

Every keyframe is an edit of Tom's standing picture: same canvas, same size, same spot, same look. The video model treats the first and last pictures as fixed, so any drift between keyframes becomes a jump on screen.

| Rule | Detail |
| --- | --- |
| Canvas | 720 x 1280 pixels (portrait 9:16), PNG. |
| Background | Flat solid grey #808080 to every edge. No floor, no shadow, no gradient, no vignette. |
| Start from the anchor | Edit `art/raw/stage/studio-tom-idle-grey.png`. Keep his face, head size, body proportions, hair, beard and drawing style exactly. Change only what the pose needs. |
| Same size and spot | His feet stay on the same row as the anchor (shoe soles near y 1090), and he stays the same height and centred at the same x. A crouch or a lean bends the body; it never shrinks or moves the figure. |
| Whole body | Head to shoes in frame with a clear margin. Nothing cropped, including a raised arm or a held prop. |
| Facing | He faces the viewer's left in three-quarter view, toward the monsters, as in the anchor. Never turn him to face right. |
| Outfit | The anchor's outfit in every frame: navy tee with the small NES controller print, grey jeans, white sneakers, the black wristwatch. (A past set lost the tee print, so his shirt changed mid-move.) |
| Hands, named by position | The near hand is the one on the picture's right, closest to the viewer; it wears the wristwatch, so the sheets call it the wristwatch hand. The far hand is the other. Every keyframe says what both hands do. |
| Props | At most one held prop per keyframe, clearly separate from the body, held the same way in every keyframe of the move. A prop that comes out of a pocket or from behind the back sits in the hand on that side. |
| Faces | Eyes open unless the entry says shut. The face is written as it should be seen: a fierce grin, wide surprised eyes. A past set had his eyes shut or slitted where the move needed them open, and it read wrong. |
| Mouth pairs | Where an entry lists a talk picture (for example ct-B and ct-Bopen), the open one is a mouth-only edit: every pixel outside the mouth and jaw identical to the closed one. |
| Never in a keyframe | Motion lines, blur, sparkles, smoke, glows, words, a second copy of a prop, the thing he throws once it leaves the hand, any other person, any floor or setting. |

**Prop pictures** (the things the game draws) follow the same canvas and grey background: one object per file, centred, whole, painted in the same warm painted style as Tom, never a pencil sketch or flat cartoon. The object is drawn at a size that fills most of the canvas; the game scales it.

## Delivery

Put the pictures in the repo `trivituso81/adventures-of-tom` on branch `main`, one folder per Vibe, named exactly as in the tables below. Deliver one move at a time; Claude starts on a move as soon as its set is complete.

| What | Where and how |
| --- | --- |
| Gamer Geek keyframes and props | `art/raw/keyframes/gamer-geek/` |
| Star Baker keyframes and props | `art/raw/keyframes/star-baker/` |
| Keyframe file name | `<move code>-<frame>.png`, for example `ct-A.png`, `ct-Bopen.png` |
| Prop file name | `<move code>-prop-<thing>.png`, for example `ct-prop-joycon.png` |
| Upload | On github.com: open the folder, then Add file, Upload files, drop the PNGs, Commit changes. |
| Tell Claude | In the chat: "Keyframes are up for Controller Toss" (or the move's code). |
| Keeping an old picture | Every existing picture is in `art/raw/stage/` as `studio-tom-<code>-<frame>.png` (the newest has no suffix). To keep one, say so instead of uploading it again. |

| Vibe | Move | Code | Slot | Length |
| --- | --- | --- | --- | --- |
| Gamer Geek | Controller Toss | ct | Basic | 4.0 s |
| Gamer Geek | Cartridge Blow | cb | Skill 1 | 5.0 s |
| Gamer Geek | Strategy-Guide Bookmark | sg | Skill 2 | 5.0 s |
| Gamer Geek | Four-Player Couch Co-Op | cc | Skill 3 | 7.0 s |
| Gamer Geek | "Hold On, It's Paused!" | ho | Skill 4 | 7.0 s |
| Gamer Geek | Konami Code | kc | Capstone | 10.0 s |
| Star Baker | Starter Splash | ss | Basic | 4.0 s |
| Star Baker | Sheet-Pan Bribe | spb | Skill 1 | 5.0 s |
| Star Baker | Proofing-Drawer Warmth | pdw | Skill 2 | 5.0 s |
| Star Baker | Pastry-Torch Creme Brulee | ptb | Skill 3 | 7.0 s |
| Star Baker | Five-Hundred-Degree Boule | hdb | Skill 4 | 7.0 s |
| Star Baker | Three-Tier Showstopper Cake | tts | Capstone | 10.0 s |

Every Capstone opens with a 1.5 s banner the game already makes; its 10 seconds start after the banner.

## Gamer Geek

Gamer Geek is Tom as a lifelong video game fan: every move is a classic gaming bit played straight, with Tom as a delighted kid. Six moves, 32 keyframes, 10 prop pictures.

### Controller Toss (ct), Basic, 4.0 s

Tom swings his red Switch Joy-Con like a sword, it slips out of his hand, bonks the monster, and he says oops. Line: "Oops! No wrist strap..." from 1.2 s for 1.7 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| ct-S | Standing, as the anchor | Near hand holds the red Joy-Con (a little oversized, about forearm length, loose wrist strap) hanging at his side; far hand relaxed | Playful, eyes on the monster | Closed |
| ct-A | Sword pull-back: body twisted back, weight on the back foot | Near hand grips the Joy-Con like a sword hilt, cocked back behind his near shoulder, elbow bent high; far arm stretched forward for balance, clear of the body | Focused, playful, eyes on the monster | Closed |
| ct-B | Follow-through at full reach, leaning forward | Near arm stretched forward and up at head height, hand open and empty; far arm back for balance | Surprised: wide eyes, brows up, tracking the flying controller | Closed |
| ct-Bopen | Same as ct-B | Same | Same | Open, a natural uh-oh oval |
| ct-C | Same body as ct-B (face-only edit) | Same | Embarrassed: brows down and pinched, a sheepish grimace | Closed |
| ct-Copen | Same as ct-C | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| ct-S to ct-A | The Joy-Con swings up and back into the sword pull-back | 0.0 to 0.6 s |
| ct-A to ct-B | One full sword swing forward; at full reach the Joy-Con slips out of his hand and flies off up and to the left, leaving the frame at once | 0.6 to 1.2 s (release at about 1.0 s) |
| ct-C to standing | The empty arm comes down to his side | 2.2 to 3.1 s |

Prop: **ct-prop-joycon**, the same red Joy-Con as in his hand, with the loose strap. The game flies it from his hand to the monster and bounces it off. Last critic: the pull-back read as holding it up by his ear to throw, so the slip looked deliberate; his face never turned embarrassed.

### Cartridge Blow (cb), Skill 1, 5.0 s

Tom blows into an old NES cartridge, a huge dust cloud swallows the monster, and he coughs. Line: "1989 dust..." from 2.5 s for 1.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| cb-S | Standing | Both hands hold the grey NES cartridge (a little oversized, about forearm length) low in front of him | A dry, wry smile | Closed |
| cb-R | Standing | Both hands hold the cartridge up in front of his chest, open end with the contacts up | Eyes on the cartridge, focused | Closed |
| cb-P | Head dipped | The cartridge raised to his mouth, the open end touching his lips | Cheeks puffed hard, eyes shut, blowing | Closed, lips on the slot |
| cb-D | Standing, cartridge lowered | Both hands hold the cartridge under his chin, mouth fully visible | A dusty squint: eyes narrowed but open, nose wrinkled | Closed |
| cb-Dopen | Same as cb-D | Same | Same | Open, a dry cough |

| Bridge | The one action | On screen |
| --- | --- | --- |
| cb-S to cb-R | The cartridge comes up to his chest | 0.0 to 0.5 s |
| cb-R to cb-P | The cartridge comes up to his lips and he gives one big blow | 0.5 to 1.3 s (the cloud bursts at 0.7 s) |
| cb-P to cb-D | Cheeks deflate, the cartridge comes down under his chin, the squint | 1.3 to 2.1 s |
| cb-D to cb-S | The cartridge comes down low (he finishes the line as it does) | 3.7 to 5.0 s |

Prop: **cb-prop-dustcloud**, a big billowing cloud of grey game dust with soft edges. The game also uses it small as the wisp past his face. Last critic: his eyes were shut in a calm smile where he should squint and cough; the held pictures had a plain shirt, so the print appeared in the last clip.

### Strategy-Guide Bookmark (sg), Skill 2, 5.0 s

Tom reads the monster's weakness out of a game strategy guide, then swings the book round so its glowing page dazzles the monster. Line: "Page forty-seven. Weak to... this!" from 0.3 s for 2.6 s; silent during the pivot, "this!" at 2.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| sg-S | Standing | The thick glossy strategy guide (big-magazine size, bright game-art cover, colourful sticky tabs) shut, tucked under his near arm | A pleased smile | Closed |
| sg-A | Reading, leaning in | Guide held open on his near forearm against his chest; far-hand finger jabbing the page | Eyes on the page, one brow raised | Closed |
| sg-Aopen | Same as sg-A | Same | Same | Open |
| sg-B | The reveal, a quarter pivot toward the monster | Open guide pushed out toward the monster at arm's length, its glowing neon-yellow page facing the monster and the viewer | Head turned to the monster, brows raised, a knowing smile | Closed |
| sg-Bopen | Same as sg-B | Same | A big happy open grin | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| sg-S to sg-A | The guide comes up and snaps open across his forearm | 0.0 to 0.5 s |
| sg-A to sg-B | His head snaps to the monster and he swings the open guide round and out toward it | 2.2 to 2.6 s |
| sg-B to sg-S | The guide shuts and comes down under his arm | 3.3 to 5.0 s |

Props: none; the game paints the highlighter glare from the page to the monster. Last critic: there was no gesture on "this!" because sg-B was the reading pose again (seven tries at the turned book failed); sg-B must look clearly different from sg-A.

### Four-Player Couch Co-Op (cc), Skill 3, 7.0 s

A couch slides in behind the family, Tom challenges everyone to Mario Party, mashes his controller, and crowns himself Party Star while a rainbow blast hits every monster. Lines: "Mario Party! Let's go!" from 0.15 s for 1.15 s; "I'm the Party Star!" from 3.5 s for 1.4 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| cc-S | Standing | Both hands hold the corded game controller (a little oversized) low in front of him, cord hanging | A grin | Closed |
| cc-A | The challenge, leaning forward | Controller raised to chest height in both hands, held out toward the monster | Bright excited eyes, a confident grin | Closed |
| cc-Aopen | Same as cc-A | Same | Same | Open, shouting |
| cc-B | Hunched over the controller | Both thumbs on the buttons, elbows in | Eyes locked on the controller, brows knit, lips pressed | Closed |
| cc-B2 | The same hunch, clearly different | Thumbs pressed on other buttons, shoulders and elbows shifted, controller tilted the other way | Same | Closed |
| cc-C | Victory pose | Controller held high overhead in both hands, cord attached | A proud happy smile | Closed |
| cc-Copen | Same as cc-C | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| cc-S to cc-A | The controller comes up to his chest | 0.0 to 0.3 s |
| cc-A to cc-B | He drops into the hunch | 1.4 to 1.8 s |
| cc-B to cc-B2 | Thumbs mashing (played forward and back, faster each pass) | 1.8 to 3.4 s |
| cc-B2 to cc-C | He springs up into the victory pose | 3.4 to 3.7 s |
| cc-C to cc-S | The controller comes down low | 5.4 to 7.0 s |

Props: **cc-prop-couch** (a long modern brown leather couch, clean mid-century lines, side view) and **cc-prop-partystar** (a giant shining gold star). Last critic: the controller sat at his belt for the first line; the mash read as one calm hunch; the spring into victory failed three times as a video because the controller turned see-through, so keep the controller in both hands in cc-C.

### "Hold On, It's Paused!" (ho), Skill 4, 7.0 s

Tom hits START on a Game Boy and the monster freezes under a PAUSED sign while he begs everyone not to touch anything. Line: "Hold on! It's paused! Nobody touch anything!" from 0.15 s for 3.05 s: "Hold on!" in ho-A, "It's paused!" on the slam, the rest in ho-B.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| ho-S | Standing | Near hand holds the classic grey Game Boy (a little oversized) low at his side; far hand relaxed | Relieved, neutral | Closed |
| ho-A | Game Boy up in front of him | Near hand holds it at chest height, turned three quarters so its screen faces him and its buttons show; far hand raised straight above it, close to his body, over START | Alarmed eyes, brows up | Closed |
| ho-Aopen | Same as ho-A | Same | Same | Open, alarmed |
| ho-B | The slam, leaning a little over the Game Boy | Far hand pressed flat and hard on START, the Game Boy dipped by the press | Earnest, wide-eyed, guarding it | Closed |
| ho-Bopen | Same as ho-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| ho-S to ho-A | The Game Boy comes up and the far hand rises straight up above it | 0.0 to 1.2 s |
| ho-A to ho-B | The hand slams down on START | 1.2 to 1.35 s |
| ho-B to ho-S | The Game Boy comes down to his side | 5.8 to 7.0 s |

Prop: **ho-prop-paused**, a classic grey game pause banner reading PAUSED. Last critic: three tries of the hand rising swung the arm out wide like a wave, so ho-A's hand must sit directly above the Game Boy; the press on START was too small to see. This move also waits on a game fix (card c-pausehold1), not on art.

### Konami Code (kc), Capstone, 10.0 s

A giant controller drops onto the field, Tom hops the Konami Code across its buttons, and a rainbow wave of game static flattens every monster. Line: "Up, up, down, down, left, right, left, right, B, A!" from 0.9 s for 3.7 s, one word a hop.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| kc-A | One-foot balance, the near foot down, the other knee lifted | Both arms out to the sides for balance | A focused, happy smile, eyes open | Closed |
| kc-Aopen | Same as kc-A | Same | Same | Open (the game pastes it on every hop word) |
| kc-A2 | Landing of a hop, the same foot down, knee bent | Arms out | Same, eyes open | Closed |
| kc-B | Victory pose | Both arms thrown up in a V | A big happy open-mouth smile | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to kc-A | He hops onto the controller | 0.6 to 0.9 s |
| kc-A to kc-A2 | One hop on one foot (played forward and back for ten hops) | 0.9 to 4.6 s |
| kc-A to kc-B | He springs off one foot into the victory pose | 5.2 to 6.0 s |
| kc-B to standing | The arms come down | 8.0 to 9.6 s |

Props: **kc-prop-floorpad** (a giant retro controller lying flat on the ground in perspective, seen from the front and above, with clearly separated D-pad, B and A pads, painted warm, not sketched), **kc-prop-arrow**, **kc-prop-b**, **kc-prop-a** (three bold button icons; the game turns the arrow for up, down, left and right) and **kc-prop-wave** (a wide wave of rainbow game static with a curling crest and soft edges). Last critic: his eyes were shut on most hops; the floor controller looked like a pencil sketch next to the painted scene.

## Star Baker

Star Baker is Tom as a proud home baker, giddy about his bakes: every prop is giant, every face is big and cartoon-warm. Six moves, 18 keyframes, 9 prop pictures. Every prop here comes out from behind his back in the first bridge and goes back there at the end, so the standing pose is empty-handed at both ends. The lines are drafts until recorded.

### Starter Splash (ss), Basic, 4.0 s

Tom flings his giant jar of sourdough starter, one huge glob splats the monster, and he apologizes like it's an overexcited pet. Line: "Sorry. He's very active today." from 1.35 s for 1.6 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| ss-A | Standing | Both hands hold a giant glass jar of bubbly cream-coloured sourdough starter at his chest, tilted toward the monster so its orange rubber band and masking-tape label BREADY MERCURY show | A big proud ta-da: brows high, eyes huge and sparkling on the jar, giant grin | Closed |
| ss-B | Follow-through of the fling, leaning forward | Both arms out at full reach, the jar tipped forward | An exaggerated apologetic cringe: brows pinched high together, eyes huge on the monster, teeth clenched | Closed |
| ss-Bopen | Same as ss-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to ss-A | The jar swings out from behind his back to his chest | 0.0 to 0.5 s |
| ss-A to ss-B | He flings the jar forward with both arms (the starter stays in the jar; the game throws the glob at full reach, 0.85 s) | 0.5 to 1.3 s |
| ss-B to ss-A, then ss-A to standing | The same two bridges played backward | 3.0 to 4.0 s |

Prop: **ss-prop-glob**, one big wobbly glob of bubbly cream-coloured starter.

### Sheet-Pan Bribe (spb), Skill 1, 5.0 s

Tom slides a giant cinnamon roll on a sheet pan to one family member, heals them, and stage-whispers to keep it from the others. Line: "Perfectly pillowy!" from 1.5 s for 1.3 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| spb-A | Standing | Both hands hold a giant silver sheet pan up at his chest, tilted toward the viewer so the one enormous glazed cinnamon roll on it shows, white icing dripping | A huge delighted grin, brows high, eyes shining on the roll | Closed |
| spb-B | Leaning in after the slide | Near hand forward and empty, low; far hand cupped dramatically beside his mouth | Eyes cut hard sideways toward the family (the viewer's right), brows shot way up, a giant tight-lipped secret grin | Closed |
| spb-Bopen | Same as spb-B | Same | Same | Open, a stage whisper |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to spb-A | The pan swings out from behind his back to his chest | 0.0 to 0.6 s |
| spb-A to spb-B | He crouches a little and pushes the pan forward along the ground like sliding a plate down a diner counter, lets go (0.9 s), and his far hand comes up to cup beside his mouth | 0.6 to 1.4 s |
| spb-B to standing | He drops the whisper and straightens up | 4.2 to 5.0 s |

Prop: **spb-prop-pan**, the shiny silver sheet pan with the enormous glazed cinnamon roll, seen from the side and a little above. The game skids it to the chosen family member.

### Proofing-Drawer Warmth (pdw), Skill 2, 5.0 s

Tom tugs open a warm proofing drawer full of rising dough, and a cozy cloud of steam rolls over the monster and slows it down. Line: "Prepare to be stretch and folded!" from 1.15 s for 0.8 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| pdw-A | Bent forward from the hips | Near hand hooked at waist height on an invisible latch handle (the game draws the drawer there); far hand relaxed | Brows high, eyes huge and bright, a giant eager grin | Closed |
| pdw-B | Rocked back | Both hands clasped happily at his chest | A cozy happy sigh: eyes squeezed shut, brows high, huge warm grin, shoulders relaxed | Closed |
| pdw-Bopen | Same as pdw-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to pdw-A | He bends and hooks the handle | 0.0 to 0.5 s |
| pdw-A to pdw-B | One quick tug, he lets go and rocks back, hands clasped | 0.5 to 1.0 s |
| pdw-B to pdw-A, then pdw-A to standing | The same two bridges played backward | 3.6 to 5.0 s |

Props: **pdw-prop-drawer-shut** and **pdw-prop-drawer-open** (a waist-high stainless steel proofing drawer with a glowing amber window, shut and sprung open; its handle at the height of his near hand in pdw-A), **pdw-prop-dough** (three oversized round pale dough balls), **pdw-prop-steam** (a big soft rolling cloud of warm white steam with a golden glow).

### Pastry-Torch Creme Brulee (ptb), Skill 3, 7.0 s

Tom blasts the monster with a giant kitchen blowtorch, calls it just a little toasty, and caramelizes a sugar-glass shield around a hurt family member. Line: "A perfectly crispy coating!" from 1.0 s for 1.2 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| ptb-A | Standing | Both hands hold a giant orange kitchen blowtorch, half his height, upright at his chest, the silver nozzle pointed at the monster and turned so the trigger shows | Brows high, eyes huge and sparkling, a giant kid grin | Closed |
| ptb-B | Braced, leaning back | Squeezing the trigger, nozzle forward toward the monster | Huge wide-eyed kid delight, a giant beaming grin | Closed |
| ptb-Bopen | Same as ptb-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to ptb-A | The torch swings out from behind his back to his chest | 0.0 to 0.6 s |
| ptb-A to ptb-B | He squeezes the trigger and braces, leaning back | 0.6 to 1.0 s |
| ptb-B to ptb-A | The same bridge backward: the torch comes back upright | 3.1 to 3.6 s |
| ptb-A to standing | The first bridge backward: the torch goes behind his back | 6.3 to 7.0 s |

Prop: **ptb-prop-flame**, a long roaring kitchen-torch flame, blue at the nozzle and orange at the tip, pointing left. The game draws the burst, the golden spark and the sugar-glass dome.

### Five-Hundred-Degree Boule (hdb), Skill 4, 7.0 s

Tom lifts the lid off a roaring Dutch oven, the heat blasts every monster, and he gets misty-eyed over his perfect loaf. Line: "500 degrees!" from 2.45 s for 1.4 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| hdb-A | Standing | Both hands hold a heavy bright red cast-iron pot lid level in front of him at waist height (the game slides the pot in under it) | Big emotional pride: brows tilted high in the middle, huge glistening eyes on the pot | Closed |
| hdb-B | Leaning back | Holding the lid up and off to the far side, gazing down at the pot | Full cartoon misty-eyed pride: huge sparkling eyes with a sheen of tears, a big emotional grin | Closed |
| hdb-Bopen | Same as hdb-B | Same | Same | Open |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to hdb-A | The lid swings out from behind his back and he holds it level | 0.0 to 0.7 s |
| hdb-A to hdb-B | He heaves the lid up and leans back holding it to the side | 0.7 to 1.2 s |
| hdb-B to hdb-A | The same bridge backward: the lid goes back over the pot | 5.4 to 6.0 s |
| hdb-A to standing | The first bridge backward | 6.4 to 7.0 s |

Prop: **hdb-prop-pot**, a big bright red cast-iron Dutch oven, open, a perfect golden boule glowing inside, at a size whose opening matches the lid in his hands.

### Three-Tier Showstopper Cake (tts), Capstone, 10.0 s

A towering sparkler cake rolls onto the dark stage, erupts in golden fireworks, and Tom sends a slice flying to every family member. Line: "Three tiers of your favorite flavor!" from 5.05 s for 1.3 s.

| File | Pose | Hands and prop | Face | Mouth |
| --- | --- | --- | --- | --- |
| tts-A | Presenting, like a showman | Both arms thrown open wide at waist height, palms up | A massive sparkling-eyed showman grin, brows high | Closed |
| tts-Aopen | Same as tts-A | Same | Same | Open, calling out |
| tts-B | A deep happy bow | Arms out to the sides or one across his waist, as a showman bows | Full joy: eyes squeezed shut, a huge beaming grin | Closed |

| Bridge | The one action | On screen |
| --- | --- | --- |
| standing to tts-A | He throws his arms open wide, peaking as the cake stops | 2.2 to 3.2 s |
| tts-A to tts-B | He sweeps into a deep bow | 7.4 to 8.8 s |
| tts-B to tts-A, then tts-A to standing | The same two bridges played backward | 8.8 to 10.0 s |

Prop: **tts-prop-slice**, one slice of the three-tier cake: pink, cream and blue layers with a sugar flower. The cake on its brass cart already exists.

## After delivery

Once a move's keyframes and props are in its folder, Claude takes the move the rest of the way. Tom's next look is the Vibe's reel in the game.

1. **Check the pictures.** Claude measures each keyframe against the anchor (feet row, height, centre, outfit, canvas, background) and each mouth pair (no change outside the mouth). A picture that fails goes back to Tom in the chat with the reason; nothing is fixed by guessing.
2. **Make the bridges.** One video per bridge on fal (MiniMax H3 Max image to video at 768p, the two keyframes locked as first and last frame, motion words only), the price said in the chat first. Claude checks every frame of each video against the bridge's one action.
3. **Cut out.** A cut-out (Bria) of each video that passed, then the frames picked and baked for the game.
4. **Wire and test.** The move file is written from the timings above, with the props, lines and game-drawn effects, and a test is added for it.
5. **Critique.** The move is recorded in real fights at the phone size and scored by a separate critic, up to four rounds of free fixes.
6. **The reel.** BATTLE LAB, SOLO, Tom, then REEL: GAMER GEEK or REEL: STAR BAKER plays every finished move of the Vibe in a row.
