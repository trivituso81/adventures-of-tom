// Stage 0: Chapter Architect (ssarch1). Progressive expansion from the director's 1 to 2 sentence starter into a 5-Zone
// Pacing Spine, in two internal steps. Pure functions (no React, no network); the runner is runArchitect in runners.js.
//
//   Step 0A  Chapter Canon & State Lock Extraction. Reads the Prior Chapter Ending State, the HARD WORLD-STATE FACTS and ONLY
//            this chapter's slices of story-thread.md, bestiary-v11.md and the Playable Maps table. Returns canonLocks.
//            The director's starter and must-hit notes win over story-thread.md and bestiary-v11.md; every difference is
//            listed in canonDivergences (shown as an amber WARNING with Acknowledge Override). The HARD WORLD-STATE FACTS
//            stay hard locks.
//   Step 0B  5-Zone Pacing Spine. Expands starter + length tier + canonLocks into an editable expandedPremise and exactly N
//            conversation slots across the five zones.

import { LENGTH_TIERS, ZONES, BUDGETS, RECRUITABLE, SLOT_BUDGETS } from './constants.js';
import { docText, storyThreadFor, extractPlayableMaps } from './vault.js';
import { formatPrior, formatCanonLocks } from './prompts.js';
import { zoneAllocation, normSlot } from './pipeline.js';

const GAME = 'the family comedy JRPG "The Adventures of Tom"';
const block = (title, text) => `=== ${title} ===\n${String(text || '').trim() || '(none)'}\n=== END ${title} ===`;
const clip = (t, max) => (String(t || '').length > max ? `${String(t).slice(0, max).trim()} [trimmed]` : String(t || '').trim());

// The "### Chapter N: ..." section of bestiary-v11.md (code only).
export function bestiaryFor(vaultDocs, chapterNumber, max = 4000) {
  const doc = docText(vaultDocs, 'bestiary-v11.md');
  if (!doc) return '';
  const lines = doc.split('\n');
  const start = lines.findIndex((ln) => new RegExp(`^###\\s+Chapter\\s+${Number(chapterNumber)}\\b`, 'i').test(ln));
  if (start < 0) return '';
  const out = [lines[start]];
  for (let i = start + 1; i < lines.length; i++) {
    if (/^#{2,3}\s/.test(lines[i])) break;
    out.push(lines[i]);
  }
  return clip(out.join('\n'), max);
}

// The playable maps this chapter may use: the rows tagged with this chapter, plus any id the bestiary section names.
export function chapterMaps(vaultDocs, chapterNumber) {
  const maps = extractPlayableMaps(vaultDocs);
  const n = String(chapterNumber);
  const named = new Set((bestiaryFor(vaultDocs, chapterNumber, 100000).match(/`([A-Za-z0-9_-]+)`/g) || []).map((x) => x.replace(/`/g, '')));
  const pick = maps.filter((m) => m.chapters.includes(n) || named.has(m.id));
  return { all: maps, chapter: pick.length >= 2 ? pick : maps };
}

const mapRows = (maps) => maps.map((m) => `${m.id} | ${m.name}${m.region ? ` | ${m.region}` : ''}`).join('\n');

// ---------------------------------------------------------------------------
// Step 0A
// ---------------------------------------------------------------------------

export const CANON_SCHEMA = {
  type: 'OBJECT',
  properties: {
    region: { type: 'STRING' },
    candidateMaps: { type: 'ARRAY', items: { type: 'STRING' } },
    expectedPartyAndJoins: { type: 'ARRAY', items: { type: 'STRING' } },
    blockObject: { type: 'STRING' },
    bossAndCoin: { type: 'STRING' },
    knowledgeCeiling: { type: 'STRING' },
    canonDivergences: { type: 'ARRAY', items: { type: 'STRING' } },
  },
  required: ['region', 'candidateMaps', 'expectedPartyAndJoins', 'blockObject', 'bossAndCoin', 'knowledgeCeiling', 'canonDivergences'],
};

export function buildCanonPrompt({ chapter, prior, facts, architect, thread, bestiary, maps }) {
  return [
    `[STAGE 0A: CHAPTER CANON AND STATE LOCK EXTRACTION] You are the continuity lead of ${GAME}. Read the director's idea for ONE chapter and the canon slices below, and write the locks that every later stage must respect.`,
    'PRECEDENCE:',
    '1. HARD WORLD-STATE FACTS are hard locks. Nothing overrides them.',
    '2. The DIRECTOR STARTER and the DIRECTOR MUST-HIT NOTES come next. They always win over STORY THREAD and BESTIARY.',
    '3. STORY THREAD and BESTIARY fill in everything the director did not decide.',
    'FIELDS:',
    '- region: where this chapter plays, in plain words.',
    '- candidateMaps: the exact ids from CHAPTER MAPS that the chapter will plausibly use, in story order. Ids only, copied letter for letter.',
    `- expectedPartyAndJoins: the party carried in, then each person who joins during the chapter, one short entry each. Joins come from: ${RECRUITABLE.join(', ')}.`,
    '- blockObject: what the chapter\'s frozen object is and where it sits.',
    '- bossAndCoin: the boss and the coin it leaves, in one plain sentence.',
    '- knowledgeCeiling: the most the family may know or say by the end of this chapter, in one or two plain sentences.',
    '- canonDivergences: one plain sentence per place where the director\'s starter or notes differ from STORY THREAD or BESTIARY, naming both versions. The director\'s version is the one the chapter follows. An empty list when they agree.',
    '- Write only what the sources support. Never invent lore.',
    '',
    `CHAPTER: ${chapter.label}${chapter.title && chapter.title !== chapter.label ? `: ${chapter.title}` : ''}`,
    '',
    block('DIRECTOR STARTER', architect.starter),
    '',
    block('DIRECTOR MUST-HIT NOTES', architect.mustHitNotes),
    '',
    block('PRIOR CHAPTER ENDING STATE', formatPrior(prior)),
    '',
    block('HARD WORLD-STATE FACTS', facts),
    '',
    block(`STORY THREAD (${chapter.label} only)`, thread),
    '',
    block(`BESTIARY (${chapter.label} only)`, bestiary),
    '',
    block('CHAPTER MAPS (id | room name | region)', mapRows(maps)),
    '',
    'Return strict JSON only.',
  ].join('\n');
}

const list = (v) => (Array.isArray(v) ? v.map((x) => String(x || '').replace(/\s+/g, ' ').trim()).filter(Boolean) : []);
const text = (v) => String(v || '').replace(/\s+/g, ' ').trim();

export function readCanonLocks(r, maps) {
  const ids = new Set((maps || []).map((m) => m.id));
  const fix = (id) => {
    const raw = String(id || '').replace(/[`"']/g, '').trim();
    if (ids.has(raw)) return raw;
    const low = raw.toLowerCase();
    const hit = (maps || []).find((m) => m.id.toLowerCase() === low || m.name.toLowerCase() === low);
    return hit ? hit.id : raw;
  };
  return {
    region: text(r?.region),
    candidateMaps: [...new Set(list(r?.candidateMaps).map(fix))],
    expectedPartyAndJoins: list(r?.expectedPartyAndJoins),
    blockObject: text(r?.blockObject),
    bossAndCoin: text(r?.bossAndCoin),
    knowledgeCeiling: text(r?.knowledgeCeiling),
    canonDivergences: list(r?.canonDivergences),
  };
}

// ---------------------------------------------------------------------------
// Step 0B
// ---------------------------------------------------------------------------

export const SPINE_SCHEMA = {
  type: 'OBJECT',
  properties: {
    expandedPremise: { type: 'STRING' },
    conversationCount: { type: 'INTEGER' },
    slots: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          slotNumber: { type: 'INTEGER' },
          zone: { type: 'INTEGER' },
          mapId: { type: 'STRING' },
          beatRole: { type: 'STRING' },
          targetBudget: { type: 'STRING', enum: SLOT_BUDGETS },
          joins: { type: 'ARRAY', items: { type: 'STRING' } },
          plotTurnSummary: { type: 'STRING' },
        },
        required: ['slotNumber', 'zone', 'mapId', 'beatRole', 'targetBudget', 'joins', 'plotTurnSummary'],
      },
    },
  },
  required: ['expandedPremise', 'conversationCount', 'slots'],
};

export function allocationTable(tier) {
  const rows = [];
  for (let n = tier.min; n <= tier.max; n++) {
    const a = zoneAllocation(n, ZONES);
    rows.push(`${n} conversations: ${ZONES.map((z, i) => `Zone ${z.n} = ${a[i]}`).join(', ')}`);
  }
  return rows.join('\n');
}

export function buildSpinePrompt({ chapter, prior, facts, architect, canonLocks, maps }) {
  const tier = LENGTH_TIERS[architect.lengthTier] || LENGTH_TIERS.standard;
  const allowed = (canonLocks?.candidateMaps || []).length ? maps.filter((m) => canonLocks.candidateMaps.includes(m.id)).concat(maps.filter((m) => !canonLocks.candidateMaps.includes(m.id))) : maps;
  return [
    `[STAGE 0B: 5-ZONE PACING SPINE] You are the head writer of ${GAME}. Expand the director's starter into a paced chapter of short conversations, using the canon locks.`,
    'OUTPUT:',
    '- expandedPremise: 2 to 3 plain sentences saying what the chapter is about, what changes, and where it ends. No jokes, no dialogue.',
    `- conversationCount: N, a whole number from ${tier.min} to ${tier.max} (the ${tier.label} tier).`,
    `- slots: exactly N slots in story order, slotNumber 1 to N.`,
    'ZONES (each slot belongs to one zone; zones run 1 to 5 in order and never go back):',
    ...ZONES.map((z) => `- Zone ${z.n} ${z.label} (about ${Math.round(z.share * 100)}% of the slots): ${z.aim}`),
    'SLOTS PER ZONE FOR EACH ALLOWED N (use the row for the N you choose):',
    allocationTable(tier),
    'EVERY SLOT:',
    '- zone: 1 to 5.',
    '- mapId: the EXACT id of one map from PLAYABLE MAPS, copied letter for letter. Prefer the canon lock candidate maps.',
    '- beatRole: a few words naming the job of this conversation in the chapter.',
    `- targetBudget: "short" (${BUDGETS.short.label} spoken lines), "standard" (${BUDGETS.standard.label}) or "major" (${BUDGETS.major.label}). At most ${tier.majorMax} slots are "major"; give "major" only to the conversations that carry the chapter's biggest turns.`,
    `- joins: who joins the party in this conversation, from: ${RECRUITABLE.join(', ')}. At most ONE name per slot; most slots have none.`,
    '- plotTurnSummary: one plain sentence saying what this conversation changes in the story. No dialogue, no jokes.',
    '- One conversation is one room and one story turn. No in-transit conversations (plane, airport terminal, routine cab ride).',
    '- The DIRECTOR STARTER and DIRECTOR MUST-HIT NOTES must be honored. Every must-hit note lands in some slot.',
    '- HARD WORLD-STATE FACTS and CANON LOCKS are locks.',
    '',
    `CHAPTER: ${chapter.label}${chapter.title && chapter.title !== chapter.label ? `: ${chapter.title}` : ''}`,
    '',
    block('DIRECTOR STARTER', architect.starter),
    '',
    block('DIRECTOR MUST-HIT NOTES', architect.mustHitNotes),
    '',
    block('CANON LOCKS (Step 0A)', formatCanonLocks(canonLocks)),
    '',
    block('PRIOR CHAPTER ENDING STATE', formatPrior(prior)),
    '',
    block('HARD WORLD-STATE FACTS', facts),
    '',
    block('PLAYABLE MAPS (id | room name | region)', mapRows(allowed)),
    '',
    'Return strict JSON only.',
  ].join('\n');
}

// The model's spine, tidied and held to the tier in code: slots renumbered in order, zones never going back, map ids matched
// to their exact id, at most one join per slot (the rest are dropped and reported), and no more major budgets than the tier
// allows (later ones drop to standard). Returns { expandedPremise, spine, notes } or throws when the count is outside the tier.
export function readSpine(r, { tier, maps }) {
  const ids = new Map((maps || []).map((m) => [m.id.toLowerCase(), m.id]));
  const names = new Map((maps || []).map((m) => [m.name.toLowerCase(), m.id]));
  const raw = Array.isArray(r?.slots) ? [...r.slots] : [];
  raw.sort((a, b) => (Number(a.slotNumber) || 0) - (Number(b.slotNumber) || 0));
  if (raw.length < tier.min || raw.length > tier.max) {
    throw new Error(`The model returned ${raw.length} conversations for the ${tier.label} tier (${tier.min} to ${tier.max}). Nothing was changed. Press Generate again.`);
  }
  const notes = [];
  let zone = 1;
  let majors = 0;
  const known = (n) => RECRUITABLE.find((x) => x.toLowerCase() === String(n || '').trim().toLowerCase()) || String(n || '').trim();
  const spine = raw.map((s, i) => {
    const slot = normSlot({ ...s, joins: (Array.isArray(s.joins) ? s.joins : []).map(known) }, i);
    const m = String(s.mapId || '').replace(/[`"']/g, '').trim().toLowerCase();
    slot.mapId = ids.get(m) || names.get(m) || slot.mapId;
    if (slot.zone < zone) slot.zone = zone;
    zone = slot.zone;
    if (slot.joins.length > 1) {
      notes.push(`Slot ${i + 1}: kept ${slot.joins[0]} and dropped ${slot.joins.slice(1).join(', ')} (one join per conversation).`);
      slot.joins = slot.joins.slice(0, 1);
    }
    if (slot.targetBudget === 'major') {
      majors++;
      if (majors > tier.majorMax) {
        slot.targetBudget = 'standard';
        notes.push(`Slot ${i + 1}: major budget lowered to standard (the ${tier.label} tier allows ${tier.majorMax}).`);
      }
    }
    return slot;
  });
  return { expandedPremise: text(r?.expandedPremise), spine, notes };
}

// What Stage 1 receives from the spine: one beat per slot, carrying the slot's fields (the header and bullets come later).
export function slotToBeatFields(slot) {
  return { slotId: slot.slotId, slotNumber: slot.slotNumber, zone: slot.zone, mapId: slot.mapId, targetBudget: slot.targetBudget, joins: slot.joins || [] };
}

export { storyThreadFor };
