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

## Order of work

| Step | Who | Needs |
|---|---|---|
| A. Engine: gate on music, sequence, `levelup` state, stand-in, tests | Claude, card c-levelup1 | Nothing from Tom |
| B. Beat sheets for nine people and a plan page | Claude, card c-levelup-beats: done (levelupbeats1): `claude/studio/beats/levelup-<name>.json`, pilot page `claude/levelup-pilot-tom.md` | Nothing from Tom |
| C. Tom approves the beats in words | Tom, card t-levelup-beats | B |
| D. Pilot (Tom, Brush It Off): pictures, clips, matte, bake, wire | Claude, card c-levelup-pilot, with Tom's taps on a studio card (the API route, studio section 7) | C |
| E. Batches of three, then the last three | same | D plays right in the game (needs A) |
| F. Tom plays a real fight on the iPhone | Tom | A and D |

A and B are independent and can run in two conversations at once.
