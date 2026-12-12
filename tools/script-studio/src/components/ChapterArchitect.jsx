// Stage 0: Chapter Architect (ssarch1). Progressive expansion from a 1 to 2 sentence starter into a 5-Zone Pacing Spine,
// ahead of Stage 1. Nothing here blocks anything downstream: Stage 1 reads the spine when it exists and works without it.
import React from 'react';
import { Sparkles, Wand2, Plus, Trash2, ArrowUp, ArrowDown, X, UserPlus, Check } from 'lucide-react';
import { Btn, ActionBar, AutoText, GateBanner, EmptyState, INPUT, Field, WarningBanner, BlockedBadge, WarningPill } from './ui.jsx';
import MapPicker from './MapPicker.jsx';
import { LENGTH_TIERS, ZONES, BUDGETS, SLOT_BUDGETS, RECRUITABLE } from '../lib/constants.js';
import { architectOf, setArchitect, normSlot, spineCheck, zoneAllocation, generateGate, setBeats, normJoins } from '../lib/pipeline.js';
import { runArchitect, runBreak } from '../lib/runners.js';
import { money } from '../lib/telemetry.js';

const LOCK_FIELDS = [
  ['region', 'Region', false],
  ['candidateMaps', 'Candidate maps', true],
  ['expectedPartyAndJoins', 'Expected party and joins', true],
  ['blockObject', 'Block object', false],
  ['bossAndCoin', 'Boss and coin', false],
  ['knowledgeCeiling', 'Knowledge ceiling', false],
];

const tierLine = (t) => `${t.label}: ${t.min} to ${t.max} conversations (at most ${t.majorMax} major 5 to 6 line scenes; the rest short 1 to 2 or standard 2 to 4 lines)`;

export default function ChapterArchitect({ ctx }) {
  const { chapter, busy, maps } = ctx;
  const a = architectOf(chapter);
  const tier = LENGTH_TIERS[a.lengthTier];
  const gate = generateGate(chapter, 'architect');
  const check = spineCheck(a, maps, ZONES);
  const beatsExist = chapter.pipeline.beats.length > 0;
  const stage1Approved = chapter.pipeline.approved.break;
  const divergences = (a.canonLocks?.canonDivergences || []).filter((d) => !a.acknowledged.includes(d));

  const patch = (p) => ctx.apply((ch) => setArchitect(ch, p));
  const setSpine = (spine) => patch({ spine: spine.map((s, i) => normSlot(s, i)) });
  const editSlot = (i, p) => setSpine(a.spine.map((s, k) => (k === i ? { ...s, ...p } : s)));

  const architectRun = async () => {
    const st = ctx.getState();
    const r = await runArchitect({ api: ctx.api, vaultDocs: st.vaultDocs, chapters: st.chapters, chapter: ctx.getChapter() });
    ctx.apply((ch) => setArchitect(ch, { canonLocks: r.canonLocks, expandedPremise: r.expandedPremise, spine: r.spine, acknowledged: r.acknowledged, at: new Date().toISOString(), telemetry: r.telemetry }));
    return r;
  };

  const generate = () =>
    ctx.run('Stage 0: extracting canon locks and building the 5-Zone Pacing Spine (Claude Opus 5.5, high)...', async () => {
      const r = await architectRun();
      ctx.toast(`${r.spine.length} conversations across 5 zones.${r.notes.length ? ` ${r.notes.length} slot${r.notes.length === 1 ? '' : 's'} adjusted to the tier.` : ''}`);
    });

  const generateWithBeats = () =>
    ctx.run('Stage 0: building the spine, then expanding it into Stage 1 beats...', async () => {
      const r = await architectRun();
      if (ctx.getChapter().pipeline.approved.break) {
        ctx.toast(`Spine ready (${r.spine.length} conversations). Stage 1 is approved and locked, so its beats were not replaced. Unlock Stage 1 to expand the spine.`);
        return;
      }
      ctx.setStatus('Stage 1: expanding each spine slot into one beat card...');
      const st = ctx.getState();
      const b = await runBreak({ api: ctx.api, vaultDocs: st.vaultDocs, chapters: st.chapters, chapter: ctx.getChapter() });
      ctx.apply((ch) => setBeats(ch, b.beats));
      ctx.toast(`Spine ready and ${b.beats.length} beat cards written in Stage 1, one per slot.`);
    });

  const onGenerateWithBeats = () => {
    if (beatsExist && !stage1Approved) {
      ctx.confirm({
        title: 'Replace the Stage 1 beat cards?',
        message: `This builds a new spine and replaces the ${chapter.pipeline.beats.length} beat cards with one card per slot. Rows are matched to cards by id, never by position; a row with drafted lines is kept.`,
        confirmLabel: 'Generate Spine + Stage 1 Beats',
        onConfirm: generateWithBeats,
      });
    } else generateWithBeats();
  };

  const alloc = a.spine.length ? zoneAllocation(a.spine.length, ZONES) : [];
  const t = a.telemetry;

  return (
    <div className="max-w-5xl mx-auto space-y-4" data-testid="stage-architect">
      <GateBanner gate={gate} />

      <section className="bg-slate-900/70 border border-slate-800 rounded-xl p-4 space-y-3">
        <Field label="Starter (1 to 2 sentences)" hint="What this chapter is about and what it needs to achieve. Your words win over story-thread.md and bestiary-v11.md; Hard World-State Facts stay locks.">
          <AutoText value={a.starter} onChange={(v) => patch({ starter: v })} minRows={2} placeholder="What this chapter is about, and what it needs to achieve." data-testid="architect-starter" />
        </Field>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          <Field label="Length tier">
            <select className={INPUT} value={a.lengthTier} onChange={(e) => patch({ lengthTier: e.target.value })} data-testid="architect-tier">
              {Object.values(LENGTH_TIERS).map((x) => (
                <option key={x.id} value={x.id}>
                  {tierLine(x)}
                </option>
              ))}
            </select>
          </Field>
          <Field label="Must-hit notes (optional)" hint="Specific gags, recruits or set-pieces this chapter must include.">
            <AutoText value={a.mustHitNotes} onChange={(v) => patch({ mustHitNotes: v })} minRows={2} data-testid="architect-notes" />
          </Field>
        </div>
      </section>

      {divergences.map((d) => (
        <WarningBanner key={d} text={`Canon divergence: ${d} The chapter follows your starter.`} actions={[{ label: 'Acknowledge Override', testId: 'ack-divergence', onClick: () => patch({ acknowledged: [...a.acknowledged, d] }) }]} testId="architect-divergence" />
      ))}
      {check.warnings.map((w) => (
        <WarningBanner key={w} text={w} testId="spine-warning" />
      ))}

      {a.canonLocks && (
        <section className="bg-slate-900/70 border border-slate-800 rounded-xl p-4 space-y-3" data-testid="canon-locks">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-300">Canon Locks (Step 0A)</span>
            {a.acknowledged.length > 0 && <span className="text-[10px] text-slate-500">{a.acknowledged.length} divergence{a.acknowledged.length === 1 ? '' : 's'} acknowledged</span>}
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {LOCK_FIELDS.map(([key, label, isList]) => (
              <Field key={key} label={label} hint={isList ? 'Separate items with semicolons.' : ''}>
                <AutoText
                  value={isList ? (a.canonLocks[key] || []).join('; ') : a.canonLocks[key] || ''}
                  onChange={(v) => patch({ canonLocks: { ...a.canonLocks, [key]: isList ? v.split(';').map((x) => x.trim()).filter(Boolean) : v } })}
                  data-testid={`lock-${key}`}
                />
              </Field>
            ))}
          </div>
        </section>
      )}

      {(a.expandedPremise || a.spine.length > 0) && (
        <section className="bg-slate-900/70 border border-slate-800 rounded-xl p-4 space-y-2">
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-300">Expanded Premise</span>
          <AutoText value={a.expandedPremise} onChange={(v) => patch({ expandedPremise: v })} minRows={2} data-testid="architect-premise" />
        </section>
      )}

      {a.spine.length === 0 ? (
        <EmptyState title="No pacing spine yet">
          Type the starter, pick a length tier, then press <strong>Generate Pacing Spine</strong>. Stage 1 also works without a spine.
        </EmptyState>
      ) : (
        <section className="space-y-3" data-testid="spine">
          {ZONES.map((z, zi) => {
            const slots = a.spine.map((s, i) => ({ s, i })).filter(({ s }) => Number(s.zone) === z.n);
            return (
              <div key={z.n} className="rounded-xl border border-slate-800 bg-slate-900/50 p-3 space-y-2" data-testid="spine-zone">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="text-xs font-bold text-indigo-300">Zone {z.n}: {z.label}</span>
                  <span className="text-[10px] text-slate-500">{slots.length} of {alloc[zi] ?? 0} aimed</span>
                  <span className="text-[10px] text-slate-500 flex-1">{z.aim}</span>
                </div>
                {slots.map(({ s, i }) => (
                  <div key={s.slotId} className="rounded-lg border border-slate-800 bg-slate-950/50 p-2.5 space-y-2" data-testid="spine-slot">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="font-mono text-xs font-bold text-indigo-300 w-6">{i + 1}</span>
                      <select className={`${INPUT} !w-auto !py-1 !text-xs`} value={s.zone} onChange={(e) => editSlot(i, { zone: Number(e.target.value) })} aria-label="Zone" data-testid="slot-zone">
                        {ZONES.map((x) => (
                          <option key={x.n} value={x.n}>
                            Zone {x.n}
                          </option>
                        ))}
                      </select>
                      <div className="min-w-[12rem]">
                        <MapPicker value={s.mapId} maps={maps} onChange={(id) => editSlot(i, { mapId: id })} testId="slot-map" />
                      </div>
                      <select className={`${INPUT} !w-auto !py-1 !text-xs`} value={s.targetBudget} onChange={(e) => editSlot(i, { targetBudget: e.target.value })} aria-label="Target budget" data-testid="slot-budget">
                        {SLOT_BUDGETS.map((b) => (
                          <option key={b} value={b}>
                            {b} ({BUDGETS[b].label} lines)
                          </option>
                        ))}
                      </select>
                      <div className="flex flex-wrap items-center gap-1" data-testid="slot-joins">
                        <UserPlus className="w-3 h-3 text-slate-500" />
                        {s.joins.map((n) => (
                          <span key={n} className="inline-flex items-center gap-1 text-[10px] font-semibold px-2 py-0.5 rounded-full border border-emerald-500/40 bg-emerald-500/15 text-emerald-200">
                            {n}
                            <button type="button" aria-label={`Remove ${n}`} onClick={() => editSlot(i, { joins: s.joins.filter((x) => x !== n) })}>
                              <X className="w-2.5 h-2.5" />
                            </button>
                          </span>
                        ))}
                        <select value="" onChange={(e) => e.target.value && editSlot(i, { joins: normJoins([...s.joins, e.target.value]) })} className="bg-slate-950 border border-slate-700 rounded-full pl-1.5 pr-0.5 py-0.5 text-[10px] text-slate-400 w-[4.2rem]" aria-label="Add a join">
                          <option value="">+ Join</option>
                          {RECRUITABLE.filter((n) => !s.joins.includes(n)).map((n) => (
                            <option key={n} value={n}>
                              {n}
                            </option>
                          ))}
                        </select>
                        {s.joins.length > 1 && !s.joinOverride && (
                          <button type="button" className="px-2 py-0.5 rounded-md border border-amber-400/60 bg-amber-500/20 text-[10px] font-semibold text-amber-100" onClick={() => editSlot(i, { joinOverride: true })} data-testid="slot-join-override">
                            Approve Exception
                          </button>
                        )}
                        {s.joins.length > 1 && s.joinOverride && <WarningPill text="Multiple joins approved" />}
                      </div>
                      <span className="flex-1" />
                      <button type="button" title="Move up" disabled={i === 0} onClick={() => setSpine(a.spine.map((x, k) => (k === i - 1 ? a.spine[i] : k === i ? a.spine[i - 1] : x)))} className="p-1 text-slate-400 hover:text-white disabled:opacity-20">
                        <ArrowUp className="w-3.5 h-3.5" />
                      </button>
                      <button type="button" title="Move down" disabled={i === a.spine.length - 1} onClick={() => setSpine(a.spine.map((x, k) => (k === i + 1 ? a.spine[i] : k === i ? a.spine[i + 1] : x)))} className="p-1 text-slate-400 hover:text-white disabled:opacity-20">
                        <ArrowDown className="w-3.5 h-3.5" />
                      </button>
                      <button type="button" title="Add a slot below" onClick={() => setSpine([...a.spine.slice(0, i + 1), { zone: s.zone, mapId: s.mapId, targetBudget: 'standard', joins: [], beatRole: '', plotTurnSummary: '' }, ...a.spine.slice(i + 1)])} className="p-1 text-slate-400 hover:text-indigo-300" data-testid="slot-add">
                        <Plus className="w-3.5 h-3.5" />
                      </button>
                      <button type="button" title="Delete this slot" onClick={() => setSpine(a.spine.filter((_, k) => k !== i))} className="p-1 text-slate-400 hover:text-rose-400" data-testid="slot-delete">
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </div>
                    <input className={`${INPUT} !py-1 !text-xs`} value={s.beatRole} onChange={(e) => editSlot(i, { beatRole: e.target.value })} placeholder="Beat role: the job of this conversation" data-testid="slot-role" />
                    <AutoText value={s.plotTurnSummary} onChange={(v) => editSlot(i, { plotTurnSummary: v })} placeholder="Plot turn: what this conversation changes in the story" className="!text-xs" data-testid="slot-turn" />
                    {check.blockedBySlot[i] && <BlockedBadge text={check.blockedBySlot[i]} />}
                  </div>
                ))}
              </div>
            );
          })}
        </section>
      )}

      {t && (
        <p className="text-[11px] text-slate-500" data-testid="architect-telemetry">
          Last run {a.at ? new Date(a.at).toLocaleString() : ''}: {t.calls.map((c) => `${c.role} ${c.model}`).join(', ')}. Estimated cost {money(t.cost)}.
        </p>
      )}

      <ActionBar
        left={
          <>
            <Btn kind="primary" icon={Sparkles} disabled={busy || !gate.ok} onClick={generate} data-testid="generate-spine" title={gate.reason}>
              Generate Pacing Spine
            </Btn>
            <Btn icon={Wand2} disabled={busy || !gate.ok} onClick={onGenerateWithBeats} data-testid="generate-spine-beats" title={gate.reason}>
              Generate Spine + Stage 1 Beats
            </Btn>
          </>
        }
        note={a.spine.length ? `${a.spine.length} conversations · ${tier.label} tier ${tier.min} to ${tier.max}` : `${tier.label} tier: ${tier.min} to ${tier.max} conversations`}
        right={
          a.spine.length > 0 && (
            <Btn icon={Check} onClick={() => ctx.setStage && ctx.setStage('break')} data-testid="go-stage1">
              Open Stage 1
            </Btn>
          )
        }
      />
    </div>
  );
}
