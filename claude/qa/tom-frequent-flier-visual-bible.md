# Tom's Frequent Flier: the Visual Bible (QA pass bar for six moves)

Written 2026-12-05 for card c-geminiff1. Sources: `claude/battle-spec-v12.1.md` section 4.1, `claude/animation-studio.md` (sections 2, 4, 8), `claude/studio/batch-00-pilot.md`, `claude/studio/batch-01.md`, the live move files `data/moves/move-*.json` (the numbers below are read from them), `data/b3-kit-tom.js` (card text) and `data/lines.js` (spoken lines).

## How to use this document

This is what each move is SUPPOSED to look like as a finished, production-quality studio animation. It is the pass bar. Nothing here is lowered to excuse an old clip, a placeholder or an unfinished asset. If the screen shows anything older, rougher or different from what is written here, that is a FAIL and you say exactly what differed.

Rules for the reader (a QA tester working in a live browser):

| # | Rule |
|---|---|
| V1 | Compare what you SEE to this text. Do not assume the game is right because it is the game. |
| V2 | Times are on the move clock, measured from the moment Tom's own animation starts after you confirm the move. Allow plus or minus 0.25 s on any beat and plus or minus 1.0 s on the total (a short engine lead-in before the move starts is normal: report it separately). |
| V3 | Where a beat is under one second, you will not catch it in one trigger. Trigger the move 2 or 3 times and sample a different moment each time (the task file says when). |
| V4 | A beat you could not see clearly is CANNOT JUDGE for that beat, never a PASS. |
| V5 | Words in quotation marks are exact. Quote on-screen text exactly. |

## 1. Screen geometry (so you know where to look)

The monsters stand on the left half of the screen. The family stands on the right half and faces LEFT, toward the monsters. In Solo, the family is Tom and Grace (Grace is a stand-in who never acts). The monster is The Big One, a large old turtle-like pond monster with a muffin-tin crown (one large target, left side). Tom's "home" is his standing spot in the family line. A move that says "he stays home" never moves him toward the monsters. Arm names: "the wristwatch arm" is the one wearing the watch (the trailing arm); "the forward arm" is the one without the watch.

Tom is the baseline character: 5'11, an oversized head on a slim body.

## 2. Global production quality and look-and-feel bar (applies to all six moves)

### 2.1 Hero model and art lock

Every frame of Tom, in every move, must be the same Battle Hero as his standing idle (`@Tom_Idle_Grey`): the same head shape and size, the same face and hairline, navy shirt, grey jeans, dark shoes, the same proportions, dark-brown ink contours and a soft colored-pencil grain, a warm light from the upper left and a clear ground line under his feet. His head must not change size from frame to frame or from move to move. His expression in these moves is SMUG: one eyebrow raised, eyes half-lidded, a closed-lip smirk (Tom's own direction, 12-04). The only exceptions are the mouth while a line is spoken and a blink.

Automatic FAIL for the move:

| Tell | Meaning |
|---|---|
| A different looking Tom | Different head size, a different face, a different shirt color, a different style (flatter, glossier, more cartoon or more photo-real than the idle), or a visibly older sprite or clip style. |
| Pixel art | Any chunky pixel look on Tom, a prop or the stage pieces. The game's look is hand-painted, not pixel art. |
| A freeze-frame cut-out | Tom reads as a still picture slid around, with no body motion for more than 1.5 s while no line is being spoken. |

### 2.2 Composite and matte cleanliness

Tom and every prop sit cleanly on the battle scene. Zero of the following, anywhere, at any time:

- A faint darker or lighter rectangle, glow box or tinted box around Tom or around a prop.
- A flat grey (#808080) or hot magenta (#FF00FF) fringe or halo on any edge. Soft pink or grey outlines count.
- Pinholes: small see-through dots or slits inside the grey jeans, the shirt, the arms or a prop.
- Blurry upscaling: Tom softer or lower resolution than the scenery around him.
- Tom flickering, popping in size, or shifting sideways between frames when he should be standing still. His feet stay on the same ground line unless the move says he moves.

### 2.3 Seven-state motion and join continuity

A finished move is built from states that start and end on Tom's standing pose:

1. Home idle (he is standing and breathing in the battle)
2. Run-in, only for moves marked "he runs" below
3. Entry into the prop or stance
4. Peak action
5. Spoken-line hold (see 2.4)
6. Recovery or stow
7. Return to home idle (and the run home, for moves that ran in)

Every join between two states must be clean. FAIL for: a sudden pose snap (arms jump position between two frames), a scale pop (Tom suddenly bigger or smaller), a ghost limb (a third arm or a half-faded arm for a frame), a thrown or held prop that teleports back into his hand or into place, a clip that plays backward by mistake where the move does not call for it, or a visible cut that is not hidden by a flash, dash or slide the move names. Where a recovery is a part "played backward" it must look like a natural reverse of the motion (arms lower, hand returns), not a rewind with a jump at the end.

### 2.4 The spoken-line hold

Every move has one spoken line (a synthetic computer voice is fine until Tom records it). While the line plays:

- Tom's mouth opens and closes in time with the words. It must visibly move, on the syllables, and END CLOSED.
- He holds his pose (not a dead statue): small head or face life is expected. A hold over 1.5 s where nothing at all changes except the mouth is a FAIL for "dead frozen statue" only if the mouth ALSO does not move. A moving mouth on a held pose is correct and passes.
- The text of the line must be exactly the one in the table for that move.

### 2.5 Props and set pieces

Props are hand-drawn ink and colored-pencil art that matches Tom's style (never plain code shapes, flat color rectangles, or emoji). They are believable in scale next to Tom and Grace, layered correctly (a thing that is "in front of Tom" overlaps his legs; a thing "behind" does not), and each one has a clean contact: the hand reaches the prop at the moment it is released, no hand clipped through it, no prop floating loose. No prop may be cut off at the edge of the screen in portrait (430 by 860) or in landscape (key L), and every prop must leave the screen or fade out cleanly when its beat ends.

### 2.6 UI and callouts

Floating words (such as "ZONE 1") are crisp, on screen long enough to read, and do not overlap a status pill, a damage number or a name label. No truncated text, no empty boxes where a letter should be, no stacked text that hides other text. A hit shows a damage number or a status icon on the right unit at the right moment. Status icons appear on the unit the move affects and stay readable.

### 2.7 The finished-state rule (important)

If any of these shows up, the verdict is FAIL even if the move "works": an old pre-studio clip (a different looking Tom, a hard cut to a plain pose, a motion that is a different action from the one written here), a missing prop or stage piece that this text names, a placeholder shape instead of painted art, a missing or wrong line, wrong text in a callout, or a move that ends long before or after its target time.

## 3. Move by move

Tom's Frequent Flier moves in the game's order. Pep is shown as it appears on the card. All moves are fired from the MOVES list of Tom's turn. Aim is automatic at The Big One.

### MOVE 1: Reserve Card Flex (Basic)

| Field | Value |
|---|---|
| Slot, cost | Basic, 0 Pep (gives +2 Pep) |
| Flavor, target | Racket, one foe |
| Card description (exact) | "Light Racket hit. Eyes On Me: monsters aim at Tom more until his next turn ends." |
| Short line on the card | "Light hit. Monsters aim at Tom more." |
| Target length | About 3.8 s of animation (Basic maximum 4.0 s on screen at normal speed) |
| He runs in? | Yes: runs to the monster, then runs home |
| Spoken line | "Do you take AmEx?" |

Intended comedy beat and physical feel: a snooty frequent flier "flexes" his reserve card at the monster as a status symbol and dismisses it. The attitude is bored, smug superiority. The hit is a limp, disdainful flick of a card, NOT a real swing: it should feel light and rude, not forceful. The silhouette must read at phone size: a small card held up beside his face, then two dismissive flicks.

Second by second (move clock):

| Time | Tom | Props, game effects |
|---|---|---|
| 0.00 to 0.45 | He runs from home toward the monster (his run video, a normal pace, arms pumping, not sliding). At about 0.40 s a small tan dust puff appears at the spot where he stops next to the monster. | Dust puff at the strike spot. |
| 0.45 to 1.00 | DRAW: a fast pocket draw. He pulls a card out of his pocket and brings it up beside his face. The draw is quick (about half a second). | A short "ding" sound as the card comes out (at about 0.9 s). The card is a small flat rectangle, held in the hand that is beside the pocket. A metal brag tag clips flat on his belt and stays there. |
| 1.00 to 1.65 | LINE HOLD: he holds the card up beside his face and says "Do you take AmEx?" with a smug face (one eyebrow raised, half-lidded eyes, smirk), eyes open, BEFORE he turns away. The mouth moves with the words. | No prop change. |
| 1.65 to 2.95 | SHOO: he shoos the monster away with TWO limp flicks of the card, chin up, eyes half closed. First flick at about 2.05 s, second flick at about 2.40 s. | On flick 1: a whoosh sound, a violet ribbon (deep purple, about #6B3FA0) arcs from the card to the monster, the monster rocks back slightly (about 5 px). On flick 2: a whoosh, a very short freeze of about 4 frames, the monster is knocked back farther (about 18 px), and the gold words "NOT ON THE LIST" (a pale gold, about #F1D58C) appear above the monster and stay about 1.1 s. A light-hit damage number shows on the second flick. |
| 2.95 to 3.20 | The shoo played backward: the card returns to beside his face. | |
| 3.20 to 3.45 | The card goes back into his pocket (the draw played backward, fast). | |
| 3.45 to 3.82 | He runs home to his spot in the line. A small dust puff appears at his feet when he lands home (at about 3.7 s). | Dust puff at home. |

Result: a light Racket damage number on The Big One. The Eyes On Me status icon appears on Tom (monsters now prefer to aim at him). Clean return to idle, ribbons back.

Specific FAIL tells: the card is a different color shape than a card; the line is anything other than "Do you take AmEx?"; the second flick lands before the first; no violet ribbon; no gold "NOT ON THE LIST" text; the text overlaps the damage number; Tom slides to the monster without running legs.

### MOVE 2: Baggage Blockade (Skill 1)

| Field | Value |
|---|---|
| Slot, cost | Skill 1, 2 Pep |
| Flavor, target | Clobber, self (a ward) |
| Card description (exact) | "For 2 turns, any monster that hits Tom with a melee or thrown attack gets a Clobber bag thrown back from the wall." |
| Short line on the card | "For 2 turns, Tom throws a bag at monsters that hit him." |
| Target length | About 5.0 s |
| He runs in? | He steps forward a short way (about 36 px) and returns |
| Spoken line | "Zone One on-ly." (said as "Zone One only", the mouth opening on each beat) |

Intended comedy beat and physical feel: an airline gate agent shuts down boarding. Tom plants his feet, raises his fists in a guard, then puts one flat palm out like a stop sign: "Zone One only." A wall of mismatched luggage thumps down in front of him. It should feel like a gate agent's authority: calm, flat, final. The bags must feel heavy (a thud on landing). The silhouette must read: a clear stop-sign palm and a clear row of four bags.

Second by second:

| Time | Tom | Props, game effects |
|---|---|---|
| 0.00 to 0.55 | He steps forward from home (a short run or step, not a slide). | |
| 0.55 to 1.22 | GUARD: he plants his feet and brings both fists up in a boxer-style guard. | |
| 1.22 to 2.10 | PALM: he pushes one palm out flat like a stop sign; the other hand hangs by his side. At the moment of the push (about 1.6 s) a hit beat: a short freeze (about 90 ms), a small horizontal screen shake (about 6 px for 0.16 s), a dull "thud", a short gold ribbon between the two palm points, and the gold words "ZONE 1" above the palm (about 0.6 s). | Four bags fall in from ABOVE the screen, one after another about 0.12 s apart, each taking about 0.4 s to land, standing upright side by side in front of Tom in this order from nearest the monsters outward: a fat navy canvas duffel with two short straps and a brass zipper (slightly slumped), a bright red hard-shell rolling suitcase with a telescoping handle and a white luggage tag, Tom's own carry-on roller, and a tan leather weekender with brown handles and a brass buckle strap. Each lands with a small settle. The ward status icon appears on Tom. |
| 2.10 to 3.45 | HOLD with the line "Zone One on-ly.": he holds the stop-sign palm; the mouth opens on each beat of the line; smug face. At the end of the hold the words "WARD UP (2T)" appear over Tom (about 0.9 s). | The bag wall stays standing. |
| 3.45 to 3.65 | The last three pictures of the palm play backward: the held pose melts back toward the push. | |
| 3.65 to 4.03 | The palm push played backward: hand returns down to his side. | |
| 4.03 to 4.43 | The guard played backward: fists lower, back to his standing pose. | |
| 4.43 to 5.0 | He steps back home. | The bag wall stays in front of him while the ward lasts (2 turns), then fades (about 0.35 s). |

Reaction beat (look for it when The Big One attacks Tom while the ward is up): the tan weekender is thrown back from the wall in a short arc to the attacker (about 0.45 s), the monster is knocked back (about 18 px) and the words "PLEASE WAIT TO BE CALLED" appear over the monster for about 1.2 s. If The Big One never attacks Tom in the turns you watch, mark this beat CANNOT JUDGE.

Result: a ward status icon on Tom for 2 turns. No damage number on The Big One from the cast itself (it is a ward).

Specific FAIL tells: fewer or more than four bags; bags that do not fall from above; a bag standing on the wrong side (behind Tom instead of in front); bags cut off at the screen edge; the old single-clip style (Tom does one generic punch or one sliding pose with no guard, palm and hold); no "ZONE 1" text; no thud; the bags vanish at once instead of staying for the ward.

### MOVE 3: Overweight Bag Bash (Skill 2)

| Field | Value |
|---|---|
| Slot, cost | Skill 2, 2 Pep |
| Flavor, target | Clobber, one foe |
| Card description (exact) | "Tom heaves his overstuffed roller bag into the monster: a standard Clobber hit that cuts its Attack by 20% for 2 turns." |
| Short line on the card | "Hit. The monster's Attack drops." |
| Target length | 5.00 s |
| He runs in? | No: he stays home the whole time |
| Spoken line | "Oops, I think I went over the weight limit again." |

Intended comedy beat and physical feel: false innocence. Tom shoves a hugely overstuffed bag at the monster with both arms, deadpan, then says "Oops, I think I went over the weight limit again." The bag is HEAVY: it lands with a thud and a squash, slides, and bowls into the monster. It must feel physical and weighty; the shove is a quick, two-handed push, the line is a long, smug, bored hold.

Second by second:

| Time | Tom | Props, game effects |
|---|---|---|
| 0.00 to 0.50 | BRACE: both hands come up from his sides to in front of his belly, palms facing forward, ready to push. | At about 0.15 s the line starts (speech), and a very large carry-on roller bag (Tom's carry-on with a bright yellow "HEAVY" tag flapping, drawn about three times normal size) DROPS from above the screen in front of Tom. |
| 0.48 to 0.50 | | The bag lands: a squash (wider and flatter for a frame), a "bump" sound and a screen shake (about 6 px, 0.16 s). It then stands upright, settled, in front of Tom. |
| 0.50 to 0.88 | SHOVE: both arms shoot straight out at shoulder height, his upper body tipping forward. Full reach at about 0.88 s. | |
| 0.88 to 1.30 | | The bag slides across the ground toward the monster: starts slowly (about a quarter of the way at about 1.04 s), speeds up, reaches the monster at about 1.30 s. |
| 1.30 | | CONTACT: a very short freeze (about 80 ms), a heavy "thud", the monster is knocked back (about 18 px), a strong shake (about 10 px for 0.2 s). A standard Clobber damage number appears. The bag keeps tipping forward. A second smaller shake at about 1.7 s. |
| 1.30 to 2.10 | | The bag falls over (tumbles about 95 degrees) and fades out by about 2.1 s. |
| 0.88 to 4.35 | HOLD: Tom holds the shoved pose and finishes the line. The mouth follows his voice and ENDS CLOSED. | |
| 4.35 to 5.00 | SETTLE: arms come down to his sides, he straightens up to his standing pose. | |

Result: Clobber damage number, and a status icon on The Big One for Attack Down (the game calls it Bag Bashed), 2 turns.

Specific FAIL tells: the bag is small, a plain rectangle, has no yellow HEAVY tag, or is drawn behind Tom; it appears already in front of the monster; no squash or thud on landing; the contact is not a slide-and-hit but a teleport; the line is cut off or wrong; the hold is a dead statue with a closed mouth for the whole line; the move ends at a different time (target 5.0 s).

### MOVE 4: Suite Door Slide (Skill 3)

| Field | Value |
|---|---|
| Slot, cost | Skill 3, 3 Pep |
| Flavor, target | Support, two adjacent allies |
| Card description (exact) | "For 2 turns, a hit aimed only at the family next to Tom lands on Tom instead, 35% weaker. Each one he takes gives him 1 Pep." |
| Short line on the card | "For 2 turns, Tom takes hits for the family beside him." |
| Target length | 7.00 s |
| He runs in? | No: he stays home |
| Spoken line | "Go away." |

Intended comedy beat and physical feel: first-class privacy. Tom swings his arms open like opening a pair of doors, says "Go away." with total smug dismissal, then slams his hands together; sleek pod doors slide shut around him and the ally beside him, with a hotel "DO NOT DISTURB" sign. The slam is quick and crisp; the doors are slick and expensive, not clunky.

Second by second:

| Time | Tom | Props, game effects |
|---|---|---|
| 0.00 to 1.30 | OPEN: both arms swing out wide to his sides, like opening a pair of doors, smug face. | |
| 1.30 to 2.80 | LINE HOLD: he holds his arms out. A 0.3 s beat, then he says "Go away." (about 1.2 s, the mouth moving on the words), a 0.3 s beat, mouth closed at the end. Smug: one eyebrow up, half-lidded eyes, smirk. | |
| 2.80 to 3.30 | SLAM: both hands slam together at his chest and his head tips in a small nod. The slam is fast. | At the closing moment (about 3.24 s): a "ding" sound; the words "DO NOT DISTURB" (a warm tan-gold, about #FFCF8A) appear above the group of allies, over a small sign near Tom and Grace (about 1.2 s). Sleek pod doors slide shut around Tom and the adjacent ally (about 0.45 s). A status icon for the cover appears. |
| 3.30 to 5.40 | HOLD: he stands with his hands pressed together, smug, mouth closed. | The doors stay shut. |
| 5.40 to 6.30 | The slam played backward: hands come apart, back to arms wide. | |
| 6.30 to 7.00 | The arms-out swing played backward: arms lower to his standing pose. | The doors stay around the pair while the cover lasts (2 turns), and open in reverse (about 0.35 s) when it ends. |

Reaction beat (look for it when The Big One attacks Grace while the doors are up): a pale blue flash (about 0.25 s) on the covered ally, the words "REDIRECTED TO TOM" over that ally (about 1.1 s) and a small shake, and the damage lands on Tom instead, 35% weaker, giving him 1 Pep. If it never happens in the turns watched, mark CANNOT JUDGE.

Result: a cover status icon on Tom and the ally for 2 turns. No damage number on The Big One from the cast.

Specific FAIL tells: no doors (the "DO NOT DISTURB" text alone is not enough); the sign floating over the water or away from the family; doors drawn as flat rectangles; the line missing or not "Go away."; the slam slow; Tom moves from home; total far from 7.0 s.

### MOVE 5: Flight Canceled (Skill 4)

| Field | Value |
|---|---|
| Slot, cost | Skill 4, 4 Pep |
| Flavor, target | Racket, an enemy row |
| Card description (exact) | "Tom announces over the gate podium that your flight is canceled: a standard Racket hit on a row that strips 1 buff from each monster it hits. Then one monster in the back row is called up to the front, if the front has room." |
| Short line on the card | "Row hit. Strips a buff, calls a back monster forward." |
| Target length | 7.00 s |
| He runs in? | No: he stays home |
| Spoken line | "Your flight is canceled. Enjoy the terminal." |

Intended comedy beat and physical feel: a gate agent's cruelest announcement, delivered as an attack. Nothing is thrown: what hits is the noise of the announcement. Tom clears his throat, crosses his arms in a big X (the cancel sign), and drawls the line behind a gate podium while a departure board drops with the word CANCELED. The payoff is the boom on the word "terminal": the monster is blasted back and a big "no flying" stamp slams onto it. The line is smug and bored; the stamp is the joke.

Second by second:

| Time | Tom | Props, game effects |
|---|---|---|
| 0.00 to 1.00 | AHEM: his forward fist rises to his mouth in a throat clear. | A tall charcoal gate podium (slanted top, a glowing blue screen, a silver gooseneck microphone, a gold stripe) slides in from the left (about 0.9 s), chest high, large, centered in FRONT of Tom, in front of his legs. A whoosh at the start. |
| 1.00 to 2.30 | CROSS: both forearms cross in front of his chest in an X, fists near the opposite shoulders. | A "ding" sound at the end of this beat, as the line begins. |
| 2.30 to 5.40 | LINE HOLD: he holds the X and says "Your flight is canceled. Enjoy the terminal." with a smug face: a 0.3 s beat, the line (about 3 s), mouth closed at the end. | A split-flap departure board DROPS from above onto the stage on the word "canceled" (starts about 2.85 s, lands about 3.05 s), landing with a squash, a thud and a small vertical shake (about 4 px) and reading CANCELED. It is gone before the boom. |
| about 5.20 (the boom, on "terminal") | | A white flash, a short freeze (about 90 ms), a heavy "thud", a horizontal shake (about 5 px for 0.25 s), the monsters in the row are knocked back (about 26 px), and ONE large painted "no flying" stamp (an airplane in a red circle with a bar through it) slams onto the monster, starting about 2.2 times its size and shrinking to full size, held about 1.2 s. A standard Racket damage number appears. |
| 5.40 to 7.00 | SETTLE: his arms come down and he straightens to his standing pose. | The podium slides out (a whoosh at the start of this beat). |

Result: a standard Racket damage number on The Big One. If it has a buff, it is shown as removed. The pull-forward effect has nothing to do in Solo because The Big One is alone: do not fail for a missing back-row monster.

Specific FAIL tells: a tiny podium, a podium on the ground away from Tom or behind him; a board lying flat on the floor; small pixel text reading CANCELED instead of the painted stamp; a ring or wave effect instead of the stamp; the line wrong or missing; no boom, flash or knock at the end of the line; the boom landing well before the end of the line; the total not near 7.0 s.

### MOVE 6: Million-Miler Transfer (Capstone)

| Field | Value |
|---|---|
| Slot, cost | Capstone, 5 Pep |
| Flavor, target | Racket, all foes |
| Card description (exact) | "Tom pulls up in his Porsche and private stairs come down on the monsters: a heavy Racket hit on every monster. Each one it hits loses 1 buff. For 2 turns, any attack aimed at one family member has to aim at Tom." |
| Short line on the card | "Heavy hit on every monster. Then they all aim at Tom." |
| Target length | A banner of exactly 1.0 s, then 10.00 s of move |
| He runs in? | No: he backs away off screen to the right |
| Spoken line | "Million Miler coming through." |

Intended comedy beat and physical feel: the ultimate VIP arrival. The screen dims and goes golden, Tom slides off screen, a black Porsche rolls in from far away, swerves round and stops, private airstairs crash down on the monsters, a red carpet rolls out to the car, the door opens and Tom steps out in dark aviator sunglasses and pushes them up his nose: "Million Miler coming through." It is a full-screen experience, the biggest move in the kit: it should feel grand, glossy and absurdly self-important. Every beat is clear at phone size.

Second by second (the banner first):

| Time | What happens |
|---|---|
| Banner, exactly 1.0 s, before the move clock starts | A full-width banner with Tom's bust (head and shoulders) and the move name "Million-Miler Transfer". It is on screen for 1.0 s, no more and no less, then clears. |
| 0.00 to 0.80 | The battle dims (about 60%) and a warm gold wash washes the screen. Tom's idle slides off screen to the RIGHT (his own standing video, sliding, not a still picture). A whoosh. |
| 0.80 to 2.10 | CAR ARRIVES: a black Porsche SUV, seen from the three-quarter front, appears small and far in the background (right side, about 30% of its size), grows and rolls toward the viewer, then is gone at about 2.1 s. A "travel" sound. |
| 2.08 to 2.60 | The same car, now side-on, swerves in from the left edge with a slight tilt and glides to a stop (slide whistle at about 2.1 s), settling at about 2.5 s with a small bump and a very small shake (about 2 px) at about 2.55 s. Nothing hits the monsters yet. |
| 2.60 to 3.60 | PRIVATE STAIRS: a private airstairs (rolling boarding stairs) slides in from the RIGHT, in FRONT of the monsters, tilted, over about 0.55 s, then drops toward the monsters. |
| 3.60 (the hit) | The stairs come down on the monsters: a white flash (0.18 s), a short freeze (about 110 ms), a strong vertical shake (about 9 px for about 0.45 s), a heavy "thud" and a tuba blast. Every monster squashes (wider and flatter) for about 0.45 s. A HEAVY Racket damage number appears on The Big One. Each buff is stripped (shown if it had any). The stairs then rest, slightly settled, and stay until about 9.8 s. |
| 3.80 to 4.60 | The red carpet rolls out from the stairs toward the car (about 0.8 s) and stays. The side-on car fades out at about 3.8 to 4.4 s and the SAME car with its door open fades in at about 4.4 s (a door sound). |
| 4.75 to 6.05 | Tom is back on screen: he steps out of the car in dark aviator sunglasses (they are already on) and pushes them up his nose with his forward hand (finger on the bridge). A footstep sound. |
| 6.05 to 9.15 | LINE HOLD: hand still at the aviators, he says "Million Miler coming through." with a smug face: a 0.3 s beat, the line (about 2.0 s), mouth closed at the end. At about the start of this beat the monsters TURN on him: they lunge toward him (about 16 px), a warm gold glow pulses on Tom (about 1.2 s), a taunt sound plays and the taunt status icon appears on Tom. |
| 9.15 to 9.95 | His hand comes down and he stands relaxed in the aviators. |
| 9.40 to 9.85 | The dim and the gold wash fade out. |
| 9.85 to 10.0 | A white flash (0.15 s) hides the cut back to his normal standing idle at home. The props (car, stairs, carpet) are gone. |

Result: a heavy Racket damage number on The Big One, buffs stripped, and the aggro-lock status on Tom for 2 turns.

Specific FAIL tells: no banner, or a banner longer or shorter than 1.0 s; a jet, runway lights or wands (the old design, purged); a car that pops in instead of arriving; the car, stairs or carpet drawn as flat shapes; stairs drawn behind the monsters when they must be in front of them; no hit moment (flash, freeze, shake, squash); Tom visible and standing on screen during the car and stairs beats; no aviators; the line wrong; the ending not clean (props left on screen, Tom missing, the dim stuck on); the move far from 10 s.

## 4. Known timing summary (to check your stopwatch)

| Move | Expected animation length | Note |
|---|---|---|
| Reserve Card Flex | about 3.8 s | Includes run in and run home |
| Baggage Blockade | about 5.0 s | Includes a short step out and back |
| Overweight Bag Bash | 5.00 s | Tom stays home |
| Suite Door Slide | 7.00 s | Tom stays home |
| Flight Canceled | 7.00 s | Tom stays home |
| Million-Miler Transfer | 1.0 s banner, then 10.00 s | Tom slides off screen and returns |

Lengths are targets, not just limits: a move that ends a full second early or late is a finding.
