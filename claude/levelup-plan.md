# Level-up animations: assessment and plan (2026-12-05)

Owner: Claude. Cards: c-levelup1 (engine), c-levelup-beats (what each person does). Tom's ask (12-05 22:39): when the party defeats all enemies the party does the existing victory animation while the victory music plays; once both are complete the victory modal shows the XP results; each character who levels up performs a level up animation while their level up music plays; one character at a time, back to back, top of party to bottom; the animations need to be produced.

## What already exists (facts, read from the repo)

| Piece | State | Where |
|---|---|---|
| Party plays its victory video on a win | Built | `b3-ui.js` (B3P.cheer), `b3-clips.js` |
| Victory card waits for the longest victory video | Built tonight as victorywait1 | `b3WinWait` in `engine/b3-ui.js` |
| Victory jingle (6.1 s) | Plays, but the card does NOT wait for it. Longest victory clip is 3.1 s (Grace), most are 1.2 to 2.0 s, so the card opens while the jingle is still playing | `mcJingle` in `engine/music-clips.js` |
| Level up on the card | All rows tick together, one shared chime (the baked 4.1 s `levelup` jingle, once per card), a LEVEL UP badge. No character animation | `b7ShowCard` in `engine/feel.js`, `sfx.levelChime` in `music-clips.js` |
| Level up video | Does not exist. Standard states are idle, run, hit, dodge, guard, ko, victory (and guardidle) for nine people: Tom, Grace, Rose, Deedee, Boppy, TNB, Amy, Justin, Olivia. Ilan, Bobby and Nara have no standard clips yet | `data/clips/*-victory.js`, `b3cOf` |
| Level up music | One shared track, not one per person | `MC_TRACKS.levelup` |

## What is new

1. **Gate the card on the music too.** The card opens when the longest victory video has played once AND the victory jingle has ended (about 6.1 s). With sound off or no jingle loaded it waits for the video only.
2. **A level-up sequence on the card.** XP bars fill together. Then, for each member who levelled, in party order, one at a time: the row lights, Lv steps up, the bar refills, that person's level-up video plays on the battle screen and the level-up jingle plays. The next person starts when both have ended. A person who gains two levels in one fight gets one animation and one jingle, and the Lv number steps through both.
3. **A new standard state, `levelup`,** registered beside victory for the nine people above. A person with no level-up video yet (Ilan, Bobby, Nara, or anyone before their video is baked) keeps the idle loop, gets the game-drawn glow and the jingle, and the sequence still lasts as long as the jingle. No painted stills, ever (CLAUDE.md "No painted poses in battle").
4. **Production** follows the Animation Studio (`claude/animation-studio.md`): a beat sheet per person in words (Tom approves), pictures first, then one clip each, silent, body only, 3 to 4 s, starting and ending on the standing idle pose so it cuts back to the idle loop. The glow, sparkles and rising rings are drawn by the game, never in the video. Pilot one person, then three, then the rest. Nothing is paid without Tom's paste.

## My calls (change any of them by telling me)

| Call | Why |
|---|---|
| Level-up music stays the one shared 4.1 s jingle | "Their level up music" could mean one per person. Nine new tracks is a separate paid job; the sequence reads the track per person from one table, so it can be added later with no rework |
| A tap during the sequence skips to the finished card | Four level-ups in one fight is about 17 s; a forced wait every fight gets old |
| Clip length 3 to 4 s | The jingle is 4.1 s, so each person's turn is about 4.2 s whatever the clip length |
| Pilot person: Tom | He is the height and head baseline, and his standard clips are the reference the other eight were sized from |

## Tom's change (12-05 23:05): the old victory videos are the level-up videos

Tom: "i think we should move all the current victory animations into the level up animations, they are better suited for it. then we should just redo all the victory animations to be generic proud stances for each character". This replaces item 4 above and the nine invented level-up beats (written by levelupbeats1, purged by victoryswap1). Card c-victoryswap.

| Piece | Now |
|---|---|
| Level-up video | Each person's current victory video (Tom's uploads: Tom thumbs-up, Grace jump with arms out, Rose hugging her Lambies, Deedee clasped hands laughing, Boppy rock-on hands, TNB head-tilt smile, Amy flex, Justin arms crossed, Olivia hands on hips), renamed to the `levelup` state. Nothing is paid. Card c-levelup-swap, after c-levelup1 ships. |
| How a level-up plays | The person is holding their victory stance, so first their victory video plays backward to the idle (free), then the level-up video plays once and holds its last picture. The next person starts when the video and the jingle have both ended. |
| Until a new victory is baked | The victory state (and the Capstone banner picture, capvictory1) falls back to the person's levelup clip, so nothing goes blank; the fallback is deleted when the ninth new victory is baked. |
| New victory video | One generic proud stance per person, one clip from the idle into the stance, 2.0 s, held. Sheets `claude/studio/beats/victory-<name>.json` (slot `victory` in `tools/polish/beatsheet.py`), one Tom card t-victory-stances to approve all nine in words, pilot page `claude/victory-pilot-tom.md` (about $0.48, cap $0.70). |

## Order of work

| Step | Who | Needs |
|---|---|---|
| A. Engine: gate on music, sequence, `levelup` state, stand-in, tests | Claude, card c-levelup1 | Nothing from Tom |
| B. Move the nine victory videos to `levelup`, the backward lead-in, the victory fallback | Claude, card c-levelup-swap | A |
| C. Tom approves the nine proud stances in words | Tom, card t-victory-stances | Nothing |
| D. Victory pilot (Tom, Arms Folded): picture, clip, matte, bake | Claude, card c-victory-pilot, with Tom's taps on a studio card | B and C |
| E. Batches of three, then the last five, each with a grey anchor first | same | D plays right in a won fight |
| F. Tom plays a real fight on the iPhone | Tom | A, B and D |

## Built: part A (levelup1, 2026-12-05)

| Step | State |
|---|---|
| A. Engine: gate on music, sequence, `levelup` state, stand-in, tests | Shipped as levelup1 (card c-levelup1). `b3WinWait` waits for the victory jingle; `b7ShowCard` runs the one-at-a-time sequence; `body:<owner>:levelup` is a standard state; a person with no video keeps the idle loop and the game-drawn glow |
| Calls kept | One shared level-up jingle (`MC_TRACKS.levelup`, 4.1 s); a tap skips to the finished card; a turn with no jingle and no video lasts 1.8 s (`B3_LEVELUP_GLOW`) |
| For c-levelup-swap | A baked clip registers as `body:<owner>:levelup` in `data/moves/` (spec `{body:{clip:<id>}}`); the sequence plays it once from its first picture and holds its last. Its length sets the turn when it is longer than the jingle. The backward lead-in from the victory stance (Tom's 12-05 23:05 change) is NOT built here: the turn starts straight on the levelup clip's first picture (`b3cMemberFrame`, engine/b3-clips.js). The test registers a stand-in with `msSet` (tools/levelup_test.py) |


### levelup2 (2026-12-06): Tom 01:18, "the victory modal can be displayed as soon as the character victory animations are over even if the victory music didnt finish yet"

The card no longer waits for the victory jingle (`b3WinWait`). The first level-up turn waits for it (`b7ShowCard`, at most 12 s), so the level-up video and jingle still start together after the victory music. Part A's line "b3WinWait also waits for the victory jingle" is replaced by this.


## Built: part B (levelupswap1, 2026-12-06)

Card c-levelup-swap. The nine victory clips are `<who>_levelup` (files, specs, ids renamed). `B3_VICTORY_WAITING` (data/b3-clips.js) and `b3cVictoryFallback` (engine/b3-clips.js) give victory and the Capstone banner the levelup clip until each new stance is baked: the session that bakes a person's victory removes their id from the list, and the ninth deletes the list, the function, `b3cVictoryWaiting`, the `b3cStateCut` clause and the fallback check in tools/levelupswap_test.py. A person off the list plays their victory video backward first (`L.lead` in `b3cMemberFrame`), then the levelup clip. Test: tools/levelupswap_test.py.
