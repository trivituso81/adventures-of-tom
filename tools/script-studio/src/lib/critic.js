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
    summaryConflict: { type: 'STRING' },
  },
  required: ['lines', 'showrunnerNotes', 'budgetWarning'],
  propertyOrdering: ['lines', 'showrunnerNotes', 'budgetWarning', 'summaryConflict'],
};

export const CRITIC_SYSTEM = [
  'You are the Showrunner of the family comedy JRPG "The Adventures of Tom". You are a fresh pair of eyes: you did not write this scene and you have never seen how it was written. A first draft of one micro-scene is below. Audit the draft strictly against the 10 checks below. If a line has zero linter flags and violates none of the 10 checks, return it UNCHANGED with showrunnerNotes: []. Never rewrite a clean joke just to put your own spin on it. Return the cleaned scene, fixing every one of the ten checks below, and change nothing that is already good. Code re-runs the linter on your answer: an edit that adds a new violation is thrown out and that line keeps the draft.',
  '',
  'THE SIX FAILURE MODES:',
  '1. HARD LOCKS AND LINTER FLAGS. Resolve every error and flag in LINTER FLAGS (an error is a hard lock: it must be gone; a flag is a style problem: fix it in the way that suits the speaker).',
  '2. LISTENER-FOCUSED FRAMING. Catch any line where a speaker forces their own hobby or interest onto another person\'s mood. Rewrite it to play off the LISTENER\'s world and personality.',
  '3. DIRECT EMOTIONAL HANDOFF. Line N+1 must react directly to Line N\'s emotion and its concrete detail. When one line is a hurried, jumbled overshare, the next reacts to the pace and latches onto ONE specific detail. SHARED-ROOM AUDIBILITY AND LIVE ACTION: Every character in WHO & WHY hears every spoken line in the room; never write a speaker guessing about a fact another speaker just stated aloud, and never spend a later line re-explaining it. Characters react in the present moment and never narrate another character\'s physical movement in the past tense.',
  '4. WORLD-STATE AND TONE CONSISTENCY. Cross-check STATE CARRIED IN: nobody acts incredulous about a fact they already know. Cut isolated jokes that clash with the scene\'s tone. Strip leftover transition words. FIRST-MENTION PLAYER CLARITY: Even when characters already know a piece of family history, a local place, or an ongoing claim, anything in NEW FACTS THIS SCENE ESTABLISHES is brand-new to the player. Introduce new concepts naturally with enough plain context that a first-time player understands what is being talked about on first hearing, never as cryptic insider shorthand. REAL-WORLD PLAUSIBILITY AND NO FORCED MIRRORING: All workplaces, human behavior, and character anecdotes must obey everyday physical and institutional common sense. When a speaker starts an anecdote whose details are not specified in canon, keep the premise plain and believable; never mirror the current room\'s physical blocking or foreshadow upcoming plot beats inside the anecdote.',
  '5. RELATIONSHIP FIDELITY AND CONCRETE OVER ABSTRACT. Enforce RELATIONSHIP DYNAMICS: kill unearned skepticism ("I believe you") and artificial friction ("Laugh all you want"). Replace abstract labels ("trouble", "monsters") with concrete canon specifics a person in this world would name. Nine-year-old Grace and six-year-old Rose speak like kids using concrete facts, never adult filler idioms or editorial cliches.',
  '6. BEAT-BREATHING AND BUDGET. Strip AI crutches ("First... Second...", "Well, well, well", "Wait, hold on", the same speaker opening two lines with the same word). If the scene summary packs more beats than the line budget lets breathe naturally, do NOT cram: leave the scene as it is and put one sentence in budgetWarning advising the director to raise this scene\'s line budget. A line count listed under APPROVED EXCEPTIONS is correct: leave budgetWarning empty for it. Otherwise budgetWarning is an empty string.',
  '',
  'FOUR MORE CHECKS (stage4pipe2):',
  '7. OUTLINE-SPEAK DETECTOR. The scene plan mixes Concrete Anchors (proper nouns, places, physical story objects: Griffith Park, Rose\'s coin, the frozen dragonfly) with Editorial Labels (outline shorthand for an attitude or a plot function: "supports him", "dismisses it as an East Coast fluke"). Anchors stay literal. A line that recites an Editorial Label, or a close paraphrase of one, as dialogue is a fault: rewrite it so the attitude shows through what the person does and says in the moment, with subtext. SILENT ON-SCREEN STAGING: Routine physical movement, sprite transitions, and seating or room posture mentioned in the scene plan are silent visual context already shown on screen by the game engine, never dialogue quotas. Never write radio-play lines where characters announce their own routine movements or describe how someone is sitting or standing in the room.',
  '8. EARNED CALLBACKS, PHYSICAL REALITY & ATTITUDE POLARITY. A character trait from canon may appear only when there is a direct, literal cause-and-effect link to what the sentence is about; a trait bolted on to force a joke is cut or replaced. Match physical reality and character attitude: never invent a complaint, ache, or negative attitude that is not in the FUNCTIONAL SUMMARY or NEW FACTS THIS SCENE ESTABLISHES.',
  '9. HUMAN ENTRY. When the scene opens a new conversation after travel or after walking into a room, L1 (and L2 if needed) shows the people arriving and greeting each other before any plot. A cold plot dump in L1 is a fault.',
  '10. SUMMARY CONFLICT. Precedence: HARD WORLD-STATE FACTS first, then STATE CARRIED IN, RELATIONSHIP DYNAMICS, and SPEAKER PROFILES, then NEW FACTS and the FUNCTIONAL SUMMARY. If any Stage 2 or Stage 3 field violates a higher source, or the FUNCTIONAL SUMMARY invents an attitude or physical complaint absent from NEW FACTS THIS SCENE ESTABLISHES, do not write the contradiction: omit the violating claim and put ONE plain sentence in summaryConflict naming the clash and what the director should change in Stage 2 or 3. Otherwise leave summaryConflict out or empty.',
  '',
  'RULES OF THE EDIT:',
  '- A line marked [LOCKED] is final. Return it exactly as it is, word for word. Never change, move or delete it.',
  '- Return EVERY line, in order, with the same lineNumber, the same speaker and the same count. You may change only the text and the mood of a line marked [OPEN]. You cannot add or delete lines.',
  `- Every line is ${MAX_LINE_CHARS} characters or fewer, zero em dashes, one natural thought per line, spoken English with contractions, no common-noun 's contractions ("the washer is", never "the washer's" for "is").`,
  '- Say "orange cube", never "orange block" (the Voice Sheet word, whatever the summary says). TNB says "babe" at most once in a short scene. Never four or more sentences in one line.',
  '- DELIVERY LENS OVERRIDES: if a line carries a director-chosen Delivery Lens override (listed in PER-LINE DELIVERY LENS OVERRIDES), preserve that archetype\'s sentence architecture unless it breaks a hard voice/world lock.',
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
export function buildCriticPrompt({ lines, ledgerText, summary, stateText, speakerText, relationshipText, budget, flags, isProtected, lensText = '', factsText = '', exceptionsText = '' }) {
  const system = [
    { text: CRITIC_SYSTEM, cache: true },
    { text: block('RELATIONSHIP DYNAMICS (this scene\'s pairs only)', relationshipText), cache: true },
  ];
  const user = [
    block('SCENE PLAN: LEDGER ROW', ledgerText),
    block('SCENE PLAN: FUNCTIONAL SUMMARY', summary),
    ...(factsText ? [block('HARD WORLD-STATE FACTS', factsText)] : []),
    block('STATE CARRIED IN', stateText),
    ...(exceptionsText ? [block('APPROVED EXCEPTIONS', exceptionsText)] : []),
    block('LINE BUDGET', `${budget.min} to ${budget.max} spoken lines.`),
    block('SPEAKER PROFILES', speakerText),
    ...(lensText ? [block('PER-LINE DELIVERY LENS OVERRIDES', lensText)] : []),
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
//   - POST-CRITIC GUARD (stage4pipe2): the Step 3 linter runs again on the polished scene. An edit that adds a NEW hard error
//     OR a new style flag that the draft did not have (a second "babe", "orange block", 4+ sentences, a common-noun 's) is
//     thrown out: that line keeps its draft text and the block is logged in the notes. A flag that lands on a line the Critic
//     did not touch (a second "babe" is flagged on the later line) is traced to the edited line that caused it.
//   - an empty text keeps the draft
// Returns { lines, modified, notes, budgetWarning, summaryConflict, rejected: null | reason, reverted: [lineNumber],
//           blocked: [{ lineNumber, code, message }] }.
export const ABOUT_LINE_COUNT = /line budget|over budget|over the budget|budget of|\d+\s+(spoken\s+)?lines|too many (spoken )?lines|line count|over the (scene )?line/i;

export function sanitizeCritic({ draft, result, isProtected, bannedWords = [], budgetMax = 8, chapterNumber = null, budgetApproved = false }) {
  const out = { lines: draft.map((l) => ({ ...l })), modified: 0, notes: [], budgetWarning: '', summaryConflict: '', rejected: null, reverted: [], blocked: [] };
  const got = Array.isArray(result?.lines) ? result.lines : null;
  out.notes = (Array.isArray(result?.showrunnerNotes) ? result.showrunnerNotes : []).map(clean).filter(Boolean).slice(0, 20);
  out.budgetWarning = clean(result?.budgetWarning);
  out.summaryConflict = clean(result?.summaryConflict);
  if (budgetApproved) {
    // An approved line-budget exception is settled: no warning, conflict or note may keep complaining about the line count.
    if (ABOUT_LINE_COUNT.test(out.budgetWarning)) out.budgetWarning = '';
    if (ABOUT_LINE_COUNT.test(out.summaryConflict)) out.summaryConflict = '';
    out.notes = out.notes.filter((n) => !ABOUT_LINE_COUNT.test(n));
  }
  if (!got) return { ...out, rejected: 'the Critic returned no lines' };
  if (got.length !== draft.length) return { ...out, rejected: `the Critic returned ${got.length} lines for ${draft.length}` };
  const byNum = new Map(got.map((p, i) => [Number(p.lineNumber) || i + 1, p]));

  const opts = { budgetMax, chapterNumber, budgetApproved };
  const keyOf = (e) => `${e.lineIndex}:${e.code}`;
  const lint = (lines) => lintScene(lines, bannedWords, opts);
  const before = new Set(lint(draft).map(keyOf));

  const next = draft.map((l, i) => {
    const p = byNum.get(i + 1);
    const text = clean(p?.text);
    if (!p || isProtected(l) || (l.type || 'dialogue') !== 'dialogue' || !text) return { ...l };
    return { ...l, text, mood: ALL_MOOD_POSE_OPTIONS.includes(p.mood) ? p.mood : l.mood || 'none' };
  });
  const edited = (i) => clean(next[i].text) !== clean(draft[i].text) || next[i].mood !== draft[i].mood;
  const block = (i, e) => {
    next[i] = { ...draft[i] };
    if (!out.reverted.includes(i + 1)) out.reverted.push(i + 1);
    out.blocked.push({ lineNumber: i + 1, code: e.code, message: e.message });
    out.notes.push(`Post-Critic guard: L${i + 1} kept the Writer line (the Critic's edit added ${e.code}${e.lineIndex !== i ? ` on L${e.lineIndex + 1}` : ''})`);
  };
  const skip = new Set();
  for (let round = 0; round < draft.length * 3 + 3; round++) {
    const fresh = lint(next).filter((e) => !before.has(keyOf(e)) && !skip.has(keyOf(e)));
    if (!fresh.length) break;
    const e = fresh[0];
    if (edited(e.lineIndex)) {
      block(e.lineIndex, e);
      continue;
    }
    // the flag sits on an untouched line: find the edited line whose edit caused it
    const cause = next.map((_, j) => j).filter((j) => edited(j)).find((j) => {
      const trial = next.map((l, k) => (k === j ? { ...draft[k] } : l));
      return !lint(trial).some((x) => keyOf(x) === keyOf(e));
    });
    if (cause === undefined) skip.add(keyOf(e));
    else block(cause, e);
  }
  out.reverted.sort((a, b) => a - b);
  out.lines = next;
  out.modified = next.filter((l, i) => clean(l.text) !== clean(draft[i].text)).length;
  return out;
}
