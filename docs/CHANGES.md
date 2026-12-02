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

