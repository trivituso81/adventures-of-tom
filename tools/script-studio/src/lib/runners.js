// The model calls of the stages. Each runner checks the gate and the mandatory sources FIRST and throws a plain, named
// BLOCKED error when a run genuinely cannot go (Zero Silent Skips). A runner returns data; the caller applies it to the
// newest state.

import { STAGES, RECRUITABLE, isTransitText, LENGTH_TIERS, ARCHITECT_MODEL, ARCHITECT_EFFORT, DEFAULT_REFINEMENT_LOOPS, REFINEMENT_LOOPS_MIN, REFINEMENT_LOOPS_MAX } from './constants.js';
import { callModelJSON } from './providers.js';
import { requireMandatoryDocs, requirePlayableMaps, worldFacts, polarityBlock, storyThreadFor } from './vault.js';
import { microContext, cooldownFor } from './context.js';
import { WRITER_SCHEMA, buildWriterPrompt, readWriter, readScenePlan, REPAIR_SCHEMA, buildRepairPrompt } from './stage4.js';
import { GATE_B_SCHEMA, GATE_C_SCHEMA, buildGateBPrompt, buildGateCPrompt, readGateB, readGateC, checkpointA, rankIteration, consolidate, iterationPassed } from './gates.js';
import { CANON_SCHEMA, SPINE_SCHEMA, buildCanonPrompt, buildSpinePrompt, readCanonLocks, readSpine, bestiaryFor, chapterMaps, slotToBeatFields } from './architect.js';
import { runTelemetry } from './telemetry.js';
import { uid } from './util.js';
import { lintScene } from './lint.js';
import { blocked, warning } from './ux.js';
import {
  generateGate,
  effectivePrior,
  chainStates,
  priorOf,
  syncReport,
  previousTail,
  budgetOf,
  ledgerOf,
  normJoins,
  exceptionNotes,
  isProtectedLine,
  speakersOf,
  hasEx,
  architectOf,
} from './pipeline.js';
import {
  BEATS_SCHEMA,
  SPINE_BEATS_SCHEMA,
  buildSpineBreakPrompt,
  OUTLINE_SCHEMA,
  ROW_SCHEMA,
  SUMMARIES_SCHEMA,
  PATCH_SCHEMA,
  SCENE_AUDIT_SCHEMA,
  PUNCH_SCHEMA,
  AUDIT_MODES,
  buildBreakPrompt,
  buildOutlinePrompt,
  buildRowPrompt,
  buildFunctionalPrompt,
  buildScenePayload,
  buildRewritePrompt,
  buildAuditPrompt,
  buildPunchPrompt,
  formatLedgerRow,
  formatStateIn,
  numberedLines,
} from './prompts.js';
import { buildLensText, lensOverrides, criticLensText } from './lens.js';

const stageName = (id) => {
  const s = STAGES.find((x) => x.id === id);
  return `Stage ${s.n} (${s.label})`;
};

function requireGate(chapter, stageId) {
  const g = generateGate(chapter, stageId);
  if (!g.ok) throw new Error(g.reason);
  return g.warnings || [];
}

function requireInput(value, name, where) {
  if (!String(value || '').trim()) throw new Error(blocked(`${name} is empty`, where));
}

function findScene(chapter, sceneKey) {
  const i = chapter.scenes.findIndex((s) => s.id === sceneKey);
  if (i < 0) throw new Error(blocked('That scene no longer exists', 'Pick another scene in the left rail'));
  return { scene: chapter.scenes[i], index: i };
}

// The prior state Stage 1 and Stage 2 read. ssarch1: an empty prior state is an advisory (Stage 1 shows it as a WARNING),
// never a stop: the prompt says "(not stated)" and the run goes on.
function requirePrior(chapters, chapter) {
  return effectivePrior(chapters, chapter);
}

// ---------------------------------------------------------------------------
// Stage 1
// ---------------------------------------------------------------------------

// ---------------------------------------------------------------------------
// Stage 0: Chapter Architect (ssarch1). Two calls, both Claude Opus 5.5 at high effort: Step 0A canon locks, Step 0B spine.
// ---------------------------------------------------------------------------

export async function runArchitect({ api, vaultDocs, chapters, chapter }) {
  requireMandatoryDocs(vaultDocs);
  requireGate(chapter, 'architect');
  const architect = architectOf(chapter);
  const tier = LENGTH_TIERS[architect.lengthTier] || LENGTH_TIERS.standard;
  const prior = effectivePrior(chapters, chapter);
  const facts = worldFacts(vaultDocs);
  const maps = requirePlayableMaps(vaultDocs);
  const { chapter: chMaps } = chapterMaps(vaultDocs, chapter.number);
  const calls = [];
  const sink = (role) => (u) => calls.push({ role, model: ARCHITECT_MODEL, usage: u });

  // Step 0A
  const canonReq = buildCanonPrompt({ chapter, prior, facts, architect, thread: storyThreadFor(vaultDocs, chapter.number), bestiary: bestiaryFor(vaultDocs, chapter.number), maps: chMaps });
  const rawLocks = await callModelJSON({ api, modelId: ARCHITECT_MODEL, effort: ARCHITECT_EFFORT, prompt: canonReq, schema: CANON_SCHEMA, temperature: 0.2, maxTokens: 8192, onUsage: sink('Step 0A') });
  const canonLocks = readCanonLocks(rawLocks, maps);

  // Step 0B
  const spineReq = buildSpinePrompt({ chapter, prior, facts, architect, canonLocks, maps });
  const rawSpine = await callModelJSON({ api, modelId: ARCHITECT_MODEL, effort: ARCHITECT_EFFORT, prompt: spineReq, schema: SPINE_SCHEMA, temperature: 0.5, maxTokens: 12000, onUsage: sink('Step 0B') });
  const { expandedPremise, spine, notes } = readSpine(rawSpine, { tier, maps });
  // A divergence acknowledged before stays acknowledged when the same text comes back.
  const acknowledged = architect.acknowledged.filter((a) => canonLocks.canonDivergences.includes(a));
  return { canonLocks, expandedPremise, spine, notes, acknowledged, telemetry: runTelemetry({ calls }) };
}

// Stage 1 from the spine: exactly one beat card per slot, 1 to 1, carrying the slot's zone, Map Room, budget and joins.
async function runBreakFromSpine({ api, vaultDocs, chapters, chapter, architect }) {
  const ids = new Set(requirePlayableMaps(vaultDocs).map((m) => m.id));
  const bad = architect.spine.find((sl) => !ids.has(sl.mapId));
  if (bad) throw new Error(blocked(`Spine slot ${bad.slotNumber} Map Room "${bad.mapId || '(empty)'}" is not in the Playable Maps table`, 'Pick a playable room for that slot in Stage 0'));
  const prior = effectivePrior(chapters, chapter);
  const prompt = buildSpineBreakPrompt({ chapter, prior, facts: worldFacts(vaultDocs), architect });
  const r = await callModelJSON({ api, modelId: api.auditModelId, effort: api.plannerEffort, prompt, schema: SPINE_BEATS_SCHEMA, temperature: 0.4 });
  const got = Array.isArray(r.beats) ? r.beats : [];
  const bySlot = new Map(got.map((b, i) => [Number(b.slotNumber) || i + 1, b]));
  const missing = architect.spine.filter((sl) => !bySlot.get(sl.slotNumber));
  if (missing.length) {
    throw new Error(blocked(`The model skipped spine slot${missing.length === 1 ? '' : 's'} ${missing.map((m) => m.slotNumber).join(', ')}. Nothing was changed`, 'Press Generate Beats again'));
  }
  const beats = architect.spine.map((sl) => {
    const t = tidyBeat(bySlot.get(sl.slotNumber));
    return { header: t.header || sl.beatRole, bullets: t.bullets.length ? t.bullets : [sl.plotTurnSummary].filter(Boolean), ...slotToBeatFields(sl) };
  });
  return { beats, droppedTransit: 0, fromSpine: true };
}

export async function runBreak({ api, vaultDocs, chapters, chapter }) {
  requireMandatoryDocs(vaultDocs);
  requireGate(chapter, 'break');
  const architect = architectOf(chapter);
  if (architect.spine.length) return runBreakFromSpine({ api, vaultDocs, chapters, chapter, architect });
  requireInput(chapter.purpose || architect.starter, 'The Chapter Arc Goal (and the Stage 0 starter)', 'Type the chapter\'s arc goal at the top of Stage 1, or the starter in Stage 0');
  const prior = requirePrior(chapters, chapter);
  const prompt = buildBreakPrompt({ chapter: { ...chapter, purpose: chapter.purpose || architect.starter }, prior, facts: worldFacts(vaultDocs) });
  const r = await callModelJSON({ api, modelId: api.auditModelId, effort: api.plannerEffort, prompt, schema: BEATS_SCHEMA, temperature: 0.5 });
  const all = (r.beats || []).map(tidyBeat).filter((b) => b.header || b.bullets.length);
  const beats = all.filter((b) => !isTransitText(`${b.header} ${b.bullets.join(' ')}`));
  if (!beats.length) throw new Error(blocked('The model returned no usable beat cards. Nothing was changed', 'Press Generate Beats again'));
  return { beats, droppedTransit: all.length - beats.length };
}

// One card as the model returned it, tidied into the index-card shape (the card's own checks flag anything too long).
export function tidyBeat(b) {
  const clean = (t) => String(t || '').replace(/^\s*(?:\d+[.)]|[-*\u2022])\s*/, '').replace(/\s+/g, ' ').trim();
  const bullets = (Array.isArray(b?.bullets) ? b.bullets : b?.text ? [b.text] : []).map(clean).filter(Boolean);
  const header = clean(b?.header).replace(/[.:]+$/, '');
  const known = (n) => RECRUITABLE.find((r) => r.toLowerCase() === n.toLowerCase()) || n;
  return { header, bullets, joins: normJoins(b?.joins !== undefined ? b.joins : b?.join).map(known) };
}

// ---------------------------------------------------------------------------
// Stage 2
// ---------------------------------------------------------------------------

// A map the model named by its room name, or with the wrong case, is matched to its exact id.
function fixMapId(row, maps) {
  const raw = String(row.mapId || '').replace(/[`"']/g, '').trim();
  if (maps.some((m) => m.id === raw)) return { ...row, mapId: raw };
  const low = raw.toLowerCase();
  const hit = maps.find((m) => m.id.toLowerCase() === low) || maps.find((m) => m.name.toLowerCase() === low) || maps.find((m) => low.startsWith(`${m.id.toLowerCase()} `));
  return { ...row, mapId: hit ? hit.id : raw };
}

const CAST_NAMES = ['Tom', 'TNB', 'Grace', 'Rose', 'Amy', 'Justin', 'Deedee', 'Boppy', 'Olivia', 'Michael', 'Lachlan', 'Isla', 'Nara', 'Jojo', 'Ellie', 'Bobby', 'Ilan', 'Pip', 'Moss', 'Dot', 'Sal', 'Bernadette'];
const hasName = (text, name) => new RegExp(`\\b${name}\\b`, 'i').test(String(text || ''));

// Beat isolation, in code: a row's own fields come from its own card. (1) The room named in the card's opening clause
// ("Outside the Long Island Taxi Co. office (taxi)") is the Map Room when it is a playable id. (2) A new fact that names a
// cast member the card does not mention, who is not already in the party or the story so far, was read from another card
// and is dropped.
export function isolateRow(row, beat, maps, known = '') {
  const out = { ...row };
  const first = (Array.isArray(beat?.bullets) ? beat.bullets[0] : beat?.text) || '';
  const m = String(first).match(/^\s*(?:Outside|Inside|In|At|By|On|Near)\b[^()]*\(\s*([A-Za-z0-9_-]+)\s*(?:,[^)]*)?\)/);
  if (m && maps.some((x) => x.id === m[1])) out.mapId = m[1];
  const own = `${beat?.header || ''} ${(beat?.bullets || []).join(' ')} ${(beat?.joins || []).join(' ')} ${known}`;
  if (Array.isArray(out.newFacts)) {
    const keep = out.newFacts.filter((f) => !CAST_NAMES.some((n) => hasName(f, n) && !hasName(own, n)));
    out.droppedFacts = out.newFacts.length - keep.length;
    out.newFacts = keep;
  }
  return out;
}

export async function runOutline({ api, vaultDocs, chapters, chapter }) {
  requireMandatoryDocs(vaultDocs);
  requireGate(chapter, 'outline');
  const maps = requirePlayableMaps(vaultDocs);
  const beats = chapter.pipeline.beats;
  if (!beats.length) throw new Error(blocked(`${stageName('break')} has 0 beat cards`, 'Generate or add beat cards in Stage 1 first'));
  const prior = requirePrior(chapters, chapter);
  const names = [...new Set([...String(prior?.party || '').split(/[,;]/), ...CAST_NAMES.filter((n) => beats.some((b) => hasName(`${b.header} ${(b.bullets || []).join(' ')} ${(b.joins || []).join(' ')}`, n)))].map((n) => n.replace(/\(.*?\)/g, '').trim()).filter(Boolean))];
  const prompt = buildOutlinePrompt({ chapter, prior, maps, facts: worldFacts(vaultDocs), polarity: polarityBlock(vaultDocs, names) });
  const r = await callModelJSON({ api, modelId: api.auditModelId, effort: api.plannerEffort, prompt, schema: OUTLINE_SCHEMA, temperature: 0.3 });
  let rows = Array.isArray(r.rows) ? r.rows : [];
  if (rows.length !== beats.length) {
    throw new Error(blocked(`The model returned ${rows.length} rows for ${beats.length} beat cards (one beat is one row). Nothing was changed`, 'Press Generate Outline again'));
  }
  const nums = rows.map((x) => Number(x.beatNumber));
  if (new Set(nums).size === rows.length && nums.every((n) => n >= 1 && n <= rows.length)) {
    rows = [...rows].sort((a, b) => Number(a.beatNumber) - Number(b.beatNumber));
  }
  const seen = [String(prior?.party || ''), String(prior?.known || '')];
  return {
    rows: rows.map((row, i) => {
      const fixed = isolateRow(fixMapId(row, maps), beats[i], maps, seen.join(' '));
      seen.push(...(Array.isArray(fixed.who) ? fixed.who.map((w) => (typeof w === 'string' ? w : w?.name || '')) : []));
      return fixed;
    }),
    maps,
  };
}

export async function runRow({ api, vaultDocs, chapter, sceneKey }) {
  requireMandatoryDocs(vaultDocs);
  requireGate(chapter, 'outline');
  const maps = requirePlayableMaps(vaultDocs);
  const { scene, index } = findScene(chapter, sceneKey);
  const beat = chapter.pipeline.beats.find((b) => b.id === scene.beatId);
  if (!beat) throw new Error(blocked(`${scene.sceneId} has no beat card`, 'Restore its beat first'));
  const states = chainStates(chapter, priorOf(chapter));
  const prompt = buildRowPrompt({ chapter, sceneIndex: index, beat, state: states[index], nextScene: chapter.scenes[index + 1], maps, facts: worldFacts(vaultDocs), polarity: polarityBlock(vaultDocs, [...new Set([...(states[index]?.in?.party || []), ...ledgerOf(scene).who.map((w) => w.name), ...CAST_NAMES.filter((n) => hasName(`${beat.header} ${(beat.bullets || []).join(' ')}`, n))])]) });
  const row = await callModelJSON({ api, modelId: api.auditModelId, effort: api.plannerEffort, prompt, schema: ROW_SCHEMA, temperature: 0.3 });
  const inState = states[index]?.in || {};
  return { beatId: beat.id, row: isolateRow(fixMapId(row || {}, maps), beat, maps, `${(inState.party || []).join(' ')} ${(inState.known || []).join(' ')}`), maps };
}

// ---------------------------------------------------------------------------
// Stage 3
// ---------------------------------------------------------------------------

export function cleanSummary(text) {
  return String(text || '')
    .replace(/^\s*(scene\s*\d+\s*[:.-]\s*|summary\s*[:.-]\s*)/i, '')
    .replace(/\s+/g, ' ')
    .trim();
}

export async function runSummaries({ api, vaultDocs, chapter, only = null }) {
  requireMandatoryDocs(vaultDocs);
  requireGate(chapter, 'functional');
  if (!chapter.scenes.length) throw new Error(blocked(`${stageName('outline')} has 0 scene rows`, 'Generate the outline in Stage 2 first'));
  const states = chainStates(chapter, priorOf(chapter));
  const shown = chapter.scenes.filter((sc) => !only || only.includes(sc.id));
  const polarity = polarityBlock(vaultDocs, [...new Set(shown.flatMap((sc) => ledgerOf(sc).who.map((w) => w.name)))]);
  const prompt = buildFunctionalPrompt({ chapter, states, only, facts: worldFacts(vaultDocs), polarity });
  const r = await callModelJSON({ api, modelId: api.auditModelId, effort: api.plannerEffort, prompt, schema: SUMMARIES_SCHEMA, temperature: 0.2 });
  const byNum = new Map((r.summaries || []).map((s) => [Number(s.sceneNumber), cleanSummary(s.summary)]));
  const wanted = chapter.scenes.map((sc, i) => ({ sc, n: i + 1 })).filter(({ sc }) => !only || only.includes(sc.id));
  const missing = wanted.filter(({ n }) => !byNum.get(n));
  if (missing.length) {
    throw new Error(blocked(`The model skipped ${missing.map(({ sc }) => sc.sceneId).join(', ')}. Nothing was changed`, 'Press the button again'));
  }
  return { summaries: wanted.map(({ sc, n }) => ({ sceneKey: sc.id, text: byNum.get(n) })) };
}

// ---------------------------------------------------------------------------
// Stage 4
// ---------------------------------------------------------------------------

// The exact micro-context for one scene (also what Inspect Payload shows). Never the whole Vault. `mode` is 'draft' (write the
// whole scene) or 'rewrite' (write only the open lines). The result also carries Step 1's slices (`context`) and the exact
// Writer request (`writer`: its cached system blocks and the per-scene user block).
export function scenePayload({ vaultDocs, chapter, sceneKey, dials, bannedWords, direction = null, mode = 'draft' }) {
  const { scene, index } = findScene(chapter, sceneKey);
  const states = chainStates(chapter, priorOf(chapter));
  const cooldown = cooldownFor(chapter, sceneKey);
  const payload = buildScenePayload({ vaultDocs, chapter, scene, state: states[index], prevTail: previousTail(chapter, sceneKey), dials, bannedWords, exceptions: exceptionNotes(chapter, scene), direction, cooldown });
  const lenses = mode === 'rewrite' ? payload.lenses : [];
  const context = microContext({ vaultDocs, speakers: payload.speakers, lenses });
  const openNumbers = scene.lines.map((l, i) => (isProtectedLine(l) ? null : i + 1)).filter(Boolean);
  const writer = buildWriterPrompt({
    payload,
    context,
    mode,
    currentText: mode === 'rewrite' ? numberedLines(scene.lines, { marks: true }) : '',
    openNumbers,
    lensText: mode === 'rewrite' ? buildLensText(lenses) : '',
    budget: budgetOf(scene),
  });
  return { ...payload, mode, context, writer, state: states[index], scene, cooldownGroups: cooldown.groups };
}

// ssarch1: a scene can be drafted when its own row has a cast and its summary exists. A row or summary that is Out of Sync is
// an advisory (returned in `warnings`), never a stop.
function requireSceneReady(chapter, sceneKey) {
  const { scene, index } = findScene(chapter, sceneKey);
  const rep = syncReport(chapter)[index];
  const warnings = [];
  if (rep.ledger === 'missing') throw new Error(blocked(`${scene.sceneId} has no row in ${stageName('outline')}`, 'Generate its row in Stage 2 first'));
  if (rep.summary === 'empty') throw new Error(blocked(`${scene.sceneId} has no functional summary in ${stageName('functional')}`, 'Generate its summary in Stage 3 first'));
  if (!ledgerOf(scene).who.length) throw new Error(blocked(`${scene.sceneId} lists nobody in Who & Why`, 'Add the people in the room to its row in Stage 2'));
  if (rep.ledger !== 'ok') warnings.push(warning(`${scene.sceneId}'s row is Out of Sync with its beat card. This draft reads the row as it stands`));
  if (rep.summary !== 'ok') warnings.push(warning(`${scene.sceneId}'s summary is Out of Sync with its row. This draft reads the summary as it stands`));
  return { scene, index, warnings };
}

// Collects the token counts of one call (a request may be retried by a vendor layer).
const usageSink = () => {
  const list = [];
  return { list, onUsage: (u) => list.push(u) };
};

const sumList = (list) => list.reduce((t, u) => ({ input: t.input + (u.input || 0), output: t.output + (u.output || 0), cacheWrite: t.cacheWrite + (u.cacheWrite || 0), cacheRead: t.cacheRead + (u.cacheRead || 0) }), { input: 0, output: 0, cacheWrite: 0, cacheRead: 0 });

const plainLine = (e) => ({ id: uid('line'), type: 'dialogue', speaker: e.speaker, mood: e.mood || 'none', text: e.text, locked: false, flags: [], customNote: '' });
const spokenOf = (lines) => lines.filter((l) => (l.type || 'dialogue') === 'dialogue').map((l) => ({ speaker: l.speaker, mood: l.mood || 'none', text: l.text }));
const loopsOf = (api) => {
  const n = Math.round(Number(api.maxRefinementLoops));
  return Number.isFinite(n) ? Math.max(REFINEMENT_LOOPS_MIN, Math.min(REFINEMENT_LOOPS_MAX, n)) : DEFAULT_REFINEMENT_LOOPS;
};

// Checkpoint B and C of one iteration. A call that fails is recorded as `error` and never loses the draft: the loop goes on
// with the other checkpoints, and the error is surfaced as a WARNING.
async function runGateB({ api, payload, lines, scene, isProtected, calls, requests }) {
  const req = buildGateBPrompt({
    lines,
    isProtected,
    ledgerText: formatLedgerRow(scene, null, { stage4: true }),
    summary: scene.summary || '',
    stateText: formatStateIn(payload.state).join('\n'),
    factsText: (payload.sections.find((x) => x.key === 'facts') || {}).text || '',
  });
  if (!requests.gateB) requests.gateB = req.text;
  const usage = [];
  try {
    const r = await callModelJSON({ api, modelId: api.polishModelId, prompt: req.prompt, schema: GATE_B_SCHEMA, temperature: 0.2, effort: api.polishEffort, maxTokens: 6000, onUsage: (u) => usage.push(u) });
    calls.push({ role: 'Checkpoint B', model: api.polishModelId, usage: sumList(usage) });
    return readGateB(r, { lines, isProtected });
  } catch (err) {
    calls.push({ role: 'Checkpoint B', model: api.polishModelId, usage: sumList(usage) });
    return { passed: false, defects: [], error: err.message || 'Checkpoint B failed.' };
  }
}

async function runGateC({ api, payload, lines, scene, isProtected, calls, requests }) {
  const budget = budgetOf(scene);
  const req = buildGateCPrompt({
    lines,
    isProtected,
    ledgerText: formatLedgerRow(scene, null, { stage4: true }),
    summary: scene.summary || '',
    stateText: formatStateIn(payload.state).join('\n'),
    speakerText: (payload.sections.find((x) => x.key === 'speakers') || {}).text || '',
    relationshipText: payload.context.relationship.text,
    lensText: criticLensText(lensOverrides(lines, isProtected)),
    budget,
    exceptionsText: (payload.sections.find((x) => x.key === 'exceptions') || {}).text || '',
  });
  if (!requests.gateC) requests.gateC = req.text;
  const usage = [];
  try {
    const r = await callModelJSON({ api, modelId: api.gateCModelId, prompt: req.prompt, schema: GATE_C_SCHEMA, temperature: 0.3, effort: api.gateCEffort, maxTokens: 8000, onUsage: (u) => usage.push(u) });
    calls.push({ role: 'Checkpoint C', model: api.gateCModelId, usage: sumList(usage) });
    return readGateC(r, { lines, isProtected, budgetApproved: hasEx(scene, 'LINE_BUDGET') });
  } catch (err) {
    calls.push({ role: 'Checkpoint C', model: api.gateCModelId, usage: sumList(usage) });
    return { passed: false, score: 0, defects: [], summaryConflict: '', budgetWarning: '', error: err.message || 'Checkpoint C failed.' };
  }
}

// The Repair Pass: Opus at high effort rewrites [OPEN] lines only from the consolidated A + B + C defects and the attempt
// ledger. A [LOCKED] line and every speaker are kept in code, whatever the model returns. Nothing is ever reverted: a repair
// that adds a new problem is caught by the next iteration's checkpoints and by the best-iteration ranking.
async function runRepair({ api, payload, lines, iteration, defects, attemptLedger, scene, isProtected, calls, requests }) {
  const openNumbers = lines.map((l, i) => (isProtected(l) ? null : i + 1)).filter(Boolean);
  const req = buildRepairPrompt({
    payload,
    context: payload.context,
    iteration,
    currentText: numberedLines(lines, { marks: true }),
    openNumbers,
    lensText: buildLensText(lensOverrides(lines, isProtected)),
    defects,
    attemptLedger,
    budget: budgetOf(scene),
  });
  requests.repair = req.text;
  const usage = [];
  try {
    const r = await callModelJSON({ api, modelId: api.genModelId, prompt: req.prompt, schema: REPAIR_SCHEMA, temperature: 0.6, effort: api.writerEffort, maxTokens: 12000, onUsage: (u) => usage.push(u) });
    calls.push({ role: 'Repair', model: api.genModelId, usage: sumList(usage) });
    const byNum = new Map((Array.isArray(r.lines) ? r.lines : []).map((p) => [Number(p.lineNumber), p]));
    const next = [];
    lines.forEach((ln, i) => {
      const p = byNum.get(i + 1);
      if (!p || isProtected(ln) || (ln.type || 'dialogue') !== 'dialogue') return next.push({ ...ln });
      const text = String(p.text || '').replace(/\s+/g, ' ').trim();
      if (!text) return undefined;
      return next.push({ ...ln, text, mood: p.mood || ln.mood || 'none' });
    });
    return { lines: next, error: '' };
  } catch (err) {
    calls.push({ role: 'Repair', model: api.genModelId, usage: sumList(usage) });
    return { lines, error: err.message || 'The Repair Pass failed.' };
  }
}

// The bounded refinement loop (ssarch1). Iteration 1 is the Writer's draft; every iteration runs Checkpoints A, B and C;
// the loop exits as soon as A has zero errors and zero flags and B and C pass. Otherwise, while iteration < the loop cap, the
// failed lines and their codes go to the attempt ledger and the Repair Pass runs. When the cap is reached without a full
// pass, the highest-ranked iteration with zero hard errors is kept and every remaining soft item becomes a WARNING.
async function refineScene({ api, payload, lines: first, scene, chapter, bannedWords, calls }) {
  const isProtected = (l) => isProtectedLine(l);
  const budget = budgetOf(scene);
  const lintOpts = { budgetMax: budget.max, chapterNumber: chapter.number, budgetApproved: hasEx(scene, 'LINE_BUDGET'), speakers: speakersOf(scene), cooldown: payload.cooldownGroups };
  const max = api.polishOn ? loopsOf(api) : 1;
  const iterations = [];
  const attemptLedger = [];
  const requests = {};
  let lines = first;
  let exit = 'max';
  for (let n = 1; n <= max; n++) {
    const it = { n, lines: lines.map((l) => ({ ...l })), a: checkpointA(lines, bannedWords, lintOpts), b: null, c: null, repairError: '' };
    if (api.polishOn) {
      it.b = await runGateB({ api, payload, lines, scene, isProtected, calls, requests });
      it.c = await runGateC({ api, payload, lines, scene, isProtected, calls, requests });
    } else {
      it.b = { passed: true, defects: [], skipped: true };
      it.c = { passed: true, score: 0, defects: [], skipped: true, summaryConflict: '', budgetWarning: '' };
    }
    it.rank = rankIteration(it);
    iterations.push(it);
    if (iterationPassed(it)) {
      exit = 'passed';
      break;
    }
    if (n >= max) break;
    const defects = consolidate(it);
    const byLine = new Map();
    for (const d of defects) {
      if (!d.lineNumber) continue;
      if (!byLine.has(d.lineNumber)) byLine.set(d.lineNumber, []);
      byLine.get(d.lineNumber).push(d.code);
    }
    for (const [ln, codes] of byLine) {
      const l = lines[ln - 1];
      if (l && !isProtected(l)) attemptLedger.push({ iteration: n, lineNumber: ln, speaker: l.speaker, text: l.text, codes: [...new Set(codes)] });
    }
    const rep = await runRepair({ api, payload, lines, iteration: n, defects, attemptLedger, scene, isProtected, calls, requests });
    it.repairError = rep.error;
    if (rep.error) break;
    lines = rep.lines;
  }
  const chosen =
    exit === 'passed'
      ? iterations[iterations.length - 1]
      : [...iterations].filter((it) => !it.a.hard.length).sort((x, y) => y.rank - x.rank || y.n - x.n)[0] || [...iterations].sort((x, y) => y.rank - x.rank || y.n - x.n)[0];
  return { iterations, attemptLedger, chosen, exit, requests };
}

// What a run keeps for Inspect Payload and the Refinement Telemetry strip (run4). It never takes part in a signature, so it
// can never put a scene Out of Sync.
function runInfo({ mode, scenePlan, writerEntries, loop, calls, polishOn, writerRequest, writerResponse, warnings }) {
  const chosen = loop.chosen;
  const first = loop.iterations[0];
  const finalLines = chosen.lines;
  const chain = writerEntries.map((e, i) => ({ lineNumber: e.lineNumber, speaker: e.speaker, ...e.chain, final: mode === 'draft' ? finalLines[i]?.text ?? '' : finalLines[e.lineNumber - 1]?.text ?? '' }));
  const notes = [];
  if (loop.exit !== 'passed') {
    for (const e of chosen.a.soft) notes.push(warning(`L${e.lineNumber} ${e.code}: ${e.message}`));
    for (const d of chosen.b?.defects || []) notes.push(warning(`L${d.lineNumber} ${d.code}: ${d.reason}`));
    for (const d of chosen.c?.defects || []) notes.push(warning(`L${d.lineNumber} ${d.code}: ${d.reason}`));
    if (chosen.c && !chosen.c.skipped && !chosen.c.error && chosen.c.score < 8 && !chosen.a.hard.length) {
      notes.push(warning(`The scene finished iteration ${loop.iterations.length} at ${chosen.c.score} of 10 on the comedy bar (8 needed), with zero hard errors`));
    }
  }
  for (const it of loop.iterations) {
    if (it.b?.error) notes.push(warning(`Checkpoint B could not run in iteration ${it.n}: ${it.b.error}`));
    if (it.c?.error) notes.push(warning(`Checkpoint C could not run in iteration ${it.n}: ${it.c.error}`));
    if (it.repairError) notes.push(warning(`The Repair Pass stopped after iteration ${it.n}: ${it.repairError}`));
  }
  const modified = finalLines.filter((l, i) => String(l.text || '') !== String(first.lines[i]?.text || '')).length;
  const flatA = (a) => [...a.hard.map((e) => ({ ...e, severity: 'error' })), ...a.soft.map((e) => ({ ...e, severity: 'flag' }))].sort((x, y) => x.lineNumber - y.lineNumber);
  return {
    at: new Date().toISOString(),
    mode,
    scenePlan,
    chain,
    iterations: loop.iterations.map((it) => ({
      n: it.n,
      rank: it.rank,
      passed: iterationPassed(it),
      lines: spokenOf(it.lines),
      a: { hard: it.a.hard, soft: it.a.soft },
      b: it.b,
      c: it.c,
      repairError: it.repairError || '',
    })),
    attemptLedger: loop.attemptLedger,
    chosen: chosen.n,
    exit: loop.exit,
    flags: flatA(first.a),
    flagsAfter: flatA(chosen.a),
    polish: { on: polishOn, loops: loop.iterations.length },
    showrunnerNotes: [...(warnings || []), ...notes],
    budgetWarning: chosen.c?.budgetWarning || '',
    summaryConflict: chosen.c?.summaryConflict || '',
    finalLines: spokenOf(finalLines),
    payload: { writerRequest, writerResponse, gateBRequest: loop.requests.gateB || '', gateCRequest: loop.requests.gateC || '', repairRequest: loop.requests.repair || '' },
    telemetry: runTelemetry({ calls, flagCount: first.a.hard.length + first.a.soft.length, flagsAfter: chosen.a.hard.length + chosen.a.soft.length, modified, spoken: spokenOf(finalLines).length }),
  };
}

export async function runDraft({ api, vaultDocs, chapter, sceneKey, dials, bannedWords, direction = null }) {
  requireMandatoryDocs(vaultDocs);
  const gateWarnings = requireGate(chapter, 'draft');
  const { scene, warnings: sceneWarnings } = requireSceneReady(chapter, sceneKey);
  if (scene.draftLocked) throw new Error(blocked(`${scene.sceneId} is locked`, 'Press Unlock Scene to draft it again'));
  const payload = scenePayload({ vaultDocs, chapter, sceneKey, dials, bannedWords, direction, mode: 'draft' });
  const calls = [];
  const usage = [];
  // Iteration 1: the Writer (Opus, high effort).
  const r = await callModelJSON({ api, modelId: api.genModelId, prompt: payload.writer.prompt, schema: WRITER_SCHEMA, temperature: 0.75, effort: api.writerEffort, maxTokens: 16000, onUsage: (u) => usage.push(u) });
  calls.push({ role: 'Writer', model: api.genModelId, usage: sumList(usage) });
  const all = readWriter(r);
  // A speaker the model wrote as "tom" or "TOM" is matched to the cast of the scene.
  const cast = speakersOf(scene);
  const entries = all
    .filter((e) => e.text && e.speaker.toLowerCase() !== 'narrator')
    .map((e) => ({ ...e, speaker: cast.find((n) => n.toLowerCase() === e.speaker.toLowerCase()) || e.speaker }));
  if (!entries.length) throw new Error(blocked(`The model returned no spoken lines for ${scene.sceneId}. Nothing was changed`, 'Press Draft Scene again'));
  const draft = entries.map(plainLine);
  const loop = await refineScene({ api, payload, lines: draft, scene, chapter, bannedWords, calls });
  const lines = loop.chosen.lines;
  const run = runInfo({ mode: 'draft', scenePlan: readScenePlan(r), writerEntries: entries, loop, calls, polishOn: Boolean(api.polishOn), writerRequest: payload.writer.text, writerResponse: r, warnings: [...gateWarnings, ...sceneWarnings] });
  return { lines, dropped: all.length - entries.length, payload, run };
}

export async function runRewrite({ api, vaultDocs, chapter, sceneKey, dials, bannedWords, issues = null, direction = null }) {
  requireMandatoryDocs(vaultDocs);
  const gateWarnings = requireGate(chapter, 'draft');
  const { scene, warnings: sceneWarnings } = requireSceneReady(chapter, sceneKey);
  if (!scene.lines.length) throw new Error(blocked(`${scene.sceneId} has no lines to rewrite`, 'Press Draft Scene, or add a line by hand'));
  if (scene.lines.every((l) => isProtectedLine(l))) throw new Error(blocked(`Every line of ${scene.sceneId} is locked`, 'Unlock the lines that may change'));

  // Fix Flagged Issues (Stage 5B) keeps its own patch call: it is not the Stage 4 pipeline.
  if (issues) {
    const legacy = scenePayload({ vaultDocs, chapter, sceneKey, dials, bannedWords, direction });
    const prompt = buildRewritePrompt({ payload: legacy, scene, issues });
    const r = await callModelJSON({ api, modelId: api.genModelId, prompt, schema: PATCH_SCHEMA, temperature: 0.7 });
    const patches = (r.patches || [])
      .map((p) => ({ ...p, lineNumber: Number(p.lineNumber) }))
      .filter((p) => p.lineNumber >= 1 && p.lineNumber <= scene.lines.length && !isProtectedLine(scene.lines[p.lineNumber - 1]));
    if (!patches.length) throw new Error(blocked(`The model changed no unlocked line of ${scene.sceneId}. Nothing was changed`, 'Press Fix Flagged Issues again'));
    return { patches };
  }

  const payload = scenePayload({ vaultDocs, chapter, sceneKey, dials, bannedWords, direction, mode: 'rewrite' });
  const calls = [];
  const usage = [];
  const r = await callModelJSON({ api, modelId: api.genModelId, prompt: payload.writer.prompt, schema: WRITER_SCHEMA, temperature: 0.7, effort: api.writerEffort, maxTokens: 16000, onUsage: (u) => usage.push(u) });
  calls.push({ role: 'Writer', model: api.genModelId, usage: sumList(usage) });
  // Locked lines are skipped completely: an entry the model sends for one is dropped here, whatever it says.
  const entries = readWriter(r, { total: scene.lines.length, isLocked: (n) => isProtectedLine(scene.lines[n - 1]) });
  if (!entries.length) throw new Error(blocked(`The model changed no unlocked line of ${scene.sceneId}. Nothing was changed`, 'Press Rewrite Unlocked Lines again'));
  const byNum = new Map(entries.map((e) => [e.lineNumber, e]));

  // The scene as it reads after the Writer: locked lines untouched (same objects, same ids), a patched line replaced, an
  // emptied line gone. The loop then refines it; the result replaces the scene's lines as a whole.
  const draft = [];
  scene.lines.forEach((ln, i) => {
    const e = byNum.get(i + 1);
    if (!e || isProtectedLine(ln)) return draft.push({ ...ln });
    if (!e.text) return undefined;
    return draft.push({ ...ln, mood: e.mood || ln.mood || 'none', text: e.text });
  });
  const loop = await refineScene({ api, payload, lines: draft, scene, chapter, bannedWords, calls });
  // Locked lines are put back from the scene itself, so no step of the loop can ever change one.
  const lockedById = new Map(scene.lines.filter((l) => isProtectedLine(l)).map((l) => [l.id, l]));
  const lines = loop.chosen.lines.map((l) => lockedById.get(l.id) || l);
  const run = runInfo({ mode: 'rewrite', scenePlan: readScenePlan(r), writerEntries: entries, loop, calls, polishOn: Boolean(api.polishOn), writerRequest: payload.writer.text, writerResponse: r, warnings: [...gateWarnings, ...sceneWarnings] });
  return { lines, changed: entries.length, payload, run };
}

// ---------------------------------------------------------------------------
// Stage 5
// ---------------------------------------------------------------------------

function requireLockedScene(chapter, sceneKey) {
  const { scene, index } = findScene(chapter, sceneKey);
  const rep = syncReport(chapter)[index];
  if (!scene.lines.length) throw new Error(blocked(`${scene.sceneId} has no drafted lines`, `Draft it in ${stageName('draft')} first`));
  if (!scene.draftLocked) throw new Error(blocked(`${scene.sceneId} is not locked`, `Press Lock Scene in ${stageName('draft')} first`));
  return { scene, index, warnings: rep.draft === 'stale' ? [warning(`${scene.sceneId} is Out of Sync upstream. This pass reads the lines as they stand`)] : [] };
}

// 5B: a stateless call that sees only the ledger row, the drafted lines and Hard World-State Facts.
export async function runAudit({ api, vaultDocs, chapter, sceneKey }) {
  requireMandatoryDocs(vaultDocs);
  requireGate(chapter, 'polish');
  const { scene, index } = requireLockedScene(chapter, sceneKey);
  const states = chainStates(chapter, priorOf(chapter));
  const prompt = buildAuditPrompt({ scene, state: states[index], facts: worldFacts(vaultDocs), exceptions: exceptionNotes(chapter, scene) });
  const r = await callModelJSON({ api, modelId: api.auditModelId, effort: api.plannerEffort, prompt, schema: SCENE_AUDIT_SCHEMA, temperature: 0.2 });
  const issues = (r.issues || [])
    .filter((x) => AUDIT_MODES.includes(x.mode) && String(x.problem || '').trim())
    .map((x) => ({ lineNumber: Math.max(0, Math.min(scene.lines.length, Number(x.lineNumber) || 0)), mode: x.mode, problem: String(x.problem).trim(), fix: String(x.fix || '').trim() }));
  return { issues };
}

// What a punch-up may not do, checked in code: change the line count, a speaker, a locked line, or break a 5A rule.
export function checkPunchUp(scene, candidate, bannedWords) {
  const problems = [];
  if (candidate.length !== scene.lines.length) problems.push(`it returned ${candidate.length} lines for ${scene.lines.length}`);
  else {
    const errs = lintScene(candidate, bannedWords, { budgetMax: budgetOf(scene).max, budgetApproved: hasEx(scene, 'LINE_BUDGET') }).filter((e) => !e.soft);
    const before = new Set(lintScene(scene.lines, bannedWords, { budgetMax: budgetOf(scene).max, budgetApproved: hasEx(scene, 'LINE_BUDGET') }).filter((e) => !e.soft).map((e) => `${e.lineIndex}:${e.code}`));
    for (const e of errs) if (!before.has(`${e.lineIndex}:${e.code}`)) problems.push(`L${e.lineIndex + 1} ${e.code}`);
  }
  return problems;
}

// 5C: a stateless call that sees only the drafted lines and the speakers' comedy-bible voice profiles.
export async function runPunchUp({ api, vaultDocs, chapter, sceneKey, bannedWords }) {
  requireMandatoryDocs(vaultDocs);
  requireGate(chapter, 'polish');
  const { scene } = requireLockedScene(chapter, sceneKey);
  const prompt = buildPunchPrompt({ vaultDocs, scene });
  const r = await callModelJSON({ api, modelId: api.genModelId, prompt, schema: PUNCH_SCHEMA, temperature: 0.8 });
  const got = Array.isArray(r.lines) ? r.lines : [];
  if (got.length !== scene.lines.length) {
    throw new Error(blocked(`The punch-up returned ${got.length} lines for ${scene.lines.length}. The draft was not changed`, 'Press Punch-Up Scene again'));
  }
  const byNum = new Map(got.map((p, i) => [Number(p.lineNumber) || i + 1, p]));
  const candidate = scene.lines.map((ln, i) => {
    const p = byNum.get(i + 1);
    const keep = ln.locked || (ln.type || 'dialogue') !== 'dialogue' || !p || !String(p.text || '').trim();
    return keep ? { ...ln } : { ...ln, text: String(p.text).replace(/\s+/g, ' ').trim(), mood: p.mood || ln.mood || 'none' };
  });
  const problems = checkPunchUp(scene, candidate, bannedWords);
  if (problems.length) {
    throw new Error(blocked(`The punch-up broke a BLOCKED rule (${problems.slice(0, 4).join('; ')}). The draft was not changed`, 'Press Punch-Up Scene again'));
  }
  return { lines: candidate.map((l) => ({ speaker: l.speaker, mood: l.mood || 'none', text: l.text })) };
}
