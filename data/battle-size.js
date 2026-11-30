'use strict';
// data/battle-size.js — One place that sets how big each party member is drawn in battle. Loaded after data/deedee-hires-battle.js. data/tnb-hires-battle.js and data/amy-hires-battle.js load later and read BATTLE_SIZE themselves.
// The number multiplies the sprite's own scale (and its KO sprite), so every pose, hand point and effect that reads sp.scale follows.
// (Boppy is painted since 2026-10-29: data/boppy-hires-battle.js loads after boppy-poses.js and reads BATTLE_SIZE.boppy itself; painted idle is 62 rows like the pixel rig, so .97 (x2) gives about 120 px.)
// 2026-11-01 (Tom): every adult's face (hairline to chin) is Justin's 49 px and figure heights follow real heights at Justin's 6'4" = 153 px:
// Tom 5'11" 143, TNB 5'10" 141, Boppy 5'7" 135, Amy and Deedee 5'5" 131. Heads were enlarged in the bakes (BATTLE_HEAD_RATIO / TARGET_BT).
// kidsize1 (Tom 2026-11-29: "In battle, why does Grace look so much larger than Rose?" ... "Fix it"): Grace and Rose follow real heights too
// (data/heights.json), measured on the standing figure of each idle video against Tom's: Tom 99 rows x 1.43 = 142 px for 71 in, so
// Grace 50 in = 100 px (90 rows x 1.108) and Rose 40 in = 80 px (83 rows x .961). Before: Grace 126 px, Rose 95 px. tools/battle_height_test.py
// kidsize2 (Tom 2026-11-29: "Fix the rest of the characters so their heights are correct in battle"): everyone else to the same 2 px per inch,
// measured on what the new battle draws (the idle video, or the painted idle for Justin, Olivia and Nara, who have no idle video yet):
// Amy and Deedee 65 in 130 px, Boppy 67 in 134, TNB 70 in 140, Justin 76 in 152, Olivia 68 in 136, Nara 42 in 84 (was 97; her splash size stays NARA_SIZE).
// Justin, Olivia and Nara read their number here (data/justin-battle-use.js, data/olivia-battle-use.js, data/nara-hires-use.js).
// tools/battle_height_test.py fails if any battle member drifts more than 2% from real height (--browser measures the painted three).
const BATTLE_SIZE={tom:1.43,grace:1.108,rose:.961,deedee:1.306,amy:1.303,boppy:.997,justin:.815,olivia:.642,nara:.992,tnb:(typeof TNB_HIRES!=='undefined'&&TNB_OW.hires)?1.396:1};
for(const id in BATTLE_SIZE) {
  const k=BATTLE_SIZE[id];
  if(BATTLE_SPRITES[id]) BATTLE_SPRITES[id].scale*=k;
  if(typeof KO_SPRITES!=='undefined'&&KO_SPRITES[id]) KO_SPRITES[id].scale*=k;
}
