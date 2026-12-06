// The model calls of the five stages. Each runner checks the gate and the mandatory sources FIRST and throws a plain,
// named error when something is missing (Zero Silent Skips). A runner returns data; the caller applies it to the newest state.

import { STAGES, RECRUITABLE, isTransitText } from './constants.js';
import { callGeminiJSON, callGeminiText } from './gemini.js';
import { requireMandatoryDocs, requirePlayableMaps, worldFacts } from './vault.js';
import { parsePlainDraftToLines } from './formats.js';
import { lintScene } from './lint.js';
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
} from './prompts.js';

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
  const r = await callGeminiJSON({ apiKey: api.apiKey, modelId: api.auditModelId, prompt, schema: BEATS_SCHEMA, temperature: 0.5 });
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

export async function runOutline({ api, vaultDocs, chapters, chapter }) {
  requireMandatoryDocs(vaultDocs);
  requireGate(chapter, 'outline');
  const maps = requirePlayableMaps(vaultDocs);
  const beats = chapter.pipeline.beats;
  if (!beats.length) throw new Error(`Stopped. ${stageName('break')} has no beat cards.`);
  const prior = requirePrior(chapters, chapter);
  const prompt = buildOutlinePrompt({ chapter, prior, maps, facts: worldFacts(vaultDocs) });
  const r = await callGeminiJSON({ apiKey: api.apiKey, modelId: api.auditModelId, prompt, schema: OUTLINE_SCHEMA, temperature: 0.3 });
  let rows = Array.isArray(r.rows) ? r.rows : [];
  if (rows.length !== beats.length) {
    throw new Error(`The model returned ${rows.length} rows for ${beats.length} beat cards (one beat is one row). Nothing was changed. Press Generate Outline again.`);
  }
  const nums = rows.map((x) => Number(x.beatNumber));
  if (new Set(nums).size === rows.length && nums.every((n) => n >= 1 && n <= rows.length)) {
    rows = [...rows].sort((a, b) => Number(a.beatNumber) - Number(b.beatNumber));
  }
  return { rows: rows.map((row) => fixMapId(row, maps)), maps };
}

export async function runRow({ api, vaultDocs, chapter, sceneKey }) {
  requireMandatoryDocs(vaultDocs);
  requireGate(chapter, 'outline');
  const maps = requirePlayableMaps(vaultDocs);
  const { scene, index } = findScene(chapter, sceneKey);
  const beat = chapter.pipeline.beats.find((b) => b.id === scene.beatId);
  if (!beat) throw new Error(`Stopped. ${scene.sceneId} has no beat card. Restore its beat first.`);
  const states = chainStates(chapter, priorOf(chapter));
  const prompt = buildRowPrompt({ chapter, sceneIndex: index, beat, state: states[index], nextScene: chapter.scenes[index + 1], maps, facts: worldFacts(vaultDocs) });
  const row = await callGeminiJSON({ apiKey: api.apiKey, modelId: api.auditModelId, prompt, schema: ROW_SCHEMA, temperature: 0.3 });
  return { beatId: beat.id, row: fixMapId(row || {}, maps), maps };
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
  const prompt = buildFunctionalPrompt({ chapter, states, only });
  const r = await callGeminiJSON({ apiKey: api.apiKey, modelId: api.auditModelId, prompt, schema: SUMMARIES_SCHEMA, temperature: 0.2 });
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

// The exact micro-context for one scene (also what Inspect Payload shows). Never the whole Vault.
export function scenePayload({ vaultDocs, chapter, sceneKey, dials, bannedWords }) {
  const { scene, index } = findScene(chapter, sceneKey);
  const states = chainStates(chapter, priorOf(chapter));
  return buildScenePayload({ vaultDocs, chapter, scene, state: states[index], prevTail: previousTail(chapter, sceneKey), dials, bannedWords, exceptions: exceptionNotes(chapter, scene) });
}

function requireSceneReady(chapter, sceneKey) {
  const { scene, index } = findScene(chapter, sceneKey);
  const rep = syncReport(chapter)[index];
  if (rep.ledger !== 'ok') throw new Error(`Stopped. ${scene.sceneId} has no up-to-date row in ${stageName('outline')}.`);
  if (rep.summary !== 'ok') throw new Error(`Stopped. ${scene.sceneId} has no up-to-date functional summary in ${stageName('functional')}.`);
  if (!ledgerOf(scene).who.length) throw new Error(`Stopped. ${scene.sceneId} lists nobody in Who & Why.`);
  return { scene, index };
}

export async function runDraft({ api, vaultDocs, chapter, sceneKey, dials, bannedWords }) {
  requireMandatoryDocs(vaultDocs);
  requireGate(chapter, 'draft');
  const { scene } = requireSceneReady(chapter, sceneKey);
  if (scene.draftLocked) throw new Error(`Stopped. ${scene.sceneId} is locked. Unlock the scene to draft it again.`);
  const payload = scenePayload({ vaultDocs, chapter, sceneKey, dials, bannedWords });
  const text = await callGeminiText({ apiKey: api.apiKey, modelId: api.genModelId, prompt: payload.prompt, temperature: 0.75 });
  const parsed = parsePlainDraftToLines(text);
  const lines = parsed.filter((l) => l.type === 'dialogue' && String(l.speaker || '').toLowerCase() !== 'narrator');
  if (!lines.length) throw new Error(`The model returned no spoken lines for ${scene.sceneId}. Nothing was changed.`);
  return { lines, dropped: parsed.length - lines.length, payload };
}

export async function runRewrite({ api, vaultDocs, chapter, sceneKey, dials, bannedWords, issues = null }) {
  requireMandatoryDocs(vaultDocs);
  requireGate(chapter, 'draft');
  const { scene } = requireSceneReady(chapter, sceneKey);
  if (!scene.lines.length) throw new Error(`Stopped. ${scene.sceneId} has no lines to rewrite.`);
  if (scene.lines.every((l) => isProtectedLine(l))) throw new Error(`Stopped. Every line of ${scene.sceneId} is locked. Unlock the lines that may change.`);
  const payload = scenePayload({ vaultDocs, chapter, sceneKey, dials, bannedWords });
  const prompt = buildRewritePrompt({ payload, scene, issues });
  const r = await callGeminiJSON({ apiKey: api.apiKey, modelId: api.genModelId, prompt, schema: PATCH_SCHEMA, temperature: 0.7 });
  const patches = (r.patches || [])
    .map((p) => ({ ...p, lineNumber: Number(p.lineNumber) }))
    .filter((p) => p.lineNumber >= 1 && p.lineNumber <= scene.lines.length && !isProtectedLine(scene.lines[p.lineNumber - 1]));
  if (!patches.length) throw new Error(`The model changed no unlocked line of ${scene.sceneId}. Nothing was changed.`);
  return { patches };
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
  const r = await callGeminiJSON({ apiKey: api.apiKey, modelId: api.auditModelId, prompt, schema: SCENE_AUDIT_SCHEMA, temperature: 0.2 });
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
    const errs = lintScene(candidate, bannedWords, { budgetMax: budgetOf(scene).max });
    const before = new Set(lintScene(scene.lines, bannedWords, { budgetMax: budgetOf(scene).max }).map((e) => `${e.lineIndex}:${e.code}`));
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
  const r = await callGeminiJSON({ apiKey: api.apiKey, modelId: api.genModelId, prompt, schema: PUNCH_SCHEMA, temperature: 0.8 });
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
