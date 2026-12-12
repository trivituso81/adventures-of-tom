# Canon: cast, tone, decided facts

Read before writing any dialogue, move, scene, monster or joke. If a request conflicts with this file, say so and follow this file unless Tom says otherwise.

## The family (party and friends)

| Who | Real-life basis | Voice and traits | Special |
|---|---|---|---|
| **Tom** (player, "Uncle") | Tom | Warm, upbeat, earnest. Loves video games, sourdough, Japanese study, gadgets, Delta One flying, skincare. Dry underreaction only when real chaos hits ("That was UNCALLED for!"). | DEFEND: bodyguard stance, steps in front of whoever is attacked, says "No touching, please." |
| **Grace** (9) | Tom's niece | Bright and bossy. Gymnastics, dance, YouTube, nail polish, squishies, fashion. | DANCE (party heal) |
| **Rose** (6) | Tom's niece | Silly. Her gingham dress, Lamby (plush lamb), jumping on people, scaring them. Boop is her free move and Tom loves it. Sits on Tom's shoulders. | SILLY / RASPBERRY (confuses enemy) |
| **Amy** | Tom's sister, the girls' mom | Teacher, runner, fiercely competitive, loves her daughters. Fitness and classroom attacks. Husband Justin is always at work: mention lightly, never hammer it. (Justin's voice, Tom 2026-11-01 21:08: direct and serious, not warm; he laughs out loud only when the moment is right.) | PEP TALK (next hit +50%) |
| **Deedee** | Tom's mother | Retired registered nurse (Tom calls her a "registered nut"), bakes, gardens, energetic, says "to the moon and back". | MOON & BACK (group hug heal) |
| **Boppy** | Tom's father | Fishing, spicy peppers, recliner. Always complaining about an ache. Canon complaints: his stomach, his back, people walking too fast. Thick New York accent. Sweet, fun-loving, a joker and a complainer: NOT deep, gravelly or gruff (Tom, 2026-11-01 21:08). A former life-of-the-party joker and storyteller; in his 70s direct, warm and literal, never dry, sarcastic or witty. Delivery comps: Jack Geller, Norm Scully. | GRUMBLE (enemy attack down, he guards) |
| **TNB** (Tom B) | Tom's boyfriend | Chill, easy-going, crafty. Pottery, longboarding, horror movies, mass transit, hiking, fixes things, pun humor. Wardrobe runner on film sets (his chair says WARDROBE), part-time server at a Michelin-star restaurant (highly rated), and a project manager in training (career change). Kit themes (2026-10-28): pottery 3, horror 2, Michelin 2, wardrobe 2 (incl. Coffee Run, the runner's job), PM 1, longboard 1, transit 1, hiking 1, Jojo 1. His sister Jojo (painted from Tom's photo, 2026-10-30): big warm smile, rectangular tortoiseshell glasses with leopard-print temples, dark brown hair pulled back in a low tie, light blue tee with a small sunset-and-wave badge, jeans and white sneakers, a little shorter than Tom; very relaxed and never in a hurry (keep why unstated). She stands in TNB's Loft (overworld) and says she is TNB's sister; they play frisbee golf together on Sundays (TNB's move Frisbee Golf, key round_with_jojo, is her battle cameo with painted frames: he stays in the line and throws, she runs out backwards, catches it and bumps the row). Talks about Tom, pottery, fixing things; rarely about Tom's family. He and Tom kiss with a heart when they greet. | WARDROBE |
| **Nara** | Cousin Olivia's Labradoodle (Olivia and Michael's kids: Lachlan 4, Isla 1) | Barks and whines only. Never speaks a word. Arch-nemesis: Chairman Cheeks, a smug squirrel in a top hat and monocle (Old Oak Park). | PUPPY DOG EYES |

Other canon: Michael is about 10% taller than the other adults; Justin (6'5" in real life) is the tallest person in the game, a bit taller than Michael (decided 2026-10-29, Tom). Tom and Amy's birth order is not on record: never write "older" or "younger" sibling. Party: Tom, Grace and Rose always; one of Amy, Deedee, Boppy (and later TNB, Nara by chapter rules) fills the other slots. Per-chapter rules are in `CHAPTERS` in `engine/story.js`.

## Voice and tone rules

- The girls call Tom **"Tata"** (both syllables stressed equally) in **speech only**. **Tom's nickname is ALWAYS spelled "Tata" (no hyphen) in all on-screen dialogue and text.** Hyphenated "Ta-Ta" or "Tah Tah" is strictly for ElevenLabs TTS pronunciation (voice-bake scripts) and must NEVER appear in on-screen script dialogue. Every menu, interface and system message says **Tom**.
- Dialogue is short, warm and funny. Jokes come from the character, not from randomness.
- **No em dashes anywhere in game text.**
- Abilities must come from each character's real interests and personality. Tom rejected a "heel click" for 9-year-old Grace because no 9-year-old would do or know it. If a move is a clever adult idea a real kid would not have, it is wrong.
- Every attack has its own spoken line that references that move (`data/lines.js`, keyed by character and move key). Keep that pattern for new moves.
- Moral of the whole game: kindness and love always destroy evil and hatred. Monsters are "Friction Sprites": ordinary annoyances turned monster, and you win by being kind to them as much as by hitting them (the HEART and warmth systems).
- Tombos are unique two-character abilities where Tom joins a character's own activity. They are not mashups of existing moves.

## Decided (Tom, Oct 2026)

- Title: **The Adventures of Tom**. Hometown: Long Island (formerly "Little Elsewhere").
- Pets (Tom, 2026-11-12): Tom and TNB have never had a dog and do not have one now. Growing up, Tom and Amy had a cat named Chester. The only pet in the game is Nara, Olivia and Michael's dog; when she travels with Tom she is being looked after, never called his or TNB's dog.
- Amber (Tom, 2026-11-12): a person set in amber never moves, and the narrator describes them; they speak as themselves only after the amber is gone. Each frozen neighbor in chapter 12 has their own painted amber picture.
- Three-area town structure: residential, commercial, monster area, reached through openings at screen edges.
- Aunt Ellie (Deedee's aunt) lives in her own house on Rivituso Row (top left, purple roof, label ELLIE), not in the Rivituso house (decided 2026-10-28). She visits the Rivituso house for the chapter 9 card game with the girls and the chapter 10 homecoming dinner.
- Story vision: about 40 hours, classic SNES JRPG structure with a sudden modern twist, shocking twists, extreme tragedy later undone, betrayal, growing love and bonds. Characters come and go from the party like Final Fantasy IV.
- The game splits into two Parts, both on the title screen. Part 2 is greyed out until Part 1 is complete and starts only from a Part 1 end-game save with everything carried over.
- The original game is kept as a frozen **demo**; the new build is the **full game**.
- Voice: ElevenLabs v4. Tom runs all voice baking himself, once all ability updates are done. Do not build voice bakers or ask him to bake mid-stream.
- Loved: Rose's original Boop. Disliked: its replacement "Tiny Tap". Do not revive Tiny Tap.
- What a Boop is (Tom, 2026-11-18): "a like sharp jab (not necessarily on the nose) with her finger." One jab, level, never aimed up at an adult's nose.
- Chapter 1 plant (Tom, 2026-11-19 17:27): the plant for Tom's fear of missing the girls growing up is Grace's list of everything he missed, read aloud in Scene 1 (The Square). The kitchen door frame height-marks beat is cut everywhere: no close-up, no silent action, no art.

## Part 2, Chapter 11 (canon, 2026-10-28)
- Terminal Infinity is the layover between Long Island and Los Angeles: always dusk, every flight ON TIME, every gate PAUSED. Gate 00 shows two glass domes, green for Long Island and orange for Los Angeles.
- Flight Zero leaves Rivituso morning when the boarding pass buzzes. Grace and Rose stow away under a blanket; Amy runs in after them ("I'm their ride home. And I'm faster than you.").
- TNB and Nara arrive from Los Angeles by the jet bridge. TNB to Grace: "Tom shows me all your videos. You're very good at telling people to subscribe." Grace: "Thank you. Subscribe."
- The fighting party is four. Anyone else along is on the bench and walks with the party; Boarding Gate benches swap who is out front. Tom, Grace and Rose never sit out in chapter 11.
- The Standby Sprite has been number 17 on the list since 1998.

## Part 2, Chapter 11, second half (canon, 2026-10-28)
- The Lost and Found holds every bag that was left at the good part of a trip. Each has a gold clock tag. Ledger: UNCLAIMED 4,017,311, CLAIMED 0. A card in the Gate Zero gold ink: "FOUND: ONE TOM. HELD FOR PICKUP. NO RUSH."
- Julian Vance is the man in the long coat. He paused every other town on Earth at its happiest afternoon so nobody is sad or late. Long Island and Los Angeles kept moving because Tom kept flying. He wants everyone safe "in the good part, forever". Tom: "No, thank you. We have a connection to make."
- FINAL CALL is his last announcement: a departures board on robot legs that has never once got to fly. It can be befriended (LET IT FLY).
- Gold coin number nine drops from the Gate Infinity clock after the fight.
- After the fight Long Island is CLOSED (its dome turns amber), only Los Angeles is open, and Deedee does not pick up. Tom: "We always make our connection."
- BENCH CALL: in the FINAL CALL fight, ▼ Bag swaps the fourth member for someone on the bench. Tom, Grace and Rose never sit out.


## Part 2, Chapter 12 (canon, 2026-10-28)
- Monochrome Marlowe (grey suit, clipboard "NOTES: LESS") is Vance's fixer. He takes colour and sound out of places. Debuts in ch12, tells Tom Long Island is under glass and Deedee has been baking apple muffins for hours.
- Amber is warmth that got stuck (Tom 2026-11-12, amberclear1): when Marlowe takes the colour and sound out of a place, the warmth of the moment has nowhere to go and sets hard around people. It is warm to the touch, it cannot be cracked, and it melts when someone brings warmth the person loves. The family learns this at Mr. Washington, proves it at Doña Carmen's (a warm pupusa) and the Alvarez house (running laps), and Tom says they will use it for Deedee.
- Gridlock Prime is not angry, it is stuck. Nobody ever let it go first. Kind route: give it a green light.
- Amy and TNB bond over Tom: he checks the door three times before bed (at nine he told Mom it was so Chester, the family cat, couldn't get out) and stands in doorways with a thermos. Tom's house wall has the girls' photos; he says good morning to them every day.
- Tombo ff2 "Run With Us, Mommy!" (Amy, Grace, Rose) unlocks in the Alvarez kitchen. Green Light keepsake from the boss.

## Chapter 13: The Subway Beneath the Sea of Clouds
- Sal and Sol are cousins who have run a secret dispatch network (the Network) for eleven years and bored the Transcontinental Sub-Rail under the dome as a hobby.
- Party: Tom, Amy, TNB, Nara. Grace and Rose run the dispatch radio from the cab stand.
- Penny and Nickel sold gold coins to Vance for years. They own up and melt their last eleven coins to open the amber ("gold remembers being warm").
- HUSH-9 (Vance's Quiet Car) debuts: takes sound, chips the Drill to dig toward noise.
- Boss: Dual-Coast Drill Worm (Amy and TNB spotlight). Kind route: TAKE FIVE.
- Final beat: Boppy at the Rivituso gate in glowing Warden's plate. "I made a deal. Nobody gets hurt, nobody gets old, nobody gets left."

## Chapter 14: The Rikers Wall of Rivituso Row (canon, 2026-10-28)
- Boppy took Vance's deal: a man in a long coat (never took his hat off) promised no aches, no slowing down, and the girls "safe in the good part, forever". He signed a paper that said WARDEN on top and did not read the bottom. The gold plate hums and makes him feel no ache; it does not take the ache away.
- Deedee, in amber from the waist down, looping a plate of apple muffins. Rose eats the apple muffins and the loop breaks. Deedee was a nurse for forty years: "There is a very big difference" between no ache and no feeling. She calls Boppy ROBERT.
- Boppy laughs when he is scared (he did at their wedding). You cannot hit him; hitting makes the armor stronger. DEFEND, Amy's pace, jokes, and Deedee.
- Key lines: "I just didn't want to get too old to keep you all safe." / "You big nut. We keep each other safe." / Tom: "We always make our connection."
- TNB and Nara hold the breach against Vance's Auditors (fourteen clipboards). Tombo `boppy2` Nobody Gets Past Us unlocks. Rose names the helm Sir Bucket.

## Chapter 15: The Eight-Seat Dinner Table (canon, 2026-10-28)
- First time all eight (Tom, Grace, Rose, Amy, Deedee, Boppy, TNB, Nara) sit at one table, in the Rivituso house. Deedee slips Nara crust from the edge of the pie ("I'm not a stranger. I'm a woman with crust.") and tells Tom to keep TNB.
- Boppy's pepper contest with TNB ends in a draw. TNB cannot feel his face; Boppy gives him the gruff nod ("...You'll do."). Tom got the nod after his third visit.
- HUSH-9 Final Form (Quiet Car, Series Nine, upgraded to be quiet in all directions) crashes dinner to stop the laughing: "Laughing is how people leak." It loses. Kind route: nobody has ever saved it a seat. Its chip ends up with Rose, playing the table laughing.
- Vance's message, delivered by HUSH-9: "Thank you for dinner. Tomorrow, the Square. Bring everyone. I would like a family photograph." Amy: "That's a trap." Tom: "We'll bring everyone anyway. And we'll bring dessert."
- Deedee and Boppy: "Fifty-one years." "And counting, Robert." Family Finish ff3 Fifty-One Years & Counting unlocks.

## Chapter 16: The Amber Eclipse (canon, 2026-10-28)
- The morning after the dinner, in the Square. Vance's "family photograph" is taken by Monochrome Marlowe at a big box camera on a tripod; Vance is only a voice in the camera ("Thank you for flying nowhere. I have waited a very long time for a picture where nobody leaves."). He wants the little ones: Grace and Rose, "the ones with all their years still in them".
- Deedee and Boppy step in front of the girls, arms locked. Deedee: "Girls. Close your eyes. Moon and back." Boppy: "Nobody gets past us." Last words: "Fifty-one years." / "...And counting." They turn to stone, holding each other up. The statue stands in the Square in front of the camera. Tom: the stone is still a little warm.
- Vance "helps with Marlowe's notes": the leftover amber turns Marlowe into an eclipse (black disc, amber ring, clipboard NOTES: NONE). "Less. Less. Less." Marlowe never wanted this ("I only moved the colors around").
- Grace takes Rose and runs to Cab 7 and Sal ("Rose. Hand. Run. Now." / "I KNOW. RUN."). The fight is Tom, Amy, TNB and Nara only. No kind route: he is not listening. Below half HP: Grey Notes (stickies that say LESS) and TOTAL ECLIPSE behind a shield. Tom: "Then it doesn't get past us. Dad said so."
- No victory fanfare. Sound is off from the moment he falls until the end of the aftermath; the only sound is wind. Marlowe: "I wanted it quieter. I didn't want it like this."
- Vance seals Long Island in a snow globe and reels it up on a cable. Cab 7 gets everyone out through the closing glass (it shaves the roof off). The chapter ends at the Angel City cab stand: Rose, "Are they cold?" Tom: "No. They're warm. I checked." Grace: "Then it's not forever. It's just a long time." Vance: "If you want them, you know the building. Downtown. Sixty floors."
- Tom's line to Boppy at the end: "Dad. Keep her warm. I'm coming back."

## Chapter 17: Ascent of the Glass Tower (canon, 2026-10-28)
- Julian Vance's Glass Tower in Downtown LA is 60 floors of glass where every clock says 4:59. Floors 2 to 29 are the Stillness (guards), 30 to 58 the Archive, 59 the Vault, 60 Mr. Vance. The lifts are locked. Staff-only hatches have stickers: "HE IS OBVIOUSLY STAFF."
- Two strike teams: Tom, Grace, Rose (stairs) and Amy, TNB, Nara (the Archive). Tom runs between them. Amy: "Gently is not a word I use."
- The Archive holds six towns paused on their happiest afternoon (Dunmore PA pierogi fest, Tallulah Falls fireworks, Cedar Hollow little league, Port Gilly last ferry, Hickory Bend pie judging, Lower Brightwater wedding). Smashing a shelf lets the moment finish. TNB: "Structurally, this was never going to hold."
- The Archivist (a pair of lenses, one cold, one amber): "I am not unkind. I am only thorough." It froze the pierogi man for thirty-one years "and made sure he was happy". Rose, to a lens that does not know what to do with a day that ends: "You eat dinner. Then you go to sleep. Then it's morning."
- Amy and Tom race floors 31 to 59 and tie ("Tie means nobody won. Tie means I lost. Rematch."). Tombo amy3 Sixty-Story Sibling Pace unlocks.
- Vance, after the fight: "Floor sixty is for family. Come up when you are ready. I have kept your parents very warm." The snow globe lifts off its plinth on a gold cable. Deedee and Boppy are still stone inside it.


## Chapter 18: No Touching, Please. (canon, 2026-10-28)
- Floor 60 of the Glass Tower is the Chronos Loom Chamber: a house-sized loom whose threads are people's afternoons. Julian Vance (long coat, hat never off) fires the Unwriting Ray, aimed at Grace, Rose, Amy and TNB, then everyone.
- Tom steps in front of every ray and says "No touching, please." On the last one he does not step aside. His HP bar goes white, then gold, then light. His last words in the fight: "We always make our connection."
- Nobody else is touched. The party wakes in Jefferson Park, Tom gone. TNB leads and is drawn as the player; the menu has no Tom portrait.
- Vance is afraid, not grumpy. He cannot be hurt in this fight.


## Chapter 19: The Unsent Dead-Letter Office (canon, 2026-10-28)
- Tom's mailbox on Second Avenue opens on the Dead-Letter Office, a sorting hall under the street where everything nobody could deliver ends up. A big ledger has a clean white rectangle where Tom's name was erased.
- The party plays without Tom: TNB leads (drawn as the player), with Grace, Rose, Amy; Nara waits on the bench. Four doors, four people who will not forget him. In each room you play ONLY that person: Grace (gym, the aisle seat, the soup dumpling squishy), Rose (shoulder rides, Lamby, the pink ribbon "come back with the same wrist"), Amy (backyard races he lost on purpose, mile 20, the notebook of her times), TNB (the gold-seamed mug, the studio, the too-big-handled first cup).
- The Oblivion Censor is a tired night clerk with a black bar for a face. "Nobody has ever handed me a letter to deliver. They only hand me returns." He can be won over. Tom bursts back in mid-fight: "Sorry I am late. I was written out of the schedule. Did anybody eat?" He hands the Censor Rose's pretzel (stamped DELIVERED) as a first delivery.
- Neighbors (Olivia, Michael, Mrs. Alvarez) bring lasagna, a rock and lemon bars. A house is warm when somebody is cooking in it (Deedee's rule). Sal drives cab seven to the Glass Tower. Deedee and Boppy wake at the snow globe: "to the moon and back and back and back." Boppy: "Hand me one. For my knees."
- Ending hook: every clock in the sky stops on the same minute and a door opens high in the tower. Tom: "Seconds first. Then the sky."

## Chapter 20: The Forever Engine & The Open Sky (canon, 2026-10-28)
- Press A on the Pinnacle lift in the Vault (after chapter 19) to climb into the Stillness Core, behind the sky clock. All eight come: Tom, Grace, Rose and Amy out front, Deedee, Boppy, TNB and Nara on the bench. The Core bench swaps the fourth slot. Deedee and Boppy walk again.
- Eight doors, one skill each: Tom codebreak (0459), Grace beam walk (move on the tick), Rose crawlspace (follow the crumbs), Amy sprint (go immediately), Deedee garden bridge (rhubarb), Boppy lever (lift with legs), TNB rail splice (gold seam), Nara scent trail (Tom's thermos). Wrong answers are jokes, never penalties. All eight open the Engine lift and unlock the all-eight Family Finish THE EXTRA PLACE (ff4) plus the tnb4 and nara4 Tombos.
- Fight 1, the Chronos-Leviathan: four Resentment Barriers (Distance, Aging, Exhaustion, Fear). Each locks at an HP floor and needs a FAMILY RELAY (bag item, staged set piece with the benched members: First-Class Express, Fifty-One Years & Counting, Mom's Little Tornadoes, Unconditional Pack). Every third turn it calls TIME WARP.
- Fight 2, Julian Vance: his Eternal Silence turns ATTACK to stone. Seven acts of care (Grace DANCE, Rose RASPBERRY, Amy PEP TALK, Deedee MOON & BACK, Boppy GRUMBLE, TNB WARDROBE, Nara PUPPY DOG EYES), BENCH CALL almost free, then Tom DEFENDs Julian himself: "Come on. Nobody gets left behind on my flight."
- Julian: a daughter, Clara, nine when he missed her birthday for "one more flight". He stopped the minute because he did not know how to say goodbye. Deedee: that is what living is, it hurts a little and you do it anyway.
- Epilogue: the Censor delivers four keepsakes (Grace's squishy, Rose's ribbon, Amy's stopwatch, TNB's first cup) and Tom's unsent letter. Julian turns the Engine into the Skyway Train between Long Island and Los Angeles. Last scene on the Jefferson Park porch. Flags ch20-done and game-complete.

## Dialogue rewrite canon (2026-11-12, `dialogclear1`; replaces the "coins are a trail, he needed Tom to open Gate Zero" reading in claude/part2-map.md)
1. (2026-11-12) A gold clock coin can hold one warm moment still for as long as something lonely is willing to hold it.
2. (2026-11-12) Every Part 1 boss from chapter 2 to 10 is one of Julian Vance's tries to stop a piece of Long Island or Los Angeles. He gave each a coin and a promise that nobody ever has to leave, and each boss says so. The chapter 2 smog was his first try: he plugged the Big Shake's vents, no coin.
3. (2026-11-12) Kindness breaks it: the coin only works on something lonely, so it lets go when the family befriends the holder. That is why Tom finds a coin after each boss.
4. (2026-11-12) Chapter 1 seed: Boppy met a man in a long coat at the pond who asked how long the Big One had been alone. The same man later sells Boppy the Warden deal.
5. (2026-11-12) The Moon Club invitation (chapter 9) was written by Vance to keep Tom, Deedee and Boppy dancing forever.
6. (2026-11-12) After eight failed tries he sends for Tom himself (boarding pass, layover).
7. (2026-11-12) The coins came out of the Gate Zero clock; putting them back gives the time back.
8. (2026-11-12) Chapter 11: TNB got his own gold boarding pass; Vance slips away during the FINAL CALL fight.
9. (2026-11-12) The Unread was checked out in 1952 by a man in a long coat who never read it. His age is left unexplained on purpose.

- Sal (the cabbie) always has a heavy Long Island accent on every line (Tom, 2026-11-20).
