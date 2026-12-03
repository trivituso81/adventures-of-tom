# Battle spec v12: assessment (2026-12-03)

**Outcome (2026-12-03):** Tom answered with his own v12.1 and five overrides (bestiary deferred, his Pizza King kept, two-layer combo visuals, all 45 pairs with a fast track, chapter gates with script hooks). The locked spec is `claude/battle-spec-v12.1.md`; its section 0 says which points below were adopted and which were overruled. This file is kept as the record of the review.

Written for the session that revises v12. Source: Tom's upload `battle_spec_v12_1_.md`. Checked against: the file itself (scripted counts), `claude/battle-spec-v11.md`, `claude/battle-v11-decisions.md`, `claude/bestiary-v11.md`, the built Battle 3 data (`data/b3-kit-*.js`, `data/b3-tombo-skins.js`, `data/b3-gear.js`, `engine/b3-deck.js`), `claude/canon-addendum.md`, `claude/pizzavibe-build.md`, `claude/amy-dialogue-review.md`, `claude/parts-flow-plan.md`, the board, and Tom's standing rules. Repo at main d61de1b. Nothing was pushed when it was written.

## What holds up (facts)

| Check | Result |
|---|---|
| Move count | 30 Vibes, 180 moves, 6 per Vibe |
| Animation tags | 120 Solo Clip, 60 Prop + Gesture, exactly 4 and 2 per Vibe |
| Overpep | Every S1 to S4 has one, every cost is base + 2, no Capstone has one |
| Pairs | 45 unique pairs, none missing or doubled |
| Keepsakes | 20 rows |
| VP pacing | Rank 3, 4, 5 land at chapters 3, 5, 8 to 9 as claimed at 90 Main VP a chapter; 3 x 750 = 2,250 is mastered around chapter 17 to 18 with the overflow rule |
| Stage 1 on Long Island | Guard, Tempo, Striker, Support: balanced |
| Curated 2-skill Pocket | Fixes a real v11 problem (v11 dumped every Pocket skill on the list) |

## A. Blockers (settle before any build)

### A1. v12 is written as if nothing is built
- Fact: Battle 3 runs v11 for all 20 chapters and the bonus. `node tools/b3-sim.js check` is CHECKS 5574, FAILS [] today. The old-battle purge is mid-flight (card c-b3s23c waiting).
- v12 changes things the build and saves depend on: Rank thresholds (v11 0/60/220/450/800, v12 0/60/200/420/750), what each Rank opens, 4 to 6 moves per Vibe, all three Vibes open on joining (v11) to staged, Pocket = every skill (v11) to 2 picked, the late joiners' pool the player splits and locks (built in b3s9c, absent in v12), Tombo skins on the Full Family Ruckus (b3s16) to 45 pair combos.
- Size: v11 was 210 kit lines. v12 is about 740 rule lines: 180 moves, 120 Overpep versions, 120 two-star tunes, 120 fork paths as listed (240 if every skill gets one), 30 Traits, 60 Quirks, 20 Keepsake passives, 45 riders, 45 auras.
- "Batch 0: immediate, playtestable" is not true as written.
- Fix: rewrite v12 as a staged change plan on the built engine with a save migration. Stage order: (1) 6-move kits and staged unlocks, (2) Overpep, (3) star upgrades, (4) Keepsakes, (5) pair bonds.

### A2. Balance moves both ways and the bestiary does not move
- Too strong: bestiary v11 sets boss HP from v11 output (6 rounds). v12 adds two more skills per Vibe, row and all-monster widening for +2 Pep, +15% stars, Keepsake stats and passives, an Echo passive, pair auras. Evidence it is already tight: gear alone puts the chapter 5 boss at 4.78 rounds against a 5 to 7 target (card t-b3gear-ch5, still open); normal fights run 1.2 to 3.5 rounds.
- Too weak early: Stage 1 removes the Pocket Vibe the chapter 1 to 6 fights were tuned with. The Los Angeles party of chapters 2 and 4 is Tom (Guard), TNB (Support), Nara (Tempo): no Striker. At Rank 1 its only standard-damage skill is Tom's Overhead-Bin Bag Bash. TNB's Rank 1 skills are a heal and a shield. Nara's are a light hit and a no-damage Drench. The only Detonation available is Hydro-Slip.
- Fix: a bestiary v12 with a simulator pass per stage. For Los Angeles, move TNB's Stoneware Slip Splash (Drench/Clobber row) into a Rank 1 slot and Center the Bowl to Rank 2.

### A3. Early boss answers were moved out of reach
- Deedee now starts as Registered Nut. Neat Freak (Windex Spritz, the free Drench that teaches Hydro-Slip in the Lab's first fights) is chapter 5. Her three finished videos (Windex, Wet-Floor, Dust Tsunami) are Neat Freak, and Dust Tsunami is replaced by Power-Washer Suds Tsunami.
- Grace's Crunchy Sugar-Cube Pop, the cancel for The Big One's chomp, moves from Rank 2 (60 VP, in time for the chapter 1 boss) to Rank 3 (200 VP, about chapter 3).
- Boppy's Boat Angler, the written answer to Old Iron-Gill's dive in chapter 3, is now chapter 12.
- Amy and Olivia also change starting Vibe (v11 Sig: Fitness Queen, Rope Champ).
- Fix: keep the v12 starting Vibes (a locked 4-chapter Vibe needs a healer), keep Cube Pop at Rank 2, and re-author the chapter 1 to 3 answers and tips for Stage 1 kits.

### A4. The animation plan contradicts rules Tom set 2026-11-30 and 12-01
- Generic clips: 60 Prop + Gesture moves "reuse the Vibe's cast, throw or give motion", and 20 universal clips serve all 135 combo tiers. Tom, 11-30: every named move gets its own signature clips, no generic strike clips; a move's animation must visibly show what it does. A title like Piggyback Toolbox cannot be shown by one partner pointing and the other's stock finisher.
- Recipe: v12 says grey #808080 or #5B6E8C backdrops, 3-beat clips of 3.5 to 5 s, Wan 3.0 or Kling v3 Pro. The working recipe in `claude/parts-flow-plan.md` is flat magenta #FF00FF, Wan 3.0 Prime, one action per part, start and end on the start picture.
- Prompt rules: the choreography prose uses left and right, a wink, "deadpan calm", "prime-time authority". Tom's rules: never left or right, explicit motion only, no literary hints.
- Capstones: each is counted as one Solo Clip. Tom's rule: a Capstone is a 10 s full-screen event (Ice Cream Fling took 7 prop pictures and phases). Several need a second subject (airliner, Waymo, whale, Michael, Lachlan). "Lachlan, NO!" Tackle is tagged Prop + Gesture but is Olivia scooping up a second character.
- Lengths: Tom's ladder is Basic 4 s, first skill 5 s, second skill 7 s, Capstone 10 s. v12 gives no length for S3 and S4.
- Two-person moves: canon 11-21 says a move that needs another family member is ONE video with both. v12 says zero multi-person videos and locks two solo clips together by coordinates (Rose on Tom's shoulders).
- Size: 156 new video clips, 180 or more prop start pictures, 105 prop cutouts, each through the Plan, Pictures, Videos, Assemble flow Tom curates by hand. At the recipe's $0.70 per 5 s part the videos are about $110 if every clip is one part and passes first try (Rose's Basic took three parts).
- Voice: Tom's rule is that every move has a spoken line. That is 162 move lines (Nara has none), most of them new, plus 90 lines of Bond III banter, all recorded by Tom.
- Fix: combos get no new videos. A Double Team plays both partners' own Basic clips and a Ruckus both partners' own top skill clips (already built in b3s6), with the title, rider and aura as data. The 8 flagship pairs can get one two-person video each later. Every Prop + Gesture move becomes an ordinary parts-flow move with its own plan.

### A5. Approved names were overwritten
| Where | v12 says | What Tom approved |
|---|---|---|
| Rose, Candy Crusher | Trait Bouncy Physics; Quirks Twin-Lamb Relay, "It's OUR Longboard Now"; subtitles Ankle Tackler, Sugar Whirlwind, Human Pinball | Built 11-30: Can't Sit Still; Sticky Fingers, Sugar Zoomies; Just One, Okay Three, Who's Counting. Canon: Lamby leaves this Vibe |
| Rose, Lamby Lover and combo clips | "tattered Lamby" 4 times; her universal finisher holds both Lambies in every Vibe | 12-01: Lamby and Backup Lamby, never "tattered Lamby" |
| TNB, Pizza King | Trait "Never Met a Bad Slice"; Basic Fridge-Light Cold Slice; Quirks Late-Night Box Stack, Save Me a Corner Piece; new Pizza-Wheel Slice Cut and Brick-Oven Peel Toss | Set B: The Usual; Still Counts as Dinner; Eats While Walking; Tenth One's Free. Each move is about the pizza, not a side prop (pan and pepper mill rejected). The workshop card c-pizzaworkshop is still open |
| Grace | "Soup Dumpling Squishy" in her finisher clip; Bao-Bun in the Capstone; Dumpling in combo 01 | 11-16: Sparkling Diamond Gold Dumpling Squishy, no "soup" |
| Amy | Pop-Quiz Handout; "See me"; Detention Tab | amy-dialogue-review: Pop Quiz became Surprise Quiz; no detention, no "see me after class" |
| Tom's pairs | Front-Porch Cuddle; Five-Alarm Garden Lesson; Older-Brother Backup. Missing: You Hold the Net, Sleepover at Tom's, The Extra Place, Birthday Wish | Recorded Tombo skins: Cuddle; Garden Lesson; Knock It Off!. Canon: names follow the recording |
| Nara fork | "Behind Tata" | Interface text always says Tom |
| TNB props | Iced coffee in his Basic, his assist clip and two combos | TNB likes sweet drinks; iced coffee is Amy's |
| Olivia Capstone | Michael runs across with a dinner tray | Michael is always drawn carrying both kids |

### A6. The Skill Mastery wallet is not an economy
- 12 Core Skills x 225 VP = 2,700 = exactly the wallet at chapter 20. Refunds are free. Only 6 Core Skills can be equipped (1,350 VP, reached at chapter 10), so after chapter 10 there is nothing left to choose.
- Only 60 of 120 Core Skills have forks written (2 per Vibe). No skill has its two-star line ("where noted" is noted nowhere).
- Fix: drop the wallet. Two stars arrive with Vibe Rank 3 and the fork with Rank 5, and the fork is a free toggle. Same content, one less screen.

### A7. Combo rules are undefined or contradict each other
- Power: 1.5x, 2.4x, 2.9x, 3.4x of what, on whose Attack? Pair rows say "heavy" (1.6).
- Flavor: "each partner brings their Main Vibe's signature flavor", but no Vibe lists one, and pair rows hardcode flavors and Vibe-only states. Example: TNB & Nara's rider inflicts Greased, a Pizza King state (chapter 12), on a pair that is together from chapter 2. Same for Five-Alarm Burn, Wired, My Toy, Mom Prep.
- Bond III aura: "1.5x" in the rule table, explicit values in some rows (some are 2x), nothing for on/off auras such as "immune to debuffs".
- Unlocks: Bond III is "chapter 12 OR both mastered one Vibe", and the OR opens it at chapter 8 to 9. Bond II needs 4 battles, which is the first chapter.
- Gauge: about 12 new sources, and no rule on whether a combo's own Mix, Detonation and +10% riders refill the gauge it just spent.
- Reach: 18 of 45 pairs cross the two coasts and can only meet in Part 2. 17 need optional Justin or Olivia.
- Strength: Tom & Grace at Bond III make every skill cost 2 less for 2 rounds. Several riders cancel a wind-up for 50% gauge, and boss fights are built on wind-ups. "Only a Break stops Countdown" needs a named exception.
- The bonus chapter's three-person Birthday Wish has no rule.

### A8. The spec invents story and reuses a taken word
- "Sunset Gold Studios wardrobe trunk favor" (end of chapter 4) and "Grace's 6-Row Pattern Chart" (chapter 7) are in no story file. Chapters 4 and later are being rewritten.
- Keepsake sources lean on places the story thread cut on 11-13: the LA Tower shelves (chapter 17) and the Concourse (chapter 11).
- "Keepsake" already means a key item in the game (`keepsake:true` in `data/item-defs.js`: the gold coins, the chapter 19 pedestal scene).
- Fix: unlock by chapter number only and add the story dressing when each chapter is locked. Rename the item (Heirloom).

### A9. Screen, Rose Mode and gear are not covered
- v12's own count is 10 to 11 rows in the move list. On 12-01 the built list was reworked so Rose's seven rows need no scroll on the Duo (deckfit1; Tom: "there should be no need for a vertical scroll in this viewport").
- No mock exists for the Overpep toggle, stars and forks, Keepsake and Echo slots, the Pocket picker or the Combo scroll.
- Rose Mode (picture menus for a non-reader, automatic loadouts, the starred move) is not mentioned. Overpep, forks and Keepsakes need a Rose Mode rule.
- Existing gear (Outfit, Charm, Sash, already counted in battle by b3gear) is not mentioned. Keepsake stats stack on top of it.

## B. Smaller gaps

| # | Gap |
|---|---|
| B1 | Capstone power: the Rank table says 2.2x. 15 Capstones say "heavy", 6 say "capstone", 9 say nothing. A heavy all-monster hit is 1.12 per target, close to a 2 Pep standard hit |
| B2 | Stuffed does nothing unless Home Cook is Deedee's Main (chapter 12), but Keepsake 01 hands it out from chapter 1, and auras 03 and 27 define it themselves |
| B3 | Skill Lock only blocks MINOR skills, so it does nothing before chapter 7 (Boom Mic Moth uses it in chapter 4) |
| B4 | Heal tiers are ranges (10 to 15%, 20 to 25%), which cannot be data |
| B5 | Undefined: "lowers Resistance to next Detonation", "Racket debuff", Skill Lock on a monster, "50% Composure" on a 0-pip monster, Wired, My Toy and Yellow Flag when the owning Vibe is not Main |
| B6 | Starter Splash is free and adds a turn to any ally's buffs, so Gold-Star Sticker, Fort Lamby and the 1 HP ward can be held forever (in v11 too; the v12 buffs are stronger) |
| B7 | Late joiners: no rule for how their VP spreads. Justin and Olivia have no join chapter. Amy joins in chapter 5, so she never has a locked starting Vibe |
| B8 | Stage 4 starts at "Ch. 11/12" in one place and chapter 12 in three others |
| B9 | One counter badge per unit, but Pocket skills and Casual Mode can carry two or three counters |
| B10 | Keepsakes: none from chapters 16 and 20; 07 comes from the stand-alone bonus chapter; all 20 passives are shared after about 20 fights, and four heroes may echo the same one |
| B11 | Justin has the same hurt-foot gag in two of three Capstones |
| B12 | Stale text: "Working Mom (Mist & Heal)" and "cool-mist cloud" after Cool-Mist was replaced; headings 5..1 to 5..3; "toflush"; stray tick in "Pick your four"; bestiary v11 still names Tarmac Porsche, Hand Me My Glasses, Dust Tsunami, Cool-Mist, Popcorn Jump-Scare and Sofa-Cushion |
