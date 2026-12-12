// Map Room picker: a searchable, collapsible tree (category, then subcategory, then map) in place of one flat list.
import React, { useState, useRef, useEffect, useMemo } from 'react';
import { ChevronDown, ChevronRight, Search, X } from 'lucide-react';
import { groupMaps, mapMatches, mapGroupOf } from '../lib/mapgroups.js';
import { INPUT } from './ui.jsx';

export default function MapPicker({ value, maps, disabled, onChange, testId = 'edit-map' }) {
  const [open, setOpen] = useState(false);
  const [q, setQ] = useState('');
  const [shut, setShut] = useState({});
  const box = useRef(null);
  const known = maps.find((m) => m.id === value);
  const searching = q.trim().length > 0;
  const tree = useMemo(() => groupMaps(maps.filter((m) => mapMatches(m, q))), [maps, q]);
  const hits = tree.reduce((n, c) => n + c.count, 0);

  useEffect(() => {
    if (!open) return undefined;
    const away = (e) => { if (box.current && !box.current.contains(e.target)) setOpen(false); };
    const esc = (e) => { if (e.key === 'Escape') setOpen(false); };
    document.addEventListener('mousedown', away);
    document.addEventListener('keydown', esc);
    return () => { document.removeEventListener('mousedown', away); document.removeEventListener('keydown', esc); };
  }, [open]);

  // Opening unfolds the chosen map's own subcategory (or the first category when none is chosen); the rest start folded.
  const startOpen = () => {
    const all = groupMaps(maps);
    const [cat, sub] = known ? mapGroupOf(known) : [all[0] && all[0].cat, null];
    const s = {};
    for (const c of all) {
      s[c.cat] = c.cat !== cat;
      for (const x of c.subs) s[c.cat + '|' + x.sub] = sub ? !(c.cat === cat && x.sub === sub) : c.cat !== cat;
    }
    setShut(s);
    setQ('');
    setOpen(true);
  };
  const pick = (id) => { onChange(id); setOpen(false); };
  const isShut = (k) => !searching && !!shut[k];
  const flip = (k) => setShut((s) => ({ ...s, [k]: !s[k] }));

  const label = value ? (known ? `${known.name} (${value})` : `${value} (not a playable map)`) : 'Choose a playable map';
  const where = known ? mapGroupOf(known).join(' › ') : '';

  return (
    <div className="relative" ref={box}>
      <button
        type="button"
        className={`${INPUT} flex items-center justify-between gap-2 text-left`}
        disabled={disabled}
        onClick={() => (open ? setOpen(false) : startOpen())}
        aria-haspopup="listbox"
        aria-expanded={open}
        data-testid={testId}
        data-value={value || ''}
      >
        <span className="min-w-0">
          <span className={`block truncate ${value ? '' : 'text-slate-500'}`}>{label}</span>
          {where && <span className="block truncate text-[10px] text-slate-500">{where}</span>}
        </span>
        <ChevronDown className="w-4 h-4 shrink-0 text-slate-400" />
      </button>
      {open && (
        <div className="absolute z-30 right-0 min-w-full w-80 max-w-[calc(100vw-2rem)] mt-1 rounded-lg border border-slate-700 bg-slate-900 shadow-xl" data-testid="map-picker-panel">
          <div className="p-2 border-b border-slate-800 relative">
            <Search className="w-3.5 h-3.5 text-slate-500 absolute left-4 top-1/2 -translate-y-1/2" />
            <input
              autoFocus
              className={`${INPUT} pl-8 pr-8`}
              placeholder="Search rooms, ids or places"
              value={q}
              onChange={(e) => setQ(e.target.value)}
              data-testid="map-search"
            />
            {q && (
              <button type="button" aria-label="Clear search" className="absolute right-4 top-1/2 -translate-y-1/2 text-slate-400" onClick={() => setQ('')}>
                <X className="w-3.5 h-3.5" />
              </button>
            )}
          </div>
          <div className="max-h-72 overflow-y-auto p-1" role="listbox">
            <button type="button" className="w-full text-left text-xs text-slate-400 px-2 py-1.5 rounded hover:bg-slate-800" onClick={() => pick('')} data-testid="map-none">
              No map chosen
            </button>
            {value && !known && (
              <button type="button" className="w-full text-left text-xs text-amber-300 px-2 py-1.5 rounded hover:bg-slate-800" onClick={() => pick(value)}>
                {value} (not a playable map)
              </button>
            )}
            {hits === 0 && <p className="text-xs text-slate-500 px-2 py-3">No room matches "{q}".</p>}
            {tree.map((c) => (
              <div key={c.cat} data-testid="map-cat">
                <button type="button" className="w-full flex items-center gap-1.5 px-2 py-1.5 rounded hover:bg-slate-800 text-[11px] font-bold uppercase tracking-wider text-slate-300" onClick={() => flip(c.cat)} aria-expanded={!isShut(c.cat)}>
                  {isShut(c.cat) ? <ChevronRight className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
                  <span className="flex-1 text-left">{c.cat}</span>
                  <span className="text-slate-500 font-normal">{c.count}</span>
                </button>
                {!isShut(c.cat) &&
                  c.subs.map((s) => {
                    const k = c.cat + '|' + s.sub;
                    return (
                      <div key={k} className="ml-3" data-testid="map-sub">
                        <button type="button" className="w-full flex items-center gap-1.5 px-2 py-1 rounded hover:bg-slate-800 text-[11px] font-semibold text-slate-400" onClick={() => flip(k)} aria-expanded={!isShut(k)}>
                          {isShut(k) ? <ChevronRight className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
                          <span className="flex-1 text-left">{s.sub}</span>
                          <span className="text-slate-600 font-normal">{s.maps.length}</span>
                        </button>
                        {!isShut(k) &&
                          s.maps.map((m) => (
                            <button
                              key={m.id}
                              type="button"
                              role="option"
                              aria-selected={m.id === value}
                              className={`w-full text-left text-xs pl-7 pr-2 py-1.5 rounded hover:bg-slate-800 ${m.id === value ? 'bg-slate-800 text-white' : 'text-slate-200'}`}
                              onClick={() => pick(m.id)}
                              data-testid="map-option"
                              data-id={m.id}
                            >
                              {m.name} <span className="text-slate-500">· {m.id}</span>
                            </button>
                          ))}
                      </div>
                    );
                  })}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
