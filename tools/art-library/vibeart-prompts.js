// Vibe icons for the Art Library (tab Props, group "Vibe icons"). Required by make-prompts.js. (deckfit2, 2026-12-01)
// Tom (12-01): "we need to create icons in the art library for every single vibe for every single character, so they can replace the stars that currently sit above the vibe
// name". One picture per Vibe (30: ten family members, three Vibes each), one object on flat magenta, the way the solo item pictures are made (one object alone in its picture
// was the method that worked for the item pictures that missed on sheets). Approval bakes it into art/ui/vibes/<vibe id>.webp with tools/sprite-bake/bake_item_sheet.py
// --set=vibe, which rewrites data/vibe-art.js; the battle list's crest (engine/b3-book.js blVibeArt) then shows it in place of the star.
// The icon sits in a crest about 40 pixels wide, so each note is one bold object that reads at that size and says what the Vibe is about (its name and its moves).
// Run directly (node tools/art-library/vibeart-prompts.js) to add or refresh only these entries in data/art-prompts.json: approved status, versions and rejects are kept
// and an approved prompt is never reworded.
const REF_KEY = 'art/grands.webp';   // the installed painting the item and prop pictures take their painting style from

// [vibe id, member, Vibe name, the one object to paint]
const VIBES = [
  ['tom_flier', 'Tom', 'Frequent Flier', 'A small silver passenger jet seen from the side, nose tilted up as it climbs, with a little puff of cloud under one wing.'],
  ['tom_gamer', 'Tom', 'Gamer Geek', 'A chunky video game controller with a plus-shaped direction pad and four round colored buttons, plain shell with no logo.'],
  ['tom_baker', 'Tom', 'Star Baker', 'A round golden sourdough loaf with a deep scored cut across its crust and a dusting of flour on top.'],
  ['grace_squishy', 'Grace', 'Squishy Collector', 'A soft squishy toy shaped like a plump white soup dumpling with pleated top folds and a small happy face.'],
  ['grace_craft', 'Grace', 'Craft Artist', 'An artist\'s wooden paint palette with bright dabs of paint, a paintbrush resting across it, and a few rhinestones sparkling on its edge.'],
  ['grace_stage', 'Grace', 'Stage Performer', 'A pair of pink ballet slippers tied together by their long satin ribbons.'],
  ['rose_sugar', 'Rose', 'Candy Crusher', 'A big round lollipop with a rainbow swirl on a white stick.'],
  ['rose_cozy', 'Rose', 'Lamby Lover', 'A fluffy white toy lamb with a pink bow around its neck and a sweet sleepy face.'],
  ['rose_prank', 'Rose', 'Prankster', 'A pink whoopee cushion, puffed up and round, with its little nozzle at the front.'],
  ['amy_fitness', 'Amy', 'Fitness Queen', 'A teal kettlebell with a bright pink sweatband looped over its handle.'],
  ['amy_classroom', 'Amy', 'Classroom Boss', 'A shiny red apple sitting on top of a closed blue school binder with a gold star sticker on its cover.'],
  ['amy_super', 'Amy', 'SuperMom', 'A tall plastic cup of iced coffee with a straw and a small red cape tied around it like a superhero.'],
  ['justin_basement', 'Justin', 'Basement Boss', 'A claw hammer standing on its head on top of a plain red metal toolbox.'],
  ['justin_wire', 'Justin', 'Live Wire', 'A coil of copper electrical wire with a bright yellow lightning bolt crackling out of its end.'],
  ['justin_ref', 'Justin', 'Armchair Ref', 'A bright yellow referee penalty flag in mid-air, its fabric flapping, with a small weight knotted in one corner.'],
  ['deedee_neat', 'Deedee', 'Neat Freak', 'A spray bottle of blue glass cleaner with a white trigger, plain label, and a few sparkles beside the nozzle.'],
  ['deedee_nurse', 'Deedee', 'Registered Nut', 'A white nurse\'s cap with a small red heart on the front.'],
  ['deedee_cook', 'Deedee', 'Home Cook', 'A wooden spoon resting across the top of a warm golden apple muffin.'],
  ['boppy_dep', 'Boppy', 'The Dep', 'A heavy iron ring holding a bunch of big old brass keys.'],
  ['boppy_pepper', 'Boppy', 'Pepper Boss', 'A shiny red hot chili pepper with a green stem and a small flame curling off its tip.'],
  ['boppy_angler', 'Boppy', 'Boat Angler', 'A fishing rod with a reel, its line hanging down to a round red and white bobber.'],
  ['tnb_potter', 'TNB', 'Ceramicist', 'A handmade speckled clay vase with a thick blue glaze dripping down from its rim.'],
  ['tnb_boarder', 'TNB', 'Longboarder', 'A wooden longboard seen at a tilt from above, with bright orange wheels and a plain deck with no logo.'],
  ['tnb_scream', 'TNB', 'Scream King', 'A red and white striped popcorn bucket with popcorn bursting up out of it as if startled.'],
  ['nara_pup', 'Nara', 'Attached Pup', 'A red dog leash curled into the shape of a heart, its clip at the bottom.'],
  ['nara_guard', 'Nara', 'Guard Dog', 'A yellow rubber chicken dog toy with a knotted tug rope tied to its feet.'],
  ['nara_princess', 'Nara', 'Picky Princess', 'A small gold crown with pink gems resting on top of a white dog bone.'],
  ['olivia_rope', 'Olivia', 'Rope Champ', 'A jump rope with two wooden handles, its rope coiled in a loose loop.'],
  ['olivia_mom', 'Olivia', 'Working Mom', 'A striped diaper bag with a baby bottle peeking out of its top.'],
  ['olivia_news', 'Olivia', 'News Anchor', 'A handheld news microphone with a plain square cube on its handle.'],
];

function iconPrompt(object) {
  return `IMAGE REQUEST: ONE SINGLE ICON PICTURE. Return exactly one image, nothing else.

WHAT THIS IS
A small icon for "The Adventures of Tom", a family role-playing game. It is shown about 40 pixels wide inside a gold badge, so it is one bold object with a clear silhouette that reads at a glance. The attached picture shows the painting style: take only how it is painted, and paint only the object below.

LAYOUT
- One object only, complete and centered, filling about 75 percent of the picture with at least 12 percent empty margin on every side. No borders, no frame, no badge, no labels.
- Background: one flat solid #FF00FF magenta everywhere, with no magenta inside the object.

STYLE
- Hand-painted: broad areas of rich warm color, a few soft visible brush strokes, crisp painted edges, gently simplified friendly shapes. Warm golden light from the upper left, shadow on the lower right of the form, no cast shadow on the ground.
- No thick or black outlines. NOT pixel art, NOT retro game art, NOT photorealistic, NOT a 3D render, NOT glossy plastic. Family friendly for children aged 6 and up.

RULES
- Draw exactly this one object and nothing else: no people, no hands.
- No words, letters, numbers or print anywhere, not even blurred.
- No real brands, logos or copyrighted characters.

THE OBJECT
${object}`;
}

const entries = VIBES.map(([id, who, name, object]) => ({
  id: `prop-vibe-${id.replace(/_/g, '-')}`, tab: 'Props', group: 'Vibe icons',
  title: `Vibe icon: ${who}, ${name}`,
  ar: '1:1', refs: [REF_KEY], prompt: iconPrompt(object),
  bake: { script: 'bake_item_sheet.py', args: [`vibe-${id}`, '--set=vibe', '--grid=1', id], src: `tools/sprite-bake/src/vibes/vibe-${id}.png`, key: 'corner' },
}));

if (require.main === module) {
  const fs = require('fs');
  const out = 'data/art-prompts.json', doc = JSON.parse(fs.readFileSync(out, 'utf8'));
  const changed = [];
  for (const e of entries) {
    const i = doc.entries.findIndex(x => x.id === e.id), old = i >= 0 ? doc.entries[i] : null;
    const n = { status: old ? old.status : 'draft', versions: old ? old.versions || [] : [], rejects: old ? old.rejects || [] : [], ...e };
    if (old) {
      if (old.prompt && old.prompt.trim() === n.prompt.trim()) n.prompt = old.prompt;
      else if (old.status === 'approved') { n.prompt = old.prompt; changed.push(e.id + ' (approved: prompt kept)'); }
      else { n.promptRev = (old.promptRev || 0) + 1; if (old.status === 'rejected') n.status = 'draft'; changed.push(e.id + ' (prompt changed)'); }
      doc.entries[i] = n; continue;
    }
    let j = doc.entries.map(x => x.group === 'Vibe icons').lastIndexOf(true);
    if (j < 0) j = doc.entries.map(x => x.group === 'Item pictures').lastIndexOf(true);
    doc.entries.splice(j >= 0 ? j + 1 : doc.entries.length, 0, n); changed.push(e.id + ' (new)');
  }
  fs.writeFileSync(out, JSON.stringify(doc, null, 1) + '\n');
  console.log('vibe icon entries in', out + ':', entries.length, changed.length ? '\n  ' + changed.join('\n  ') : '(no prompt changes)');
}
module.exports = { entries, VIBES, iconPrompt };
