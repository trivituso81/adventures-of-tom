// Stage 4 delivery: the automatic sentiment-to-comp routing (always on) and the per-line Delivery Lens override.
// Pure functions only. A line's lens is stored on the line as '' (Auto), 'preset:<id>' or 'custom:<text>'.

export const CADENCE_RULE =
  "Adopt ONLY the reference archetype's delivery mechanics (sentence length, pacing, where the pause or turn lands, how the thought escalates). Keep 100% of the AoT character's own identity, vocabulary, canon facts, and character locks (e.g., TNB uses zero exclamation marks and zero ALL-CAPS). NEVER use the reference character's catchphrases or write a literal impersonation.";

export const ROUTING_RULE = [
  "For every line, determine the line's emotional intent and sentiment, then route its phrasing and comedic rhythm through the fictional reference character (comp) that this speaker's profile in comedy-bible.md and canon-and-characters.md ties to that sentiment. Treat each speaker's comps as delivery blueprints, not trivia. Route a line through a comp ONLY when the beat's genuine mood matches that comp's sentiment: a speaker who is simply happy, relaxed or warm is not exasperated or petty, so when no comp fits, write plainly in the speaker's own voice. A Delivery Lens the director chose on a line is always followed. David Rose is for real external absurdity or chaos, never a normal arrival or a family scene.",
  'Examples of the mapping: exasperated precision -> David Rose cadence; deadpan calm restraint -> April Ludgate or Ron Swanson cadence; earnest steamroll -> Leslie Knope cadence; sharp dry warmth -> Deborah Vance cadence.',
  "Use only comps that belong to that speaker's profile. If the profile names no comp for a sentiment, or no Best Fit quote matches the beat's mood, referenceQuote is exactly \"none (plain speaker voice)\" and the line is written plainly in the speaker's own voice.",
].join('\n');

export const LENS_PRESETS = [
  { id: 'rose', label: 'David Rose', desc: 'clipped, exasperated precision' },
  { id: 'leslie', label: 'Leslie Knope', desc: 'earnest, high-energy steamroll' },
  { id: 'deborah', label: 'Deborah Vance', desc: 'sharp, dry warmth with a sting' },
  { id: 'selina', label: 'Selina Meyer', desc: 'brittle, self-centered panic' },
  { id: 'ava', label: 'Ava Coleman', desc: 'chaotic, unbothered confidence' },
  { id: 'april', label: 'April Ludgate', desc: 'flat, deadpan minimalism' },
  { id: 'ron', label: 'Ron Swanson', desc: 'stoic, literal bluntness' },
  { id: 'phil', label: 'Phil Dunphy', desc: 'eager, sincere dad warmth' },
  { id: 'lucille', label: 'Lucille Bluth', desc: 'icy, effortless shade' },
  { id: 'dude', label: 'The Dude', desc: 'mellow deflection, calm concrete detail in chaos' },
  { id: 'sophia', label: 'Sophia Petrillo', desc: 'feisty, dry matriarch' },
  { id: 'jack', label: 'Jack Geller', desc: 'gregarious blue-collar storyteller, cheerful dad-joke warmth, zero sarcasm' },
  { id: 'norm', label: 'Norm Scully', desc: 'blunt literal truth, sweet blue-collar plainness, zero irony' },
  { id: 'claire', label: 'Claire Dunphy', desc: 'high-competence control, controlled exasperation' },
];

// The canonical comps of each speaker (stage4pipe1). Mirrors `bestFit` of delivery-lenses.json (a test keeps the two equal);
// used for the Delivery Lens grouping when that file is not loaded.
export const BEST_FIT = {
  Tom: ['leslie', 'rose'],
  TNB: ['dude', 'april', 'ron'],
  Deedee: ['sophia'],
  Boppy: ['jack', 'norm'],
  Amy: ['claire'],
  Bernadette: ['lucille'],
};

// The Delivery Lens dropdown of one line, character first: 'Best Fit for <Speaker>' on top, then 'Other Archetypes' (or just
// 'Archetypes' when the speaker has no canonical comps). `bestFit` is the file's map when loaded, else BEST_FIT.
export function lensGroups(speaker, bestFit = BEST_FIT) {
  const map = bestFit && Object.keys(bestFit).length ? bestFit : BEST_FIT;
  const key = Object.keys(map).find((k) => k.toLowerCase() === String(speaker || '').trim().toLowerCase()) || '';
  const ids = (key ? map[key] : []).filter(byId);
  const top = ids.map(byId);
  const rest = LENS_PRESETS.filter((p) => !ids.includes(p.id));
  return top.length
    ? [{ label: `Best Fit for ${key}`, key: 'best', presets: top }, { label: 'Other Archetypes', key: 'other', presets: rest }]
    : [{ label: 'Archetypes', key: 'other', presets: rest }];
}

export const LENS_CUSTOM_MAX = 80;

const byId = (id) => LENS_PRESETS.find((p) => p.id === id);
const cleanCustom = (t) => String(t || '').replace(/\s+/g, ' ').trim().slice(0, LENS_CUSTOM_MAX);

// '' (Auto), 'preset:<id>' or 'custom:<text>' -> { kind, label, desc, text } or null for Auto.
export function parseLens(value) {
  const v = String(value || '');
  if (v.startsWith('preset:')) {
    const p = byId(v.slice(7));
    return p ? { kind: 'preset', id: p.id, label: p.label, desc: p.desc } : null;
  }
  if (v.startsWith('custom:')) {
    const t = cleanCustom(v.slice(7));
    return t ? { kind: 'custom', label: t, text: t } : null;
  }
  return null;
}

export const presetLens = (id) => (byId(id) ? `preset:${id}` : '');
export const customLens = (text) => `custom:${String(text || '').replace(/\s+/g, ' ').slice(0, LENS_CUSTOM_MAX + 40)}`;

// The select value for a stored lens: 'auto', a preset id, or 'custom'.
export function lensSelectValue(value) {
  const v = String(value || '');
  if (v.startsWith('preset:') && byId(v.slice(7))) return v.slice(7);
  if (v.startsWith('custom:')) return 'custom';
  return 'auto';
}

// The open (unlocked) spoken lines whose lens is not Auto, as plain data for the prompt and the payload drawer.
export function lensOverrides(lines, isProtected = () => false) {
  const out = [];
  (lines || []).forEach((l, i) => {
    if ((l.type || 'dialogue') !== 'dialogue' || isProtected(l)) return;
    const lens = parseLens(l.lens);
    if (lens) out.push({ lineNumber: i + 1, speaker: l.speaker || '', ...lens });
  });
  return out;
}

export function lensInstruction(o) {
  const how = o.kind === 'preset' ? `the ${o.label} archetype (${o.desc})` : `this delivery type: "${o.text}"`;
  return `- L${o.lineNumber} (${o.speaker || 'speaker'}): reshape this line's delivery through ${how}. Keep the scene's plot beat and this speaker's identity. Apply it under the Cadence-Not-Impersonation Rule.`;
}

export function buildLensText(overrides) {
  if (!overrides || !overrides.length) return '';
  return [
    'These OPEN lines carry a director-chosen Delivery Lens. It replaces the automatic routing for that line only.',
    ...overrides.map(lensInstruction),
    `CADENCE-NOT-IMPERSONATION RULE: ${CADENCE_RULE}`,
  ].join('\n');
}

// What the Critic may know about a director-chosen Delivery Lens: the archetype name and its delivery mechanics, nothing of the
// Writer's own reasoning (no scratchpad, no cadence rule, no instruction to reshape the line).
export function criticLensText(overrides) {
  if (!overrides || !overrides.length) return '';
  return [
    'The director chose these Delivery Lenses for the OPEN lines below. The sentence architecture is deliberate.',
    ...overrides.map((o) => `- L${o.lineNumber} (${o.speaker || 'speaker'}): ${o.kind === 'preset' ? `${o.label} archetype. Delivery mechanics: ${o.desc}` : `custom delivery type: "${o.text}"`}`),
  ].join('\n');
}
