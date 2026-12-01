# animreset: why the battle videos keep failing, and what the next session does (2026-11-30)

Tom (11-30 20:47): "i dont think you understand how much time ive spent trying to get these battle animations right and how important it is to me ... we need a fresh approach". (20:48): "ive tried making many videos using the battle guide. guess how they came out?"

## Facts (data/video-history.json on 2026-11-30, 203 recorded videos, $103.62)

| Verdict | Count |
|---|---|
| In the game or passed | 27 |
| Rejected | 73 |
| Unchecked | 103 |

Rose: 3 in the game, 37 rejected. Reasons on the rejected videos: part of the person past the edge of the picture 42, feet left their spot 18, background not flat magenta 10, the motion check said no about 25.

Reading: about three of four recorded reasons are framing, feet and background, which the wording of MOTION barely controls. Sessions kept rewriting MOTION.

## What failed in this conversation (Candy Crusher, card t-candycrusher-anims)

- The prompts turned each hit of a move into its own action (Just One Lick had two licks and two lunges in 3 s). The game draws the hits; the video needs one clear action.
- "Lunge with both feet planted" contradicts itself; the model stepped and the camera drifted.
- Tom was handed the plain hero picture as the first frame. The move's start picture must already hold the treat (docs/BATTLE_GUIDE.md, "A start picture for each move"). The lollipop appeared from nowhere.
- Lengths were all 5 s against the ladder in claude/move-staging-plan.md section 3 (fixed in candylen: 3, 4, 5, 7).
- Two takes on fal direct at 1080p cost Tom about $2 and both failed.

## What the next session does (no paid run until step 4)

1. Sort every rejected and every in-game video by cause, looking at the strips in art/video-history/, and report to Tom in one table: which causes come from the setup (how big the person is in the first frame, the pad, the model, the cutout needing flat magenta and planted feet) and which from the wording.
2. For the largest setup cause, propose ONE change to the setup with its evidence (for example more empty room around the person in the first frame; the matting route of the Pipeline Lock section in CLAUDE.md instead of a magenta cutout). Ask Tom before changing the route.
3. Write a shot list for Rose's four Candy Crusher moves: one line each, the single action the video shows and what the game draws. Tom approves the four lines.
4. One prompt, one take in the Battle Guide, look at its frames, then the rest.
