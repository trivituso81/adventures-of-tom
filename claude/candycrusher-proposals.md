# Candy Crusher: three proposals for Rose's Sugar Rush (2026-11-30)

Tom (11-30 15:11): "I feel that Rose's Sugar Rush vibe needs tweaking. first off it should be called Candy Crusher. The moves should all have a theme around her eating a different candy which energizes her - the move should be themed around her having an energy burst from the sugar and going a little wild/cooky. right now all he sugar rush moves are mundane and not related to anything (random). we don't need to change the effects the moves make or the vibe's paradigm, just the animations, names, descriptions. give me 3 proposal sets, each with a subset theme of this."

Status: proposals only. Nothing in the game changed. Tom picks on card t-candy-pick; card c-candycrusher builds the pick.

## What stays the same (facts, from data/b3-kit-rose.js)

The Vibe's name becomes Candy Crusher in every set. Ids in code keep their old names. Every number, target, cost and rule below stays exactly as it is.

| Slot | Name today | What it does (unchanged) |
|---|---|---|
| Basic | Lamb-Tuck Ankle Tackle | Two quick hits on one monster. |
| Skill 1 | The Floor Is Lava! | Three hops onto random monsters. 25% harder on a Toasty or Dazzled monster. |
| Skill 2 | "Giddyup, Tata!" Launch | The next family member in line gets 20% more Attack for 2 turns. Then one heavy hot hit on one monster. |
| Capstone | Double-Lamby Return-Cart Blitz | Six ricochets onto random monsters. Harder each time on a Flustered monster. |
| Trait | Bouncy Physics | Every hit of a multi-hit move fills the Family Ruckus gauge 2% more. |
| Quirk A | Twin-Lamb Relay | A bonus left on a monster for the next hit also reaches Rose's later hits, at 40%. |
| Quirk B | "It's OUR Longboard Now" | 3 or more hits in one turn: 25% more Speed until her next turn. |
| Rank titles | Ankle Tackler, Shoulder Jockey, Human Pinball | The three titles shown as the Vibe ranks up. |
| Buff names | Giddyup!, OUR Longboard | The names of the two buffs Skill 2 and Quirk B put on. |

## Set A: Does What It Says on the Wrapper (recommended)

Theme: each candy does one physical thing to her, and that thing is the move. Popping candy pops, sour candy scrunches, hot candy burns, gum bounces.

| Slot | New name | Candy | What you see |
|---|---|---|---|
| Basic | Pop-Pop Stomp | A packet of popping candy | She tips the packet into her mouth. It crackles, her eyes go huge, and two crackly stomps come out of her. |
| Skill 1 | Sour Face Freakout | A sour gummy worm | One bite. Her whole face scrunches shut, a shiver runs down to her sneakers, and she flails through three wild hops. |
| Skill 2 | Hot Hot Hot Cannonball | A red cinnamon fire candy | She hands one to the next family member (now they're fired up too), eats hers, fans her tongue with both hands, and cannonballs with steam coming off her. |
| Capstone | Mega Gumball Pinball | A gumball the size of her fist | She chews with her whole jaw, blows a bubble bigger than her head, it pops, and the pop fires her off for six ricochets. |
| Trait | Sugar Jitters | | She can't hold still, so every extra hit winds the family up more. |
| Quirk A | Long-Lasting Flavor | | The flavor doesn't run out after the first hit. |
| Quirk B | Sugar Zoomies | | Three hits in and she is already running back for her next turn. |
| Rank titles | Sweet Tooth, Sugar Fiend, Human Pinball | | |
| Buff names | Fired Up!, Zoomies | | |

## Set B: Gummy Zoo

Theme: every candy is a gummy animal, and she turns into the animal she just ate.

| Slot | New name | Candy | What you see |
|---|---|---|---|
| Basic | Gummy Bear Rawr | A gummy bear | She bites its head off, growls, and takes two bear-paw swipes. "Rawr. RAWR." |
| Skill 1 | Gummy Frog Hops | A gummy frog | She swallows it, says "ribbit" very seriously, drops into a squat and does three frog hops. |
| Skill 2 | Cinnamon Dragon Ride | A red cinnamon gummy dragon | She climbs the next family member like a dragon on a castle and roars (that is their Attack going up), huffs hot breath, and dive-bombs. Keeps today's shoulder climb. |
| Capstone | Whole Zoo Stampede | The whole bag | She tips the entire bag in, cheeks packed, and goes off for six ricochets, a different animal on every bounce. |
| Trait | Wild Animal | | Every extra hit is another animal noise, and the family gets louder with her. |
| Quirk A | Sticky Paws | | Whatever was stuck on the monster stays stuck for her later hits. |
| Quirk B | Cheetah Gummy | | Three hits in, she finds the cheetah at the bottom of the bag. |
| Rank titles | Gummy Cub, Zoo Escapee, The Whole Zoo | | |
| Buff names | Dragon Roar!, Cheetah Legs | | |

## Set C: Mom Said One

Theme: the amount of candy grows with the move. One piece for the Basic, the whole pail for the Capstone, and she gets wilder with every size up.

| Slot | New name | Candy | What you see |
|---|---|---|---|
| Basic | Just One Jelly Bean | One jelly bean | She eats exactly one, chewing very politely, and then two twitchy hits get out of her anyway. |
| Skill 1 | Three Is Basically One | Three candy powder straws | All three at once, head tipped back, a puff of sugar dust, and three zooming hops. |
| Skill 2 | One For You, One For Me | Two red-hot lollipops | She gives one to the next family member so they are in on it (their Attack goes up), crunches hers, turns red, and cannonballs. |
| Capstone | Don't Tell Mom | The whole trick-or-treat pail | Face first into the pail. She comes up with wrappers stuck to her, goes off for six ricochets, and lands in a frozen guilty smile. |
| Trait | Can't Sit Still | | Every extra hit is more wiggling, and the family catches it. |
| Quirk A | Sticky Fingers | | What was on the monster is on her hands now, and it comes along for her later hits. |
| Quirk B | Sugar Zoomies | | Three hits in and she is already running back for her next turn. |
| Rank titles | Just One, Okay Three, Who's Counting | | |
| Buff names | In On It, Zoomies | | |

## Recommendation and calls made

- Recommended: Set A. Reason: the candy causes the motion in every move, which is the closest match to the request, and each move is one small candy and one clear action done on the spot, which is what the video model gets right most often. Set B is the most six-year-old, but its Capstone asks one video for six different animals. Set C's jokes sit more in the names than in what she does.
- Sets can be mixed: any row can be swapped for the same row of another set.
- Lamby leaves this Vibe's moves. A battle video holds one prop (the One held prop rule), and here it is the candy. Lamby and Backup Lamby stay in Cozy Rosie and Prankster.
- No real candy brand names anywhere.
- No new spoken lines in this change (the four moves have none today).

## What the build changes (for the session on c-candycrusher)

1. Names, short lines and descriptions in data/b3-kit-rose.js (Vibe name, subtitles, trait, basic, three skills, two quirks) and the two buff names in data/b3-status.js. Effects, numbers and ids untouched. Comments updated; grep for every old name and leave none (demo/ and the frozen spec files in claude/ and script-studio/ are history and stay).
2. The four rows of data/guide-manifest.json (rose-sr-basic, rose-sr-s1, rose-sr-s2, rose-sr-cap): name, motion and effects words.
3. Four new body videos. Old jobs rose-tacklelunge, rose-lavahop and rose-doublelamby and the pair video tom-rose-giddyup are replaced: write new jobs and prompts in the BOOP_APPROVED pattern (three parts, each thing once, one held prop), start the run the wanauto1 way, and purge the old jobs, prompts, clips and stage pieces of the four old moves in the same change (Purge replaced files completely).
4. Effects for the candy (crackle, sour shiver, steam, bubble pop) are Battle Guide effects, not part of the video.
5. Tests: node tools/b3-sim.js check, python3 tools/b3_test.py, python3 tools/battle_guide_test.py, python3 tools/smoke.py (the kit file is loaded by the game).
