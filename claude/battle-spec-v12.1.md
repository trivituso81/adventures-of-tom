# The Adventures of Tom: battle spec v12.1 (locked 2026-12-03)

| Question | Answer |
|---|---|
| Status | Locked by Tom on 2026-12-03. NOT built. The game runs v11 (`claude/battle-spec-v11.md`) until the stages in section 6 ship. |
| What it is | Tom's v12.1 (his revision of v12 after `claude/battle-spec-v12-assessment.md`), checked line by line against the live data on main (048c1e3): `data/b3-kit-*.js`, `data/b3-rules.js`, `data/b3-status.js`, `data/party.js`, `engine/la.js`, `data/b3-tombo-skins.js`. |
| Whose words | Sections 4 and 5.3 are Tom's text with the corrections listed in 0.3. Sections 1 to 3, 5.1, 5.2, 6, 7 and 8 are written here to the live ids and rules. |
| Board | Card c-battlespec12a. First build card: c-v12kits (Stage A). |

## How to read it

1. Sections 1 to 3 win over a kit line (section 4) or a pair line (section 5).
2. A move that exists in the live data and carries no mark in section 4 keeps its live numbers: cost, damage tier, flavor, durations and the calls recorded in `claude/battle-build.md`. Section 4's sentence is its description. A move marked NEW, Replaced, Updated, Retuned or Swapped follows section 4. So does every move that 7.2 lists as NEW, marked or not.
3. Ids are in section 7. A renamed move keeps its live id, so saves, checks and clips keep working.
4. `claude/bestiary-v11.md` is not edited, and no balance or simulator pass is in scope until the chapter scripts are rewritten (Tom, override 1). Section 8 maps the old move names the bestiary still uses.
5. Battle animations stay out of battle system stages (CLAUDE.md, "Battle animations are out of scope for the battle system"). The Anim column of section 4 and section 2.8 are targets for the animation thread. No stage A to E waits on a clip.

## 0. Decisions

### 0.1 Tom's five overrides (2026-12-03 15:14)

| # | Override, in short | Where it is in this file |
|---|---|---|
| 1 | Defer ALL bestiary work. No edit to bestiary v11, no simulator or balance pass. Keep TNB's Rank 1 Bisque-Shard Sling, Grace's Rank 2 Crunchy Sugar-Cube Pop, and Deedee on Registered Nut in chapters 1 to 4 (her Neat Freak clips go live in chapter 5). | "How to read it" 4; 1.2; 4.2, 4.4, 4.5; section 6 |
| 2 | His 6-move Pizza King and every other move he edited on Dec 3 are canon and supersede card c-pizzaworkshop. Every other name restoration of the assessment's A5 still holds. | 4.5; 0.3; cards c-pizzaworkshop and c-pizzavibe retired |
| 3 | Two-layer combo visuals: both partners' own move clips by default (no clip blocks Stage E), plus one optional finisher clip per hero (10 in all). Magenta backdrop, parts flow, no left or right in prompts. **Replaced by v12.2 (5.1, 5.2a): 3 combo clips per hero and 30 Vibe objects; all open calls settled 12-04 (0.5).** | 5.1, 5.2, 5.2a, 2.8, 0.5 |
| 4 | All 45 pairs stay, with exact Combo Attack and 50/50 flavor math, riders and auras that use only universal statuses, and a fast track for pairs that meet from chapter 9 or include Justin or Olivia. | 5.1, 5.3 |
| 5 | Vibe 2 (chapter 5), Pocket and Pins (chapter 7) and Vibe 3 (chapter 12) are gated by chapter or flag in code. Cross-party passives live on existing Gear. "Keepsake" stays the word for the gold story coins. A short note asks the script rewrite for a beat at chapters 5, 7 and 12. | 1.2, section 3 |

### 0.2 Kept from the assessment

| Point | What v12.1 does |
|---|---|
| A1 | Five stages on the built engine (section 6) and a save migration (1.5). |
| A3 | Crunchy Sugar-Cube Pop is back at Rank 2. Deedee's start is unchanged (override 1). |
| A5 | Live Candy Crusher names, no "tattered", no "Soup", Amy's kind-teacher wording, the recorded Tombo titles. Pizza is override 2. |
| A6 | No VP wallet. Stars come with Vibe Rank; the Rank 5 fork is a free switch; all 120 Core Skills have a fork. |
| A7 | One Combo Attack formula, flavor from each partner's Main Vibe Basic, no rider or aura that needs a locked Vibe. |
| A8 | Chapter gates in code; passives on Gear; "Keepsake" not reused. |
| A9 | Seven rows at most on the list, a Stage C mock before the Extra Vibes Picker is wired, Rose Mode rules (2.7). |
| B1 to B12 | 2.4 (Capstone tiers), 2.6 (Stuffed, Skill Lock, defined terms), 1.3 (late joiners), 2.7 (one counter badge), section 3 (Pins), section 8 (old names). B11 is kept as Tom wrote it (0.4). |

### 0.3 Corrections made to Tom's v12.1 text (facts found in the live data)

| # | v12.1 said | Live fact | This file |
|---|---|---|---|
| 1 | Candy Crusher subtitles Ankle Tackler, Sugar Whirlwind, Human Pinball; Trait and Quirks not named | `data/b3-kit-rose.js`: Just One, Okay Three, Who's Counting; Can't Sit Still, Sticky Fingers, Sugar Zoomies | The live names are printed in 4.3 |
| 2 | Tom & Deedee Bond II is Twelve-Cup Muffin Tin | The recorded skin `deedee2` is Pick the Rhubarb, and Tom's recorded line says "The rhubarb is fighting back." | Pick the Rhubarb |
| 3 | Rose & TNB Bond III is Deep-Dish Lamby Fort | The recorded Family Finish `ff1`, Sleepover at Tom's, belongs to Rose and TNB | Sleepover at Tom's |
| 4 | Section 3 names 20 "built" gear ids | 7 do not exist (pinkspoon, rosebud, brassloupe, goldshard, teacup, lightmeter, postmark). Wearable gear exists only for chapters 1 to 10. `parkticket` cannot be worn (no slot). `eyemask` drops in chapter 10, not 11. Five names differ | Section 3 uses the live ids and names, swaps the Parking Ticket for the Dusty Bandana, and marks 7 rows "new item" |
| 5 | The passive is a "Gear Charm" | Charm is already one of the three live gear slots (Tool, Outfit, Charm) | On screen the passive is always a Pin. "Gear Charm" is only the heading Tom asked for |
| 6 | Rose Mode is "AUTO dialogue + kid-friendly streamlined play" | Rose Mode is the difficulty with picture menus, a starred recommended move and automatic loadouts (`B7_DIFF.rose`, `b3Recommend`, `b3RoseLoadout`) | 2.7 is written to the live Rose Mode |
| 7 | Crunchy Sugar-Cube Pop: 3 Pep, standard hit | Live: 4 Pep, light hit. Decision 3 of `claude/battle-v11-decisions.md`: at 3 Pep it cancels almost every wind-up | Rank 2 as Tom asked; 4 Pep, light, Overpep 6 Pep |
| 8 | Tier words on six unmarked live moves | Live: Supersonic Raspberry light, Flag on the Play! light, Mega Whoopee-Cushion Trap standard, LivNews Breaking Exclusive standard, Long Island Sound Leviathan heavy, Compliments of the Chef heavy; the Iron Gate's counter is light | Live tiers printed |
| 9 | Mom-Arm Seatbelt Stop and "Better Than Bobby!" Hype are Support flavor | Live: Clobber and Racket | Live flavors printed |
| 10 | "Pure offense Capstones 2.2, hybrids 1.6" | After the live balance pass only 6 Capstones use the 2.2 tier | 2.4 lists each Capstone's live tier. No number moves (override 1) |
| 11 | Basic animations are 3.5 s | CLAUDE.md: Basic 4 s | 4 s |
| 12 | "Handheld props only, no appliances or furniture", beside moves that show a fridge, an oven, a couch, a Waymo | Live rule: a body video holds the person and one held prop; everything else is drawn by the game | 2.8 states the live rule |
| 13 | Six filled-in forks sit on skills they cannot affect (a Composure shave on a heal, a Pep refund that can never trigger) | | Replaced on Warm-Blanket Triage Ward, Gold-Star Sticker, Velvet-Cushion Claim, Twin-Throttle Sound Swell, Metro TAP-Card Hop, Two-Minute Warning Whistle; the eight fork templates are defined once in 1.3 |
| 14 | Stuffed is now global, so Home Cook's Trait repeats it word for word | Live: the Trait is what gives Stuffed its numbers | The Trait now makes Stuffed stronger (4.4) |
| 15 | Left over from the assessment: "Behind Tata", TNB holding iced coffee (3 places), Michael with a dinner tray, "cool-mist cloud", "toflush", "lowers Resistance to next Detonation", "any Racket debuff", Skill Lock on a monster, clay and Clean Bill shields in two pair riders, "scold" and "discipline" in two Amy pair rows | | Fixed in place |
| 16 | Fast Basics use Base Recovery 68 | Live: Kettlebell Swing 60; Longboard Push & Carve 72, and Carving Momentum takes another 10% off | Live numbers (2.2) |
| 17 | Subtitles of ten more Vibes differ from the live ones | See 7.1 | Live kept on seven (Gamer Geek, Star Baker, Craft Artist, Ceramicist, Boat Angler, SuperMom, Working Mom). Tom's kept where his edit changed the theme: Neat Freak (suds), Squishy Collector tier 2 (Bao-Bun Collector), Prankster tier 3 (Playground Legend), and Pizza King |
| 18 | Nara's Quirk A is Velcro Shadow | Live name: "Where Are You Going?!" (same rule) | Live name |
| 19 | The Floor Is Lava! is a new Lamby Lover move | `the_floor_is_lava` is already the live id of Nerds Toss | The new move's id is `lamby_floor_is_lava` (7.2) |

### 0.4 Calls made here that Tom can overrule (each is one line of data)

| Call | The other option |
|---|---|
| Skill Lock on someone with no MINOR skills locks their most expensive unlocked Core Skill (so it still does something before chapter 7). | It does nothing before chapter 7. |
| One counter badge per person: the Main Vibe's counter. Others show in the tap list. | Two small badges. |
| A Pin can be worn by one family member at a time. | Everyone may wear the same Pin. |
| Each signature Gear item becomes a certain drop and cannot be sold (Stage D), so no Pin can be missed. | Leave the drop chances; a missed item means a missed Pin. |
| A Bond III aura with no printed Bond III value: its numbers are half again as big; an on or off effect lasts 3 rounds instead of 2. | Leave such auras unchanged at Bond III. |
| A combo's own Mix, Detonation, extra-hit and Break gains do not refill the gauge it just spent. Only a rider that prints a gain adds to it. | Combos refill the gauge like any action. |
| Home Cook's Trait raises Stuffed to 25% more damage and 15% less taken while Home Cook is Deedee's Main. | Another bonus on Stuffed allies. |
| Starter Splash can add a turn to each buff once. | No limit (a buff can be held forever). |
| Late joiners keep the built pool screen (split once, lock), limited to the Vibes unlocked at that chapter. | An automatic split. |
| Stage A is built in four parts (structure first, then the 60 new skills by family group). | One build. |
| Kept exactly as Tom wrote them although the assessment flagged them: Justin's two hurt-foot Capstones (B11); "Bao-Bun" for Grace's squishy beside the recorded title The Golden Dumpling Wish; Rose's finisher clip holding both Lambies in every Vibe; tabs on the move list (his 11-27 rule was "no tabs hiding moves"; the Stage C mock is where he judges it). | |

### 0.5 Tom's answers to the seven open calls (N1 to N7, 2026-12-04 09:54)

These replace the recommendations that stood in this file while the calls were open. His words, as sent:

| # | Tom's locked answer |
|---|---|
| N1 | (b) The new v12.1 consistent 3-rank titles always show on screen. Play recorded voice lines underneath only where the spoken line itself is generic/fitting (like "Nobody gets past us!" or "Knock it off!"), and mute/skip any legacy voice clip whose spoken audio names a retired or cut old move/food item. |
| N2 | (a) Every Super Tag Team (100%) hits all foes at the standard 70% AoE rule (2.4x -> 2.8x -> 3.2x power), dropping legacy per-pair targets and hit counts. |
| N3 | (a) Stage E builds the lookups immediately using stand-ins (each partner's own move clip + Main Vibe icon) so battle-system stages never wait on art/video production. |
| N4 | (a) The Bond III Attack Extension clip replaces the old toppers completely; remove the leftover topper/finisher slots. |
| N5 | (b) Give the Bond III Attack Extension to the Set-Up partner in those 12 pairs so all 44 standard pairs strictly alternate Set-Up Partner -> Strike Partner -> Set-Up Partner (A -> B -> A) with zero back-to-back clips of the same body. |
| N6 | (a) Wire #02 Tom & Rose with standard solo stand-in clips first in Stage E, and produce/swap in the combined shoulder-ride clips only after one single-clip QA test passes. |
| N7 | (a) Lock durations to Tag Team = 4.0s total, Super Tag Team = 7.0s total (Bond I-II), and up to 10.0s total at Bond III when the Beat 3 Attack Extension chains on. |

Where each lands: N1 in 5.1 (Titles and recorded lines), 5.2, 5.3 and 7.4; N2 in 5.1; N3 and N6 in 5.2a and 5.3 (#02); N4 in 5.2 and 5.4; N5 in 5.1 and 5.3 (the 12 rows); N7 in 5.1. Facts the answers leave unsaid, kept as the file had them: the Rank 4 skins `ff4` and `wish` are not one of the three Bond titles, so 5.2 keeps them; Tag Team's 4.0 s is read as total at every Bond rank, Beat 3 included.

## 1. Progression, unlocks and loadouts

### 1.1 Character Level

Unchanged from the live game: Level 1 to 50 by XP, shared by all ten whether in the party or on the bench.

### 1.2 Vibes unlock by chapter

Everyone starts with ONE Vibe. Switching, mixing and the third Vibe open for the whole family at fixed chapters.

**In code (Stage A):** the gate reads the furthest chapter the save has reached, or one of three story flags (`unlock_vibe2`, `unlock_pocket`, `unlock_vibe3`, new) so a later script can open one early. No gate waits on a scene that is not built. The Battle Lab ignores the gates.

**Note for the script rewrite (do not build now):** when chapters 5, 7 and 12 are written, give each unlock a short party beat of two or three lines (chapter 5: everyone can change Vibe; chapter 7: MAIN and MINOR mixing and the Scrapbook; chapter 12: the third Vibe), so the unlock is seen in the story and not only in a menu.

| Stage | Chapters | Gate | What is open | Most rows on the list |
|---|---|---|---|---|
| 1 | 1 to 4, and the bonus chapter | On joining | The starting Vibe only, as Main | 4 to 7 (Basic, S1 to S4, Capstone, Pick-Me-Up) |
| 2 | 5 and 6 | chapter 5 or `unlock_vibe2` | The second Vibe. One Main Vibe at a time, changed outside battle. No Pocket yet | 7 |
| 3 | 7 to 11 | chapter 7 or `unlock_pocket` | The Pocket (MINOR) Vibe: 2 picked Core Skills. The Scrapbook Pin slot (section 3) | 7 on MAIN, 2 or 3 on MINOR |
| 4 | 12 to 20 | chapter 12 or `unlock_vibe3` | The third Vibe. Bond III. Casual Mode on mastering all three (about chapter 18) | 7 on MAIN, 3 or 4 on MINOR |

**Unlock order (the order of `B3_CAST[id].vibes` after Stage A).** Three people change their starting Vibe from the live game: Deedee, Amy and Olivia.

| Who | Joins | Starts with | Chapter 5 | Chapter 12 | Change from live |
|---|---|---|---|---|---|
| Tom | 1 | `tom_flier` Frequent Flier (Guard) | `tom_gamer` Gamer Geek (Striker) | `tom_baker` Star Baker (Support) | none |
| Grace | 1 | `grace_squishy` Squishy Collector (Tempo) | `grace_craft` Craft Artist (Striker) | `grace_stage` Stage Performer (Striker) | none |
| Rose | 1 | `rose_sugar` Candy Crusher (Striker) | `rose_cozy` Lamby Lover (Support) | `rose_prank` Prankster (Tempo) | none |
| Deedee | 1 | `deedee_nurse` Registered Nut (Support) | `deedee_neat` Neat Freak (Tempo) | `deedee_cook` Home Cook (Support) | first two swap |
| TNB | 2 | `tnb_potter` Ceramicist (Support) | `tnb_boarder` Longboarder (Tempo) | `tnb_scream` Pizza King (Striker) | none |
| Nara | 2 | `nara_pup` Attached Pup (Tempo) | `nara_guard` Guard Dog (Striker) | `nara_princess` Picky Princess (Support) | none |
| Boppy | 3 | `boppy_dep` The Dep (Guard) | `boppy_pepper` Pepper Boss (Striker) | `boppy_angler` Boat Angler (Striker) | none |
| Amy | 5 | `amy_classroom` Classroom Boss (Support) | `amy_fitness` Fitness Queen (Tempo), open when she joins | `amy_super` SuperMom (Guard) | first two swap |
| Justin | optional | `justin_basement` Basement Boss (Guard) | `justin_wire` Live Wire (Striker) | `justin_ref` Armchair Ref (Tempo) | none |
| Olivia | optional | `olivia_news` News Anchor (Tempo) | `olivia_mom` Working Mom (Support) | `olivia_rope` Rope Champ (Striker) | all three move |

Someone who joins after a gate has passed (Amy at chapter 5, Justin and Olivia whenever their optional recruit fires in the story) gets every Vibe the family already has open.

### 1.3 Vibe Ranks, stars and forks

| Rank | VP live (v11) | VP v12.1 | Opens on that Vibe | Stars on its Core Skills |
|---|---|---|---|---|
| 1 | 0 | 0 | Subtitle 1, the Trait, the Basic, Skill 1, Skill 2 | one |
| 2 | 60 | 60 | Skill 3. Overpep on this Vibe's Core Skills | one |
| 3 | 220 | 200 | Subtitle 2, Skill 4, Quirk A | two: the skill's damage, healing and shields are 10% bigger |
| 4 | 450 | 420 | The Grand Capstone (Main Vibe only) | two |
| 5 | 800 | 750 | Subtitle 3, Quirk B | three: each Core Skill's fork opens |

- **Core Skills** are S1 to S4. The Basic and the Capstone have no stars, no fork and no Overpep.
- **There is no VP wallet.** Stars arrive with the Rank. Nothing is spent.
- **Fork:** at Rank 5 each Core Skill has Path A and Path B. The player switches between them freely outside battle. The default is Path A.
- **VP:** unchanged amounts. A chapter pays about 90 VP to the Main Vibe and half that (45) to the Pocket Vibe. Everyone earns it, party or bench.
- **Where the Pocket half goes before there is a Pocket:** in chapters 1 to 4 it is banked and paid into the second Vibe when chapter 5 opens it. In chapters 5 and 6 it goes to the unlocked Vibe that is not Main. From chapter 7 it goes to the equipped Pocket Vibe.
- **Overflow:** a mastered Vibe passes its share to that person's lowest unlocked Vibe that is not mastered. If every unlocked Vibe is mastered, the share is banked and paid into the next Vibe when it unlocks.
- **Late joiners:** as built. They arrive with a pool equal to the largest VP total any one family member holds, split evenly across the Vibes open at that chapter; the player may shift it once on the Vibes page and lock it. What does not fit is banked.

**The eight fork templates.** Section 4 gives every Core Skill two paths. Many are written for that skill alone. The rest use these, which always mean exactly this:

| Template | What it does |
|---|---|
| Lingering Effect | Statuses, buffs and shields this skill applies last 1 turn longer. |
| Pep Spark | Refunds 1 Pep when the skill hits a Pet Peeve or removes a debuff from an ally. Once a round. |
| Wide Reach | The skill's damage, healing and shields are 20% bigger when it reaches 2 or more targets. |
| Tempo Shove | Each monster it hits is pushed 15 ticks. If it has only ally targets, each is pulled 15 ticks. |
| Breaker Edge | Shaves 1 more Composure from a monster it hits that holds a Prime or a debuff (inside the 3-pip cap). |
| Iron Poise | The user gains a shield of 15% of Max HP. |
| Quick Tempo | The skill's Base Recovery is 15 lower. |
| Heavy Impact | The skill's damage, healing and shields are 25% bigger. |

### 1.4 Loadout

| Slot | Rule |
|---|---|
| Main Vibe | Gives its Trait, its Stat Lean, its Basic, its unlocked Core Skills and its Capstone. Leans as live: Guard 15% Max HP and Defense, Striker 15% Attack, Tempo 15% Speed, Support 15% heals and shields given. |
| Pocket (MINOR) Vibe, from chapter 7 | The player picks any 2 unlocked Core Skills of one other unlocked Vibe, and may switch that Vibe's Basic on as a second Basic. No Trait, Lean or Capstone from it. (Live today: every unlocked Pocket skill is on the list.) |
| Portable Counters | As live: a counter a Pocket Skill reads (Oven Temp, Reps, Whopper Tally, Mom Prep, Cadence, My Toy, Wired) comes with the skill and builds by its Trait's rule. The Trait's other bonuses need that Vibe as Main. Grace's Airborne needs the Jazz-Hands Cartwheel Basic or an Overpep that grants it. |
| Quirk 1 and 2 | Any two unlocked Quirks of that person's unlocked Vibes. |
| Gear | The live slots are unchanged: Tool, Outfit, Charm (and Grace's Sash). |
| Scrapbook Pin, from chapter 7 | One passive from the Family Scrapbook (section 3). |
| Casual Mode | Opens when all three Vibes are mastered (2,250 VP, about chapter 18). The person keeps the Lean and Capstone of the Vibe chosen as Main, picks 3 MINOR skills from either other Vibe, and has all three Traits. (Live today: two Pocket Vibes, a chosen Basic, no Lean. Changed in Stage C.) |

### 1.5 Save migration, v11 to v12.1 (Stage A)

Runs where the live migration runs (on load, on Chapter Select, when the story-battle switch changes). Running it twice changes nothing.

| Step | Rule |
|---|---|
| 1 | For each family member with a loadout, add up the VP on their three Vibes. |
| 2 | Unlocked Vibes come from the furthest chapter the save has reached: below 5, the starting Vibe; 5 to 11, the first two; 12 and up, all three. Replaying an early chapter from Chapter Select never locks a Vibe again. |
| 3 | Pour the total back in: first the save's Main Vibe if it is still unlocked, then the others in unlock order, each up to 750. What is left is banked (1.3). |
| 4 | Main Vibe: kept if unlocked, else the starting Vibe. Pocket: cleared below chapter 7; from chapter 7 the save's Pocket Vibe if unlocked (else the other unlocked Vibe) with its S1 and S2 picked. |
| 5 | A Quirk that belongs to a locked Vibe, or that its Vibe's new Rank has not opened, is taken off. Rows are kept. Forks start on Path A. A late joiner's pool is marked as locked. |
| 6 | Never touched: Level, XP, items, worn Gear, the gold coins and other key items (`keepsake:true`), the Ruckus gauge, story flags (the `tombo:` flags included). |
| 7 | `b3.v` goes from 1 to 2. Test: saves at chapters 1, 3, 5, 7, 12 and 20, each loaded twice. |

## 2. Combat rules

Everything in `claude/battle-spec-v11.md` section 2 and in `data/b3-rules.js` stands unless this section changes it.

### 2.1 What changes in the rules table (`B3_RULES`)

| Rule | Live | v12.1 | Stage |
|---|---|---|---|
| `rankVp` | 0, 60, 220, 450, 800 | 0, 60, 200, 420, 750 | A |
| `rankUnlock` | Trait, Basic, s1 at 1; s2 at 2; Quirk A at 3; cap at 4; Quirk B at 5 | Trait, Basic, s1, s2 at 1; s3 and Overpep at 2; s4, Quirk A and two stars at 3; cap at 4; Quirk B and forks at 5 | A (Overpep B, stars and forks C) |
| Skill slots | basic, s1, s2, cap | basic, s1, s2, s3, s4, cap | A |
| `recovery` | basic 80, s1 100, s2 100, cap 120 | adds s3 100, s4 100, and 110 for any Overpepped Core Skill | A, B |
| Row widening share | none | 75% of the tier when Overpep turns a one-target skill into a row skill (a skill that is a row or all-monster skill to begin with stays at 70%) | B |
| `composure` caps | 3 per action; 4 for a Full Super Tag Team | 3 per action; Tag Team 2 (3 from Bond II); Super Tag Team 4 (5 at Bond III) | E |
| `ruckus` power | Tag Team: both Basics at 50% more power. Full: both top skills | The Combo Attack table in 5.1 | E |
| `casual` | 2 Pocket Vibes, chosen Basic, all Traits, no Lean | 3 MINOR skills, all Traits, the Main Vibe's Lean and Capstone | C |
| Pocket | all unlocked skills of the Pocket Vibe | 2 picked Core Skills, optional second Basic | C |

### 2.2 Unchanged, restated because v12.1 printed other numbers

- Party of 4 (3 in the Los Angeles chapters 2, 4, 6, 8 and in the bonus chapter). Rows, adjacency, Mix, the turn bar, rounds and turns, the halving of repeat pushes and pulls, one granted action a round: as live.
- Base Recovery: Basic 80. Fast Basics keep their live values: Kettlebell Swing 60; Longboard Push & Carve 72, with Carving Momentum taking a further 10% off. Olivia's Nap-Window Efficiency keeps its live rule (20% less Recovery on Support Skills).
- Pep: 0 to 10, start at 4, a Basic gains 2, a Detonation or an intercept gains 1, at most 3 a round from everything but the Basic, no skill below 1 Pep.
- Damage formula, Pet Peeve 1.5x, Resist 0.65x, crit 5% for 1.5x, caps (bonus 100%, reduction 60%, evasion 60%, shields 40% of Max HP, cracks 25%), flavors, Primes and the six Detonations: as live.
- Heals with no number use the live single values: tiny 5%, small 10%, standard 20%, party 15% each. (v12 printed ranges.)

### 2.3 Overpep (Stage B)

- Opens for a Vibe at Rank 2, on its Core Skills only.
- A pill above Use on the selected move's scroll turns it on for this one use: the cost is 2 Pep higher, the Base Recovery is 110, and the skill does what its row prints after "Overpep".
- The Capstone gift in Grace's Ultra-Rare Golden Squishy Share (a free skill of 4 Pep or less) is judged on the skill's base cost and is never Overpepped.

### 2.4 Capstone damage tiers (B1)

A Capstone's tier is its live value. Nothing changes until the deferred balance pass. Only Stubbed-Toe Halftime Roar is new.

| Vibe | Capstone | Live id | Damage tier |
|---|---|---|---|
| Frequent Flier | Million-Miler Widebody Flyover | `tarmac_porsche_transfer` | heavy, 1.6 |
| Gamer Geek | Konami Code | `konami_code` | heavy, 1.6 |
| Star Baker | Three-Tier Showstopper Cake | `three_tier_showstopper` | no damage |
| Squishy Collector | Ultra-Rare Golden Squishy Share | `colossal_diamond_gold_dumpling` | no damage |
| Craft Artist | Masterpiece Portrait Makeover | `masterpiece_portrait_makeover` | heavy, 1.6 |
| Stage Performer | Triple-Threat Encore Finale | `grand_jete_spotlight_finale` | heavy, 1.6 |
| Candy Crusher | Ice Cream Fling | `double_lamby_return_cart_blitz` | capstone, 2.2 |
| Lamby Lover | Lamby Group Hug | `kingdom_of_ten_thousand_blankets` | heavy, 1.6 |
| Prankster | Mega Whoopee-Cushion Trap | `mega_whoopee_cushion_trap` | standard, 1.0 |
| Registered Nut | To the Moon & Back | `to_the_moon_and_back` | heavy (the Sizzle wave) |
| Neat Freak | Power-Washer Suds Tsunami | `fifty_year_dust_tsunami` | heavy, 1.6 |
| Home Cook | Full-House Sunday Dinner | `full_house_sunday_dinner` | no damage |
| Ceramicist | Colossal Speckled-Clay Planter | `grand_amphora_masterpiece` | heavy (the burst) |
| Longboarder | Baxter Hill Longboard Express | `baxter_hill_longboard_express` | heavy, 1.6 |
| Pizza King | Compliments of the Chef | `act_three_mask_reveal` | heavy, 1.6 |
| Attached Pup | "Don't Leave Me!" Meltdown | `dont_leave_me_meltdown` | heavy, 1.6 |
| Guard Dog | Stunt-Double Squirrel Intercept | `stunt_double_squirrel_intercept` | capstone, 2.2 |
| Picky Princess | Eighth-Chair Pie-Crust Decree | `eighth_chair_pie_crust_decree` | no damage |
| The Dep | Warden's Iron Gate | `wardens_iron_gate` | no hit; its counter is light |
| Pepper Boss | The Ghost One That Looks Back | `the_ghost_one_that_looks_back` | heavy, 1.6 |
| Boat Angler | Long Island Sound Leviathan | `long_island_sound_leviathan` | heavy, 1.6 |
| Classroom Boss | Classroom Lights-Out Reset | `classroom_lights_out_reset` | heavy, 1.6 |
| Fitness Queen | Follow-Along Finale Burnout | `follow_along_finale_burnout` | capstone, 2.2 |
| SuperMom | Act-One "Inside Voice" Belt | `act_one_inside_voice_belt` | heavy, 1.6 |
| Basement Boss | Dropped-Screw Toolbox Punt | `dropped_screw_toolbox_punt` | capstone, 2.2 |
| Live Wire | Flashlight Block Rewire | `flashlight_block_rewire` | capstone, 2.2 |
| Armchair Ref | Stubbed-Toe Halftime Roar | `jumbotron_instant_replay` | capstone, 2.2 (new move) |
| News Anchor | LivNews Breaking Exclusive | `livnews_breaking_exclusive` | standard, 1.0 |
| Working Mom | "Michael, Grab the Kids!" | `michael_grab_the_kids` | no damage |
| Rope Champ | Regional Championship Freestyle | `regional_championship_freestyle` | capstone, 2.2 |

### 2.5 Composure

As live: Elites 4 or 5 pips, Bosses 6 to 8, regular monsters none. One action shaves 3 at most. At 0 the monster is Flustered. New caps for combos are in 2.1. An enemy act flagged `noInterrupt` in the monster data (today chapter 20's The Biggest Picture, which the Countdown winds up) is stopped only by a Break, whatever a skill, rider or Ruckus says about cancelling wind-ups.

### 2.6 Statuses and defined terms

| Term | Rule |
|---|---|
| Greased | The live status `spooked`, renamed. A monster's next attack misses 30% more and does 30% less; a faster or Airborne family member always crits it. Monsters never put it on the family. |
| Redirected | The live status `detention`, renamed (Amy's Trait). Same numbers. |
| Stuffed | Now carries its own effect whoever grants it: 15% more damage dealt and 10% less taken, 2 turns. (Live: the numbers come from Home Cook's Trait.) |
| Skill Lock | Blocks the target's MINOR skills. With no MINOR skills equipped, it blocks their most expensive unlocked Core Skill instead. It is never put on a monster. |
| Mental | The cleanse group: Stun, Greased, taunts, Skill Lock. As live with the rename. |
| "At or below 50% Composure" | A monster whose pips are at or below half its maximum. A monster with no pips never counts. |
| A status owned by a Vibe (Wired, My Toy, Yellow Flag, Fired Glaze, Spiced Up, Five-Alarm Burn, Clean Bill) | Carries the effect printed where it is defined, whoever applied it and whatever Vibes are equipped. A Trait's other lines still need its Vibe as Main. |
| A rider that names a Prime | Applies that Prime as a status, whatever the flavors of the combo's two halves. |

### 2.7 The screen and Rose Mode

**The list of moves (Stage C, mock first).** Facts today: one list beside the acting member, MAIN and MINOR crests, a detail scroll with Use, and on 12-01 it was refitted so seven rows need no scroll on the Duo.

- MAIN shows at most 7 rows: the Basic, S1 to S4, the Capstone, Pick-Me-Up.
- From chapter 7 a MINOR pennant on the list's left edge switches the same frame to the MINOR rows: the 2 picked skills (3 in Casual Mode) and the second Basic if it is switched on.
- The Overpep pill sits above Use on the scroll.
- Gate: Tom signs off a mock of the MAIN and MINOR switch at 7 rows before the Extra Vibes Picker is wired.
- One counter badge on a portrait: the Main Vibe's counter. Any other counter is in the tap list.

**Rose Mode** (the difficulty for Rose, who cannot read: picture menus, one starred recommended move, automatic loadouts).

| Thing | In Rose Mode |
|---|---|
| Loadout | Picked for her at fight start, as built: Main is the starting Vibe; from chapter 7 the second Vibe is the Pocket with its S1 and S2. Her own book is not changed. |
| Overpep | The pill is hidden. The game Overpeps the starred move by itself only when it is a Core Skill, the member holds 8 or more Pep and 2 or more monsters stand. |
| Forks | Always Path A. |
| Pins | The first Pin in the Scrapbook that nobody else wears. |
| Pictures | Every new move, Pin and combo needs its picture entry in `engine/b3-pictures.js`, or it shows no picture. |

### 2.8 Animation targets (for the animation thread; not stage work)

| Rule | Source |
|---|---|
| Every clip follows the parts flow and its magenta recipe (`claude/parts-flow-plan.md`): flat #FF00FF, one action per part, start and end on the start picture. | CLAUDE.md, 12-01 |
| Lengths on screen: Basic 4 s; Skill 1 and Skill 2 5 s; Skill 3 and Skill 4 7 s; Capstone 10 s, full screen, with the banner. | CLAUDE.md, extended to four Core Skills by Tom's v12.1 |
| A body video holds the person and at most ONE held prop. Everything else a move's description names (appliances, furniture, vehicles, thrown things, other people such as Lachlan or Michael, Boppy's flinch) is drawn by the game. | CLAUDE.md "One held prop", "A thing that leaves the hand is drawn by the game" |
| Never two people in one video. | Tom, 12-03. Replaces the 2026-11-21 line that a pair move is one video with both |
| Hands are named near hand and far hand, never left or right. | CLAUDE.md, 12-01 |
| Every move has a spoken line (Nara has none), and the clip shows the mouth moving. | CLAUDE.md "Designing a move" |
| Made clips keep their length class: every live Skill 1 lands on S1 or S2 (5 s) and every live Skill 2 on S3 or S4 (7 s). The exceptions are "Better Than Bobby!" Hype (Skill 2 to S1) and the two swapped Basic and Skill 1 pairs (Tom's Gamer Geek, Grace's Stage Performer). | Fact, from 7.2 |

## 3. Gear Charms and Scrapbook Pins (Stage D, from chapter 7)

"Keepsake" stays the word for the gold story coins and other key items (`keepsake:true` in the item data). The passives below are called Pins on screen.

| Rule | Detail |
|---|---|
| Gear is not changed | Every item keeps its live stats, perk and slot (Tool, Outfit, Charm). No new stat slot is added. |
| Signature items | The 20 items below each carry one passive. From chapter 7 the wearer has it. Before chapter 7 it does nothing, so chapters 1 to 6 play as they do now. |
| Mastery | Winning 4 battles with the item worn (counted from chapter 7) draws its Pin into the Family Scrapbook for good. |
| The Pin slot | One per person, from chapter 7. A Pin gives the passive only. One person per Pin at a time. The same passive never counts twice on one person. |
| Never missed | Each signature item is a certain drop the first time and cannot be sold (0.4). |

| # | Item (live id, live name, slot) | From | Passive |
|---|---|---|---|
| 01 | `lilyhat` Lily Pad Hat, Charm | Chapter 1, Bog Toad | A heal on one ally or on the party also makes the lowest-HP ally Stuffed for 1 turn. |
| 02 | `hoodie` Pond Hoodie, Outfit | Chapter 1, Pond Grump | Starts every battle 15 ticks further ahead on the turn bar. |
| 03 | `bandana` Dusty Bandana, Charm | Chapter 2, the coyote | The first enemy wind-up of each battle has 15% less Attack for 2 turns. |
| 04 | `hubcap` Lucky Hubcap, Tool | Chapter 2, the boss | Stepping in for an ally, or soaking a hit whole with a shield, adds 5% to the Ruckus gauge. |
| 05 | `luckybobber` Lucky Bobber, Charm | Chapter 3 | Pulling or pushing a monster also splashes it with Drench for 15% of a standard hit. |
| 06 | `slate` Chalk Slate, Tool | Chapter 4 | Skills used in the first round cost 1 Pep less (never below 1). |
| 07 | `hallpass` Hall Pass, Charm | Chapter 5 | Changing rows or being pulled on the turn bar gives a shield of 10% of Max HP, once a round. |
| 08 | new item (working id `pinkspoon`, Tasting Spoon) | Bonus chapter | The last hit of a multi-hit skill has 15% more Crit Rate. |
| 09 | `binoculars` Tiny Binoculars, Charm | Chapter 6 | Stripping, inverting or stealing a monster's buff refunds 1 Pep, once a round. |
| 10 | `readglasses` Reading Glasses, Charm | Chapter 7 | A Mix adds 4% more to the Ruckus gauge (9% in all). |
| 11 | `draftstopper` Draft Stopper, Charm | Chapter 8 | Setting off a Detonation heals the attacker 10% of Max HP. |
| 12 | `corsage` Wallflower Corsage, Charm | Chapter 9 | Crits on a Dazzled monster do 20% more damage. |
| 13 | `prioritytag` Priority Tag, Charm | Chapter 10 | Cannot be given Fatigue or lose Pep to a monster in rounds 1 and 2. |
| 14 | `eyemask` Lounge Eye Mask, Charm | Chapter 10 | Ending a turn with 6 or more Pep heals the lowest-HP ally 8% of Max HP. |
| 15 | new item (working id `rosebud`, Pressed Rosebud) | Chapter 12 | Cleansing or reviving an ally gives both 20% more Defense for 2 turns. |
| 16 | new item (working id `brassloupe`, Pocket Loupe) | Chapter 13 | A Pet Peeve hit does 15% more (1.65x in all). |
| 17 | new item (working id `goldshard`, Gold Armor Shard) | Chapter 14 | Above 70% HP, pushes on this person are halved. |
| 18 | new item (working id `teacup`, Porcelain Teacup) | Chapter 15 | Two-flavor skills do 15% more damage. |
| 19 | new item (working id `lightmeter`, Brass Light Meter) | Chapter 17 | Overpep adds no Recovery (100, not 110). |
| 20 | new item (working id `deadletterstamp`, Dead-Letter Stamp) | Chapter 19 | Once a battle, causing a Break refunds 2 Pep. |

Facts: the live game has wearable gear only for chapters 1 to 10, so rows 08 and 15 to 20 are items Stage D creates. Their names and where they are found are working names until that chapter's script is locked. Row 20's id is not `postmark` because that is already a chapter 19 monster act. Chapters 11, 16, 18 and 20 have no signature item.

## 4. The ten kits: 30 Vibes, 180 moves

### 4.0 Reading the kit tables

- Slot ranks: Basic, Skill 1 and Skill 2 at Rank 1; Skill 3 at Rank 2; Skill 4 at Rank 3; Capstone at Rank 4. **Replaced 2026-12-11 (rank1pep, Tom):** Basic and ONE Skill at Rank 1, then one Skill per Rank (Skill 2 at 2, Skill 3 at 3, Skill 4 with the Capstone at 4); fights start at 0 Pep, 4 in Rose Mode. docs/BATTLE3.md "Rank 1 is the Basic plus one Skill".
- The Anim column is the length target of 2.8. It is not a build instruction for stages A to E.
- "Live wins" (rule 2 of "How to read it"): section 7.2 shows which moves are live, which are renamed and which are new. For a live, unmarked move the live row's numbers stand.
- Capstone tiers: table 2.4.
- Forks: a path named Lingering Effect, Pep Spark, Wide Reach, Tempo Shove, Breaker Edge, Iron Poise, Quick Tempo or Heavy Impact means exactly what 1.3 says.

### 4.1 Tom: The Bi-Coastal Uncle

#### Vibe 1 (Starting Vibe, Ch. 1): Frequent Flier

- **Role & Lean:** Frontline Intercept Guardian (`Guard`: `+15% Max HP`, `+15% Defense`)
- **Subtitles:** `Sky Club Applicant` -> `Diamond Medallion` -> `Delta 360 VIP ★`
- **Trait `Priority Boarding`:** Starts battle in Guard Stance (`1t`); takes `20%` less damage when intercepting hits for allies below `50% HP`.
- **Quirk A (`Upgrade Certificate`):** Each redirected hit Tom takes stamps `1` Certificate (max `3`); his next Clobber skill cashes all Certificates for `+20%` bonus damage each.
- **Quirk B (`Million-Miler Status`):** Counterattacks and intercepts shave `+1` extra Composure (within the 3-pip action cap) and pull Tom `10` ticks forward.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Zone One Blockade* (**Path A Gate Agent:** counter hip-check also inflicts `-20% Spd` | **Path B Pre-Board:** grants Tom a `15% Max HP` shield on cast); *Suite Door Slide* (**Path A Pod Upgrade:** redirected hits grant Tom `+2 Pep` once/round | **Path B Privacy Screen:** blocks status riders on podded allies); *Overweight Bag Bash* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Gate-Podium Mic Change* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `Lounge Pass Flex` | `0 Pep` (`+2`), Racket | 1 Foe | `4 s` | Swats foe with Sky Club pass and metal brag tag (`NOT ON THE LIST`): light Racket hit + *Eyes On Me* (`+50%` aggro on Tom, `1t`). |
| **Skill 1 (R1)** | `Zone One Blockade` | `2 Pep`, Clobber | Self | `5 s` | Plants hard-shell carry-on in front of formation (`2t`): melee or projectile attackers take a Clobber hip-check (`-1` Composure). **Overpep (`4p`):** Also grants Tom Guard Stance (`2t`) and `+40%` aggro. |
| **Skill 2 (R1)** | `Overweight Bag Bash` *(Updated; renamed from Overhead-Bin Bag Bash 12-05)* | `2 Pep`, Clobber | 1 Foe | `5 s` | Tom heaves his overstuffed hard-shell roller bag (yellow `HEAVY` tag flapping) straight into the monster with a solid thud: standard Clobber hit and `-20%` Attack (`2t`). **Overpep (`4p`):** Bowls the heavy carry-on straight across an **Enemy Row** (`-20%` Attack on row). |
| **Skill 3 (R2)** | `Suite Door Slide` | `3 Pep`, Support | 2 Adjacent Allies | `7 s` | Slides sleek pod doors shut around adjacent allies (`2t`), redirecting single-target hits onto Tom at `-35%` damage (`+1 Pep` per intercept). **Overpep (`5p`):** Covers **all allies** for `2t` and grants `10% Max HP` shields. |
| **Skill 4 (R3)** | `Gate-Podium Mic Change` *(Updated)* | `4 Pep`, Racket | Enemy Row | `7 s` | Tom steps up to a gate-podium gooseneck mic, clears his throat with smug VIP authority (`"Attention: gate moved to C42"`), and points down the concourse as a split-flap board rattles: standard Racket wave on an Enemy Row, strips `1` buff per foe, and swaps `1` Back-row foe to Front. **Overpep (`6p`):** Hits **all foes** and pushes them `15` ticks back. |
| **Capstone (R4)** | `Million-Miler Widebody Flyover` *(Updated)* | `5 Pep`, Racket | All Foes | `10 s` | Tom slips on aviator sunglasses, raises two glowing orange tarmac marshal wands, and sweeps them overhead to signal the runway: floor strobes ignite along his cue and a widebody airliner roars low across the stage in a heavy AoE Racket jetwash, stripping `1` buff from every foe and locking all single-target aggro onto Tom (`2t`). |

#### Vibe 2 (Unlocked Ch. 5): Gamer Geek

- **Role & Lean:** Console Trickster & Pet-Peeve Spellblade (`Striker`: `+15% Attack`)
- **Subtitles:** `Button Smasher` -> `Pro Controller Owner` -> `Epic Completionist ★`
- **Trait `Gamer's Intuition`:** Deals `+20%` damage against enemy Pet Peeves or Primed foes, and builds `+5%` extra Super Tag Team on Detonations.
- **Quirk A (`Elixir Hoarder`):** Starting a turn at `6+ Pep` grants `+15%` Speed and `+15%` Crit Rate.
- **Quirk B (`New Game Plus`):** Triggering a Detonation or Counterattack cuts the Pep cost of Tom's next non-Capstone skill by `2` (`1/round`, min `1 Pep`).
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Cartridge Blow* (**Path A Dust Storm:** `-20%` foe Defense `2t` | **Path B Double Tap:** hits a second random foe at `60%` power); *"Hold On, It's Paused!"* (**Path A Screen Glare:** `+50%` unpause surge damage vs buffed/fastest foe | **Path B Static Arc:** unpause blast splashes `50%` Razzle to adjacent foes); *Strategy-Guide Bookmark* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Four-Player Couch Co-Op* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `Controller Toss` *(Swapped)* | `0 Pep` (`+2`), Clobber | 1 Foe | `4 s` | Flicks his pro controller forward by its wrist-strap so it bonks the monster and snaps back to his hand: light Clobber hit + *Foresee* (reveals and locks the monster's next intended target). |
| **Skill 1 (R1)** | `Cartridge Blow` *(Swapped)* | `2 Pep`, Racket | 1 Foe | `5 s` | Blows a forceful gust of dust out of a game cartridge (`PFFFFT!`): standard Racket hit, `+40%` stronger if Tom took or intercepted a hit since his last turn. **Overpep (`4p`):** Blows dust across an **Enemy Row** and always triggers the `+40%` bonus. |
| **Skill 2 (R1)** | `Strategy-Guide Bookmark` *(NEW)* | `2 Pep`, Razzle | 1 Foe | `5 s` | Flips open a dog-eared paper walkthrough with highlighted boss tables: light Razzle hit (`Dazzled`, `2t`) and `-20%` Defense (`2t`). **Overpep (`4p`):** Applies `Dazzled` and `-20%` Defense across an **Enemy Row**. |
| **Skill 3 (R2)** | `Four-Player Couch Co-Op` *(NEW)* | `3 Pep`, Razzle/Racket | Enemy Row | `7 s` | Passes spare controllers down the living-room couch: dual-flavor Razzle/Racket sweep across an Enemy Row and pulls `1` chosen ally `15` ticks forward. **Overpep (`5p`):** Sweeps **all foes** and pulls `2` allies `15` ticks forward. |
| **Skill 4 (R3)** | `"Hold On, It's Paused!"` *(Replaced)* | `4 Pep`, Racket | 1 Foe | `7 s` | Thumbs `START` on his handheld console (`PAUSED - DO NOT TOUCH` chyron hangs over the monster until Tom's next turn): standard Racket hit; if the foe attacks while paused before Tom's next turn, unpausing blasts it with a free heavy Razzle TV-static surge (`-1` Composure). **Overpep (`6p`):** Static surge fires even if the foe waits/buffs, and splashes adjacent foes. |
| **Capstone (R4)** | `Konami Code` | `6 Pep`, Razzle | All Foes | `10 s` | Rapidly thumbs `UP UP DOWN DOWN LEFT RIGHT LEFT RIGHT B A` on his controller as living-room TV glow and `+30 LIVES` callouts flood the stage: heavy AoE Razzle wave (`-2` Composure; `+15%` Crit Rate per Prime on each foe). |

#### Vibe 3 (Unlocked Ch. 12): Star Baker

- **Role & Lean:** Culinary Alchemist & Shield/Regen Chemist (`Support`: `+15%` outgoing heals and shields)
- **Subtitles:** `Underproofer` -> `Stand-Mixer Pro` -> `Grand Pâtissier ★`
- **Trait `Preheated Oven`:** *Oven Temp* rises `+1` stage after each of Tom's turns (max `3`), adding `+10%` outgoing healing and Sizzle potency per stage.
- **Quirk A (`Parchment Lined`):** Using a heal, shield, or support skill cuts Tom's Recovery Ticks on that turn by `25%`.
- **Quirk B (`Caramelized Crust`):** Whenever a Tom-applied shield or heal-over-time breaks or expires, sugar-glass crust shatters for light Sizzle damage on the attacker.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Sheet-Pan Bribe* (**Path A Extra Frosting:** immediate heal rises to `25% Max HP` | **Path B Espresso Glaze:** Sugar Kick also pulls ally `20` ticks forward); *Five-Hundred-Degree Boule* (**Path A Crispy Ear:** `+1` Composure shave on Drenched foes | **Path B Thick Crumb:** shields rises to `15% Max HP` per Oven Temp stage); *Proofing-Drawer Warmth* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Pastry-Torch Creme Brulee* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Starter Splash` | `0 Pep` (`+2`), Drench | 1 Foe or Ally | `4 s` | Tosses bubbly sourdough starter ("Bready Mercury"): light Drench (`Drenched`) on a foe, OR extends active buffs/regen on `1` ally by `+1t` (each buff can be extended this way once). |
| **Skill 1 (R1)** | `Sheet-Pan Bribe` | `2 Pep`, Support | 1 Ally | `5 s` | Slides a warm cinnamon roll across: `15%` heal now + *Sugar Kick* on Tom's next turn (`15%` heal + `+2 Pep`, `+1 Oven Temp`). **Overpep (`4p`):** Feeds **2 Adjacent Allies**. |
| **Skill 2 (R1)** | `Proofing-Drawer Warmth` *(NEW)* | `2 Pep`, Sizzle | 1 Foe | `5 s` | Vents warm steam from the proofing box: standard Sizzle hit (`Toasty`, `2t`), `-15%` foe Speed, and `+1 Oven Temp`. **Overpep (`4p`):** Wafts across an **Enemy Row** (`Toasty` + `-15%` Speed). |
| **Skill 3 (R2)** | `Pastry-Torch Creme Brulee` *(NEW)* | `3 Pep`, Sizzle | 1 Foe & 1 Ally | `7 s` | Caramelizes sugar with a kitchen blowtorch: standard Sizzle hit on `1` foe (`-20%` Def if Toasty) while coating `1` ally in a `20% Max HP` sugar-glass shield. **Overpep (`5p`):** Coats **2 Allies** and hits an **Enemy Row**. |
| **Skill 4 (R3)** | `Five-Hundred-Degree Boule` | `4 Pep`, Sizzle | All Foes | `7 s` | Uncovers a roaring 500F Dutch oven: standard AoE Sizzle (`Toasty`) and grants every ally a `10% Max HP` golden-crust shield per *Oven Temp* stage. **Overpep (`6p`):** Instantly maxes *Oven Temp* to `3` before calculating shields. |
| **Capstone (R4)** | `Three-Tier Showstopper Cake` | `5 Pep`, Sizzle | Whole Party | `10 s` | Rolls out a frosted three-tier cake blazing with sparklers: `30%` party heal, cleanses all debuffs, and infuses every ally's next attack with bonus Sizzle damage. |

### 4.2 Grace: The Nine-Year-Old Triple Threat

#### Vibe 1 (Starting Vibe, Ch. 1): Squishy Collector

- **Role & Lean:** Timeline Tactician & Interrupt Specialist (`Tempo`: `+15% Speed`)
- **Subtitles:** `NeeDoh Molder` -> `Bao-Bun Collector` -> `Golden Squishy Keeper ★`
- **Trait `Sensory Satisfying`:** Allies acting immediately after Grace on the turn bar gain `+15%` skill potency.
- **Quirk A (`Slow-Rise Memory Foam`):** Moving any unit on the timeline rebounds Grace into shape (`+15%` Evasion until her next turn).
- **Quirk B (`Ultra-Rare Limited Edition`):** Skills targeting allies have `30%` faster Recovery Ticks for Grace.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *NeeDoh Stretch Pass* (**Path A Snap-Back:** also cleanses Slow/Fatigue | **Path B Double Squeeze:** grants `+20%` Attack alongside Speed); *Crunchy Sugar-Cube Pop* (**Path A Loud Crunch:** `-25%` foe Def on interrupted targets | **Path B Stress Relief:** refunds `+1 Pep` to Grace when cancelling a `charge_up`); *Sparkle-Gel Mochi Bounce* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Mystery Blind-Box Unbox* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `Bao-Bun Squishy Pop` *(Updated)* | `0 Pep` (`+2`), Clobber | 1 Foe | `4 s` | Pops open a mini plastic steamer basket and squeezes a rubbery slow-rise **Squishy Bun fidget toy** (pleated bao-bun mold with a tiny stamped smiley face) so it bounces off the monster: light Clobber hit; next ally to hit that foe gains `+1 Pep` (*Squished*). |
| **Skill 1 (R1)** | `NeeDoh Stretch Pass` | `3 Pep`, Support | 1 Ally | `5 s` | Tosses neon gel NeeDoh to an ally, pulling them directly behind Grace on the turn bar with `+20%` Speed (`2t`, `1/round` per ally). **Overpep (`5p`):** Also grants the ally `+20%` Attack and a `15% Max HP` gel shield. |
| **Skill 2 (R1)** | `Sparkle-Gel Mochi Bounce` | `2 Pep`, Razzle | 1 Foe | `5 s` | Ricochets a glitter-filled transparent mochi squishy toy off the monster's forehead: standard Razzle hit (`Dazzled`, `2t`) and `-15%` Accuracy (`1t`). **Overpep (`4p`):** Bounces across an **Enemy Row** (`Dazzled` on all). |
| **Skill 3 (R2)** | `Crunchy Sugar-Cube Pop` *(Rank 2 Ch.1 Lock)* | `4 Pep`, Racket | 1 Foe | `7 s` | Crushes ultra-loud ice-cube gel squishy (unlocked at `60 VP` before Ch. 1's boss): light Racket hit, cancels any `charge_up` telegraph (or inflicts `-20%` Atk if not charging), and pushes foe `30` ticks back. **Overpep (`6p`):** Also shaves `1` Composure pip unconditionally. |
| **Skill 4 (R3)** | `Mystery Blind-Box Unbox` | `3 Pep`, Racket/Razzle | Enemy Row | `7 s` | Tears open a foil collectible blind-box in a shower of holo-cards: dual Racket/Razzle hit on an Enemy Row (`-15%` Speed, `2t`) and `+1 Pep` to lowest-Pep ally. **Overpep (`5p`):** Hits **all foes** and grants `+1 Pep` to `2` allies. |
| **Capstone (R4)** | `Ultra-Rare Golden Squishy Share` *(Replaced)* | `6 Pep`, Support | 1 Ally | `10 s` | Velvet collector spotlight dims the stage as Grace reverently opens a display case holding her 1-of-2 **Sparkling Diamond Gold Bao-Bun Squishy** (`"Do NOT stretch the face"`) and lets `1` ally give it one legendary stress-melting squeeze: heals that ally `30% Max HP`, clears debuffs, grants `+1 Pep` to both, and lets that ally immediately fire any skill costing `4 Pep` or less for free while keeping their turn (`1/round`). |

#### Vibe 2 (Unlocked Ch. 5): Craft Artist

- **Role & Lean:** Multi-Flavor Saboteur & Status Hexer (`Striker`: `+15% Attack`)
- **Subtitles:** `Finger-Paint Dabbler` -> `Serial Bedazzler` -> `Grand Mixed-Media Master ★`
- **Trait `Creative Mess`:** Applying any Primed State or debuff splatters `25%` Razzle glitter-paint damage onto adjacent foes.
- **Quirk A (`Permanent Marker`):** Any Primed State Grace inflicts lasts `+1` extra enemy turn.
- **Quirk B (`Double Coat`):** Alternating between Razzle and Racket skills triggers a free mini-detonation (`-1` Composure, `1/round`).
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Open-String Violin Screech* (**Path A Rosin Cloud:** adds `-15%` Speed alongside `-20%` Atk | **Path B Solo Earworm:** `+35%` damage if only 1 foe stands); *Bedazzle-Gun Glue Trap* (**Path A Rhinestone Spikes:** doubles chip damage | **Path B Super-Glue:** stops foes from swapping rows); *Safety-Scissor Trim* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Sticker-Book Collage Bomb* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `Glitter-Brush Flick` | `0 Pep` (`+2`), Razzle | 1 Foe | `4 s` | Flicks wet watercolor and craft glitter off a brush: light Razzle hit (`Dazzled`, `2t`). |
| **Skill 1 (R1)** | `Safety-Scissor Trim` | `2 Pep`, Clobber/Razzle | 1 Foe | `5 s` | Snips construction-paper zigzags around the foe's armor: standard Clobber/Razzle hit, `-20%` Defense (`2t`), and strips `1` shield/buff. **Overpep (`4p`):** Snips an **Enemy Row** (`-20%` Defense on row). |
| **Skill 2 (R1)** | `Open-String Violin Screech` | `3 Pep`, Racket | All Foes | `5 s` | Drags rosin-heavy bow across all four strings: AoE Racket hit, `-20%` Attack (`2t`), and detonates `Dazzled`. **Overpep (`5p`):** Also inflicts `Fatigue` (`+20%` Recovery Ticks, `2t`) on all foes. |
| **Skill 3 (R2)** | `Sticker-Book Collage Bomb` *(Updated)* | `3 Pep`, Razzle | Enemy Row | `7 s` | Whips open her overstuffed sticker binder and plasters an Enemy Row in puffy holographic stars, rainbows, kittens, glitter hearts, and googly eyes: standard Razzle hit (`Dazzled`) and `Blind` (`1t` on primary target; `-20%` accuracy on row). **Overpep (`5p`):** Plasters **all foes** and the next Detonation on each of them shaves `1` more Composure. |
| **Skill 4 (R3)** | `Bedazzle-Gun Glue Trap` | `4 Pep`, Sizzle | Enemy Floor | `7 s` | Coats enemy floor in hot glue and rhinestones (`2` rounds): acting foes take light Sizzle/Razzle chip and `+20%` Recovery Ticks. **Overpep (`6p`):** Lasts `3` rounds and applies `Toasty` on entry. |
| **Capstone (R4)** | `Masterpiece Portrait Makeover` | `5 Pep`, Razzle | 1 Foe | `10 s` | Spins easel around for a neon gem explosion: heavy Razzle hit (`-1` Composure) and implants Razzle as an active **Pet Peeve** (`1.5x` dmg + pip shaves) on that foe for `2` of its turns. |

#### Vibe 3 (Unlocked Ch. 12): Stage Performer

- **Role & Lean:** Aerial Acro-Dancer, Musical Belter & Critical Finisher (`Striker`: `+15% Attack`)
- **Subtitles:** `Back-Row Dancer` -> `Recital Soloist` -> `Spotlight Headliner ★`
- **Trait `Choreographed Momentum`:** `+25%` damage when leaping past `2+` timeline icons since last turn; unlocks *Airborne* stance (evades `ground_sweep` acts).
- **Quirk A (`Standing Ovation`):** Critical hits refund `+1 Pep` and pull Grace's next turn `15` ticks forward (`1/round`).
- **Quirk B (`Encore Poise`):** Single-attack buffs retain half their bonus for `1` extra turn after firing.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Five-Six-Seven-Eight!* (**Path A Aerial Prep:** enters *Airborne* after swapping | **Path B Off-Beat Trip:** also inflicts `Slow` `2t` on swapped foe); *Good-Scrunchie Pirouette* (**Path A Double Turn:** `+25%` Crit Damage added to Poise | **Path B Duet Cue:** mirrors half of Poise onto an adjacent ally); *Hip-Hop Isolation Pop* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Showstopper Ringmaster Belt* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `Jazz-Hands Cartwheel` *(Swapped)* | `0 Pep` (`+2`), Clobber | 1 Foe | `4 s` | Breezy living-room cartwheel ending in a crisp jazz-hands pose: light Clobber hit and springs Grace into *Airborne* until her next turn ends. |
| **Skill 1 (R1)** | `Five-Six-Seven-Eight!` *(Swapped)* | `2 Pep`, Clobber | 1 Foe | `5 s` | Counts off `"5, 6, 7, 8!"` and slices past the monster in a sharp dance combination: standard Clobber hit and swaps turn-bar positions with the next enemy due to act (up to `25` ticks push/pull). **Overpep (`4p`):** Cap rises to `35` ticks and enters *Airborne*. |
| **Skill 2 (R1)** | `Hip-Hop Isolation Pop` *(Updated)* | `3 Pep`, Clobber/Racket | 1 Foe | `5 s` | Razor-sharp three-count jazz-and-hip-hop chest pop, wave, and sneaker hit: standard `3`-hit dual Clobber/Racket combo (`+3%` Ruckus) and `-20%` Defense (`2t`). **Overpep (`5p`):** Adds `2` extra isolation hits and `-1` Composure if *Airborne*. |
| **Skill 3 (R2)** | `Showstopper Ringmaster Belt` *(Replaced)* | `3 Pep`, Racket/Razzle | Enemy Row | `7 s` | Red velvet curtains and circus-theatre footlights frame Grace as she tilts a ringmaster hat and belts a soaring big-top showtune chorus across an Enemy Row: standard Racket/Razzle wave (`Dazzled`, `2t`) and pulls Grace `15` ticks forward. **Overpep (`5p`):** Belts across **all foes** and grants party `+15%` Attack (`2t`). |
| **Skill 4 (R3)** | `Good-Scrunchie Pirouette` | `3 Pep`, Support | Self | `7 s` | Ties hair up with the good scrunchie: grants *Poise* (`+50%` Crit Rate on next attack, pushback immune) and advances Grace's next turn `30` ticks. **Overpep (`5p`):** Also grants `+30%` Attack (`2t`) and *Airborne*. |
| **Capstone (R4)** | `Triple-Threat Encore Finale` *(Updated)* | `6 Pep`, Clobber | 1 Foe | `10 s` | Full sequenced Broadway-meets-gymnastics showcase: Grace opens with a dramatic theatre vocal belt-and-pose, spins through a sharp jazz-hip-hop floor turn, and launches into an aerial handspring-to-split-leap (`Grand Jete`) spotlight dismount (`-2` Composure; `+50%` bonus Crit Damage if *Airborne*). |

### 4.3 Rose: The Six-Year-Old Whirlwind (& Both Lambies)

#### Vibe 1 (Starting Vibe, Ch. 1): Candy Crusher *(legacy ID `rose_sugar`)*

- **Role & Lean:** Multi-Hit Ricochet Brawler & Ruckus Engine (`Striker`: `+15% Attack`)
- **Subtitles:** `Just One` -> `Okay Three` -> `Who's Counting ★`
- **Trait `Can't Sit Still`:** Every hit of a move that hits more than once fills the Super Tag Team gauge `2%` more.
- **Quirk A (`Sticky Fingers`):** A bonus someone left on a monster for the next hit (such as Deedee's Spit Shine) is not used up by the first hit of Rose's multi-hit moves: every later hit gets it too, at `40%` strength.
- **Quirk B (`Sugar Zoomies`):** Landing `3` or more hits in one turn gives Rose `25%` more Speed until her next turn.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Nerds Toss* (**Path A Sour Batch:** each bounce applies `-10%` Def, stacking to `-20%` | **Path B Focus Handful:** all 3 bounces lock onto 1 target); *Chocolate Sharesies* (**Path A Extra Square:** ally buff rises to `+30%` Atk | **Path B Melty Mess:** leaves target `Toasty` `2t`); *Giant Bubble-Gum POP!* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Piping-Hot Cocoa Splash* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `Lollipop Whack` | `0 Pep` (`+2`), Clobber | 1 Foe | `4 s` | Two quick taps with a giant swirl lollipop (`LOLLIPOP WHACK!`): `2` fast light Clobber hits (`+2%` Ruckus). |
| **Skill 1 (R1)** | `Giant Bubble-Gum POP!` *(Replaced)* | `2 Pep`, Clobber | 1 Foe | `5 s` | Chews furiously and blows a bright pink bubble-gum sphere bigger than her own head until it bursts (`POP!`) sticky gum across the monster's face: standard Clobber hit, `-15%` Defense, and `-15%` Speed (`2t`). **Overpep (`4p`):** Mega-bubble pops across an **entire Enemy Row** (`-15%` Def & Speed). |
| **Skill 2 (R1)** | `Nerds Toss` | `3 Pep`, Clobber | Random Foes | `5 s` | Throws three handfuls of crunchy candy: `3` Clobber hits across random foes (`+25%` damage per hit vs `Toasty` or `Dazzled` foes). **Overpep (`5p`):** Throws `5` handfuls (`+10%` Ruckus total). |
| **Skill 3 (R2)** | `Piping-Hot Cocoa Splash` *(Replaced)* | `3 Pep`, Sizzle | Enemy Row | `7 s` | Tips an oversized mug of steaming hot chocolate overflowing with mini marshmallows in a warm wave across an Enemy Row: standard Sizzle sweep (`Toasty`, `2t`) and `+15%` Speed to Rose (`1t`). **Overpep (`5p`):** Splashes **all foes** with `Toasty` and grants `+1 Pep` to an adjacent ally. |
| **Skill 4 (R3)** | `Chocolate Sharesies` | `4 Pep`, Sizzle/Clobber | 1 Foe & Next Ally | `7 s` | Splits a chocolate bar with the next ally on the turn bar (`+20%` Atk, `2t`), then cannonballs the monster for heavy Sizzle/Clobber. **Overpep (`6p`):** Buffs **2 Allies** (`+25%` Atk & Speed) before slamming the foe. |
| **Capstone (R4)** | `Ice Cream Fling` | `6 Pep`, Clobber | Random Foes | `10 s` | Launches six scoops of ice cream across the enemy group (`6` Clobber hits); vs *Flustered* foes, each scoop escalates from `+10%` on hit 1 to `+60%` on hit 6. |

#### Vibe 2 (Unlocked Ch. 5): Lamby Lover *(legacy ID `rose_cozy`)*

- **Role & Lean:** Plushie Warder & Cozy Blanket Shielder (`Support`: `+15%` outgoing heals and shields)
- **Subtitles:** `Blanket Burrito` -> `Fort Architect` -> `Keeper of the Two Lambies ★`
- **Trait `Well-Loved Original`:** Clutching Lamby restores `+1 Pep` to Rose every `2` rounds.
- **Quirk A (`Mint-Condition Backup`):** Spotless Backup Lamby reinforces Rose's shields, granting `+20%` Crit Resistance to shielded allies.
- **Quirk B (`Emergency Stuffy Swap`):** When any Rose-applied shield breaks, Backup Lamby springs out for a free Clobber counter-bonk (`1/round`).
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Lamby Launch* (**Path A Big Hug:** self-shield grants to lowest-HP ally too | **Path B Ankle Latch:** stuck Lamby slows foe `-20%` Spd); *Fort Lamby* (**Path A Pillow Turret:** shielded allies deal `+15%` Clobber/Sizzle | **Path B Fast Rebuild:** cooldown drops from `3` rounds to `2`); *Backup-Lamby Snuggle Tuck* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *The Floor Is Lava!* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `Lamby Bop` | `0 Pep` (`+2`), Clobber | 1 Foe | `4 s` | Bops monster with Lamby (`PAT PAT`) while Backup Lamby sends a tiny cozy heart (`5%` heal) to the most-hurt ally. |
| **Skill 1 (R1)** | `Lamby Launch` | `2 Pep`, Clobber | 1 Foe | `5 s` | Throws Lamby onto the monster (light Clobber); at the start of Rose's next turn, she lunges in for `2` free Clobber hits and a `15% Max HP` hug shield. **Overpep (`4p`):** Tackle also grants `15%` shields to adjacent allies. |
| **Skill 2 (R1)** | `Backup-Lamby Snuggle Tuck` *(Replaced)* | `2 Pep`, Support | 1 Ally | `5 s` | Drapes a soft fleece throw blanket around an ally and presses spotless Backup Lamby to their cheek for a cozy snuggle: `20%` heal, clears `1` debuff, and grants `+15%` Defense (`2t`). **Overpep (`4p`):** Tucks in **2 Allies** with cozy blankets. |
| **Skill 3 (R2)** | `The Floor Is Lava!` *(Replaced)* | `3 Pep`, Sizzle | Enemy Row | `7 s` | Yells `"THE FLOOR IS LAVA!"` and hops safely across couch throw-pillows clutching both Lambies while cozy living-room magma glows under an Enemy Row: standard Sizzle sweep (`Toasty`, `2t`) and `15% Max HP` pillow shield for Rose. **Overpep (`5p`):** Turns the **entire enemy floor** into lava (`Toasty` all foes) and drops `10%` shields for the party. |
| **Skill 4 (R3)** | `Fort Lamby` | `3 Pep`, Support | Whole Party | `7 s` | Stacks sofa cushions and blankets with both Lambies on lookout (`3`-round CD): `25% Max HP` party shield and timeline pushback immunity (`3t`). **Overpep (`5p`):** Shield rises to `35% Max HP` and blocks `1` incoming debuff per ally. |
| **Capstone (R4)** | `Lamby Group Hug` | `5 Pep`, Sizzle | Party & All Foes | `10 s` | Both Lambies hug the whole family (`30%` heal, full debuff cleanse, `20% Max HP` shields), then squeeze all monsters in a warm AoE Sizzle wave (`-1` Composure). |

#### Vibe 3 (Unlocked Ch. 12): Prankster

- **Role & Lean:** Composure Trickster & Stance Disruptor (`Tempo`: `+15% Speed`)
- **Subtitles:** `Giggle Bug` -> `Twin-Lamb Trickster` -> `Playground Legend ★`
- **Trait `Too Loud for Secrets`:** Enemies at or below `50%` Composure deal `20%` less damage to Rose.
- **Quirk A (`Nana's Card Trick`):** Pushing an enemy on the turn bar steals `1` minor buff or tosses `+1 Pep` to a random ally (`1/round`; taught by Rose's other grandma, Nana).
- **Quirk B (`Upside-Down Pilot Wings`):** At `7+ Pep`, Rose's skills completely ignore enemy shields and Guard Stances.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Supersonic Raspberry* (**Path A Extra Loud:** `-25%` Atk lasts `2t` | **Path B Belly Laugh:** refunds `+1 Pep` on Pet Peeve hit); *Backup-Lamby Bait & Switch* (**Path A Jump-Scare:** ambush crits automatically | **Path B Decoy Fluff:** Backup Lamby soaks `1` single-target hit for the party while Rose hides); *Nana's Joy-Buzzer High-Five* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Rubber-Snake Toss* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `Sneaky Nose Boop` | `0 Pep` (`+2`), Racket | 1 Foe | `4 s` | Darts in and boops the monster's nose (`BOOP!`): light Racket hit, steals `10%` Speed from foe to Rose (`1t`). |
| **Skill 1 (R1)** | `Supersonic Raspberry` | `2 Pep`, Racket | 1 Foe | `5 s` | Cheek-flapping `PBBBBBT!` ripple: light Racket hit + *Rattled* (`-20%` Atk, `1t`); if the foe is charging a telegraph, also shaves `1` Composure (`2` on Pet Peeve/Detonation). **Overpep (`4p`):** Hits an **Enemy Row**. |
| **Skill 2 (R1)** | `Nana's Joy-Buzzer High-Five` *(Replaced)* | `3 Pep`, Racket | 1 Foe | `5 s` | Innocently offers a sweet `"High five!"` wearing the loud metallic wind-up hand buzzer her other grandma Nana gave her (`BZZZZT-CLANG!`): standard Racket shock, steals `1` buff from the rattled monster to a random ally, and inflicts `-20%` Defense (`2t`). **Overpep (`5p`):** Copies the stolen buff to the **whole party**. |
| **Skill 3 (R2)** | `Rubber-Snake Toss` *(Updated)* | `3 Pep`, Racket | Enemy Row | `7 s` | Flings a wiggly rubber toy snake across the floor yelling `"LOOK BOPPY, A SNAKE!"` (making Boppy flinch on his mark if present): standard Racket panic sweep on an Enemy Row, pushes each foe `15` ticks back, and drops `Guard Stance`. **Overpep (`5p`):** Pops a whole trick can of rubber snakes across **all foes** (`20`-tick push). |
| **Skill 4 (R3)** | `Backup-Lamby Bait & Switch` *(Updated)* | `4 Pep`, Racket | 1 Foe | `7 s` | Sets spotless Backup Lamby down in front as bait while Rose vanishes untargetable (`SHHHH...`); at the start of her next turn, Rose **leaps out from right behind the monster** roaring `"BOOOOO!"` for heavy Racket and a `35`-tick pushback. **Overpep (`6p`):** Ambush also shaves `1` Composure pip and stuns normal foes. |
| **Capstone (R4)** | `Mega Whoopee-Cushion Trap` | `5 Pep`, Racket | All Foes | `10 s` | Trampoline-sized pink whoopee cushion (`PFFFFRT!`): standard AoE Racket, drops all stances, and makes multi-hit acts fumble after hit 1 (`2t`; bosses also suffer `-25%` Atk and `-1` Composure). |

### 4.4 Deedee: The Nurse Matriarch & Neat-Freak Hostess

#### Vibe 1 (Starting Vibe, Ch. 1): Registered Nut

- **Role & Lean:** Clinical Medic, Cleanse & Overheal Shielder (`Support`: `+15%` outgoing heals and shields)
- **Subtitles:** `Band-Aid Dispenser` -> `Forty-Year Floor Nurse` -> `Matron of Moon & Back ★`
- **Trait `Forty Years a Nurse`:** `50%` of any overhealing converts into a *Clean Bill* Shield (up to `25% Max HP`).
- **Quirk A (`First-Ring Pickup`):** Skills targeting allies below `50% HP` cost `1` less Pep (min `1 Pep`).
- **Quirk B (`"Warm Beats Cold"`):** Immune to Stun and Slow; cleansing an ally heals Deedee `10% Max HP`.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Deedee Makes It Better* (**Path A Double Chart:** bounces `50%` heal to lowest-HP ally | **Path B Vitamin Shot:** grants `+20%` Atk even when 0 debuffs were cleared); *Alcohol-Swab Wipe* (**Path A Sterile Field:** strips `2` buffs instead of `1` | **Path B Sharp Sting:** applies `Drenched` `2t` + `-20%` Def); *Cherry-Cup Liquid Medicine* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks); *Warm-Blanket Triage Ward* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `"Little Pinch!" Syringe Poke` | `0 Pep` (`+2`), Clobber | 1 Foe | `4 s` | Brisk nurse jab: light Clobber hit, exposing `+15%` Crit Rate against that foe (`1t`). |
| **Skill 1 (R1)** | `Deedee Makes It Better` | `2 Pep`, Support | 1 Ally | `5 s` | Snappy `25%` heal + clears all debuffs (if any debuff cleared, target gains `+20%` Attack, `2t`). **Overpep (`4p`):** Heals and cleanses **2 Allies**. |
| **Skill 2 (R1)** | `Alcohol-Swab Wipe` | `2 Pep`, Drench | 1 Foe | `5 s` | Tears open a crisp antiseptic pad and swabs the monster clean: standard Drench hit, strips `1` positive buff (answering Ch. 1 *Muffin-Tin Crown*), and inflicts `-15%` Attack (`2t`). **Overpep (`4p`):** Swabs an **Enemy Row**. |
| **Skill 3 (R2)** | `Cherry-Cup Liquid Medicine` *(Updated)* | `3 Pep`, Support | Whole Party | `7 s` | Passes tiny plastic nurse dosing cups of cherry-pink liquid medicine down the line (`"Take it all, no faces!"`): `15%` party heal and clears `Slow`, `Fatigue`, and `Bleed`. **Overpep (`5p`):** Heal rises to `25%` and converts full overheal into *Clean Bill* shields. |
| **Skill 4 (R3)** | `Warm-Blanket Triage Ward` *(Replaced)* | `4 Pep`, Support | 2 Allies | `7 s` | Clicks stethoscope on, wraps two allies in fresh hospital warmer-cabinet cotton blankets, and snaps triage bands onto their wrists (`3`-round CD): `10%` HP regen (`3t`) + once-per-cast `1 HP` fatal hit protection. **Overpep (`6p`):** Triages the **whole party**. |
| **Capstone (R4)** | `To the Moon & Back` | `6 Pep`, Sizzle | 1 Ally (KO or Live) & All Foes | `10 s` | Full moon rises overhead: revives a KO'd ally at `80% HP` (or heals a living ally `100%`), then washes all monsters in a heavy AoE Sizzle wave (`-2` Composure). |

#### Vibe 2 (Unlocked Ch. 5): Neat Freak

- **Role & Lean:** Buff-Stripper, Hazard & Bleach-Suds Controller (`Tempo`: `+15% Speed`)
- **Subtitles:** `Crumb Spotter` -> `Bleach Marshal` -> `Supreme Suds Terminator ★`
- **Trait `Spotless Floor`:** Deedee's first Composure shave each round against a `Drenched` foe removes `+1` extra pip.
- **Quirk A (`Car-Crumb Vacuum`):** Stripping an enemy buff or hazard grants the party `+15%` Attack (`1t`).
- **Quirk B (`Spit Shine`):** Foes `Drenched` by Deedee take `+30%` bonus damage from the next ally Clobber hit.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Wet-Floor Hazard* (**Path A Extra Suds:** triggers on `3` foes instead of `2` | **Path B Caution Cone:** pushes slipping foes `20` ticks back); *"Lift Your Feet!" Vacuum Ram* (**Path A Deep Suction:** cracks `10%` base Def permanently once/fight | **Path B Carpet Lines:** pulls Deedee `15` ticks forward per buff sucked); *Twisted-Towel Laundry Snap* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Toilet-Brush Bleach Blitz* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `Windex Spritz` | `0 Pep` (`+2`), Drench | 1 Foe | `4 s` | Blue Windex spray to the face: light Drench (`Drenched`) and `-15%` enemy accuracy (`2t`). |
| **Skill 1 (R1)** | `Twisted-Towel Laundry Snap` *(Replaced)* | `2 Pep`, Clobber | 1 Foe | `5 s` | Twists a freshly washed heavy bath towel into a tight rope and cracks it squarely across the monster (`SNAP!`): standard physical Clobber hit, strips `1` Evasion/Speed buff, and inflicts `Slow` (`-20%` Speed, `2t`). **Overpep (`4p`):** Snaps across an **Enemy Row**. |
| **Skill 2 (R1)** | `Wet-Floor Hazard` | `3 Pep`, Drench | Enemy Floor | `5 s` | Places mop bucket and yellow wet-floor sign: next `2` melee monsters slip for light Clobber chip and `-25%` outgoing damage on that act. **Overpep (`5p`):** Also `Drenches` the Front row immediately on cast. |
| **Skill 3 (R2)** | `Toilet-Brush Bleach Blitz` *(Replaced)* | `3 Pep`, Drench | Enemy Row | `7 s` | Snaps on yellow rubber gloves, dunks a stiff toilet brush into foaming lemon-bleach water, and flicks a stinging spray across an Enemy Row: standard Drench hit (`Drenched`, `2t`) and `-15%` Defense (`2t`). **Overpep (`5p`):** Splashes **all foes** and dissolves `1` hazard on the party's floor. |
| **Skill 4 (R3)** | `"Lift Your Feet!" Vacuum Ram` *(Replaced)* | `4 Pep`, Clobber | 1 Foe | `7 s` | Lowers reading glasses and rams a heavy upright vacuum cleaner straight over the monster's ankles: heavy Clobber hit that sucks **all** positive buffs clean off `1` foe (`+25%` power per buff removed; if `0` buffs, inflicts `-25%` Defense, `2t`). **Overpep (`6p`):** Splashes `50%` damage and buff-suction to adjacent foes. |
| **Capstone (R4)** | `Power-Washer Suds Tsunami` *(Replaced)* | `5 Pep`, Drench | All Foes | `10 s` | Triggers a high-pressure driveway power-washer wand (`"NOBODY TRACKS MUD IN THIS HOUSE!"`), blasting a towering blue-and-white soapy deluge across the stage before a giant rubber squeegee wipes the screen clean: strips all buffs off every foe, clears party hazards, and deals heavy AoE Drench (`Drenched`). |

#### Vibe 3 (Unlocked Ch. 12): Home Cook

- **Role & Lean:** Feast Hostess, Party Regen & Pep Battery (`Support`: `+15%` outgoing heals and shields)
- **Subtitles:** `Muffin-Tin Baker` -> `Sunday-Roast Pro` -> `Holiday Feast Matriarch ★`
- **Trait `"Did You Eat?"`:** While Home Cook is Deedee's Main Vibe, *Stuffed* is stronger on everyone: `+25%` damage dealt and `15%` less taken (in place of the usual `+15%` and `10%`).
- **Quirk A (`Tupperware Send-Off`):** Single-target heals/buffs bounce at `50%` to a second ally (`50%` chance; `100%` at `7+ Pep`).
- **Quirk B (`"Everything Gives Me Gas"`):** When *Stuffed* expires on an ally, it pops for `+1 Pep` to that ally.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Warm Apple Muffins* (**Path A Fresh Out of the Tin:** adds `15% Max HP` shield | **Path B Cinnamon Spice:** *Stuffed* lasts `3t`); *Wine O'Clock Pour* (**Path A Heavy Pour:** grants `+3 Pep` instead of `+2` | **Path B Splash Zone:** inflicts `Drenched` `2t` on hit row); *Tupperware Leftover Pack* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Broiled-Until-Certain Salmon* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `Wooden-Spoon Taste Test` | `0 Pep` (`+2`), Sizzle | 1 Foe | `4 s` | Warm wooden-spoon smack (light Sizzle) + sneaks a sample to a random ally (*Stuffed*, `2t`). |
| **Skill 1 (R1)** | `Tupperware Leftover Pack` | `2 Pep`, Support | 1 Ally | `5 s` | Snaps a burping plastic lid onto a warm meal for `1` ally: `20%` heal, `15% Max HP` shield, and *Stuffed* (`2t`). **Overpep (`4p`):** Packs leftovers for **2 Allies**. |
| **Skill 2 (R1)** | `Warm Apple Muffins` | `3 Pep`, Sizzle | Whole Party | `5 s` | Pulls a steaming 12-cup pan of cinnamon-apple muffins from the oven: `15%` party heal + *Stuffed* (`2t`; melee attackers take light Sizzle burn). **Overpep (`5p`):** Also scorches the **Front Enemy Row** with `Toasty` steam. |
| **Skill 3 (R2)** | `Wine O'Clock Pour` | `3 Pep`, Drench | Enemy Row & 1 Ally | `7 s` | Light Drench splash on one Enemy Row (`-15%` Evasion, `2t`) while pouring `+2 Pep` to the lowest-Pep ally. **Overpep (`5p`):** Grants `+2 Pep` to **2 Allies** and `Drenches` the row. |
| **Skill 4 (R3)** | `Broiled-Until-Certain Salmon` *(Replaced)* | `4 Pep`, Sizzle | Enemy Row | `7 s` | Spots a trace of medium-rare pink (`"Put it back in, that is raw!"`) and cranks the oven broiler to volcanic well-done heat: standard Sizzle blast across an Enemy Row (`Toasty`, `2t`, and `-15%` Attack) while granting *Stuffed* allies `+20%` Crit Rate (`2t`). **Overpep (`6p`):** Scorches **all foes** and extends active *Stuffed* buffs by `+1t`. |
| **Capstone (R4)** | `Full-House Sunday Dinner` | `6 Pep`, Support | Whole Party | `10 s` | Rolls out the 8-seat dining table (plus one extra place!) for `2` rounds: at the start of every ally's turn, they heal `15% HP`, gain `+1 Pep`, and gain `+20%` to Atk, Def, or Speed. |

### 4.5 TNB: The Ceramicist, Street Skater & Pizza Connoisseur

#### Vibe 1 (Starting Vibe, Ch. 2 LA): Ceramicist

- **Role & Lean:** Earthen Shielder, Kiln Healer & Reflective Alchemist (`Support`: `+15%` outgoing heals and shields)
- **Subtitles:** `Pinch-Pot Dabbler` -> `Spring-Street Wheel Thrower` -> `Master of Kintsugi ★`
- **Trait `Wet Clay to Stoneware`:** TNB's shields absorb `+20%` Clobber damage; any Sizzle cast vitrifies active clay shields into *Fired Glaze* (reflects `30%` damage taken).
- **Quirk A (`Coaster Policy`):** Shielded allies deal `+15%` bonus Sizzle, Drench, and Razzle damage.
- **Quirk B (`Kintsugi Gold Seam`):** When an ally's shield breaks, they heal `15% HP` and gain Razzle-detonating strikes (`1t`).
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Center the Bowl* (**Path A Thick Wall:** shield rises to `40% Max HP` | **Path B Smooth Spin:** pulls target ally `15` ticks forward); *Three-AM Kiln Firing* (**Path A Cone-Ten Heat:** `-20%` foe Def on Toasty targets | **Path B Studio Warmth:** heals *Fired Glaze* holders `15% HP`); *Bisque-Shard Sling* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Stoneware Slip Splash* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Wheel-Thrown Lump` | `0 Pep` (`+2`), Clobber | 1 Foe | `4 s` | Launches wet clay off the wheel: light Clobber hit and `-10%` Speed (`2t`, *Wet Clay*). |
| **Skill 1 (R1)** | `Bisque-Shard Sling` *(NEW - LA R1 Offense)* | `2 Pep`, Sizzle/Clobber | 1 Foe | `5 s` | Skips a hot kiln-fired bisque test tile off the monster (giving 3-hero LA Chapters 2 & 4 immediate Rank-1 offense + sustain): standard Sizzle/Clobber hit (`Toasty`, `2t`) and heals the lowest-HP ally `15% Max HP`. **Overpep (`4p`):** Sweeps an **Enemy Row** and heals `2` allies `15%`. |
| **Skill 2 (R1)** | `Center the Bowl` | `3 Pep`, Support | 1 Ally | `5 s` | Spins a pottery wheel beneath an ally (`"It is a bowl, it just does not know yet"`): `30% Max HP` clay shield + clears Toasty and Bleed. **Overpep (`5p`):** Shapes `25%` clay shields onto **2 Adjacent Allies**. |
| **Skill 3 (R2)** | `Stoneware Slip Splash` *(NEW)* | `3 Pep`, Drench/Clobber | Enemy Row | `7 s` | Sloshes a studio bucket of wet clay slip across an Enemy Row: standard Drench/Clobber hit (`Drenched`, `2t`) and `-15%` Defense (`2t`). **Overpep (`5p`):** Hits **all foes** and slows them `20%`. |
| **Skill 4 (R3)** | `Three-AM Kiln Firing` | `4 Pep`, Sizzle | All Foes & Party | `7 s` | Opens the glowing Spring Street loft kiln: standard AoE Sizzle (`Toasty`), vitrifies all party clay shields into *Fired Glaze*, and grants party `+15%` Attack (`2t`). **Overpep (`6p`):** Grants `15%` clay shields first, then fires them into *Fired Glaze*. |
| **Capstone (R4)** | `Colossal Speckled-Clay Planter` *(Updated)* | `5 Pep`, Clobber/Razzle | Party Field | `10 s` | Sets down a massive, minimalist Spring-Street speckled stoneware floor planter (`"It is functional"`): absorbs the next `2` enemy attacks whole, then shatters along golden kintsugi seams into heavy AoE Clobber/Razzle (`-2` Composure; auto-shatters after `4` rounds). |

#### Vibe 2 (Unlocked Ch. 5): Longboarder

- **Role & Lean:** Car-Free Street Tactician & Transit Rescuer (`Tempo`: `+15% Speed`)
- **Subtitles:** `Sidewalk Pusher` -> `Baxter-Hill Bomber` -> `Car-Free Street Legend ★`
- **Trait `Carving Momentum`:** Multimodal flow cuts TNB's Basic Action Recovery Ticks by `15%`.
- **Quirk A (`TAP-Card Transfer`):** TNB's buffs last `+1` extra turn, grant `+10%` Evasion, and pull the slowest ally `15` ticks forward (`1/round`).
- **Quirk B (`No Car, No Tickets`):** Immune to Slow; the first time TNB detonates `Dazzled` on a foe, it cracks `10%` base Defense for the rest of the fight.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *E-Bike Tag-Along* (**Path A Pedal Assist:** `+1` Pep to target ally | **Path B Tandem Lane:** copies Speed buff to TNB); *Waymo Tailgate Rescue* (**Path A Full Lidar:** inflicts `Dazzled` alongside `Blind` | **Path B Smooth Drop-Off:** revived/healed ally gains `25%` shield); *Metro TAP-Card Hop* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Quick Tempo:** `-15` Base Recovery Ticks); *Crosswalk Kickturn Spray* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Longboard Push & Carve` | `0 Pep` (`+2`), Clobber | 1 Foe | `4 s` | Rolls past effortlessly with a grape soda in hand: light Clobber hit with ultra-fast Recovery (`-15%` wait). |
| **Skill 1 (R1)** | `E-Bike Tag-Along` | `2 Pep`, Support | 1 Ally | `5 s` | Scans handlebar QR code for an ally: clears debuffs, blocks the next `1` debuff (*Fresh Ride*), and grants `+15%` Speed, Attack, and Defense (`2t`). **Overpep (`4p`):** Unlocks e-bikes for **2 Allies**. |
| **Skill 2 (R1)** | `Metro TAP-Card Hop` *(NEW)* | `2 Pep`, Support | 1 Ally | `5 s` | Taps blue transit card with a clean beep: safely swaps `1` ally between Front/Back row, pulls them `20` ticks forward, and grants `+20%` Evasion (`2t`). **Overpep (`4p`):** Pulls **2 Allies** `20` ticks forward. |
| **Skill 3 (R2)** | `Crosswalk Kickturn Spray` *(NEW)* | `3 Pep`, Clobber/Razzle | Enemy Row | `7 s` | Sharp urethane-wheel powerslide kicking reflective street grit across an Enemy Row: standard Clobber/Razzle hit (`Dazzled`) and `15`-tick pushback. **Overpep (`5p`):** Sweeps **all foes** (`20`-tick pushback). |
| **Skill 4 (R3)** | `Waymo Tailgate Rescue` | `4 Pep`, Razzle | All Foes & 1 Ally | `7 s` | Self-driving SUV spins roof lidar for an AoE Razzle flash (`Blind`, `1t` on all foes) while popping the door to revive a KO'd ally at `40% HP` (or equalize HP with healthiest ally). **Overpep (`6p`):** Revives at `70% HP` (or heals both `20%` after equalizing). |
| **Capstone (R4)** | `Baxter Hill Longboard Express` | `5 Pep`, Razzle | All Foes & Party | `10 s` | Bombs steep Baxter Street beside an LA Metro train: heavy AoE Razzle (`Dazzled`), doubles and refreshes all active *E-Bike* buffs (`2t`), and adds `+20%` Super Tag Team. |

#### Vibe 3 (Unlocked Ch. 12): Pizza King *(Updated Canon Override, ID `tnb_scream`)*

- **Role & Lean:** Slice-Escalating Saboteur & Debuff Executioner (`Striker`: `+15% Attack`)
- **Subtitles:** `Has a Coupon` -> `Has a Guy` -> `Has a Reservation ★`
- **Trait `"Never Met a Bad Slice"`:** `+30%` damage and `+1` Composure shave against foes carrying `Greased`, `Slow`, or any debuff a Racket move put on them.
- **Quirk A (`Late-Night Box Stack`):** TNB gains `+20%` Evasion against debuffed foes.
- **Quirk B (`Save Me a Corner Piece`):** KOs or Composure Breaks refund `+2 Pep` to TNB (`1/round`).
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *You Gotta Fold It* (**Path A Extra Napkins:** cleanses `1` self/adjacent ally debuff | **Path B Hot Oil Drip:** also applies `Toasty` `2t`); *Chicago Cheese Pull* (**Path A Stuffed Crust:** allies gain `15% Max HP` shield | **Path B Extra Mozzarella:** `-25%` foe Speed instead of `-15%`); *Pizza-Wheel Slice Cut* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Brick-Oven Peel Toss* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `Fridge-Light Cold Slice` *(Replaced)* | `0 Pep` (`+2`), Razzle | 1 Foe | `4 s` | Cracks open a refrigerator door in a golden midnight halo and pulls out a cold foil-wrapped leftover pizza slice (`"better cold anyway"`): light Razzle hit (`Dazzled`, `2t`). |
| **Skill 1 (R1)** | `You Gotta Fold It` | `2 Pep`, Racket | 1 Foe | `5 s` | Crisp folded NY slice slap: standard Racket hit and inflicts *Greased* (`-30%` accuracy and `-30%` damage on foe's next hit; faster or *Airborne* allies auto-crit it). **Overpep (`4p`):** Slaps an **Enemy Row** with *Greased*. |
| **Skill 2 (R1)** | `Pizza-Wheel Slice Cut` *(Replaced)* | `3 Pep`, Sizzle/Clobber | 1 Foe | `5 s` | Rolls a gleaming stainless-steel rotary pizza wheel cleanly across a blistering-hot pie (`"eight even slices"`): standard Sizzle/Clobber hit, `Toasty` (`2t`), and slices `-20%` Defense (`2t`, enabling TNB's `2+` debuff Capstone solo). **Overpep (`5p`):** Cross-cuts an **Enemy Row**. |
| **Skill 3 (R2)** | `Chicago Cheese Pull` | `4 Pep`, Racket | All Foes | `7 s` | Stretches an endless deep-dish mozzarella whip across every monster: standard AoE Racket, `-15%` Speed (*Strung Up*, `2t`), and pulls the next ally `20` ticks forward. **Overpep (`6p`):** Pulls **2 Allies** `20` ticks forward and shaves `1` Composure on `Greased` foes. |
| **Skill 4 (R3)** | `Brick-Oven Peel Toss` | `4 Pep`, Sizzle/Clobber | Enemy Row | `7 s` | Slides a long wooden pizza peel under an Enemy Row and flips: heavy Sizzle/Clobber row hit and extends all active debuffs on hit foes by `+1` turn. **Overpep (`6p`):** Hits **all foes** and swaps Front/Back rows. |
| **Capstone (R4)** | `Compliments of the Chef` | `6 Pep`, Racket | 1 Foe | `10 s` | Produces a gourmet Pizzana box in candlelit dining ambiance, delivers a deadpan pie-in-the-face, and gives a polite bow: heavy Racket hit dealing `1.5x` damage (`-2` Composure) against a foe with `2+` debuffs. |

### 4.6 Nara: The Forty-Pound Labradoodle (`strict_quadruped`, Zero Spoken Lines)

#### Vibe 1 (Starting Vibe, Ch. 2 LA): Attached Pup

- **Role & Lean:** Nervous Evasion Skirmisher & Panic-Splash Detonator (`Tempo`: `+15% Speed`)
- **Subtitles:** `Porch-Step Waiter` -> `Vacuum Survivor` -> `Stage-Five Clinger ★`
- **Trait `Nervous Vibrations`:** Gains `+3%` Evasion per unspent Pep held (up to `+30%`; half vs AoE).
- **Quirk A (`"Where Are You Going?!"`):** Dodging an attack makes Nara dart to an ally's side (`+1 Pep` and `Drenches` the attacker, `1/round`).
- **Quirk B (`Pressed Against Your Shins`):** `50%` of any active Speed buff percentage on Nara is added to her Attack.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Jittery Shake-It-Off* (**Path A Soaking Coat:** `-20%` foe Attack `1t` on Drenched foes | **Path B Zoomies:** `+25%` Speed `2t` to Nara); *Vacuum-Cleaner Bolt!* (**Path A Behind Tom:** chosen ally also gains `-35%` AoE taken `1t` | **Path B Dust Cloud:** `Blind` `1t` on primary target); *Clingy Shin-Lean* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Doorbell Panic Bark* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Startled Water-Bowl Flip` | `0 Pep` (`+2`), Drench | 1 Foe | `4 s` | Jumps on all fours at a sudden noise and flips her water bowl: light Drench hit (`Drenched`, `2t`). |
| **Skill 1 (R1)** | `Clingy Shin-Lean` *(NEW)* | `2 Pep`, Drench | 1 Ally & 1 Foe | `5 s` | Trots tight against an ally's legs while flicking wet paws at a foe: light Drench hit on foe, pulls ally `15` ticks forward, and grants both `+20%` Evasion (`2t`). **Overpep (`4p`):** Also grants both a `15% Max HP` shield. |
| **Skill 2 (R1)** | `Jittery Shake-It-Off` | `3 Pep`, Drench | All Foes | `5 s` | Full-body quadruped spray shake: leaves **every monster** `Drenched` (`2t`), clears Nara's debuffs, and grants her `+25%` Evasion (`1t`). **Overpep (`5p`):** Also clears `1` debuff from every ally. |
| **Skill 3 (R2)** | `Vacuum-Cleaner Bolt!` | `3 Pep`, Clobber | Enemy Row | `7 s` | Spots an upright vacuum and scrambles on all fours, kicking debris across an Enemy Row: light Clobber hit, `-20%` foe accuracy (`2t`), and Nara takes `-50%` AoE damage (`1t`). **Overpep (`5p`):** Pushes hit row `15` ticks back. |
| **Skill 4 (R3)** | `Doorbell Panic Bark` *(NEW)* | `4 Pep`, Racket | 1 Foe | `7 s` | Ears perk at a phantom doorbell and Nara unleashes a frantic quadruped bark flurry: heavy Racket hit, `25`-tick pushback, and if it triggers a Detonation, reapplies `Drenched` afterward. **Overpep (`6p`):** Hits an **Enemy Row**. |
| **Capstone (R4)** | `"Don't Leave Me!" Meltdown` | `5 Pep`, Drench/Racket | All Foes | `10 s` | Front-door separation howl and rapid quadruped circles: heavy AoE Drench/Racket hit that detonates **every** `Toasty` and `Dazzled` state across all foes at once. |

#### Vibe 2 (Unlocked Ch. 5): Guard Dog

- **Role & Lean:** Pursuit Hunter, Row Puller & Buff Snatcher (`Striker`: `+15% Attack`)
- **Subtitles:** `Window Tree-Growler` -> `Porch Patrol Officer` -> `Alpha Block Guardian ★`
- **Trait `Locked On the Gold Ball`:** Hitting the same foe twice marks it *My Toy* (`+20%` Clobber taken + free Nara chase bite when pushed on timeline, `1/round`).
- **Quirk A (`Sandbox Clue Digger`):** Digs up a bonus neighborhood item (`Pep Bone`, `Squeaky Toy`, or `Chicken Strip`) at battle start and on Boss Break.
- **Quirk B (`Forty-Pound Counterweight`):** Ally hits against *My Toy* pull Nara `15` ticks forward (`1/round`).
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Relentless Tug-of-War* (**Path A Jaw Lock:** `-30%` Def instead of `-25%` | **Path B Shake Loose:** shaves `1` Composure vs shielded/buffed foes); *"No Take, Only Throw!"* (**Path A Share the Ball:** grants stolen buff to an ally too | **Path B Victory Trot:** `+25%` Speed `2t`); *Backyard Squirrel Lunge* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Porch-Rail Perimeter Bark* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Grip-Chicken Snap` | `0 Pep` (`+2`), Clobber | 1 Foe | `4 s` | Quick quadruped lunge snap: light Clobber hit; heals Nara `5% HP` if the foe carries any debuff. |
| **Skill 1 (R1)** | `Backyard Squirrel Lunge` *(NEW)* | `2 Pep`, Clobber | 1 Foe (Any Row) | `5 s` | Bounds across the grass on all fours to flush a hiding target: standard Clobber hit, pulls a Back-row foe to **Front**, and immediately marks it *My Toy*. **Overpep (`4p`):** Also inflicts `Slow` (`2t`) and `-1` Composure on Back-row Hexers. |
| **Skill 2 (R1)** | `Relentless Tug-of-War` | `3 Pep`, Clobber | 1 Foe | `5 s` | Clamps down on all fours and tugs back: standard Clobber hit, `-25%` Attack and Defense (`2t`), and yanks foe out of any stance. **Overpep (`5p`):** Sweeps the **Front Row** with `-25%` Attack and Defense. |
| **Skill 3 (R2)** | `"No Take, Only Throw!"` | `3 Pep`, Clobber | 1 Foe | `7 s` | Clenches Lachlan's gold tennis ball and rips `1` positive buff off the foe onto Nara (if foe has `0` buffs, Nara gains `+35%` Attack, `2t`). **Overpep (`5p`):** Strikes twice and shares `+25%` Attack with an adjacent ally. |
| **Skill 4 (R3)** | `Porch-Rail Perimeter Bark` *(NEW)* | `4 Pep`, Clobber/Racket | Enemy Row | `7 s` | Paces the porch line on all fours with deep warning barks: standard Clobber/Racket sweep on an Enemy Row (`-15%` Speed, `2t`) and enters a counter-bite stance (`2t`). **Overpep (`6p`):** Hits **all foes**. |
| **Capstone (R4)** | `Stunt-Double Squirrel Intercept` | `6 Pep`, Clobber | 1 Foe | `10 s` | StudioWatch vest glints as Nara pounces three times on all fours: `3`-hit capstone Clobber ignoring shields and Evasion (`+40%` damage vs *My Toy* or *Flustered*). |

#### Vibe 3 (Unlocked Ch. 12): Picky Princess

- **Role & Lean:** Pampered Pacifier, Plate-Sharer & Morale Support (`Support`: `+15%` outgoing heals and shields)
- **Subtitles:** `Bowl Snubber` -> `Plate Bandit` -> `Forbidden Couch Royalty ★`
- **Trait `High Standards`:** Allies who heal or buff Nara gain `+1 Pep` and `+15%` Crit Rate (`2t`, `1/round`).
- **Quirk A (`Belly-Rub Tax`):** Taking an unshielded hit over `20% Max HP` grants allies `+15%` Speed to fuss over her (`1/round`).
- **Quirk B (`Allowed on the Couch`):** Single-target buffs applied to Nara mirror at `50%` onto the lowest-HP ally.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Weaponized Puppy Eyes* (**Path A Tragic Tilt:** `-45%` foe damage next turn | **Path B Guilt Trip:** foe also loses `15` ticks); *"Only Off Your Plate"* (**Path A Prime Cut:** `+25%` Crit Damage added | **Path B Clean Plate:** clears `1` debuff from both); *Floor-Kibble Nose Shove* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Velvet-Cushion Claim* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Unimpressed Sniff` | `0 Pep` (`+2`), Racket | 1 Foe | `4 s` | Sniffs monster like lukewarm kibble and turns nose away: light Racket hit, `-20%` foe next-hit damage (*Snubbed*). |
| **Skill 1 (R1)** | `Floor-Kibble Nose Shove` *(NEW)* | `2 Pep`, Racket | 1 Foe | `5 s` | Nudges a plain dog-food bowl disdainfully into the foe's shins: standard Racket hit, `-20%` Defense (`2t`), and transfers `1` debuff off Nara onto the monster. **Overpep (`4p`):** Splashes across an **Enemy Row**. |
| **Skill 2 (R1)** | `Weaponized Puppy Eyes` | `3 Pep`, Racket | 1 Foe | `5 s` | Devastating soulful stare from all fours: light Racket hit, foe refuses to target Nara and deals `-35%` damage next turn (`-1` Composure vs buffed foes, `-2` on Pet Peeve/Detonation). **Overpep (`5p`):** Charms an **Enemy Row**. |
| **Skill 3 (R2)** | `"Only Off Your Plate"` | `3 Pep`, Sizzle | 1 Ally & Nara | `7 s` | Ally shares warm table food with Nara: both heal `30% Max HP`, gain `10% Max HP` shields, and gain `+20%` Attack (`2t`). **Overpep (`5p`):** Includes a **second Ally** in the snack share. |
| **Skill 4 (R3)** | `Velvet-Cushion Claim` *(NEW)* | `4 Pep`, Support | Whole Party | `7 s` | Hops onto the best sofa cushion, circles three times, and curls up royally: grants party `+15%` Speed and `+15%` Crit Rate (`2t`) and clears `Slow` and `Fatigue`. **Overpep (`6p`):** Also grants `15% Max HP` shields to the party. |
| **Capstone (R4)** | `Eighth-Chair Pie-Crust Decree` | `5 Pep`, Racket | All Foes & Party | `10 s` | Paws up onto her own dining chair with an expectant bark: shaves `1` Composure pip from **every monster**, cleanses all Mental statuses from the party, and pulls all allies `20` ticks forward. |

### 4.7 Boppy: The Rikers Bastion, Garden Pyromancer & Sound Skipper

*(Canon Lock: Fishing rod and boat gear appear **strictly** in `Boat Angler`, never in `The Dep` or `Pepper Boss`.)*

#### Vibe 1 (Starting Vibe, Ch. 3 LI): The Dep

- **Role & Lean:** Immovable Taunt Bastion & Thorns Tank (`Guard`: `+15% Max HP`, `+15% Defense`)
- **Subtitles:** `Sofa Sentry` -> `Rikers Lineup Boss` -> `Immovable Gold Warden ★`
- **Trait `Boppy Speed`:** Immune to timeline pushback while above `50% HP`; passive `+40%` aggro weight.
- **Quirk A (`"Gold Like My Teeth"`):** Once per battle, survive a lethal hit at `1 HP` and immediately gain `+3 Pep`.
- **Quirk B (`"The Mailbox Moved"`):** Boppy's counterattacks inherit the damage flavor and status rider of his last used Skill.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *"Nobody Gets Past Me!"* (**Path A Iron Cuff:** counter-grumble inflicts `-15%` Def | **Path B Shift Commander:** adjacent allies gain `+20%` Def); *1970 Cross-Country Story* (**Path A Uphill Mile:** shaves `1` Composure pip on cast | **Path B Second Wind:** Boppy heals `20% HP` while rambling); *Brass-Keyring Jingle* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Cellblock Roll-Call Whistle* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Warden's Nightstick Rap` | `0 Pep` (`+2`), Clobber | 1 Foe | `4 s` | Raps wooden nightstick across foe's shin (`"Back behind the line!"`): light Clobber hit + `-15%` foe Attack (`1t`). |
| **Skill 1 (R1)** | `Brass-Keyring Jingle` *(NEW)* | `2 Pep`, Clobber/Racket | 1 Foe | `5 s` | Swings heavy warden keyring: standard Clobber/Racket hit, `-20%` Defense (`2t`), and ends enemy `Guard Stance`. **Overpep (`4p`):** Rattles an **Enemy Row** (`-20%` Def on row). |
| **Skill 2 (R1)** | `"Nobody Gets Past Me!"` | `3 Pep`, Racket | Self | `5 s` | Takes signature Rikers stance (`2t`): locks single-target enemy aggro onto Boppy, `+35%` Defense, and answers hits with a grumpy Racket counter. **Overpep (`5p`):** Also grants a `25% Max HP` shield and `3t` duration. |
| **Skill 3 (R2)** | `Cellblock Roll-Call Whistle` *(NEW)* | `3 Pep`, Racket | Enemy Row | `7 s` | Blasts brass warden whistle (`"SINGLE FILE!"`): standard Racket wave on an Enemy Row, `-20%` Attack (`2t`), and prevents row-swaps (`2t`). **Overpep (`5p`):** Hits **all foes** and pushes them `15` ticks back. |
| **Skill 4 (R3)** | `1970 Cross-Country Story` *(Retuned)* | `3 Pep`, Racket | 1 Foe | `7 s` | Retells passing the field on the final hill: standard Racket hit, slows both Boppy and the foe `20%` (`2t`), locks that foe's single-target aggro onto Boppy (`2t`), and inflicts `Fatigue`. **Overpep (`5p`):** Boppy skips the self-slow and shaves `1` Composure pip. |
| **Capstone (R4)** | `Warden's Iron Gate` | `5 Pep`, Clobber | Whole Party | `10 s` | Gleaming brass-and-iron Rikers gates slam down in front of the family (`2` rounds): party takes `-40%` damage from AoE attacks, and any melee attacker takes a light Clobber counter from Boppy. |

#### Vibe 2 (Unlocked Ch. 5): Pepper Boss

- **Role & Lean:** Self-Heated Pyromancer & Burn Detonator (`Striker`: `+15% Attack`)
- **Subtitles:** `Garden Nibbler` -> `1989 Pickle Keeper` -> `Five-Alarm Iron Gut ★`
- **Trait `"My Stomach Is Doing Something"`:** `-30%` Sizzle damage taken; while *Spiced Up* or holding any burn/self-heat, Boppy gains `+25%` Attack.
- **Quirk A (`"The Hose Flinched"`):** Boppy's Sizzle burn ticks (`Toasty` / `Five-Alarm Burn`) can Critically Hit.
- **Quirk B (`No Reach for Water`):** Triggering `Steam Cloud!` refunds `+2 Pep` to Boppy (`1/round`).
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *"It's Nothing, It's Fine" Chomp* (**Path A Extra Raw:** `+25%` Crit Rate during *Spiced Up* | **Path B Share a Jar:** grants `+20%` Sizzle bonus to an ally too); *1989 Pickle-Jar Bomb* (**Path A Vintage Brine:** pre-applies `Toasty` if target had none | **Path B Melted Armor:** `-30%` Def on Five-Alarm targets); *Crushed-Flake Finger Flick* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Back-Porch Scoville Dare* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Seeds of Trouble` | `0 Pep` (`+2`), Sizzle | 1 Foe | `4 s` | Flicks homegrown chili seeds: light Sizzle hit (`Toasty`, `2t`). |
| **Skill 1 (R1)** | `"It's Nothing, It's Fine" Chomp` | `2 Pep`, Sizzle | Self | `5 s` | Munches a raw garden pepper while blaming the humidity: heals Boppy `20% HP` and grants *Spiced Up* (`3t`: `+30%` Sizzle damage + melee attackers get burned). **Overpep (`4p`):** Immediately bursts a `Toasty` Sizzle ring onto the **Front Row**. |
| **Skill 2 (R1)** | `Crushed-Flake Finger Flick` *(NEW)* | `3 Pep`, Sizzle | 1 Foe | `5 s` | Snaps dried habanero flakes into a monster's eyes: heavy single-target Sizzle hit (`Toasty`, `2t`) and spreads `Toasty` to adjacent foes. **Overpep (`5p`):** Also triggers `1` immediate burn tick across all `Toasty` foes. |
| **Skill 3 (R2)** | `1989 Pickle-Jar Bomb` | `4 Pep`, Sizzle | All Foes | `7 s` | Hurls the prized 1989 Mason jar: standard AoE Sizzle; every `Toasty` foe upgrades to *Five-Alarm Burn* (`2x` burn damage and `-20%` Defense, `2t`). **Overpep (`6p`):** Applies `Toasty` first, then upgrades **all** foes straight to *Five-Alarm Burn*. |
| **Skill 4 (R3)** | `Back-Porch Scoville Dare` *(NEW)* | `4 Pep`, Sizzle/Racket | 1 Foe | `7 s` | Dares the monster (`"Try one, it is sweet!"`): heavy Sizzle/Racket hit, `-25%` Attack (`2t`), `Toasty`, and `-1` Composure if Boppy is *Spiced Up*. **Overpep (`6p`):** Hits an **Enemy Row**. |
| **Capstone (R4)** | `The Ghost One That Looks Back` | `6 Pep`, Sizzle | All Foes | `10 s` | Unleashes the forbidden back-garden ghost pepper in a roaring cone: heavy AoE Sizzle (`-2` Composure) and triggers `2` full burn ticks immediately on every burning foe without consuming their burns. |

#### Vibe 3 (Unlocked Ch. 12): Boat Angler *(Long Island Sound Skipper)*

- **Role & Lean:** Scaling Sound Skipper, Row Hooker & AoE Nuker (`Striker`: `+15% Attack`)
- **Subtitles:** `Deckhand Fibber` -> `Long Island Sound Skipper` -> `Admiral of the Big One ★`
- **Trait `"It Was THIS Big!"`:** Each Angler action adds `+1` *Whopper Tally* (max `4`), widening AoEs at `2+` Tally.
- **Quirk A (`2006 Lucky Boat Lure`):** Pulling or pushing an enemy shaves `+1` Composure and applies `Drenched` (`1/round`).
- **Quirk B (`Star in Grace's Key`):** Starts every battle with `+2` stacks of any stacking Vibe counter active.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Lead-Sinker Boat Slam* (**Path A Heavy Tackle:** `-20%` Def `2t` | **Path B Double Hook:** builds `+2` Tally instead of `+1`); *Trophy Striper Haul* (**Path A Ice-Chest Keep:** heals Boppy `15% HP` | **Path B High Wake:** pushes hit foes `15` ticks back); *Chum-Bucket Wake Splash* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Twin-Throttle Sound Swell* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Choppy-Water Cast` | `0 Pep` (`+2`), Drench | 1 Foe (Any Row) | `4 s` | Casts saltwater rod off the rail: light Drench (`Drenched`), hooks a Back-row foe into **Front**, and builds `+1` *Whopper Tally*. |
| **Skill 1 (R1)** | `Lead-Sinker Boat Slam` | `2 Pep`, Clobber | 1 Foe | `5 s` | Swings heavy boat sinker and tackle box: standard Clobber hit (`+25%` damage vs `Drenched` or pulled foes, `+1` Tally). **Overpep (`4p`):** Sweeps the **Front Row** and cracks `15%` Defense (`2t`). |
| **Skill 2 (R1)** | `Chum-Bucket Wake Splash` *(NEW)* | `3 Pep`, Drench | Enemy Row | `5 s` | Sloshes salty Long Island Sound spray over the gunwale: standard Drench sweep on an Enemy Row (`Drenched`, `-20%` Evasion `2t`, `+1` Tally). **Overpep (`5p`):** Drenches **all foes** and builds `+2` Tally. |
| **Skill 3 (R2)** | `Trophy Striper Haul` | `4 Pep`, Drench/Clobber | Row (All at `2+` Tally) | `7 s` | Hauls a cooler-sized striped bass over the rail: standard dual Drench/Clobber hit on one row (or **all foes** at `2+` Tally), leaving them `Drenched` (`+1` Tally). **Overpep (`6p`):** Always hits **all foes** at heavy (`1.6x`) power. |
| **Skill 4 (R3)** | `Twin-Throttle Sound Swell` *(NEW)* | `4 Pep`, Support | Party & Self | `7 s` | Guns the boat throttle (`"Hold your hats!"`): pulls all allies `15` ticks forward, grants Boppy a `25% Max HP` sea-spray shield, and builds `+1` Tally. **Overpep (`6p`):** Grants `15%` shields to the **whole party**. |
| **Capstone (R4)** | `Long Island Sound Leviathan` | `6 Pep`, Drench | All Foes | `10 s` | Requires `2+` Tally and spends all of it: Boppy's boat surges across the screen as a whale-sized catch breaches onto every monster for heavy Drench (`+25%` power per Tally spent, `-2` Composure). |

### 4.8 Amy: The Classroom General, HIIT Icon & SuperMom

#### Vibe 1 (Starting Vibe, Ch. 5 School): Classroom Boss

- **Role & Lean:** Dedicated Debuffer, Mix Coordinator & Coach (`Support`: `+15%` outgoing heals and shields)
- **Subtitles:** `Recess Monitor` -> `Four-Tab Planner` -> `Teacher of the Year ★`
- **Trait `"Check the Schedule"`:** Any enemy acting twice before an ally acts gets *Redirected* (`-20%` Attack and `-1` Composure).
- **Quirk A (`"Good Try" Margin Note`):** Allies who Break an Amy-debuffed foe heal `15% HP` and gain `+1 Pep`.
- **Quirk B (`Never Late Once`):** Amy's single-ally buffs also pull that ally `15` ticks forward on the timeline.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Green-Pen Checkmark* (**Path A Redo It:** also inflicts `Slow` `2t` | **Path B Extra Credit:** next ally hitting target heals `10% HP`); *Four-Tab Binder* (**Path A Quiet Corner:** the foe cannot buff itself (`1t`) | **Path B Group Project:** Mix payoff grants `+2 Pep` to both attackers); *Morning-Meeting Circle* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks); *Gold-Star Sticker* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `"Eyes on Me" Clap` | `0 Pep` (`+2`), Racket | 1 Foe | `4 s` | Five-beat elementary attention clap (`clap-clap, clap-clap-clap!`): light Racket hit that strips `1` Speed or Evasion buff. |
| **Skill 1 (R1)** | `Green-Pen Checkmark` *(NEW)* | `2 Pep`, Racket | 1 Foe | `5 s` | Taps her visual schedule card in crisp green ink (`"Eyes on the board"`): standard Racket hit and `-25%` Attack (`2t`). **Overpep (`4p`):** Marks an **Enemy Row** with `-20%` Attack (`2t`). |
| **Skill 2 (R1)** | `Four-Tab Binder` *(Retuned)* | `3 Pep`, Racket | 1 Foe | `5 s` | Slams color-coded 3-inch binder shut: standard Racket hit, `-20%` Defense (`2t`), and marks foe (`2t`: first round two allies hit it with different flavors, shaves `1-2` Composure and grants party `+1 Pep`). **Overpep (`5p`):** Applies `-20%` Def to the **Enemy Row** plus the Mark on primary target. |
| **Skill 3 (R2)** | `Morning-Meeting Circle` *(NEW)* | `4 Pep`, Racket | Enemy Row | `7 s` | Rings her chime bar to call order across an Enemy Row (`"Everybody find a spot"`): standard Racket sweep, `-15%` Attack and Speed (`2t`), and `Fatigue`. **Overpep (`6p`):** Hits **all foes** and strips `1` buff from each. |
| **Skill 4 (R3)** | `Gold-Star Sticker` | `3 Pep`, Razzle | 1 Ally | `7 s` | Places a giant sparkling gold star onto an ally (`2t`): their attacks, heals, and shields are `+35%` stronger and cannot miss. **Overpep (`5p`):** Gold-stars **2 Allies**. |
| **Capstone (R4)** | `Classroom Lights-Out Reset` | `5 Pep`, Racket | All Foes & Party | `10 s` | Calm teacher hush as classroom lights flick off: heavy AoE Racket, locks all foes out of AoE attacks (`1t`), and refreshes all active ally buffs to full duration. |

#### Vibe 2 (Unlocked Ch. 5): Fitness Queen

- **Role & Lean:** Extra-Turn HIIT Tempo Striker (`Tempo`: `+15% Speed`)
- **Subtitles:** `Living-Room Lunger` -> `Home-Gym Regular` -> `Undefeated HIIT Icon ★`
- **Trait `Workout Streak`:** Consecutive offensive turns build `+1 Rep` (max `4`: `+5%` Speed and `+5%` Clobber damage per stack).
- **Quirk A (`"Walk It Off, Hydrate"`):** Reaching `4 Reps` restores `20% HP` and `+1 Pep` to Amy (`1/battle` per full cycle).
- **Quirk B (`Active Recovery`):** Once per round, skills costing `2 Pep` or less have `40%` faster Recovery Ticks.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Burpee Blitz* (**Path A Jump-Tuck:** mini-turn allows up to `3-Pep` skills | **Path B Core Brace:** grants `15%` shield on mini-turn); *Pace-Partner Run* (**Path A Tempo Push:** also grants `+20%` Attack to both | **Path B Cool-Down:** cleanses Fatigue/Slow on both); *Resistance-Band Snap* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Medicine-Ball Slam Circuit* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Kettlebell Swing` | `0 Pep` (`+2`), Clobber | 1 Foe | `4 s` | Two-handed home-gym kettlebell swing: light Clobber hit, builds `+1 Rep`, and recovers much faster than normal Basics. |
| **Skill 1 (R1)** | `Burpee Blitz` | `2 Pep`, Clobber | 1 Foe | `5 s` | Explosive burpee drop and jump-kick: standard Clobber hit (`+1 Rep`); at `3+ Reps`, grants an immediate bonus mini-turn (`Basic` or `2-Pep` skill, `1/round`). **Overpep (`4p`):** Triggers the bonus mini-turn even at `1-2 Reps`. |
| **Skill 2 (R1)** | `Resistance-Band Snap` *(NEW)* | `2 Pep`, Clobber | 1 Foe | `5 s` | Anchors heavy gym band and snaps foe backward: standard Clobber hit, `Slow` (`-20%` Speed, `2t`), and `+1 Rep`. **Overpep (`4p`):** Snaps an **Enemy Row** (`Slow` on row). |
| **Skill 3 (R2)** | `Medicine-Ball Slam Circuit` *(NEW)* | `3 Pep`, Clobber | Enemy Row | `7 s` | Overhead slam with a 20-lb rubber medicine ball: standard Clobber shockwave across an Enemy Row, `-15%` Defense (`2t`), and `+1 Rep`. **Overpep (`5p`):** Slams **all foes** and shaves `1` Composure on Slowed targets. |
| **Skill 4 (R3)** | `Pace-Partner Run` | `3 Pep`, Support | 1 Ally | `7 s` | Calls an ally onto a brisk neighborhood run beside her (`2t`): raises ally's Speed to match Amy's (never lowers Speed) and grants `+15%` Evasion. **Overpep (`5p`):** Brings **2 Allies** up to Amy's Speed. |
| **Capstone (R4)** | `Follow-Along Finale Burnout` | `6 Pep`, Clobber | All Foes & Party | `10 s` | Home-gym countdown timer hits zero: piercing AoE Clobber wave ignoring shields and Evasion, spending all `Reps` (`+25%` damage each) and cutting party Recovery Ticks by `20%` (`2t`). |

#### Vibe 3 (Unlocked Ch. 12): SuperMom

- **Role & Lean:** AoE Mitigator, Carpool Rescuer & Belter (`Guard`: `+15% Max HP`, `+15% Defense`)
- **Subtitles:** `Double-Cold-Brew Driver` -> `Ford Explorer Captain` -> `Unstoppable Mama ★`
- **Trait `Eyes in the Back of Her Head`:** Jumps `25` ticks forward whenever an ally drops below `35% HP` (`2`-round CD).
- **Quirk A (`Emergency Purse Tissue`):** `+35%` healing and shield potency on allies below `40% HP`.
- **Quirk B (`The Rivituso Rule`):** `+1 Pep` whenever an ally takes a critical or heavy unshielded hit (`1/round`).
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Mom-Arm Seatbelt Stop* (**Path A Full Bench:** covers `3` allies instead of `2` | **Path B Counter Scold:** deals Racket chip back when AoE hits); *Dairy-Free Snack Pack* (**Path A Protein Boost:** adds `+15%` Atk `2t` | **Path B Second Pouch:** lowest-HP ally heals an extra `15%`); *Third-Row Carpool Swap* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Purse-Wipe & Stern Look* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Backup Iced Coffee` | `0 Pep` (`+2`), Drench | 1 Foe or Ally | `4 s` | Double cold brew with almond milk: light Drench (`Drenched`) on a foe, OR `10%` heal and `+15%` Speed (`2t`) on an ally. |
| **Skill 1 (R1)** | `Mom-Arm Seatbelt Stop` | `2 Pep`, Clobber | 2 Allies | `5 s` | Protective arm lunge across the row (`2t`): two allies take `-50%` damage from any enemy AoE attack. **Overpep (`4p`):** Protects the **whole party** from AoEs (`2t`). |
| **Skill 2 (R1)** | `Third-Row Carpool Swap` *(NEW)* | `3 Pep`, Support | 2 Allies | `5 s` | Reorganizes seating in a flash: swaps `2` allies' rows/slots, clears any `Mark` or `Taunt` on them, and grants both `20% Max HP` shields. **Overpep (`5p`):** Also pulls both allies `15` ticks forward. |
| **Skill 3 (R2)** | `Purse-Wipe & Stern Look` *(NEW)* | `3 Pep`, Drench/Racket | Enemy Row | `7 s` | Produces travel wipes and an unmistakable mom stare: standard Drench/Racket sweep on an Enemy Row, `-20%` Attack (`2t`), and strips `1` buff. **Overpep (`5p`):** Hits **all foes**. |
| **Skill 4 (R3)** | `Dairy-Free Snack Pack` | `4 Pep`, Support | Whole Party | `7 s` | Hands out fruit leather, apple slices, and protein bites: `20%` party heal and clears `Slow` and `Fatigue`. **Overpep (`6p`):** Heal rises to `30%` and grants `+1 Pep` to allies below `50% HP`. |
| **Capstone (R4)** | `Act-One "Inside Voice" Belt` | `5 Pep`, Racket | All Foes & Party | `10 s` | Chandelier-rattling musical theatre belt: heavy AoE Racket damage (`-1` Composure), granting the party `+25%` Defense and complete debuff immunity (`2t`). |

### 4.9 Justin: The Renovator, Night Lineman & Armchair Ref

#### Vibe 1 (Starting Vibe): Basement Boss

- **Role & Lean:** Barrier Wrecker, Drywall Framer & Heavy Bruiser (`Guard`: `+15% Max HP`, `+15% Defense`)
- **Subtitles:** `Stud Finder` -> `Drywall Pro` -> `Master Gut-Renovator ★`
- **Trait `Load-Bearing Swing`:** Clobber skills have `+15%` slower Recovery Ticks but shave `+1` extra Composure against shielded or Guard-Stance foes (`1/round`).
- **Quirk A (`Measure Twice, Cut Once`):** Using a Support skill or Guard guarantees Justin's next Clobber or Razzle attack Critically Hits.
- **Quirk B (`Store-Bought Bread Peace Offering`):** Whenever any ally or enemy shield/barrier breaks, Justin gains `+20%` Attack and `+1 Pep` (`1/round`).
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Demo-Day Prybar* (**Path A Crowbar Leverage:** `-20%` Def `2t` even if unshielded | **Path B Salvage:** Justin gains half the broken shield for himself); *Hang Fresh Drywall* (**Path A Double Sheet:** blocks `3` hits instead of `2` | **Path B Insulated Wall:** also halves Sizzle/Razzle AoEs); *Laser-Level Chalk Snap* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Shop-Vac Sawdust Blast* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Stud-Finder Beep & Knock` | `0 Pep` (`+2`), Clobber | 1 Foe | `4 s` | Presses stud finder to chest until it beeps, then raps: light Clobber hit + *Knocked Loose* (`+15%` Clobber damage taken, `1t`). |
| **Skill 1 (R1)** | `Laser-Level Chalk Snap` *(NEW)* | `2 Pep`, Razzle/Clobber | Enemy Row | `5 s` | Pulls taut carpenter's chalk line across an Enemy Row (`SNAP!`): light Razzle/Clobber hit, `-20%` Evasion, and `+15%` Crit Rate taken (`2t`). **Overpep (`4p`):** Marks **all foes** and grants Justin guaranteed Crit next turn. |
| **Skill 2 (R1)** | `Demo-Day Prybar` | `3 Pep`, Clobber | 1 Foe | `5 s` | Heavy prybar swing: strips all shields and `Guard Stance` first, bursting their value onto adjacent foes as Clobber splash before landing a standard Clobber hit. **Overpep (`5p`):** Sweeps the **Front Row** and cracks `15%` Defense (`2t`). |
| **Skill 3 (R2)** | `Shop-Vac Sawdust Blast` *(NEW)* | `3 Pep`, Racket/Clobber | Enemy Row | `7 s` | Reverses wet-dry shop-vac hose in a cloud of basement sawdust: standard Racket/Clobber row hit, `Blind` (`1t`) on primary foe, and `-15%` Attack (`2t`). **Overpep (`5p`):** Blasts **all foes** (`Blind` `1t` on Front row). |
| **Skill 4 (R3)** | `Hang Fresh Drywall` | `4 Pep`, Support | 2 Adjacent Allies | `7 s` | Screws fresh gypsum board up in front of two allies: cuts the next `2` melee or projectile hits on each of them by `50%`. **Overpep (`6p`):** Frames drywall across the **entire party**. |
| **Capstone (R4)** | `Dropped-Screw Toolbox Punt` | `6 Pep`, Clobber | 1 Foe | `10 s` | Tiny screw lands on Justin's foot, he hops wildly on one leg, and punts an 80-lb steel toolbox: capstone Clobber hit (`2x` damage vs *Flustered*) that permanently cracks `15%` base Defense (`1/foe`). |

#### Vibe 2 (Unlocked Ch. 5): Live Wire

- **Role & Lean:** Chain-Voltage Saboteur & Arcing Striker (`Striker`: `+15% Attack`)
- **Subtitles:** `Flashlight Holder` -> `Copper-Banner Pro` -> `High-Voltage Grid Wizard ★`
- **Trait `Live Circuit`:** `Dazzled` or `Drenched` foes hit by Justin become *Wired* (`2t`); hitting one *Wired* foe arcs `30%` Razzle damage to all other *Wired* foes.
- **Quirk A (`Rubber-Soled Workboots`):** `-30%` Razzle and Sizzle damage taken; triggering `Short Circuit!` refunds `+1 Pep`.
- **Quirk B (`Rare Heart-Emoji Text`):** Breaks or KOs store *Static Charge* (`+40%` Razzle damage on Justin's next action).
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *"Don't Touch the Copper!" Banner* (**Path A Three-Phase:** links up to `3` foes | **Path B Live Arc:** linked foes take `+15%` Razzle dmg); *Main Breaker Flip* (**Path A Surge Protector:** grants party `-20%` Razzle/AoE taken `1t` | **Path B Overload:** `-2` Composure on `Wired` bosses); *Zip-Tie Cable Bundle* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Work-Lamp Floodlight Sweep* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Voltage-Tester Poke` | `0 Pep` (`+2`), Razzle | 1 Foe | `4 s` | Taps monster with pocket voltage tester (`BZZT`): light Razzle hit (`Dazzled`, `2t`). |
| **Skill 1 (R1)** | `Zip-Tie Cable Bundle` *(NEW)* | `2 Pep`, Clobber/Razzle | 1 Foe (Any Row) | `5 s` | Cinches heavy-duty lineman zip-ties: standard Clobber/Razzle hit, pulls a Back-row foe to **Front**, and inflicts `Slow` (`2t`). **Overpep (`4p`):** Also marks target and adjacent foe *Wired* (`2t`). |
| **Skill 2 (R1)** | `"Don't Touch the Copper!" Banner` | `3 Pep`, Razzle | 2 Adjacent Foes | `5 s` | Strings custom light-up copper banner between two monsters (`2t`): light Razzle hit (`Wired`); when either loses Composure, the other loses `1` pip too (`1/round`). **Overpep (`5p`):** Links an **entire Enemy Row**. |
| **Skill 3 (R2)** | `Work-Lamp Floodlight Sweep` *(NEW)* | `3 Pep`, Razzle | Enemy Row | `7 s` | Fires twin halogen tripod work-lamps across an Enemy Row: standard Razzle hit (`Dazzled` and `Wired`, `2t`) and strips Evasion buffs. **Overpep (`5p`):** Floods **all foes** with `Dazzled` and `Wired`. |
| **Skill 4 (R3)** | `Main Breaker Flip` | `4 Pep`, Razzle | 1 Foe | `7 s` | Throws heavy basement breaker switch: heavy Razzle hit, cancels any `charge_up` telegraph, disables enemy counterattacks (`1t`), and shaves `1` Composure (`2` on Pet Peeve/Detonation). **Overpep (`6p`):** Arcs `50%` damage and counter-lock to all *Wired* foes. |
| **Capstone (R4)** | `Flashlight Block Rewire` | `6 Pep`, Razzle | 1 Foe (+ Chain) | `10 s` | Holds flashlight in teeth and cross-wires a transformer: capstone Razzle hit chaining `75%` of its damage to every other *Wired* or `Drenched` monster on the field (`-2` Composure on primary). |

#### Vibe 3 (Unlocked Ch. 12): Armchair Ref

- **Role & Lean:** Penalty Caller & Timeline Pushback Controller (`Tempo`: `+15% Speed`)
- **Subtitles:** `Couch Heckler` -> `Replay Judge` -> `Hall-of-Fame Whistleblower ★`
- **Trait `"ARE YOU BLIND, REF?!"`:** Enemy critical hits or consecutive turns automatically apply *Yellow Flag* (`+25%` next hit taken and `15`-tick pushback).
- **Quirk A (`Home-Field Advantage`):** Pushing an enemy past a 100-tick round divider shaves `+1` Composure (`1/round`).
- **Quirk B (`"Unmailed Invitations"`):** Once per battle (and refreshed on Boss Break), Justin's next `2-3 Pep` Racket skill fires a second time at `50%` power for free.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Flag on the Play!* (**Path A Unsportsmanlike:** also cuts `-20%` foe Atk `2t` | **Path B Loss of Down:** pushback rises to `35` ticks); *Giant Dad-Sneeze* (**Path A Startled Jump:** pulls slowest ally `15` ticks forward | **Path B Allergy Season:** inflicts `Fatigue` `2t` on all foes); *Two-Minute Warning Whistle* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Quick Tempo:** `-15` Base Recovery Ticks); *Bleacher Heckle Wave* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Couch-Side Boo!` | `0 Pep` (`+2`), Racket | 1 Foe | `4 s` | Cups hands from the sofa (`"BOOOOO!"`): light Racket hit and `10`-tick pushback. |
| **Skill 1 (R1)** | `Flag on the Play!` | `2 Pep`, Racket | 1 Foe | `5 s` | Chucks yellow penalty napkin/flag: light Racket hit, `25`-tick pushback, and locks the foe out of AoE or buff acts on its next turn. **Overpep (`4p`):** Flags an **Enemy Row** (`20`-tick push + AoE lock). |
| **Skill 2 (R1)** | `Two-Minute Warning Whistle` *(NEW)* | `3 Pep`, Support | 2 Allies | `5 s` | Signals hurry-up offense from the living room: pulls `2` allies `15` ticks forward and grants `+15%` Speed and `+15%` Attack (`2t`). **Overpep (`5p`):** Rallies the **whole party**. |
| **Skill 3 (R2)** | `Bleacher Heckle Wave` *(NEW)* | `3 Pep`, Racket | Enemy Row | `7 s` | Booming sideline critique sweeps an Enemy Row: standard Racket hit, `-20%` Defense (`2t`), and `10`-tick pushback. **Overpep (`5p`):** Hits **all foes** and applies *Yellow Flag* to buffed enemies. |
| **Skill 4 (R3)** | `Giant Dad-Sneeze` | `4 Pep`, Racket | All Foes | `7 s` | Unannounced 110-decibel dad sneeze rattles the windows: standard AoE Racket blast, pushes **every monster** `20` ticks back, and detonates `Toasty` or `Dazzled`. **Overpep (`6p`):** Push rises to `30` ticks and strips `Guard Stance`. |
| **Capstone (R4)** | `Stubbed-Toe Halftime Roar` *(Replaced)* | `5 Pep`, Racket | 1 Foe (+ Splash) | `10 s` | While Justin points furiously at the game on TV, a heavy game-day tumbler slips off the armrest and lands squarely on his ultra-sensitive toes: Justin hops on one foot and unleashes an ear-splitting, window-rattling dad roar for capstone Racket (`-25%` Defense `2t`, `-2` Composure, and deals `50%` of the last hit the party took back to the offender, splashing `35%` Racket to all other foes). |

### 4.10 Olivia: The Prime-Time Anchor, Multitasking Mom & Jump-Rope Legend

#### Vibe 1 (Starting Vibe): News Anchor

- **Role & Lean:** Weakness Exposer, Buff Inverter & Splash Saboteur (`Tempo`: `+15% Speed`)
- **Subtitles:** `Curbside Reporter` -> `Live Fact-Checker` -> `Prime-Time Broadcast Queen ★`
- **Trait `On The Record`:** Reveals all enemy Pet Peeves and Composure rules at battle start; foes debuffed by Olivia take `+15%` Crit Rate from the party.
- **Quirk A (`Inverted Pyramid`):** Hitting an enemy Pet Peeve grants Olivia `+1 Pep` (`1/round`).
- **Quirk B (`Investigative Scoop`):** Olivia's first debuff on a Boss bypasses debuff-block wards and lasts `+1` extra turn.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Camera-Crew Spotlight* (**Path A Wide Lens:** splash rises from `25%` to `45%` | **Path B Harsh Glare:** primary target suffers `Blind` `1t`); *"Is This Real?" Fact-Check* (**Path A Double Receipt:** inverts `2` buffs if present | **Path B Live Chyron:** unbuffed penalty rises to `-30%` Def & `-1` pip); *On-The-Record Quote* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Teleprompter Speed-Read* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Hot-Mic Question` | `0 Pep` (`+2`), Racket | 1 Foe | `4 s` | Thrusts live LivNews mic in monster's face: light Racket hit; target cannot dodge or gain Evasion (`2t`). |
| **Skill 1 (R1)** | `On-The-Record Quote` *(NEW)* | `2 Pep`, Racket | 1 Foe | `5 s` | Flashes lower-third quote banner onscreen: standard Racket hit and inflicts `-20%` Attack and `-15%` Defense (`2t`, *Quoted*). **Overpep (`4p`):** Quotes an **Enemy Row** (`-20%` Atk / `-15%` Def). |
| **Skill 2 (R1)** | `Camera-Crew Spotlight` | `3 Pep`, Razzle | 1 Foe (+ Splash) | `5 s` | Blinding field-camera beam: standard Razzle hit (`Dazzled`, `2t`), splashing `25%` of its damage as Racket onto all other foes. **Overpep (`5p`):** Applies `Dazzled` to the **entire Enemy Row** and `50%` Racket splash. |
| **Skill 3 (R2)** | `"Is This Real?" Fact-Check` *(Retuned)* | `3 Pep`, Racket | 1 Foe | `7 s` | Slaps receipts graphic onscreen: standard Racket hit (`+35%` power per buff on foe) and **inverts** its strongest buff into the matching debuff (if `0` buffs, inflicts `-25%` Defense *Exposed*, `2t`). **Overpep (`5p`):** Fact-checks **all foes**. |
| **Skill 4 (R3)** | `Teleprompter Speed-Read` *(NEW)* | `4 Pep`, Racket | Enemy Row & 1 Ally | `7 s` | Delivers a rapid-fire breaking bulletin: standard Racket sweep on an Enemy Row (`-15%` Speed, `2t`) while pulling Olivia and `1` chosen ally `20` ticks forward. **Overpep (`6p`):** Pulls **2 Allies** `20` ticks forward and hits **all foes**. |
| **Capstone (R4)** | `LivNews Breaking Exclusive` | `5 Pep`, Racket | All Foes | `10 s` | Breaking-news ticker and chopper searchlights sweep the stage: standard AoE Racket, steps down enemy Resistances (`1` tier weaker for `2t`; Resists become neutral, neutral takes `+25%`), `-2` Composure vs buffed foes, and `+25%` Ruckus gain. |

#### Vibe 2 (Unlocked Ch. 5): Working Mom

- **Role & Lean:** Multitasking Healer, Juice-Bomb Splasher & Family Commander (`Support`: `+15%` outgoing heals and shields)
- **Subtitles:** `One-Handed Emailer` -> `Double-Stroller General` -> `CEO of Bedtime ★`
- **Trait `Multitasking Pro`:** Generates `+1` *Mom Prep* stack at the end of each of Olivia's turns (max `3`), scaling her support moves.
- **Quirk A (`Nap-Window Efficiency`):** Support and healing skills use Basic Recovery (`80` Base Recovery instead of `100`).
- **Quirk B (`Childproofed Locks`):** Party heals grant a random unwarded ally *Childproofed* (blocks `1` incoming debuff).
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Diaper-Bag Snack Drop* (**Path A Bottomless Tote:** keeps `1` *Mom Prep* stack after spending | **Path B Sippy Cup:** cleanses `Fatigue` & `Bleed`); *Organic Juice-Box Bomb* (**Path A Cold-Pressed Vitamin C:** allies also regen `10% HP` `2t` | **Path B Sticky Berry:** foes suffer `-20%` accuracy `2t`); *Color-Coded Calendar Block* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *"Lachlan, NO!" Tackle* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `Baby-Wipe Swipe` | `0 Pep` (`+2`), Drench | 1 Foe or Ally | `4 s` | One-handed cold wipe swat: light Drench (`Drenched`) on a foe, OR heals `1` ally `10% HP` and clears `1` minor debuff (Slow, Fatigue, or Blind). |
| **Skill 1 (R1)** | `Color-Coded Calendar Block` | `2 Pep`, Support | 1 Ally | `5 s` | Locks in a shared family calendar invite: grants `1` ally a `25% Max HP` shield, blocks `1` pushback or debuff, and builds `+1` *Mom Prep*. **Overpep (`4p`):** Blocks calendars for **2 Allies** (`+2` *Mom Prep*). |
| **Skill 2 (R1)** | `Diaper-Bag Snack Drop` | `3 Pep`, Support | Whole Party | `5 s` | Hands out toddler snacks and sippy cups: heals party `12% HP` plus `+5%` per *Mom Prep* spent (at `3` stacks, lowest-Pep ally also gains `+2 Pep`). **Overpep (`5p`):** Treats *Mom Prep* as max (`3` stacks) without consuming existing stacks. |
| **Skill 3 (R2)** | `"Lachlan, NO!" Tackle` *(Replaced)* | `3 Pep`, Clobber/Racket | Enemy Row | `7 s` | Separate cameo layer shows 4-year-old Lachlan toddling toward the monsters; Olivia gasps `"LACHLAN, NO!"`, scoops him onto her hip in one mom-reflex sweep, and barrels shoulder-first through an Enemy Row: standard Clobber/Racket hit, `-20%` Attack (`2t`), trades `1` Front/Back foe, and builds `+1` *Mom Prep*. **Overpep (`5p`):** Knocks hit row `20` ticks back. |
| **Skill 4 (R3)** | `Organic Juice-Box Bomb` *(Replaced)* | `4 Pep`, Drench | All Foes & Party | `7 s` | Jams a tiny straw into an over-shaken 100%-organic berry-apple juice box and hurls it as it erupts in a sticky juice geyser: leaves **every monster** `Drenched` (`2t`) while refreshing the party with `-25%` projectile and AoE damage taken (`2t`). **Overpep (`6p`):** Mitigation rises to `-35%` and grants `15% Max HP` shields. |
| **Capstone (R4)** | `"Michael, Grab the Kids!"` | `5 Pep`, Racket | All Foes & Party | `10 s` | Separate cameo layer shows 6'4" Michael sprinting across with a kid on each arm: startles **every monster** `25` ticks back, heals party `20% HP`, and cleanses Stun and all Mental statuses. |

#### Vibe 3 (Unlocked Ch. 12): Rope Champ

- **Role & Lean:** Rhythmic Multi-Hit Combo Striker & Crit Finisher (`Striker`: `+15% Attack`)
- **Subtitles:** `Rusty Champ` -> `Double-Under Machine` -> `Undisputed Freestyle Legend ★`
- **Trait `Unbroken Rhythm`:** Consecutive offensive turns build *Cadence* (`1x -> 2x -> 3x`), adding `+1` bonus hit on rope flurries and `+10%` Crit Damage per rank.
- **Quirk A (`Muscle Memory`):** Using a Support skill or Guard pauses *Cadence* stacks instead of resetting them.
- **Quirk B (`Trophy-Shelf Ego`):** `+8%` outgoing damage per unique positive buff on Olivia (up to `+32%`).
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Criss-Cross Double-Under* (**Path A Speed Wire:** `+1` extra hit cap up to `6` | **Path B Footwork:** `+20%` Speed alongside Evasion); *"Better Than Bobby!" Hype* (**Path A Sibling Rivalry:** also grants `+25%` Atk `2t` | **Path B Instant Max:** jumps straight to `3x Cadence`); *Jump-Rope Tripwire Sweep* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks); *Dutch-Rope Relay Pass* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| --- | --- | --- | --- | --- | --- |
| **Basic** | `Rusty Speed-Rope Snap` | `0 Pep` (`+2`), Clobber | 1 Foe | `4 s` | Sharp jump-rope whip crack: light Clobber hit and builds `+1 Cadence` (max `3`). |
| **Skill 1 (R1)** | `"Better Than Bobby!" Hype` | `2 Pep`, Racket | Self | `5 s` | Trash-talks her childhood rival brother: builds `+1 Cadence`, grants `+30%` Crit Rate (`2t`), and pulls Olivia's next turn `25` ticks sooner. **Overpep (`4p`):** Builds `+2 Cadence` and adds `+25%` Attack (`2t`). |
| **Skill 2 (R1)** | `Criss-Cross Double-Under` | `3 Pep`, Clobber | 1 Foe | `5 s` | Rapid rope flurry (`2` Clobber hits + `1` hit per *Cadence* rank, up to `5`; each hit past 2nd adds `+15%` power) and grants Olivia `+20%` Evasion and `+15%` Attack (`2t`). **Overpep (`5p`):** Splashes `50%` flurry damage across the **Enemy Row**. |
| **Skill 3 (R2)** | `Jump-Rope Tripwire Sweep` *(NEW)* | `3 Pep`, Clobber | Enemy Row | `7 s` | Spins speed-rope low across the floor: standard Clobber sweep on an Enemy Row, `Slow` (`-20%` Speed, `2t`), drops `Guard Stance`, and builds `+1 Cadence`. **Overpep (`5p`):** Trips **all foes** (`Slow` + `15`-tick push). |
| **Skill 4 (R3)** | `Dutch-Rope Relay Pass` *(NEW)* | `4 Pep`, Clobber/Racket | 1 Foe & 1 Ally | `7 s` | Double-Dutch turn-in cue: heavy Clobber/Racket hit on `1` foe while passing Olivia's momentum to `1` ally (`+25%` Speed and `+25%` Crit Rate, `2t`). **Overpep (`6p`):** Also pulls that ally right behind Olivia on the turn bar. |
| **Capstone (R4)** | `Regional Championship Freestyle` | `6 Pep`, Clobber | 1 Foe | `10 s` | Gym bleachers and pyro flare for `4` rapid Clobber strikes + `1` per *Cadence* rank (up to `7` hits; `+10%` power per active buff on Olivia), finishing with a `-2` Composure slam. |

## 5. Tag Team, Super Tag Team and the 45 pairs (Stage E)

### 5.1 Rules

**As live:** one gauge for the party, 0 to 100%, kept between battles. It fills by 5% on a Mix, 8% on a Detonation, 1% for each hit after the first of a multi-hit move, 15% on a Break. On a family member's turn, if the next unit on the turn bar is also family, the pair may spend 50% (Tag Team) or 100% (Super Tag Team) in place of the first one's action. It costs no Pep and the partner keeps their coming turn.

**New in v12.1:**

| Rule | Detail |
|---|---|
| Combo Attack | (Partner A's Attack + Partner B's Attack) / 2, each with its buffs at that moment. |
| Flavor | The combo's damage is two equal halves. Half 1 is the flavor of Partner A's Main Vibe Basic, half 2 the flavor of Partner B's (the first flavor, if a Basic has two). Half 1 can Prime and half 2 can Detonate it. |
| The combo's own gauge gains | Not added. Only a rider that prints a gain ("builds 10% Ruckus") adds to the gauge. |
| Super Tag Team targets | Settled (N2 a, Tom 12-04): every Super Tag Team hits all monsters at the standard 70% AoE share, for all 45 pairs. There is no per-row `target`, no hit count and no splash line. The tier words in a row ("heavy", "piercing") are description; the power is the table below. |
| Wind-ups | A rider or Ruckus that cancels wind-ups does not stop an act flagged `noInterrupt` (2.5). |
| The three-person Birthday Wish | Stays a skin (5.2). It adds no third attacker and no numbers. |

| | Bond I | Bond II | Bond III |
|---|---|---|---|
| **Tag Team (50%)** | 1.5 x Combo Attack on one monster (0.75 in each flavor). At most 2 pips. | Adds the pair's rider (5.3). At most 3 pips. | Also refunds 1 Pep to both (inside the 3-a-round cap). |
| **Super Tag Team (100%)** | 2.4 x Combo Attack (1.2 in each flavor) on every monster, plus the pair's aura for 2 rounds. At most 4 pips. | 2.8 x. At most 4 pips. | 3.2 x. At most 5 pips. The aura is stronger: where the row prints a Bond III value, that value; where it prints none, its numbers are half again as big and an on or off effect lasts 3 rounds. |

**Bond ranks.**

| Rank | Pairs who first fight together in chapters 1 to 8 | Pairs who first fight together from chapter 9, and every pair with Justin or Olivia |
|---|---|---|
| Bond I | At once | (skipped) |
| Bond II | After 4 battles together | At once |
| Bond III | From chapter 12, after 4 battles together, once both have mastered one Vibe | From chapter 12, after 2 battles together, once both have mastered one Vibe |

Facts this is built for: 18 of the 45 pairs cross the two coasts and can only meet in Part 2, and 17 include Justin or Olivia, who are optional.

**Titles and recorded lines (N1 b, Tom 12-04).** The 3-rank titles of 5.3 always show on screen, for every pair, whether or not a recorded skin is unlocked. The 26 recorded Tombo skins in `data/b3-tombo-skins.js` keep their ids, story flags and lines in the data, but their old names no longer show. A recorded line plays underneath the new title only when its spoken words are generic or fit the new title (Tom's examples: "Nobody gets past us!", "Knock it off!"). A recorded voice clip whose spoken audio names a retired or cut old move or food item is skipped: it does not play. Stage E reads the text of each recorded line (spoken text in `data/b3-tombo-skins.js` and `data/lines.js`), decides play or skip by that rule, stores the result as one `mute` flag per line (data, no audio file changes), and lists every skipped clip with the item it names in `docs/handoff/v12bonds.md`. It deletes no clip and no take; `tools/clip-audit/unused_voice.py` may report the skipped clips, and the handoff says so. The rank 4 skins (5.2) are not one of the three Bond titles and are not changed by this.

**Combo clips and Vibe objects (v12.2, Tom 2026-12-04; replaces the two layers of v12.1).** Every hero wears one outfit across all three Vibes, so a hero's combo clips are the same in every Vibe: 3 prop-free clips per hero (`Set-Up`, `Strike`, `Bond 3 Attack Extension`), 30 in all, plus the 2 combined Shoulder-Ride clips of #02 Tom & Rose (`Shoulder-Ride Charge`, `Shoulder-Ride Overhead Slam`) = 32. The game draws the Vibe object: a still cutout (30 in all, one per Vibe, table 5.2a) of whichever Main Vibe each partner has equipped, flying on the battle canvas (CLAUDE.md "A thing that leaves the hand is drawn by the game"). Pair Bond belongs to the pair and never resets when a Vibe is swapped; a locked Vibe's object never shows.

| Bond | What plays |
|---|---|
| I | Beat 1: partner A's `Set-Up` clip launches A's equipped Vibe object across the canvas. Beat 2: partner B's `Strike` clip fuses B's object into it and drives both into the enemy. The pair's recorded lines (by the N1 rule in 5.1) and twin banners as built. |
| II | The same two clips. The two flying objects get fusion trails, cluster bursts and a shockwave in both flavors (game effects, no new clip). |
| III ★ | The same sequence, then beat 3: the Set-Up partner's `Attack Extension` clip (N5 b), which spikes or detonates the rebounding objects. Never a held victory pose. |

Who plays which beat is the "Combo clips" column of 5.3. In all 44 standard pairs the clips alternate Set-Up partner, Strike partner, Set-Up partner (A -> B -> A), so no two clips of one body ever play back to back (N5 b); #02 is the one exception, its two combined clips are in 5.3.

**Lengths (N7 a, Tom 12-04).** Tag Team is 4.0 s total. Super Tag Team is 7.0 s total at Bond I and II, and up to 10.0 s total at Bond III when beat 3 chains on. No stage waits on a clip or cutout: Stage E builds the lookups with the stand-ins of 5.2a (N3 a).

### 5.2 Rank 4 skins (N4 a: the ten finisher slots are removed, the Attack Extension is the Bond III beat)

| Skin (live id) | Pair | Rule |
|---|---|---|
| The Extra Place (`ff4`) | Tom and Grace | Replaces the Bond III title and plays its lines when `tombo:ff4` is set. |
| Sleepover at Tom's (`ff1`) | Rose and TNB | Its lines play when `tombo:ff1` is set and pass the N1 rule of 5.1; the Bond III title on screen is the one in 5.3. |
| Run With Us, Mommy! (`ff2`) | Rose and Amy | Its lines play when `tombo:ff2` is set and pass the N1 rule of 5.1; the Bond III title on screen is the one in 5.3. |
| Fifty-One Years & Counting (`ff3`) | Deedee and Boppy | Its lines play when `tombo:ff3` is set and pass the N1 rule of 5.1; the Bond III title on screen is the one in 5.3. |
| Birthday Wish (`wish`) | Tom and Rose, Tom and Grace | Replaces the title and plays all three voices when `tombo:wish` is set (the bonus chapter). |

The ten optional single-hero finisher clips of v12.1 (one per hero) and their slots are removed (N4 a); the Bond III beat is the Attack Extension clip of 5.2a.

### 5.2a The 32 combo clips and 30 Vibe objects (v12.2)

Same words as Tom's v12.2 text, split by beat. Plus the 2 Shoulder-Ride clips of #02, which are made only after a test (N6 a, 5.3). Rules for every clip: one action, the person alone, no held prop in the video (the object is drawn by the game), the rules of 2.8. No clip and no cutout is a stage task and none blocks Stage E (N3 a). Until a clip exists, the game plays that partner's own move clip for the beat, and until a cutout exists, the partner's Main Vibe icon flies instead; a lookup by name (`<hero>_combo_setup`, `<hero>_combo_strike`, `<hero>_combo_ext`, `vobj_<vibe id>`) takes the real one when it is there.

| Hero | Set-Up clip | Strike clip | Bond III Attack Extension clip | Vibe 1 object (Ch. 1 to 4) | Vibe 2 object (Ch. 5+) | Vibe 3 object (Ch. 12+) |
|---|---|---|---|---|---|---|
| Tom | Tom coils and underhand-launches his equipped Vibe Object high across the stage toward his partner. | Tom steps into his partner's incoming pass and drives a full-body two-handed swing that launches both Vibe Objects into the enemy. | Tom lunges forward into the rebound and slams a heavy downward overhead follow-up strike onto the staggered foe. | `Hard-Shell Carry-On` | `Wireless Game Controller` | `Blazing Sourdough Boule` |
| Grace | Grace spins and loft-tosses her equipped Vibe Object cleanly off-frame toward her partner. | Grace cartwheels into the incoming pass and whips both Vibe Objects forward into the enemy at high speed. | Grace springs into an aerial split-leap kick that spikes the rebounding dual Vibe Objects straight back down onto the foe. | `Sparkling Bao-Bun Squishy` | `Neon Glitter-Paint Jar` | `Golden Ringmaster Mic` |
| Rose | Rose winds up with a huge grin and hurls her equipped Vibe Object bouncing toward her partner. | Rose hops up and slams her equipped Vibe Object straight into her partner's incoming pass, blasting both at the enemy. | Rose leaps forward in a fearless cannonball pounce to detonate the rebounding Vibe Objects a second time. | `Giant Swirl Lollipop` | `Cushion-Fort Pillow & Backup Lamby` | `Giant Pink Whoopee Cushion` |
| Deedee | Deedee adjusts her glasses and briskly pitches her equipped Vibe Object across to her partner. | Deedee marches in ('Outta the way, mister!') and smacks her equipped Vibe Object into the incoming pass to blast the enemy. | Deedee steps up and delivers a sharp two-handed downward sweep that detonates both lingering Vibe Objects. | `Cherry Medicine Dosing Cup` | `Blue Windex Spray Bottle` | `12-Cup Warm Apple Muffin Tin` |
| TNB | With calm deadpan focus (zero shouting), TNB spins and slides his equipped Vibe Object smoothly toward his partner. | TNB glides into the pass and redirects both Vibe Objects together in a crisp, effortless whip-launch at the enemy. | TNB pivots smoothly into a low spinning sweep that launches a second fused object wave through the smoke. | `Speckled Stoneware Planter` | `Cruising Street Longboard` | `Blistering Brick-Oven Pizza` |
| Nara | Strictly on all four paws (zero speech), Nara nudges and flips her equipped Vibe Object high toward her partner. | Bounding forward on all four paws, Nara leaps into the incoming pass and bats both Vibe Objects into the enemy. | Still on all fours, Nara darts back through the impact zone in a high-speed pounce to finish the hit. | `Splashing Metal Water Dish` | `Gold Tennis Ball` | `Blue-Gingham Pie-Crust Plate` |
| Boppy | Moving at unhurried Boppy speed, Boppy heaves his equipped Vibe Object cleanly toward his partner. | Planting his feet like a brick wall, Boppy swings heavy and drives both Vibe Objects crashing into the enemy. | Boppy steps forward one pace and drops a booming two-handed slam that detonates the fused objects. | `Brass Warden Gate Crest` | `1989 Pickled Ghost-Pepper Jar` | `Long Island Sound Striped Bass` |
| Amy | Amy snaps a sharp cue clap and fast-pitches her equipped Vibe Object toward her partner. | Sprinting into the pass at full pace, Amy smashes her equipped Vibe Object into it to drill the enemy. | Without slowing down, Amy springs into a flying follow-up strike that blasts the fused objects through the target. | `Chime Bar & Gold-Star Card` | `Cast-Iron Kettlebell` | `Frosted Double Iced Coffee` |
| Justin | 6'4" Justin braces his stance and launches his equipped Vibe Object in a heavy line-drive pass to his partner. | Stepping straight into the incoming pass, Justin clubs both Vibe Objects forward with massive power into the enemy. | Justin follows straight through with a thunderous overhead slam that shatters the fused objects on impact. | `80-lb Red Steel Toolbox` | `Glowing 240-Volt Coil` | `Yellow Penalty Flag` |
| Olivia | Olivia calls the cue and whips her equipped Vibe Object cleanly across to her partner. | Stepping into the pass on-beat, Olivia cracks her equipped Vibe Object into it to fire a high-speed dual shot at the foe. | Olivia dashes forward and snaps a fast downward follow-up strike that detonates the fused Vibe Objects. | `Blinding LivNews Camera Light` | `Exploding Organic Juice-Box` | `Coiled Speed-Rope Whip` |

### 5.3 The 45 pairs (Bond I, II and III titles, combo clips, rider, Super Tag Team and aura)

#### Group A: Tom's 9 Pairings (`#01` to `#09`)

| \# | Pair | Bond I -> Bond II -> Bond III ★ Titles | Combo clips: Set-Up, Strike (+B2 fusion VFX), then B3 ★ Attack Extension (v12.2) | Tag Team Pair Rider (`50%`, Bond II+) | Super Tag Team Effect & 2-Round Pair Aura (`100%`) |
| --- | --- | --- | --- | --- | --- |
| **01** | **Tom & Grace** | `Tata-Niece Alley-Oop` -> `Charged Tata-Niece Alley-Oop` -> `Showstopper Tata-Niece Alley-Oop ★` *(N1 b: replaces the recorded names `Squishy Delivery` -> `Uncle Spotter Toss` -> `The Golden Dumpling Wish ★` on screen; skin ids `grace1 to grace3`, lines per 5.1)* | `Grace` Set-Up -> `Tom` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Grace` Attack Extension | Pulls Grace `15` ticks forward and grants `+1 Pep` to the next ally who hits that foe | Heavy dual strike + **Aura:** Party skills cost `-1 Pep` (min `1`) and gain `+15%` Crit Rate (`-2 Pep` / `+25%` Crit at Bond III ★). |
| **02** | **Tom & Rose** | `Shoulder-Ride Volley` -> `Loaded Shoulder-Ride Volley` -> `Sky-High Shoulder-Ride Volley ★` *(N1 b: replaces the recorded names `Double-Decker Airplane` -> `Seat 1A Stowaway` -> `Headphones in the Dark ★` on screen; skin ids `rose1 to rose3`, lines per 5.1)* | Combined Shoulder-Ride Charge (`B1/B2`) -> +Shoulder-Ride Overhead Slam (`B3 ★`) launching both equipped Vibe Objects. **N6 a:** Stage E wires #02 with the standard solo stand-ins first (5.2a: Tom's and Rose's own move clips and the Main Vibe icons); the two combined clips are swapped in only after one single-clip QA test passes, and #02 is the one pair outside the A -> B -> A rule. | Steals `1` positive buff from target and builds `+10%` Ruckus Gauge | Shoulder-dive barrage + **Aura:** Multi-hit moves add bonus Racket/Razzle chip and `+20%` Speed (`+30%` Spd at Bond III ★). |
| **03** | **Tom & Deedee** | `Mom-and-Son Handoff` -> `Blazing Mom-and-Son Handoff` -> `Sunday-Special Mom-and-Son Handoff ★` *(N1 b: replaces the recorded names `Wine and Gossip` -> `Pick the Rhubarb` -> `Tom Cooks for Mom ★` on screen; skin ids `deedee1 to deedee3`, lines per 5.1)* | `Deedee` Set-Up -> `Tom` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Deedee` Attack Extension | Strips `1` foe buff and heals the lowest-HP ally `20% Max HP` | Full party `35%` heal + heavy AoE wave + **Aura:** Party gains `20% Max HP` shields and `+15%` outgoing damage / `-10%` damage taken (`30%` shields at Bond III ★). |
| **04** | **Tom & Boppy** | `Father-Son Pitch` -> `Heavy Father-Son Pitch` -> `Ironclad Father-Son Pitch ★` *(N1 b: replaces the recorded names `You Hold the Net` -> `Nobody Gets Past Us` -> `Garden Lesson ★` on screen; skin ids `boppy1 to boppy3`, lines per 5.1)* | `Tom` Set-Up -> `Boppy` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Tom` Attack Extension | Locks foe single-target aggro onto Tom or Boppy and cracks `15%` Def (`2t`) | Heavy bastion slam + `Toasty` on all foes + **Aura:** Party takes `-30%` damage from all sources and counters melee hits (`-45%` at Bond III ★). |
| **05** | **Tom & TNB** | `Two-Tom Relay` -> `Synced Two-Tom Relay` -> `2,475-Mile Two-Tom Relay ★` *(N1 b: replaces the recorded names `Popcorn Jump` -> `Red Line Transfer` -> `Cone Six Across the Miles ★` on screen; skin ids `tnb1 to tnb3`, lines per 5.1)* | `TNB` Set-Up -> `Tom` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `TNB` Attack Extension | Extends all active buffs on both partners by `+1` turn and applies `Dazzled` | Dual-coast AoE surge + **Aura:** Active shields reflect `30%` damage back at attackers and Detonations refund `+2 Pep` (`1/round`). **B3 ★ (v12.2):** Active shields reflect 45% of damage back at attackers, and Detonations refund +3 Pep (once per round, within cap) for 2 rounds. |
| **06** | **Tom & Nara** | `Fast-Fetch Intercept` -> `Turbo Fast-Fetch Intercept` -> `Unseparable Fast-Fetch Intercept ★` *(N1 b: replaces the recorded names `Sit. Paw. Treat.` -> `Tug of War` -> `Cuddle ★` on screen; skin ids `nara1 to nara3`, lines per 5.1)* | `Tom` Set-Up -> `Nara` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Tom` Attack Extension | Pulls Back-row target to Front, inflicts `-20%` Defense (`2t`), and grants Tom `15%` shield | Piercing pursuit pounce + **Aura:** Party gains `+25%` Evasion and `+20%` Attack (`+35%` Eva / `+30%` Atk at Bond III ★). |
| **07** | **Tom & Amy** | `Sibling One-Two` -> `Fierce Sibling One-Two` -> `All-Out Sibling One-Two ★` *(N1 b: replaces the recorded names `I Called It!` -> `Ymamot Creation` -> `Knock It Off! ★` on screen; skin ids `amy1 to amy3`, lines per 5.1)* | `Tom` Set-Up -> `Amy` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Tom` Attack Extension | Inflicts `-20%` Atk and `-20%` Def (`2t`) and pulls both `10` ticks forward | Sibling blitz cancelling all `charge_up` telegraphs + **Aura:** Party Recovery Ticks cut by `20%` (`30%` at Bond III ★). |
| **08** | **Tom & Justin** | `In-Law Line Drive` -> `Heavy In-Law Line Drive` -> `240-Volt In-Law Line Drive ★` | `Tom` Set-Up -> `Justin` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Tom` Attack Extension | Shatters all enemy shields/Guard Stance and grants both `20%` shields | Heavy structural breach (`-25%` Def, `2t`) + **Aura:** Party gains `+25%` Defense and `+1` bonus Composure shave once/round. **B3 ★ (v12.2):** Lowers enemy Defense 25% on Super Tag Team; party gains +38% Defense and +1 bonus Composure shave twice/round for 2 rounds. |
| **09** | **Tom & Olivia** | `Two-Coast Crossfire` -> `Live Two-Coast Crossfire` -> `Prime-Time Two-Coast Crossfire ★` | `Tom` Set-Up -> `Olivia` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Tom` Attack Extension | Inverts `1` foe buff into a debuff and reveals/locks enemy target | Broadcast AoE shockwave + **Aura:** Enemy Resistances step down `1` tier and party gains `+20%` Crit Rate (`2` rounds). **B3 ★ (v12.2):** Enemy flavor Resistances drop by 1 step and the party gains +30% Crit Rate for 2 rounds. |

#### Group B: Grace's Remaining 8 Pairings (`#10` to `#17`)

| \# | Pair | Bond I -> Bond II -> Bond III ★ Titles | Combo clips: Set-Up, Strike (+B2 fusion VFX), then B3 ★ Attack Extension (v12.2) | Tag Team Pair Rider (`50%`, Bond II+) | Super Tag Team Effect & 2-Round Pair Aura (`100%`) |
| --- | --- | --- | --- | --- | --- |
| **10** | **Grace & Rose** | `Sister Ricochet` -> `Sparkling Sister Ricochet` -> `Grand-Finale Sister Ricochet ★` | `Rose` Set-Up -> `Grace` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Rose` Attack Extension | Adds `2` extra Clobber/Razzle bounces and builds `+10%` Ruckus Gauge | Choreographed sister finale + **Aura:** Party gains `+20%` Speed, pushback immunity, and `+15%` Crit Damage (`+30%` Spd at Bond III ★). |
| **11** | **Grace & Deedee** | `Sparkle-Clean Sweep` -> `Dazzling Sparkle-Clean Sweep` -> `Spotless Sparkle-Clean Sweep ★` | `Deedee` Set-Up -> `Grace` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Deedee` Attack Extension | Cleanses `1` party debuff, strips `1` foe buff, and applies `Dazzled` | Sparkling soapy-glitter AoE wave + `25%` party heal + **Aura:** Party immune to debuffs and heals `10% HP` on turn start. **B3 ★ (v12.2):** Heals party 25% on Super Tag Team; party is immune to debuffs and heals 15% Max HP at turn start for 2 rounds. |
| **12** | **Grace & Boppy** | `Tall-Tale Firework` -> `Blazing Tall-Tale Firework` -> `Five-Star Tall-Tale Firework ★` | `Grace` Set-Up -> `Boppy` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Grace` Attack Extension | Applies `Toasty` + `Dazzled` simultaneously and shaves `+1` Composure | Storytelling spotlight slam + **Aura:** Stacking counters build `2x` as fast and party takes `-25%` AoE damage. **B3 ★ (v12.2):** All skill counters build twice as fast and the party takes -38% area-of-effect damage for 2 rounds. |
| **13** | **Grace & TNB** | `Studio-Craft Spin` -> `Prism Studio-Craft Spin` -> `Masterpiece Studio-Craft Spin ★` | `TNB` Set-Up -> `Grace` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `TNB` Attack Extension | Coats both partners in `20% Max HP` reflective shields (`30%` reflect) | Shattering prism-vase AoE (`Dazzled` + `Toasty`) + **Aura:** Shielded allies gain `+25%` elemental damage and `+20%` Speed. **B3 ★ (v12.2):** Applies Dazzled and Toasty on Super Tag Team; shielded allies deal +38% elemental damage and gain +30% Speed for 2 rounds. |
| **14** | **Grace & Nara** | `Show-Ring Hurdle` -> `Double Show-Ring Hurdle` -> `Blue-Ribbon Show-Ring Hurdle ★` | `Grace` Set-Up -> `Nara` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Grace` Attack Extension | Pulls Nara and Grace `15` ticks forward and grants both `+25%` Evasion (`1t`) | Synchronized hurdle-leap blitz + **Aura:** Dodging or critting refunds `+1 Pep` and pulls the actor `15` ticks forward (`1/round`). **B3 ★ (v12.2):** Dodging or landing a Critical Hit refunds +1 Pep and pulls that ally 22 ticks forward (once per round) for 2 rounds. |
| **15** | **Grace & Amy** | `Eight-Count Relay` -> `Precision Eight-Count Relay` -> `Headliner Eight-Count Relay ★` | `Amy` Set-Up -> `Grace` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Amy` Attack Extension | Pulls chosen ally directly behind them on timeline with `+25%` Atk (`2t`) | Precision mother-daughter routine (`-25%` foe Atk/Def) + **Aura:** Allies acting back-to-back deal `+25%` skill potency (`+35%` at Bond III ★). |
| **16** | **Grace & Justin** | `Recital-Rig Smash` -> `High-Watt Recital-Rig Smash` -> `Standing-Ovation Recital-Rig Smash ★` | `Justin` Set-Up -> `Grace` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Justin` Attack Extension | Applies `Dazzled` + `-20%` Defense (`2t`) and guarantees Grace's next Crit | High-voltage spotlight finale + **Aura:** Razzle and Clobber hits arc `30%` splash damage to adjacent foes (`45%` at Bond III ★). |
| **17** | **Grace & Olivia** | `On-Air Routine` -> `Live On-Air Routine` -> `Prime-Time On-Air Routine ★` | `Olivia` Set-Up -> `Grace` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Olivia` Attack Extension | Blocks enemy Evasion (`2t`) and splashes `40%` damage to Enemy Row | Live broadcast dance exclusive + **Aura:** All foes suffer `+20%` Crit Rate taken and `-20%` Speed (`2` rounds). **B3 ★ (v12.2):** All enemies take +30% higher Crit Rate and have -30% Speed for 2 rounds. |

#### Group C: Rose's Remaining 7 Pairings (`#18` to `#24`)

| \# | Pair | Bond I -> Bond II -> Bond III ★ Titles | Combo clips: Set-Up, Strike (+B2 fusion VFX), then B3 ★ Attack Extension (v12.2) | Tag Team Pair Rider (`50%`, Bond II+) | Super Tag Team Effect & 2-Round Pair Aura (`100%`) |
| --- | --- | --- | --- | --- | --- |
| **18** | **Rose & Deedee** | `Cozy-Treat Toss` -> `Warm Cozy-Treat Toss` -> `Grandma's Cozy-Treat Toss ★` | `Deedee` Set-Up -> `Rose` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Deedee` Attack Extension | Heals party `15% HP` and wraps Rose & Deedee in `20%` shields | Cozy blanket-and-muffin party surge (`35%` heal + AoE Sizzle) + **Aura:** `1 HP` fatal-hit ward on party (`1/cast`) + `+1 Pep` per turn. **B3 ★ (v12.2):** Heals party 35% on Super Tag Team; up to 2 knockout hits leave allies at 1 HP, and allies gain +1 Pep + 10% heal on their turn for 2 rounds. |
| **19** | **Rose & Boppy** | `Jump-Scare Pitch` -> `Loud Jump-Scare Pitch` -> `Mega Jump-Scare Pitch ★` | `Rose` Set-Up -> `Boppy` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Rose` Attack Extension | Startles target `25` ticks back and inflicts `-20%` Atk (`2t`) | Tuba-blasting jump-scare & pepper roar + **Aura:** Foes below `50%` Composure deal `-30%` damage and take `+25%` damage. **B3 ★ (v12.2):** Enemies below 50% Composure deal -45% damage and take +38% extra damage for 2 rounds. |
| **20** | **Rose & TNB** | `Sidewalk Slingshot` -> `Fast Sidewalk Slingshot` -> `Full-Speed Sidewalk Slingshot ★` *(N1 b: replaces the recorded names `Sidewalk Chalk & Longboard` -> `It's OUR Board Now` -> `Sleepover at Tom's ★` on screen; skin ids `ff1`, lines per 5.1)* | `TNB` Set-Up -> `Rose` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `TNB` Attack Extension | Grants both `+25%` Speed (`2t`) and `15%` shields | Tandem Baxter-Hill longboard cannonball + **Aura:** Party Basic Actions hit an extra time at `35%` power and `-15%` Recovery. **B3 ★ (v12.2):** All party Basic Actions hit 1 extra time at 52% power and recover 22% faster for 2 rounds. |
| **21** | **Rose & Nara** | `Playroom Bounce` -> `Wild Playroom Bounce` -> `Unstoppable Playroom Bounce ★` | `Nara` Set-Up -> `Rose` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Nara` Attack Extension | Steals `1` foe buff, `Drenches` target, and heals both `15% HP` | Joyful `5`-bounce puppy-and-toddler stampede + **Aura:** Party gains `25% Max HP` shields and `+20%` Evasion (`35%` shields at Bond III ★). |
| **22** | **Rose & Amy** | `Carpool Fastball` -> `Turbo Carpool Fastball` -> `SuperMom Carpool Fastball ★` *(N1 b: replaces the recorded names `Snack-Pouch Handoff` -> `Seatbelt & Giggles` -> `Run With Us, Mommy! ★` on screen; skin ids `ff2`, lines per 5.1)* | `Amy` Set-Up -> `Rose` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Amy` Attack Extension | Cleanses `Slow`/`Fatigue` on party and grants Rose a free `1`-hit follow-up | High-speed mother-daughter blitz + `25%` party heal + **Aura:** Party Speed matches fastest ally and skills <=`3 Pep` recover `25%` faster. **B3 ★ (v12.2):** Heals party 25% on Super Tag Team; party Speed matches fastest ally and <=3 Pep skills recover 38% faster for 2 rounds. |
| **23** | **Rose & Justin** | `Dad-Power Spike` -> `Heavy Dad-Power Spike` -> `6'4" Dad-Power Spike ★` | `Rose` Set-Up -> `Justin` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Rose` Attack Extension | Ignores shields/Guard Stance and cracks `15%` foe Defense (`2t`) | Sky-high dad-shoulder cannonball (`2x` dmg vs *Flustered*) + **Aura:** Party Clobber and Racket moves ignore shields and gain `+20%` Attack. **B3 ★ (v12.2):** Deals 2x damage vs Flustered on Super Tag Team; Clobber and Racket moves ignore shields and gain +30% Attack for 2 rounds. |
| **24** | **Rose & Olivia** | `Playdate Ricochet` -> `Rowdy Playdate Ricochet` -> `Cousin-Chaos Playdate Ricochet ★` | `Olivia` Set-Up -> `Rose` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Olivia` Attack Extension | Drops `-20%` Accuracy and `Slow` (`2t`) on target's entire row | Hurricane of snacks and jump-rope ricochets + **Aura:** Party heals `12% HP` at turn start and multi-hits build double Ruckus. **B3 ★ (v12.2):** Allies heal 18% Max HP at the start of their turn and multi-hit skills build 2x Tag Team Gauge for 2 rounds. |

#### Group D: Deedee's Remaining 6 Pairings (`#25` to `#30`)

| \# | Pair | Bond I -> Bond II -> Bond III ★ Titles | Combo clips: Set-Up, Strike (+B2 fusion VFX), then B3 ★ Attack Extension (v12.2) | Tag Team Pair Rider (`50%`, Bond II+) | Super Tag Team Effect & 2-Round Pair Aura (`100%`) |
| --- | --- | --- | --- | --- | --- |
| **25** | **Deedee & Boppy** | `51-Year Volley` -> `Steaming 51-Year Volley` -> `Golden-Anniversary 51-Year Volley ★` *(N1 b: replaces the recorded names `Porch Spritz & Rap` -> `Warm Tin & Iron Gate` -> `Fifty-One Years & Counting ★` on screen; skin ids `ff3`, lines per 5.1)* | `Boppy` Set-Up -> `Deedee` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Boppy` Attack Extension | Strips `1` foe buff, inflicts `-20%` Atk (`2t`), and heals lowest ally `15%` | Soapy-and-spicy 51-year tidal slam + **Aura:** `25% Max HP` party shields, `-30%` AoE damage taken, and Sizzle/Drench thorns (`35%` / `-45%` at Bond III ★). |
| **26** | **Deedee & TNB** | `Coaster-Rule Serve` -> `Glazed Coaster-Rule Serve` -> `Spotless Coaster-Rule Serve ★` | `TNB` Set-Up -> `Deedee` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `TNB` Attack Extension | Puts `25% Max HP` shields onto the `2` lowest-HP allies | Kiln-warmed feast & soapy glaze sweep + **Aura:** Overhealing converts `100%` into `30%`-reflective shields (`2` rounds). **B3 ★ (v12.2):** 100% of any healing past full HP converts into a shield (up to 40% cap) that reflects 45% damage for 2 rounds. |
| **27** | **Deedee & Nara** | `Under-Table Toss` -> `Warm Under-Table Toss` -> `Eighth-Chair Under-Table Toss ★` | `Deedee` Set-Up -> `Nara` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Deedee` Attack Extension | Cleanses all debuffs on Nara & Deedee and `Drenches` target row | Royal table decree (`-2` pips all foes + `30%` party heal) + **Aura:** Party gains `+15%` damage, `-10%` damage taken, and `+1 Pep` when the aura ends. **B3 ★ (v12.2):** Removes 2 Composure pips & heals party 30% on Super Tag Team; party deals +22% dmg, takes -15% dmg, and gains +2 Pep when aura ends. |
| **28** | **Deedee & Amy** | `Double-Mom Check` -> `Strict Double-Mom Check` -> `Matriarch Double-Mom Check ★` | `Amy` Set-Up -> `Deedee` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Amy` Attack Extension | Strips `1` foe buff, inflicts `-25%` Atk (`2t`), and cleanses `1` ally | Double-matriarch look locking enemy AoEs (`1t`) + `25%` party heal + **Aura:** Support skills cost `-1 Pep` and recover `25%` faster. **B3 ★ (v12.2):** Locks enemy area attacks (1t) & heals party 25% on Super Tag Team; Support skills cost -2 Pep and recover 38% faster for 2 rounds. |
| **29** | **Deedee & Justin** | `Clean-Sweep Smash` -> `Heavy Clean-Sweep Smash` -> `Full-House Clean-Sweep Smash ★` | `Deedee` Set-Up -> `Justin` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Deedee` Attack Extension | Strips all shields/buffs on target and frames `20%` shields on Front allies | Spotless gut-renovation wave + **Aura:** Party gains `+25%` Defense and `+25%` bonus damage vs `Drenched` or unbuffed foes. **B3 ★ (v12.2):** Party gains +38% Defense and deals +38% extra damage to Drenched or unbuffed enemies for 2 rounds. |
| **30** | **Deedee & Olivia** | `Family-Care Wave` -> `Double Family-Care Wave` -> `Two-Coast Family-Care Wave ★` | `Olivia` Set-Up -> `Deedee` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Olivia` Attack Extension | Heals `2` allies `20% HP`, clears debuffs, and `Drenches` target | Full-party `40%` triage heal + AoE `Drenched` wave + **Aura:** Blocks the next debuff on every ally and grants `+1 Pep` per turn. **B3 ★ (v12.2):** Heals party 40% & Drenches foes on Super Tag Team; blocks 2 debuffs on every ally and grants +1 Pep + 10% shield/turn for 2 rounds. |

#### Group E: Boppy's Remaining 5 Pairings (`#31` to `#35`)

| \# | Pair | Bond I -> Bond II -> Bond III ★ Titles | Combo clips: Set-Up, Strike (+B2 fusion VFX), then B3 ★ Attack Extension (v12.2) | Tag Team Pair Rider (`50%`, Bond II+) | Super Tag Team Effect & 2-Round Pair Aura (`100%`) |
| --- | --- | --- | --- | --- | --- |
| **31** | **Boppy & TNB** | `Zero-Hurry Pitch` -> `Blazing Zero-Hurry Pitch` -> `Five-Alarm Zero-Hurry Pitch ★` | `TNB` Set-Up -> `Boppy` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `TNB` Attack Extension | Applies `Toasty` and `-25%` Defense (`2t`) on target | Molten chili-glaze AoE eruption + **Aura:** Party immune to `Slow` and pushback; Sizzle and Razzle hits deal `+25%` damage. **B3 ★ (v12.2):** Party is immune to Slow and turn-bar pushback, and Sizzle and Razzle hits deal +38% damage for 2 rounds. |
| **32** | **Boppy & Nara** | `Porch-Watch Haul` -> `Fierce Porch-Watch Haul` -> `Unbreakable Porch-Watch Haul ★` | `Boppy` Set-Up -> `Nara` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Boppy` Attack Extension | Pulls Back-row foe Front, locks aggro onto Boppy, and heals Nara `20%` | Double porch-guardian roar & pounce + **Aura:** Any enemy hitting an ally triggers a free Boppy/Nara counter-bite (`1/round`). **B3 ★ (v12.2):** Whenever an enemy hits an ally, Boppy and Nara trigger a 1.5x-power free counter-hit (once per round) for 2 rounds. |
| **33** | **Boppy & Amy** | `Hall-Monitor Block` -> `Strict Hall-Monitor Block` -> `Ironclad Hall-Monitor Block ★` | `Amy` Set-Up -> `Boppy` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Amy` Attack Extension | Pushes target `25` ticks back and locks its `charge_up` or AoE (`1t`) | Thunderous whistle-and-clap blast (`-25%` Atk & `Slow` all foes) + **Aura:** Party gains `+20%` Defense and `+20%` Speed (`2` rounds). **B3 ★ (v12.2):** Inflicts -25% Atk & Slow on foes on Super Tag Team; party gains +30% Defense and +30% Speed for 2 rounds. |
| **34** | **Boppy & Justin** | `Heavy-Iron Drive` -> `Reinforced Heavy-Iron Drive` -> `Overbuilt Heavy-Iron Drive ★` | `Boppy` Set-Up -> `Justin` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Boppy` Attack Extension | Shatters `Guard Stance`/shields and permanently cracks `10%` base Def (`1/foe`) | Heavy iron-and-drywall demolition slam + **Aura:** Front-row allies take `-35%` damage and shave `+1` extra Composure on Clobber hits. **B3 ★ (v12.2):** Front-row allies take -50% damage and remove +1 extra Composure pip on Clobber hits for 2 rounds. |
| **35** | **Boppy & Olivia** | `Whopper Fact-Check` -> `Live Whopper Fact-Check` -> `Prime-Time Whopper Fact-Check ★` | `Boppy` Set-Up -> `Olivia` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Boppy` Attack Extension | Inverts `1` foe buff and applies `Toasty` + anti-dodge (`2t`) | Prime-time tall-tale broadcast blast + **Aura:** Party attacks cannot miss and gain `+25%` Crit Rate (`+35%` at Bond III ★). |

#### Group F: TNB's Remaining 4 Pairings (`#36` to `#39`)

| \# | Pair | Bond I -> Bond II -> Bond III ★ Titles | Combo clips: Set-Up, Strike (+B2 fusion VFX), then B3 ★ Attack Extension (v12.2) | Tag Team Pair Rider (`50%`, Bond II+) | Super Tag Team Effect & 2-Round Pair Aura (`100%`) |
| --- | --- | --- | --- | --- | --- |
| **36** | **TNB & Nara** | `Jefferson-Loop Pass` -> `Fast Jefferson-Loop Pass` -> `Full-Speed Jefferson-Loop Pass ★` | `Nara` Set-Up -> `TNB` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Nara` Attack Extension | Inflicts `Blind` (`1t`), `-20%` Attack, and `Drenched` (`2t`) and pulls both `15` ticks forward | Fast Jefferson Park carve-and-pounce across all foes + **Aura:** Party gains `+25%` Speed and `+25%` Evasion (`2` rounds). **B3 ★ (v12.2):** Party gains +38% Speed and +38% Evasion for 2 rounds. |
| **37** | **TNB & Amy** | `Coast-Tempo Handoff` -> `Express Coast-Tempo Handoff` -> `Nonstop Coast-Tempo Handoff ★` | `Amy` Set-Up -> `TNB` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Amy` Attack Extension | Pulls slowest ally `20` ticks forward and grants `+20%` Speed (`2t`) | Relentless tempo blitz across all foes + **Aura:** All allies gain `25%` faster Recovery Ticks (`35%` at Bond III ★). |
| **38** | **TNB & Justin** | `Workshop Surge` -> `Arcing Workshop Surge` -> `240-Volt Workshop Surge ★` | `Justin` Set-Up -> `TNB` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Justin` Attack Extension | Applies `Toasty` and `Dazzled` (`2t`) to target and adjacent foe | High-voltage kiln & transformer overload + **Aura:** Every Prime applied arcs `30%` Razzle/Sizzle splash to adjacent foes. **B3 ★ (v12.2):** Every Prime status applied splashes 45% Razzle/Sizzle damage to adjacent enemies for 2 rounds. |
| **39** | **TNB & Olivia** | `Downtown Sweep` -> `Express Downtown Sweep` -> `Breaking-News Downtown Sweep ★` | `TNB` Set-Up -> `Olivia` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `TNB` Attack Extension | Applies `Dazzled`, strips `1` buff, and pulls an ally `15` ticks forward | Downtown LA transit-and-chopper sweep + **Aura:** Detonations build `+15%` extra Ruckus and refund `+1 Pep` to both partners. **B3 ★ (v12.2):** Triggering a Detonation builds +22% extra Tag Team Gauge and refunds +2 Pep to TNB and Olivia (within cap) for 2 rounds. |

#### Group G: Nara's Remaining 3 Pairings (`#40` to `#42`)

| \# | Pair | Bond I -> Bond II -> Bond III ★ Titles | Combo clips: Set-Up, Strike (+B2 fusion VFX), then B3 ★ Attack Extension (v12.2) | Tag Team Pair Rider (`50%`, Bond II+) | Super Tag Team Effect & 2-Round Pair Aura (`100%`) |
| --- | --- | --- | --- | --- | --- |
| **40** | **Nara & Amy** | `Road-Pace Pounce` -> `Power Road-Pace Pounce` -> `Gold-Star Road-Pace Pounce ★` | `Amy` Set-Up -> `Nara` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Amy` Attack Extension | Pulls Amy `15` ticks forward, heals Nara `20%`, and inflicts `-20%` Def (`2t`) | Full-sprint neighborhood workout blitz + **Aura:** Party gains `+20%` Attack, `+20%` Speed, and `Slow`/`Fatigue` immunity. **B3 ★ (v12.2):** Party gains +30% Attack, +30% Speed, and immunity to Slow and Fatigue for 2 rounds. |
| **41** | **Nara & Justin** | `Backyard Flush-Out` -> `Locked Backyard Flush-Out` -> `Full-Perimeter Backyard Flush-Out ★` | `Justin` Set-Up -> `Nara` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Justin` Attack Extension | Pulls Back-row foe Front, strips `Guard Stance`, and inflicts `-25%` Def (`2t`) | Backyard ambush pounce & toolbox slam + **Aura:** Back-row foes lose row-damage protection and take `+25%` Clobber/Razzle damage. **B3 ★ (v12.2):** Back-row enemies lose their 20% Clobber damage reduction and take +38% extra Clobber and Razzle damage for 2 rounds. |
| **42** | **Nara & Olivia** | `Spotlight Fetch` -> `Live Spotlight Fetch` -> `Prime-Time Spotlight Fetch ★` | `Nara` Set-Up -> `Olivia` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Nara` Attack Extension | Exposes foe (`-20%` Evasion, anti-dodge `2t`, and `-20%` Defense) | Prime-time spotlight & stunt-dog pounce + **Aura:** Party attacks never miss and gain `+30%` Crit Damage (`+45%` at Bond III ★). |

#### Group H: Amy's Remaining 2 Pairings (`#43` to `#44`)

| \# | Pair | Bond I -> Bond II -> Bond III ★ Titles | Combo clips: Set-Up, Strike (+B2 fusion VFX), then B3 ★ Attack Extension (v12.2) | Tag Team Pair Rider (`50%`, Bond II+) | Super Tag Team Effect & 2-Round Pair Aura (`100%`) |
| --- | --- | --- | --- | --- | --- |
| **43** | **Amy & Justin** | `Gregori House-Call` -> `Strict Gregori House-Call` -> `Unbreakable Gregori House-Call ★` | `Amy` Set-Up -> `Justin` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Amy` Attack Extension | Cracks `15%` foe Defense (`2t`), strips `Guard Stance`, and pushes `20` ticks | Full-court Gregori lockdown (`-25%` Atk/Def all foes) + **Aura:** `+25%` Composure damage (`+1` pip on Pet Peeves) and `+20%` party Attack. **B3 ★ (v12.2):** Lowers enemy Atk/Def 25% on Super Tag Team; party gains +30% Attack and +1 pip shave on all hits (once/turn) for 2 rounds. |
| **44** | **Amy & Olivia** | `Working-Mom Relay` -> `Color-Coded Working-Mom Relay` -> `Two-Coast Working-Mom Relay ★` | `Olivia` Set-Up -> `Amy` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Olivia` Attack Extension | Heals party `15% HP`, clears `1` debuff, and grants both partners `+20%` Speed (`2t`) | Unstoppable mom-command AoE wave + `30%` party heal + **Aura:** Party buffs do not tick down for `2` rounds and allies gain `+1 Pep`/turn. **B3 ★ (v12.2):** Heals party 30% on Super Tag Team; active buffs on allies do not tick down and allies gain +1 Pep + 15% Speed/turn for 2 rounds. |

#### Group I: Justin & Olivia's Final Pairing (`#45`)

| \# | Pair | Bond I -> Bond II -> Bond III ★ Titles | Combo clips: Set-Up, Strike (+B2 fusion VFX), then B3 ★ Attack Extension (v12.2) | Tag Team Pair Rider (`50%`, Bond II+) | Super Tag Team Effect & 2-Round Pair Aura (`100%`) |
| --- | --- | --- | --- | --- | --- |
| **45** | **Justin & Olivia** | `Grid-to-Desk Surge` -> `High-Output Grid-to-Desk Surge` -> `240-Volt Grid-to-Desk Surge ★` | `Justin` Set-Up -> `Olivia` Strike (+B2 Dual-Object Fusion VFX) -> +B3 ★ `Justin` Attack Extension | Cancels enemy `charge_up`, inverts `1` buff, and applies `Dazzled` (`2t`) | 240-volt broadcast blackout across all foes + **Aura:** Enemy counters and buffs are disabled (`1t`) and party Razzle/Racket deals `+25%` damage. **B3 ★ (v12.2):** Enemy counter-attacks and enemy buffs are disabled for 1 turn, and party Razzle and Racket moves deal +38% damage for 2 rounds. |

### 5.4 Counts

| What | Count | Note |
|---|---|---|
| Pairs | 45 | Every pair of the ten. |
| Titles | 135 | Three per pair, always shown on screen. The 26 recorded skins keep their ids, flags and lines, not their names (N1 b; 5.1, 7.4). |
| Combo clips | 32 | 30 (3 per hero) plus 2 for #02. None blocks Stage E: the lookup stand-ins in 5.2a stand in until each is made (N3 a, N6 a). |
| Optional finisher clips | 0 | The 10 of v12.1 are removed; the Attack Extension clip is the Bond III beat (N4 a). |
| Riders and auras that need a locked Vibe | 0 | They use Primes, common statuses, shields and stats only. |
| Vibe object cutouts | 30 | One still per Vibe (5.2a), made in the Art Library under `docs/PROP_ART.md`. Replaces the 45 pair bridge props of v12.1 (Tom, v12.2). |

## 6. Build stages (on the built Battle 3, nothing rewritten)

Rules for every stage: the bestiary and every monster number stay as they are (override 1); a test that asserts a fight's length or win rate and moves because the kits changed is recorded in the stage's handoff and only that assertion is loosened; no stage builds, tunes or waits on a clip; Tom is asked for one thing in all five stages, the Stage C mock.

| Stage | Card and build | What it builds | Done when |
|---|---|---|---|
| A | c-v12kits, `v12kits` (parts `v12kitsa` to `v12kitsc`, then `v12kits`) | Part a, structure: slots s3 and s4; the rank table and thresholds (2.1); the unlock order and chapter gates with their three flags (1.2); the save migration (1.5); the renames, slot moves and swaps of section 7 (Pizza King, Greased and Redirected included); Sugar-Cube Pop at Rank 2; the 60 new moves entered with name and sentence and marked `soon:true`. Three more parts write the rules of the new moves: b for Tom, Grace, Rose and Deedee; c for TNB, Nara and Boppy; the last, `v12kits`, for Amy, Justin and Olivia. Fact to expect: until Stage C there is no MINOR tab and no picker, so from chapter 7 the Pocket is that Vibe's S1 and S2 and the one list can reach 9 rows and scroll. | `node tools/b3-sim.js check` has no fails with the checks updated; the migration test passes on six saves; every chapter's story test still runs to its end; no move shows SOON. |
| B | c-v12overpep, `v12overpep` | The `overpep` line of each of the 120 Core Skills, the pill on the scroll, Base Recovery 110, the 75% widening share, the Rose Mode rule. | A rule check per Overpep line; the pill at the six test sizes. |
| C | c-v12ledger, `v12ledger` | The list with the MAIN and MINOR pennants at 7 rows, built with no stop for Tom. Then the Extra Vibes Picker (2 skills, optional second Basic), two stars at Rank 3, the 240 fork paths, the new Casual Mode, the one counter badge. | No scroll at 7 rows on the Duo; a rule check per fork path. Tom checks the finished list at the end of the chain. |
| D | c-v12pins, `v12pins` | Passives on the 13 live signature items, the 7 new items, certain drops and no selling, the win counter from chapter 7, the Pin slot and the Scrapbook page, Rose Mode's Pin. | Chapters 1 to 6 fights give the same numbers as before the stage; a Pin appears after the 4th win. |
| E | c-v12bonds, `v12bonds` | Bond ranks and the fast track, Combo Attack and flavors, the 45 riders and 45 auras, the 135 new titles on screen with the 26 skin ids, flags and lines kept and each recorded line played or skipped by the N1 rule of 5.1, the new pip caps, the combo clip and Vibe object lookup of 5.2a (v12.2: Set-Up, Strike and Attack Extension per hero, 30 Vibe objects, the 45 rows' clip sequences and Bond III auras of 5.3). The seven open calls are settled (0.5): every Super Tag Team hits all foes at 70% (N2), the Attack Extension goes to the Set-Up partner in 12 pairs (N5), beats run 4.0 s Tag Team and 7.0 s to 10.0 s Super Tag Team (N7), the lookups use stand-ins and nothing waits on a clip (N3, N6), no finisher slot is built (N4). | All 45 pairs fire in the Battle Lab at each Bond rank with the stand-ins where a clip is not made yet; the 26 skins keep their ids and flags, and each of their lines plays or is skipped by the N1 rule with the skipped list in the handoff. |
| Later, not carded | | A bestiary v12 and a simulator pass, after the chapter scripts are rewritten. | |

**Chaining (Tom, 2026-12-03: "make B start automatically after A"; then "C goes right into D and then E ... I'll check at the end ... I want it all to connect automatically").** Stage A is started by Tom's paste and stays at high effort, so it cannot be automatic. Stages B, C, D and E have no stop for Tom. Each card is made by the card before it with `auto: true`, lane Claude, model Claude Sonnet 5.5 at medium effort, and `blocks` set so it waits on the previous card: B on c-v12kits, C on B, D on C, E on D. When a card ships, the board job starts the next one by itself (chainstart1 in `tools/board_sync.py`). The chain stops only when a card fails its tests, which the board records as Stuck. Tom checks the finished result on one Milestone card made by Stage E, with the list, the pins and the Bonds to look at. Stage B's route is checked in its own prompt before its card is made, and a later stage whose route is not Sonnet medium is started by hand.

## 7. Ids: the spec against the live data

Facts read from `data/b3-kit-*.js` and `data/b3-tombo-skins.js` on main 048c1e3. An id never changes when a name does.

### 7.1 Vibes, subtitles, Traits and Quirks

| Vibe id | Name | Subtitles | Trait (id) | Quirk A (id) | Quirk B (id) | Renamed from live |
|---|---|---|---|---|---|---|
| `tom_flier` | Frequent Flier | Sky Club Applicant, Diamond Medallion, Delta 360 VIP | Priority Boarding (`priority_boarding`) | Upgrade Certificate (`upgrade_certificate`) | Million-Miler Status (`million_miler_status`) | none |
| `tom_gamer` | Gamer Geek | Button Smasher, Pro Controller Owner, Epic Completionist | Gamer's Intuition (`gamers_intuition`) | Elixir Hoarder (`elixir_hoarder`) | New Game Plus (`new_game_plus`) | none |
| `tom_baker` | Star Baker | Underproofer, Stand-Mixer Pro, Grand Pâtissier | Preheated Oven (`preheated_oven`) | Parchment Lined (`parchment_lined`) | Caramelized Crust (`caramelized_crust`) | none |
| `grace_squishy` | Squishy Collector | NeeDoh Molder, Bao-Bun Collector, Golden Squishy Keeper | Sensory Satisfying (`sensory_satisfying`) | Slow-Rise Memory Foam (`slow_rise_memory_foam`) | Ultra-Rare Limited Edition (`ultra_rare_limited_edition`) | subtitle 2 was Dumpling Squeezer |
| `grace_craft` | Craft Artist | Finger-Paint Dabbler, Serial Bedazzler, Grand Mixed-Media Master | Creative Mess (`creative_mess`) | Permanent Marker (`permanent_marker`) | Double Coat (`double_coat`) | none |
| `grace_stage` | Stage Performer | Back-Row Dancer, Recital Soloist, Spotlight Headliner | Choreographed Momentum (`choreographed_momentum`) | Standing Ovation (`standing_ovation`) | Encore Poise (`encore_poise`) | none |
| `rose_sugar` | Candy Crusher | Just One, Okay Three, Who's Counting | Can't Sit Still (`bouncy_physics`) | Sticky Fingers (`twin_lamb_relay`) | Sugar Zoomies (`its_our_longboard_now`) | none |
| `rose_cozy` | Lamby Lover | Blanket Burrito, Fort Architect, Keeper of the Two Lambies | Well-Loved Original (`well_loved_original`) | Mint-Condition Backup (`mint_condition_backup`) | Emergency Stuffy Swap (`emergency_stuffy_swap`) | none |
| `rose_prank` | Prankster | Giggle Bug, Twin-Lamb Trickster, Playground Legend | Too Loud for Secrets (`too_loud_for_secrets`) | Nana's Card Trick (`nanas_card_trick`) | Upside-Down Pilot Wings (`upside_down_pilot_wings`) | subtitle 3 was Master of Mischief |
| `deedee_nurse` | Registered Nut | Band-Aid Dispenser, Forty-Year Floor Nurse, Matron of Moon & Back | Forty Years a Nurse (`forty_years_a_nurse`) | First-Ring Pickup (`first_ring_pickup`) | "Warm Beats Cold" (`warm_beats_cold`) | none |
| `deedee_neat` | Neat Freak | Crumb Spotter, Bleach Marshal, Supreme Suds Terminator | Spotless Floor (`spotless_floor`) | Car-Crumb Vacuum (`car_crumb_vacuum`) | Spit Shine (`spit_shine`) | subtitle 2 was Mop Marshal; subtitle 3 was Supreme Dust Terminator |
| `deedee_cook` | Home Cook | Muffin-Tin Baker, Sunday-Roast Pro, Holiday Feast Matriarch | "Did You Eat?" (`did_you_eat`) | Tupperware Send-Off (`tupperware_send_off`) | "Everything Gives Me Gas" (`everything_gives_me_gas`) | none |
| `tnb_potter` | Ceramicist | Pinch-Pot Dabbler, Spring-Street Wheel Thrower, Master of Kintsugi | Wet Clay to Stoneware (`wet_clay_to_stoneware`) | Coaster Policy (`coaster_policy`) | Kintsugi Gold Seam (`kintsugi_gold_seam`) | none |
| `tnb_boarder` | Longboarder | Sidewalk Pusher, Baxter-Hill Bomber, Car-Free Street Legend | Carving Momentum (`carving_momentum`) | TAP-Card Transfer (`tap_card_transfer`) | No Car, No Tickets (`no_car_no_tickets`) | none |
| `tnb_scream` | Pizza King | Has a Coupon, Has a Guy, Has a Reservation | "Never Met a Bad Slice" (`dont_look_behind_you`) | Late-Night Box Stack (`forty_seven_rewatches`) | Save Me a Corner Piece (`sequel_hook`) | Vibe was Scream King; subtitle 1 was Popcorn Tosser; subtitle 2 was Slasher Scholar; subtitle 3 was Untouchable Final Boy; Trait was "Don't Look Behind You"; Quirk was Forty-Seven Rewatches; Quirk was Sequel Hook |
| `nara_pup` | Attached Pup | Porch-Step Waiter, Vacuum Survivor, Stage-Five Clinger | Nervous Vibrations (`nervous_vibrations`) | "Where Are You Going?!" (`where_are_you_going`) | Pressed Against Your Shins (`pressed_against_your_shins`) | none |
| `nara_guard` | Guard Dog | Window Tree-Growler, Porch Patrol Officer, Alpha Block Guardian | Locked On the Gold Ball (`locked_on_the_gold_ball`) | Sandbox Clue Digger (`sandbox_clue_digger`) | Forty-Pound Counterweight (`forty_pound_counterweight`) | none |
| `nara_princess` | Picky Princess | Bowl Snubber, Plate Bandit, Forbidden Couch Royalty | High Standards (`high_standards_trait`) | Belly-Rub Tax (`belly_rub_tax`) | Allowed on the Couch (`allowed_on_the_couch`) | none |
| `boppy_dep` | The Dep | Sofa Sentry, Rikers Lineup Boss, Immovable Gold Warden | Boppy Speed (`boppy_speed`) | "Gold Like My Teeth" (`gold_like_my_teeth`) | "The Mailbox Moved" (`the_mailbox_moved`) | none |
| `boppy_pepper` | Pepper Boss | Garden Nibbler, 1989 Pickle Keeper, Five-Alarm Iron Gut | "My Stomach Is Doing Something" (`my_stomach`) | "The Hose Flinched" (`the_hose_flinched`) | No Reach for Water (`no_reach_for_water`) | none |
| `boppy_angler` | Boat Angler | Deckhand Fibber, Long Island Sound Skipper, Admiral of the Big One | "It Was THIS Big!" (`it_was_this_big`) | 2006 Lucky Boat Lure (`lucky_boat_lure_2006`) | Star in Grace's Key (`star_in_graces_key`) | none |
| `amy_classroom` | Classroom Boss | Recess Monitor, Four-Tab Planner, Teacher of the Year | "Check the Schedule" (`counting_to_three`) | "Good Try" Margin Note (`good_try_margin_note`) | Never Late Once (`never_late_once`) | Trait was “I'm Counting to Three” |
| `amy_fitness` | Fitness Queen | Living-Room Lunger, Home-Gym Regular, Undefeated HIIT Icon | Workout Streak (`workout_streak`) | "Walk It Off, Hydrate" (`walk_it_off_hydrate`) | Active Recovery (`active_recovery`) | none |
| `amy_super` | SuperMom | Double-Cold-Brew Driver, Ford Explorer Captain, Unstoppable Mama | Eyes in the Back of Her Head (`eyes_in_back_of_her_head`) | Emergency Purse Tissue (`emergency_purse_tissue`) | The Rivituso Rule (`the_rivituso_rule`) | none |
| `justin_basement` | Basement Boss | Stud Finder, Drywall Pro, Master Gut-Renovator | Load-Bearing Swing (`load_bearing_swing`) | Measure Twice, Cut Once (`measure_twice_cut_once`) | Store-Bought Bread Peace Offering (`store_bought_bread_peace_offering`) | none |
| `justin_wire` | Live Wire | Flashlight Holder, Copper-Banner Pro, High-Voltage Grid Wizard | Live Circuit (`live_circuit`) | Rubber-Soled Workboots (`rubber_soled_workboots`) | Rare Heart-Emoji Text (`rare_heart_emoji_text`) | none |
| `justin_ref` | Armchair Ref | Couch Heckler, Replay Judge, Hall-of-Fame Whistleblower | "ARE YOU BLIND, REF?!" (`are_you_blind_ref`) | Home-Field Advantage (`home_field_advantage`) | "Unmailed Invitations" (`unmailed_invitations`) | none |
| `olivia_news` | News Anchor | Curbside Reporter, Live Fact-Checker, Prime-Time Broadcast Queen | On The Record (`on_the_record`) | Inverted Pyramid (`inverted_pyramid`) | Investigative Scoop (`investigative_scoop`) | none |
| `olivia_mom` | Working Mom | One-Handed Emailer, Double-Stroller General, CEO of Bedtime | Multitasking Pro (`multitasking_pro`) | Nap-Window Efficiency (`nap_window_efficiency`) | Childproofed Locks (`childproofed_locks`) | none |
| `olivia_rope` | Rope Champ | Rusty Champ, Double-Under Machine, Undisputed Freestyle Legend | Unbroken Rhythm (`unbroken_rhythm`) | Muscle Memory (`muscle_memory`) | Trophy-Shelf Ego (`trophy_shelf_ego`) | none |

### 7.2 The 180 moves

120 are live (same id; 15 of them renamed), 60 are NEW and get the id shown. Live slots are basic, s1, s2, cap; "slot s2 to s4" means Stage A moves the row. The two Swapped pairs (Controller Toss and Cartridge Blow; Jazz-Hands Cartwheel and Five-Six-Seven-Eight!) keep their ids and flavors and trade slot, cost, tier and rule.

| Vibe | Slot | Move | Id | Against the live data |
|---|---|---|---|---|
| Frequent Flier | basic | Lounge Pass Flex | `lounge_pass_flex` | unchanged |
| Frequent Flier | s1 | Zone One Blockade | `zone_one_blockade` | unchanged |
| Frequent Flier | s2 | Overweight Bag Bash | `overhead_bin_bag_bash` | NEW |
| Frequent Flier | s3 | Suite Door Slide | `suite_door_slide` | slot s2 to s3 |
| Frequent Flier | s4 | Gate-Podium Mic Change | `gate_podium_mic_change` | NEW |
| Frequent Flier | cap | Million-Miler Widebody Flyover | `tarmac_porsche_transfer` | renamed from Tarmac Porsche Transfer |
| Gamer Geek | basic | Controller Toss | `controller_toss` | slot s1 to basic; swaps rule with its partner row |
| Gamer Geek | s1 | Cartridge Blow | `cartridge_blow` | slot basic to s1; swaps rule with its partner row |
| Gamer Geek | s2 | Strategy-Guide Bookmark | `strategy_guide_bookmark` | NEW |
| Gamer Geek | s3 | Four-Player Couch Co-Op | `four_player_couch_co_op` | NEW |
| Gamer Geek | s4 | "Hold On, It's Paused!" | `winged_shell_lock_on` | renamed from Winged Shell Lock-On; slot s2 to s4 |
| Gamer Geek | cap | Konami Code | `konami_code` | unchanged |
| Star Baker | basic | Starter Splash | `starter_splash` | unchanged |
| Star Baker | s1 | Sheet-Pan Bribe | `sheet_pan_bribe` | unchanged |
| Star Baker | s2 | Proofing-Drawer Warmth | `proofing_drawer_warmth` | NEW |
| Star Baker | s3 | Pastry-Torch Creme Brulee | `pastry_torch_creme_brulee` | NEW |
| Star Baker | s4 | Five-Hundred-Degree Boule | `five_hundred_degree_boule` | slot s2 to s4 |
| Star Baker | cap | Three-Tier Showstopper Cake | `three_tier_showstopper` | unchanged |
| Squishy Collector | basic | Bao-Bun Squishy Pop | `soup_dumpling_squeeze` | renamed from Soup-Dumpling Squeeze |
| Squishy Collector | s1 | NeeDoh Stretch Pass | `needoh_stretch_pass` | unchanged |
| Squishy Collector | s2 | Sparkle-Gel Mochi Bounce | `sparkle_gel_mochi_bounce` | NEW |
| Squishy Collector | s3 | Crunchy Sugar-Cube Pop | `crunchy_sugar_cube_pop` | slot s2 to s3 |
| Squishy Collector | s4 | Mystery Blind-Box Unbox | `mystery_blind_box_unbox` | NEW |
| Squishy Collector | cap | Ultra-Rare Golden Squishy Share | `colossal_diamond_gold_dumpling` | renamed from Colossal Diamond-Gold Dumpling |
| Craft Artist | basic | Glitter-Brush Flick | `glitter_brush_flick` | unchanged |
| Craft Artist | s1 | Safety-Scissor Trim | `safety_scissor_trim` | NEW |
| Craft Artist | s2 | Open-String Violin Screech | `open_string_violin_screech` | slot s1 to s2 |
| Craft Artist | s3 | Sticker-Book Collage Bomb | `sticker_book_collage_bomb` | NEW |
| Craft Artist | s4 | Bedazzle-Gun Glue Trap | `bedazzle_gun_glue_trap` | slot s2 to s4 |
| Craft Artist | cap | Masterpiece Portrait Makeover | `masterpiece_portrait_makeover` | unchanged |
| Stage Performer | basic | Jazz-Hands Cartwheel | `jazz_hands_cartwheel` | slot s1 to basic; swaps rule with its partner row |
| Stage Performer | s1 | Five-Six-Seven-Eight! | `five_six_seven_eight` | slot basic to s1; swaps rule with its partner row |
| Stage Performer | s2 | Hip-Hop Isolation Pop | `hip_hop_isolation_pop` | NEW |
| Stage Performer | s3 | Showstopper Ringmaster Belt | `showstopper_ringmaster_belt` | NEW |
| Stage Performer | s4 | Good-Scrunchie Pirouette | `good_scrunchie_pirouette` | slot s2 to s4 |
| Stage Performer | cap | Triple-Threat Encore Finale | `grand_jete_spotlight_finale` | renamed from Grand Jeté Spotlight Finale |
| Candy Crusher | basic | Lollipop Whack | `lamb_tuck_ankle_tackle` | unchanged |
| Candy Crusher | s1 | Giant Bubble-Gum POP! | `giant_bubble_gum_pop` | NEW |
| Candy Crusher | s2 | Nerds Toss | `the_floor_is_lava` | slot s1 to s2 |
| Candy Crusher | s3 | Piping-Hot Cocoa Splash | `piping_hot_cocoa_splash` | NEW |
| Candy Crusher | s4 | Chocolate Sharesies | `giddyup_tata_launch` | slot s2 to s4 |
| Candy Crusher | cap | Ice Cream Fling | `double_lamby_return_cart_blitz` | unchanged |
| Lamby Lover | basic | Lamby Bop | `pocket_pretzel_and_pat` | unchanged |
| Lamby Lover | s1 | Lamby Launch | `tattered_lamby_boomerang` | unchanged |
| Lamby Lover | s2 | Backup-Lamby Snuggle Tuck | `backup_lamby_snuggle_tuck` | NEW |
| Lamby Lover | s3 | The Floor Is Lava! | `lamby_floor_is_lava` | NEW |
| Lamby Lover | s4 | Fort Lamby | `sofa_cushion_citadel` | slot s2 to s4 |
| Lamby Lover | cap | Lamby Group Hug | `kingdom_of_ten_thousand_blankets` | unchanged |
| Prankster | basic | Sneaky Nose Boop | `sneaky_nose_boop` | unchanged |
| Prankster | s1 | Supersonic Raspberry | `supersonic_raspberry` | unchanged |
| Prankster | s2 | Nana's Joy-Buzzer High-Five | `nanas_joy_buzzer_high_five` | NEW |
| Prankster | s3 | Rubber-Snake Toss | `rubber_snake_toss` | NEW |
| Prankster | s4 | Backup-Lamby Bait & Switch | `backup_lamby_bait_and_switch` | slot s2 to s4 |
| Prankster | cap | Mega Whoopee-Cushion Trap | `mega_whoopee_cushion_trap` | unchanged |
| Registered Nut | basic | "Little Pinch!" Syringe Poke | `little_pinch_syringe_poke` | unchanged |
| Registered Nut | s1 | Deedee Makes It Better | `deedee_makes_it_better` | unchanged |
| Registered Nut | s2 | Alcohol-Swab Wipe | `alcohol_swab_wipe` | NEW |
| Registered Nut | s3 | Cherry-Cup Liquid Medicine | `cherry_cup_liquid_medicine` | NEW |
| Registered Nut | s4 | Warm-Blanket Triage Ward | `bring_a_jacket_ward` | renamed from "Bring a Jacket!" Ward; slot s2 to s4 |
| Registered Nut | cap | To the Moon & Back | `to_the_moon_and_back` | unchanged |
| Neat Freak | basic | Windex Spritz | `windex_spritz` | unchanged |
| Neat Freak | s1 | Twisted-Towel Laundry Snap | `twisted_towel_laundry_snap` | NEW |
| Neat Freak | s2 | Wet-Floor Hazard | `wet_floor_hazard` | slot s1 to s2 |
| Neat Freak | s3 | Toilet-Brush Bleach Blitz | `toilet_brush_bleach_blitz` | NEW |
| Neat Freak | s4 | "Lift Your Feet!" Vacuum Ram | `hand_me_my_glasses_scrub` | renamed from "Hand Me My Glasses" Scrub; slot s2 to s4 |
| Neat Freak | cap | Power-Washer Suds Tsunami | `fifty_year_dust_tsunami` | renamed from Fifty-Year Dust Tsunami |
| Home Cook | basic | Wooden-Spoon Taste Test | `wooden_spoon_taste_test` | unchanged |
| Home Cook | s1 | Tupperware Leftover Pack | `tupperware_leftover_pack` | NEW |
| Home Cook | s2 | Warm Apple Muffins | `warm_apple_muffins` | slot s1 to s2 |
| Home Cook | s3 | Wine O'Clock Pour | `wine_o_clock_pour` | slot s2 to s3 |
| Home Cook | s4 | Broiled-Until-Certain Salmon | `broiled_until_certain_salmon` | NEW |
| Home Cook | cap | Full-House Sunday Dinner | `full_house_sunday_dinner` | unchanged |
| Ceramicist | basic | Wheel-Thrown Lump | `wheel_thrown_lump` | unchanged |
| Ceramicist | s1 | Bisque-Shard Sling | `bisque_shard_sling` | NEW |
| Ceramicist | s2 | Center the Bowl | `center_the_bowl` | slot s1 to s2 |
| Ceramicist | s3 | Stoneware Slip Splash | `stoneware_slip_splash` | NEW |
| Ceramicist | s4 | Three-AM Kiln Firing | `three_am_kiln_firing` | slot s2 to s4 |
| Ceramicist | cap | Colossal Speckled-Clay Planter | `grand_amphora_masterpiece` | renamed from Grand Amphora Masterpiece |
| Longboarder | basic | Longboard Push & Carve | `longboard_push_and_carve` | unchanged |
| Longboarder | s1 | E-Bike Tag-Along | `e_bike_tag_along` | unchanged |
| Longboarder | s2 | Metro TAP-Card Hop | `metro_tap_card_hop` | NEW |
| Longboarder | s3 | Crosswalk Kickturn Spray | `crosswalk_kickturn_spray` | NEW |
| Longboarder | s4 | Waymo Tailgate Rescue | `waymo_tailgate_rescue` | slot s2 to s4 |
| Longboarder | cap | Baxter Hill Longboard Express | `baxter_hill_longboard_express` | unchanged |
| Pizza King | basic | Fridge-Light Cold Slice | `flashlight_under_chin` | renamed from Flashlight Under Chin |
| Pizza King | s1 | You Gotta Fold It | `flying_popcorn_jump_scare` | renamed from Flying Popcorn Jump-Scare |
| Pizza King | s2 | Pizza-Wheel Slice Cut | `pizza_wheel_slice_cut` | NEW |
| Pizza King | s3 | Chicago Cheese Pull | `dont_go_in_the_basement` | renamed from "Don’t Go In The Basement!"; slot s2 to s3 |
| Pizza King | s4 | Brick-Oven Peel Toss | `brick_oven_peel_toss` | NEW |
| Pizza King | cap | Compliments of the Chef | `act_three_mask_reveal` | renamed from Act-Three Mask Reveal |
| Attached Pup | basic | Startled Water-Bowl Flip | `startled_water_bowl_flip` | unchanged |
| Attached Pup | s1 | Clingy Shin-Lean | `clingy_shin_lean` | NEW |
| Attached Pup | s2 | Jittery Shake-It-Off | `jittery_shake_it_off` | slot s1 to s2 |
| Attached Pup | s3 | Vacuum-Cleaner Bolt! | `vacuum_cleaner_bolt` | slot s2 to s3 |
| Attached Pup | s4 | Doorbell Panic Bark | `doorbell_panic_bark` | NEW |
| Attached Pup | cap | "Don't Leave Me!" Meltdown | `dont_leave_me_meltdown` | unchanged |
| Guard Dog | basic | Grip-Chicken Snap | `grip_chicken_snap` | unchanged |
| Guard Dog | s1 | Backyard Squirrel Lunge | `backyard_squirrel_lunge` | NEW |
| Guard Dog | s2 | Relentless Tug-of-War | `relentless_tug_of_war` | slot s1 to s2 |
| Guard Dog | s3 | "No Take, Only Throw!" | `no_take_only_throw` | slot s2 to s3 |
| Guard Dog | s4 | Porch-Rail Perimeter Bark | `porch_rail_perimeter_bark` | NEW |
| Guard Dog | cap | Stunt-Double Squirrel Intercept | `stunt_double_squirrel_intercept` | unchanged |
| Picky Princess | basic | Unimpressed Sniff | `unimpressed_sniff` | unchanged |
| Picky Princess | s1 | Floor-Kibble Nose Shove | `floor_kibble_nose_shove` | NEW |
| Picky Princess | s2 | Weaponized Puppy Eyes | `weaponized_puppy_eyes` | slot s1 to s2 |
| Picky Princess | s3 | "Only Off Your Plate" | `only_off_your_plate` | slot s2 to s3 |
| Picky Princess | s4 | Velvet-Cushion Claim | `velvet_cushion_claim` | NEW |
| Picky Princess | cap | Eighth-Chair Pie-Crust Decree | `eighth_chair_pie_crust_decree` | unchanged |
| The Dep | basic | Warden's Nightstick Rap | `wardens_nightstick_rap` | unchanged |
| The Dep | s1 | Brass-Keyring Jingle | `brass_keyring_jingle` | NEW |
| The Dep | s2 | "Nobody Gets Past Me!" | `nobody_gets_past_me` | slot s1 to s2 |
| The Dep | s3 | Cellblock Roll-Call Whistle | `cellblock_roll_call_whistle` | NEW |
| The Dep | s4 | 1970 Cross-Country Story | `cross_country_story_1970` | slot s2 to s4 |
| The Dep | cap | Warden's Iron Gate | `wardens_iron_gate` | unchanged |
| Pepper Boss | basic | Seeds of Trouble | `seeds_of_trouble` | unchanged |
| Pepper Boss | s1 | "It's Nothing, It's Fine" Chomp | `its_nothing_its_fine_chomp` | unchanged |
| Pepper Boss | s2 | Crushed-Flake Finger Flick | `crushed_flake_finger_flick` | NEW |
| Pepper Boss | s3 | 1989 Pickle-Jar Bomb | `pickle_jar_bomb_1989` | slot s2 to s3 |
| Pepper Boss | s4 | Back-Porch Scoville Dare | `back_porch_scoville_dare` | NEW |
| Pepper Boss | cap | The Ghost One That Looks Back | `the_ghost_one_that_looks_back` | unchanged |
| Boat Angler | basic | Choppy-Water Cast | `choppy_water_cast` | unchanged |
| Boat Angler | s1 | Lead-Sinker Boat Slam | `lead_sinker_boat_slam` | unchanged |
| Boat Angler | s2 | Chum-Bucket Wake Splash | `chum_bucket_wake_splash` | NEW |
| Boat Angler | s3 | Trophy Striper Haul | `trophy_striper_haul` | slot s2 to s3 |
| Boat Angler | s4 | Twin-Throttle Sound Swell | `twin_throttle_sound_swell` | NEW |
| Boat Angler | cap | Long Island Sound Leviathan | `long_island_sound_leviathan` | unchanged |
| Classroom Boss | basic | "Eyes on Me" Clap | `eyes_on_me_clap` | unchanged |
| Classroom Boss | s1 | Green-Pen Checkmark | `green_pen_checkmark` | NEW |
| Classroom Boss | s2 | Four-Tab Binder | `four_tab_binder` | slot s1 to s2 |
| Classroom Boss | s3 | Morning-Meeting Circle | `morning_meeting_circle` | NEW |
| Classroom Boss | s4 | Gold-Star Sticker | `gold_star_sticker` | slot s2 to s4 |
| Classroom Boss | cap | Classroom Lights-Out Reset | `classroom_lights_out_reset` | unchanged |
| Fitness Queen | basic | Kettlebell Swing | `kettlebell_swing` | unchanged |
| Fitness Queen | s1 | Burpee Blitz | `burpee_blitz` | unchanged |
| Fitness Queen | s2 | Resistance-Band Snap | `resistance_band_snap` | NEW |
| Fitness Queen | s3 | Medicine-Ball Slam Circuit | `medicine_ball_slam_circuit` | NEW |
| Fitness Queen | s4 | Pace-Partner Run | `pace_partner_run` | slot s2 to s4 |
| Fitness Queen | cap | Follow-Along Finale Burnout | `follow_along_finale_burnout` | unchanged |
| SuperMom | basic | Backup Iced Coffee | `backup_iced_coffee` | unchanged |
| SuperMom | s1 | Mom-Arm Seatbelt Stop | `mom_arm_seatbelt_stop` | unchanged |
| SuperMom | s2 | Third-Row Carpool Swap | `third_row_carpool_swap` | NEW |
| SuperMom | s3 | Purse-Wipe & Stern Look | `purse_wipe_stern_look` | NEW |
| SuperMom | s4 | Dairy-Free Snack Pack | `dairy_free_snack_pack` | slot s2 to s4 |
| SuperMom | cap | Act-One "Inside Voice" Belt | `act_one_inside_voice_belt` | unchanged |
| Basement Boss | basic | Stud-Finder Beep & Knock | `stud_finder_beep_and_knock` | unchanged |
| Basement Boss | s1 | Laser-Level Chalk Snap | `laser_level_chalk_snap` | NEW |
| Basement Boss | s2 | Demo-Day Prybar | `demo_day_prybar` | slot s1 to s2 |
| Basement Boss | s3 | Shop-Vac Sawdust Blast | `shop_vac_sawdust_blast` | NEW |
| Basement Boss | s4 | Hang Fresh Drywall | `hang_fresh_drywall` | slot s2 to s4 |
| Basement Boss | cap | Dropped-Screw Toolbox Punt | `dropped_screw_toolbox_punt` | unchanged |
| Live Wire | basic | Voltage-Tester Poke | `voltage_tester_poke` | unchanged |
| Live Wire | s1 | Zip-Tie Cable Bundle | `zip_tie_cable_bundle` | NEW |
| Live Wire | s2 | "Don't Touch the Copper!" Banner | `dont_touch_the_copper_banner` | slot s1 to s2 |
| Live Wire | s3 | Work-Lamp Floodlight Sweep | `work_lamp_floodlight_sweep` | NEW |
| Live Wire | s4 | Main Breaker Flip | `main_breaker_flip` | slot s2 to s4 |
| Live Wire | cap | Flashlight Block Rewire | `flashlight_block_rewire` | unchanged |
| Armchair Ref | basic | Couch-Side Boo! | `couch_side_boo` | unchanged |
| Armchair Ref | s1 | Flag on the Play! | `flag_on_the_play` | unchanged |
| Armchair Ref | s2 | Two-Minute Warning Whistle | `two_minute_warning_whistle` | NEW |
| Armchair Ref | s3 | Bleacher Heckle Wave | `bleacher_heckle_wave` | NEW |
| Armchair Ref | s4 | Giant Dad-Sneeze | `giant_dad_sneeze` | slot s2 to s4 |
| Armchair Ref | cap | Stubbed-Toe Halftime Roar | `jumbotron_instant_replay` | renamed from Jumbotron Instant Replay |
| News Anchor | basic | Hot-Mic Question | `hot_mic_question` | unchanged |
| News Anchor | s1 | On-The-Record Quote | `on_the_record_quote` | NEW |
| News Anchor | s2 | Camera-Crew Spotlight | `camera_crew_spotlight` | slot s1 to s2 |
| News Anchor | s3 | "Is This Real?" Fact-Check | `is_this_real_fact_check` | slot s2 to s3 |
| News Anchor | s4 | Teleprompter Speed-Read | `teleprompter_speed_read` | NEW |
| News Anchor | cap | LivNews Breaking Exclusive | `livnews_breaking_exclusive` | unchanged |
| Working Mom | basic | Baby-Wipe Swipe | `baby_wipe_swipe` | unchanged |
| Working Mom | s1 | Color-Coded Calendar Block | `color_coded_calendar_block` | NEW |
| Working Mom | s2 | Diaper-Bag Snack Drop | `diaper_bag_snack_drop` | slot s1 to s2 |
| Working Mom | s3 | "Lachlan, NO!" Tackle | `lachlan_no_tackle` | NEW |
| Working Mom | s4 | Organic Juice-Box Bomb | `cool_mist_humidifier` | renamed from Cool-Mist Humidifier; slot s2 to s4 |
| Working Mom | cap | "Michael, Grab the Kids!" | `michael_grab_the_kids` | unchanged |
| Rope Champ | basic | Rusty Speed-Rope Snap | `rusty_speed_rope_snap` | unchanged |
| Rope Champ | s1 | "Better Than Bobby!" Hype | `better_than_bobby_hype` | slot s2 to s1 |
| Rope Champ | s2 | Criss-Cross Double-Under | `criss_cross_double_under` | slot s1 to s2 |
| Rope Champ | s3 | Jump-Rope Tripwire Sweep | `jump_rope_tripwire_sweep` | NEW |
| Rope Champ | s4 | Dutch-Rope Relay Pass | `dutch_rope_relay_pass` | NEW |
| Rope Champ | cap | Regional Championship Freestyle | `regional_championship_freestyle` | unchanged |

### 7.3 Statuses renamed

| Live id | Live name | Name now |
|---|---|---|
| `spooked` | Spooked | Greased |
| `detention` | Detention | Redirected |

### 7.4 The 26 recorded Tombo skins

N1 b (Tom 12-04): the ids, story flags and lines below stay in the data; the recorded names no longer show on screen, the 5.3 titles do, and each line plays or is skipped by the rule in 5.1.

| Live skin id | Recorded name | Pair in 5.3 | Shows as |
|---|---|---|---|
| `grace1` | Squishy Delivery | Tom & Grace (01) | Bond I |
| `grace2` | Uncle Spotter Toss | Tom & Grace (01) | Bond II |
| `grace3` | The Golden Dumpling Wish | Tom & Grace (01) | Bond III |
| `ff4` | The Extra Place | Tom & Grace (01) | rank 4, over Bond III |
| `rose1` | Double-Decker Airplane | Tom & Rose (02) | Bond I |
| `rose2` | Seat 1A Stowaway | Tom & Rose (02) | Bond II |
| `rose3` | Headphones in the Dark | Tom & Rose (02) | Bond III |
| `deedee1` | Wine and Gossip | Tom & Deedee (03) | Bond I |
| `deedee2` | Pick the Rhubarb | Tom & Deedee (03) | Bond II |
| `deedee3` | Tom Cooks for Mom | Tom & Deedee (03) | Bond III |
| `boppy1` | You Hold the Net | Tom & Boppy (04) | Bond I |
| `boppy2` | Nobody Gets Past Us | Tom & Boppy (04) | Bond II |
| `boppy3` | Garden Lesson | Tom & Boppy (04) | Bond III |
| `tnb1` | Popcorn Jump | Tom & TNB (05) | Bond I |
| `tnb2` | Red Line Transfer | Tom & TNB (05) | Bond II |
| `tnb3` | Cone Six Across the Miles | Tom & TNB (05) | Bond III |
| `nara1` | Sit. Paw. Treat. | Tom & Nara (06) | Bond I |
| `nara2` | Tug of War | Tom & Nara (06) | Bond II |
| `nara3` | Cuddle | Tom & Nara (06) | Bond III |
| `amy1` | I Called It! | Tom & Amy (07) | Bond I |
| `amy2` | Ymamot Creation | Tom & Amy (07) | Bond II |
| `amy3` | Knock It Off! | Tom & Amy (07) | Bond III |
| `ff1` | Sleepover at Tom's | Rose & TNB (20) | Bond III |
| `ff2` | Run With Us, Mommy! | Rose & Amy (22) | Bond III |
| `ff3` | Fifty-One Years & Counting | Deedee & Boppy (25) | Bond III |
| `wish` | Birthday Wish | Tom & Rose (02), Tom & Grace (01) | rank 4, bonus chapter |

### 7.5 Renamed by Tom (2026-12-03)

Tom: "I decided to change Double Team to Tag Team and Family Ruckus to Super Tag Team." Rule for every stage: change the names a player sees (menus, banners, the Battle Guide, the Lab, the spec's own words, the 45-pair table's headings), and keep every id and key (`ruckus`, `family_ruckus`, and any code or save field that holds them) so saves and data keep working. Where a live string is shown, it changes in the same stage that builds the thing it names. Stage A part b is already running and was not told, so the rename is for Stage A's final part, with Stage E checking the 45-pair table and every Bond line that names either move.

| Old name | New name | Keep id |
|---|---|---|
| Double Team | Tag Team | yes |
| Family Ruckus | Super Tag Team | yes |

### 7.6 Renamed by Tom (2026-12-04)

Tom (12-04 10:49): "rename it Extra Vibes Picker". The screen where the player picks the 2 Core Skills (and the optional second Basic) of the Pocket Vibe is called Extra Vibes Picker everywhere a player sees it (the screen title, buttons, the Battle Guide, the Lab, help text). Stage C builds it under that name. Ids, save fields and code names keep their working names (`pocket`, `pocket2`), as in 7.5. The Pocket Vibe itself still shows as MINOR in the list; only the picker is renamed.

| Old name | New name | Keep id |
|---|---|---|
| Pocket picker | Extra Vibes Picker | yes |

## 8. Old names still used by bestiary v11 and older notes

The bestiary is not edited (override 1). Read an old name as the new one.

| Name in bestiary v11 and older notes | Name now |
|---|---|
| Scream King | Pizza King |
| "Don't Look Behind You" | "Never Met a Bad Slice" |
| Forty-Seven Rewatches | Late-Night Box Stack |
| Sequel Hook | Save Me a Corner Piece |
| "I'm Counting to Three" | "Check the Schedule" |
| Tarmac Porsche Transfer | Million-Miler Widebody Flyover |
| Winged Shell Lock-On | "Hold On, It's Paused!" |
| Soup-Dumpling Squeeze | Bao-Bun Squishy Pop |
| Colossal Diamond-Gold Dumpling | Ultra-Rare Golden Squishy Share |
| Grand Jeté Spotlight Finale | Triple-Threat Encore Finale |
| "Bring a Jacket!" Ward | Warm-Blanket Triage Ward |
| "Hand Me My Glasses" Scrub | "Lift Your Feet!" Vacuum Ram |
| Fifty-Year Dust Tsunami | Power-Washer Suds Tsunami |
| Grand Amphora Masterpiece | Colossal Speckled-Clay Planter |
| Flashlight Under Chin | Fridge-Light Cold Slice |
| Flying Popcorn Jump-Scare | You Gotta Fold It |
| "Don't Go In The Basement!" | Chicago Cheese Pull |
| Act-Three Mask Reveal | Compliments of the Chef |
| Jumbotron Instant Replay | Stubbed-Toe Halftime Roar |
| Cool-Mist Humidifier | Organic Juice-Box Bomb |
| Sugar Rush | Candy Crusher |
| Cozy Rosie | Lamby Lover |
| Spooked (status) | Greased |
| Detention (status) | Redirected |
| Keepsake (v12 passive item) | Pin; "Keepsake" means the gold story coins |
