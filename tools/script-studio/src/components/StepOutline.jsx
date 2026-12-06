// Stage 2: Step Outline (Scene & State Ledger). Map assignments, physical staging, party joins and line budgets.
// One Beat Card = one Scene Row = one Playable Map Room.
import React, { useState } from 'react';
import { Sparkles, Lock, Unlock, RefreshCw, Plus, Trash2, ArrowRight, Check, AlertTriangle, Star } from 'lucide-react';
import { Btn, ActionBar, Drawer, Field, AutoText, GateBanner, EmptyState, INPUT } from './ui.jsx';
import { BUDGETS, QUICK_CAST } from '../lib/constants.js';
import {
  ledgerOf,
  budgetOf,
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
    if (check.errors.length) return ctx.setError(`Cannot approve Stage 2 yet. ${check.errors.slice(0, 4).join(' ')}${check.errors.length > 4 ? ` (and ${check.errors.length - 4} more)` : ''}`);
    ctx.apply((ch) => approveStage(ch, 'outline'));
    return ctx.toast('Step Outline approved and locked.');
  };

  const edit = (patch) => ctx.apply((ch) => editRow(ch, open.id, patch, maps));
  const l = open ? ledgerOf(open) : null;
  const rawWho = open?.ledger?.who || [];
  const castOptions = [...new Set([...QUICK_CAST.filter((n) => n !== 'Tom'), 'Amy', 'Michael', 'Lachlan', 'Isla', 'Bobby', 'Ilan'])];

  return (
    <div className="space-y-4" data-testid="stage-outline">
      <GateBanner gate={gate} approved={approved} />

      {chapter.scenes.length === 0 && missing.length === 0 ? (
        <EmptyState title="No scene rows yet">Approve the Story Break in Stage 1 first. Each beat card becomes one row here.</EmptyState>
      ) : (
        <div className="bg-slate-900/60 border border-slate-800 rounded-xl overflow-x-auto">
          <table className="w-full text-left text-xs" data-testid="ledger-table">
            <thead className="bg-slate-900 text-[10px] uppercase tracking-wider text-slate-400">
              <tr>
                <th className="px-3 py-2.5 w-[15%]">Scene</th>
                <th className="px-3 py-2.5 w-[13%]">Map Room</th>
                <th className="px-3 py-2.5 w-[24%]">Who & Why</th>
                <th className="px-3 py-2.5 w-[22%]">Single Beat</th>
                <th className="px-3 py-2.5 w-[7%]">Join</th>
                <th className="px-3 py-2.5 w-[7%]">Line Budget</th>
                <th className="px-3 py-2.5 w-[12%]">Wayfinding</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80">
              {chapter.scenes.map((sc, i) => {
                const row = ledgerOf(sc);
                const b = budgetOf(sc);
                const rep = sync[i];
                const stale = rep.ledger === 'stale' || rep.ledger === 'orphan';
                const errs = check.byScene[sc.id] || [];
                return (
                  <tr
                    key={sc.id}
                    onClick={() => setOpenId(sc.id)}
                    data-testid="ledger-row"
                    data-sync={rep.ledger}
                    className={`cursor-pointer align-top hover:bg-slate-800/50 ${openId === sc.id ? 'bg-slate-800/60' : ''} ${stale ? 'bg-amber-950/20' : ''}`}
                  >
                    <td className="px-3 py-2.5">
                      <div className="flex items-center gap-1.5">
                        <span className="font-mono text-[10px] text-indigo-300">{sc.sceneId}</span>
                        {stale && <span className="text-[9px] font-bold uppercase px-1.5 py-0.5 rounded bg-amber-500/20 text-amber-300" data-testid="row-outofsync">Out of Sync</span>}
                        {!stale && errs.length > 0 && <AlertTriangle className="w-3 h-3 text-rose-400" data-testid="row-error" />}
                      </div>
                      <div className="text-slate-100 font-medium mt-0.5">{sc.title || <span className="text-slate-500">Untitled</span>}</div>
                    </td>
                    <td className="px-3 py-2.5">
                      {sc.mapId ? (
                        <>
                          <div className="font-mono text-[11px] text-slate-200" data-testid="row-map">{sc.mapId}</div>
                          <div className="text-slate-400">{sc.location}</div>
                        </>
                      ) : (
                        <span className="text-slate-500">Not set</span>
                      )}
                    </td>
                    <td className="px-3 py-2.5 text-slate-300">
                      {row.who.length ? (
                        row.who.map((w, wi) => (
                          <div key={wi}>
                            <span className="font-semibold text-slate-100">{w.name}</span>
                            {w.why && <span className="text-slate-400">: {w.why}</span>}
                          </div>
                        ))
                      ) : (
                        <span className="text-slate-500">Nobody yet</span>
                      )}
                    </td>
                    <td className="px-3 py-2.5 text-slate-300">{row.singleBeat || <span className="text-slate-500">Not set</span>}</td>
                    <td className="px-3 py-2.5" data-testid="row-join">{/^none$/i.test(row.join) ? <span className="text-slate-500">None</span> : <span className="text-emerald-300 font-semibold">{row.join}</span>}</td>
                    <td className="px-3 py-2.5 whitespace-nowrap" data-testid="row-budget">
                      {b.min} to {b.max}
                      {sc.turningPoint && <Star className="inline w-3 h-3 ml-1 text-amber-300" />}
                    </td>
                    <td className="px-3 py-2.5 text-slate-300" data-testid="row-wayfinding">{row.wayfinding || <span className="text-slate-500">Not set</span>}</td>
                  </tr>
                );
              })}
              {missing.map((b) => (
                <tr key={b.id} className="bg-slate-950/40" data-testid="ledger-missing">
                  <td className="px-3 py-2.5 text-amber-300 font-medium" colSpan={2}>
                    Beat {beatIndex.get(b.id) + 1} has no row yet
                  </td>
                  <td className="px-3 py-2.5 text-slate-400" colSpan={4}>
                    {b.text}
                  </td>
                  <td className="px-3 py-2.5">
                    {canEdit && p.approved.break && (
                      <button
                        type="button"
                        className="inline-flex items-center gap-1 text-[11px] text-indigo-300 hover:text-indigo-200"
                        onClick={() => ctx.apply((ch) => applyRow(ch, b.id, { singleBeat: b.text, wayfinding: 'Stay in current area' }, maps))}
                        data-testid="add-row"
                      >
                        <Plus className="w-3 h-3" /> Add row by hand
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <ActionBar
        left={
          <Btn kind="primary" icon={Sparkles} disabled={busy || !gate.ok} onClick={generate} data-testid="generate-outline" title={gate.reason || (partial ? 'Writes only the rows that are missing or Out of Sync' : '')}>
            Generate Outline
          </Btn>
        }
        note={`${chapter.scenes.length} row${chapter.scenes.length === 1 ? '' : 's'} for ${p.beats.length} beat card${p.beats.length === 1 ? '' : 's'}${check.errors.length && chapter.scenes.length ? ` · ${check.errors.length} to fix before approval` : ''}`}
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
                <select className={INPUT} value={open.mapId || ''} disabled={!canEdit} onChange={(e) => edit({ mapId: e.target.value })} data-testid="edit-map">
                  <option value="">Choose a playable map</option>
                  {open.mapId && !maps.some((m) => m.id === open.mapId) && <option value={open.mapId}>{open.mapId} (not a playable map)</option>}
                  {maps.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.id} · {m.name}
                      {m.region ? ` (${m.region})` : ''}
                    </option>
                  ))}
                </select>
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

            <Field label="Single Beat" hint="At most one primary story beat.">
              <AutoText value={open.ledger?.singleBeat || ''} onChange={(v) => edit({ singleBeat: v })} minRows={2} disabled={!canEdit} data-testid="edit-beat" />
            </Field>

            <div className="grid grid-cols-2 gap-3">
              <Field label="Join" hint="None, or at most one recruitable character.">
                <select className={INPUT} value={l.join} disabled={!canEdit} onChange={(e) => edit({ join: e.target.value })} data-testid="edit-join">
                  <option value="None">None</option>
                  {!castOptions.includes(l.join) && !/^none$/i.test(l.join) && <option value={l.join}>{l.join}</option>}
                  {castOptions.map((n) => (
                    <option key={n} value={n}>
                      {n}
                    </option>
                  ))}
                </select>
              </Field>
              <Field label="Line Budget">
                <select
                  className={INPUT}
                  value={open.turningPoint && l.budget === 'turning' ? 'turning' : l.budget === 'turning' ? 'major' : l.budget}
                  disabled={!canEdit}
                  onChange={(e) => edit({ budget: e.target.value })}
                  data-testid="edit-budget"
                >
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
                <strong className="text-amber-300">Chapter Turning Point</strong>: this scene may run 7 to 8 lines. Only one scene per chapter; switching it on here switches it off everywhere else.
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

            {(check.byScene[open.id] || []).length > 0 && (
              <ul className="rounded-lg border border-rose-500/30 bg-rose-950/20 p-3 text-xs text-rose-200 list-disc pl-6 space-y-0.5" data-testid="row-errors">
                {check.byScene[open.id].map((e, i) => (
                  <li key={i}>{e}</li>
                ))}
              </ul>
            )}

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
