// Deterministic dialogue linter (zero AI).
import {
  ALL_MOOD_POSE_OPTIONS,
  NO_MOOD_SPEAKERS,
  DEPRECATED_TERMS,
  AI_COMEDY_CLICHES,
  UNCONTRACTED_FORMS,
  TNB_CAPS_OK,
  LINE_CAP_CEILING,
  MAX_LINE_CHARS,
  BUDGETS,
  CAMERA_FREE_FROM,
} from './constants.js';
import { escapeRegExp } from './util.js';
import { stage4Rules } from './stage4lint.js';
import { isBlockedCode } from './ux.js';
import { cooldownFor, cooledHits } from './context.js';

const lowerName = (n) => String(n || '').trim().toLowerCase().replace(/^(aunt|uncle|cousin)\s+/, '');
const protectedLine = (l) => Boolean(l?.locked) || Boolean(l?.exceptions?.ACTION_LINE);

// "camera" is banned only before Chapter 10 (stage4pipe1). `chapterNumber` is the open chapter's number; none means banned.
const bannedFor = (words, chapterNumber) =>
  (words || []).filter((w) => !(String(w).trim().toLowerCase() === 'camera' && Number(chapterNumber) >= CAMERA_FREE_FROM));

export function lintLine(line, activeBannedWords, opts = {}) {
  activeBannedWords = bannedFor(activeBannedWords, opts.chapterNumber);
  const warnings = [];
  const text = line.text || '';
  const speaker = (line.speaker || '').trim();
  const speakerLower = speaker.toLowerCase();
  const type = line.type || 'dialogue';
  const mood = (line.mood || 'none').trim();

  // Spoken dialogue only: zero narrator lines and zero action or cutscene boxes (Nara's sounds included).
  if (speakerLower === 'narrator') {
    warnings.push({
      code: 'NARRATOR_BAN',
      ex: 'ACTION_LINE',
      severity: 'error',
      message: 'Narrator lines are banned (spoken dialogue only). Delete this line and let a spoken line carry the beat',
    });
  } else if (type === 'action') {
    warnings.push({
      code: 'ACTION_BAN',
      ex: 'ACTION_LINE',
      severity: 'error',
      message:
        speakerLower === 'nara'
          ? 'Action boxes are banned, Nara\'s sounds included. Delete this line and let a spoken line say what Nara does'
          : 'Action and cutscene boxes are banned (spoken dialogue only). Delete this line and let a spoken line carry the beat',
    });
  }

  if (type === 'dialogue') {
    if (text.length > MAX_LINE_CHARS) {
      warnings.push({
        code: 'LONG',
        severity: 'error',
        message: `Too long (${text.length} characters; the most is ${MAX_LINE_CHARS})`,
      });
    }
    if (/\bTa-Ta\b/i.test(text)) {
      warnings.push({
        code: 'TATA',
        severity: 'error',
        message: 'On-screen spelling is "Tata" with no hyphen (canon-and-characters.md); "Ta-Ta" is for TTS pronunciation only. Use "Tata"',
      });
    }
    if (/\b(side quest|horror rule|airport buffer)\b/i.test(text)) {
      warnings.push({
        code: 'META_JARGON',
        severity: 'error',
        message: 'Meta-jargon / prompt label leaked ("side quest", "horror rule", "airport buffer"). Rewrite in natural speech',
      });
    }
    const rosieMatch = /\bRosie\b/gi;
    let rm;
    while ((rm = rosieMatch.exec(text))) {
      if (!/cozy\s+$/i.test(text.slice(0, rm.index))) {
        warnings.push({
          code: 'ROSIE',
          severity: 'error',
          message: 'Never "Rosie" alone; use "Rose" (or "Cozy Rosie" sparingly in direct address)',
        });
        break;
      }
    }
  }

  if (text.includes('\u2014')) {
    warnings.push({
      code: 'EM_DASH',
      severity: 'error',
      message: 'Zero em dashes allowed. Use a comma or a period',
    });
  }

  if (speakerLower === 'tnb') {
    if (text.includes('!')) {
      warnings.push({
        code: 'TNB_BANG',
        severity: 'error',
        message: 'TNB never shouts: remove "!"',
      });
    }
    const capsMatches = text.match(/\b[A-Z]{2,}\b/g);
    if (capsMatches && capsMatches.length > 0) {
      warnings.push({
        code: 'TNB_CAPS',
        severity: 'error',
        message: `TNB never uses ALL-CAPS (${capsMatches.join(', ')})`,
      });
    }
  }

  if (speakerLower === 'nara' && type === 'dialogue') {
    warnings.push({
      code: 'NARA_SPEAKS',
      severity: 'error',
      message: 'Nara never speaks. Delete this line',
    });
  }

  if (NO_MOOD_SPEAKERS.includes(speakerLower) && mood !== 'none') {
    warnings.push({
      code: 'NO_MOOD_CHAR',
      severity: 'warn',
      message: `${speaker} should not take mood/pose tags`,
    });
  }

  if (mood !== 'none') {
    if (/[\s/+|,]/.test(mood)) {
      warnings.push({
        code: 'MOOD_COMBO',
        severity: 'error',
        message: `Never combine mood and pose ("${mood}")`,
      });
    } else if (!ALL_MOOD_POSE_OPTIONS.includes(mood.toLowerCase())) {
      warnings.push({
        code: 'MOOD_INVALID',
        severity: 'error',
        message: `Invalid mood/pose "${mood}"`,
      });
    }
  }

  for (const word of activeBannedWords) {
    const clean = word.trim();
    if (!clean) continue;
    const escaped = clean.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const regex = new RegExp(`\\b${escaped}\\b`, 'i');
    if (regex.test(text)) {
      warnings.push({
        code: 'BANNED_WORD',
        severity: 'error',
        message: `Banned word: "${clean}"`,
      });
    }
  }

  return warnings;
}

// Deterministic linter for a whole generated scene. Returns [{ lineIndex (0-based), speaker, code, message, ex, soft }].
// ssarch1: `soft` is false ONLY for the BLOCKED codes (BLOCKED_CODES: banned and deprecated words, em dashes, an unknown
// speaker, TNB "!" or ALL-CAPS, an empty dialogue line, over 115 characters, Nara speaking); every other code is a WARNING.
// opts.speakers: the names in WHO & WHY (an unknown speaker is BLOCKED; no list means the check is skipped).
// opts.cooldown: the trait groups cooled for this scene ([{ speaker, tokens }]); an [OPEN] line that repeats one gets a
// soft TRAIT_COOLDOWN flag.
// `ex` is set on a creative guardrail the user may override (Allow Exception): 'ACTION_LINE' on a narrator or action line
// (approved on the line), 'LINE_BUDGET' and 'EXTRA_TURNING' on the line caps (approved on the scene). Engine and canon
// locks (over 115 characters, em dashes, Nara speaking, TNB "!" or ALL-CAPS) never carry one.
export function lintScene(lines, activeBannedWords, opts = {}) {
  const errors = [];
  const push = (idx, line, code, message, ex = null) =>
    !(ex === 'LINE_BUDGET' && opts.budgetApproved) && errors.push({ lineIndex: idx, speaker: line.speaker || '', code, message, ex, soft: false });

  const banned = [...new Set([...bannedFor(activeBannedWords, opts.chapterNumber), ...DEPRECATED_TERMS])]
    .map((w) => w.trim())
    .filter(Boolean);

  lines.forEach((line, idx) => {
    const text = line.text || '';
    const type = line.type || 'dialogue';
    const speakerLower = (line.speaker || '').trim().toLowerCase();

    if (text.includes('\u2014') || (line.speaker || '').includes('\u2014')) {
      push(idx, line, 'EM_DASH', 'Contains an em dash. Use a comma or a period instead.');
    }

    // Two spoken lines in a row from the same speaker read as one block. Another character replies in between.
    const prev = idx > 0 ? lines[idx - 1] : null;
    if (
      type === 'dialogue' &&
      prev &&
      (prev.type || 'dialogue') === 'dialogue' &&
      speakerLower &&
      speakerLower === (prev.speaker || '').trim().toLowerCase()
    ) {
      push(idx, line, 'SAME_SPEAKER', `Same speaker as the line before (${line.speaker}). Another character must reply in between.`);
    }

    if (type === 'dialogue') {
      const lower = ` ${text.toLowerCase().replace(/[’]/g, "'")} `;
      // "It is" at the end of a clause cannot be contracted ("Lemon tree it is."), so a pronoun form only counts when
      // another word follows it. A negative ("do not", "cannot") can always be contracted.
      const hits = UNCONTRACTED_FORMS.filter((f) =>
        new RegExp(/not$/.test(f) ? `[^a-z']${escapeRegExp(f)}[^a-z']` : `[^a-z']${escapeRegExp(f)} [a-z]`).test(lower)
      );
      if (hits.length) {
        push(idx, line, 'NO_CONTRACTION', `Spoken line is not contracted ("${hits.join('", "')}"). Use contractions.`);
      }
    }

    if (type === 'action') {
      const quoted = text.match(/["“][^"“”]{2,}["”]/g) || [];
      const spoken = quoted.filter((q) => q.trim().split(/\s+/).length >= 2);
      if (spoken.length) {
        push(idx, line, 'QUOTE_IN_ACTION', `Quoted spoken dialogue inside an action line (${spoken[0].slice(0, 40)}). Move it to its own dialogue line.`);
      }
    }

    for (const word of banned) {
      const re = new RegExp(`\\b${escapeRegExp(word)}s?\\b`, 'i');
      if (re.test(text)) {
        const kind = DEPRECATED_TERMS.some((d) => d.toLowerCase() === word.toLowerCase()) ? 'Deprecated term' : 'Banned word';
        push(idx, line, 'BANNED_TERM', `${kind}: "${word}".`);
      }
    }

    // "Rosie" is only allowed as "Cozy Rosie".
    const rosie = /\bRosie\b/gi;
    let m;
    while ((m = rosie.exec(text))) {
      if (!/cozy\s+$/i.test(text.slice(0, m.index))) {
        push(idx, line, 'ROSIE', 'Never "Rosie" alone. Use "Rose", or "Cozy Rosie" when talking TO her.');
        break;
      }
    }

    const lowerText = text.toLowerCase();
    for (const c of AI_COMEDY_CLICHES) {
      if (lowerText.includes(c)) push(idx, line, 'CLICHE', `AI comedy cliche: "${c}". Write a fresher, character-specific joke.`);
    }

    if (speakerLower === 'tnb') {
      if (text.includes('!')) push(idx, line, 'TNB_BANG', 'TNB never uses an exclamation mark.');
      const caps = (text.match(/\b[A-Z]{2,}\b/g) || []).filter((w) => !TNB_CAPS_OK.includes(w));
      if (caps.length) push(idx, line, 'TNB_CAPS', `TNB never uses ALL-CAPS words (${caps.join(', ')}).`);
    }

    // Engine rules that would break the game (overflow, Nara speaking, bad mood tags).
    for (const w of lintLine(line, [])) {
      if (
        w.severity === 'error' &&
        ['LONG', 'NARA_SPEAKS', 'MOOD_COMBO', 'MOOD_INVALID', 'TATA', 'NARRATOR_BAN', 'ACTION_BAN'].includes(w.code)
      ) {
        push(idx, line, w.code, w.message, w.ex || null);
      }
    }
  });

  // Scene line caps (spoken lines only): the scene's own Line Budget, the absolute ceiling of 8,
  // and at most one scene per chapter running 7 to 8 lines.
  const spokenIdx = [];
  lines.forEach((l, i) => {
    if ((l.type || 'dialogue') === 'dialogue') spokenIdx.push(i);
  });
  const spokenCount = spokenIdx.length;
  const budgetMax = Number(opts.budgetMax) || BUDGETS.standard.max;
  if (spokenCount > LINE_CAP_CEILING) {
    const at = spokenIdx[LINE_CAP_CEILING];
    push(at, lines[at], 'LINE_CAP_HARD', `Scene has ${spokenCount} spoken lines. No scene goes above ${LINE_CAP_CEILING}. Cut from this line down.`, 'LINE_BUDGET');
  } else if (spokenCount > budgetMax) {
    const at = spokenIdx[budgetMax];
    push(at, lines[at], 'LINE_BUDGET', `Scene has ${spokenCount} spoken lines and its Line Budget is ${budgetMax}. Cut from this line down, or raise the budget in Stage 2.`, 'LINE_BUDGET');
  }
  if (spokenCount >= BUDGETS.turning.min && spokenCount <= LINE_CAP_CEILING && opts.extraLong) {
    const at = spokenIdx[BUDGETS.major.max];
    push(at, lines[at], 'SECOND_LONG_SCENE', `Scene has ${spokenCount} spoken lines, but another scene in this chapter already runs 7 to 8. Only one scene per chapter may. Cut to ${BUDGETS.major.max} or fewer.`, 'EXTRA_TURNING');
  }

  // stage4pipe1: the expanded rules (fourth-wall terms, direct address, AI cadence crutches, repeated openers, staccato lines,
  // common-noun 's, Tom and Deedee locks).
  for (const e of stage4Rules(lines)) errors.push({ ...e, ex: null });

  // ssarch1: an empty dialogue line, a speaker who is not in WHO & WHY, and a cooled-down trait repeated on an open line.
  const allowed = (opts.speakers || []).map(lowerName).filter(Boolean);
  lines.forEach((line, idx) => {
    if ((line.type || 'dialogue') !== 'dialogue') return;
    const who = String(line.speaker || '').trim();
    if (!String(line.text || '').trim()) errors.push({ lineIndex: idx, speaker: who, code: 'EMPTY_LINE', message: 'Empty dialogue line. Write the line or delete it.', ex: null, soft: false });
    if (allowed.length && who && who.toLowerCase() !== 'narrator' && !allowed.includes(lowerName(who))) {
      errors.push({ lineIndex: idx, speaker: who, code: 'UNKNOWN_SPEAKER', message: `${who} is not in WHO & WHY. Give the line to someone in the room, or add ${who} to the row in Stage 2.`, ex: null, soft: false });
    }
    if (opts.cooldown && opts.cooldown.length && !protectedLine(line)) {
      for (const h of cooledHits(line.text, opts.cooldown)) {
        errors.push({ lineIndex: idx, speaker: who, code: 'TRAIT_COOLDOWN', message: `"${h.token}" (${h.speaker}'s ${h.label}) was already used earlier in this chapter and this scene's plan does not call for it. Say something this room is actually about.`, ex: null, soft: true });
      }
    }
  });

  // The contract: only a BLOCKED code is hard.
  return errors.map((e) => ({ ...e, soft: !isBlockedCode(e.code) }));
}

// Step 3 of the Stage 4 pipeline: every error and flag of one scene as the plain list the Critic receives.
export function deterministicFlags(lines, activeBannedWords, opts = {}) {
  return lintScene(lines, activeBannedWords, opts)
    .map((e) => ({ lineNumber: e.lineIndex + 1, speaker: e.speaker, code: e.code, severity: e.soft ? 'flag' : 'error', message: e.message }))
    .sort((a, b) => a.lineNumber - b.lineNumber);
}

// Stage 5A: the Mechanical Check for a whole chapter. Zero AI. Returns one entry per hard error:
// { sceneKey, sceneId, title, lineId, lineIndex, speaker, code, message }.
export function spokenCount(scene) {
  return (scene?.lines || []).filter((l) => (l.type || 'dialogue') === 'dialogue').length;
}

export function sceneBudgetMax(scene) {
  const kind = scene?.ledger?.budget;
  const b = BUDGETS[kind] || BUDGETS.standard;
  if (kind === 'turning' && !scene?.turningPoint) return BUDGETS.major.max;
  return b.max;
}

const allowed = (obj, code) => Boolean(obj && obj.exceptions && obj.exceptions[code]);

// Every hard error and every soft style flag of a chapter. An error with an approved exception is left out.
function mechanicalAll(chapter, activeBannedWords) {
  const out = [];
  let longSeen = false;
  for (const scene of chapter?.scenes || []) {
    const lines = scene.lines || [];
    if (!lines.length) continue;
    const count = spokenCount(scene);
    const isLong = count >= BUDGETS.turning.min && count <= LINE_CAP_CEILING;
    const speakers = (scene?.ledger?.who || []).map((w) => (typeof w === 'string' ? w : w?.name)).filter(Boolean);
    const cooldown = cooldownFor(chapter, scene.id).groups;
    const errors = lintScene(lines, activeBannedWords, { budgetMax: sceneBudgetMax(scene), extraLong: isLong && longSeen, chapterNumber: chapter?.number, speakers, cooldown });
    if (isLong) longSeen = true;
    for (const e of errors) {
      const line = lines[e.lineIndex];
      const scope = e.ex === 'ACTION_LINE' ? 'line' : e.ex ? 'scene' : null;
      if (scope && allowed(scope === 'line' ? line : scene, e.ex)) continue;
      out.push({
        sceneKey: scene.id,
        sceneId: scene.sceneId,
        title: scene.title,
        lineId: line?.id || '',
        lineIndex: e.lineIndex,
        speaker: e.speaker,
        code: e.code,
        message: e.message,
        ex: e.ex || null,
        exScope: scope,
        soft: Boolean(e.soft),
      });
    }
  }
  return out;
}

// Stage 5A blocks only on BLOCKED errors (ssarch1 contract). Every WARNING never blocks.
export function mechanicalCheck(chapter, activeBannedWords) {
  return mechanicalAll(chapter, activeBannedWords).filter((e) => !e.soft);
}

// The soft style flags of a chapter (fourth-wall terms, babe and nickname overuse, AI crutches, repeated openers, staccato).
// Listed in 5A, never blocking.
export function styleFlags(chapter, activeBannedWords) {
  return mechanicalAll(chapter, activeBannedWords).filter((e) => e.soft);
}
