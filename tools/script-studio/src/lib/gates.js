// The three decoupled checkpoints of the Stage 4 bounded refinement loop (ssarch1), and the deterministic ranking of
// iterations. Pure functions (no React, no network); the loop itself is refineScene in runners.js.
//
//   Checkpoint A  Deterministic linter (0 tokens). BLOCKED hard errors apart from WARNING soft flags.
//   Checkpoint B  Human Conversation and Room-Reality Auditor (Claude Sonnet 5.5, medium). Diagnosis only, blinded to the
//                 Delivery Lenses. Checks NATURAL_SPEECH, ROOM_AUDIBILITY, SILENT_STAGING, PLAUSIBILITY and
//                 PLAYER_CLARITY_AND_STATE.
//   Checkpoint C  Voice, Archetype and Comedy Bar Judge (Claude Opus 5.5, high). Diagnosis and score. Checks
//                 VOICE_AND_ARCHETYPE, EARNED_CALLBACKS and COMEDY_TURN. Passes only with zero defects and a score of 8+.
//
// Neither B nor C rewrites a line: they diagnose, and the Repair Pass fixes. Both see the lines with their lock marks and
// report defects on [OPEN] lines only (a defect on a locked line is dropped in code: nothing can repair it).

import { COMEDY_BAR } from './constants.js';
import { lintScene } from './lint.js';

const block = (title, text) => `=== ${title} ===\n${String(text || '').trim() || '(none)'}\n=== END ${title} ===`;
const clean = (t) => String(t || '').replace(/\s+/g, ' ').trim();

// An approved line-budget exception is settled: a warning or a conflict about the line count is dropped for it.
export const ABOUT_LINE_COUNT = /line budget|over budget|over the budget|budget of|\d+\s+(spoken\s+)?lines|too many (spoken )?lines|line count|over the (scene )?line/i;

export const GATE_B_CODES = ['NATURAL_SPEECH', 'ROOM_AUDIBILITY', 'SILENT_STAGING', 'PLAUSIBILITY', 'PLAYER_CLARITY_AND_STATE'];
export const GATE_C_CODES = ['VOICE_AND_ARCHETYPE', 'EARNED_CALLBACKS', 'COMEDY_TURN'];

// Lines as a checkpoint reads them: numbered, with the lock mark, never any Writer scratchpad.
export function gateLinesText(lines, isProtected) {
  return (lines || [])
    .map((l, i) => {
      const mood = l.mood && l.mood !== 'none' ? ` (${l.mood})` : '';
      return `L${i + 1} [${isProtected(l) ? 'LOCKED' : 'OPEN'}] ${l.speaker}${mood}: ${l.text}`;
    })
    .join('\n');
}

// ---------------------------------------------------------------------------
// Checkpoint A
// ---------------------------------------------------------------------------

export function checkpointA(lines, bannedWords, opts = {}) {
  const all = lintScene(lines, bannedWords, opts).map((e) => ({ lineNumber: e.lineIndex + 1, speaker: e.speaker, code: e.code, message: e.message, soft: e.soft }));
  return { hard: all.filter((e) => !e.soft), soft: all.filter((e) => e.soft) };
}

// ---------------------------------------------------------------------------
// Checkpoint B
// ---------------------------------------------------------------------------

const DEFECTS = (codes) => ({
  type: 'ARRAY',
  items: {
    type: 'OBJECT',
    properties: { lineNumber: { type: 'INTEGER' }, code: { type: 'STRING', enum: codes }, reason: { type: 'STRING' } },
    required: ['lineNumber', 'code', 'reason'],
  },
});

export const GATE_B_SCHEMA = {
  type: 'OBJECT',
  properties: { passed: { type: 'BOOLEAN' }, defects: DEFECTS(GATE_B_CODES) },
  required: ['passed', 'defects'],
};

export const GATE_B_SYSTEM = [
  'You are the Human Conversation and Room-Reality Auditor of the family comedy JRPG "The Adventures of Tom". You did not write this scene. You diagnose; you never rewrite. Judge ONLY the five checks below and nothing else (not voice, not comedy, not line length, not punctuation: other checkpoints own those).',
  '',
  'THE FIVE CHECKS:',
  '1. NATURAL_SPEECH: each line sounds like a real person talking in this room. A line that recites facts like an inventory checklist (several counts, names and modifiers stuffed into one sentence) is a defect.',
  '2. ROOM_AUDIBILITY: everyone in WHO & WHY hears every spoken line. A speaker guessing at, or re-explaining, something another speaker just said aloud is a defect. Narrating another person\'s movement in the past tense is a defect.',
  '3. SILENT_STAGING: routine movement, seating and posture are shown on screen by the game. A radio-play line that announces a speaker\'s own routine movement or describes how someone sits or stands is a defect.',
  '4. PLAUSIBILITY: workplaces, human behavior and anecdotes obey everyday physical and institutional common sense. An anecdote that mirrors the current room\'s blocking or foreshadows a later plot beat is a defect.',
  '5. PLAYER_CLARITY_AND_STATE: every item in NEW FACTS THIS SCENE ESTABLISHES is understandable on first hearing by a player who has never heard it. Every line honors HARD WORLD-STATE FACTS, STATE CARRIED IN, JOIN and WAYFINDING (nobody re-learns a known fact, the join happens, the wayfinding cue is spoken when the row moves maps).',
  '',
  'RULES:',
  '- Report defects on [OPEN] lines only. A [LOCKED] line is final and is never reported.',
  '- One entry per defect: lineNumber, code, and a reason of one plain sentence that names exactly what to change.',
  '- passed is true only when defects is empty. Never invent a defect to look thorough; an empty list is correct for a clean scene.',
  '- Return strict JSON only.',
].join('\n');

export function buildGateBPrompt({ lines, isProtected, ledgerText, summary, stateText, factsText }) {
  const system = [{ text: GATE_B_SYSTEM, cache: true }];
  const user = [
    block('SCENE PLAN: LEDGER ROW (WHO & WHY, JOIN, WAYFINDING, NEW FACTS)', ledgerText),
    block('SCENE PLAN: FUNCTIONAL SUMMARY', summary),
    block('STATE CARRIED IN', stateText),
    block('HARD WORLD-STATE FACTS', factsText),
    block('THE SCENE', gateLinesText(lines, isProtected)),
    'Diagnose the scene now.',
  ].join('\n\n');
  return { prompt: { system, user }, text: [GATE_B_SYSTEM, user].join('\n\n') };
}

function readDefects(result, codes, lines, isProtected) {
  return (Array.isArray(result?.defects) ? result.defects : [])
    .map((d) => ({ lineNumber: Number(d.lineNumber) || 0, code: String(d.code || '').trim(), reason: clean(d.reason) }))
    .filter((d) => codes.includes(d.code) && d.reason)
    .filter((d) => !(d.lineNumber >= 1 && d.lineNumber <= lines.length && isProtected(lines[d.lineNumber - 1])))
    .slice(0, 24);
}

export function readGateB(result, { lines, isProtected }) {
  const defects = readDefects(result, GATE_B_CODES, lines, isProtected);
  return { passed: defects.length === 0, defects };
}

// ---------------------------------------------------------------------------
// Checkpoint C
// ---------------------------------------------------------------------------

export const GATE_C_SCHEMA = {
  type: 'OBJECT',
  properties: {
    passed: { type: 'BOOLEAN' },
    score: { type: 'INTEGER' },
    defects: DEFECTS(GATE_C_CODES),
    summaryConflict: { type: 'STRING' },
    budgetWarning: { type: 'STRING' },
  },
  required: ['passed', 'score', 'defects', 'summaryConflict', 'budgetWarning'],
};

export const GATE_C_SYSTEM = [
  'You are the Voice, Archetype and Comedy Bar Judge of the family comedy JRPG "The Adventures of Tom". You did not write this scene. You diagnose and score; you never rewrite. Judge ONLY the three checks below (not room logic, not line length, not punctuation: other checkpoints own those).',
  '',
  'THE THREE CHECKS:',
  '1. VOICE_AND_ARCHETYPE: every speaker sounds distinct and like their SPEAKER PROFILES, with an authentic archetype cadence or a plain voice. Nine-year-old and six-year-old speakers say concrete, age-true things, never adult filler idioms.',
  '2. EARNED_CALLBACKS: a character-sheet trait, hobby or catchphrase appears only when it literally causes or follows from what the line is about. A bolted-on trivia callback is a defect, and a line with a PER-LINE DELIVERY LENS OVERRIDE is held to the same rule (a lens shapes cadence only).',
  '3. COMEDY_TURN: the scene has a genuine character-driven turn or exit button. Cheesy sitcom filler, a manufactured zinger or a joke with no character behind it is a defect.',
  '',
  'SCORE: an integer from 1 to 10 for how well the scene plays as warm, character-driven comedy in this game\'s voice. 8 means a director would ship it.',
  'summaryConflict: when the SCENE PLAN itself (the ledger row or the functional summary) fights STATE CARRIED IN, RELATIONSHIP DYNAMICS or SPEAKER PROFILES, one plain sentence naming the clash and what the director should change in Stage 2 or 3. Otherwise an empty string.',
  'budgetWarning: when the summary holds more beats than the LINE BUDGET lets breathe, one sentence advising a higher budget. A line count listed under APPROVED EXCEPTIONS is correct. Otherwise an empty string.',
  '',
  'RULES:',
  '- Report defects on [OPEN] lines only. A [LOCKED] line is final and is never reported.',
  '- One entry per defect: lineNumber, code, and a reason of one plain sentence that names exactly what to change.',
  '- passed is true only when defects is empty and score is 8 or more. Never invent a defect to look thorough.',
  '- Return strict JSON only.',
].join('\n');

export function buildGateCPrompt({ lines, isProtected, ledgerText, summary, stateText, speakerText, relationshipText, lensText, budget, exceptionsText }) {
  const system = [
    { text: GATE_C_SYSTEM, cache: true },
    { text: block('RELATIONSHIP DYNAMICS (this scene\'s pairs only)', relationshipText), cache: true },
  ];
  const user = [
    block('SCENE PLAN: LEDGER ROW', ledgerText),
    block('SCENE PLAN: FUNCTIONAL SUMMARY', summary),
    block('STATE CARRIED IN', stateText),
    ...(exceptionsText ? [block('APPROVED EXCEPTIONS', exceptionsText)] : []),
    block('LINE BUDGET', `${budget.min} to ${budget.max} spoken lines.`),
    block('SPEAKER PROFILES', speakerText),
    ...(lensText ? [block('PER-LINE DELIVERY LENS OVERRIDES', lensText)] : []),
    block('THE SCENE', gateLinesText(lines, isProtected)),
    'Diagnose and score the scene now.',
  ].join('\n\n');
  return { prompt: { system, user }, text: [...system.map((s) => s.text), user].join('\n\n') };
}

export function readGateC(result, { lines, isProtected, budgetApproved = false }) {
  const defects = readDefects(result, GATE_C_CODES, lines, isProtected);
  const score = Math.max(0, Math.min(10, Math.round(Number(result?.score) || 0)));
  let summaryConflict = clean(result?.summaryConflict);
  let budgetWarning = clean(result?.budgetWarning);
  if (budgetApproved) {
    if (ABOUT_LINE_COUNT.test(budgetWarning)) budgetWarning = '';
    if (ABOUT_LINE_COUNT.test(summaryConflict)) summaryConflict = '';
  }
  return { passed: defects.length === 0 && score >= COMEDY_BAR, score, defects, summaryConflict, budgetWarning };
}

// ---------------------------------------------------------------------------
// Ranking and the consolidated defect list
// ---------------------------------------------------------------------------

// hardErrors * -100 + softFlags * -15 + gateBDefects * -15 + gateCDefects * -12 + gateCScore. A checkpoint that did not
// run counts as zero defects and (for C) a score of zero.
export function rankIteration(it) {
  const hard = it.a?.hard?.length || 0;
  const soft = it.a?.soft?.length || 0;
  const b = it.b?.defects?.length || 0;
  const c = it.c?.defects?.length || 0;
  const score = it.c?.score || 0;
  return hard * -100 + soft * -15 + b * -15 + c * -12 + score;
}

// One list of every defect of an iteration, for the Repair Pass and the attempt ledger.
export function consolidate(it) {
  const out = [];
  for (const e of [...(it.a?.hard || []), ...(it.a?.soft || [])]) out.push({ source: `A ${e.soft ? 'WARNING' : 'BLOCKED'}`, lineNumber: e.lineNumber, code: e.code, reason: e.message });
  for (const d of it.b?.defects || []) out.push({ source: 'B', lineNumber: d.lineNumber, code: d.code, reason: d.reason });
  for (const d of it.c?.defects || []) out.push({ source: 'C', lineNumber: d.lineNumber, code: d.code, reason: d.reason });
  if (it.c && !it.c.error && !it.c.skipped && it.c.score < COMEDY_BAR && !(it.c.defects || []).length) {
    out.push({ source: 'C', lineNumber: 0, code: 'COMEDY_TURN', reason: `The scene scored ${it.c.score} of 10, below the ${COMEDY_BAR} bar. Give it one genuine character-driven turn or exit button.` });
  }
  return out;
}

// True when an iteration passed all three checkpoints.
export function iterationPassed(it) {
  const aClean = !(it.a?.hard || []).length && !(it.a?.soft || []).length;
  const bOk = it.b ? it.b.skipped || it.b.error || it.b.passed : true;
  const cOk = it.c ? it.c.skipped || it.c.error || it.c.passed : true;
  return aClean && Boolean(bOk) && Boolean(cOk);
}
