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
| 9 | 11-28 17:40 | No try. Compared the start pictures (idlestart1, card c-idlestart) | $0 | Take 2 started from the OLD hero picture (frame 0 differs from the approved idle's frame 0 by 0.45 of 255, compression noise), with the approved prompt word for word, seed 81 and every setting the same. It still huffs: chest 0.97, head up 0.97, the mouth opens in a smile and the blink falls in the nod. Takes 3 and 4 (new picture, same seed and prompt) also differ from each other. Row 1 was wrong to call take 2 a new hero take | |
| 10 | planned | Battle Guide take 8, new hero picture and take 7's prompt, with Wan's prompt expansion OFF (spec field body.expand false on body:tom:idle; nothing else changed except the per-take seed) | $0.50 | | |
| 11 | 11-28 21:40 | No video. Checked the request of Battle Guide take 9 (guide-work run 46225452741, 04:35 UTC) against the approved rev 1 request (wan-gen run 44854331690) field by field (idlereplay1) | $0 | Four fields differ: the prompt (ends "clip.his mouth stays closed", no space), enable_prompt_expansion (true then, false now), seed (81 then, 89 now) and the start picture (old hero, 1268 KB framed, then; new hero, 1169 KB framed, now). Endpoint, resolution, aspect ratio, duration, audio and both picture fields (start and end the same picture) are equal. Also found: take 2 was not a new request. It picked up take 1's fal request (01a216db-e318, sent 11-26 07:57 by run 45778513410, take 1 failed to save), and that request was the rev 1 request field for field: the same hero file (sha256 42eeead2...), framed the same way ("height filled, 70 px cut from each side", 1268 KB), the same prompt, seed 81, expansion on, same endpoint. So the exact replay was already drawn once, and it huffed | |
| 12 | planned | Exact replay of rev 1 on the wan-gen job path: job tom-idle-r1replay, sent once with no checks and no re-roll (`once`), the start picture is the exact bytes run 44854331690 sent (tools/art-library/replay/tom-idle-r1-frame.png, sha256 9e4adc9b..., from branch wangen), the prompt file it sent (wan-tom-idle-v1.txt, unchanged), seed 81, expansion on, same endpoint. Proved field for field by a dry run (tools/art-library/replay_check.py prints MATCH). Tom taps Generate on card t-idlereplay | $0.50 | | |
| 13 | 11-28 20:38 and 22:08 | Battle Guide takes 9 and 10: prompt expansion off, seeds 89 and 90 (Tom's taps) | $1.00 | take 8: chest 0.92, face down 1.15; take 9: chest 0.99, face down 1.04; take 10 not measured | "still huffs/sighs"; "still doesn't look right. I refuse for you to tell me that the issue isn't the way you made it" |
| 14 | planned | Battle Guide take 11: ONE change, the MOTION part of the prompt (idlewords1). It no longer says "breathes slowly and gently, his chest and shoulders rising and falling softly"; it says "almost motionless. His chest moves very slightly as he breathes quietly" and lists the shoulders among what stays put. Expansion stays off, so the model reads these words as written | $0.50 | | |

## What the tries proved (facts)

1. The prompt is not the cause. Tries 1, 3 and 4 used the approved prompt and settings and all came back about twice the size.
2. Every Battle Guide take (take 2, made from the old picture, included) lifts the head with the chest (the whole upper body rises). The old idle moves only the chest. That is the huff. No recut can remove it; a recut can only make it small.
3. Try 5 was Claude's mistake: the cut was sized by a shoulder edge measure that read 0.83 where the real rise was 0.28, and it was slowed to a fifth of the speed. The preview was shown at video size, not game size, and nothing checked for "too little".
4. The clip gate checks blinks, drift and facing. It never measured the size of the breath, so every sighing take passed.

5. Corrected 11-28 16:55: Claude said the seed fixes the performance. Take 7 (seed 87) disproved it: the breath, the nod and the timing are the same as with seed 81. With this start picture and this prompt the video model gives this performance whatever the seed. The new seed per take stays (it costs nothing) but is not a fix.

6. Corrected 11-28 17:40 (idlestart1): the start picture is not the cause either. Take 2 was the same request as the approved idle (same picture, prompt, seed 81, settings, endpoint) and gave a different performance. So the same request does not give the same video: the approved idle was one good draw, and every later draw acted more.
7. The one step in the request known to vary by itself is Wan's prompt expansion (`enable_prompt_expansion: true`, on in every Tom idle so far): the service has a language model rewrite the prompt before the video model reads it, fresh on each call. The extra acting in the takes (a smile with the mouth open, a nod, a sigh) is the kind of thing such a rewrite adds; the prompt asks for none of it. claude/video-battle-plan.md already names this setting as "the one dial for a second try if the model adds anything", and the Art Factory benchmark (`scripts/benchmark_run.py`) runs with it off. Not proven: fal does not return the rewritten prompt, so try 10 is the test.
8. Corrected 11-28 21:40 (idlereplay1): take 2 was take 1's request picked up again (same fal request id), and that request equals the approved rev 1 request field for field. Fact 6 stands, with a sharper reason: one exact replay of the approved request has already come back huffing. The replay of row 12 is a second draw of the same request; if it is calm, the approved idle and it are the calm draws and the request is not the cause; if it huffs, two of three draws of the approved request huff, and the approved idle was the lucky one.
9. Where "his mouth stays closed" came from (fact from the guideq queue rows; the hand is inferred): the Battle Guide page first sent it with take 5 (11-28 09:08 PT); takes 1 to 4 do not have it, and no repo file had it before then. The page sends the prompt kept in that browser by Edit prompt (`aot-guide-work`), and lower case with no space before it reads as typed there by hand. Build idlerecut1 (11-28 13:45) then copied take 6's prompt into data/guide-prompts.json as the used prompt (and into wan-tom-idle-v2.txt, which stays as the record of what made take 6), so takes 7, 8 and 9 carried it on any device. Removed in idlereplay1: the used prompt is the approved prompt again (rev 3) and the Battle Guide drops a copy kept in the browser.
Pictures: claude/idle/idlestart1-start-pictures.webp (old start picture, old idle frame 0, new start picture, take 7 frame 0) and claude/idle/idlestart1-old-vs-take2.webp (the head every 15 frames: approved idle above, take 2 from the same picture below).

9. Corrected 11-28 22:20 (idlewords1): facts 1 and the method's item 5 said the prompt was ruled out. That was a wrong conclusion. The same prompt giving the same sigh every time does not clear the prompt; it points at it. The MOTION sentence asks for "his chest and shoulders rising and falling", and a shoulder and head lift of about 1 percent is what every take shows. With prompt expansion on, the service rewrote the prompt before the model read it, so the approved idle may be a rewrite that toned the sentence down; with expansion off (takes 8 to 10) the model reads the sentence as written and gives what it asks for. Tom said so on the first message of the day.

## The method from now on

1. One target, in numbers: the table at the top. `tools/clip-bake/idle_check.py` fails an idle that is frozen (chest under 0.40), a sigh (chest over 0.85) or too slow to see (above half for more than 0.90 s). The limits are set from Tom's idle only; other people's idles are not judged by them until Tom has judged one.
2. Measure before Tom sees anything. A take or a recut that fails the check is not shown to him and not put in the game.
3. Show at game size, beside the approved idle. Never a full size video alone.
4. One change per try, and one new row in the table above per try, with the cost.
5. A new video is only worth paying for when its one change can move the head measure (prompt expansion off, or a different video model; the start picture was ruled out by fact 6). A reworded prompt is not such a change: three tries proved it.
6. Two misses the same way: stop and write it here.

## Open

The idle in the game (try 6) has the breath and no blink. Start picture differences, for the record (old hero against new hero): the old stands square to the viewer with the head nearly front-on and the eyes glancing to his left; the new is turned three quarters to the left, head and eyes to the left, mouth in a smile, about 2 percent smaller in the frame, more hair. None of these can be the cause, because take 2 used the old picture and still huffed (fact 6), so the start picture stays as it is (the Hero is the authority). Next single change: prompt expansion off for Tom's idle only (try 10). Tom makes take 8 in the Battle Guide (card t-idletake8); card c-idletake8 measures it with tools/clip-bake/idle_check.py and the method above. If it acts the same with expansion off, that is the second way the cause is ruled out, and the next change is a different video model (method item 5), not another take.
