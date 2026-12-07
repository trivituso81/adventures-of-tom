// Step 4 of the Stage 4 pipeline: the clean-room Showrunner Critic and Auto-Polish (AI Call #2).
//
// CLEAN ROOM: Call #2 is a fresh, stateless request. It is given ONLY the drafted lines, which of them are locked, the scene
// plan (ledger row and functional summary), State Carried In, the profiles of the speakers present, the pairwise
// relationship entry and the Step 3 flags. It is never given Call #1's scratchpad (beat, prevRead, knowledgeState,
// sceneGoalStep, relationshipFraming, concreteDetails, genericLine, referenceQuote), the lens quotes or the writer's rules, so
// it cannot grade the Writer's reasoning by the Writer's own story. Pure functions (no React, no network).

import { ALL_MOOD_POSE_OPTIONS, MAX_LINE_CHARS } from './constants.js';
import { lintScene } from './lint.js';

// Field names of Call #1's scratchpad. Listed here so a test can assert none of them reaches Call #2.
export const SCRATCHPAD_FIELDS = ['beat', 'prevRead', 'knowledgeState', 'sceneGoalStep', 'relationshipFraming', 'concreteDetails', 'genericLine', 'referenceQuote'];

export const CRITIC_SCHEMA = {
  type: 'OBJECT',
  properties: {
    lines: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          lineNumber: { type: 'INTEGER' },
          speaker: { type: 'STRING' },
          mood: { type: 'STRING', enum: ALL_MOOD_POSE_OPTIONS },
          text: { type: 'STRING' },
        },
        required: ['lineNumber', 'speaker', 'mood', 'text'],
        propertyOrdering: ['lineNumber', 'speaker', 'mood', 'text'],
      },
    },
    showrunnerNotes: { type: 'ARRAY', items: { type: 'STRING' } },
    budgetWarning: { type: 'STRING' },
  },
  required: ['lines', 'showrunnerNotes', 'budgetWarning'],
  propertyOrdering: ['lines', 'showrunnerNotes', 'budgetWarning'],
};

export const CRITIC_SYSTEM = [
  'You are the Showrunner of the family comedy JRPG "The Adventures of Tom". You are a fresh pair of eyes: you did not write this scene and you have never seen how it was written. A first draft of one micro-scene is below. ASSUME THE DRAFT HAS FLAWS. Return the cleaned scene, fixing every one of the six failure modes, and change nothing that is already good.',
  '',
  'THE SIX FAILURE MODES:',
  '1. HARD LOCKS AND LINTER FLAGS. Resolve every error and flag in LINTER FLAGS (an error is a hard lock: it must be gone; a flag is a style problem: fix it in the way that suits the speaker).',
  '2. LISTENER-FOCUSED FRAMING. Catch any line where a speaker forces their own hobby or interest onto another person\'s mood. Rewrite it to play off the LISTENER\'s world and personality.',
  '3. DIRECT EMOTIONAL HANDOFF. Line N+1 must react directly to Line N\'s emotion and its concrete detail. When one line is a hurried, jumbled overshare, the next reacts to the pace and latches onto ONE specific detail.',
  '4. WORLD-STATE AND TONE CONSISTENCY. Cross-check STATE CARRIED IN: nobody acts incredulous about a fact they already know. Cut isolated jokes that clash with the scene\'s tone. Strip leftover transition words.',
  '5. RELATIONSHIP FIDELITY AND CONCRETE OVER ABSTRACT. Enforce RELATIONSHIP DYNAMICS: kill unearned skepticism ("I believe you") and artificial friction ("Laugh all you want"). Replace abstract labels ("trouble", "monsters") with concrete canon specifics a person in this world would name.',
  '6. BEAT-BREATHING AND BUDGET. Strip AI crutches ("First... Second...", "Well, well, well", "Wait, hold on", the same speaker opening two lines with the same word). If the scene summary packs more beats than the line budget lets breathe naturally, do NOT cram: leave the scene as it is and put one sentence in budgetWarning advising the director to raise this scene\'s line budget. Otherwise budgetWarning is an empty string.',
  '',
  'RULES OF THE EDIT:',
  '- A line marked [LOCKED] is final. Return it exactly as it is, word for word. Never change, move or delete it.',
  '- Return EVERY line, in order, with the same lineNumber, the same speaker and the same count. You may change only the text and the mood of a line marked [OPEN]. You cannot add or delete lines.',
  `- Every line is ${MAX_LINE_CHARS} characters or fewer, zero em dashes, one natural thought per line, spoken English with contractions, no common-noun 's contractions ("the washer is", never "the washer's" for "is").`,
  '- TNB never uses "!" or ALL-CAPS words. Nara never speaks. Never "monster" or "monsters". Never put game jargon (map, boss, level, NPC, quest, checkpoint, cutscene, HP, XP) in a character\'s mouth.',
  '- Keep each speaker\'s own voice from SPEAKER PROFILES. Do not flatten everyone into one voice, and do not add jokes: fix, do not decorate.',
  '- showrunnerNotes: one short bullet (under 120 characters) per fix you actually made, naming the line, for example "L3: reacted to the muffin detail instead of the hobby". An empty array when you changed nothing.',
  '- Return strict JSON only.',
].join('\n');

const block = (title, text) => `=== ${title} ===\n${String(text || '').trim() || '(none)'}\n=== END ${title} ===`;

// Lines as the Critic reads them: numbered, with the lock mark, never any scratchpad field.
export function criticLinesText(lines, isProtected) {
  return (lines || [])
    .map((l, i) => {
      const mood = l.mood && l.mood !== 'none' ? ` (${l.mood})` : '';
      return `L${i + 1} [${isProtected(l) ? 'LOCKED' : 'OPEN'}] ${l.speaker}${mood}: ${l.text}`;
    })
    .join('\n');
}

export function flagsText(flags) {
  if (!flags || !flags.length) return '(none: the linter found nothing)';
  return flags.map((f) => `- L${f.lineNumber} ${f.speaker ? `(${f.speaker}) ` : ''}${f.severity === 'error' ? 'ERROR' : 'FLAG'} ${f.code}: ${f.message}`).join('\n');
}

// scene: the scene with the drafted `lines` (plain objects). parts: { ledgerText, summary, stateText, speakerText,
// relationshipText, budget:{min,max}, flags, isProtected }.
// Returns { prompt: { system, user }, text, tokens } where text is the whole request as one string (what Inspect Payload shows).
export function buildCriticPrompt({ lines, ledgerText, summary, stateText, speakerText, relationshipText, budget, flags, isProtected }) {
  const system = [
    { text: CRITIC_SYSTEM, cache: true },
    { text: block('RELATIONSHIP DYNAMICS (this scene\'s pairs only)', relationshipText), cache: true },
  ];
  const user = [
    block('SCENE PLAN: LEDGER ROW', ledgerText),
    block('SCENE PLAN: FUNCTIONAL SUMMARY', summary),
    block('STATE CARRIED IN', stateText),
    block('LINE BUDGET', `${budget.min} to ${budget.max} spoken lines.`),
    block('SPEAKER PROFILES', speakerText),
    block('LINTER FLAGS (Step 3, deterministic)', flagsText(flags)),
    block('THE DRAFT', criticLinesText(lines, isProtected)),
    'Return the cleaned scene now.',
  ].join('\n\n');
  const text = [...system.map((s) => s.text), user].join('\n\n');
  return { prompt: { system, user }, text };
}

const clean = (t) => String(t || '').replace(/\s+/g, ' ').trim();

// Reads the Critic's answer against the draft and enforces the rules in code, whatever the model said:
//   - the answer must have the same number of lines, or nothing is taken (the draft stands)
//   - a locked line, a speaker and a line's type are never changed
//   - a polished line that would add a NEW hard error (over 115, em dash, ...) is dropped: that line keeps its draft text
//   - an empty text keeps the draft
// Returns { lines, modified, notes, budgetWarning, rejected: null | reason, reverted: [lineNumber] }.
export function sanitizeCritic({ draft, result, isProtected, bannedWords = [], budgetMax = 8, chapterNumber = null }) {
  const out = { lines: draft.map((l) => ({ ...l })), modified: 0, notes: [], budgetWarning: '', rejected: null, reverted: [] };
  const got = Array.isArray(result?.lines) ? result.lines : null;
  out.notes = (Array.isArray(result?.showrunnerNotes) ? result.showrunnerNotes : []).map(clean).filter(Boolean).slice(0, 20);
  out.budgetWarning = clean(result?.budgetWarning);
  if (!got) return { ...out, rejected: 'the Critic returned no lines' };
  if (got.length !== draft.length) return { ...out, rejected: `the Critic returned ${got.length} lines for ${draft.length}` };
  const byNum = new Map(got.map((p, i) => [Number(p.lineNumber) || i + 1, p]));

  const opts = { budgetMax, chapterNumber };
  const hard = (lines) => lintScene(lines, bannedWords, opts).filter((e) => !e.soft);
  const before = new Set(hard(draft).map((e) => `${e.lineIndex}:${e.code}`));

  const next = draft.map((l, i) => {
    const p = byNum.get(i + 1);
    const text = clean(p?.text);
    if (!p || isProtected(l) || (l.type || 'dialogue') !== 'dialogue' || !text) return { ...l };
    return { ...l, text, mood: ALL_MOOD_POSE_OPTIONS.includes(p.mood) ? p.mood : l.mood || 'none' };
  });
  // a new hard error on one line puts that line back (its speaker and neighbours are checked in the context of the whole scene)
  for (const e of hard(next)) {
    if (before.has(`${e.lineIndex}:${e.code}`)) continue;
    if (!out.reverted.includes(e.lineIndex + 1)) {
      out.reverted.push(e.lineIndex + 1);
      next[e.lineIndex] = { ...draft[e.lineIndex] };
    }
  }
  out.lines = next;
  out.modified = next.filter((l, i) => clean(l.text) !== clean(draft[i].text)).length;
  return out;
}
