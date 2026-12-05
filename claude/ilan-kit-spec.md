# Ilan's kit: 3 Vibes, 18 moves (approved by Tom 2026-12-04 19:50)

| Question | Answer |
|---|---|
| Status | Approved by Tom on 2026-12-04 (19:50, "ok approved"). NOT built. The install is card c-ilan-install. |
| Who | Ilan, Tom's very good friend from college. Optional recruit, 5'8, home Los Angeles (recruited through Sol, Angel City Cab Co., claude/next-addendum-ilan.md). |
| Facts used | Only Tom's (claude/canon-addendum.md, "Ilan and Bobby"): doctorate in neuropsychology from lab research with rats (he has never worked with human patients, Tom 19:43); head of regulatory affairs for a pharma company; always traveling on American Airlines with better status than Tom; dreams of leaving his corporate job to become a pilot; a taste for the finer things in life. |
| Format | Section 4 of claude/battle-spec-v12.1.md. Sections 1 to 3 of that file win over any line here (Ranks, stars, forks, Overpep, Capstone banner, lengths). v12.1 itself is not edited. |
| Unlocks | Starting Vibe on joining; Vibe 2 from chapter 5; Vibe 3 from chapter 12. He is an optional recruit, so he joins with every Vibe the family already has open (v12.1 section 1.2), with the late-joiner VP pool of section 1.3. |
| Roles | Tempo, Support, Striker (three different roles). |
| Animation | Lengths of v12.1 section 2.8. Every video is one simple action with at most one held prop; everything listed under "The game draws" is drawn by the engine (CLAUDE.md "Designing a move", "A thing that leaves the hand is drawn by the game"). Nothing is drawn stuck on a monster's body: the ground line or the screen. Capstones are full screen, open with the 1 s banner and run 10 s. His standard clips exist (art/raw/clips/std-ilan-*). |

## Design decisions (Tom, 2026-12-04)

| # | Decision |
|---|---|
| D1 | Three Vibes approved 19:36 ("ok proceed"): Brain Doc (his doctorate and his regulatory job), Red-Eye Pro (always traveling, the finer things), Future Pilot (his dream). |
| D2 | 19:43: "Ilan doesnt work with humans he's only worked in labs with rats." No exam of a person in any move. |
| D3 | 19:48: "his first vibe is too rat heavy." One rat move only: the Capstone Rat Race (a kind double meaning: his rats race, and he dreams of leaving the corporate rat race). The rats are drawn by the game, never in his video. No monster in the game is a rat (checked). |
| D4 | Airline status jokes belong to Tom (Frequent Flier). Ilan's travel Vibe is sleep, time zones and arriving fresh, with no status, lounge, upgrade, bag, gate or boarding. The status rivalry with Tom is kept for a Tom and Ilan Tag Team (ideas below). |
| D5 | No food in his Vibes (five Vibes already use food; Pizza King owns the candlelit gourmet dinner). His taste for the finer things is a silk eye mask, a fine two-dial watch, a garment steamer and a hotel suite. |
| D6 | One airplane Capstone only (First Solo Flight, a small plane seen from the cockpit). Tom's Capstone is an airliner seen from the ground with marshal wands and aviator sunglasses; Ilan has no airliner, wands, sunglasses, announcements, video games or throttles. Red-Eye Pro's Capstone is a hotel wake-up, not a plane. |
| D7 | The chapter 10 gear Pin "Lounge Eye Mask" (`eyemask`) is an item, not a move; Eye-Mask Snap is kept. |
| D8 | Three new things owned by his Vibes (v12.1 section 2.6, "A status owned by a Vibe"): *Foggy* and *Well Rested* (statuses) and *Checklist* (a counter, like Boppy's Whopper Tally). |

## Vibe 1 (Starting Vibe): Brain Doc

- **Role & Lean:** Lab Neuroscientist & Memory Wiper (`Tempo`: `+15% Speed`)
- **Subtitles:** `Lab Grad Student` -> `Dr. Ilan` -> `Head of Regulatory ★`
- **Status *Foggy* (owned by this Vibe):** the monster forgets what it was doing. The next wind-up (`charge_up`) or self-buff it starts fizzles and wastes its turn; if it starts neither, its next attack has `-15%` Accuracy. Ends when used or after `2` turns. Counts as a Mental status (cleansed with them). An act flagged `noInterrupt` never fizzles (v12.1 2.5); it takes the Accuracy line instead.
- **Trait `Undivided Attention`:** Ilan deals `+20%` damage to *Foggy* monsters. When a *Foggy* monster's act fizzles, it loses `1` Composure (within the 3-pip cap).
- **Quirk A (`Photographic Memory`):** After a monster acts, Ilan's next skill on that monster has `+25%` Crit Rate.
- **Quirk B (`Signed Off`):** Stripping a buff or making an act fizzle pulls Ilan `15` ticks forward (`1/round`).
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Tuning Fork* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Tempo Shove:** pushes hit foes `15` ticks); *Beaker Splash* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes); *Side Effects* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Not Approved* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Quick Tempo:** `-15` Base Recovery Ticks).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `Brain Model` *(NEW)* | `0 Pep` (`+2`), Razzle | 1 Foe | `4 s` | Holds up a pink plastic brain model and taps the part that forgets things: light Razzle hit + *Foggy* (`1t`). |
| **Skill 1 (R1)** | `Tuning Fork` *(NEW)* | `2 Pep`, Racket | 1 Foe | `5 s` | Strikes a lab tuning fork and holds it up as ringing waves roll at the monster: standard Racket hit, *Foggy* (`2t`), and `15`-tick pushback. **Overpep (`4p`):** Rings across an **Enemy Row**. |
| **Skill 2 (R1)** | `Beaker Splash` *(NEW)* | `3 Pep`, Drench | Enemy Row | `5 s` | Tips a big glass lab beaker in one careful pour: light Drench hit (`Drenched`, `2t`) and `-15%` Speed (`2t`). **Overpep (`5p`):** Splashes **all foes**. |
| **Skill 3 (R2)** | `Side Effects` *(NEW)* | `3 Pep`, Racket | Enemy Row | `7 s` | Reads a drug label's side-effect list at top speed as the paper unrolls to the floor: standard Racket hit, `Slow` (`-20%` Speed, `2t`) and `Fatigue` (`+20%` Recovery Ticks, `2t`). **Overpep (`5p`):** Reads to **all foes**. |
| **Skill 4 (R3)** | `Not Approved` *(NEW)* | `4 Pep`, Racket | 1 Foe | `7 s` | Slams a red rubber stamp as a giant red NOT APPROVED lands across the screen: standard Racket hit, strips `1` buff, the foe cannot gain buffs (`2t`), and *Foggy* (`1t`). **Overpep (`6p`):** Stamps an **Enemy Row**. |
| **Capstone (R4)** | `Rat Race` *(NEW)* | `5 Pep`, Razzle | All Foes | `10 s` | Full screen: the battle becomes a top-down lab maze and a swarm of white lab rats races through it while the monsters wander lost; a bell rings at the finish: heavy (`1.6`) AoE Razzle wave, *Foggy* on every foe (`2t`), `-1` Composure each, and `20`-tick pushback on all. |

## Vibe 2 (Unlocked Ch. 5): Red-Eye Pro

- **Role & Lean:** Rest-and-Refresh Medic (`Support`: `+15%` outgoing heals and shields)
- **Subtitles:** `Window-Seat Napper` -> `Red-Eye Regular` -> `Never Jet-Lagged ★`
- **Status *Well Rested* (owned by this Vibe):** heals `10% Max HP` at the start of each of the ally's turns and blocks `Fatigue`. `2t` unless a move says otherwise.
- **Trait `Sleeps Anywhere`:** Ilan's heals and shields also clear `Fatigue`. *Well Rested* allies gain `+10%` Speed.
- **Quirk A (`Noise Canceling`):** Allies holding an Ilan-applied shield or *Well Rested* take `20%` less Racket damage.
- **Quirk B (`Wheels Down`):** When *Well Rested* ends on an ally, that ally is pulled `15` ticks forward.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Noise Canceling* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Red-Eye Nap* (**Path A Heavy Impact:** `+25%` potency/shield | **Path B Quick Tempo:** `-15` Base Recovery Ticks); *Time-Zone Watch* (**Path A Jet-Lag Cure:** also grants the party `+10%` Speed `2t` | **Path B Iron Poise:** grants user `15% Max HP` shield); *Travel Steamer* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Heavy Impact:** `+25%` potency/shield).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `Eye-Mask Snap` *(NEW)* | `0 Pep` (`+2`), Clobber | 1 Foe | `4 s` | Stretches the strap of his silk eye mask and lets it snap: light Clobber hit and `-15%` Accuracy (`2t`). |
| **Skill 1 (R1)** | `Noise Canceling` *(NEW)* | `2 Pep`, Support | 1 Ally | `5 s` | Clicks his headphones on and a soft quiet bubble settles over an ally: `20% Max HP` shield, clears `Rattled`, and blocks the next Racket debuff. **Overpep (`4p`):** Covers **2 Allies**. |
| **Skill 2 (R1)** | `Red-Eye Nap` *(NEW)* | `3 Pep`, Support | 1 Ally | `5 s` | Pulls the eye mask down and dozes off standing up as calm drifts onto an ally: `15%` heal now + *Well Rested* (`2t`). **Overpep (`5p`):** Rests **2 Allies**. |
| **Skill 3 (R2)** | `Time-Zone Watch` *(NEW)* | `3 Pep`, Support | Whole Party | `7 s` | Taps his two-dial watch as a big clock face spins forward: pulls every ally `15` ticks forward and clears `Slow` and `Fatigue`. **Overpep (`5p`):** Also pushes **all foes** `15` ticks back. |
| **Skill 4 (R3)** | `Travel Steamer` *(NEW)* | `4 Pep`, Support | 2 Allies | `7 s` | One sweep of a handheld garment steamer puffs over two allies: clears all debuffs and grants a `25% Max HP` shield. **Overpep (`6p`):** Steams the **whole party**. |
| **Capstone (R4)** | `Hotel Wake-Up Call` *(NEW)* | `6 Pep`, Support | Whole Party | `10 s` | Full screen: a dark hotel suite, a ringing bedside phone, then the blackout curtains glide open on a golden city skyline and light floods the family: `30%` party heal, cleanses all debuffs, *Well Rested* (`3t`), and revives KO'd allies at `25% HP`. No damage. |

## Vibe 3 (Unlocked Ch. 12): Future Pilot

- **Role & Lean:** Checklist Ace (`Striker`: `+15% Attack`)
- **Subtitles:** `Ground School` -> `Student Pilot` -> `Captain Ilan ★`
- **Counter *Checklist* (owned by this Vibe, max `3`):** each Future Pilot move that says `+1 Checklist` checks one item.
- **Trait `Preflight Checklist`:** At `3` checks, Ilan's next skill deals `+40%` damage and ignores `Guard Stance`, then the Checklist clears. (First Solo Flight spends the Checklist its own way instead.)
- **Quirk A (`Roger That`):** When an ally hits the foe Ilan hit last, Ilan gains `+1 Checklist` (`1/round`).
- **Quirk B (`Smooth Landing`):** Spending a full Checklist grants Ilan a `15% Max HP` shield.
- **All 4 Core Skill `★★★` Forks (Unlocked Free at Vibe Rank 5 ★):** *Preflight Check* (**Path A Lingering Effect:** `+1` turn status/buff duration | **Path B Iron Poise:** grants user `15% Max HP` shield); *Pilot Alphabet* (**Path A Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes | **Path B Pep Spark:** refunds `+1 Pep` on Pet Peeve or Cleanse, `1/round`); *Paper Airplane* (**Path A Wide Reach:** `+20%` AoE/row potency | **Path B Tempo Shove:** pushes hit foes `15` ticks); *Turbulence* (**Path A Heavy Impact:** `+25%` potency | **Path B Breaker Edge:** shaves `+1` Composure on Primed/debuffed foes).

| Slot | Move Name | Cost & Flavor | Target | Anim | Base Effect & Overpep (`+2 Pep`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Basic** | `Clear Prop!` *(NEW)* | `0 Pep` (`+2`), Racket | 1 Foe | `4 s` | Cups a hand by his mouth, shouts and points as a spinning propeller gust hits: light Racket hit and `+1 Checklist`. |
| **Skill 1 (R1)** | `Preflight Check` *(NEW)* | `2 Pep`, Racket | Self | `5 s` | Runs a finger down his kneeboard checklist as three green ticks pop up: `+25%` Attack and `+20%` Crit Rate (`2t`), `+1 Checklist`. **Overpep (`4p`):** `+2 Checklist` instead, and `+15%` Speed (`2t`). |
| **Skill 2 (R1)** | `Pilot Alphabet` *(NEW)* | `2 Pep`, Racket | 1 Foe | `5 s` | Speaks into his headset mic as the letters B, O, O, M pop up above the monster and burst: standard Racket hit, `-15%` Defense (`2t`), `+1 Checklist`. **Overpep (`4p`):** Spells it across an **Enemy Row**. |
| **Skill 3 (R2)** | `Paper Airplane` *(NEW)* | `3 Pep`, Clobber | Enemy Row | `7 s` | Throws a crisp paper airplane that loops along the row: standard Clobber hit, `-20%` Evasion (`2t`), `+1 Checklist`. **Overpep (`5p`):** Glides past **all foes**. |
| **Skill 4 (R3)** | `Turbulence` *(NEW)* | `4 Pep`, Clobber | Enemy Row | `7 s` | Braces and shakes both fists like he is holding a yoke as the screen and the ground under the row shake: heavy Clobber hit, `Slow` (`-20%` Speed, `2t`), drops `Guard Stance`, `+1 Checklist`. **Overpep (`6p`):** Shakes **all foes**. |
| **Capstone (R4)** | `First Solo Flight` *(NEW)* | `6 Pep`, Clobber | All Foes | `10 s` | Full screen from the cockpit of a small plane: the runway rushes by, the plane lifts into blue sky, swoops low over the monster line and lands; Ilan grins with his new pilot wings: heavy (`1.6`) AoE Clobber wave, `+25%` power per Checklist check spent, `-2` Composure. Spends the Checklist. |

## Spoken lines and videos (one action per video; the game draws the rest)

Every line is 12 words or fewer, with contractions and no em dashes. Hands are named near hand and far hand. He faces left like the family.

| Vibe | Move | Spoken line | The video shows | The game draws |
|---|---|---|---|---|
| Brain Doc | Brain Model | "See this part? It forgets things." | Holds up a pink plastic brain model in his near hand and taps one spot on it with a finger of his far hand. | A small fog puff in front of the monster, at its feet. |
| Brain Doc | Tuning Fork | "Hear that? Now try to remember your plan." | Strikes a lab tuning fork once against his far palm and holds it up in his near hand. | Ringing sound waves rolling along the ground to the monster. |
| Brain Doc | Beaker Splash | "Careful. That's a very expensive beaker." | Tips a big glass lab beaker forward in one pour with his near hand; the far hand steadies the base. | The water leaving the beaker and the splash across the row. |
| Brain Doc | Side Effects | "May cause drowsiness, dizziness and sudden losing. Ask your doctor." | Holds a folded paper insert in both hands and reads it very fast, mouth moving. | The paper unrolling long to the floor; a drowsy swirl over the row on the ground line. |
| Brain Doc | Not Approved | "I've reviewed your application. Not approved." | Slams a red rubber stamp down once with his near hand, far hand flat as the pad. | A giant red NOT APPROVED stamp across the screen over the monster's area (screen space, not on its body). |
| Brain Doc | Rat Race | "Ready, set, go! And no, they don't want cheese." | Ilan raises his near hand like a starter and drops it once. | Full screen: the top-down maze, the swarm of white lab rats, the wandering monsters, the finish bell, the light burst. |
| Red-Eye Pro | Eye-Mask Snap | "Silk. Never the cheap ones." | Stretches the strap of a silk eye mask between both hands and lets the near end snap forward; the mask stays in his hand. | A snap flash in front of the monster. |
| Red-Eye Pro | Noise Canceling | "Click. And the whole world goes quiet." | Lifts headphones from around his neck onto his ears with both hands. | A soft quiet bubble over the ally. |
| Red-Eye Pro | Red-Eye Nap | "Wake me when we land." | Pulls a silk eye mask down over his eyes and dozes off standing, head tipping. | Drifting Zs and a calm glow on the ally. |
| Red-Eye Pro | Time-Zone Watch | "Hang on. What time is it here?" | Raises his far wrist and taps the face of his watch with his near hand. | A big two-dial clock face spinning forward. |
| Red-Eye Pro | Travel Steamer | "No wrinkles. Not on my watch." | Sweeps a handheld garment steamer across once in his near hand. | The puff of steam over the two allies. |
| Red-Eye Pro | Hotel Wake-Up Call | "Good morning! This is your wake-up call. Rise and shine." | Lifts a hotel phone receiver to his ear with his near hand and speaks. | Full screen: the dark suite, the ringing phone, the curtains opening, the golden skyline, the light on the family. |
| Future Pilot | Clear Prop! | "Clear prop!" | Cups his near hand by his mouth and shouts, far hand pointing at the monster. | A spinning propeller gust to the monster. |
| Future Pilot | Preflight Check | "Fuel, check. Flaps, check. Monster, check." | Holds a kneeboard checklist in his far hand and runs a finger of his near hand down it. | Three green ticks popping up beside him. |
| Future Pilot | Pilot Alphabet | "Bravo, Oscar, Oscar, Mike. That spells boom." | Wears a headset and holds the mic boom to his mouth with his near hand while speaking. | The letters B, O, O, M above the monster in screen space, then a burst. |
| Future Pilot | Paper Airplane | "Perfect fold. Watch her glide." | Throws a crisp paper airplane forward with his near hand. | The airplane after it leaves the hand, looping along the row. |
| Future Pilot | Turbulence | "Hold on. It's gonna get bumpy." | Braces his feet and shakes both fists side to side as if gripping a yoke. | The screen shake and the shaking ground under the row. |
| Future Pilot | First Solo Flight | "Tower, this is Captain Ilan. Ready for takeoff!" | Puts on his headset with both hands and gives one thumbs-up. | Full screen: the cockpit view, runway, takeoff, the low pass over the monsters, the landing, the pilot wings. |

## Ids for the install (new; an id never changes when a name does)

| Kind | Id | Name |
|---|---|---|
| Vibe | `ilan_brain` | Brain Doc |
| Vibe | `ilan_redeye` | Red-Eye Pro |
| Vibe | `ilan_pilot` | Future Pilot |
| Status | `foggy` | Foggy |
| Status | `well_rested` | Well Rested |
| Counter | `checklist` | Checklist |
| Trait / Quirks | `undivided_attention`, `photographic_memory`, `signed_off` | Brain Doc |
| Trait / Quirks | `sleeps_anywhere`, `noise_canceling_quirk`, `wheels_down` | Red-Eye Pro |
| Trait / Quirks | `preflight_checklist`, `roger_that`, `smooth_landing` | Future Pilot |
| Moves | `brain_model`, `tuning_fork`, `beaker_splash`, `side_effects`, `not_approved`, `rat_race` | Brain Doc |
| Moves | `eye_mask_snap`, `noise_canceling`, `red_eye_nap`, `time_zone_watch`, `travel_steamer`, `hotel_wake_up_call` | Red-Eye Pro |
| Moves | `clear_prop`, `preflight_check`, `pilot_alphabet`, `paper_airplane`, `turbulence`, `first_solo_flight` | Future Pilot |

Capstone tiers for v12.1 table 2.4: Rat Race heavy 1.6; Hotel Wake-Up Call no damage; First Solo Flight heavy 1.6 (plus its Checklist bonus).

## Tag Team pair ideas (ideas only; titles, numbers, riders and auras belong to the install and v12.1 section 5)

| Pair | Idea |
|---|---|
| Tom & Ilan | The status rivalry, kept out of both kits (D4): Tom flashes his Delta card, Ilan calmly flashes his American one, and their friendly one-upping turns into a team strike. Kind to both: neither loses. |
| Ilan & TNB | The two Angelenos: TNB throws a speckled bowl and Ilan admires it like fine art, then the bowl becomes the attack. |
| Ilan & Grace | Grace decorates Ilan's paper airplane with stickers and glitter before he throws it. |
| Ilan & Boppy | Sea and sky: Boppy's boat and Ilan's small plane race each other over Long Island Sound. |
| Ilan & Deedee | Spotless lab: Deedee cleans the beaker until it squeaks, Ilan pours. |
