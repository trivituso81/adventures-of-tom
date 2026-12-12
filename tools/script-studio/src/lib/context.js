// Stage 4 micro-context slicer (Step 1 of the pipeline, local code, zero tokens).
// Only the active room's speakers, their pairwise relationship entries and the matching archetype quotes are sent per call.
// Pure functions (no React, no network). A missing or unreadable reference file never throws: it is named in `missing`, so the
// draft toast and Inspect Payload can say so (zero silent skips).

import { RELATIONSHIP_DOC, LENS_BANK_DOC } from './constants.js';
import { docText, comedyProfile, stripHouseNumber } from './vault.js';
import { LENS_PRESETS, BEST_FIT } from './lens.js';
import { escapeRegExp } from './util.js';

const first = (name) => String(name || '').trim().split(/\s+/)[0].toLowerCase();
const clean = (name) => String(name || '').replace(/[`*]/g, '').trim();

// ---------------------------------------------------------------------------
// relationship-dynamics.md
// ---------------------------------------------------------------------------

// "- **Tom <-> Grace & Rose:** text" -> { key, left: ['Tom'], right: ['Grace', 'Rose'], text }
export function parseRelationships(md) {
  const out = [];
  for (const ln of String(md || '').split('\n')) {
    const m = ln.match(/^\s*-\s+\*\*([^*]+?):\*\*\s*(.*)$/);
    if (!m || !/<->/.test(m[1])) continue;
    const [l, r] = m[1].split('<->');
    const names = (side) => side.split(/\s*(?:&|\/|,|\band\b)\s*/i).map(clean).filter(Boolean);
    out.push({ key: m[1].trim(), left: names(l), right: names(r), text: m[2].trim() });
  }
  return out;
}

// An entry applies when one name of its left side and one name of its right side are both in the scene.
export function relationshipSlice(md, speakers) {
  const present = new Set((speakers || []).map(first).filter(Boolean));
  const has = (list) => list.some((n) => present.has(first(n)));
  const all = parseRelationships(md);
  const entries = all.filter((e) => has(e.left) && has(e.right));
  return { entries, total: all.length, text: stripHouseNumber(entries.map((e) => `- ${e.key}: ${e.text}`).join('\n'), speakers) };
}

// ---------------------------------------------------------------------------
// delivery-lenses.json
// ---------------------------------------------------------------------------

export function parseLensBank(text) {
  const raw = String(text || '').trim();
  if (!raw) return null;
  try {
    const j = JSON.parse(raw);
    if (!j || typeof j !== 'object' || !j.archetypes || typeof j.archetypes !== 'object') return null;
    return j;
  } catch {
    return null;
  }
}

// The archetype ids that matter for a scene: each speaker's best-fit comps, every comp named in a speaker's own comedy-bible
// profile, and the presets chosen as a per-line Delivery Lens on lines that are still open.
export function lensIdsFor({ bank, speakers, vaultDocs = null, lenses = [] }) {
  const bestFit = (bank && bank.bestFit) || BEST_FIT;
  const ids = [];
  const add = (id) => {
    if (id && bank?.archetypes?.[id] && !ids.includes(id)) ids.push(id);
  };
  const bySpeaker = {};
  for (const sp of speakers || []) {
    const key = Object.keys(bestFit).find((k) => first(k) === first(sp));
    const mine = [];
    for (const id of key ? bestFit[key] : []) {
      add(id);
      mine.push(id);
    }
    if (vaultDocs) {
      const profile = comedyProfile(vaultDocs, sp, 2400);
      for (const p of LENS_PRESETS) {
        if (profile && new RegExp(`\\b${escapeRegExp(p.label)}\\b`, 'i').test(profile)) {
          add(p.id);
          if (!mine.includes(p.id) && bank?.archetypes?.[p.id]) mine.push(p.id);
        }
      }
    }
    bySpeaker[sp] = mine.filter((id) => bank?.archetypes?.[id]);
  }
  for (const o of lenses || []) if (o.kind === 'preset') add(o.id);
  return { ids, bySpeaker };
}

export function lensSlice({ bank, speakers, vaultDocs = null, lenses = [] }) {
  if (!bank) return { archetypes: [], bySpeaker: {}, text: '' };
  const { ids, bySpeaker } = lensIdsFor({ bank, speakers, vaultDocs, lenses });
  const archetypes = ids.map((id) => ({ id, label: bank.archetypes[id].label || id, mechanics: bank.archetypes[id].mechanics || '', quotes: (bank.archetypes[id].quotes || []).filter(Boolean) }));
  const lines = archetypes.map((a) => `- ${a.label} (${a.mechanics}):\n${a.quotes.map((q) => `    "${q}"`).join('\n')}`);
  const fit = Object.entries(bySpeaker)
    .filter(([, list]) => list.length)
    .map(([sp, list]) => `- ${sp}: ${list.map((id) => bank.archetypes[id].label).join(', ')}`);
  const text = archetypes.length ? [...lines, ...(fit.length ? ['BEST FIT BY SPEAKER:', ...fit] : [])].join('\n') : '';
  return { archetypes, bySpeaker, text };
}

// ---------------------------------------------------------------------------
// The whole Step 1 result for one scene
// ---------------------------------------------------------------------------

export function microContext({ vaultDocs, speakers, lenses = [] }) {
  const relMd = docText(vaultDocs, RELATIONSHIP_DOC);
  const bank = parseLensBank(docText(vaultDocs, LENS_BANK_DOC));
  const missing = [];
  if (!relMd) missing.push(`${RELATIONSHIP_DOC} is not loaded (open Reference Library and press Sync Hosted Defaults)`);
  if (!bank) missing.push(`${LENS_BANK_DOC} is ${docText(vaultDocs, LENS_BANK_DOC) ? 'not valid JSON' : 'not loaded'} (open Reference Library and press Sync Hosted Defaults)`);
  const relationship = relationshipSlice(relMd, speakers);
  const lens = lensSlice({ bank, speakers, vaultDocs, lenses });
  return { relationship, lens, missing };
}

// ---------------------------------------------------------------------------
// Chapter trait cooldown (ssarch1). Code only: the token lists live here and never in a prompt or a profile.
// A non-plot signature hobby or lore detail of a speaker is said once per chapter. When a group was already spoken in an
// earlier scene of the chapter AND none of its tokens appears in the active scene's FUNCTIONAL SUMMARY or NEW FACTS THIS
// SCENE ESTABLISHES, the sentences and table cells holding those tokens are cut from that speaker's SPEAKER PROFILES slice
// for this scene, and the linter puts a soft TRAIT_COOLDOWN flag on an [OPEN] line that says one anyway.
// ---------------------------------------------------------------------------

export const TRAIT_GROUPS = {
  Tom: [
    { id: 'tom-flight', label: 'flight perks', tokens: ['seat 1A', 'Delta One', 'SkyMiles', '2,475'] },
    { id: 'tom-bread', label: 'sourdough starter', tokens: ['Bready Mercury', 'sourdough'] },
    { id: 'tom-skin', label: 'skincare', tokens: ['skincare'] },
    { id: 'tom-ff', label: 'Final Fantasy', tokens: ['Final Fantasy', 'eleven times'] },
  ],
  Deedee: [{ id: 'deedee-nursing', label: 'nursing years', tokens: ['forty years', 'night shift'] }],
  TNB: [
    { id: 'tnb-horror', label: 'horror movies', tokens: ['horror'] },
    { id: 'tnb-pottery', label: 'pottery', tokens: ['pottery', 'kiln'] },
    { id: 'tnb-soda', label: 'grape soda', tokens: ['grape soda'] },
    { id: 'tnb-expo', label: 'the Expo Line', tokens: ['Expo Line'] },
  ],
  'Aunt Ellie': [{ id: 'ellie-paris', label: 'Paris', tokens: ['Paris'] }],
};

const tokenRe = (t) => new RegExp(`(?:^|[^A-Za-z0-9])${escapeRegExp(t)}(?=$|[^A-Za-z0-9])`, 'i');
const hasToken = (text, t) => tokenRe(t).test(String(text || ''));
const speakerKey = (name) => {
  const n = String(name || '').trim().toLowerCase().replace(/^(aunt|uncle)\s+/, '');
  return Object.keys(TRAIT_GROUPS).find((k) => k.toLowerCase().replace(/^(aunt|uncle)\s+/, '') === n) || null;
};

// The groups cooled for one scene: [{ speaker, id, label, tokens }] plus `bySpeaker` (speaker key -> [group]).
export function cooldownFor(chapter, sceneKey) {
  const scenes = chapter?.scenes || [];
  const at = scenes.findIndex((s) => s.id === sceneKey);
  if (at <= 0) return { groups: [], bySpeaker: {} };
  const earlier = scenes
    .slice(0, at)
    .flatMap((s) => (s.lines || []).filter((l) => (l.type || 'dialogue') === 'dialogue').map((l) => String(l.text || '')))
    .join('\n');
  const scene = scenes[at];
  const facts = Array.isArray(scene?.ledger?.newFacts) ? scene.ledger.newFacts.join('\n') : String(scene?.ledger?.newFacts || '');
  const plan = `${scene?.summary || ''}\n${facts}`;
  const groups = [];
  const bySpeaker = {};
  for (const [speaker, list] of Object.entries(TRAIT_GROUPS)) {
    for (const g of list) {
      const used = g.tokens.some((t) => hasToken(earlier, t));
      const called = g.tokens.some((t) => hasToken(plan, t));
      if (!used || called) continue;
      const entry = { speaker, id: g.id, label: g.label, tokens: [...g.tokens] };
      groups.push(entry);
      (bySpeaker[speaker] = bySpeaker[speaker] || []).push(entry);
    }
  }
  return { groups, bySpeaker };
}

// The cooled tokens a line says: [{ speaker, label, token }].
export function cooledHits(text, groups) {
  const out = [];
  for (const g of groups || []) {
    const t = g.tokens.find((x) => hasToken(text, x));
    if (t) out.push({ speaker: g.speaker, label: g.label, token: t });
  }
  return out;
}

// One speaker's profile slice with every sentence or table cell that holds a cooled token removed.
export function stripCooled(text, speaker, cooldown) {
  const key = speakerKey(speaker);
  const groups = key ? (cooldown?.bySpeaker || {})[key] || [] : [];
  const tokens = groups.flatMap((g) => g.tokens);
  if (!tokens.length || !String(text || '').trim()) return { text: String(text || ''), removed: 0 };
  let removed = 0;
  const keep = (part) => {
    if (tokens.some((t) => hasToken(part, t))) {
      removed++;
      return false;
    }
    return true;
  };
  const sentences = (chunk) => chunk.split(/(?<=[.!?])\s+/).filter(keep).join(' ');
  const out = String(text)
    .split('\n')
    .map((ln) => {
      if (/^\s*\|/.test(ln)) {
        const cells = ln.split('|');
        return cells.map((c, i) => (i === 0 || i === cells.length - 1 ? c : ` ${sentences(c.trim())} `)).join('|');
      }
      return sentences(ln);
    })
    .filter((ln, i, arr) => ln.trim() || (arr[i - 1] || '').trim())
    .join('\n');
  return { text: out, removed };
}
