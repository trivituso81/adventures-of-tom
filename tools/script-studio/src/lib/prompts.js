// Every prompt the pipeline sends, and the Stage 4 micro-context payload. Pure functions (no React, no network).
//
// What each stage is allowed to see:
//   1 Story Break      Prior Chapter Ending State + Chapter Arc Goal + Hard World-State Facts
//   2 Step Outline     locked Beat Cards + the playable map list + Hard World-State Facts
//   3 Functional Pass  the locked Scene Ledger
//   4 Script Draft     ONE scene's ledger row and summary, the previous scene's last 2 spoken lines, the profiles of the
//                      speakers in that scene (plus the global comedy dials), and Hard World-State Facts. Never the whole Vault.
//   5B Logic Audit     the scene's ledger row, its drafted lines and Hard World-State Facts
//   5C Punch-Up        the drafted lines and the comedy-bible profiles of the speakers present

import {
  ALL_MOOD_POSE_OPTIONS,
  BUDGETS,
  DEFAULT_DIALS,
  DEPRECATED_TERMS,
  AI_COMEDY_CLICHES,
  MAX_LINE_CHARS,
  PAYLOAD_TOKEN_TARGET,
  BEAT_HEADER_WORDS,
  BEAT_BULLETS_MAX,
  BEAT_BULLET_WORDS,
  RECRUITABLE,
  ZONES,
} from './constants.js';
import { approxTokens } from './util.js';
import { worldFacts, comedyProfile, canonProfile, storySafe, globalComedyNotes, pairNotes, stripHouseNumber } from './vault.js';
import { ROUTING_RULE, CADENCE_RULE, lensOverrides, buildLensText } from './lens.js';
import { buildDirectionText, directionActive, DIRECTION_PRESETS, CHARACTER_FILTER_RULE } from './direction.js';
import { ledgerOf, budgetOf, roomLabel, speakersOf, beatBullets, beatJoins, isProtectedLine, hasEx } from './pipeline.js';
import { stripCooled } from './context.js';

const GAME = 'the family comedy JRPG "The Adventures of Tom"';
const EMOTIONS = ALL_MOOD_POSE_OPTIONS.filter((x) => x !== 'none');

const block = (title, text) => `=== ${title} ===\n${String(text || '').trim() || '(none)'}\n=== END ${title} ===`;

function clipTail(text, max, note) {
  const t = String(text || '').trim();
  if (t.length <= max) return t;
  const cut = t.slice(t.length - max);
  const at = cut.indexOf('\n');
  return `${note}\n${at >= 0 ? cut.slice(at + 1) : cut}`;
}

function clipHead(text, max) {
  const t = String(text || '').trim();
  if (t.length <= max) return t;
  const cut = t.slice(0, max);
  const at = Math.max(cut.lastIndexOf('\n'), cut.lastIndexOf('. '));
  return `${cut.slice(0, at > max * 0.6 ? at + 1 : max).trim()} [trimmed]`;
}

export function formatPrior(prior) {
  return [
    `TOM'S ENDING LOCATION: ${prior?.location?.trim() || '(not stated)'}`,
    `DESTINATION OR HOOK TEXTED TO TOM: ${prior?.hook?.trim() || '(none)'}`,
    `ACTIVE PARTY MEMBERS: ${prior?.party?.trim() || '(not stated)'}`,
    `ALREADY-REVEALED FACTS:\n${prior?.known?.trim() || '(none)'}`,
  ].join('\n');
}

export function formatState(label, st) {
  return [
    `${label}:`,
    `  CURRENT LOCATION: ${st?.location || '(not set)'}`,
    `  ACTIVE PARTY: ${(st?.party || []).join(', ') || '(not set)'}`,
    `  ALREADY KNOWN FACTS:${(st?.known || []).length ? `\n${st.known.map((k) => `    - ${k}`).join('\n')}` : ' (none yet)'}`,
  ].join('\n');
}

// The State Carried In block of one scene (also sent on its own to the Stage 4 Critic).
export function formatStateIn(state, { knownMax = 1800 } = {}) {
  const stIn = state?.in ? { ...state.in } : null;
  if (!stIn) return [];
  const known = stIn.known.map((k) => `    - ${k}`).join('\n');
  return [
    'STATE CARRIED IN:',
    `  CURRENT LOCATION: ${stIn.location || '(not set)'}`,
    `  ACTIVE PARTY: ${stIn.party.join(', ') || '(not set)'}`,
    `  ALREADY KNOWN FACTS:${known ? `\n${clipTail(known, knownMax, '    (earlier facts trimmed)')}` : ' (none yet)'}`,
  ];
}

// Stage 4 reads the spoken-only FUNCTIONAL SUMMARY, so its ledger row leaves out the raw SINGLE BEAT once a summary exists.
export function formatLedgerRow(scene, state, { knownMax = 1800, stage4 = false } = {}) {
  const l = ledgerOf(scene);
  const b = budgetOf(scene);
  const lines = [
    `SCENE: ${scene.sceneId} | ${scene.title || '(untitled)'}`,
    `MAP ROOM: ${roomLabel(scene) || '(not set)'}`,
    `WHO & WHY:\n${l.who.length ? l.who.map((w) => `  - ${w.name}: ${w.why || '(no reason given)'}`).join('\n') : '  (nobody listed)'}`,
    ...(stage4 && scene.summary ? [] : [`SINGLE BEAT: ${l.singleBeat || '(not set)'}`]),
    `JOIN: ${l.joins.join(', ') || 'None'}`,
    `LINE BUDGET: ${b.min} to ${b.max} spoken lines`,
    `WAYFINDING: ${l.wayfinding || '(not set)'}`,
    ...formatStateIn(state, { knownMax }),
  ];
  if (l.newFacts.length) lines.push(`NEW FACTS THIS SCENE ESTABLISHES:\n${l.newFacts.map((f) => `  - ${f}`).join('\n')}`);
  return lines.join('\n');
}

export function numberedLines(lines, { marks = false } = {}) {
  return (lines || [])
    .map((l, i) => {
      const mood = l.mood && l.mood !== 'none' ? ` (${l.mood})` : '';
      const mark = marks ? (isProtectedLine(l) ? (l.locked ? ' [LOCKED]' : ' [LOCKED: APPROVED EXCEPTION]') : ' [OPEN]') : '';
      const kind = (l.type || 'dialogue') === 'dialogue' ? '' : ` [${l.type}]`;
      return `L${i + 1}${mark}${kind} ${l.speaker}${mood}: ${l.text}`;
    })
    .join('\n');
}

// ---------------------------------------------------------------------------
// Stage 1: Story Break
// ---------------------------------------------------------------------------

export const BEATS_SCHEMA = {
  type: 'OBJECT',
  properties: {
    beats: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          header: { type: 'STRING' },
          bullets: { type: 'ARRAY', items: { type: 'STRING' } },
          joins: { type: 'ARRAY', items: { type: 'STRING' } },
        },
        required: ['header', 'bullets', 'joins'],
      },
    },
  },
  required: ['beats'],
};

// Stage 1 from a Stage 0 spine (ssarch1): one card per slot, 1 to 1, in slot order. The slot's zone, Map Room, budget and
// joins are copied onto the card in code; the model writes only the header and the bullets.
export const SPINE_BEATS_SCHEMA = {
  type: 'OBJECT',
  properties: {
    beats: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: { slotNumber: { type: 'INTEGER' }, header: { type: 'STRING' }, bullets: { type: 'ARRAY', items: { type: 'STRING' } } },
        required: ['slotNumber', 'header', 'bullets'],
      },
    },
  },
  required: ['beats'],
};

export function formatSlot(slot) {
  const zone = ZONES.find((z) => z.n === Number(slot.zone));
  return [
    `SLOT ${slot.slotNumber} | Zone ${slot.zone}${zone ? `: ${zone.label}` : ''} | MAP ROOM: ${slot.mapId || '(not set)'} | BUDGET: ${BUDGETS[slot.targetBudget]?.label || '2 to 4'} lines`,
    `   ROLE: ${slot.beatRole || '(none)'}`,
    `   PLOT TURN: ${slot.plotTurnSummary || '(none)'}`,
    `   PARTY JOIN: ${(slot.joins || []).join(', ') || 'None'}`,
  ].join('\n');
}

export function buildSpineBreakPrompt({ chapter, prior, facts, architect }) {
  const spine = architect.spine;
  return [
    `[STAGE 1: STORY BREAK FROM THE PACING SPINE] You are the story editor in the writers' room of ${GAME}. The director approved a ${spine.length}-conversation pacing spine for this chapter. Turn EACH slot into exactly ONE beat card, 1 to 1, in slot order.`,
    'RULES:',
    `- Return exactly ${spine.length} cards, one per slot, with slotNumber 1 to ${spine.length}. Never merge, split, skip or add a slot.`,
    `- INDEX-CARD FORMAT, every card: a header of 3 to ${BEAT_HEADER_WORDS} words (a short title, no full stop) and 1 or ${BEAT_BULLETS_MAX} terse bullets of at most ${BEAT_BULLET_WORDS} words each, saying what happens and what changes. NEVER a paragraph.`,
    '- The card says what THIS slot\'s PLOT TURN and ROLE accomplish, in plain story terms. Never read ahead into a later slot.',
    '- ZERO dialogue, ZERO jokes, ZERO camera or action directions. No quotation marks.',
    '- The slot\'s Map Room, budget and Party Join are already decided and are copied onto the card by code. Do not restate or change them.',
    '- The HARD WORLD-STATE FACTS and the CANON LOCKS are locks. Never write a beat that breaks one.',
    '',
    `CHAPTER: ${chapter.label}${chapter.title && chapter.title !== chapter.label ? `: ${chapter.title}` : ''}`,
    '',
    block('EXPANDED PREMISE (Stage 0)', architect.expandedPremise || architect.starter),
    '',
    block('CANON LOCKS (Stage 0)', formatCanonLocks(architect.canonLocks)),
    '',
    block('PRIOR CHAPTER ENDING STATE', formatPrior(prior)),
    '',
    block('5-ZONE PACING SPINE (one card per slot)', spine.map(formatSlot).join('\n')),
    '',
    block('HARD WORLD-STATE FACTS', facts),
    '',
    'Return strict JSON only: {"beats":[{"slotNumber":1,"header":"...","bullets":["..."]}]}.',
  ].join('\n');
}

export function formatCanonLocks(locks) {
  if (!locks) return '(none)';
  const list = (v) => (Array.isArray(v) && v.length ? v.join('; ') : '(none)');
  return [
    `REGION: ${locks.region || '(not stated)'}`,
    `CANDIDATE MAPS: ${list(locks.candidateMaps)}`,
    `EXPECTED PARTY AND JOINS: ${list(locks.expectedPartyAndJoins)}`,
    `BLOCK OBJECT: ${locks.blockObject || '(not stated)'}`,
    `BOSS AND COIN: ${locks.bossAndCoin || '(not stated)'}`,
    `KNOWLEDGE CEILING: ${locks.knowledgeCeiling || '(not stated)'}`,
  ].join('\n');
}

export function buildBreakPrompt({ chapter, prior, facts }) {
  return [
    `[STAGE 1: STORY BREAK] You are the story editor in the writers' room of ${GAME}. Break ONE chapter into beat cards. This is the plot sequence only.`,
    'RULES:',
    '- Write 14 to 18 beat cards in strict chronological order.',
    '- One card is ONE single story moment (atomic). If a card needs "and then", it is two cards.',
    `- INDEX-CARD FORMAT, every card: a header of 3 to ${BEAT_HEADER_WORDS} words (a short title, no full stop) and 1 or ${BEAT_BULLETS_MAX} terse bullets of at most ${BEAT_BULLET_WORDS} words each, saying what happens and what changes. NEVER a paragraph, never more than one sentence in a bullet.`,
    '- ZERO dialogue, ZERO jokes, ZERO camera or action directions. No quotation marks.',
    '- Do not assign maps or rooms. A place is named only when it is the story fact itself (for example the handoff).',
    '- IN-TRANSIT BAN: no airplane, flight-attendant, airport-terminal or routine cab-ride beats. Fold any emotional beat from travel into an active, playable moment at the destination.',
    `- joins: the recruitable party members who JOIN THE PARTY on this card, from this list: ${RECRUITABLE.join(', ')}. An empty list on most cards. Someone who is only mentioned or present does not join. NO CLUMPED JOINS: at most one name per card; each join gets its own card.`,
    '- HANDOFF CONTINUITY: Beat 1 starts at the destination or hook in PRIOR CHAPTER ENDING STATE (if the last chapter ended with a text telling Tom to come to the loft, Beat 1 begins at the loft). Nobody re-learns an ALREADY-REVEALED fact.',
    '- The HARD WORLD-STATE FACTS are locks. Never write a beat that breaks one.',
    "- REAL-WORLD PLAUSIBILITY: Outside the game's explicit supernatural mystery, all human behavior, workplaces, institutions, and character anecdotes must obey everyday real-world common sense and physical reality. Never invent cartoon slapstick props, absurd coincidences, or forced thematic segues just to connect a character's anecdote to an object in the room. If canon does not specify the exact prop of a background story, keep the beat's premise plain and believable rather than inventing bizarre micro-details.",
    '',
    `CHAPTER: ${chapter.label}${chapter.title && chapter.title !== chapter.label ? `: ${chapter.title}` : ''}`,
    '',
    block('PRIOR CHAPTER ENDING STATE', formatPrior(prior)),
    '',
    block('CHAPTER ARC GOAL', chapter.purpose),
    '',
    ...(String(chapter.pipeline?.endingCutscene || '').trim()
      ? [block('CHAPTER ENDING CUTSCENE (silent, played by the engine after the last card; do NOT write a card or a line that plays it out, and do not contradict it)', chapter.pipeline.endingCutscene), '']
      : []),
    block('HARD WORLD-STATE FACTS', facts),
    '',
    'Return strict JSON only: {"beats":[{"header":"...","bullets":["..."],"joins":[]}]}.',
  ].join('\n');
}

// A beat card as the later stages read it.
export function formatBeat(beat, n = null) {
  const joins = beatJoins(beat);
  return [
    `${n ? `${n}. ` : ''}${String(beat.header || '').trim() || '(no header)'}`,
    ...beatBullets(beat).map((x) => `   - ${x}`),
    `   PARTY JOIN: ${joins.join(', ') || 'None'}`,
    ...(beat.mapId ? [`   MAP ROOM (fixed by Stage 0): ${beat.mapId}`] : []),
    ...(beat.targetBudget && BUDGETS[beat.targetBudget] ? [`   LINE BUDGET (fixed by Stage 0): ${beat.targetBudget}`] : []),
  ].join('\n');
}

// ---------------------------------------------------------------------------
// Stage 2: Step Outline (Scene & State Ledger)
// ---------------------------------------------------------------------------

const ROW_PROPS = {
  beatNumber: { type: 'INTEGER' },
  title: { type: 'STRING' },
  mapId: { type: 'STRING' },
  who: {
    type: 'ARRAY',
    items: { type: 'OBJECT', properties: { name: { type: 'STRING' }, why: { type: 'STRING' } }, required: ['name', 'why'] },
  },
  budget: { type: 'STRING', enum: Object.keys(BUDGETS) },
  wayfinding: { type: 'STRING' },
  newFacts: { type: 'ARRAY', items: { type: 'STRING' } },
  leaves: { type: 'ARRAY', items: { type: 'STRING' } },
};
const ROW_REQUIRED = ['beatNumber', 'title', 'mapId', 'who', 'budget', 'wayfinding', 'newFacts'];

export const OUTLINE_SCHEMA = {
  type: 'OBJECT',
  properties: { rows: { type: 'ARRAY', items: { type: 'OBJECT', properties: ROW_PROPS, required: ROW_REQUIRED } } },
  required: ['rows'],
};
export const ROW_SCHEMA = { type: 'OBJECT', properties: ROW_PROPS, required: ROW_REQUIRED };

export function formatMapList(maps, chapterNumber) {
  const n = String(chapterNumber);
  return maps
    .map((m) => `${m.id} | ${m.name}${m.region ? ` | ${m.region}` : ''}${m.chapters.includes(n) ? ' | used by this chapter in the built game' : ''}`)
    .join('\n');
}

const ROW_RULES = [
  '- STRICT 1 TO 1 TO 1: one Beat Card is one Scene Row is one Playable Map Room. Never merge two beats or two locations into one row, and never skip a beat.',
  '- title: a short plain scene title.',
  '- mapId: the EXACT id of one map from PLAYABLE MAPS (the id column, copied letter for letter). Nothing that is not in the list.',
  '- who: EVERY character on screen, each with only the concrete, logical reason they are in the room and their conversational stake, never routine movement, sprite transitions, seating, or facing direction. Honor the relationship links in the world-state facts (Olivia deals with Tom, never with TNB while Tom is away).',
  '- The beat itself and its PARTY JOIN are already set on the card (Stage 1). Do not restate or change them. Anyone under PARTY JOIN must be in "who", with the reason they are there to join.',
  '- budget: "short" (1 to 2 spoken lines, only for a quick beat such as a one-beat reaction or a door), "standard" (2 to 4 spoken lines, the default for most rows), "major" (5 to 6, only for a major or boss beat), or "turning" (7 to 8, AT MOST ONE row in the whole chapter: the Chapter Turning Point).',
  '- wayfinding: the next playable destination when the player moves to another map after this row, or exactly "Stay in current area".',
  '- newFacts: only narrative or world facts the player learns through the scene, as short plain statements, or an empty list when there are none. Never list routine physical movement, sprite transitions, or seating and room posture that the player sees directly on screen, and never list a fact that is already known.',
  '- leaves: party members who leave the party at the end of this row (usually an empty list).',
  '- No in-transit rows (airplane, flight attendant, airport terminal, routine cab ride). Nobody appears in a room the state says they are not in without a reason.',
  '- BEAT ISOLATION RULE: who, newFacts and every other field of a row come ONLY from THIS beat card, the state carried in, and a natural spoken wayfinding cue (only when wayfinding changes the map). Never read ahead into the next beat card to pre-announce off-screen characters or later events in this row. A character the beat card does not mention is not in "who" and not in newFacts unless they are already in the party carried in. Never list a fact that would make a solo speaker name off-screen people out loud to empty air.',
  '- MAP FROM THE CARD: when the card\'s opening clause names its room with an id in parentheses (for example "Outside the Long Island Taxi Co. office (taxi)", or "In Deedee and Boppy\'s kitchen (grands, door RIVITUSO)"), that id is the mapId, copied exactly. A parenthesised id later in the card (a place the party walks toward) is a destination: it goes in wayfinding, not mapId.',
  '- NO TROPE INFERENCE: who reasons and newFacts state only what the card says. Never turn an action into an unstated feeling or complaint ("stretches after a 6-hour Delta One flight" is NOT "he is tired"), and keep Concrete Anchors (Delta One, twelve-cup pan) word for word instead of generic nouns. Respect SPEAKER ATTITUDE POLARITY and the HARD WORLD-STATE FACTS: never write a fact or a reason that contradicts them.',
  '- A card that shows MAP ROOM or LINE BUDGET "fixed by Stage 0" keeps that mapId and that budget exactly.',
  '- The HARD WORLD-STATE FACTS are locks.',
  "REAL-WORLD PLAUSIBILITY: Outside the game's explicit supernatural mystery, all human behavior, workplaces, institutions, and character anecdotes must obey everyday real-world common sense and physical reality. Never invent cartoon slapstick props, absurd coincidences, or forced thematic segues just to connect a character's anecdote to an object in the room. If canon does not specify the exact prop of a background story, keep the beat's premise plain and believable rather than inventing bizarre micro-details.",
];

export function buildOutlinePrompt({ chapter, prior, maps, facts, polarity = '' }) {
  const beats = chapter.pipeline.beats;
  return [
    `[STAGE 2: STEP OUTLINE] You are the narrative designer of ${GAME}. Turn the locked beat cards into a Scene and State Ledger: map assignments, physical staging, party joins and line budgets. Write ZERO dialogue.`,
    `Return exactly ${beats.length} rows, one for each beat card, in the same order, with beatNumber 1 to ${beats.length}.`,
    'RULES FOR EVERY ROW:',
    ...ROW_RULES,
    '',
    `CHAPTER: ${chapter.label}${chapter.title && chapter.title !== chapter.label ? `: ${chapter.title}` : ''}`,
    '',
    block('STATE CARRIED INTO ROW 1 (PRIOR CHAPTER ENDING STATE)', formatPrior(prior)),
    '',
    block('LOCKED BEAT CARDS (STAGE 1)', beats.map((b, i) => formatBeat(b, i + 1)).join('\n')),
    '',
    block('PLAYABLE MAPS (id | room name | region)', formatMapList(maps, chapter.number)),
    '',
    ...(polarity ? [block('SPEAKER ATTITUDE POLARITY (how each person feels about their own upgrades and rituals)', polarity), ''] : []),
    block('HARD WORLD-STATE FACTS', facts),
    '',
    'Return strict JSON only: {"rows":[...]}.',
  ].join('\n');
}

export function buildRowPrompt({ chapter, sceneIndex, beat, state, nextScene, maps, facts, polarity = '' }) {
  return [
    `[STAGE 2: REGENERATE ROW] You are the narrative designer of ${GAME}. Write ONE row of the Scene and State Ledger for the beat card below. Write ZERO dialogue.`,
    'RULES:',
    ...ROW_RULES,
    '',
    `CHAPTER: ${chapter.label}. This is row ${sceneIndex + 1} of ${chapter.scenes.length}; use beatNumber ${sceneIndex + 1}.`,
    '',
    block('BEAT CARD', formatBeat(beat)),
    '',
    block('STATE CARRIED IN (from the row before)', formatState('STATE', state.in)),
    '',
    nextScene ? block('THE NEXT ROW PLAYS IN', roomLabel(nextScene) || '(not set yet)') : 'This is the last row of the chapter.',
    '',
    block('PLAYABLE MAPS (id | room name | region)', formatMapList(maps, chapter.number)),
    '',
    ...(polarity ? [block('SPEAKER ATTITUDE POLARITY (how each person feels about their own upgrades and rituals)', polarity), ''] : []),
    block('HARD WORLD-STATE FACTS', facts),
    '',
    'Return strict JSON only (one row object).',
  ].join('\n');
}

// ---------------------------------------------------------------------------
// Stage 3: Functional Pass
// ---------------------------------------------------------------------------

export const SUMMARIES_SCHEMA = {
  type: 'OBJECT',
  properties: {
    summaries: {
      type: 'ARRAY',
      items: { type: 'OBJECT', properties: { sceneNumber: { type: 'INTEGER' }, summary: { type: 'STRING' } }, required: ['sceneNumber', 'summary'] },
    },
  },
  required: ['summaries'],
};

export function buildFunctionalPrompt({ chapter, states, only = null, facts = '', polarity = '' }) {
  const scenes = chapter.scenes;
  const rows = scenes
    .map((sc, i) => ({ sc, i }))
    .filter(({ sc }) => !only || only.includes(sc.id))
    .map(({ sc, i }) => `--- SCENE ${i + 1} ---\n${formatLedgerRow(sc, states[i], { knownMax: 500 })}`)
    .join('\n\n');
  return [
    `[STAGE 3: FUNCTIONAL PASS] You are the script coordinator of ${GAME}. For each scene of the locked Scene Ledger below, write its functional summary.`,
    'RULES:',
    '- Exactly ONE plain-English sentence per scene.',
    '- Say strictly what the conversation ACCOMPLISHES: who learns, decides, gives, joins or is sent where. Not how it is said.',
    '- ZERO dialogue, ZERO jokes, ZERO quotation marks, ZERO formatting tags or labels.',
    '- SPOKEN ONLY: the sentence states only what the spoken conversation accomplishes. Keep every spoken Concrete Anchor from the SINGLE BEAT. Leave out silent physical movement, seating or facing posture, map and door tags, and stay-in-area wayfinding clauses; WAYFINDING already carries that state.',
    '- BEAT ISOLATION RULE: the sentence may only accomplish what THIS scene\'s SINGLE BEAT says (plus a natural spoken wayfinding cue only when WAYFINDING changes map destinations). Never peek ahead into another scene to pre-announce off-screen characters or later events, and never make a solo speaker name off-screen people to empty air. If a NEW FACTS line names a character or event the SINGLE BEAT does not mention, ignore that line.',
    '- NO TROPE INFERENCE: NEVER infer or invent unstated emotional or physical states from an action (for example, NEVER translate "stretches after a 6-hour Delta One flight" into "he is tired", "exhausted" or "sore", and NEVER invent attitudes not explicitly stated in the beat). Describe ONLY the observable facts and concrete anchors established by SINGLE BEAT and NEW FACTS THIS SCENE ESTABLISHES.',
    '- NO EDITORIAL LABELS: NEVER write abstract mood or attitude summaries ("notes that he is tired", "supports him", "is cautiously curious") into a summary. Keep Concrete Anchors intact (Delta One, twelve-cup pan, Sparkling Diamond Gold Soup Dumpling Squishy) instead of abstracting them into generic nouns ("his long flight", "a pan", "a toy").',
    '- Match physical reality and character attitude: never invent a complaint, ache, or negative attitude that is not in SINGLE BEAT. Respect SPEAKER ATTITUDE POLARITY and the HARD WORLD-STATE FACTS below.',
    '- Use the sceneNumber shown for each scene. One entry per scene listed, none skipped.',
    '',
    block('LOCKED SCENE LEDGER (STAGE 2)', rows),
    '',
    ...(polarity ? [block('SPEAKER ATTITUDE POLARITY', polarity), ''] : []),
    ...(facts ? [block('HARD WORLD-STATE FACTS', facts), ''] : []),
    'Return strict JSON only: {"summaries":[{"sceneNumber":1,"summary":"..."}]}.',
  ].join('\n');
}

// ---------------------------------------------------------------------------
// Stage 4: Script Draft. The micro-context payload.
// ---------------------------------------------------------------------------

export function dialsText(dials) {
  const d = { ...DEFAULT_DIALS, ...(dials || {}) };
  const band = (v, lo, mid, hi) => (v >= 8 ? hi : v >= 5 ? mid : lo);
  return [
    `Humor density ${d.humorDensity}/10: ${band(d.humorDensity, 'restrained, the plot leads', 'steady, about half the lines carry a dry turn', 'nearly every exchange lands a dry turn')}.`,
    `Banter speed ${d.banterSpeed}/10: ${band(d.banterSpeed, 'unrushed', 'brisk and natural', 'snappy and clipped, no throat-clearing')}.`,
    `Grounded vs goofy ${d.groundedVsGoofy}/10 (0 is deadpan realism, 10 is heightened silliness).`,
    `Warmth ${d.sentimentWarmth}/10: ${band(d.sentimentWarmth, 'affection stays understated, shown by teasing that is buffered by care', 'warm and natural, feelings come out sideways', 'genuinely warm and affectionate; humor comes from specificity and character, never manufactured snark or petty complaining')}.`,
  ].join('\n');
}

function writerRules({ scene, bannedWords, exceptions = [] }) {
  const l = ledgerOf(scene);
  const b = budgetOf(scene);
  const moving = !/^stay in current area$/i.test(l.wayfinding.trim()) && l.wayfinding.trim();
  const joins = l.joins;
  const count = (scene.lines || []).filter((x) => (x.type || 'dialogue') === 'dialogue').length;
  const overBudget = hasEx(scene, 'LINE_BUDGET');
  return [
    'WRITER RULES:',
    overBudget
      ? `- LINE BUDGET: the budget is ${b.min} to ${b.max} spoken lines, and this scene has an APPROVED EXCEPTION to run over it${count > b.max ? ` (it has ${count})` : ''}. Never cut lines to fit the budget.`
      : `- LINE BUDGET: write between ${b.min} and ${b.max} spoken lines. Never more than ${b.max}.`,
    '- ONE natural conversational thought per line. Never write a "smashed conversation" that crams two or three unrelated topics into one maxed-out line. If a line needs "and also", cut one half.',
    '- Each line answers the line before it. Never two lines in a row from the same speaker.',
    '- Only the people in WHO & WHY may speak.',
    '- SHARED-ROOM AUDIBILITY AND LIVE ACTION: Every character in WHO & WHY hears every spoken line in the room; never write a speaker guessing about a fact another speaker just stated aloud, and never spend a later line re-explaining it. Characters react in the present moment and never narrate another character\'s physical movement in the past tense.',
    '- Deliver the spoken conversational goal of the FUNCTIONAL SUMMARY. Nothing more. Never repeat an ALREADY KNOWN FACT as if it were news.',
    '- Follow each speaker\'s actual voice in SPEAKER PROFILES and the warmth dial. Warm, natural spoken English with contractions (I\'m, it\'s, don\'t). Jokes come from character.',
    moving
      ? `- WAYFINDING: the player moves next. One line gives a natural spoken cue that sends them toward "${l.wayfinding.trim()}" (said the way a person would say it, never a map id or a menu label).`
      : '- WAYFINDING: the player stays in this area. Do not send them anywhere.',
    joins.length
      ? `- JOIN: ${joins.join(' and ')} ${joins.length === 1 ? 'joins' : 'join'} the party in this scene. Make that clear in what is said. Nobody else joins.`
      : '- JOIN: nobody joins the party in this scene.',
    ...(exceptions.length ? ['- APPROVED EXCEPTIONS: the director approved the exceptions listed below. Honor every one of them. Never undo, cut or "fix" one.'] : []),
    `- Every line is ${MAX_LINE_CHARS} characters or fewer.`,
    '- The HARD WORLD-STATE FACTS are locks. Obey every line.',
  ];
}

// Build the exact text sent for one scene. `prevTail` is the last two spoken lines of the scene before it.
// `cooldown` (ssarch1): the trait groups cooled for this scene (cooldownFor in context.js); their sentences and table cells
// are cut from the matching speaker's profile slice.
export function buildScenePayload({ vaultDocs, chapter, scene, state, prevTail = [], dials, bannedWords = [], exceptions = [], direction = null, cooldown = null }) {
  const speakers = speakersOf(scene);
  const rules = writerRules({ scene, bannedWords, exceptions });
  const head = [
    `[STAGE 4: SCRIPT DRAFT] You are the dialogue writer of ${GAME}. Write the spoken lines of ONE video-game micro-scene from the locked ledger row and functional summary below.`,
    ...rules,
    'DELIVERY ROUTING (sentiment to comp, automatic default for every line):',
    ROUTING_RULE,
    `CADENCE-NOT-IMPERSONATION RULE: ${CADENCE_RULE}`,
    'OUTPUT FORMAT (plain text, one spoken line per row, nothing else):',
    '  SPEAKER (emotion): the line',
    `  The emotion is optional and is ONE of: ${EMOTIONS.join(', ')}.`,
  ].join('\n');

  const directionText = buildDirectionText(direction);
  const fixed = [
    ...(directionText ? [{ key: 'direction', title: 'DIRECTOR REWRITE DIRECTION (top priority steering)', text: directionText }] : []),
    { key: 'ledger', title: 'SCENE LEDGER ROW (locked, Stage 2)', text: formatLedgerRow(scene, state, { stage4: true }) },
    { key: 'summary', title: 'FUNCTIONAL SUMMARY (locked, Stage 3)', text: scene.summary || '' },
    ...(exceptions.length ? [{ key: 'exceptions', title: 'APPROVED EXCEPTIONS (honor these, never undo them)', text: exceptions.map((x) => `- ${x}`).join('\n') }] : []),
    {
      key: 'tail',
      title: 'LAST 2 SPOKEN LINES OF THE PREVIOUS SCENE (for flow only, never repeat them)',
      text: prevTail.length ? prevTail.map((l) => `${l.speaker}: ${l.text}`).join('\n') : '(This is the first scene of the chapter.)',
    },
    { key: 'dials', title: 'GLOBAL COMEDY DIALS', text: `${dialsText(dials)}\n\n${globalComedyNotes(vaultDocs)}`.trim() },
    { key: 'facts', title: 'HARD WORLD-STATE FACTS', text: worldFacts(vaultDocs) },
  ];
  for (const f of fixed) f.text = stripHouseNumber(f.text, speakers);

  // Speakers share whatever room is left under the token target.
  const budgetChars = PAYLOAD_TOKEN_TARGET * 4 - 240;
  const used = head.length + fixed.reduce((n, s) => n + s.title.length * 2 + s.text.length + 24, 0);
  const pairs = pairNotes(vaultDocs, speakers, 900);
  const room = Math.max(0, budgetChars - used - pairs.length - 120);
  const per = speakers.length ? Math.floor(room / speakers.length) : 0;
  let cooledOut = 0;
  const cool = (text, name) => {
    const r = stripCooled(text, name, cooldown);
    cooledOut += r.removed;
    return r.text;
  };
  const full = speakers.map((name) => ({ name, comedy: cool(storySafe(comedyProfile(vaultDocs, name, 2400)), name), canon: cool(storySafe(canonProfile(vaultDocs, name, 900, speakers)), name) }));
  let trimmed = false;
  const profiles = full
    .map((p) => {
      const cap = Math.max(160, per - 60);
      const comedyCap = Math.min(p.comedy.length, Math.max(120, Math.floor(cap * (p.canon ? 0.68 : 1))));
      const comedy = clipHead(p.comedy, comedyCap);
      const canon = p.canon ? clipHead(p.canon, Math.max(100, cap - comedy.length)) : '';
      if (comedy.length < p.comedy.length || canon.length < p.canon.length) trimmed = true;
      const body = [comedy && `comedy-bible.md:\n${comedy}`, canon && `canon-and-characters.md:\n${canon}`].filter(Boolean).join('\n');
      return `--- ${p.name} ---\n${body || '(No rows found for this speaker in the Reference Library.)'}`;
    })
    .join('\n\n');
  const speakerText = stripHouseNumber([profiles || '(Nobody is listed in Who & Why.)', pairs && `--- PAIRS PRESENT ---\n${pairs}`].filter(Boolean).join('\n\n'), speakers);

  const at = (key) => fixed.filter((f) => f.key === key);
  const sections = [
    ...at('direction'),
    ...at('ledger'),
    ...at('summary'),
    ...at('exceptions'),
    ...at('tail'),
    { key: 'speakers', title: 'SPEAKER PROFILES (only the people in this scene)', text: speakerText },
    ...at('dials'),
    ...at('facts'),
  ].map((s) => ({ ...s, tokens: approxTokens(s.text) }));

  const prompt = [head, '', ...sections.flatMap((s) => [block(s.title, s.text), '']), 'Write the spoken lines now.'].join('\n');
  const tokens = approxTokens(prompt);
  const dirInfo = directionActive(direction)
    ? { pills: (direction.pills || []).map((id) => DIRECTION_PRESETS.find((p) => p.id === id)?.label).filter(Boolean), note: String(direction.note || '').trim(), filterRule: CHARACTER_FILTER_RULE }
    : null;
  return { prompt, rules: rules.join('\n'), tokens, sections, rulesTokens: approxTokens(head), speakers, trimmed, overTarget: tokens > PAYLOAD_TOKEN_TARGET, direction: dirInfo, routing: { rule: ROUTING_RULE, cadence: CADENCE_RULE }, lenses: lensOverrides(scene.lines, isProtectedLine), cooldown: { groups: (cooldown?.groups || []).map((g) => ({ speaker: g.speaker, label: g.label, tokens: g.tokens })), removed: cooledOut } };
}

export const PATCH_SCHEMA = {
  type: 'OBJECT',
  properties: {
    patches: {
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
      },
    },
  },
  required: ['patches'],
};

// Rewrite Unlocked Lines (Stage 4) and Fix Flagged Issues (Stage 5B): the same micro-context, plus the current lines.
export function buildRewritePrompt({ payload, scene, issues = null }) {
  const open = scene.lines.map((l, i) => (isProtectedLine(l) ? null : i + 1)).filter(Boolean);
  const task = issues
    ? [
        '[STAGE 5B: FIX FLAGGED ISSUES] The logic and continuity audit flagged the issues below. Fix them by rewriting ONLY lines marked [OPEN].',
        block('FLAGGED ISSUES', issues.map((x) => `- L${x.lineNumber || 0} [${x.mode}]: ${x.problem}${x.fix ? ` FIX: ${x.fix}` : ''}`).join('\n')),
      ]
    : ['[STAGE 4: REWRITE UNLOCKED LINES] Rewrite the lines marked [OPEN] so the scene plays better. Write a fresh take on FUNCTIONAL SUMMARY that fits cleanly around any [LOCKED] lines. Do not preserve jokes or details from [OPEN] lines that are not in FUNCTIONAL SUMMARY or NEW FACTS THIS SCENE ESTABLISHES.'];
  return [
    ...task,
    'REWRITE RULES:',
    '- A line marked [LOCKED] is final (locked by the director, or a hand-written line with an approved exception). Never return a patch for it, and make the [OPEN] lines fit around it.',
    `- Return one patch for each [OPEN] line you change: its lineNumber (${open.length ? open.map((n) => `L${n}`).join(', ') : 'none are open'}), speaker, mood and new text.`,
    '- To delete an [OPEN] line, return its patch with an empty text. You cannot add lines.',
    '- The speaker of a line may only change when the audit says the wrong person is speaking.',
    '- Every writer rule in the brief below still holds (line budget, one thought per line, no same speaker twice in a row).',
    '',
    block('CURRENT LINES', numberedLines(scene.lines, { marks: true })),
    '',
    ...(lensOverrides(scene.lines, isProtectedLine).length ? [block('PER-LINE DELIVERY LENS OVERRIDES (open lines only)', buildLensText(lensOverrides(scene.lines, isProtectedLine))), ''] : []),
    '----- THE SCENE BRIEF (unchanged) -----',
    payload.prompt.replace(/\nWrite the spoken lines now\.$/, ''),
    '',
    'Ignore the plain-text OUTPUT FORMAT above. Return strict JSON only: {"patches":[{"lineNumber":1,"speaker":"...","mood":"none","text":"..."}]}.',
  ].join('\n');
}

// ---------------------------------------------------------------------------
// Stage 5B: Logic & Continuity Audit (fresh context)
// ---------------------------------------------------------------------------

export const AUDIT_MODES = ['Physical', 'Repeat', 'NonSequitur', 'Join', 'Wayfinding'];

export const SCENE_AUDIT_SCHEMA = {
  type: 'OBJECT',
  properties: {
    issues: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          lineNumber: { type: 'INTEGER' },
          mode: { type: 'STRING', enum: AUDIT_MODES },
          problem: { type: 'STRING' },
          fix: { type: 'STRING' },
        },
        required: ['lineNumber', 'mode', 'problem', 'fix'],
      },
    },
  },
  required: ['issues'],
};

export function buildAuditPrompt({ scene, state, facts, exceptions = [] }) {
  return [
    `[STAGE 5B: LOGIC AND CONTINUITY AUDIT] You are a continuity auditor for ${GAME}. You did not write this scene and you have no history with it. Judge only what is on this page.`,
    'Audit ONLY these five failure modes:',
    '1. Physical: a physical or living-arrangement contradiction with the ledger row, the state carried in or the HARD WORLD-STATE FACTS (who lives where, who is in the room, who owns or carries what).',
    '2. Repeat: information already in ALREADY KNOWN FACTS that is told again as if it were news.',
    '3. NonSequitur: a line that does not follow from the line before it, or one line that smashes two or three unrelated topics together.',
    '4. Join: clumped character joins (more joins than the row lists under JOIN), a join the row does not have, or a speaker who is not in WHO & WHY (or a needed speaker who is missing).',
    '5. Wayfinding: the row sends the player to another map and no line gives a natural spoken cue for it.',
    'Do NOT report line length, punctuation, contractions, banned words, the line count or whether a joke is funny. Code checks the mechanical rules.',
    ...(exceptions.length
      ? ['The director approved the exceptions under APPROVED EXCEPTIONS. Treat each one as correct: NEVER report an approved exception as a problem and never suggest undoing it.']
      : []),
    'For each problem give lineNumber (the L number; 0 when it is about the whole scene), the mode, what is wrong and a concrete fix. Return an empty list when the scene is clean.',
    '',
    block('SCENE LEDGER ROW (Stage 2)', formatLedgerRow(scene, state, { stage4: true })),
    '',
    block('DRAFTED LINES', numberedLines(scene.lines)),
    '',
    ...(exceptions.length ? [block('APPROVED EXCEPTIONS', exceptions.map((x) => `- ${x}`).join('\n')), ''] : []),
    block('HARD WORLD-STATE FACTS', facts),
    '',
    'Return strict JSON only: {"issues":[...]}.',
  ].join('\n');
}

// ---------------------------------------------------------------------------
// Stage 5C: Comedy & Warmth Punch-Up
// ---------------------------------------------------------------------------

export const PUNCH_SCHEMA = {
  type: 'OBJECT',
  properties: {
    lines: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: { lineNumber: { type: 'INTEGER' }, mood: { type: 'STRING', enum: ALL_MOOD_POSE_OPTIONS }, text: { type: 'STRING' } },
        required: ['lineNumber', 'mood', 'text'],
      },
    },
  },
  required: ['lines'],
};

export function buildPunchPrompt({ vaultDocs, scene }) {
  const speakers = [...new Set(scene.lines.map((l) => String(l.speaker || '').trim()).filter(Boolean))];
  const per = Math.max(400, Math.floor(9000 / Math.max(1, speakers.length)));
  const profiles = speakers
    .map((n) => `--- ${n} ---\n${storySafe(comedyProfile(vaultDocs, n, Math.min(2400, per))) || '(No voice profile found in comedy-bible.md.)'}`)
    .join('\n\n');
  return [
    `[STAGE 5C: COMEDY AND WARMTH PUNCH-UP] You are the punch-up writer of ${GAME}. Polish the warmth, rhythm and sitcom snap of the drafted lines below.`,
    'RULES:',
    `- Return exactly ${scene.lines.length} lines, numbered 1 to ${scene.lines.length}, in the same order. Same speaker on every line: you only rewrite the words (and may change the emotion).`,
    '- Keep every plot fact, name, place and wayfinding cue. Change how it is said, never what happens.',
    '- A line marked [LOCKED] comes back word for word.',
    `- Mechanical rules still hold: ${MAX_LINE_CHARS} characters or fewer per line, zero em dashes, contractions always, one thought per line, TNB never uses "!" or ALL-CAPS words, no narrator or action lines.`,
    '- Each speaker sounds like their voice profile. Jokes come from character, never from randomness. Warmth comes out sideways.',
    '- If a line is already right, return it unchanged.',
    '',
    block('DRAFTED LINES', numberedLines(scene.lines, { marks: true })),
    '',
    block('VOICE PROFILES (comedy-bible.md, speakers present only)', profiles),
    '',
    'Return strict JSON only: {"lines":[{"lineNumber":1,"mood":"none","text":"..."}]}.',
  ].join('\n');
}
