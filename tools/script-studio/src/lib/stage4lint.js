// The expanded deterministic linter of the Stage 4 pipeline (Step 3, local code, zero tokens) and the part of Pass 5A that
// shares it. Pure functions. Every rule returns { lineIndex (0-based), speaker, code, message, soft }.
//   soft: false  a hard lock (engine, canon or character): it blocks 5A like every other mechanical error.
//   soft: true   a style flag: it goes to the Critic and is listed in 5A, but never blocks approval.
// The older rules (115 characters, em dashes, TNB, Nara, banned words, no same speaker twice) stay in lint.js.

// Literal world-breaking game jargon in spoken dialogue. A grounded gamer analogy ("gamer instinct", "pattern") is not a term
// here and passes.
export const FOURTH_WALL_TERMS = ['map', 'maps', 'boss', 'level', 'NPC', 'quest', 'checkpoint', 'cutscene', 'HP', 'XP'];
export const GROUNDED_GAMER_OK = ['gamer instinct', 'pattern'];

// Direct-address nicknames. TNB's "babe" has its own ratio rule.
export const NICKNAMES = ['babe', 'tata', 'cozy', 'brother', 'mom', 'dad', 'buddy', 'kiddo', 'sweetie', 'honey', 'sweetheart'];

// Words that open lines naturally; the same speaker opening two lines with one of them is not a crutch.
const OPENER_OK = new Set(['i', 'the', 'a', 'it', 'you', 'we', 'my']);

const CRUTCHES = [
  { re: /\bwell,?\s+well,?\s+well\b/i, label: '"Well, well, well"' },
  { re: /\bfirst\b[\s\S]*\bsecond\b/i, label: '"First... Second..." listing' },
  { re: /\bwait,?\s+hold on\b/i, label: '"Wait, hold on"' },
];
const TRANSITION_OPENER = /^\s*["'(]*(still|anyway|maybe)\b/i;

const FAMILY = ['tom', 'tnb', 'grace', 'rose', 'amy', 'boppy', 'deedee', 'justin', 'olivia', 'nara', 'ellie', 'aunt ellie'];

const NOUN_S_DET = '(?:the|this|a|an|my|your|our|his|her|their|some|every|each)';
const NOUN_S_AFTER = "(?:not|a|an|the|so|too|very|really|still|just|already|about|going|been|got|gotten|done|broken|stuck|ready|empty|full|gone|wrong|[a-z]{2,}(?:ing|ed))";
const NOUN_S_EXEMPT = new Set(['it', 'he', 'she', 'that', 'there', 'here', 'what', 'who', 'where', 'how', 'when', 'why', 'let', 'one', 'this', 'everyone', 'everybody', 'someone', 'somebody', 'nobody', 'nothing', 'something', 'everything', 'anything', 'anyone']);

const lower = (s) => String(s || '').trim().toLowerCase();
const firstWord = (text) => {
  const m = String(text || '').toLowerCase().match(/[a-z0-9']+/);
  return m ? m[0] : '';
};
const hasWord = (text, w) => new RegExp(`(?:^|[^a-z0-9'])${w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?=$|[^a-z0-9'])`, 'i').test(String(text || ''));

// A common noun in a "'s" contraction of "is" or "has" ("the washer's broken"). Names and pronouns are exempt, and so is a
// plain possessive ("the washer's lid"). stage4pipe2: a capitalized noun that opens a sentence counts too ("Door's right
// there" reads "Door is"), unless it is a name, a family word or a pronoun.
const NOUN_S_START_AFTER = "(?:right\\s+(?:there|here|behind|over|outside|next|in|by)|there|here|open|closed|locked|stuck|frozen|broken|empty|full|gone|done|not|still|already|just|really|so|too|very|ready|coming|going|been|got|gotten|[a-z]{2,}ing)";
const NAME_EXEMPT = new Set([...FAMILY, 'mom', 'dad', 'nana', 'grandma', 'grandpa', 'uncle', 'aunt', 'tata', 'bernadette', 'chester', 'clara', 'julian', 'vance', 'marlowe', 'michael', 'lachlan', 'isla', 'jojo', 'ilan', 'bobby', 'pip', 'moss', 'dot', 'cathy', 'today', 'tonight', 'tomorrow', 'yesterday']);
export function commonNounContractions(text) {
  const out = [];
  const src = String(text || '');
  const re = new RegExp(`\\b${NOUN_S_DET}\\s+(?:[a-z]+\\s+)?([a-z]+)['\\u2019]s\\s+${NOUN_S_AFTER}\\b`, 'gi');
  let m;
  while ((m = re.exec(src))) {
    const head = m[1].toLowerCase();
    if (!NOUN_S_EXEMPT.has(head)) out.push(`${m[1]}'s`);
  }
  const start = new RegExp(`(?:^|[.?!]\\s+)["'(]*([A-Z][a-z]+)['\\u2019]s\\s+${NOUN_S_START_AFTER}\\b`, 'g');
  while ((m = start.exec(src))) {
    const head = m[1].toLowerCase();
    if (!NOUN_S_EXEMPT.has(head) && !NAME_EXEMPT.has(head) && !out.includes(`${m[1]}'s`)) out.push(`${m[1]}'s`);
  }
  return out;
}

// The Voice Sheet's word for the frozen dragonfly's prison is "cube". Spoken dialogue never says "orange block", even when a
// Stage 2 or 3 summary says "block" (stage4pipe2).
export const ORANGE_BLOCK = /\borange\s+blocks?\b/i;

export function sentenceBreaks(text) {
  return (String(text || '').match(/[.?!]+(?=\s|$)/g) || []).length;
}

// The new rules over one scene's lines. `opts.chapterNumber` is unused here (camera is handled with the banned words).
export function stage4Rules(lines) {
  const out = [];
  const push = (i, code, message, soft) => {
    if (!out.some((e) => e.lineIndex === i && e.code === code)) out.push({ lineIndex: i, speaker: lines[i].speaker || '', code, message, soft });
  };
  const spoken = lines.map((l, i) => ({ l, i })).filter(({ l }) => (l.type || 'dialogue') === 'dialogue');

  // ---- per line
  for (const { l, i } of spoken) {
    const text = l.text || '';
    const who = lower(l.speaker);

    for (const t of FOURTH_WALL_TERMS) {
      if (hasWord(text, t)) {
        push(i, 'FOURTH_WALL', `Fourth-wall game term "${t}" in spoken dialogue. Say it as a person in the world would (a grounded gamer analogy such as "gamer instinct" or "pattern" is fine)`, true);
        break;
      }
    }
    for (const c of CRUTCHES) if (c.re.test(text)) push(i, 'AI_CRUTCH', `AI cadence crutch: ${c.label}. Say it the way this character would`, true);
    const lead = text.match(TRANSITION_OPENER);
    if (lead) push(i, 'AI_CRUTCH', `Residual transition opener "${lead[1]}...". Start on the thought itself`, true);
    if (sentenceBreaks(text) >= 4) push(i, 'STACCATO', `Staccato plot-cramming: ${sentenceBreaks(text)} sentence breaks in one line. One thought per line`, true);

    if (ORANGE_BLOCK.test(text)) push(i, 'ORANGE_CUBE', 'Say "orange cube", never "orange block" (Voice Sheet), even when the summary says block', false);
    const nouns = commonNounContractions(text);
    if (nouns.length) push(i, 'COMMON_NOUN_S', `Common-noun 's contraction (${nouns.join(', ')}). Write it out ("the washer is"), or use a plain possessive`, false);

    if (who === 'tom') {
      if (/\bboom\b/i.test(text)) push(i, 'TOM_BAN', 'Tom never says "boom"', false);
      const rel = text.match(/\b(good lord|dear lord|oh lord|ascended|pray(?:s|ed|ing)?)\b/i);
      if (rel) push(i, 'TOM_BAN', `Tom never uses religious exclamations ("${rel[1]}")`, false);
      if (/(^|\s)[;:]-?[)(DPp](?=\s|$|[.,!?])/.test(text)) push(i, 'TOM_BAN', 'Tom never speaks an emoticon (;) :) :D)', false);
    }
    if (who === 'deedee' && /\b(gorgeous|handsome)\b/i.test(text)) {
      const prev = [...spoken].reverse().find((s) => s.i < i);
      const next = spoken.find((s) => s.i > i);
      const addressee = lower((prev || next || {}).l?.speaker);
      if (!addressee || !FAMILY.includes(addressee)) push(i, 'DEEDEE_PETNAME', `Deedee never calls a stranger or an enemy "gorgeous" or "handsome" (this line answers ${(prev || next || {}).l?.speaker || 'nobody'})`, false);
    }
  }

  // ---- direct address
  const tnb = spoken.filter(({ l }) => lower(l.speaker) === 'tnb');
  const babes = tnb.filter(({ l }) => hasWord(l.text, 'babe'));
  const allowed = spoken.length <= 4 ? 1 : Math.max(1, Math.floor(0.25 * tnb.length));
  babes.slice(allowed).forEach(({ i }) => push(i, 'BABE_OVERUSE', spoken.length <= 4 ? 'TNB says "babe" more than once in a short scene. Once at most' : `TNB says "babe" in more than 25% of his lines (${babes.length} of ${tnb.length}). Cut it back`, true));

  const bySpeaker = new Map();
  for (const s of spoken) {
    const k = lower(s.l.speaker);
    if (!bySpeaker.has(k)) bySpeaker.set(k, []);
    bySpeaker.get(k).push(s);
  }
  for (const list of bySpeaker.values()) {
    for (let n = 1; n < list.length; n++) {
      for (const nick of NICKNAMES) {
        if (hasWord(list[n - 1].l.text, nick) && hasWord(list[n].l.text, nick)) {
          push(list[n].i, 'NICKNAME_REPEAT', `${list[n].l.speaker} uses the nickname "${nick}" in back-to-back lines. Once is warm, twice is a tic`, true);
          break;
        }
      }
    }
    // the same starting word on 2 or more of one speaker's lines
    const seen = new Map();
    for (const { l, i } of list) {
      const w = firstWord(l.text);
      if (!w || OPENER_OK.has(w)) continue;
      if (seen.has(w)) push(i, 'REPEAT_OPENER', `${l.speaker} already opened a line with "${w}" in this scene. Open on something different`, true);
      else seen.set(w, i);
    }
  }
  return out;
}
