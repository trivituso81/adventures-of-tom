# Tom's battle idle: the one history page and the method (idlebreath1, 2026-11-28)

Tom (2026-11-28 14:44): "I don't have a single place to keep track of the history of changes we've made around this... I just want to get this right and come up with the methodology to get it right." This page is that place. Every session that touches a battle idle reads it first and adds one row to the table before it ends.

## What the approved idle is, in numbers

Measured on the clip as the game plays it (`python3 -I tools/clip-bake/idle_check.py data/clips/<id>.js`), percent of the figure height.

| Measure | Approved old idle (wan-tom-idle-v1, old hero) | What it means |
|---|---|---|
| Chest rise | 0.56 | a small breath |
| Head rise | 0.00 | the head stays put, only the chest and shoulders move |
| Time above half the rise | 0.40 s | the breath is quick enough to see |
| One breath every | 4.00 s | then he stands still |

## Every try, in order

| # | When | What was tried | Cost | Result (measured) | Tom said |
|---|---|---|---|---|---|
| 0 | before 11-26 | Old hero, Wan 3.0 job `tom-idle` rev 1 | paid earlier | chest 0.56, head 0.00 | perfect |
| 1 | 11-26 | Battle Guide takes 2, 3, 4, new hero, same prompt and settings | $1.00 | chest 1.06 to 1.11, head 0.93 to 1.13 | not used |
| 2 | 11-28 morning | Art Factory idle on Kling v3 Pro, long prompt and negative prompt | about $0.50 | head bobs | huffing |
| 3 | 11-28 11:50 | Art Factory idle switched to the old Wan recipe (idlewan1) | $0.50 | head 0.70 | still huffs |
| 4 | 11-28 09:08 and 12:19 | Battle Guide takes 5 and 6, old recipe plus "his mouth stays closed" | $1.00 | chest 1.11 and 1.14, head 0.91 and 1.28 | almost sighing |
| 5 | 11-28 13:45 | No new video. Take 6 frames 22 to 32 slowed to a 4 s breath (idlerecut1) | $0 | chest 0.28, above half 1.88 s | doesn't move at all |
| 6 | 11-28 15:00 | No new video. Take 6 frames 22 to 36, the old idle's size and speed (idlebreath1) | $0 | chest 0.58, head 0.48, above half 0.40 s | "Ok but now the blink is gone...." |
| 7 | 11-28 15:40 | No try. Looked for a blink in takes 2 to 6 (guideseed1) | $0 | take 6 has none; takes 2, 3 and 5 blink only after the breath out, with the face dropped 1.38 percent (a nod), so a blink cut from them brings the nod back | |
| 8 | 11-28 16:08 | Battle Guide take 7, same prompt, new seed 87 (Tom's tap) | $0.50 | chest 0.82, face up 0.47 then down 1.19 (the nod), back at rest by frame 90: the same performance as takes 2 to 6, a little smaller. Not put in the game | |

## What the tries proved (facts)

1. The prompt is not the cause. Tries 1, 3 and 4 used the approved prompt and settings and all came back about twice the size.
2. Every new hero video lifts the head with the chest (the whole upper body rises). The old idle moves only the chest. That is the huff. No recut can remove it; a recut can only make it small.
3. Try 5 was Claude's mistake: the cut was sized by a shoulder edge measure that read 0.83 where the real rise was 0.28, and it was slowed to a fifth of the speed. The preview was shown at video size, not game size, and nothing checked for "too little".
4. The clip gate checks blinks, drift and facing. It never measured the size of the breath, so every sighing take passed.

5. Corrected 11-28 16:55: Claude said the seed fixes the performance. Take 7 (seed 87) disproved it: the breath, the nod and the timing are the same as with seed 81. With this start picture and this prompt the video model gives this performance whatever the seed. The new seed per take stays (it costs nothing) but is not a fix.

## The method from now on

1. One target, in numbers: the table at the top. `tools/clip-bake/idle_check.py` fails an idle that is frozen (chest under 0.40), a sigh (chest over 0.85) or too slow to see (above half for more than 0.90 s). The limits are set from Tom's idle only; other people's idles are not judged by them until Tom has judged one.
2. Measure before Tom sees anything. A take or a recut that fails the check is not shown to him and not put in the game.
3. Show at game size, beside the approved idle. Never a full size video alone.
4. One change per try, and one new row in the table above per try, with the cost.
5. A new video is only worth paying for when its one change can move the head measure (the start picture, or a different video model). A reworded prompt is not such a change: three tries proved it.
6. Two misses the same way: stop and write it here.

## Open

The idle in the game (try 6) has the breath and no blink. Seven videos of the new hero give the same breath, nod and blink-in-the-nod, so another take with the same picture and prompt is not worth paying for. The one thing that differs from the approved idle is the start picture: the old hero stood facing three quarters to the viewer, the new hero's head is turned left and the video turns it to the viewer (the check's words on takes 5 and 7: "Head turns from left to forward"). Next single change: the start picture (card c-idlestart). Not started.
