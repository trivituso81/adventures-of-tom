// Steps 2 of the Stage 4 pipeline: the 10-step structured Writer pass (AI Call #1). The schema, the static system block, the
// per-scene user block and the reading of the answer. Pure functions (no React, no network). Orchestration is in runners.js.
//
// For EVERY UNLOCKED LINE the model fills these fields in this exact order before it writes the final dialogue. A locked line
// is not asked for at all (it costs no tokens and cannot be altered).

import { ALL_MOOD_POSE_OPTIONS, MAX_LINE_CHARS } from './constants.js';
import { ROUTING_RULE, CADENCE_RULE } from './lens.js';
import { approxTokens } from './util.js';

// The nine fields in sequence, then the mood. Together with the speaker they are the ten steps of one line.
export const WRITER_FIELDS = ['beat', 'prevRead', 'knowledgeState', 'sceneGoalStep', 'relationshipFraming', 'concreteDetails', 'genericLine', 'referenceQuote', 'text'];
export const WRITER_ORDER = ['lineNumber', 'speaker', ...WRITER_FIELDS, 'mood'];

export const WRITER_SCHEMA = {
  type: 'OBJECT',
  properties: {
    lines: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          lineNumber: { type: 'INTEGER' },
          speaker: { type: 'STRING' },
          beat: { type: 'STRING' },
          prevRead: { type: 'STRING' },
          knowledgeState: { type: 'STRING' },
          sceneGoalStep: { type: 'STRING' },
          relationshipFraming: { type: 'STRING' },
          concreteDetails: { type: 'STRING' },
          genericLine: { type: 'STRING' },
          referenceQuote: { type: 'STRING' },
          text: { type: 'STRING' },
          mood: { type: 'STRING', enum: ALL_MOOD_POSE_OPTIONS },
        },
        required: WRITER_ORDER,
        propertyOrdering: WRITER_ORDER,
      },
    },
  },
  required: ['lines'],
  propertyOrdering: ['lines'],
};

// Static for every scene (cached on Anthropic): the protocol, the two delivery rules and the standing voice locks.
export const WRITER_SYSTEM = [
  'You are the dialogue writer of the family comedy JRPG "The Adventures of Tom". You write the spoken lines of ONE video-game micro-scene from a locked scene plan. You work line by line, and for every line you are asked for you fill the fields of the JSON schema IN THE ORDER GIVEN, thinking before you write the dialogue.',
  '',
  'THE FIELDS OF EACH LINE, IN ORDER:',
  '1. beat: the ONE specific beat from the scene plan that this line owns. Never cram a joke, a recap and a plot pivot into one line.',
  '2. prevRead: what the previous speaker just said or did, how they are feeling, and what they are communicating. (For the first line of the scene, what the player just walked into.)',
  '3. knowledgeState: what this speaker already knows and does not know up to this moment, anchored to STATE CARRIED IN and the ALREADY KNOWN FACTS.',
  '4. sceneGoalStep: how this line advances the scene one step toward the functional summary.',
  '5. relationshipFraming: how the pair\'s entry in RELATIONSHIP DYNAMICS governs this line. When teasing or reacting, play off the OTHER character\'s personality and world. Never force the speaker\'s own hobby onto someone else\'s mood.',
  '6. concreteDetails: the specific physical canon events and objects to mention instead of abstract labels (mud blobs stealing Mom\'s muffins, Dad\'s giant pond fish, a dragonfly in an orange cube), never "monsters" or "trouble".',
  '7. genericLine: a plain, zero-comedy sentence that accurately satisfies fields 1 to 6. Before writing it, VERIFY OBJECT PHYSICS & ATTITUDE POLARITY (the rule under READING THE SCENE PLAN): no verb or complaint that the named object cannot physically cause, and no attitude the speaker does not hold toward their own routine or upgrade.',
  '8. referenceQuote: a real quote from the assigned archetype in DELIVERY LENSES (the line\'s own lens if it has one, otherwise a Best Fit comp of that speaker) that matches the emotion of genericLine. Never pick a quote that breaks the speaker\'s hard voice locks.',
  `9. text: the final spoken line (${MAX_LINE_CHARS} characters or fewer) rewriting genericLine by mimicking the sentence architecture, pacing and turn of referenceQuote under the Cadence-Not-Impersonation Rule. One hundred percent this world\'s vocabulary and canon, zero borrowed catchphrases, zero choppy staccato fragments, zero AI cadence crutches.`,
  '10. mood: the line\'s emotion, one of the allowed values (use "none" when it is neutral).',
  '',
  'DELIVERY ROUTING (sentiment to comp, automatic default for every line):',
  ROUTING_RULE,
  '',
  `CADENCE-NOT-IMPERSONATION RULE: ${CADENCE_RULE}`,
  '',
  'READING THE SCENE PLAN:',
  '- ANCHORS VS EDITORIAL LABELS. Concrete Anchors (proper nouns, places, story objects: Griffith Park, Rose\'s coin, the frozen dragonfly) stay literal. Editorial Labels (outline shorthand for an attitude or plot function: "supports him", "dismisses it as an East Coast fluke") are NEVER spoken, not even paraphrased: show them through behavior and subtext.',
  '- EARNED CALLBACKS, PHYSICAL REALITY & ATTITUDE POLARITY. A canon trait (skincare, sourdough, Delta, pottery) only when it literally causes or follows from what the sentence is about. Never bolted on for a joke.',
  '- VERIFY OBJECT PHYSICS & ATTITUDE POLARITY BEFORE LINKING. Never attach a generic cliché to a canon detail that physically contradicts it (e.g., a lie-flat bed keeps legs horizontal, never folded or cramped; iced coffee never steams). Respect the speaker\'s attitude polarity toward their own rituals and upgrades: if a character prizes an upgrade or routine (Tom\'s lie-flat seat 1A, skincare, sourdough), they treat it as working right, never as a miserable chore to complain about.',
  '- HUMAN ENTRY. After travel or entering a room, L1 (and L2 if needed) is arrival and greeting, not a plot dump.',
  '- Where the summary contradicts STATE CARRIED IN or RELATIONSHIP DYNAMICS, follow the state and the relationship.',
  '- UPSTREAM DRIFT: if the FUNCTIONAL SUMMARY invents an attitude or physical complaint (for example "tired from his flight") that contradicts SPEAKER PROFILES (Attitude polarity, object physics) or is absent from the SINGLE BEAT, obey the SINGLE BEAT and SPEAKER PROFILES over the summary (the Critic flags the Stage 3 drift in summaryConflict).',
  '',
  'STANDING VOICE LOCKS:',
  '- Spoken dialogue only. No narrator, no action boxes, no stage directions. Nara never speaks.',
  '- Never say "monster" or "monsters". Never put game jargon (map, boss, level, NPC, quest, checkpoint, cutscene, HP, XP) in a character\'s mouth: a grounded gamer analogy ("gamer instinct", "pattern") is fine.',
  '- TNB never uses "!" or ALL-CAPS words, and says "babe" at most once in a short scene. No speaker repeats a nickname in back-to-back lines.',
  '- Tom never says "boom", never uses religious exclamations, never speaks an emoticon. Deedee never calls a stranger or an enemy "gorgeous" or "handsome".',
  '- No AI cadence crutches: "Well, well, well", "First... Second...", "Wait, hold on", openers like "Still...", "Anyway...", "Maybe...". A speaker never opens two lines of one scene with the same word.',
  '- Never four or more sentences in one line. One natural thought per line. Never a common-noun \'s contraction ("the washer is", "Door is right there", never "the washer\'s" or "Door\'s" meaning "is"). Say "orange cube", never "orange block".',
  '- Zero em dashes. Spoken English with contractions.',
  '',
  'Return strict JSON only, matching the schema, with one entry per line you are asked to write.',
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
      ? '[STAGE 4: REWRITE UNLOCKED LINES] Rewrite the lines marked [OPEN] so the scene plays better. Fresh wording, same job. Lines marked [LOCKED] are final: do not write them, do not return them, and make the open lines fit around them.'
      : '[STAGE 4: SCRIPT DRAFT] Write the spoken lines of this micro-scene from the locked scene plan below.';
  const sections = (payload?.sections || []).map((s) => block(s.title, s.text));
  const task =
    mode === 'rewrite'
      ? [
          block('CURRENT LINES', currentText),
          ...(lensText ? [block('PER-LINE DELIVERY LENS OVERRIDES (open lines only)', lensText)] : []),
          `Return one entry for each [OPEN] line you change: lineNumber (${openNumbers.length ? openNumbers.map((n) => `L${n}`).join(', ') : 'none are open'}), then every field of the schema in order. To delete an [OPEN] line, return its entry with an empty text. You cannot add lines or change a speaker. The line budget is ${budget.min} to ${budget.max}.`,
        ]
      : [`Return one entry for every spoken line of the scene, in order, with lineNumber 1, 2, 3... The line budget is ${budget.min} to ${budget.max} spoken lines. Never more than ${budget.max} unless the rules above say an exception is approved.`];
  const user = [head, '', payload?.rules || '', '', ...sections.flatMap((s) => [s, '']), ...task.flatMap((t) => [t, ''])].join('\n').trim();
  const text = [...system.map((s) => s.text), user].join('\n\n');
  return { prompt: { system, user }, text, tokens: approxTokens(text), staticTokens: approxTokens(system.map((s) => s.text).join('\n\n')) };
}

const clean = (t) => String(t || '').replace(/\s+/g, ' ').trim();

// The Writer's answer as plain entries: { lineNumber, speaker, mood, text, chain }. `chain` is the scratchpad of that line
// (nine fields; `raw` is the text exactly as Call #1 wrote it, before any polish). Entries with no text keep an empty text (a
// rewrite reads an empty text as a deletion). A locked line number is dropped here, whatever the model sent.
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
