// Painted battle effects for the Art Library (tab Props, group "Battle effects"). Required by make-prompts.js.
// vfxpaint1 (Tom 2026-11-28: "why do the sfx on moves look so bad"): the 37 library effects of engine/vfx-library.js are drawn by code and read as clip art on the painted
// battle. Plan: claude/vfxpaint-plan.md. This file holds ONLY the three proof effects (clobber impact, drench splash, the Porsche set piece), four pictures in all;
// the other 34 are added after Tom has judged these three in a real fight.
// How the pictures are made (the plan's section 3):
//   - An elemental effect is a sheet of 8 frames (4 columns by 2 rows of equal square cells) painted as LIGHT on flat pure black. The bake turns black into transparency
//     (the colour is divided by the brightest channel), so the glow keeps its soft falloff and nothing is keyed out with a fringe. Anything dark on black would vanish,
//     so these prompts keep every part bright.
//   - An opaque object (the car) is painted on flat magenta like every other prop, and keyed by the bake.
//   - Nothing says left or right (Amy's sheets learned that the generator mixes them up): the bake turns the car and the beam to face the way the game needs.
//   - The ground shadow is made by the bake from the painted footprint, never by the generator (a shadow painted on a flat key leaves a dirty edge).
//   - No brand name, badge or lettering on the car.
// One generic prompt per picture, nothing to fill in. Run directly (node tools/art-library/vfxpaint-prompts.js) to add or refresh only these entries in data/art-prompts.json:
// approved status, versions and rejects are kept, and an approved prompt is never reworded.
const STYLE_REF = 'bgs/hd/01-pond-town.webp';

const STYLE = `ATTACHED IMAGE
1) A battle painting from "The Adventures of Tom", a family role-playing game. Match its painting exactly: hand painted realistic storybook look, smooth soft shading, fine visible brush texture, rich natural color, warm golden light from the upper left. Not pixel art, not 16-bit. Do not copy any tree, building, water, sky or ground from it. Only its painting style is wanted.`;

const SHEET_RULES = `RULES
- One image, a grid of 4 columns by 2 rows of equal square cells, in reading order, row by row. The whole image background, including the space between the cells, is flat pure black #000000. No grid lines, no cell borders, no numbers, no labels.
- Every frame is centered in its cell on the same center point and seen straight on from the front. Nothing touches a cell edge.
- The effect is made of light. Every part of it is bright, with a hot bright center and rich color falling off softly to pure black at the edges, with painterly brush texture inside the glow. Dark or grey areas are not wanted anywhere, they would disappear.
- Round and organic shapes, not a pointed comic star, not a flat cartoon sticker, no thick outline, no hard black border.
- No people, no characters, no objects, no ground, no floor, no sky, no scenery, no shadow, no text.
- Family friendly for children aged 6 and up.`;

const CLOBBER = `IMAGE REQUEST: ONE SHEET OF ANIMATION FRAMES. Return exactly one image, nothing else. Generate it now. Do not make a plan, a diagram or a scene.

${STYLE}

PAINT THIS EFFECT
A heavy physical blow landing, a shockwave burst, painted as eight frames of one half-second animation.
Frame 1: a tiny hot white-yellow flash point, no ring yet.
Frame 2: the flash grows into a bright white core, with a thin amber shock ring just starting to spread.
Frame 3: the strongest frame. A blazing white-gold core, a wide round amber-orange shockwave ring with a bright edge, fine streaks of light radiating outward, and a scatter of small bright sparks and chips of light thrown out. It fills about 70 percent of the cell.
Frame 4: the ring is wider and thinner, the core has cooled to gold, the sparks are further out with short light trails.
Frame 5: the ring is large and faint, the core is a soft amber glow, a few loose sparks drift outward.
Frame 6: only a ghost of the ring, a dim orange glow in the middle, a few slow sparks.
Frame 7: a faint warm glow and a handful of fading embers.
Frame 8: almost nothing, three or four tiny dying embers.

${SHEET_RULES}
- Warm white, gold and orange only. No blue and no green.`;

const DRENCH = `IMAGE REQUEST: ONE SHEET OF ANIMATION FRAMES. Return exactly one image, nothing else. Generate it now. Do not make a plan, a diagram or a scene.

${STYLE}

PAINT THIS EFFECT
A splash of water thrown at a target, a spray of glossy droplets and mist, painted as eight frames of one half-second animation. The water is pale and bright, near white with a cool blue tint, so the game can tint it another color later.
Frame 1: a small bright burst of water leaving the center, a few droplets.
Frame 2: a fan of water spraying outward and upward, a bright rim of light on its edge, glossy round droplets flying.
Frame 3: the strongest frame. A wide crown-shaped splash, sheets of pale translucent water with bright white highlights and foam, many glossy droplets of different sizes, a light mist around them. It fills about 70 percent of the cell.
Frame 4: the crown collapses outward, droplets arc up and out.
Frame 5: droplets arc downward, a thin veil of mist.
Frame 6: droplets falling, and a thin flat ring of ripples starts to spread along the bottom of the cell.
Frame 7: the last drops fall, the ripple ring is wider and fainter.
Frame 8: a few last drops and a faint ripple ring.

${SHEET_RULES}
- Pale cool blue and white only, every part of the water bright, with sharp glassy highlights. No dark blue and no grey.`;

const CAR = `IMAGE REQUEST: ONE SINGLE OBJECT. Return exactly one image, nothing else. Generate it now. Do not make a plan, a sheet, a diagram or a scene.

${STYLE}

PAINT THIS ONE OBJECT
A sleek black luxury SUV with sports-car styling and a sloping roofline, seen from the side in a slight three-quarter view, with both visible wheels on one flat ground line. Glossy black paint with soft warm highlights on the roof and hood edge, dark tinted windows with nobody inside, silver window trim, large dark alloy wheels with silver spokes, bright cool-white LED headlights switched on with a small bright glare at each lamp, and red tail lights. A light dusting of road dust on the lower doors and tires, as if it just skidded in fast. No logo, no badge, no lettering, no license plate text anywhere.

RULES
- The game draws this car sliding across the battle screen on top of the painting, so it must look like it belongs in that painted world: same painting style, same lighting, same level of detail as the attached painting.
- Centered, complete, fully inside the picture with a clear margin, crisp clean edges. The car fills about 85 percent of the picture width.
- Background: one flat solid color, pure magenta #FF00FF. No magenta, pink or purple anywhere in the car, its glass or its reflections.
- No ground, no road, no shadow, no people, no driver, no scenery, no text.
- Family friendly for children aged 6 and up.`;

const LIGHT = `IMAGE REQUEST: ONE SHEET OF ANIMATION FRAMES. Return exactly one image, nothing else. Generate it now. Do not make a plan, a diagram or a scene.

${STYLE}

PAINT THIS EFFECT
The glow and dust that go with a fast car, painted as eight separate pictures, one per cell.
Cell 1: a wide cone of cool white LED headlight beam lying flat and horizontal, very bright and narrow at one end, widening and fading softly to nothing at the other end.
Cell 2: the same beam a little brighter, with a faint shimmer inside it.
Cell 3: a soft bright white-blue glare with four long thin rays, like light flaring off a lamp.
Cells 4 to 8: five frames of one burst of fine pale road dust and thin swirling rings of air wash thrown up by a tire, growing and then thinning out. Cell 4: a small tight puff. Cell 5: a larger swirl with one thin loose ring. Cell 6: the biggest, a wide soft swirl with two thin rings. Cell 7: thinner and more broken. Cell 8: almost gone, a few drifting specks.

${SHEET_RULES}
- The beam and glare are cool white with a touch of blue. The dust is pale warm cream, light and bright, never dark smoke.`;

const entries = [
  { id: 'prop-vfx-clobber-impact', tab: 'Props', title: 'Battle effect: clobber impact (8 frames of glow on black, proof 1 of 3)', ar: '2:1', refs: [STYLE_REF], prompt: CLOBBER },
  { id: 'prop-vfx-drench-splash', tab: 'Props', title: 'Battle effect: drench splash (8 frames of water on black, proof 2 of 3)', ar: '2:1', refs: [STYLE_REF], prompt: DRENCH },
  { id: 'prop-vfx-porsche-car', tab: 'Props', title: 'Battle effect: the black SUV set piece, the car (proof 3 of 3, picture 1 of 2)', ar: '3:2', refs: [STYLE_REF], prompt: CAR },
  { id: 'prop-vfx-porsche-light', tab: 'Props', title: 'Battle effect: the black SUV set piece, beam, glare and dust (proof 3 of 3, picture 2 of 2)', ar: '2:1', refs: [STYLE_REF], prompt: LIGHT },
];
for (const e of entries) e.group = 'Battle effects';

if (require.main === module) {
  const fs = require('fs');
  const out = 'data/art-prompts.json', doc = JSON.parse(fs.readFileSync(out, 'utf8'));
  const changed = [];
  for (const e of entries) {
    const i = doc.entries.findIndex(x => x.id === e.id), old = i >= 0 ? doc.entries[i] : null;
    const n = { status: old ? old.status : 'draft', versions: old ? old.versions || [] : [], rejects: old ? old.rejects || [] : [], ...e };
    if (old) {
      if (old.prompt && old.prompt.trim() === n.prompt.trim()) n.prompt = old.prompt;
      else if (old.status === 'approved') { n.prompt = old.prompt; changed.push(e.id + ' (approved: prompt kept)'); }   // an approved prompt is never reworded
      else { n.promptRev = (old.promptRev || 0) + 1; if (old.status === 'rejected') n.status = 'draft'; changed.push(e.id + ' (prompt changed)'); }
      doc.entries[i] = n; continue;
    }
    let j = doc.entries.map(x => x.id.startsWith('prop-vfx-')).lastIndexOf(true);
    if (j < 0) j = doc.entries.map(x => x.id.startsWith('prop-gate-')).lastIndexOf(true);
    doc.entries.splice(j >= 0 ? j + 1 : doc.entries.length, 0, n); changed.push(e.id + ' (new)');
  }
  fs.writeFileSync(out, JSON.stringify(doc, null, 1) + '\n');
  console.log('battle effect entries in', out + ':', entries.length, changed.length ? '\n  ' + changed.join('\n  ') : '(no prompt changes)');
}
module.exports = { entries };
