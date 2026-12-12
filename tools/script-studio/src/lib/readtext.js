// Read view documents and their copy text for Stages 1 to 5 and Read Mode.
// Every document is a list of blocks. The Read screen draws the blocks and the Copy buttons print the same blocks as plain
// text, so what is read is exactly what is pasted. Pure functions only (no React), so Node tests can run them.
import { effectivePrior, beatBullets, beatJoins, beatText, ledgerOf, budgetOf, roomLabel, chainStates, architectOf } from './pipeline.js';
import { EXCEPTIONS, LENGTH_TIERS, ZONES, BUDGETS } from './constants.js';
import { parseLens } from './lens.js';
import { DIRECTION_PRESETS } from './direction.js';

const flat = (s) => String(s ?? '').replace(/\s+/g, ' ').trim();
const nameOf = (sc) => flat(sc?.location) || flat(sc?.mapId);

// Blocks: title, h (bold: a Markdown bold header), label (a small heading above a paragraph), meta, p, b (bullet), tag,
// d (dialogue line), n (action or other line), note (a quiet line), gap.
export const toText = (blocks) => {
  const out = [];
  for (const b of blocks) {
    if (b.k === 'gap') out.push('');
    else if (b.k === 'title') out.push(`# ${b.text}`);
    else if (b.k === 'h') out.push(b.bold ? `**${b.text}**` : b.text);
    else if (b.k === 'label') out.push(`${b.text}:`);
    else if (b.k === 'b') out.push(`- ${b.text}`);
    else if (b.k === 'd') out.push(dialogueText(b));
    else if (b.k === 'n') out.push(`[${b.tag}]${b.speaker ? ` ${b.speaker} -` : ''} ${b.text}`);
    else out.push(b.text);
  }
  return out.join('\n').replace(/\n{3,}/g, '\n\n').trim();
};

export const dialogueText = (b) =>
  `${(b.speaker || 'SPEAKER').toUpperCase()}${b.mood ? ` (${b.mood})` : ''}: ${b.text}${b.lens ? ` [Lens: ${b.lens}]` : ''}`;

const withGaps = (parts) => parts.flatMap((p, i) => (i ? [{ k: 'gap' }, ...p] : p));

// ---------------------------------------------------------------------------
// Stage 0: Chapter Architect (ssarch1)
// ---------------------------------------------------------------------------
export function stage0Doc(chapter) {
  const a = architectOf(chapter);
  const tier = LENGTH_TIERS[a.lengthTier];
  const b = [{ k: 'title', text: `${chapter.label}: ${chapter.title} (Chapter Architect)` }];
  b.push({ k: 'label', text: 'Starter' }, { k: 'p', text: flat(a.starter) || '(empty)' });
  b.push({ k: 'meta', text: `Length tier: ${tier.label}, ${tier.min} to ${tier.max} conversations, at most ${tier.majorMax} major scenes` });
  if (flat(a.mustHitNotes)) b.push({ k: 'label', text: 'Must-hit notes' }, { k: 'p', text: flat(a.mustHitNotes) });
  if (flat(a.expandedPremise)) b.push({ k: 'label', text: 'Expanded premise' }, { k: 'p', text: flat(a.expandedPremise) });
  if (a.canonLocks) {
    const l = a.canonLocks;
    b.push({ k: 'h', bold: true, text: 'Canon Locks' });
    b.push({ k: 'b', text: `Region: ${l.region || '(not stated)'}` });
    b.push({ k: 'b', text: `Candidate maps: ${(l.candidateMaps || []).join(', ') || '(none)'}` });
    b.push({ k: 'b', text: `Expected party and joins: ${(l.expectedPartyAndJoins || []).join('; ') || '(none)'}` });
    b.push({ k: 'b', text: `Block object: ${l.blockObject || '(not stated)'}` });
    b.push({ k: 'b', text: `Boss and coin: ${l.bossAndCoin || '(not stated)'}` });
    b.push({ k: 'b', text: `Knowledge ceiling: ${l.knowledgeCeiling || '(not stated)'}` });
    for (const d of l.canonDivergences || []) b.push({ k: 'note', text: `${a.acknowledged.includes(d) ? 'Acknowledged' : 'WARNING (Not Blocked)'}: ${d}` });
  }
  if (!a.spine.length) {
    b.push({ k: 'note', text: 'No pacing spine yet.' });
    return b;
  }
  for (const z of ZONES) {
    const slots = a.spine.filter((s) => Number(s.zone) === z.n);
    if (!slots.length) continue;
    b.push({ k: 'h', bold: true, text: `Zone ${z.n}: ${z.label}` });
    for (const s of slots) {
      b.push({ k: 'b', text: `${s.slotNumber}. ${s.beatRole || '(no role)'} | ${s.mapId || '(no map)'} | ${BUDGETS[s.targetBudget]?.label || ''} lines${s.joins.length ? ` | joins: ${s.joins.join(', ')}` : ''}. ${s.plotTurnSummary}` });
    }
  }
  return b;
}

// ---------------------------------------------------------------------------
// Stage 1: Story Break
// ---------------------------------------------------------------------------
export function stage1Doc(chapters, chapter) {
  const prior = effectivePrior(chapters, chapter);
  const b = [{ k: 'title', text: `${chapter.label}: ${chapter.title} (Story Break)` }];
  const priorLines = [
    prior.location && `Location: ${flat(prior.location)}`,
    prior.hook && `Hook: ${flat(prior.hook)}`,
    prior.party && `Party: ${flat(prior.party)}`,
    ...String(prior.known || '').split(/\r?\n/).map(flat).filter(Boolean).map((x) => `Known: ${x}`),
  ].filter(Boolean);
  b.push({ k: 'gap' }, { k: 'label', text: 'Prior Chapter Ending State' });
  if (priorLines.length) priorLines.forEach((t) => b.push({ k: 'b', text: t }));
  else b.push({ k: 'note', text: '(not set)' });
  b.push({ k: 'gap' }, { k: 'label', text: 'Chapter Arc Goal' }, { k: 'p', text: flat(chapter.purpose) || '(not set)' }, { k: 'gap' });
  const cut = String(chapter.pipeline?.endingCutscene || '').split(/\r?\n/).map(flat).filter(Boolean);
  if (cut.length) {
    b.push({ k: 'label', text: 'Chapter Ending Cutscene / Outgoing State (silent)' });
    cut.forEach((t) => b.push({ k: 'b', text: t }));
    b.push({ k: 'gap' });
  }
  const beats = chapter.pipeline?.beats || [];
  if (!beats.length) b.push({ k: 'note', text: 'No beat cards yet.' });
  beats.forEach((beat, i) => {
    if (i) b.push({ k: 'gap' });
    b.push({ k: 'h', bold: true, text: `${i + 1}. ${flat(beat.header) || 'Untitled beat'}` });
    beatBullets(beat).forEach((x) => b.push({ k: 'b', text: x }));
    const joins = beatJoins(beat);
    if (joins.length) b.push({ k: 'tag', text: `[Join: ${joins.join(', ')}]` });
    for (const code of Object.keys(beat.exceptions || {})) b.push({ k: 'note', text: `(Approved exception: ${EXCEPTIONS[code] || code})` });
  });
  return b;
}

// ---------------------------------------------------------------------------
// Stage 2: Step Outline
// ---------------------------------------------------------------------------
export function stage2Doc(chapter) {
  const beatById = new Map((chapter.pipeline?.beats || []).map((x) => [x.id, x]));
  const states = chainStates(chapter);
  const b = [{ k: 'title', text: `${chapter.label}: ${chapter.title} (Step Outline)` }];
  if (!chapter.scenes.length) b.push({ k: 'gap' }, { k: 'note', text: 'No scene rows yet.' });
  chapter.scenes.forEach((sc, i) => {
    const row = ledgerOf(sc);
    const bd = budgetOf(sc);
    const beat = beatById.get(sc.beatId);
    const single = flat(row.singleBeat);
    const bullets = beat && (!single || single === flat(beatText(beat))) ? beatBullets(beat) : single ? [single] : [];
    const way = flat(row.wayfinding);
    const turning = Boolean(sc.turningPoint) && row.budget === 'turning';
    b.push({ k: 'gap' }, { k: 'h', text: `${i + 1}. ${sc.sceneId}  ${flat(sc.title) || 'Untitled'}${nameOf(sc) ? `  (${nameOf(sc)})` : ''}` });
    b.push({
      k: 'meta',
      text: [
        `Cast: ${row.who.length ? row.who.map((w) => w.name).join(', ') : 'none yet'}`,
        `Joins: ${row.joins.length ? row.joins.join(', ') : 'none'}`,
        `Line Budget: ${turning ? 'Turning Point, ' : ''}${bd.min} to ${bd.max} lines`,
      ].join(' | '),
    });
    if (bullets.length) bullets.forEach((x) => b.push({ k: 'b', text: x }));
    else b.push({ k: 'note', text: 'No beat yet.' });
    if (way && !/^stay in current area$/i.test(way)) b.push({ k: 'p', text: `Wayfinding: ${way}` });
    if (row.newFacts.length) b.push({ k: 'p', text: `New Facts: ${row.newFacts.map(flat).join('; ')}` });
    const out = states[i]?.out;
    if (out) b.push({ k: 'p', text: `State Carried Out: ${out.location || 'location not set'}. Party: ${out.party.length ? out.party.join(', ') : 'none'}.` });
  });
  return b;
}

// ---------------------------------------------------------------------------
// Stage 3: Functional Pass
// ---------------------------------------------------------------------------
export function stage3Doc(chapter) {
  const b = [{ k: 'title', text: `${chapter.label}: ${chapter.title} (Functional Pass)` }];
  if (!chapter.scenes.length) b.push({ k: 'gap' }, { k: 'note', text: 'No scenes yet.' });
  chapter.scenes.forEach((sc, i) => {
    b.push({ k: 'gap' }, { k: 'h', text: `${i + 1}. ${nameOf(sc) || sc.sceneId}: ${flat(sc.title) || 'Untitled'}` }, { k: 'p', text: flat(sc.summary) || '(no summary yet)' });
  });
  return b;
}

// ---------------------------------------------------------------------------
// Stage 4: Script Draft (also Read Mode)
// ---------------------------------------------------------------------------
export function lineBlock(line) {
  if ((line.type || 'dialogue') === 'dialogue') {
    const lens = parseLens(line.lens);
    return { k: 'd', speaker: flat(line.speaker), mood: line.mood && line.mood !== 'none' ? line.mood : '', text: flat(line.text), lens: lens ? lens.label : '', locked: Boolean(line.locked) };
  }
  return { k: 'n', tag: String(line.type || 'action').toUpperCase().replace('_', ' '), speaker: flat(line.speaker), text: flat(line.text), locked: Boolean(line.locked) };
}

export function sceneHeaderBlocks(sc, number) {
  const b = [{ k: 'h', text: `${number ? `${number}. ` : ''}${sc.sceneId}  ${flat(sc.title) || 'Untitled'}${nameOf(sc) ? `  (${nameOf(sc)})` : ''}` }];
  if (flat(sc.summary)) b.push({ k: 'p', text: flat(sc.summary) });
  return b;
}

export function sceneScript(sc, number) {
  const b = sceneHeaderBlocks(sc, number);
  b.push({ k: 'gap' });
  if (!sc.lines.length) b.push({ k: 'note', text: '(no lines yet)' });
  sc.lines.forEach((ln) => b.push(lineBlock(ln)));
  return b;
}

export function chapterScript(chapter) {
  return [{ k: 'title', text: `${chapter.label}: ${chapter.title}` }, { k: 'gap' }, ...withGaps(chapter.scenes.map((sc, i) => sceneScript(sc, i + 1)))];
}

// Copy Scene + Context: the scene's Stage 2 and 3 plan, the active Rewrite Direction and Delivery Lenses, then the lines.
export function sceneContextDoc(chapter, sc, direction) {
  const idx = chapter.scenes.findIndex((s) => s.id === sc.id);
  const row = ledgerOf(sc);
  const bd = budgetOf(sc);
  const beat = (chapter.pipeline?.beats || []).find((x) => x.id === sc.beatId);
  const single = flat(row.singleBeat);
  const bullets = beat && (!single || single === flat(beatText(beat))) ? beatBullets(beat) : single ? [single] : [];
  const way = flat(row.wayfinding);
  const b = [{ k: 'title', text: `${chapter.label}: ${chapter.title}` }, { k: 'gap' }, ...sceneHeaderBlocks(sc, idx + 1), { k: 'gap' }, { k: 'label', text: 'Plan (Stages 2 and 3)' }];
  b.push({ k: 'b', text: `Cast: ${row.who.length ? row.who.map((w) => w.name).join(', ') : 'none yet'}` });
  b.push({ k: 'b', text: `Joins: ${row.joins.length ? row.joins.join(', ') : 'none'}` });
  b.push({ k: 'b', text: `Line Budget: ${bd.min} to ${bd.max} lines` });
  bullets.forEach((x) => b.push({ k: 'b', text: `Beat: ${x}` }));
  if (way && !/^stay in current area$/i.test(way)) b.push({ k: 'b', text: `Wayfinding: ${way}` });
  if (row.newFacts.length) b.push({ k: 'b', text: `New Facts: ${row.newFacts.map(flat).join('; ')}` });
  const chosen = (direction?.pills || []).map((id) => DIRECTION_PRESETS.find((p) => p.id === id)).filter(Boolean);
  const note = flat(direction?.note);
  b.push({ k: 'gap' }, { k: 'label', text: 'Rewrite Direction' });
  if (chosen.length || note) {
    if (chosen.length) b.push({ k: 'b', text: `Tone: ${chosen.map((p) => p.label).join(', ')}` });
    if (note) b.push({ k: 'b', text: `Note: ${note}` });
  } else b.push({ k: 'note', text: 'None set.' });
  const lenses = [];
  sc.lines.forEach((ln, i) => {
    const lens = (ln.type || 'dialogue') === 'dialogue' ? parseLens(ln.lens) : null;
    if (lens) lenses.push(`L${i + 1} (${flat(ln.speaker) || 'speaker'}): ${lens.label}`);
  });
  b.push({ k: 'gap' }, { k: 'label', text: 'Delivery Lenses' });
  if (lenses.length) lenses.forEach((t) => b.push({ k: 'b', text: t }));
  else b.push({ k: 'note', text: 'All lines on Auto (Character Default).' });
  b.push({ k: 'gap' }, { k: 'label', text: 'Dialogue' });
  if (!sc.lines.length) b.push({ k: 'note', text: '(no lines yet)' });
  sc.lines.forEach((ln) => b.push(lineBlock(ln)));
  return b;
}

// ---------------------------------------------------------------------------
// Stage 5: Polish & QA, one sub-tab at a time ('a' mechanical, 'b' logic and continuity, 'c' punch-up)
// ---------------------------------------------------------------------------
export const STAGE5_TITLES = { a: '5A Mechanical Check', b: '5B Logic & Continuity', c: '5C Comedy & Warmth Punch-Up' };

export function stage5Doc(chapter, sub, mech = [], linesSig = null) {
  const b = [{ k: 'title', text: `${chapter.label}: ${chapter.title} (${STAGE5_TITLES[sub] || STAGE5_TITLES.a})` }];
  if (sub === 'a') {
    b.push({ k: 'gap' });
    if (!mech.length) b.push({ k: 'p', text: 'No mechanical errors. Every written scene passes the 5A rules.' });
    chapter.scenes.forEach((sc, i) => {
      const errs = mech.filter((e) => e.sceneKey === sc.id);
      if (!errs.length) return;
      b.push({ k: 'h', text: `${i + 1}. ${sc.sceneId}  ${flat(sc.title) || 'Untitled'}` });
      errs.forEach((e) => b.push({ k: 'b', text: `L${e.lineIndex + 1} (${e.speaker || 'n/a'}): ${e.message}` }));
      b.push({ k: 'gap' });
    });
  } else if (sub === 'b') {
    chapter.scenes.forEach((sc, i) => {
      b.push({ k: 'gap' }, { k: 'h', text: `${i + 1}. ${sc.sceneId}  ${flat(sc.title) || 'Untitled'}` });
      if (!sc.audit) {
        b.push({ k: 'note', text: sc.lines.length ? 'Not audited yet.' : '(no lines yet)' });
        return;
      }
      const issues = sc.audit.issues || [];
      b.push({ k: 'p', text: issues.length ? `Audit: ${issues.length} flag${issues.length === 1 ? '' : 's'}.` : 'Audit: pass. No flags.' });
      issues.forEach((x) => b.push({ k: 'b', text: `${x.lineNumber ? `L${x.lineNumber}` : 'Scene'} (${x.mode || 'flag'}): ${flat(x.problem)}${x.fix ? ` Suggested fix: ${flat(x.fix)}` : ''}` }));
      b.push({ k: 'label', text: 'Lines' });
      sc.lines.forEach((ln, li) => b.push({ ...lineBlock(ln), flagged: issues.some((x) => x.lineNumber === li + 1) }));
    });
  } else {
    let any = false;
    chapter.scenes.forEach((sc, i) => {
      const pu = sc.punchUp && (!linesSig || sc.punchUp.base === linesSig(sc.lines)) ? sc.punchUp : null;
      if (!pu) return;
      any = true;
      b.push({ k: 'gap' }, { k: 'h', text: `${i + 1}. ${sc.sceneId}  ${flat(sc.title) || 'Untitled'}` });
      sc.lines.forEach((ln, li) => {
        const p = pu.lines[li];
        const before = lineBlock(ln);
        if (!p || before.k !== 'd' || flat(p.text) === before.text) {
          b.push({ ...before, unchanged: true });
          return;
        }
        b.push({ k: 'label', text: `L${li + 1} before` }, before, { k: 'label', text: `L${li + 1} after` }, { ...before, text: flat(p.text), mood: p.mood && p.mood !== 'none' ? p.mood : before.mood, lens: '' });
      });
    });
    if (!any) b.push({ k: 'gap' }, { k: 'p', text: 'No punch-up to compare yet.' });
  }
  return b;
}
