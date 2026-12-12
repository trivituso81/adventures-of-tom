// Stage 3: Functional Pass (Pacing Reader). Read the whole chapter's pacing in a minute, before any dialogue is drafted.
import React, { useState } from 'react';
import { Sparkles, Lock, Unlock, RefreshCw, Check } from 'lucide-react';
import { Btn, ActionBar, AutoText, GateBanner, EmptyState } from './ui.jsx';
import { roomLabel, budgetOf, generateGate, validateFunctional, applySummary, markSummarySynced, approveStage, unlockStage } from '../lib/pipeline.js';
import { runSummaries } from '../lib/runners.js';

export default function FunctionalPass({ ctx }) {
  const { chapter, busy, sync } = ctx;
  const p = chapter.pipeline;
  const approved = p.approved.functional;
  const gate = generateGate(chapter, 'functional');
  const check = validateFunctional(chapter);
  const [editing, setEditing] = useState(null);
  const [draft, setDraft] = useState('');

  const generate = (only = null) =>
    ctx.run(only ? `Stage 3: writing ${only.length} functional ${only.length === 1 ? 'summary' : 'summaries'}...` : 'Stage 3: writing one functional summary for each scene...', async () => {
      const st = ctx.getState();
      const r = await runSummaries({ api: ctx.api, vaultDocs: st.vaultDocs, chapter: ctx.getChapter(), only });
      ctx.apply((ch) => r.summaries.reduce((acc, s) => applySummary(acc, s.sceneKey, s.text), ch));
      ctx.toast(`${r.summaries.length} ${r.summaries.length === 1 ? 'summary' : 'summaries'} written.${only && r.summaries.length < ctx.getChapter().scenes.length ? ' The others were left as they are.' : ''}`);
    });

  // With summaries already written, the button writes only the ones that are missing or Out of Sync.
  const todo = chapter.scenes.filter((s, i) => sync[i].summary !== 'ok').map((s) => s.id);
  const generateAll = () => {
    if (todo.length && todo.length < chapter.scenes.length) return generate(todo);
    if (!todo.length && chapter.scenes.length) {
      return ctx.confirm({ title: 'Rewrite every summary?', message: 'Every summary is in step with its scene row. Scenes whose summary changes show Out of Sync in Stage 4; drafted dialogue is kept.', confirmLabel: 'Rewrite Every Summary', onConfirm: () => generate() });
    }
    return generate();
  };

  const save = (sceneKey) => {
    ctx.apply((ch) => applySummary(ch, sceneKey, draft));
    setEditing(null);
  };

  const approve = () => {
    if (check.errors.length) return ctx.setError(check.errors[0]);
    ctx.apply((ch) => approveStage(ch, 'functional'));
    return ctx.toast(check.warnings.length ? `Functional Pass approved and locked with ${check.warnings.length} warning${check.warnings.length === 1 ? '' : 's'} (not blocked).` : 'Functional Pass approved and locked.');
  };

  return (
    <div className="max-w-2xl mx-auto space-y-4" data-testid="stage-functional">
      <GateBanner gate={gate} approved={approved} />

      {chapter.scenes.length === 0 ? (
        <EmptyState title="No scenes yet">Approve the Step Outline in Stage 2 first. Each scene row gets one sentence here.</EmptyState>
      ) : (
        <article className="bg-slate-900/50 border border-slate-800 rounded-xl px-6 py-5 divide-y divide-slate-800/70" data-testid="pacing-reader">
          {chapter.scenes.map((sc, i) => {
            const rep = sync[i];
            const stale = rep.summary === 'stale';
            const b = budgetOf(sc);
            return (
              <section key={sc.id} className="group py-4 first:pt-0 last:pb-0" data-testid="summary-item" data-sync={rep.summary}>
                <header className="flex items-center gap-2 mb-1">
                  <span className="font-mono text-[10px] text-slate-500">{i + 1}</span>
                  <h3 className="text-xs font-bold uppercase tracking-wider text-indigo-300">{roomLabel(sc) || 'No map room'}</h3>
                  <span className="text-[11px] text-slate-500 truncate">{sc.title}</span>
                  <span className="text-[10px] text-slate-600">
                    {b.min} to {b.max} lines
                  </span>
                  {stale && <span className="text-[9px] font-bold uppercase px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300" data-testid="summary-outofsync">Out of Sync</span>}
                  <span className="flex-1" />
                  {!approved && (
                    <button
                      type="button"
                      title="Regenerate this summary"
                      disabled={busy || !gate.ok}
                      onClick={() => generate([sc.id])}
                      className="opacity-0 group-hover:opacity-100 focus:opacity-100 p-1 text-slate-400 hover:text-indigo-300 disabled:opacity-20 transition"
                      data-testid="regenerate-summary"
                    >
                      <RefreshCw className="w-3.5 h-3.5" />
                    </button>
                  )}
                </header>
                {editing === sc.id ? (
                  <div className="space-y-2">
                    <AutoText value={draft} onChange={setDraft} minRows={2} autoFocus data-testid="summary-input" />
                    <div className="flex gap-2">
                      <Btn kind="primary" icon={Check} onClick={() => save(sc.id)} data-testid="summary-save">
                        Save
                      </Btn>
                      <Btn onClick={() => setEditing(null)}>Cancel</Btn>
                    </div>
                  </div>
                ) : (
                  <p
                    className={`font-serif text-[16px] leading-relaxed rounded px-1 -mx-1 ${sc.summary ? 'text-slate-100' : 'text-slate-600 italic'} ${approved ? '' : 'cursor-text hover:bg-slate-800/60'}`}
                    onClick={() => {
                      if (approved) return;
                      setDraft(sc.summary || '');
                      setEditing(sc.id);
                    }}
                    title={approved ? 'Locked. Unlock to Edit.' : 'Click to edit'}
                    data-testid="summary-text"
                  >
                    {sc.summary || 'No summary yet.'}
                  </p>
                )}
                {stale && !approved && editing !== sc.id && (
                  <button type="button" className="mt-1 text-[11px] text-amber-300 hover:text-amber-200" onClick={() => ctx.apply((ch) => markSummarySynced(ch, sc.id))} data-testid="mark-summary-synced">
                    Its scene row changed in Stage 2. Still right: mark up to date
                  </button>
                )}
              </section>
            );
          })}
        </article>
      )}

      <ActionBar
        left={
          <Btn kind="primary" icon={Sparkles} disabled={busy || !gate.ok} onClick={generateAll} data-testid="generate-summaries" title={gate.reason || (todo.length && todo.length < chapter.scenes.length ? 'Writes only the summaries that are missing or Out of Sync' : '')}>
            Generate Summaries
          </Btn>
        }
        note={`${chapter.scenes.filter((s) => s.summary).length} of ${chapter.scenes.length} scenes summarized`}
        right={
          approved ? (
            <Btn icon={Unlock} onClick={() => ctx.apply((ch) => unlockStage(ch, 'functional'))} data-testid="unlock-functional">
              Unlock to Edit
            </Btn>
          ) : (
            <Btn kind="approve" icon={Lock} disabled={busy || !p.approved.outline || !chapter.scenes.length} onClick={approve} data-testid="approve-functional">
              Approve & Lock Functional Pass
            </Btn>
          )
        }
      />
    </div>
  );
}
