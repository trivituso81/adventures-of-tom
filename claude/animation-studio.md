# The Animation Studio: how a family battle animation is made (final process, 2026-12-04)

Owner: Claude. Card that wrote it: c-animstudio1. Tom (12-04): "Quality comes first, cost second, and my copy-paste time is a real cost."

This file is the one process for every family member's battle move. A session that plans, makes, checks or wires a family battle animation reads it first, together with **claude/studio/polish-loop.md** (2026-12-05, card c-polishloop1). The two are one process: the polish loop says how a move is designed (the beat sheet), staged (the animatic), judged (a critic on a real-time recording of a real fight) and fixed until it passes, and what Tom is asked to do (approve each beat sheet in words, then watch one reel per Vibe); this file says how its pictures, clips and mattes are made and wired. Where they disagree about design, staging, checking or Tom's part, the polish loop wins. Where an older file disagrees (claude/parts-flow-plan.md section 5a, claude/video-battle-plan.md, the make sheets, Gemini's Blueprint v2, the aot-orchestrator skill), this file wins. Monsters and the six standard poses (idle, run, hit, dodge, knocked out, victory) are not covered: Tom uploads the family's standard poses himself in the Battle Guide.

Words used here. A **picture** is a still made by the picture model. A **clip** is a short video between two pictures. A **matte** is the clip with its background removed. The **fal chat** is fal.ai's own chat assistant, where Tom pastes a message and it runs the models. A **paste** is one message Tom copies from Claude into the fal chat, or one reply he copies back.

## 1. Verdict on the batch proposal (short)

Gemini's method is right and stays. The batch idea is right in shape and wrong in four details. Nothing here has been paid for or tested by this session except what section 9 lists.

| | What | Why |
|---|---|---|
| Keep | One plan page for the whole batch, approved before anything is paid | Move 1 found its missing states late (the card appeared from nowhere, no way back to idle, the line forgotten). A page with all seven states per move shows a hole before it costs money. |
| Keep | Every fal reply is a numbered list: file name, permanent link, exact settings, charge | It is the evidence, and later it is the recipe for moving off the fal chat (section 7). |
| Keep | Claude downloads the links and looks at the real frames itself | Checked today: fal links download here and frames extract (section 9). Gemini passed a clip from the assistant's words and Tom caught it from one screenshot. |
| Keep | All pictures before any clip. Matte only after a clip passes. One seed. | Gemini's own rules. Faces are fixed in a 4 cent picture, not in a 24 to 40 cent clip. |
| Change | The fal assistant does the free fit and the region paste on pictures, not Claude | A picture that starts or ends a clip must be inside fal. A picture Claude fixes here is not, and Tom would have to upload it. The assistant did both for free in Gemini's run. Claude checks its result pixel by pixel. Claude does the free work only on final outputs that never go back to fal (the matte repair, the mouth paste, the frames for the game). |
| Change | Plan on 8 to 10 pastes for a batch, not 6 | Pictures need Tom's eye (Frame B took three tries on taste). Expect one redo paste after the picture sheet and one after the clip sheet. Still about one tenth of 25 round trips per move. |
| Change | Batch size grows only on evidence: 1 move (pilot), then 3, then at most one Vibe (6) | Nobody knows how many jobs the assistant runs in one go, or whether it keeps exact names. All four moves left in Tom's first Vibe are types nothing has proven in the game. |
| Change | Clip length is planned from its time on screen | Move 1 paid for 3.21 s of pocket draw that plays in 0.55 s and again in 0.25 s. The engine's speed limit had to be raised from 4 to 13 for it, and most of the paid pictures are never drawn. Rule in section 3. |
| Change | Measurements flag, Tom's eye decides, nothing is made again without him | His own correction (checks rejected clips he liked). Claude must still describe each frame literally before it says anything about a clip. |
| Drop | The fal assistant's #FF00FF files, the 38 MB zip, and attaching a bundle to a new chat | Claude makes the game's frames itself from the matte and keeps the sources in the repo. Tom never downloads or attaches a bundle. |
| Drop | One new chat per move in both tools | One fal chat per batch. One Claude conversation per batch for making, then one small wiring session per move. |

What everyone missed:

1. **The hand-back.** The proposal had Claude fixing pictures for free and then "one paste for all clips". The fixed pictures would be in Claude's workspace, not in fal. Solved by the first Change row.
2. **Paid seconds against shown seconds.** See the fourth Change row.
3. **The talk hold is a frozen frame with a two-picture mouth.** It is the part of the method closest to Tom's rule against still poses in battle, it is in every move, and until today nobody had seen it play. It is the first thing to judge on Reserve Card Flex. If it reads as a cutout, the fix is known: a short talking clip from the hold picture back to itself (about 2 s of clip plus its matte, roughly 25 cents).
4. **The length question has a third answer.** The locked battle spec v12.1 settles it, and both Gemini's table and the repo's tools are stale (section 4).
5. **The spoken line.** The Reserve Card Flex build found no line for the move and wrote one itself ("Reserved."). A line is Tom's to word and record, and the mouth picture and the hold length come from it. The line goes on the plan page, before pictures.
6. **The fal assistant has its own saved rules** (it cited a "no hands in pockets" rule and a bible). They change jobs silently. Every batch message tells it to list any rule of its own that changed a job.
7. **Reserve Card Flex shipped while this was being written** (build reservecard1, 12-04). Move 1 is in the game and waits only for Tom's play.

## 2. The lifecycle: seven states, every move

Every move starts and ends on the character's battle idle, at the home slot. A state with nothing to play it is a hole, and a plan with a hole is not approved.

| # | State | What plays | Made per move? |
|---|---|---|---|
| 0 | Home idle | The character's idle video (Tom's upload) | No, once per character |
| 1 | Run in | The run video while the game moves the character. A dust puff on braking. Moves that stay home skip it. | No |
| 2 | Prop or stance entry | A clip from the idle picture to picture A (the card comes out of the pocket) | Yes, or shared by every move that uses the same prop |
| 3 | Action | One clip per action, picture A to picture B (to C for a second beat). Mouth closed. | Yes |
| 4 | Spoken line | The hold on B. The game swaps B and B_talk while the line plays, and ends closed. | One mouth picture |
| 5 | Recovery | The start of the state 3 clip played backward (the part before the action repeats), or a B to A clip when backward looks wrong | Usually free |
| 6 | Put away and run home | The state 2 clip backward, the run video back, the idle | Free |

The seven states are a checklist, not seven clips (Astra 12-04). A prop-free gesture with no in-between pose worth approving uses one clip from the idle picture to the peak picture for states 2 and 3 together. Keep an extra picture only where it controls something (a prop coming out of a pocket, a face).

Every join is planned, not assumed (Astra 12-04). The plan page lists each join with its two pictures: the last frame of one part and the first frame of the next. A backward part that starts partway into a clip starts on that clip's frame at that time, not on the hold picture, so it is a join of its own: the plan names the frame, and the check measures it against the hold. If they do not match, play the whole clip backward, or plan a B to A clip with its cost. The joins with the idle video and the run video count too: their first and last frames are measured against the anchor once per character and written in section 8.

Around these the game draws everything that is not the body: things that leave the hand, set pieces, effects, words, damage, freezes, camera, dimming (CLAUDE.md, "A thing that leaves the hand is drawn by the game", "A move is a timeline of parts").

Four move types (Gemini's, kept):

| Type | Example | Body clips | The game draws |
|---|---|---|---|
| 1. Close, one held prop | Reserve Card Flex | entry, action | hit, words |
| 2. Thrown or heaved thing | Overhead-Bin Bag Bash, Controller Toss | entry, a throw that ends as the thing leaves the hand | the thing in flight, the landing. The plan names the handoff (Astra 12-04): the one release frame; the game object's position, size and rotation at that frame matching the hand; whether it is drawn in front of or behind the hand; a follow-through and a recovery with the hand empty, so the thing never shows twice or comes back when a clip plays backward. Proven on the pilot before a batch holds a second throw. |
| 3. Set piece | Zone One Blockade, Suite Door Slide | stance, one interaction beside the piece | the piece sliding in and out |
| 4. Capstone | Million-Miler Widebody Flyover | 2.5 to 3.5 s of body in all | banner, dim, camera, the big picture, every hit |

## 3. Locked settings

Change one only on evidence, one at a time, with a dated line in section 11.

| Thing | Setting |
|---|---|
| Anchor | One picture per character saved in the fal library as @Name_Idle_Grey: the new battle hero, 720x1280, flat #808080, no shadow. Its foot row and height are written in the ledger. Every picture of that character keeps the anchor's scale and its ground line (the row of any foot on the ground) within 1 pixel. A pose may change the figure's height and outline (a crouch, a lean, a lifted foot): that is not a fault (Astra 12-04). |
| Pictures | Nano Banana 2.1 edit, 1K, PNG. The source is the anchor or an approved picture of the same move. The prompt says only what changes. It never describes the outfit, the hair or the drawing style again. |
| Chain | A is an edit of the idle. B is an edit of A. B_talk is an edit of B (mouth only). A middle picture (card half out of the pocket) is an edit of the idle. |
| After every picture, free, by the fal assistant | Fit to the anchor's size and foot row. Region paste: every pixel outside the changed region is copied from the source picture, so nothing shimmers. The changed region covers both where a limb was and where it is now, or a ghost of the old limb stays. |
| Clips | H3 Max image to video, 768P, 1 seed, prompt expansion off, no audio. First frame and last frame are both locked, and they are two different pictures. One clip never goes out and comes back. No middle picture exists in H3 Max: use two short clips that share a picture and drop the doubled frame at the join. One exception, named on the plan page when used: a talking clip from the hold picture back to itself with the mouth moving (section 1, item 3), made only if the two-picture mouth fails Tom's eye. |
| Clip length | Planned from the time on screen. Raw length is at most 4 times the seconds of its slowest play on screen, and at least 1.5 s (the shortest the assistant offered). A second, faster play of the same clip is free (the put-away is the entry clip backward); the engine allows up to 13 times since reservecard1. A slowest play faster than 4 times needs a reason on the plan page. |
| Clip words | Physical motion only, in timed beats, ending "settles into the exact final frame and holds still". Mouth closed in every clip. No left or right. No feeling or attitude words (smug, snooty), no similes, no fight words, no lists of things to avoid. Name a hand by something you can see on that character (section 8 lists each character's two hand names). |
| Faces and acting | In the pictures, never asked of a clip. |
| Matte | Bria Video Background Removal v3, only on a clip Tom has passed, whole clip, no trim, permanent link. The message names every setting: transparent background, output with an alpha channel (WebM VP9 with alpha), no crop, no audio. Bria's API fills the background with black when it is not told otherwise, so a reply that mentions black or an alpha fallback is a FAILED job, not a result (Astra 12-04). |
| Hold and mouth | The hold picture B is the matted clip's own last frame, never a separately made picture. B_talk is that same frame with the mouth oval of the approved B_talk picture pasted in. Claude makes both. |
| Background | #808080 inside the generators and nowhere else. Exact #FF00FF only in the frames Claude hands to the baker. Any other backdrop is an experiment on one picture (slate blue tinted Tom's shirt and jeans). |
| Game format | Lossless frames into `tools/clip-bake/bake_clip.py --key exact`. Never H.264 or MP4 after the matte. One bake path. |
| Run in and run home | The character's run video, 0.45 s in and 0.38 s home, with the dust puff on braking (build reservecard4). Tom (12-04): 0.35 and 0.25 s were "too fast"; 0.55 and 0.50 were wrong the other way ("what I meant was to increase the duration of the running animation, so it takes longer for him to get there. Right now, it has been slowed down too much"). The run is a longer trip at the video's own pace, never a slowed or sped film. Every plan counts these 0.83 s inside the move's length. |
| Props | One held prop per clip. Its colour must stand apart from the clothes and the grey (a navy card on a navy shirt, a grey card on grey were both caught late). Real things and names (a Delta Reserve card is purple) are confirmed in words on the plan page. |
| Money | Nothing runs without Tom's paste. One seed. A second seed only when Tom asks for it. Two paid misses of the same picture or clip for the same reason is the stop-loss: stop and say what is going wrong. Free edits (resize, recolour a flat prop, paste) are never paid for. A spend cap never changes a verdict. |

Prices (corrected 12-05 from batch 1's booked rows, postmortem section 4): picture edit about $0.04, H3 Max $0.08 a second at 768P (a 1.5 s request is made 1.625 s), Bria $0.14 a second (the matte was 49 percent of batch 1), a stage picture on xAI about $0.05. Every studio charge is an estimate booked by our own code: once per batch the session reads fal billing against the booked rows and writes the difference in the batch record. A move costs about $1.00 to $1.30 on the first try.

## 4. The length rule

Targets, not only limits (Tom 12-01: "of course i want it to feel bigger"). Measured on the Battle Lab clock at 1x, from the press to back in the idle.

| Slot | Length |
|---|---|
| Basic | 4.0 s |
| Skill 1 and Skill 2 | 5.0 s |
| Skill 3 and Skill 4 | 7.0 s |
| Capstone | 1.5 s banner (fix-capbanner-look, Tom 12-06), then 10.0 s |
| A move that spans two turns | the length for each turn's part |

Source: battle spec v12.1 section 2.8 (locked 12-03, "extended to four Core Skills by Tom's v12.1") and build rosepace1 (Tom's work order of 12-02: "Capstones 1.0 s banner + 10.0 s"). Gemini's Blueprint table (Skill 2 at 7 s) is wrong, and it disagrees with Gemini's own move list. CLAUDE.md said "first skill 5, second skill 7" because it was written on 12-01, when a Vibe had two skills; it is corrected in this push. The Battle Guide's planner still holds the old table (`tools/guidegen/plan.py`: s2 is 7, no s3 or s4); card c-studiolen1 fixes it.

The seven states of a plan add up to the length exactly. The spoken line's hold is two pictures swapped by the game, so a recorded line longer than the plan's estimate only lengthens state 4, free; the total is checked again when the line is baked, and nothing waits for the recording. The action and the spoken line together get more than half of it (Reserve Card Flex: 2.15 of 3.80 s).

## 5. The steps (rewritten 12-05: the polish loop is the process)

A batch is one character and at most one Vibe (6 moves). The steps of claude/studio/polish-loop.md section 1 run around the paid steps of this file. Steps 2 to 4 here are the studio buttons of section 7 (price first, Tom's two taps each).

| Step | Claude does | Tom does | Paid |
|---|---|---|---|
| 0. Beat sheets | One beat sheet per move (`claude/studio/beats/<move>.json`, `tools/polish/beatsheet.py check`), one numbered Tom card per move with the sheet's page. The design, the line, every face in words, every thing the game draws with its size. | Reads each page, answers Go or names changes. Words or approves each line. | $0 |
| 0b. Animatic | For each move with a Go: the draft move file played with stand-ins in a real fight and recorded (`tools/polish/record.py --animatic`), a critic on the staging lines, fixed until they pass. | Nothing. | $0 |
| 1. Batch plan | One page for the batch, made FROM the approved sheets (nothing is designed here): per move the seven states as seconds, each picture (name, edited from, the change in words, the expression from the sheet, which hand), each clip (first, last, raw seconds, seconds on screen, speed, the motion in one line), every new stage picture the sheets list (`made: picture`), the cost per line with a 30 percent redo allowance, the cap. Checked against sections 2 to 4. | Nothing: his Go was on the sheets. | $0 |
| 2. Pictures | Writes the picture jobs and the stage picture jobs (Art Library) and puts the button on the batch card. Pulls the results, fits and region-pastes them, measures (section 6), and has a critic compare every face and pose with its sheet's words on one contact sheet. | Two taps. | cents |
| 2 redo | Pictures the critic scores under the bar are listed on ONE priced card for the batch ("3 pictures, about $0.12"), smallest change each. | Two taps, or his own word on any picture. | cents |
| 3. Clips | Clip jobs from the passed pictures. Pulls, extracts every frame, measures, describes (section 6), builds one preview per move. A clip is redone only through the same priced card, after the first and last pictures were checked. | Two taps. | the main cost |
| 4. Matte | Bria on the passed clips. Decodes, repairs, makes the hold and talk stills, writes the game's frames, runs the pinhole test. | Two taps. | about half the batch |
| 5. Hand-off | Sources into the repo, the batch record (`claude/studio/batch-<nn>.md`), the ledger. | Nothing. | $0 |
| 6. Wire | One move at a time (section 13): the move file from the animatic's draft, bake, the move's own test. | Nothing. | $0 |
| 7. The critique loop | Per move: record in real time in real fights at 951 x 648 (the Duo unfolded sideways, the one size for now), measure, a critic who has not seen the plan scores every line of Tom's eye, fix by the smallest free change, again, to a PASS (every line 7 or more) or a STOP (4 rounds, or no gain twice). Log in `claude/studio/polish/<move>.md`. | Nothing. | $0 |
| 8. The reel | When the Vibe's moves have passed: one reel card. | Watches the Vibe once on his Duo, unfolded and sideways (BATTLE LAB > SOLO > REEL), scores each move, gives notes. | $0 |
| 9. His notes | Each note becomes a rule in Tom's eye the same day and a fix on its move, which goes round step 7 again. | | $0 |

What changed from the first version, and why (postmortem claude/studio/retro-batch-01.md): Tom no longer judges pictures, clips and prop placement one by one (a critic does, against words he approved); what the game draws is staged and shown working before anything is paid (every Something is wrong on the Frequent Flier kit was about that); stage pictures are batch jobs; a move reaches him only finished, on a reel.

The plan page, one block per move: slot and length; the spoken line and its seconds (measured from the baked line, or counted at 0.3 s a syllable until it is recorded); the type; the seven states as seconds that add up; each picture (name, edited from, the change in words, which hand); each clip (first, last, raw seconds, seconds on screen, speed, the motion in one line); what the game draws; what is shared with another move; the cost per line and the batch total with a 30 percent redo allowance; the cap.

What every message to the fal chat carries (the wording is written by the session that sends it, never copied from here): the models and settings by name so nothing is left to Auto; every job numbered, with the exact output file name; sources named by library tag or job number, never an attachment; "run the whole list without asking, do not run a job twice; if a job fails, write FAILED and the reason, skip every job made from it (its later pictures and clips), and go on with the jobs that do not depend on it" (Astra 12-04: a failed A must never be replaced by a stand-in for B to be edited from); "these settings replace your saved rules for this list, and tell me any saved rule that changed a job"; and the reply format: one line per job with number, file name, permanent link, model, settings, seed, prompt as sent, length made, charge.

## 6. What Claude checks

Measurements flag. They never fail a picture or a clip on their own, and nothing is made again because of one.

| On | Measured (flag) | Looked at and written down |
|---|---|---|
| A picture | 720x1280. Background flat #808080. Scale and ground line against the anchor (1 px); a height change is flagged only when the plan's pose does not explain it. Pixels that differ from the source outside the changed region (should be none after the paste). B_talk differs from B only inside the mouth. | One literal line per picture: head angle, brows, eyes, mouth, each hand, the prop. Then, apart from that, whether it matches the plan's words. |
| A clip | Length, frame rate, frame count. First frame against the first picture and last frame against the last picture (share of pixels that differ; a clip is compressed, so this is never zero). Foot row in every frame. Height change. Background level and blotches, and when they start. The join to the next clip. | Every frame extracted by Claude. A literal description at the start, each quarter, the peak of the motion and the end, with 3x crops of the face, the hands and the prop at the peak. Only then a line saying clean or flagged, with the reason. |
| A matte | Enclosed see-through pixels inside the body, with the grey jeans counted on their own. Repair only holes that are fully inside a solid part of the body and touch none of the outline; never a gap that opens to the outside (between fingers, between arm and body, inside a handle). The untouched matte is kept next to the repaired one, and the count of pixels changed is reported (Astra 12-04: a blanket hard edge or fill would erase pencil edges and real gaps). | The figure on a light and a dark background at 1x and 3x. |
| A wired move (then the critique loop of claude/studio/polish-loop.md section 5: never judged from a dragged timeline or the bench alone) | The seven states start and end at the planned seconds, total on the Battle Lab clock, hits at their moments, backward parts end on the right picture, no jump at a join, packed size, decoded memory in a full-party fight with every member's moves loaded and a move used several times in a row on the phone (the pilot measures the first one and writes the budget in section 3), the pinhole test. | Frames at every state boundary in portrait and landscape, in the Battle Guide preview and a bench fight. |

Rules for Claude's own words, from Gemini's failure: never repeat the assistant's summary as a finding; never say a slide, the small screen or the speed will hide a fault; never soften a verdict because the money is spent.

## 7. The API is the route. The fal chat is only a fallback.

Decided 2026-12-05 (card c-studioapi1) after the parity replay (section 11): the same pictures, prompt and seed made through the API (H3 Max, 768P, prompt expansion off, first and last frame) gave a clip as good for the move as the chat's. Family moves are now made by the studio-gen Action (docs/STUDIO_API.md), one board button per step, price first, two taps, no copy and paste.

| Rule | |
|---|---|
| The route | Section 5's steps stay, but the fal chat messages are replaced by `data/studio-requests.json` jobs and a studio card (Make the pictures, Make the clips, Cut out the clips). Claude downloads the results with `studiogen.py --pull` and checks them by section 6 exactly as before. Settings are the section 3 ones, fixed in `LOCKED` in `studiogen.py`. |
| The fal chat | A fallback only, used when Tom asks for it. |
| Money | Nothing is paid without Tom's tap on the card. A session never runs a paid job. A held or failed job is made again only by raising its `rev` (one change) and a new tap. |
| The Battle Guide Build tab | Still not used for a family move: its Make buttons use the 12-01 recipe. Port its defaults only when one whole Vibe made by this route has played in the game and section 3 has not changed for two batches. |

## 8. The ledger

One row per move. A session that changes a move's state edits its row in the same push. States: old clip (made before the new hero), sheet (beat sheet approved), planned, pictures, clips, matted, wired, passed (the critique loop's PASS), played (on Tom's reel), final.

Characters: Tom, Grace, Rose, Deedee, TNB, Nara, Boppy, Amy, Justin, Olivia. 18 moves each (3 Vibes of 6) plus the pair combos. Order: Tom first, one Vibe at a time.

Anchors and hand names:

| Who | Anchor in fal | Foot row, height | Hand names for prompts | Standard poses (new hero) |
|---|---|---|---|---|
| Tom | @Tom_Idle_Grey | feet at row 1103, about 771 px tall (measured 12-04 on the pocket clip; confirm on the anchor in the pilot) | "the wristwatch arm" (the trailing one), "the forward arm, the one without the wristwatch" | In the game 12-04 (idle, run, hit, dodge, knocked out, victory) |
| Nara (dog) | not made | | paws, not hands | Four paws: her run is a trot or bound, never upright. She has no spoken line, so no mouth picture and no talk hold; state 4 is a game sound with a small body beat. |
| Everyone else | not made | | to choose from something visible on each | Tom has made them; not all uploaded |

In move files the hands stay `near` and `far` (docs/MOVE_FILES.md). In a prompt, "hand nearer the viewer" made the picture model raise the wrong arm; a visible mark did not.

Tom, Frequent Flier (Vibe 1):

| Slot | Move (id) | Length | Type | State | Notes |
|---|---|---|---|---|---|
| Basic | Reserve Card Flex (`lounge_pass_flex`) | 4.0 | 1 | played 12-04, All good. Reel notes 12-05 16:37 made free (polishloop3a): the mouth moves on Do you take AmEx? in the card-up hold (a lip-sync pair; the open mouth made in code by tools/clip-bake/mouth_open.py), no ribbon or puffs, a painted burst with the square burst off, NOT ON THE LIST as the status pill, 4.00 s. Loop round 2 STOPPED, lowest 2 (L7 the card is a tenth of his height). | Gemini's Move 1. Tom (12-04, t-reservecardplay): "it looks awesome! im finally very happy with a result", so the talk hold and the fast draw both read. Line "Reserved." was written by the build, not by Tom. |
| Skill 1 | Baggage Blockade (was Zone One Blockade; id `zone_one_blockade`) | 5.0 | 3 | sheet approved 12-05 14:46 (Tom's overpacking design, t-polish2-blockade2). Staging made real 12-05 (polishloop2, free only): no palm or fist guard, he stands in his idle as a stand-in for the shrug, one bag lands on each word of I may have overpacked. (his wording, computer voice until he records it), the counter throws the tan weekender and says See? This is why I pack extra.; palm, guard and hold clips purged. Polish loop STOPPED at round 1, lowest 2 (L4 mouth, L5 face: the shrug and smug pictures and the shrug clip are not made). Reel notes 12-05 (polishloop3a): a slide instead of the run, the bags draw with the reel's Fork; a natural overlapping pile (polishfix1). Round 2 STOPPED, lowest 2 (same lines). Batch 2 (polishloop4): the shrug and smug pictures checked (8, 7), the red suitcase made whole and wired in place of the HEAVY roller; the counter draws its own painted thump on landing (no code ball or squares). Round 3 STOPPED, lowest 2 (L4 mouth, L6 body: the shrug clip is on t-polish4-clips, its cut-out on c-polishloop5's card). polishloop5: the shrug clip passed a fresh critic (7), its Bria cut-out is on t-polish5-fix; his spot is 96 px forward, clear of Grace, the pile moved with it; the counter's line is said on the smug pair (cut out free, the answer's lipsync). Round 4 waits for the shrug cut-out. polishloop5c (Tom 21:17): no slide forward, he stays at his spot (rule E51), the pile where it was, in the mover layer. | Gemini's Move 2. |
| Skill 2 | Overweight Bag Bash (was Overhead-Bin Bag Bash; id `overhead_bin_bag_bash`) | 5.0 | 2 | wired 12-05 (studiowire1); arms down a second after the push (Tom 18:26, polishfix1), mouth moving to the end of the line. polishloop4: the square burst off and a painted burst on the contact frame (rule E36); round 3 STOPPED, lowest 4 (L8, L9: the bag lands in front of Grace in the real formation; L3 the last two seconds are his idle). polishloop5: he steps 70 px clear of Grace for the shove and slides home at 3.4 s, the toppled bag lies on the monster to 3.65 s; round 4 STOPPED, lowest 5 (L8: in the trio fight the bag topples onto the lower row and drifts as it fades). polishloop5c (Tom 21:17): no step forward (rule E51), the bag in the mover layer. One of the two moves Tom curated and likes (12-05 09:49). The polish loop's worked example: beat sheet `claude/studio/beats/overhead_bin_bag_bash.json`, dry run log `claude/studio/polish/overhead_bin_bag_bash.md`. | The pilot (c-studiopilot1, record claude/studio/batch-00-pilot.md). A two-handed shove; the HEAVY roller (3x, game-drawn, in front of Tom) drops, is shoved, slides and tumbles onto the monster; hit 1.30 s, exactly 5.00 s. Line "Oops, I think I went over the weight limit again." worded and recorded by Tom, said from 0.15 s. Wiring recipe: section 13. Card c-studiowire1; Tom's play card t-bagbashplay. |
| Skill 3 | Suite Door Slide (`suite_door_slide`) | 7.0 | 3 | sheet approved 12-05 14:39. Staging made real 12-05 (polishloop2, free only): two doors seen from 0.2 s, shut on the clap at 3.25 s, DO NOT DISTURB in storybook letters, no doors after the move, a door in front of the covered member on a redirected hit. Polish loop STOPPED at round 1, lowest 3 (L8 placement, L10 the hanger never drawn): hotel doors and hanger pictures are not made; the monster's bump cannot be staged on a support move. Reel notes 12-05 (polishloop3a): the doors drawn behind the family standing in front of him (the standing doors were taken back by Tom at 18:26, polishfix1), the font DO NOT DISTURB removed. Round 2 STOPPED, lowest 3 (L8, L10). Batch 2 (polishloop4): two classic hotel doors (one mirrored) and the painted DO NOT DISTURB hanger that drops onto the lever after the slam, the right door's open stop inside the screen. Round 3 STOPPED, lowest 4 (L12 joins: the body parts are the batch 1 clips). polishloop5: the open right door is drawn behind everyone so Tom's far arm shows, the doors close over 0.17 s; round 4 STOPPED, lowest 4 (L2: the monster never reacts to the doors). polishloop5c (Tom 21:17): the old grey suite doors are back (rule E50), the hanger kept; the hotel doors purged. | Batch 1 (claude/studio/batch-01.md). Six parts in exactly 7.00 s: open 1.30, line hold 1.50 ("Go away.", Tom's own wording, mouth three windows), slam 0.50, doors shut 2.10, slide back 0.90, open back 0.70; the doors, ding and DO NOT DISTURB sign are drawn by the game on the slam. Old clip `tom-suitedoor` purged. Card c-suitedoor1; Tom's play card is its `after`. |
| Skill 4 | Flight Canceled (was Gate-Podium Mic Change; id `gate_podium_mic_change`) | 7.0 | 3 | sheet approved 12-05 14:46. Staging made real 12-05 (polishloop2, free only): parts retimed to the sheet, podium in front, board behind the family above their heads, painted sound rings from the microphone to the monster, impact frame, punch, a 0.3 s hold after the line. Polish loop STOPPED at round 1, lowest 4 (L8: the microphone below his mouth; his body does nothing on the boom). Best of the four (six lines at 7 or more). Reel notes 12-05 (polishloop3a): loudspeaker sound on the line, slower and longer waves, the move ends right after terminal (6.1 s with today's take). Round 2 STOPPED, lowest 4 (L3, L8). Batch 2 (polishloop4): the gate agent desk (mover layer) and the rubber stamp print wired; round 3 STOPPED, lowest 4 (the critic saw the desk float: its cut-out had an empty band, now cropped and drawn at 0.56 of Tom; the microphone pose clip is on t-polish4-clips). polishloop5: the microphone clip missed (4: the microphone appears from nothing and bends), remade from a picture with it already in his hand (t-polish5-fix); the rings start on the boom, the move runs 6.8 s with the last ring's echo. Tom's take with the laugh has not arrived. Round 4 waits for the microphone clip and its cut-out. polishloop5c (Tom 21:17): no stamp (purged, rule E52); six growing waves on Enjoy the terminal, the biggest on the boom at 5.30 s (the end of terminal); 6.2 s. | Batch 1. Tom 12-04: "way too ambiguous", Tom announces his flight is canceled. The line was my draft; Tom recorded it on 12-05 (voicemerge1205), so it is his. |
| Capstone | Million Miler Perk (was Million-Miler Transfer, Widebody Flyover; id `tarmac_porsche_transfer`) | 1 + 10 | 4 | Reel notes 12-05 (polishloop3a): renamed, every Capstone banner in the turn label's look, its title level with the bust and on screen, the voice-over Million Miler Perks!; round 2 STOPPED, lowest 4; batch 2 (polishloop4): the staircase frames (tipped up, landed), the three car frames on one canvas and Tom stepping out in aviators (critic 8) are made; the car, door, getting-out and staircase clips are on t-polish4-clips. polishloop5: the staircase clip passed (7) and the car clips missed on their pictures (4, 5, 6: two car styles, a bronze door, Tom fading in), remade on t-polish5-fix; all four are wired as object clips (the car at 0.88 of Tom so Tom getting out hands over to his own clip at nearly his size behind a flash); round 3 STOPPED, lowest 4 (L3, L11). polishloop5c (Tom 21:17: the jump from getting out to standing): the remade getting-out clip ends on a free picture of Tom standing at the door in his own clip's first pose and size (studio-clip-car-tomstand.png). Sheet approved 12-05 14:48. Staging made real 12-05 (polishloop2, free only): the takeover, the car in the open ground, the stairs fully on screen and onto the monsters with an impact, a punch and a half-second slow motion, the carpet to the door, Tom appears at the door behind a flash. Polish loop STOPPED at round 1, lowest 3 (L11 the car pictures in two styles and the impact silhouette, L12 his vanish at 0 s): he is not yet seen getting out (needs the door as its own picture), no dust cloud. | Batch 1. Tom's own design (12-04 21:38). The 1 s banner, then exactly 10.00 s: he backs off screen (stepout), the Porsche comes from the distance (three-quarter front picture) and skids round to a stop side-on (no hit), the private stairs slam down on the monsters at 3.60 s (the heavy Racket, a buff off each), the red carpet unrolls and the rear door opens, he steps out (1.30), says "Million Miler coming through." (Tom's wording, hold 3.10, seven mouth windows; the monsters turn on him at 8.50 s), lowers his hand (0.80) under a dim out and a 0.15 s white flash. Four stage pictures made and approved in the same session at Tom's word (12-05 02:44). Old wands clip, runway lights, glare and jet wash purged. Taunt status now displays as VIP Arrival (id high_beams unchanged). |

Tom, Gamer Geek (Vibe 2):

| Slot | Move (id) | Length | Type | State |
|---|---|---|---|---|
| Basic | Controller Toss (`controller_toss`) | 4.0 | 2 | sheet approved 2026-12-05 23:56 (Tom's own sheet on t-polish6-1: it slips out of his sword swing, "Oops! No wrist strap..."); 3 clips by rule E53 (polishloop6b); animatic STOPPED at round 2, lowest 5 (polish-loop.md section 10); pictures on t-polish6-pics; pictures made 12-06 (polishloop6c): all 4 of Tom and the controller remade on t-polish6-redo (the controller one object, half his height, the watch on its wrist); clips on t-polish6-clips |
| Skill 1 | Cartridge Blow (`cartridge_blow`) | 5.0 | 1 | sheet approved 2026-12-06 00:14 (Tom's own sheet on t-polish6-2: action first, the cough and "1989 dust..."); 4 clips by rule E53 (polishloop6b); animatic STOPPED at round 2, lowest 5; pictures on t-polish6-pics; pictures made 12-06 (polishloop6c): 4 pass or kept, the blow remade on t-polish6-redo; dust cloud baked; clips on t-polish6-clips |
| Skill 2 | Strategy-Guide Bookmark (`strategy_guide_bookmark`) | 5.0 | 1 | sheet approved 2026-12-06 00:25 (Tom's own sheet on t-polish6-3: the tab-bristling brick, a quarter pivot, "Page forty-seven. Weak to... this!"); 3 clips (polishloop6b); animatic STOPPED at round 2, lowest 3; pictures on t-polish6-pics; pictures made 12-06 (polishloop6c): the reading pair passes, the shut guide and the reveal pair remade on t-polish6-redo; clips on t-polish6-clips |
| Skill 3 | Four-Player Couch Co-Op (`four_player_couch_co_op`) | 7.0 | 3 | sheet approved 2026-12-06 00:37 (Tom's own sheet on t-polish6-4: Mario Party, the mash, Party Star); 5 clips, the mash a clip by rule E53 (polishloop6b); animatic STOPPED at round 2, lowest 3; pictures on t-polish6-pics; pictures made 12-06 (polishloop6c): all 7 remade on t-polish6-redo (the controller half his height); couch and Party Star baked; clips on t-polish6-clips |
| Skill 4 | "Hold On, It's Paused!" (`winged_shell_lock_on`) | 7.0 | 3 | sheet approved 2026-12-06 01:01 (Tom's own sheet on t-polish6-5, with its counter Unpaused); 3 clips (polishloop6b); animatic STOPPED at round 2, lowest 2 (the counter cannot be staged yet, engine limit 5); pictures on t-polish6-pics; pictures made 12-06 (polishloop6c): all 5 remade on t-polish6-redo; PAUSED sign baked; clips on t-polish6-clips; wiring waits on c-pausehold1 (engine limits 4 and 5) |
| Capstone | Konami Code (`konami_code`) | 1 + 10 | 4 | sheet approved 2026-12-06 01:11 (Tom's own sheet on t-polish6-6: the floor controller he hops on); 4 clips, the hops a clip by rule E53 (polishloop6b); animatic STOPPED at round 2, lowest 3; pictures on t-polish6-pics; pictures made 12-06 (polishloop6c): the victory pose passes, the balance and the hop remade on t-polish6-redo; floor controller and six button icons baked, the wave remade; clips on t-polish6-clips |

Tom, Star Baker (Vibe 3):

| Slot | Move (id) | Length | Type | State |
|---|---|---|---|---|
| Basic | Starter Splash (`starter_splash`) | 4.0 | 2 | sheet approved 12-06 02:01 (Tom's notes on all six, Tom's eye E55 to E60; claude/studio/beats/starter_splash.json). Animatic (polishloop7c, draft claude/studio/drafts/starter_splash.draft.json) STOPPED at round 2, lowest 4 (L9: the jar at full reach crosses Grace's head in the real formation; polish-loop.md section 10). Pictures on t-polish7-pics Pictures made 12-06 (batch-04, fitted into art/raw/stage/, polishloop7d); clips are batch-05 on t-polish7-clips. |
| Skill 1 | Sheet-Pan Bribe (`sheet_pan_bribe`) | 5.0 | 2 | sheet approved 12-06 02:01 (Tom's notes on all six, Tom's eye E55 to E60; claude/studio/beats/sheet_pan_bribe.json). Animatic (polishloop7c, draft claude/studio/drafts/sheet_pan_bribe.draft.json) STOPPED at round 2, lowest 4 (L9: the whisper does not read with the sound off; the Sugar Kick is not filmed; polish-loop.md section 10). Pictures on t-polish7-pics Pictures made 12-06 (batch-04, fitted into art/raw/stage/, polishloop7d); clips are batch-05 on t-polish7-clips. |
| Skill 2 | Proofing-Drawer Warmth (`proofing_drawer_warmth`) | 5.0 | 3 | sheet approved 12-06 02:01 (Tom's notes on all six, Tom's eye E55 to E60; claude/studio/beats/proofing_drawer_warmth.json). Animatic (polishloop7c, draft claude/studio/drafts/proofing_drawer_warmth.draft.json) STOPPED at round 2, lowest 6 (L1, L2: five staging lines at 7 or more; the slow-down and the monster's face under the steam; polish-loop.md section 10). Pictures on t-polish7-pics Pictures made 12-06 (batch-04, fitted into art/raw/stage/, polishloop7d); clips are batch-05 on t-polish7-clips. |
| Skill 3 | Pastry-Torch Creme Brulee (`pastry_torch_creme_brulee`) | 7.0 | 1 | sheet approved 12-06 02:01 (Tom's notes on all six, Tom's eye E55 to E60; claude/studio/beats/pastry_torch_creme_brulee.json). Animatic (polishloop7c, draft claude/studio/drafts/pastry_torch_creme_brulee.draft.json) STOPPED at round 2, lowest 5 (L8, L10: the jet at Grace's head height; the shine whites Grace out; polish-loop.md section 10). Pictures on t-polish7-pics Pictures made 12-06 (batch-04, fitted into art/raw/stage/, polishloop7d); clips are batch-05 on t-polish7-clips. |
| Skill 4 | Five-Hundred-Degree Boule (`five_hundred_degree_boule`) | 7.0 | 3 | sheet approved 12-06 02:01 (Tom's notes on all six, Tom's eye E55 to E60; claude/studio/beats/five_hundred_degree_boule.json). Animatic (polishloop7c, draft claude/studio/drafts/five_hundred_degree_boule.draft.json) STOPPED at round 2, lowest 3 (L8: the pot half behind Rose; the heat wave does not cross the field; polish-loop.md section 10). Pictures on t-polish7-pics Pictures made 12-06 (batch-04, fitted into art/raw/stage/, polishloop7d); clips are batch-05 on t-polish7-clips. |
| Capstone | Three-Tier Showstopper Cake (`three_tier_showstopper`) | 1 + 10 | 4 | sheet approved 12-06 02:01 (Tom's notes on all six, Tom's eye E55 to E60; claude/studio/beats/three_tier_showstopper.json). Animatic (polishloop7c, draft claude/studio/drafts/three_tier_showstopper.draft.json) STOPPED at round 2, lowest 5 (L8, L10: the cart rolls through the family; the eruption cut by the top bar; polish-loop.md section 10). Pictures on t-polish7-pics Pictures made 12-06 (batch-04, fitted into art/raw/stage/, polishloop7d); clips are batch-05 on t-polish7-clips. |

Victory videos (redone, Tom 12-05 23:05: the old victory videos become the level-up videos, card c-levelup-swap; the new ones are generic proud stances, slot victory: 1.5 to 3 s, silent, body only, idle into a held stance; claude/levelup-plan.md, sheets `claude/studio/beats/victory-<name>.json`, pilot page claude/victory-pilot-tom.md). This is the one standard pose this file makes; the others stay Tom's uploads.

| Who | Stance | Length | State |
|---|---|---|---|
| Tom | Arms Folded | 2.0 | sheet written 12-05 (victoryswap1), waits for Tom's Go on t-victory-stances; the pilot (c-victory-pilot) |
| Grace | Hands on Hips | 2.0 | sheet written 12-05 (victoryswap1), waits for Tom's Go on t-victory-stances; no grey anchor yet |
| Rose | Puffed Up | 2.0 | sheet written 12-05 (victoryswap1), waits for Tom's Go on t-victory-stances; no grey anchor yet |
| Deedee | Proud Mom | 2.0 | sheet written 12-05 (victoryswap1), waits for Tom's Go on t-victory-stances; no grey anchor yet |
| Boppy | Thumbs in Pockets | 2.0 | sheet written 12-05 (victoryswap1), waits for Tom's Go on t-victory-stances; no grey anchor yet |
| TNB | Hands in Pockets | 2.0 | sheet written 12-05 (victoryswap1), waits for Tom's Go on t-victory-stances; no grey anchor yet |
| Amy | Fists on Hips | 2.0 | sheet written 12-05 (victoryswap1), waits for Tom's Go on t-victory-stances; no grey anchor yet |
| Justin | Thumbs in the Belt | 2.0 | sheet written 12-05 (victoryswap1), waits for Tom's Go on t-victory-stances; no grey anchor yet |
| Olivia | Arms Folded | 2.0 | sheet written 12-05 (victoryswap1), waits for Tom's Go on t-victory-stances; no grey anchor yet |

Tom's combo pieces (3 body clips with no prop, 3 object pictures, the shoulder ride with Rose): not started, after his three Vibes.

Left over from before this process, so the thread is not lost:

| Who | What | State |
|---|---|---|
| Rose | Her 12 moves, built 12-01 and 12-02 from Tom's own clips | In the game. Whether they are remade on the new hero is Tom's call when her turn comes. |
| Rose | Backup-Lamby Bait & Switch, first turn (the lob), and the pictures of Backup Lamby sitting and the sound rings | Still the old video and a stand-in. Was card c-prankster2. |
| Grace | Eleven moves that only have a filler prompt | Not made. Was card c-gracestage. Made by this process on her turn. |
| Grace, TNB | Glitter-Brush Flick, Colossal Diamond-Gold Dumpling, Center the Bowl: a thing leaves the hand inside the old video | Remade by this process, not patched. Was card c-throwstage2. |

## 9. What is fact, and what is not known yet

Checked by this session on 12-04:

| Fact | How |
|---|---|
| fal result links download in Claude's workspace | Downloaded Gemini's pasted pocket picture (720x1280 PNG) and pocket clip 1 (MP4) from their fal links. |
| Frames extract and can be measured here | That clip: 39 frames, 24 a second, 1.63 s. Feet on row 1103 in every frame. Head top moves 3 px. Last frame differs from the target picture in 2.6 percent of pixels (compression and grain). |
| "Flat #808080" is true of pictures only | The clip's grey reads 125, not 128. A clip is always checked with a tolerance and never keyed by exact colour before the matte. |
| The repo's files are public links | A picture pushed to the repo can be given to the fal chat as a link. Whether the assistant accepts a link as a source is not tested. |
| Reserve Card Flex is in the game | Build reservecard1: 3.80 s, five parts, mouth step, pinhole test at 0 including the jeans. Seen in the preview and a bench fight by its session, not on a phone. |
| The length rule | Battle spec v12.1 section 2.8, build rosepace1. |

Not known. The pilot (c-studiopilot1) answers each one and writes the answer here:

| Question | Why it matters |
|---|---|
| Does the talk hold look alive in a real fight | Answered 12-04 on Reserve Card Flex: yes (Tom's All good). Every move uses it. |
| Do the fast draw and put-away read, or blur | Answered 12-04 on Reserve Card Flex: they read (Tom's All good). Decides how short state 2 clips can be. |
| Are the grey jeans solid after the exact key | Answered 12-04 on Reserve Card Flex: yes (Tom's All good; the pinhole test was 0 on the jeans). The exact key of `bake_clip.py --key exact` stays the one bake path. |
| Is the run in and home at the right speed | Answered 12-04: no, 0.35 and 0.25 s were too fast (Tom: "his running animation is too fast"); 0.55 and 0.50 s since reservecard2, waiting on his play card t-reservecard2play. Now a row of section 3. |
| How many jobs the fal assistant runs from one message without stopping, and whether file names come back exact | Answered 12-04 by the pilot: 4 picture jobs and 3 clip jobs and 3 mattes each ran from one message without stopping, once the message itself gave the OK (the account is set to ask before paid runs, and "run without asking" alone did not override it). File names in the replies were exact; the zip downloads renamed files and left some out, so never use the zip. All 13 links downloaded on the first try. |
| Whether a 1.5 to 2 s clip holds the quality of a 3 s one | Answered 12-04: yes. Asked 1.5 s, H3 made 1.625 s; asked 2.0, made 2.333. The action sits in the middle third of each clip, so a part is cut (still frames dropped) rather than sped up: the pilot's parts play at 1.4x to 2.1x. |
| Whether Bria's see-through file decodes here (`ffmpeg -c:v libvpx-vp9`) and the repair leaves clean edges | Answered 12-04: yes. All 3 decode with alpha (ALPHA_MODE 1, 768x1344). The grey jeans had no holes; 2 tiny enclosed holes where the clip shows his body (6 and 30 px, at the wrist) were filled, the other small enclosed gaps were real gaps and kept. Claude writes the lossless #FF00FF .mov itself. |
| A thrown or heaved thing, a 7 s set piece, a Capstone | Types never played in the game from this method |
| Whether the fal chat takes a picture by link (a repo link) as a source. The pilot tests one picture Claude fitted and pasted. | Answered 12-04: yes (it copies the GitHub picture to fal storage first). The first Change row of section 1 is reversed: fal makes raw pictures; Claude fits (fal stretches 720x1280 to 768x1376 for pictures; clips are 768x1344, scale 1.0667 and crop 10.5 rows each end) and pastes back itself, and gives the fixed pictures to the clip jobs by repo link. |
| Why Zone One Blockade needs a fade between a clip's end and its hold picture | Its bundle is not in the repo. Move 1 needed none because its hold was the clip's own last frame. |

## 10. Gemini's lessons (what happened, and the rule it left)

| What happened in the Move 1 chat | Rule |
|---|---|
| States found late: the card popped in from nowhere, no return to idle, the spoken line forgotten twice | Seven states on the plan, every move (section 2) |
| "smug" and "snooty" gave half-closed eyes; "brows high, eyes wide, mouth corners down" gave a frightened face | Faces in pictures. Clip words are physical. |
| About $3 of seeds on Move 1 chasing a face (1, then 2, 2 and 2 more) | One seed. A face is a picture job. |
| A failed clip was called PASS from the assistant's summary, then graded kindly because the cap was hit | Section 6, Claude's own frames, and the three rules under its table |
| Backdrop changed twice mid-run (magenta, slate blue, grey). Blue tinted the shirt and jeans. | The backdrop is locked |
| "hand nearer the viewer" raised the wrong arm | Hands named by a visible mark |
| A navy card on a navy shirt, a grey card on grey, a burgundy card for a purple brand | Prop colour and real-world details settled in words on the plan |
| Unlocking the last frame to free the wrist lost the ending pose | First and last frame always locked, and always two different pictures |
| The picture model redraws the whole picture (2 to 11 percent of pixels changed) | Region paste after every picture |
| H3 Max takes no middle picture | Two short clips that share a picture |
| A paid re-run was offered to recolour a card and to resize | Free edits are never paid for |
| A prompt named a file that did not exist yet; Tom was asked to attach what the library already had | Sources by library tag or job number; the plan checks each source exists |
| The rules file was a week stale and still banned the method that worked | One process file, this one, with a dated change log |
| Move 2 was made before Move 1 had played in the game | A new type plays in the game before a batch holds more of it (section 12) |
| One move at a time, about 25 round trips | Batches |

## 11. Change log

- 2026-12-04, c-animstudio1: first version. Written from Tom's Gemini chat for Move 1, the research report, the repo and the board. No picture, clip or matte was made.
- 2026-12-04, animstudio2: GPT-6.2 Astra's outside review, 8 of its 9 findings taken: joins planned with their pictures, idle and run included (section 2); the throw handoff (type 2 row); scale and ground line instead of identical height, and a paste mask that covers the old limb (sections 3, 6); the talking clip named as the one exception (section 3); Bria's settings named and black backgrounds failed (section 3); matte repair only inside solid body parts, untouched matte kept (section 6); a failed job skips the jobs made from it, links recorded as they arrive (section 5); decoded memory measured in a full-party fight (section 6); the link-as-source test (section 9); states as a checklist (section 2); Nara's exceptions (section 8); Tom's minutes per accepted move recorded (section 5). Not taken: waiting for the recorded line before making videos, because the hold is free to lengthen (section 4). Tom also played Reserve Card Flex: All good ("it looks awesome! im finally very happy with a result").

- 2026-12-04, studiopilot1: what Tom said on Reserve Card Flex written in before the pilot planned: the talk hold, the fast draw and the grey jeans all read (section 9); the run in and home go from 0.35 and 0.25 s to 0.55 and 0.50 s (new row in section 3).

- 2026-12-04, studioapi1a: the API route is built (docs/STUDIO_API.md: the `studio-gen` Action, `data/studio-requests.json`, a board button per step) but NOT yet the route. The fal chat stays the route until the parity replay of the pilot's shove clip (card t-studioparity1, about $0.16) is judged against the chat's clip; then c-studioapi1 rewrites section 7 or stops.

- 2026-12-05, studioapi1: parity replay judged (job 1 of batch parity-h3 through the API against the pilot's chat clip `studio-tom-ffs2-shove-t1.mp4`). Both: 768x1344, 24 fps, 56 frames, 2.333 s; the feet stay on the same spot; the first frame is A2 and the last is B (mean pixel difference 5.6 and 5.1 on the API clip, 5.4 and 8.1 on the chat clip); mouth closed, hands empty; the shove tips the body forward into the same outstretched pose. Differences by eye: the API clip starts the shove about a quarter second earlier (turned by frame 14, the chat's by frame 21), and its chest badge is not visible once he turns while the chat's stays. Neither changes the move, so the API is the route (section 7 rewritten). Charged: about $0.19 booked (an estimate).

- 2026-12-04, studiobatch1 (c-studiobatch1): batch 1 made through the API route, three moves, $3.22 booked, 0 pastes (record claude/studio/batch-01.md). Evidence added, no setting changed: (a) in a picture prompt "eyes looking straight ahead" and "chin lifted a little" turn the head to the camera; the smug look is asked for in the picture as "one eyebrow raised, eyes half-lidded, the corner of his mouth pulled up in a closed-lip smirk"; (b) H3 Max makes a 1.5 s request 1.625 s (39 frames), so price clips and mattes at 1.625 s per 1.5 s; (c) the matte repair is `tools/clip-bake/studio_matte.py` (holes filled only where the raw clip shows the figure; the hold stills and B talk are made by it). Section 3's Hold and mouth row is what it implements.

- 2026-12-04, studiopilot1: the pilot's settings, from its record (claude/studio/batch-00-pilot.md; items 2 and 5 are about the fal chat route, which studioapi1 has since replaced by the API for new batches): (1) the character's anchor is a repo picture given by link (@Tom_Idle_Grey was not in the fal library; `art/raw/stage/studio-tom-idle-grey.png` is made from the new hero at the idle video's scale); (2) every fal message says it is the OK to run now; (3) Claude does every fit and region paste (section 9); (4) clips are cut to their action instead of sped up; (5) Nano Banana charges are never in the replies (billed by tokens), so the spend cap is read from fal billing once per batch; (6) a thing the game moves is placed by its edge at the height where the hands meet it, drawn in front of the body when the character pushes it (Tom: "it should always overlap Tom").

- 2026-12-05, suitedoor1 (c-suitedoor1): Suite Door Slide wired from batch 1 (ledger section 8). What the wiring showed: (a) a clip played backward needs no new field, `reverse: true` with `reuse` plays the whole clip last to first and each picture is held as long as forward, so both ends land on exact pictures; (b) in the real game a move starts about 1.1 to 1.4 s after the Enter press (the lead-in is the engine's, the same for Zone One Blockade), so a frame sheet from a real fight is read from the move's own start, not from the press; (c) a game-drawn sign over the family needs its anchor checked on the real screen at both sizes: the family stands at the right edge, so an anchor to the right of Tom is clipped (anchor `sign` is [44, 95], rows left of Tom's middle and above his feet, the word sits 26 rows higher); (d) a pinhole check should count a hole only when at least half of it is figure in the raw clip and should join diagonal pieces to the gap they were cut from, or the tip of a real gap reads as a hole.
- 2026-12-05, flightcancel1 (c-flightcancel1): Flight Canceled finished with the real podium and CANCELED board pictures (Tom approved both in chat after tapping All good on t-flightcancelart; the Library had not saved it, so the approval was recorded by hand from branch artgen, flightcancel1b). What the real pictures showed that the pink stand-ins could not: (a) a wide prop beside the family is read in the real fight formation, not the bench preview's: the family stands differently there (Grace left of Tom, nearer the prop), so the board's last letter, which hid behind Tom and Grace at rest 40, needed rest 92; (b) the bench preview's tall viewport drew nothing, take its frames from `fightCtx.canvas` at the guide frame's 16:9 size and the real fight's frames from full screenshots cropped to the field; (c) a word on a prop is checked letter by letter in the frame, because a letter behind a person still reads as a plausible word (CANCELE). Nothing was paid.
- 2026-12-05, studiowire1 (c-studiowire1): the pilot move is wired from the approved parts of its record, exactly 5.00 s, nothing paid; recipe in section 13. Three engine fields were added and no rule of the move changed: `parts[].talk` (a moving part shares the line's mouth with the hold), `parts[].lipsync.skip` (the hold starts mid-line) and a corner turn plus front layer for the `roll` step (`pivot: front`, `front`, `to` with the new anchor `target_near`).
- 2026-12-05, polishloop1 (c-polishloop1): the polish loop is the process (claude/studio/polish-loop.md). Tom (09:49): only the two moves he curated for hours are good, the other four about 2 out of 10, and he cannot curate every animation. Section 5 is rewritten around it (beat sheets and an animatic before anything is paid, a critic instead of Tom on pictures, clips and staging, the critique loop after wiring, one reel per Vibe). The nine changes of the postmortem are folded in (polish-loop.md section 8); of them R8 is here: Bria is $0.14 a second, the run is 0.45 s in and 0.38 s home, the ledger rows of Tom's Frequent Flier are corrected and gain the states sheet and passed. No setting of section 3 changed and nothing was paid.

## 12. The order to start (12-04)

| # | Step | Who | Cost |
|---|---|---|---|
| 1 | Play Reserve Card Flex (card t-reservecardplay). Judge three things: does he look alive while the mouth moves, do the pocket draw and put-away read at that speed, are the grey jeans solid. | Tom | $0 |
| 2 | Wire Zone One Blockade from its bundle (card c-zoneone1), then play it. Second proof, and the first set piece. | Claude, then Tom | $0 |
| 3 | The length table in the Battle Guide's planner (card c-studiolen1). Starts by itself. | Claude | $0 |
| 4 | Pilot: Overhead-Bin Bag Bash, one move, through section 5 (card c-studiopilot1). Opened 12-04 after step 1 was All good: making assets does not wait for step 2 (Tom: "why does that stop us from production"). | Claude with Tom | about $1, cap $2.50 |
| 5 | Wire the pilot move and play it (card c-studiowire1, done 12-05; Tom's play card t-bagbashplay). | Claude, then Tom | $0 |
| 6 | Batch 1: Suite Door Slide, Gate-Podium Mic Change, Million-Miler Widebody Flyover. The pilot session writes this card if its protocol held. | Claude with Tom | about $3 to $4 |
| 7 | Proof of the polish loop (12-05): Tom's four weak Frequent Flier moves through it, then his reel of the Vibe (card c-polishloop2). His scores decide whether the loop is trusted for a whole Vibe. | Claude, then Tom | free staging first; a paid redo only through a priced card |
| 8 | Then one Vibe per batch through section 5 as rewritten, and the port of section 7 when its two conditions are met. | | |

Nothing is paid before step 4. A Something is wrong on step 1 or 2 is fixed first, and what it shows is written into section 3 before the pilot plans anything.

## 13. Wiring recipe: a studio move becomes an assembly (studiowire1, 12-05)

Worked example: Overhead-Bin Bag Bash (`data/moves/move-overhead-bin-bag-bash.json`, tests `tools/movebench/bagbash_test.py` and `bagbash_pinhole_test.py`). The parts, their seconds and their frame picks are the approved plan of the move's record (batch-00-pilot.md section 2b); wiring changes none of them.

1. **Bake every body clip from the lossless source, never an MP4.** `python3 tools/clip-bake/bake_clip.py <source.mov> <id> tom --first F0 --last F1 --step 1 --fps 24 --kind state --fig-rows 99 --key exact --stand <first part's video>:0 --stamp "<what and why>"`. `--key exact` keys only a pure #FF00FF, so nothing is punched out of the grey jeans; `--stand` takes the figure's height, feet and middle from the first part's frame 0, so every part of the move is the same size in the same place. Frame numbers count from 0. A part that is a still pair (the mouth) is a two-frame video made from the two stills with ffmpeg, baked the same way (`--first 0 --last 1`).
2. **The part's speed is the plan's seconds over the picture count.** A part of N pictures at 24 fps runs N/24 s at speed 1; the plan says it takes S seconds, so `speed = (N/24)/S` (brace 19 pictures in 0.50 s is 1.584, shove 19 in 0.38 s is 2.0842, settle 22 in 0.65 s is 1.4108). `pad` is the hold after the part (0 where the next part starts at once). Check the speed against the picture rate: at 4x or faster a part must still show 8 pictures a second.
3. **Marks are picture numbers of the baked part, not video frames.** The shove's release is video frame 22; the part starts at frame 6, so the mark is `{pic: 16}`. The plan's seconds for a mark are checked by the move's test (0.92 s here).
4. **A line spoken over moving parts is one mouth, shared.** The hold part is `lipsync` on two stills, with `skip` set to how much of the line was already said when the hold starts (hold start minus the `say` step's time). A moving part before it (brace, shove) gets `talk`: bake a mouth-open copy of the part from the mouth-open video, same frames and size, then name it in `talk` with the line and the second the line starts. Where the open copy has no picture (the shove's frames 15 to 18), the part stays closed there. The mouth comes from Tom's baked take of the line (`tools/clip-bake/lipsync_env.py` writes its envelope into `data/lipsync.js`), so the open mouth follows his real voice, not a timer. The `say` step stays where the spec had it.
5. **A thing the game draws is a stage object cut from the studio picture.** `python3 tools/clip-bake/bake_stage.py <picture.png> tom/<name> --kind prop --bg alpha --px 320` for a picture that is already transparent. Its size is a share `h` of the mover's idle frame (the bag is drawn at 3.0 times its size in Tom's frame, `h` 1.1602); its `rest` is `[rows left of the middle, rows above the feet]` measured from the picture and Tom's standing frame (the bag's back edge sits at hand height where his hands meet it; its floor line is 90 px below his feet, so a big thing stands in front of him, never behind).
6. **The thing's path is one `roll` step.** Drop in from above the screen, squash with a thump and a small shake, stand until the release mark, slide to the monster's near edge (`to: target_near`, keys as percents), hit at the move's hit time (freeze, knock, thud, shake), tumble about its front bottom corner (`pivot: front`, `rot`), second smaller shake on landing, fade out. `front: true` draws it over the people. The hit is a step at the hit second, not part of the roll.
7. **Register and load.** Add the clips and the stage object to `index.html` with the build tag, regenerate `data/move-specs.js` (bundle build) and `data/guide-anims.json` (`node tools/guidegen/build_map.js`), bump `ART_V` through `ship.py`.
8. **Checks before pushing.** The move's two tests (part seconds from the engine's own play, total 5.00 s, release, hit, line time, picture counts, packed sizes, joins at 0.95 in outline, exact-key pinhole check with the grey jeans counted separately), `python3 tools/smoke.py`, and frames at every part boundary and at the release, the hit and the tumble, in portrait and landscape, looked at (`tools/shots/bagbash/`): the thing in front of his hands at full reach and below his feet, the mouth open on the first words and closed at the end.
