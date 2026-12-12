// Stage 5: Polish & QA. Three substages on three separate screens:
//   5A Mechanical Check (code only, instant), 5B Logic & Continuity Audit (fresh context), 5C Comedy & Warmth Punch-Up (optional).
import React, { useState } from 'react';
import { CheckCircle2, ShieldCheck, Wand2, Sparkles, Check, X, Lock, AlertCircle } from 'lucide-react';
import { Btn, GateBanner, EmptyState, AutoText, INPUT, ExceptionPill } from './ui.jsx';
import { MAX_LINE_CHARS, EXCEPTIONS } from '../lib/constants.js';
import {
  roomLabel,
  generateGate,
  applyAudit,
  applyLinePatches,
  markDraftSynced,
  setPunchUp,
  acceptPunchUp,
  linesSig,
  approvedExceptions,
  allowBeatException,
  allowSceneException,
  allowLineException,
} from '../lib/pipeline.js';
import { runAudit, runRewrite, runPunchUp } from '../lib/runners.js';

const SUBS = [
  { id: 'a', label: '5A Mechanical Check', icon: CheckCircle2 },
  { id: 'b', label: '5B Logic & Continuity', icon: ShieldCheck },
  { id: 'c', label: '5C Comedy & Warmth', icon: Wand2 },
];

const AUDIT_BADGE = {
  none: ['Not audited', 'bg-slate-800 text-slate-400 border-slate-700'],
  pass: ['Pass', 'bg-emerald-500/15 text-emerald-300 border-emerald-500/40'],
  fail: ['Fail', 'bg-rose-500/15 text-rose-300 border-rose-500/40'],
  stale: ['Audit again', 'bg-amber-500/15 text-amber-300 border-amber-500/40'],
};

function SceneRail({ ctx, badge, top }) {
  const { chapter, sync } = ctx;
  return (
    <nav className="bg-slate-900/60 border border-slate-800 rounded-xl p-2 flex md:block items-center gap-2 md:space-y-2 md:sticky md:top-40 md:self-start md:max-h-[calc(100vh-12rem)] md:overflow-y-auto min-w-0" data-testid="polish-rail">
      {top}
      <ul className="flex md:block gap-1 md:space-y-0.5 overflow-x-auto min-w-0">
        {chapter.scenes.map((s, i) => {
          const b = badge(s, sync[i], i);
          return (
            <li key={s.id} className="shrink-0">
              <button
                type="button"
                onClick={() => ctx.setActiveSceneId(s.id)}
                data-testid="polish-rail-scene"
                className={`w-full flex items-center gap-2 px-2 py-1.5 rounded-lg text-left text-xs transition ${s.id === ctx.activeSceneId ? 'bg-indigo-600/30 text-white' : 'text-slate-300 hover:bg-slate-800'}`}
              >
                <span className="font-mono text-[10px] text-slate-500 w-4">{i + 1}</span>
                <span className="truncate flex-1">{s.title || s.sceneId}</span>
                {b && (
                  <span className={`shrink-0 text-[9px] font-bold uppercase px-1.5 py-0.5 rounded border ${b[1]}`} data-testid="rail-badge">
                    {b[0]}
                  </span>
                )}
              </button>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}

function ReadLines({ lines, flagged = new Set() }) {
  return (
    <div className="space-y-1.5">
      {lines.map((l, i) => (
        <div key={l.id || i} className={`rounded-lg px-3 py-2 text-sm border ${flagged.has(i + 1) ? 'border-rose-500/40 bg-rose-950/20' : 'border-slate-800 bg-slate-900/50'}`} data-testid="audit-line">
          <span className="font-mono text-[10px] text-slate-500 mr-2">L{i + 1}</span>
          <span className="font-semibold text-slate-100">{l.speaker}</span>
          {l.mood && l.mood !== 'none' && <span className="text-slate-500"> ({l.mood})</span>}
          {l.locked && <Lock className="inline w-3 h-3 ml-1 text-emerald-400" />}
          <span className="text-slate-300">: {l.text}</span>
        </div>
      ))}
    </div>
  );
}

// ---------------------------------------------------------------------------
// 5A: Mechanical Check. Zero AI. Only scenes with hard errors are listed.
// ---------------------------------------------------------------------------
// The approved exceptions of the chapter, each with Undo. They are not errors and block nothing.
function ApprovedList({ ctx }) {
  const list = approvedExceptions(ctx.chapter);
  if (!list.length) return null;
  const undo = (x) =>
    ctx.apply((ch) =>
      x.scope === 'beat' ? allowBeatException(ch, x.beatId, x.code, false) : x.scope === 'scene' ? allowSceneException(ch, x.sceneKey, x.code, false) : allowLineException(ch, x.sceneKey, x.lineId, x.code, false)
    );
  return (
    <section className="max-w-3xl mx-auto rounded-xl border border-slate-800 bg-slate-900/40 px-4 py-3 space-y-2" data-testid="approved-exceptions">
      <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Approved exceptions ({list.length}): not counted as errors</p>
      <ul className="space-y-1.5">
        {list.map((x, i) => (
          <li key={i} className="flex flex-wrap items-center gap-2 text-xs text-slate-300" data-testid="approved-exception">
            <span className="font-mono text-[10px] text-indigo-300">{x.where}</span>
            <ExceptionPill label={EXCEPTIONS[x.code] || x.code} onUndo={() => undo(x)} />
          </li>
        ))}
      </ul>
    </section>
  );
}

// Every WARNING (Not Blocked) item of the linter (ssarch1): style flags, line budget, narrator and action lines, trait
// cooldown and the rest. They never block approval; a creative guardrail carries Approve Exception.
function StyleFlags({ ctx }) {
  const flags = ctx.styleFlags || [];
  if (!flags.length) return null;
  const allow = (e) => ctx.apply((ch) => (e.exScope === 'line' ? allowLineException(ch, e.sceneKey, e.lineId, e.ex, true) : allowSceneException(ch, e.sceneKey, e.ex, true)));
  return (
    <section className="max-w-3xl mx-auto bg-amber-950/20 border border-amber-500/30 rounded-xl p-4 space-y-2" data-testid="style-flags" data-state="warning">
      <h3 className="text-xs font-bold uppercase tracking-wider text-amber-300">
        WARNING (Not Blocked): <span data-testid="style-flag-count">{flags.length}</span> <span className="font-normal normal-case text-amber-200/70">advisory items, none of them blocks approval</span>
      </h3>
      <ul className="space-y-1">
        {flags.map((f, i) => (
          <li key={i} className="flex flex-wrap items-start gap-1.5 text-[11px] text-amber-100" data-testid="style-flag" data-code={f.code}>
            <span className="flex-1 min-w-[12rem]">
              <span className="font-mono text-amber-300">{f.sceneId} L{f.lineIndex + 1}</span> ({f.speaker || 'n/a'}) {f.code}: {f.message}
            </span>
            {f.ex && (
              <button type="button" onClick={() => allow(f)} className="shrink-0 px-2 py-0.5 rounded-md border border-amber-400/60 bg-amber-500/20 hover:bg-amber-500/30 font-semibold text-amber-100" data-testid="allow-exception">
                Approve Exception
              </button>
            )}
          </li>
        ))}
      </ul>
    </section>
  );
}

function Mechanical({ ctx }) {
  const { chapter, mech } = ctx;
  if (mech.length === 0) {
    return (
      <div className="space-y-4">
        <div className="max-w-2xl mx-auto bg-emerald-950/30 border border-emerald-500/40 rounded-xl p-10 text-center space-y-2" data-testid="all-clear">
          <CheckCircle2 className="w-10 h-10 mx-auto text-emerald-400" />
          <p className="text-base font-bold text-emerald-200">All Clear</p>
          <p className="text-xs text-emerald-200/70">
            Zero BLOCKED items: no banned or deprecated words, no em dashes, no unknown speaker, no TNB "!" or ALL-CAPS, no empty line, {MAX_LINE_CHARS} characters or fewer, and Nara never speaks. Advisory warnings, if any, are listed below.
          </p>
        </div>
        <StyleFlags ctx={ctx} />
        <ApprovedList ctx={ctx} />
      </div>
    );
  }
  const groups = [];
  for (const e of mech) {
    let g = groups.find((x) => x.sceneKey === e.sceneKey);
    if (!g) groups.push((g = { sceneKey: e.sceneKey, sceneId: e.sceneId, title: e.title, byLine: new Map() }));
    if (!g.byLine.has(e.lineId)) g.byLine.set(e.lineId, []);
    g.byLine.get(e.lineId).push(e);
  }
  const editLine = (sceneKey, lineId, patch) =>
    ctx.apply((ch) => ({ ...ch, scenes: ch.scenes.map((s) => (s.id === sceneKey ? { ...s, lines: s.lines.map((l) => (l.id === lineId ? { ...l, ...patch } : l)) } : s)) }));
  const allow = (e) => ctx.apply((ch) => (e.exScope === 'line' ? allowLineException(ch, e.sceneKey, e.lineId, e.ex, true) : allowSceneException(ch, e.sceneKey, e.ex, true)));
  const removeLine = (sceneKey, lineId) => ctx.apply((ch) => ({ ...ch, scenes: ch.scenes.map((s) => (s.id === sceneKey ? { ...s, lines: s.lines.filter((l) => l.id !== lineId) } : s)) }));

  return (
    <div className="max-w-3xl mx-auto space-y-4" data-testid="mech-list">
      <p className="text-xs text-slate-400">
        <strong className="text-rose-300" data-testid="mech-count">BLOCKED: {mech.length}</strong> to clear in {groups.length} scene{groups.length === 1 ? '' : 's'}. Fix each line here; the list updates as you type. Every red item breaks an engine or privacy rule. Advisory warnings are listed below and never block.
      </p>
      {groups.map((g) => {
        const scene = chapter.scenes.find((s) => s.id === g.sceneKey);
        return (
          <section key={g.sceneKey} className="bg-slate-900/60 border border-slate-800 rounded-xl p-4 space-y-3" data-testid="mech-scene">
            <header className="flex items-center gap-2">
              <span className="font-mono text-[10px] text-indigo-300">{g.sceneId}</span>
              <h3 className="text-sm font-semibold text-white">{g.title}</h3>
              <span className="text-[11px] text-slate-500">{roomLabel(scene)}</span>
              {scene?.draftLocked && <span className="text-[10px] text-emerald-300 inline-flex items-center gap-1"><Lock className="w-3 h-3" /> scene locked</span>}
            </header>
            {[...g.byLine.entries()].map(([lineId, errs]) => {
              const idx = scene.lines.findIndex((l) => l.id === lineId);
              const line = scene.lines[idx];
              if (!line) return null;
              return (
                <div key={lineId} className={`rounded-lg border bg-slate-950/60 p-3 space-y-2 ${errs.every((e) => e.ex) ? 'border-amber-500/40' : 'border-rose-500/30'}`} data-testid="mech-line">
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-[11px] font-bold px-1.5 py-0.5 rounded bg-slate-800 text-indigo-300">L{idx + 1}</span>
                    <input className={`${INPUT} !w-28 !py-1 !text-xs font-semibold`} value={line.speaker} onChange={(e) => editLine(g.sceneKey, lineId, { speaker: e.target.value })} aria-label="Speaker" data-testid="mech-speaker" />
                    <span className={`text-[11px] font-mono px-1.5 py-0.5 rounded ${(line.text || '').length <= MAX_LINE_CHARS ? 'text-emerald-300 bg-emerald-500/15' : 'text-rose-300 bg-rose-500/15'}`}>
                      {(line.text || '').length} / {MAX_LINE_CHARS}
                    </span>
                    <span className="flex-1" />
                    <button type="button" className="text-[11px] text-slate-400 hover:text-rose-300" onClick={() => removeLine(g.sceneKey, lineId)} data-testid="mech-delete">
                      Delete line
                    </button>
                  </div>
                  <AutoText value={line.text} onChange={(v) => editLine(g.sceneKey, lineId, { text: v })} data-testid="mech-text" />
                  <ul className="space-y-0.5">
                    {errs.map((e, i) => (
                      <li key={i} className={`flex flex-wrap items-start gap-1.5 text-[11px] ${e.ex ? 'text-amber-300' : 'text-rose-300'}`} data-testid="mech-error" data-code={e.code} data-overridable={Boolean(e.ex)}>
                        <AlertCircle className="w-3 h-3 mt-0.5 shrink-0" /> <span className="flex-1 min-w-[12rem]">BLOCKED: {e.message}</span>
                        {e.ex && (
                          <button type="button" onClick={() => allow(e)} className="shrink-0 px-2 py-0.5 rounded-md border border-amber-400/60 bg-amber-500/20 hover:bg-amber-500/30 font-semibold text-amber-100" data-testid="allow-exception">
                            Approve Exception
                          </button>
                        )}
                      </li>
                    ))}
                  </ul>
                </div>
              );
            })}
          </section>
        );
      })}
      <StyleFlags ctx={ctx} />
      <ApprovedList ctx={ctx} />
    </div>
  );
}

// ---------------------------------------------------------------------------
// 5B: Logic & Continuity Audit. A stateless call per scene.
// ---------------------------------------------------------------------------
function Audit({ ctx, gate }) {
  const { chapter, sync, busy, bannedWords } = ctx;
  const idx = Math.max(0, chapter.scenes.findIndex((s) => s.id === ctx.activeSceneId));
  const scene = chapter.scenes[idx];
  const rep = sync[idx];
  const ready = (i) => chapter.scenes[i].draftLocked && sync[i].draft === 'locked';
  const pending = chapter.scenes.filter((s, i) => ready(i) && (sync[i].audit === 'none' || sync[i].audit === 'stale'));

  const auditOne = async (sceneKey) => {
    const st = ctx.getState();
    const r = await runAudit({ api: ctx.api, vaultDocs: st.vaultDocs, chapter: ctx.getChapter(), sceneKey });
    ctx.apply((ch) => applyAudit(ch, sceneKey, r.issues));
    return r.issues.length;
  };
  const run = () =>
    ctx.run(`Stage 5B: auditing ${scene.sceneId} in a fresh context...`, async () => {
      const n = await auditOne(scene.id);
      ctx.toast(n ? `${scene.sceneId}: ${n} issue${n === 1 ? '' : 's'} flagged.` : `${scene.sceneId} passed.`);
    });
  const runAll = () =>
    ctx.run('Stage 5B: auditing every locked scene...', async () => {
      let fails = 0;
      let done = 0;
      for (const s of pending) {
        ctx.setStatus(`Stage 5B: auditing ${s.sceneId} (${done + 1} of ${pending.length})...`);
        if (await auditOne(s.id)) fails++;
        done++;
      }
      ctx.toast(`Audited ${done} scene${done === 1 ? '' : 's'}: ${done - fails} passed, ${fails} failed.`);
    });
  const fix = () =>
    ctx.run(`Stage 5B: fixing the flagged issues of ${scene.sceneId}...`, async () => {
      const st = ctx.getState();
      const r = await runRewrite({ api: ctx.api, vaultDocs: st.vaultDocs, chapter: ctx.getChapter(), sceneKey: scene.id, dials: ctx.dials, bannedWords, issues: scene.audit.issues });
      ctx.apply((ch) => markDraftSynced(applyLinePatches(ch, scene.id, r.patches, 'Before Fix Flagged Issues'), scene.id));
      ctx.toast(`Rewrote ${r.patches.length} unlocked line${r.patches.length === 1 ? '' : 's'}. Run the audit again to confirm.`);
    });

  const issues = scene?.audit?.issues || [];
  const flagged = new Set(issues.map((x) => x.lineNumber));
  const sceneReady = scene && ready(idx);

  return (
    <div className="grid grid-cols-1 md:grid-cols-[14rem_1fr] gap-4" data-testid="audit-view">
      <SceneRail
        ctx={ctx}
        badge={(s, r, i) => (ready(i) ? AUDIT_BADGE[r.audit] : ['Not locked', 'bg-slate-900 text-slate-600 border-slate-800'])}
        top={
          <Btn kind="primary" icon={ShieldCheck} disabled={busy || !gate.ok || pending.length === 0} onClick={runAll} className="md:w-full justify-center shrink-0" data-testid="audit-all" title={gate.reason}>
            Audit All ({pending.length})
          </Btn>
        }
      />
      {scene && (
        <section className="space-y-3 min-w-0">
          <header className="flex flex-wrap items-center gap-2 bg-slate-900/70 border border-slate-800 rounded-xl px-4 py-3">
            <h2 className="text-xs font-bold uppercase tracking-wider text-indigo-300">{roomLabel(scene)}</h2>
            <span className="text-[11px] text-slate-500">
              {scene.sceneId} · {scene.title}
            </span>
            <span className={`text-[10px] font-bold uppercase px-2 py-0.5 rounded border ${AUDIT_BADGE[rep.audit][1]}`} data-testid="audit-badge">
              {AUDIT_BADGE[rep.audit][0]}
            </span>
            <span className="flex-1" />
            <Btn kind="primary" icon={ShieldCheck} disabled={busy || !gate.ok || !sceneReady} onClick={run} data-testid="run-audit" title={gate.reason || (sceneReady ? '' : 'Lock this scene in Stage 4 first')}>
              Run Audit
            </Btn>
          </header>
          {!sceneReady ? (
            <EmptyState title="This scene is not locked yet">Press Lock Scene in Stage 4 (Script Draft). The audit reads only locked, up-to-date scenes.</EmptyState>
          ) : (
            <div className="grid grid-cols-1 xl:grid-cols-2 gap-3">
              <div className="space-y-2">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Scene dialogue</p>
                <ReadLines lines={scene.lines} flagged={flagged} />
              </div>
              <div className="space-y-2" data-testid="audit-issues">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Flagged issues</p>
                {!scene.audit && <p className="text-xs text-slate-500">Not audited yet. The audit sees only this scene's ledger row, these lines and Hard World-State Facts.</p>}
                {scene.audit && rep.audit === 'stale' && <p className="text-xs text-amber-300">The lines changed since this audit. Run it again.</p>}
                {scene.audit && issues.length === 0 && <p className="text-xs text-emerald-300">No issues. The five checks passed.</p>}
                {issues.map((x, i) => (
                  <div key={i} className="rounded-lg border border-rose-500/30 bg-rose-950/20 p-3 text-xs space-y-1" data-testid="audit-issue">
                    <div className="flex items-center gap-2">
                      <span className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-slate-800 text-indigo-300">{x.lineNumber ? `L${x.lineNumber}` : 'Scene'}</span>
                      <span className="font-bold uppercase text-[10px] text-rose-300">{x.mode}</span>
                    </div>
                    <p className="text-slate-200">{x.problem}</p>
                    {x.fix && <p className="text-slate-400">Fix: {x.fix}</p>}
                  </div>
                ))}
                {issues.length > 0 && (
                  <Btn kind="warn" icon={Wand2} disabled={busy || !gate.ok} onClick={fix} data-testid="fix-flagged">
                    Fix Flagged Issues
                  </Btn>
                )}
                {issues.length > 0 && <p className="text-[11px] text-slate-500">Rewrites only unlocked lines. Locked lines are never touched.</p>}
              </div>
            </div>
          )}
        </section>
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// 5C: Comedy & Warmth Punch-Up. Optional, on demand, never overwrites silently.
// ---------------------------------------------------------------------------
function PunchUp({ ctx, gate }) {
  const { chapter, sync, busy, bannedWords } = ctx;
  const idx = Math.max(0, chapter.scenes.findIndex((s) => s.id === ctx.activeSceneId));
  const scene = chapter.scenes[idx];
  const sceneReady = scene && scene.draftLocked && sync[idx].draft === 'locked';
  const pu = scene?.punchUp && scene.punchUp.base === linesSig(scene.lines) ? scene.punchUp : null;

  const punch = () =>
    ctx.run(`Stage 5C: punching up ${scene.sceneId}...`, async () => {
      const st = ctx.getState();
      const r = await runPunchUp({ api: ctx.api, vaultDocs: st.vaultDocs, chapter: ctx.getChapter(), sceneKey: scene.id, bannedWords });
      ctx.apply((ch) => setPunchUp(ch, scene.id, r.lines));
      ctx.toast('Punched-up version ready. Compare, then accept it or keep the original.');
    });

  return (
    <div className="grid grid-cols-1 md:grid-cols-[14rem_1fr] gap-4" data-testid="punch-view">
      <SceneRail ctx={ctx} badge={(s) => (s.punchUp ? ['Compare', 'bg-violet-500/15 text-violet-300 border-violet-500/40'] : null)} />
      {scene && (
        <section className="space-y-3 min-w-0">
          <header className="flex flex-wrap items-center gap-2 bg-slate-900/70 border border-slate-800 rounded-xl px-4 py-3">
            <h2 className="text-xs font-bold uppercase tracking-wider text-indigo-300">{roomLabel(scene)}</h2>
            <span className="text-[11px] text-slate-500">
              {scene.sceneId} · {scene.title}
            </span>
            <span className="flex-1" />
            <Btn kind="primary" icon={Sparkles} disabled={busy || !gate.ok || !sceneReady} onClick={punch} data-testid="punch-scene" title={gate.reason || (sceneReady ? '' : 'Lock this scene in Stage 4 first')}>
              Punch-Up Scene
            </Btn>
            <Btn kind="approve" icon={Check} disabled={busy || !pu} onClick={() => { ctx.apply((ch) => acceptPunchUp(ch, scene.id)); ctx.toast('Punch-up accepted. The earlier lines are in Earlier versions (Stage 4).'); }} data-testid="accept-punch">
              Accept Punch-Up
            </Btn>
            <Btn icon={X} disabled={busy || !scene.punchUp} onClick={() => { ctx.apply((ch) => setPunchUp(ch, scene.id, null)); ctx.toast('Kept the original.'); }} data-testid="keep-original">
              Keep Original
            </Btn>
          </header>
          {!sceneReady ? (
            <EmptyState title="This scene is not locked yet">Press Lock Scene in Stage 4 (Script Draft) first. Punch-up is optional.</EmptyState>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3" data-testid="punch-diff">
              <div className="space-y-2">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Current Draft</p>
                {scene.lines.map((l, i) => (
                  <div key={l.id} className="rounded-lg px-3 py-2 text-sm border border-slate-800 bg-slate-900/50" data-testid="punch-current">
                    <span className="font-mono text-[10px] text-slate-500 mr-2">L{i + 1}</span>
                    <span className="font-semibold text-slate-100">{l.speaker}</span>
                    <span className="text-slate-300">: {l.text}</span>
                  </div>
                ))}
              </div>
              <div className="space-y-2">
                <p className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Punched-Up Version</p>
                {!pu && <p className="text-xs text-slate-500">{scene.punchUp ? 'The draft changed since this punch-up was made. Press Punch-Up Scene again.' : 'Nothing yet. Press Punch-Up Scene. The call sees only these lines and the voice profiles of the speakers present.'}</p>}
                {pu &&
                  pu.lines.map((l, i) => {
                    const changed = l.text !== scene.lines[i].text;
                    return (
                      <div key={i} className={`rounded-lg px-3 py-2 text-sm border ${changed ? 'border-violet-500/40 bg-violet-950/20' : 'border-slate-800 bg-slate-900/50'}`} data-testid="punch-new" data-changed={changed}>
                        <span className="font-mono text-[10px] text-slate-500 mr-2">L{i + 1}</span>
                        <span className="font-semibold text-slate-100">{l.speaker}</span>
                        <span className={changed ? 'text-violet-100' : 'text-slate-400'}>: {l.text}</span>
                      </div>
                    );
                  })}
              </div>
            </div>
          )}
        </section>
      )}
    </div>
  );
}

export default function PolishQA({ ctx }) {
  const [sub, setSub] = useState('a');
  const gate = generateGate(ctx.chapter, 'polish');
  const hasLines = ctx.chapter.scenes.some((s) => (s.lines || []).length > 0);
  return (
    <div className="space-y-4" data-testid="stage-polish">
      <div className="flex flex-wrap items-center gap-1 bg-slate-900 p-1 rounded-xl border border-slate-800 w-fit" role="tablist" data-testid="polish-subnav">
        {SUBS.map((s) => {
          const Icon = s.icon;
          const active = sub === s.id;
          return (
            <button
              key={s.id}
              type="button"
              role="tab"
              aria-selected={active}
              onClick={() => setSub(s.id)}
              data-testid={`sub-${s.id}`}
              className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition ${active ? 'bg-indigo-600 text-white' : 'text-slate-400 hover:text-slate-100'}`}
            >
              <Icon className="w-3.5 h-3.5" /> {s.label}
              {s.id === 'a' && hasLines && (
                <span className={`ml-1 text-[10px] font-mono px-1.5 rounded ${ctx.mech.length ? 'bg-rose-500/30 text-rose-100' : 'bg-emerald-500/30 text-emerald-100'}`} data-testid="mech-badge">
                  {ctx.mech.length}
                </span>
              )}
            </button>
          );
        })}
      </div>
      {sub !== 'a' && <GateBanner gate={gate} />}
      {!hasLines ? (
        <EmptyState title="Nothing to check yet">Draft and lock scenes in Stage 4 first.</EmptyState>
      ) : sub === 'a' ? (
        <Mechanical ctx={ctx} />
      ) : sub === 'b' ? (
        <Audit ctx={ctx} gate={gate} />
      ) : (
        <PunchUp ctx={ctx} gate={gate} />
      )}
    </div>
  );
}
