// The 5-stage gated pipeline: data model, gating, the Out of Sync rule and state chaining.
// Pure functions only (no React, no browser), so `node tools/script-studio/pipeline_test.mjs` can test every rule.
//
// One Beat Card = one Scene Row = one Playable Map Room. A chapter keeps `pipeline.beats` (Stage 1) and `scenes`
// (Stages 2 to 5); a scene points at its beat with `beatId` and the scenes always follow the beat order.
//
// Out of Sync is worked out, never stored: each stage stamps a signature of the upstream input it was made from
// (`ledgerSig`, `summarySig`, `draftSig`, `audit.sig`). When the upstream input changes, the signature no longer
// matches and that scene (and only that scene) shows Out of Sync downstream. Nothing is ever deleted by an upstream edit.

import { BUDGETS, STAGES, isTransitText, QUICK_CAST } from './constants.js';
import { uid } from './util.js';

export const PIPELINE_VERSION = 1;

// ---------------------------------------------------------------------------
// Small helpers
// ---------------------------------------------------------------------------

export function sig(value) {
  const s = typeof value === 'string' ? value : JSON.stringify(value);
  let h1 = 5381;
  let h2 = 52711;
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    h1 = ((h1 << 5) + h1) ^ c;
    h2 = ((h2 << 5) + h2) ^ c;
  }
  return `${(h1 >>> 0).toString(36)}${(h2 >>> 0).toString(36)}`;
}

const norm = (t) => String(t || '').replace(/\s+/g, ' ').trim();

export function splitList(text) {
  if (Array.isArray(text)) return text.map(norm).filter(Boolean);
  return String(text || '')
    .split(/\r?\n|;|,(?![^(]*\))/)
    .map((x) => norm(x.replace(/^[-*•]\s*/, '')))
    .filter(Boolean);
}

export function splitLines(text) {
  if (Array.isArray(text)) return text.map(norm).filter(Boolean);
  return String(text || '')
    .split(/\r?\n/)
    .map((x) => norm(x.replace(/^[-*•]\s*/, '')))
    .filter(Boolean);
}

const sameName = (a, b) => norm(a).toLowerCase() === norm(b).toLowerCase();

function uniqNames(list) {
  const out = [];
  for (const n of list) {
    const v = norm(n);
    if (v && !out.some((x) => sameName(x, v))) out.push(v);
  }
  return out;
}

export function chapterPrefix(chapter) {
  return chapter?.number === 21 ? 'bonus' : `ch${chapter?.number}`;
}

// ---------------------------------------------------------------------------
// Shapes
// ---------------------------------------------------------------------------

export function emptyPrior() {
  return { location: '', hook: '', known: '', party: '', edited: false, from: '' };
}

export function emptyPipeline() {
  return {
    v: PIPELINE_VERSION,
    prior: emptyPrior(),
    beats: [],
    approved: { break: false, outline: false, functional: false },
  };
}

export function emptyLedger() {
  return { who: [], singleBeat: '', join: 'None', budget: 'standard', wayfinding: '', newFacts: [], leaves: [] };
}

export function ledgerOf(scene) {
  const l = scene?.ledger || {};
  return {
    who: Array.isArray(l.who) ? l.who.map((w) => ({ name: norm(w?.name), why: norm(w?.why) })).filter((w) => w.name) : [],
    singleBeat: String(l.singleBeat || ''),
    join: norm(l.join) || 'None',
    budget: BUDGETS[l.budget] ? l.budget : 'standard',
    wayfinding: String(l.wayfinding || ''),
    newFacts: splitLines(l.newFacts),
    leaves: splitList(l.leaves),
  };
}

export function hasLedger(scene) {
  const l = ledgerOf(scene);
  return Boolean(norm(scene?.mapId) || l.who.length || norm(l.singleBeat));
}

export function newScene(chapter, beat, overrides = {}) {
  const used = new Set((chapter.scenes || []).map((s) => s.sceneId));
  let n = (chapter.scenes || []).length + 1;
  while (used.has(`${chapterPrefix(chapter)}_s${n}`)) n++;
  return {
    id: uid('scene'),
    sceneId: `${chapterPrefix(chapter)}_s${n}`,
    title: '',
    mapId: '',
    location: '',
    beatId: beat?.id || '',
    ledger: emptyLedger(),
    ledgerSig: '',
    summary: '',
    summarySig: '',
    lines: [],
    draftSig: '',
    draftLocked: false,
    animNote: '',
    audit: null,
    punchUp: null,
    turningPoint: false,
    history: [],
    ...overrides,
  };
}

export function speakersOf(scene) {
  return uniqNames(ledgerOf(scene).who.map((w) => w.name));
}

export function budgetOf(scene) {
  const kind = ledgerOf(scene).budget;
  if (kind === 'turning' && !scene?.turningPoint) return BUDGETS.major;
  return BUDGETS[kind] || BUDGETS.standard;
}

// ---------------------------------------------------------------------------
// Upgrade of older saves (chapters that have scenes but no pipeline)
// ---------------------------------------------------------------------------

function legacyBudget(sc) {
  const max = Number(sc?.sliders?.maxLines) || 4;
  if (max <= 4) return 'standard';
  if (max <= 6) return 'major';
  return sc?.turningPoint ? 'turning' : 'major';
}

function legacyBeatText(sc) {
  const beats = (sc.mandatoryBeats || []).map(norm).filter(Boolean);
  return beats.join(' ') || norm(sc.title) || norm(sc.sceneId);
}

// Idempotent. Old project files load with every scene and every line kept; each old scene becomes one Beat Card and one row.
export function ensurePipeline(chapter) {
  const hasPipe = chapter?.pipeline && chapter.pipeline.v === PIPELINE_VERSION;
  const scenesIn = Array.isArray(chapter?.scenes) ? chapter.scenes : [];
  let pipeline;
  let scenes;
  if (hasPipe) {
    pipeline = {
      ...emptyPipeline(),
      ...chapter.pipeline,
      prior: { ...emptyPrior(), ...(chapter.pipeline.prior || {}) },
      beats: (chapter.pipeline.beats || []).map((b) => ({ id: b.id || uid('beat'), text: String(b.text || '') })),
      approved: { break: false, outline: false, functional: false, ...(chapter.pipeline.approved || {}) },
    };
    scenes = scenesIn.map((sc) => ({ ...newScene({ ...chapter, scenes: [] }, null), ...sc, ledger: { ...emptyLedger(), ...(sc.ledger || {}) } }));
  } else {
    pipeline = emptyPipeline();
    pipeline.legacy = scenesIn.length > 0;
    const first = scenesIn[0];
    if (first?.knowledgeGate) pipeline.prior.known = String(first.knowledgeGate);
    scenes = scenesIn.map((sc) => {
      const beat = { id: uid('beat'), text: legacyBeatText(sc) };
      pipeline.beats.push(beat);
      return {
        ...newScene({ ...chapter, scenes: [] }, beat),
        ...sc,
        beatId: beat.id,
        ledger: {
          ...emptyLedger(),
          who: (sc.requiredSpeakers || []).map((n) => ({ name: norm(n), why: '' })).filter((w) => w.name),
          singleBeat: beat.text,
          budget: legacyBudget(sc),
          wayfinding: norm(sc.physicalSegue),
        },
        summary: String(sc.summary || ''),
        draftLocked: false,
      };
    });
  }
  let next = { ...chapter, pipeline, scenes };
  if (!hasPipe && scenes.length) next = stampAll(next);
  return next;
}

// Stamp every signature with today's inputs (used once, when an older save is upgraded): from then on any upstream edit shows.
function stampAll(chapter) {
  const states = chainStates(chapter, priorOf(chapter));
  const beatById = new Map(chapter.pipeline.beats.map((b) => [b.id, b]));
  return {
    ...chapter,
    scenes: chapter.scenes.map((sc, i) => ({
      ...sc,
      ledgerSig: ledgerInputSig(beatById.get(sc.beatId)),
      summarySig: sc.summary ? summaryInputSig(sc, states[i].in) : '',
      draftSig: (sc.lines || []).length ? draftInputSig(sc, states[i].in) : '',
    })),
  };
}

// ---------------------------------------------------------------------------
// Prior Chapter Ending State and state chaining
// ---------------------------------------------------------------------------

export function priorOf(chapter) {
  return { ...emptyPrior(), ...(chapter?.pipeline?.prior || {}) };
}

function priorToState(prior) {
  return { location: norm(prior.location), party: uniqNames(splitList(prior.party)), known: splitLines(prior.known) };
}

// The room a scene plays in, as text: "mapId (Room Name)".
export function roomLabel(scene) {
  const id = norm(scene?.mapId);
  const name = norm(scene?.location);
  if (id && name) return `${id} (${name})`;
  return id || name;
}

// Row N's State Carried Out is Row N+1's State Carried In, worked out in code every time:
//   location = the row's own Map Room; party = party in, plus the row's Join, minus who leaves; known = known in plus the row's new facts.
export function chainStates(chapter, prior) {
  let cur = priorToState(prior || priorOf(chapter));
  return (chapter?.scenes || []).map((sc) => {
    const l = ledgerOf(sc);
    const stateIn = { location: cur.location, party: [...cur.party], known: [...cur.known] };
    const join = l.join && !/^none$/i.test(l.join) ? [l.join] : [];
    const party = uniqNames([...stateIn.party, ...join]).filter((p) => !l.leaves.some((x) => sameName(x, p)));
    const known = [...stateIn.known];
    for (const f of l.newFacts) if (!known.some((k) => sameName(k, f))) known.push(f);
    const stateOut = { location: roomLabel(sc) || stateIn.location, party, known };
    cur = stateOut;
    return { in: stateIn, out: stateOut };
  });
}

// The previous chapter's ending, taken from its final scene when that scene is locked in Stage 4.
export function autoPrior(chapters, chapter) {
  const prev = [...(chapters || [])]
    .filter((c) => c.number < chapter.number && (c.scenes || []).length > 0)
    .sort((a, b) => a.number - b.number)
    .pop();
  if (!prev) return null;
  const last = prev.scenes[prev.scenes.length - 1];
  if (!last?.draftLocked) return null;
  const states = chainStates(prev, priorOf(prev));
  const out = states[states.length - 1].out;
  const way = norm(ledgerOf(last).wayfinding);
  return {
    location: out.location,
    hook: /^stay in current area$/i.test(way) ? '' : way,
    known: out.known.join('\n'),
    party: out.party.join(', '),
    from: `${prev.label}, ${last.sceneId}`,
  };
}

// The stored prior state is the one source every stage reads. While the user has not typed one, it follows the previous
// chapter's final locked scene: this returns the chapter with the automatic state written in (or the same object when
// nothing changed).
export function syncAutoPrior(chapters, chapter) {
  const stored = priorOf(chapter);
  if (stored.edited) return chapter;
  const auto = autoPrior(chapters, chapter);
  if (!auto) {
    if (!stored.from) return chapter;
    return withPrior(chapter, { ...stored, from: '' });
  }
  const same = ['location', 'hook', 'known', 'party', 'from'].every((k) => (stored[k] || '') === (auto[k] || ''));
  return same ? chapter : withPrior(chapter, { ...stored, ...auto, edited: false });
}

function withPrior(chapter, prior) {
  return { ...chapter, pipeline: { ...chapter.pipeline, prior } };
}

// What Stage 1 shows and sends: the stored state, marked `auto` when it came from the previous chapter.
export function effectivePrior(chapters, chapter) {
  const stored = priorOf(syncAutoPrior(chapters, chapter));
  return { ...stored, auto: !stored.edited && Boolean(stored.from) };
}

// ---------------------------------------------------------------------------
// Signatures and the Out of Sync rule
// ---------------------------------------------------------------------------

export function ledgerInputSig(beat) {
  return beat ? sig(norm(beat.text)) : '';
}

function ledgerCore(scene) {
  const l = ledgerOf(scene);
  return {
    map: norm(scene?.mapId),
    who: l.who.map((w) => [w.name.toLowerCase(), w.why]),
    beat: norm(l.singleBeat),
    join: l.join.toLowerCase(),
    budget: budgetOf(scene).max,
    way: norm(l.wayfinding),
    facts: l.newFacts,
    leaves: l.leaves,
  };
}

// Location and party carried in are part of the signature (a scene whose cast or place changed upstream is affected);
// the growing list of known facts is not, so a reworded fact in Row 3 does not flag Rows 4 to 18.
function stateCore(stateIn) {
  return { loc: norm(stateIn?.location), party: (stateIn?.party || []).map((p) => p.toLowerCase()) };
}

export function summaryInputSig(scene, stateIn) {
  return sig({ l: ledgerCore(scene), s: stateCore(stateIn) });
}

export function draftInputSig(scene, stateIn) {
  return sig({ l: ledgerCore(scene), s: stateCore(stateIn), sum: norm(scene?.summary) });
}

export function linesSig(lines) {
  return sig((lines || []).map((l) => [l.type || 'dialogue', norm(l.speaker), norm(l.text)]));
}

export function auditInputSig(scene, stateIn) {
  return sig({ d: draftInputSig(scene, stateIn), lines: linesSig(scene?.lines) });
}

// One entry per scene: what each stage holds for it and whether that is still in step with upstream.
//   ledger:  'missing' | 'ok' | 'stale' | 'orphan'      (orphan = its Beat Card was deleted)
//   summary: 'empty' | 'ok' | 'stale'
//   draft:   'empty' | 'drafted' | 'locked' | 'stale'
//   audit:   'none' | 'pass' | 'fail' | 'stale'
export function syncReport(chapter) {
  const states = chainStates(chapter, priorOf(chapter));
  const beatById = new Map((chapter?.pipeline?.beats || []).map((b) => [b.id, b]));
  return (chapter?.scenes || []).map((sc, i) => {
    const beat = beatById.get(sc.beatId);
    let ledger;
    if (!beat) ledger = 'orphan';
    else if (!hasLedger(sc)) ledger = 'missing';
    else ledger = sc.ledgerSig === ledgerInputSig(beat) ? 'ok' : 'stale';
    const up1 = ledger === 'stale' || ledger === 'orphan';

    let summary;
    if (!norm(sc.summary)) summary = 'empty';
    else summary = !up1 && sc.summarySig === summaryInputSig(sc, states[i].in) ? 'ok' : 'stale';
    const up2 = up1 || summary === 'stale';

    let draft;
    if (!(sc.lines || []).length) draft = 'empty';
    else if (up2 || sc.draftSig !== draftInputSig(sc, states[i].in)) draft = 'stale';
    else draft = sc.draftLocked ? 'locked' : 'drafted';

    let audit;
    if (!sc.audit) audit = 'none';
    else if (draft === 'stale' || sc.audit.sig !== auditInputSig(sc, states[i].in)) audit = 'stale';
    else audit = sc.audit.passed ? 'pass' : 'fail';

    return { id: sc.id, sceneId: sc.sceneId, ledger, summary, draft, audit, stateIn: states[i].in, stateOut: states[i].out };
  });
}

export function beatsWithoutRow(chapter) {
  const have = new Set((chapter?.scenes || []).map((s) => s.beatId));
  return (chapter?.pipeline?.beats || []).filter((b) => !have.has(b.id));
}

// ---------------------------------------------------------------------------
// Stage status pills and gating
// ---------------------------------------------------------------------------

// 'locked' (gray) | 'progress' (blue) | 'approved' (green) | 'outofsync' (amber)
export function stageStatus(chapter, mechanicalErrors = 0) {
  const p = chapter?.pipeline || emptyPipeline();
  const rep = syncReport(chapter);
  const scenes = chapter?.scenes || [];
  const missingRows = beatsWithoutRow(chapter).length;
  const out = {};

  out.break = p.approved.break ? 'approved' : 'progress';

  const outlineStale = rep.some((r) => r.ledger === 'stale' || r.ledger === 'orphan') || (scenes.length > 0 && missingRows > 0);
  if (outlineStale && scenes.length) out.outline = 'outofsync';
  else if (!p.approved.break) out.outline = 'locked';
  else out.outline = p.approved.outline ? 'approved' : 'progress';

  const hasSummaries = rep.some((r) => r.summary !== 'empty');
  if (hasSummaries && rep.some((r) => r.summary === 'stale')) out.functional = 'outofsync';
  else if (!p.approved.break || !p.approved.outline) out.functional = 'locked';
  else out.functional = p.approved.functional ? 'approved' : 'progress';

  const gate4 = p.approved.break && p.approved.outline && p.approved.functional;
  const hasLines = rep.some((r) => r.draft !== 'empty');
  if (hasLines && rep.some((r) => r.draft === 'stale')) out.draft = 'outofsync';
  else if (!gate4) out.draft = 'locked';
  else out.draft = scenes.length > 0 && rep.every((r) => r.draft === 'locked') ? 'approved' : 'progress';

  const anyLocked = rep.some((r) => r.draft === 'locked');
  if (rep.some((r) => r.audit === 'stale')) out.polish = 'outofsync';
  else if (!gate4 || !anyLocked) out.polish = 'locked';
  else
    out.polish =
      out.draft === 'approved' && mechanicalErrors === 0 && rep.every((r) => r.audit === 'pass') ? 'approved' : 'progress';

  return out;
}

// May a stage call the model? Downstream stages cannot generate until every upstream stage is approved, locked and in step.
const UPSTREAM = { break: [], outline: ['break'], functional: ['break', 'outline'], draft: ['break', 'outline', 'functional'], polish: ['break', 'outline', 'functional'] };

export function generateGate(chapter, stageId) {
  const p = chapter?.pipeline || emptyPipeline();
  const status = stageStatus(chapter);
  for (const id of UPSTREAM[stageId] || []) {
    const st = STAGES.find((s) => s.id === id);
    if (!p.approved[id]) return { ok: false, reason: `Stage ${st.n} (${st.label}) is not approved. Approve and lock it first.` };
    if (status[id] === 'outofsync') {
      return { ok: false, reason: `Stage ${st.n} (${st.label}) is Out of Sync. Unlock it, bring the amber items up to date, then approve it again.` };
    }
  }
  if (['break', 'outline', 'functional'].includes(stageId) && p.approved[stageId]) {
    const st = STAGES.find((s) => s.id === stageId);
    return { ok: false, reason: `Stage ${st.n} (${st.label}) is approved and locked. Unlock it to change it.` };
  }
  return { ok: true, reason: '' };
}

// ---------------------------------------------------------------------------
// Checks run in code before a stage can be approved
// ---------------------------------------------------------------------------

const JOIN_WORD_RE = /\b(joins?|joining|recruit(?:s|ed|ing)?|signs? on|teams? up)\b/i;

export function beatWarnings(text, cast = QUICK_CAST) {
  const w = [];
  const t = String(text || '');
  if (isTransitText(t)) w.push('In-transit filler (plane, flight attendant, airport terminal or cab ride). Fold it into a playable moment.');
  if (/["“”]/.test(t)) w.push('Looks like dialogue. A beat card says what happens, never what is said.');
  if (JOIN_WORD_RE.test(t)) {
    const names = cast.filter((n) => !/^tom$/i.test(n) && new RegExp(`\\b${n}\\b`, 'i').test(t));
    if (names.length >= 2) w.push(`Two party joins on one card (${names.join(', ')}). Give each join its own card.`);
  }
  return w;
}

export function validateBreak(chapter) {
  const beats = chapter?.pipeline?.beats || [];
  const errors = [];
  const warnings = [];
  if (!beats.length) errors.push('There are no beat cards yet.');
  beats.forEach((b, i) => {
    if (!norm(b.text)) errors.push(`Beat ${i + 1} is empty.`);
    for (const w of beatWarnings(b.text)) {
      if (/^In-transit/.test(w) || /^Two party joins/.test(w)) errors.push(`Beat ${i + 1}: ${w}`);
      else warnings.push(`Beat ${i + 1}: ${w}`);
    }
  });
  if (beats.length && (beats.length < 14 || beats.length > 18)) warnings.push(`This chapter has ${beats.length} beat cards. The target is 14 to 18.`);
  return { errors, warnings };
}

// Per-row problems, keyed by scene id, plus chapter-wide ones. `maps` is the playable map list ([{ id, name }]).
export function validateOutline(chapter, maps) {
  const errors = [];
  const byScene = {};
  const add = (sc, msg) => {
    (byScene[sc.id] = byScene[sc.id] || []).push(msg);
    errors.push(`${sc.sceneId}: ${msg}`);
  };
  const scenes = chapter?.scenes || [];
  const mapIds = new Set((maps || []).map((m) => m.id));
  const missing = beatsWithoutRow(chapter);
  if (!scenes.length) errors.push('There are no scene rows yet.');
  if (missing.length) errors.push(`${missing.length} beat card${missing.length === 1 ? ' has' : 's have'} no scene row (one beat is one row).`);
  const seenBeats = new Set();
  for (const sc of scenes) {
    if (sc.beatId && seenBeats.has(sc.beatId)) errors.push(`${sc.sceneId}: shares a beat card with another row (one beat is one row).`);
    seenBeats.add(sc.beatId);
  }
  const rep = syncReport(chapter);
  let turning = 0;
  scenes.forEach((sc, i) => {
    const l = ledgerOf(sc);
    if (rep[i].ledger === 'orphan') add(sc, 'Its beat card was deleted. Restore the beat or delete this row.');
    if (rep[i].ledger === 'stale') add(sc, 'Out of Sync with its beat card. Regenerate the row, or review it and mark it up to date.');
    if (!norm(sc.title)) add(sc, 'Scene title is empty.');
    if (!norm(sc.mapId)) add(sc, 'Map Room is empty.');
    else if (mapIds.size && !mapIds.has(norm(sc.mapId))) add(sc, `Map Room "${sc.mapId}" is not a playable map ID.`);
    if (!l.who.length) add(sc, 'Who & Why is empty.');
    l.who.forEach((w) => {
      if (!w.why) add(sc, `${w.name} has no reason for being there.`);
    });
    if (!norm(l.singleBeat)) add(sc, 'Single Beat is empty.');
    if (/,|\band\b|&|\+/i.test(l.join)) add(sc, 'Join names more than one character. One row, at most one join.');
    if (!norm(l.wayfinding)) add(sc, 'Wayfinding is empty.');
    if (isTransitText(`${sc.title} ${l.singleBeat}`)) add(sc, 'In-transit filler is banned.');
    if (l.budget === 'turning' && sc.turningPoint) turning++;
    if (l.budget === 'turning' && !sc.turningPoint) add(sc, 'A 7 to 8 line budget needs the Chapter Turning Point toggle.');
  });
  if (turning > 1) errors.push('More than one scene is the Chapter Turning Point. Only one may run 7 to 8 lines.');
  return { errors, byScene };
}

export function validateFunctional(chapter) {
  const errors = [];
  const rep = syncReport(chapter);
  (chapter?.scenes || []).forEach((sc, i) => {
    if (rep[i].summary === 'empty') errors.push(`${sc.sceneId}: no functional summary yet.`);
    else if (rep[i].summary === 'stale') errors.push(`${sc.sceneId}: summary is Out of Sync with its scene row.`);
    else if (/["“”]/.test(sc.summary)) errors.push(`${sc.sceneId}: the summary quotes dialogue. Say what the conversation accomplishes instead.`);
  });
  if (!(chapter?.scenes || []).length) errors.push('There are no scenes yet.');
  return { errors };
}

// ---------------------------------------------------------------------------
// Changes (every function returns a new chapter and never drops a drafted line)
// ---------------------------------------------------------------------------

const withPipeline = (chapter, patch) => ({ ...chapter, pipeline: { ...chapter.pipeline, ...patch } });

function mapScenes(chapter, id, fn) {
  return { ...chapter, scenes: chapter.scenes.map((sc) => (sc.id === id ? fn(sc) : sc)) };
}

// Scenes always follow the beat order; rows whose beat is gone keep their old place.
function orderScenes(chapter) {
  const order = new Map(chapter.pipeline.beats.map((b, i) => [b.id, i]));
  const indexed = chapter.scenes.map((sc, i) => ({ sc, i }));
  const key = ({ sc, i }) => (order.has(sc.beatId) ? order.get(sc.beatId) : i - 0.5);
  indexed.sort((a, b) => key(a) - key(b) || a.i - b.i);
  return { ...chapter, scenes: indexed.map((x) => x.sc) };
}

// When Row N+1 sits on another map, Row N's wayfinding must send the player there; on the same map it stays.
export function normalizeWayfinding(chapter) {
  const scenes = chapter.scenes.map((sc, i) => {
    const next = chapter.scenes[i + 1];
    if (!next || !hasLedger(sc) || !norm(next.mapId) || !norm(sc.mapId)) return sc;
    const l = ledgerOf(sc);
    const same = norm(next.mapId) === norm(sc.mapId);
    const stay = /^stay in current area$/i.test(norm(l.wayfinding));
    let way = l.wayfinding;
    if (same && !stay) way = 'Stay in current area';
    else if (!same && (stay || !norm(way))) way = `Head to ${roomLabel(next)}`;
    else if (!same && !way.toLowerCase().includes(norm(next.mapId).toLowerCase()) && !(norm(next.location) && way.toLowerCase().includes(norm(next.location).toLowerCase()))) {
      way = `Head to ${roomLabel(next)}`;
    }
    return way === l.wayfinding ? sc : { ...sc, ledger: { ...sc.ledger, wayfinding: way } };
  });
  return { ...chapter, scenes };
}

export function setPrior(chapter, patch) {
  return withPipeline(chapter, { prior: { ...priorOf(chapter), ...patch, edited: true, from: '' } });
}

export function resetPriorToAuto(chapter) {
  return withPipeline(chapter, { prior: { ...priorOf(chapter), edited: false } });
}

// Replace the whole beat list (Generate Beats). A card keeps its place's id, so a row that already exists stays linked to
// the card at its position and simply shows Out of Sync. Rows with drafted lines are never dropped.
export function setBeats(chapter, texts) {
  const old = chapter.pipeline.beats;
  const beats = texts
    .map(norm)
    .filter(Boolean)
    .map((text, i) => ({ id: old[i]?.id || uid('beat'), text }));
  const keep = new Set(beats.map((b) => b.id));
  const scenes = chapter.scenes.filter((sc) => keep.has(sc.beatId) || (sc.lines || []).length > 0);
  return { ...withPipeline(chapter, { beats }), scenes };
}

export function addBeat(chapter, afterId = null, text = '') {
  const beats = [...chapter.pipeline.beats];
  const at = afterId ? beats.findIndex((b) => b.id === afterId) + 1 : beats.length;
  beats.splice(at, 0, { id: uid('beat'), text });
  return orderScenes(withPipeline(chapter, { beats }));
}

export function updateBeat(chapter, beatId, text) {
  return withPipeline(chapter, { beats: chapter.pipeline.beats.map((b) => (b.id === beatId ? { ...b, text } : b)) });
}

export function moveBeat(chapter, beatId, toIndex) {
  const beats = [...chapter.pipeline.beats];
  const from = beats.findIndex((b) => b.id === beatId);
  if (from < 0) return chapter;
  const [b] = beats.splice(from, 1);
  beats.splice(Math.max(0, Math.min(beats.length, toIndex)), 0, b);
  return normalizeWayfinding(orderScenes(withPipeline(chapter, { beats })));
}

// Deleting a beat never deletes drafted dialogue: a row with lines stays as an orphan (Out of Sync) until the user decides.
export function deleteBeat(chapter, beatId) {
  const beats = chapter.pipeline.beats.filter((b) => b.id !== beatId);
  const scenes = chapter.scenes.filter((sc) => sc.beatId !== beatId || (sc.lines || []).length > 0);
  return { ...withPipeline(chapter, { beats }), scenes };
}

// An orphan row gets its beat card back (made from the row's Single Beat), at the row's place.
export function restoreBeatFor(chapter, sceneKey) {
  const idx = chapter.scenes.findIndex((s) => s.id === sceneKey);
  if (idx < 0) return chapter;
  const sc = chapter.scenes[idx];
  const beat = { id: uid('beat'), text: norm(ledgerOf(sc).singleBeat) || norm(sc.title) || sc.sceneId };
  const beats = [...chapter.pipeline.beats];
  const prevWithBeat = [...chapter.scenes.slice(0, idx)].reverse().find((s) => beats.some((b) => b.id === s.beatId));
  const at = prevWithBeat ? beats.findIndex((b) => b.id === prevWithBeat.beatId) + 1 : 0;
  beats.splice(at, 0, beat);
  const next = withPipeline(chapter, { beats });
  return orderScenes(mapScenes(next, sceneKey, (s) => ({ ...s, beatId: beat.id, ledgerSig: ledgerInputSig(beat) })));
}

export function deleteScene(chapter, sceneKey) {
  return { ...chapter, scenes: chapter.scenes.filter((s) => s.id !== sceneKey) };
}

export function approveStage(chapter, stageId) {
  return withPipeline(chapter, { approved: { ...chapter.pipeline.approved, [stageId]: true } });
}

export function unlockStage(chapter, stageId) {
  return withPipeline(chapter, { approved: { ...chapter.pipeline.approved, [stageId]: false } });
}

function cleanRow(row) {
  const who = (Array.isArray(row.who) ? row.who : [])
    .map((w) => ({ name: norm(w?.name), why: norm(w?.why) }))
    .filter((w) => w.name);
  let join = norm(row.join);
  if (!join || /^(none|no one|nobody|n\/a|-)$/i.test(join)) join = 'None';
  return {
    title: norm(row.title),
    mapId: norm(row.mapId).replace(/^`|`$/g, ''),
    who,
    singleBeat: norm(row.singleBeat),
    join,
    budget: BUDGETS[row.budget] ? row.budget : 'standard',
    wayfinding: norm(row.wayfinding) || 'Stay in current area',
    newFacts: splitLines(row.newFacts),
    leaves: splitList(row.leaves),
  };
}

// Write one AI or hand-made row onto a beat's scene (the scene is made when the beat has none). Lines are never touched.
export function applyRow(chapter, beatId, row, maps) {
  const beat = chapter.pipeline.beats.find((b) => b.id === beatId);
  if (!beat) return chapter;
  const r = cleanRow(row);
  const mapName = (maps || []).find((m) => m.id === r.mapId)?.name || '';
  let next = chapter;
  let sc = next.scenes.find((s) => s.beatId === beatId);
  if (!sc) {
    sc = newScene(next, beat);
    next = orderScenes({ ...next, scenes: [...next.scenes, sc] });
  }
  return mapScenes(next, sc.id, (s) => ({
    ...s,
    title: r.title || s.title,
    mapId: r.mapId,
    location: mapName || (r.mapId === s.mapId ? s.location : ''),
    ledger: { who: r.who, singleBeat: r.singleBeat, join: r.join, budget: r.budget, wayfinding: r.wayfinding, newFacts: r.newFacts, leaves: r.leaves },
    ledgerSig: ledgerInputSig(beat),
  }));
}

// Write a whole outline (rows in beat order). At most one Chapter Turning Point survives; extra 7 to 8 budgets drop to 5 to 6.
export function applyOutline(chapter, rows, maps) {
  let next = chapter;
  const beats = chapter.pipeline.beats;
  let turningKey = '';
  rows.forEach((row, i) => {
    const beat = beats[i];
    if (!beat) return;
    const r = { ...row };
    if (r.budget === 'turning') {
      if (!turningKey) turningKey = beat.id;
      if (turningKey !== beat.id) r.budget = 'major';
    }
    next = applyRow(next, beat.id, r, maps);
  });
  next = {
    ...next,
    scenes: next.scenes.map((s) => {
      const isTurning = Boolean(turningKey) && s.beatId === turningKey && ledgerOf(s).budget === 'turning';
      return s.turningPoint === isTurning ? s : { ...s, turningPoint: isTurning };
    }),
  };
  return normalizeWayfinding(next);
}

// Hand edits of a row. The row stays in step with its beat (the user is looking at it).
export function editRow(chapter, sceneKey, patch, maps) {
  let next = mapScenes(chapter, sceneKey, (s) => {
    const out = { ...s };
    if ('title' in patch) out.title = patch.title;
    if ('mapId' in patch) {
      out.mapId = norm(patch.mapId);
      out.location = (maps || []).find((m) => m.id === out.mapId)?.name || '';
    }
    const lp = {};
    for (const k of ['who', 'singleBeat', 'join', 'budget', 'wayfinding', 'newFacts', 'leaves']) if (k in patch) lp[k] = patch[k];
    if (Object.keys(lp).length) out.ledger = { ...emptyLedger(), ...(s.ledger || {}), ...lp };
    return out;
  });
  if ('mapId' in patch) next = normalizeWayfinding(next);
  return next;
}

// The one Chapter Turning Point: switching it on for a row switches it off everywhere else.
export function setTurningPoint(chapter, sceneKey, on) {
  return {
    ...chapter,
    scenes: chapter.scenes.map((s) => {
      if (s.id === sceneKey) {
        const l = { ...emptyLedger(), ...(s.ledger || {}) };
        return { ...s, turningPoint: on, ledger: { ...l, budget: on ? 'turning' : l.budget === 'turning' ? 'major' : l.budget } };
      }
      if (on && s.turningPoint) {
        const l = { ...emptyLedger(), ...(s.ledger || {}) };
        return { ...s, turningPoint: false, ledger: { ...l, budget: l.budget === 'turning' ? 'major' : l.budget } };
      }
      return s;
    }),
  };
}

export function markRowSynced(chapter, sceneKey) {
  const beatById = new Map(chapter.pipeline.beats.map((b) => [b.id, b]));
  return mapScenes(chapter, sceneKey, (s) => ({ ...s, ledgerSig: ledgerInputSig(beatById.get(s.beatId)) }));
}

function stateInOf(chapter, sceneKey) {
  const i = chapter.scenes.findIndex((s) => s.id === sceneKey);
  return i < 0 ? null : chainStates(chapter, priorOf(chapter))[i].in;
}

export function applySummary(chapter, sceneKey, text) {
  const stateIn = stateInOf(chapter, sceneKey);
  return mapScenes(chapter, sceneKey, (s) => ({ ...s, summary: norm(text), summarySig: summaryInputSig(s, stateIn) }));
}

export function markSummarySynced(chapter, sceneKey) {
  const stateIn = stateInOf(chapter, sceneKey);
  return mapScenes(chapter, sceneKey, (s) => ({ ...s, summarySig: summaryInputSig(s, stateIn) }));
}

function snapshot(scene, label) {
  if (!(scene.lines || []).length) return scene.history || [];
  const snap = { id: uid('snap'), timestamp: new Date().toISOString(), label, lines: JSON.parse(JSON.stringify(scene.lines)) };
  return [snap, ...(scene.history || [])].slice(0, 15);
}

// A fresh draft. The lines it replaces go to the scene's history first.
export function applyDraft(chapter, sceneKey, lines, label = 'Before Draft Scene') {
  const next = mapScenes(chapter, sceneKey, (s) => ({ ...s, history: snapshot(s, label), lines, audit: null, punchUp: null }));
  return markDraftSynced(next, sceneKey);
}

export function markDraftSynced(chapter, sceneKey) {
  const stateIn = stateInOf(chapter, sceneKey);
  return mapScenes(chapter, sceneKey, (s) => ({ ...s, draftSig: draftInputSig({ ...s }, stateIn) }));
}

export function setSceneLock(chapter, sceneKey, locked) {
  return mapScenes(chapter, sceneKey, (s) => ({ ...s, draftLocked: Boolean(locked) }));
}

// Patches from a rewrite: [{ lineNumber (1-based), speaker, mood, text }]. A locked line is never changed; an empty text deletes the line.
export function applyLinePatches(chapter, sceneKey, patches, label = 'Before Rewrite') {
  return mapScenes(chapter, sceneKey, (s) => {
    const byNum = new Map((patches || []).map((p) => [Number(p.lineNumber), p]));
    const lines = [];
    s.lines.forEach((ln, i) => {
      const p = byNum.get(i + 1);
      if (!p || ln.locked) return lines.push(ln);
      const text = norm(p.text);
      if (!text) return undefined;
      return lines.push({ ...ln, speaker: norm(p.speaker) || ln.speaker, mood: p.mood || ln.mood || 'none', text });
    });
    return { ...s, history: snapshot(s, label), lines, punchUp: null };
  });
}

export function applyAudit(chapter, sceneKey, issues) {
  const stateIn = stateInOf(chapter, sceneKey);
  return mapScenes(chapter, sceneKey, (s) => ({
    ...s,
    audit: { passed: issues.length === 0, issues, at: new Date().toISOString(), sig: auditInputSig(s, stateIn) },
  }));
}

// A punch-up waits beside the draft until the user accepts it or keeps the original. It never overwrites by itself.
export function setPunchUp(chapter, sceneKey, lines) {
  return mapScenes(chapter, sceneKey, (s) => ({ ...s, punchUp: lines ? { lines, base: linesSig(s.lines), at: new Date().toISOString() } : null }));
}

export function acceptPunchUp(chapter, sceneKey) {
  return mapScenes(chapter, sceneKey, (s) => {
    if (!s.punchUp || s.punchUp.base !== linesSig(s.lines)) return { ...s, punchUp: null };
    const lines = s.lines.map((ln, i) => {
      const p = s.punchUp.lines[i];
      if (!p || ln.locked || (ln.type || 'dialogue') !== 'dialogue') return ln;
      return { ...ln, text: p.text, mood: p.mood || ln.mood };
    });
    return { ...s, history: snapshot(s, 'Before Punch-Up'), lines, punchUp: null };
  });
}

// The last two spoken lines of the scene before this one (for flow only).
export function previousTail(chapter, sceneKey) {
  const i = chapter.scenes.findIndex((s) => s.id === sceneKey);
  if (i <= 0) return [];
  const prev = chapter.scenes[i - 1];
  return (prev.lines || []).filter((l) => (l.type || 'dialogue') === 'dialogue').slice(-2);
}
