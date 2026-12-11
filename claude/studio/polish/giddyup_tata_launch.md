# Polish log: giddyup_tata_launch

Written by tools/polish/loop.py score. One row per round of the critique loop (claude/studio/polish-loop.md section 5). Bar: every line 7 or more.

| Round | When | Changed before it | L1 | L2 | L3 | L4 | L5 | L6 | L7 | L8 | L9 | L10 | L11 | L12 | L13 | Lowest | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 3 | 2026-12-11 00:28 | dead gap removed (hit 5.13 to 4.43 s), storybook POWER UP, camera punch on Rose, longer B hold | 5 | 4 | 5 | 0 | 6 | 5 | 5 | 4 | 6 | 5 | 3 | 5 | 4 | 0 | FIX |


## Round 3 (2026-12-11 00:28): FIX

The critic saw: A blonde guest walks in from the left, hands a chocolate bar that flies to the girl in white (Grace) who glows with POWER UP +20% ATK, then little Rose in purple runs to the blue fish monster, a chocolate puddle splashes with 44 DAMAGE while the monster is a white blob, and Rose runs home. Rose poses: standing holding chocolate; running to monster; hidden in chocolate splat; running home.

| Line | Score | Frame | Why | Fix |
|---|---|---|---|---|
| L1 Reads at a glance | 5 | 951x648-big-strip-2.jpg at 2.5 s | Story is guessable (guest, chocolate, glow, hit) but Rose, the named mover, stands idle at the family for 4 s and the bar is thrown by Ms. Cathy, so the move reads as Cathy's, not Rose's launch. | Have Rose visibly take the bar and throw/launch it in frames 2.0-2.6 s. |
| L2 The joke or the epic beat lands | 4 | 951x648-big-strip-3.jpg at 5.0 s | Setup (bar to Grace, glow) and payoff (44 DAMAGE, TOASTY) exist, but the payoff is a chocolate puddle with Rose half hidden in it and the monster a white blob; no clear punchline moment. | Show Rose's hit on the monster clearly at 4.6 s and hold the monster visible, not a white silhouette. |
| L3 Timing | 5 | 951x648-big-strip-3.jpg at 4.0 s | Fills 6.95 s but 0.5-2.4 s is Cathy walking with nothing happening, then Rose is already running at 4.0 s; the glow ends abruptly at 4.0 s and the beats feel unevenly spaced. | Shorten Cathy's entry by ~1 s and give the hit and aftermath that time. |
| L4 The line and the mouth | 0 | 951x648-big-strip-1.jpg at 0.01 s | Rose's lines are voice-only and her mouth is not readable in any frame, so the mouth cannot be judged. | Show a mouth-open state or a speech cue in a frame if the line should be judged. |
| L5 The face | 6 | 951x648-big-sharp-5.jpg at 2.42 s | Cathy has a warm smile and Grace/Tom faces read well; Rose's face is small and mostly not legible while running or hidden in the splat. | Make sure Rose's face is visible and acting at launch and at the hit. |
| L6 The body | 5 | 951x648-big-strip-3.jpg at 4.0 s | Cathy's throw pose is a small shoulder tuck, not a throw; Rose runs with natural limbs but is the same size and consistent; she disappears into the puddle at 5.0 s. | Give a clear throw pose and keep Rose standing visible beside the puddle. |
| L7 Size of what the game draws | 5 | 951x648-big-sharp-9.jpg at 4.77 s | The chocolate bar is about 25 px, small; the chocolate splat is 134 px and reads, but the monster flash and POWER UP text are larger than the actual props. | Make the thrown bar about half Rose's height. |
| L8 Placement and contact | 4 | 951x648-big-strip-2.jpg at 2.5 s | The bar leaves Cathy's/Rose's hand and arrives at Grace's glow without visibly crossing; the chocolate splat sits beside the monster, not clearly on it, and Rose is half buried in it. | Fly the bar in a visible arc to Grace and place the splat on the monster's feet clear of Rose. |
| L9 In front and behind | 6 | 951x648-big-sharp-9.jpg at 4.77 s | The splat covers Rose's body and the smoke overlaps her head; otherwise no obvious ordering errors with the family. | Draw the splat behind Rose. |
| L10 Stays in view | 5 | 951x648-big-strip-1.jpg at 1.05 s | Cathy is cut by the screen edge in the entry for about 3 s per the measurement, the bar is on screen only 0.46 s and the sugarburst 0.41 s, too short to read. | Hold the bar and burst at least 1 s. |
| L11 Painted, finished look | 3 | 951x648-big-sharp-9.jpg at 4.77 s | The monster becomes a flat cream-white blob with coarse pixel squares in it, a code-drawn placeholder look that breaks the painted style; POWER UP overlaps the +20% ATK pill. | Replace the white silhouette flash with a painted hit effect and separate the text from the pill. |
| L12 Motion and joins | 5 | 951x648-big-strip-4.jpg at 6.5 s | Starts and ends on the standing idle with Rose back beside Tom, but Rose pops in at the left of the family at 6.5 s and Cathy vanishes between frames without an exit. | Add a run-home path and a fade/exit for Cathy. |
| L13 Impact and feel | 4 | 951x648-big-sharp-9.jpg at 4.77 s | The 44 DAMAGE and TOASTY pill are clean but the hit weight is a white blob flash on the monster, not a painted burst, and the hit frame is cluttered. | Use a painted burst and a camera punch on contact. |
