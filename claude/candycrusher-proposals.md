# Candy Crusher: three proposals for Rose's Sugar Rush (2026-11-30)

Tom (11-30 15:11): "I feel that Rose's Sugar Rush vibe needs tweaking. first off it should be called Candy Crusher. The moves should all have a theme around her eating a different candy which energizes her - the move should be themed around her having an energy burst from the sugar and going a little wild/cooky. right now all he sugar rush moves are mundane and not related to anything (random). we don't need to change the effects the moves make or the vibe's paradigm, just the animations, names, descriptions. give me 3 proposal sets, each with a subset theme of this."

Status: BUILT 2026-11-30 as Set C in build `candycrusher` (card c-candycrusher). Prompts are on the jobs rose-tacklelunge v4, rose-lavahop v4, rose-giddyup v11, rose-doublelamby v4; the two-person job tom-rose-giddyup is deleted. Tom makes the videos (card t-candycrusher-anims); the treat effects and stage are card c-candycrusher-stage.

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

## Rose's real treats, matched to the moves by fit (Tom, 11-30 15:27 and 15:31)

Tom (15:27): "Rose likes Nerds, lollipops, chocolates and LOVEs ice cream with rainbow sprinkles". Tom (15:31), on a version that put the treats on the moves in the order he listed them: "you prioritized the sequence i listed her likes in over which treat makes most sense for which move. dont do that, do over". Earlier sets are withdrawn. The match below is by what each move does, and the amount of sugar grows with the move's Pep cost.

| Slot | What the move does (unchanged) | Treat | Why this treat |
|---|---|---|---|
| Basic (free) | Two quick hits on one monster | Lollipop | The treat that is always in her mouth, for the move she uses every turn. It lasts, so it never runs out. Lick, then crunch: two hits. The smallest sugar hit for the smallest move. |
| Skill 1 (3 Pep) | Three hops onto random monsters | Nerds | Tiny candies that scatter and bounce wherever they like, which is what random targets look like. Straight sugar, so a bigger burst than a lick. |
| Skill 2 (4 Pep) | Next family member gets more Attack, then one heavy hot hit | Chocolate | A bar breaks into pieces, so it is the one she can share. It melts, and this is her only hot (Sizzle) move. |
| Capstone (6 Pep) | Six ricochets onto random monsters | Ice cream with rainbow sprinkles | The one she loves gets the biggest move. Six rainbow colors, six bounces, and sprinkles go everywhere. |

## Set A: Does What the Treat Does (recommended)

Theme: each treat does one physical thing to her, and that thing is the move. The lollipop cracks, Nerds scatter, chocolate melts, ice cream freezes.

| Slot | New name | What you see |
|---|---|---|
| Basic | Lick and Crunch | One lick and a little jolt runs through her. She can't wait, bites straight through it with a loud crack, and the second jolt is bigger. |
| Skill 1 | Nerds Scatter | She pours the box in. The Nerds rattle around inside her, and she bounces off three ways like a spilled box. |
| Skill 2 | Melty Chocolate Cannonball | She breaks a piece off for the next family member (their Attack goes up). Hers melts all over her hands and face, and she cannonballs, chocolate first. |
| Capstone | Rainbow Sprinkle Pinball | One giant bite. A brain-freeze shiver runs from her head to her sneakers, then she goes off for six ricochets, one sprinkle color per bounce. |
| Trait | Sugar Jitters | She can't hold still, so every extra hit winds the family up more. |
| Quirk A | Long-Lasting Lollipop | The flavor doesn't run out after the first hit. |
| Quirk B | Sugar Zoomies | Three hits in and she is already running back for her next turn. |
| Rank titles | Sweet Tooth, Sugar Fiend, Human Pinball | |
| Buff names | Chocolate Power!, Zoomies | |

## Set B: Treat Powers

Theme: six-year-old logic. Every treat gives her a superpower, and she fully believes it.

| Slot | New name | What you see |
|---|---|---|
| Basic | Lollipop Wand | One lick, then the lollipop is a magic wand. Two big swishes, and each one zaps the monster. |
| Skill 1 | Nerd Power | A mouthful of Nerds. She pushes up a pair of glasses she isn't wearing, does some very serious counting on her fingers, and hops onto three monsters she clearly did not plan. |
| Skill 2 | Chocolate Muscles | She gives the next family member a piece and they both flex (their Attack goes up). Then she eats hers, flexes harder, and cannonballs. |
| Capstone | Rainbow Sprinkle Comet | A huge bite of ice cream, and the rainbow sprinkles kick in. She takes off as a rainbow comet for six ricochets. |
| Trait | Sugar Powered | Every extra hit is another power going off, and the family feels it. |
| Quirk A | Sticky Fingers | What was on the monster is on her hands now, and it comes along for her later hits. |
| Quirk B | Super Speed | Three hits in, the speed power kicks in. |
| Rank titles | Sidekick, Sugar Hero, Captain Sprinkles | |
| Buff names | Chocolate Muscles!, Super Speed | |

## Set C: Mom Said One (CHOSEN by Tom, 11-30 15:39: "let's do set c")

Theme: the amount of treat grows with the move. One lick, three Nerds, a chocolate each, then all the sprinkles.

Tom (15:39) on the first wording of this table: "i dont understand what skill 1 actually is - the what you see is written in ai slop". The rows below are rewritten as plain steps: what she eats, then what she does. Build from these.

| Slot | New name | What the move does (unchanged) | What you see, in order |
|---|---|---|---|
| Basic | Just One Lick | Two quick hits on one monster. | 1. She licks the lollipop once and hits the monster. 2. She licks it a second time and hits the monster again. |
| Skill 1 | Three Nerds | Three hits. Each hit lands on a monster picked at random. A hit is 25% harder on a monster that is Toasty or Dazzled. | 1. She eats one Nerd from the box and jumps on a monster. 2. She eats a second Nerd and jumps on a monster. 3. She eats a third Nerd and jumps on a monster. Each jump is higher than the one before. |
| Skill 2 | One For You, One For Me | The next family member in line gets 20% more Attack for 2 turns. Then one heavy hot hit on one monster. | 1. She hands a chocolate to the next family member. Their Attack goes up. 2. She eats her own chocolate. 3. She jumps, curls into a ball and lands on the monster. |
| Capstone | Don't Tell Mom | Six hits. Each hit lands on a monster picked at random. On a Flustered monster each hit is harder than the last. | 1. Rainbow sprinkles pour onto her ice cream cone. 2. She takes one huge bite. 3. She bounces from monster to monster six times. 4. She lands and stands still with a guilty smile. |
| Trait | Can't Sit Still | Every hit of a multi-hit move fills the Family Ruckus gauge 2% more. | |
| Quirk A | Sticky Fingers | A bonus left on a monster for the next hit also reaches Rose's later hits, at 40%. | |
| Quirk B | Sugar Zoomies | 3 or more hits in one turn: 25% more Speed until her next turn. | |
| Rank titles | Just One, Okay Three, Who's Counting | | |
| Buff names | In On It, Zoomies | | |

One picture change to know about (fact): today Skill 2 shows Rose climbing onto the next family member's shoulders before she cannonballs. In this set she hands them a chocolate instead. The rule is the same.

## Recommendation and calls made

- Recommended: Set A. Reason: the treat causes the motion in every move, and each move is one treat and one clear action done on the spot, which is what the video model gets right most often. Set B is the most six-year-old, and Chocolate Muscles matches the Attack buff most literally. Set C's counting (one lick, three Nerds) lines up with the number of hits.
- Sets can be mixed: any row can be swapped for the same row of another set.
- Nerds is named as Nerds because it is Rose's real favorite (Tom's word).
- Lamby leaves this Vibe's moves. A battle video holds one prop (the One held prop rule), and here it is the treat. Lamby and Backup Lamby stay in Cozy Rosie and Prankster. In Set C the sprinkle avalanche is a Battle Guide effect, not a second prop.
- No new spoken lines in this change (the four moves have none today).

## What the build changes (for the session on c-candycrusher)

1. Names, short lines and descriptions in data/b3-kit-rose.js (Vibe name, subtitles, trait, basic, three skills, two quirks) and the two buff names in data/b3-status.js. Effects, numbers and ids untouched. Comments updated; grep for every old name and leave none (demo/ and the frozen spec files in claude/ and script-studio/ are history and stay).
2. The four rows of data/guide-manifest.json (rose-sr-basic, rose-sr-s1, rose-sr-s2, rose-sr-cap): name, motion and effects words.
3. Four new body video prompts, and no video runs. Tom (11-30 15:46): "i dont need it to make the new videos - i will do that myself. but it should update everything else as you said including writing the prompts". Write the four prompts in the BOOP_APPROVED pattern (three parts, each thing once, one held prop) and put them where the Battle Guide's Make another reads them for these four moves, replacing the old prompts of rose-tacklelunge, rose-lavahop, rose-doublelamby and tom-rose-giddyup (purge the old prompt files and job rows). Start nothing: no wgen.want, no "board: wan generate" commit, no paid run. Whatever plays for these moves today stays until Tom puts his own take in through the Battle Guide.
4. Effects for the treats (lollipop crack, Nerds scatter, melted chocolate, brain freeze, rainbow sprinkle trail) are Battle Guide effects, not part of the video.
5. Tests: node tools/b3-sim.js check, python3 tools/b3_test.py, python3 tools/battle_guide_test.py, python3 tools/smoke.py (the kit file is loaded by the game).
