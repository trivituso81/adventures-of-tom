// Stage 2: Step Outline (Scene & State Ledger). Map assignments, physical staging, party joins and line budgets.
// One Beat Card = one Scene Row = one Playable Map Room. The rows are a vertical stack of Scene Cards (header bar,
// full-width beat bullets, wayfinding footer); clicking a card opens the State Drawer.
import React, { useState } from 'react';
import { Sparkles, Lock, Unlock, RefreshCw, Plus, Trash2, ArrowRight, Check, Star, MapPin, Users, UserPlus } from 'lucide-react';
import { Btn, ActionBar, Drawer, Field, AutoText, GateBanner, EmptyState, INPUT, ExceptionNote, ExceptionPill, BlockedBanner, warningText } from './ui.jsx';
import { BUDGETS, EXCEPTIONS } from '../lib/constants.js';
import {
  ledgerOf,
  budgetOf,
  beatBullets,
  beatText,
  hasEx,
  allowBeatException,
  allowSceneException,
  beatsWithoutRow,
  validateOutline,
  generateGate,
  applyOutline,
  applyRow,
  editRow,
  setTurningPoint,
  markRowSynced,
  normalizeWayfinding,
  restoreBeatFor,
  deleteScene,
  approveStage,
  unlockStage,
} from '../lib/pipeline.js';
import { runOutline, runRow } from '../lib/runners.js';
import MapPicker from './MapPicker.jsx';

function StateBox({ title, st, testId }) {
  return (
    <div className="flex-1 min-w-0 rounded-lg border border-slate-800 bg-slate-950/70 p-3 space-y-2" data-testid={testId}>
      <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">{title}</p>
      <div>
        <p className="text-[10px] uppercase text-slate-500">Current Location</p>
        <p className="text-xs text-slate-200" data-testid={`${testId}-location`}>{st.location || 'Not set'}</p>
      </div>
      <div>
        <p className="text-[10px] uppercase text-slate-500">Active Party</p>
        <p className="text-xs text-slate-200" data-testid={`${testId}-party`}>{st.party.join(', ') || 'Not set'}</p>
      </div>
      <div>
        <p className="text-[10px] uppercase text-slate-500">Already Known Facts</p>
        {st.known.length ? (
          <ul className="text-xs text-slate-300 list-disc pl-4 space-y-0.5" data-testid={`${testId}-known`}>
            {st.known.map((k, i) => (
              <li key={i}>{k}</li>
            ))}
          </ul>
        ) : (
          <p className="text-xs text-slate-500">None yet</p>
        )}
      </div>
    </div>
  );
}

export default function StepOutline({ ctx }) {
  const { chapter, busy, maps, sync } = ctx;
  const p = chapter.pipeline;
  const approved = p.approved.outline;
  const gate = generateGate(chapter, 'outline');
  const [openId, setOpenId] = useState(null);
  const check = validateOutline(chapter, maps);
  const missing = beatsWithoutRow(chapter);
  const beatIndex = new Map(p.beats.map((b, i) => [b.id, i]));
  const open = chapter.scenes.find((s) => s.id === openId) || null;
  const openIdx = open ? chapter.scenes.findIndex((s) => s.id === open.id) : -1;
  const openRep = openIdx >= 0 ? sync[openIdx] : null;
  const canEdit = !approved;

  const applyOneRow = (r, sceneKey) =>
    ctx.apply((ch) => {
      let next = applyRow(ch, r.beatId, r.row, r.maps);
      if (r.row.budget === 'turning') {
        next = next.scenes.some((x) => x.turningPoint && x.id !== sceneKey) ? editRow(next, sceneKey, { budget: 'major' }, r.maps) : setTurningPoint(next, sceneKey, true);
      }
      return normalizeWayfinding(next);
    });

  const staleIds = chapter.scenes.filter((s, i) => sync[i].ledger === 'stale').map((s) => s.id);
  const partial = chapter.scenes.length > 0 && (staleIds.length > 0 || missing.length > 0);

  // With rows already on the table, only the rows that are missing or Out of Sync are written again, so the rest
  // of the chapter stays in step downstream. A full rebuild is asked for only when every row is in step.
  const generate = () => {
    const whole = () =>
      ctx.run('Stage 2: building the Scene and State Ledger...', async () => {
        const st = ctx.getState();
        const r = await runOutline({ api: ctx.api, vaultDocs: st.vaultDocs, chapters: st.chapters, chapter: ctx.getChapter() });
        ctx.apply((ch) => applyOutline(ch, r.rows, r.maps));
        ctx.toast(`${r.rows.length} scene rows, one for each beat card.`);
      });
    const some = () =>
      ctx.run('Stage 2: writing the rows that are missing or Out of Sync...', async () => {
        const newBeatIds = beatsWithoutRow(ctx.getChapter()).map((b) => b.id);
        for (const id of newBeatIds) ctx.apply((ch) => applyRow(ch, id, { wayfinding: '' }, maps));
        const targets = ctx.getChapter().scenes.filter((s) => staleIds.includes(s.id) || newBeatIds.includes(s.beatId));
        let done = 0;
        for (const t of targets) {
          ctx.setStatus(`Stage 2: writing row ${t.sceneId} (${done + 1} of ${targets.length})...`);
          const st = ctx.getState();
          const r = await runRow({ api: ctx.api, vaultDocs: st.vaultDocs, chapter: ctx.getChapter(), sceneKey: t.id });
          applyOneRow(r, t.id);
          done++;
        }
        ctx.toast(`Wrote ${done} row${done === 1 ? '' : 's'}. The other rows were left as they are.`);
      });
    if (partial) return some();
    if (chapter.scenes.length) {
      return ctx.confirm({
        title: 'Rebuild every row?',
        message: 'Every row is in step with its beat card. Generate Outline will rewrite all of them. Drafted dialogue is kept; scenes whose row changes show Out of Sync downstream.',
        confirmLabel: 'Rebuild Every Row',
        onConfirm: whole,
      });
    }
    return whole();
  };

  const regenRow = (sceneKey) =>
    ctx.run('Stage 2: regenerating one row...', async () => {
      const st = ctx.getState();
      const r = await runRow({ api: ctx.api, vaultDocs: st.vaultDocs, chapter: ctx.getChapter(), sceneKey });
      applyOneRow(r, sceneKey);
      ctx.toast('Row regenerated.');
    });

  const approve = () => {
    if (check.errors.length) return ctx.setError(`${check.errors[0]}${check.errors.length > 1 ? ` (and ${check.errors.length - 1} more BLOCKED item${check.errors.length === 2 ? '' : 's'})` : ''}`);
    ctx.apply((ch) => approveStage(ch, 'outline'));
    return ctx.toast(check.warnings.length ? `Step Outline approved and locked with ${check.warnings.length} warning${check.warnings.length === 1 ? '' : 's'} (not blocked).` : 'Step Outline approved and locked.');
  };

  const edit = (patch) => ctx.apply((ch) => editRow(ch, open.id, patch, maps));
  const l = open ? ledgerOf(open) : null;
  const rawWho = open?.ledger?.who || [];
  const beatById = new Map(p.beats.map((b) => [b.id, b]));
  const flat = (t) => String(t || '').replace(/\s+/g, ' ').trim();
  const allowEx = (ex) => ctx.apply((ch) => (ex.scope === 'beat' ? allowBeatException(ch, ex.beatId, ex.code, true) : allowSceneException(ch, ex.sceneKey, ex.code, true)));
  const PILL = 'inline-flex items-center gap-1 px-2 py-0.5 rounded-full border text-[11px] whitespace-nowrap';

  return (
    <div className="space-y-4" data-testid="stage-outline">
      <GateBanner gate={gate} approved={approved} />

      {chapter.scenes.length === 0 && missing.length === 0 ? (
        <EmptyState title="No scene rows yet">Approve the Story Break in Stage 1 first. Each beat card becomes one row here.</EmptyState>
      ) : (
        <div className="space-y-2.5" data-testid="scene-cards">
          {chapter.scenes.map((sc, i) => {
            const row = ledgerOf(sc);
            const b = budgetOf(sc);
            const rep = sync[i];
            const beat = beatById.get(sc.beatId);
            const stale = rep.ledger === 'stale' || rep.ledger === 'orphan';
            const errs = check.byScene[sc.id] || [];
            const hard = errs.filter((e) => e.level === 'blocked').length;
            const warns = errs.filter((e) => !e.ex && e.level !== 'blocked').length;
            const needAllow = errs.filter((e) => e.ex).length;
            const turning = Boolean(sc.turningPoint) && row.budget === 'turning';
            const way = flat(row.wayfinding);
            const moving = way && !/^stay in current area$/i.test(way);
            // The body is the beat card's own bullets; a Single Beat rewritten by hand in the drawer shows instead.
            const single = flat(row.singleBeat);
            const bullets = beat && (!single || single === flat(beatText(beat))) ? beatBullets(beat) : single ? [single] : [];
            const approvedEx = (row.joins.length > 1 && hasEx(beat, 'MULTI_JOIN')) || hasEx(sc, 'EXTRA_TURNING');
            return (
              <article
                key={sc.id}
                role="button"
                tabIndex={0}
                onClick={() => setOpenId(sc.id)}
                onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && setOpenId(sc.id)}
                data-testid="ledger-row"
                data-sync={rep.ledger}
                className={`cursor-pointer rounded-xl border transition hover:border-indigo-500/60 focus:outline-none focus:border-indigo-400 ${
                  openId === sc.id ? 'border-indigo-500/70 bg-slate-900' : stale ? 'border-amber-500/40 bg-amber-950/10' : hard ? 'border-rose-500/30 bg-slate-900/60' : 'border-slate-800 bg-slate-900/60'
                }`}
              >
                {/* Zone 1: compact header bar */}
                <header className="flex flex-wrap items-center gap-x-3 gap-y-1.5 px-4 pt-2.5 pb-1.5" data-testid="card-header">
                  <div className="flex items-center gap-2 min-w-0 flex-1">
                    <span className="font-mono text-[10px] text-indigo-300 shrink-0">{sc.sceneId}</span>
                    <h3 className="text-sm font-bold text-white truncate" data-testid="row-title">{sc.title || 'Untitled'}</h3>
                    {stale ? (
                      <span className="shrink-0 text-[9px] font-bold uppercase px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300" data-testid="row-outofsync">Out of Sync</span>
                    ) : hard ? (
                      <span className="shrink-0 text-[9px] font-bold uppercase px-1.5 py-0.5 rounded bg-rose-500/20 text-rose-300" data-testid="row-error" data-state="blocked">BLOCKED: {hard}</span>
                    ) : warns ? (
                      <span className="shrink-0 text-[9px] font-bold uppercase px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300" data-testid="row-warning" data-state="warning">WARNING (Not Blocked): {warns}</span>
                    ) : needAllow ? (
                      <span className="shrink-0 text-[9px] font-bold uppercase px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300" data-testid="row-needs-exception">Needs a decision</span>
                    ) : approvedEx ? (
                      <span className="shrink-0 text-[9px] font-semibold uppercase px-1.5 py-0.5 rounded bg-slate-800 text-slate-400" data-testid="row-exception">Exception Approved</span>
                    ) : null}
                  </div>
                  <div className="flex flex-wrap items-center justify-end gap-1.5">
                    <span className={`${PILL} ${sc.mapId ? 'border-slate-700 bg-slate-950/60 text-slate-300' : 'border-slate-800 text-slate-600'}`} data-testid="row-map" title="Map Room">
                      <MapPin className="w-3 h-3 text-slate-500" />
                      {sc.mapId ? (
                        <>
                          <span className="font-mono text-slate-200">{sc.mapId}</span>
                          {sc.location && <span className="text-slate-400">{sc.location}</span>}
                        </>
                      ) : (
                        'No map room'
                      )}
                    </span>
                    <span className={`${PILL} ${row.who.length ? 'border-slate-700 bg-slate-950/60 text-slate-300' : 'border-slate-800 text-slate-600'}`} data-testid="row-cast" title="Cast">
                      <Users className="w-3 h-3 text-slate-500" />
                      {row.who.length ? row.who.map((w) => w.name).join(', ') : 'Nobody yet'}
                    </span>
                    <span
                      className={`${PILL} ${turning ? 'border-amber-400/60 bg-amber-500/15 text-amber-200 font-semibold' : 'border-slate-700 bg-slate-950/60 text-slate-300'}`}
                      data-testid="row-budget"
                      data-turning={turning}
                      title={turning ? 'Chapter Turning Point' : 'Line Budget'}
                    >
                      {turning && <Star className="w-3 h-3" />}
                      {turning ? 'Turning Point · ' : ''}
                      {b.min} to {b.max} lines
                    </span>
                    {row.joins.length > 0 && (
                      <span className={`${PILL} border-emerald-500/40 bg-emerald-500/15 text-emerald-200 font-semibold`} data-testid="row-join" title="Party Join">
                        <UserPlus className="w-3 h-3" />
                        {row.joins.join(', ')}
                      </span>
                    )}
                  </div>
                </header>

                {/* Zone 2: the beat, full width, at a comfortable reading measure */}
                <div className="px-4 pb-3" data-testid="row-beat">
                  {bullets.length ? (
                    <ul className="max-w-[72ch] space-y-0.5 text-[13px] leading-relaxed text-slate-300">
                      {bullets.map((x, bi) => (
                        <li key={bi} className="flex gap-2">
                          <span className="text-indigo-400 select-none">•</span>
                          <span>{x}</span>
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="text-[13px] text-slate-600">No beat yet.</p>
                  )}
                </div>

                {/* Zone 3: wayfinding, only when the player moves */}
                {moving && (
                  <footer className="flex items-center gap-2 px-4 py-1.5 border-t border-slate-800/70 bg-slate-950/40 rounded-b-xl text-[11px] text-slate-400" data-testid="row-wayfinding">
                    <ArrowRight className="w-3 h-3 text-slate-500 shrink-0" />
                    <span className="text-[9px] font-semibold uppercase tracking-wider text-slate-500">Wayfinding</span>
                    <span className="truncate">{way}</span>
                  </footer>
                )}
              </article>
            );
          })}
          {missing.map((b) => (
            <article key={b.id} className="rounded-xl border border-dashed border-amber-500/40 bg-slate-950/40" data-testid="ledger-missing">
              <header className="flex flex-wrap items-center gap-2 px-4 pt-2.5 pb-1.5">
                <span className="text-[9px] font-bold uppercase px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300">Beat {beatIndex.get(b.id) + 1} has no scene yet</span>
                <h3 className="text-sm font-bold text-slate-300 truncate flex-1">{b.header || 'No header'}</h3>
                {canEdit && p.approved.break && (
                  <button
                    type="button"
                    className="inline-flex items-center gap-1 text-[11px] text-indigo-300 hover:text-indigo-200"
                    onClick={() => ctx.apply((ch) => applyRow(ch, b.id, { title: b.header, wayfinding: 'Stay in current area' }, maps))}
                    data-testid="add-row"
                  >
                    <Plus className="w-3 h-3" /> Add scene by hand
                  </button>
                )}
              </header>
              <ul className="px-4 pb-3 max-w-[72ch] space-y-0.5 text-[13px] text-slate-500">
                {beatBullets(b).map((x, bi) => (
                  <li key={bi} className="flex gap-2">
                    <span className="select-none">•</span>
                    <span>{x}</span>
                  </li>
                ))}
              </ul>
            </article>
          ))}
        </div>
      )}

      <ActionBar
        left={
          <Btn kind="primary" icon={Sparkles} disabled={busy || !gate.ok} onClick={generate} data-testid="generate-outline" title={gate.reason || (partial ? 'Writes only the rows that are missing or Out of Sync' : '')}>
            Generate Outline
          </Btn>
        }
        note={`${chapter.scenes.length} row${chapter.scenes.length === 1 ? '' : 's'} for ${p.beats.length} beat card${p.beats.length === 1 ? '' : 's'}${check.errors.length && chapter.scenes.length ? ` · BLOCKED: ${check.errors.length} map room${check.errors.length === 1 ? '' : 's'} to fix before approval` : ''}${check.warnings.length ? ` · ${check.warnings.length} warning${check.warnings.length === 1 ? '' : 's'} (not blocked)` : ''}`}
        right={
          approved ? (
            <Btn icon={Unlock} onClick={() => ctx.apply((ch) => unlockStage(ch, 'outline'))} data-testid="unlock-outline">
              Unlock to Edit
            </Btn>
          ) : (
            <Btn kind="approve" icon={Lock} disabled={busy || !p.approved.break || !chapter.scenes.length} onClick={approve} data-testid="approve-outline">
              Approve & Lock Step Outline
            </Btn>
          )
        }
      />

      {/* Slide-out State Drawer */}
      <Drawer
        open={Boolean(open)}
        onClose={() => setOpenId(null)}
        title={open ? `${open.sceneId} · ${open.title || 'Untitled'}` : ''}
        subtitle={open ? `Row ${openIdx + 1} of ${chapter.scenes.length}${approved ? ' · locked (Unlock to Edit)' : ''}` : ''}
        wide
        testId="state-drawer"
      >
        {open && openRep && (
          <>
            {(openRep.ledger === 'stale' || openRep.ledger === 'orphan') && (
              <div className="rounded-lg border border-amber-500/40 bg-amber-950/30 p-3 text-xs text-amber-200 space-y-2" data-testid="drawer-outofsync">
                <p>{openRep.ledger === 'orphan' ? 'This row\'s beat card was deleted in Stage 1. Its dialogue is kept.' : 'Out of Sync: the beat card for this row changed in Stage 1. Its dialogue is kept.'}</p>
                {canEdit && (
                  <div className="flex flex-wrap gap-2">
                    {openRep.ledger === 'stale' ? (
                      <Btn kind="warn" icon={Check} onClick={() => ctx.apply((ch) => markRowSynced(ch, open.id))} data-testid="mark-row-synced">
                        Row still fits: mark up to date
                      </Btn>
                    ) : (
                      <Btn kind="warn" icon={Plus} onClick={() => ctx.apply((ch) => restoreBeatFor(ch, open.id))} data-testid="restore-beat">
                        Restore its beat card
                      </Btn>
                    )}
                  </div>
                )}
              </div>
            )}

            <div className="flex items-stretch gap-2">
              <StateBox title="State Carried In" st={openRep.stateIn} testId="state-in" />
              <ArrowRight className="w-4 h-4 text-slate-500 self-center shrink-0" />
              <StateBox title="State Carried Out" st={openRep.stateOut} testId="state-out" />
            </div>

            <div className="grid grid-cols-2 gap-3">
              <Field label="Scene title">
                <input className={INPUT} value={open.title || ''} disabled={!canEdit} onChange={(e) => edit({ title: e.target.value })} data-testid="edit-title" />
              </Field>
              <Field label="Map Room">
                <MapPicker value={open.mapId || ''} maps={maps} disabled={!canEdit} onChange={(id) => edit({ mapId: id })} />
              </Field>
            </div>

            <Field label="Who & Why" hint="Every character on screen and the reason they are there.">
              <div className="space-y-1.5" data-testid="edit-who">
                {rawWho.map((w, wi) => (
                  <div key={wi} className="flex gap-1.5">
                    <input
                      className={`${INPUT} !w-32`}
                      value={w.name || ''}
                      list="aot-cast-datalist"
                      disabled={!canEdit}
                      onChange={(e) => edit({ who: rawWho.map((x, xi) => (xi === wi ? { ...x, name: e.target.value } : x)) })}
                    />
                    <input
                      className={INPUT}
                      value={w.why || ''}
                      disabled={!canEdit}
                      placeholder="Why they are here"
                      onChange={(e) => edit({ who: rawWho.map((x, xi) => (xi === wi ? { ...x, why: e.target.value } : x)) })}
                    />
                    {canEdit && (
                      <button type="button" className="px-1.5 text-slate-500 hover:text-rose-400" onClick={() => edit({ who: rawWho.filter((_, xi) => xi !== wi) })} aria-label="Remove">
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    )}
                  </div>
                ))}
                {canEdit && (
                  <button type="button" className="inline-flex items-center gap-1 text-[11px] text-indigo-300 hover:text-indigo-200" onClick={() => edit({ who: [...rawWho, { name: '', why: '' }] })} data-testid="add-who">
                    <Plus className="w-3 h-3" /> Add a character
                  </button>
                )}
              </div>
            </Field>

            <Field label="Single Beat" hint="The beat card's own words (Stage 1). Reword it here only when this scene needs it said differently.">
              <AutoText value={open.ledger?.singleBeat || ''} onChange={(v) => edit({ singleBeat: v })} minRows={2} disabled={!canEdit} data-testid="edit-beat" />
            </Field>

            <div className="grid grid-cols-2 gap-3">
              <Field label="Party Join" hint="Set on the beat card in Stage 1. It shows here as soon as it changes there.">
                <div className={`${INPUT} min-h-[2.4rem] opacity-80`} data-testid="edit-join">{l.joins.join(', ') || 'None'}</div>
              </Field>
              <Field label="Line Budget">
                <select
                  className={INPUT}
                  value={open.turningPoint && l.budget === 'turning' ? 'turning' : l.budget === 'turning' ? 'major' : l.budget}
                  disabled={!canEdit}
                  onChange={(e) => edit({ budget: e.target.value })}
                  data-testid="edit-budget"
                >
                  <option value="short">{BUDGETS.short.label} lines (quick beat)</option>
                  <option value="standard">{BUDGETS.standard.label} lines (default)</option>
                  <option value="major">{BUDGETS.major.label} lines (major or boss beat)</option>
                  {open.turningPoint && <option value="turning">{BUDGETS.turning.label} lines (Chapter Turning Point)</option>}
                </select>
              </Field>
            </div>

            <label className="flex items-start gap-2 text-xs text-slate-300">
              <input
                type="checkbox"
                className="mt-0.5 rounded border-slate-600 bg-slate-950 text-amber-500"
                checked={Boolean(open.turningPoint)}
                disabled={!canEdit}
                onChange={(e) => ctx.apply((ch) => setTurningPoint(ch, open.id, e.target.checked))}
                data-testid="turning-point"
              />
              <span>
                <strong className="text-amber-300">Chapter Turning Point</strong>: this scene may run 7 to 8 lines. One scene per chapter; a second one needs Approve Exception.
              </span>
            </label>

            <Field label="Wayfinding" hint='The next playable destination, or "Stay in current area". Code corrects it when the next row sits on another map.'>
              <input className={INPUT} value={open.ledger?.wayfinding || ''} disabled={!canEdit} onChange={(e) => edit({ wayfinding: e.target.value })} data-testid="edit-wayfinding" />
            </Field>

            <Field label="New facts this scene establishes" hint="One per line. They join Already Known Facts for every later row.">
              <AutoText value={(open.ledger?.newFacts || []).join('\n')} onChange={(v) => edit({ newFacts: v.split('\n') })} minRows={2} disabled={!canEdit} data-testid="edit-facts" />
            </Field>

            <Field label="Leaves the party after this scene" hint="Names separated by commas. Usually empty.">
              <input className={INPUT} value={(open.ledger?.leaves || []).join(', ')} disabled={!canEdit} onChange={(e) => edit({ leaves: e.target.value.split(',').map((x) => x.replace(/^\s+/, '')) })} data-testid="edit-leaves" />
            </Field>

            {(check.byScene[open.id] || []).filter((e) => e.level === 'blocked').map((e, i) => (
              <BlockedBanner key={`b${i}`} text={e.msg} testId="row-errors" />
            ))}
            {(check.byScene[open.id] || []).filter((e) => !e.ex && e.level !== 'blocked').length > 0 && (
              <ul className="rounded-lg border border-amber-500/30 bg-amber-950/20 p-3 text-xs text-amber-200 list-disc pl-6 space-y-0.5" data-testid="row-warnings">
                {check.byScene[open.id]
                  .filter((e) => !e.ex && e.level !== 'blocked')
                  .map((e, i) => (
                    <li key={i}>{warningText(e.msg)}</li>
                  ))}
              </ul>
            )}
            {(check.byScene[open.id] || [])
              .filter((e) => e.ex)
              .map((e, i) => (
                <ExceptionNote key={i} message={e.msg} onAllow={() => allowEx(e.ex)} />
              ))}
            <div className="flex flex-wrap gap-2">
              {l.joins.length > 1 && hasEx(beatById.get(open.beatId), 'MULTI_JOIN') && (
                <ExceptionPill label={EXCEPTIONS.MULTI_JOIN} onUndo={() => ctx.apply((ch) => allowBeatException(ch, open.beatId, 'MULTI_JOIN', false))} />
              )}
              {hasEx(open, 'EXTRA_TURNING') && <ExceptionPill label={EXCEPTIONS.EXTRA_TURNING} onUndo={() => ctx.apply((ch) => allowSceneException(ch, open.id, 'EXTRA_TURNING', false))} />}
            </div>

            <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-800">
              <Btn kind="primary" icon={RefreshCw} disabled={busy || !gate.ok || openRep.ledger === 'orphan'} onClick={() => regenRow(open.id)} data-testid="regenerate-row" title={gate.reason}>
                Regenerate Row
              </Btn>
              {canEdit && openRep.ledger === 'orphan' && (
                <Btn
                  kind="danger"
                  icon={Trash2}
                  onClick={() =>
                    ctx.confirm({
                      title: 'Delete this row?',
                      message: `${open.sceneId} has ${open.lines.length} drafted line${open.lines.length === 1 ? '' : 's'}. Deleting the row deletes them.`,
                      confirmLabel: 'Delete Row',
                      onConfirm: () => {
                        ctx.apply((ch) => deleteScene(ch, open.id));
                        setOpenId(null);
                      },
                    })
                  }
                  data-testid="delete-row"
                >
                  Delete Row
                </Btn>
              )}
            </div>
          </>
        )}
      </Drawer>
    </div>
  );
}
