// Script Studio pipeline rules, tested in plain Node (no browser, no network).
// Run from the repo root: node tools/script-studio/pipeline_test.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const lib = (f) => import(path.join(here, 'src/lib', f));
const P = await lib('pipeline.js');
const V = await lib('vault.js');
const PR = await lib('prompts.js');
const L = await lib('lint.js');
const S = await lib('storage.js');
const RUN = await lib('runners.js');
const S4 = await lib('stage4.js');
const CR = await lib('critic.js');
const C = await lib('constants.js');
const PRV = await lib('providers.js');
const AU = await lib('audits.js');

let fails = 0;
function check(ok, msg) {
  console.log((ok ? 'PASS ' : 'FAIL ') + msg);
  if (!ok) fails++;
}
async function throws(fn, re, msg) {
  try {
    await fn();
    check(false, `${msg} (did not throw)`);
  } catch (e) {
    check(re.test(e.message), `${msg}: ${e.message.slice(0, 150)}`);
  }
}

const vaultDir = path.join(here, '../../script-studio/reference-vault');
const realDocs = () => fs.readdirSync(vaultDir).map((n) => ({ id: n, name: n, content: fs.readFileSync(path.join(vaultDir, n), 'utf8'), inject: true }));
const maps = V.extractPlayableMaps(realDocs());
const line = (speaker, text, extra = {}) => ({ id: `l${Math.random()}`, type: 'dialogue', speaker, mood: 'none', text, locked: false, ...extra });
const row = (i, over = {}) => ({
  title: `Scene ${i}`,
  mapId: 'lofts',
  who: [{ name: 'Tom', why: 'He is the player.' }, { name: 'TNB', why: 'He lives here.' }],
  singleBeat: `Beat ${i} lands.`,
  join: 'None',
  budget: 'standard',
  wayfinding: 'Stay in current area',
  newFacts: [`Fact ${i}.`],
  leaves: [],
  ...over,
});
function chapterWith(n = 3) {
  let ch = { id: 'ch2', number: 2, label: 'Chapter 2', title: 'Chapter 2', purpose: 'Tom finds purple smog on his street.', disabledBannedWords: [], scenes: [], pipeline: P.emptyPipeline() };
  ch = P.setPrior(ch, { location: 'The Square', hook: 'TNB texted Tom to come to the loft', party: 'Tom', known: 'A dragonfly is frozen in an orange cube.' });
  ch = P.setBeats(ch, Array.from({ length: n }, (_, i) => `Story moment ${i + 1}.`));
  return ch;
}
const card = (header, bullets, joins = []) => ({ header, bullets: Array.isArray(bullets) ? bullets : [bullets], joins });
const setJoins = (ch, i, joins) => P.updateBeat(ch, ch.pipeline.beats[i].id, { joins });
function fullChapter(n = 3) {
  let ch = P.approveStage(chapterWith(n), 'break');
  ch = P.applyOutline(ch, Array.from({ length: n }, (_, i) => row(i + 1, i === 1 ? { mapId: 'jpark' } : {})), maps);
  ch = P.approveStage(ch, 'outline');
  for (const sc of ch.scenes) ch = P.applySummary(ch, sc.id, `Scene ${sc.sceneId} moves the story.`);
  ch = P.approveStage(ch, 'functional');
  for (const sc of ch.scenes) ch = P.applyDraft(ch, sc.id, [line('Tom', "Is the sky supposed to be purple?"), line('TNB', "It's been like that since Tuesday.")]);
  return ch;
}

// ---------------------------------------------------------------------------
console.log('\n# 1. Stage gating');
{
  let ch = chapterWith(3);
  let st = P.stageStatus(ch);
  check(st.break === 'progress' && st.outline === 'locked' && st.functional === 'locked' && st.draft === 'locked' && st.polish === 'locked', 'a fresh chapter: Stage 1 In Progress, Stages 2 to 5 Locked');
  check(P.generateGate(ch, 'break').ok, 'Stage 1 may generate');
  check(!P.generateGate(ch, 'outline').ok && /Stage 1 \(Story Break\) is not approved/.test(P.generateGate(ch, 'outline').reason), 'Stage 2 cannot generate until Stage 1 is approved: ' + P.generateGate(ch, 'outline').reason);
  check(!P.generateGate(ch, 'draft').ok, 'Stage 4 cannot generate while upstream is open');
  ch = P.approveStage(ch, 'break');
  st = P.stageStatus(ch);
  check(st.break === 'approved' && st.outline === 'progress' && st.functional === 'locked', 'approving Stage 1 opens Stage 2 only');
  check(!P.generateGate(ch, 'break').ok && /approved and locked/.test(P.generateGate(ch, 'break').reason), 'an approved stage is locked against regeneration until it is unlocked');
  check(P.generateGate(ch, 'outline').ok && !P.generateGate(ch, 'functional').ok, 'Stage 2 opens, Stage 3 stays closed');
  ch = P.applyOutline(ch, [row(1), row(2, { mapId: 'jpark' }), row(3, { mapId: 'jpark' })], maps);
  check(P.validateOutline(ch, maps).errors.length === 0, 'a clean outline has no approval errors');
  ch = P.approveStage(ch, 'outline');
  check(P.generateGate(ch, 'functional').ok && !P.generateGate(ch, 'draft').ok, 'Stage 3 opens after Stage 2, Stage 4 still closed');
  for (const sc of ch.scenes) ch = P.applySummary(ch, sc.id, 'Tom learns where the smog comes from.');
  ch = P.approveStage(ch, 'functional');
  st = P.stageStatus(ch);
  check(P.generateGate(ch, 'draft').ok && st.draft === 'progress' && st.polish === 'locked', 'Stage 4 opens after Stage 3; Stage 5 stays Locked until a scene is locked');
  for (const sc of ch.scenes) ch = P.setSceneLock(P.applyDraft(ch, sc.id, [line('Tom', 'Hi.'), line('TNB', 'Hey.')]), sc.id, true);
  st = P.stageStatus(ch);
  check(st.draft === 'approved' && st.polish === 'progress', 'every scene locked: Stage 4 Approved, Stage 5 In Progress');
  for (const sc of ch.scenes) ch = P.applyAudit(ch, sc.id, []);
  check(P.stageStatus(ch, 0).polish === 'approved' && P.stageStatus(ch, 2).polish === 'progress', 'Stage 5 is Approved only with zero mechanical errors and every audit passed');
}

// ---------------------------------------------------------------------------
console.log('\n# 2. Non-destructive unlock and Out of Sync');
{
  let ch = fullChapter(3);
  const before = JSON.stringify(ch.scenes.map((s) => s.lines.map((l) => l.text)));
  check(P.syncReport(ch).every((r) => r.ledger === 'ok' && r.summary === 'ok' && r.draft === 'drafted'), 'a finished chapter is fully in sync');
  ch = P.unlockStage(ch, 'break');
  check(P.stageStatus(ch).break === 'progress' && P.syncReport(ch).every((r) => r.draft === 'drafted'), 'unlocking Stage 1 alone flags nothing');
  check(!P.generateGate(ch, 'draft').ok, 'while Stage 1 is unlocked, Stage 4 cannot generate');
  const beat2 = ch.pipeline.beats[1];
  ch = P.updateBeat(ch, beat2.id, 'A different story moment.');
  let rep = P.syncReport(ch);
  check(rep[1].ledger === 'stale' && rep[1].summary === 'stale' && rep[1].draft === 'stale', 'editing beat 2 marks scene 2 Out of Sync in Stages 2, 3 and 4');
  check(rep[0].draft === 'drafted' && rep[2].draft === 'drafted' && rep[0].ledger === 'ok' && rep[2].ledger === 'ok', 'only the affected scene is flagged (scenes 1 and 3 stay in sync)');
  check(JSON.stringify(ch.scenes.map((s) => s.lines.map((l) => l.text))) === before, 'no drafted dialogue was deleted or changed');
  let st = P.stageStatus(P.approveStage(ch, 'break'));
  check(st.outline === 'outofsync' && st.functional === 'outofsync' && st.draft === 'outofsync', 'the stage pills show Out of Sync');
  check(!P.generateGate(P.approveStage(ch, 'break'), 'functional').ok, 'a stage downstream of an Out of Sync stage cannot generate');
  ch = P.updateBeat(ch, beat2.id, { bullets: beat2.bullets });
  check(P.syncReport(ch).every((r) => r.draft === 'drafted'), 'putting the beat back the way it was clears the flag (it is worked out, not stored)');
  ch = P.updateBeat(ch, beat2.id, 'A different story moment.');
  ch = P.markRowSynced(ch, ch.scenes[1].id);
  rep = P.syncReport(ch);
  check(rep[1].ledger === 'ok' && P.ledgerOf(ch.scenes[1]).singleBeat === P.beatText(ch.pipeline.beats[1]), 'marking the row up to date takes the card\'s new words as its Single Beat');
  check(rep[1].summary === 'stale' && rep[1].draft === 'stale' && rep[0].summary === 'ok', 'the summary and draft written for the old beat still wait for a look');
  ch = P.markDraftSynced(P.markSummarySynced(ch, ch.scenes[1].id), ch.scenes[1].id);
  check(P.syncReport(ch).every((r) => r.draft === 'drafted' && r.summary === 'ok'), 'marking them up to date clears the scene');

  // an edit in Stage 2 flags Stage 3 and 4 of that scene only
  ch = P.editRow(ch, ch.scenes[2].id, { singleBeat: 'Something else entirely.' }, maps);
  rep = P.syncReport(ch);
  check(rep[2].ledger === 'ok' && rep[2].summary === 'stale' && rep[2].draft === 'stale' && rep[0].summary === 'ok' && rep[1].summary === 'ok', 'editing row 3 flags only scene 3 in Stages 3 and 4');
  ch = P.applySummary(ch, ch.scenes[2].id, 'A new summary.');
  rep = P.syncReport(ch);
  check(rep[2].summary === 'ok' && rep[2].draft === 'stale', 'a new summary still leaves the old draft Out of Sync');
  ch = P.markDraftSynced(ch, ch.scenes[2].id);
  check(P.syncReport(ch)[2].draft === 'drafted', 'marking the draft up to date clears it');

  // deleting a beat keeps drafted lines
  const lines3 = ch.scenes[2].lines.length;
  ch = P.deleteBeat(ch, ch.pipeline.beats[2].id);
  check(ch.scenes.length === 3 && ch.scenes[2].lines.length === lines3 && P.syncReport(ch)[2].ledger === 'orphan', 'deleting a beat card keeps its drafted scene (shown Out of Sync)');
  check(P.validateOutline(ch, maps).errors.some((e) => /beat card was deleted/.test(e)), 'the orphan row blocks Stage 2 approval until the user decides');
  const gone = P.ledgerOf(ch.scenes[2]).singleBeat;
  ch = P.restoreBeatFor(ch, ch.scenes[2].id);
  check(ch.pipeline.beats.length === 3 && P.syncReport(ch)[2].ledger === 'ok', 'Restore beat card brings it back');
  check(ch.pipeline.beats[2].bullets[0] === gone, 'a hand-written Single Beat with no header comes back as the bullet, under the scene title');
  {
    let r = P.ensurePipeline({ id: 'r', number: 3, scenes: [] });
    r = P.setBeats(r, [{ header: 'Leash handoff', bullets: ['Olivia hands Tom the leash.'], joins: ['Nara'] }]);
    r = P.applyRow(r, r.pipeline.beats[0].id, { title: 'The Leash', who: [{ name: 'Tom', why: 'Player.' }] });
    r = { ...r, scenes: r.scenes.map((x) => ({ ...x, lines: [{ id: 'x1', type: 'dialogue', speaker: 'Tom', mood: 'none', text: "I'm holding a leash now." }] })) };
    r = P.restoreBeatFor(P.deleteBeat(r, r.pipeline.beats[0].id), r.scenes[0].id);
    const b = r.pipeline.beats[0];
    check(b.header === 'Leash handoff' && b.bullets.length === 1 && b.bullets[0] === 'Olivia hands Tom the leash.' && b.joins[0] === 'Nara' && P.syncReport(r)[0].ledger === 'ok', `a restored card gets its own header, bullet and join back, not the header twice (${JSON.stringify(b.header)} / ${JSON.stringify(b.bullets)})`);
  }

  // Generate Beats over drafted scenes
  const regen = P.setBeats(ch, ['New 1.', 'New 2.']);
  check(regen.scenes.length === 3 && regen.scenes.every((s) => s.lines.length === 2), 'regenerating the beats never drops a drafted scene');
  const empty = P.deleteBeat(P.approveStage(chapterWith(2), 'break'), chapterWith(2).pipeline.beats[0].id);
  check(empty.scenes.length === 0, 'a beat with no drafted scene is simply removed');

  // audit goes stale when lines change
  let au = P.setSceneLock(fullChapter(2), fullChapter(2).scenes[0].id, true);
  au = fullChapter(2);
  au = P.setSceneLock(au, au.scenes[0].id, true);
  au = P.applyAudit(au, au.scenes[0].id, []);
  check(P.syncReport(au)[0].audit === 'pass', 'a clean audit reads Pass');
  au = { ...au, scenes: au.scenes.map((s, i) => (i === 0 ? { ...s, lines: s.lines.map((l, j) => (j === 0 ? { ...l, text: 'Changed.' } : l)) } : s)) };
  check(P.syncReport(au)[0].audit === 'stale', 'editing a line after the audit makes the audit stale');
}

// ---------------------------------------------------------------------------
console.log('\n# 3. State chaining, wayfinding, turning point, 1 to 1');
{
  let ch = setJoins(setJoins(chapterWith(4), 0, ['TNB']), 2, ['Nara']);
  ch = P.approveStage(ch, 'break');
  ch = P.applyOutline(
    ch,
    [row(1, { join: 'Olivia', singleBeat: 'The model made this up.' }), row(2, { mapId: 'jpark', budget: 'turning' }), row(3, { mapId: 'jpark', budget: 'turning', wayfinding: 'Head to the park' }), row(4, { mapId: 'tomhouse', leaves: ['TNB'] })],
    maps
  );
  check(P.ledgerOf(ch.scenes[0]).joins.join() === 'TNB' && P.ledgerOf(ch.scenes[1]).joins.length === 0, 'a row\'s Join is the card\'s Party Join, never what the model wrote');
  check(P.ledgerOf(ch.scenes[0]).singleBeat === P.beatText(ch.pipeline.beats[0]), 'a row\'s Single Beat is the card\'s own words, never what the model wrote');
  const st = P.chainStates(ch, P.priorOf(ch));
  check(st[0].in.location === 'The Square' && st[0].in.party.join() === 'Tom', 'row 1 carries in the Prior Chapter Ending State');
  check(JSON.stringify(st[0].out) === JSON.stringify(st[1].in) && JSON.stringify(st[2].out) === JSON.stringify(st[3].in), "row N's State Carried Out is row N+1's State Carried In");
  check(st[1].in.location === "lofts (TNB's Loft)" && st[1].in.party.join() === 'Tom,TNB', 'location and the join carry forward');
  check(st[3].in.party.join() === 'Tom,TNB,Nara' && st[3].out.party.join() === 'Tom,Nara', 'a second join adds, a leave removes');
  check(st[3].in.known.length === 4 && st[3].in.known[0] === 'A dragonfly is frozen in an orange cube.' && st[3].in.known[3] === 'Fact 3.', 'known facts accumulate in order');
  check(/jpark/.test(P.ledgerOf(ch.scenes[0]).wayfinding), 'wayfinding is corrected when the next row sits on another map: ' + P.ledgerOf(ch.scenes[0]).wayfinding);
  check(P.ledgerOf(ch.scenes[1]).wayfinding === 'Stay in current area', 'wayfinding stays when the next row is on the same map');
  check(/tomhouse/.test(P.ledgerOf(ch.scenes[2]).wayfinding), 'a wrong destination is replaced by the real next map');
  check(ch.scenes.filter((s) => s.turningPoint).length === 1 && ch.scenes[1].turningPoint && P.budgetOf(ch.scenes[2]).max === 6, 'at most one Chapter Turning Point: the second 7 to 8 budget drops to 5 to 6');
  ch = P.setTurningPoint(ch, ch.scenes[3].id, true);
  let vo = P.validateOutline(ch, maps);
  check(ch.scenes.filter((s) => s.turningPoint).length === 2 && vo.byScene[ch.scenes[3].id].some((e) => e.ex && e.ex.code === 'EXTRA_TURNING') && !vo.byScene[ch.scenes[1].id], 'a second Chapter Turning Point is refused at approval, on the second row, as an overridable guardrail');
  ch = P.allowSceneException(ch, ch.scenes[3].id, 'EXTRA_TURNING');
  check(!P.validateOutline(ch, maps).errors.some((e) => /Turning Point/.test(e)) && P.budgetOf(ch.scenes[3]).max === 8, 'Allow Exception on that row lets the second turning point through');
  ch = P.setTurningPoint(ch, ch.scenes[3].id, false);
  check(!P.hasEx(ch.scenes[3], 'EXTRA_TURNING') && P.budgetOf(ch.scenes[3]).max === 6, 'switching the toggle off drops the exception with it');
  ch = P.editRow(ch, ch.scenes[0].id, { budget: 'turning' }, maps);
  check(P.budgetOf(ch.scenes[0]).max === 6 && P.validateOutline(ch, maps).errors.some((e) => /Turning Point toggle/.test(e)), '7 to 8 without the toggle is refused');
  ch = P.editRow(ch, ch.scenes[0].id, { budget: 'standard', mapId: 'nowhere', join: 'Olivia' }, maps);
  const errs = P.validateOutline(ch, maps).errors.join(' | ');
  check(/not a playable map ID/.test(errs), 'a map id outside the playable map list blocks approval');
  check(P.ledgerOf(ch.scenes[0]).joins.join() === 'TNB', 'Join cannot be edited on the row: it belongs to the card');

  // Party Join: a field on the card, synced to the row, with an overridable guardrail for 2 or more
  ch = P.editRow(ch, ch.scenes[0].id, { mapId: 'lofts' }, maps);
  const sigBefore = ch.scenes[1].ledgerSig;
  ch = setJoins(ch, 1, ['Olivia', 'Bobby']);
  check(P.ledgerOf(ch.scenes[1]).joins.join() === 'Olivia,Bobby' && ch.scenes[1].ledgerSig === sigBefore && P.syncReport(ch)[1].ledger === 'stale', 'a card\'s Party Join is written onto its row at once, and the row asks for a look');
  check(P.chainStates(ch, P.priorOf(ch))[2].in.party.join() === 'Tom,TNB,Olivia,Bobby', 'every join of the card enters the party carried forward');
  check(P.beatWarnings(ch.pipeline.beats[1]).some((w) => w.level === 'allow' && w.ex === 'MULTI_JOIN' && w.message === 'Multiple party joins on one card.'), '2 joins: the overridable warning "Multiple party joins on one card."');
  check(P.validateBreak(ch).errors.some((e) => /Beat 2: Multiple party joins/.test(e)), 'it blocks Stage 1 approval until it is allowed');
  ch = P.markRowSynced(ch, ch.scenes[1].id);
  check(P.validateOutline(ch, maps).byScene[ch.scenes[1].id].some((e) => e.ex && e.ex.code === 'MULTI_JOIN' && e.ex.scope === 'beat'), 'and Stage 2 approval, on that row');
  ch = P.allowBeatException(ch, ch.pipeline.beats[1].id, 'MULTI_JOIN');
  check(!P.validateBreak(ch).errors.some((e) => /Multiple party joins/.test(e)) && !(P.validateOutline(ch, maps).byScene[ch.scenes[1].id] || []).some((e) => e.ex) && P.beatWarnings(ch.pipeline.beats[1]).length === 0, 'Allow Exception clears it in Stage 1 and Stage 2');
  check(P.exceptionNotes(ch, ch.scenes[1]).some((n) => /Olivia and Bobby all join the party/.test(n)), 'the approved exception becomes a note for the Writer and the Checker');
  ch = P.allowBeatException(ch, ch.pipeline.beats[1].id, 'MULTI_JOIN', false);
  check(P.validateBreak(ch).errors.some((e) => /Multiple party joins/.test(e)), 'Undo brings the warning back');
  ch = P.allowBeatException(ch, ch.pipeline.beats[1].id, 'MULTI_JOIN');
  ch = setJoins(ch, 1, ['Olivia']);
  check(!P.hasEx(ch.pipeline.beats[1], 'MULTI_JOIN') && P.beatWarnings(ch.pipeline.beats[1]).length === 0, 'back to 1 join: no warning, and the exception is dropped');
  let two = P.addBeat(ch, null, 'A new beat.');
  check(P.beatsWithoutRow(two).length === 1 && P.validateOutline(two, maps).errors.some((e) => /no scene row/.test(e)), 'a beat without a row blocks approval (one beat is one row)');
  const names = P.setBeats(chapterWith(1), [card('Everyone piles in', 'Olivia, TNB, Grace and Rose join Tom on the porch and recruit Bobby to carry the cooler.')]);
  check(P.beatWarnings(names.pipeline.beats[0]).length === 0 && P.validateBreak(names).errors.length === 0, 'naming several characters in the prose flags nothing (no name counting)');
  check(P.validateBreak(P.setBeats(chapterWith(1), [card('Drink service', 'A flight attendant hands Tom a drink.')])).errors.some((e) => /In-transit/.test(e)), 'an in-transit beat blocks Stage 1 approval');

  // index-card format
  const fmt = (c) => P.beatWarnings(P.makeBeat(c)).map((w) => `${w.level}:${w.code}`).join();
  check(fmt(card('Smog on the street', ['Tom finds purple smog.', 'TNB shrugs it off.'])) === '', 'a header and 2 terse bullets pass');
  check(fmt(card('', 'Tom finds purple smog.')) === 'error:NO_HEADER' && fmt(card('Smog', [])) === 'error:NO_BULLET', 'a card needs a header and at least one bullet');
  check(fmt(card('Smog', ['a', 'b', 'c'])) === 'error:TOO_MANY', 'more than 2 bullets is an error that points at Split');
  check(fmt(card('This header runs on for far too many words', 'ok')) === 'warn:LONG_HEADER', 'a header over 6 words is called out');
  check(fmt(card('Smog', Array.from({ length: 24 }, () => 'word').join(' '))) === 'warn:LONG_BULLET', 'a bullet over 20 words is called out');
  check(fmt(card('Mr. Washington yells', 'Mr. Washington blames Tom for the roses. Ms. Cathy agrees.')) === '', 'abbreviations and two short sentences are not flagged');
  const made = P.setBeats(chapterWith(1), [card('Loft', ['Tom arrives.'], ['TNB'])]);
  check(made.pipeline.beats[0].header === 'Loft' && made.pipeline.beats[0].bullets.join() === 'Tom arrives.' && made.pipeline.beats[0].joins.join() === 'TNB', 'Generate Beats stores header, bullets and joins');

  // Split
  let sp = P.approveStage(P.setBeats(chapterWith(1), [card('Loft and smog', 'Tom arrives at the loft and TNB shows him the purple haze over the street.', ['TNB', 'Nara'])]), 'break');
  sp = P.allowBeatException(sp, sp.pipeline.beats[0].id, 'MULTI_JOIN');
  sp = P.applyOutline(sp, [row(1)], maps);
  sp = P.applyDraft(sp, sp.scenes[0].id, [line('Tom', 'Hi.')]);
  const keptId = sp.pipeline.beats[0].id;
  sp = P.splitBeat(sp, keptId);
  const [b1, b2] = sp.pipeline.beats;
  check(sp.pipeline.beats.length === 2 && b1.id === keptId && b1.bullets.join() === 'Tom arrives at the loft' && b2.bullets.join() === 'TNB shows him the purple haze over the street.', 'Split cuts a one-bullet card in two near the middle: ' + JSON.stringify([b1.bullets, b2.bullets]));
  check(b1.header === 'Loft and smog' && b2.header === 'TNB shows him the purple haze', 'the first card keeps its header, the new card gets one from its own bullet');
  check(b1.joins.join() === 'TNB' && b2.joins.join() === 'Nara' && !P.hasEx(b1, 'MULTI_JOIN'), 'a card with 2 joins hands the second to the new card');
  check(sp.scenes.length === 1 && sp.scenes[0].beatId === keptId && sp.scenes[0].lines.length === 1 && P.beatsWithoutRow(sp).length === 1 && P.syncReport(sp)[0].ledger === 'stale', 'the scene and its lines stay with the first card; the new card has no scene yet');
  const dense = P.setBeats(chapterWith(1), [card('Dense', ['One.', 'Two.', 'Three.'])]);
  const halves = P.splitBeat(dense, dense.pipeline.beats[0].id).pipeline.beats;
  check(halves.length === 2 && halves[0].bullets.join('|') === 'One.|Two.' && halves[1].bullets.join('|') === 'Three.', 'a card with several bullets hands its second half to the new card');
  check(P.cutText('Mr. Washington yells about his roses. Tom apologizes anyway.')[0] === 'Mr. Washington yells about his roses.', 'the cut does not break at "Mr."');
  check(P.validateBreak(chapterWith(3)).warnings.some((w) => /target is 14 to 18/.test(w)), 'a beat count outside 14 to 18 is called out');
}

// ---------------------------------------------------------------------------
console.log('\n# 4. Zero silent skips: mandatory sources and required inputs');
{
  let fetched = 0;
  globalThis.fetch = async () => {
    fetched++;
    return { ok: true, json: async () => ({ candidates: [{ content: { parts: [{ text: '{"beats":[{"text":"x"}]}' }] } }] }) };
  };
  const api = { apiKey: 'k', genModelId: 'g', auditModelId: 'a' };
  const ch = chapterWith(3);
  const full = fullChapter(2);
  const cases = [
    ['canon-and-characters.md', /canon-and-characters\.md is missing or empty/],
    ['comedy-bible.md', /comedy-bible\.md is missing or empty/],
    ['world-state-facts.md', /Hard World-State Facts \(world-state-facts\.md\) is missing or empty/],
  ];
  for (const [name, re] of cases) {
    const gone = realDocs().filter((d) => d.name !== name);
    const blank = realDocs().map((d) => (d.name === name ? { ...d, content: '   ' } : d));
    const off = realDocs().map((d) => (d.name === name ? { ...d, inject: false } : d));
    await throws(() => RUN.runBreak({ api, vaultDocs: gone, chapters: [ch], chapter: ch }), re, `Stage 1 stops when ${name} is missing`);
    await throws(() => RUN.runOutline({ api, vaultDocs: blank, chapters: [ch], chapter: P.approveStage(ch, 'break') }), re, `Stage 2 stops when ${name} is empty`);
    await throws(() => RUN.runSummaries({ api, vaultDocs: off, chapter: full }), /switched off/, `Stage 3 stops when ${name} is switched off`);
    await throws(() => RUN.runDraft({ api, vaultDocs: gone, chapter: full, sceneKey: full.scenes[0].id, dials: {}, bannedWords: [] }), re, `Stage 4 stops when ${name} is missing`);
    await throws(() => RUN.runAudit({ api, vaultDocs: gone, chapter: full, sceneKey: full.scenes[0].id }), re, `Stage 5B stops when ${name} is missing`);
    await throws(() => RUN.runPunchUp({ api, vaultDocs: gone, chapter: full, sceneKey: full.scenes[0].id, bannedWords: [] }), re, `Stage 5C stops when ${name} is missing`);
  }
  check(fetched === 0, 'no model call was made in any of those stops');
  const docs = realDocs();
  await throws(() => RUN.runBreak({ api, vaultDocs: docs, chapters: [ch], chapter: { ...ch, purpose: ' ' } }), /Chapter Arc Goal is empty/, 'Stage 1 stops when the Chapter Arc Goal is empty');
  await throws(() => RUN.runBreak({ api, vaultDocs: docs, chapters: [ch], chapter: P.setPrior(ch, { location: '' }) }), /Prior Chapter Ending State: Tom's ending location is empty/, 'Stage 1 stops when the prior ending location is empty (chapter 2)');
  await throws(() => RUN.runOutline({ api, vaultDocs: docs, chapters: [ch], chapter: ch }), /Stage 1 \(Story Break\) is not approved/, 'Stage 2 stops when Stage 1 is not approved');
  const noMaps = docs.map((d) => (d.name === 'workshop-and-map-spec.md' ? { ...d, content: 'no table here' } : d));
  await throws(() => RUN.runOutline({ api, vaultDocs: noMaps, chapters: [ch], chapter: P.approveStage(ch, 'break') }), /playable map list is missing/, 'Stage 2 stops when the playable map list is missing');
  let noSum = fullChapter(2);
  noSum = { ...noSum, scenes: noSum.scenes.map((s, i) => (i === 0 ? { ...s, summary: '' } : s)) };
  await throws(() => RUN.runDraft({ api, vaultDocs: docs, chapter: noSum, sceneKey: noSum.scenes[0].id, dials: {}, bannedWords: [] }), /no up-to-date functional summary/, 'Stage 4 stops when the scene has no functional summary');
  await throws(() => RUN.runAudit({ api, vaultDocs: docs, chapter: full, sceneKey: full.scenes[0].id }), /is not locked/, 'Stage 5B stops when the scene is not locked');
  check(fetched === 0, 'still no model call');
  check(maps.length > 50 && maps.some((m) => m.id === 'lofts' && m.name === "TNB's Loft" && m.chapters.includes('2')), `the playable map list is read from the map spec (${maps.length} maps)`);

  // outline row count must match the beats
  globalThis.fetch = async () => ({ ok: true, json: async () => ({ candidates: [{ content: { parts: [{ text: JSON.stringify({ rows: [row(1)] }) }] } }] }) });
  await throws(() => RUN.runOutline({ api, vaultDocs: docs, chapters: [ch], chapter: P.approveStage(ch, 'break') }), /returned 1 rows for 3 beat cards/, 'an outline with the wrong number of rows is refused whole');
  globalThis.fetch = async () => ({ ok: true, json: async () => ({ candidates: [{ content: { parts: [{ text: JSON.stringify({ beats: [{ text: 'Tom reaches the loft.' }, { text: 'On the airplane the flight attendant waves.' }] }) }] } }] }) });
  const br = await RUN.runBreak({ api, vaultDocs: docs, chapters: [ch], chapter: ch });
  check(br.beats.length === 1 && br.droppedTransit === 1 && br.beats[0].bullets[0] === 'Tom reaches the loft.', 'in-transit beats are stripped in code and counted; an old-style text reply still becomes a card');
}

// ---------------------------------------------------------------------------
console.log('\n# 5. Stage 4 micro-context payload (no full-vault dump)');
{
  const docs = realDocs();
  const vaultTokens = docs.reduce((n, d) => n + Math.ceil(d.content.length / 4), 0);
  let ch = P.approveStage(setJoins(chapterWith(2), 1, ['Grace']), 'break');
  const cast = ['Tom', 'TNB', 'Grace', 'Rose', 'Deedee', 'Boppy'];
  ch = P.applyOutline(ch, [row(1), row(2, { who: cast.map((n) => ({ name: n, why: 'They came along.' })), join: 'Grace', mapId: 'jpark', wayfinding: 'Head to tomhouse' })], maps);
  ch = P.approveStage(ch, 'outline');
  for (const sc of ch.scenes) ch = P.applySummary(ch, sc.id, 'Tom and TNB agree to follow the smog up the hill.');
  ch = P.approveStage(ch, 'functional');
  ch = P.applyDraft(ch, ch.scenes[0].id, [line('Tom', 'First line of scene one.'), line('TNB', 'Second line of scene one.'), line('Tom', 'Third line of scene one.')]);
  const pay = RUN.scenePayload({ vaultDocs: docs, chapter: ch, sceneKey: ch.scenes[0].id, dials: C.DEFAULT_DIALS, bannedWords: ['amber'] });
  const big = RUN.scenePayload({ vaultDocs: docs, chapter: ch, sceneKey: ch.scenes[1].id, dials: C.DEFAULT_DIALS, bannedWords: ['amber'] });
  check(vaultTokens > 80000, `the vault is about ${vaultTokens.toLocaleString()} tokens`);
  check(pay.tokens < C.PAYLOAD_TOKEN_TARGET, `a 2-speaker scene sends ${pay.tokens} tokens (under ${C.PAYLOAD_TOKEN_TARGET})`);
  check(big.tokens < C.PAYLOAD_TOKEN_TARGET && big.trimmed, `a 6-speaker scene still sends ${big.tokens} tokens (profiles trimmed to fit)`);
  check(pay.tokens * 15 < vaultTokens, 'the payload is a small fraction of the vault');
  const keys = pay.sections.map((s) => s.key).join();
  check(keys === 'ledger,summary,tail,speakers,dials,facts', 'the payload holds only: ledger row, summary, last 2 lines, speaker profiles, comedy dials, world-state facts');
  const doc = (n) => docs.find((d) => d.name === n).content;
  for (const n of ['story-thread.md', 'bestiary-v11.md', 'battle-spec-v11.md', 'workshop-and-map-spec.md']) {
    const probe = doc(n).split('\n').filter((l) => l.length > 80).slice(3, 40);
    check(!probe.some((l) => big.prompt.includes(l.slice(0, 70))), `nothing from ${n} is in the payload`);
  }
  check(pay.prompt.includes('### 2.1 Tom') && pay.prompt.includes('### 2.7 TNB'), 'profiles of the speakers present are included');
  for (const h of ['### 2.2 Grace', '### 2.3 Rose', '### 2.6 Boppy', '### 2.10 Olivia', '### 4.5 Rikers', '### 5.2 Object and room text bank', '### 6.2 Rejected jokes']) {
    check(!pay.prompt.includes(h), `"${h}" (not in this scene) is left out`);
  }
  check(!pay.prompt.includes('| **Grace**') && !pay.prompt.includes('| **Boppy**') && pay.prompt.includes('| **TNB**'), 'only the canon cast rows of the speakers present are included');
  check(pay.prompt.includes(doc('world-state-facts.md').trim().split('\n')[4]), 'the Hard World-State Facts note is included');
  check(pay.prompt.includes('Humor density') && pay.prompt.includes('### 1.2 The Brief'), 'the global comedy dials are included');
  check(/This is the first scene of the chapter/.test(pay.prompt), 'scene 1 has no previous lines');
  check(big.prompt.includes('TNB: Second line of scene one.') && big.prompt.includes('Tom: Third line of scene one.') && !big.prompt.includes('First line of scene one.'), 'scene 2 carries exactly the last 2 spoken lines of scene 1');
  check(/write between 2 and 4 spoken lines/.test(pay.prompt) && /ONE natural conversational thought per line/.test(pay.prompt) && /Spoken dialogue only/.test(S4.WRITER_SYSTEM), 'the writer rules: line budget and one thought per line (dialogue only is a standing lock)');
  {
    const shortCh = { ...ch, scenes: ch.scenes.map((s, i) => (i === 0 ? { ...s, ledger: { ...P.ledgerOf(s), budget: 'short' } } : s)) };
    check(C.BUDGETS.short.min === 1 && C.BUDGETS.short.max === 2 && P.budgetOf(shortCh.scenes[0]).max === 2 && P.budgetOf(shortCh.scenes[1]).max === 4, 'the 1 to 2 Line Budget exists and only the scene set to it gets it');
  }
  check(/natural spoken cue/.test(big.prompt) && /Head to tomhouse|tomhouse/.test(big.prompt) && /Grace joins the party/.test(big.prompt), 'wayfinding cue and the join are asked for when the row has them');
  let withNote = { ...ch, scenes: ch.scenes.map((s, i) => (i === 0 ? { ...s, animNote: 'SECRET-STAGING-NOTE camera pans left' } : s)) };
  const p2 = RUN.scenePayload({ vaultDocs: docs, chapter: withNote, sceneKey: withNote.scenes[0].id, dials: C.DEFAULT_DIALS, bannedWords: [] });
  check(!p2.prompt.includes('SECRET-STAGING-NOTE'), 'the Custom Animation Note is never sent');
  check(P.draftInputSig(withNote.scenes[0], P.chainStates(withNote, P.priorOf(withNote))[0].in) === P.draftInputSig(ch.scenes[0], P.chainStates(ch, P.priorOf(ch))[0].in), 'the note does not affect sync either');

  // 5B and 5C see even less
  const audit = PR.buildAuditPrompt({ scene: ch.scenes[0], state: P.chainStates(ch, P.priorOf(ch))[0], facts: V.worldFacts(docs) });
  check(!audit.includes('### 2.1 Tom') && !audit.includes('The Brief') && audit.includes('DRAFTED LINES') && audit.includes('HARD WORLD-STATE FACTS') && audit.includes('SCENE LEDGER ROW'), '5B sees only the ledger row, the drafted lines and Hard World-State Facts');
  check(['Physical', 'Repeat', 'NonSequitur', 'Join', 'Wayfinding'].every((m) => audit.includes(m)) && PR.AUDIT_MODES.length === 5, '5B audits exactly 5 failure modes');
  const punch = PR.buildPunchPrompt({ vaultDocs: docs, scene: ch.scenes[0] });
  check(punch.includes('### 2.1 Tom') && punch.includes('### 2.7 TNB') && !punch.includes('### 2.2 Grace') && !punch.includes('HARD WORLD-STATE FACTS') && !punch.includes('SCENE LEDGER ROW') && !punch.includes('| **Tom**'), '5C sees only the drafted lines and the comedy-bible profiles of the speakers present');
}

// ---------------------------------------------------------------------------
console.log('\n# 5b. Stage 4 Rewrite Direction (chips, opposites, character-filtered payload)');
{
  const D = await lib('direction.js');
  check(D.DIRECTION_PRESETS.length === 9 && D.DIRECTION_MAX === 3, 'nine preset chips and a limit of 3 at once');
  const labels = D.DIRECTION_PRESETS.map((x) => x.label).join('|');
  check(labels === 'Funnier|Drier|Snappier|Warmer|Happy / Playful|Sad / Tender|Urgent / Tense|More Natural|Less On-the-Nose', 'the chips, in order');
  let r = D.toggleDirectionPill([], 'funnier');
  r = D.toggleDirectionPill(r.pills, 'drier');
  r = D.toggleDirectionPill(r.pills, 'warmer');
  check(r.pills.join() === 'funnier,drier,warmer' && !r.blocked, 'three chips can be on at once');
  const four = D.toggleDirectionPill(r.pills, 'snappier');
  check(four.blocked && four.pills.join() === 'funnier,drier,warmer', 'a fourth chip is refused and nothing changes');
  const off = D.toggleDirectionPill(r.pills, 'drier');
  check(off.pills.join() === 'funnier,warmer' && !off.blocked, 'clicking a chip again turns it off');
  const swap = D.toggleDirectionPill(['happy', 'funnier'], 'sad');
  check(swap.pills.join() === 'funnier,sad' && !swap.blocked, 'Sad / Tender turns off its opposite Happy / Playful');
  const swap2 = D.toggleDirectionPill(['sad'], 'happy');
  check(swap2.pills.join() === 'happy', 'Happy / Playful turns off Sad / Tender');
  const swapFull = D.toggleDirectionPill(['funnier', 'drier', 'happy'], 'sad');
  check(!swapFull.blocked && swapFull.pills.join() === 'funnier,drier,sad', 'swapping an opposite works even with 3 chips on');
  check(D.toggleDirectionPill(['funnier'], 'nonsense').pills.join() === 'funnier', 'an unknown chip is ignored');
  check(!D.directionActive(D.emptyDirection()) && D.buildDirectionText(D.emptyDirection()) === '' && D.directionActive({ pills: [], note: '  x ' }) && !D.directionActive({ pills: [], note: '   ' }), 'nothing active means no block; a note alone is enough');

  const docs = realDocs();
  let ch = fullChapter(2);
  const sk = ch.scenes[0].id;
  const none = RUN.scenePayload({ vaultDocs: docs, chapter: ch, sceneKey: sk, dials: C.DEFAULT_DIALS, bannedWords: [] });
  check(!none.prompt.includes('DIRECTOR REWRITE DIRECTION') && !none.sections.some((x) => x.key === 'direction') && none.direction === null, 'no direction: the payload is unchanged');
  const dir = { pills: ['funnier', 'sad', 'urgent'], note: 'Only Tom is stressed here; cut the pottery joke.' };
  const withDir = RUN.scenePayload({ vaultDocs: docs, chapter: ch, sceneKey: sk, dials: C.DEFAULT_DIALS, bannedWords: [], direction: dir });
  check(withDir.sections[0].key === 'direction' && withDir.prompt.includes('DIRECTOR REWRITE DIRECTION (top priority steering)'), 'the direction block is the first section of the payload');
  check(withDir.prompt.includes(D.CHARACTER_FILTER_RULE) && D.CHARACTER_FILTER_RULE.startsWith('NEVER apply scene-level tone or sentiment chips uniformly across speakers.'), 'the mandatory Character-Filter Rule is in the payload, word for word');
  check(withDir.sections[0].text.indexOf(D.CHARACTER_FILTER_RULE) === 0, 'the Character-Filter Rule is at the top of the direction block');
  check(['Funnier: Sharpen the comedic beat', 'Sad / Tender: Let quiet emotional weight land', 'Urgent / Tense: Raise stakes and immediacy'].every((t) => withDir.prompt.includes(t)) && !withDir.prompt.includes('Drier: Dial down'), 'each active chip becomes its scene-level intent; inactive chips are not sent');
  check(withDir.prompt.includes('Only Tom is stressed here; cut the pottery joke.'), 'the custom note is sent');
  check(/never overrides locked lines, the line budget, canon facts/.test(withDir.prompt) && /Never more than 4\./.test(withDir.prompt) && withDir.prompt.includes('### 2.1 Tom') && withDir.prompt.includes('comedy-bible.md:'), 'locks, the line budget and the speaker profiles are still in the payload');
  check(withDir.direction.pills.join() === 'Funnier,Sad / Tender,Urgent / Tense' && withDir.direction.note === dir.note && withDir.direction.filterRule === D.CHARACTER_FILTER_RULE, 'the payload reports the active chips, the note and the filter rule for Inspect Payload');
  check(withDir.tokens < C.PAYLOAD_TOKEN_TARGET, `a scene with a direction still sends ${withDir.tokens} tokens (under the target)`);
  const noteOnly = RUN.scenePayload({ vaultDocs: docs, chapter: ch, sceneKey: sk, dials: C.DEFAULT_DIALS, bannedWords: [], direction: { pills: [], note: 'Make Rose louder.' } });
  check(noteOnly.prompt.includes('Make Rose louder.') && !noteOnly.prompt.includes('DIRECTION:\n'), 'a note with no chips is sent alone');
  let locked = ch;
  locked = { ...locked, scenes: locked.scenes.map((x, i) => (i === 0 ? { ...x, lines: x.lines.map((l, j) => (j === 0 ? { ...l, locked: true } : l)) } : x)) };
  const lp = RUN.scenePayload({ vaultDocs: docs, chapter: locked, sceneKey: sk, dials: C.DEFAULT_DIALS, bannedWords: [], direction: dir });
  const rw = PR.buildRewritePrompt({ payload: lp, scene: locked.scenes[0] });
  check(rw.includes('DIRECTOR REWRITE DIRECTION') && rw.includes(D.CHARACTER_FILTER_RULE) && rw.includes('L1 [LOCKED]') && rw.includes('Never return a patch for it'), 'Rewrite Unlocked Lines carries the direction and still protects locked lines');
}

// ---------------------------------------------------------------------------
console.log('\n# 5c. Stage 4 delivery: sentiment-to-comp routing and the per-line Delivery Lens');
{
  const LN = await lib('lens.js');
  const D = await lib('direction.js');
  check(LN.LENS_PRESETS.map((x) => x.label).join('|') === 'David Rose|Leslie Knope|Deborah Vance|Selina Meyer|Ava Coleman|April Ludgate|Ron Swanson|Phil Dunphy|Lucille Bluth|The Dude|Sophia Petrillo|Jack Geller|Norm Scully|Claire Dunphy', 'thirteen archetype presets: Jack Geller and Norm Scully replace Larry David (Boppy re-anchor)');
  check(LN.parseLens('') === null && LN.parseLens(undefined) === null && LN.lensSelectValue('') === 'auto', 'Auto is the default: no lens, no instruction');
  check(LN.parseLens('preset:rose').label === 'David Rose' && LN.parseLens('preset:nope') === null && LN.lensSelectValue('preset:ron') === 'ron', 'a preset is read back; an unknown one is Auto');
  check(LN.parseLens('custom:  tired   NY deli regular ').text === 'tired NY deli regular' && LN.parseLens('custom:   ') === null && LN.lensSelectValue('custom:') === 'custom', 'a custom type is cleaned; an empty one is Auto');
  check(LN.parseLens('custom:' + 'x'.repeat(300)).text.length === LN.LENS_CUSTOM_MAX, 'a custom type is capped');
  check(LN.CADENCE_RULE.startsWith("Adopt ONLY the reference archetype's delivery mechanics") && LN.CADENCE_RULE.includes('TNB uses zero exclamation marks and zero ALL-CAPS') && LN.CADENCE_RULE.endsWith('NEVER use the reference character\'s catchphrases or write a literal impersonation.'), 'the Cadence-Not-Impersonation Rule, word for word');
  check(['David Rose cadence', 'April Ludgate or Ron Swanson cadence', 'Leslie Knope cadence', 'Deborah Vance cadence'].every((t) => LN.ROUTING_RULE.includes(t)), 'the routing rule lists the five sentiment-to-comp examples');

  const docs = realDocs();
  const base = fullChapter(2);
  let ch = base;
  const sc0 = ch.scenes[0];
  ch = { ...ch, scenes: ch.scenes.map((x, i) => (i === 0 ? { ...x, lines: [{ ...x.lines[0], lens: 'preset:rose' }, { ...x.lines[1], lens: 'custom:tired NY deli regular' }, { ...line('Tom', 'Third line, left on Auto.'), lens: '' }] } : x)) };
  const pay = RUN.scenePayload({ vaultDocs: docs, chapter: ch, sceneKey: sc0.id, dials: C.DEFAULT_DIALS, bannedWords: [] });
  check(pay.prompt.includes('DELIVERY ROUTING (sentiment to comp, automatic default for every line):') && pay.prompt.includes(LN.ROUTING_RULE) && pay.prompt.includes('CADENCE-NOT-IMPERSONATION RULE: ' + LN.CADENCE_RULE), 'every Stage 4 payload carries the routing rule and the Cadence-Not-Impersonation Rule, no chip needed');
  check(pay.routing.rule === LN.ROUTING_RULE && pay.routing.cadence === LN.CADENCE_RULE && pay.sections.map((x) => x.key).join() === 'ledger,summary,tail,speakers,dials,facts', 'the payload reports the rules for Inspect Payload and adds no extra part');
  check(pay.lenses.length === 2 && pay.lenses[0].lineNumber === 1 && pay.lenses[0].label === 'David Rose' && pay.lenses[1].kind === 'custom' && pay.lenses[1].text === 'tired NY deli regular', 'the payload lists the per-line lens overrides (Auto lines are not listed)');
  check(!pay.prompt.includes('PER-LINE DELIVERY LENS OVERRIDES'), 'Draft Scene itself carries no per-line overrides (the lines do not exist yet)');
  const rw = PR.buildRewritePrompt({ payload: pay, scene: ch.scenes[0] });
  check(rw.includes('PER-LINE DELIVERY LENS OVERRIDES (open lines only)') && rw.includes('- L1 (') && rw.includes('the David Rose archetype (clipped, exasperated precision)') && rw.includes('this delivery type: "tired NY deli regular"') && !rw.includes('- L3 ('), 'Rewrite Unlocked Lines names each non-Auto line with its archetype or custom type, and skips Auto lines');
  check(rw.includes("Keep the scene's plot beat and this speaker's identity") && rw.includes('Apply it under the Cadence-Not-Impersonation Rule') && rw.split('CADENCE-NOT-IMPERSONATION RULE:').length >= 3, 'each override keeps the beat and identity and points at the Cadence rule');
  const lockedCh = { ...ch, scenes: ch.scenes.map((x, i) => (i === 0 ? { ...x, lines: x.lines.map((l, j) => (j === 0 ? { ...l, locked: true } : l)) } : x)) };
  const lp = RUN.scenePayload({ vaultDocs: docs, chapter: lockedCh, sceneKey: sc0.id, dials: C.DEFAULT_DIALS, bannedWords: [] });
  const lrw = PR.buildRewritePrompt({ payload: lp, scene: lockedCh.scenes[0] });
  check(lp.lenses.length === 1 && lp.lenses[0].lineNumber === 2 && !lrw.includes('- L1 (') && lrw.includes('L1 [LOCKED]'), 'a locked line never gets a lens instruction and stays marked LOCKED');
  const none = RUN.scenePayload({ vaultDocs: docs, chapter: base, sceneKey: sc0.id, dials: C.DEFAULT_DIALS, bannedWords: [] });
  check(none.lenses.length === 0 && !PR.buildRewritePrompt({ payload: none, scene: base.scenes[0] }).includes('PER-LINE DELIVERY LENS'), 'all-Auto scene: no lens section at all');
  const both = RUN.scenePayload({ vaultDocs: docs, chapter: ch, sceneKey: sc0.id, dials: C.DEFAULT_DIALS, bannedWords: [], direction: { pills: ['funnier'], note: '' } });
  const brw = PR.buildRewritePrompt({ payload: both, scene: ch.scenes[0] });
  check(brw.includes(D.CHARACTER_FILTER_RULE) && brw.includes('PER-LINE DELIVERY LENS OVERRIDES') && D.CHARACTER_FILTER_RULE.startsWith("NEVER apply scene-level tone or sentiment chips uniformly across speakers."), 'the new Character-Filter Rule and the lens overrides ride together');
  check(both.tokens < C.PAYLOAD_TOKEN_TARGET && both.prompt.includes('Never more than 4.') && !/—/.test(LN.ROUTING_RULE + LN.CADENCE_RULE + D.CHARACTER_FILTER_RULE), `locks, the line budget and the 115 character rule are still sent, no em dashes in the rules, ${both.tokens} tokens`);
  check(P.applyLinePatches(ch, sc0.id, [{ lineNumber: 2, speaker: 'TNB', mood: 'none', text: 'New words.' }]).scenes[0].lines[1].lens === 'custom:tired NY deli regular', 'a rewrite keeps the line\'s Delivery Lens');
  check(L.lintScene([line('TNB', 'Wow!'), line('Tom', 'x'.repeat(120))], [], {}).map((e) => e.code).join().includes('TNB_BANG') && L.lintScene([line('Tom', 'x'.repeat(120))], [], {}).some((e) => /LONG/.test(e.code)), 'Pass 5A still flags a TNB "!" and a line over 115 characters whatever the lens');
}

// ---------------------------------------------------------------------------
console.log('\n# 6. Stage 5A mechanical rules (code only)');
{
  const codes = (lines, opts) => L.lintScene(lines, [], opts).map((e) => e.code);
  check(codes([line('Tom', 'Hi.'), line('TNB', 'Ok.')]).length === 0, 'there is NO minimum length: a 3-character line passes');
  check(codes([line('Tom', 'x'.repeat(115)), line('TNB', 'Fine.')]).length === 0, 'a 115-character line passes');
  check(codes([line('Tom', 'x'.repeat(116))]).includes('LONG'), 'a 116-character line fails');
  check(codes([line('Tom', 'Well — no.')]).includes('EM_DASH'), 'an em dash fails');
  check(codes([line('Narrator', 'The sun sets.')]).includes('NARRATOR_BAN'), 'a narrator line fails');
  {
    const three = [0, 1, 2].map((i) => (line(i % 2 ? 'TNB' : 'Tom', 'Line ' + i + ' here.')));
    check(codes(three, { budgetMax: 2 }).includes('LINE_BUDGET') && !codes(three.slice(0, 2), { budgetMax: 2 }).includes('LINE_BUDGET'), 'a 1 to 2 scene fails 5A at 3 spoken lines and passes at 2');
  }
  check(codes([{ ...line('', 'Tom walks in.'), type: 'action' }]).includes('ACTION_BAN'), 'an action or cutscene box fails');
  check(codes([{ ...line('Nara', 'Woof.'), type: 'action' }]).includes('ACTION_BAN'), "an action box fails even for Nara's sounds");
  check(codes([line('Tom', 'One.'), line('Tom', 'Two.')]).includes('SAME_SPEAKER'), 'two lines in a row from the same speaker fail');
  check(codes([line('TNB', 'Wow!')]).includes('TNB_BANG'), 'TNB with "!" fails');
  check(codes([line('TNB', 'That is HUGE.')]).includes('TNB_CAPS'), 'TNB with an ALL-CAPS word fails');
  check(!codes([line('TNB', "I'm TNB, I live in LA.")]).includes('TNB_CAPS'), 'TNB may say TNB and LA');
  check(codes([line('Nara', 'Hello.')]).includes('NARA_SPEAKS'), 'Nara speaking fails');
  check(codes([line('Tom', 'I do not know.')]).includes('NO_CONTRACTION') && codes([line('Tom', 'It is purple.')]).includes('NO_CONTRACTION'), 'an uncontracted spoken form fails');
  check(codes([line('TNB', 'Fine. Lemon tree it is.')]).length === 0 && codes([line('Tom', "Yes, I am.")]).length === 0, 'a clause-final "it is" or "I am" cannot be contracted and passes');
  const five = ['Tom', 'TNB', 'Tom', 'TNB', 'Tom'].map((s, i) => line(s, `Line ${i}.`));
  check(codes(five, { budgetMax: 4 }).includes('LINE_BUDGET') && !codes(five, { budgetMax: 6 }).includes('LINE_BUDGET'), 'over the scene Line Budget fails (5 lines on a 2 to 4 budget)');
  const nine = Array.from({ length: 9 }, (_, i) => line(i % 2 ? 'TNB' : 'Tom', `Line ${i}.`));
  check(codes(nine, { budgetMax: 8 }).includes('LINE_CAP_HARD'), 'over 8 lines fails whatever the budget');

  const long = (n) => Array.from({ length: n }, (_, i) => line(i % 2 ? 'TNB' : 'Tom', `Line ${i}.`));
  let ch = P.approveStage(chapterWith(3), 'break');
  ch = P.applyOutline(ch, [row(1, { budget: 'turning' }), row(2, { budget: 'major' }), row(3)], maps);
  ch = { ...ch, scenes: ch.scenes.map((s, i) => ({ ...s, lines: long([8, 6, 3][i]) })) };
  check(L.mechanicalCheck(ch, []).length === 0, 'one 8-line turning point, one 6-line major scene and a 3-line scene: All Clear');
  let two = { ...ch, scenes: ch.scenes.map((s, i) => (i === 1 ? { ...s, lines: long(7), ledger: { ...s.ledger, budget: 'turning' }, turningPoint: true } : s)) };
  const m2 = L.mechanicalCheck(two, []);
  check(m2.some((e) => e.code === 'SECOND_LONG_SCENE' && e.sceneId === two.scenes[1].sceneId) && !m2.some((e) => e.sceneId === two.scenes[0].sceneId), 'a second scene with 7 to 8 lines in the chapter fails (max 1 turning point per chapter)');
  let over = { ...ch, scenes: ch.scenes.map((s, i) => (i === 2 ? { ...s, lines: long(5) } : s)) };
  const m3 = L.mechanicalCheck(over, []);
  check(m3.length === 1 && m3[0].code === 'LINE_BUDGET' && m3[0].sceneId === over.scenes[2].sceneId && m3[0].lineId === over.scenes[2].lines[4].id, 'the triage list names the scene and the exact line to cut from');
  check(L.sceneBudgetMax({ ledger: { budget: 'turning' }, turningPoint: false }) === 6, 'a 7 to 8 budget without the Chapter Turning Point toggle counts as 5 to 6');

  // punch-up guard
  const sc = { ...ch.scenes[2], lines: [line('Tom', 'Is that smog?'), line('TNB', "It's purple, so yes.")] };
  check(RUN.checkPunchUp(sc, [line('Tom', 'Is that smog, or did the sky get a tattoo?'), line('TNB', "It's purple. I'm calling it smog.")], []).length === 0, 'a punch-up that keeps count, speakers and rules is accepted');
  check(RUN.checkPunchUp(sc, [line('Tom', 'One.')], []).length === 1, 'a punch-up that changes the line count is refused');
  check(RUN.checkPunchUp(sc, [line('Tom', 'x'.repeat(130)), line('TNB', 'WOW!')], []).length >= 2, 'a punch-up that breaks a 5A rule is refused');
}

// ---------------------------------------------------------------------------
console.log('\n# 6b. Allow Exception: creative guardrails are overridable, engine and canon locks are not');
{
  const long = (n) => Array.from({ length: n }, (_, i) => line(i % 2 ? 'TNB' : 'Tom', `Line ${i}.`));
  let ch = fullChapter(3);
  const [s0, s1, s2] = ch.scenes.map((x) => x.id);
  const act = { ...line('', 'Tom squints at the hill.'), type: 'action', id: 'act1' };
  const nar = { ...line('Narrator', 'Later that day.'), id: 'nar1' };
  const set = (c, key, lines) => ({ ...c, scenes: c.scenes.map((x) => (x.id === key ? { ...x, lines } : x)) });
  ch = set(ch, s0, [line('Tom', 'Hi.'), act, line('TNB', 'Hey.'), nar]);
  ch = set(ch, s1, long(5));
  ch = set(ch, s2, [{ ...line('TNB', 'That is HUGE!'), id: 'tnb1' }, { ...line('Nara', 'Woof.'), id: 'nara1' }, { ...line('Tom', 'x'.repeat(120) + ' —'), id: 'long1' }]);
  let m = L.mechanicalCheck(ch, []);
  const of = (code) => m.filter((e) => e.code === code);
  check(of('ACTION_BAN')[0].ex === 'ACTION_LINE' && of('ACTION_BAN')[0].exScope === 'line' && of('NARRATOR_BAN')[0].ex === 'ACTION_LINE', 'manual action and narrator lines are overridable (on the line)');
  check(of('LINE_BUDGET')[0].ex === 'LINE_BUDGET' && of('LINE_BUDGET')[0].exScope === 'scene', 'over the scene line budget is overridable (on the scene)');
  check(['LONG', 'EM_DASH', 'NARA_SPEAKS', 'TNB_BANG', 'TNB_CAPS'].every((c) => of(c).length === 1 && of(c)[0].ex === null), 'over 115 characters, em dash, Nara speaking, TNB "!" and ALL-CAPS are hard locks with no override');
  const hardBefore = m.filter((e) => !e.ex).length;
  ch = P.allowLineException(ch, s0, 'act1', 'ACTION_LINE');
  ch = P.allowLineException(ch, s0, 'nar1', 'ACTION_LINE');
  ch = P.allowSceneException(ch, s1, 'LINE_BUDGET');
  m = L.mechanicalCheck(ch, []);
  check(m.every((e) => !e.ex) && m.length === hardBefore, 'approved exceptions no longer block 5A; the hard locks all remain');
  ch = P.allowLineException(ch, s2, 'tnb1', 'ACTION_LINE');
  ch = P.allowSceneException(ch, s2, 'LINE_BUDGET');
  check(L.mechanicalCheck(ch, []).length === hardBefore, 'allowing something on a hard-lock line changes nothing: a hard lock cannot be overridden');
  check(P.approvedExceptions(ch).filter((x) => x.sceneKey !== s2).length === 3, 'the approved exceptions are listed for Undo');

  // nine lines (over the absolute cap) and a second 7 to 8 scene
  let caps = fullChapter(3);
  caps = set(caps, caps.scenes[0].id, long(9));
  check(L.mechanicalCheck(caps, []).some((e) => e.code === 'LINE_CAP_HARD' && e.ex === 'LINE_BUDGET') && L.mechanicalCheck(P.allowSceneException(caps, caps.scenes[0].id, 'LINE_BUDGET'), []).length === 0, 'the 8-line cap is a line-budget guardrail too');
  let twoLong = fullChapter(3);
  twoLong = P.setTurningPoint(P.setTurningPoint(twoLong, twoLong.scenes[0].id, true), twoLong.scenes[1].id, true);
  twoLong = set(set(twoLong, twoLong.scenes[0].id, long(8)), twoLong.scenes[1].id, long(7));
  const m2 = L.mechanicalCheck(twoLong, []);
  check(m2.length === 1 && m2[0].code === 'SECOND_LONG_SCENE' && m2[0].ex === 'EXTRA_TURNING', 'a second 7 to 8 line scene is an overridable guardrail');
  twoLong = P.allowSceneException(twoLong, twoLong.scenes[1].id, 'EXTRA_TURNING');
  check(L.mechanicalCheck(twoLong, []).length === 0 && !P.validateOutline(twoLong, maps).errors.some((e) => /Turning Point/.test(e)), 'allowed once on the scene, it clears in 5A and in Stage 2');

  // the Writer and the Checker are told, and code protects the approved lines
  const docs = realDocs();
  const pay = RUN.scenePayload({ vaultDocs: docs, chapter: ch, sceneKey: s0, dials: C.DEFAULT_DIALS, bannedWords: [] });
  check(pay.sections.some((x) => x.key === 'exceptions') && /APPROVED EXCEPTIONS/.test(pay.prompt) && /L2 is an action line written by hand and approved\. Keep it exactly as it is\./.test(pay.prompt) && /L4 is a narrator line/.test(pay.prompt), 'Stage 4 payload carries the approved exceptions of the scene');
  check(/Honor every one of them\. Never undo, cut or "fix" one\./.test(pay.prompt), 'the Writer is told to honor them');
  const pay1 = RUN.scenePayload({ vaultDocs: docs, chapter: ch, sceneKey: s1, dials: C.DEFAULT_DIALS, bannedWords: [] });
  check(/APPROVED EXCEPTION to run over it \(it has 5\)\. Never cut lines to fit the budget\./.test(pay1.prompt) && /runs 5 spoken lines, over its 2 to 4 line budget/.test(pay1.prompt) && !/Never more than 4\./.test(pay1.prompt), 'an approved line-budget exception replaces the hard budget rule in the Writer prompt');
  const fc = fullChapter(2);
  const clean = RUN.scenePayload({ vaultDocs: docs, chapter: fc, sceneKey: fc.scenes[0].id, dials: C.DEFAULT_DIALS, bannedWords: [] });
  check(!/APPROVED EXCEPTIONS/.test(clean.prompt) && !clean.sections.some((x) => x.key === 'exceptions'), 'a scene with no exception sends no exception block');
  const sc0 = ch.scenes[0];
  const audit = PR.buildAuditPrompt({ scene: sc0, state: P.chainStates(ch, P.priorOf(ch))[0], facts: 'facts', exceptions: P.exceptionNotes(ch, sc0) });
  check(/NEVER report an approved exception as a problem/.test(audit) && /=== APPROVED EXCEPTIONS ===/.test(audit) && /L4 is a narrator line/.test(audit), 'Stage 5B is told never to flag an approved exception');
  const rw = PR.buildRewritePrompt({ payload: pay, scene: sc0 });
  check(/L2 \[LOCKED: APPROVED EXCEPTION\]/.test(rw) && /L1 \[OPEN\]/.test(rw) && /L4 \[LOCKED: APPROVED EXCEPTION\]/.test(rw), 'a rewrite marks approved lines as locked');
  const after = P.applyLinePatches(ch, s0, [{ lineNumber: 1, speaker: 'Tom', mood: 'none', text: 'Hello there.' }, { lineNumber: 2, speaker: 'Tom', mood: 'none', text: 'REVERTED' }, { lineNumber: 4, speaker: 'Tom', mood: 'none', text: '' }]);
  const texts = after.scenes[0].lines.map((x) => x.text);
  check(texts.join('|') === 'Hello there.|Tom squints at the hill.|Hey.|Later that day.', 'code never lets a rewrite change or delete an approved line: ' + texts.join('|'));
  check(P.hasEx(after.scenes[0].lines[1], 'ACTION_LINE'), 'the approval stays on the line through a rewrite');
  check(P.syncReport(P.allowSceneException(fc, fc.scenes[0].id, 'LINE_BUDGET')).every((r) => r.draft === 'drafted'), 'approving an exception never makes anything Out of Sync');
}

// ---------------------------------------------------------------------------
console.log('\n# 7. Older project files still load');
{
  const oldScene = (i, lines) => ({
    id: `s${i}`, sceneId: `ch1_old${i}`, title: `Old ${i}`, mapId: 'town', location: 'The Square', requiredSpeakers: ['Tom', 'Grace'], mandatoryBeats: [`Old beat ${i}`, 'second part'],
    knowledgeGate: 'Nobody knows about the coin yet.', physicalSegue: 'Walk to the pond', triggers: {}, sliders: { minLines: 4, maxLines: 8 }, lines, history: [],
    blueprintCheck: { approved: true, triggers: [] }, qa: { passed: true, notes: [] }, turningPoint: i === 2,
  });
  const old = {
    activeChapterId: 'ch1', activeSceneId: 's1', settings: { apiKey: '', genModelPreset: 'gemini-2.5-pro' },
    vaultDocs: [{ id: 'canon-and-characters.md', name: 'canon-and-characters.md', core: true, content: 'my canon', uploadedContent: 'my canon', inject: true }],
    chapters: [{ id: 'ch1', number: 1, label: 'Chapter 1', title: 'Muffin', purpose: 'Arc', disabledBannedWords: [], scenes: [oldScene(1, [{ id: 'a', type: 'dialogue', speaker: 'Tom', mood: 'none', text: 'Ta-Ta is here.' }, { id: 'b', type: 'action', speaker: 'Narrator', mood: 'none', text: 'He waves.' }]), oldScene(2, [])] }],
  };
  const st = S.hydrateState(JSON.parse(JSON.stringify(old)), 'KEEP');
  const ch = st.chapters[0];
  check(ch.scenes.length === 2 && ch.scenes[0].lines.length === 2 && ch.scenes[0].lines[1].text === 'He waves.', 'every old scene and line is kept');
  check(ch.scenes[0].lines[0].text === 'Tata is here.', 'the Tata spelling fix still runs');
  check(ch.pipeline.beats.length === 2 && ch.scenes[0].beatId === ch.pipeline.beats[0].id && ch.pipeline.beats[0].header === 'Old 1' && ch.pipeline.beats[0].bullets.join('|') === 'Old beat 1|second part', 'each old scene becomes one beat card (title as header, its beats as bullets) and one row');
  check(P.speakersOf(ch.scenes[0]).join() === 'Tom,Grace' && P.ledgerOf(ch.scenes[0]).wayfinding === 'Walk to the pond' && ch.scenes[0].mapId === 'town', 'the old scene fields fill the row');
  check(P.budgetOf(ch.scenes[1]).max === 8 && P.budgetOf(ch.scenes[0]).max === 6, 'old line counts become budgets (8 only on the flagged turning point)');
  const rep = P.syncReport(ch);
  check(rep[0].draft === 'drafted' && rep[0].ledger === 'ok' && rep[1].draft === 'empty', 'old dialogue arrives in sync, not flagged');
  const stt = P.stageStatus(ch);
  check(stt.break === 'progress' && stt.draft === 'locked' && ch.pipeline.legacy === true, 'the stages wait for approval; nothing is auto-approved');
  check(st.settings.apiKey === 'KEEP' && st.settings.genModelPreset === 'gemini-4-neon' && st.settings.dials.humorDensity === 7, 'settings upgrade and the browser keeps its API key');
  check(st.vaultDocs[0].content === 'my canon', 'vault docs in the file are kept');
  const again = S.hydrateState(JSON.parse(JSON.stringify(st)));
  check(JSON.stringify(again.chapters[0].pipeline.beats) === JSON.stringify(ch.pipeline.beats) && again.chapters[0].scenes[0].draftSig === ch.scenes[0].draftSig, 'loading a current save changes nothing (the upgrade runs once)');
  const edited = P.updateBeat(ch, ch.pipeline.beats[0].id, 'A rewritten beat.');
  check(P.syncReport(edited)[0].draft === 'stale' && edited.scenes[0].lines.length === 2, 'after the upgrade, an upstream edit flags the old dialogue Out of Sync and keeps it');
  // a save from the first pipeline build (cards held one `text`, rows held one `join`)
  // Build a finished chapter, then write it down the way the first build saved it. The summary and draft signatures are
  // left exactly as they are: they must still match after the upgrade.
  let v1 = P.approveStage(setJoins(chapterWith(3), 0, ['TNB']), 'break');
  v1 = P.approveStage(P.applyOutline(v1, [row(1), row(2, { mapId: 'jpark' }), row(3, { mapId: 'jpark' })], maps), 'outline');
  const oldText = (i) => `Old paragraph card ${i + 1}. It runs on for a second sentence.`;
  v1 = { ...v1, scenes: v1.scenes.map((sc, i) => ({ ...sc, ledger: { ...sc.ledger, singleBeat: `Beat ${i + 1} lands.` } })) };
  for (const sc of v1.scenes) v1 = P.applySummary(v1, sc.id, 'A summary.');
  v1 = P.approveStage(v1, 'functional');
  for (const sc of v1.scenes) v1 = P.applyDraft(v1, sc.id, [line('Tom', 'Hi.'), line('TNB', 'Hey.')]);
  const oldSig = (t) => P.sig(String(t).replace(/\s+/g, ' ').trim());
  const v1Old = {
    ...v1,
    pipeline: { ...v1.pipeline, beats: v1.pipeline.beats.map((b, i) => ({ id: b.id, text: oldText(i) })) },
    scenes: v1.scenes.map((sc, i) => {
      const { joins, ...rest } = sc.ledger;
      return { ...sc, ledger: { ...rest, join: joins[0] || 'None' }, ledgerSig: oldSig(oldText(i)) };
    }),
  };
  const up = S.normalizeChaptersOnLoad([JSON.parse(JSON.stringify(v1Old))])[0];
  const ub = up.pipeline.beats[0];
  check(ub.header === 'Scene 1' && ub.bullets.join() === 'Old paragraph card 1. It runs on for a second sentence.' && ub.joins.join() === 'TNB' && ub.text === undefined, 'an older paragraph card becomes a header (its scene title) and one bullet, and keeps its row\'s join');
  check(P.syncReport(up).every((r) => r.ledger === 'ok') && up.scenes[0].ledger.join === undefined && up.scenes[0].ledger.joins.join() === 'TNB', 'its row stays in step (nothing turns Out of Sync because of the upgrade)');
  check(P.syncReport(up).every((r) => r.summary === 'ok' && r.draft === 'drafted'), 'summaries and drafts stay in step too');
  check(P.stageStatus(up).functional === 'approved' && P.stageStatus(up).outline === 'approved', 'and the approvals stand');
  const ups = P.splitBeat(up, ub.id).pipeline.beats;
  check(ups[0].bullets.join() === 'Old paragraph card 1.' && ups[1].bullets.join() === 'It runs on for a second sentence.', 'Split takes a migrated paragraph card apart at the sentence');
  check(JSON.stringify(S.normalizeChaptersOnLoad([JSON.parse(JSON.stringify(up))])[0].pipeline.beats) === JSON.stringify(up.pipeline.beats), 'the card upgrade runs once');

  const fresh = S.createInitialState();
  check(fresh.chapters.length === 21 && fresh.chapters.every((c) => c.pipeline && c.pipeline.beats.length === 0), 'a new project has 21 chapters, each with an empty pipeline');

  // hosted docs: untouched hosted copies follow the repo, edits and uploads never do
  const merged = V.mergeHostedDefaults(
    [
      { id: 'a', name: 'workshop-and-map-spec.md', content: 'Built by tools/script-studio/sync_vault.py old', uploadedContent: 'Built by tools/script-studio/sync_vault.py old', inject: true },
      { id: 'b', name: 'comedy-bible.md', content: 'my edit', uploadedContent: 'hosted old', inject: true, source: 'hosted' },
      { id: 'c', name: 'story-thread.md', content: 'UPLOADED', uploadedContent: 'UPLOADED', inject: true },
      { id: 'd', name: 'world-state-facts.md', content: 'old facts', uploadedContent: 'old facts', inject: true, source: 'hosted' },
    ],
    { 'workshop-and-map-spec.md': 'NEW SPEC', 'comedy-bible.md': 'NEW BIBLE', 'story-thread.md': 'NEW THREAD', 'world-state-facts.md': 'NEW FACTS' }
  );
  const by = (n) => merged.find((d) => d.name === n).content;
  check(by('workshop-and-map-spec.md') === 'NEW SPEC' && by('world-state-facts.md') === 'NEW FACTS', 'an untouched hosted copy follows the hosted file');
  check(by('comedy-bible.md') === 'my edit' && by('story-thread.md') === 'UPLOADED', 'an edited doc and an uploaded doc are never overwritten');
}

// ---------------------------------------------------------------------------
console.log('\n# 12. Providers: routing by model, browser-safe calls, missing keys');
{
  const docs = realDocs();
  const calls = [];
  // One fake fetch for all three vendors. `reply` is what the model "says"; the vendor's own envelope is built here.
  const fake = (reply, { fail = null } = {}) => {
    calls.length = 0;
    globalThis.fetch = async (url, init) => {
      const body = JSON.parse(init.body);
      calls.push({ url: String(url), headers: init.headers, body });
      const u = String(url);
      if (fail) return { ok: false, status: fail.status || 401, statusText: 'Unauthorized', json: async () => ({ error: { message: fail.message } }) };
      const text = typeof reply === 'string' ? reply : JSON.stringify(reply);
      if (u.includes('api.anthropic.com')) {
        return { ok: true, json: async () => ({ content: [{ type: 'text', text }], stop_reason: 'end_turn' }) };
      }
      if (u.includes('api.openai.com')) return { ok: true, json: async () => ({ choices: [{ message: { content: text }, finish_reason: 'stop' }] }) };
      return { ok: true, json: async () => ({ candidates: [{ content: { parts: [{ text }] } }] }) };
    };
  };
  const realFetch = globalThis.fetch;

  check(PRV.providerOf('claude-sonnet-5-5') === 'anthropic' && PRV.providerOf('claude-fable-5-2') === 'anthropic', 'claude-* models route to Anthropic');
  check(['gpt-4o', 'gpt-4.1', 'o3-mini', 'chatgpt-4o-latest'].every((m) => PRV.providerOf(m) === 'openai'), 'gpt-*, o3-mini and chatgpt-* models route to OpenAI');
  check(['gemini-4-neon', 'gemini-2.5-flash', 'something-custom', ''].every((m) => PRV.providerOf(m) === 'gemini'), 'every other id (and an empty one) stays on Gemini');
  const presetIds = C.MODEL_GROUPS.flatMap((g) => g.models.map((m) => [g.label, m.id]));
  check(C.MODEL_GROUPS.map((g) => g.label).join('|') === 'Gemini|Anthropic (Claude)|OpenAI (ChatGPT)' && presetIds.every(([g, id]) => PRV.providerOf(id) === ({ Gemini: 'gemini', 'Anthropic (Claude)': 'anthropic', 'OpenAI (ChatGPT)': 'openai' })[g]), 'every preset sits in the group of the vendor its id routes to');
  check(C.MODEL_GROUPS[0].models.map((m) => m.id).slice(0, 3).join() === 'gemini-4-neon,gemini-4-carbon,gemini-4-hydrogen' && !presetIds.some(([, id]) => id === 'custom'), 'Gemini presets keep their order, Custom Model ID stays outside the groups');

  // --- missing keys: a plain named error and NO request
  fake({});
  const noKeys = { apiKey: '', anthropicKey: '', openaiKey: '', genModelId: 'claude-sonnet-5-5', auditModelId: 'gpt-4o' };
  const fullCh = fullChapter(3);
  await throws(() => RUN.runBreak({ api: noKeys, vaultDocs: docs, chapters: [chapterWith(3)], chapter: chapterWith(3) }), /Missing OpenAI API Key\. Click API Settings/, 'Stage 1 on an OpenAI planner with no OpenAI key');
  await throws(() => RUN.runDraft({ api: noKeys, vaultDocs: docs, chapter: fullCh, sceneKey: fullCh.scenes[0].id, dials: {}, bannedWords: [] }), /Missing Anthropic API Key\. Click API Settings/, 'Stage 4 on a Claude writer with no Anthropic key');
  await throws(() => RUN.runDraft({ api: { ...noKeys, genModelId: 'gemini-4-neon' }, vaultDocs: docs, chapter: fullCh, sceneKey: fullCh.scenes[0].id, dials: {}, bannedWords: [] }), /Missing Gemini API Key\. Click API Settings/, 'Stage 4 on a Gemini writer with no Gemini key (unchanged message)');
  await throws(() => PRV.callModelJSON({ api: { apiKey: 'g', anthropicKey: '   ' }, modelId: 'claude-haiku-5-5', prompt: 'x', schema: { type: 'OBJECT' } }), /Missing Anthropic API Key/, 'a blank (spaces only) key counts as missing');
  check(calls.length === 0, 'no request was made in any missing-key stop');
  check(PRV.missingKeys({ apiKey: 'g', genModelId: 'claude-opus-5-5', auditModelId: 'gemini-4-carbon' }).join() === 'anthropic' && PRV.missingKeys({ apiKey: 'g', anthropicKey: 'a', genModelId: 'claude-opus-5-5', auditModelId: 'gemini-4-carbon' }).length === 0, 'the key hint lists only the providers that the two selected models use');

  // --- every stage routes to the vendor and the model of its role
  const keys = { apiKey: 'G-KEY', anthropicKey: 'A-KEY', openaiKey: 'O-KEY' };
  const ch1 = chapterWith(3);
  const ch2 = P.applyOutline(P.approveStage(chapterWith(3), 'break'), [row(1), row(2, { mapId: 'jpark' }), row(3, { mapId: 'jpark' })], maps);
  const ch3 = P.approveStage(ch2, 'outline');
  const ch5 = fullChapter(3);
  const locked = ch5.scenes.reduce((c, sc) => P.setSceneLock(c, sc.id, true), ch5);
  const rep = (n, f) => Array.from({ length: n }, (_, i) => f(i + 1));
  // a Writer answer: one entry per [speaker, text], every scratchpad field filled
  const wl = (rows) => ({ lines: rows.map(([speaker, text], i) => ({ lineNumber: i + 1, speaker, beat: 'b', prevRead: 'p', knowledgeState: 'k', sceneGoalStep: 'g', relationshipFraming: 'r', concreteDetails: 'c', genericLine: 'generic', referenceQuote: 'quote', text, mood: 'none' })) });
  const stages = [
    ['Stage 1 beats', 'audit', { beats: [{ header: 'Loft', bullets: ['Tom arrives.'], joins: [] }] }, (api) => RUN.runBreak({ api, vaultDocs: docs, chapters: [ch1], chapter: ch1 }), (r) => r.beats[0].header === 'Loft'],
    ['Stage 2 outline', 'audit', { rows: rep(3, (i) => row(i)) }, (api) => RUN.runOutline({ api, vaultDocs: docs, chapters: [ch2], chapter: P.approveStage(chapterWith(3), 'break') }), (r) => r.rows.length === 3],
    ['Stage 2 one row', 'audit', row(1, { title: 'Redo' }), (api) => RUN.runRow({ api, vaultDocs: docs, chapter: ch2, sceneKey: ch2.scenes[0].id }), (r) => r.row.title === 'Redo'],
    ['Stage 3 summaries', 'audit', { summaries: rep(3, (i) => ({ sceneNumber: i, summary: `Summary ${i}.` })) }, (api) => RUN.runSummaries({ api, vaultDocs: docs, chapter: ch3 }), (r) => r.summaries.length === 3],
    ['Stage 4 draft (10-step JSON)', 'gen', wl([['Tom', 'Is the sky supposed to be purple?'], ['TNB', 'Since Tuesday.']]), (api) => RUN.runDraft({ api, vaultDocs: docs, chapter: ch5, sceneKey: ch5.scenes[0].id, dials: {}, bannedWords: [] }), (r) => r.lines.length === 2],
    ['Stage 4 rewrite', 'gen', wl([['Tom', 'Purple again?']]), (api) => RUN.runRewrite({ api, vaultDocs: docs, chapter: ch5, sceneKey: ch5.scenes[0].id, dials: {}, bannedWords: [] }), (r) => r.patches.length === 1],
    ['Stage 5B audit', 'audit', { issues: [] }, (api) => RUN.runAudit({ api, vaultDocs: docs, chapter: locked, sceneKey: locked.scenes[0].id }), (r) => Array.isArray(r.issues)],
    ['Stage 5C punch-up', 'gen', { lines: [{ lineNumber: 1, mood: 'none', text: 'Purple again?' }, { lineNumber: 2, mood: 'none', text: 'Since Tuesday.' }] }, (api) => RUN.runPunchUp({ api, vaultDocs: docs, chapter: locked, sceneKey: locked.scenes[0].id, bannedWords: [] }), (r) => r.lines.length === 2],
  ];
  for (const [name, role, reply, run, ok] of stages) {
    for (const [vendor, genId, auditId, host] of [['Anthropic', 'claude-opus-5-5', 'claude-haiku-5-5', 'api.anthropic.com/v1/messages'], ['OpenAI', 'gpt-4.1', 'gpt-4o', 'api.openai.com/v1/chat/completions'], ['Gemini', 'gemini-4-neon', 'gemini-4-carbon', 'generativelanguage.googleapis.com']]) {
      fake(reply);
      const r = await run({ ...keys, genModelId: genId, auditModelId: auditId });
      const want = role === 'gen' ? genId : auditId;
      const c = calls[0];
      const model = vendor === 'Gemini' ? c.url.split('/models/')[1].split(':')[0] : c.body.model;
      check(calls.length === 1 && c.url.includes(host) && model === want && ok(r), `${name}: ${vendor} ${role === 'gen' ? 'Writer' : 'Planner'} model ${want} goes to ${host.split('/')[0]} and the answer is read`);
    }
  }

  // --- the exact requests
  fake({ ok: true });
  await PRV.callModelJSON({ api: keys, modelId: 'claude-sonnet-5-5', prompt: 'Return JSON', schema: { type: 'OBJECT', properties: { ok: { type: 'BOOLEAN' }, list: { type: 'ARRAY', items: { type: 'STRING' } } }, required: ['ok'] }, temperature: 1.4 });
  let a = calls[0];
  check(a.url === 'https://api.anthropic.com/v1/messages' && a.headers['x-api-key'] === 'A-KEY' && a.headers['anthropic-version'] === '2023-06-01' && a.headers['anthropic-dangerous-direct-browser-access'] === 'true', 'Anthropic: endpoint, x-api-key, anthropic-version and the direct-browser-access header');
  check(a.body.model === 'claude-sonnet-5-5' && a.body.max_tokens > 0 && a.body.messages[0].role === 'user' && a.body.output_config.format.type === 'json_schema', 'Anthropic: model, max_tokens, and the stage schema sent as output_config.format json_schema');
  const sch = a.body.output_config.format.schema;
  check(sch.type === 'object' && sch.additionalProperties === false && sch.properties.ok.type === 'boolean' && sch.properties.list.items.type === 'string' && sch.required[0] === 'ok', 'Anthropic: the schema is plain JSON Schema with the object closed');
  check(!('tools' in a.body) && !('tool_choice' in a.body) && !('temperature' in a.body) && !('top_p' in a.body) && !('top_k' in a.body) && !('thinking' in a.body), 'Anthropic 5.5: no tools, tool_choice, temperature, top_p, top_k or thinking even though a temperature was asked for')
  check(!a.headers.Authorization && !JSON.stringify(a.body).includes('G-KEY'), 'Anthropic: no other key is sent');

  fake({ ok: true });
  await PRV.callModelJSON({ api: keys, modelId: 'gpt-4o', prompt: 'Return JSON', schema: { type: 'OBJECT', properties: { ok: { type: 'BOOLEAN' } }, required: ['ok'] }, temperature: 0.3 });
  let o = calls[0];
  check(o.url === 'https://api.openai.com/v1/chat/completions' && o.headers.Authorization === 'Bearer O-KEY' && o.body.model === 'gpt-4o' && o.body.temperature === 0.3, 'OpenAI: /v1/chat/completions, Bearer key, model and temperature');
  check(o.body.response_format.type === 'json_schema' && o.body.response_format.json_schema.schema.type === 'object' && o.body.response_format.json_schema.schema.properties.ok.type === 'boolean', 'OpenAI: structured output with the stage schema in plain JSON Schema');
  fake({ ok: true });
  await PRV.callModelJSON({ api: keys, modelId: 'o3-mini', prompt: 'Return JSON', schema: { type: 'OBJECT', properties: { ok: { type: 'BOOLEAN' } } }, temperature: 0.3 });
  check(!('temperature' in calls[0].body), 'OpenAI o-series: temperature is left out (those models reject it)');
  fake('Tom: hi');
  await PRV.callModelText({ api: keys, modelId: 'gpt-4.1', prompt: 'Write a scene', temperature: 0.75 });
  check(!calls[0].body.response_format && calls[0].body.messages[0].content === 'Write a scene', 'OpenAI text calls (Stage 4 drafts) use no JSON mode');
  fake('{"ok": true}');
  const bare = await PRV.callModelJSON({ api: keys, modelId: 'gpt-4o', prompt: 'Give the answer', schema: null, temperature: 0 });
  check(bare.ok === true && calls[0].body.response_format.type === 'json_object' && /JSON/.test(calls[0].body.messages[0].content), 'OpenAI JSON mode without a schema still says JSON in the prompt');

  // --- the Anthropic request builder: valid for Claude 5.5 and Fable, never a forced tool
  const SCHEMAS = { BEATS: PR.BEATS_SCHEMA, OUTLINE: PR.OUTLINE_SCHEMA, ROW: PR.ROW_SCHEMA, SUMMARIES: PR.SUMMARIES_SCHEMA, PATCH: PR.PATCH_SCHEMA, SCENE_AUDIT: PR.SCENE_AUDIT_SCHEMA, PUNCH: PR.PUNCH_SCHEMA, STORYLINE: AU.STORYLINE_AUDIT_SCHEMA, TRAJECTORY: AU.TRAJECTORY_AUDIT_SCHEMA };
  const MODELS55 = ['claude-opus-5-5', 'claude-sonnet-5-5', 'claude-haiku-5-5', 'claude-fable-5-2'];
  const BAD = ['tools', 'tool_choice', 'temperature', 'top_p', 'top_k', 'thinking', 'budget_tokens'];
  const objectsClosed = (n) => (!n || typeof n !== 'object' ? true : Array.isArray(n) ? n.every(objectsClosed) : (n.type !== 'object' || n.additionalProperties === false) && Object.values(n).every(objectsClosed));
  const FORBIDDEN = ['oneOf', 'allOf', 'not', '$ref', 'minimum', 'maximum', 'exclusiveMinimum', 'exclusiveMaximum', 'multipleOf', 'minLength', 'maxLength', 'minItems', 'maxItems', 'pattern'];
  const hasKey = (n, keys) => (!n || typeof n !== 'object' ? false : Array.isArray(n) ? n.some((x) => hasKey(x, keys)) : Object.keys(n).some((k) => keys.includes(k)) || Object.values(n).some((x) => hasKey(x, keys)));
  for (const model of MODELS55) {
    for (const [name, schema] of Object.entries(SCHEMAS)) {
      const req = PRV.buildAnthropicRequest({ modelId: model, prompt: 'Return JSON', schema, temperature: 0.7 });
      const fmt = req.output_config?.format;
      check(BAD.every((k) => !(k in req)) && req.tool_choice?.type !== 'tool' && req.tool_choice?.type !== 'any' && !req.messages.some((m) => m.role === 'assistant') && fmt?.type === 'json_schema' && objectsClosed(fmt.schema) && !hasKey(fmt.schema, FORBIDDEN) && fmt.schema.type === 'object', `${model} ${name}: structured output, no tools, no sampling parameters, every object closed, no unsupported keyword`);
    }
    const txt = PRV.buildAnthropicRequest({ modelId: model, prompt: 'Write a scene', temperature: 0.75, json: false });
    check(BAD.every((k) => !(k in txt)) && !txt.output_config && !txt.system && txt.messages.length === 1, `${model}: a text call (Stage 4 draft) carries only the model, max_tokens and the prompt`);
  }
  check(PRV.buildAnthropicRequest({ modelId: 'claude-opus-5-5', prompt: 'x', schema: SCHEMAS.PATCH, effort: 'high' }).output_config.effort === 'high' && !('effort' in (PRV.buildAnthropicRequest({ modelId: 'claude-opus-5-5', prompt: 'x', schema: SCHEMAS.PATCH }).output_config || {})), 'effort goes in output_config.effort and only when asked for');
  const legacy = PRV.buildAnthropicRequest({ modelId: 'claude-sonnet-4-5', prompt: 'x', schema: SCHEMAS.PATCH, temperature: 1.4 });
  check(legacy.temperature === 1 && !('tool_choice' in legacy) && !('tools' in legacy), 'an older Claude id keeps its temperature (capped at 1), and still never gets a tool');
  const messy = PRV.toAnthropicSchema({ type: 'OBJECT', properties: { n: { type: 'INTEGER', minimum: 1, maximum: 9 }, s: { type: 'STRING', minLength: 2, enum: ['a', 'b'] }, l: { type: 'ARRAY', minItems: 2, items: { type: 'OBJECT', properties: { x: { type: 'STRING' } } } } } });
  check(messy.properties.n.minimum === undefined && messy.properties.n.maximum === undefined && messy.properties.s.minLength === undefined && messy.properties.s.enum.join() === 'a,b' && messy.properties.l.minItems === undefined && messy.properties.l.items.additionalProperties === false && messy.additionalProperties === false, 'numeric, length and size constraints are stripped, enums kept, nested objects closed');
  for (const [why, schema] of [['oneOf', { type: 'OBJECT', properties: { a: { oneOf: [{ type: 'STRING' }, { type: 'INTEGER' }] } } }], ['a dynamic object with no named properties', { type: 'OBJECT' }], ['a $ref', { type: 'OBJECT', properties: { a: { $ref: '#/x' } } }]]) {
    const req = PRV.buildAnthropicRequest({ modelId: 'claude-fable-5-2', prompt: 'x', schema, temperature: 0.2 });
    check(!req.output_config && /valid JSON value only/.test(req.system) && BAD.every((k) => !(k in req)), `${why}: falls back to strict JSON in text, still no tools or temperature`);
  }

  // --- the replies and their errors
  fake('```json\n{"ok": true}\n```');
  check((await PRV.callModelJSON({ api: keys, modelId: 'claude-sonnet-5-5', prompt: 'x', schema: null })).ok === true, 'a fenced JSON reply is read (Anthropic, no schema)');
  fake({}, { fail: { status: 401, message: 'invalid x-api-key' } });
  await throws(() => PRV.callModelJSON({ api: keys, modelId: 'claude-sonnet-5-5', prompt: 'x', schema: { type: 'OBJECT' } }), /^Anthropic API Error \(claude-sonnet-5-5\): invalid x-api-key/, 'an Anthropic error carries the vendor, the model and its message');
  await throws(() => PRV.callModelJSON({ api: keys, modelId: 'gpt-4o', prompt: 'x', schema: { type: 'OBJECT' } }), /^OpenAI API Error \(gpt-4o\): invalid x-api-key/, 'an OpenAI error carries the vendor, the model and its message');
  await throws(() => PRV.callModelText({ api: keys, modelId: 'gemini-4-neon', prompt: 'x' }), /^Gemini API Error \(gemini-4-neon\): invalid x-api-key/, 'a Gemini error is unchanged');
  globalThis.fetch = async () => ({ ok: true, json: async () => ({ content: [], stop_reason: 'max_tokens' }) });
  await throws(() => PRV.callModelJSON({ api: keys, modelId: 'claude-sonnet-5-5', prompt: 'x', schema: { type: 'OBJECT' } }), /Anthropic returned no JSON \(stop_reason: max_tokens\)/, 'an empty Anthropic reply is named');
  globalThis.fetch = async () => ({ ok: true, json: async () => ({ choices: [{ message: { content: null, refusal: 'no' }, finish_reason: 'stop' }] }) });
  await throws(() => PRV.callModelText({ api: keys, modelId: 'gpt-4o', prompt: 'x' }), /OpenAI returned no text \(refusal: no\)/, 'an OpenAI refusal is named');

  // --- Test Connection: one line per provider in use
  fake({ ok: true });
  let res = await PRV.testConnections({ ...keys, genModelId: 'claude-sonnet-5-5', auditModelId: 'gpt-4o' });
  check(res.length === 2 && res.every((r) => r.ok) && res.map((r) => r.provider).join() === 'anthropic,openai' && calls.length === 2, 'Test Connection tests the Writer provider and the Planner provider, one call each');
  check(/Anthropic \(Claude\): connected to claude-sonnet-5-5 for Writer/.test(res[0].message) && /OpenAI \(ChatGPT\): connected to gpt-4o for Planner and Audit/.test(res[1].message), 'each status line names its provider, model and role');
  fake({ ok: true });
  res = await PRV.testConnections({ ...keys, genModelId: 'gpt-4o', auditModelId: 'gpt-4o' });
  check(res.length === 1 && res[0].roles.join() === 'Writer,Planner and Audit' && calls.length === 1, 'one model used for both roles is tested once');
  fake({ ok: true });
  res = await PRV.testConnections({ ...keys, genModelId: 'gpt-4o', auditModelId: 'gpt-4.1' });
  check(res.length === 2 && res.every((r) => r.provider === 'openai'), 'two models of one provider are each tested');
  fake({ ok: true });
  res = await PRV.testConnections({ apiKey: 'G', anthropicKey: '', openaiKey: 'O', genModelId: 'claude-opus-5-5', auditModelId: 'gemini-4-carbon' });
  check(res.length === 2 && !res[0].ok && /Missing Anthropic API Key/.test(res[0].message) && res[1].ok && calls.length === 1, 'a provider with no key fails by name without a request; the other provider still connects');
  fake({}, { fail: { message: 'Incorrect API key provided' } });
  res = await PRV.testConnections({ ...keys, genModelId: 'gpt-4o', auditModelId: 'claude-haiku-5-5' });
  check(res.every((r) => !r.ok) && /OpenAI API Error \(gpt-4o\): Incorrect API key/.test(res[0].message) && /Anthropic API Error \(claude-haiku-5-5\)/.test(res[1].message), 'a failed test reports the vendor error per provider');

  // --- the keys live in the browser only
  const hyd = S.hydrateState({ chapters: [], vaultDocs: [], settings: { apiKey: '', anthropicKey: '', openaiKey: '' } }, { apiKey: 'G', anthropicKey: 'A', openaiKey: 'O' });
  check(hyd.settings.apiKey === 'G' && hyd.settings.anthropicKey === 'A' && hyd.settings.openaiKey === 'O', 'importing a project keeps all three keys already in this browser');
  const fresh = S.createInitialState().settings;
  check(fresh.anthropicKey === '' && fresh.openaiKey === '' && fresh.genModelPreset === 'claude-opus-5-5' && fresh.auditModelPreset === 'claude-sonnet-5-5' && fresh.polishOn === true, 'new keys start empty; a fresh project writes with Claude Opus 5.5 and Auto-Polish is on');
  globalThis.fetch = realFetch;
}

// ---------------------------------------------------------------------------
console.log('\n# 5d. Read view documents and Copy text (Stages 1 to 5, Read Mode)');
{
  const RT = await lib('readtext.js');
  const D = await lib('direction.js');
  let ch = fullChapter(2);
  ch = { ...ch, label: 'Chapter 2', title: 'Smog Day', purpose: 'Tom finds the smog source.' };
  ch = P.updateBeat(ch, ch.pipeline.beats[0].id, { header: 'Purple sky', bullets: ['Tom notices the sky.', 'TNB shrugs.'], joins: ['Grace'] });
  ch = { ...ch, scenes: ch.scenes.map((x, i) => (i === 0 ? { ...x, title: 'Purple Sky', location: 'Park', lines: [{ ...x.lines[0], mood: 'neutral', lens: 'preset:rose', locked: true }, { ...x.lines[1], lens: '' }, { id: 'a1', type: 'action', speaker: '', text: 'A bus passes.', mood: 'none', flags: [] }] } : x)) };
  const t1 = RT.toText(RT.stage1Doc([ch], ch));
  check(t1.startsWith('# Chapter 2: Smog Day (Story Break)') && t1.includes('Prior Chapter Ending State:') && t1.includes('Chapter Arc Goal:\nTom finds the smog source.') && t1.includes('**1. Purple sky**\n- Tom notices the sky.\n- TNB shrugs.\n[Join: Grace]'), 'Stage 1 copy: prior state, arc goal, numbered bold beat headers, bullets, [Join: ...]');
  check(!/<|\bundefined\b/.test(t1), 'Stage 1 copy has no markup or undefined');
  const t1x = RT.toText(RT.stage1Doc([ch], P.allowBeatException(ch, ch.pipeline.beats[0].id, 'MULTI_JOIN', true)));
  check(t1x.includes('(Approved exception: Multiple party joins on one card)'), 'Stage 1 copy names an approved exception');
  const t2 = RT.toText(RT.stage2Doc(ch));
  check(t2.includes('1. ') && t2.includes('Purple Sky') && t2.includes('(Park)') && /Cast: .* \| Joins: .* \| Line Budget: \d+ to \d+ lines/.test(t2) && t2.includes('State Carried Out:'), 'Stage 2 copy: numbered scene id and title with the room, one quiet metadata line, state carried out');
  const t3 = RT.toText(RT.stage3Doc(ch));
  check(t3.includes('1. Park: Purple Sky\nScene ') && t3.split('\n').filter((x) => /^\d+\. /.test(x)).length === 2, 'Stage 3 copy: numbered room and title, then the one-sentence summary, every scene in order');
  const sc = ch.scenes[0];
  const t4 = RT.toText(RT.sceneScript(sc, 1));
  check(t4.includes('TOM (neutral): ') && t4.includes('[Lens: David Rose]') && t4.includes('TNB: It') && t4.includes('[ACTION] A bus passes.') && !t4.includes('locked'), 'Stage 4 Copy Scene: SPEAKER (emotion): text, lens only when not Auto, action lines tagged');
  check(!RT.toText(RT.sceneScript({ ...sc, lines: [sc.lines[1]] }, 1)).includes('[Lens'), 'an Auto line shows no lens');
  check(RT.lineBlock(sc.lines[0]).locked === true, 'a locked line is marked locked for the screen');
  const tc = RT.toText(RT.chapterScript(ch));
  check(tc.startsWith('# Chapter 2: Smog Day') && tc.indexOf('1. ') < tc.indexOf('2. '), 'Copy Chapter: every scene in order');
  const dir = { pills: ['funnier', 'drier'], note: 'Only Tom is stressed here.' };
  const cx = RT.toText(RT.sceneContextDoc(ch, sc, dir));
  check(cx.includes('Plan (Stages 2 and 3):') && cx.includes('Beat: Story moment 1') && cx.includes('Tone: Funnier, Drier') && cx.includes('Note: Only Tom is stressed here.') && cx.includes('L1 (Tom): David Rose') && cx.indexOf('Plan (Stages 2 and 3)') < cx.indexOf('Dialogue:') && cx.includes('TOM (neutral):'), 'Copy Scene + Context: plan, direction, lenses and dialogue in one block');
  const cn = RT.toText(RT.sceneContextDoc(ch, ch.scenes[1], D.emptyDirection()));
  check(cn.includes('None set.') && cn.includes('All lines on Auto'), 'Copy Scene + Context says so when no direction or lens is set');
  const mech = [{ sceneKey: sc.id, lineIndex: 0, speaker: 'Tom', message: 'Too long.' }];
  const t5a = RT.toText(RT.stage5Doc(ch, 'a', mech, P.linesSig));
  check(t5a.includes('(5A Mechanical Check)') && t5a.includes('L1 (Tom): Too long.') && RT.toText(RT.stage5Doc(ch, 'a', [], P.linesSig)).includes('No mechanical errors.'), 'Stage 5A copy: errors by scene, or a clean line');
  let au = P.applyAudit(ch, sc.id, [{ lineNumber: 2, mode: 'continuity', problem: 'TNB knows too much.', fix: 'Cut it.' }]);
  const t5b = RT.toText(RT.stage5Doc(au, 'b', [], P.linesSig));
  check(t5b.includes('Audit: 1 flag.') && t5b.includes('L2 (continuity): TNB knows too much. Suggested fix: Cut it.') && t5b.includes('Lines:') && t5b.includes('Not audited yet.'), 'Stage 5B copy: flags with the scene lines, unaudited scenes say so');
  let pu = P.setPunchUp(ch, sc.id, [{ text: 'Purple. Sure.', mood: 'neutral' }, { text: sc.lines[1].text, mood: 'none' }, { text: 'A bus passes.' }]);
  const t5c = RT.toText(RT.stage5Doc(pu, 'c', [], P.linesSig));
  check(t5c.includes('L1 before:') && t5c.includes('L1 after:') && t5c.includes('TOM (neutral): Purple. Sure.') && !t5c.includes('L2 before'), 'Stage 5C copy: before and after for changed lines only');
  check(RT.toText(RT.stage5Doc(ch, 'c', [], P.linesSig)).includes('No punch-up to compare yet.'), 'Stage 5C copy with no punch-up says so');
}

// ---------------------------------------------------------------------------
console.log('\n# 5e. Cloud copy: pull on open, push after edits, never over progress this browser has not seen');
{
  const CS = await lib('cloudsync.js');
  const files = new Map(); // branch -> sha of main, and the one project file
  const gh = { branch: false, file: null, puts: 0, big: false };
  const j = (status, body) => ({ status, ok: status >= 200 && status < 300, json: async () => body });
  const fakeFetch = async (url, o = {}) => {
    const m = o.method || 'GET';
    if (url.includes('/git/ref/heads/studio')) return gh.branch ? j(200, { object: { sha: 'b1' } }) : j(404, {});
    if (url.includes('/git/ref/heads/main')) return j(200, { object: { sha: 'm1' } });
    if (url.endsWith('/git/refs') && m === 'POST') { gh.branch = true; return j(201, {}); }
    if (url.includes('/git/blobs/')) return j(200, { content: gh.file.content });
    if (url.includes('/contents/') && m === 'GET') {
      if (!gh.branch || !gh.file) return j(404, {});
      return j(200, { sha: gh.file.sha, content: gh.big ? '' : gh.file.content });
    }
    if (url.includes('/contents/') && m === 'PUT') {
      const b = JSON.parse(o.body);
      if (b.branch !== 'studio') return j(422, { message: 'wrong branch' });
      if ((gh.file && b.sha !== gh.file.sha) || (!gh.file && b.sha)) return j(409, { message: 'sha mismatch' });
      gh.puts++;
      gh.file = { sha: 'sha' + gh.puts, content: b.content };
      return j(200, { content: { sha: gh.file.sha } });
    }
    return j(500, {});
  };
  const cfg = { token: 'tok', repo: 'o/r' };
  const proj = (t) => ({ schema: 1, chapters: [{ id: 'ch1', scenes: [{ lines: [{ text: t }] }] }], auditReports: {}, activeChapterId: 'ch1' });
  check((await CS.readRemote(cfg, fakeFetch)) === null, 'no cloud copy yet reads as null (no branch, no file)');
  const w1 = await CS.writeRemote(cfg, proj('héllo \u2014 wörld'), '', 'Mac Chrome', fakeFetch);
  check(gh.branch && w1.sha === 'sha1' && gh.puts === 1, 'the first save makes the studio branch from main and writes one file, never touching main');
  const r1 = await CS.readRemote(cfg, fakeFetch);
  check(r1.sha === 'sha1' && r1.device === 'Mac Chrome' && r1.project.chapters[0].scenes[0].lines[0].text === 'héllo \u2014 wörld', 'a save reads back exactly, including accents and dashes');
  const w2 = await CS.writeRemote(cfg, proj('two'), 'sha1', 'Mac Chrome', fakeFetch);
  check(w2.sha === 'sha2', 'a save on top of the copy this browser last saw goes through');
  const stale = await CS.writeRemote(cfg, proj('phone'), 'sha1', 'iPhone Safari', fakeFetch);
  check(stale.conflict === true && gh.puts === 2, 'a save on top of an older copy is refused (conflict) and writes nothing');
  gh.big = true;
  check((await CS.readRemote(cfg, fakeFetch)).project.chapters[0].scenes[0].lines[0].text === 'two', 'a file over 1 MiB (GitHub sends no content) is read through the blob');
  gh.big = false;
  const bad = async () => j(401, { message: 'Bad credentials' });
  let msg = '';
  try { await CS.readRemote(cfg, bad); } catch (e) { msg = e.message; }
  check(/refused the token/.test(msg), 'a bad token says so in plain words');
  const D = CS.decideOnOpen;
  const rem = { sha: 'x' };
  check(D({ remote: null, base: null, dirty: true, fresh: true }) === 'none' && D({ remote: null, base: null, dirty: true, fresh: false }) === 'push', 'no cloud copy: a new browser does nothing, a browser with work saves it');
  check(D({ remote: rem, base: null, dirty: false, fresh: true }) === 'pull', 'a new browser pulls the cloud copy');
  check(D({ remote: rem, base: { sha: 'old' }, dirty: false, fresh: false }) === 'pull', 'cloud is newer and nothing here changed: pull');
  check(D({ remote: rem, base: { sha: 'old' }, dirty: true, fresh: false }) === 'conflict' && D({ remote: rem, base: null, dirty: true, fresh: false }) === 'conflict', 'cloud is newer and this browser has its own edits (or its own never-synced work): stop and ask, no merge');
  check(D({ remote: rem, base: { sha: 'x' }, dirty: true, fresh: false }) === 'push' && D({ remote: rem, base: { sha: 'x' }, dirty: false, fresh: false }) === 'none', 'cloud is the copy this browser last saw: push edits, or do nothing');
  check(CS.isFresh({ chapters: [{ scenes: [], pipeline: { beats: [] }, purpose: '' }] }) === true && CS.isFresh({ chapters: [{ scenes: [{}], pipeline: { beats: [] } }] }) === false, 'a browser with no written work counts as fresh');
  check(CS.hashOf('a') !== CS.hashOf('b') && CS.hashOf('abc') === CS.hashOf('abc'), 'the change hash is stable and differs for different text');
  check(CS.CLOUD.branch === 'studio' && CS.CLOUD.branch !== 'main', 'the cloud copy lives on the studio branch, not main');
}

console.log('\n# Chapter Ending Cutscene hands silent facts to the next chapter');
{
  const mk = (n, label) => ({ id: `c${n}`, number: n, label, title: label, purpose: 'x', disabledBannedWords: [], scenes: [], pipeline: P.emptyPipeline() });
  const CUT = "TNB texted Tom: the smog over 2nd Ave turned purple this morning.\nTom has not read the text yet.";
  let c1 = P.setPrior(mk(1, 'Chapter 1'), { location: 'Taxi', party: 'Tom', known: 'Nobody knows about the grey grass.' });
  c1 = P.setBeats(c1, ['One.', 'Two.']);
  c1 = P.approveStage(c1, 'break');
  c1 = P.applyOutline(c1, [row(1), row(2)], maps);
  c1 = P.setEndingCutscene(c1, CUT);
  check(P.emptyPipeline().endingCutscene === '' && P.endingCutsceneLines(c1).length === 2, 'a chapter has an ending cutscene note, one fact per line');
  // unlocked last scene, chapter 2 prior typed by hand: the lines are added once
  let c2 = P.setPrior(mk(2, 'Chapter 2'), { location: 'LA', hook: 'TNB texted come to the loft', party: 'Tom', known: 'Tom saw the monsters.' });
  c2 = P.setBeats(c2, ['A.']);
  let out = P.syncAutoPrior([c1, c2], c2);
  check(out.pipeline.prior.known.split('\n').length === 3 && /not read the text yet/.test(out.pipeline.prior.known) && out.pipeline.prior.edited === true, 'a typed prior state gets the cutscene facts added to its known facts');
  check(P.syncAutoPrior([c1, out], out) === out, 'the merge settles (idempotent)');
  // user deletes one: it stays gone until the cutscene text changes
  const trimmed = P.setPrior(out, { known: 'Tom saw the monsters.' });
  check(P.syncAutoPrior([c1, trimmed], trimmed).pipeline.prior.known === 'Tom saw the monsters.', 'a fact the user removed is not put back');
  const c1b = P.setEndingCutscene(c1, CUT + '\nTom left it unread on the seat.');
  check(/unread on the seat/.test(P.syncAutoPrior([c1b, trimmed], trimmed).pipeline.prior.known), 'a changed cutscene text adds its lines again');
  // automatic prior (last scene locked): the lines are part of the automatic known facts
  let locked = c1;
  for (const sc of locked.scenes) locked = P.applyDraft(locked, sc.id, [line('Tom', 'Hi.')]);
  locked = { ...locked, scenes: locked.scenes.map((sc, i) => (i === locked.scenes.length - 1 ? { ...sc, draftLocked: true } : sc)) };
  let blank = mk(2, 'Chapter 2');
  const auto = P.effectivePrior([locked, blank], blank);
  check(auto.auto === true && /smog over 2nd Ave/.test(auto.known) && /Nobody knows about the grey grass/.test(auto.known), 'an automatic prior carries the cutscene facts after the last scene state');
  check(/CHAPTER ENDING CUTSCENE/.test(PR.buildBreakPrompt({ chapter: locked, prior: auto, facts: 'f' })) && !/CHAPTER ENDING CUTSCENE/.test(PR.buildBreakPrompt({ chapter: blank, prior: auto, facts: 'f' })), 'Stage 1 shows the chapter its own silent ending, only when there is one');
  check(PR.formatPrior(auto).includes('Tom has not read the text yet'), 'the next chapter\'s prompts carry the facts as already-revealed facts');
}

console.log('\n# Beat isolation and the hosted vault refresh');
{
  const mp = [['taxi', 'Taxi Office'], ['town', 'The Square'], ['grands', 'Grandparents house'], ['row', 'Rivituso Row']].map(([id, name]) => ({ id, name, chapters: [] }));
  const b1 = { header: 'Tom Arrives', bullets: ['Outside the Long Island Taxi Co. office (taxi), Tom stretches after his 6-hour Delta One flight.'], joins: [] };
  const r1 = RUN.isolateRow({ mapId: 'town', who: [{ name: 'Tom' }], newFacts: ['The nieces who were waiting for Tom are Grace and Rose.', 'Tom flew Delta One.'] }, b1, mp, 'Tom (solo)');
  check(r1.mapId === 'taxi', 'an id in the card\'s opening clause sets the Map Room (taxi, not town)');
  check(r1.newFacts.length === 1 && r1.newFacts[0] === 'Tom flew Delta One.' && r1.droppedFacts === 1, 'a new fact naming Grace and Rose, who this card never mentions, is dropped');
  const b3 = { header: "Grace's List", bullets: ['Grace reads her written list. #2: muffins wait. Both girls walk with Tom toward Rivituso Row (row).'], joins: [] };
  check(RUN.isolateRow({ mapId: 'town', newFacts: [] }, b3, mp, '').mapId === 'town', 'an id later in the card is a destination, not the room');
  const b5 = { header: 'Kitchen', bullets: ["In Deedee and Boppy's kitchen (grands, door RIVITUSO), Rose hops off."], joins: [] };
  check(RUN.isolateRow({ mapId: 'row', newFacts: ['Rose licked a muffin.'] }, b5, mp, 'Tom, Grace').mapId === 'grands', 'an id followed by a door note still resolves');
  check(RUN.isolateRow({ mapId: 'row', newFacts: ['Grace joins.'] }, b5, mp, 'Tom, Grace').newFacts.length === 1, 'a name already in the party or story is kept');
  check(RUN.isolateRow({ mapId: 'x' }, { header: 'h', bullets: ['In the void (nowhere), Tom waits.'] }, mp, '').mapId === 'x', 'an id that is not a playable map is ignored');
  check(/BEAT ISOLATION RULE/.test(PR.buildOutlinePrompt({ chapter: chapterWith(2), prior: P.priorOf(chapterWith(2)), maps: mp, facts: 'f' })), 'Stage 2 (outline) carries the Beat Isolation Rule');
  const ch2f = P.applyOutline(P.approveStage(chapterWith(2), 'break'), [row(1), row(2)], maps);
  check(/BEAT ISOLATION RULE/.test(PR.buildRowPrompt({ chapter: ch2f, sceneIndex: 0, beat: ch2f.pipeline.beats[0], state: P.chainStates(ch2f, P.priorOf(ch2f))[0], nextScene: ch2f.scenes[1], maps: mp, facts: 'f' })), 'Stage 2 (Regenerate Row) carries it');
  check(/BEAT ISOLATION RULE/.test(PR.buildFunctionalPrompt({ chapter: ch2f, states: P.chainStates(ch2f, P.priorOf(ch2f)) })), 'Stage 3 carries it');
  // hosted vault: an old browser copy with no `source` that is untouched follows the hosted file
  const old = [{ name: 'comedy-bible.md', content: '# Comedy Bible\nold rows', uploadedContent: '# Comedy Bible\nold rows', inject: true }];
  const merged = V.mergeHostedDefaults(old, { 'comedy-bible.md': '# Comedy Bible\nnew rows with Attitude polarity' });
  check(/Attitude polarity/.test(merged.find((d) => d.name === 'comedy-bible.md').content), 'an untouched old copy of a straight-copy doc is refreshed from the hosted file');
  const edited = [{ name: 'comedy-bible.md', content: '# Comedy Bible\nmy own edit', uploadedContent: '# Comedy Bible\nold rows', inject: true }];
  check(/my own edit/.test(V.mergeHostedDefaults(edited, { 'comedy-bible.md': '# Comedy Bible\nnew' }).find((d) => d.name === 'comedy-bible.md').content), 'an edited doc is never overwritten');
  const other = [{ name: 'comedy-bible.md', content: '# My notes\nsomething', uploadedContent: '# My notes\nsomething', inject: true }];
  check(/something/.test(V.mergeHostedDefaults(other, { 'comedy-bible.md': '# Comedy Bible\nnew' }).find((d) => d.name === 'comedy-bible.md').content), 'an upload with another opening line is left alone');
}

console.log('\n# Stage 3 anchors, polarity slice and the Stage 4 upstream-drift rule');
{
  const ch = P.applyOutline(P.approveStage(chapterWith(2), 'break'), [row(1), row(2)], maps);
  const states = P.chainStates(ch, P.priorOf(ch));
  const pol = V.polarityBlock(realDocs(), ['Tom', 'TNB']);
  check(/Tom:/.test(pol) && /lie-flat|1A/i.test(pol), 'the polarity block carries Tom\'s Attitude polarity row from the comedy bible');
  const p3 = PR.buildFunctionalPrompt({ chapter: ch, states, facts: 'FACT-X', polarity: pol });
  check(/NO TROPE INFERENCE/.test(p3) && /NEVER translate "stretches after a 6-hour Delta One flight"/.test(p3) && /NO EDITORIAL LABELS/.test(p3) && /Sparkling Diamond Gold Soup Dumpling Squishy/.test(p3), 'Stage 3 forbids invented states and editorial labels and names the anchors to keep');
  check(/SPEAKER ATTITUDE POLARITY/.test(p3) && /FACT-X/.test(p3), 'Stage 3 carries the polarity slice and the hard world-state facts');
  const p2 = PR.buildOutlinePrompt({ chapter: ch, prior: P.priorOf(ch), maps: [{ id: 'jpark', name: 'x', chapters: [] }], facts: 'f', polarity: pol });
  check(/NO TROPE INFERENCE/.test(p2) && /SPEAKER ATTITUDE POLARITY/.test(p2), 'Stage 2 (outline) carries the no-trope rule and the polarity slice');
  const p2r = PR.buildRowPrompt({ chapter: ch, sceneIndex: 0, beat: ch.pipeline.beats[0], state: states[0], nextScene: ch.scenes[1], maps: [{ id: 'jpark', name: 'x', chapters: [] }], facts: 'f', polarity: pol });
  check(/SPEAKER ATTITUDE POLARITY/.test(p2r), 'Stage 2 (Regenerate Row) carries the polarity slice');
  check(/UPSTREAM DRIFT/.test(S4.WRITER_SYSTEM) && /absent from NEW FACTS THIS SCENE ESTABLISHES/.test(CR.CRITIC_SYSTEM) && /Precedence: HARD WORLD-STATE FACTS first/.test(CR.CRITIC_SYSTEM) && /SPEAKER PROFILES outrank NEW FACTS THIS SCENE ESTABLISHES and the FUNCTIONAL SUMMARY/.test(S4.WRITER_SYSTEM), 'Stage 4 Writer and Critic check 10 put the hard world-state facts over the beat, new facts and the summary');
}

console.log('\n# Real-world plausibility rule (ssplausible1)');
{
  const RULE = "REAL-WORLD PLAUSIBILITY: Outside the game's explicit supernatural mystery, all human behavior, workplaces, institutions, and character anecdotes must obey everyday real-world common sense and physical reality. Never invent cartoon slapstick props, absurd coincidences, or forced thematic segues just to connect a character's anecdote to an object in the room. If canon does not specify the exact prop of a background story, keep the beat's premise plain and believable rather than inventing bizarre micro-details.";
  const ch = fullChapter(2);
  const brk = PR.buildBreakPrompt({ chapter: ch, prior: null, facts: 'f' });
  const out = PR.buildOutlinePrompt({ chapter: ch, prior: null, maps, facts: 'f' });
  const row = PR.buildRowPrompt({ chapter: ch, sceneIndex: 0, beat: ch.pipeline.beats[0], state: { in: {} }, nextScene: null, maps, facts: 'f' });
  check(brk.includes(RULE) && out.includes(RULE) && row.includes(RULE), 'Stage 1, Stage 2 and Regenerate Row carry the real-world plausibility rule');
  check(!/\(|\u2014/.test(RULE), 'the rule has no parenthetical example and no em dash');
}

console.log(fails ? `\nFAILED ${fails}` : '\nALL PASS');
process.exit(fails ? 1 : 0);
