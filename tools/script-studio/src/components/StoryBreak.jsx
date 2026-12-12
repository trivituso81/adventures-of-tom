// Stage 1: Story Break (Beat Card Board). Chronological plot sequence only: no locations, no dialogue, no formatting controls.
import React, { useState } from 'react';
import { Sparkles, Plus, Trash2, Lock, Unlock, ChevronDown, ChevronRight, GripVertical, ArrowUp, ArrowDown, RotateCcw, AlertTriangle, AlertCircle, BookOpen, Scissors, X, UserPlus } from 'lucide-react';
import { Btn, ActionBar, AutoText, GateBanner, EmptyState, INPUT, Field, ExceptionNote, ExceptionPill, WarningBanner, BlockedBanner, warningText } from './ui.jsx';
import { RECRUITABLE, EXCEPTIONS, BEAT_BULLETS_MAX, ZONES, BUDGETS } from '../lib/constants.js';
import {
  effectivePrior,
  setPrior,
  resetPriorToAuto,
  setEndingCutscene,
  setBeats,
  addBeat,
  updateBeat,
  moveBeat,
  deleteBeat,
  splitBeat,
  beatJoins,
  hasEx,
  allowBeatException,
  approveStage,
  unlockStage,
  validateBreak,
  beatWarnings,
  generateGate,
  architectOf,
  spineCheck,
} from '../lib/pipeline.js';
import { runBreak } from '../lib/runners.js';
import { storyThreadFor } from '../lib/vault.js';

export default function StoryBreak({ ctx }) {
  const { chapter, chapters, vaultDocs, busy } = ctx;
  const p = chapter.pipeline;
  const approved = p.approved.break;
  const prior = effectivePrior(chapters, chapter);
  const [openPrior, setOpenPrior] = useState(false);
  const [dragId, setDragId] = useState(null);
  const [overId, setOverId] = useState(null);
  const check = validateBreak(chapter);
  const gate0 = generateGate(chapter, 'break');
  const architect = architectOf(chapter);
  const spine = architect.spine;
  const spineBlocked = spine.length ? spineCheck(architect, ctx.maps, ZONES).blocked : [];
  // A spine slot with a Map Room that is not playable stops only Generate Beats (the one button that would carry it on).
  const gate = gate0.ok && spineBlocked.length ? { ...gate0, ok: false, reason: spineBlocked[0] } : gate0;
  const priorMissing = chapter.number > 1 && (!String(prior.location || '').trim() || !String(prior.party || '').trim());
  const linesBehind = chapter.scenes.filter((s) => (s.lines || []).length > 0).length;

  const editPrior = (key, value) => ctx.apply((ch) => setPrior(ch, { [key]: value }));

  const generate = () => {
    const go = () =>
      ctx.run('Stage 1: breaking the chapter into beat cards...', async () => {
        const st = ctx.getState();
        const r = await runBreak({ api: ctx.api, vaultDocs: st.vaultDocs, chapters: st.chapters, chapter: ctx.getChapter() });
        ctx.apply((ch) => setBeats(ch, r.beats));
        ctx.toast(`${r.beats.length} beat cards${r.fromSpine ? ', one per spine slot' : ''}.${r.droppedTransit ? ` Removed ${r.droppedTransit} in-transit beat${r.droppedTransit === 1 ? '' : 's'}.` : ''}`);
      });
    if (p.beats.length) {
      ctx.confirm({
        title: 'Replace the beat cards?',
        message: `Generate Beats replaces the ${p.beats.length} cards on this board${spine.length ? ` with one card per Stage 0 spine slot (${spine.length})` : ''}. Rows are matched to cards by id, never by position.${linesBehind ? ` Drafted dialogue is kept: a scene with lines whose card is gone stays as an orphan row in Stage 2.` : ''}`,
        confirmLabel: 'Generate Beats',
        onConfirm: go,
      });
    } else go();
  };

  const pullThread = () => {
    const text = storyThreadFor(vaultDocs, chapter.number);
    if (!text) return ctx.setError(`story-thread.md has nothing for ${chapter.label} (or it is not loaded in the Reference Library).`);
    ctx.updateChapterFields({ purpose: chapter.purpose?.trim() ? `${chapter.purpose.trim()}\n${text}` : text });
    return ctx.toast('Pulled this chapter\'s lines from story-thread.md.');
  };

  const approve = () => {
    if (check.errors.length) return ctx.setError(check.errors[0]);
    ctx.apply((ch) => approveStage(ch, 'break'));
    return ctx.toast(check.warnings.length ? `Story Break approved and locked with ${check.warnings.length} warning${check.warnings.length === 1 ? '' : 's'} (not blocked).` : 'Story Break approved and locked.');
  };

  const onDrop = (targetId) => {
    if (dragId && targetId && dragId !== targetId) {
      const to = p.beats.findIndex((b) => b.id === targetId);
      ctx.apply((ch) => moveBeat(ch, dragId, to));
    }
    setDragId(null);
    setOverId(null);
  };

  const priorSummary = [prior.location && `Tom is at ${prior.location}`, prior.hook && `Hook: ${prior.hook}`, prior.party && `Party: ${prior.party}`].filter(Boolean).join(' · ');

  return (
    <div className="max-w-3xl mx-auto space-y-4" data-testid="stage-break">
      <GateBanner gate={gate} approved={approved} />
      {spine.length > 0 && !approved && (
        <p className="rounded-xl border border-indigo-500/30 bg-indigo-950/20 px-4 py-2.5 text-xs text-indigo-200" data-testid="spine-note">
          Stage 0 has a {spine.length}-conversation pacing spine. Generate Beats expands it 1 to 1: one card per slot, keeping each slot's zone, Map Room, budget and joins.
        </p>
      )}
      {priorMissing && <WarningBanner text="The Prior Chapter Ending State has no location or party. Stage 1 runs with it as not stated; fill it in below when you can" testId="prior-warning" />}

      {/* Prior Chapter Ending State (collapsible) */}
      <section className="bg-slate-900/70 border border-slate-800 rounded-xl overflow-hidden" data-testid="prior-strip">
        <button type="button" onClick={() => setOpenPrior((v) => !v)} className="w-full flex items-center gap-2 px-4 py-2.5 text-left hover:bg-slate-900" data-testid="prior-toggle">
          {openPrior ? <ChevronDown className="w-4 h-4 text-slate-400" /> : <ChevronRight className="w-4 h-4 text-slate-400" />}
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-300">Prior Chapter Ending State</span>
          <span className="text-[11px] text-slate-500 truncate flex-1">{priorSummary || (chapter.number === 1 ? 'Start of the game' : 'Empty: open to fill in')}</span>
          <span className={`text-[10px] px-2 py-0.5 rounded-full border ${prior.auto ? 'text-sky-300 border-sky-500/40 bg-sky-500/10' : prior.edited ? 'text-slate-300 border-slate-600' : 'text-slate-500 border-slate-700'}`}>
            {prior.auto ? `Auto: ${prior.from}` : prior.edited ? 'Typed by hand' : 'Not set'}
          </span>
        </button>
        {openPrior && (
          <div className="px-4 pb-4 pt-1 grid grid-cols-1 sm:grid-cols-2 gap-3 border-t border-slate-800">
            <Field label="Tom's ending location">
              <input className={INPUT} value={prior.location} disabled={approved} onChange={(e) => editPrior('location', e.target.value)} data-testid="prior-location" placeholder="Where the last chapter left Tom" />
            </Field>
            <Field label="Destination or hook texted to Tom">
              <input className={INPUT} value={prior.hook} disabled={approved} onChange={(e) => editPrior('hook', e.target.value)} data-testid="prior-hook" placeholder="For example: TNB texts Tom to come to the loft" />
            </Field>
            <Field label="Active party members" hint="Separate names with commas.">
              <input className={INPUT} value={prior.party} disabled={approved} onChange={(e) => editPrior('party', e.target.value)} data-testid="prior-party" placeholder="Tom, Grace, Rose" />
            </Field>
            <Field label="Already-revealed facts" hint="One fact per line. Paste is fine.">
              <AutoText value={prior.known} onChange={(v) => editPrior('known', v)} minRows={3} disabled={approved} data-testid="prior-known" />
            </Field>
            {prior.edited && !approved && (
              <button type="button" onClick={() => ctx.apply((ch) => resetPriorToAuto(ch))} className="sm:col-span-2 justify-self-start inline-flex items-center gap-1 text-[11px] text-sky-300 hover:text-sky-200">
                <RotateCcw className="w-3 h-3" /> Use the previous chapter's final locked scene instead
              </button>
            )}
          </div>
        )}
      </section>

      {/* Chapter Ending Cutscene / Outgoing State: silent, engine-played facts that feed the next chapter's prior state */}
      <section className="bg-slate-900/70 border border-slate-800 rounded-xl p-4 space-y-2" data-testid="ending-cutscene-section">
        <div className="flex items-center justify-between gap-2">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-300">Chapter Ending Cutscene / Outgoing State</span>
          <span className="text-[10px] text-slate-500">Silent, no dialogue scene</span>
        </div>
        <p className="text-[11px] text-slate-500">
          What the game shows after this chapter's last scene without spoken lines (a ride, a text left unread). One fact per line. The next chapter's Prior Chapter Ending State picks these lines up as already-revealed facts.
        </p>
        <AutoText value={p.endingCutscene || ''} onChange={(v) => ctx.apply((ch) => setEndingCutscene(ch, v))} minRows={2} data-testid="ending-cutscene" placeholder="For example: TNB texted Tom about the purple smog. Tom has not read it yet." />
      </section>

      {/* Chapter Arc Goal */}
      <section className="bg-slate-900/70 border border-slate-800 rounded-xl p-4 space-y-2">
        <div className="flex items-center justify-between gap-2">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-300">Chapter Arc Goal</span>
          {!approved && (
            <button type="button" onClick={pullThread} className="inline-flex items-center gap-1 text-[11px] text-indigo-300 hover:text-indigo-200" data-testid="pull-thread">
              <BookOpen className="w-3 h-3" /> Pull from Story Thread
            </button>
          )}
        </div>
        <AutoText
          value={chapter.purpose || ''}
          onChange={(v) => ctx.updateChapterFields({ purpose: v })}
          minRows={2}
          disabled={approved}
          placeholder="What this chapter is for, in a few plain sentences: where it starts, what changes, where it ends."
          data-testid="arc-goal"
        />
      </section>

      {/* Beat cards */}
      {p.beats.length === 0 ? (
        <EmptyState title="No beat cards yet">
          Fill in the Chapter Arc Goal, then press <strong>Generate Beats</strong> for 14 to 18 cards, or add cards by hand.
        </EmptyState>
      ) : (
        <ol className="space-y-2" data-testid="beat-list">
          {p.beats.map((b, i) => {
            const notes = beatWarnings(b);
            const hard = notes.filter((w) => w.level === 'error');
            const soft = notes.filter((w) => w.level === 'warn');
            const allow = notes.filter((w) => w.level === 'allow');
            const joins = beatJoins(b);
            const bullets = b.bullets && b.bullets.length ? b.bullets : [''];
            const setBullet = (bi, v) => ctx.apply((ch) => updateBeat(ch, b.id, { bullets: bullets.map((x, xi) => (xi === bi ? v : x)) }));
            return (
              <li
                key={b.id}
                data-testid="beat-card"
                onDragOver={(e) => {
                  if (!dragId) return;
                  e.preventDefault();
                  setOverId(b.id);
                }}
                onDrop={() => onDrop(b.id)}
                className={`group flex flex-wrap items-start gap-2 rounded-xl border p-3 transition ${
                  overId === b.id && dragId && dragId !== b.id
                    ? 'border-indigo-400 bg-indigo-950/30'
                    : hard.length || allow.length || soft.length
                    ? 'border-amber-500/40 bg-slate-900/70'
                    : 'border-slate-800 bg-slate-900/60'
                } ${dragId === b.id ? 'opacity-50' : ''}`}
              >
                {/* Only the grip drags the card. A draggable card would swallow mouse selection in its text boxes (Firefox). */}
                {!approved && (
                  <span
                    draggable
                    data-testid="beat-grip"
                    title="Drag to reorder"
                    onDragStart={(e) => {
                      setDragId(b.id);
                      try {
                        e.dataTransfer.setData('text/plain', b.id);
                        e.dataTransfer.effectAllowed = 'move';
                        const li = e.currentTarget.closest('li');
                        if (li) e.dataTransfer.setDragImage(li, 14, 22);
                      } catch {
                        // drag still works without the custom image
                      }
                    }}
                    onDragEnd={() => {
                      setDragId(null);
                      setOverId(null);
                    }}
                    className="mt-1.5 -ml-1 p-1 shrink-0 cursor-grab"
                  >
                    <GripVertical className="w-4 h-4 text-slate-600" />
                  </span>
                )}
                <span className="mt-1.5 w-7 shrink-0 text-center font-mono text-xs font-bold text-indigo-300">{i + 1}</span>
                <div className="flex-1 min-w-[12rem] space-y-1">
                  {/* Header (bold) and the Party Join picker */}
                  <div className="flex flex-wrap items-center gap-2">
                    <input
                      type="text"
                      value={b.header || ''}
                      disabled={approved}
                      onChange={(e) => ctx.apply((ch) => updateBeat(ch, b.id, { header: e.target.value }))}
                      placeholder="Header, 3 to 6 words"
                      aria-label="Header"
                      data-testid="beat-header"
                      className="flex-1 min-w-[10rem] bg-transparent border border-transparent rounded-md px-2 py-1 text-sm font-bold text-white placeholder:font-normal placeholder:text-slate-600 focus:outline-none focus:border-indigo-400 focus:bg-slate-950 disabled:opacity-90"
                    />
                    <div className="flex flex-wrap items-center gap-1" data-testid="beat-join" title="Party Join: who joins the party on this card">
                      <UserPlus className="w-3 h-3 text-slate-500" />
                      {joins.length === 0 && <span className="text-[10px] px-2 py-0.5 rounded-full border border-slate-700 text-slate-500" data-testid="beat-join-none">Party Join: None</span>}
                      {joins.map((n) => (
                        <span key={n} className="inline-flex items-center gap-1 text-[10px] font-semibold px-2 py-0.5 rounded-full border border-emerald-500/40 bg-emerald-500/15 text-emerald-200" data-testid="beat-join-chip">
                          {n}
                          {!approved && (
                            <button type="button" aria-label={`Remove ${n}`} onClick={() => ctx.apply((ch) => updateBeat(ch, b.id, { joins: joins.filter((x) => x !== n) }))} className="hover:text-white" data-testid="beat-join-remove">
                              <X className="w-2.5 h-2.5" />
                            </button>
                          )}
                        </span>
                      ))}
                      {!approved && (
                        <select
                          value=""
                          onChange={(e) => e.target.value && ctx.apply((ch) => updateBeat(ch, b.id, { joins: [...joins, e.target.value] }))}
                          aria-label="Add a party join"
                          data-testid="beat-join-add"
                          className="bg-slate-950 border border-slate-700 rounded-full pl-1.5 pr-0.5 py-0.5 text-[10px] text-slate-400 focus:outline-none focus:border-indigo-400 w-[4.2rem]"
                        >
                          <option value="">+ Join</option>
                          {RECRUITABLE.filter((n) => !joins.includes(n)).map((n) => (
                            <option key={n} value={n}>
                              {n}
                            </option>
                          ))}
                        </select>
                      )}
                    </div>
                  </div>

                  {/* 1 to 2 terse bullets */}
                  <ul className="space-y-0.5">
                    {bullets.map((x, bi) => (
                      <li key={bi} className="flex items-start gap-1.5">
                        <span className="mt-1.5 text-indigo-400 select-none">•</span>
                        <AutoText
                          value={x}
                          onChange={(v) => setBullet(bi, v)}
                          disabled={approved}
                          placeholder="One terse bullet: what happens and what changes (about 20 words at most)."
                          className="!border-transparent !bg-transparent focus:!border-indigo-400 focus:!bg-slate-950 !px-2 !py-1 !text-[13px] !text-slate-300"
                          data-testid="beat-bullet"
                        />
                        {!approved && bullets.length > 1 && (
                          <button type="button" title="Remove this bullet" onClick={() => ctx.apply((ch) => updateBeat(ch, b.id, { bullets: bullets.filter((_, xi) => xi !== bi) }))} className="mt-1 p-1 text-slate-600 hover:text-rose-400" data-testid="beat-bullet-remove">
                            <X className="w-3 h-3" />
                          </button>
                        )}
                      </li>
                    ))}
                  </ul>
                  {!approved && bullets.length < BEAT_BULLETS_MAX && (
                    <button type="button" onClick={() => ctx.apply((ch) => updateBeat(ch, b.id, { bullets: [...bullets, ''] }))} className="block ml-5 text-[10px] text-slate-500 hover:text-indigo-300" data-testid="beat-bullet-add">
                      + second bullet
                    </button>
                  )}

                  {(b.zone || b.mapId || b.targetBudget) && (
                    <div className="flex flex-wrap gap-1 text-[10px]" data-testid="beat-spine">
                      {b.zone && <span className="px-2 py-0.5 rounded-full border border-indigo-500/40 bg-indigo-500/10 text-indigo-200">Zone {b.zone}: {ZONES.find((z) => z.n === b.zone)?.label}</span>}
                      {b.mapId && <span className="px-2 py-0.5 rounded-full border border-slate-700 text-slate-300 font-mono">{b.mapId}</span>}
                      {b.targetBudget && <span className="px-2 py-0.5 rounded-full border border-slate-700 text-slate-300">{BUDGETS[b.targetBudget]?.label} lines</span>}
                    </div>
                  )}
                  {hard.map((w, wi) => (
                    <p key={`h${wi}`} className="flex items-start gap-1 text-[11px] text-amber-300" data-testid="beat-warning" data-code={w.code}>
                      <AlertTriangle className="w-3 h-3 mt-0.5 shrink-0" /> {warningText(w.message)}
                    </p>
                  ))}
                  {allow.map((w, wi) => (
                    <ExceptionNote key={`a${wi}`} message={w.message} onAllow={() => ctx.apply((ch) => allowBeatException(ch, b.id, w.ex, true))} />
                  ))}
                  {joins.length > 1 && hasEx(b, 'MULTI_JOIN') && (
                    <div>
                      <ExceptionPill label={EXCEPTIONS.MULTI_JOIN} onUndo={approved ? undefined : () => ctx.apply((ch) => allowBeatException(ch, b.id, 'MULTI_JOIN', false))} />
                    </div>
                  )}
                  {soft.map((w, wi) => (
                    <p key={`s${wi}`} className="flex items-start gap-1 text-[11px] text-amber-300" data-testid="beat-warning" data-code={w.code}>
                      <AlertTriangle className="w-3 h-3 mt-0.5 shrink-0" /> {warningText(w.message)}
                    </p>
                  ))}
                </div>
                {!approved && (
                  <div className="ml-auto flex items-center gap-0.5 opacity-60 group-hover:opacity-100">
                    <button type="button" title="Move up" disabled={i === 0} onClick={() => ctx.apply((ch) => moveBeat(ch, b.id, i - 1))} className="p-1 text-slate-400 hover:text-white disabled:opacity-20" data-testid="beat-up">
                      <ArrowUp className="w-3.5 h-3.5" />
                    </button>
                    <button type="button" title="Move down" disabled={i === p.beats.length - 1} onClick={() => ctx.apply((ch) => moveBeat(ch, b.id, i + 1))} className="p-1 text-slate-400 hover:text-white disabled:opacity-20" data-testid="beat-down">
                      <ArrowDown className="w-3.5 h-3.5" />
                    </button>
                    <button type="button" title="Split this card into two" onClick={() => ctx.apply((ch) => splitBeat(ch, b.id))} className="inline-flex items-center gap-1 px-1.5 py-1 rounded text-[10px] font-semibold text-slate-400 hover:text-indigo-300" data-testid="beat-split">
                      <Scissors className="w-3.5 h-3.5" /> Split
                    </button>
                    <button type="button" title="Add a card below" onClick={() => ctx.apply((ch) => addBeat(ch, b.id))} className="p-1 text-slate-400 hover:text-indigo-300" data-testid="beat-add-below">
                      <Plus className="w-3.5 h-3.5" />
                    </button>
                    <button type="button" title="Delete this card" onClick={() => ctx.apply((ch) => deleteBeat(ch, b.id))} className="p-1 text-slate-400 hover:text-rose-400" data-testid="beat-delete">
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>
                )}
              </li>
            );
          })}
        </ol>
      )}

      {check.warnings.filter((w) => !/^Beat \d+:/.test(w)).map((w, i) => (
        <p key={i} className="text-[11px] text-amber-300" data-testid="break-warning">
          {warningText(w)}
        </p>
      ))}

      <ActionBar
        left={
          <>
            <Btn kind="primary" icon={Sparkles} disabled={busy || !gate.ok} onClick={generate} data-testid="generate-beats" title={gate.reason}>
              {spine.length ? 'Generate Beats from Spine' : 'Generate Beats'}
            </Btn>
            <Btn icon={Plus} disabled={approved} onClick={() => ctx.apply((ch) => addBeat(ch))} data-testid="add-beat">
              Add Beat
            </Btn>
          </>
        }
        note={`${p.beats.length} beat card${p.beats.length === 1 ? '' : 's'}`}
        right={
          approved ? (
            <Btn icon={Unlock} onClick={() => ctx.apply((ch) => unlockStage(ch, 'break'))} data-testid="unlock-break">
              Unlock to Edit
            </Btn>
          ) : (
            <Btn kind="approve" icon={Lock} disabled={busy || !p.beats.length} onClick={approve} data-testid="approve-break">
              Approve & Lock Story Break
            </Btn>
          )
        }
      />
    </div>
  );
}
