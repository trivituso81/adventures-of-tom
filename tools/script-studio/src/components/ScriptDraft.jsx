// Stage 4: Script Draft (Focused Scene Room). Warm, natural spoken dialogue only. One scene on screen at a time.
// The Writer never gets the whole Vault: each call carries one scene's micro-context (see buildScenePayload).
import React, { useState, useMemo, useEffect } from 'react';
import { Sparkles, Lock, Unlock, RefreshCw, Plus, Trash2, Search, ChevronRight, Check, FastForward, Eraser } from 'lucide-react';
import { Btn, Drawer, GateBanner, EmptyState, AutoText, INPUT, ExceptionNote, ExceptionPill, WarningBanner, BlockedBadge, WarningPill, warningText } from './ui.jsx';
import { VALID_MOODS, VALID_POSES, MAX_LINE_CHARS, PAYLOAD_TOKEN_TARGET, EXCEPTIONS } from '../lib/constants.js';
import { uid } from '../lib/util.js';
import { lintScene, spokenCount } from '../lib/lint.js';
import { cooldownFor } from '../lib/context.js';
import {
  roomLabel,
  budgetOf,
  speakersOf,
  generateGate,
  applyDraft,
  applyLinePatches,
  setRunInfo,
  markDraftSynced,
  keepCurrentLines,
  setSceneLock,
  lockSceneNow,
  wipeChapterDrafts,
  hasEx,
  isProtectedLine,
  allowSceneException,
  allowLineException,
} from '../lib/pipeline.js';
import { ABOUT_LINE_COUNT } from '../lib/gates.js';
import { runDraft, runRewrite, scenePayload } from '../lib/runners.js';
import { LENS_CUSTOM_MAX, lensGroups, lensSelectValue, presetLens, customLens } from '../lib/lens.js';
import { parseLensBank } from '../lib/context.js';
import { docText } from '../lib/vault.js';
import { LENS_BANK_DOC } from '../lib/constants.js';
import { money } from '../lib/telemetry.js';
import { diagnosticSummary, fullPayloadText, payloadJSON, payloadFileName } from '../lib/diagnostic.js';
import { DIRECTIONS, DIRECTION_PRESETS, DIRECTION_MAX, emptyDirection, directionActive, toggleDirectionPill } from '../lib/direction.js';

const DOT = {
  empty: ['Empty', 'bg-slate-600'],
  drafted: ['Drafted', 'bg-sky-400'],
  locked: ['Locked', 'bg-emerald-400'],
  stale: ['Out of Sync', 'bg-amber-400'],
};

// One sentence about what the refinement loop did, for the toast after a run.
function polishNote(run) {
  if (!run || !run.polish?.on) return ' The refinement loop is off (Checkpoint A only).';
  const its = run.iterations || [];
  if (run.exit === 'passed') return ` Passed all three checkpoints in ${its.length} iteration${its.length === 1 ? '' : 's'}.`;
  const warns = (run.showrunnerNotes || []).length;
  return ` Kept iteration ${run.chosen} of ${its.length}${warns ? ` with ${warns} warning${warns === 1 ? '' : 's'} (not blocked)` : ''}.`;
}

const CHAIN = [
  ['lineJob', 'Line job'],
  ['knowledgeAndClarity', 'Knowledge and clarity'],
];

// The chapter-level Refinement Telemetry strip: loops per scene and the defect codes the loop met (ssarch1).
function RefinementTelemetry({ scenes }) {
  const runs = scenes.map((s) => s.run4).filter((r) => r && Array.isArray(r.iterations) && r.iterations.length);
  if (!runs.length) return null;
  const loops = runs.reduce((n, r) => n + r.iterations.length, 0);
  const passed = runs.filter((r) => r.exit === 'passed').length;
  const codes = new Map();
  for (const r of runs) {
    for (const it of r.iterations) {
      for (const e of [...(it.a?.hard || []), ...(it.a?.soft || []), ...(it.b?.defects || []), ...(it.c?.defects || [])]) codes.set(e.code, (codes.get(e.code) || 0) + 1);
    }
  }
  const top = [...codes.entries()].sort((a, b) => b[1] - a[1]);
  const cost = runs.reduce((t, r) => (r.telemetry?.cost === null || r.telemetry?.cost === undefined ? t : t + r.telemetry.cost), 0);
  return (
    <div className="rounded-xl border border-slate-700 bg-slate-900/60 px-4 py-2.5 text-[11px] text-slate-300 flex flex-wrap items-center gap-x-4 gap-y-1" data-testid="refinement-telemetry">
      <span className="font-semibold text-slate-100">Refinement Telemetry</span>
      <span>
        {runs.length} scene{runs.length === 1 ? '' : 's'} refined · average <strong data-testid="avg-loops">{(loops / runs.length).toFixed(1)}</strong> loops per scene · {passed} passed all checkpoints, {runs.length - passed} kept with warnings
      </span>
      <span>Estimated cost {money(cost)}</span>
      {top.length > 0 && (
        <span className="flex flex-wrap gap-1" data-testid="defect-codes">
          {top.slice(0, 10).map(([c, n]) => (
            <span key={c} className="px-1.5 py-0.5 rounded bg-slate-800 font-mono text-[10px]">
              {c} {n}
            </span>
          ))}
        </span>
      )}
    </div>
  );
}

// Copies text to the clipboard. Falls back to a hidden text box where the Clipboard API is blocked (older Safari, http).
async function copyText(text) {
  try {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return true;
    }
  } catch {
    /* fall through */
  }
  try {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.select();
    const ok = document.execCommand('copy');
    document.body.removeChild(ta);
    return ok;
  } catch {
    return false;
  }
}

// The three export buttons at the top of Inspect Payload (stage4pipe2).
function PayloadActions({ scene, run, fallbackRequest, toast }) {
  const [copied, setCopied] = useState('');
  const flash = (id) => {
    setCopied(id);
    setTimeout(() => setCopied((c) => (c === id ? '' : c)), 1600);
  };
  const doCopy = async (id, text) => {
    const ok = await copyText(text);
    if (ok) flash(id);
    else if (toast) toast('Copy was blocked by the browser. Use Download JSON instead.', 'error');
  };
  const download = () => {
    const blob = new Blob([payloadJSON({ scene, run, fallbackRequest })], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = payloadFileName(scene);
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  const btn = 'px-2.5 py-1.5 rounded-md border text-[11px] font-semibold';
  return (
    <div className="flex flex-wrap items-center gap-2" data-testid="payload-actions">
      <button type="button" onClick={() => doCopy('diag', diagnosticSummary({ scene, run }))} className={`${btn} border-emerald-400 bg-emerald-600/80 text-white`} data-testid="copy-diagnostic">
        {copied === 'diag' ? 'Copied!' : 'Copy Diagnostic Summary'}
      </button>
      <button type="button" onClick={() => doCopy('full', fullPayloadText({ scene, run, fallbackRequest }))} className={`${btn} border-slate-600 text-slate-200`} data-testid="copy-full">
        {copied === 'full' ? 'Copied!' : 'Copy Full Payload'}
      </button>
      <button type="button" onClick={download} className={`${btn} border-slate-600 text-slate-200`} data-testid="download-json">
        Download JSON
      </button>
    </div>
  );
}

// An amber WARNING when Checkpoint C found the locked Stage 2 or 3 plan fighting State Carried In or a relationship.
function ConflictBanner({ text, testId, onDismiss }) {
  if (!text) return null;
  return <WarningBanner text={`Summary conflict: ${text} Adjust the Stage 2 row or the Stage 3 summary, then draft again`} testId={testId} actions={onDismiss ? [{ label: 'Dismiss', onClick: onDismiss, testId: 'dismiss-conflict' }] : []} />;
}

// What the last run did: the Writer's per-line chain, the linter, the Critic's notes and the run telemetry.
function RunInfo({ run }) {
  const t = run.telemetry;
  const tok = (n) => n.toLocaleString();
  return (
    <section className="space-y-3 border-t border-slate-800 pt-3" data-testid="run-info">
      <h3 className="text-xs font-bold uppercase tracking-wider text-emerald-300">Last run ({run.mode === 'rewrite' ? 'Rewrite Unlocked Lines' : 'Draft Scene'}, {new Date(run.at).toLocaleTimeString()})</h3>

      <div className="rounded-lg border border-emerald-500/30 bg-emerald-950/20 px-3 py-2 text-xs text-emerald-100 space-y-1" data-testid="run-telemetry">
        <div className="font-semibold">Run Telemetry</div>
        <table className="w-full text-[11px]">
          <thead>
            <tr className="text-emerald-300/80 text-left">
              <th>Call</th>
              <th>Model</th>
              <th className="text-right">Input</th>
              <th className="text-right">Cached</th>
              <th className="text-right">Output</th>
              <th className="text-right">Cost</th>
            </tr>
          </thead>
          <tbody>
            {t.calls.map((c, ci) => (
              <tr key={`${c.role}-${ci}`} data-testid="telemetry-call">
                <td>{c.role}</td>
                <td className="font-mono">{c.model}</td>
                <td className="text-right font-mono" data-testid="tel-input">{tok(c.usage.input + c.usage.cacheWrite)}</td>
                <td className="text-right font-mono" data-testid="tel-cached">{tok(c.usage.cacheRead)}</td>
                <td className="text-right font-mono" data-testid="tel-output">{tok(c.usage.output)}</td>
                <td className="text-right font-mono">{money(c.cost)}</td>
              </tr>
            ))}
          </tbody>
        </table>
        <div data-testid="tel-summary">
          Estimated run cost <strong data-testid="tel-cost">{money(t.cost)}</strong>
          {t.unpriced.length ? ` (not priced: ${t.unpriced.join(', ')})` : ''} · Checkpoint A items <strong data-testid="tel-flags">{t.flagCount}</strong> (<span data-testid="tel-flags-after">{t.flagsAfter ?? t.flagCount}</span> on the kept iteration) · the loop changed <strong data-testid="tel-modified">{t.modified}</strong> of {t.spoken} lines
          {t.saved ? ` · caching saved about ${money(t.saved)}` : ''}
        </div>
      </div>

      <ConflictBanner text={run.summaryConflict} testId="run-summary-conflict" />

      {run.budgetWarning && <WarningBanner text={`Budget: ${run.budgetWarning}`} testId="run-budget-warning" />}

      <div className="rounded-lg border border-violet-500/30 bg-violet-950/20 px-3 py-2 text-xs text-violet-100 space-y-1.5" data-testid="run-polish">
        <div className="font-semibold">Refinement loop {run.polish?.on ? `(${(run.iterations || []).length} iteration${(run.iterations || []).length === 1 ? '' : 's'}, ${run.exit === 'passed' ? 'passed' : `kept iteration ${run.chosen}`})` : '(off: Checkpoint A only)'}</div>
        {(run.iterations || []).length > 0 ? (
          <table className="w-full text-[11px]" data-testid="run-iterations">
            <thead>
              <tr className="text-violet-300/80 text-left">
                <th>#</th>
                <th>A blocked</th>
                <th>A warnings</th>
                <th>B</th>
                <th>C</th>
                <th className="text-right">Rank</th>
              </tr>
            </thead>
            <tbody>
              {run.iterations.map((it) => (
                <tr key={it.n} className={it.n === run.chosen ? 'text-white font-semibold' : ''} data-testid="run-iteration">
                  <td>{it.n}{it.n === run.chosen ? ' kept' : ''}</td>
                  <td>{it.a?.hard?.length || 0}</td>
                  <td>{it.a?.soft?.length || 0}</td>
                  <td>{it.b?.skipped ? 'skipped' : it.b?.error ? 'error' : it.b?.passed ? 'pass' : `${(it.b?.defects || []).length} defects`}</td>
                  <td>{it.c?.skipped ? 'skipped' : it.c?.error ? 'error' : `${it.c?.passed ? 'pass' : `${(it.c?.defects || []).length} defects`}, ${it.c?.score ?? 0}/10`}</td>
                  <td className="text-right font-mono">{it.rank}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div className="text-[11px] text-violet-200/80">This run was saved before the refinement loop.</div>
        )}
        {(run.iterations || []).map((it) =>
          [...(it.b?.defects || []).map((d) => ['B', d]), ...(it.c?.defects || []).map((d) => ['C', d])].length ? (
            <div key={`d${it.n}`} className="text-[11px] text-violet-200/90" data-testid="run-defects">
              <span className="font-semibold">Iteration {it.n}:</span>{' '}
              {[...(it.b?.defects || []).map((d) => `B L${d.lineNumber} ${d.code}`), ...(it.c?.defects || []).map((d) => `C L${d.lineNumber} ${d.code}`)].join(' · ')}
            </div>
          ) : null
        )}
        {(run.attemptLedger || []).length > 0 && (
          <details className="text-[11px] text-violet-200/90" data-testid="run-ledger">
            <summary className="cursor-pointer">Attempt ledger ({run.attemptLedger.length} rejected phrasings)</summary>
            <ul className="list-disc pl-4 space-y-0.5 mt-1">
              {run.attemptLedger.map((a, i) => (
                <li key={i}>
                  Iteration {a.iteration} L{a.lineNumber} {a.speaker} [{(a.codes || []).join(', ')}]: {a.text}
                </li>
              ))}
            </ul>
          </details>
        )}
      </div>

      {(run.showrunnerNotes || []).length > 0 && (
        <ul className="rounded-lg border border-amber-500/40 bg-amber-950/30 px-3 py-2 text-[11px] text-amber-100 space-y-0.5" data-testid="run-notes">
          {run.showrunnerNotes.map((n, i) => (
            <li key={i}>{warningText(n)}</li>
          ))}
        </ul>
      )}

      <div className="rounded-lg border border-slate-700 bg-slate-950/50 px-3 py-2 text-xs space-y-1" data-testid="run-flags">
        <div className="font-semibold text-slate-200">Checkpoint A on the kept iteration</div>
        {(run.flagsAfter || []).length ? (
          <ul className="text-[11px] space-y-0.5">
            {run.flagsAfter.map((f, i) => (
              <li key={i} className={f.severity === 'error' ? 'text-rose-300' : 'text-amber-200'} data-testid="run-flag">
                L{f.lineNumber} {f.severity === 'error' ? 'BLOCKED' : 'WARNING (Not Blocked)'} {f.code}: {f.message}
              </li>
            ))}
          </ul>
        ) : (
          <div className="text-[11px] text-emerald-300" data-testid="run-flags-none">No BLOCKED items, no warnings.</div>
        )}
      </div>

      {run.scenePlan && (
        <div className="rounded-lg border border-slate-700 bg-slate-950/50 px-3 py-2 text-[11px] text-slate-300 space-y-0.5" data-testid="run-scene-plan">
          <div className="font-semibold text-slate-200 text-xs">Writer scene plan</div>
          <div><span className="text-slate-500">Conversational spine:</span> {run.scenePlan.conversationalSpine || '(empty)'}</div>
          <div><span className="text-slate-500">Comedic turn:</span> {run.scenePlan.comedicTurn || '(empty)'}</div>
          <div><span className="text-slate-500">Fact pacing:</span> {run.scenePlan.factPacing || '(empty)'}</div>
        </div>
      )}

      <div className="space-y-2" data-testid="run-chain">
        <div className="text-xs font-semibold text-slate-200">Writer chain, per line (line job, knowledge and clarity, referenceQuote, then the raw draft)</div>
        {run.chain.map((c) => (
          <div key={c.lineNumber} className="rounded-lg border border-slate-800 bg-slate-950/50 px-3 py-2 text-xs" data-testid="chain-line">
            <div className="text-slate-200">
              L{c.lineNumber} {c.speaker}: <span className="text-slate-400">{c.final}</span>
            </div>
            <div className="mt-2 space-y-1 text-[11px] text-slate-300">
              {CHAIN.map(([k, label]) => (
                <div key={k}>
                  <span className="text-slate-500">{label}:</span> {c[k] || '(empty)'}
                </div>
              ))}
              <div data-testid="chain-quote">
                <span className="text-slate-500">&rarr; referenceQuote:</span> {c.referenceQuote || '(empty)'}
              </div>
              <div data-testid="chain-raw">
                <span className="text-slate-500">&rarr; raw draft:</span> {c.raw || '(empty)'}
              </div>
              {c.final !== c.raw && (
                <div data-testid="chain-final">
                  <span className="text-slate-500">&rarr; kept iteration:</span> {c.final}
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

export default function ScriptDraft({ ctx }) {
  const { chapter, busy, sync, bannedWords } = ctx;
  const gate = generateGate(chapter, 'draft');
  const scenes = chapter.scenes;
  const keepable = sync.filter((r) => r.draft === 'stale' && r.ledger === 'ok' && r.summary === 'ok').length;
  const activeIdx = Math.max(0, scenes.findIndex((s) => s.id === ctx.activeSceneId));
  const scene = scenes[activeIdx] || null;
  const rep = scene ? sync[activeIdx] : null;
  const [payloadOpen, setPayloadOpen] = useState(false);
  const [payloadMode, setPayloadMode] = useState('draft');
  const [dirTick, setDirTick] = useState(0);
  const [dirHint, setDirHint] = useState('');
  const dirOf = (key) => DIRECTIONS.get(key) || emptyDirection();
  const setDir = (key, d) => {
    if (directionActive(d)) DIRECTIONS.set(key, d);
    else DIRECTIONS.delete(key);
    setDirTick((n) => n + 1);
  };

  useEffect(() => {
    if (scene && ctx.activeSceneId !== scene.id) ctx.setActiveSceneId(scene.id);
  }, [scene?.id]);

  const payload = useMemo(() => {
    if (!payloadOpen || !scene) return null;
    try {
      return { ok: scenePayload({ vaultDocs: ctx.vaultDocs, chapter, sceneKey: scene.id, dials: ctx.dials, bannedWords, direction: dirOf(scene.id), mode: payloadMode }) };
    } catch (err) {
      return { error: err.message };
    }
  }, [payloadOpen, payloadMode, scene, chapter, ctx.vaultDocs, ctx.dials, bannedWords, dirTick]);

  // The speaker-first Delivery Lens groups read the canonical comps from delivery-lenses.json when it is loaded.
  const bestFit = useMemo(() => parseLensBank(docText(ctx.vaultDocs, LENS_BANK_DOC))?.bestFit || null, [ctx.vaultDocs]);

  if (!scene) {
    return (
      <div className="space-y-4" data-testid="stage-draft">
        <GateBanner gate={gate} />
        <EmptyState title="No scenes yet">Stages 1 to 3 build the scenes. Dialogue is drafted here, one focused scene at a time.</EmptyState>
      </div>
    );
  }

  const budget = budgetOf(scene);
  const count = spokenCount(scene);
  const locked = Boolean(scene.draftLocked);
  const upstreamOk = rep.ledger === 'ok' && rep.summary === 'ok';
  const anyLineLocked = scene.lines.some((l) => isProtectedLine(l));
  // ssarch1: the linter on this scene as the loop sees it (WHO & WHY and the chapter trait cooldown included). Red is
  // BLOCKED, amber is a WARNING; a guardrail with Approve Exception is shown as its own note.
  const sceneLint = lintScene(scene.lines, bannedWords, { budgetMax: budget.max, chapterNumber: chapter.number, budgetApproved: hasEx(scene, 'LINE_BUDGET'), speakers: speakersOf(scene), cooldown: cooldownFor(chapter, scene.id).groups });
  const lintAt = (idx) => sceneLint.filter((e) => e.lineIndex === idx && !['LINE_BUDGET', 'LINE_CAP_HARD', 'SECOND_LONG_SCENE'].includes(e.code));

  const editScene = (fn) => ctx.apply((ch) => ({ ...ch, scenes: ch.scenes.map((s) => (s.id === scene.id ? fn(s) : s)) }));
  const updateLine = (lineId, patch) => editScene((s) => ({ ...s, lines: s.lines.map((l) => (l.id === lineId ? { ...l, ...patch } : l)) }));
  const addLine = (afterIdx, type = 'dialogue') =>
    ctx.apply((ch) => {
      const wasEmpty = (ch.scenes.find((s) => s.id === scene.id)?.lines || []).length === 0;
      const next = {
        ...ch,
        scenes: ch.scenes.map((s) => {
          if (s.id !== scene.id) return s;
          const lines = [...s.lines];
          const prev = lines[afterIdx];
          const who = speakersOf(s).find((n) => n.toLowerCase() !== String(prev?.speaker || '').toLowerCase()) || speakersOf(s)[0] || 'Tom';
          lines.splice(afterIdx + 1, 0, { id: uid('line'), type, speaker: type === 'action' ? '' : who, mood: 'none', text: '', locked: false, flags: [], customNote: '' });
          return { ...s, lines };
        }),
      };
      return wasEmpty ? markDraftSynced(next, scene.id) : next;
    });

  const draftOne = async (sceneKey) => {
    const st = ctx.getState();
    const r = await runDraft({ api: ctx.api, vaultDocs: st.vaultDocs, chapter: ctx.getChapter(), sceneKey, dials: ctx.dials, bannedWords, direction: dirOf(sceneKey) });
    ctx.apply((ch) => setRunInfo(applyDraft(ch, sceneKey, r.lines), sceneKey, r.run));
    return r;
  };

  const draftScene = () =>
    ctx.run(`Stage 4: drafting ${scene.sceneId}...`, async () => {
      const r = await draftOne(scene.id);
      ctx.toast(`${r.lines.length} spoken lines (${r.payload.tokens.toLocaleString()} tokens of micro-context).${polishNote(r.run)}${r.dropped ? ` Dropped ${r.dropped} line${r.dropped === 1 ? '' : 's'} that were not spoken dialogue.` : ''}`);
    });

  const nextEmpty = scenes.filter((s, i) => sync[i].draft === 'empty').slice(0, 3);
  const draftNext3 = () =>
    ctx.run('Stage 4: drafting the next scenes...', async () => {
      let done = 0;
      for (const target of nextEmpty) {
        ctx.setStatus(`Stage 4: drafting ${target.sceneId} (${done + 1} of ${nextEmpty.length})...`);
        await draftOne(target.id);
        done++;
        ctx.setActiveSceneId(target.id);
      }
      ctx.toast(`Drafted ${done} scene${done === 1 ? '' : 's'}, each one carrying the last 2 lines of the scene before it.`);
    });

  const rewrite = () =>
    ctx.run(`Stage 4: rewriting the unlocked lines of ${scene.sceneId}...`, async () => {
      const st = ctx.getState();
      const r = await runRewrite({ api: ctx.api, vaultDocs: st.vaultDocs, chapter: ctx.getChapter(), sceneKey: scene.id, dials: ctx.dials, bannedWords, direction: dirOf(scene.id) });
      // The loop returns the whole scene; every [LOCKED] line in it is the scene's own line object, untouched.
      ctx.apply((ch) => setRunInfo(applyDraft(ch, scene.id, r.lines, 'Before Rewrite'), scene.id, r.run));
      ctx.toast(`Rewrote ${r.changed} unlocked line${r.changed === 1 ? '' : 's'}. Locked lines were not touched.${polishNote(r.run)}`);
    });

  // Lock Scene never waits on a WARNING: an Out of Sync scene is locked with every line kept and stamped in step.
  const toggleLock = () => {
    if (!locked) {
      ctx.apply((ch) => lockSceneNow(ch, scene.id));
      return ctx.toast(
        rep.draft === 'stale'
          ? upstreamOk
            ? `${scene.sceneId} locked and marked in sync. No line was changed.`
            : `${scene.sceneId} locked. WARNING (Not Blocked): its row or summary is still Out of Sync in Stage 2 or 3.`
          : `${scene.sceneId} locked. It is ready for Polish & QA.`
      );
    }
    ctx.apply((ch) => setSceneLock(ch, scene.id, false));
    return ctx.toast(`${scene.sceneId} unlocked.`);
  };

  const drafted = scenes.filter((s) => (s.lines || []).length || s.draftLocked || s.run4).length;
  const wipe = () =>
    ctx.confirm({
      title: 'Wipe Chapter Drafts?',
      message: `This clears the lines, locks, audits and run data of all ${scenes.length} scenes in ${chapter.label} (${drafted} have a draft). Stages 0 to 3 (spine, beats, rows, summaries) are kept, and each scene's old lines stay under Earlier versions.`,
      confirmLabel: 'Wipe Chapter Drafts',
      onConfirm: () => {
        ctx.apply((ch) => wipeChapterDrafts(ch));
        ctx.toast(`Wiped the drafts of ${chapter.label}. Stages 0 to 3 were not touched.`);
      },
    });

  const restore = (snapId) => {
    const snap = (scene.history || []).find((h) => h.id === snapId);
    if (!snap) return;
    ctx.apply((ch) => applyDraft(ch, scene.id, JSON.parse(JSON.stringify(snap.lines)), 'Before restore'));
    ctx.toast('Earlier version restored.');
  };

  return (
    <div className="space-y-4" data-testid="stage-draft">
      <GateBanner gate={gate} />
      <RefinementTelemetry scenes={scenes} />
      {keepable > 0 && (
        <WarningBanner
          text={`Out of Sync: ${sync.filter((r) => r.draft === 'stale').length} drafted scene${sync.filter((r) => r.draft === 'stale').length === 1 ? '' : 's'} changed upstream after the lines were written. The lines are kept`}
          testId="draft-chapter-outofsync"
          actions={[{ label: 'Keep Current Lines (Mark Synced)', testId: 'keep-all-lines', onClick: () => { ctx.apply((ch) => keepCurrentLines(ch)); ctx.toast(`Marked ${keepable} scene${keepable === 1 ? '' : 's'} in sync. No line was changed.`); } }]}
        />
      )}
      <div className="grid grid-cols-1 md:grid-cols-[12.5rem_1fr] gap-4">
        {/* Slim left rail */}
        <nav className="bg-slate-900/60 border border-slate-800 rounded-xl p-2 flex md:block items-center gap-2 md:space-y-2 md:sticky md:top-28 md:self-start md:max-h-[calc(100vh-9rem)] md:overflow-y-auto min-w-0" data-testid="scene-rail">
          <Btn kind="primary" icon={FastForward} disabled={busy || !gate.ok || nextEmpty.length === 0} onClick={draftNext3} className="md:w-full justify-center shrink-0" data-testid="draft-next-3" title={gate.reason || 'Drafts the next 3 empty scenes in order'}>
            Draft Next 3
          </Btn>
          <ul className="flex md:block gap-1 md:space-y-0.5 overflow-x-auto min-w-0">
            {scenes.map((s, i) => {
              const [label, dot] = DOT[sync[i].draft];
              return (
                <li key={s.id} className="shrink-0">
                  <button
                    type="button"
                    onClick={() => ctx.setActiveSceneId(s.id)}
                    data-testid="rail-scene"
                    data-status={sync[i].draft}
                    title={label}
                    className={`w-full flex items-center gap-2 px-2 py-1.5 rounded-lg text-left text-xs transition ${s.id === scene.id ? 'bg-indigo-600/30 text-white' : 'text-slate-300 hover:bg-slate-800'}`}
                  >
                    <span className={`w-2 h-2 rounded-full shrink-0 ${dot}`} />
                    <span className="font-mono text-[10px] text-slate-500 w-4">{i + 1}</span>
                    <span className="truncate max-w-[9rem] md:max-w-none">{s.title || s.sceneId}</span>
                  </button>
                </li>
              );
            })}
          </ul>
          <div className="hidden md:flex px-2 pt-1 flex-wrap gap-x-3 gap-y-1 text-[10px] text-slate-500 border-t border-slate-800">
            {Object.values(DOT).map(([label, dot]) => (
              <span key={label} className="inline-flex items-center gap-1">
                <span className={`w-1.5 h-1.5 rounded-full ${dot}`} /> {label}
              </span>
            ))}
          </div>
        </nav>

        {/* Main canvas: the active scene only */}
        <section className="space-y-3 min-w-0" data-testid="scene-room">
          <header className="bg-slate-900/70 border border-slate-800 rounded-xl px-4 py-3 space-y-1.5" data-testid="context-header">
            <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
              <h2 className="text-xs font-bold uppercase tracking-wider text-indigo-300" data-testid="ctx-map">{roomLabel(scene) || 'No map room'}</h2>
              <span className="text-[11px] text-slate-500">
                {scene.sceneId} · {scene.title}
              </span>
              <span className="flex-1" />
              <span
                className={`text-[11px] font-mono px-2 py-0.5 rounded ${count > budget.max ? (hasEx(scene, 'LINE_BUDGET') ? 'bg-slate-800 text-amber-200' : 'bg-amber-500/15 text-amber-300') : 'bg-slate-800 text-slate-300'}`}
                data-testid="budget-counter"
              >
                {count} of {budget.max} lines
              </span>
              <button type="button" onClick={() => setPayloadOpen(true)} className="inline-flex items-center gap-1 text-[11px] text-slate-400 hover:text-indigo-300" data-testid="inspect-payload">
                <Search className="w-3 h-3" /> Inspect Payload
              </button>
            </div>
            <p className={`text-sm ${scene.summary ? 'text-slate-200' : 'text-slate-600 italic'}`} data-testid="ctx-summary">
              {scene.summary || 'No functional summary yet (Stage 3).'}
            </p>
          </header>
          <ConflictBanner
            text={scene.run4?.conflictDismissed || (hasEx(scene, 'LINE_BUDGET') && ABOUT_LINE_COUNT.test(scene.run4?.summaryConflict || '')) ? '' : scene.run4?.summaryConflict}
            testId="summary-conflict"
            onDismiss={() => editScene((s) => ({ ...s, run4: { ...s.run4, conflictDismissed: true } }))}
          />
          {scene.run4?.budgetWarning && !scene.run4?.budgetDismissed && !(hasEx(scene, 'LINE_BUDGET') && ABOUT_LINE_COUNT.test(scene.run4.budgetWarning)) && (
            <WarningBanner
              text={`budgetWarning: ${scene.run4.budgetWarning}`}
              testId="budget-warning"
              actions={[
                { label: 'Approve Exception', testId: 'budget-approve', onClick: () => ctx.apply((ch) => allowSceneException(ch, scene.id, 'LINE_BUDGET', true)) },
                { label: 'Dismiss', testId: 'budget-dismiss', onClick: () => editScene((s) => ({ ...s, run4: { ...s.run4, budgetDismissed: true } })) },
              ]}
            />
          )}
          {scene.run4 && scene.run4.exit && scene.run4.exit !== 'passed' && (scene.run4.showrunnerNotes || []).length > 0 && !scene.run4.notesDismissed && (
            <WarningBanner
              text={`The refinement loop kept iteration ${scene.run4.chosen} of ${(scene.run4.iterations || []).length} with ${scene.run4.showrunnerNotes.length} open item${scene.run4.showrunnerNotes.length === 1 ? '' : 's'}. See Inspect Payload. Lock Scene and editing stay open`}
              testId="loop-warning"
              actions={[{ label: 'Dismiss', testId: 'loop-dismiss', onClick: () => editScene((s) => ({ ...s, run4: { ...s.run4, notesDismissed: true } })) }]}
            />
          )}

          {count > budget.max && !hasEx(scene, 'LINE_BUDGET') && (
            <ExceptionNote
              message={`${count} spoken lines on a ${budget.min} to ${budget.max} line budget. Cut lines, raise the budget in Stage 2, or allow it for this scene.`}
              onAllow={() => ctx.apply((ch) => allowSceneException(ch, scene.id, 'LINE_BUDGET', true))}
            />
          )}
          {(hasEx(scene, 'LINE_BUDGET') || hasEx(scene, 'EXTRA_TURNING')) && (
            <div className="flex flex-wrap gap-2" data-testid="scene-exceptions">
              {hasEx(scene, 'LINE_BUDGET') && <ExceptionPill label={EXCEPTIONS.LINE_BUDGET} onUndo={() => ctx.apply((ch) => allowSceneException(ch, scene.id, 'LINE_BUDGET', false))} />}
              {hasEx(scene, 'EXTRA_TURNING') && <ExceptionPill label={EXCEPTIONS.EXTRA_TURNING} onUndo={() => ctx.apply((ch) => allowSceneException(ch, scene.id, 'EXTRA_TURNING', false))} />}
            </div>
          )}

          {rep.draft === 'stale' && (
            <WarningBanner
              text={`Out of Sync: this scene's beat, row or summary changed after these lines were written. The lines are kept.${upstreamOk ? '' : ' Its row or summary is itself stale in Stage 2 or 3; Lock Scene still works'}`}
              testId="draft-outofsync"
              actions={[
                ...(upstreamOk ? [{ label: 'Keep Current Lines (Mark Synced)', testId: 'mark-draft-synced', onClick: () => ctx.apply((ch) => keepCurrentLines(ch, scene.id)) }] : []),
                ...(!locked ? [{ label: 'Lock Scene', testId: 'lock-from-warning', onClick: toggleLock }] : []),
              ]}
            />
          )}

          {/* Dialogue stack */}
          {scene.lines.length === 0 ? (
            <EmptyState title={`${scene.sceneId} has no lines yet`}>
              Press <strong>Draft Scene</strong>, or add a line by hand.
            </EmptyState>
          ) : (
            <div className="space-y-2" data-testid="dialogue-stack">
              {scene.lines.map((line, idx) => {
                const isDialogue = (line.type || 'dialogue') === 'dialogue';
                const len = (line.text || '').length;
                const all = lintAt(idx);
                const blockedHere = all.filter((w) => !w.soft);
                const warnings = all.filter((w) => w.soft && !w.ex);
                const guard = all.find((w) => w.ex === 'ACTION_LINE');
                const guardOk = guard && hasEx(line, guard.ex);
                const hot = ctx.highlight && ctx.highlight.sceneId === scene.id && ctx.highlight.idx === idx;
                const frozen = locked || line.locked;
                return (
                  <div
                    key={line.id}
                    id={`line-card-${idx}`}
                    data-testid="line-card"
                    className={`rounded-xl border p-3 transition ${hot ? 'bg-indigo-950/40 border-indigo-400 ring-2 ring-indigo-500/30' : line.locked ? 'bg-slate-900/90 border-emerald-500/35' : 'bg-slate-900/55 border-slate-800/90'}`}
                  >
                    <div className="flex flex-wrap items-center gap-1.5 mb-2">
                      <span className="font-mono text-[11px] font-bold px-1.5 py-0.5 rounded bg-slate-800 text-indigo-300">L{idx + 1}</span>
                      {!isDialogue && <span className={`text-[10px] uppercase px-1.5 py-0.5 rounded ${guardOk ? 'bg-slate-800 text-slate-300' : 'bg-amber-500/15 text-amber-300'}`}>{line.type}</span>}
                      <input
                        type="text"
                        list="aot-cast-datalist"
                        value={line.speaker}
                        disabled={frozen}
                        onChange={(e) => updateLine(line.id, { speaker: e.target.value })}
                        placeholder="Speaker"
                        aria-label="Speaker"
                        data-testid="line-speaker"
                        className={`${INPUT} !w-28 !py-1 !text-xs font-semibold`}
                      />
                      <select
                        value={line.mood || 'none'}
                        disabled={frozen}
                        onChange={(e) => updateLine(line.id, { mood: e.target.value })}
                        aria-label="Emotion"
                        data-testid="line-emotion"
                        className={`${INPUT} !w-auto !py-1 !text-xs`}
                      >
                        <option value="none">no emotion</option>
                        <optgroup label="Emotions">
                          {VALID_MOODS.map((m) => (
                            <option key={m} value={m}>
                              {m}
                            </option>
                          ))}
                        </optgroup>
                        <optgroup label="Poses">
                          {VALID_POSES.map((m) => (
                            <option key={m} value={m}>
                              {m}
                            </option>
                          ))}
                        </optgroup>
                      </select>
                      {isDialogue && (
                        <>
                          <select
                            value={lensSelectValue(line.lens)}
                            disabled={frozen}
                            onChange={(e) => {
                              const v = e.target.value;
                              updateLine(line.id, { lens: v === 'auto' ? '' : v === 'custom' ? customLens(String(line.lens || '').startsWith('custom:') ? String(line.lens).slice(7) : '') : presetLens(v) });
                            }}
                            aria-label="Delivery Lens"
                            title="Delivery Lens: reshape this line's delivery. Used by Rewrite Unlocked Lines."
                            data-testid="line-lens"
                            className={`${INPUT} !w-auto !py-1 !text-xs ${line.lens ? '!border-indigo-400/60 !text-indigo-200' : ''}`}
                          >
                            <option value="auto">Auto (Character Default)</option>
                            {lensGroups(line.speaker, bestFit).map((g) => (
                              <optgroup key={g.key} label={g.label} data-testid={`lens-group-${g.key}`}>
                                {g.presets.map((p) => (
                                  <option key={p.id} value={p.id}>
                                    {p.label} ({p.desc})
                                  </option>
                                ))}
                              </optgroup>
                            ))}
                            <option value="custom">Custom...</option>
                          </select>
                          {lensSelectValue(line.lens) === 'custom' && (
                            <input
                              type="text"
                              value={String(line.lens || '').slice(7)}
                              maxLength={LENS_CUSTOM_MAX}
                              disabled={frozen}
                              onChange={(e) => updateLine(line.id, { lens: customLens(e.target.value) })}
                              placeholder="e.g., tired NY deli regular"
                              aria-label="Custom delivery type"
                              data-testid="line-lens-custom"
                              className={`${INPUT} !w-48 !py-1 !text-xs`}
                            />
                          )}
                          {line.lens && (
                            <button type="button" disabled={frozen} onClick={() => updateLine(line.id, { lens: '' })} title="Reset the Delivery Lens to Auto" aria-label="Reset Delivery Lens to Auto" data-testid="line-lens-reset" className="px-1.5 py-0.5 rounded-md text-[11px] text-slate-400 border border-slate-800 hover:text-slate-200">
                              Auto
                            </button>
                          )}
                        </>
                      )}
                      <span className={`text-[11px] font-mono px-1.5 py-0.5 rounded ${!isDialogue ? 'text-slate-400 bg-slate-800' : len <= MAX_LINE_CHARS ? 'text-emerald-300 bg-emerald-500/15' : 'text-rose-300 bg-rose-500/15'}`} data-testid="char-count">
                        {len} / {MAX_LINE_CHARS}
                      </span>
                      <span className="flex-1" />
                      <button
                        type="button"
                        onClick={() => updateLine(line.id, { locked: !line.locked })}
                        disabled={locked}
                        title={line.locked ? 'Line is locked: rewrites leave it alone' : 'Lock this line so rewrites leave it alone'}
                        data-testid="line-lock"
                        aria-pressed={Boolean(line.locked)}
                        className={`inline-flex items-center gap-1 px-2 py-1 rounded-md text-[11px] font-medium border transition disabled:opacity-40 ${line.locked ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/40' : 'bg-slate-950 text-slate-400 border-slate-800 hover:text-slate-200'}`}
                      >
                        {line.locked ? <Lock className="w-3 h-3" /> : <Unlock className="w-3 h-3" />}
                        {line.locked ? 'Locked' : 'Lock'}
                      </button>
                      {!frozen && (
                        <>
                          <button type="button" title="Add a line below" onClick={() => addLine(idx)} className="p-1.5 rounded-md text-slate-500 hover:text-indigo-300" data-testid="line-add">
                            <Plus className="w-3 h-3" />
                          </button>
                          <button type="button" title="Delete this line" onClick={() => editScene((s) => ({ ...s, lines: s.lines.filter((l) => l.id !== line.id) }))} className="p-1.5 rounded-md text-slate-500 hover:text-rose-400" data-testid="line-delete">
                            <Trash2 className="w-3 h-3" />
                          </button>
                        </>
                      )}
                    </div>
                    <AutoText value={line.text} onChange={(v) => updateLine(line.id, { text: v })} disabled={frozen} placeholder={isDialogue ? 'What they say' : 'What happens (a hand-written action line)'} data-testid="line-text" />
                    {guard && !guardOk && (
                      <ExceptionNote className="mt-2" message={guard.message} onAllow={() => ctx.apply((ch) => allowLineException(ch, scene.id, line.id, guard.ex, true))} />
                    )}
                    {guardOk && (
                      <div className="mt-2">
                        <ExceptionPill label={EXCEPTIONS[guard.ex]} onUndo={() => ctx.apply((ch) => allowLineException(ch, scene.id, line.id, guard.ex, false))} />
                      </div>
                    )}
                    {(blockedHere.length > 0 || warnings.length > 0) && (
                      <div className="flex flex-wrap gap-1.5 mt-2">
                        {blockedHere.map((w, wi) => (
                          <BlockedBadge key={`b${wi}`} text={`${w.code}: ${w.message}`} testId="line-blocked" />
                        ))}
                        {warnings.map((w, wi) => (
                          <WarningPill key={`w${wi}`} text={`${w.code}: ${w.message}`} testId="line-warning" />
                        ))}
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          )}

          {!locked && (
            <div className="flex flex-wrap items-center gap-4">
              <button type="button" onClick={() => addLine(scene.lines.length - 1)} className="inline-flex items-center gap-1 text-[11px] text-slate-400 hover:text-indigo-300" data-testid="add-line">
                <Plus className="w-3 h-3" /> Add a line by hand
              </button>
              <button type="button" onClick={() => addLine(scene.lines.length - 1, 'action')} className="inline-flex items-center gap-1 text-[11px] text-slate-500 hover:text-amber-300" data-testid="add-action-line" title="Action and narrator lines are a guardrail: the line asks for Approve Exception">
                <Plus className="w-3 h-3" /> Add an action line by hand
              </button>
            </div>
          )}

          {/* Optional, manual-only field. Generation never reads it and never fills it. */}
          <details className="bg-slate-900/40 border border-slate-800 rounded-xl px-4 py-2 text-xs text-slate-400" data-testid="anim-note">
            <summary className="cursor-pointer select-none flex items-center gap-1">
              <ChevronRight className="w-3 h-3" /> Custom Animation Note {scene.animNote?.trim() ? '(1)' : ''}
            </summary>
            <div className="pt-2 space-y-1">
              <AutoText value={scene.animNote || ''} onChange={(v) => editScene((s) => ({ ...s, animNote: v }))} minRows={2} placeholder="A rare staging note for the engine. Typed by hand only." data-testid="anim-note-input" />
              <p className="text-[11px] text-slate-500">Never sent to the model and never written by it.</p>
            </div>
          </details>

          {/* Rewrite Direction: tone chips and a note that steer Draft Scene and Rewrite Unlocked Lines */}
          {(() => {
            const dir = dirOf(scene.id);
            return (
              <div className="bg-slate-900/40 border border-slate-800 rounded-xl px-4 py-3 space-y-2" data-testid="rewrite-direction">
                <div className="flex items-center justify-between gap-2">
                  <span className="text-[11px] font-semibold uppercase tracking-wide text-slate-400">Rewrite Direction</span>
                  <span className="flex items-center gap-3 text-[11px] text-slate-500">
                    <span data-testid="dir-count">{dir.pills.length} of {DIRECTION_MAX} chips</span>
                    <button
                      type="button"
                      onClick={() => {
                        setDirHint('');
                        setDir(scene.id, emptyDirection());
                      }}
                      disabled={!directionActive(dir)}
                      className="px-2 py-0.5 rounded-md border border-slate-800 text-slate-400 hover:text-slate-200 disabled:opacity-40"
                      data-testid="dir-clear"
                    >
                      Clear
                    </button>
                  </span>
                </div>
                <div className="flex flex-wrap gap-1.5" role="group" aria-label="Rewrite Direction chips">
                  {DIRECTION_PRESETS.map((p) => {
                    const on = dir.pills.includes(p.id);
                    return (
                      <button
                        key={p.id}
                        type="button"
                        aria-pressed={on}
                        title={p.intent}
                        data-testid="dir-pill"
                        data-pill={p.id}
                        onClick={() => {
                          const r = toggleDirectionPill(dir.pills, p.id);
                          setDirHint(r.blocked ? `Up to ${DIRECTION_MAX} chips at once. Turn one off first.` : '');
                          setDir(scene.id, { ...dir, pills: r.pills });
                        }}
                        className={`px-2.5 py-1 rounded-full text-[11px] font-medium border transition ${on ? 'bg-indigo-500/20 text-indigo-200 border-indigo-400/60' : 'bg-slate-950 text-slate-400 border-slate-800 hover:text-slate-200'}`}
                      >
                        {p.label}
                      </button>
                    );
                  })}
                </div>
                {dirHint && (
                  <p className="text-[11px] text-amber-300" data-testid="dir-hint">
                    {dirHint}
                  </p>
                )}
                <input
                  type="text"
                  value={dir.note}
                  onChange={(e) => setDir(scene.id, { ...dir, note: e.target.value })}
                  aria-label="Custom note (optional)"
                  placeholder="e.g., Only Tom is stressed here; cut the pottery joke."
                  className={INPUT}
                  data-testid="dir-note"
                />
                <p className="text-[11px] text-slate-500">Custom note (optional). Each chip is read through every speaker's own voice. Locked lines and the line budget still win.</p>
              </div>
            );
          })()}

          {/* Scene action bar */}
          <div className="sticky bottom-0 z-20 -mx-1 px-1 py-3 bg-slate-950/95 backdrop-blur border-t border-slate-800 flex flex-wrap items-center justify-between gap-2" data-testid="scene-action-bar">
            <div className="flex flex-wrap items-center gap-2">
              <Btn
                kind="primary"
                icon={Sparkles}
                disabled={busy || !gate.ok || locked || anyLineLocked}
                onClick={draftScene}
                data-testid="draft-scene"
                title={gate.reason || (locked ? 'BLOCKED: The scene is locked. Press Unlock Scene first.' : anyLineLocked ? 'BLOCKED: Draft Scene would replace locked lines. Use Rewrite Unlocked Lines.' : '')}
              >
                Draft Scene
              </Btn>
              <Btn icon={RefreshCw} disabled={busy || !gate.ok || locked || scene.lines.length === 0} onClick={rewrite} data-testid="rewrite-unlocked" title={gate.reason}>
                Rewrite Unlocked Lines
              </Btn>
              <Btn kind="danger" icon={Eraser} disabled={busy || drafted === 0} onClick={wipe} data-testid="wipe-chapter-drafts" title="Clear every scene's lines, locks, audits and run data in this chapter. Stages 0 to 3 are kept.">
                Wipe Chapter Drafts
              </Btn>
              {(scene.history || []).length > 0 && !locked && (
                <select
                  value=""
                  onChange={(e) => e.target.value && restore(e.target.value)}
                  className="bg-slate-950 border border-slate-800 rounded-lg px-2 py-2 text-[11px] text-slate-400"
                  aria-label="Earlier versions"
                  data-testid="history-select"
                >
                  <option value="">Earlier versions ({scene.history.length})</option>
                  {scene.history.map((h) => (
                    <option key={h.id} value={h.id}>
                      {h.label} ({h.lines.length} lines)
                    </option>
                  ))}
                </select>
              )}
            </div>
            <Btn kind={locked ? 'ghost' : 'approve'} icon={locked ? Unlock : Lock} disabled={busy || (!locked && scene.lines.length === 0)} onClick={toggleLock} data-testid="lock-scene">
              {locked ? 'Unlock Scene' : 'Lock Scene'}
            </Btn>
          </div>
        </section>
      </div>

      {/* Inspect Payload: the exact micro-context and its token count */}
      <Drawer open={payloadOpen} onClose={() => setPayloadOpen(false)} title={`Payload for ${scene.sceneId}`} subtitle="Exactly what the Writer call sends to the model, and what the last run did. Nothing else is sent." wide testId="payload-drawer">
        <PayloadActions scene={scene} run={scene.run4 || null} fallbackRequest={payload?.ok?.writer?.text || ''} toast={ctx.toast} />
        {payload?.error && <p className="text-xs text-rose-300">{payload.error}</p>}
        {scene.run4 && <RunInfo run={scene.run4} />}
        {payload?.ok && (
          <>
            <div className="flex items-center gap-2 text-[11px]" data-testid="payload-mode">
              {[
                ['draft', 'Draft Scene'],
                ['rewrite', 'Rewrite Unlocked Lines'],
              ].map(([id, label]) => (
                <button key={id} type="button" disabled={id === 'rewrite' && !scene.lines.length} onClick={() => setPayloadMode(id)} data-testid={`payload-mode-${id}`} className={`px-2 py-1 rounded-md border ${payloadMode === id ? 'border-indigo-400 text-indigo-200 bg-indigo-950/40' : 'border-slate-700 text-slate-400'} disabled:opacity-40`}>
                  {label}
                </button>
              ))}
              <span className="text-slate-500">Call #1 request, exactly as sent.</span>
            </div>
            <div className="rounded-lg border border-sky-500/30 bg-sky-950/20 px-3 py-2 text-xs text-sky-100 space-y-1" data-testid="payload-context">
              <div className="font-semibold">Step 1: Micro-Context Assembly (local code, 0 tokens)</div>
              <div data-testid="payload-relationship">Relationship entries: {payload.ok.context.relationship.entries.length ? payload.ok.context.relationship.entries.map((e) => e.key).join('; ') : 'none for this cast'} ({payload.ok.context.relationship.entries.length} of {payload.ok.context.relationship.total})</div>
              <div data-testid="payload-archetypes">Archetype quotes: {payload.ok.context.lens.archetypes.length ? payload.ok.context.lens.archetypes.map((a) => a.label).join(', ') : 'none'}</div>
              <div data-testid="payload-cooldown">
                Trait cooldown: {payload.ok.cooldown?.groups?.length ? `${payload.ok.cooldown.groups.map((g) => `${g.speaker} ${g.label}`).join('; ')} (${payload.ok.cooldown.removed} profile sentence${payload.ok.cooldown.removed === 1 ? '' : 's'} cut for this scene)` : 'none cooled for this scene'}
              </div>
              {payload.ok.context.missing.map((m) => (
                <div key={m} className="text-amber-200" data-testid="payload-missing">{m}</div>
              ))}
              <div className="text-[11px] text-sky-200/80" data-testid="payload-cache">
                Writer request {payload.ok.writer.tokens.toLocaleString()} tokens, of which {payload.ok.writer.staticTokens.toLocaleString()} are cached system blocks (static rules, relationship entries, archetype quotes; Anthropic reads them at a 90% discount for 5 minutes).
              </div>
            </div>
            <div className={`rounded-lg border px-3 py-2 text-xs ${payload.ok.overTarget ? 'border-amber-500/40 bg-amber-950/30 text-amber-200' : 'border-emerald-500/30 bg-emerald-950/20 text-emerald-200'}`}>
              <strong data-testid="payload-tokens">{payload.ok.tokens.toLocaleString()}</strong> tokens of a {PAYLOAD_TOKEN_TARGET.toLocaleString()} target
              {payload.ok.trimmed && ' · speaker profiles trimmed to fit'}
              {payload.ok.overTarget && ' · over target: shorten Hard World-State Facts or the cast of this scene'}
            </div>
            <div className="rounded-lg border border-violet-500/40 bg-violet-950/20 px-3 py-2 text-xs text-violet-100 space-y-1" data-testid="payload-routing">
              <div className="font-semibold">Sentiment-to-Comp routing (always on)</div>
              <div className="whitespace-pre-wrap text-[11px] text-violet-200/90" data-testid="payload-routing-rule">{payload.ok.routing.rule}</div>
              <div className="text-[11px] text-violet-200/90" data-testid="payload-cadence">Cadence-Not-Impersonation Rule: {payload.ok.routing.cadence}</div>
              <div className="font-semibold pt-1">Per-line Delivery Lens overrides (sent with Rewrite Unlocked Lines, open lines only)</div>
              {payload.ok.lenses.length ? (
                <ul className="text-[11px] space-y-0.5" data-testid="payload-lenses">
                  {payload.ok.lenses.map((o) => (
                    <li key={o.lineNumber} data-testid="payload-lens">
                      L{o.lineNumber} ({o.speaker || 'speaker'}): {o.kind === 'preset' ? `${o.label} (${o.desc})` : `Custom: ${o.text}`}
                    </li>
                  ))}
                </ul>
              ) : (
                <div className="text-[11px] text-violet-200/80" data-testid="payload-lenses-none">None. Every line uses Auto (Character Default).</div>
              )}
            </div>
            {payload.ok.direction && (
              <div className="rounded-lg border border-indigo-500/40 bg-indigo-950/20 px-3 py-2 text-xs text-indigo-100 space-y-1" data-testid="payload-direction">
                <div className="font-semibold">Director Rewrite Direction (sent first, top priority)</div>
                <div data-testid="payload-direction-pills">Chips: {payload.ok.direction.pills.length ? payload.ok.direction.pills.join(', ') : '(none)'}</div>
                {payload.ok.direction.note && <div data-testid="payload-direction-note">Custom note: {payload.ok.direction.note}</div>}
                <div className="text-[11px] text-indigo-200/80" data-testid="payload-direction-filter">Character-Filter Rule: {payload.ok.direction.filterRule}</div>
              </div>
            )}
            <ul className="text-xs text-slate-300 space-y-1" data-testid="payload-sections">
              <li className="flex justify-between">
                <span>Writer rules</span>
                <span className="font-mono text-slate-500">{payload.ok.rulesTokens.toLocaleString()}</span>
              </li>
              {payload.ok.sections.map((s) => (
                <li key={s.key} className="flex justify-between gap-3">
                  <span>{s.title}</span>
                  <span className="font-mono text-slate-500">{s.tokens.toLocaleString()}</span>
                </li>
              ))}
            </ul>
            <pre className="bg-slate-950 border border-slate-800 rounded-lg p-3 text-[11px] font-mono text-slate-300 whitespace-pre-wrap leading-relaxed" data-testid="payload-text">
              {payload.ok.writer.text}
            </pre>
          </>
        )}
      </Drawer>
    </div>
  );
}
