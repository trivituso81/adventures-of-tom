# Lamby Bop (lbp): matte, bake, wire run (rosekf20, card c-rosekf20, 2026-12-11)

Tom's GO (12:08): matte all six requests once each, cap $0.18, ledger id pocket_pretzel_and_pat, replace the old Lamby Bop build and purge it, line unbaked, stop for his watch.

## Spend (claude/studio/fal-spend.json, move pocket_pretzel_and_pat)

| Request | What | USD |
|---|---|---|
| 01a266b9-981a-76e2-828b-df89ac722b48 | Bria video matte, Bridge 1 trimmed to 19 pictures (0.792 s, at $0.05 a second) | 0.0396 |
| 01a266b9-981a-7d53-a040-047a8b8247e0 | Bria video matte, Bridge 2 trimmed to 18 pictures (0.75 s) | 0.0375 |
| 01a266b9-9818-7942-a490-30836d155b59 | Bria still, lbp-A | 0.018 |
| 01a266b9-9818-7463-805f-decbf74e3f8d | Bria still, lbp-Aopen | 0.018 |
| 01a266b9-9819-7b41-95d7-88f4326a128b | Bria still, lbp-B | 0.018 |
| 01a266b9-9819-7be3-a035-98e150ca5933 | Bria still, heart | 0.018 |
| Matte total | all six succeeded on the first read, no retry | 0.1491 |

The earlier two bridges ($0.1472, rosekf17) bring the move to $0.2963 (the ledger rounds each row to cents and shows $0.30). Under the $2 alert. fal has no cost estimate for Bria, so every figure is the list rate times my own lengths.

## The free trim

Both raw clips end with a long still tail, so each was cut to the pictures it needs and the cut files were matted instead of the whole clips (which is why the matte cost less than a whole-clip quote). Bridge 1 keeps pictures 1 to 19 (it is still from picture 18), Bridge 2 keeps 1 to 18 (still from 16). Re-encoded at crf 10; first and last picture differ from the raw clips by under 0.4 of a mean pixel value. The whole raw clips stay on file. Tom's f3 handoff in Bridge 2 is untouched.

## What the matte gave

Both mattes are 768x1344, 24 fps, 19 and 18 pictures. Holes inside the figure were filled by studio_matte (B1 0 pixels, B2 222). One connected piece per picture except Bridge 2 pictures 8 and 16, which keep a stray piece of 2 and 8 pixels (not visible). The four stills are 720x1280 cut-outs; lbp-Aopen takes lbp-A's outline (they differ by 23 pixels), so the mouth swap cannot shift her. Joins by outline overlap: Bridge 1 end to held A 0.990, held A to Bridge 2 start 0.990, Bridge 2 end to held B 0.987.

## Wired move (rev 9, lbpfinish2; rev 8 lbpfinish1; rev 7 of rosekf20 used a fixed 200 px slide)

data/moves/move-pocket-pretzel-and-pat.json (id move:pocket_pretzel_and_pat), written by tools/polish/lbp_wire.py. The whole old build is replaced (the one-part clip rose_lamby_bop, the body clip rose_pretzel, the code-drawn heart and the run in). Six parts and two glides, 4.0 s, every bridge within 0.25 to 4x. Rose glides with the engine's own `timing.approach: "slide"` (approachSec 0.3, returnSec 0.5, as Sneaky Nose Boop does), so b3cStand stands her at the targeted monster's near edge and ground line in every formation:

| At | What |
|---|---|
| 0.0 to 0.5 | Bridge 1 forward at 1.58x: Lamby comes round to her belly (A) |
| 0.5 to 1.5 | A held, A and A open swapped for the line from 0.6 s for 0.8 s, ending closed (synth speech; no voice baked) |
| 1.5 to 1.8 | the game glides Rose to the targeted monster on A |
| 1.8 to 2.1 | Bridge 2 forward at 2.5x, at the monster: the lean, the lunge, Lamby swung out (B) |
| 2.1 | the bop: bonk sound, 70 ms freeze, small shake, the monster squashes; the damage (Clobber, light) |
| 2.1 to 2.7 | B held, at the monster |
| 2.25 to 2.95 | the heart (Tom's picture, drawn by the game) flies from the monster in a high arc over everyone to the most hurt family member |
| 2.4 | PAT PAT in storybook lettering, 30 px above the usual spot |
| 2.7 to 3.0 | Bridge 2 backward at 2.5x, at the monster |
| 2.95 and 3.0 | heal sound; pink glow on the member 3.0 to 4.0 (the 5 percent heal) |
| 3.0 to 3.5 | the game glides Rose home on A |
| 3.5 to 4.0 | Bridge 1 backward at 1.58x, at home |

## The return glide snapped back to B (lbpfinish2, Tom's note on t-lbpwatch2, 12-11 13:23)

Cause (found, not guessed): `b3cRev` in engine/b3-clips.js copies the clip's speed cache (`_sp`) into the reversed view, so `b3cSpeed(reversedView, s)` returns the cached FORWARD view when a forward part of the same clip already ran at exactly speed s. Bop and back were both 2.5x, in and out both 1.584x, so `back` played bridge 2 forward again (A to B) and the glide home was drawn on its last picture, B; `out` played bridge 1 forward at home. Fix, free, in the move file only: a backward part's window is 0.2 ms shorter (REV in tools/polish/lbp_wire.py), a different speed (2.5017 and 1.5847), so it is really reversed: `back` ends on A and the glide home is drawn on A. lbp_test.py L7 checks it on the engine's own clips (it fails on the rev 8 file, passes on rev 9). Round 5 recorded at 951x648, frames every 0.04 s from the end of the lunge through the glide: B once, then upright A all the way home, no snap.
Not changed on purpose: the engine cache. About fifteen other move files have a backward part at its forward part's speed (for example Konami Code, Rubber Snake Toss, Five Six Seven Eight, Nana's Joy Buzzer, Soup Dumpling Squeeze, Lamb Tuck); fixing the engine would change how those play without anyone having looked. Card t-revbug asks Tom.
revbug1 (2026-12-11, card c-revbug1, Tom chose "Fix it for all of them" on t-revbug): the engine is fixed (b3cRev and b3cCut give each view empty caches of its own). The 0.2 ms workaround in this file is KEPT on purpose: Tom marked the move finished and locked at rev 9 (lbpfinish3) while revbug1 ran, and removing it would change a locked file for nothing visible (2.5 vs 2.5017x). It is harmless with the fixed engine; lbp_test.py passes either way.

## Purged

lbpfinish1 also removed the baked clip rose_lbp_holda (A held at home) and its script tag, which the slide approach no longer uses. Old clip data data/clips/rose_lamby_bop.js and its picture art/clips/rose_lamby_bop.webp, the raw video art/raw/clips/own-rose-lamby-bop-t1.mp4, its script tag in index.html, the Wan job rose-pretzel in tools/art-library/wangen-jobs.json, its prompt tools/art-library/prompts/wan-rose-pretzel-v2.txt, and the Battle Guide's entry (rebuilt with node tools/guidegen/build_map.js). Kept on purpose: data/video-history.json and art/video-history/rose-pretzel-*.webp are the record of the paid tries made on that old job.

## Frames looked at (rounds 1 to 3 of rosekf20, round 4 of lbpfinish1; 951x648, the big fish alone and the trio)

Round 1: Rose slid 110 px, stopped well short of the monster, and PAT PAT covered Grace's and Tom's faces. Rounds 2 and 3: a fixed slide (the file schema allows 200 px at most) and PAT PAT higher; Tom's note on t-lbpwatch (12-11 12:49) said the fixed slide left Rose swinging Lamby at empty grass, 70 to 90 px short of the Big Fish and 100 to 140 px short of and below the targeted Mudling. Round 4 (lbpfinish1, the one sent): the fixed slide is replaced by the engine's slide approach, free. Big fish: Rose stands at its front edge on its ground line and Lamby touches its belly at the bop (2.1 s). Trio: Rose stands beside the targeted front Mudling on its ground line and Lamby touches it at the bop. The glide out (1.5 to 1.8 s) and the glide home (3.0 to 3.5 s) are clean on A; the heart lands on Grace in both fights, with the pink glow from 3.0 s. Several recording attempts failed the real time check from machine load (lost frames), not from the move; the sent films passed.

## For Tom's eye (measurements flag, his eye decides)

- Eyes closed on 8 pictures of Bridge 1 (about 0.21 s on screen) and 3 or 4 of Bridge 2 (about 0.07 s).
- At the bop Lamby is against the monster's front but low, near her hip, so on the tall big fish it meets the belly, not the face.
- The monster squashes and flashes at 2.1 s; the first picture of the fish's reaction is the white flash.
- PAT PAT sits in the sky above the lake, clear of the faces; the heart arrives on the most hurt member (Grace in the recordings).

Tests: python3 -I tools/movebench/lbp_test.py passes (L1 to L6); fil_test.py, purge_test.py and build_map.js --check still pass; full smoke (below).

## Finished and locked (lbpfinish3, 12-11 13:39)

Tom passed both lbpfinish2 recordings (clean approach, contact on the Big Fish and the Mudling, upright lbp-A return glide, clean backward stow). data/moves/move-pocket-pretzel-and-pat.json is marked finished by tom at rev 9; lbp_test.py L8 checks the marker. Move spend total $0.2963 (the ledger shows $0.30), nothing spent in the finish. The spoken line lamby_bop stays unbaked. Re-running tools/polish/lbp_wire.py raises the rev and so un-finishes the move on purpose.
