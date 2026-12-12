import React from 'react';
import { FileText, CheckCircle2, AlertTriangle, AlertCircle, XOctagon } from 'lucide-react';
import { blocked as blockedText, warning as warningText, asBlocked } from '../lib/ux.js';

export function SimpleMarkdownPreview({ content }) {
  if (!content || !content.trim()) {
    return (
      <div className="flex flex-col items-center justify-center h-64 text-slate-500 text-sm">
        <FileText className="w-8 h-8 mb-2 opacity-40" />
        <p>This document slot is empty.</p>
        <p className="text-xs text-slate-600 mt-1">
          Upload a .md/.txt file or switch to Live Edit to paste content.
        </p>
      </div>
    );
  }

  const lines = content.split('\n');
  return (
    <div className="space-y-1.5 text-sm text-slate-300 leading-relaxed">
      {lines.map((line, i) => {
        if (line.startsWith('### ')) {
          return (
            <h4 key={i} className="text-base font-semibold text-indigo-300 pt-3 pb-0.5">
              {line.slice(4)}
            </h4>
          );
        }
        if (line.startsWith('## ')) {
          return (
            <h3 key={i} className="text-lg font-bold text-slate-100 pt-4 pb-1 border-b border-slate-800">
              {line.slice(3)}
            </h3>
          );
        }
        if (line.startsWith('# ')) {
          return (
            <h2 key={i} className="text-xl font-bold text-white pt-2 pb-1">
              {line.slice(2)}
            </h2>
          );
        }
        if (/^\s*[-*]\s+/.test(line)) {
          return (
            <div key={i} className="flex gap-2 pl-3">
              <span className="text-indigo-400 select-none">•</span>
              <span>{line.replace(/^\s*[-*]\s+/, '')}</span>
            </div>
          );
        }
        if (line.trim() === '') return <div key={i} className="h-2" />;
        return (
          <p key={i} className="whitespace-pre-wrap">
            {line}
          </p>
        );
      })}
    </div>
  );
}

export function StatusBadge({ status }) {
  const s = (status || '').toUpperCase();
  if (s === 'PASS') {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
        <CheckCircle2 className="w-3.5 h-3.5" /> PASS
      </span>
    );
  }
  if (s === 'WARN') {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-500/15 text-amber-300 border border-amber-500/30">
        <AlertTriangle className="w-3.5 h-3.5" /> WARN
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-500/15 text-rose-300 border border-rose-500/30">
      <AlertCircle className="w-3.5 h-3.5" /> FAIL
    </span>
  );
}

// ---------------------------------------------------------------------------
// Shared pieces of the pipeline screens
// ---------------------------------------------------------------------------

const PILL = {
  // ssarch1: an unapproved stage above never blocks a run, so this state reads "Waiting", not "Locked".
  locked: ['Waiting', 'bg-slate-800 text-slate-400 border-slate-700'],
  ready: ['Spine Ready', 'bg-emerald-500/15 text-emerald-300 border-emerald-500/40'],
  progress: ['In Progress', 'bg-sky-500/15 text-sky-300 border-sky-500/40'],
  approved: ['Approved', 'bg-emerald-500/15 text-emerald-300 border-emerald-500/40'],
  outofsync: ['Out of Sync', 'bg-amber-500/15 text-amber-300 border-amber-500/40'],
};

export function Pill({ status, className = '' }) {
  const [label, cls] = PILL[status] || PILL.locked;
  return (
    <span data-status={status} className={`inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-semibold uppercase tracking-wide border ${cls} ${className}`}>
      {label}
    </span>
  );
}

const BTN = {
  ghost: 'bg-slate-900 hover:bg-slate-800 text-slate-200 border border-slate-700',
  primary: 'bg-indigo-600 hover:bg-indigo-500 text-white border border-indigo-500',
  approve: 'bg-emerald-600 hover:bg-emerald-500 text-white border border-emerald-500',
  warn: 'bg-amber-500/15 hover:bg-amber-500/25 text-amber-200 border border-amber-500/40',
  danger: 'bg-slate-900 hover:bg-rose-950 text-rose-300 border border-rose-500/40',
};

export function Btn({ kind = 'ghost', icon: Icon, children, className = '', ...props }) {
  return (
    <button
      type="button"
      {...props}
      className={`inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-semibold transition disabled:opacity-40 disabled:cursor-not-allowed ${BTN[kind]} ${className}`}
    >
      {Icon && <Icon className="w-3.5 h-3.5" />}
      {children}
    </button>
  );
}

// The bar pinned to the bottom of every stage: generate on the left, the stage's one approval on the right.
export function ActionBar({ left, right, note }) {
  return (
    <div className="sticky bottom-0 z-20 -mx-4 mt-6 px-4 py-3 bg-slate-950/95 backdrop-blur border-t border-slate-800" data-testid="action-bar">
      <div className="max-w-7xl mx-auto flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2">{left}</div>
        {note && <div className="text-[11px] text-slate-400 flex-1 min-w-[12rem] text-center" data-testid="action-note">{note}</div>}
        <div className="flex flex-wrap items-center gap-2">{right}</div>
      </div>
    </div>
  );
}

// Right-hand slide-out drawer (progressive disclosure: the detail of one row, or the payload of one call).
export function Drawer({ open, title, subtitle, onClose, children, wide = false, testId = 'drawer' }) {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-40 flex justify-end" data-testid={testId}>
      <div className="absolute inset-0 bg-slate-950/60" onClick={onClose} />
      <aside className={`relative h-full ${wide ? 'w-full max-w-2xl' : 'w-full max-w-md'} bg-slate-900 border-l border-slate-700 shadow-2xl flex flex-col`}>
        <div className="flex items-start justify-between gap-3 px-5 py-4 border-b border-slate-800">
          <div className="min-w-0">
            <h3 className="text-sm font-bold text-white truncate">{title}</h3>
            {subtitle && <p className="text-[11px] text-slate-400 mt-0.5">{subtitle}</p>}
          </div>
          <button type="button" onClick={onClose} className="text-slate-400 hover:text-white p-1" aria-label="Close">
            ✕
          </button>
        </div>
        <div className="flex-1 overflow-y-auto p-5 space-y-4">{children}</div>
      </aside>
    </div>
  );
}

export function Field({ label, hint, children }) {
  return (
    <label className="block">
      <span className="block text-[11px] font-semibold uppercase tracking-wider text-slate-400 mb-1">{label}</span>
      {children}
      {hint && <span className="block text-[11px] text-slate-500 mt-1">{hint}</span>}
    </label>
  );
}

export const INPUT = 'w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm text-slate-100 focus:outline-none focus:border-indigo-400 disabled:opacity-60 read-only:opacity-70';

// A textarea that grows with its text.
export function AutoText({ value, onChange, className = '', minRows = 1, ...props }) {
  const ref = React.useRef(null);
  React.useEffect(() => {
    const el = ref.current;
    if (!el) return undefined;
    const fit = () => {
      el.style.height = 'auto';
      el.style.height = `${el.scrollHeight + 2}px`;
    };
    fit();
    // The text wraps again when the box gets narrower or wider (a phone turned, a card whose buttons wrap), so fit again.
    if (typeof ResizeObserver === 'undefined') return undefined;
    let w = el.clientWidth;
    const ro = new ResizeObserver(() => {
      if (el.clientWidth === w) return;
      w = el.clientWidth;
      fit();
    });
    ro.observe(el);
    return () => ro.disconnect();
  }, [value]);
  return <textarea ref={ref} rows={minRows} value={value} onChange={(e) => onChange(e.target.value)} className={`${INPUT} resize-none leading-relaxed ${className}`} {...props} />;
}

// ---------------------------------------------------------------------------
// The BLOCKED vs WARNING (Not Blocked) contract (ssarch1). Red BLOCKED only when an operation genuinely cannot run; amber
// WARNING for every advisory. The text always starts with its prefix, so the state reads at a glance.
// ---------------------------------------------------------------------------

export function BlockedBanner({ text, className = '', testId = 'blocked-banner' }) {
  if (!text) return null;
  return (
    <div className={`flex items-start gap-2 rounded-xl border border-rose-500/50 bg-rose-950/40 px-4 py-2.5 text-xs text-rose-100 ${className}`} data-testid={testId} data-state="blocked">
      <XOctagon className="w-4 h-4 shrink-0 text-rose-400" />
      <span className="break-words">{asBlocked(text)}</span>
    </div>
  );
}

// actions: [{ label, onClick, testId }] (Approve Exception, Acknowledge Override, Dismiss, Keep Current Lines).
export function WarningBanner({ text, actions = [], className = '', testId = 'warning-banner', children }) {
  if (!text && !children) return null;
  return (
    <div className={`flex flex-wrap items-center gap-2 rounded-xl border border-amber-500/40 bg-amber-950/30 px-4 py-2.5 text-xs text-amber-100 ${className}`} data-testid={testId} data-state="warning">
      <AlertTriangle className="w-4 h-4 shrink-0 text-amber-300" />
      <span className="flex-1 min-w-[12rem] break-words">{text ? warningText(text) : null}{children}</span>
      {actions.map((a) => (
        <button
          key={a.label}
          type="button"
          onClick={(e) => {
            e.stopPropagation();
            a.onClick();
          }}
          disabled={a.disabled}
          className="shrink-0 px-2.5 py-1 rounded-md border border-amber-400/60 bg-amber-500/20 hover:bg-amber-500/30 font-semibold text-amber-100 disabled:opacity-40"
          data-testid={a.testId || 'warning-action'}
        >
          {a.label}
        </button>
      ))}
    </div>
  );
}

// A small amber pill for an advisory that sits beside a button or a header.
export function WarningPill({ text, title = '', testId = 'warning-pill' }) {
  return (
    <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full border border-amber-500/40 bg-amber-500/10 text-[10px] font-semibold text-amber-200" title={title || text} data-testid={testId} data-state="warning">
      <AlertTriangle className="w-3 h-3" /> {text}
    </span>
  );
}

// A small red badge for a BLOCKED item (a line, a slot, a row).
export function BlockedBadge({ text, testId = 'blocked-badge' }) {
  return (
    <span className="inline-flex items-start gap-1 px-2 py-0.5 rounded text-[11px] font-medium border bg-rose-500/15 text-rose-200 border-rose-500/40" data-testid={testId} data-state="blocked">
      <XOctagon className="w-3 h-3 mt-0.5 shrink-0" /> {asBlocked(text)}
    </span>
  );
}

// Shown at the top of a stage: a red BLOCKED banner when its run cannot go, and an amber advisory for every unapproved or Out
// of Sync stage above (those never block).
export function GateBanner({ gate, approved }) {
  const warnings = gate?.warnings || [];
  if (gate.ok && !warnings.length) return null;
  return (
    <div className="space-y-2" data-testid="gate-banner">
      {!gate.ok && <BlockedBanner text={gate.reason} testId="gate-blocked" />}
      {warnings.length > 0 && (
        <div className="flex flex-wrap gap-1.5" data-testid="gate-warnings">
          {warnings.map((w) => (
            <WarningPill key={w} text={w} />
          ))}
        </div>
      )}
    </div>
  );
}

export { blockedText, warningText };

export function EmptyState({ title, children }) {
  return (
    <div className="bg-slate-900/40 border border-dashed border-slate-800 rounded-xl p-10 text-center space-y-2">
      <p className="text-sm font-medium text-slate-300">{title}</p>
      <div className="text-xs text-slate-500 max-w-md mx-auto">{children}</div>
    </div>
  );
}

// ---------------------------------------------------------------------------
// Approve Exception: a creative guardrail shows as an amber WARNING (Not Blocked) with one button. Once approved it becomes
// a quiet pill with Undo. (BLOCKED engine and privacy locks are red and never get this button.)
// ---------------------------------------------------------------------------
export function ExceptionNote({ message, onAllow, disabled = false, className = '' }) {
  return (
    <div className={`flex flex-wrap items-center gap-2 rounded-lg border border-amber-500/40 bg-amber-500/10 px-2.5 py-1.5 text-[11px] text-amber-200 ${className}`} data-testid="exception-note" data-state="warning">
      <AlertTriangle className="w-3 h-3 shrink-0" />
      <span className="flex-1 min-w-[10rem]">{warningText(message)}</span>
      <button
        type="button"
        disabled={disabled}
        onClick={(e) => {
          e.stopPropagation();
          onAllow();
        }}
        className="shrink-0 px-2 py-0.5 rounded-md border border-amber-400/60 bg-amber-500/20 hover:bg-amber-500/30 font-semibold text-amber-100 disabled:opacity-40"
        data-testid="allow-exception"
      >
        Approve Exception
      </button>
    </div>
  );
}

export function ExceptionPill({ label = '', onUndo, className = '' }) {
  return (
    <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full border border-slate-600 bg-slate-800/70 text-[10px] text-slate-300 ${className}`} data-testid="exception-pill" title={label}>
      <CheckCircle2 className="w-3 h-3 text-emerald-400" />
      Exception Approved
      {label && <span className="text-slate-500">· {label}</span>}
      {onUndo && (
        <button
          type="button"
          onClick={(e) => {
            e.stopPropagation();
            onUndo();
          }}
          className="underline text-slate-400 hover:text-white"
          data-testid="undo-exception"
        >
          Undo
        </button>
      )}
    </span>
  );
}
