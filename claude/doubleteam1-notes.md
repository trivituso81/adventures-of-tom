# doubleteam1: the Double Team screen in the radial menu (card c-doubleteam1, Tom 2026-12-05)

What was built is in docs/CHANGES.md "doubleteam1". This file holds what a later session needs: where the pieces are, how the screen reads the rules, and where the spec and the live rules differ.

## Where things are
| Piece | File |
|---|---|
| The one source of the two names | `b3RuckusName` in engine/b3-ruckus.js ('Double Team', 'Super Double Team') |
| The screen: facts, tiles, header, card, input, gauge ghost, crossing flash | engine/b3-radial-dt.js, b3-radial-dt.css (new; not inside b3-radial.js on purpose) |
| Hooks into other files | `b3RenderRadial` and `b3RadTap` (b3-radial.js), `b3CmdPick` (b3-command.js), `b3IKey` and `b3AimUnits` (b3-deck.js), `b3RenderCombo` (b3-book.js), the 'ruckus' beat (b3-play.js) |
| Test | `python3 tools/doubleteam_test.py` (`DT_QUICK=1` skips the 45-pair fit pass) |

## How it reads the rules (it never writes one)
- Pair: the acting member and the next unit on the turn bar when that unit is a living family member with a Bond row (`b3BondRow`). Otherwise no pair: one shared line, no per-tile reason.
- Availability: `B3.deck` entries `ruckus:double` and `ruckus:full` and their `can` (from `b3RuckusPlan`, the stored gauge, not rounded).
- Damage words: `b3ComboAttack`, `b3ComboNumbers` (mult and pip cap by Bond rank), `b3ComboFlavor` (half 1 is the Set-Up partner's), `B3_RULES.combo`, `B3_RULES.aoeShare`, `B3_RULES.pep.refundCap`.
- Effect words: `B3_BONDS` (title, rider.text), `B3_BOND_FX[no].aura` (statuses and casts, rounds), `B3_STATUS[id].desc` and `.dur`. The rider and aura texts say "Ruckus" or "Tag Team" in the data; `b3dtWords` turns them into Double Team words for display only.

## Spec against the live rules (what differed; combat was not changed to match)
| Spec point | Live rule | What the screen does |
|---|---|---|
| Below 50 neither move, 50 to 99 Double Team, 100 both, "stored value not rounded" | Same (`F.ruckus < cost`, cost 50 / 100) | Same; 49.6 gives neither (test D2) |
| First menu pill below 50 | The old first menu refused the Combo pill below 50 with a "Needs 50%" note | In a radial fight the pill still shows "Needs 50%" greyed but opens the screen (so a tile can be inspected); story fights and non-radial Labs keep the refusal |
| "Partner is not a family member" | The rules say "A monster is up next" or "<A> and <B> have no Bond" (no Bond row means not one of the 10 Bond ids) | One shared line, "Needs a family member next on the turn bar."; the rules' own sentences are not shown |
| Reason on an unusable tile | The rules' reason is a long sentence ("The Double Team gauge is at 49.6%. ... needs 50%.") | Tile shows "Not enough Charge" (or "Nobody to hit"); the card shows the same short reason |
| Tile name | The deck entry's name is the pair's Bond title (so the list shows 135 titles) | The tile says the move's name; the Bond title is in the header and the card |
| One tap, "through the existing aim and confirm step" | The radial menu has no confirm; the storybook list confirms by a second tap | One tap uses it like an Abilities tile; aim is the monster tapped before, else the default; the preview shows by highlight, keys and hold |
| Super Double Team's aim | The plan has no foe options (it hits every monster), so the deck marked no monsters | `b3AimUnits` returns every live monster for a usable Super tile in a radial fight (display only) |
| Charge left after the spend | `b3Preview` gives the gauge change including the spend and rider gains | The gauge bar shows the hatched part and "After: n%" while a usable tile is highlighted; the card shows the same number |

## Left as they were
- "Ruckus" and "Ruckus gauge" in kit descriptions, Pins, the pairs' rider and aura source texts and the Battle Guide's JSON (guide-anims.json and friends). Only Combo, Tag Team and Family Ruckus were renamed in the sources that players read directly.
- Voice clips and any recorded line that says Tag Team or Combo (none were found in the lines table; recorded assets are never edited).

## Open for a later session
- Items screen (card radialitems1) edits the same files; `b3RadWant` lists the menus the radial menu draws ('moves', 'cmd', 'combo', and whatever Items adds).
- If Tom wants a confirm step before a 50% or 100% spend: tap highlights, second tap uses, as `b3Pick` does; change `b3dtTap` only.
