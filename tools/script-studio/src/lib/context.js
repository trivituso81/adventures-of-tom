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
