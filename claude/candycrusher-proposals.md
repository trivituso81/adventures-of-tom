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

## Rose's real treats (Tom, 11-30 15:27)

Tom: "Rose likes Nerds, lollipops, chocolates and LOVEs ice cream with rainbow sprinkles". The first three sets (popping candy and gummies) are withdrawn. All three sets below use her four treats, one per move, in the same places. Her favorite gets the biggest move.

| Slot | Treat (every set) |
|---|---|
| Basic | A box of Nerds |
| Skill 1 | A lollipop |
| Skill 2 | Chocolate |
| Capstone | Ice cream with rainbow sprinkles |

## Set A: Does What the Treat Does (recommended)

Theme: each treat does one physical thing to her, and that thing is the move. Nerds rattle, the lollipop swirls, chocolate melts, ice cream freezes.

| Slot | New name | What you see |
|---|---|---|
| Basic | Nerds Rattle Stomp | She shakes the box like a maraca, tips it into her mouth, crunches loud, and two rattling stomps come out of her. |
| Skill 1 | Lollipop Twirl | She stares into the swirl, takes a lick, her eyes go swirly, and she spins off into three dizzy hops. |
| Skill 2 | Melty Chocolate Cannonball | She breaks a piece off for the next family member (their Attack goes up). Hers melts all over her hands and face, and she cannonballs, chocolate first. |
| Capstone | Rainbow Sprinkle Pinball | One giant bite of the cone. A brain-freeze shiver runs from her head to her sneakers, then she goes off for six ricochets, one sprinkle color per bounce. |
| Trait | Sugar Jitters | She can't hold still, so every extra hit winds the family up more. |
| Quirk A | Long-Lasting Flavor | The flavor doesn't run out after the first hit. |
| Quirk B | Sugar Zoomies | Three hits in and she is already running back for her next turn. |
| Rank titles | Sweet Tooth, Sugar Fiend, Human Pinball | |
| Buff names | Chocolate Power!, Zoomies | |

## Set B: Treat Powers

Theme: six-year-old logic. Every treat gives her a superpower, and she fully believes it.

| Slot | New name | What you see |
|---|---|---|
| Basic | Nerd Power | A mouthful of Nerds. She pushes up a pair of glasses she isn't wearing, looks very smart, and lands two extremely precise bonks. |
| Skill 1 | Lollipop Wand | One lick, then the lollipop is a magic wand. Three big wand swishes, and each swish pops her into a hop. |
| Skill 2 | Chocolate Muscles | She gives the next family member a piece and they both flex (their Attack goes up). Then she eats hers, flexes harder, and cannonballs. |
| Capstone | Rainbow Sprinkle Comet | A huge bite of ice cream, and the rainbow sprinkles kick in. She takes off as a rainbow comet for six ricochets. |
| Trait | Sugar Powered | Every extra hit is another power going off, and the family feels it. |
| Quirk A | Sticky Fingers | What was on the monster is on her hands now, and it comes along for her later hits. |
| Quirk B | Super Speed | Three hits in, the speed power kicks in. |
| Rank titles | Sidekick, Sugar Hero, Captain Sprinkles | |
| Buff names | Chocolate Muscles!, Super Speed | |

## Set C: Mom Said One

Theme: the amount grows with the move. One single Nerd for the Basic, all the sprinkles for the Capstone, and she gets wilder with every size up.

| Slot | New name | What you see |
|---|---|---|
| Basic | Just One Nerd | She picks exactly one Nerd out of the box, holds it up to show everyone, eats it, and two twitchy hits get out of her anyway. |
| Skill 1 | Three Licks | Mom said three licks. One lick, hop. Two licks, bigger hop. Three licks, and she is off the ground. |
| Skill 2 | One For You, One For Me | She gives the next family member one chocolate so they are in on it (their Attack goes up), eats hers very fast, and cannonballs with it melted on her face. |
| Capstone | Don't Tell Mom | Ice cream with all the rainbow sprinkles, a whole avalanche of them. One giant bite, six ricochets, and she lands in a frozen guilty smile with sprinkles on her nose. |
| Trait | Can't Sit Still | Every extra hit is more wiggling, and the family catches it. |
| Quirk A | Sticky Fingers | What was on the monster is on her hands now, and it comes along for her later hits. |
| Quirk B | Sugar Zoomies | Three hits in and she is already running back for her next turn. |
| Rank titles | Just One, Okay Three, Who's Counting | |
| Buff names | In On It, Zoomies | |

## Recommendation and calls made

- Recommended: Set A. Reason: the treat causes the motion in every move, and each move is one treat and one clear action done on the spot, which is what the video model gets right most often. Set B is the most six-year-old, and Chocolate Muscles matches the Attack buff most literally. Set C's jokes sit more in the names than in what she does.
- Sets can be mixed: any row can be swapped for the same row of another set.
- Nerds is named as Nerds because it is Rose's real favorite (Tom's word). This replaces the earlier call of no brand names.
- Lamby leaves this Vibe's moves. A battle video holds one prop (the One held prop rule), and here it is the treat. Lamby and Backup Lamby stay in Cozy Rosie and Prankster. In Set C the sprinkle avalanche is a Battle Guide effect, not a second prop.
- No new spoken lines in this change (the four moves have none today).

## What the build changes (for the session on c-candycrusher)

1. Names, short lines and descriptions in data/b3-kit-rose.js (Vibe name, subtitles, trait, basic, three skills, two quirks) and the two buff names in data/b3-status.js. Effects, numbers and ids untouched. Comments updated; grep for every old name and leave none (demo/ and the frozen spec files in claude/ and script-studio/ are history and stay).
2. The four rows of data/guide-manifest.json (rose-sr-basic, rose-sr-s1, rose-sr-s2, rose-sr-cap): name, motion and effects words.
3. Four new body videos. Old jobs rose-tacklelunge, rose-lavahop and rose-doublelamby and the pair video tom-rose-giddyup are replaced: write new jobs and prompts in the BOOP_APPROVED pattern (three parts, each thing once, one held prop), start the run the wanauto1 way, and purge the old jobs, prompts, clips and stage pieces of the four old moves in the same change (Purge replaced files completely).
4. Effects for the treats (Nerds rattle, lollipop swirl, melted chocolate, brain freeze, rainbow sprinkle trail) are Battle Guide effects, not part of the video.
5. Tests: node tools/b3-sim.js check, python3 tools/b3_test.py, python3 tools/battle_guide_test.py, python3 tools/smoke.py (the kit file is loaded by the game).
