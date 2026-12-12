// Inspect Payload exports (stage4pipe2): the plain-text Diagnostic Summary, the Full Payload text and the JSON download of one
// Stage 4 run. Pure functions (no React, no DOM). The Diagnostic Summary deliberately leaves out the static system prompt and
// the reference doc text, so it pastes cleanly into an outside chat.

import { money } from './telemetry.js';

const clean = (t) => String(t ?? '').replace(/\s+/g, ' ').trim();
const tok = (n) => Number(n || 0).toLocaleString('en-US');

function flagLines(flags) {
  if (!flags || !flags.length) return ['  (none)'];
  return flags.map((f) => `  L${f.lineNumber}${f.speaker ? ` (${f.speaker})` : ''} ${f.severity === 'error' ? 'ERROR' : 'flag'} ${f.code}: ${clean(f.message)}`);
}

// The lines the run ended with: what the run stored, else the scene's current spoken lines.
export function finalLinesOf(scene, run) {
  if (run && Array.isArray(run.finalLines) && run.finalLines.length) return run.finalLines;
  return (scene?.lines || []).filter((l) => (l.type || 'dialogue') === 'dialogue').map((l) => ({ speaker: l.speaker, mood: l.mood, text: l.text }));
}

export function diagnosticSummary({ scene, run }) {
  const out = [];
  const title = clean(scene?.title || scene?.ledger?.singleBeat || scene?.room || '');
  out.push(`SCRIPT STUDIO STAGE 4 DIAGNOSTIC: ${scene?.sceneId || 'scene'}${title ? ` (${title})` : ''}`);
  if (run?.at) out.push(`Run: ${run.mode === 'rewrite' ? 'Rewrite Unlocked Lines' : 'Draft Scene'}, ${run.at}`);
  out.push('');

  out.push('FINAL LINES (kept iteration)');
  const lines = finalLinesOf(scene, run);
  if (lines.length) lines.forEach((l, i) => out.push(`  L${i + 1} ${l.speaker}${l.mood && l.mood !== 'none' ? ` (${l.mood})` : ''}: ${clean(l.text)}`));
  else out.push('  (no lines)');
  out.push('');

  if (!run) {
    out.push('No Stage 4 run is saved for this scene yet.');
    return out.join('\n');
  }

  const t = run.telemetry || {};
  const tot = t.total || {};
  out.push('RUN TELEMETRY');
  for (const c of t.calls || []) {
    out.push(`  ${c.role} (${c.model}): input ${tok((c.usage?.input || 0) + (c.usage?.cacheWrite || 0))}, cached ${tok(c.usage?.cacheRead)}, output ${tok(c.usage?.output)}, cost ${money(c.cost)}`);
  }
  out.push(`  Total tokens: input ${tok((tot.input || 0) + (tot.cacheWrite || 0))}, cached ${tok(tot.cacheRead)}, output ${tok(tot.output)}`);
  out.push(`  Estimated cost ${money(t.cost)}${t.unpriced && t.unpriced.length ? ` (not priced: ${t.unpriced.join(', ')})` : ''}, cache savings ${money(t.saved)}`);
  out.push(`  Checkpoint A items: ${t.flagCount ?? 0} on the Writer draft, ${t.flagsAfter ?? t.flagCount ?? 0} on the kept iteration`);
  out.push(`  Lines changed by the refinement loop: ${t.modified ?? 0} of ${t.spoken ?? lines.length}`);
  out.push('');

  if (run.summaryConflict) {
    out.push(`WARNING (Not Blocked): SUMMARY CONFLICT: ${clean(run.summaryConflict)}`);
    out.push('');
  }
  if (run.budgetWarning) {
    out.push(`WARNING (Not Blocked): BUDGET: ${clean(run.budgetWarning)}`);
    out.push('');
  }

  out.push('REFINEMENT LOOP');
  const its = run.iterations || [];
  if (!its.length) out.push('  (this run was saved before the refinement loop)');
  for (const it of its) {
    const b = it.b?.skipped ? 'B skipped' : it.b?.error ? `B error (${clean(it.b.error)})` : `B ${it.b?.passed ? 'pass' : `${(it.b?.defects || []).length} defects`}`;
    const c = it.c?.skipped ? 'C skipped' : it.c?.error ? `C error (${clean(it.c.error)})` : `C ${it.c?.passed ? 'pass' : `${(it.c?.defects || []).length} defects`}, score ${it.c?.score ?? 0}/10`;
    out.push(`  Iteration ${it.n}${it.n === run.chosen ? ' (KEPT)' : ''}: A ${it.a?.hard?.length || 0} blocked, ${it.a?.soft?.length || 0} warnings; ${b}; ${c}; rank ${it.rank}`);
    for (const d of it.b?.defects || []) out.push(`    B L${d.lineNumber} ${d.code}: ${clean(d.reason)}`);
    for (const d of it.c?.defects || []) out.push(`    C L${d.lineNumber} ${d.code}: ${clean(d.reason)}`);
  }
  if (its.length) out.push(`  Exit: ${run.exit === 'passed' ? 'all three checkpoints passed' : `loop cap reached, kept iteration ${run.chosen}`}`);
  out.push('');

  out.push('WARNINGS (NOT BLOCKED)');
  if (!(run.showrunnerNotes || []).length) out.push('  (none)');
  (run.showrunnerNotes || []).forEach((n) => out.push(`  - ${clean(n)}`));
  out.push('');

  out.push('CHECKPOINT A (Writer draft)');
  out.push(...flagLines(run.flags));
  out.push('');
  out.push('CHECKPOINT A (kept iteration)');
  out.push(...flagLines(Array.isArray(run.flagsAfter) ? run.flagsAfter : []));
  out.push('');

  if (run.attemptLedger && run.attemptLedger.length) {
    out.push('ATTEMPT LEDGER (rejected phrasings)');
    run.attemptLedger.forEach((a) => out.push(`  Iteration ${a.iteration} L${a.lineNumber} ${a.speaker} [${(a.codes || []).join(', ')}]: ${clean(a.text)}`));
    out.push('');
  }

  if (run.scenePlan) {
    out.push('WRITER SCENE PLAN');
    out.push(`  Conversational spine: ${clean(run.scenePlan.conversationalSpine) || '(empty)'}`);
    out.push(`  Comedic turn: ${clean(run.scenePlan.comedicTurn) || '(empty)'}`);
    out.push(`  Fact pacing: ${clean(run.scenePlan.factPacing) || '(empty)'}`);
    out.push('');
  }

  out.push('WRITER CHAIN, PER LINE (lineJob -> knowledgeAndClarity -> referenceQuote -> raw draft)');
  for (const c of run.chain || []) {
    out.push(`  L${c.lineNumber} ${c.speaker}`);
    out.push(`    lineJob: ${clean(c.lineJob) || '(empty)'}`);
    out.push(`    -> knowledgeAndClarity: ${clean(c.knowledgeAndClarity) || '(empty)'}`);
    out.push(`    -> referenceQuote: ${clean(c.referenceQuote) || '(empty)'}`);
    out.push(`    -> raw draft: ${clean(c.raw) || '(empty)'}`);
    if (clean(c.final) !== clean(c.raw)) out.push(`    -> kept iteration: ${clean(c.final) || '(deleted)'}`);
  }
  return out.join('\n');
}

const asText = (v) => (v === undefined || v === null || v === '' ? '(none)' : typeof v === 'string' ? v : JSON.stringify(v, null, 2));

// Every request and response of the run, as one text. `fallbackRequest` is the current Writer request (used when the run
// was saved before stage4pipe2 and has no stored request).
export function fullPayloadText({ scene, run, fallbackRequest = '' }) {
  const raw = run?.payload || {};
  return [
    `SCRIPT STUDIO STAGE 4 FULL PAYLOAD: ${scene?.sceneId || 'scene'}${run?.at ? ` (${run.at})` : ''}`,
    '',
    '===== CALL #1 WRITER: REQUEST =====',
    asText(raw.writerRequest || fallbackRequest),
    '',
    '===== CALL #1 WRITER: RESPONSE =====',
    asText(raw.writerResponse),
    '',
    '===== CHECKPOINT B: REQUEST (iteration 1) =====',
    asText(raw.gateBRequest || raw.criticRequest),
    '',
    '===== CHECKPOINT C: REQUEST (iteration 1) =====',
    asText(raw.gateCRequest),
    '',
    '===== REPAIR PASS: REQUEST (last repair) =====',
    asText(raw.repairRequest),
    '',
    '===== DIAGNOSTIC SUMMARY =====',
    diagnosticSummary({ scene, run }),
  ].join('\n');
}

export function payloadFileName(scene) {
  const id = String(scene?.sceneId || 'scene').replace(/[^A-Za-z0-9_-]+/g, '_');
  return `${id}-payload.json`;
}

export function payloadJSON({ scene, run, fallbackRequest = '' }) {
  return JSON.stringify(
    {
      sceneId: scene?.sceneId || '',
      title: scene?.title || scene?.ledger?.singleBeat || '',
      exportedAt: new Date().toISOString(),
      finalLines: finalLinesOf(scene, run),
      run: run ? { ...run, payload: { ...(run.payload || {}), writerRequest: run.payload?.writerRequest || fallbackRequest } } : null,
    },
    null,
    2
  );
}
