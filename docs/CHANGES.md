## guideseed1b (2026-11-28): the new seed per take now reaches the video service

Part of guideseed1, card c-guideseed. Fact: the guideseed1 push (made by an automatic session, its test not run) set `job['seed']`, a field nothing reads; the service takes the seed from `job['input']['seed']`, which stayed 81, so a new take would still have been the same performance. Fixed before any take was made: `take_seed` in `tools/guidegen/worker.py` sets `job['input']['seed']` to the recipe's seed plus n - 1 (take 1 keeps 81, Tom's next idle take 7 sends 87); the unused line is removed. Nothing was spent.
- Why it matters (measured): takes 2 to 6 of Tom's idle were one performance five times (breath starts at video frame 19 to 27, peaks at 1.06 to 1.14 percent, the same nod, the blink near frame 75). Take 6 has no blink; takes 2, 3 and 5 blink only while the face has dropped 1.38 percent (a nod). No blink was painted or pasted.
- Tests run: `python3 -I tools/guidegen/worker_test.py` (all passed), `purge_test.py`, smoke. `claude/idle-history.md` has rows 6 and 7 and fact 5.

