// Stage 4 Rewrite Direction: preset tone chips plus an optional note, steering one scene's Draft or Rewrite.
// Pure functions only (the screen keeps the state). Locked lines, line budgets, canon and 5A rules always win.

export const DIRECTION_MAX = 3;

export const DIRECTION_PRESETS = [
  { id: 'funnier', label: 'Funnier', intent: "Sharpen the comedic beat or banter timing using each character's own brand of humor; no corny puns." },
  { id: 'drier', label: 'Drier', intent: "Dial down theatricality and lean into deadpan understatement scaled to each character's baseline." },
  { id: 'snappier', label: 'Snappier', intent: 'Tighten wording and speed up the back-and-forth rhythm; trim filler.' },
  { id: 'warmer', label: 'Warmer', intent: 'Bring out genuine affection and care in how each character naturally shows it.' },
  { id: 'happy', label: 'Happy / Playful', intent: "Shift the room toward light, playful energy expressed uniquely by each speaker's personality.", opposite: 'sad' },
  { id: 'sad', label: 'Sad / Tender', intent: "Let quiet emotional weight land in each character's own grounded way, without melodrama or speeches.", opposite: 'happy' },
  { id: 'urgent', label: 'Urgent / Tense', intent: 'Raise stakes and immediacy, showing how each speaker uniquely reacts under pressure.' },
  { id: 'natural', label: 'More Natural', intent: "Make phrasing sound like effortless spoken conversation in each speaker's natural cadence; remove stiff exposition." },
  { id: 'subtext', label: 'Less On-the-Nose', intent: 'Convey the feeling or plot point through character-specific subtext instead of stating it outright.' },
];

export const CHARACTER_FILTER_RULE =
  "NEVER apply these emotional or tonal directions generically or uniformly across speakers. Interpret each direction strictly through each present speaker's individual personality, voice rules, and comedic style from their `canon-and-characters.md` and `comedy-bible.md` profiles. Different characters in the same room must express the same emotional shift in ways true to their own wiring (for example, TNB expresses playfulness or urgency with dry, calm restraint and zero exclamation marks, while Tom expresses warmth through teasing care, and Rose expresses excitement openly). Never break character voice or character-specific locks to satisfy a tone chip.";

const byId = (id) => DIRECTION_PRESETS.find((p) => p.id === id);

export function emptyDirection() {
  return { pills: [], note: '' };
}

export function directionActive(d) {
  return Boolean(d && ((d.pills || []).some(byId) || String(d.note || '').trim()));
}

// Click a chip. Returns { pills, blocked }: an opposite is swapped out, and a fourth chip is refused.
export function toggleDirectionPill(pills, id) {
  const cur = (pills || []).filter(byId);
  if (!byId(id)) return { pills: cur, blocked: false };
  if (cur.includes(id)) return { pills: cur.filter((p) => p !== id), blocked: false };
  const opp = byId(id).opposite;
  const next = cur.filter((p) => p !== opp);
  if (next.length >= DIRECTION_MAX) return { pills: cur, blocked: true };
  return { pills: [...next, id], blocked: false };
}

// The block injected into the Stage 4 payload. Empty string when nothing is active.
export function buildDirectionText(d) {
  if (!directionActive(d)) return '';
  const chosen = (d.pills || []).map(byId).filter(Boolean);
  const note = String(d.note || '').trim();
  return [
    CHARACTER_FILTER_RULE,
    'This direction is top priority for HOW the lines are written. It never overrides locked lines, the line budget, canon facts, the speaker rules or any other writer rule below.',
    chosen.length ? `DIRECTION:\n${chosen.map((p) => `- ${p.label}: ${p.intent}`).join('\n')}` : '',
    note ? `DIRECTOR NOTE (the director's own words, applied the same character-filtered way):\n${note}` : '',
  ]
    .filter(Boolean)
    .join('\n\n');
}
