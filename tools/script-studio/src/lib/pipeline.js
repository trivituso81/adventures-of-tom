// The 5-stage gated pipeline: data model, gating, the Out of Sync rule and state chaining.
// Pure functions only (no React, no browser), so `node tools/script-studio/pipeline_test.mjs` can test every rule.
//
// One Beat Card = one Scene Row = one Playable Map Room. A chapter keeps `pipeline.beats` (Stage 1) and `scenes`
// (Stages 2 to 5); a scene points at its beat with `beatId` and the scenes always follow the beat order.
//
// Out of Sync is worked out, never stored: each stage stamps a signature of the upstream input it was made from
// (`ledgerSig`, `summarySig`, `draftSig`, `audit.sig`). When the upstream input changes, the signature no longer
// matches and that scene (and only that scene) shows Out of Sync downstream. Nothing is ever deleted by an upstream edit.

import { BUDGETS, STAGES, isTransitText, BEAT_HEADER_WORDS, BEAT_BULLETS_MAX, BEAT_BULLET_WORDS } from './constants.js';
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
    // Chapter Ending Cutscene / Outgoing State: silent, engine-played facts after the last scene (no dialogue scene exists for them).
    endingCutscene: '',
    beats: [],
    approved: { break: false, outline: false, functional: false },
  };
}

export function emptyLedger() {
  return { who: [], singleBeat: '', joins: [], budget: 'standard', wayfinding: '', newFacts: [], leaves: [] };
}

export function ledgerOf(scene) {
  const l = scene?.ledger || {};
  return {
    who: Array.isArray(l.who) ? l.who.map((w) => ({ name: norm(w?.name), why: norm(w?.why) })).filter((w) => w.name) : [],
    singleBeat: String(l.singleBeat || ''),
    joins: normJoins(l.joins !== undefined ? l.joins : l.join),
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
// Beat cards (Stage 1). A card is an index card: a short header, 1 to 2 terse bullets, and a Party Join list.
// ---------------------------------------------------------------------------

const wordsOf = (t) => norm(t).split(' ').filter(Boolean);

// Names from a list or from the old single `join` text ("None" is nobody).
export function normJoins(v) {
  const list = Array.isArray(v) ? v : String(v || '').split(/,|&|\+|\band\b/i);
  return uniqNames(list.map((x) => norm(x)).filter((x) => x && !/^(none|no one|nobody|n\/a|-)$/i.test(x)));
}

// A short header cut from a line of prose (used only when an older card or scene has no header of its own).
export function headerFrom(text, max = BEAT_HEADER_WORDS) {
  const first = String(text || '').split(/[.;:!?]/)[0];
  return wordsOf(first).slice(0, max).join(' ').replace(/[,\s]+$/, '');
}

export function beatBullets(beat) {
  return (Array.isArray(beat?.bullets) ? beat.bullets : []).map(norm).filter(Boolean);
}

export function beatJoins(beat) {
  return normJoins(beat?.joins);
}

// The card as one line of text (for prompts and for a row made by hand).
export function beatText(beat) {
  return [norm(beat?.header), beatBullets(beat).join(' ')].filter(Boolean).join(': ');
}

export function makeBeat(init = {}, id = null) {
  const src = typeof init === 'string' ? { bullets: init ? [init] : [], header: headerFrom(init) } : init || {};
  return {
    id: id || src.id || uid('beat'),
    header: String(src.header || ''),
    bullets: Array.isArray(src.bullets) ? src.bullets.map((x) => String(x || '')) : [],
    joins: normJoins(src.joins),
    exceptions: { ...(src.exceptions || {}) },
  };
}

// ---------------------------------------------------------------------------
// Approved exceptions. A creative guardrail (see EXCEPTIONS) can be overridden with one click; the approval is stored
// on the card, the scene or the line it is about, and can be undone.
// ---------------------------------------------------------------------------

export function hasEx(obj, code) {
  return Boolean(obj && obj.exceptions && obj.exceptions[code]);
}

function setEx(obj, code, on) {
  const exceptions = { ...(obj.exceptions || {}) };
  if (on) exceptions[code] = new Date().toISOString();
  else delete exceptions[code];
  return { ...obj, exceptions };
}

export function allowBeatException(chapter, beatId, code, on = true) {
  return { ...chapter, pipeline: { ...chapter.pipeline, beats: chapter.pipeline.beats.map((b) => (b.id === beatId ? setEx(b, code, on) : b)) } };
}

export function allowSceneException(chapter, sceneKey, code, on = true) {
  return { ...chapter, scenes: chapter.scenes.map((s) => (s.id === sceneKey ? setEx(s, code, on) : s)) };
}

export function allowLineException(chapter, sceneKey, lineId, code, on = true) {
  return { ...chapter, scenes: chapter.scenes.map((s) => (s.id === sceneKey ? { ...s, lines: s.lines.map((l) => (l.id === lineId ? setEx(l, code, on) : l)) } : s)) };
}

// A line the AI must leave alone: locked by the user, or a hand-written action or narrator line with an approved exception.
export function isProtectedLine(line) {
  return Boolean(line?.locked) || hasEx(line, 'ACTION_LINE');
}

// The approved exceptions of one scene, as plain sentences for the Writer (Stage 4) and the Logic Checker (Stage 5B).
export function exceptionNotes(chapter, scene) {
  const notes = [];
  const beat = (chapter?.pipeline?.beats || []).find((b) => b.id === scene?.beatId);
  const l = ledgerOf(scene);
  if (l.joins.length > 1 && hasEx(beat, 'MULTI_JOIN')) notes.push(`${l.joins.join(' and ')} all join the party in this one scene. More than one join here is approved.`);
  const count = (scene?.lines || []).filter((x) => (x.type || 'dialogue') === 'dialogue').length;
  const b = budgetOf(scene);
  if (hasEx(scene, 'LINE_BUDGET')) {
    notes.push(
      count > b.max
        ? `This scene runs ${count} spoken lines, over its ${b.min} to ${b.max} line budget. That length is approved: keep it, never cut lines to fit the budget.`
        : `This scene may run over its ${b.min} to ${b.max} line budget when it needs to. That is approved.`
    );
  }
  if (hasEx(scene, 'EXTRA_TURNING')) notes.push('This scene is an approved extra turning point: it may run 7 to 8 spoken lines although another scene of the chapter already does.');
  (scene?.lines || []).forEach((ln, i) => {
    if (!hasEx(ln, 'ACTION_LINE')) return;
    const kind = String(ln.speaker || '').trim().toLowerCase() === 'narrator' ? 'narrator' : 'action';
    notes.push(`L${i + 1} is ${kind === 'action' ? 'an action' : 'a narrator'} line written by hand and approved. Keep it exactly as it is.`);
  });
  return notes;
}

// Every approved exception of a chapter, for the list with Undo in Stage 5A.
export function approvedExceptions(chapter) {
  const out = [];
  (chapter?.pipeline?.beats || []).forEach((b, i) => {
    for (const code of Object.keys(b.exceptions || {})) out.push({ scope: 'beat', code, beatId: b.id, where: `Beat ${i + 1}${norm(b.header) ? `: ${norm(b.header)}` : ''}` });
  });
  for (const sc of chapter?.scenes || []) {
    for (const code of Object.keys(sc.exceptions || {})) out.push({ scope: 'scene', code, sceneKey: sc.id, where: `${sc.sceneId}${sc.title ? `: ${sc.title}` : ''}` });
    (sc.lines || []).forEach((ln, i) => {
      for (const code of Object.keys(ln.exceptions || {})) out.push({ scope: 'line', code, sceneKey: sc.id, lineId: ln.id, where: `${sc.sceneId} L${i + 1}` });
    });
  }
  return out;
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

function legacyBeat(sc) {
  const bullets = (sc.mandatoryBeats || []).map(norm).filter(Boolean);
  const title = norm(sc.title) || norm(sc.sceneId);
  return makeBeat({ header: wordsOf(title).slice(0, BEAT_HEADER_WORDS).join(' ') || headerFrom(bullets[0]), bullets: bullets.length ? bullets : [title] });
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
      approved: { break: false, outline: false, functional: false, ...(chapter.pipeline.approved || {}) },
    };
    // Cards saved before the index-card format held one `text`. Such a card becomes a header and one bullet (Split takes
    // it apart in one click), keeps its row's join, and its row stays in step (the signature is stamped again).
    const restamp = new Map();
    pipeline.beats = (chapter.pipeline.beats || []).map((b) => {
      if (b.header !== undefined || b.bullets !== undefined) return makeBeat(b, b.id || uid('beat'));
      const text = String(b.text || '');
      const row = scenesIn.find((sc) => sc.beatId === b.id);
      const title = norm(row?.title);
      const nb = makeBeat(
        { header: title ? wordsOf(title).slice(0, BEAT_HEADER_WORDS).join(' ') : headerFrom(text), bullets: norm(text) ? [norm(text)] : [], joins: normJoins(row?.ledger?.joins !== undefined ? row.ledger.joins : row?.ledger?.join) },
        b.id || uid('beat')
      );
      restamp.set(nb.id, [sig(norm(text)), ledgerInputSig(nb)]);
      return nb;
    });
    scenes = scenesIn.map((sc) => {
      const { join: oldJoin, ...rest } = sc.ledger || {};
      const ledger = { ...emptyLedger(), ...rest, joins: normJoins(rest.joins !== undefined ? rest.joins : oldJoin) };
      const re = restamp.get(sc.beatId);
      return { ...newScene({ ...chapter, scenes: [] }, null), ...sc, ledger, ledgerSig: re && sc.ledgerSig === re[0] ? re[1] : sc.ledgerSig || '' };
    });
  } else {
    pipeline = emptyPipeline();
    pipeline.legacy = scenesIn.length > 0;
    const first = scenesIn[0];
    if (first?.knowledgeGate) pipeline.prior.known = String(first.knowledgeGate);
    scenes = scenesIn.map((sc) => {
      const beat = legacyBeat(sc);
      pipeline.beats.push(beat);
      return {
        ...newScene({ ...chapter, scenes: [] }, beat),
        ...sc,
        beatId: beat.id,
        ledger: {
          ...emptyLedger(),
          who: (sc.requiredSpeakers || []).map((n) => ({ name: norm(n), why: '' })).filter((w) => w.name),
          singleBeat: beatText(beat),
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
//   location = the row's own Map Room; party = party in, plus the row's Party Join, minus who leaves; known = known in plus the row's new facts.
export function chainStates(chapter, prior) {
  let cur = priorToState(prior || priorOf(chapter));
  return (chapter?.scenes || []).map((sc) => {
    const l = ledgerOf(sc);
    const stateIn = { location: cur.location, party: [...cur.party], known: [...cur.known] };
    const party = uniqNames([...stateIn.party, ...l.joins]).filter((p) => !l.leaves.some((x) => sameName(x, p)));
    const known = [...stateIn.known];
    for (const f of l.newFacts) if (!known.some((k) => sameName(k, f))) known.push(f);
    const stateOut = { location: roomLabel(sc) || stateIn.location, party, known };
    cur = stateOut;
    return { in: stateIn, out: stateOut };
  });
}

function prevChapterOf(chapters, chapter) {
  return [...(chapters || [])]
    .filter((c) => c.number < chapter.number && (c.scenes || []).length > 0)
    .sort((a, b) => a.number - b.number)
    .pop();
}

// The previous chapter's silent ending (cab ride, text left unread, and so on), one fact per line.
export function endingCutsceneLines(chapter) {
  return splitLines(chapter?.pipeline?.endingCutscene);
}

const addMissing = (known, lines) => {
  const out = splitLines(known);
  for (const l of lines) if (!out.some((k) => sameName(k, l))) out.push(l);
  return out;
};

// The previous chapter's ending, taken from its final scene when that scene is locked in Stage 4.
export function autoPrior(chapters, chapter) {
  const prev = prevChapterOf(chapters, chapter);
  if (!prev) return null;
  const last = prev.scenes[prev.scenes.length - 1];
  if (!last?.draftLocked) return null;
  const states = chainStates(prev, priorOf(prev));
  const out = states[states.length - 1].out;
  const way = norm(ledgerOf(last).wayfinding);
  return {
    location: out.location,
    hook: /^stay in current area$/i.test(way) ? '' : way,
    known: addMissing(out.known, endingCutsceneLines(prev)).join('\n'),
    party: out.party.join(', '),
    from: `${prev.label}, ${last.sceneId}`,
  };
}

// The stored prior state is the one source every stage reads. While the user has not typed one, it follows the previous
// chapter's final locked scene: this returns the chapter with the automatic state written in (or the same object when
// nothing changed).
export function syncAutoPrior(chapters, chapter) {
  const stored = priorOf(chapter);
  // The previous chapter's silent ending is layered onto whatever prior state stands (typed, automatic or empty): each
  // time its text changes, the lines not yet present are added to the known facts once (`cutSig` remembers the text
  // already merged, so a fact the user deletes is not put back until the cutscene text changes).
  const lines = endingCutsceneLines(prevChapterOf(chapters, chapter));
  const cutSig = lines.join('\n').toLowerCase();
  const withCut = (c) => {
    const s = priorOf(c);
    if (!lines.length || s.cutSig === cutSig) return c;
    return withPrior(c, { ...s, known: addMissing(s.known, lines).join('\n'), cutSig });
  };
  if (stored.edited) return withCut(chapter);
  const auto = autoPrior(chapters, chapter);
  if (!auto) {
    return withCut(stored.from ? withPrior(chapter, { ...stored, from: '' }) : chapter);
  }
  const same = ['location', 'hook', 'known', 'party', 'from'].every((k) => (stored[k] || '') === (auto[k] || ''));
  return same ? withCut(chapter) : withCut(withPrior(chapter, { ...stored, ...auto, edited: false }));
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
  return beat ? sig({ h: norm(beat.header), b: beatBullets(beat), j: beatJoins(beat).map((x) => x.toLowerCase()) }) : '';
}

function ledgerCore(scene) {
  const l = ledgerOf(scene);
  return {
    map: norm(scene?.mapId),
    who: l.who.map((w) => [w.name.toLowerCase(), w.why]),
    beat: norm(l.singleBeat),
    join: l.joins.length ? l.joins.map((x) => x.toLowerCase()).join(', ') : 'none',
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

// What is wrong with one beat card. `level` is 'error' (blocks approval), 'allow' (a creative guardrail: blocks until the
// user presses Allow Exception) or 'warn' (a hint). Nothing here guesses joins from names in the prose: Party Join is a field.
export function beatWarnings(beat) {
  const out = [];
  const header = norm(beat?.header);
  const bullets = beatBullets(beat);
  const joins = beatJoins(beat);
  const all = `${header} ${bullets.join(' ')}`;
  if (!header && !bullets.length) out.push({ level: 'error', code: 'EMPTY', message: 'This card is empty.' });
  else {
    if (!header) out.push({ level: 'error', code: 'NO_HEADER', message: `Give this card a short header (3 to ${BEAT_HEADER_WORDS} words).` });
    if (!bullets.length) out.push({ level: 'error', code: 'NO_BULLET', message: 'Add one terse bullet saying what happens.' });
  }
  if (bullets.length > BEAT_BULLETS_MAX) out.push({ level: 'error', code: 'TOO_MANY', message: `${bullets.length} bullets on one card. A card holds 1 or ${BEAT_BULLETS_MAX}: press Split.` });
  if (isTransitText(all)) out.push({ level: 'error', code: 'TRANSIT', message: 'In-transit filler (plane, flight attendant, airport terminal or cab ride). Fold it into a playable moment.' });
  if (joins.length > 1 && !hasEx(beat, 'MULTI_JOIN')) out.push({ level: 'allow', code: 'MULTI_JOIN', ex: 'MULTI_JOIN', message: 'Multiple party joins on one card.' });
  if (wordsOf(header).length > BEAT_HEADER_WORDS) out.push({ level: 'warn', code: 'LONG_HEADER', message: `Header is ${wordsOf(header).length} words. Aim for 3 to ${BEAT_HEADER_WORDS}.` });
  bullets.forEach((b, i) => {
    const n = wordsOf(b).length;
    if (n > BEAT_BULLET_WORDS) out.push({ level: 'warn', code: 'LONG_BULLET', message: `Bullet ${i + 1} is ${n} words. Keep a bullet to about ${BEAT_BULLET_WORDS}, or press Split.` });
  });
  if (/["“”]/.test(all)) out.push({ level: 'warn', code: 'QUOTES', message: 'Looks like dialogue. A beat card says what happens, never what is said.' });
  return out;
}

export function validateBreak(chapter) {
  const beats = chapter?.pipeline?.beats || [];
  const errors = [];
  const warnings = [];
  if (!beats.length) errors.push('There are no beat cards yet.');
  beats.forEach((b, i) => {
    for (const w of beatWarnings(b)) {
      if (w.level === 'error') errors.push(`Beat ${i + 1}: ${w.message}`);
      else if (w.level === 'allow') errors.push(`Beat ${i + 1}: ${w.message} Press Allow Exception on the card, or keep one join.`);
      else warnings.push(`Beat ${i + 1}: ${w.message}`);
    }
  });
  if (beats.length && (beats.length < 14 || beats.length > 18)) warnings.push(`This chapter has ${beats.length} beat cards. The target is 14 to 18.`);
  return { errors, warnings };
}

// Per-row problems, keyed by scene id ([{ msg, ex }]; `ex` names the exception that would allow it), plus chapter-wide ones.
// `maps` is the playable map list ([{ id, name }]).
export function validateOutline(chapter, maps) {
  const errors = [];
  const byScene = {};
  const add = (sc, msg, ex = null) => {
    (byScene[sc.id] = byScene[sc.id] || []).push({ msg, ex });
    errors.push(`${sc.sceneId}: ${msg}${ex ? ' Press Allow Exception, or change it.' : ''}`);
  };
  const scenes = chapter?.scenes || [];
  const beatById = new Map((chapter?.pipeline?.beats || []).map((b) => [b.id, b]));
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
    if (l.joins.length > 1 && !hasEx(beatById.get(sc.beatId), 'MULTI_JOIN')) add(sc, `Multiple party joins on one card (${l.joins.join(', ')}).`, { scope: 'beat', code: 'MULTI_JOIN', beatId: sc.beatId });
    if (!norm(l.wayfinding)) add(sc, 'Wayfinding is empty.');
    if (isTransitText(`${sc.title} ${l.singleBeat}`)) add(sc, 'In-transit filler is banned.');
    if (l.budget === 'turning' && !sc.turningPoint) add(sc, 'A 7 to 8 line budget needs the Chapter Turning Point toggle.');
    if (l.budget === 'turning' && sc.turningPoint) {
      turning++;
      if (turning > 1 && !hasEx(sc, 'EXTRA_TURNING')) add(sc, 'More than one Chapter Turning Point. Only one scene per chapter runs 7 to 8 lines.', { scope: 'scene', code: 'EXTRA_TURNING', sceneKey: sc.id });
    }
  });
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

export function setEndingCutscene(chapter, text) {
  return withPipeline(chapter, { endingCutscene: String(text || '') });
}

export function resetPriorToAuto(chapter) {
  return withPipeline(chapter, { prior: { ...priorOf(chapter), edited: false } });
}

// A card's Party Join is the one source of a row's Join: every change of a card's joins is written onto its row at once.
function syncJoins(chapter) {
  const byId = new Map(chapter.pipeline.beats.map((b) => [b.id, b]));
  let changed = false;
  const scenes = chapter.scenes.map((sc) => {
    const beat = byId.get(sc.beatId);
    if (!beat) return sc;
    const want = beatJoins(beat);
    const have = ledgerOf(sc).joins;
    if (want.join('|') === have.join('|') && sc.ledger && sc.ledger.join === undefined) return sc;
    changed = true;
    const ledger = { ...emptyLedger(), ...(sc.ledger || {}), joins: want };
    delete ledger.join;
    return { ...sc, ledger };
  });
  return changed ? { ...chapter, scenes } : chapter;
}

// Replace the whole beat list (Generate Beats). A card keeps its place's id, so a row that already exists stays linked to
// the card at its position and simply shows Out of Sync. Rows with drafted lines are never dropped.
export function setBeats(chapter, list) {
  const old = chapter.pipeline.beats;
  const beats = list
    .map((x) => makeBeat(x, 'tmp'))
    .filter((b) => norm(b.header) || beatBullets(b).length)
    .map((b, i) => ({ ...b, id: old[i]?.id || uid('beat') }));
  const keep = new Set(beats.map((b) => b.id));
  const scenes = chapter.scenes.filter((sc) => keep.has(sc.beatId) || (sc.lines || []).length > 0);
  return syncJoins({ ...withPipeline(chapter, { beats }), scenes });
}

export function addBeat(chapter, afterId = null, init = {}) {
  const beats = [...chapter.pipeline.beats];
  const at = afterId ? beats.findIndex((b) => b.id === afterId) + 1 : beats.length;
  beats.splice(at, 0, makeBeat(init));
  return orderScenes(withPipeline(chapter, { beats }));
}

// Change a card: { header, bullets, joins }. (A plain string replaces the bullets with that one line.)
export function updateBeat(chapter, beatId, patch) {
  const p = typeof patch === 'string' ? { bullets: [patch] } : patch || {};
  const beats = chapter.pipeline.beats.map((b) => {
    if (b.id !== beatId) return b;
    let nb = { ...b };
    if ('header' in p) nb.header = String(p.header || '');
    if ('bullets' in p) nb.bullets = (p.bullets || []).map((x) => String(x || ''));
    if ('joins' in p) {
      nb.joins = normJoins(p.joins);
      if (nb.joins.length < 2) nb = setEx(nb, 'MULTI_JOIN', false);
    }
    return nb;
  });
  return syncJoins(withPipeline(chapter, { beats }));
}

const ABBREV = /\b(Mr|Mrs|Ms|Dr|St|vs|Jr|Sr)$/;

// Cut one line of prose into two halves at the most natural point near its middle.
export function cutText(text) {
  const t = norm(text);
  const mid = t.length / 2;
  const best = (list) => (list.length ? list.reduce((a, b) => (Math.abs(a.at - mid) <= Math.abs(b.at - mid) ? a : b)) : null);
  const find = (re, drop) => {
    const out = [];
    let m;
    while ((m = re.exec(t))) {
      const left = t.slice(0, m.index + (drop ? 0 : m[1].length));
      if (!left.trim() || ABBREV.test(left.replace(/[.!?]$/, ''))) continue;
      out.push({ at: m.index, left, right: t.slice(m.index + m[0].length) });
    }
    return out.filter((c) => c.right.trim());
  };
  const pick =
    best(find(/([.!?])\s+(?=[A-Z"“])/g, false)) ||
    best(find(/(;)\s+/g, true)) ||
    best(find(/(,)?\s+(?:and then|then|and|but|so)\s+/g, true)) ||
    best(find(/(,)\s+/g, true));
  if (pick) {
    const right = pick.right.trim();
    return [pick.left.trim().replace(/[,;]$/, ''), right.charAt(0).toUpperCase() + right.slice(1)];
  }
  const words = t.split(' ');
  if (words.length < 2) return [t, ''];
  const k = Math.ceil(words.length / 2);
  return [words.slice(0, k).join(' '), words.slice(k).join(' ')];
}

// Split: one dense card becomes two, in place. A card with 2 or more bullets hands its second half to the new card; a
// card with one bullet is cut near the middle. The row (and any drafted lines) stays with the first card; the second card
// is new and has no row yet. A card with several joins keeps the first and hands the rest to the new card.
export function splitBeat(chapter, beatId) {
  const beats = [...chapter.pipeline.beats];
  const at = beats.findIndex((b) => b.id === beatId);
  if (at < 0) return chapter;
  const b = beats[at];
  const bullets = beatBullets(b);
  let first = bullets;
  let second = [];
  if (bullets.length >= 2) {
    const k = Math.ceil(bullets.length / 2);
    first = bullets.slice(0, k);
    second = bullets.slice(k);
  } else if (bullets.length === 1) {
    const [x, y] = cutText(bullets[0]);
    first = [x];
    second = y ? [y] : [];
  }
  const joins = beatJoins(b);
  let a = { ...b, bullets: first, joins: joins.length > 1 ? joins.slice(0, 1) : joins };
  if (a.joins.length < 2) a = setEx(a, 'MULTI_JOIN', false);
  const header = norm(b.header);
  const nb = makeBeat({ header: headerFrom(second[0]) || (header ? `${header} (2)` : ''), bullets: second, joins: joins.length > 1 ? joins.slice(1) : [] });
  beats.splice(at, 1, a, nb);
  return syncJoins(orderScenes(withPipeline(chapter, { beats })));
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

// An orphan row gets its beat card back (made from the row's title, Single Beat and joins), at the row's place.
export function restoreBeatFor(chapter, sceneKey) {
  const idx = chapter.scenes.findIndex((s) => s.id === sceneKey);
  if (idx < 0) return chapter;
  const sc = chapter.scenes[idx];
  const l = ledgerOf(sc);
  const title = norm(sc.title) || sc.sceneId;
  // A row's Single Beat is its card's words as "Header: bullets" (beatText), so the card comes back in the same shape.
  const single = norm(l.singleBeat);
  const cut = single.indexOf(': ');
  const head = cut > 0 ? single.slice(0, cut) : '';
  const keep = head && wordsOf(head).length <= BEAT_HEADER_WORDS && single.slice(cut + 2).trim();
  const beat = makeBeat(
    keep
      ? { header: head, bullets: [single.slice(cut + 2).trim()], joins: l.joins }
      : { header: wordsOf(title).slice(0, BEAT_HEADER_WORDS).join(' '), bullets: [single || title], joins: l.joins }
  );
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
  return {
    title: norm(row.title),
    mapId: norm(row.mapId).replace(/^`|`$/g, ''),
    who,
    singleBeat: norm(row.singleBeat),
    budget: BUDGETS[row.budget] ? row.budget : 'standard',
    wayfinding: norm(row.wayfinding) || 'Stay in current area',
    newFacts: splitLines(row.newFacts),
    leaves: splitList(row.leaves),
  };
}

// Write one AI or hand-made row onto a beat's scene (the scene is made when the beat has none). Lines are never touched.
// Two things always come straight from the beat card, never from the model: the Single Beat (the card's own words) and
// the Join (the card's Party Join).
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
    title: r.title || s.title || norm(beat.header),
    mapId: r.mapId,
    location: mapName || (r.mapId === s.mapId ? s.location : ''),
    ledger: { who: r.who, singleBeat: beatText(beat) || r.singleBeat, joins: beatJoins(beat), budget: r.budget, wayfinding: r.wayfinding, newFacts: r.newFacts, leaves: r.leaves },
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
    for (const k of ['who', 'singleBeat', 'budget', 'wayfinding', 'newFacts', 'leaves']) if (k in patch) lp[k] = patch[k];
    if (Object.keys(lp).length) out.ledger = { ...emptyLedger(), ...(s.ledger || {}), ...lp };
    return out;
  });
  if ('mapId' in patch) next = normalizeWayfinding(next);
  return next;
}

// The Chapter Turning Point toggle of a row (7 to 8 lines). A second one in the chapter is a creative guardrail: it is
// refused at approval until the user allows the exception on that row.
export function setTurningPoint(chapter, sceneKey, on) {
  return mapScenes(chapter, sceneKey, (s) => {
    const l = { ...emptyLedger(), ...(s.ledger || {}) };
    const out = { ...s, turningPoint: on, ledger: { ...l, budget: on ? 'turning' : l.budget === 'turning' ? 'major' : l.budget } };
    return on ? out : setEx(out, 'EXTRA_TURNING', false);
  });
}

// "The row still fits": stamp it with its beat card as the card is now, and take the card's words as the Single Beat.
export function markRowSynced(chapter, sceneKey) {
  const beatById = new Map(chapter.pipeline.beats.map((b) => [b.id, b]));
  return mapScenes(chapter, sceneKey, (s) => {
    const beat = beatById.get(s.beatId);
    if (!beat) return s;
    return { ...s, ledger: { ...emptyLedger(), ...(s.ledger || {}), singleBeat: beatText(beat) || s.ledger?.singleBeat || '', joins: beatJoins(beat) }, ledgerSig: ledgerInputSig(beat) };
  });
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

// What the last Stage 4 run did (the Writer's per-line chain, the linter flags, the Critic's notes, telemetry), kept beside the
// scene for Inspect Payload. It never takes part in a signature, so it can never put a scene Out of Sync.
export function setRunInfo(chapter, sceneKey, run) {
  return mapScenes(chapter, sceneKey, (s) => ({ ...s, run4: run || null }));
}

export function markDraftSynced(chapter, sceneKey) {
  const stateIn = stateInOf(chapter, sceneKey);
  return mapScenes(chapter, sceneKey, (s) => ({ ...s, draftSig: draftInputSig({ ...s }, stateIn) }));
}

// Keep Current Lines (Mark Synced): stamps every drafted or locked scene whose draft is Out Of Sync only because of an upstream
// tweak as in step with the current Stage 2 and 3 state. No line is touched and no model is called. A scene whose own row or
// summary is still stale is left alone (that is Stage 2 or 3 work). Pass a sceneKey for one scene.
export function keepCurrentLines(chapter, sceneKey = null) {
  const rep = syncReport(chapter);
  let next = chapter;
  for (const r of rep) {
    if (sceneKey && r.id !== sceneKey) continue;
    if (r.draft === 'stale' && r.ledger === 'ok' && r.summary === 'ok') next = markDraftSynced(next, r.id);
  }
  return next;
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
      if (!p || isProtectedLine(ln)) return lines.push(ln);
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
