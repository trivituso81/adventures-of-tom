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

  out.push('FINAL POLISHED LINES');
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
  out.push(`  Linter flags: ${t.flagCount ?? 0} before polish, ${t.flagsAfter ?? t.flagCount ?? 0} after polish`);
  out.push(`  Lines changed by the Critic: ${t.modified ?? 0} of ${t.spoken ?? lines.length}`);
  out.push('');

  if (run.summaryConflict) {
    out.push(`SUMMARY CONFLICT: ${clean(run.summaryConflict)}`);
    out.push('');
  }
  if (run.budgetWarning) {
    out.push(`BUDGET WARNING: ${clean(run.budgetWarning)}`);
    out.push('');
  }

  const p = run.polish || {};
  out.push('SHOWRUNNER CRITIC NOTES');
  if (!p.on) out.push('  Auto-Polish was off.');
  else if (p.error) out.push(`  Skipped: ${clean(p.error)}`);
  else if (p.rejected) out.push(`  Not applied: ${clean(p.rejected)}`);
  else if (!(run.showrunnerNotes || []).length) out.push('  The Critic changed nothing.');
  (run.showrunnerNotes || []).forEach((n) => out.push(`  - ${clean(n)}`));
  out.push('');

  out.push('STEP 3 LINTER FLAGS (Writer draft)');
  out.push(...flagLines(run.flags));
  out.push('');
  out.push('POST-CRITIC LINTER FLAGS (final lines)');
  out.push(...flagLines(Array.isArray(run.flagsAfter) ? run.flagsAfter : []));
  if ((run.blocked || []).length) {
    out.push('  Blocked Critic regressions (Writer line kept):');
    run.blocked.forEach((b) => out.push(`    L${b.lineNumber} ${b.code}: ${clean(b.message)}`));
  }
  out.push('');

  out.push('WRITER REASONING CHAIN, PER LINE (genericLine -> referenceQuote -> raw draft)');
  for (const c of run.chain || []) {
    out.push(`  L${c.lineNumber} ${c.speaker}`);
    out.push(`    genericLine: ${clean(c.genericLine) || '(empty)'}`);
    out.push(`    -> referenceQuote: ${clean(c.referenceQuote) || '(empty)'}`);
    out.push(`    -> raw draft: ${clean(c.raw) || '(empty)'}`);
    if (clean(c.final) !== clean(c.raw)) out.push(`    -> after polish: ${clean(c.final) || '(deleted)'}`);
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
    '===== CALL #2 CRITIC: REQUEST =====',
    asText(raw.criticRequest),
    '',
    '===== CALL #2 CRITIC: RESPONSE =====',
    asText(raw.criticResponse),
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
