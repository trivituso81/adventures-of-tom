## battlecmd1 (2026-12-02): a turn now opens on Moves, Combo, Items, Guard and Escape; Items uses the Family Bag; Escape asks Run away? first

Card c-battlecmd1. Tom (12-02 10:00), with his mockup pictures and the Battle 3 item menu mockup sheet: "implement the attached menus and specs. you do not need to match the visual style of either exactly, but rather adapt them for our exisiting visual design. in the first screen with Moves items etc, we also need an item between Moves and Items called Combo". Plan and calls: `claude/battlecmd-plan.md`.
- **Ribbons.** "<Name>'s turn!" over five ribbons (the Combo bar's painted ribbon, gold when focused, grey with a reason pill) where the list stood, in an arc toward the acting member: Moves (the move list as before), Combo (Double Team and Family Ruckus with why one cannot be used; greyed "Needs 50%" below 50%; the Combo bar's marks still open it), Items, Guard, Escape. Every list has a Back tag; Esc and B go back. A free Skill's turn opens on its list as before.
- **Items.** The Family Bag's battle items in Heal, Revive, Boost and Throw, with counts and the item pictures; greyed with the reason when they would do nothing. One is used up per use (the real bag in story fights, a test bag in the Battle Lab). Heals are flat HP, revive half HP, Lemonade and Cocoa give Pep, the Gold Star Sticker gives everyone Gold Star, thrown items hit or put on Blind or Sensory Overload. The menu's and shop's item text now says the same.
- **Guard.** Guard Stance (25% less damage to the end of the next turn) and 1 Pep, a Quick wait.
- **Escape.** Run away? ("You won't earn XP or Vibe Points.", Keep Fighting, Escape). Always works from a map monster or a Lab fight; greyed on a boss and in a fight a story scene starts. The monster stays on the map.
- Rules: `node tools/b3-sim.js check` passes unchanged (no kit or monster number changed). Looked at 951 x 648, 1440 x 900, 852 x 393 and 393 x 852 (`tools/shots/battlecmd-*.png`). New test `python3 tools/battlecmd_test.py` ALL PASS.

## bghdinst1 (2026-12-02): the battle screen now uses the 30 HD backgrounds, loads only the fight's picture, and draws sharper on the Duo
## labstay (2026-12-02): Solo and test fights opened from the Battle Lab page go back to that page

Card c-labstay. Tom (12-02 11:02): "when I click on battle labs ... it like brings me back to the welcome screen menu. But once you enter battle labs, the only way you should go back to the main game screen or those gear screens is if the user manually does so in the top left corner".

- Cause: gearmenu made the gear menu open battle-lab.html, but Solo and the test fights open inside the game, and their Back and end of fight went to the in-game Battle Lab list on the welcome screen.
- Fix: every fight link on battle-lab.html carries `&from=lab`. For those, Back from the Solo fighter list (splashBack) and the end of a test fight (b3LabBack) return to battle-lab.html. After a Solo fight you still land on that fighter's Vibe list. Links without `from=lab` (the Battle Guide's See it in a fight, the dashboard) behave as before.
- Tests: checked in a browser: page Solo opens the picker, Back from Vibe list to fighter list to the page; a test fight's end returns to the page; no from=lab keeps the old behaviour; after a Solo fight the Vibe list shows. admin_hub_test.py passes. solo_test.py times out at 5 minutes with or without this change. Full smoke ran: its only complaint was the tags, bumped by ship.py.

## sfx1 (2026-12-02): ElevenLabs sound effects work in battle and inside voice clips (Rose's whoopee fart and raspberry first)
## sfx2 (2026-12-02): the whoopee fart and the raspberry are real ElevenLabs sounds

Tom approved the paid run (11:02). The sfx job made both files (about 176 credits in all); ElevenLabs refused the first raspberry prompt, so its wording lost "little kid" (rev 2). Rose's Mega Whoopee-Cushion Trap blast and the Supersonic Raspberry line now play them. Board: c-sfx2 retired, t-sfxhear asks Tom to listen.

## sfx-4 (2026-12-02): ElevenLabs sound effects made: raspberry

The sfx job made 1 sound effect file (raspberry) with the ElevenLabs sound-generation API, about 48 credits. They play in battle (`sfx` steps, `b3Sfx`) and as cues of spoken lines (data/voice-cues.js); until a file loads the synthesized sound of the same name plays. Facts: docs/SFX_CLIPS.md.

