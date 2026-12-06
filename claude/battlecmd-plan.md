# Battle command menu (battlecmd1, 2026-12-02)

Tom (12-02 10:00), with two mockup pictures (the Moves, Items, Guard, Escape ribbons; the Run away? scroll) and the sheet
`the_adventures_of_tom_battle_3_item_menu_mockup_sheet_2_.html` (10 labelled panels): "implement the attached menus and specs. you do not
need to match the visual style of either exactly, but rather adapt them for our exisiting visual design. in the first screen with Moves items
etc, we also need an item between Moves and Items called Combo". Card c-battlecmd1.

## What a turn shows now

| Step | What the player sees | Built in |
|---|---|---|
| A family member's turn opens | "<Name>'s turn!" and five ribbons where the move list stood (left of the acting member, same pointer): Moves, Double Team (the ribbon was Combo until radialitems1, Tom 12-05 19:53), Items, Guard, Escape. Nothing highlighted. | `b3RenderCmd` (engine/b3-command.js), drawn inside `#b3-list` so the list's place, slide and docking on short and upright screens are reused |
| Moves | The move list as before (Anyone, Basic, the two Vibes), with a Back tag | `B3.menu='moves'` |
| Combo | The Combo list: Double Team and Family Ruckus, each with its % and why it cannot be used yet. The Combo bar's marks still pick a Combo directly. | `B3.menu='combo'` |
| Items | (radialitems1: in a Battle Lab fight with the radial menu on a wide screen this is two radial columns, Heal and Boost and Throw, see docs/CHANGES.md "radialitems1"; the storybook list below is what every other fight shows.) The Family Bag's battle items in sections Heal, Wake Up, Pep and Boost, Throw; each row shows the count (x3) and greys with the reason when it would do nothing (Everyone is at full HP, Nobody is knocked out, Everyone has full Pep). The scroll shows what it does and Use. | `B3.menu='items'` |
| Guard | Used at once: Guard Stance (25% less damage until the end of the member's next turn) and 1 Pep, a Quick wait (80). | `b3CmdGuard` |
| Escape | The Run away? panel: "You won't earn XP or Vibe Points.", Keep Fighting and Escape. Greyed with the reason on a boss ("Can't run from a boss") and in a story-scene fight ("Can't run from this fight"). | `B3.menu='run'`, `b3RunAway` |

A free Skill's turn (someone granted it) opens straight on its Free list with no way back, as before.

## Items: what each bag item does in the new battle

Battle 3 had no bag (docs/BATTLE3.md said so). The items are the game's own Family Bag (`bag` in data/party.js); nothing new is invented.

| Bag field | Section | Target | New battle effect | Wait |
|---|---|---|---|---|
| `heal:N` (Warm Roll, Juice Box, Dino Bandage...) | Heal | one family member who is hurt (Nara only eats `dogOk`) | heals N HP | Quick 80 |
| `healAll:N` (Picnic Basket, Ellie's Gossip Tea) | Heal | everyone standing, no aim step ("Use on everyone") | heals N HP each | Normal 100 |
| `revive` (Wake-Up Whistle, Ellie's Hall Pass) | Wake Up | one knocked-out member | back up at half HP | Normal 100 |
| `vp:N` (Fizzy Lemonade, Hot Cocoa) | Pep and Boost | one member below full Pep | +N Pep | Quick 80 |
| `pep` (Gold Star Sticker) | Pep and Boost | everyone standing | Gold Star (hits, heals and shields 35% stronger, cannot miss; 2 turns) | Normal 100 |
| `dmg:N` (Water Balloon, Party Popper, Ellie's Good China) | Throw | one monster | N damage, no flavor | Quick 80 |
| `confuse` (Whoopee Cushion) | Throw | one monster | Blind (its next attack misses) | Quick 80 |
| `atkDown` (Kazoo, Ellie's Cue Cards) | Throw | one monster | Sensory Overload (deals 25% less damage) | Quick 80 |

- One item is taken from the bag when it is used (story fights: the real bag, saved). A Battle Lab fight gets its own test bag (`b3LabBag`), so the real bag is never touched there.
- The bag text in the menu and the shop (`effectText`) now says the new battle's effect.

## Calls Claude made (Tom can overrule)

| Call | Why |
|---|---|
| Guard also gives 1 Pep and a Quick wait | Without it Guard is always worse than the Basic (which also gives Pep and hits). |
| Escape always works when allowed (no chance roll) | The mockup has no fail state; kid friendly. |
| No Cleanse section | No bag item cleanses; the mockup's invented items (Band-Aid Strip, Cool Baby Wipe...) were not added. A Throw section was added for the bag's battle items. |
| Ribbons are the Combo bar's painted ribbon (`cribbon.webp`), gold when focused | The game's own frame art, the mockup's shape. |
| Items and Guard have no voice line and no video | Battle animations are out of the battle system's scope (repo CLAUDE.md); they play the existing give, cast and throw poses. |
