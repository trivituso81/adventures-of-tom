// The model calls of the five stages. Each runner checks the gate and the mandatory sources FIRST and throws a plain,
// named error when something is missing (Zero Silent Skips). A runner returns data; the caller applies it to the newest state.

import { STAGES, RECRUITABLE, isTransitText } from './constants.js';
import { callModelJSON, callModelText } from './providers.js';
import { requireMandatoryDocs, requirePlayableMaps, worldFacts, polarityBlock } from './vault.js';
import { microContext } from './context.js';
import { WRITER_SCHEMA, buildWriterPrompt, readWriter } from './stage4.js';
import { CRITIC_SCHEMA, buildCriticPrompt, sanitizeCritic } from './critic.js';
import { runTelemetry } from './telemetry.js';
import { uid } from './util.js';
import { parsePlainDraftToLines } from './formats.js';
import { lintScene, deterministicFlags } from './lint.js';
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
} from './pipeline.js';
import {
  BEATS_SCHEMA,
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
  if (!g.ok) throw new Error(`Stopped. ${g.reason}`);
}

function requireInput(value, name, where) {
  if (!String(value || '').trim()) throw new Error(`Stopped. ${name} is empty. ${where}`);
}

function findScene(chapter, sceneKey) {
  const i = chapter.scenes.findIndex((s) => s.id === sceneKey);
  if (i < 0) throw new Error('Stopped. That scene no longer exists.');
  return { scene: chapter.scenes[i], index: i };
}

// The prior state Stage 1 and Stage 2 read. Chapter 1 starts the game, so it may be empty there.
function requirePrior(chapters, chapter) {
  const prior = effectivePrior(chapters, chapter);
  if (chapter.number > 1) {
    requireInput(prior.location, 'Prior Chapter Ending State: Tom\'s ending location', 'Open the strip at the top of Stage 1 and fill it in (or lock the previous chapter\'s final scene).');
    requireInput(prior.party, 'Prior Chapter Ending State: active party members', 'Open the strip at the top of Stage 1 and fill it in.');
  }
  return prior;
}

// ---------------------------------------------------------------------------
// Stage 1
// ---------------------------------------------------------------------------

export async function runBreak({ api, vaultDocs, chapters, chapter }) {
  requireMandatoryDocs(vaultDocs);
  requireGate(chapter, 'break');
  requireInput(chapter.purpose, 'Chapter Arc Goal', 'Type the chapter\'s arc goal at the top of Stage 1.');
  const prior = requirePrior(chapters, chapter);
  const prompt = buildBreakPrompt({ chapter, prior, facts: worldFacts(vaultDocs) });
  const r = await callModelJSON({ api, modelId: api.auditModelId, effort: api.plannerEffort, prompt, schema: BEATS_SCHEMA, temperature: 0.5 });
  const all = (r.beats || []).map(tidyBeat).filter((b) => b.header || b.bullets.length);
  const beats = all.filter((b) => !isTransitText(`${b.header} ${b.bullets.join(' ')}`));
  if (!beats.length) throw new Error('The model returned no usable beat cards. Nothing was changed.');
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
  if (!beats.length) throw new Error(`Stopped. ${stageName('break')} has no beat cards.`);
  const prior = requirePrior(chapters, chapter);
  const names = [...new Set([...String(prior?.party || '').split(/[,;]/), ...CAST_NAMES.filter((n) => beats.some((b) => hasName(`${b.header} ${(b.bullets || []).join(' ')} ${(b.joins || []).join(' ')}`, n)))].map((n) => n.replace(/\(.*?\)/g, '').trim()).filter(Boolean))];
  const prompt = buildOutlinePrompt({ chapter, prior, maps, facts: worldFacts(vaultDocs), polarity: polarityBlock(vaultDocs, names) });
  const r = await callModelJSON({ api, modelId: api.auditModelId, effort: api.plannerEffort, prompt, schema: OUTLINE_SCHEMA, temperature: 0.3 });
  let rows = Array.isArray(r.rows) ? r.rows : [];
  if (rows.length !== beats.length) {
    throw new Error(`The model returned ${rows.length} rows for ${beats.length} beat cards (one beat is one row). Nothing was changed. Press Generate Outline again.`);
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
  if (!beat) throw new Error(`Stopped. ${scene.sceneId} has no beat card. Restore its beat first.`);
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
  if (!chapter.scenes.length) throw new Error(`Stopped. ${stageName('outline')} has no scene rows.`);
  const states = chainStates(chapter, priorOf(chapter));
  const shown = chapter.scenes.filter((sc) => !only || only.includes(sc.id));
  const polarity = polarityBlock(vaultDocs, [...new Set(shown.flatMap((sc) => ledgerOf(sc).who.map((w) => w.name)))]);
  const prompt = buildFunctionalPrompt({ chapter, states, only, facts: worldFacts(vaultDocs), polarity });
  const r = await callModelJSON({ api, modelId: api.auditModelId, effort: api.plannerEffort, prompt, schema: SUMMARIES_SCHEMA, temperature: 0.2 });
  const byNum = new Map((r.summaries || []).map((s) => [Number(s.sceneNumber), cleanSummary(s.summary)]));
  const wanted = chapter.scenes.map((sc, i) => ({ sc, n: i + 1 })).filter(({ sc }) => !only || only.includes(sc.id));
  const missing = wanted.filter(({ n }) => !byNum.get(n));
  if (missing.length) {
    throw new Error(`The model skipped ${missing.map(({ sc }) => sc.sceneId).join(', ')}. Nothing was changed. Press the button again.`);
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
  const payload = buildScenePayload({ vaultDocs, chapter, scene, state: states[index], prevTail: previousTail(chapter, sceneKey), dials, bannedWords, exceptions: exceptionNotes(chapter, scene), direction });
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
  return { ...payload, mode, context, writer, state: states[index], scene };
}

function requireSceneReady(chapter, sceneKey) {
  const { scene, index } = findScene(chapter, sceneKey);
  const rep = syncReport(chapter)[index];
  if (rep.ledger !== 'ok') throw new Error(`Stopped. ${scene.sceneId} has no up-to-date row in ${stageName('outline')}.`);
  if (rep.summary !== 'ok') throw new Error(`Stopped. ${scene.sceneId} has no up-to-date functional summary in ${stageName('functional')}.`);
  if (!ledgerOf(scene).who.length) throw new Error(`Stopped. ${scene.sceneId} lists nobody in Who & Why.`);
  return { scene, index };
}

// Collects the token counts of one call (a request may be retried by a vendor layer).
const usageSink = () => {
  const list = [];
  return { list, onUsage: (u) => list.push(u) };
};

// Step 4: the clean-room Critic. A fresh request that sees only the drafted lines (with the lock marks), the scene plan, State
// Carried In, the speaker profiles, the pair entries and the Step 3 flags. It NEVER sees the Writer's scratchpad. Any failure
// of this call is returned as `error` and the draft stands: a Critic that cannot run never loses the Writer's work.
export async function runCritic({ api, payload, lines, flags, scene, chapter, bannedWords }) {
  const speakerText = (payload.sections.find((x) => x.key === 'speakers') || {}).text || '';
  const budget = budgetOf(scene);
  const isProtected = (l) => isProtectedLine(l);
  const req = buildCriticPrompt({
    lines,
    ledgerText: formatLedgerRow(scene, null, { stage4: true }),
    summary: scene.summary || '',
    stateText: formatStateIn(payload.state).join('\n'),
    speakerText,
    relationshipText: payload.context.relationship.text,
    factsText: (payload.sections.find((x) => x.key === 'facts') || {}).text || '',
    exceptionsText: (payload.sections.find((x) => x.key === 'exceptions') || {}).text || '',
    budget,
    flags,
    isProtected,
    lensText: criticLensText(lensOverrides(lines, isProtected)),
  });
  const sink = usageSink();
  const model = api.polishModelId;
  try {
    const r = await callModelJSON({ api, modelId: model, prompt: req.prompt, schema: CRITIC_SCHEMA, temperature: 0.4, effort: api.polishEffort, maxTokens: 8192, onUsage: sink.onUsage });
    const s = sanitizeCritic({ draft: lines, result: r, isProtected, bannedWords, budgetMax: budget.max, chapterNumber: chapter?.number, budgetApproved: hasEx(scene, 'LINE_BUDGET') });
    return { ...s, model, usage: sink.list, request: req.text, response: r, error: null };
  } catch (err) {
    return { lines, modified: 0, notes: [], budgetWarning: '', summaryConflict: '', rejected: null, reverted: [], blocked: [], model, usage: sink.list, request: req.text, response: null, error: err.message || 'The Critic call failed.' };
  }
}

const plainLine = (e) => ({ id: uid('line'), type: 'dialogue', speaker: e.speaker, mood: e.mood || 'none', text: e.text, locked: false, flags: [], customNote: '' });

// What the last run keeps for Inspect Payload (see setRunInfo). No scratchpad leaves this object except into the drawer.
function runInfo({ mode, writerEntries, finalByNumber, flagsBefore, flagsAfter, critic, polishOn, writerModel, writerUsage, spoken, finalLines = [], writerRequest = '', writerResponse = null }) {
  const chain = writerEntries.map((e) => ({ lineNumber: e.lineNumber, speaker: e.speaker, ...e.chain, final: finalByNumber.get(e.lineNumber) ?? e.text }));
  const calls = [{ role: 'Writer', model: writerModel, usage: writerUsage }];
  if (critic && critic.usage.length) calls.push({ role: 'Critic', model: critic.model, usage: critic.usage.reduce((t, u) => ({ input: t.input + (u.input || 0), output: t.output + (u.output || 0), cacheWrite: t.cacheWrite + (u.cacheWrite || 0), cacheRead: t.cacheRead + (u.cacheRead || 0) }), { input: 0, output: 0, cacheWrite: 0, cacheRead: 0 }) });
  return {
    at: new Date().toISOString(),
    mode,
    chain,
    flags: flagsBefore,
    flagsAfter,
    polish: { on: polishOn, ran: Boolean(critic && !critic.error && !critic.rejected), model: critic?.model || '', error: critic?.error || '', rejected: critic?.rejected || '', reverted: critic?.reverted || [] },
    showrunnerNotes: critic?.notes || [],
    budgetWarning: critic?.budgetWarning || '',
    summaryConflict: critic?.summaryConflict || '',
    blocked: critic?.blocked || [],
    finalLines: finalLines.filter((l) => (l.type || 'dialogue') === 'dialogue').map((l) => ({ speaker: l.speaker, mood: l.mood || 'none', text: l.text })),
    // The whole run as sent and received, for Copy Full Payload and Download JSON (stage4pipe2).
    payload: { writerRequest, writerResponse, criticRequest: critic?.request || '', criticResponse: critic?.response ?? null },
    telemetry: runTelemetry({ calls, flagCount: flagsBefore.length, flagsAfter: flagsAfter.length, modified: critic?.modified || 0, spoken }),
  };
}

export async function runDraft({ api, vaultDocs, chapter, sceneKey, dials, bannedWords, direction = null }) {
  requireMandatoryDocs(vaultDocs);
  requireGate(chapter, 'draft');
  const { scene } = requireSceneReady(chapter, sceneKey);
  if (scene.draftLocked) throw new Error(`Stopped. ${scene.sceneId} is locked. Unlock the scene to draft it again.`);
  const payload = scenePayload({ vaultDocs, chapter, sceneKey, dials, bannedWords, direction, mode: 'draft' });
  const sink = usageSink();
  // Call #1: the 10-step Writer.
  const r = await callModelJSON({ api, modelId: api.genModelId, prompt: payload.writer.prompt, schema: WRITER_SCHEMA, temperature: 0.75, effort: api.writerEffort, maxTokens: 16000, onUsage: sink.onUsage });
  const all = readWriter(r);
  // A speaker the model wrote as "tom" or "TOM" is matched to the cast of the scene.
  const cast = speakersOf(scene);
  const entries = all
    .filter((e) => e.text && e.speaker.toLowerCase() !== 'narrator')
    .map((e) => ({ ...e, speaker: cast.find((n) => n.toLowerCase() === e.speaker.toLowerCase()) || e.speaker }));
  if (!entries.length) throw new Error(`The model returned no spoken lines for ${scene.sceneId}. Nothing was changed.`);
  const draft = entries.map(plainLine);
  const budget = budgetOf(scene);
  const opts = { budgetMax: budget.max, chapterNumber: chapter.number, budgetApproved: hasEx(scene, 'LINE_BUDGET') };
  // Step 3: the deterministic linter.
  const flagsBefore = deterministicFlags(draft, bannedWords, opts);
  // Step 4: the Critic and Auto-Polish.
  let critic = null;
  let lines = draft;
  if (api.polishOn) {
    critic = await runCritic({ api, payload, lines: draft, flags: flagsBefore, scene, chapter, bannedWords });
    lines = critic.lines;
  }
  const flagsAfter = deterministicFlags(lines, bannedWords, opts);
  const finalByNumber = new Map(entries.map((e, i) => [e.lineNumber, lines[i].text]));
  const run = runInfo({ mode: 'draft', writerEntries: entries, finalByNumber, flagsBefore, flagsAfter, critic, polishOn: Boolean(api.polishOn), writerModel: api.genModelId, writerUsage: sumList(sink.list), spoken: lines.length, finalLines: lines, writerRequest: payload.writer.text, writerResponse: r });
  return { lines, dropped: all.length - entries.length, payload, run };
}

const sumList = (list) => list.reduce((t, u) => ({ input: t.input + (u.input || 0), output: t.output + (u.output || 0), cacheWrite: t.cacheWrite + (u.cacheWrite || 0), cacheRead: t.cacheRead + (u.cacheRead || 0) }), { input: 0, output: 0, cacheWrite: 0, cacheRead: 0 });

export async function runRewrite({ api, vaultDocs, chapter, sceneKey, dials, bannedWords, issues = null, direction = null }) {
  requireMandatoryDocs(vaultDocs);
  requireGate(chapter, 'draft');
  const { scene } = requireSceneReady(chapter, sceneKey);
  if (!scene.lines.length) throw new Error(`Stopped. ${scene.sceneId} has no lines to rewrite.`);
  if (scene.lines.every((l) => isProtectedLine(l))) throw new Error(`Stopped. Every line of ${scene.sceneId} is locked. Unlock the lines that may change.`);

  // Fix Flagged Issues (Stage 5B) keeps its own patch call: it is not the Stage 4 pipeline.
  if (issues) {
    const legacy = scenePayload({ vaultDocs, chapter, sceneKey, dials, bannedWords, direction });
    const prompt = buildRewritePrompt({ payload: legacy, scene, issues });
    const r = await callModelJSON({ api, modelId: api.genModelId, prompt, schema: PATCH_SCHEMA, temperature: 0.7 });
    const patches = (r.patches || [])
      .map((p) => ({ ...p, lineNumber: Number(p.lineNumber) }))
      .filter((p) => p.lineNumber >= 1 && p.lineNumber <= scene.lines.length && !isProtectedLine(scene.lines[p.lineNumber - 1]));
    if (!patches.length) throw new Error(`The model changed no unlocked line of ${scene.sceneId}. Nothing was changed.`);
    return { patches };
  }

  const payload = scenePayload({ vaultDocs, chapter, sceneKey, dials, bannedWords, direction, mode: 'rewrite' });
  const sink = usageSink();
  const r = await callModelJSON({ api, modelId: api.genModelId, prompt: payload.writer.prompt, schema: WRITER_SCHEMA, temperature: 0.7, effort: api.writerEffort, maxTokens: 16000, onUsage: sink.onUsage });
  // Locked lines are skipped completely: an entry the model sends for one is dropped here, whatever it says.
  const entries = readWriter(r, { total: scene.lines.length, isLocked: (n) => isProtectedLine(scene.lines[n - 1]) });
  if (!entries.length) throw new Error(`The model changed no unlocked line of ${scene.sceneId}. Nothing was changed.`);
  const byNum = new Map(entries.map((e) => [e.lineNumber, e]));

  // The scene as it would read after the Writer: locked lines untouched, a patched line replaced, an emptied line gone.
  const origin = [];
  const draft = [];
  scene.lines.forEach((ln, i) => {
    const e = byNum.get(i + 1);
    if (!e) {
      origin.push(i + 1);
      draft.push({ ...ln });
      return;
    }
    if (!e.text) return;
    origin.push(i + 1);
    draft.push({ ...ln, speaker: ln.speaker, mood: e.mood || ln.mood || 'none', text: e.text });
  });
  const budget = budgetOf(scene);
  const opts = { budgetMax: budget.max, chapterNumber: chapter.number, budgetApproved: hasEx(scene, 'LINE_BUDGET') };
  const flagsBefore = deterministicFlags(draft, bannedWords, opts);
  let critic = null;
  let lines = draft;
  if (api.polishOn) {
    critic = await runCritic({ api, payload, lines: draft, flags: flagsBefore, scene: { ...scene, lines: draft }, chapter, bannedWords });
    lines = critic.lines;
  }
  const flagsAfter = deterministicFlags(lines, bannedWords, opts);

  // Back to patches against the ORIGINAL line numbers (an empty text deletes the line).
  const finalOf = new Map(origin.map((n, i) => [n, lines[i]]));
  const patches = [];
  const finalByNumber = new Map();
  for (const e of entries) {
    const f = finalOf.get(e.lineNumber);
    patches.push({ lineNumber: e.lineNumber, speaker: scene.lines[e.lineNumber - 1].speaker, mood: f ? f.mood : 'none', text: f ? f.text : '' });
    finalByNumber.set(e.lineNumber, f ? f.text : '');
  }
  const run = runInfo({ mode: 'rewrite', writerEntries: entries, finalByNumber, flagsBefore, flagsAfter, critic, polishOn: Boolean(api.polishOn), writerModel: api.genModelId, writerUsage: sumList(sink.list), spoken: lines.length, finalLines: lines, writerRequest: payload.writer.text, writerResponse: r });
  return { patches, payload, run };
}

// ---------------------------------------------------------------------------
// Stage 5
// ---------------------------------------------------------------------------

function requireLockedScene(chapter, sceneKey) {
  const { scene, index } = findScene(chapter, sceneKey);
  const rep = syncReport(chapter)[index];
  if (!scene.lines.length) throw new Error(`Stopped. ${scene.sceneId} has no drafted lines.`);
  if (rep.draft === 'stale') throw new Error(`Stopped. ${scene.sceneId} is Out of Sync. Bring its draft up to date in ${stageName('draft')} first.`);
  if (!scene.draftLocked) throw new Error(`Stopped. ${scene.sceneId} is not locked. Press Lock Scene in ${stageName('draft')} first.`);
  return { scene, index };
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
    throw new Error(`The punch-up returned ${got.length} lines for ${scene.lines.length}. The line count must stay the same. The draft was not changed.`);
  }
  const byNum = new Map(got.map((p, i) => [Number(p.lineNumber) || i + 1, p]));
  const candidate = scene.lines.map((ln, i) => {
    const p = byNum.get(i + 1);
    const keep = ln.locked || (ln.type || 'dialogue') !== 'dialogue' || !p || !String(p.text || '').trim();
    return keep ? { ...ln } : { ...ln, text: String(p.text).replace(/\s+/g, ' ').trim(), mood: p.mood || ln.mood || 'none' };
  });
  const problems = checkPunchUp(scene, candidate, bannedWords);
  if (problems.length) {
    throw new Error(`The punch-up broke a mechanical rule (${problems.slice(0, 4).join('; ')}). The draft was not changed. Press Punch-Up Scene again.`);
  }
  return { lines: candidate.map((l) => ({ speaker: l.speaker, mood: l.mood || 'none', text: l.text })) };
}
