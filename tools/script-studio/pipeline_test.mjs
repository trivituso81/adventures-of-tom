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
const C = await lib('constants.js');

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
  ch = P.updateBeat(ch, beat2.id, beat2.text);
  check(P.syncReport(ch).every((r) => r.draft === 'drafted'), 'putting the beat back the way it was clears the flag (it is worked out, not stored)');
  ch = P.updateBeat(ch, beat2.id, 'A different story moment.');
  ch = P.markRowSynced(ch, ch.scenes[1].id);
  rep = P.syncReport(ch);
  check(rep[1].ledger === 'ok' && rep[1].summary === 'ok' && rep[1].draft === 'drafted', 'reviewing the row and marking it up to date clears the scene downstream');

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
  ch = P.restoreBeatFor(ch, ch.scenes[2].id);
  check(ch.pipeline.beats.length === 3 && P.syncReport(ch)[2].ledger === 'ok', 'Restore beat card brings it back');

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
  let ch = P.approveStage(chapterWith(4), 'break');
  ch = P.applyOutline(
    ch,
    [row(1, { join: 'TNB' }), row(2, { mapId: 'jpark', budget: 'turning' }), row(3, { mapId: 'jpark', budget: 'turning', join: 'Nara', wayfinding: 'Head to the park' }), row(4, { mapId: 'tomhouse', leaves: ['TNB'] })],
    maps
  );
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
  check(ch.scenes.filter((s) => s.turningPoint).length === 1 && ch.scenes[3].turningPoint && P.budgetOf(ch.scenes[1]).max === 6 && P.budgetOf(ch.scenes[3]).max === 8, 'switching the toggle on for one row switches it off everywhere else');
  ch = P.editRow(ch, ch.scenes[0].id, { budget: 'turning' }, maps);
  check(P.budgetOf(ch.scenes[0]).max === 6 && P.validateOutline(ch, maps).errors.some((e) => /Turning Point toggle/.test(e)), '7 to 8 without the toggle is refused');
  ch = P.editRow(ch, ch.scenes[0].id, { budget: 'standard', mapId: 'nowhere', join: 'TNB and Olivia' }, maps);
  const errs = P.validateOutline(ch, maps).errors.join(' | ');
  check(/not a playable map ID/.test(errs), 'a map id outside the playable map list blocks approval');
  check(/more than one character/.test(errs), 'two joins in one row block approval');
  let two = P.addBeat(ch, null, 'A new beat.');
  check(P.beatsWithoutRow(two).length === 1 && P.validateOutline(two, maps).errors.some((e) => /no scene row/.test(e)), 'a beat without a row blocks approval (one beat is one row)');
  check(P.validateBreak(P.setBeats(chapterWith(1), ['Tom and Grace meet. Olivia joins and Bobby joins the party.'])).errors.some((e) => /Two party joins/.test(e)), 'two joins on one beat card block Stage 1 approval');
  check(P.validateBreak(P.setBeats(chapterWith(1), ['A flight attendant hands Tom a drink.'])).errors.some((e) => /In-transit/.test(e)), 'an in-transit beat blocks Stage 1 approval');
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
  check(br.texts.length === 1 && br.droppedTransit === 1, 'in-transit beats are stripped in code and counted');
}

// ---------------------------------------------------------------------------
console.log('\n# 5. Stage 4 micro-context payload (no full-vault dump)');
{
  const docs = realDocs();
  const vaultTokens = docs.reduce((n, d) => n + Math.ceil(d.content.length / 4), 0);
  let ch = P.approveStage(chapterWith(2), 'break');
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
  check(/write between 2 and 4 spoken lines/.test(pay.prompt) && /Spoken dialogue lines ONLY/.test(pay.prompt) && /ONE natural conversational thought per line/.test(pay.prompt), 'the writer rules: dialogue only, line budget, one thought per line');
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
console.log('\n# 6. Stage 5A mechanical rules (code only)');
{
  const codes = (lines, opts) => L.lintScene(lines, [], opts).map((e) => e.code);
  check(codes([line('Tom', 'Hi.'), line('TNB', 'Ok.')]).length === 0, 'there is NO minimum length: a 3-character line passes');
  check(codes([line('Tom', 'x'.repeat(115)), line('TNB', 'Fine.')]).length === 0, 'a 115-character line passes');
  check(codes([line('Tom', 'x'.repeat(116))]).includes('LONG'), 'a 116-character line fails');
  check(codes([line('Tom', 'Well — no.')]).includes('EM_DASH'), 'an em dash fails');
  check(codes([line('Narrator', 'The sun sets.')]).includes('NARRATOR_BAN'), 'a narrator line fails');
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
  check(ch.pipeline.beats.length === 2 && ch.scenes[0].beatId === ch.pipeline.beats[0].id && ch.pipeline.beats[0].text === 'Old beat 1 second part', 'each old scene becomes one beat card and one row');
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

console.log(fails ? `\nFAILED ${fails}` : '\nALL PASS');
process.exit(fails ? 1 : 0);
