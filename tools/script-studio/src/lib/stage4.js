// Step 2 of the Stage 4 pipeline: the structured Writer pass (iteration 1 of the refinement loop) and the memory-backed
// Repair Pass (iterations 2 and later). The schemas, the static system block, the per-scene user blocks and the reading of
// the answers. Pure functions (no React, no network). Orchestration is in runners.js; the three checkpoints are in gates.js.
//
// ssarch1: the Writer fills a top-level scenePlan for the whole exchange first, then the fields of every UNLOCKED line. A
// locked line is not asked for at all (it costs no tokens and cannot be altered).

import { ALL_MOOD_POSE_OPTIONS, MAX_LINE_CHARS } from './constants.js';
import { ROUTING_RULE, CADENCE_RULE } from './lens.js';
import { approxTokens } from './util.js';

// ssarch1: the Writer plans the whole exchange in a top-level `scenePlan` BEFORE any line, then fills these fields for each
// line in this order. Together with lineNumber, speaker and mood they are the whole line.
export const SCENE_PLAN_FIELDS = ['conversationalSpine', 'comedicTurn', 'factPacing'];
export const WRITER_FIELDS = ['lineJob', 'knowledgeAndClarity', 'referenceQuote', 'text'];
export const WRITER_ORDER = ['lineNumber', 'speaker', ...WRITER_FIELDS, 'mood'];

export const WRITER_SCHEMA = {
  type: 'OBJECT',
  properties: {
    scenePlan: {
      type: 'OBJECT',
      properties: {
        conversationalSpine: { type: 'STRING' },
        comedicTurn: { type: 'STRING' },
        factPacing: { type: 'STRING' },
      },
      required: SCENE_PLAN_FIELDS,
      propertyOrdering: SCENE_PLAN_FIELDS,
    },
    lines: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          lineNumber: { type: 'INTEGER' },
          speaker: { type: 'STRING' },
          lineJob: { type: 'STRING' },
          knowledgeAndClarity: { type: 'STRING' },
          referenceQuote: { type: 'STRING' },
          text: { type: 'STRING' },
          mood: { type: 'STRING', enum: ALL_MOOD_POSE_OPTIONS },
        },
        required: WRITER_ORDER,
        propertyOrdering: WRITER_ORDER,
      },
    },
  },
  required: ['scenePlan', 'lines'],
  propertyOrdering: ['scenePlan', 'lines'],
};

// Static for every scene (cached on Anthropic): the protocol, the two delivery rules and the standing voice locks.
export const WRITER_SYSTEM = [
  'You are the dialogue writer of the family comedy JRPG "The Adventures of Tom". You write the spoken lines of ONE video-game micro-scene from a locked scene plan. You plan the whole exchange first, then write line by line, filling the fields of the JSON schema IN THE ORDER GIVEN.',
  '',
  'FIRST, THE SCENE PLAN (scenePlan, before any line):',
  '- conversationalSpine: what the people in this room are reacting to, in plain human terms.',
  '- comedicTurn: which lines play straight setup or reaction, and which ONE line lands the character-driven turn or the exit button. Most lines are setup and reaction; not every line forces its own isolated gag.',
  '- factPacing: how the NEW FACTS THIS SCENE ESTABLISHES spread naturally across the exchange, one fact per line at most, so no line stuffs several counts and modifiers into one inventory-style sentence.',
  '',
  'THEN THE FIELDS OF EACH LINE, IN ORDER:',
  '1. lineJob: the one job this line does in the scenePlan (setup, reaction, a new fact, the turn, the button, a wayfinding cue or a join). Never cram a joke, a recap and a plot pivot into one line.',
  '2. knowledgeAndClarity: what this speaker knows and what the player knows at this moment, anchored to STATE CARRIED IN (ALREADY KNOWN FACTS are known; NEW FACTS THIS SCENE ESTABLISHES are heard for the very first time), and how this line makes any new fact clear on first hearing.',
  '3. referenceQuote: a real quote from the assigned archetype in DELIVERY LENSES (the line\'s own lens if it has one, otherwise a Best Fit comp of that speaker) that matches the genuine mood of the beat, or exactly "none (plain speaker voice)" when no quote fits. Never pick a quote that breaks the speaker\'s hard voice locks.',
  `4. text: the final spoken line (${MAX_LINE_CHARS} characters or fewer), shaped by the sentence architecture, pacing and turn of referenceQuote under the Cadence-Not-Impersonation Rule (when referenceQuote is none, written plainly in the speaker\'s own voice). One hundred percent this world\'s vocabulary and canon, zero borrowed catchphrases, zero choppy staccato fragments, zero AI cadence crutches.`,
  '5. mood: the line\'s emotion, one of the allowed values (use "none" when it is neutral).',
  '',
  'FACTS AS HUMAN SPEECH: a fact lands the way a real person would say it in this room, as a reaction, a worry, a boast or a question, never as an inventory checklist of counts and modifiers read off the plan.',
  '',
  'DELIVERY LENS SCOPE: a per-line Delivery Lens override governs that line\'s sentence cadence and turn placement only. It never authorizes bolting on a profile trait, hobby or catchphrase that the scene plan does not call for.',
  '',
  'DELIVERY ROUTING (sentiment to comp, automatic default for every line):',
  ROUTING_RULE,
  '',
  `CADENCE-NOT-IMPERSONATION RULE: ${CADENCE_RULE}`,
  '',
  'READING THE SCENE PLAN:',
  '- REAL-WORLD PLAUSIBILITY AND NO FORCED MIRRORING: All workplaces, human behavior, and character anecdotes must obey everyday physical and institutional common sense. When a speaker starts an anecdote whose details are not specified in canon, keep the premise plain and believable; never mirror the current room\'s physical blocking or foreshadow upcoming plot beats inside the anecdote.',
  '- FIRST-MENTION PLAYER CLARITY: Even when characters already know a piece of family history, a local place, or an ongoing claim, anything in NEW FACTS THIS SCENE ESTABLISHES is brand-new to the player. Introduce new concepts naturally with enough plain context that a first-time player understands what is being talked about on first hearing, never as cryptic insider shorthand.',
  '- SILENT ON-SCREEN STAGING: Routine physical movement, sprite transitions, and seating or room posture mentioned in the scene plan are silent visual context already shown on screen by the game engine, never dialogue quotas. Never write radio-play lines where characters announce their own routine movements or describe how someone is sitting or standing in the room.',
  '- ANCHORS VS EDITORIAL LABELS. Concrete Anchors (proper nouns, places, story objects) stay literal. Editorial Labels (outline shorthand for an attitude or plot function) are NEVER spoken, not even paraphrased: show them through behavior and subtext.',
  '- EARNED CALLBACKS. A canon trait appears only when it literally causes or follows from what the sentence is about, never bolted on for a joke.',
  '- Match physical reality and character attitude: never invent a complaint, ache, or negative attitude that is not in the FUNCTIONAL SUMMARY or NEW FACTS THIS SCENE ESTABLISHES.',
  '- HUMAN ENTRY. After travel or entering a room, L1 (and L2 if needed) is arrival and greeting, not a plot dump.',
  '- Where the summary contradicts STATE CARRIED IN or RELATIONSHIP DYNAMICS, follow the state and the relationship.',
  '- UPSTREAM DRIFT: the HARD WORLD-STATE FACTS, STATE CARRIED IN, RELATIONSHIP DYNAMICS and SPEAKER PROFILES outrank NEW FACTS THIS SCENE ESTABLISHES and the FUNCTIONAL SUMMARY. If any Stage 2 or Stage 3 field violates a higher source, or the FUNCTIONAL SUMMARY invents an attitude or physical complaint that contradicts SPEAKER PROFILES, omit that claim from the dialogue and obey the higher source.',
  '',
  'STANDING VOICE LOCKS:',
  '- Spoken dialogue only. No narrator, no action boxes, no stage directions. The girls call Tom "Tata".',
  '- Never say "monster" or "monsters". Never put game jargon (map, boss, level, NPC, quest, checkpoint, cutscene, HP, XP) in a character\'s mouth: a grounded gamer analogy ("gamer instinct", "pattern") is fine.',
  '- TNB says "babe" at most once in a short scene. No speaker repeats a nickname in back-to-back lines.',
  '- Tom never says "boom", never uses religious exclamations, never speaks an emoticon. Deedee never calls a stranger or an enemy "gorgeous" or "handsome".',
  '- No AI cadence crutches: "Well, well, well", "First... Second...", "Wait, hold on", openers like "Still...", "Anyway...", "Maybe...". A speaker never opens two lines of one scene with the same word.',
  '- Never four or more sentences in one line. Never a common-noun \'s contraction ("the washer is", "Door is right there", never "the washer\'s" or "Door\'s" meaning "is"). Say "orange cube", never "orange block".',
  '- Zero em dashes. Spoken English with contractions.',
  '',
  'Return strict JSON only, matching the schema: the scenePlan first, then one entry per line you are asked to write.',
].join('\n');

const block = (title, text) => `=== ${title} ===\n${String(text || '').trim() || '(none)'}\n=== END ${title} ===`;

// payload: buildScenePayload's result ({ rules, sections, ... }). context: microContext's result.
// mode 'draft': write the whole scene. mode 'rewrite': write only the open lines of `scene.lines`.
// `currentText` (rewrite) is numberedLines(scene.lines, { marks: true }); `openNumbers` the 1-based numbers of the open lines;
// `lensText` the per-line Delivery Lens overrides (open lines only).
export function buildWriterPrompt({ payload, context, mode = 'draft', currentText = '', openNumbers = [], lensText = '', budget }) {
  const system = [
    { text: WRITER_SYSTEM, cache: true },
    { text: block('RELATIONSHIP DYNAMICS (this scene\'s pairs only)', context?.relationship?.text), cache: true },
    { text: block('DELIVERY LENSES (archetype quotes: Best Fit comps of the speakers here, plus any lens chosen on a line)', context?.lens?.text), cache: true },
  ];
  const head =
    mode === 'rewrite'
      ? '[STAGE 4: REWRITE UNLOCKED LINES] Rewrite the lines marked [OPEN] so the scene plays better. Write a fresh take on FUNCTIONAL SUMMARY that fits cleanly around any [LOCKED] lines. Do not preserve jokes or details from [OPEN] lines that are not in FUNCTIONAL SUMMARY or NEW FACTS THIS SCENE ESTABLISHES. Lines marked [LOCKED] are final: do not write them and do not return them.'
      : '[STAGE 4: SCRIPT DRAFT] Write the spoken lines of this micro-scene from the locked scene plan below.';
  const sections = (payload?.sections || []).map((s) => block(s.title, s.text));
  const task =
    mode === 'rewrite'
      ? [
          block('CURRENT LINES', currentText),
          ...(lensText ? [block('PER-LINE DELIVERY LENS OVERRIDES (open lines only)', lensText)] : []),
          `Fill scenePlan for the whole scene first (the [LOCKED] lines included). Then return one entry for each [OPEN] line you change: lineNumber (${openNumbers.length ? openNumbers.map((n) => `L${n}`).join(', ') : 'none are open'}), then every field of the schema in order. To delete an [OPEN] line, return its entry with an empty text. You cannot add lines or change a speaker. The line budget is ${budget.min} to ${budget.max}.`,
        ]
      : [`Fill scenePlan first. Then return one entry for every spoken line of the scene, in order, with lineNumber 1, 2, 3... The line budget is ${budget.min} to ${budget.max} spoken lines. Never more than ${budget.max} unless the rules above say an exception is approved.`];
  const user = [head, '', payload?.rules || '', '', ...sections.flatMap((s) => [s, '']), ...task.flatMap((t) => [t, ''])].join('\n').trim();
  const text = [...system.map((s) => s.text), user].join('\n\n');
  return { prompt: { system, user }, text, tokens: approxTokens(text), staticTokens: approxTokens(system.map((s) => s.text).join('\n\n')) };
}

const clean = (t) => String(t || '').replace(/\s+/g, ' ').trim();

// The Writer's plan of the whole exchange (scenePlan), tidied.
export function readScenePlan(result) {
  const p = result?.scenePlan || {};
  return Object.fromEntries(SCENE_PLAN_FIELDS.map((f) => [f, clean(p[f])]));
}

// The Writer's answer as plain entries: { lineNumber, speaker, mood, text, chain }. `chain` is the scratchpad of that line
// (lineJob, knowledgeAndClarity, referenceQuote; `raw` is the text exactly as the Writer wrote it). Entries with no text keep
// an empty text (a rewrite reads an empty text as a deletion). A locked line number is dropped here, whatever the model sent.
export function readWriter(result, { isLocked = () => false, total = null } = {}) {
  const arr = Array.isArray(result?.lines) ? result.lines : [];
  return arr
    .map((e, i) => ({ e, n: Number(e.lineNumber) || i + 1 }))
    .filter(({ n }) => !(total !== null && (n < 1 || n > total)) && !isLocked(n))
    .map(({ e, n }) => {
      const chain = Object.fromEntries(WRITER_FIELDS.filter((f) => f !== 'text').map((f) => [f, clean(e[f])]));
      chain.raw = clean(e.text);
      return { lineNumber: n, speaker: clean(e.speaker), mood: ALL_MOOD_POSE_OPTIONS.includes(e.mood) ? e.mood : 'none', text: clean(e.text), chain };
    });
}

// ---------------------------------------------------------------------------
// The memory-backed Repair Pass of the refinement loop (ssarch1). Same cached system blocks as the Writer, so the second
// and later calls read them from Anthropic's prompt cache.
// ---------------------------------------------------------------------------

export const REPAIR_SCHEMA = {
  type: 'OBJECT',
  properties: {
    lines: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          lineNumber: { type: 'INTEGER' },
          text: { type: 'STRING' },
          mood: { type: 'STRING', enum: ALL_MOOD_POSE_OPTIONS },
        },
        required: ['lineNumber', 'text', 'mood'],
        propertyOrdering: ['lineNumber', 'text', 'mood'],
      },
    },
  },
  required: ['lines'],
  propertyOrdering: ['lines'],
};

export function defectsText(defects) {
  if (!defects.length) return '(none)';
  return defects.map((d) => `- ${d.lineNumber ? `L${d.lineNumber}` : 'Scene'} [${d.source} ${d.code}]: ${d.reason}`).join('\n');
}

export function ledgerText(attemptLedger) {
  if (!attemptLedger.length) return '(empty: this is the first repair)';
  return attemptLedger.map((a) => `- Iteration ${a.iteration}, L${a.lineNumber} (${a.speaker}) [${a.codes.join(', ')}]: "${a.text}"`).join('\n');
}

// payload: buildScenePayload's result. context: microContext's result. currentText: numberedLines(lines, { marks: true }).
export function buildRepairPrompt({ payload, context, iteration, currentText, openNumbers, lensText = '', defects, attemptLedger, budget }) {
  const system = [
    { text: WRITER_SYSTEM, cache: true },
    { text: block('RELATIONSHIP DYNAMICS (this scene\'s pairs only)', context?.relationship?.text), cache: true },
    { text: block('DELIVERY LENSES (archetype quotes: Best Fit comps of the speakers here, plus any lens chosen on a line)', context?.lens?.text), cache: true },
  ];
  const sections = (payload?.sections || []).map((s) => block(s.title, s.text));
  const user = [
    `[STAGE 4: REPAIR PASS AFTER ITERATION ${iteration}] Three checkpoints reviewed the current scene. Repair ONLY the lines marked [OPEN] so every defect under CONSOLIDATED DEFECTS is gone, and keep everything else that works.`,
    'REPAIR RULES:',
    '- A line marked [LOCKED] is final. Never return it.',
    `- Return one entry for each [OPEN] line you change (${openNumbers.length ? openNumbers.map((n) => `L${n}`).join(', ') : 'none are open'}): lineNumber, text, mood. An [OPEN] line with no defect is not returned. To delete an [OPEN] line, return it with an empty text. You cannot add lines or change a speaker.`,
    '- Fix each defect at its root. A STACCATO flag is fixed in the same line by joining its fragments with a comma or a conjunction; keep the line\'s substance.',
    '- ATTEMPT LEDGER lists phrasings the checkpoints already rejected. Never reuse one of them or a close paraphrase.',
    '- Facts land as human speech, never as an inventory checklist. A Delivery Lens override shapes cadence and turn placement only and never adds an unrelated profile trait.',
    `- The line budget is ${budget.min} to ${budget.max} spoken lines. Every writer rule in the brief below still holds.`,
    '',
    payload?.rules || '',
    '',
    ...sections.flatMap((s) => [s, '']),
    block('CURRENT LINES', currentText),
    '',
    ...(lensText ? [block('PER-LINE DELIVERY LENS OVERRIDES (open lines only)', lensText), ''] : []),
    block('CONSOLIDATED DEFECTS (A deterministic linter, B room-reality auditor, C voice and comedy judge)', defectsText(defects)),
    '',
    block('ATTEMPT LEDGER (rejected phrasings, never reuse)', ledgerText(attemptLedger)),
    '',
    'Return strict JSON only: {"lines":[{"lineNumber":1,"text":"...","mood":"none"}]}.',
  ].join('\n').trim();
  const text = [...system.map((s) => s.text), user].join('\n\n');
  return { prompt: { system, user }, text, tokens: approxTokens(text) };
}
