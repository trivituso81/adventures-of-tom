# The polish loop: how a family move arrives finished (2026-12-05)

Owner: Claude. Card that wrote it: c-polishloop1. This file is part of the Animation Studio process (claude/animation-studio.md): that file says how pictures and clips are made, this one says how a move is designed, staged, judged and fixed until it is good enough for Tom. Where the two disagree about staging, checking or what Tom is asked to do, this file wins.

Tom (12-05 09:49): "the results of every single move other than reserve card and overweight bag came out looking really bad, like a 2 out of 10, and those are the ones ... that I spent hours curating, which tells me that there's a fundamental discrepancy between my expectation and what our process is allowing us to do. I want polish. I want the timing to be perfect. I want it to be hilarious. I want to have beautiful visuals and animations, and the capstone needs to be epic, but I just can't possibly spend the next few weeks working hours every day on every single move set ... we need to fine tune it more so that you can build move kits without me having to curate every single animation".

**One screen size for now.** Tom (12-05 11:36): "i only need it to do iphone duo unfolded landscape viewport for now - otherwie the task will be way too complicated". The loop builds, records, scores and fixes at 951 x 648 only: the iPhone Duo unfolded and held sideways. The upright phone (390 x 844) and the small sideways phone (844 x 390) are out of scope until he says otherwise; nothing is recorded, scored or fixed for them.

Words used here. A **beat** is one stretch of a move in which one thing happens. A **beat sheet** is the page that lists a move's beats in words and seconds. An **animatic** is the move played with stand-ins before anything is paid for. A **critic** is a second Claude that has not seen how the move was planned and scores what is on the frames. **Screen seconds** are what a stopwatch shows while the move plays.

## 1. The loop in one table

| # | Step | Who | Paid | What stops it |
|---|---|---|---|---|
| 1 | Beat sheet: the joke or the big beat, the line, each beat, every thing the game draws with its size. `tools/polish/beatsheet.py check` passes. | Claude | $0 | A sheet that fails its check is not shown to Tom. |
| 2 | Tom reads the sheet's page on one card and answers Go or names changes. He words or approves the line here. | Tom | $0 | No Go, nothing further. This and the reel are his only two touches. |
| 3 | Animatic: the draft move file played in a real fight with stand-ins, recorded at 951 x 648, scored by a critic on the lines that an animatic can show. | Claude | $0 | Lines L1, L2, L3, L7, L8, L9, L10 under the bar: fix the staging first. Nothing is paid for a move whose animatic fails. |
| 4 | Pictures, clips and matte by claude/animation-studio.md (the studio buttons: price first, Tom's two taps per step, one batch per Vibe). | Claude, Tom's taps | cents | The money rules of that file. |
| 5 | The critique loop: record the finished move, measure, a critic scores every line, fix by the smallest free change, record again. | Claude | $0 | PASS when every line is 7 or more. STOP after 4 rounds, or when a line is under the bar two rounds running with no gain. |
| 6 | The reel: when every move of a Vibe has passed, Tom watches the whole Vibe once in a real fight on his Duo, unfolded and sideways, and gives notes. | Tom | $0 | His notes become rules in Tom's eye (section 2) and fix cards. |

## 2. Tom's eye: the checklist

Every note Tom has given on a family battle move, as a rule that can be checked, with where it came from. It is one list for the whole game: `tools/polish/toms-eye.json`. The lines are the critic's scorecard; the rules are what each line means.

| Thing | Rule |
|---|---|
| A new note from Tom | The session that receives it adds it the same day: `python3 tools/polish/eye.py add --line <L> --rule "<the rule>" --who Tom --when "<date time>" --move "<move>" --words "<his exact words>"`, then `python3 tools/polish/eye.py table --write`. If an existing rule already says it, quote his new words into that rule's source instead. He never gives the same note twice. |
| A rule from someone else | Allowed, and its source says who (a postmortem, a recording). It is never dressed up as Tom's. |
| The bar and the rounds | `bar` 7 and `rounds` 4 in the same file. Change one only on evidence, with a dated line in section 11. |
| Checks | `measured`: a tool gives a number (it flags, it never fails a line by itself). `looked`: read off the frames by the critic and by the session. `sheet`: checked on the beat sheet before anything is made. |
| Test | `python3 tools/polish/eye.py check` (also checks that the tables below are the list's own). |

<!-- eye:start -->
| Line | Name | What the critic asks | Rules |
|---|---|---|---|
| L1 | Reads at a glance | With the sound off, can a stranger say in one sentence what happened, and is that the idea on the beat sheet? | E19 |
| L2 | The joke or the epic beat lands | Is there one clear setup and one payoff, does the payoff land on a word or a hit, and does the screen give it room after? | E18, E52 |
| L3 | Timing | Does every beat start on its second, does a thing move only when the body drives it, and does the move fill its length? | E06, E24, E33, E34, E41, E44 |
| L4 | The line and the mouth | Is the line said in the pose that fits it, from the first beat, with the mouth moving from the first word to the last and ending closed? | E14, E15, E16, E17, E43 |
| L5 | The face | Does the face act at every pose, and does it read at 951 x 648? | E20, E32, E54 |
| L6 | The body | Does each pose read as its action at once, with natural limbs, and is it the same Tom (or the same family member) in every frame? | E21, E22, E42, E53 |
| L7 | Size of what the game draws | Is every prop and set piece big enough to read at 951 x 648, and comically big where size is the joke? | E04 |
| L8 | Placement and contact | Do hands touch what they act on, does each thing stand where it makes sense, and does it travel to what it hits? | E03, E05, E07, E10, E49, E51 |
| L9 | In front and behind | Is each thing drawn on the right side of the body, covering the hand that holds or pushes it? | E01, E02, E39 |
| L10 | Stays in view | Is every thing on screen long enough to read, whole, never cut by the screen edge or hidden behind a panel, at 951 x 648? | E08, E11, E27, E28, E29, E40, E48 |
| L11 | Painted, finished look | Is everything painted art in one look, with no shape or pixel text drawn in code, no placeholder, no stray shadow, halo or box? | E09, E12, E13, E35, E38, E45, E50 |
| L12 | Motion and joins | Does it start and end on the standing idle with no jump, do the parts join cleanly, and does the run look like a run? | E23, E30, E37, E47 |
| L13 | Impact and feel | Does the hit have weight (a camera push, a stop, a shake, a painted burst), and are the number and words clean and on time? | E31, E36 |
| L14 | Capstone: epic and full screen (Capstones only) | Capstones only. Banner, then the fight's panels gone, a big beat that really happens on screen, music, and a clean return? | E25, E26, E46 |

| Rule | Line | The rule | How it is checked | Where it came from |
|---|---|---|---|---|
| E01 | L9 | A thing the character pushes, holds or leans on is drawn in front of his body, and at full reach it covers most of the hand nearest the viewer. | looked at on the frames | Tom, 2026-12-04 20:35 and 21:17, Overweight Bag Bash: "it should always overlap Tom, right now his hands appear above it when they should be behind (z dimension I mean)... at least most of his hand that's closest to the viewer is covered" |
| E02 | L9 | A prop that stands with the character is flat in front of him, never tucked behind his legs. | looked at on the frames | Tom, 2026-12-05 01:40, Baggage Blockade (was Zone One Blockade): "the suit case appears behind tom 3 dimensionally instead of 2d in front of him" |
| E03 | L8 | At the frame of contact the hands touch the thing. No gap, no hand hovering beside it. | looked at on the frames | Tom, 2026-12-04 20:24, Overweight Bag Bash: "his hands never touch the luggage. how can we fix this?" |
| E04 | L7 | A prop the move is about is at least half the mover's height on screen. Where size is the joke it is comically big: taller than he is. | measured: record.py: height_share_of_mover | Tom, 2026-12-04 20:24, 2026-12-05 01:40 and 01:42, Overweight Bag Bash, Baggage Blockade, Flight Canceled: "i think the luggage needs to be much bigger / longer... actually it would be funny if it were comically big... it looks really small... the podium is super tiny" |
| E05 | L8 | A thing in front of the character stands on a floor line a little below his feet (about a tenth of his height), placed by the edge his hands meet, not by its middle. | looked at on the frames | Tom, 2026-12-04 20:43 and 20:50, Overweight Bag Bash: "it needs to land a little lower it should be below toms position by a bit... i need you to make sure the luggage lands closer to him and down further" |
| E06 | L3 | A pushed or thrown thing does not move until the body's action drives it: it starts at the frame of full reach or release. | looked at on the frames | Tom, 2026-12-04 20:42, Overweight Bag Bash: "it shouldnt start moving until his arms are fully extended" |
| E07 | L8 | Cause before effect: the thing travels all the way to what it hits, the hit shows at the contact, and only then the reaction (a tumble, a knock) begins. | looked at on the frames | Tom, 2026-12-04 20:31, Overweight Bag Bash: "i think it should slide until it hits the enemies then the tumble begins" |
| E08 | L10 | A prop or set piece stays at least one second after it arrives, and leaves with an exit (a slide or a fade), unless it is a thing in flight. | measured: record.py: from, to | Tom, 2026-12-05 01:40, Baggage Blockade (was Zone One Blockade): "it goes away right a way" |
| E09 | L11 | A thing keeps one look for the whole move: no change of brightness or colour between its frames. | looked at on the frames | Tom, 2026-12-04 20:35, Overweight Bag Bash: "the luggage gets slightly lighter after it falls, can you lighten it before it falls" |
| E10 | L8 | A set piece stands where the real thing would: a sign hangs or stands on a stand, a podium is chest high in front of the speaker. Nothing meant to be upright lies on the grass. | looked at on the frames | Tom, 2026-12-05 01:42, Flight Canceled: "the podium is super tiny, the cancelled sign is just on the ground?" |
| E11 | L10 | Every thing the beat sheet names shows in the real fight, in real time, at 951 x 648. A thing nobody can see is a fault, whatever a preview showed. | measured: record.py: things, seconds_cut_by_screen_edge | Tom, 2026-12-05 01:15, Suite Door Slide: "i dont see the objects only toms animation" |
| E12 | L11 | No ring, puff, ribbon, heart or pixel word drawn in code in a family move. Effects are painted pictures (the paint step, a stage picture) and words are storybook lettering. | measured: loop.py facts: code-drawn steps | Tom, 2026-12-05 01:42 (and 2026-11-28), Flight Canceled: "the sound effect looks amateur and probably needs custom graphic (11-28: why do the sfx on moves look so bad) (and 2026-12-05 16:37, Reserve Card Flex on the reel: "why does a purple and white ball shoot out?")" |
| E13 | L11 | No stray shadow, halo, box, fringe or pinhole on a figure or a prop, in any frame. | looked at on the frames | Tom, 2026-12-04 21:24, Overweight Bag Bash: "There's a shadow artifact between his feet before he raises his hands up. Can you get rid of it?" |
| E14 | L4 | The line starts with the move's first action (within 0.3 s of it), unless the beat sheet says why the joke needs it later. | on the beat sheet | Tom, 2026-12-04 21:24 and 22:11, Overweight Bag Bash: "can we shift his speech forward so that he starts speaking sooner in the animation? Preferably as soon as he pushes... can he start talking as soon as the bag starts falling" |
| E15 | L4 | The mouth moves from the first word of the line to the last, on moving clips as well as on the hold, and ends closed. | looked at on the frames | Tom, 2026-12-04 22:35, Overweight Bag Bash: "his mouth needs to start moving as soon as he says oops (and 2026-12-05 16:37, Reserve Card Flex on the reel: "his mouth should be moving at the moment he talks")" |
| E16 | L4 | The line is said in the pose that sets it up, before the gesture that answers it. | on the beat sheet | Tom, 2026-12-04 18:56, Reserve Card Flex: "he says Do you take Amex? as soon as he takes the card out and holds it up to his face, but before he turns his face away and starts swatting" |
| E17 | L4 | The line is Tom's own wording, or Tom has approved it on the beat sheet. A line a session wrote is a draft and says so. | on the beat sheet | Tom, 2026-12-04 18:17, Reserve Card Flex: "instead of Reserve he should say "Do you take AmEx?"" |
| E18 | L2 | The move is funny or epic on purpose: one joke or one big beat, named on the beat sheet, with a setup before it and room after it. Staging that shows the punchline before the line sets it up kills it. | looked at on the frames | Tom, 2026-12-05 01:42, Flight Canceled: "its not funny, the timing is off and it takes away the comedy" |
| E19 | L1 | The move says plainly what it is. A stranger watching once can name it. | looked at on the frames | Tom, 2026-12-04 21:27, Flight Canceled (was Gate-Podium Mic Change): "way too ambiguous" |
| E20 | L5 | The face acts at every pose. The expression is named on the beat sheet as brows, eyes and mouth, and it reads at 951 x 648. A blank face is a fault. | looked at on the frames | Tom, 2026-12-04 22:12, Suite Door Slide, Flight Canceled, Million-Miler Transfer: "im just a little worried he doesnt look smug enough. his face looks so unexpressive in most of these" |
| E21 | L6 | No pose that asks more reach than the caricature has (arms overhead on a big head). Limbs look natural. | on the beat sheet | Tom, 2026-12-04 18:50, Overweight Bag Bash: "The arms overhead pose is distorted, i dont think his arms can reach. do we have to do this pose? its very weird looking." |
| E22 | L6 | A pose reads as its action at a glance. The critic names the pose in three words before reading the beat sheet, and the two must agree. | looked at on the frames | Tom, 2026-12-04 19:20, Overweight Bag Bash: "looks like he's getting ready to push to me" |
| E23 | L12 | A run in takes 0.45 s and a run home 0.38 s, at the run video's own pace: a longer trip, never a slowed or sped film. | measured: the move's own test: approachSec, returnSec | Tom, 2026-12-04 17:34 and 18:56, Reserve Card Flex: "his running animation is too fast... what I meant was to increase the duration of the running animation, so it takes longer for him to get there. Right now, it has been slowed down too much, and it looks strange." |
| E24 | L3 | The move fills its length: Basic 4 s, Skill 1 and 2 5 s, Skill 3 and 4 7 s, Capstone the 1 s banner then 10 s. A target, not only a limit. | measured: record.py: on_screen_seconds | Tom, 2026-12-01 11:17 to 11:19, every move: "of course i want it to feel bigger, thats the point of me saying it should be 7 seconds... capstones should always be 10 seconds" |
| E25 | L14 | A Capstone is a full-screen experience: the 1 s banner, the battle dimmed or its panels gone, music, flashes, then a clean return. It is epic. | looked at on the frames | Tom, 2026-12-01, 2026-12-02 and 2026-12-05 09:49, every Capstone: "All capstones should have a banner like roses ice cream fling... the capstone needs to be epic" |
| E26 | L14 | The beat a Capstone is named for really happens on screen. A person who is said to get out of a car is seen getting out, not standing there in the next frame. | looked at on the frames | Claude, 2026-12-05, postmortem section 7 (retro-batch-01.md), Million-Miler Transfer: "At 4.60 the door is open and nobody is there; at 5.20 Tom is standing in front of the car, already out. He appears; he does not get out." |
| E27 | L10 | A set piece stops clear of the family and the monsters. The picture the move is about is never parked behind the people. | looked at on the frames | Claude, 2026-12-05, postmortem section 7 (retro-batch-01.md), Million-Miler Transfer: "The car parks on the family's own spot: Grace, Rose and Amy stand in front of it, covering the door and the TOM card for the rest of the move." |
| E28 | L10 | Nothing the move needs is behind one of the fight's panels (the monster plate, the family cards, the turn bar) while its beat plays, at 951 x 648. | measured: record.py: seconds_behind_a_panel | Claude, 2026-12-05, polishloop1 recording, Overweight Bag Bash: "At 951 x 648 a third of the tumbling bag is behind the big monster's plate for 0.3 s (record.py). On the small sideways phone, checked before the loop was scoped to one size, the whole tumble was hidden." |
| E29 | L10 | A word on a prop is read letter by letter in the real fight formation. A letter behind a person still reads as a word, the wrong one. | looked at on the frames | Claude, 2026-12-05, build flightcancel1, Flight Canceled: "The board's last letter hid behind Tom and Grace: it read CANCELE." |
| E30 | L12 | Every move starts and ends on the standing idle, and no part jumps into the next: no pose snap, size pop, ghost limb or prop that teleports. | measured: the move's own test: joins at 0.95 in outline | Tom, 2026-12-04 17:18, Reserve Card Flex: "it looks awesome! im finally very happy with a result (the move he passed: seven states, every join planned) (and 2026-12-05 21:17, Million Miler Perk: "there is a jump in animation from when tom gets out of the car to when he's back in standing position")" |
| E31 | L13 | A hit has weight the eye can see: one or more of a camera punch, a stop, a shake and a painted burst, on the frame of contact. The damage number and any words sit clear of each other and of the joke. | looked at on the frames | Tom, 2026-12-05 09:49, the whole Frequent Flier kit: "I want polish. I want the timing to be perfect. I want it to be hilarious. I want to have beautiful visuals and animations" |
| E32 | L5 | Faces and acting are settled in the pictures, in words, before a clip is paid for: brows, eyes, mouth and where he looks. | on the beat sheet | Tom, 2026-12-04 22:12, batch 1: "his face looks so unexpressive in most of these" |
| E33 | L3 | A move that leaves something acting later in the fight (a counter, a redirect) has that later moment designed on its beat sheet, timed from its trigger, and recorded and scored like the move. | on the beat sheet | Tom, 2026-12-05 14:22, Baggage Blockade: "im a bit confused about blockade and if it has a counter. ive noticed in the past that you forget to consider counter animations" |
| E34 | L3 | When the line drives what appears, each thing lands on its own word and the biggest lands on the punch word, and the gesture under it is understated (a sheepish shrug, not a big sign-language pose). | looked at on the frames | Tom, 2026-12-05 14:36, Baggage Blockade: "Main animation: I may have overpacked. One bag drops on each word, with the biggest bag slamming down on overpacked ... Remove the gate-agent palm gesture and replace it with a sheepish shrug or similarly understated gesture" |
| E35 | L11 | A status a move puts on a monster (NOT ON THE LIST and the like) shows in the same pill style as a status on a family member (EYES ON ME), never as floating lettering. | looked at on the frames | Tom, 2026-12-05 16:37, Reserve Card Flex: ""not on the list" and any other attribute like that needs to appear in the same pill style as when one is applied to a party member (eg eyes on me)" |
| E36 | L13 | The hit burst of a family move is a painted effect; the engine's default burst of small squares is turned off (timing.spark false). | looked at on the frames | Tom, 2026-12-05 16:37, Reserve Card Flex: "why is the hit damage a bunch of squares instead of a higher quality animation?" |
| E37 | L12 | For a short step forward the character slides there; the run video is only for a real trip across the field. | looked at on the frames | Tom, 2026-12-05 16:37, Baggage Blockade: "for short moves forward like with this ability, do not use the run animation, just have the character slide forward" |
| E38 | L11 | A sign the joke needs (DO NOT DISTURB) is a painted picture of the classic sign that comically attaches to the prop, never lettering in a font. | looked at on the frames | Tom, 2026-12-05 16:37, Suite Door Slide: "we need to create an image of a classic do not disturb sign that comically attaches to the doors after they close and remove the current font do not disturb" |
| E39 | L9 | A set piece never covers a family member standing in front of it (anyone lower in the party order than the mover): it is drawn behind them. | looked at on the frames | Tom, 2026-12-05 16:37, Suite Door Slide: "the doors should not cover any party members that are standing in front of it (ie anyone lower in the party order than tom)" |
| E40 | L10 | A set piece that stands for a status shows when it is used and when the status acts (the doors fade in and out when a covered family member is hit); it does not stand on screen for the whole status. | looked at on the frames | Tom, 2026-12-05 18:26 (replaces his note of 16:37), Suite Door Slide: "i made a bad call before - the doors should not always be displayed after using suite door slide - we should revert to the previous behavior. but i like how when acharacter is hit the doors fade in/out - dont change this. i do like when they intially appear that they dont cover grace in front of him anymore though so keep that behavior. (16:37, now replaced: the doors should not go away until the attriute "suite door" wears off)" |
| E41 | L3 | After the payoff a pose is let go within its room: a pushed-out pose comes down about a second after the thing leaves the hands, never held on while nothing else happens. | looked at on the frames | Tom, 2026-12-05 16:37, Overweight Bag Bash: "he needs to take his arms down at least a full second earlier (and 2026-12-05 18:26: "overweight bag bash, they need to come down like a second after the bag pushes forward, so much earlier")" |
| E42 | L6 | The set piece is the real thing the joke names (a gate agent desk, not a lectern) and the pose fits the role for the whole line (holding the microphone, eyebrows raised while he talks, no crossed arms). | looked at on the frames | Tom, 2026-12-05 16:37, Flight Canceled: "it shouldnt be speech podium but rather the gate agent desk. he should be holding a microphone and in that pose the whole time while rasing eyebrows and talking, he should not have his arms crossed (and 2026-12-05 21:17: "He still crosses his arms weirdly on flight cancelled instead of a microphone or megaphone")" |
| E43 | L4 | A line said through a device sounds like that device (a loudspeaker effect on the voice), with the punch words louder and echoing, and a laugh after it when the joke wants one. | looked at on the frames | Tom, 2026-12-05 16:37, Flight Canceled: "i loudspeaker effect should be applied to his voice for this clip. "enjoy the terminal" should be louder and echo-ey and he should laugh at the end (i can update clip)" |
| E44 | L3 | An effect that carries the line (sound waves) moves slowly enough to follow, and the move ends right after the last word is said. | looked at on the frames | Tom, 2026-12-05 16:37, Flight Canceled: "the sound wave animation should take longer and thus the soundwaves should move a bit slower. the animation shouldnt finish until tom directly after tom finshes saying the terminal (and 2026-12-05 21:17: "something is off about he timing of the sound waves")" |
| E45 | L11 | A stamp on a monster looks like a rubber stamp print: inked, uneven, one colour. | looked at on the frames | Tom, 2026-12-05 16:37, Flight Canceled: "the no airplane image on the enemy must be done to look more like a rubber stamp print" |
| E46 | L14 | The Capstone banner matches the battle screen's turn label (its colours and fonts), says its title in a voice-over while it shows, and its slogan sits level with the portrait and fully on screen at 951 x 648. | looked at on the frames | Tom, 2026-12-05 16:37, Million-Miler Transfer: "change the style to match the look of the "Tom's turn" label in the battle ui (ie use similar colors and fonts). needs a voice-over while the banner displays where Tom says Million Miller Perks! the slogan needs to be shited so its horizontally aligned with tom / the characters portrait, as its cut off in iphone duo unfolded landscape" |
| E47 | L12 | A set piece that moves on its own (a car, a staircase) is animated through its whole part, not a still picture slid around; a real thing looks like the real thing (a normal airplane staircase with a red carpet on it), and a game-drawn piece follows it (the carpet slides out to Tom after the stairs land). | looked at on the frames | Tom, 2026-12-05 16:37, Million-Miler Transfer: "the car needs to be an animation not a static image, all the way through its entire animation as well as when Tom exits it. same with the stairs, they need to annimate and look like a normal airplane starcase just with a red carpet on it. and once it lands then you can slide the existing carpet animation out to Tom" |
| E48 | L10 | A move is recorded in the setup the reel plays (the family member's real Ranks and Forks): a Fork renames the move's status, and a thing tied to the old name never shows. | looked at on the frames | Claude, 2026-12-05 16:37, Baggage Blockade: "Tom 12-05 16:37 on the reel: "the baggage never appears". Checked: in the reel the status is zone_one_fa (the Gate Agent fork), the bags wait for zone_one, so they never draw; the recorder's Battle Lab fight has no forks." |
| E49 | L8 | Things in a pile overlap each other the way a real pile does: each rests on or against the next, the back ones partly hidden, none floating in the air or spaced apart in a row. | looked at on the frames | Tom, 2026-12-05 18:26, Baggage Blockade: "in baggage blocked the baggage stacks unnaturally. they should all be overlapping eachother anutrally." |
| E50 | L11 | A set piece Tom has seen and liked stays; a new picture does not replace it without his word (an addition he asked for, like the DO NOT DISTURB hanger, is kept on the old piece). | looked at on the frames | Tom, 2026-12-05 21:17, Suite Door Slide: "Put  the old suite doors back - it replaced them with wooden doors. But keep the do not disturb if possible." |
| E51 | L8 | A move that plays at the mover's spot stays there: no step forward to make room. A thing in front of him that would cover a family member standing in front of him is drawn behind that member (rule E39) instead. | looked at on the frames | Tom, 2026-12-05 21:17, Overweight Bag Bash, Baggage Blockade: "Tom doesn't need to step forward at all for overweight bag bash and baggage blockade" |
| E52 | L2 | A move has one payoff and is about it: a second gag that competes with it is dropped (Flight Canceled is about the sound waves; no stamp). | on the beat sheet | Tom, 2026-12-05 21:17, Flight Canceled: "now I'm thinking we ditch the stamp completely and just make it more about the sound waves" |
| E53 | L6 | Every movement of the body is a video clip: hops, button mashing and every move into or out of standing come from clips, never a still picture moved, jittered or blended in code (only the mouth swap on a held picture stays). | on the beat sheet | Tom, 2026-12-06 01:16, Gamer Geek (Konami Code hops, Couch Co-Op button mash): "it should all be animatiosn" |
| E54 | L5 | Gamer Geek is joyful, geeky, earnest and childlike: never smug, cold or cocky, and the word smug is never written in a prompt. | on the beat sheet | Tom, 2026-12-06 01:0x, "Hold On, It's Paused!" (Vibe-wide): "Drop all "smug" expressions. Tom's Gamer Geek vibe should feel joyful, geeky, earnest, and childlike (never cold or cocky, and never use "smug" in video prompts)." |
<!-- eye:end -->

## 3. The beat sheet

One file per move, `claude/studio/beats/<move id>.json`, written before any paid step. It replaces the per-move block of the old batch plan page for everything but pictures and clips (those stay in the batch record). `python3 tools/polish/beatsheet.py check <move>` must print `FAILS: []` before Tom sees it; `python3 tools/polish/beatsheet.py words <move>` prints the page he reads.

| Part | What it holds | What the check refuses |
|---|---|---|
| `idea` | One sentence a stranger could say after watching once with the sound off. | More than one sentence. |
| `beat` | The joke or the epic beat, named. `setup_at`, `payoff_at` and `room`: the seconds after the payoff in which nothing new starts. | No named beat. A payoff that is not the start of a beat. Less than 0.3 s of room, or a beat that starts inside the room. |
| `line` | The words, whose they are (`tom` or `draft`), when it starts, its seconds, the pose it is said in, and how the mouth is carried from the first word to the last. | A line that starts more than 0.3 s after the first action with no reason given (rule E14). A draft line on an approved sheet without Tom's yes. A hold or slow motion inside the line. |
| `beats` | End to end from 0 to the slot's length: seconds, a name, what the audience sees in a full sentence, the face (brows, eyes, mouth, where he looks), and what plays the body (a clip, a held picture, the game). | A gap or an overlap. A total that is not the slot's length (4, 5, 5, 7, 7, 10 s). A beat with a person in view and no face. |
| `things` | Every thing the game draws: what makes it (`have`, a new `picture`, a painted effect, storybook `words`), its height as a share of the mover's standing height, in front of or behind the people, from and to, where it stands, how it comes and goes, and `touch` when the mover handles it. | A thing the move is about (`key`) under half the mover's height. A prop on screen under 1 s. A touched thing drawn behind him. A new picture that is not in `paid`. |
| `polish` | Each kit step (section 6) with its second and its reason. | A step with no reason. A Capstone with no takeover. |
| `paid` | Everything that would cost money, with a dollar estimate. | |
| `status` | `draft`, then `approved` with who, when and Tom's words. | Approved without his words. |
| `later` | Every moment the move leaves behind that acts later in the fight: a counter (`answer:<move>` in `data/guide-anims.json`) or a redirect (a lasting piece with a `then` in its move file). Each one names what sets it off and its status, and has its own beats, things and polish (and a spoken line when it has one) timed from the trigger (0) to the end, 2 s at most because it plays inside a monster's turn, 3.5 s with a spoken line (rule E33; Tom 12-05 14:22 and 14:36). | A move whose game files show a counter or a redirect and no `later`. A later moment over 2 s. The same refusals as the move's own beats, things and polish. |

How Tom approves it. One Tom card per move (ask `decide`, two choices: "Go (Recommended)" and "Change it: my note says how"), the page of `words` as the card's text, one line saying what a Go starts and what it does not pay for. His answer is written into `approved` on the sheet and into the card's history. A move whose design or line is Claude's draft gets its own card and waits for his words (CLAUDE.md, "Designing a move": one move at a time, wait for an explicit go). The cards of one Vibe are numbered "1 of 6" in their titles and sit first in For you.

Worked example: `claude/studio/beats/overhead_bin_bag_bash.json` (Overweight Bag Bash, written after Tom approved the move, from its record; it passes the check).

## 4. The animatic

The draft move file is played in a real fight before any picture or clip is paid for.

| Thing | How |
|---|---|
| The draft | A move file in `data/moves/` shape (or only its `live` part) with `assembly.assembling: true`, written from the beat sheet: the parts with their planned seconds (`budget`), the objects with their true sizes, the steps at their seconds. It is not saved into `data/moves/` yet: it is given to the recorder with `--spec`. |
| Stand-ins | The engine's own. A part whose clip is not baked plays on the mover's idle video for its planned seconds. A picture not made yet is a pink dashed NOT FINAL box of its true size that moves on the real path at the real moments, in the right layer. |
| The play | `python3 -I tools/polish/record.py <move> --animatic --spec <draft.json> --beats claude/studio/beats/<move>.json`: a real Battle Lab fight in the real formation, against one big monster and against three small ones, at 951 x 648, in real time. Output in `tools/shots/polish/<move>/animatic/`. |
| The judge | `python3 tools/polish/loop.py facts <move> --dir <that folder>` and a critic on lines L1, L2, L3, L7, L8, L9, L10 (the ones stand-ins can show): `loop.py packet <move> --animatic --round N` gives a card with only those lines, `loop.py score <move> --animatic --round N --card ...` logs the round under Animatic in the move's log (polishloop2). Faces, the mouth, paint quality and joins are not scored on an animatic. The critique loop's round 1 follows the animatic's last round for the stop-loss: a staging line that gained nothing since then stops. |
| The gate | An animatic with one of those lines under the bar is fixed (free) and played again. Nothing is paid for a move whose staging has not passed. |

This is R1 of the postmortem (claude/studio/retro-batch-01.md section 8): every Something is wrong Tom sent on the Frequent Flier kit was about what the game draws or moves, and none of it had been shown before it was built.

## 5. The critique loop

For a move whose pictures and clips are baked. One round:

| # | Step | Command | What comes out |
|---|---|---|---|
| 1 | Record | `python3 -I tools/polish/record.py <move> --round N --beats claude/studio/beats/<move>.json`; a move with a `later` on its sheet is also recorded at that moment with `--later` (polishloop2: after the move, the first monster standing gets the next turn with a plain melee attack aimed at the family member holding the move's status, or at the mover; second 0 of the `-later` strips is the react or intercept beat), and the critic scores it on the same card | In `tools/shots/polish/<move>/rN/`: a real-time film per fight, strip pages (frames at even screen seconds, captioned, four to a page), one still per beat, sharp stills of every beat at the phone's own sharpness, and `report.json`. The command fails if a capture did not play in real time. |
| 2 | Measure | `python3 tools/polish/loop.py facts <move> --round N` | `facts.md`: flags by rule (code-drawn shapes, length against the slot, each thing's size against the sheet, seconds cut by the screen edge, seconds behind a panel, placeholders). |
| 3 | Packet | `python3 tools/polish/loop.py packet <move> --round N` | Folder `packet`: the critic's brief, the sheet's page, the facts, the rules and a blank card. |
| 4 | Critic | A separate agent, started fresh for this round (the Agent tool, general purpose; never the session itself and never an agent that saw an earlier round's reasoning). Its whole prompt: "Read `<packet>/brief.md` and do exactly what it says. Write the filled card to `<packet>/card-filled.json`. Reply with the path only." | One score out of 10 per line, each with the frame and second that shows it, a literal reason and, under the bar, a fix. The critic writes what it saw before it reads the sheet. |
| 5 | Score | `python3 tools/polish/loop.py score <move> --round N --card <packet>/card-filled.json --changed "<the one change since the last round>"` | PASS, FIX or STOP, and the round written into `claude/studio/polish/<move>.md` and `.json`. |
| 6 | Fix | The lowest line first. The smallest free change that the critic's frame points to: a number in the move file, a layer, a second, a kit step. One change, then the next round. | A new move file revision (the move's own test still passes). |

| Rule | |
|---|---|
| The bar | Every line 7 or more. Line L14 is scored only for a Capstone. |
| Rounds | 4 at most. Round 4 under the bar is a STOP. |
| Stop-loss | A line under the bar two rounds running with no gain is a STOP at once. The session does not try a third time the same way. It writes what is going wrong and what has to change (a different method, a paid picture or clip, Tom's word) on the move's card. |
| What a fix may be | Free only: the move file, the kit, a recut, a resize. A fix that needs a new picture or clip is not made by the loop: it becomes one priced line on a Tom card for the whole Vibe ("3 pictures and 1 clip, about $0.40"), and the move waits. |
| Real time, real fight | A move is never judged from a dragged timeline, a stepped clock or the bench preview (a seek does not replay a status; the bench stands the family differently). |
| The critic is not the builder | The session that built the move does not score it, and does not argue with a score. If it thinks the critic misread a frame, it looks at that frame, writes what is literally in it into the log, and lets the next round's critic judge again. |
| Tom's eye wins | A PASS only means the move may go on the reel. Tom's note on the reel beats any score, becomes a rule, and the move goes round again. |
| A known miss is fixed, not handed over | A session that sees a beat fail fixes it or stops. A play card is only for taste (CLAUDE.md, nightqa1). |

Where the evidence is kept. The log (`claude/studio/polish/<move>.md`) is in the repo: every round's scores, the critic's sentence, each line under the bar with its frame, reason and fix, and what was changed before the round. The films and strips are in `tools/shots/` (not in the repo). One small picture per move is kept beside the log, by `loop.py score` itself when the move passes or stops: the sharp stills of its beats on one page (`claude/studio/polish/<move>-r<N>.jpg`).

## 6. The polish kit (engine/b3-stage.js)

Stage steps any move file may use (schema `tools/movebench/schema.py`, test `python3 -I tools/polish/kit_test.py`, docs/MOVE_FILES.md). They are what the four weak moves lacked.

| Step | Fields | What it does | Use it for |
|---|---|---|---|
| `punch` | `zoom` 1.02 to 1.6, `on` (self, target, targets, an anchor), `in` 0.05 to 0.5, `hold` 0 to 1.5, `out` 0.05 to 1.5 | The camera snaps in about a point, passes its zoom by about a tenth, holds, eases back. | The frame of contact. A face on the punchline. Makes a small thing readable. |
| `shake` (old) with `curve` and `freq` | `curve`: jolt, rumble or even; `freq` 4 to 40 a second | A jolt is hard and gone in a third of its time; a rumble swells and dies; `freq` makes a steady judder. | A hit is a jolt. A big thing rolling in is a rumble. |
| `impact` | `frames` 1 to 4, `style` invert, white or black | For that many pictures (24 a second) the whole field is its negative, or one flat frame. Timed on real seconds. | The biggest hit of a move, once. Never on a light tap. |
| `freeze` (old) | `ms` | The mover and the monsters hit are held on their picture; everything else goes on. | The hit-stop of a normal hit. |
| `beat` | `sec` 0.04 to 1.2 | Everything on screen holds still for that many real seconds: bodies, things, effects. | The pause before a punchline, or just after it lands. A full hit-stop on the heaviest hit. |
| `slow` | `rate` 0.1 to 0.9, `sec` 0.1 to 1.5 | The fight's clock runs at that rate for that many real seconds. | One beat of a Capstone. Never a habit. |
| `takeover` | `bars` 0 to 0.2, `in`, `sting` (a Music Library jingle id); ended by `{do: takeover, end: true, out}` or by the move's end | The fight's panels fade and the field stands alone, with two black bars closing in at its top and bottom (951 x 648). Damage numbers stay. (On an upright phone, where the field is a band, the engine centres the field on the dark screen instead: built and checked once on 12-05, not part of the loop for now.) | Every Capstone, after its banner. A move whose set piece the panels would cover. |
| `paint` | `fx` (a painted battle effect of the Art Library: `clobber-impact`, `racket-rings`, `sizzle-wave`, `drench-splash`, `razzle-arc`, `detonation-pops`, `heal-cleanse`, `shield-ward` and the rest of data/vfx-paint.js), `on`, `h` (its size as a share of the mover's height), `dur`, `tint`, `rot`, `dx`, `dy`, `back`, `flip` | Draws the painted effect at a point, front or back layer. | In place of `rings`, `poof`, `ribbon` and `heart`, which are drawn in code. |
| `words` (old) with `style: story` | `text`, `where`, `size`, `hold`, `color` | Storybook lettering with an ink outline (the Capstone banner's), popped in, kept on screen. | In place of pixel words. |

| Rule of use | Why |
|---|---|
| Every kit step on a beat sheet has a reason. A move gets at most one `impact`, one `slow`, and a `punch` only on its payoff or its face. | Polish everywhere is noise; the payoff must be the biggest thing in the move. |
| Never a `beat` or a `slow` while the line is spoken. | Sound does not hold or slow, so the mouth would drift. The beat sheet check and `loop.py facts` refuse it. |
| `beat` and `slow` add screen seconds. The move's length on screen is its clock length plus what they add (`run.extra` in the engine, `on_screen_seconds` in the recorder's report). The beat sheet is in screen seconds and must still add up to the slot's length. | The Workbench's timeline shows clock seconds; the stopwatch does not. |
| A step at the same second as the hit fires with it, in the same frame. A `beat` meant to hold the frame after the hit shows goes 0.03 s after it. | Steps fire before the hit's number in the same moment. |
| A `punch` longer than half a second belongs inside a takeover. | The fight's panels and letter pills do not zoom with the field. |
| No family move uses `rings`, `poof`, `ribbon`, `heart` or pixel `words` from now on. Old moves keep theirs until their Vibe comes round. | Tom (12-05): "the sound effect looks amateur and probably needs custom graphic". |

## 7. The bar, the reel and Tom's notes

| Thing | Rule |
|---|---|
| What reaches Tom | Two things only: a beat sheet card per move (words), and one reel card per Vibe. Never a single move to play, a preview to place a prop, or a yes or no check. |
| When | A move goes on the reel when its last round is a PASS. A Vibe's reel card is made when all of its moves have passed, or when the rest are stopped and the card says which and why. |
| The reel | ADMIN > BATTLE LAB > SOLO > the person > "REEL: <Vibe>": a real fight against The Big One in which the person plays the Vibe's moves in order, one a turn, with sound, then hands over so any move can be played again. It is the game itself, not a film (engine/b3-lab.js, `b3LabSolo(id, vibe, true)`). |
| The reel card | Ask `play`, `where: "phone"` (his Duo, unfolded and sideways). Its text: the Vibe, the six moves in order with each one's lowest line and score from the log, any line still spoken by the computer voice, and anything that was stopped. One question: "Score each move out of 10 and say what is wrong with any under 7." |
| His notes | Every note becomes (a) a rule in Tom's eye, the same day, quoting him, and (b) a fix on that move, which goes round the loop again from the round after its last. A note that changes a design goes back to the beat sheet. |
| The proof | The loop is working when Tom's own scores on a reel are 7 or more for moves he did not curate. Each reel's scores are written in section 10. If a reel scores under 7 where the critic gave a PASS, the gap is the finding: the rule that would have caught it is added, and if two reels in a row show the gap, stop and rethink the critic (a different model, or a human-made reference reel to calibrate against). |

## 8. The postmortem's nine changes (R1 to R9), and where each landed

| # | Change | Where it is now |
|---|---|---|
| R1 | A staging preview before anything is paid | Section 4, the animatic. Built: `record.py --animatic`. |
| R2 | Stage pictures are batch jobs | The beat sheet's `things` with `made: picture` are listed in `paid`; the session starts their Art Library jobs with the batch's pictures step, so wiring never stops for art. claude/animation-studio.md section 5. |
| R3 | Design, line and face approved per move | Section 3: one beat sheet card per move, the face named on every beat, a draft line marked a draft. |
| R4 | A batch waits for its types to play | Replaced by the gate of section 4: nothing is paid for a move whose animatic has not passed, whatever its type. A new type's first move still goes through the whole loop alone before a batch holds more of it (claude/animation-studio.md section 12). |
| R5 | One session per card | Not built here (a board job change). It is card c-boardone1. |
| R6 | Game-drawn parts looked at in real time, in a real fight, sizes measured | Section 5: the recorder and `report.json`. |
| R7 | A known miss is fixed, not handed over | Section 5, last row. |
| R8 | The process file's facts | Corrected in claude/animation-studio.md (Bria $0.14 a second, run 0.45 and 0.38 s, the ledger). |
| R9 | Studio cards in order on Tom's phone | Section 3: the cards of a Vibe are numbered in their titles. The board page change (first in For you) is part of c-boardone1. |

## 9. What one session does, in order

| When | Do |
|---|---|
| A Vibe starts | Read this file and claude/animation-studio.md. `python3 tools/polish/eye.py check`. Write the six beat sheets (check each), one Tom card per move, numbered. Stop until he answers. |
| After his Go on a move | Write the draft move file. Animatic, facts, critic on the animatic lines. Fix and repeat until they pass. Start the Art Library jobs of its new stage pictures. Put its pictures and clips in the Vibe's batch (claude/animation-studio.md section 5). |
| After the batch is baked | Wire the move (claude/animation-studio.md section 13). Its own test passes. Then the critique loop, round by round, to a PASS or a STOP. |
| When the Vibe is through | One reel card. Update the ledger. |
| Always | A note from Tom goes into Tom's eye the same day. Nothing is paid without his tap. Two misses the same way is a stop. |

## 10. What is fact, and what is not proven yet

| Fact (checked by card c-polishloop1, 12-05) | How |
|---|---|
| The recorder films a real Battle Lab fight in real time | Overweight Bag Bash at 951 x 648: 5.02 s on screen against a 5.00 s move, 47 and 57 frames a second in the two fights; the film's frames carry real times and the fight's clock is read every frame. |
| It measures what the game draws | The HEAVY bag reads 1.16 of Tom's height (the move file says 1.1602). At 951 x 648 a third of it is behind the big monster's plate for 0.3 s of its tumble. |
| The kit works in the real game | `tools/polish/kit_test.py`: 25 checks (clock held and slowed, punch curve, negative frame, painted burst, storybook words kept inside what the screen shows, the takeover at 951 x 648, everything back after). |
| A move with no kit step plays exactly as before | The same test (K0) and the Move Workbench's golden record. |
| A blind critic can score a recording, and it is strict | The dry run below. |

The dry run (12-05, 951 x 648, log `claude/studio/polish/overhead_bin_bag_bash.md`). Overweight Bag Bash is one of the two moves Tom curated and likes; he passed it on previews on 12-04 and has not played it in a real fight. A fresh agent with only the packet scored its 13 lines from 5 to 7: 7 on L1 (reads at a glance), L7 (size) and L9 (in front), 5 on L2, L3, L8, L10 and L11, verdict FIX. The move was NOT changed: it is Tom's approved move.

| Finding of the critic | Checked on the frames by the session |
|---|---|
| With three small monsters the bag hits the upper Mudling (the number is over it) and then topples onto the lower one, which never reacts. | Yes (three small monsters, 1.50 and 1.77 s). |
| Tom's pushed-out palms end over Grace's face and stay there for about three seconds: in the real fight formation she stands where his hands reach. The bench preview stands the family differently, so no preview showed it. | Yes (both fights, 1.00 to 4.35 s). |
| About 1.3 s near the end in which nothing on screen changes (the bag has faded by 2.25 s, Tom holds the pose to 4.35 s). | Yes (the frames from 3.00 to 4.50 s are one picture). |
| The bag is not seen falling in or lying on the monster (it is there at 0.48 s, half faded at 1.97 s); the hit's own burst is small squares drawn in code (the engine's default hit flash, not this move's); the mouth holds one open shape through the hold; the smug face does not change at the hit. | Not checked one by one. |

**The reference (c-polishloop2, build polishloop2a, 12-05 12:14, 951 x 648, log `claude/studio/polish/lounge_pass_flex.md`).** Reserve Card Flex is the one move Tom has played on his phone and called awesome (12-04 17:18, t-reservecardplay: "it looks awesome! im finally very happy with a result"). It was recorded as it is in the game today, both fights, and a fresh critic scored it from the packet with no beat sheet (none exists for it). The move was NOT changed.

| Line | L1 | L2 | L3 | L4 | L5 | L6 | L7 | L8 | L9 | L10 | L11 | L12 | L13 | Lowest |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Overweight Bag Bash, dry run (Tom curated it, not played in a fight) | 7 | 5 | 5 | 6 | 6 | 6 | 7 | 5 | 7 | 5 | 5 | 6 | 6 | 5 |
| Reserve Card Flex, reference (Tom played it and called it awesome) | 5 | 4 | 5 | 2 | 6 | 6 | 2 | 6 | 6 | 3 | 2 | 4 | 4 | 2 |

**Tom's favourite scores under 7: on every line, lowest 2.** By the rule above, the bar of 7 is not moved; it is read against this reference, and every card written from here says so: a move that reaches 7 on every line is scored well above the move Tom called awesome, and his reel decides whether the critic is right. Three facts make the reference weaker than it looks, and are part of the reading:

| Fact | What it means for the reference |
|---|---|
| The version recorded is not the one Tom called awesome. Three builds changed it after his word and none was seen on a phone: reservecard2 (run 0.55 and 0.50 s), reservecard3 (the line became "Do you take AmEx?") and reservecard4 (run 0.45 and 0.38 s; the line moved to the card-up pose, and the mouth-still part left the timeline, so his mouth does not move while he says it, docs/CHANGES.md reservecard4). | The critic's 2 on L4 (the mouth closed in every frame) is about a fault made after Tom's word, and it is real. |
| Tom judged it on his phone with sound and in motion; the critic judges silent frames. | Timing and the joke (L2, L3) may read better with his voice than on a strip. |
| The critic named things Tom has also named on other moves: code-drawn effects and pixel words (E12, L11 at 2), a prop too small to read (E04, L7 at 2: the card is about a tenth of his height), words hidden behind the turn bar (L10 at 3). | On those lines the critic agrees with Tom's own rules, so a low score there is not strictness. |

What it means, plainly: the critic scored a move Tom likes under the bar. Either it is stricter than Tom, or the real fight shows faults he has not seen yet, or both. That is the first open question below, and only his reel answers it. The first three findings go on the reel card as questions for him.

**The first four through the loop (c-polishloop2, build polishloop2, 12-05, 951 x 648).** Tom said Go on all four sheets (14:39 to 14:48, no notes). Only free changes were made (the move files, the kit steps, layers, sizes, seconds); nothing was paid. Each move: a draft played as an animatic and scored by a fresh critic on the staging lines, one free change, again; the staging made real in data/moves; one round of the critique loop on every line. All four STOPPED (logs in `claude/studio/polish/`).

| Move | Animatic 1, lowest | Animatic 2, lowest | Round 1 lowest lines | Verdict | What has to change (not free) |
|---|---|---|---|---|---|
| Baggage Blockade | 4 (L2, L3, L8) | 3 (L3, L8) | L4 2, L5 2, L6 3, L8 3 | STOP | The shrug pictures and clip and the smug face pictures (the body and mouth are a stand-in: he stands in his idle and his mouth never moves); the red suitcase made again (the HEAVY roller stands in); the counter's bag must leave at 0.35 s and land on the impact, which needs a timed `then` in the engine (its steps all fire at once today); his spot covers Grace in this formation. |
| Suite Door Slide | 3 (L8) | 3 (L8) | L8 3, L10 3 | STOP | Hotel doors and the DO NOT DISTURB hanger as pictures (the grey panel reads as cabinets); the monster cannot be moved by a support move (no target), so the nose bump cannot be staged; the redirect's door can only appear after the hit (the intercept beat is the hit), so the later moment needs the doors standing for the two turns, which the approved sheet contradicts (decision for Tom). |
| Flight Canceled | 4 (L8) | 5 (L8) | L8 4 | STOP | His body does nothing on the boom (the talk hold is one crossed-arms picture pair): a lean-to-the-microphone picture pair from "Enjoy the terminal"; the podium a little taller so the microphone is at his mouth (free, next round). Best of the four: L1, L4, L6, L7, L9, L10 at 7 or more. |
| Million-Miler Transfer | 4 (L8, L9, L10) | 5 (L2, L3, L7, L10) | L11 3, L12 3, L14 4 | STOP | The beat it is named for (he gets out of the car) needs the open door as its own picture, drawn in front of him while he slides out; the skid dust cloud; the front-view car repainted to match the side view; the impact frame shows the monster as a flat cream silhouette (an engine look to fix); his exit at 0 s is a vanish, not a walk off. |

Findings for the process, plainly:

| Finding | What it means |
|---|---|
| The stop-loss counts every line under the bar, also the ones the round did not touch. With one change a round and five or more lines under the bar, a move stops at its second round whatever is fixed. | Either a round may make one change per line under the bar, or the stop-loss counts only the line that was changed. Tom's reel decides whether the critic is right before the rule changes (section 7). |
| Two critics in a row asked for opposite fixes to the same thing (Flight Canceled's rings: travel to the monster, then all on one frame). | A pendulum: by the stop-loss the session stopped rather than swing. |
| The critic reads faults the move file cannot fix as staging faults: a body that holds one pose, a face that does not change, a picture in another style. | Most of what is left on these four is pictures and clips, priced on one card for the Vibe. |
| The recorder now films the later moment (`--later`) and found two engine limits: a `then` fires all its steps at once, and the intercept beat is the hit itself. | Both are engine cards, not move-file fixes. |

**Tom's reel notes made free, round 2 of each move (c-polishloop3, build polishloop3a, 12-05, 951 x 648).** Every free fix of his notes of 16:37 (rules E35 to E48), then one critique round each with a fresh critic. The recorder now plays the reel's loadout (rule E48). All six STOPPED on the stop-loss: most lines under the bar are pictures and clips (batch 2, card t-polish3-pics).

| Move | Round 1 lowest | Round 2 lowest | Lines that gained | What stopped it |
|---|---|---|---|---|
| Reserve Card Flex | 2 (L4, L7, L11) | 2 (L7) | L4 2 to 5, L10 3 to 6, L11 2 to 6 | The card is a tenth of his height (Tom's design; not changed without his word). |
| Baggage Blockade | 2 (L4, L5) | 2 (L4, L5, L6) | the bags draw now | The shrug and smug pictures and clip (batch 2). |
| Overweight Bag Bash | 5 (dry run) | 3 (L8, L9) | none | Its last second is still now that the arms come down earlier; the square burst at the hit; the bag over Grace in the real formation. |
| Suite Door Slide | 3 (L8, L10) | 3 (L8, L10) | none | The doors read as cabinets, the right door stands at the screen's edge, the hanger is a picture (batch 2). |
| Flight Canceled | 4 (L8) | 4 (L3, L8) | none | The rings start beside the microphone, everything clears at once at the end; the microphone pose and desk (batch 2). |
| Million Miler Perk | 3 (L11, L12) | 4 (L11, L12) | L11, L12 3 to 4, L14 4 to 5 | The car is a still and he is not seen getting out (batch 2). |

What his notes showed about the critic, plainly: three of his notes were faults the critic had also named (the code-drawn ball, the square burst, the mouth), and one was a fault no critic could see (the bags never drew in the reel because of a Fork), now caught by recording with the reel's loadout. The critic cannot hear: the loudspeaker sound and the voice-over are judged only by Tom.

**Batch 2's pictures wired, round 3 of four moves (c-polishloop4, builds polishloop4a, polishloop4b, polishloop4, 12-05, 951 x 648).** 14 pictures checked by a fresh critic (12 pass at 7 to 9; the folded staircase and Tom getting out of the car failed at 2: the first made free, the second made again and scored 8). The stage pictures that need no clip were wired, each move recorded and scored by a fresh critic. All four STOPPED: what is left is mostly the body clips (t-polish4-clips) and their cut-outs.

| Move | Round 2 lowest | Round 3 lowest | Lines that gained (round 2 to 3) | What stopped it |
|---|---|---|---|---|
| Baggage Blockade | 2 | 2 (L4, L6) | L11 and the counter's code ball and squares gone (spark false on the counter, its thump timed to the landing) | The shrug clip and the mouth pairs (cut out on c-polishloop5's card). His spot covers Grace. |
| Overweight Bag Bash | 3 | 4 (L8, L9) | L11 and L13 (the painted burst in place of the squares) | The bag lands in front of Grace in the real formation; the last two seconds are his idle. |
| Suite Door Slide | 3 | 4 (L12) | L11 (hotel doors, the painted hanger) | The joins of the batch 1 body clips (one-frame door close, the arm-across pose replayed at the end). |
| Flight Canceled | 4 | 4 (L3, L6, L8, L11) | none | The desk floated (its cut-out had an empty band: cropped and resized after the round, not yet scored) and reads as a plain grey box; crossed arms until the microphone clip. |

Findings, plainly: a flood key that reads the corner colour (`flatkey`) can leave a faint band of near-background pixels, which makes the baked box taller than the thing (the desk drew a fifth of Tom's height above the ground, the hanger smaller than meant): crop a studio picture to its solid pixels before `bake_stage.py`. The board priced a studio card's step from the jobs made on that card only, so a second card of a batch showed every job again (fixed in polishloop4b).

**Batch 2's clips checked and wired, one more round each (c-polishloop5, builds polishloop5a and polishloop5b, 12-05, 951 x 648).** A fresh critic scored the six clips on one contact sheet: the shrug and the staircase pass (7); the microphone (4), the car arriving (4), the door (5) and Tom getting out (6) each missed on one thing their first or last picture caused (a microphone from nothing, two car styles, a bronze door, an empty seat), fixed by three pictures and a free repaint on t-polish5-fix. The car (clips 17, 18, 20 on one canvas) and the staircase (clip 19) are wired as object clips (new: a roll plays a baked object clip through its keys' `ms`); Tom's own clip takes over from the car's Tom behind a flash, at nearly his own size. Recorded one move at a time (two recordings at once crashed the page).

| Move | Last round before | This round, lowest | Lines that gained | Verdict and what is left |
|---|---|---|---|---|
| Million Miler Perk | r2: 4 (L11, L12) | r3: 4 (L3, L11) | L1 6 to 7, L5, L6 to 7, L7 to 8, L13 to 7 | STOP (L2, L3, L8, L11 no gain). The remade car clips drop into the same keys; the impact frame leaves the monster a flat cream silhouette (an engine look); Tom stands still half a second before the line. |
| Overweight Bag Bash | r3: 4 (L8, L9) | r4: 5 (L8) | L9 4 to 7, L8 4 to 5, L1, L3, L11 | STOP at round 4. He steps clear of Grace and the bag lies on the monster to 3.65 s; left: the bag topples onto the lower row in the trio fight and drifts as it fades. |
| Suite Door Slide | r3: 4 (L12) | r4: 4 (L2) | L12 4 to 5 | STOP at round 4. The open right door is behind Tom, the doors close over 0.17 s; left: the monster never reacts (a support move cannot move it), the later door covers Tom's face, the end pose snaps (batch 1 clips). |
| Baggage Blockade, Flight Canceled | r3 | not recorded | | Their free fixes are made (his spot clear of Grace, the counter's smug mouth; the rings start on the boom). Their round 4 waits for the shrug cut-out and the remade microphone clip (t-polish5-fix, then one clips card). |

| Not proven yet | Who answers it |
|---|---|
| That a critic's 7 is Tom's 7 | The reference is done (above): the critic put Tom's favourite at 2 to 6, so the bar is read against it and every card says so; the bar is not moved. What answers it now is his first reel (section 7, last row). |
| That an animatic's score predicts the finished move's | The first four (above): round 1 kept the animatic's staging scores within a point on three of the four; the lines that fell were pictures and clips the animatic does not score. Not proven for a move with its pictures made. |
| How many rounds a weak move needs | Not answered by the first four: each stopped at round 1 on the stop-loss (above), with its paid pictures and clips still missing. |
| The takeover on Tom's real Duo (its safe areas, the fold) | His first Capstone on a reel. |

## 11. Change log

- 2026-12-06, polishloop7a (c-polishloop7): Tom's third Vibe, Star Baker, starts by section 9. Six beat sheets written in the shape of Tom's Gamer Geek rewrites (claude/studio/sheet-lessons.md: action first, the line after the hit, real bright props held at the chest and brought out from behind his back, every body movement a clip by E53, never smug), each FAILS: []. Every line is a draft. Six numbered decide cards t-polish7-1 to t-polish7-6; the ledger rows change to sheet only on his Go. Pictures and clips for the Vibe estimated at about $6.21; nothing was paid and no game file changed.

- 2026-12-05, polishloop6a (c-polishloop6): Tom's second Vibe, Gamer Geek, starts by section 9. Six beat sheets written from battle spec v12.1 section 4.1 and the live rules (claude/studio/beats/controller_toss, cartridge_blow, strategy_guide_bookmark, four_player_couch_co_op, winged_shell_lock_on with its counter Unpaused, konami_code), each FAILS: []. One look for the Vibe: every prop Tom holds is comically oversized, about half his height (rule E04). Every line is a draft for Tom to word. Six numbered decide cards t-polish6-1 to t-polish6-6; the ledger rows change to sheet only on his Go. Pictures and clips for the Vibe estimated at about $7.29; nothing was paid and no game file changed.

- 2026-12-05 21:17, polishloop5c (c-polishloop5): Tom's notes after playing polishloop5b: E50 (the old suite doors back, the hanger kept), E51 (no step forward for Bag Bash and Blockade), E52 (Flight Canceled is the sound waves, no stamp); his words added to E30 (the car hand-off jump), E42 (still crossed arms) and E44 (the waves' timing).

- 2026-12-05, polishloop5 (c-polishloop5): batch 2's clips checked by a fresh critic (2 pass, 4 remade from new pictures on t-polish5-fix); the car and staircase wired as object clips (a roll's keys may carry `ms`, `flip`; anchor `foes_floor`; bake_stage `magentaholes`); a counter's answer may carry `lipsync` (Baggage Blockade's smug pair); one more round on Million Miler Perk, Overweight Bag Bash and Suite Door Slide, all STOPPED (section 10).

- 2026-12-05, polishloop4 (c-polishloop4): batch 2's pictures checked and the stage pictures wired (hotel doors and hanger, gate agent desk, rubber stamp, red suitcase); a staged counter may draw its own thump (`spark: false` on a lasting `then`, `after` on its `also` steps); a picture job may name its aspect; `tools/clip-bake/studio_fit.py` fits and region-pastes a studio picture; round 3 of four moves, all STOPPED (section 10). The clips are on t-polish4-clips.

- 2026-12-05 18:26, polishfix1 (c-polishfix1): Tom took back his doors note (E40 rewritten: the doors show on the move and fade in on a hit, never for the whole status; the `on: "owner"` option is purged), asked for a natural bag pile (E49) and the arms down a second after the push (E41). `lipsync.trim` lets a lip-sync part end before its line does.

- 2026-12-05, polishloop3a (c-polishloop3): Tom's reel notes made free on all six moves and one more critique round each, all STOPPED (section 10). New in the kit and engine: `words` style `pill` (rule E35), `timing.approach` `slide` (E37), the mover layer (`front: "mover"` on a roll, `layer: "mover"` on a lasting thing, E39), a lasting thing `on: "owner"` (E40), lasting things that match their status's Fork ids (E48), a voice played through a device (engine/speech.js `VOICE_FX`, E43), the Capstone banner in the turn label's look with a voice-over (E46). The recorder plays the reel's loadout. Batch 2's pictures are on t-polish3-pics.

- 2026-12-05 16:37, Tom's first reel (Frequent Flier, card t-polish2-reel): notes on all six moves, no scores out of 10. Written into Tom's eye as E35 to E48 (E15 and E12 got his new words). The one fact his reel showed that no critic saw: the bags of Baggage Blockade never appear in the reel, because a Fork renames its status (zone_one_fa) and the recorder's Battle Lab fight has no Forks (rule E48, from Claude). The work is card c-polishloop3.

- 2026-12-05, polishloop2 (c-polishloop2, Part B): the four Frequent Fliers through the animatic and one critique round each, all STOPPED (section 10); the staging of all four made real in data/moves (free changes only); `record.py --later` films a counter or a redirect; `loop.py packet/score --animatic`; the critique loop's round 1 follows the animatic for the stop-loss; rule E34 (Tom 12-05 14:36: each thing lands on its word, the biggest on the punch word, under an understated gesture). Nothing was paid.

- 2026-12-05, polishloop2s (c-polishloop2): Tom's Change it on Baggage Blockade (14:36): the gate agent is replaced by an overpacking joke (I may have overpacked., a bag on each word, the biggest on overpacked; a sheepish shrug instead of the palm; the counter says See? This is why I pack extra.). The wall, the counter and its impact are unchanged. A later moment may now carry a spoken line and then runs 3.5 s at most. His note was lost because the board saved a choice named "my note says how" before he could type it: the board page now asks for the note first.

- 2026-12-05, polishloop2r (c-polishloop2): counters and redirects. Tom (14:22): "im a bit confused about blockade and if it has a counter. ive noticed in the past that you forget to consider counter animations". The beat sheet now has `later` (section 3), required when the game's files show a counter or a redirect; Baggage Blockade's bag thrown back and Suite Door Slide's doors taking the hit are timed on their sheets and cards; rule E33 in Tom's eye. Seven family moves have a counter today (Tom's Baggage Blockade and Hold On, It's Paused!; Grace's Bedazzle Gun Glue Trap; Rose's Backup Lamby Bait and Switch; Deedee's Wet Floor Hazard; Boppy's Nobody Gets Past Me! and It's Nothing, It's Fine Chomp); the check catches each when its Vibe is written.

- 2026-12-05, polishloop2a (c-polishloop2): the reference. Reserve Card Flex recorded at 951 x 648 and scored by a fresh critic: 2 to 6, lowest 2 on L4, L7 and L11 (section 10). The bar stays 7 and is read against it. Beat sheets of the four weak moves written from their round 1 recordings (`claude/studio/beats/`).
- 2026-12-05, polishloop1, scope (Tom 11:36, build board-polishduo): one screen size, 951 x 648. The recorder's default, the tests, the checklist's lines L5, L7 and L10 and rules E11, E20 and E28, and the dry run were all changed to it before this was first pushed.
- 2026-12-05, polishloop1 (c-polishloop1): first version. Built: Tom's eye (32 rules from his notes of 12-01 to 12-05 and the postmortem), the beat sheet and its check, the recorder with the animatic mode, the facts, packet and score tools, the polish kit in the engine with its test, the Solo reel. Dry run of the loop on Overweight Bag Bash: the critic scored it 5 to 7 (section 10); the move was not changed. Nothing was paid.
