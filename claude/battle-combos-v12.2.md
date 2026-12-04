# THE ADVENTURES OF TOM: JRPG BATTLE SYSTEM & ROSTER SPEC (v12.1 REVISED SPECIFICATION)

Revised master specification for **Battle 3 (`v12.1`)** in *The Adventures of Tom* (`trivituso81/adventures-of-tom`), integrating valid repo/engine alignments from the `v12` assessment while enforcing explicit Producer design overrides and deferrals.

> **Authoritative Scope, Overrides & Precedence Rules (`v12.1`):**
>
> 1. **Systemic Rules Win:** Where an individual kit line in Section 4 or pair combo line in Section 5 conflicts with Sections 1 through 3, **Sections 1 through 3 win**.
>
> 2. **Bestiary Explicitly Deferred (Pushback on Assessment A2):** All enemy HP/Attack rebalancing and per-stage Bestiary simulation passes are **intentionally deferred** until *after* the upcoming story and chapter script rewrite finishes. Do **not** edit `bestiary-v11.md` or hold up `v12.1` engine stages on v11 boss tuning; keep Deedee on `Registered Nut` in `Ch. 1-4` so the locked-1-Vibe Long Island squad has a real healer (`Neat Freak`'s 3 finished clips go live untouched at `Ch. 5`).
>
> 3. **Producer Kit Overrides Supersede Old Workshops (Pushback on Assessment A5 Pizza Note):** All 28 Producer-approved Dec 3 ability updates - **explicitly including TNB's 6-move `Pizza King` kit** (`Fridge-Light Cold Slice`, `You Gotta Fold It`, `Pizza-Wheel Slice Cut`, `Chicago Cheese Pull`, `Brick-Oven Peel Toss`, `Compliments of the Chef`, superseding card `c-pizzaworkshop` with handheld-only prop framing) - are locked canon alongside live approved `Candy Crusher` Trait/Quirks in `data/b3-kit-rose.js` and clean-slate single-theme Bond 1-3 pair combos.
>
> 4. **Unchanging Character Clips + Swappable Equipped Vibe Objects (Pushback on Assessment A4):** Each hero uses 3 prop-free combo clips (`Set-Up`, `Strike`, `Bond-3 Attack Extension` = `30` clips, plus `#02 Tom & Rose`'s `2` combined Shoulder-Ride clips = `32` total), while the Battle 3 Canvas dynamically spawns the `30` static Colored-Pencil Vibe Object PNGs (`1` per Vibe) matching each partner's equipped Main Vibe.
>
> 5. **Engine Chapter Gates + Script-Rewrite Story Hooks (Pushback on Assessment A8 Silent Unlocks):** Engine code gates Vibe 2 (`Ch. 5`), Pocket/Scrapbook (`Ch. 7`), and Vibe 3 (`Ch. 12`) strictly by chapter/flag with zero unbuilt cutscene dependencies, while flagging those `3` party-wide milestones as explicit narrative beats for the upcoming script rewrite.

## 0. Change Log (`v12.0` -> `v12.1` Adopted Repo Fixes & Producer Pushbacks)

| \# | Assessment Point | `v12.1` Decision (Adopted vs. Pushback) | 
| ----- | ----- | ----- | 
| **A1** | No staged path or save migration from built `v11` | **Adopted:** Rewritten as **5 incremental engine stages** (`Stage A -> E`, Section 6) on top of built Battle 3 with a clean **Save Migration Spec** (`Section 1.5`). | 
| **A2** | Bestiary balance drift + LA `Ch. 2/4` lacked Rank-1 offense | **Split (Pushback + Fix):** **Deferred all Bestiary/simulator work** until post-script rewrite; **adopted** upgrading TNB `Ceramicist` **Skill 1 (R1)** to offensive+mend `Bisque-Shard Sling` so 3-hero LA chapters have immediate Rank-1 damage. | 
| **A3** | Early boss answers moved (`Crunchy Sugar-Cube Pop` & `Neat Freak`) | **Split (Fix + Pushback):** **Adopted** moving Grace's `Crunchy Sugar-Cube Pop` back to **Rank 2 (`60 VP`, `Ch. 1`, `Skill 3`)**; **kept** Deedee on `Registered Nut` in `Ch. 1-4` for LI party healing (`Neat Freak` clips go live in `Ch. 5`). | 
| **A4** | Grey `#808080` specs, `left/right` words, 1-clip Capstones, 156 videos | **Split (Fix + Pushback):** **Adopted** Nov 30 / Dec 1 **Magenta Backdrop + Parts Flow** (`3.5s` Basic, `5.0s` S1-S2, `7.0s` S3-S4, `10.0s` multi-part Capstone; zero `left/right` handedness) and partner-clip Canvas combos as **Stage E default (`0` blocker clips)**; **retained `10` optional single-hero `Bond 3 Topper` clips** (`1`/hero) so `100%` Super Tag Team gets bespoke spectacle. | 
| **A5** | Overwritten repo strings + `c-pizzaworkshop` collision | **Split (Fix + Pushback):** **Adopted** live `data/b3-kit-rose.js` `Candy Crusher` Trait/Quirks, purged `tattered` and `Soup`, replaced Amy's `Pop Quiz / "See me" / Detention` with positive Special-Ed structure, and restored recorded `data/b3-tombo-skins.js` titles; **pushed back on reverting `Pizza King`** (Producer's 6-move `Pizza King` lineup supersedes `c-pizzaworkshop` with handheld-only props). | 
| **A6** | Redundant `2,700 VP` upgrade wallet + only 60/120 forks written | **Adopted:** Dropped Wallet VP completely; Skill Stars unlock automatically with Vibe Rank (`★` R1/2, `★★` R3, `★★★` free Fork toggle at R5 ★) and **all `120` Core Skills (`S1-S4`)** now have explicit \`Path A | 
| **A7** | Combo base power undefined, locked Vibe states, Part 2/optional pairs | **Split (Fix + Pushback):** **Adopted** explicit `Combo Attack` + `50/50` active-Vibe flavor split and stripped all locked Vibe states from Pair Riders/Auras; **kept all `45` pairs** and added **Part 2 / Optional Fast-Track Bond Scaling** (`Ch. 9+` pairs start at `Bond II` and need only `2` joint battles for `Bond III ★`). | 
| **A8** | Invented unlock lore, `Keepsake` word collision, 2 cut maps | **Split (Fix + Pushback):** **Adopted** chapter-number gating in code, renamed cross-party passives to **Gear Charms / Scrapbook Pins** on existing Gear (`20` real built maps, keeping `Keepsake` strictly for gold story coins); **preserved** the `Ch. 5 / 7 / 12` unlock hooks as a clean note for the next script rewrite. | 
| **A9** | Dec 1 `7`-row zero-scroll Ledger limit, `Rose Mode`, smaller gaps | **Adopted:** Capped `MAIN` (`<=7` rows) and `MINOR` (`3-4` rows) via left-hanging pennant tabs (UI mock gate before `Stage C`), specified `Rose Mode`, defined `*Stuffed*` globally, standardized hybrid Capstones at `Heavy 1.6` damage, and fixed `5..1`. | 

## 1. Progression, Staged Vibe Unlocks & Loadout Architecture

### 1.1 Track 1: Character Level (`Lv 1 -> 50` via XP)

* Raises base `HP`, `Attack`, `Defense`, and `Speed` smoothly across the 20-chapter (+ Bonus) campaign. All 10 playable characters share XP equally in the active party or on the bench.

### 1.2 Track 2: Chapter-Gated Vibe Unlock Schedule (+ Script-Rewrite Hooks)

Characters start locked into **1 balanced, self-sufficient 6-move Starting Vibe** so early chapters reward mastering a clear role, before unlocking Main-Vibe switching, Pocket mixing, and Third Vibes party-wide.

* **Engine Rule (`Stage A`):** Gate unlocks strictly on `state.chapter` (or boolean milestone flags `unlock_vibe2`, `unlock_pocket`, `unlock_vibe3`) with **zero dependency on unbuilt dialogue files**.

* **Script-Rewrite Handoff Note (Do Not Build Now):** During the upcoming story rewrite, attach a brief, celebratory 2-3 line party beat at the start of `Ch. 5` (Vibe 2 wardrobe/gear swap), `Ch. 7` (Pocket `MAIN/MINOR` mixing), and `Ch. 12` (Vibe 3 reunion) so unlocks feel earned in-world rather than appearing silently in menus.

| Stage | Chapters | Engine Gate | Loadout Capabilities Active | Max Rows per Tab (`Dec 1` Rule) | 
| ----- | ----- | ----- | ----- | ----- | 
| **Stage 1: Starting Vibe** | `Ch. 1 to 4` (+ Bonus) | On joining | **1 Locked Starting Vibe** (Main Vibe only; `Basic + S1 + S2` at R1, `S3 + Overpep` at R2, `S4 + Quirk A` at R3). | `4` to `6` rows (`<=7` w/ `Pick-Me-Up`, zero scroll) | 
| **Stage 2: Main Vibe Swap** | `Ch. 5 to 6` | `chapter >= 5` | **Vibe 2 Unlocked Party-Wide.** Free switching between Vibe 1 and Vibe 2 outside battle; **1 Main Vibe active at a time** (no Pocket yet). | `6` to `7` rows (zero scroll) | 
| **Stage 3: Pocket Mixing** | `Ch. 7 to 11` | `chapter >= 7` | **Pocket (`Minor`) Vibe Slot** (`2` curated Core Skills under the `MINOR` pennant tab) + **Scrapbook Pin Slot** (`Section 3`). | `7` rows on `MAIN` / `3` rows on `MINOR` (zero scroll) | 
| **Stage 4: Third Vibe & Mastery** | `Ch. 12 to 20` | `chapter >= 12` (`Ch. 18` Casual) | **Vibe 3 Unlocked Party-Wide** + **Bond III ★ Super Tag Finishes**. Mastering all 3 Vibes unlocks **Casual Mode** (`3` Pocket skills + all `3` Traits). | `7` rows on `MAIN` / `3-4` rows on `MINOR` (zero scroll) | 

#### Canonical 10-Hero Vibe Unlock Matrix

| Hero | Joins | Stage 1 Starting Vibe (`Ch. 1-4`) | Stage 2 Second Vibe (`Ch. 5+`) | Stage 4 Third Vibe (`Ch. 12+`) | 
| ----- | ----- | ----- | ----- | ----- | 
| **Tom** | `Ch. 1` (LI & LA) | `Frequent Flier` (`Guard`) | `Gamer Geek` (`Striker`) | `Star Baker` (`Support`) | 
| **Grace** | `Ch. 1` (LI) | `Squishy Collector` (`Tempo`) | `Craft Artist` (`Striker`) | `Stage Performer` (`Striker`) | 
| **Rose** | `Ch. 1` (LI) | `Candy Crusher` (`Striker`) | `Lamby Lover` (`Support`) | `Prankster` (`Tempo`) | 
| **Deedee** | `Ch. 1` (LI) | `Registered Nut` (`Support`) | `Neat Freak` (`Tempo`) | `Home Cook` (`Support`) | 
| **TNB** | `Ch. 2` (LA) | `Ceramicist` (`Support` w/ R1 offense) | `Longboarder` (`Tempo`) | `Pizza King` (`Striker`, `tnb_scream`) | 
| **Nara** | `Ch. 2` (LA) | `Attached Pup` (`Tempo`) | `Guard Dog` (`Striker`) | `Picky Princess` (`Support`) | 
| **Boppy** | `Ch. 3` (LI) | `The Dep` (`Guard`) | `Pepper Boss` (`Striker`) | `Boat Angler` (`Striker`) | 
| **Amy** | `Ch. 5` (LI) | `Classroom Boss` (`Support`) | `Fitness Queen` (`Tempo`) | `SuperMom` (`Guard`) | 
| **Justin** | Optional (LI) | `Basement Boss` (`Guard`) | `Live Wire` (`Striker`) | `Armchair Ref` (`Tempo`) | 
| **Olivia** | Optional (LA) | `News Anchor` (`Tempo`) | `Working Mom` (`Support`) | `Rope Champ` (`Striker`) | 

### 1.3 Track 3: Vibe Mastery Ranks (`1 -> 5 ★`) & Automatic Skill Stars (Zero Extra Currency)

* **VP Economy:** Chapters pay `~90 Main VP` + `45 Pocket/Reserve VP` (`135` total per chapter, mirrored to bench allies; in `Ch. 1-6` before Pocket unlocks, the `45 Reserve VP` banks into Vibe 2 so early VP is never lost; mastered Vibes overflow to the lowest unmastered Vibe). Late joiners inherit total VP equal to the highest-VP party member.

* **Automatic Skill Stars (`★ -> ★★ -> ★★★`):** There is **no separate VP upgrade wallet**. Skills advance automatically as their Vibe ranks up, and Rank 5 ★ unlocks a **free reversible `Path A | Path B` Fork toggle** outside battle on all 4 Core Skills:

| Vibe Rank | VP Threshold | Unlocks on That Vibe | Skill Star Upgrade Granted Automatically | 
| ----- | ----- | ----- | ----- | 
| **Rank 1** | `0 VP` | Tier-1 Subtitle, Innate Trait, **Basic**, **Skill 1**, **Skill 2** | Core Skills operate at **`★` (Base)** | 
| **Rank 2** | `60 VP` | **Skill 3** + **Overpep (`Extra +2 Pep`)** scroll toggle | `Skill 3` enters at **`★`** | 
| **Rank 3** | `200 VP` | Tier-2 Subtitle + **Skill 4** + **Quirk A** | All Core Skills (`S1-S4`) upgrade to **`★★` (`+10%` potency/shield)** | 
| **Rank 4** | `420 VP` | **Skill 5: Grand Capstone** (`5-6 Pep`, Main Vibe only) | Grand Capstone unlocked | 
| **Rank 5 ★** | `750 VP` | Tier-3 Master Subtitle ★ + **Quirk B** | All Core Skills (`S1-S4`) unlock **`★★★` (Free Reversible Path A / Path B Fork)** | 

### 1.4 Loadout Slots, Stat Leans & Portable Counters

* **Main Vibe:** Grants Innate Trait, Stat Lean (`Guard`: `+15% Max HP & Def`; `Striker`: `+15% Atk`; `Tempo`: `+15% Spd`; `Support`: `+15%` outgoing heals & shields), Main Basic, unlocked Core Skills (`S1-S4`), and Grand Capstone (`S5`).

* **Pocket (`Minor`) Vibe (`Ch. 7+`):** Player picks **any `2` unlocked Core Skills (`S1-S4`)** from their equipped Pocket Vibe (plus optional Pocket Basic toggle) under the `MINOR` pennant tab. Does not grant Pocket Trait, Stat Lean, or Grand Capstone.

* **Portable Counters:** Counters read by a Pocket Skill (*Oven Temp*, *Reps*, *Whopper Tally*, *Mom Prep*, *Cadence*, *My Toy*, *Wired*) build normally when that skill is equipped in Pocket, without granting the Trait's passive stat bonus unless Main. Grace's *Airborne* stance requires `Jazz-Hands Cartwheel` (or an Overpep skill granting *Airborne*).

* **Quirk Slots 1 & 2:** Any `2` unlocked Quirks from that character's own Vibes.

* **Gear Slot (`Existing Gear`) + `Scrapbook Pin` Slot (`Ch. 7+`):** Uses the built game's existing Gear slot (`Section 3`) plus `1` shared **Scrapbook Pin** passive slot unlocked in `Ch. 7` (zero duplicate stat-slot inflation).

* **Casual Mode (`Freelancer`, `~Ch. 18`):** Unlocks upon mastering all `3` Vibes: keeps chosen Main Vibe's Stat Lean and Capstone, expands `MINOR` Pocket slots from `2` to `3` (drawn from either off-Vibe), and activates **all `3` Innate Traits**.

### 1.5 Save-State Migration Rule (Built `v11` -> `v12.1`)

When loading an existing `v11` save file:

1. Sum each character's existing VP across all 3 Vibes (`totalVP`). Preserve Character Level, XP, inventory, Keepsakes (gold story coins), and equipped Gear unchanged.

2. Unlock Vibes according to `state.chapter` (`Ch. 1-4`: Starting Vibe; `Ch. 5-11`: Starting + Vibe 2; `Ch. 12+`: all 3 Vibes) and redistribute `totalVP` into unlocked Vibes (`Main` first up to `750 VP`, overflow to Vibe 2, then Vibe 3).

3. Initialize `pocketSkills: [s1_id, s2_id]` automatically for saves at `Ch. 7+` and default all `★★★` forks to `'A'` so existing mid-campaign saves load seamlessly.

## 2. Core Combat Engine Rules

### 2.1 Party, Rows, Adjacent & Mix

* **Party (`4`, or `3` in LA `Ch. 2, 4, 6, 8` & Bonus `Nine Scoops`):** Swaps outside battle only, except at Chapter 20's `66%` and `31%` HP phase lines (`Pick your four`).

* **Rows (`Front` / `Back`):** At least `1` ally in Front; Back-row units take **`20%` less single-target Clobber damage**. If no foe stands in Front, Back-row foes count as Front unless a boss/mini-boss rule states otherwise. Enemy row-swaps only trade `1` Front unit for `1` Back unit.

* **Mix:** Two different allies hitting the same foe with **two different damage flavors** inside the same `100`-tick round (`+5%` Tag Team Gauge).

### 2.2 Timeline, Turns, Recovery & Diminishing Returns

* **Recovery Formula:** `Recovery Ticks = Base Recovery x 100 / Speed` (average Speed = `100`).

* **Base Recovery:** `Basic Action` = **`80`** (`68` on fast Basics `Kettlebell Swing` & `Longboard Push & Carve`; `80` on Olivia's `Nap-Window Efficiency` supports); `Core Skill (S1-S4)` = **`100`**; `Overpepped Core Skill` = **`110`**; `Grand Capstone` = **`120`**.

* **Rounds (`100`-tick dividers) & Turns (`1t`, `2t` unit turns):** Repeat Pushes on the same foe or repeat Pulls on the same ally inside one round halve each time (`30 -> 15 -> 7.5`). *Flustered* foes cannot be pushed until their turn begins. Max `1` granted bonus action per unit per round (`Burpee Blitz` mini-turn or `Ultra-Rare Golden Squishy Share`).

### 2.3 Pep & Overpep (`Extra +2 Pep`)

* **Pep (`0 to 10`, start `4`):** Basic costs `0` and gains **`+2 Pep`**. Detonations and single-target intercepts each grant **`+1 Pep`**. Non-Basic Pep gains from all sources cap at **`+3 Pep` per round**. Minimum skill cost is **`1 Pep`**.

* **Overpep (`Extra +2 Pep`):** Unlocked at Vibe Rank 2 (`60 VP`) for Core Skills (`S1-S4`). Toggled via a compact pill above `Use` on the Rolled Parchment Scroll (`+2 Pep` cost, `110` Base Recovery). Never applies to Basics or Grand Capstones.

### 2.4 Damage, Healing, Shields & Caps

* **Damage Formula:** `Attack x Skill Power x 100 / (100 + Target Defense) x Modifiers`.

* **Skill Power Tiers:** `Light` = `0.5`, `Standard` = `1.0`, `Heavy` = `1.6`, `Grand Capstone` = `2.2` (Hybrid Capstones that heal, revive, or shield the whole party in addition to hitting all foes use **`Heavy 1.6`** for their damage component so they stay balanced against pure offensive `2.2` Capstones). AoE moves (Row or All Foes) deal **`70%`** of their printed tier (`75%` when a single-target skill widens to a Row via Overpep).

* **Multipliers & Caps:** Pet Peeve = **`1.5x`**; Resist = **`0.65x`** (outside the `+100%` outgoing bonus cap). Base Crit = `5%` for `1.5x`. Damage Reduction cap = `60%`; Evasion cap = `60%`; Shield cap = `40% Max HP` (`3t` default); Permanent Defense crack cap = `25%`.

### 2.5 Flavors, Primes & The Six Detonations

* **5 Flavors + Support:** `Clobber`, `Sizzle` -> **Toasty** (light Sizzle burn at start of foe turn, `2t`), `Drench` -> **Drenched** (`-15%` Speed, `2t`), `Razzle` -> **Dazzled** (`+15%` Crit Rate taken, `2t`), `Racket`, and `Support`.

* **Detonations (`+1 Pep` to attacker, consumes oldest matching Prime, `1/target` per action unless Capstone detonates all):**

  * `Steam Cloud!` (`Toasty + Drench` or `Drenched + Sizzle`): `Blind` (`1t`) & **`-2` Composure**.

  * `Panic Boil!` (`Toasty + Racket`): Ends `Guard Stance` / counter stance & **`-1` Composure**.

  * `Hydro-Slip!` (`Drenched + Clobber`): `25`-tick pushback & **`-1` Composure**.

  * `Short Circuit!` (`Drenched + Razzle`): `40%` Razzle splash to adjacent foes & **`-2` Composure**.

  * `Shatter Glitz!` (`Dazzled + Clobber`): Strips `1` positive buff & **`-1` Composure**.

  * `Sensory Overload!` (`Dazzled + Racket`): `-25%` foe outgoing damage (`2t`) & **`-1` Composure**.

### 2.6 Composure, Break (`Flustered`) & Statuses

* **Composure Pips (`4-5` Elites, `6-8` Bosses):** Single actions cap at **`3` pips** shaved per foe; **Tag Team** caps at `2` pips (`3` at Bond II+); **Super Tag Team** caps at **`4` pips** (`5` pips at Bond III ★). Reaching `0` pips triggers **`Flustered`** (pushed behind next `100` ticks, cancels `charge_up`, drops counter-auras, `+35%` damage taken until next turn).

* **Defined Statuses (`2t` default):** `Slow` (`-20%` Spd), `Stun` (loses turn; `-30` ticks on Bosses), `Blind` (next single-target hit misses), `Fatigue` (`+20%` Recovery Ticks), `Bleed` (light Clobber DoT), `Guard Stance` (`-25%` dmg taken), `Greased` (`-30%` accuracy & `-30%` dmg on next hit; faster/*Airborne* allies auto-crit), `Skill Lock` (blocks `MINOR` Pocket skills), `Mental` group (`Stun`, `Greased`, `Taunt`, `Skill Lock`), and *Stuffed* (`+15%` outgoing damage & `-10%` damage taken, `2t` - defined globally here so any skill or Gear Charm granting *Stuffed* works in every chapter before `Ch. 12`).

### 2.7 Screen Fit (`Dec 1` 7-Row Rule), `Rose Mode` & Animation Pipeline Rules

* **Dec 1 Seven-Row Wooden Ledger Rule (Zero Forced Scrolling):**

  * On the `MAIN` pennant tab, a character displays at most **`7` rows** (`1` Basic + up to `5` Main Vibe skills + `Pick-Me-Up`), preserving the Dec 1 refit where `7` rows require **zero vertical scrolling**.

  * When the Pocket Vibe unlocks in `Ch. 7`, clicking the left-hanging **`MINOR` pennant** switches the 7-row frame cleanly to the `MINOR` view (`2-3` curated Pocket skills + optional Pocket Basic). *(Stage C UI Gate: mock and sign off on the `MAIN / MINOR` pennant toggle in Battle Lab before wiring `Ch. 7` Pocket slots.)*

* **`Rose Mode` Compatibility:**

  * When `Rose Mode` is active (`AUTO` dialogue + kid-friendly streamlined play), the Rolled Parchment Scroll **hides the `Extra (+2 Pep)` toggle** (or auto-triggers Overpep free of decision friction only when Pep is `8+` against `2+` foes), defaults all `★★★` Skill Forks to `Path A`, and highlights the recommended Pet-Peeve or heal row in warm sparkle-gold.

* **Animation Pipeline Guardrails (`Nov 30 / Dec 1` Repo Rules):**

  * All new or revised character clips use the repo's **locked Magenta Backdrop recipe** (never `#808080` grey), **omit `"left"` and `"right"` handedness words** from I2V prompts, use **handheld/foreground props only** (no background appliances or room furniture), run every Vibe move through the **Parts Flow** (`3.5s-4.0s` Basic, `5.0s` S1/S2, `7.0s` S3/S4, `10.0s` multi-part Grand Capstone event), and never put two characters in one AI video generation.

## 3. Existing Gear & The Charm Scrapbook (`Ch. 7+`, Zero `Keepsake` Collision)

*(Terminology Lock: **`Keepsake`** is reserved strictly for the picture-stamped gold story coins that unlock orange blocks. Cross-party equippable passives are called **Gear Charms** and **Scrapbook Pins**.)*

Instead of adding a second stat-inflating accessory slot on top of the built game's existing **Gear** (`hoodie`, `lilyhat`, `parkticket`, `luckybobber`, `hallpass`, `corsage`, `prioritytag`, etc.), `v12.1` upgrades the **existing Gear system** starting in `Ch. 7`:

1. **Existing Gear Stats Stay Unchanged:** Every piece of Gear keeps its exact built stat budget so Chapter 1-6 encounter math is untouched.

2. **4-Battle Scrapbook Mastery (`Ch. 7+`):** Each of the `20` signature chapter Gear items below carries a **Charm Passive**. Winning **`4` battles** with that Gear equipped sketches its stamp into the shared **Family Scrapbook**, allowing any party member to equip `1` mastered passive in their **`Scrapbook Pin` Slot** (passive only, zero bonus stats; identical passives never stack twice on one hero).

| \# | Signature Gear Item (Built / Chapter Drop) | Chapter & Built Map ID | Mastered Scrapbook Pin Passive (`4` Battles to Unlock Party-Wide) | 
| ----- | ----- | ----- | ----- | 
| **01** | `Lily Hat` (`lilyhat`) | `Ch. 1` · Grump Hollow (`hollow`) | Single-target or party heals also grant the lowest-HP ally *Stuffed* (`1t`). | 
| **02** | `Pond Hoodie` (`hoodie`) | `Ch. 1` · Grump Hollow (`hollow`) | Holder starts every battle `15` ticks further ahead on the turn bar. | 
| **03** | `Parking Ticket` (`parkticket`) | `Ch. 2` · Jefferson Park (`jpark`) | The first enemy `charge_up` telegraph each battle suffers `-15%` Attack (`2t`). | 
| **04** | `Chrome Hubcap` (`hubcap`) | `Ch. 2` · Griffith Park (`griffith`) | Intercepting an attack or soaking a hit completely with a shield builds `+5%` Tag Team Gauge. | 
| **05** | `Lucky Bobber` (`luckybobber`) | `Ch. 3` · Cattail Pier (`reeds`) | Pulling or pushing an enemy deals `15%` bonus Drench splash damage. | 
| **06** | `Studio Slate` (`slate`) | `Ch. 4` · Sunset Gold (`backlot`) | Skills used during the first `100`-tick round cost `-1 Pep` (min `1 Pep`). | 
| **07** | `Hall Pass` (`hallpass`) | `Ch. 5` · LI Elementary (`school`) | Changing rows or being pulled on the timeline grants a `10% Max HP` shield (`1/round`). | 
| **08** | `Tasting Spoon` (`pinkspoon`) | `Bonus` · Creamery (`scoops`) | Multi-hit skills gain `+15%` Crit Rate on their final hit. | 
| **09** | `Scout Binoculars` (`binoculars`) | `Ch. 6` · Old Oak Park (`oakpark`) | Stripping, inverting, or stealing an enemy buff refunds `+1 Pep` (`1/round`). | 
| **10** | `Reading Glasses` (`readglasses`) | `Ch. 7` · Hush Library (`stacks`) | Triggering a **Mix** builds `+4%` extra Tag Team Gauge (`+9%` total). | 
| **11** | `Draft Stopper` (`draftstopper`) | `Ch. 8` · Car Barn (`carbarn`) | Triggering any Detonation heals the attacker `10% Max HP`. | 
| **12** | `Moon Corsage` (`corsage`) | `Ch. 9` · Moon Club (`moonclub`) | Attacks against `Dazzled` foes deal `+20%` bonus Crit Damage. | 
| **13** | `Priority Tag` (`prioritytag`) | `Ch. 10` · LI Airport (`terminal`) | Immune to `Fatigue` and Pep-drain effects during Rounds 1 and 2. | 
| **14** | `Sleep Eye-Mask` (`eyemask`) | `Ch. 11` · Concourse (`concourse`) | Ending a turn with `6+` unspent Pep heals the lowest-HP ally `8% Max HP`. | 
| **15** | `Pressed Rosebud` (`rosebud`) | `Ch. 12` · Jefferson Park (`jpark`) | Cleansing or reviving an ally grants both `+20%` Defense (`2t`). | 
| **16** | `Pocket Loupe` (`brassloupe`) | `Ch. 13` · Dome Tunnel (`subtunnel`) | Hits matching an enemy Pet Peeve deal `+15%` extra damage (`1.65x` total). | 
| **17** | `Gold Armor Shard` (`goldshard`) | `Ch. 14` · LI Under Dome (`town`) | While above `70% HP`, timeline pushbacks against this hero are reduced by `50%`. | 
| **18** | `Porcelain Teacup` (`teacup`) | `Ch. 15` · Rivituso Row (`grands`) | Dual-flavor skills (`Sizzle/Clobber`, `Drench/Racket`, etc.) deal `+15%` damage. | 
| **19** | `Brass Light Meter` (`lightmeter`) | `Ch. 17` · LA Building (`towershelves`) | Using **Overpep (`Extra +2 Pep`)** adds `0` extra Base Recovery Ticks (`100` vs `110`). | 
| **20** | `Dead-Letter Stamp` (`postmark`) | `Ch. 19` · Mail Office (`deadletter`) | Once per battle, causing a Composure Break immediately refunds `+2 Pep`. | 

## 4. All 10 Playable Character Kits & 30 Six-Move Vibes (`180` Moves)

Every move follows the repo's Nov 30 / Dec 1 **Parts Flow & Magenta Backdrop** specification (`Parts 3.5s` Basic, `Parts 5.0s` S1-S2, `Parts 7.0s` S3-S4, `Parts 10.0s Event` multi-part Grand Capstone; handheld/foreground props only; zero `left/right` handedness prompt strings).

### 4.1 Tom: The Bi-Coastal Uncle

#### Vibe 1 (Starting Vibe, Ch. 1): Frequent Flier

* **Role & Lean:** Frontline Intercept Guardian (`Guard`: `+15% Max HP`, `+15% Defense`)

* **Subtitles:** `Sky Club Applicant` -> `Diamond Medallion` -> `Delta 360 VIP ★`

* **Trait `Priority Boarding`:** Starts battle in Guard Stance (`1t`); takes `20%` less damage when intercepting hits for allies below `50% HP`.

* **Quirk A (`Upgrade Certificate`):** Each redirected hit Tom takes stamps `1` Certificate (max `3`); his next Clobber skill cashes all Certificates for `+20%` bonus damage each.

* **Quirk B (`Million-Miler Status`):** Counterattacks and intercepts shave `+1` extra Composure (within the 3-pip action cap) and pull Tom `10` ticks forward.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Zone One Blockade* (**Path A Gate Agent:** counter hip-check also inflicts `-20% Spd` | **Path B Pre-Board:** grants Tom a `15% Max HP` shield on cast); *Suite Door Slide* (**Path A Pod Upgrade:** redirected hits grant Tom `+2 Pep` once/round | **Path B Privacy Screen:** blocks status riders on podded allies); *Overhead-Bin Bag Bash* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Gate-Podium Mic Change* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Lounge Pass Flex` | `0 Pep` (`+2`), Racket | 1 Foe | `Parts 3.5s` | Swats foe with Sky Club pass and metal brag tag (`NOT ON THE LIST`): light Racket hit + *Eyes On Me* (`+50%` aggro on Tom, `1t`). | 
| **Skill 1 (R1)** | `Zone One Blockade` | `2 Pep`, Clobber | Self | `Parts 5.0s` | Plants hard-shell carry-on in front of formation (`2t`): melee or projectile attackers take a Clobber hip-check (`-1` Composure). **Overpep (`4p`):** Also grants Tom Guard Stance (`2t`) and `+40%` aggro. | 
| **Skill 2 (R1)** | `Overhead-Bin Bag Bash` *(Updated)* | `2 Pep`, Clobber | 1 Foe | `Parts 5.0s` | Tom heaves his overstuffed hard-shell roller bag (yellow `HEAVY` tag flapping) straight into the monster with a solid thud: standard Clobber hit and `-20%` Attack (`2t`). **Overpep (`4p`):** Bowls the heavy carry-on straight across an **Enemy Row** (`-20%` Attack on row). | 
| **Skill 3 (R2)** | `Suite Door Slide` | `3 Pep`, Support | 2 Adjacent Allies | `Parts 7.0s` | Slides sleek pod doors shut around adjacent allies (`2t`), redirecting single-target hits onto Tom at `-35%` damage (`+1 Pep` per intercept). **Overpep (`5p`):** Covers **all allies** for `2t` and grants `10% Max HP` shields. | 
| **Skill 4 (R3)** | `Gate-Podium Mic Change` *(Updated)* | `4 Pep`, Racket | Enemy Row | `Parts 7.0s` | Tom steps up to a gate-podium gooseneck mic, clears his throat with smug VIP authority (`"Attention: gate moved to C42"`), and points down the concourse as a split-flap board rattles: standard Racket wave on an Enemy Row, strips `1` buff per foe, and swaps `1` Back-row foe to Front. **Overpep (`6p`):** Hits **all foes** and pushes them `15` ticks back. | 
| **Capstone (R4)** | `Million-Miler Widebody Flyover` *(Updated)* | `5 Pep`, Racket | All Foes | `Parts 10.0s Event` | Tom slips on aviator sunglasses, raises two glowing orange tarmac marshal wands, and sweeps them overhead to signal the runway: floor strobes ignite along his cue and a widebody airliner roars low across the stage in a heavy AoE Racket jetwash, stripping `1` buff from every foe and locking all single-target aggro onto Tom (`2t`). | 

#### Vibe 2 (Unlocked Ch. 5): Gamer Geek

* **Role & Lean:** Console Trickster & Pet-Peeve Spellblade (`Striker`: `+15% Attack`)

* **Subtitles:** `Button Masher` -> `Pro Controller Owner` -> `Completionist Legend ★`

* **Trait `Gamer's Intuition`:** Deals `+20%` damage against enemy Pet Peeves or Primed foes, and builds `+5%` extra Tag Team Gauge on Detonations.

* **Quirk A (`Elixir Hoarder`):** Starting a turn at `6+ Pep` grants `+15%` Speed and `+15%` Crit Rate.

* **Quirk B (`New Game Plus`):** Triggering a Detonation or Counterattack cuts the Pep cost of Tom's next non-Capstone skill by `2` (`1/round`, min `1 Pep`).

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Cartridge Blow* (**Path A Dust Storm:** `-20%` foe Defense `2t` | **Path B Double Tap:** hits a second random foe at `60%` power); *"Hold On, It's Paused!"* (**Path A Screen Glare:** `+50%` unpause surge damage vs buffed/fastest foe | **Path B Static Arc:** unpause blast splashes `50%` Razzle to adjacent foes); *Strategy-Guide Bookmark* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Four-Player Couch Co-Op* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Controller Toss` *(Swapped)* | `0 Pep` (`+2`), Clobber | 1 Foe | `Parts 3.5s` | Flicks his pro controller forward by its wrist-strap so it bonks the monster and snaps back to his hand: light Clobber hit + *Foresee* (reveals and locks the monster's next intended target). | 
| **Skill 1 (R1)** | `Cartridge Blow` *(Swapped)* | `2 Pep`, Racket | 1 Foe | `Parts 5.0s` | Blows a forceful gust of dust out of a game cartridge (`PFFFFT!`): standard Racket hit, `+40%` stronger if Tom took or intercepted a hit since his last turn. **Overpep (`4p`):** Blows dust across an **Enemy Row** and always triggers the `+40%` bonus. | 
| **Skill 2 (R1)** | `Strategy-Guide Bookmark` *(NEW)* | `2 Pep`, Razzle | 1 Foe | `Parts 5.0s` | Flips open a dog-eared paper walkthrough with highlighted boss tables: light Razzle hit (`Dazzled`, `2t`) and `-20%` Defense (`2t`). **Overpep (`4p`):** Applies `Dazzled` and `-20%` Defense across an **Enemy Row**. | 
| **Skill 3 (R2)** | `Four-Player Couch Co-Op` *(NEW)* | `3 Pep`, Razzle/Racket | Enemy Row | `Parts 7.0s` | Passes spare controllers down the living-room couch: dual-flavor Razzle/Racket sweep across an Enemy Row and pulls `1` chosen ally `15` ticks forward. **Overpep (`5p`):** Sweeps **all foes** and pulls `2` allies `15` ticks forward. | 
| **Skill 4 (R3)** | `"Hold On, It's Paused!"` *(Replaced)* | `4 Pep`, Racket | 1 Foe | `Parts 7.0s` | Thumbs `START` on his handheld console (`PAUSED - DO NOT TOUCH` chyron hangs over the monster until Tom's next turn): standard Racket hit; if the foe attacks while paused before Tom's next turn, unpausing blasts it with a free heavy Razzle TV-static surge (`-1` Composure). **Overpep (`6p`):** Static surge fires even if the foe waits/buffs, and splashes adjacent foes. | 
| **Capstone (R4)** | `Konami Code` | `6 Pep`, Razzle | All Foes | `Parts 10.0s Event` | Rapidly thumbs `UP UP DOWN DOWN LEFT RIGHT LEFT RIGHT B A` on his controller as living-room TV glow and `+30 LIVES` callouts flood the stage: heavy AoE Razzle wave (`-2` Composure; `+15%` Crit Rate per Prime on each foe). | 

#### Vibe 3 (Unlocked Ch. 12): Star Baker

* **Role & Lean:** Culinary Alchemist & Shield/Regen Chemist (`Support`: `+15%` outgoing heals and shields)

* **Subtitles:** `Underproofer` -> `Stand-Mixer Pro` -> `Grand Patissier ★`

* **Trait `Preheated Oven`:** *Oven Temp* rises `+1` stage after each of Tom's turns (max `3`), adding `+10%` outgoing healing and Sizzle potency per stage.

* **Quirk A (`Parchment Lined`):** Using a heal, shield, or support skill cuts Tom's Recovery Ticks on that turn by `25%`.

* **Quirk B (`Caramelized Crust`):** Whenever a Tom-applied shield or heal-over-time breaks or expires, sugar-glass crust shatters for light Sizzle damage on the attacker.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Sheet-Pan Bribe* (**Path A Extra Frosting:** immediate heal rises to `25% Max HP` | **Path B Espresso Glaze:** Sugar Kick also pulls ally `20` ticks forward); *Five-Hundred-Degree Boule* (**Path A Crispy Ear:** `+1` Composure shave on Drenched foes | **Path B Thick Crumb:** shields rises to `15% Max HP` per Oven Temp stage); *Proofing-Drawer Warmth* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Pastry-Torch Creme Brulee* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Starter Splash` | `0 Pep` (`+2`), Drench | 1 Foe or Ally | `Parts 3.5s` | Tosses bubbly sourdough starter ("Bready Mercury"): light Drench (`Drenched`) on a foe, OR extends active buffs/regen on `1` ally by `+1t`. | 
| **Skill 1 (R1)** | `Sheet-Pan Bribe` | `2 Pep`, Support | 1 Ally | `Parts 5.0s` | Slides a warm cinnamon roll across: `15%` heal now + *Sugar Kick* on Tom's next turn (`15%` heal + `+2 Pep`, `+1 Oven Temp`). **Overpep (`4p`):** Feeds **2 Adjacent Allies**. | 
| **Skill 2 (R1)** | `Proofing-Drawer Warmth` *(NEW)* | `2 Pep`, Sizzle | 1 Foe | `Parts 5.0s` | Vents warm steam from the proofing box: standard Sizzle hit (`Toasty`, `2t`), `-15%` foe Speed, and `+1 Oven Temp`. **Overpep (`4p`):** Wafts across an **Enemy Row** (`Toasty` + `-15%` Speed). | 
| **Skill 3 (R2)** | `Pastry-Torch Creme Brulee` *(NEW)* | `3 Pep`, Sizzle | 1 Foe & 1 Ally | `Parts 7.0s` | Caramelizes sugar with a kitchen blowtorch: standard Sizzle hit on `1` foe (`-20%` Def if Toasty) while coating `1` ally in a `20% Max HP` sugar-glass shield. **Overpep (`5p`):** Coats **2 Allies** and hits an **Enemy Row**. | 
| **Skill 4 (R3)** | `Five-Hundred-Degree Boule` | `4 Pep`, Sizzle | All Foes | `Parts 7.0s` | Uncovers a roaring 500F Dutch oven: standard AoE Sizzle (`Toasty`) and grants every ally a `10% Max HP` golden-crust shield per *Oven Temp* stage. **Overpep (`6p`):** Instantly maxes *Oven Temp* to `3` before calculating shields. | 
| **Capstone (R4)** | `Three-Tier Showstopper Cake` | `5 Pep`, Sizzle | Whole Party | `Parts 10.0s Event` | Rolls out a frosted three-tier cake blazing with sparklers: `30%` party heal, cleanses all debuffs, and infuses every ally's next attack with bonus Sizzle damage. | 

### 4.2 Grace: The Nine-Year-Old Triple Threat

#### Vibe 1 (Starting Vibe, Ch. 1): Squishy Collector

* **Role & Lean:** Timeline Tactician & Interrupt Specialist (`Tempo`: `+15% Speed`)

* **Subtitles:** `NeeDoh Molder` -> `Bao-Bun Collector` -> `Golden Squishy Keeper ★`

* **Trait `Sensory Satisfying`:** Allies acting immediately after Grace on the turn bar gain `+15%` skill potency.

* **Quirk A (`Slow-Rise Memory Foam`):** Moving any unit on the timeline rebounds Grace into shape (`+15%` Evasion until her next turn).

* **Quirk B (`Ultra-Rare Limited Edition`):** Skills targeting allies have `30%` faster Recovery Ticks for Grace.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *NeeDoh Stretch Pass* (**Path A Snap-Back:** also cleanses Slow/Fatigue | **Path B Double Squeeze:** grants `+20%` Attack alongside Speed); *Crunchy Sugar-Cube Pop* (**Path A Loud Crunch:** `-25%` foe Def on interrupted targets | **Path B Stress Relief:** refunds `+1 Pep` to Grace when cancelling a `charge_up`); *Sparkle-Gel Mochi Bounce* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Mystery Blind-Box Unbox* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Bao-Bun Squishy Pop` *(Updated)* | `0 Pep` (`+2`), Clobber | 1 Foe | `Parts 3.5s` | Pops open a mini plastic steamer basket and squeezes a rubbery slow-rise **Squishy Bun fidget toy** (pleated bao-bun mold with a tiny stamped smiley face) so it bounces off the monster: light Clobber hit; next ally to hit that foe gains `+1 Pep` (*Squished*). | 
| **Skill 1 (R1)** | `NeeDoh Stretch Pass` | `3 Pep`, Support | 1 Ally | `Parts 5.0s` | Tosses neon gel NeeDoh to an ally, pulling them directly behind Grace on the turn bar with `+20%` Speed (`2t`, `1/round` per ally). **Overpep (`5p`):** Also grants the ally `+20%` Attack and a `15% Max HP` gel shield. | 
| **Skill 2 (R1)** | `Sparkle-Gel Mochi Bounce` | `2 Pep`, Razzle | 1 Foe | `Parts 5.0s` | Ricochets a glitter-filled transparent mochi squishy toy off the monster's forehead: standard Razzle hit (`Dazzled`, `2t`) and `-15%` Accuracy (`1t`). **Overpep (`4p`):** Bounces across an **Enemy Row** (`Dazzled` on all). | 
| **Skill 3 (R2)** | `Crunchy Sugar-Cube Pop` *(Rank 2 Ch.1 Lock)* | `3 Pep`, Racket | 1 Foe | `Parts 7.0s` | Crushes ultra-loud ice-cube gel squishy (unlocked at `60 VP` before Ch. 1's boss): standard Racket hit, cancels any `charge_up` telegraph (or inflicts `-20%` Atk if not charging), and pushes foe `30` ticks back. **Overpep (`5p`):** Also shaves `1` Composure pip unconditionally. | 
| **Skill 4 (R3)** | `Mystery Blind-Box Unbox` | `3 Pep`, Racket/Razzle | Enemy Row | `Parts 7.0s` | Tears open a foil collectible blind-box in a shower of holo-cards: dual Racket/Razzle hit on an Enemy Row (`-15%` Speed, `2t`) and `+1 Pep` to lowest-Pep ally. **Overpep (`5p`):** Hits **all foes** and grants `+1 Pep` to `2` allies. | 
| **Capstone (R4)** | `Ultra-Rare Golden Squishy Share` *(Replaced)* | `6 Pep`, Support | 1 Ally | `Parts 10.0s Event` | Velvet collector spotlight dims the stage as Grace reverently opens a display case holding her 1-of-2 **Sparkling Diamond Gold Bao-Bun Squishy** (`"Do NOT stretch the face"`) and lets `1` ally give it one legendary stress-melting squeeze: heals that ally `30% Max HP`, clears debuffs, grants `+1 Pep` to both, and lets that ally immediately fire any skill costing `4 Pep` or less for free while keeping their turn (`1/round`). | 

#### Vibe 2 (Unlocked Ch. 5): Craft Artist

* **Role & Lean:** Multi-Flavor Saboteur & Status Hexer (`Striker`: `+15% Attack`)

* **Subtitles:** `Finger-Paint Dabbler` -> `Serial Bedazzler` -> `Mixed-Media Master ★`

* **Trait `Creative Mess`:** Applying any Primed State or debuff splatters `25%` Razzle glitter-paint damage onto adjacent foes.

* **Quirk A (`Permanent Marker`):** Any Primed State Grace inflicts lasts `+1` extra enemy turn.

* **Quirk B (`Double Coat`):** Alternating between Razzle and Racket skills triggers a free mini-detonation (`-1` Composure, `1/round`).

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Open-String Violin Screech* (**Path A Rosin Cloud:** adds `-15%` Speed alongside `-20%` Atk | **Path B Solo Earworm:** `+35%` damage if only 1 foe stands); *Bedazzle-Gun Glue Trap* (**Path A Rhinestone Spikes:** doubles chip damage | **Path B Super-Glue:** stops foes from swapping rows); *Safety-Scissor Trim* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Sticker-Book Collage Bomb* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Glitter-Brush Flick` | `0 Pep` (`+2`), Razzle | 1 Foe | `Parts 3.5s` | Flicks wet watercolor and craft glitter off a brush: light Razzle hit (`Dazzled`, `2t`). | 
| **Skill 1 (R1)** | `Safety-Scissor Trim` | `2 Pep`, Clobber/Razzle | 1 Foe | `Parts 5.0s` | Snips construction-paper zigzags around the foe's armor: standard Clobber/Razzle hit, `-20%` Defense (`2t`), and strips `1` shield/buff. **Overpep (`4p`):** Snips an **Enemy Row** (`-20%` Defense on row). | 
| **Skill 2 (R1)** | `Open-String Violin Screech` | `3 Pep`, Racket | All Foes | `Parts 5.0s` | Drags rosin-heavy bow across all four strings: AoE Racket hit, `-20%` Attack (`2t`), and detonates `Dazzled`. **Overpep (`5p`):** Also inflicts `Fatigue` (`+20%` Recovery Ticks, `2t`) on all foes. | 
| **Skill 3 (R2)** | `Sticker-Book Collage Bomb` *(Updated)* | `3 Pep`, Razzle | Enemy Row | `Parts 7.0s` | Whips open her overstuffed sticker binder and plasters an Enemy Row in puffy holographic stars, rainbows, kittens, glitter hearts, and googly eyes: standard Razzle hit (`Dazzled`) and `Blind` (`1t` on primary target; `-20%` accuracy on row). **Overpep (`5p`):** Plasters **all foes** and lowers Resistance to next Detonation. | 
| **Skill 4 (R3)** | `Bedazzle-Gun Glue Trap` | `4 Pep`, Sizzle | Enemy Floor | `Parts 7.0s` | Coats enemy floor in hot glue and rhinestones (`2` rounds): acting foes take light Sizzle/Razzle chip and `+20%` Recovery Ticks. **Overpep (`6p`):** Lasts `3` rounds and applies `Toasty` on entry. | 
| **Capstone (R4)** | `Masterpiece Portrait Makeover` | `5 Pep`, Razzle | 1 Foe | `Parts 10.0s Event` | Spins easel around for a neon gem explosion: heavy Razzle hit (`-1` Composure) and implants Razzle as an active **Pet Peeve** (`1.5x` dmg + pip shaves) on that foe for `2` of its turns. | 

#### Vibe 3 (Unlocked Ch. 12): Stage Performer

* **Role & Lean:** Aerial Acro-Dancer, Musical Belter & Critical Finisher (`Striker`: `+15% Attack`)

* **Subtitles:** `Back-Row Dancer` -> `Recital Soloist` -> `Spotlight Headliner ★`

* **Trait `Choreographed Momentum`:** `+25%` damage when leaping past `2+` timeline icons since last turn; unlocks *Airborne* stance (evades `ground_sweep` acts).

* **Quirk A (`Standing Ovation`):** Critical hits refund `+1 Pep` and pull Grace's next turn `15` ticks forward (`1/round`).

* **Quirk B (`Encore Poise`):** Single-attack buffs retain half their bonus for `1` extra turn after firing.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Five-Six-Seven-Eight!* (**Path A Aerial Prep:** enters *Airborne* after swapping | **Path B Off-Beat Trip:** also inflicts `Slow` `2t` on swapped foe); *Good-Scrunchie Pirouette* (**Path A Double Turn:** `+25%` Crit Damage added to Poise | **Path B Duet Cue:** mirrors half of Poise onto an adjacent ally); *Hip-Hop Isolation Pop* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Showstopper Ringmaster Belt* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Jazz-Hands Cartwheel` *(Swapped)* | `0 Pep` (`+2`), Clobber | 1 Foe | `Parts 3.5s` | Breezy living-room cartwheel ending in a crisp jazz-hands pose: light Clobber hit and springs Grace into *Airborne* until her next turn ends. | 
| **Skill 1 (R1)** | `Five-Six-Seven-Eight!` *(Swapped)* | `2 Pep`, Clobber | 1 Foe | `Parts 5.0s` | Counts off `"5, 6, 7, 8!"` and slices past the monster in a sharp dance combination: standard Clobber hit and swaps turn-bar positions with the next enemy due to act (up to `25` ticks push/pull). **Overpep (`4p`):** Cap rises to `35` ticks and enters *Airborne*. | 
| **Skill 2 (R1)** | `Hip-Hop Isolation Pop` *(Updated)* | `3 Pep`, Clobber/Racket | 1 Foe | `Parts 5.0s` | Razor-sharp three-count jazz-and-hip-hop chest pop, wave, and sneaker hit: standard `3`-hit dual Clobber/Racket combo (`+3%` Tag Team Gauge) and `-20%` Defense (`2t`). **Overpep (`5p`):** Adds `2` extra isolation hits and `-1` Composure if *Airborne*. | 
| **Skill 3 (R2)** | `Showstopper Ringmaster Belt` *(Replaced)* | `3 Pep`, Racket/Razzle | Enemy Row | `Parts 7.0s` | Red velvet curtains and circus-theatre footlights frame Grace as she tilts a ringmaster hat and belts a soaring big-top showtune chorus across an Enemy Row: standard Racket/Razzle wave (`Dazzled`, `2t`) and pulls Grace `15` ticks forward. **Overpep (`5p`):** Belts across **all foes** and grants party `+15%` Attack (`2t`). | 
| **Skill 4 (R3)** | `Good-Scrunchie Pirouette` | `3 Pep`, Support | Self | `Parts 7.0s` | Ties hair up with the good scrunchie: grants *Poise* (`+50%` Crit Rate on next attack, pushback immune) and advances Grace's next turn `30` ticks. **Overpep (`5p`):** Also grants `+30%` Attack (`2t`) and *Airborne*. | 
| **Capstone (R4)** | `Triple-Threat Encore Finale` *(Updated)* | `6 Pep`, Clobber | 1 Foe | `Parts 10.0s Event` | Full sequenced Broadway-meets-gymnastics showcase: Grace opens with a dramatic theatre vocal belt-and-pose, spins through a sharp jazz-hip-hop floor turn, and launches into an aerial handspring-to-split-leap (`Grand Jete`) spotlight dismount (`-2` Composure; `+50%` bonus Crit Damage if *Airborne*). | 

### 4.3 Rose: The Six-Year-Old Whirlwind (& Both Lambies)

#### Vibe 1 (Starting Vibe, Ch. 1): Candy Crusher *(legacy ID `rose_sugar`)*

* **Role & Lean:** Multi-Hit Ricochet Brawler & Tag-Gauge Engine (`Striker`: `+15% Attack`)

* **Subtitles:** `Ankle Tackler` -> `Sugar Whirlwind` -> `Human Pinball ★`

* **Trait & Quirks (`data/b3-kit-rose.js` Live Repo Authority):** Retain Rose's live approved `Candy Crusher` Trait and Quirks in `data/b3-kit-rose.js` verbatim (each hit of a multi-hit move builds `+2%` Super Tag Team; multi-hit rider scaling and `3+`-hit Speed burst).

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Nerds Toss* (**Path A Sour Batch:** each bounce applies `-10%` Def, stacking to `-20%` | **Path B Focus Handful:** all 3 bounces lock onto 1 target); *Chocolate Sharesies* (**Path A Extra Square:** ally buff rises to `+30%` Atk | **Path B Melty Mess:** leaves target `Toasty` `2t`); *Giant Bubble-Gum POP!* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Piping-Hot Cocoa Splash* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Lollipop Whack` | `0 Pep` (`+2`), Clobber | 1 Foe | `Parts 3.5s` | Two quick taps with a giant swirl lollipop (`LOLLIPOP WHACK!`): `2` fast light Clobber hits (`+2%` Tag Team Gauge). | 
| **Skill 1 (R1)** | `Giant Bubble-Gum POP!` *(Replaced)* | `2 Pep`, Clobber | 1 Foe | `Parts 5.0s` | Chews furiously and blows a bright pink bubble-gum sphere bigger than her own head until it bursts (`POP!`) sticky gum across the monster's face: standard Clobber hit, `-15%` Defense, and `-15%` Speed (`2t`). **Overpep (`4p`):** Mega-bubble pops across an **entire Enemy Row** (`-15%` Def & Speed). | 
| **Skill 2 (R1)** | `Nerds Toss` | `3 Pep`, Clobber | Random Foes | `Parts 5.0s` | Throws three handfuls of crunchy candy: `3` Clobber hits across random foes (`+25%` damage per hit vs `Toasty` or `Dazzled` foes). **Overpep (`5p`):** Throws `5` handfuls (`+10%` Tag Team Gauge total). | 
| **Skill 3 (R2)** | `Piping-Hot Cocoa Splash` *(Replaced)* | `3 Pep`, Sizzle | Enemy Row | `Parts 7.0s` | Tips an oversized mug of steaming hot chocolate overflowing with mini marshmallows in a warm wave across an Enemy Row: standard Sizzle sweep (`Toasty`, `2t`) and `+15%` Speed to Rose (`1t`). **Overpep (`5p`):** Splashes **all foes** with `Toasty` and grants `+1 Pep` to an adjacent ally. | 
| **Skill 4 (R3)** | `Chocolate Sharesies` | `4 Pep`, Sizzle/Clobber | 1 Foe & Next Ally | `Parts 7.0s` | Splits a chocolate bar with the next ally on the turn bar (`+20%` Atk, `2t`), then cannonballs the monster for heavy Sizzle/Clobber. **Overpep (`6p`):** Buffs **2 Allies** (`+25%` Atk & Speed) before slamming the foe. | 
| **Capstone (R4)** | `Ice Cream Fling` | `6 Pep`, Clobber | Random Foes | `Parts 10.0s Event` | Launches six scoops of ice cream across the enemy group (`6` Clobber hits); vs *Flustered* foes, each scoop escalates from `+10%` on hit 1 to `+60%` on hit 6. | 

#### Vibe 2 (Unlocked Ch. 5): Lamby Lover *(legacy ID `rose_cozy`)*

* **Role & Lean:** Plushie Warder & Cozy Blanket Shielder (`Support`: `+15%` outgoing heals and shields)

* **Subtitles:** `Blanket Burrito` -> `Fort Architect` -> `Keeper of the Two Lambies ★`

* **Trait `Well-Loved Original`:** Clutching Lamby restores `+1 Pep` to Rose every `2` rounds.

* **Quirk A (`Mint-Condition Backup`):** Spotless Backup Lamby reinforces Rose's shields, granting `+20%` Crit Resistance to shielded allies.

* **Quirk B (`Emergency Stuffy Swap`):** When any Rose-applied shield breaks, Backup Lamby springs out for a free Clobber counter-bonk (`1/round`).

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Lamby Launch* (**Path A Big Hug:** self-shield grants to lowest-HP ally too | **Path B Ankle Latch:** stuck Lamby slows foe `-20%` Spd); *Fort Lamby* (**Path A Pillow Turret:** shielded allies deal `+15%` Clobber/Sizzle | **Path B Fast Rebuild:** cooldown drops from `3` rounds to `2`); *Backup-Lamby Snuggle Tuck* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *The Floor Is Lava!* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Lamby Bop` | `0 Pep` (`+2`), Clobber | 1 Foe | `Parts 3.5s` | Bops monster with Lamby (`PAT PAT`) while Backup Lamby sends a tiny cozy heart (`5%` heal) to the most-hurt ally. | 
| **Skill 1 (R1)** | `Lamby Launch` | `2 Pep`, Clobber | 1 Foe | `Parts 5.0s` | Throws Lamby onto the monster (light Clobber); at the start of Rose's next turn, she lunges in for `2` free Clobber hits and a `15% Max HP` hug shield. **Overpep (`4p`):** Tackle also grants `15%` shields to adjacent allies. | 
| **Skill 2 (R1)** | `Backup-Lamby Snuggle Tuck` *(Replaced)* | `2 Pep`, Support | 1 Ally | `Parts 5.0s` | Drapes a soft fleece throw blanket around an ally and presses spotless Backup Lamby to their cheek for a cozy snuggle: `20%` heal, clears `1` debuff, and grants `+15%` Defense (`2t`). **Overpep (`4p`):** Tucks in **2 Allies** with cozy blankets. | 
| **Skill 3 (R2)** | `The Floor Is Lava!` *(Replaced)* | `3 Pep`, Sizzle | Enemy Row | `Parts 7.0s` | Yells `"THE FLOOR IS LAVA!"` and hops safely across couch throw-pillows clutching both Lambies while cozy living-room magma glows under an Enemy Row: standard Sizzle sweep (`Toasty`, `2t`) and `15% Max HP` pillow shield for Rose. **Overpep (`5p`):** Turns the **entire enemy floor** into lava (`Toasty` all foes) and drops `10%` shields for the party. | 
| **Skill 4 (R3)** | `Fort Lamby` | `3 Pep`, Support | Whole Party | `Parts 7.0s` | Stacks sofa cushions and blankets with both Lambies on lookout (`3`-round CD): `25% Max HP` party shield and timeline pushback immunity (`3t`). **Overpep (`5p`):** Shield rises to `35% Max HP` and blocks `1` incoming debuff per ally. | 
| **Capstone (R4)** | `Lamby Group Hug` | `5 Pep`, Sizzle | Party & All Foes | `Parts 10.0s Event` | Both Lambies hug the whole family (`30%` heal, full debuff cleanse, `20% Max HP` shields), then squeeze all monsters in a warm AoE Sizzle wave (`-1` Composure). | 

#### Vibe 3 (Unlocked Ch. 12): Prankster

* **Role & Lean:** Composure Trickster & Stance Disruptor (`Tempo`: `+15% Speed`)

* **Subtitles:** `Giggle Bug` -> `Twin-Lamb Trickster` -> `Playground Legend ★`

* **Trait `Too Loud for Secrets`:** Enemies at or below `50%` Composure deal `20%` less damage to Rose.

* **Quirk A (`Nana's Card Trick`):** Pushing an enemy on the turn bar steals `1` minor buff or tosses `+1 Pep` to a random ally (`1/round`; taught by Rose's other grandma, Nana).

* **Quirk B (`Upside-Down Pilot Wings`):** At `7+ Pep`, Rose's skills completely ignore enemy shields and Guard Stances.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Supersonic Raspberry* (**Path A Extra Loud:** `-25%` Atk lasts `2t` | **Path B Belly Laugh:** refunds `+1 Pep` on Pet Peeve hit); *Backup-Lamby Bait & Switch* (**Path A Jump-Scare:** ambush crits automatically | **Path B Decoy Fluff:** Backup Lamby soaks `1` single-target hit for the party while Rose hides); *Nana's Joy-Buzzer High-Five* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Rubber-Snake Toss* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Sneaky Nose Boop` | `0 Pep` (`+2`), Racket | 1 Foe | `Parts 3.5s` | Darts in and boops the monster's nose (`BOOP!`): light Racket hit, steals `10%` Speed from foe to Rose (`1t`). | 
| **Skill 1 (R1)** | `Supersonic Raspberry` | `2 Pep`, Racket | 1 Foe | `Parts 5.0s` | Cheek-flapping `PBBBBBT!` ripple: standard Racket hit + *Rattled* (`-20%` Atk, `1t`); if the foe is charging a telegraph, also shaves `1` Composure (`2` on Pet Peeve/Detonation). **Overpep (`4p`):** Hits an **Enemy Row**. | 
| **Skill 2 (R1)** | `Nana's Joy-Buzzer High-Five` *(Replaced)* | `3 Pep`, Racket | 1 Foe | `Parts 5.0s` | Innocently offers a sweet `"High five!"` wearing the loud metallic wind-up hand buzzer her other grandma Nana gave her (`BZZZZT-CLANG!`): standard Racket shock, steals `1` buff from the rattled monster to a random ally, and inflicts `-20%` Defense (`2t`). **Overpep (`5p`):** Copies the stolen buff to the **whole party**. | 
| **Skill 3 (R2)** | `Rubber-Snake Toss` *(Updated)* | `3 Pep`, Racket | Enemy Row | `Parts 7.0s` | Flings a wiggly rubber toy snake across the floor yelling `"LOOK BOPPY, A SNAKE!"` (making Boppy flinch on his mark if present): standard Racket panic sweep on an Enemy Row, pushes each foe `15` ticks back, and drops `Guard Stance`. **Overpep (`5p`):** Pops a whole trick can of rubber snakes across **all foes** (`20`-tick push). | 
| **Skill 4 (R3)** | `Backup-Lamby Bait & Switch` *(Updated)* | `4 Pep`, Racket | 1 Foe | `Parts 7.0s` | Sets spotless Backup Lamby down in front as bait while Rose vanishes untargetable (`SHHHH...`); at the start of her next turn, Rose **leaps out from right behind the monster** roaring `"BOOOOO!"` for heavy Racket and a `35`-tick pushback. **Overpep (`6p`):** Ambush also shaves `1` Composure pip and stuns normal foes. | 
| **Capstone (R4)** | `Mega Whoopee-Cushion Trap` | `5 Pep`, Racket | All Foes | `Parts 10.0s Event` | Trampoline-sized pink whoopee cushion (`PFFFFRT!`): heavy AoE Racket, drops all stances, and makes multi-hit acts fumble after hit 1 (`2t`; bosses also suffer `-25%` Atk and `-1` Composure). | 

### 4.4 Deedee: The Nurse Matriarch & Neat-Freak Hostess

#### Vibe 1 (Starting Vibe, Ch. 1): Registered Nut

* **Role & Lean:** Clinical Medic, Cleanse & Overheal Shielder (`Support`: `+15%` outgoing heals and shields)

* **Subtitles:** `Band-Aid Dispenser` -> `Forty-Year Floor Nurse` -> `Matron of Moon & Back ★`

* **Trait `Forty Years a Nurse`:** `50%` of any overhealing converts into a *Clean Bill* Shield (up to `25% Max HP`).

* **Quirk A (`First-Ring Pickup`):** Skills targeting allies below `50% HP` cost `1` less Pep (min `1 Pep`).

* **Quirk B (`"Warm Beats Cold"`):** Immune to Stun and Slow; cleansing an ally heals Deedee `10% Max HP`.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Deedee Makes It Better* (**Path A Double Chart:** bounces `50%` heal to lowest-HP ally | **Path B Vitamin Shot:** grants `+20%` Atk even when 0 debuffs were cleared); *Alcohol-Swab Wipe* (**Path A Sterile Field:** strips `2` buffs instead of `1` | **Path B Sharp Sting:** applies `Drenched` `2t` + `-20%` Def); *Cherry-Cup Liquid Medicine* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks); *Warm-Blanket Triage Ward* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `"Little Pinch!" Syringe Poke` | `0 Pep` (`+2`), Clobber | 1 Foe | `Parts 3.5s` | Brisk nurse jab: light Clobber hit, exposing `+15%` Crit Rate against that foe (`1t`). | 
| **Skill 1 (R1)** | `Deedee Makes It Better` | `2 Pep`, Support | 1 Ally | `Parts 5.0s` | Snappy `25%` heal + clears all debuffs (if any debuff cleared, target gains `+20%` Attack, `2t`). **Overpep (`4p`):** Heals and cleanses **2 Allies**. | 
| **Skill 2 (R1)** | `Alcohol-Swab Wipe` | `2 Pep`, Drench | 1 Foe | `Parts 5.0s` | Tears open a crisp antiseptic pad and swabs the monster clean: standard Drench hit, strips `1` positive buff (answering Ch. 1 *Muffin-Tin Crown*), and inflicts `-15%` Attack (`2t`). **Overpep (`4p`):** Swabs an **Enemy Row**. | 
| **Skill 3 (R2)** | `Cherry-Cup Liquid Medicine` *(Updated)* | `3 Pep`, Support | Whole Party | `Parts 7.0s` | Passes tiny plastic nurse dosing cups of cherry-pink liquid medicine down the line (`"Take it all, no faces!"`): `15%` party heal and clears `Slow`, `Fatigue`, and `Bleed`. **Overpep (`5p`):** Heal rises to `25%` and converts full overheal into *Clean Bill* shields. | 
| **Skill 4 (R3)** | `Warm-Blanket Triage Ward` *(Replaced)* | `4 Pep`, Support | 2 Allies | `Parts 7.0s` | Clicks stethoscope on, wraps two allies in fresh hospital warmer-cabinet cotton blankets, and snaps triage bands onto their wrists (`3`-round CD): `10%` HP regen (`3t`) + once-per-cast `1 HP` fatal hit protection. **Overpep (`6p`):** Triages the **whole party**. | 
| **Capstone (R4)** | `To the Moon & Back` | `6 Pep`, Sizzle | 1 Ally (KO or Live) & All Foes | `Parts 10.0s Event` | Full moon rises overhead: revives a KO'd ally at `80% HP` (or heals a living ally `100%`), then washes all monsters in a heavy AoE Sizzle wave (`-2` Composure). | 

#### Vibe 2 (Unlocked Ch. 5): Neat Freak

* **Role & Lean:** Buff-Stripper, Hazard & Bleach-Suds Controller (`Tempo`: `+15% Speed`)

* **Subtitles:** `Crumb Spotter` -> `Bleach Marshal` -> `Supreme Suds Terminator ★`

* **Trait `Spotless Floor`:** Deedee's first Composure shave each round against a `Drenched` foe removes `+1` extra pip.

* **Quirk A (`Car-Crumb Vacuum`):** Stripping an enemy buff or hazard grants the party `+15%` Attack (`1t`).

* **Quirk B (`Spit Shine`):** Foes `Drenched` by Deedee take `+30%` bonus damage from the next ally Clobber hit.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Wet-Floor Hazard* (**Path A Extra Suds:** triggers on `3` foes instead of `2` | **Path B Caution Cone:** pushes slipping foes `20` ticks back); *"Lift Your Feet!" Vacuum Ram* (**Path A Deep Suction:** cracks `10%` base Def permanently once/fight | **Path B Carpet Lines:** pulls Deedee `15` ticks forward per buff sucked); *Twisted-Towel Laundry Snap* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Toilet-Brush Bleach Blitz* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Windex Spritz` | `0 Pep` (`+2`), Drench | 1 Foe | `Parts 3.5s` | Blue Windex spray to the face: light Drench (`Drenched`) and `-15%` enemy accuracy (`2t`). | 
| **Skill 1 (R1)** | `Twisted-Towel Laundry Snap` *(Replaced)* | `2 Pep`, Clobber | 1 Foe | `Parts 5.0s` | Twists a freshly washed heavy bath towel into a tight rope and cracks it squarely across the monster (`SNAP!`): standard physical Clobber hit, strips `1` Evasion/Speed buff, and inflicts `Slow` (`-20%` Speed, `2t`). **Overpep (`4p`):** Snaps across an **Enemy Row**. | 
| **Skill 2 (R1)** | `Wet-Floor Hazard` | `3 Pep`, Drench | Enemy Floor | `Parts 5.0s` | Places mop bucket and yellow wet-floor sign: next `2` melee monsters slip for light Clobber chip and `-25%` outgoing damage on that act. **Overpep (`5p`):** Also `Drenches` the Front row immediately on cast. | 
| **Skill 3 (R2)** | `Toilet-Brush Bleach Blitz` *(Replaced)* | `3 Pep`, Drench | Enemy Row | `Parts 7.0s` | Snaps on yellow rubber gloves, dunks a stiff toilet brush into foaming lemon-bleach water, and flicks a stinging spray across an Enemy Row: standard Drench hit (`Drenched`, `2t`) and `-15%` Defense (`2t`). **Overpep (`5p`):** Splashes **all foes** and dissolves `1` hazard on the party's floor. | 
| **Skill 4 (R3)** | `"Lift Your Feet!" Vacuum Ram` *(Replaced)* | `4 Pep`, Clobber | 1 Foe | `Parts 7.0s` | Lowers reading glasses and rams a heavy upright vacuum cleaner straight over the monster's ankles: heavy Clobber hit that sucks **all** positive buffs clean off `1` foe (`+25%` power per buff removed; if `0` buffs, inflicts `-25%` Defense, `2t`). **Overpep (`6p`):** Splashes `50%` damage and buff-suction to adjacent foes. | 
| **Capstone (R4)** | `Power-Washer Suds Tsunami` *(Replaced)* | `5 Pep`, Drench | All Foes | `Parts 10.0s Event` | Triggers a high-pressure driveway power-washer wand (`"NOBODY TRACKS MUD IN THIS HOUSE!"`), blasting a towering blue-and-white soapy deluge across the stage before a giant rubber squeegee wipes the screen clean: strips all buffs off every foe, clears party hazards, and deals heavy AoE Drench (`Drenched`). | 

#### Vibe 3 (Unlocked Ch. 12): Home Cook

* **Role & Lean:** Feast Hostess, Party Regen & Pep Battery (`Support`: `+15%` outgoing heals and shields)

* **Subtitles:** `Muffin-Tin Baker` -> `Sunday-Roast Pro` -> `Holiday Feast Matriarch ★`

* **Trait `"Did You Eat?"`:** Allies holding the *Stuffed* buff deal `+15%` damage and take `10%` less damage.

* **Quirk A (`Tupperware Send-Off`):** Single-target heals/buffs bounce at `50%` to a second ally (`50%` chance; `100%` at `7+ Pep`).

* **Quirk B (`"Everything Gives Me Gas"`):** When *Stuffed* expires on an ally, it pops for `+1 Pep` to that ally.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Warm Apple Muffins* (**Path A Fresh Out of the Tin:** adds `15% Max HP` shield | **Path B Cinnamon Spice:** *Stuffed* lasts `3t`); *Wine O'Clock Pour* (**Path A Heavy Pour:** grants `+3 Pep` instead of `+2` | **Path B Splash Zone:** inflicts `Drenched` `2t` on hit row); *Tupperware Leftover Pack* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Broiled-Until-Certain Salmon* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Wooden-Spoon Taste Test` | `0 Pep` (`+2`), Sizzle | 1 Foe | `Parts 3.5s` | Warm wooden-spoon smack (light Sizzle) + sneaks a sample to a random ally (*Stuffed*, `2t`). | 
| **Skill 1 (R1)** | `Tupperware Leftover Pack` | `2 Pep`, Support | 1 Ally | `Parts 5.0s` | Snaps a burping plastic lid onto a warm meal for `1` ally: `20%` heal, `15% Max HP` shield, and *Stuffed* (`2t`). **Overpep (`4p`):** Packs leftovers for **2 Allies**. | 
| **Skill 2 (R1)** | `Warm Apple Muffins` | `3 Pep`, Sizzle | Whole Party | `Parts 5.0s` | Pulls a steaming 12-cup pan of cinnamon-apple muffins from the oven: `15%` party heal + *Stuffed* (`2t`; melee attackers take light Sizzle burn). **Overpep (`5p`):** Also scorches the **Front Enemy Row** with `Toasty` steam. | 
| **Skill 3 (R2)** | `Wine O'Clock Pour` | `3 Pep`, Drench | Enemy Row & 1 Ally | `Parts 7.0s` | Light Drench splash on one Enemy Row (`-15%` Evasion, `2t`) while pouring `+2 Pep` to the lowest-Pep ally. **Overpep (`5p`):** Grants `+2 Pep` to **2 Allies** and `Drenches` the row. | 
| **Skill 4 (R3)** | `Broiled-Until-Certain Salmon` *(Replaced)* | `4 Pep`, Sizzle | Enemy Row | `Parts 7.0s` | Spots a trace of medium-rare pink (`"Put it back in, that is raw!"`) and cranks the oven broiler to volcanic well-done heat: standard Sizzle blast across an Enemy Row (`Toasty`, `2t`, and `-15%` Attack) while granting *Stuffed* allies `+20%` Crit Rate (`2t`). **Overpep (`6p`):** Scorches **all foes** and extends active *Stuffed* buffs by `+1t`. | 
| **Capstone (R4)** | `Full-House Sunday Dinner` | `6 Pep`, Support | Whole Party | `Parts 10.0s Event` | Rolls out the 8-seat dining table (plus one extra place!) for `2` rounds: at the start of every ally's turn, they heal `15% HP`, gain `+1 Pep`, and gain `+20%` to Atk, Def, or Speed. | 

### 4.5 TNB: The Ceramicist, Street Skater & Pizza Connoisseur

#### Vibe 1 (Starting Vibe, Ch. 2 LA): Ceramicist

* **Role & Lean:** Earthen Shielder, Kiln Healer & Reflective Alchemist (`Support`: `+15%` outgoing heals and shields)

* **Subtitles:** `Pinch-Pot Dabbler` -> `Spring-Street Potter` -> `Master of Kintsugi ★`

* **Trait `Wet Clay to Stoneware`:** TNB's shields absorb `+20%` Clobber damage; any Sizzle cast vitrifies active clay shields into *Fired Glaze* (reflects `30%` damage taken).

* **Quirk A (`Coaster Policy`):** Shielded allies deal `+15%` bonus Sizzle, Drench, and Razzle damage.

* **Quirk B (`Kintsugi Gold Seam`):** When an ally's shield breaks, they heal `15% HP` and gain Razzle-detonating strikes (`1t`).

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Center the Bowl* (**Path A Thick Wall:** shield rises to `40% Max HP` | **Path B Smooth Spin:** pulls target ally `15` ticks forward); *Three-AM Kiln Firing* (**Path A Cone-Ten Heat:** `-20%` foe Def on Toasty targets | **Path B Studio Warmth:** heals *Fired Glaze* holders `15% HP`); *Bisque-Shard Sling* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Stoneware Slip Splash* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Wheel-Thrown Lump` | `0 Pep` (`+2`), Clobber | 1 Foe | `Parts 3.5s` | Launches wet clay off the wheel: light Clobber hit and `-10%` Speed (`2t`, *Wet Clay*). | 
| **Skill 1 (R1)** | `Bisque-Shard Sling` *(NEW - LA R1 Offense)* | `2 Pep`, Sizzle/Clobber | 1 Foe | `Parts 5.0s` | Skips a hot kiln-fired bisque test tile off the monster (giving 3-hero LA Chapters 2 & 4 immediate Rank-1 offense + sustain): standard Sizzle/Clobber hit (`Toasty`, `2t`) and heals the lowest-HP ally `15% Max HP`. **Overpep (`4p`):** Sweeps an **Enemy Row** and heals `2` allies `15%`. | 
| **Skill 2 (R1)** | `Center the Bowl` | `3 Pep`, Support | 1 Ally | `Parts 5.0s` | Spins a pottery wheel beneath an ally (`"It is a bowl, it just does not know yet"`): `30% Max HP` clay shield + clears Toasty and Bleed. **Overpep (`5p`):** Shapes `25%` clay shields onto **2 Adjacent Allies**. | 
| **Skill 3 (R2)** | `Stoneware Slip Splash` *(NEW)* | `3 Pep`, Drench/Clobber | Enemy Row | `Parts 7.0s` | Sloshes a studio bucket of wet clay slip across an Enemy Row: standard Drench/Clobber hit (`Drenched`, `2t`) and `-15%` Defense (`2t`). **Overpep (`5p`):** Hits **all foes** and slows them `20%`. | 
| **Skill 4 (R3)** | `Three-AM Kiln Firing` | `4 Pep`, Sizzle | All Foes & Party | `Parts 7.0s` | Opens the glowing Spring Street loft kiln: standard AoE Sizzle (`Toasty`), vitrifies all party clay shields into *Fired Glaze*, and grants party `+15%` Attack (`2t`). **Overpep (`6p`):** Grants `15%` clay shields first, then fires them into *Fired Glaze*. | 
| **Capstone (R4)** | `Colossal Speckled-Clay Planter` *(Updated)* | `5 Pep`, Clobber/Razzle | Party Field | `Parts 10.0s Event` | Sets down a massive, minimalist Spring-Street speckled stoneware floor planter (`"It is functional"`): absorbs the next `2` enemy attacks whole, then shatters along golden kintsugi seams into heavy AoE Clobber/Razzle (`-2` Composure; auto-shatters after `4` rounds). | 

#### Vibe 2 (Unlocked Ch. 5): Longboarder

* **Role & Lean:** Car-Free Street Tactician & Transit Rescuer (`Tempo`: `+15% Speed`)

* **Subtitles:** `Sidewalk Pusher` -> `Baxter-Hill Bomber` -> `Car-Free Street Legend ★`

* **Trait `Carving Momentum`:** Multimodal flow cuts TNB's Basic Action Recovery Ticks by `15%`.

* **Quirk A (`TAP-Card Transfer`):** TNB's buffs last `+1` extra turn, grant `+10%` Evasion, and pull the slowest ally `15` ticks forward (`1/round`).

* **Quirk B (`No Car, No Tickets`):** Immune to Slow; the first time TNB detonates `Dazzled` on a foe, it cracks `10%` base Defense for the rest of the fight.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *E-Bike Tag-Along* (**Path A Pedal Assist:** `+1` Pep to target ally | **Path B Tandem Lane:** copies Speed buff to TNB); *Waymo Tailgate Rescue* (**Path A Full Lidar:** inflicts `Dazzled` alongside `Blind` | **Path B Smooth Drop-Off:** revived/healed ally gains `25%` shield); *Metro TAP-Card Hop* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Crosswalk Kickturn Spray* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Longboard Push & Carve` | `0 Pep` (`+2`), Clobber | 1 Foe | `Parts 3.5s` | Rolls past effortlessly with iced coffee in hand: light Clobber hit with ultra-fast Recovery (`-15%` wait). | 
| **Skill 1 (R1)** | `E-Bike Tag-Along` | `2 Pep`, Support | 1 Ally | `Parts 5.0s` | Scans handlebar QR code for an ally: clears debuffs, blocks the next `1` debuff (*Fresh Ride*), and grants `+15%` Speed, Attack, and Defense (`2t`). **Overpep (`4p`):** Unlocks e-bikes for **2 Allies**. | 
| **Skill 2 (R1)** | `Metro TAP-Card Hop` *(NEW)* | `2 Pep`, Support | 1 Ally | `Parts 5.0s` | Taps blue transit card with a clean beep: safely swaps `1` ally between Front/Back row, pulls them `20` ticks forward, and grants `+20%` Evasion (`2t`). **Overpep (`4p`):** Pulls **2 Allies** `20` ticks forward. | 
| **Skill 3 (R2)** | `Crosswalk Kickturn Spray` *(NEW)* | `3 Pep`, Clobber/Razzle | Enemy Row | `Parts 7.0s` | Sharp urethane-wheel powerslide kicking reflective street grit across an Enemy Row: standard Clobber/Razzle hit (`Dazzled`) and `15`-tick pushback. **Overpep (`5p`):** Sweeps **all foes** (`20`-tick pushback). | 
| **Skill 4 (R3)** | `Waymo Tailgate Rescue` | `4 Pep`, Razzle | All Foes & 1 Ally | `Parts 7.0s` | Self-driving SUV spins roof lidar for an AoE Razzle flash (`Blind`, `1t` on all foes) while popping the door to revive a KO'd ally at `40% HP` (or equalize HP with healthiest ally). **Overpep (`6p`):** Revives at `70% HP` (or heals both `20%` after equalizing). | 
| **Capstone (R4)** | `Baxter Hill Longboard Express` | `5 Pep`, Razzle | All Foes & Party | `Parts 10.0s Event` | Bombs steep Baxter Street beside an LA Metro train: heavy AoE Razzle (`Dazzled`), doubles and refreshes all active *E-Bike* buffs (`2t`), and adds `+20%` Tag Team Gauge. | 

#### Vibe 3 (Unlocked Ch. 12): Pizza King *(Updated Canon Override, ID `tnb_scream`)*

* **Role & Lean:** Slice-Escalating Saboteur & Debuff Executioner (`Striker`: `+15% Attack`)

* **Subtitles:** `Has a Coupon` -> `Has a Guy` -> `Has a Reservation ★`

* **Trait `"Never Met a Bad Slice"`:** `+30%` damage and `+1` Composure shave against foes carrying `Greased`, `Slow`, or any Racket debuff.

* **Quirk A (`Late-Night Box Stack`):** TNB gains `+20%` Evasion against debuffed foes.

* **Quirk B (`Save Me a Corner Piece`):** KOs or Composure Breaks refund `+2 Pep` to TNB (`1/round`).

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *You Gotta Fold It* (**Path A Extra Napkins:** cleanses `1` self/adjacent ally debuff | **Path B Hot Oil Drip:** also applies `Toasty` `2t`); *Chicago Cheese Pull* (**Path A Stuffed Crust:** allies gain `15% Max HP` shield | **Path B Extra Mozzarella:** `-25%` foe Speed instead of `-15%`); *Pizza-Wheel Slice Cut* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Brick-Oven Peel Toss* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Fridge-Light Cold Slice` *(Replaced)* | `0 Pep` (`+2`), Razzle | 1 Foe | `Parts 3.5s` | Cracks open a refrigerator door in a golden midnight halo and pulls out a cold foil-wrapped leftover pizza slice (`"better cold anyway"`): light Razzle hit (`Dazzled`, `2t`). | 
| **Skill 1 (R1)** | `You Gotta Fold It` | `2 Pep`, Racket | 1 Foe | `Parts 5.0s` | Crisp folded NY slice slap: standard Racket hit and inflicts *Greased* (`-30%` accuracy and `-30%` damage on foe's next hit; faster or *Airborne* allies auto-crit it). **Overpep (`4p`):** Slaps an **Enemy Row** with *Greased*. | 
| **Skill 2 (R1)** | `Pizza-Wheel Slice Cut` *(Replaced)* | `3 Pep`, Sizzle/Clobber | 1 Foe | `Parts 5.0s` | Rolls a gleaming stainless-steel rotary pizza wheel cleanly across a blistering-hot pie (`"eight even slices"`): standard Sizzle/Clobber hit, `Toasty` (`2t`), and slices `-20%` Defense (`2t`, enabling TNB's `2+` debuff Capstone solo). **Overpep (`5p`):** Cross-cuts an **Enemy Row**. | 
| **Skill 3 (R2)** | `Chicago Cheese Pull` | `4 Pep`, Racket | All Foes | `Parts 7.0s` | Stretches an endless deep-dish mozzarella whip across every monster: standard AoE Racket, `-15%` Speed (*Strung Up*, `2t`), and pulls the next ally `20` ticks forward. **Overpep (`6p`):** Pulls **2 Allies** `20` ticks forward and shaves `1` Composure on `Greased` foes. | 
| **Skill 4 (R3)** | `Brick-Oven Peel Toss` | `4 Pep`, Sizzle/Clobber | Enemy Row | `Parts 7.0s` | Slides a long wooden pizza peel under an Enemy Row and flips: heavy Sizzle/Clobber row hit and extends all active debuffs on hit foes by `+1` turn. **Overpep (`6p`):** Hits **all foes** and swaps Front/Back rows. | 
| **Capstone (R4)** | `Compliments of the Chef` | `6 Pep`, Racket | 1 Foe | `Parts 10.0s Event` | Produces a gourmet Pizzana box in candlelit dining ambiance, delivers a deadpan pie-in-the-face, and gives a polite bow: capstone Racket hit dealing `1.5x` damage (`-2` Composure) against a foe with `2+` debuffs. | 

### 4.6 Nara: The Forty-Pound Labradoodle (`strict_quadruped`, Zero Spoken Lines)

#### Vibe 1 (Starting Vibe, Ch. 2 LA): Attached Pup

* **Role & Lean:** Nervous Evasion Skirmisher & Panic-Splash Detonator (`Tempo`: `+15% Speed`)

* **Subtitles:** `Porch-Step Waiter` -> `Vacuum Survivor` -> `Stage-Five Clinger ★`

* **Trait `Nervous Vibrations`:** Gains `+3%` Evasion per unspent Pep held (up to `+30%`; half vs AoE).

* **Quirk A (`Velcro Shadow`):** Dodging an attack makes Nara dart to an ally's side (`+1 Pep` and `Drenches` the attacker, `1/round`).

* **Quirk B (`Pressed Against Your Shins`):** `50%` of any active Speed buff percentage on Nara is added to her Attack.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Jittery Shake-It-Off* (**Path A Soaking Coat:** `-20%` foe Attack `1t` on Drenched foes | **Path B Zoomies:** `+25%` Speed `2t` to Nara); *Vacuum-Cleaner Bolt!* (**Path A Behind Tata:** chosen ally also gains `-35%` AoE taken `1t` | **Path B Dust Cloud:** `Blind` `1t` on primary target); *Clingy Shin-Lean* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Doorbell Panic Bark* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Startled Water-Bowl Flip` | `0 Pep` (`+2`), Drench | 1 Foe | `Parts 3.5s` | Jumps on all fours at a sudden noise and flips her water bowl: light Drench hit (`Drenched`, `2t`). | 
| **Skill 1 (R1)** | `Clingy Shin-Lean` *(NEW)* | `2 Pep`, Drench | 1 Ally & 1 Foe | `Parts 5.0s` | Trots tight against an ally's legs while flicking wet paws at a foe: light Drench hit on foe, pulls ally `15` ticks forward, and grants both `+20%` Evasion (`2t`). **Overpep (`4p`):** Also grants both a `15% Max HP` shield. | 
| **Skill 2 (R1)** | `Jittery Shake-It-Off` | `3 Pep`, Drench | All Foes | `Parts 5.0s` | Full-body quadruped spray shake: leaves **every monster** `Drenched` (`2t`), clears Nara's debuffs, and grants her `+25%` Evasion (`1t`). **Overpep (`5p`):** Also clears `1` debuff from every ally. | 
| **Skill 3 (R2)** | `Vacuum-Cleaner Bolt!` | `3 Pep`, Clobber | Enemy Row | `Parts 7.0s` | Spots an upright vacuum and scrambles on all fours, kicking debris across an Enemy Row: light Clobber hit, `-20%` foe accuracy (`2t`), and Nara takes `-50%` AoE damage (`1t`). **Overpep (`5p`):** Pushes hit row `15` ticks back. | 
| **Skill 4 (R3)** | `Doorbell Panic Bark` *(NEW)* | `4 Pep`, Racket | 1 Foe | `Parts 7.0s` | Ears perk at a phantom doorbell and Nara unleashes a frantic quadruped bark flurry: heavy Racket hit, `25`-tick pushback, and if it triggers a Detonation, reapplies `Drenched` afterward. **Overpep (`6p`):** Hits an **Enemy Row**. | 
| **Capstone (R4)** | `"Don't Leave Me!" Meltdown` | `5 Pep`, Drench/Racket | All Foes | `Parts 10.0s Event` | Front-door separation howl and rapid quadruped circles: heavy AoE Drench/Racket hit that detonates **every** `Toasty` and `Dazzled` state across all foes at once. | 

#### Vibe 2 (Unlocked Ch. 5): Guard Dog

* **Role & Lean:** Pursuit Hunter, Row Puller & Buff Snatcher (`Striker`: `+15% Attack`)

* **Subtitles:** `Window Tree-Growler` -> `Porch Patrol Officer` -> `Alpha Block Guardian ★`

* **Trait `Locked On the Gold Ball`:** Hitting the same foe twice marks it *My Toy* (`+20%` Clobber taken + free Nara chase bite when pushed on timeline, `1/round`).

* **Quirk A (`Sandbox Clue Digger`):** Digs up a bonus neighborhood item (`Pep Bone`, `Squeaky Toy`, or `Chicken Strip`) at battle start and on Boss Break.

* **Quirk B (`Forty-Pound Counterweight`):** Ally hits against *My Toy* pull Nara `15` ticks forward (`1/round`).

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Relentless Tug-of-War* (**Path A Jaw Lock:** `-30%` Def instead of `-25%` | **Path B Shake Loose:** shaves `1` Composure vs shielded/buffed foes); *"No Take, Only Throw!"* (**Path A Share the Ball:** grants stolen buff to an ally too | **Path B Victory Trot:** `+25%` Speed `2t`); *Backyard Squirrel Lunge* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Porch-Rail Perimeter Bark* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Grip-Chicken Snap` | `0 Pep` (`+2`), Clobber | 1 Foe | `Parts 3.5s` | Quick quadruped lunge snap: light Clobber hit; heals Nara `5% HP` if the foe carries any debuff. | 
| **Skill 1 (R1)** | `Backyard Squirrel Lunge` *(NEW)* | `2 Pep`, Clobber | 1 Foe (Any Row) | `Parts 5.0s` | Bounds across the grass on all fours toflush a hiding target: standard Clobber hit, pulls a Back-row foe to **Front**, and immediately marks it *My Toy*. **Overpep (`4p`):** Also inflicts `Slow` (`2t`) and `-1` Composure on Back-row Hexers. | 
| **Skill 2 (R1)** | `Relentless Tug-of-War` | `3 Pep`, Clobber | 1 Foe | `Parts 5.0s` | Clamps down on all fours and tugs back: standard Clobber hit, `-25%` Attack and Defense (`2t`), and yanks foe out of any stance. **Overpep (`5p`):** Sweeps the **Front Row** with `-25%` Attack and Defense. | 
| **Skill 3 (R2)** | `"No Take, Only Throw!"` | `3 Pep`, Clobber | 1 Foe | `Parts 7.0s` | Clenches Lachlan's gold tennis ball and rips `1` positive buff off the foe onto Nara (if foe has `0` buffs, Nara gains `+35%` Attack, `2t`). **Overpep (`5p`):** Strikes twice and shares `+25%` Attack with an adjacent ally. | 
| **Skill 4 (R3)** | `Porch-Rail Perimeter Bark` *(NEW)* | `4 Pep`, Clobber/Racket | Enemy Row | `Parts 7.0s` | Paces the porch line on all fours with deep warning barks: standard Clobber/Racket sweep on an Enemy Row (`-15%` Speed, `2t`) and enters a counter-bite stance (`2t`). **Overpep (`6p`):** Hits **all foes**. | 
| **Capstone (R4)** | `Stunt-Double Squirrel Intercept` | `6 Pep`, Clobber | 1 Foe | `Parts 10.0s Event` | StudioWatch vest glints as Nara pounces three times on all fours: `3`-hit capstone Clobber ignoring shields and Evasion (`+40%` damage vs *My Toy* or *Flustered*). | 

#### Vibe 3 (Unlocked Ch. 12): Picky Princess

* **Role & Lean:** Pampered Pacifier, Plate-Sharer & Morale Support (`Support`: `+15%` outgoing heals and shields)

* **Subtitles:** `Bowl Snubber` -> `Plate Bandit` -> `Forbidden Couch Royalty ★`

* **Trait `High Standards`:** Allies who heal or buff Nara gain `+1 Pep` and `+15%` Crit Rate (`2t`, `1/round`).

* **Quirk A (`Belly-Rub Tax`):** Taking an unshielded hit over `20% Max HP` grants allies `+15%` Speed to fuss over her (`1/round`).

* **Quirk B (`Allowed on the Couch`):** Single-target buffs applied to Nara mirror at `50%` onto the lowest-HP ally.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Weaponized Puppy Eyes* (**Path A Tragic Tilt:** `-45%` foe damage next turn | **Path B Guilt Trip:** foe also loses `15` ticks); *"Only Off Your Plate"* (**Path A Prime Cut:** `+25%` Crit Damage added | **Path B Clean Plate:** clears `1` debuff from both); *Floor-Kibble Nose Shove* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Velvet-Cushion Claim* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Unimpressed Sniff` | `0 Pep` (`+2`), Racket | 1 Foe | `Parts 3.5s` | Sniffs monster like lukewarm kibble and turns nose away: light Racket hit, `-20%` foe next-hit damage (*Snubbed*). | 
| **Skill 1 (R1)** | `Floor-Kibble Nose Shove` *(NEW)* | `2 Pep`, Racket | 1 Foe | `Parts 5.0s` | Nudges a plain dog-food bowl disdainfully into the foe's shins: standard Racket hit, `-20%` Defense (`2t`), and transfers `1` debuff off Nara onto the monster. **Overpep (`4p`):** Splashes across an **Enemy Row**. | 
| **Skill 2 (R1)** | `Weaponized Puppy Eyes` | `3 Pep`, Racket | 1 Foe | `Parts 5.0s` | Devastating soulful stare from all fours: light Racket hit, foe refuses to target Nara and deals `-35%` damage next turn (`-1` Composure vs buffed foes, `-2` on Pet Peeve/Detonation). **Overpep (`5p`):** Charms an **Enemy Row**. | 
| **Skill 3 (R2)** | `"Only Off Your Plate"` | `3 Pep`, Sizzle | 1 Ally & Nara | `Parts 7.0s` | Ally shares warm table food with Nara: both heal `30% Max HP`, gain `10% Max HP` shields, and gain `+20%` Attack (`2t`). **Overpep (`5p`):** Includes a **second Ally** in the snack share. | 
| **Skill 4 (R3)** | `Velvet-Cushion Claim` *(NEW)* | `4 Pep`, Support | Whole Party | `Parts 7.0s` | Hops onto the best sofa cushion, circles three times, and curls up royally: grants party `+15%` Speed and `+15%` Crit Rate (`2t`) and clears `Slow` and `Fatigue`. **Overpep (`6p`):** Also grants `15% Max HP` shields to the party. | 
| **Capstone (R4)** | `Eighth-Chair Pie-Crust Decree` | `5 Pep`, Racket | All Foes & Party | `Parts 10.0s Event` | Paws up onto her own dining chair with an expectant bark: shaves `1` Composure pip from **every monster**, cleanses all Mental statuses from the party, and pulls all allies `20` ticks forward. | 

### 4.7 Boppy: The Rikers Bastion, Garden Pyromancer & Sound Skipper

*(Canon Lock: Fishing rod and boat gear appear **strictly** in `Boat Angler`, never in `The Dep` or `Pepper Boss`.)*

#### Vibe 1 (Starting Vibe, Ch. 3 LI): The Dep

* **Role & Lean:** Immovable Taunt Bastion & Thorns Tank (`Guard`: `+15% Max HP`, `+15% Defense`)

* **Subtitles:** `Sofa Sentry` -> `Rikers Lineup Boss` -> `Immovable Gold Warden ★`

* **Trait `Boppy Speed`:** Immune to timeline pushback while above `50% HP`; passive `+40%` aggro weight.

* **Quirk A (`"Gold Like My Teeth"`):** Once per battle, survive a lethal hit at `1 HP` and immediately gain `+3 Pep`.

* **Quirk B (`"The Mailbox Moved"`):** Boppy's counterattacks inherit the damage flavor and status rider of his last used Skill.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *"Nobody Gets Past Me!"* (**Path A Iron Cuff:** counter-grumble inflicts `-15%` Def | **Path B Shift Commander:** adjacent allies gain `+20%` Def); *1970 Cross-Country Story* (**Path A Uphill Mile:** shaves `1` Composure pip on cast | **Path B Second Wind:** Boppy heals `20% HP` while rambling); *Brass-Keyring Jingle* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Cellblock Roll-Call Whistle* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Warden's Nightstick Rap` | `0 Pep` (`+2`), Clobber | 1 Foe | `Parts 3.5s` | Raps wooden nightstick across foe's shin (`"Back behind the line!"`): light Clobber hit + `-15%` foe Attack (`1t`). | 
| **Skill 1 (R1)** | `Brass-Keyring Jingle` *(NEW)* | `2 Pep`, Clobber/Racket | 1 Foe | `Parts 5.0s` | Swings heavy warden keyring: standard Clobber/Racket hit, `-20%` Defense (`2t`), and ends enemy `Guard Stance`. **Overpep (`4p`):** Rattles an **Enemy Row** (`-20%` Def on row). | 
| **Skill 2 (R1)** | `"Nobody Gets Past Me!"` | `3 Pep`, Racket | Self | `Parts 5.0s` | Takes signature Rikers stance (`2t`): locks single-target enemy aggro onto Boppy, `+35%` Defense, and answers hits with a grumpy Racket counter. **Overpep (`5p`):** Also grants a `25% Max HP` shield and `3t` duration. | 
| **Skill 3 (R2)** | `Cellblock Roll-Call Whistle` *(NEW)* | `3 Pep`, Racket | Enemy Row | `Parts 7.0s` | Blasts brass warden whistle (`"SINGLE FILE!"`): standard Racket wave on an Enemy Row, `-20%` Attack (`2t`), and prevents row-swaps (`2t`). **Overpep (`5p`):** Hits **all foes** and pushes them `15` ticks back. | 
| **Skill 4 (R3)** | `1970 Cross-Country Story` *(Retuned)* | `3 Pep`, Racket | 1 Foe | `Parts 7.0s` | Retells passing the field on the final hill: standard Racket hit, slows both Boppy and the foe `20%` (`2t`), locks that foe's single-target aggro onto Boppy (`2t`), and inflicts `Fatigue`. **Overpep (`5p`):** Boppy skips the self-slow and shaves `1` Composure pip. | 
| **Capstone (R4)** | `Warden's Iron Gate` | `5 Pep`, Clobber | Whole Party | `Parts 10.0s Event` | Gleaming brass-and-iron Rikers gates slam down in front of the family (`2` rounds): party takes `-40%` damage from AoE attacks, and any melee attacker takes a heavy Clobber counter from Boppy. | 

#### Vibe 2 (Unlocked Ch. 5): Pepper Boss

* **Role & Lean:** Self-Heated Pyromancer & Burn Detonator (`Striker`: `+15% Attack`)

* **Subtitles:** `Garden Nibbler` -> `1989 Pickle Keeper` -> `Five-Alarm Iron Gut ★`

* **Trait `"My Stomach Is Doing Something"`:** `-30%` Sizzle damage taken; while *Spiced Up* or holding any burn/self-heat, Boppy gains `+25%` Attack.

* **Quirk A (`"The Hose Flinched"`):** Boppy's Sizzle burn ticks (`Toasty` / `Five-Alarm Burn`) can Critically Hit.

* **Quirk B (`No Reach for Water`):** Triggering `Steam Cloud!` refunds `+2 Pep` to Boppy (`1/round`).

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *"It's Nothing, It's Fine" Chomp* (**Path A Extra Raw:** `+25%` Crit Rate during *Spiced Up* | **Path B Share a Jar:** grants `+20%` Sizzle bonus to an ally too); *1989 Pickle-Jar Bomb* (**Path A Vintage Brine:** pre-applies `Toasty` if target had none | **Path B Melted Armor:** `-30%` Def on Five-Alarm targets); *Crushed-Flake Finger Flick* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Back-Porch Scoville Dare* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Seeds of Trouble` | `0 Pep` (`+2`), Sizzle | 1 Foe | `Parts 3.5s` | Flicks homegrown chili seeds: light Sizzle hit (`Toasty`, `2t`). | 
| **Skill 1 (R1)** | `"It's Nothing, It's Fine" Chomp` | `2 Pep`, Sizzle | Self | `Parts 5.0s` | Munches a raw garden pepper while blaming the humidity: heals Boppy `20% HP` and grants *Spiced Up* (`3t`: `+30%` Sizzle damage + melee attackers get burned). **Overpep (`4p`):** Immediately bursts a `Toasty` Sizzle ring onto the **Front Row**. | 
| **Skill 2 (R1)** | `Crushed-Flake Finger Flick` *(NEW)* | `3 Pep`, Sizzle | 1 Foe | `Parts 5.0s` | Snaps dried habanero flakes into a monster's eyes: heavy single-target Sizzle hit (`Toasty`, `2t`) and spreads `Toasty` to adjacent foes. **Overpep (`5p`):** Also triggers `1` immediate burn tick across all `Toasty` foes. | 
| **Skill 3 (R2)** | `1989 Pickle-Jar Bomb` | `4 Pep`, Sizzle | All Foes | `Parts 7.0s` | Hurls the prized 1989 Mason jar: standard AoE Sizzle; every `Toasty` foe upgrades to *Five-Alarm Burn* (`2x` burn damage and `-20%` Defense, `2t`). **Overpep (`6p`):** Applies `Toasty` first, then upgrades **all** foes straight to *Five-Alarm Burn*. | 
| **Skill 4 (R3)** | `Back-Porch Scoville Dare` *(NEW)* | `4 Pep`, Sizzle/Racket | 1 Foe | `Parts 7.0s` | Dares the monster (`"Try one, it is sweet!"`): heavy Sizzle/Racket hit, `-25%` Attack (`2t`), `Toasty`, and `-1` Composure if Boppy is *Spiced Up*. **Overpep (`6p`):** Hits an **Enemy Row**. | 
| **Capstone (R4)** | `The Ghost One That Looks Back` | `6 Pep`, Sizzle | All Foes | `Parts 10.0s Event` | Unleashes the forbidden back-garden ghost pepper in a roaring cone: heavy AoE Sizzle (`-2` Composure) and triggers `2` full burn ticks immediately on every burning foe without consuming their burns. | 

#### Vibe 3 (Unlocked Ch. 12): Boat Angler *(Long Island Sound Skipper)*

* **Role & Lean:** Scaling Sound Skipper, Row Hooker & AoE Nuker (`Striker`: `+15% Attack`)

* **Subtitles:** `Deckhand Fibber` -> `Sound Skipper` -> `Admiral of the Big One ★`

* **Trait `"It Was THIS Big!"`:** Each Angler action adds `+1` *Whopper Tally* (max `4`), widening AoEs at `2+` Tally.

* **Quirk A (`2006 Lucky Boat Lure`):** Pulling or pushing an enemy shaves `+1` Composure and applies `Drenched` (`1/round`).

* **Quirk B (`Star in Grace's Key`):** Starts every battle with `+2` stacks of any stacking Vibe counter active.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Lead-Sinker Boat Slam* (**Path A Heavy Tackle:** `-20%` Def `2t` | **Path B Double Hook:** builds `+2` Tally instead of `+1`); *Trophy Striper Haul* (**Path A Ice-Chest Keep:** heals Boppy `15% HP` | **Path B High Wake:** pushes hit foes `15` ticks back); *Chum-Bucket Wake Splash* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Twin-Throttle Sound Swell* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Choppy-Water Cast` | `0 Pep` (`+2`), Drench | 1 Foe (Any Row) | `Parts 3.5s` | Casts saltwater rod off the rail: light Drench (`Drenched`), hooks a Back-row foe into **Front**, and builds `+1` *Whopper Tally*. | 
| **Skill 1 (R1)** | `Lead-Sinker Boat Slam` | `2 Pep`, Clobber | 1 Foe | `Parts 5.0s` | Swings heavy boat sinker and tackle box: standard Clobber hit (`+25%` damage vs `Drenched` or pulled foes, `+1` Tally). **Overpep (`4p`):** Sweeps the **Front Row** and cracks `15%` Defense (`2t`). | 
| **Skill 2 (R1)** | `Chum-Bucket Wake Splash` *(NEW)* | `3 Pep`, Drench | Enemy Row | `Parts 5.0s` | Sloshes salty Long Island Sound spray over the gunwale: standard Drench sweep on an Enemy Row (`Drenched`, `-20%` Evasion `2t`, `+1` Tally). **Overpep (`5p`):** Drenches **all foes** and builds `+2` Tally. | 
| **Skill 3 (R2)** | `Trophy Striper Haul` | `4 Pep`, Drench/Clobber | Row (All at `2+` Tally) | `Parts 7.0s` | Hauls a cooler-sized striped bass over the rail: standard dual Drench/Clobber hit on one row (or **all foes** at `2+` Tally), leaving them `Drenched` (`+1` Tally). **Overpep (`6p`):** Always hits **all foes** at heavy (`1.6x`) power. | 
| **Skill 4 (R3)** | `Twin-Throttle Sound Swell` *(NEW)* | `4 Pep`, Support | Party & Self | `Parts 7.0s` | Guns the boat throttle (`"Hold your hats!"`): pulls all allies `15` ticks forward, grants Boppy a `25% Max HP` sea-spray shield, and builds `+1` Tally. **Overpep (`6p`):** Grants `15%` shields to the **whole party**. | 
| **Capstone (R4)** | `Long Island Sound Leviathan` | `6 Pep`, Drench | All Foes | `Parts 10.0s Event` | Requires `2+` Tally and spends all of it: Boppy's boat surges across the screen as a whale-sized catch breaches onto every monster for capstone Drench (`+25%` power per Tally spent, `-2` Composure). | 

### 4.8 Amy: The Classroom General, HIIT Icon & SuperMom

#### Vibe 1 (Starting Vibe, Ch. 5 School): Classroom Boss

* **Role & Lean:** Dedicated Debuffer, Mix Coordinator & Coach (`Support`: `+15%` outgoing heals and shields)

* **Subtitles:** `Recess Monitor` -> `Four-Tab Planner` -> `Teacher of the Year ★`

* **Trait `"Check the Schedule"`:** Any enemy acting twice before an ally acts gets *Redirected* (`-20%` Attack and `-1` Composure).

* **Quirk A (`"Good Try" Margin Note`):** Allies who Break an Amy-debuffed foe heal `15% HP` and gain `+1 Pep`.

* **Quirk B (`Never Late Once`):** Amy's single-ally buffs also pull that ally `15` ticks forward on the timeline.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Green-Pen Checkmark* (**Path A Redo It:** also inflicts `Slow` `2t` | **Path B Extra Credit:** next ally hitting target heals `10% HP`); *Four-Tab Binder* (**Path A Quiet Corner:** adds `Skill Lock` / blocks enemy self-buffs `1t` | **Path B Group Project:** Mix payoff grants `+2 Pep` to both attackers); *Morning-Meeting Circle* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks); *Gold-Star Sticker* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `"Eyes on Me" Clap` | `0 Pep` (`+2`), Racket | 1 Foe | `Parts 3.5s` | Five-beat elementary attention clap (`clap-clap, clap-clap-clap!`): light Racket hit that strips `1` Speed or Evasion buff. | 
| **Skill 1 (R1)** | `Green-Pen Checkmark` *(NEW)* | `2 Pep`, Racket | 1 Foe | `Parts 5.0s` | Taps her visual schedule card in crisp green ink (`"Eyes on the board"`): standard Racket hit and `-25%` Attack (`2t`). **Overpep (`4p`):** Marks an **Enemy Row** with `-20%` Attack (`2t`). | 
| **Skill 2 (R1)** | `Four-Tab Binder` *(Retuned)* | `3 Pep`, Racket | 1 Foe | `Parts 5.0s` | Slams color-coded 3-inch binder shut: standard Racket hit, `-20%` Defense (`2t`), and marks foe (`2t`: first round two allies hit it with different flavors, shaves `1-2` Composure and grants party `+1 Pep`). **Overpep (`5p`):** Applies `-20%` Def to the **Enemy Row** plus the Mark on primary target. | 
| **Skill 3 (R2)** | `Morning-Meeting Circle` *(NEW)* | `4 Pep`, Racket | Enemy Row | `Parts 7.0s` | Rings her chime bar to call order across an Enemy Row (`"Everybody find a spot"`): standard Racket sweep, `-15%` Attack and Speed (`2t`), and `Fatigue`. **Overpep (`6p`):** Hits **all foes** and strips `1` buff from each. | 
| **Skill 4 (R3)** | `Gold-Star Sticker` | `3 Pep`, Razzle | 1 Ally | `Parts 7.0s` | Places a giant sparkling gold star onto an ally (`2t`): their attacks, heals, and shields are `+35%` stronger and cannot miss. **Overpep (`5p`):** Gold-stars **2 Allies**. | 
| **Capstone (R4)** | `Classroom Lights-Out Reset` | `5 Pep`, Racket | All Foes & Party | `Parts 10.0s Event` | Calm teacher hush as classroom lights flick off: heavy AoE Racket, locks all foes out of AoE attacks (`1t`), and refreshes all active ally buffs to full duration. | 

#### Vibe 2 (Unlocked Ch. 5): Fitness Queen

* **Role & Lean:** Extra-Turn HIIT Tempo Striker (`Tempo`: `+15% Speed`)

* **Subtitles:** `Living-Room Lunger` -> `Home-Gym Regular` -> `Undefeated HIIT Icon ★`

* **Trait `Workout Streak`:** Consecutive offensive turns build `+1 Rep` (max `4`: `+5%` Speed and `+5%` Clobber damage per stack).

* **Quirk A (`"Walk It Off, Hydrate"`):** Reaching `4 Reps` restores `20% HP` and `+1 Pep` to Amy (`1/battle` per full cycle).

* **Quirk B (`Active Recovery`):** Once per round, skills costing `2 Pep` or less have `40%` faster Recovery Ticks.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Burpee Blitz* (**Path A Jump-Tuck:** mini-turn allows up to `3-Pep` skills | **Path B Core Brace:** grants `15%` shield on mini-turn); *Pace-Partner Run* (**Path A Tempo Push:** also grants `+20%` Attack to both | **Path B Cool-Down:** cleanses Fatigue/Slow on both); *Resistance-Band Snap* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Medicine-Ball Slam Circuit* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Kettlebell Swing` | `0 Pep` (`+2`), Clobber | 1 Foe | `Parts 3.5s` | Two-handed home-gym kettlebell swing: light Clobber hit, builds `+1 Rep`, and recovers much faster than normal Basics. | 
| **Skill 1 (R1)** | `Burpee Blitz` | `2 Pep`, Clobber | 1 Foe | `Parts 5.0s` | Explosive burpee drop and jump-kick: standard Clobber hit (`+1 Rep`); at `3+ Reps`, grants an immediate bonus mini-turn (`Basic` or `2-Pep` skill, `1/round`). **Overpep (`4p`):** Triggers the bonus mini-turn even at `1-2 Reps`. | 
| **Skill 2 (R1)** | `Resistance-Band Snap` *(NEW)* | `2 Pep`, Clobber | 1 Foe | `Parts 5.0s` | Anchors heavy gym band and snaps foe backward: standard Clobber hit, `Slow` (`-20%` Speed, `2t`), and `+1 Rep`. **Overpep (`4p`):** Snaps an **Enemy Row** (`Slow` on row). | 
| **Skill 3 (R2)** | `Medicine-Ball Slam Circuit` *(NEW)* | `3 Pep`, Clobber | Enemy Row | `Parts 7.0s` | Overhead slam with a 20-lb rubber medicine ball: standard Clobber shockwave across an Enemy Row, `-15%` Defense (`2t`), and `+1 Rep`. **Overpep (`5p`):** Slams **all foes** and shaves `1` Composure on Slowed targets. | 
| **Skill 4 (R3)** | `Pace-Partner Run` | `3 Pep`, Support | 1 Ally | `Parts 7.0s` | Calls an ally onto a brisk neighborhood run beside her (`2t`): raises ally's Speed to match Amy's (never lowers Speed) and grants `+15%` Evasion. **Overpep (`5p`):** Brings **2 Allies** up to Amy's Speed. | 
| **Capstone (R4)** | `Follow-Along Finale Burnout` | `6 Pep`, Clobber | All Foes & Party | `Parts 10.0s Event` | Home-gym countdown timer hits zero: piercing AoE Clobber wave ignoring shields and Evasion, spending all `Reps` (`+25%` damage each) and cutting party Recovery Ticks by `20%` (`2t`). | 

#### Vibe 3 (Unlocked Ch. 12): SuperMom

* **Role & Lean:** AoE Mitigator, Carpool Rescuer & Belter (`Guard`: `+15% Max HP`, `+15% Defense`)

* **Subtitles:** `Cold-Brew Driver` -> `Explorer Captain` -> `Unstoppable Mama ★`

* **Trait `Eyes in the Back of Her Head`:** Jumps `25` ticks forward whenever an ally drops below `35% HP` (`2`-round CD).

* **Quirk A (`Emergency Purse Tissue`):** `+35%` healing and shield potency on allies below `40% HP`.

* **Quirk B (`The Rivituso Rule`):** `+1 Pep` whenever an ally takes a critical or heavy unshielded hit (`1/round`).

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Mom-Arm Seatbelt Stop* (**Path A Full Bench:** covers `3` allies instead of `2` | **Path B Counter Scold:** deals Racket chip back when AoE hits); *Dairy-Free Snack Pack* (**Path A Protein Boost:** adds `+15%` Atk `2t` | **Path B Second Pouch:** lowest-HP ally heals an extra `15%`); *Third-Row Carpool Swap* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Purse-Wipe & Stern Look* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Backup Iced Coffee` | `0 Pep` (`+2`), Drench | 1 Foe or Ally | `Parts 3.5s` | Double cold brew with almond milk: light Drench (`Drenched`) on a foe, OR `10%` heal and `+15%` Speed (`2t`) on an ally. | 
| **Skill 1 (R1)** | `Mom-Arm Seatbelt Stop` | `2 Pep`, Support | 2 Allies | `Parts 5.0s` | Protective arm lunge across the row (`2t`): two allies take `-50%` damage from any enemy AoE attack. **Overpep (`4p`):** Protects the **whole party** from AoEs (`2t`). | 
| **Skill 2 (R1)** | `Third-Row Carpool Swap` *(NEW)* | `3 Pep`, Support | 2 Allies | `Parts 5.0s` | Reorganizes seating in a flash: swaps `2` allies' rows/slots, clears any `Mark` or `Taunt` on them, and grants both `20% Max HP` shields. **Overpep (`5p`):** Also pulls both allies `15` ticks forward. | 
| **Skill 3 (R2)** | `Purse-Wipe & Stern Look` *(NEW)* | `3 Pep`, Drench/Racket | Enemy Row | `Parts 7.0s` | Produces travel wipes and an unmistakable mom stare: standard Drench/Racket sweep on an Enemy Row, `-20%` Attack (`2t`), and strips `1` buff. **Overpep (`5p`):** Hits **all foes**. | 
| **Skill 4 (R3)** | `Dairy-Free Snack Pack` | `4 Pep`, Support | Whole Party | `Parts 7.0s` | Hands out fruit leather, apple slices, and protein bites: `20%` party heal and clears `Slow` and `Fatigue`. **Overpep (`6p`):** Heal rises to `30%` and grants `+1 Pep` to allies below `50% HP`. | 
| **Capstone (R4)** | `Act-One "Inside Voice" Belt` | `5 Pep`, Racket | All Foes & Party | `Parts 10.0s Event` | Chandelier-rattling musical theatre belt: heavy AoE Racket damage (`-1` Composure), granting the party `+25%` Defense and complete debuff immunity (`2t`). | 

### 4.9 Justin: The Renovator, Night Lineman & Armchair Ref

#### Vibe 1 (Starting Vibe): Basement Boss

* **Role & Lean:** Barrier Wrecker, Drywall Framer & Heavy Bruiser (`Guard`: `+15% Max HP`, `+15% Defense`)

* **Subtitles:** `Stud Finder` -> `Drywall Pro` -> `Master Gut-Renovator ★`

* **Trait `Load-Bearing Swing`:** Clobber skills have `+15%` slower Recovery Ticks but shave `+1` extra Composure against shielded or Guard-Stance foes (`1/round`).

* **Quirk A (`Measure Twice, Cut Once`):** Using a Support skill or Guard guarantees Justin's next Clobber or Razzle attack Critically Hits.

* **Quirk B (`Store-Bought Bread Peace Offering`):** Whenever any ally or enemy shield/barrier breaks, Justin gains `+20%` Attack and `+1 Pep` (`1/round`).

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Demo-Day Prybar* (**Path A Crowbar Leverage:** `-20%` Def `2t` even if unshielded | **Path B Salvage:** Justin gains half the broken shield for himself); *Hang Fresh Drywall* (**Path A Double Sheet:** blocks `3` hits instead of `2` | **Path B Insulated Wall:** also halves Sizzle/Razzle AoEs); *Laser-Level Chalk Snap* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Shop-Vac Sawdust Blast* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Stud-Finder Beep & Knock` | `0 Pep` (`+2`), Clobber | 1 Foe | `Parts 3.5s` | Presses stud finder to chest until it beeps, then raps: light Clobber hit + *Knocked Loose* (`+15%` Clobber damage taken, `1t`). | 
| **Skill 1 (R1)** | `Laser-Level Chalk Snap` *(NEW)* | `2 Pep`, Razzle/Clobber | Enemy Row | `Parts 5.0s` | Pulls taut carpenter's chalk line across an Enemy Row (`SNAP!`): light Razzle/Clobber hit, `-20%` Evasion, and `+15%` Crit Rate taken (`2t`). **Overpep (`4p`):** Marks **all foes** and grants Justin guaranteed Crit next turn. | 
| **Skill 2 (R1)** | `Demo-Day Prybar` | `3 Pep`, Clobber | 1 Foe | `Parts 5.0s` | Heavy prybar swing: strips all shields and `Guard Stance` first, bursting their value onto adjacent foes as Clobber splash before landing a standard Clobber hit. **Overpep (`5p`):** Sweeps the **Front Row** and cracks `15%` Defense (`2t`). | 
| **Skill 3 (R2)** | `Shop-Vac Sawdust Blast` *(NEW)* | `3 Pep`, Racket/Clobber | Enemy Row | `Parts 7.0s` | Reverses wet-dry shop-vac hose in a cloud of basement sawdust: standard Racket/Clobber row hit, `Blind` (`1t`) on primary foe, and `-15%` Attack (`2t`). **Overpep (`5p`):** Blasts **all foes** (`Blind` `1t` on Front row). | 
| **Skill 4 (R3)** | `Hang Fresh Drywall` | `4 Pep`, Support | 2 Adjacent Allies | `Parts 7.0s` | Screws fresh gypsum board up in front of two allies: cuts the next `2` melee or projectile hits on each of them by `50%`. **Overpep (`6p`):** Frames drywall across the **entire party**. | 
| **Capstone (R4)** | `Dropped-Screw Toolbox Punt` | `6 Pep`, Clobber | 1 Foe | `Parts 10.0s Event` | Tiny screw lands on Justin's foot, he hops wildly on one leg, and punts an 80-lb steel toolbox: capstone Clobber hit (`2x` damage vs *Flustered*) that permanently cracks `15%` base Defense (`1/foe`). | 

#### Vibe 2 (Unlocked Ch. 5): Live Wire

* **Role & Lean:** Chain-Voltage Saboteur & Arcing Striker (`Striker`: `+15% Attack`)

* **Subtitles:** `Flashlight Holder` -> `Copper-Banner Pro` -> `High-Voltage Grid Wizard ★`

* **Trait `Live Circuit`:** `Dazzled` or `Drenched` foes hit by Justin become *Wired* (`2t`); hitting one *Wired* foe arcs `30%` Razzle damage to all other *Wired* foes.

* **Quirk A (`Rubber-Soled Workboots`):** `-30%` Razzle and Sizzle damage taken; triggering `Short Circuit!` refunds `+1 Pep`.

* **Quirk B (`Rare Heart-Emoji Text`):** Breaks or KOs store *Static Charge* (`+40%` Razzle damage on Justin's next action).

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *"Don't Touch the Copper!" Banner* (**Path A Three-Phase:** links up to `3` foes | **Path B Live Arc:** linked foes take `+15%` Razzle dmg); *Main Breaker Flip* (**Path A Surge Protector:** grants party `-20%` Razzle/AoE taken `1t` | **Path B Overload:** `-2` Composure on `Wired` bosses); *Zip-Tie Cable Bundle* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Work-Lamp Floodlight Sweep* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Voltage-Tester Poke` | `0 Pep` (`+2`), Razzle | 1 Foe | `Parts 3.5s` | Taps monster with pocket voltage tester (`BZZT`): light Razzle hit (`Dazzled`, `2t`). | 
| **Skill 1 (R1)** | `Zip-Tie Cable Bundle` *(NEW)* | `2 Pep`, Clobber/Razzle | 1 Foe (Any Row) | `Parts 5.0s` | Cinches heavy-duty lineman zip-ties: standard Clobber/Razzle hit, pulls a Back-row foe to **Front**, and inflicts `Slow` (`2t`). **Overpep (`4p`):** Also marks target and adjacent foe *Wired* (`2t`). | 
| **Skill 2 (R1)** | `"Don't Touch the Copper!" Banner` | `3 Pep`, Razzle | 2 Adjacent Foes | `Parts 5.0s` | Strings custom light-up copper banner between two monsters (`2t`): light Razzle hit (`Wired`); when either loses Composure, the other loses `1` pip too (`1/round`). **Overpep (`5p`):** Links an **entire Enemy Row**. | 
| **Skill 3 (R2)** | `Work-Lamp Floodlight Sweep` *(NEW)* | `3 Pep`, Razzle | Enemy Row | `Parts 7.0s` | Fires twin halogen tripod work-lamps across an Enemy Row: standard Razzle hit (`Dazzled` and `Wired`, `2t`) and strips Evasion buffs. **Overpep (`5p`):** Floods **all foes** with `Dazzled` and `Wired`. | 
| **Skill 4 (R3)** | `Main Breaker Flip` | `4 Pep`, Razzle | 1 Foe | `Parts 7.0s` | Throws heavy basement breaker switch: heavy Razzle hit, cancels any `charge_up` telegraph, disables enemy counterattacks (`1t`), and shaves `1` Composure (`2` on Pet Peeve/Detonation). **Overpep (`6p`):** Arcs `50%` damage and counter-lock to all *Wired* foes. | 
| **Capstone (R4)** | `Flashlight Block Rewire` | `6 Pep`, Razzle | 1 Foe (+ Chain) | `Parts 10.0s Event` | Holds flashlight in teeth and cross-wires a transformer: capstone Razzle hit chaining `75%` of its damage to every other *Wired* or `Drenched` monster on the field (`-2` Composure on primary). | 

#### Vibe 3 (Unlocked Ch. 12): Armchair Ref

* **Role & Lean:** Penalty Caller & Timeline Pushback Controller (`Tempo`: `+15% Speed`)

* **Subtitles:** `Couch Heckler` -> `Replay Judge` -> `Hall-of-Fame Whistleblower ★`

* **Trait `"ARE YOU BLIND, REF?!"`:** Enemy critical hits or consecutive turns automatically apply *Yellow Flag* (`+25%` next hit taken and `15`-tick pushback).

* **Quirk A (`Home-Field Advantage`):** Pushing an enemy past a 100-tick round divider shaves `+1` Composure (`1/round`).

* **Quirk B (`"Unmailed Invitations"`):** Once per battle (and refreshed on Boss Break), Justin's next `2-3 Pep` Racket skill fires a second time at `50%` power for free.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Flag on the Play!* (**Path A Unsportsmanlike:** also cuts `-20%` foe Atk `2t` | **Path B Loss of Down:** pushback rises to `35` ticks); *Giant Dad-Sneeze* (**Path A Startled Jump:** pulls slowest ally `15` ticks forward | **Path B Allergy Season:** inflicts `Fatigue` `2t` on all foes); *Two-Minute Warning Whistle* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Bleacher Heckle Wave* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Couch-Side Boo!` | `0 Pep` (`+2`), Racket | 1 Foe | `Parts 3.5s` | Cups hands from the sofa (`"BOOOOO!"`): light Racket hit and `10`-tick pushback. | 
| **Skill 1 (R1)** | `Flag on the Play!` | `2 Pep`, Racket | 1 Foe | `Parts 5.0s` | Chucks yellow penalty napkin/flag: standard Racket hit, `25`-tick pushback, and locks the foe out of AoE or buff acts on its next turn. **Overpep (`4p`):** Flags an **Enemy Row** (`20`-tick push + AoE lock). | 
| **Skill 2 (R1)** | `Two-Minute Warning Whistle` *(NEW)* | `3 Pep`, Support | 2 Allies | `Parts 5.0s` | Signals hurry-up offense from the living room: pulls `2` allies `15` ticks forward and grants `+15%` Speed and `+15%` Attack (`2t`). **Overpep (`5p`):** Rallies the **whole party**. | 
| **Skill 3 (R2)** | `Bleacher Heckle Wave` *(NEW)* | `3 Pep`, Racket | Enemy Row | `Parts 7.0s` | Booming sideline critique sweeps an Enemy Row: standard Racket hit, `-20%` Defense (`2t`), and `10`-tick pushback. **Overpep (`5p`):** Hits **all foes** and applies *Yellow Flag* to buffed enemies. | 
| **Skill 4 (R3)** | `Giant Dad-Sneeze` | `4 Pep`, Racket | All Foes | `Parts 7.0s` | Unannounced 110-decibel dad sneeze rattles the windows: standard AoE Racket blast, pushes **every monster** `20` ticks back, and detonates `Toasty` or `Dazzled`. **Overpep (`6p`):** Push rises to `30` ticks and strips `Guard Stance`. | 
| **Capstone (R4)** | `Stubbed-Toe Halftime Roar` *(Replaced)* | `5 Pep`, Racket | 1 Foe (+ Splash) | `Parts 10.0s Event` | While Justin points furiously at the game on TV, a heavy game-day tumbler slips off the armrest and lands squarely on his ultra-sensitive toes: Justin hops on one foot and unleashes an ear-splitting, window-rattling dad roar for capstone Racket (`-25%` Defense `2t`, `-2` Composure, and deals `50%` of the last hit the party took back to the offender, splashing `35%` Racket to all other foes). | 

### 4.10 Olivia: The Prime-Time Anchor, Multitasking Mom & Jump-Rope Legend

#### Vibe 1 (Starting Vibe): News Anchor

* **Role & Lean:** Weakness Exposer, Buff Inverter & Splash Saboteur (`Tempo`: `+15% Speed`)

* **Subtitles:** `Curbside Reporter` -> `Live Fact-Checker` -> `Prime-Time Broadcast Queen ★`

* **Trait `On The Record`:** Reveals all enemy Pet Peeves and Composure rules at battle start; foes debuffed by Olivia take `+15%` Crit Rate from the party.

* **Quirk A (`Inverted Pyramid`):** Hitting an enemy Pet Peeve grants Olivia `+1 Pep` (`1/round`).

* **Quirk B (`Investigative Scoop`):** Olivia's first debuff on a Boss bypasses debuff-block wards and lasts `+1` extra turn.

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Camera-Crew Spotlight* (**Path A Wide Lens:** splash rises from `25%` to `45%` | **Path B Harsh Glare:** primary target suffers `Blind` `1t`); *"Is This Real?" Fact-Check* (**Path A Double Receipt:** inverts `2` buffs if present | **Path B Live Chyron:** unbuffed penalty rises to `-30%` Def & `-1` pip); *On-The-Record Quote* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *Teleprompter Speed-Read* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Hot-Mic Question` | `0 Pep` (`+2`), Racket | 1 Foe | `Parts 3.5s` | Thrusts live LivNews mic in monster's face: light Racket hit; target cannot dodge or gain Evasion (`2t`). | 
| **Skill 1 (R1)** | `On-The-Record Quote` *(NEW)* | `2 Pep`, Racket | 1 Foe | `Parts 5.0s` | Flashes lower-third quote banner onscreen: standard Racket hit and inflicts `-20%` Attack and `-15%` Defense (`2t`, *Quoted*). **Overpep (`4p`):** Quotes an **Enemy Row** (`-20%` Atk / `-15%` Def). | 
| **Skill 2 (R1)** | `Camera-Crew Spotlight` | `3 Pep`, Razzle | 1 Foe (+ Splash) | `Parts 5.0s` | Blinding field-camera beam: standard Razzle hit (`Dazzled`, `2t`), splashing `25%` of its damage as Racket onto all other foes. **Overpep (`5p`):** Applies `Dazzled` to the **entire Enemy Row** and `50%` Racket splash. | 
| **Skill 3 (R2)** | `"Is This Real?" Fact-Check` *(Retuned)* | `3 Pep`, Racket | 1 Foe | `Parts 7.0s` | Slaps receipts graphic onscreen: standard Racket hit (`+35%` power per buff on foe) and **inverts** its strongest buff into the matching debuff (if `0` buffs, inflicts `-25%` Defense *Exposed*, `2t`). **Overpep (`5p`):** Fact-checks **all foes**. | 
| **Skill 4 (R3)** | `Teleprompter Speed-Read` *(NEW)* | `4 Pep`, Racket | Enemy Row & 1 Ally | `Parts 7.0s` | Delivers a rapid-fire breaking bulletin: standard Racket sweep on an Enemy Row (`-15%` Speed, `2t`) while pulling Olivia and `1` chosen ally `20` ticks forward. **Overpep (`6p`):** Pulls **2 Allies** `20` ticks forward and hits **all foes**. | 
| **Capstone (R4)** | `LivNews Breaking Exclusive` | `5 Pep`, Racket | All Foes | `Parts 10.0s Event` | Breaking-news ticker and chopper searchlights sweep the stage: heavy AoE Racket, steps down enemy Resistances (`1` tier weaker for `2t`; Resists become neutral, neutral takes `+25%`), `-2` Composure vs buffed foes, and `+25%` Tag Team Gauge gain. | 

#### Vibe 2 (Unlocked Ch. 5): Working Mom

* **Role & Lean:** Multitasking Healer, Juice-Bomb Splasher & Family Commander (`Support`: `+15%` outgoing heals and shields)

* **Subtitles:** `One-Handed Emailer` -> `Playground Rescuer` -> `CEO of Bedtime ★`

* **Trait `Multitasking Pro`:** Generates `+1` *Mom Prep* stack at the end of each of Olivia's turns (max `3`), scaling her support moves.

* **Quirk A (`Nap-Window Efficiency`):** Support and healing skills use Basic Recovery (`80` Base Recovery instead of `100`).

* **Quirk B (`Childproofed Locks`):** Party heals grant a random unwarded ally *Childproofed* (blocks `1` incoming debuff).

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Diaper-Bag Snack Drop* (**Path A Bottomless Tote:** keeps `1` *Mom Prep* stack after spending | **Path B Sippy Cup:** cleanses `Fatigue` & `Bleed`); *Organic Juice-Box Bomb* (**Path A Cold-Pressed Vitamin C:** allies also regen `10% HP` `2t` | **Path B Sticky Berry:** foes suffer `-20%` accuracy `2t`); *Color-Coded Calendar Block* (**Path A Quick Tempo:** `-15` Base Recovery Ticks | **Path B Heavy Impact:** `+25%` potency/shield); *"Lachlan, NO!" Tackle* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Baby-Wipe Swipe` | `0 Pep` (`+2`), Drench | 1 Foe or Ally | `Parts 3.5s` | One-handed cold wipe swat: light Drench (`Drenched`) on a foe, OR heals `1` ally `10% HP` and clears `1` minor debuff (Slow, Fatigue, or Blind). | 
| **Skill 1 (R1)** | `Color-Coded Calendar Block` | `2 Pep`, Support | 1 Ally | `Parts 5.0s` | Locks in a shared family calendar invite: grants `1` ally a `25% Max HP` shield, blocks `1` pushback or debuff, and builds `+1` *Mom Prep*. **Overpep (`4p`):** Blocks calendars for **2 Allies** (`+2` *Mom Prep*). | 
| **Skill 2 (R1)** | `Diaper-Bag Snack Drop` | `3 Pep`, Support | Whole Party | `Parts 5.0s` | Hands out toddler snacks and sippy cups: heals party `12% HP` plus `+5%` per *Mom Prep* spent (at `3` stacks, lowest-Pep ally also gains `+2 Pep`). **Overpep (`5p`):** Treats *Mom Prep* as max (`3` stacks) without consuming existing stacks. | 
| **Skill 3 (R2)** | `"Lachlan, NO!" Tackle` *(Replaced)* | `3 Pep`, Clobber/Racket | Enemy Row | `Parts 7.0s` | Separate cameo layer shows 4-year-old Lachlan toddling toward the monsters; Olivia gasps `"LACHLAN, NO!"`, scoops him onto her hip in one mom-reflex sweep, and barrels shoulder-first through an Enemy Row: standard Clobber/Racket hit, `-20%` Attack (`2t`), trades `1` Front/Back foe, and builds `+1` *Mom Prep*. **Overpep (`5p`):** Knocks hit row `20` ticks back. | 
| **Skill 4 (R3)** | `Organic Juice-Box Bomb` *(Replaced)* | `4 Pep`, Drench | All Foes & Party | `Parts 7.0s` | Jams a tiny straw into an over-shaken 100%-organic berry-apple juice box and hurls it as it erupts in a sticky juice geyser: leaves **every monster** `Drenched` (`2t`) while refreshing the party with `-25%` projectile and AoE damage taken (`2t`). **Overpep (`6p`):** Mitigation rises to `-35%` and grants `15% Max HP` shields. | 
| **Capstone (R4)** | `"Michael, Grab the Kids!"` | `5 Pep`, Racket | All Foes & Party | `Parts 10.0s Event` | Separate cameo layer shows 6'4" Michael sprinting across with dinner tray: startles **every monster** `25` ticks back, heals party `20% HP`, and cleanses Stun and all Mental statuses. | 

#### Vibe 3 (Unlocked Ch. 12): Rope Champ

* **Role & Lean:** Rhythmic Multi-Hit Combo Striker & Crit Finisher (`Striker`: `+15% Attack`)

* **Subtitles:** `Rusty Champ` -> `Double-Under Machine` -> `Undisputed Freestyle Legend ★`

* **Trait `Unbroken Rhythm`:** Consecutive offensive turns build *Cadence* (`1x -> 2x -> 3x`), adding `+1` bonus hit on rope flurries and `+10%` Crit Damage per rank.

* **Quirk A (`Muscle Memory`):** Using a Support skill or Guard pauses *Cadence* stacks instead of resetting them.

* **Quirk B (`Trophy-Shelf Ego`):** `+8%` outgoing damage per unique positive buff on Olivia (up to `+32%`).

* **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Criss-Cross Double-Under* (**Path A Speed Wire:** `+1` extra hit cap up to `6` | **Path B Footwork:** `+20%` Speed alongside Evasion); *"Better Than Bobby!" Hype* (**Path A Sibling Rivalry:** also grants `+25%` Atk `2t` | **Path B Instant Max:** jumps straight to `3x Cadence`); *Jump-Rope Tripwire Sweep* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks or pulls target ally `15` ticks); *Dutch-Rope Relay Pass* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Iron Poise:** grants user `15% Max HP` shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) | 
| ----- | ----- | ----- | ----- | ----- | ----- | 
| **Basic** | `Rusty Speed-Rope Snap` | `0 Pep` (`+2`), Clobber | 1 Foe | `Parts 3.5s` | Sharp jump-rope whip crack: light Clobber hit and builds `+1 Cadence` (max `3`). | 
| **Skill 1 (R1)** | `"Better Than Bobby!" Hype` | `2 Pep`, Support | Self | `Parts 5.0s` | Trash-talks her childhood rival brother: builds `+1 Cadence`, grants `+30%` Crit Rate (`2t`), and pulls Olivia's next turn `25` ticks sooner. **Overpep (`4p`):** Builds `+2 Cadence` and adds `+25%` Attack (`2t`). | 
| **Skill 2 (R1)** | `Criss-Cross Double-Under` | `3 Pep`, Clobber | 1 Foe | `Parts 5.0s` | Rapid rope flurry (`2` Clobber hits + `1` hit per *Cadence* rank, up to `5`; each hit past 2nd adds `+15%` power) and grants Olivia `+20%` Evasion and `+15%` Attack (`2t`). **Overpep (`5p`):** Splashes `50%` flurry damage across the **Enemy Row**. | 
| **Skill 3 (R2)** | `Jump-Rope Tripwire Sweep` *(NEW)* | `3 Pep`, Clobber | Enemy Row | `Parts 7.0s` | Spins speed-rope low across the floor: standard Clobber sweep on an Enemy Row, `Slow` (`-20%` Speed, `2t`), drops `Guard Stance`, and builds `+1 Cadence`. **Overpep (`5p`):** Trips **all foes** (`Slow` + `15`-tick push). | 
| **Skill 4 (R3)** | `Dutch-Rope Relay Pass` *(NEW)* | `4 Pep`, Clobber/Racket | 1 Foe & 1 Ally | `Parts 7.0s` | Double-Dutch turn-in cue: heavy Clobber/Racket hit on `1` foe while passing Olivia's momentum to `1` ally (`+25%` Speed and `+25%` Crit Rate, `2t`). **Overpep (`6p`):** Also pulls that ally right behind Olivia on the turn bar. | 
| **Capstone (R4)** | `Regional Championship Freestyle` | `6 Pep`, Clobber | 1 Foe | `Parts 10.0s Event` | Gym bleachers and pyro flare for `4` rapid Clobber strikes + `1` per *Cadence* rank (up to `7` hits; `+10%` power per active buff on Olivia), finishing with a `-2` Composure slam. | 

## 5. Tag Team, Super Tag Team & Swappable Vibe-Object Directory (`engine/b3-ruckus.js`)

### 5.1 Unchanging Character Clips + Swappable Equipped Vibe Objects (Zero Vibe Lockouts)
- **How Character Clips & Vibe Objects Combine:** Because every character wears their single canonical Hero PNG outfit across all three of their Vibes, **each character's combo motion clips stay 100% identical across all Vibes (`3` prop-free clips per hero = `30` clips, plus `#02 Tom & Rose`'s `2` combined Shoulder-Ride clips = `32` clips total)**, while the **Battle 3 Canvas dynamically spawns and animates the static Colored-Pencil Vibe Object PNG (`30` cutouts total, `1` per Vibe) from whichever Main Vibe each partner currently has equipped**:
  - **100% Independent Bond Progression:** Pair Bond (`Bond 1 -> Bond 2 -> Bond 3 ★`) belongs strictly to the character pair, never locks out, and never resets when swapping Vibes.
  - **Zero Early Spoilers & Zero AI Prop Morphing:** Locked Vibes can never appear before they are unlocked, and props never deform in AI video because the objects are crisp Canvas PNG cutouts.
  - **`#02 Tom & Rose` Shoulder-Ride Exception:** Animated together as one connected silhouette with Rose riding on Tom's shoulders (`Base Shoulder-Ride Charge` + `Bond-3 Overhead Shoulder-Ride Slam`), launching both of their equipped Vibe Objects.
- **Additive Attack Evolution (`Bond 1 -> Bond 2 -> Bond 3 ★`, Zero Show-Off Poses):**
  1. **Bond 1 (`2-Beat Vibe-Object Relay`):** Partner A plays their `Set-Up` clip launching their equipped Vibe Object across Canvas -> Partner B plays their `Strike` clip fusing their equipped Vibe Object into it and driving both into the enemy.
  2. **Bond 2 (`Same Clips + Dual-Object Fusion VFX`):** Reuses the **exact same Bond 1 character clips**, supercharging both flying Vibe Objects with mid-air fusion trails, cluster bursts, and dual-flavor shockwaves.
  3. **Bond 3 ★ (`Same Bond 2 Sequence + Beat 3 Attack Extension Clip`):** Chains directly out of Beat 2 into the designated partner's **`Bond-3 Attack Extension` clip**, spiking/detonating the rebounding Vibe Objects to finish the attack (never a static victory pose).
- **Shared Tag Team Gauge (`0% to 100%`):** Persists across battles (`+5%` Mix, `+8%` Detonation, `+1%` per extra multi-hit strike, `+15%` Break).
- **Two Spend Levels (`0 Pep`, Adjacent Allies on Turn Bar, Partner Keeps Turn):**
  - `Combo Attack Stat = (Partner A Attack + Partner B Attack) / 2` (`50%` Partner A Main Vibe primary flavor + `50%` Partner B Main Vibe primary flavor so one combo can Prime and Detonate).
  - **Tag Team (`50%` Gauge):** Tight single-foe framing (`1.5x` power on `1` foe; `2`-pip cap at Bond 1 -> adds **Tag Team Bonus** & `3`-pip cap at Bond 2 -> adds **`+1 Pep` to both partners** at Bond 3 ★).
  - **Super Tag Team (`100%` Gauge):** Dimmed stage + twin cut-in + wide shockwaves hitting **all foes** + **2-Round Party Aura** (`2.4x` power & `4`-pip cap at Bond 1 -> `2.8x` power & `50%` splash at Bond 2 -> `3.2x` power, `5`-pip cap & **`1.5x` Aura** at Bond 3 ★).
- **Act-Scaled Bond Unlocking:**
  - **Bond 1:** Active immediately when two heroes share a party.
  - **Bond 2:** `4` joint battles in `Ch. 1-8`, **OR unlocked immediately from `Ch. 9+`**.
  - **Bond 3 ★:** `Ch. 12+` once both partners master `1` Vibe (`2` joint battles for `Ch. 9+` / optional pairs).

### 5.2 All 32 Reusable Character Clips & 30 Swappable Vibe Object Cutouts

| Hero | 3 Prop-Free Character Combo Clips (`Set-Up`, `Strike`, `Bond-3 Extension`) | Vibe 1 Object (`Ch. 1-4`) | Vibe 2 Object (`Ch. 5+`) | Vibe 3 Object (`Ch. 12+`) |
| :--- | :--- | :--- | :--- | :--- |
| **Tom** | **Set-Up:** Tom coils and underhand-launches his equipped Vibe Object high across the stage toward his partner. **Strike:** Tom steps into his partner's incoming pass and drives a full-body two-handed swing that launches both Vibe Objects into the enemy. **B3 Ext:** Bond 3 Extension: Tom lunges forward into the rebound and slams a heavy downward overhead follow-up strike onto the staggered foe. | `Hard-Shell Carry-On` | `Wireless Game Controller` | `Blazing Sourdough Boule` |
| **Grace** | **Set-Up:** Grace spins and loft-tosses her equipped Vibe Object cleanly off-frame toward her partner. **Strike:** Grace cartwheels into the incoming pass and whips both Vibe Objects forward into the enemy at high speed. **B3 Ext:** Bond 3 Extension: Grace springs into an aerial split-leap kick that spikes the rebounding dual Vibe Objects straight back down onto the foe. | `Sparkling Bao-Bun Squishy` | `Neon Glitter-Paint Jar` | `Golden Ringmaster Mic` |
| **Rose** | **Set-Up:** Rose winds up with a huge grin and hurls her equipped Vibe Object bouncing toward her partner. **Strike:** Rose hops up and slams her equipped Vibe Object straight into her partner's incoming pass, blasting both at the enemy. **B3 Ext:** Bond 3 Extension: Rose leaps forward in a fearless cannonball pounce to detonate the rebounding Vibe Objects a second time. | `Giant Swirl Lollipop` | `Cushion-Fort Pillow & Backup Lamby` | `Giant Pink Whoopee Cushion` |
| **Deedee** | **Set-Up:** Deedee adjusts her glasses and briskly pitches her equipped Vibe Object across to her partner. **Strike:** Deedee marches in ('Outta the way, mister!') and smacks her equipped Vibe Object into the incoming pass to blast the enemy. **B3 Ext:** Bond 3 Extension: Deedee steps up and delivers a sharp two-handed downward sweep that detonates both lingering Vibe Objects. | `Cherry Medicine Dosing Cup` | `Blue Windex Spray Bottle` | `12-Cup Warm Apple Muffin Tin` |
| **TNB** | **Set-Up:** With calm deadpan focus (zero shouting), TNB spins and slides his equipped Vibe Object smoothly toward his partner. **Strike:** TNB glides into the pass and redirects both Vibe Objects together in a crisp, effortless whip-launch at the enemy. **B3 Ext:** Bond 3 Extension: TNB pivots smoothly into a low spinning sweep that launches a second fused object wave through the smoke. | `Speckled Stoneware Planter` | `Cruising Street Longboard` | `Blistering Brick-Oven Pizza` |
| **Nara** | **Set-Up:** Strictly on all four paws (zero speech), Nara nudges and flips her equipped Vibe Object high toward her partner. **Strike:** Bounding forward on all four paws, Nara leaps into the incoming pass and bats both Vibe Objects into the enemy. **B3 Ext:** Bond 3 Extension: Still on all fours, Nara darts back through the impact zone in a high-speed pounce to finish the hit. | `Splashing Metal Water Dish` | `Gold Tennis Ball` | `Blue-Gingham Pie-Crust Plate` |
| **Boppy** | **Set-Up:** Moving at unhurried Boppy speed, Boppy heaves his equipped Vibe Object cleanly toward his partner. **Strike:** Planting his feet like a brick wall, Boppy swings heavy and drives both Vibe Objects crashing into the enemy. **B3 Ext:** Bond 3 Extension: Boppy steps forward one pace and drops a booming two-handed slam that detonates the fused objects. | `Brass Warden Gate Crest` | `1989 Pickled Ghost-Pepper Jar` | `Long Island Sound Striped Bass` |
| **Amy** | **Set-Up:** Amy snaps a sharp cue clap and fast-pitches her equipped Vibe Object toward her partner. **Strike:** Sprinting into the pass at full pace, Amy smashes her equipped Vibe Object into it to drill the enemy. **B3 Ext:** Bond 3 Extension: Without slowing down, Amy springs into a flying follow-up strike that blasts the fused objects through the target. | `Chime Bar & Gold-Star Card` | `Cast-Iron Kettlebell` | `Frosted Double Iced Coffee` |
| **Justin** | **Set-Up:** 6'4" Justin braces his stance and launches his equipped Vibe Object in a heavy line-drive pass to his partner. **Strike:** Stepping straight into the incoming pass, Justin clubs both Vibe Objects forward with massive power into the enemy. **B3 Ext:** Bond 3 Extension: Justin follows straight through with a thunderous overhead slam that shatters the fused objects on impact. | `80-lb Red Steel Toolbox` | `Glowing 240-Volt Coil` | `Yellow Penalty Flag` |
| **Olivia** | **Set-Up:** Olivia calls the cue and whips her equipped Vibe Object cleanly across to her partner. **Strike:** Stepping into the pass on-beat, Olivia cracks her equipped Vibe Object into it to fire a high-speed dual shot at the foe. **B3 Ext:** Bond 3 Extension: Olivia dashes forward and snaps a fast downward follow-up strike that detonates the fused Vibe Objects. | `Blinding LivNews Camera Light` | `Exploding Organic Juice-Box` | `Coiled Speed-Rope Whip` |

*(Plus `#02 Tom & Rose`'s `2` combined Shoulder-Ride clips: `Shoulder-Ride Charge` and `Bond-3 Shoulder-Ride Overhead Slam`, bringing total character combo clips to `32` + `30` static Vibe Object PNG cutouts.)*

### 5.3 Complete 45-Pair Combo Directory


#### Group A: Tom's 9 Pairings (`#01` to `#09`)

| # | Pair | Same-Theme Titles (`Bond 1 -> Bond 2 -> Bond 3 ★`) | Reusable Clip Sequence (+ Swappable Active Vibe Objects on Canvas) | Tag Team Bonus (`50%`, `Bond 2+`) | Super Tag Team 2-Round Party Aura (`100%`, `Bond 1 -> Bond 3 ★`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | **Tom & Grace** | `Tata-Niece Alley-Oop` -> `Charged Tata-Niece Alley-Oop` -> `Showstopper Tata-Niece Alley-Oop ★` | `Grace` Set-Up -> `Tom` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Grace` Attack Extension | Pulls Grace 15 ticks forward on the turn bar and gives +1 Pep to the next ally who hits that enemy. | **B1-B2:** Party skills cost -1 Pep (minimum 1 Pep) and gain +15% Crit Rate for 2 rounds. **B3 ★:** Party skills cost -2 Pep (minimum 1 Pep) and gain +25% Crit Rate for 2 rounds. |
| **02** | **Tom & Rose** | `Shoulder-Ride Volley` -> `Loaded Shoulder-Ride Volley` -> `Sky-High Shoulder-Ride Volley ★` | Combined Shoulder-Ride Charge (`B1/B2`) -> +Shoulder-Ride Overhead Slam (`B3 ★`) launching both equipped Vibe Objects | Steals 1 positive buff from the target enemy and adds +10% Tag Team Gauge. | **B1-B2:** Multi-hit moves deal bonus Racket/Razzle chip damage and the party gains +20% Speed for 2 rounds. **B3 ★:** Multi-hit moves deal 1.5x bonus Racket/Razzle chip damage and the party gains +30% Speed for 2 rounds. |
| **03** | **Tom & Deedee** | `Mom-and-Son Handoff` -> `Blazing Mom-and-Son Handoff` -> `Sunday-Special Mom-and-Son Handoff ★` | `Deedee` Set-Up -> `Tom` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Tom` Attack Extension | Strips 1 buff from the target enemy and heals the lowest-HP ally for 20% Max HP. | **B1-B2:** Heals party 35% on Super Tag Team; party gains 20% Max HP shields, +15% outgoing damage, and -10% damage taken for 2 rounds. **B3 ★:** Heals party 35% on Super Tag Team; party gains 30% Max HP shields, +22% outgoing damage, and -15% damage taken for 2 rounds. |
| **04** | **Tom & Boppy** | `Father-Son Pitch` -> `Heavy Father-Son Pitch` -> `Ironclad Father-Son Pitch ★` | `Tom` Set-Up -> `Boppy` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Boppy` Attack Extension | Forces the target's single-target attacks onto Tom or Boppy and lowers target Defense by 15% (2 turns). | **B1-B2:** Applies Toasty to all foes on Super Tag Team; party takes -30% damage and counters melee hits for 2 rounds. **B3 ★:** Applies Toasty to all foes on Super Tag Team; party takes -45% damage and counters melee hits at 1.5x power for 2 rounds. |
| **05** | **Tom & TNB** | `Two-Tom Relay` -> `Synced Two-Tom Relay` -> `2,475-Mile Two-Tom Relay ★` | `TNB` Set-Up -> `Tom` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `TNB` Attack Extension | Extends all active buffs on Tom and TNB by +1 turn and applies Dazzled to the target. | **B1-B2:** Active shields reflect 30% of damage back at attackers, and Detonations refund +2 Pep (once per round) for 2 rounds. **B3 ★:** Active shields reflect 45% of damage back at attackers, and Detonations refund +3 Pep (once per round, within cap) for 2 rounds. |
| **06** | **Tom & Nara** | `Fast-Fetch Intercept` -> `Turbo Fast-Fetch Intercept` -> `Unseparable Fast-Fetch Intercept ★` | `Tom` Set-Up -> `Nara` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Nara` Attack Extension | Pulls a Back-row enemy into the Front row, lowers its Defense by 20% (2 turns), and gives Tom a 15% Max HP shield. | **B1-B2:** Party gains +25% Evasion and +20% Attack for 2 rounds. **B3 ★:** Party gains +35% Evasion and +30% Attack for 2 rounds. |
| **07** | **Tom & Amy** | `Sibling One-Two` -> `Fierce Sibling One-Two` -> `All-Out Sibling One-Two ★` | `Tom` Set-Up -> `Amy` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Tom` Attack Extension | Lowers target Attack by 20% and Defense by 20% (2 turns), and pulls both Tom and Amy 10 ticks forward. | **B1-B2:** Cancels enemy charge-ups on Super Tag Team; party Recovery Ticks are reduced by 20% for 2 rounds. **B3 ★:** Cancels enemy charge-ups on Super Tag Team; party Recovery Ticks are reduced by 30% for 2 rounds. |
| **08** | **Tom & Justin** | `In-Law Line Drive` -> `Heavy In-Law Line Drive` -> `240-Volt In-Law Line Drive ★` | `Tom` Set-Up -> `Justin` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Justin` Attack Extension | Breaks all enemy shields and Guard Stance on the target, and gives both Tom and Justin 20% Max HP shields. | **B1-B2:** Lowers enemy Defense 25% on Super Tag Team; party gains +25% Defense and +1 bonus Composure shave once/round for 2 rounds. **B3 ★:** Lowers enemy Defense 25% on Super Tag Team; party gains +38% Defense and +1 bonus Composure shave twice/round for 2 rounds. |
| **09** | **Tom & Olivia** | `Two-Coast Crossfire` -> `Live Two-Coast Crossfire` -> `Prime-Time Two-Coast Crossfire ★` | `Tom` Set-Up -> `Olivia` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Olivia` Attack Extension | Flips 1 enemy buff into a debuff and reveals and locks who the enemy will target next. | **B1-B2:** Enemy flavor Resistances drop by 1 step and the party gains +20% Crit Rate for 2 rounds. **B3 ★:** Enemy flavor Resistances drop by 1 step and the party gains +30% Crit Rate for 2 rounds. |

#### Group B: Grace's Remaining 8 Pairings (`#10` to `#17`)

| # | Pair | Same-Theme Titles (`Bond 1 -> Bond 2 -> Bond 3 ★`) | Reusable Clip Sequence (+ Swappable Active Vibe Objects on Canvas) | Tag Team Bonus (`50%`, `Bond 2+`) | Super Tag Team 2-Round Party Aura (`100%`, `Bond 1 -> Bond 3 ★`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **10** | **Grace & Rose** | `Sister Ricochet` -> `Sparkling Sister Ricochet` -> `Grand-Finale Sister Ricochet ★` | `Rose` Set-Up -> `Grace` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Rose` Attack Extension | Adds 2 extra Clobber/Razzle bounce hits and builds +10% Tag Team Gauge. | **B1-B2:** Party gains +20% Speed, immunity to turn-bar pushback, and +15% Crit Damage for 2 rounds. **B3 ★:** Party gains +30% Speed, immunity to turn-bar pushback, and +25% Crit Damage for 2 rounds. |
| **11** | **Grace & Deedee** | `Sparkle-Clean Sweep` -> `Dazzling Sparkle-Clean Sweep` -> `Spotless Sparkle-Clean Sweep ★` | `Deedee` Set-Up -> `Grace` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Deedee` Attack Extension | Cleanses 1 debuff from the party, strips 1 buff from the target, and applies Dazzled. | **B1-B2:** Heals party 25% on Super Tag Team; party is immune to debuffs and heals 10% Max HP at turn start for 2 rounds. **B3 ★:** Heals party 25% on Super Tag Team; party is immune to debuffs and heals 15% Max HP at turn start for 2 rounds. |
| **12** | **Grace & Boppy** | `Tall-Tale Firework` -> `Blazing Tall-Tale Firework` -> `Five-Star Tall-Tale Firework ★` | `Grace` Set-Up -> `Boppy` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Grace` Attack Extension | Applies both Toasty and Dazzled at the same time and removes +1 extra Composure pip. | **B1-B2:** All skill counters build twice as fast and the party takes -25% area-of-effect damage for 2 rounds. **B3 ★:** All skill counters build twice as fast and the party takes -38% area-of-effect damage for 2 rounds. |
| **13** | **Grace & TNB** | `Studio-Craft Spin` -> `Prism Studio-Craft Spin` -> `Masterpiece Studio-Craft Spin ★` | `TNB` Set-Up -> `Grace` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `TNB` Attack Extension | Gives both Grace and TNB 20% Max HP shields that reflect 30% of damage taken. | **B1-B2:** Applies Dazzled and Toasty on Super Tag Team; shielded allies deal +25% elemental damage and gain +20% Speed for 2 rounds. **B3 ★:** Applies Dazzled and Toasty on Super Tag Team; shielded allies deal +38% elemental damage and gain +30% Speed for 2 rounds. |
| **14** | **Grace & Nara** | `Show-Ring Hurdle` -> `Double Show-Ring Hurdle` -> `Blue-Ribbon Show-Ring Hurdle ★` | `Grace` Set-Up -> `Nara` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Grace` Attack Extension | Pulls both Nara and Grace 15 ticks forward and gives both +25% Evasion (1 turn). | **B1-B2:** Dodging or landing a Critical Hit refunds +1 Pep and pulls that ally 15 ticks forward (once per round) for 2 rounds. **B3 ★:** Dodging or landing a Critical Hit refunds +1 Pep and pulls that ally 22 ticks forward (once per round) for 2 rounds. |
| **15** | **Grace & Amy** | `Eight-Count Relay` -> `Precision Eight-Count Relay` -> `Headliner Eight-Count Relay ★` | `Amy` Set-Up -> `Grace` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Amy` Attack Extension | Pulls 1 chosen ally right behind Grace and Amy on the turn bar with +25% Attack (2 turns). | **B1-B2:** Lowers enemy Atk/Def 25% on Super Tag Team; allies acting back-to-back gain +25% skill power/healing for 2 rounds. **B3 ★:** Lowers enemy Atk/Def 25% on Super Tag Team; allies acting back-to-back gain +35% skill power/healing for 2 rounds. |
| **16** | **Grace & Justin** | `Recital-Rig Smash` -> `High-Watt Recital-Rig Smash` -> `Standing-Ovation Recital-Rig Smash ★` | `Justin` Set-Up -> `Grace` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Justin` Attack Extension | Applies Dazzled and -20% Defense (2 turns) to the target, and guarantees Grace's next attack is a Critical Hit. | **B1-B2:** Razzle and Clobber hits splash 30% damage to adjacent enemies for 2 rounds. **B3 ★:** Razzle and Clobber hits splash 45% damage to adjacent enemies for 2 rounds. |
| **17** | **Grace & Olivia** | `On-Air Routine` -> `Live On-Air Routine` -> `Prime-Time On-Air Routine ★` | `Olivia` Set-Up -> `Grace` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Olivia` Attack Extension | Disables target Evasion (2 turns) and splashes 40% damage across the target's row. | **B1-B2:** All enemies take +20% higher Crit Rate and have -20% Speed for 2 rounds. **B3 ★:** All enemies take +30% higher Crit Rate and have -30% Speed for 2 rounds. |

#### Group C: Rose's Remaining 7 Pairings (`#18` to `#24`)

| # | Pair | Same-Theme Titles (`Bond 1 -> Bond 2 -> Bond 3 ★`) | Reusable Clip Sequence (+ Swappable Active Vibe Objects on Canvas) | Tag Team Bonus (`50%`, `Bond 2+`) | Super Tag Team 2-Round Party Aura (`100%`, `Bond 1 -> Bond 3 ★`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **18** | **Rose & Deedee** | `Cozy-Treat Toss` -> `Warm Cozy-Treat Toss` -> `Grandma's Cozy-Treat Toss ★` | `Deedee` Set-Up -> `Rose` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Rose` Attack Extension | Heals the whole party for 15% Max HP and gives Rose and Deedee 20% Max HP shields. | **B1-B2:** Heals party 35% on Super Tag Team; 1 knockout hit leaves an ally at 1 HP instead, and allies gain +1 Pep on their turn for 2 rounds. **B3 ★:** Heals party 35% on Super Tag Team; up to 2 knockout hits leave allies at 1 HP, and allies gain +1 Pep + 10% heal on their turn for 2 rounds. |
| **19** | **Rose & Boppy** | `Jump-Scare Pitch` -> `Loud Jump-Scare Pitch` -> `Mega Jump-Scare Pitch ★` | `Rose` Set-Up -> `Boppy` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Rose` Attack Extension | Pushes the target 25 ticks back on the turn bar and lowers its Attack by 20% (2 turns). | **B1-B2:** Enemies below 50% Composure deal -30% damage and take +25% extra damage for 2 rounds. **B3 ★:** Enemies below 50% Composure deal -45% damage and take +38% extra damage for 2 rounds. |
| **20** | **Rose & TNB** | `Sidewalk Slingshot` -> `Fast Sidewalk Slingshot` -> `Full-Speed Sidewalk Slingshot ★` | `TNB` Set-Up -> `Rose` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `TNB` Attack Extension | Gives both Rose and TNB +25% Speed (2 turns) and 15% Max HP clay shields. | **B1-B2:** All party Basic Actions hit 1 extra time at 35% power and recover 15% faster for 2 rounds. **B3 ★:** All party Basic Actions hit 1 extra time at 52% power and recover 22% faster for 2 rounds. |
| **21** | **Rose & Nara** | `Playroom Bounce` -> `Wild Playroom Bounce` -> `Unstoppable Playroom Bounce ★` | `Nara` Set-Up -> `Rose` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Nara` Attack Extension | Steals 1 enemy buff, applies Drenched to the target, and heals both Rose and Nara for 15% Max HP. | **B1-B2:** Party gains 25% Max HP shields and +20% Evasion for 2 rounds. **B3 ★:** Party gains 35% Max HP shields and +30% Evasion for 2 rounds. |
| **22** | **Rose & Amy** | `Carpool Fastball` -> `Turbo Carpool Fastball` -> `SuperMom Carpool Fastball ★` | `Amy` Set-Up -> `Rose` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Amy` Attack Extension | Cleanses Slow and Fatigue from the whole party and triggers a free 1-hit follow-up from Rose. | **B1-B2:** Heals party 25% on Super Tag Team; party Speed matches fastest ally and <=3 Pep skills recover 25% faster for 2 rounds. **B3 ★:** Heals party 25% on Super Tag Team; party Speed matches fastest ally and <=3 Pep skills recover 38% faster for 2 rounds. |
| **23** | **Rose & Justin** | `Dad-Power Spike` -> `Heavy Dad-Power Spike` -> `6'4" Dad-Power Spike ★` | `Rose` Set-Up -> `Justin` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Justin` Attack Extension | Bypasses enemy shields and Guard Stance and lowers target Defense by 15% (2 turns). | **B1-B2:** Deals 2x damage vs Flustered on Super Tag Team; Clobber and Racket moves ignore shields and gain +20% Attack for 2 rounds. **B3 ★:** Deals 2x damage vs Flustered on Super Tag Team; Clobber and Racket moves ignore shields and gain +30% Attack for 2 rounds. |
| **24** | **Rose & Olivia** | `Playdate Ricochet` -> `Rowdy Playdate Ricochet` -> `Cousin-Chaos Playdate Ricochet ★` | `Olivia` Set-Up -> `Rose` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Olivia` Attack Extension | Inflicts -20% Accuracy and Slow (2 turns) across the target enemy's entire row. | **B1-B2:** Allies heal 12% Max HP at the start of their turn and multi-hit skills build 2x Tag Team Gauge for 2 rounds. **B3 ★:** Allies heal 18% Max HP at the start of their turn and multi-hit skills build 2x Tag Team Gauge for 2 rounds. |

#### Group D: Deedee's Remaining 6 Pairings (`#25` to `#30`)

| # | Pair | Same-Theme Titles (`Bond 1 -> Bond 2 -> Bond 3 ★`) | Reusable Clip Sequence (+ Swappable Active Vibe Objects on Canvas) | Tag Team Bonus (`50%`, `Bond 2+`) | Super Tag Team 2-Round Party Aura (`100%`, `Bond 1 -> Bond 3 ★`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **25** | **Deedee & Boppy** | `51-Year Volley` -> `Steaming 51-Year Volley` -> `Golden-Anniversary 51-Year Volley ★` | `Boppy` Set-Up -> `Deedee` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Boppy` Attack Extension | Strips 1 buff from the target, lowers its Attack by 20% (2 turns), and heals the lowest-HP ally for 15% Max HP. | **B1-B2:** Party gains 25% Max HP shields, takes -30% area damage, and reflects Sizzle/Drench chip damage for 2 rounds. **B3 ★:** Party gains 35% Max HP shields, takes -45% area damage, and reflects 1.5x Sizzle/Drench chip damage for 2 rounds. |
| **26** | **Deedee & TNB** | `Coaster-Rule Serve` -> `Glazed Coaster-Rule Serve` -> `Spotless Coaster-Rule Serve ★` | `TNB` Set-Up -> `Deedee` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Deedee` Attack Extension | Gives 25% Max HP debuff-blocking clay shields to the 2 lowest-HP allies. | **B1-B2:** 100% of any healing past full HP converts into a shield (up to 40% cap) that reflects 30% damage for 2 rounds. **B3 ★:** 100% of any healing past full HP converts into a shield (up to 40% cap) that reflects 45% damage for 2 rounds. |
| **27** | **Deedee & Nara** | `Under-Table Toss` -> `Warm Under-Table Toss` -> `Eighth-Chair Under-Table Toss ★` | `Deedee` Set-Up -> `Nara` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Nara` Attack Extension | Cleanses all debuffs on Nara and Deedee and applies Drenched across the target enemy row. | **B1-B2:** Removes 2 Composure pips & heals party 30% on Super Tag Team; party deals +15% dmg, takes -10% dmg, and gains +1 Pep when aura ends. **B3 ★:** Removes 2 Composure pips & heals party 30% on Super Tag Team; party deals +22% dmg, takes -15% dmg, and gains +2 Pep when aura ends. |
| **28** | **Deedee & Amy** | `Double-Mom Check` -> `Strict Double-Mom Check` -> `Matriarch Double-Mom Check ★` | `Amy` Set-Up -> `Deedee` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Amy` Attack Extension | Strips 1 buff from the target, lowers its Attack by 25% (2 turns), and cleanses 1 ally. | **B1-B2:** Locks enemy area attacks (1t) & heals party 25% on Super Tag Team; Support skills cost -1 Pep and recover 25% faster for 2 rounds. **B3 ★:** Locks enemy area attacks (1t) & heals party 25% on Super Tag Team; Support skills cost -2 Pep and recover 38% faster for 2 rounds. |
| **29** | **Deedee & Justin** | `Clean-Sweep Smash` -> `Heavy Clean-Sweep Smash` -> `Full-House Clean-Sweep Smash ★` | `Deedee` Set-Up -> `Justin` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Deedee` Attack Extension | Strips all shields and buffs from the target enemy and gives 20% Max HP shields to Front-row allies. | **B1-B2:** Party gains +25% Defense and deals +25% extra damage to Drenched or unbuffed enemies for 2 rounds. **B3 ★:** Party gains +38% Defense and deals +38% extra damage to Drenched or unbuffed enemies for 2 rounds. |
| **30** | **Deedee & Olivia** | `Family-Care Wave` -> `Double Family-Care Wave` -> `Two-Coast Family-Care Wave ★` | `Olivia` Set-Up -> `Deedee` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Olivia` Attack Extension | Heals 2 allies for 20% Max HP, clears their debuffs, and applies Drenched to the target. | **B1-B2:** Heals party 40% & Drenches foes on Super Tag Team; blocks next debuff on every ally and grants +1 Pep/turn for 2 rounds. **B3 ★:** Heals party 40% & Drenches foes on Super Tag Team; blocks 2 debuffs on every ally and grants +1 Pep + 10% shield/turn for 2 rounds. |

#### Group E: Boppy's Remaining 5 Pairings (`#31` to `#35`)

| # | Pair | Same-Theme Titles (`Bond 1 -> Bond 2 -> Bond 3 ★`) | Reusable Clip Sequence (+ Swappable Active Vibe Objects on Canvas) | Tag Team Bonus (`50%`, `Bond 2+`) | Super Tag Team 2-Round Party Aura (`100%`, `Bond 1 -> Bond 3 ★`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **31** | **Boppy & TNB** | `Zero-Hurry Pitch` -> `Blazing Zero-Hurry Pitch` -> `Five-Alarm Zero-Hurry Pitch ★` | `TNB` Set-Up -> `Boppy` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `TNB` Attack Extension | Applies Toasty and lowers target Defense by 25% (2 turns). | **B1-B2:** Party is immune to Slow and turn-bar pushback, and Sizzle and Razzle hits deal +25% damage for 2 rounds. **B3 ★:** Party is immune to Slow and turn-bar pushback, and Sizzle and Razzle hits deal +38% damage for 2 rounds. |
| **32** | **Boppy & Nara** | `Porch-Watch Haul` -> `Fierce Porch-Watch Haul` -> `Unbreakable Porch-Watch Haul ★` | `Boppy` Set-Up -> `Nara` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Boppy` Attack Extension | Pulls a Back-row enemy to the Front, locks its single-target aggro onto Boppy, and heals Nara for 20% Max HP. | **B1-B2:** Whenever an enemy hits an ally, Boppy and Nara trigger a free counter-hit (once per round) for 2 rounds. **B3 ★:** Whenever an enemy hits an ally, Boppy and Nara trigger a 1.5x-power free counter-hit (once per round) for 2 rounds. |
| **33** | **Boppy & Amy** | `Hall-Monitor Block` -> `Strict Hall-Monitor Block` -> `Ironclad Hall-Monitor Block ★` | `Amy` Set-Up -> `Boppy` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Amy` Attack Extension | Pushes the target 25 ticks back and cancels/locks its charge-up or area attack for 1 turn. | **B1-B2:** Inflicts -25% Atk & Slow on foes on Super Tag Team; party gains +20% Defense and +20% Speed for 2 rounds. **B3 ★:** Inflicts -25% Atk & Slow on foes on Super Tag Team; party gains +30% Defense and +30% Speed for 2 rounds. |
| **34** | **Boppy & Justin** | `Heavy-Iron Drive` -> `Reinforced Heavy-Iron Drive` -> `Overbuilt Heavy-Iron Drive ★` | `Boppy` Set-Up -> `Justin` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Justin` Attack Extension | Breaks Guard Stance and shields on the target and permanently cracks 10% base Defense (once per enemy). | **B1-B2:** Front-row allies take -35% damage and remove +1 extra Composure pip on Clobber hits for 2 rounds. **B3 ★:** Front-row allies take -50% damage and remove +1 extra Composure pip on Clobber hits for 2 rounds. |
| **35** | **Boppy & Olivia** | `Whopper Fact-Check` -> `Live Whopper Fact-Check` -> `Prime-Time Whopper Fact-Check ★` | `Boppy` Set-Up -> `Olivia` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Boppy` Attack Extension | Flips 1 enemy buff into a debuff and applies Toasty plus anti-dodge (2 turns). | **B1-B2:** Party attacks cannot miss and gain +25% Crit Rate for 2 rounds. **B3 ★:** Party attacks cannot miss and gain +35% Crit Rate for 2 rounds. |

#### Group F: TNB's Remaining 4 Pairings (`#36` to `#39`)

| # | Pair | Same-Theme Titles (`Bond 1 -> Bond 2 -> Bond 3 ★`) | Reusable Clip Sequence (+ Swappable Active Vibe Objects on Canvas) | Tag Team Bonus (`50%`, `Bond 2+`) | Super Tag Team 2-Round Party Aura (`100%`, `Bond 1 -> Bond 3 ★`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **36** | **TNB & Nara** | `Jefferson-Loop Pass` -> `Fast Jefferson-Loop Pass` -> `Full-Speed Jefferson-Loop Pass ★` | `Nara` Set-Up -> `TNB` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Nara` Attack Extension | Applies Blind (1 turn), -20% Attack, and Drenched (2 turns) to the target, and pulls TNB and Nara 15 ticks forward. | **B1-B2:** Party gains +25% Speed and +25% Evasion for 2 rounds. **B3 ★:** Party gains +38% Speed and +38% Evasion for 2 rounds. |
| **37** | **TNB & Amy** | `Coast-Tempo Handoff` -> `Express Coast-Tempo Handoff` -> `Nonstop Coast-Tempo Handoff ★` | `Amy` Set-Up -> `TNB` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Amy` Attack Extension | Pulls the slowest ally 20 ticks forward and gives them +20% Speed (2 turns). | **B1-B2:** All allies recover 25% faster after acting (25% fewer Recovery Ticks) for 2 rounds. **B3 ★:** All allies recover 35% faster after acting (35% fewer Recovery Ticks) for 2 rounds. |
| **38** | **TNB & Justin** | `Workshop Surge` -> `Arcing Workshop Surge` -> `240-Volt Workshop Surge ★` | `Justin` Set-Up -> `TNB` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `TNB` Attack Extension | Applies both Toasty and Dazzled (2 turns) to the target and 1 adjacent enemy. | **B1-B2:** Every Prime status applied splashes 30% Razzle/Sizzle damage to adjacent enemies for 2 rounds. **B3 ★:** Every Prime status applied splashes 45% Razzle/Sizzle damage to adjacent enemies for 2 rounds. |
| **39** | **TNB & Olivia** | `Downtown Sweep` -> `Express Downtown Sweep` -> `Breaking-News Downtown Sweep ★` | `TNB` Set-Up -> `Olivia` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `TNB` Attack Extension | Applies Dazzled, strips 1 buff from the target, and pulls 1 ally 15 ticks forward. | **B1-B2:** Triggering a Detonation builds +15% extra Tag Team Gauge and refunds +1 Pep to TNB and Olivia for 2 rounds. **B3 ★:** Triggering a Detonation builds +22% extra Tag Team Gauge and refunds +2 Pep to TNB and Olivia (within cap) for 2 rounds. |

#### Group G: Nara's Remaining 3 Pairings (`#40` to `#42`)

| # | Pair | Same-Theme Titles (`Bond 1 -> Bond 2 -> Bond 3 ★`) | Reusable Clip Sequence (+ Swappable Active Vibe Objects on Canvas) | Tag Team Bonus (`50%`, `Bond 2+`) | Super Tag Team 2-Round Party Aura (`100%`, `Bond 1 -> Bond 3 ★`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **40** | **Nara & Amy** | `Road-Pace Pounce` -> `Power Road-Pace Pounce` -> `Gold-Star Road-Pace Pounce ★` | `Amy` Set-Up -> `Nara` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Amy` Attack Extension | Pulls Amy 15 ticks forward, heals Nara for 20% Max HP, and lowers target Defense by 20% (2 turns). | **B1-B2:** Party gains +20% Attack, +20% Speed, and immunity to Slow and Fatigue for 2 rounds. **B3 ★:** Party gains +30% Attack, +30% Speed, and immunity to Slow and Fatigue for 2 rounds. |
| **41** | **Nara & Justin** | `Backyard Flush-Out` -> `Locked Backyard Flush-Out` -> `Full-Perimeter Backyard Flush-Out ★` | `Justin` Set-Up -> `Nara` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Justin` Attack Extension | Pulls a Back-row enemy to the Front, strips Guard Stance, and lowers its Defense by 25% (2 turns). | **B1-B2:** Back-row enemies lose their 20% Clobber damage reduction and take +25% extra Clobber and Razzle damage for 2 rounds. **B3 ★:** Back-row enemies lose their 20% Clobber damage reduction and take +38% extra Clobber and Razzle damage for 2 rounds. |
| **42** | **Nara & Olivia** | `Spotlight Fetch` -> `Live Spotlight Fetch` -> `Prime-Time Spotlight Fetch ★` | `Nara` Set-Up -> `Olivia` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Nara` Attack Extension | Lowers target Evasion by 20%, blocks dodging, and lowers Defense by 20% (2 turns). | **B1-B2:** Party attacks never miss and gain +30% Crit Damage for 2 rounds. **B3 ★:** Party attacks never miss and gain +45% Crit Damage for 2 rounds. |

#### Group H: Amy's Remaining 2 Pairings (`#43` to `#44`)

| # | Pair | Same-Theme Titles (`Bond 1 -> Bond 2 -> Bond 3 ★`) | Reusable Clip Sequence (+ Swappable Active Vibe Objects on Canvas) | Tag Team Bonus (`50%`, `Bond 2+`) | Super Tag Team 2-Round Party Aura (`100%`, `Bond 1 -> Bond 3 ★`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **43** | **Amy & Justin** | `Gregori House-Call` -> `Strict Gregori House-Call` -> `Unbreakable Gregori House-Call ★` | `Amy` Set-Up -> `Justin` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Justin` Attack Extension | Lowers target Defense by 15% (2 turns), strips Guard Stance, and pushes the target 20 ticks back. | **B1-B2:** Lowers enemy Atk/Def 25% on Super Tag Team; party gains +20% Attack and +1 pip shave on Pet Peeve hits for 2 rounds. **B3 ★:** Lowers enemy Atk/Def 25% on Super Tag Team; party gains +30% Attack and +1 pip shave on all hits (once/turn) for 2 rounds. |
| **44** | **Amy & Olivia** | `Working-Mom Relay` -> `Color-Coded Working-Mom Relay` -> `Two-Coast Working-Mom Relay ★` | `Olivia` Set-Up -> `Amy` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Olivia` Attack Extension | Heals the whole party for 15% Max HP, clears 1 debuff, and gives Amy and Olivia +20% Speed (2 turns). | **B1-B2:** Heals party 30% on Super Tag Team; active buffs on allies do not tick down and allies gain +1 Pep/turn for 2 rounds. **B3 ★:** Heals party 30% on Super Tag Team; active buffs on allies do not tick down and allies gain +1 Pep + 15% Speed/turn for 2 rounds. |

#### Group I: Justin & Olivia's Final Pairing (`#45`)

| # | Pair | Same-Theme Titles (`Bond 1 -> Bond 2 -> Bond 3 ★`) | Reusable Clip Sequence (+ Swappable Active Vibe Objects on Canvas) | Tag Team Bonus (`50%`, `Bond 2+`) | Super Tag Team 2-Round Party Aura (`100%`, `Bond 1 -> Bond 3 ★`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **45** | **Justin & Olivia** | `Grid-to-Desk Surge` -> `High-Output Grid-to-Desk Surge` -> `240-Volt Grid-to-Desk Surge ★` | `Justin` Set-Up -> `Olivia` Strike (`+B2` Dual-Object Fusion VFX) -> `+B3 ★` `Justin` Attack Extension | Cancels an enemy charge-up attack, flips 1 enemy buff into a debuff, and applies Dazzled (2 turns). | **B1-B2:** Enemy counter-attacks and enemy buffs are disabled for 1 turn, and party Razzle and Racket moves deal +25% damage for 2 rounds. **B3 ★:** Enemy counter-attacks and enemy buffs are disabled for 1 turn, and party Razzle and Racket moves deal +38% damage for 2 rounds. |

## 6. Five-Stage Engine Implementation Roadmap (On Top of Built Battle 3)

Do **not** rewrite Battle 3 from scratch, and do **not** modify `bestiary-v11.md` (Bestiary rebalancing is explicitly deferred until after the story/script rewrite). Implement `v12.1` as five incremental, testable commits on top of the live engine:

| Stage | Scope on Built Engine | Gate Before Next Stage | 
| ----- | ----- | ----- | 
| **Stage A: 6-Move Kits, Chapter Gates & Save Migration** | Add the `2` new Core Skills per Vibe in `data/b3-kit-*.js` (`180` total, **including Producer's 6-move `Pizza King` kit superseding `c-pizzaworkshop`**, preserving live `Candy Crusher` Trait/Quirks & leaving `Bestiary` untouched); gate Vibe 2 (`Ch. 5`) and Vibe 3 (`Ch. 12`) by chapter/flag; add `Section 1.5` save migration and `Rose Mode` defaults. | Existing saves load cleanly; `Ch. 1-4` Starting Vibes playtest green in `ADMIN -> BATTLE LAB`. | 
| **Stage B: Overpep (`Extra +2 Pep`) Scroll Pill** | Add `overpep` fields to Core Skills (`S1-S4`) and wire the `Extra (+2 Pep)` pill (`110` Base Recovery) on the Rolled Parchment Scroll (hidden/auto in `Rose Mode`). | Single-to-Row widening and Pep/Recovery math verified in Battle Lab. | 
| **Stage C: `MAIN / MINOR` 7-Row Ledger Mock & Pocket Picker** | Mock the Dec 1 `7`-row zero-scroll Wooden Ledger with clickable `MAIN` and `MINOR` pennant tabs (`2` curated Pocket skills at `Ch. 7+`, `3` in `Ch. 18` Casual Mode) + automatic Rank-linked `★ -> ★★ -> ★★★` free Fork toggles across all `120` Core Skills. | Visual UI sign-off on the 7-row `MAIN / MINOR` pennant view before merging. | 
| **Stage D: Existing Gear Scrapbook Pins (`Ch. 7+`)** | Attach the `20` `Section 3` passive IDs to existing Gear items, track `4`-battle mastery counts, and expose the `1` `Scrapbook Pin` passive slot from `Ch. 7+`. | Zero stat inflation on `Ch. 1-6`; 4-battle mastery unlock verified. | 
| **Stage E: 45-Pair Bond Engine (`engine/b3-ruckus.js`)** | Wire `Section 5.1` `Combo Attack` formula, act-scaled `Bond I-III ★` pair titles (clean-slate single-theme Bond 1-3 titles), universal-status Pair Riders, and 2-round Pair Auras using Layer 1 partner move-clip Canvas compositing + Layer 2 optional `<hero>_bond3_topper` lookup. | All 45 pairs resolve flavors, riders, and audio skins cleanly in Battle Lab with `0` blocking animations. | 
