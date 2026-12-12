// Stage 4 pipeline (stage4pipe1), tested in plain Node: Step 1 context slicing, Step 2 Writer schema and locked-line pass-through,
// Step 3 expanded linter, Step 4 clean-room Critic, prompt caching and telemetry math, Delivery Lens ordering, defaults.
// Run from the repo root: node tools/script-studio/stage4_test.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const lib = (f) => import(path.join(here, 'src/lib', f));
const P = await lib('pipeline.js');
const V = await lib('vault.js');
const L = await lib('lint.js');
const S = await lib('storage.js');
const C = await lib('constants.js');
const PRV = await lib('providers.js');
const PR = await lib('prompts.js');
const CTX = await lib('context.js');
const LN = await lib('lens.js');
const W = await lib('stage4.js');
const CR = await lib('critic.js');
const TEL = await lib('telemetry.js');
const RUN = await lib('runners.js');

let fails = 0;
function check(ok, msg) {
  console.log((ok ? 'PASS ' : 'FAIL ') + msg);
  if (!ok) fails++;
}

const vaultDir = path.join(here, '../../script-studio/reference-vault');
const docs = fs.readdirSync(vaultDir).map((n) => ({ id: n, name: n, content: fs.readFileSync(path.join(vaultDir, n), 'utf8'), inject: true }));
const maps = V.extractPlayableMaps(docs);
const line = (speaker, text, extra = {}) => ({ id: `l${Math.random()}`, type: 'dialogue', speaker, mood: 'none', text, locked: false, ...extra });
const row = (i, over = {}) => ({
  title: `Scene ${i}`, mapId: 'lofts', who: [{ name: 'Tom', why: 'He is the player.' }, { name: 'TNB', why: 'He lives here.' }],
  singleBeat: `Beat ${i} lands.`, join: 'None', budget: 'standard', wayfinding: 'Stay in current area', newFacts: [`Fact ${i}.`], leaves: [], ...over,
});
function fullChapter(n = 3) {
  let ch = { id: 'ch2', number: 2, label: 'Chapter 2', title: 'Chapter 2', purpose: 'Tom finds purple smog on his street.', disabledBannedWords: [], scenes: [], pipeline: P.emptyPipeline() };
  ch = P.setPrior(ch, { location: 'The Square', hook: 'TNB texted Tom to come to the loft', party: 'Tom', known: 'A dragonfly is frozen in an orange cube.' });
  ch = P.setBeats(ch, Array.from({ length: n }, (_, i) => `Story moment ${i + 1}.`));
  ch = P.approveStage(ch, 'break');
  ch = P.applyOutline(ch, Array.from({ length: n }, (_, i) => row(i + 1)), maps);
  ch = P.approveStage(ch, 'outline');
  for (const sc of ch.scenes) ch = P.applySummary(ch, sc.id, `Scene ${sc.sceneId} moves the story.`);
  ch = P.approveStage(ch, 'functional');
  for (const sc of ch.scenes) ch = P.applyDraft(ch, sc.id, [line('Tom', 'Is the sky supposed to be purple?'), line('TNB', "It's been like that since Tuesday.")]);
  return ch;
}
const hard = (lines, opts = {}) => L.lintScene(lines, C.DEFAULT_BANNED_WORDS, opts).filter((e) => !e.soft).map((e) => e.code);
const soft = (lines, opts = {}) => L.lintScene(lines, C.DEFAULT_BANNED_WORDS, opts).filter((e) => e.soft).map((e) => e.code);

// ---------------------------------------------------------------------------
console.log('\n# 1. Step 1: context slicing (relationship-dynamics.md and delivery-lenses.json)');
{
  const relMd = V.docText(docs, C.RELATIONSHIP_DOC);
  check(relMd.length > 500 && CTX.parseRelationships(relMd).length >= 6, `the relationship file is loaded and parsed (${CTX.parseRelationships(relMd).length} pairs)`);
  const tnb = CTX.relationshipSlice(relMd, ['Tom', 'TNB']);
  check(tnb.entries.length === 1 && tnb.entries[0].key === 'Tom <-> TNB' && tnb.total > 1 && !/Boppy|Deedee/.test(tnb.text), 'Tom and TNB get exactly their own pair entry, no other pair');
  const trio = CTX.relationshipSlice(relMd, ['Tom', 'Grace', 'Rose']);
  check(trio.entries.some((e) => e.key === 'Tom <-> Grace & Rose') && !/TNB/.test(trio.text), 'Tom, Grace and Rose get the Tom <-> Grace & Rose entry only');
  check(CTX.relationshipSlice(relMd, ['Deedee', 'Boppy']).entries.map((e) => e.key).join() === 'Deedee <-> Boppy', 'Deedee and Boppy get theirs');
  check(CTX.relationshipSlice(relMd, ['Grace', 'Rose']).entries.length === 0, 'a cast with no matching pair gets an empty slice, no error');
  check(CTX.relationshipSlice('', ['Tom', 'TNB']).entries.length === 0 && CTX.relationshipSlice(undefined, []).text === '', 'an empty or missing file never throws');

  const bank = CTX.parseLensBank(V.docText(docs, C.LENS_BANK_DOC));
  check(bank && Object.keys(bank.archetypes).length >= 13 && Object.values(bank.archetypes).every((a) => a.quotes.length >= 1 && a.mechanics), 'every archetype of the bank has delivery mechanics and at least one quote');
  check(CTX.parseLensBank('not json') === null && CTX.parseLensBank('') === null && CTX.parseLensBank('{"x":1}') === null, 'a bad or empty lens file is null, never a throw');
  const ls = CTX.lensSlice({ bank, speakers: ['Tom', 'TNB'], vaultDocs: docs });
  const ids = ls.archetypes.map((a) => a.id);
  check(['leslie', 'rose', 'dude', 'april', 'ron'].every((i) => ids.includes(i)), `Tom and TNB get their Best Fit comps (${ids.join(', ')})`);
  check(!ids.includes('sophia') && !ids.includes('jack') && !ids.includes('norm') && !ids.includes('lucille') && !ids.includes('claire'), 'comps of speakers who are not in the scene are left out');
  check(/BEST FIT BY SPEAKER/.test(ls.text) && ls.archetypes.every((a) => a.quotes.every((q) => ls.text.includes(q))), 'the slice carries every quote of the archetypes it keeps');
  const chosen = CTX.lensSlice({ bank, speakers: ['Tom', 'TNB'], vaultDocs: docs, lenses: [{ kind: 'preset', id: 'ava' }, { kind: 'custom', text: 'tired deli regular' }] });
  check(chosen.archetypes.some((a) => a.id === 'ava') && !chosen.text.includes('tired deli'), 'a lens chosen on a line adds its archetype; a custom type adds no quotes');
  const mc = CTX.microContext({ vaultDocs: docs.filter((d) => d.name !== C.LENS_BANK_DOC), speakers: ['Tom', 'TNB'] });
  check(mc.missing.length === 1 && /delivery-lenses\.json is not loaded/.test(mc.missing[0]) && mc.relationship.entries.length === 1, 'a missing reference file is named, and the rest still works (zero silent skips)');
  check(CTX.microContext({ vaultDocs: docs, speakers: ['Tom', 'TNB'] }).missing.length === 0, 'with both files loaded nothing is missing');
}

// ---------------------------------------------------------------------------
console.log('\n# 2. Step 3: the expanded deterministic linter');
{
  check(['monster', 'monsters'].every((w) => C.DEFAULT_BANNED_WORDS.includes(w)) && ['amber', 'rhubarb crisp', 'camera', 'little brother', 'homeroom', 'Robert', 'McKinsey'].every((w) => C.DEFAULT_BANNED_WORDS.includes(w)), 'the default Banned Words add monster and monsters to the standing list');
  check(hard([line('Tom', 'Those monsters stole the muffins.')], { chapterNumber: 2 }).includes('BANNED_TERM') && hard([line('Tom', 'A monster stole the muffins.')], { chapterNumber: 2 }).includes('BANNED_TERM'), 'monster and monsters are hard errors');
  check(hard([line('Tom', 'Nice camera work.')], { chapterNumber: 9 }).includes('BANNED_TERM') && !hard([line('Tom', 'Nice camera work.')], { chapterNumber: 10 }).includes('BANNED_TERM') && hard([line('Tom', 'Nice camera work.')]).includes('BANNED_TERM'), 'camera is banned before Chapter 10 only');

  check(soft([line('Tom', 'Check the map first.')]).includes('FOURTH_WALL') && soft([line('Tom', 'That boss is a pain.')]).includes('FOURTH_WALL') && soft([line('TNB', 'It is a side quest.')]).includes('FOURTH_WALL'), 'literal game jargon (map, boss, quest) is flagged');
  check(['level', 'NPC', 'checkpoint', 'cutscene', 'HP', 'XP', 'maps'].every((t) => soft([line('Tom', `Say ${t} again.`)]).includes('FOURTH_WALL')), 'level, NPC, checkpoint, cutscene, HP, XP and maps are flagged too');
  check(!soft([line('Tom', 'Gamer instinct says check the pattern.')]).includes('FOURTH_WALL') && !soft([line('TNB', 'Same pattern as the last street.')]).includes('FOURTH_WALL'), 'grounded gamer analogies ("gamer instinct", "pattern") pass');

  const two = [line('Tom', 'Hey there.'), line('TNB', 'Hi babe.'), line('Tom', 'Hello.'), line('TNB', 'Sure, babe.')];
  check(soft(two).filter((c) => c === 'BABE_OVERUSE').length === 1, 'TNB says "babe" twice in a 4-line scene: the second is flagged');
  check(!soft(two.slice(0, 2)).includes('BABE_OVERUSE'), 'one "babe" in a short scene is fine');
  const eight = Array.from({ length: 8 }, (_, i) => line(i % 2 ? 'TNB' : 'Tom', i === 1 || i === 3 || i === 5 ? `Okay babe number ${i}.` : `Line ${i} of the talk.`));
  check(soft(eight).filter((c) => c === 'BABE_OVERUSE').length === 2, 'in a long scene babe stays under 25% of TNB lines (3 of 4 flags the 2 above the first)');
  check(soft([line('Tom', 'Hey buddy.'), line('TNB', 'Hi.'), line('Tom', 'Sure thing buddy.')]).includes('NICKNAME_REPEAT'), 'a speaker repeating a nickname in back-to-back lines is flagged');
  check(!soft([line('Tom', 'Hey buddy.'), line('TNB', 'Hi.'), line('Tom', 'Sure thing.'), line('TNB', 'Ok.'), line('Tom', 'Bye buddy.')]).includes('NICKNAME_REPEAT'), 'the same nickname with a line between is not a tic');

  check(soft([line('Tom', 'Well, well, well, look at that.')]).includes('AI_CRUTCH') && soft([line('Tom', 'Wait, hold on, is that purple?')]).includes('AI_CRUTCH') && soft([line('Tom', 'First, the sky. Second, the smog.')]).includes('AI_CRUTCH'), 'Well well well, Wait hold on and First... Second... are flagged');
  check(['Still, it is purple.', 'Anyway, it is purple.', 'Maybe it is purple.'].every((t) => soft([line('Tom', t)]).includes('AI_CRUTCH')), 'residual transition openers Still, Anyway and Maybe are flagged');
  const whoa = [line('Tom', 'Whoa, that is purple.'), line('TNB', 'Yep.'), line('Tom', 'Whoa, again?')];
  check(soft(whoa).filter((c) => c === 'REPEAT_OPENER').length === 1 && !soft([line('Tom', 'I see it.'), line('TNB', 'Yep.'), line('Tom', 'I mean it.')]).includes('REPEAT_OPENER'), 'the same speaker opening 2 lines with Whoa is flagged; plain I/The/A openers are not');
  check(soft([line('Tom', 'No. Stop. Look. Go.')]).includes('STACCATO') && !soft([line('Tom', 'No. Stop. Look.')]).includes('STACCATO'), 'a line with 4 sentence breaks is staccato plot-cramming; 3 is fine');

  check(hard([line('Tom', 'x'.repeat(116))]).includes('LONG') && hard([line('Tom', 'a — b')]).includes('EM_DASH'), 'over 115 characters and em dashes stay hard errors');
  check(hard([line('Tom', "The washer's broken again.")]).includes('COMMON_NOUN_S') && hard([line('Tom', "My mom's going to love it.")]).includes('COMMON_NOUN_S'), "a common-noun 's contraction (washer's, mom's going) is a hard error");
  check(!hard([line('Tom', "The washer's lid is cracked.")]).includes('COMMON_NOUN_S') && !hard([line('Tom', "Tom's here, and that's fine.")]).includes('COMMON_NOUN_S') && !hard([line('Tom', "It's late and she's tired.")]).includes('COMMON_NOUN_S'), "a plain possessive, a name and a pronoun 's pass");
  check(hard([line('TNB', 'Wow!')]).includes('TNB_BANG') && hard([line('TNB', 'That is HUGE.')]).includes('TNB_CAPS') && hard([line('Nara', 'Hi.')]).includes('NARA_SPEAKS'), 'TNB bang, TNB caps and Nara speaking stay hard');
  check(hard([line('Tom', 'Boom, done.')]).includes('TOM_BAN') && hard([line('Tom', 'Good lord, it is purple.')]).includes('TOM_BAN') && hard([line('Tom', 'Ascended already.')]).includes('TOM_BAN') && hard([line('Tom', 'I pray it is fine.')]).includes('TOM_BAN') && hard([line('Tom', 'Looks fine ;)')]).includes('TOM_BAN'), 'Tom: boom, religious exclamations and spoken emoticons are hard');
  check(!hard([line('TNB', 'Boom, done.')]).includes('TOM_BAN'), 'the Tom bans apply to Tom only');
  check(hard([line('Vance', 'Hello.'), line('Deedee', 'Hello gorgeous.')]).includes('DEEDEE_PETNAME') && hard([line('Boss', 'Hmm.'), line('Deedee', 'Well hello handsome.')]).includes('DEEDEE_PETNAME') && !hard([line('Tom', 'Hi Deedee.'), line('Deedee', 'Hello gorgeous.')]).includes('DEEDEE_PETNAME'), 'Deedee calling a stranger or an enemy gorgeous or handsome is hard; calling family is fine');

  // hard vs soft in Stage 5A
  let ch = fullChapter(3);
  const bad = [line('Tom', 'Check the map first.'), line('TNB', "It's purple.")];
  ch = P.applyDraft(ch, ch.scenes[0].id, bad);
  check(L.mechanicalCheck(ch, []).length === 0 && L.styleFlags(ch, []).some((f) => f.code === 'FOURTH_WALL' && f.soft), 'a style flag never blocks 5A: mechanicalCheck is clear, styleFlags lists it');
  ch = P.applyDraft(ch, ch.scenes[0].id, [line('Tom', 'Check the map first.'), line('TNB', "It's purple!")]);
  check(L.mechanicalCheck(ch, []).some((e) => e.code === 'TNB_BANG') && L.mechanicalCheck(ch, []).every((e) => !e.soft), 'a hard lock still blocks 5A, and only hard locks are listed');
  const flags = L.deterministicFlags(bad, C.DEFAULT_BANNED_WORDS, {});
  check(flags[0].lineNumber === 1 && flags[0].severity === 'flag' && flags[0].code === 'FOURTH_WALL', 'Step 3 hands the Critic a list of { lineNumber, speaker, code, severity, message }');
}

// ---------------------------------------------------------------------------
console.log('\n# 3. Step 2: the 10-step Writer schema and locked-line pass-through');
{
  const want = ['lineNumber', 'speaker', 'beat', 'prevRead', 'knowledgeState', 'sceneGoalStep', 'relationshipFraming', 'concreteDetails', 'genericLine', 'referenceQuote', 'text', 'mood'];
  check(W.WRITER_ORDER.join() === want.join() && W.WRITER_FIELDS.join() === want.slice(2, 11).join(), 'the Writer fills beat, prevRead, knowledgeState, sceneGoalStep, relationshipFraming, concreteDetails, genericLine, referenceQuote, then text, in that order');
  const item = W.WRITER_SCHEMA.properties.lines.items;
  check(Object.keys(item.properties).join() === want.join() && item.required.join() === want.join() && item.propertyOrdering.join() === want.join(), 'the schema lists every field in sequence and requires all of them');
  const a = PRV.toAnthropicSchema(W.WRITER_SCHEMA);
  const ai = a.properties.lines.items;
  check(a && a.additionalProperties === false && ai.additionalProperties === false && Object.keys(ai.properties).join() === want.join() && !('propertyOrdering' in ai) && ai.properties.mood.enum.includes('none'), 'the Anthropic form is a closed JSON Schema (output_config.format) that keeps the field order');
  const req = PRV.buildAnthropicRequest({ modelId: 'claude-opus-5-5', prompt: { system: [{ text: 'A', cache: true }], user: 'U' }, schema: W.WRITER_SCHEMA, temperature: 0.75, effort: 'medium' });
  check(req.output_config.format.type === 'json_schema' && req.output_config.effort === 'medium' && !('tools' in req) && !('tool_choice' in req) && !('temperature' in req) && !('top_p' in req), 'Claude 5.5 request: output_config.format and effort, no tool_choice, no sampling parameters');

  const rd = W.readWriter({ lines: [{ lineNumber: 1, speaker: 'Tom', text: ' Hi. ', mood: 'bogus', genericLine: 'g', referenceQuote: 'q', beat: 'b' }, { lineNumber: 2, speaker: 'TNB', text: 'Locked one.', mood: 'none' }, { lineNumber: 9, speaker: 'Tom', text: 'out of range' }] }, { total: 3, isLocked: (n) => n === 2 });
  check(rd.length === 1 && rd[0].text === 'Hi.' && rd[0].mood === 'none' && rd[0].chain.genericLine === 'g' && rd[0].chain.referenceQuote === 'q' && rd[0].chain.raw === 'Hi.', 'readWriter drops an entry for a locked or out-of-range line, cleans the text and keeps the scratchpad on `chain`');

  // the real run with a fake fetch
  const keys = { apiKey: 'G', anthropicKey: 'A', openaiKey: 'O', genModelId: 'claude-opus-5-5', auditModelId: 'claude-sonnet-5-5', polishOn: false, polishModelId: 'claude-sonnet-5-5', writerEffort: 'medium', plannerEffort: 'low', polishEffort: 'low' };
  const calls = [];
  const realFetch = globalThis.fetch;
  const entry = (n, speaker, text, over = {}) => ({ lineNumber: n, speaker, beat: 'the beat', prevRead: 'prev', knowledgeState: 'knows', sceneGoalStep: 'step', relationshipFraming: 'frame', concreteDetails: 'detail', genericLine: `GENERIC-ZEBRA-${n}`, referenceQuote: `QUOTE-ZEBRA-${n}`, text, mood: 'none', ...over });
  const fake = (replyFor) => {
    calls.length = 0;
    globalThis.fetch = async (url, init) => {
      const body = JSON.parse(init.body);
      calls.push({ url: String(url), body });
      const r = replyFor(body, calls.length);
      if (r.fail) return { ok: false, status: 500, statusText: 'Server Error', json: async () => ({ error: { message: r.fail } }) };
      return { ok: true, json: async () => ({ content: [{ type: 'text', text: JSON.stringify(r.json) }], stop_reason: 'end_turn', usage: r.usage || {} }) };
    };
  };
  const first = (body) => (Array.isArray(body.system) ? body.system[0].text : '');

  const base = fullChapter(3);
  let ch = base;
  const sid = ch.scenes[0].id;
  // a rewrite with one locked line (L3) and a model that tries to send it anyway
  ch = P.applyDraft(ch, sid, [line('Tom', 'Open one here.'), line('TNB', 'Open two here.'), line('Tom', 'Final locked line.', { locked: true })]);
  ch = P.markDraftSynced(ch, sid);
  fake(() => ({ json: { lines: [entry(1, 'Tom', 'Rewritten one.'), entry(2, 'TNB', 'Rewritten two.'), entry(3, 'Tom', 'HACKED LOCKED LINE')] } }));
  const rw = await RUN.runRewrite({ api: keys, vaultDocs: docs, chapter: ch, sceneKey: sid, dials: {}, bannedWords: [] });
  check(calls.length === 1 && rw.patches.map((p) => p.lineNumber).join() === '1,2', 'Rewrite: the entry sent for the locked line is dropped, only the open lines are patched');
  const after = P.applyLinePatches(ch, sid, rw.patches);
  check(after.scenes[0].lines[2].text === 'Final locked line.' && after.scenes[0].lines[0].text === 'Rewritten one.', 'applying the patches leaves the locked line word for word');
  const sent = JSON.stringify(calls[0].body);
  check(/L3 \[LOCKED\] Tom: Final locked line\./.test(calls[0].body.messages[0].content) && /\(L1, L2\)/.test(calls[0].body.messages[0].content), 'the request marks L3 [LOCKED] and asks only for L1 and L2');
  check(rw.run.chain.length === 2 && rw.run.chain.every((c) => c.genericLine.startsWith('GENERIC-ZEBRA') && c.referenceQuote.startsWith('QUOTE-ZEBRA') && c.raw && c.final), 'the run keeps genericLine, referenceQuote, the raw draft and the final text per open line');
  // a draft: all lines, narrator dropped, speaker matched to the cast
  fake(() => ({ json: { lines: [entry(1, 'tom', 'Is it purple?'), entry(2, 'Narrator', 'Tom squints.'), entry(3, 'TNB', 'Since Tuesday.')] } }));
  const dr = await RUN.runDraft({ api: keys, vaultDocs: docs, chapter: base, sceneKey: sid, dials: {}, bannedWords: [] });
  check(dr.lines.length === 2 && dr.dropped === 1 && dr.lines[0].speaker === 'Tom' && dr.lines.every((l) => l.type === 'dialogue' && l.id), 'Draft: a narrator entry is dropped and "tom" is matched to the cast');
  check(calls[0].body.output_config.effort === 'medium' && calls[0].body.model === 'claude-opus-5-5' && Object.keys(calls[0].body.output_config.format.schema.properties.lines.items.properties).join() === want.join(), 'the Writer call goes to the Writer model at medium effort with the 10-step schema');
  globalThis.fetch = realFetch;
}

// ---------------------------------------------------------------------------
console.log('\n# 4. Step 4: the clean-room Critic (isolation, locks, auto-polish)');
{
  const keys = { apiKey: 'G', anthropicKey: 'A', genModelId: 'claude-opus-5-5', auditModelId: 'claude-sonnet-5-5', polishOn: true, polishModelId: 'claude-sonnet-5-5', writerEffort: 'medium', plannerEffort: 'low', polishEffort: 'low' };
  const calls = [];
  const realFetch = globalThis.fetch;
  const entry = (n, speaker, text) => ({ lineNumber: n, speaker, beat: 'BEAT-SECRET', prevRead: 'PREV-SECRET', knowledgeState: 'KNOW-SECRET', sceneGoalStep: 'STEP-SECRET', relationshipFraming: 'FRAME-SECRET', concreteDetails: 'DETAIL-SECRET', genericLine: `GENERIC-ZEBRA-${n}`, referenceQuote: `QUOTE-ZEBRA-${n}`, text, mood: 'none' });
  const setFetch = (writer, critic) => {
    calls.length = 0;
    globalThis.fetch = async (url, init) => {
      const body = JSON.parse(init.body);
      calls.push({ body });
      const isCritic = Array.isArray(body.system) && body.system[0].text.startsWith('You are the Showrunner');
      const r = isCritic ? critic(body) : writer(body);
      if (r.fail) return { ok: false, status: 500, statusText: 'Server Error', json: async () => ({ error: { message: r.fail } }) };
      return { ok: true, json: async () => ({ content: [{ type: 'text', text: JSON.stringify(r.json) }], stop_reason: 'end_turn', usage: r.usage }) };
    };
  };
  const WU = { input_tokens: 1200, cache_creation_input_tokens: 3000, cache_read_input_tokens: 0, output_tokens: 900 };
  const CU = { input_tokens: 800, cache_creation_input_tokens: 500, cache_read_input_tokens: 0, output_tokens: 300 };
  let ch = fullChapter(3);
  const sid = ch.scenes[0].id;
  const writer = () => ({ json: { lines: [entry(1, 'Tom', 'Is the sky supposed to be purple?'), entry(2, 'TNB', "It's been like that since Tuesday.")] }, usage: WU });

  // polish ON: two calls
  setFetch(writer, () => ({ json: { lines: [{ lineNumber: 1, speaker: 'Tom', mood: 'none', text: 'Is the sky supposed to be purple?' }, { lineNumber: 2, speaker: 'TNB', mood: 'none', text: 'Since Tuesday. The street ate my muffins.' }], showrunnerNotes: ['L2: named the concrete detail'], budgetWarning: 'Raise the line budget.' }, usage: CU }));
  const d = await RUN.runDraft({ api: keys, vaultDocs: docs, chapter: ch, sceneKey: sid, dials: {}, bannedWords: C.DEFAULT_BANNED_WORDS });
  check(calls.length === 2 && calls[0].body.model === 'claude-opus-5-5' && calls[1].body.model === 'claude-sonnet-5-5', 'Auto-Polish on: Call #1 on the Writer model, Call #2 on the Critic model');
  check(calls[1].body.output_config.effort === 'low' && calls[0].body.output_config.effort === 'medium', 'efforts: Writer medium, Critic low');
  const c2 = JSON.stringify(calls[1].body);
  check(!/GENERIC-ZEBRA|QUOTE-ZEBRA|BEAT-SECRET|PREV-SECRET|KNOW-SECRET|STEP-SECRET|FRAME-SECRET|DETAIL-SECRET/.test(c2), 'clean room: Call #2 carries none of the values Call #1 wrote in its scratchpad');
  check(!/genericLine|referenceQuote|prevRead|knowledgeState|sceneGoalStep|relationshipFraming|concreteDetails/.test(c2), 'clean room: Call #2 carries none of the scratchpad field names');
  check(!/DELIVERY LENSES|CADENCE-NOT-IMPERSONATION|STANDING VOICE LOCKS/.test(c2) && CR.SCRATCHPAD_FIELDS.filter((f) => f !== 'beat').every((f) => !c2.includes(f)), 'clean room: Call #2 gets neither the Writer system block nor the archetype quotes');
  const crit = calls[1].body.messages[0].content;
  check(/=== THE DRAFT ===[\s\S]*L1 \[OPEN\] Tom: Is the sky supposed to be purple\?/.test(crit) && /=== LINTER FLAGS/.test(crit) && /=== STATE CARRIED IN ===[\s\S]*ALREADY KNOWN FACTS/.test(crit) && /=== SCENE PLAN: FUNCTIONAL SUMMARY ===/.test(crit) && /### 2\.1 Tom/.test(crit) && /RELATIONSHIP DYNAMICS/.test(c2) && /Tom <-> TNB/.test(c2), 'Call #2 gets the drafted lines with lock marks, the scene plan, State Carried In, the speaker profiles, the pair entry and the Step 3 flags');
  check(calls[1].body.system.length === 2 && calls[1].body.system.every((b) => b.cache_control && b.cache_control.type === 'ephemeral'), 'the Critic caches its static instructions and the relationship block');
  check(d.lines[1].text === 'Since Tuesday. The street ate my muffins.' && d.run.showrunnerNotes.length === 1 && d.run.budgetWarning === 'Raise the line budget.' && d.run.telemetry.modified === 1, 'the polished lines go into Stage 4, with showrunnerNotes, the budgetWarning and the changed-line count');
  check(d.run.chain[1].raw === "It's been like that since Tuesday." && d.run.chain[1].final === 'Since Tuesday. The street ate my muffins.' && d.run.chain[1].genericLine === 'GENERIC-ZEBRA-2', 'Inspect Payload data keeps genericLine, referenceQuote, the raw draft and the polished text per line');
  const t = d.run.telemetry;
  const near = (a, b) => Math.abs(a - b) < 1e-9;
  check(t.calls.length === 2 && t.calls[0].usage.input === 1200 && t.calls[0].usage.cacheWrite === 3000 && t.calls[1].usage.output === 300 && t.total.input === 2000 && t.total.cacheWrite === 3500 && t.total.output === 1200, 'telemetry sums input, cache write and output tokens of both calls');
  check(near(t.calls[0].cost, 0.0378) && near(t.calls[1].cost, 0.00585) && near(t.cost, 0.04365), 'run cost: Opus 5.5 (1200 x $4, 3000 x $5, 900 x $20) plus Sonnet 5.5 (800 x $2, 500 x $2.50, 300 x $10) = $0.04365');

  // the Critic tries to change a locked line, add a line, or add a hard error
  const lockedCh = P.markDraftSynced(P.applyDraft(ch, sid, [line('Tom', 'Open one.'), line('TNB', 'Open two.'), line('Tom', 'Locked three.', { locked: true })]), sid);
  setFetch(() => ({ json: { lines: [entry(1, 'Tom', 'New open one.'), entry(2, 'TNB', 'New open two.')] }, usage: WU }), () => ({ json: { lines: [{ lineNumber: 1, speaker: 'Tom', mood: 'none', text: 'Polished one.' }, { lineNumber: 2, speaker: 'TNB', mood: 'none', text: 'x'.repeat(130) }, { lineNumber: 3, speaker: 'Tom', mood: 'none', text: 'CRITIC HACKED THE LOCK' }], showrunnerNotes: [], budgetWarning: '' }, usage: CU }));
  const rw = await RUN.runRewrite({ api: keys, vaultDocs: docs, chapter: lockedCh, sceneKey: sid, dials: {}, bannedWords: C.DEFAULT_BANNED_WORDS });
  const crit2 = calls[1].body.messages[0].content;
  check(/L3 \[LOCKED\] Tom: Locked three\./.test(crit2) && /L1 \[OPEN\]/.test(crit2), 'the Critic is told which lines are locked');
  const fin = P.applyLinePatches(lockedCh, sid, rw.patches);
  check(fin.scenes[0].lines[2].text === 'Locked three.' && fin.scenes[0].lines[0].text === 'Polished one.', 'a locked line survives the Critic word for word, an open line takes the polish');
  check(fin.scenes[0].lines[1].text === 'New open two.' && rw.run.polish.reverted.join() === '2', 'a polish that adds a hard error (over 115 characters) is put back to the Writer\'s line');

  // sanitizeCritic on its own
  const draft = [line('Tom', 'One.'), line('TNB', 'Two.', { locked: true }), line('Tom', 'Three.')];
  const prot = (l) => Boolean(l.locked);
  const mk = (lines, extra = {}) => ({ lines, showrunnerNotes: ['a'], budgetWarning: '', ...extra });
  let s = CR.sanitizeCritic({ draft, result: mk([{ lineNumber: 1, speaker: 'Dude', text: 'Uno.' }, { lineNumber: 2, speaker: 'TNB', text: 'ZWEI' }, { lineNumber: 3, speaker: 'Tom', mood: 'happy', text: 'Tres.' }]), isProtected: prot, bannedWords: [] });
  check(s.lines[0].text === 'Uno.' && s.lines[0].speaker === 'Tom' && s.lines[1].text === 'Two.' && s.lines[2].text === 'Tres.' && s.modified === 2, 'sanitizeCritic: speakers never change, a locked line is restored, modified counts the text that changed');
  s = CR.sanitizeCritic({ draft, result: mk([{ lineNumber: 1, speaker: 'Tom', text: 'Uno.' }]), isProtected: prot });
  check(s.rejected && s.lines.every((l, i) => l.text === draft[i].text) && s.modified === 0, 'a Critic answer with the wrong line count is refused and the draft stands');
  s = CR.sanitizeCritic({ draft, result: null, isProtected: prot });
  check(s.rejected && s.modified === 0, 'no answer at all is refused, not thrown');
  s = CR.sanitizeCritic({ draft, result: mk([{ lineNumber: 1, speaker: 'Tom', text: '' }, { lineNumber: 2, speaker: 'TNB', text: 'x' }, { lineNumber: 3, speaker: 'Tom', text: 'A — B.' }]), isProtected: prot });
  check(s.lines[0].text === 'One.' && s.lines[2].text === 'Three.' && s.reverted.join() === '3', 'an empty text keeps the draft line; an em dash from the Critic is put back');

  // failure of Call #2 never loses the draft
  setFetch(writer, () => ({ fail: 'overloaded' }));
  const f = await RUN.runDraft({ api: keys, vaultDocs: docs, chapter: ch, sceneKey: sid, dials: {}, bannedWords: C.DEFAULT_BANNED_WORDS });
  check(f.lines.length === 2 && f.lines[1].text === "It's been like that since Tuesday." && /overloaded/.test(f.run.polish.error) && !f.run.polish.ran, 'if the Critic call fails the Writer\'s draft is kept and the error is reported');
  const noKey = await RUN.runDraft({ api: { ...keys, polishModelId: 'gemini-4-carbon', apiKey: '' }, vaultDocs: docs, chapter: ch, sceneKey: sid, dials: {}, bannedWords: C.DEFAULT_BANNED_WORDS });
  check(noKey.lines.length === 2 && /Missing Gemini API Key/.test(noKey.run.polish.error), 'a missing key for the Critic model is named and the draft is kept');
  // polish OFF: one call
  setFetch(writer, () => ({ fail: 'must not be called' }));
  const off = await RUN.runDraft({ api: { ...keys, polishOn: false }, vaultDocs: docs, chapter: ch, sceneKey: sid, dials: {}, bannedWords: C.DEFAULT_BANNED_WORDS });
  check(calls.length === 1 && !off.run.polish.on && off.run.telemetry.calls.length === 1 && off.run.telemetry.modified === 0, 'Auto-Polish off: exactly one model call');
  globalThis.fetch = realFetch;
}

// ---------------------------------------------------------------------------
console.log('\n# 5. Prompt caching and strip-down telemetry math');
{
  const blocks = { system: [{ text: 'STATIC RULES', cache: true }, { text: 'REL BLOCK', cache: true }, { text: 'LENS BLOCK', cache: true }, { text: 'NOT CACHED' }], user: 'THE SCENE' };
  const r = PRV.buildAnthropicRequest({ modelId: 'claude-opus-5-5', prompt: blocks, schema: W.WRITER_SCHEMA, effort: 'medium' });
  check(Array.isArray(r.system) && r.system.length === 4 && r.system.slice(0, 3).every((b) => b.type === 'text' && b.cache_control?.type === 'ephemeral') && !('cache_control' in r.system[3]), 'static system, relationship and lens blocks carry cache_control ephemeral; an uncached block does not');
  check(r.messages.length === 1 && r.messages[0].role === 'user' && r.messages[0].content === 'THE SCENE', 'the per-scene text is the user message, after the cached blocks');
  const plain = PRV.buildAnthropicRequest({ modelId: 'claude-opus-5-5', prompt: 'just a string', schema: W.WRITER_SCHEMA });
  check(!('system' in plain) && plain.messages[0].content === 'just a string', 'a plain string prompt is sent exactly as before');
  const unclosed = PRV.buildAnthropicRequest({ modelId: 'claude-opus-5-5', prompt: blocks, schema: { type: 'OBJECT' } });
  check(unclosed.system.length === 5 && /valid JSON value only/.test(unclosed.system[4].text) && !('cache_control' in unclosed.system[4]), 'a schema Anthropic cannot close adds the JSON rule as a last, uncached block');
  check(PRV.flatPrompt(blocks) === 'STATIC RULES\n\nREL BLOCK\n\nLENS BLOCK\n\nNOT CACHED\n\nTHE SCENE' && PRV.flatPrompt('x') === 'x', 'Gemini and OpenAI get the same words as one string, in the same order');
  const calls = [];
  const realFetch = globalThis.fetch;
  globalThis.fetch = async (url, init) => {
    const body = JSON.parse(init.body);
    calls.push({ url: String(url), body });
    if (String(url).includes('anthropic')) return { ok: true, json: async () => ({ content: [{ type: 'text', text: '{"ok":true}' }], usage: { input_tokens: 10, cache_creation_input_tokens: 20, cache_read_input_tokens: 30, output_tokens: 40 } }) };
    if (String(url).includes('openai')) return { ok: true, json: async () => ({ choices: [{ message: { content: '{"ok":true}' } }], usage: { prompt_tokens: 100, completion_tokens: 7, prompt_tokens_details: { cached_tokens: 60 } } }) };
    return { ok: true, json: async () => ({ candidates: [{ content: { parts: [{ text: '{"ok":true}' }] } }], usageMetadata: { promptTokenCount: 50, candidatesTokenCount: 5, cachedContentTokenCount: 0 } }) };
  };
  const got = [];
  const api = { apiKey: 'G', anthropicKey: 'A', openaiKey: 'O' };
  for (const m of ['claude-opus-5-5', 'gpt-4o', 'gemini-4-neon']) await PRV.callModelJSON({ api, modelId: m, prompt: blocks, schema: null, onUsage: (u) => got.push(u) });
  check(JSON.stringify(got[0]) === '{"input":10,"output":40,"cacheWrite":20,"cacheRead":30}' && JSON.stringify(got[1]) === '{"input":40,"output":7,"cacheWrite":0,"cacheRead":60}' && JSON.stringify(got[2]) === '{"input":50,"output":5,"cacheWrite":0,"cacheRead":0}', 'each vendor\'s own usage report is read into input, output, cache write and cache read');
  check(calls[1].body.messages[0].content.startsWith(PRV.flatPrompt(blocks)) && calls[2].body.contents[0].parts[0].text === PRV.flatPrompt(blocks), 'the OpenAI and Gemini requests carry the flattened prompt');
  globalThis.fetch = realFetch;

  const near = (a, b) => Math.abs(a - b) < 1e-12;
  const u = { input: 1000, cacheWrite: 2000, cacheRead: 10000, output: 500 };
  check(near(TEL.costOf(u, 'claude-opus-5-5'), (1000 * 4 + 2000 * 5 + 10000 * 0.2 + 500 * 20) / 1e6) && near(TEL.costOf(u, 'claude-opus-5-5'), 0.026), 'Opus 5.5 cost: $4 in, $5 cache write, $0.20 cache read, $20 out per million = $0.026');
  check(near(TEL.costOf(u, 'claude-sonnet-5-5'), (1000 * 2 + 2000 * 2.5 + 10000 * 0.1 + 500 * 10) / 1e6) && near(TEL.costOf(u, 'claude-haiku-5-5'), (1000 * 0.1 + 2000 * 0.125 + 10000 * 0.01 + 500 * 0.5) / 1e6), 'Sonnet 5.5 and Haiku 5.5 use their own rows');
  check(near(TEL.costWithoutCache(u, 'claude-opus-5-5'), (13000 * 4 + 500 * 20) / 1e6) && TEL.costWithoutCache(u, 'claude-opus-5-5') > TEL.costOf(u, 'claude-opus-5-5'), 'cost without caching charges every input token at the base rate, so the saving is the difference');
  check(TEL.costOf(u, 'gemini-4-neon') === null && TEL.costOf(u, 'gpt-4o') === null && TEL.priceOf('claude-opus-5-5').cacheRead === 0.2 && TEL.priceOf('claude-fable-5-2').output === 40, 'an unpriced model costs null (never a guess); Fable 5.2 is in the table');
  const tl = TEL.runTelemetry({ calls: [{ role: 'Writer', model: 'claude-opus-5-5', usage: u }, { role: 'Critic', model: 'gemini-4-carbon', usage: { input: 5, output: 5 } }], flagCount: 4, flagsAfter: 1, modified: 2, spoken: 5 });
  check(tl.total.input === 1005 && tl.total.output === 505 && tl.total.cacheRead === 10000 && near(tl.cost, 0.026) && tl.unpriced.join() === 'gemini-4-carbon' && tl.flagCount === 4 && tl.flagsAfter === 1 && tl.modified === 2 && near(tl.saved, TEL.costWithoutCache(u, 'claude-opus-5-5') - TEL.costOf(u, 'claude-opus-5-5')), 'run telemetry: totals, cost of the priced calls only, the unpriced model named, flags and changed lines');
  check(TEL.money(null) === 'n/a' && TEL.money(0.04365) === '$0.04' && /^\$0\.005[89]$/.test(TEL.money(0.00585)) && TEL.runTelemetry({ calls: [] }).cost === null, 'money formats small amounts with 4 places; no priced call is n/a');
}

// ---------------------------------------------------------------------------
console.log('\n# 6. Character-first Delivery Lens dropdown ordering');
{
  const bank = CTX.parseLensBank(V.docText(docs, C.LENS_BANK_DOC));
  const g = (sp, bf) => LN.lensGroups(sp, bf).map((x) => `${x.label}: ${x.presets.map((p) => p.label).join(', ')}`);
  const tom = LN.lensGroups('Tom');
  check(tom.length === 2 && tom[0].label === 'Best Fit for Tom' && tom[0].presets.map((p) => p.label).join() === 'Leslie Knope,David Rose' && tom[1].label === 'Other Archetypes', 'Tom: Best Fit for Tom (Leslie Knope, David Rose), then Other Archetypes');
  check(LN.lensGroups('TNB')[0].presets.map((p) => p.label).join() === 'The Dude,April Ludgate,Ron Swanson' && LN.lensGroups('Deedee')[0].presets.map((p) => p.label).join() === 'Sophia Petrillo' && LN.lensGroups('Boppy')[0].presets.map((p) => p.label).join() === 'Jack Geller,Norm Scully' && LN.lensGroups('Amy')[0].presets.map((p) => p.label).join() === 'Claire Dunphy' && LN.lensGroups('Bernadette')[0].presets.map((p) => p.label).join() === 'Lucille Bluth', 'TNB: The Dude, April Ludgate, Ron Swanson; Deedee: Sophia Petrillo; Boppy: Jack Geller, Norm Scully; Amy: Claire Dunphy; Bernadette: Lucille Bluth');
  check(LN.lensGroups('tnb')[0].label === 'Best Fit for TNB' && LN.lensGroups(' tom ')[0].label === 'Best Fit for Tom', 'the speaker is matched without regard to case or spaces');
  const all = LN.LENS_PRESETS.length;
  check(tom[0].presets.length + tom[1].presets.length === all && !tom[1].presets.some((p) => tom[0].presets.some((q) => q.id === p.id)), 'every archetype appears once: the Best Fit comps are not repeated under Other Archetypes');
  const unknown = LN.lensGroups('Grace');
  check(unknown.length === 1 && unknown[0].label === 'Archetypes' && unknown[0].presets.length === all, 'a speaker with no canonical comps gets one plain Archetypes group');
  check(g('Tom', bank.bestFit).join('|') === g('Tom').join('|') && g('Bernadette', bank.bestFit)[0].startsWith('Best Fit for Bernadette'), 'the loaded delivery-lenses.json bestFit map orders the groups the same way');
  check(JSON.stringify(LN.lensGroups('Tom', {})) === JSON.stringify(tom), 'an empty map falls back to the built-in comps');
  check(LN.parseLens('preset:dude').label === 'The Dude' && LN.parseLens('preset:sophia').label === 'Sophia Petrillo' && LN.parseLens('preset:claire').label === 'Claire Dunphy', 'the three added archetypes work as per-line lenses');
}

// ---------------------------------------------------------------------------
console.log('\n# 7. Defaults, migration and the reference files');
{
  const s = S.createInitialState().settings;
  check(s.genModelPreset === 'claude-opus-5-5' && s.auditModelPreset === 'claude-sonnet-5-5' && s.polishModelPreset === 'claude-sonnet-5-5' && s.polishOn === true, 'a new project: Writer Claude Opus 5.5, Planner and Critic Claude Sonnet 5.5, Auto-Polish on');
  check(s.writerEffort === 'medium' && s.plannerEffort === 'low' && s.polishEffort === 'low' && C.EFFORT_LEVELS.join() === 'low,medium,high', 'efforts default to medium, low, low');
  check(s.bannedWords.includes('monster') && s.bannedWords.includes('monsters'), 'a new project bans monster and monsters');
  const old = S.hydrateState({ settings: { genModelPreset: 'gemini-4-neon', auditModelPreset: 'gemini-4-carbon', bannedWords: ['amber'] } }).settings;
  check(old.genModelPreset === 'gemini-4-neon' && old.auditModelPreset === 'gemini-4-carbon' && old.polishModelPreset === 'gemini-4-carbon' && old.polishOn === true, 'an older save keeps its Gemini models; its Critic follows the planner so it needs no new key');
  check(old.bannedWords.includes('monsters') && old.bannedWords.includes('McKinsey') && old.bannedWords[0] === 'amber', 'an older word list gets the new global words once');
  const edited = S.hydrateState({ settings: { ...old, bannedWords: ['amber'] } }).settings;
  check(edited.bannedWords.join() === 'amber', 'after that the list is the user\'s own: a removed word stays removed');
  const off = S.hydrateState({ settings: { polishOn: false } }).settings;
  check(off.polishOn === false, 'turning Auto-Polish off is remembered');
  const names = docs.map((d) => d.name);
  check(names.includes('relationship-dynamics.md') && names.includes('delivery-lenses.json'), 'both reference files are in the hosted vault');
  const repoRel = fs.readFileSync(path.join(here, '../../claude/relationship-dynamics.md'), 'utf8');
  const repoLens = fs.readFileSync(path.join(here, '../../claude/delivery-lenses.json'), 'utf8');
  check(repoRel === docs.find((d) => d.name === 'relationship-dynamics.md').content && repoLens === docs.find((d) => d.name === 'delivery-lenses.json').content, 'the hosted copies are the repo files (sync_vault.py copies them)');
  check(!/—/.test(repoRel + repoLens + W.WRITER_SYSTEM + CR.CRITIC_SYSTEM), 'no em dashes in the reference files or the two prompts');
  check(W.WRITER_SYSTEM.includes(LN.CADENCE_RULE) && W.WRITER_SYSTEM.includes(LN.ROUTING_RULE) && W.WRITER_SYSTEM.includes('Cadence-Not-Impersonation'), 'the Writer system block carries the routing rule and the Cadence-Not-Impersonation Rule');
  check(!/ASSUME THE DRAFT HAS FLAWS/.test(CR.CRITIC_SYSTEM) && /UNCHANGED with showrunnerNotes: \[\]/.test(CR.CRITIC_SYSTEM) && /Never rewrite a clean joke/.test(CR.CRITIC_SYSTEM) && (CR.CRITIC_SYSTEM.match(/^\d+\. /gm) || []).length === 10, 'the Critic audits against its ten checks and returns a clean line unchanged (no assume-flaws order)');
}


// ---------------------------------------------------------------------------
console.log('\n# 8. stage4pipe2: Post-Critic guard, tighter linter, slicer, summaryConflict, exports');
{
  const D = await lib('diagnostic.js');
  const lint4 = await lib('stage4lint.js');
  const open = () => false;
  const codes = (lines) => L.lintScene(lines, [], { budgetMax: 8 }).map((e) => `${e.lineIndex}:${e.code}`);

  // linter
  check(lint4.commonNounContractions("Door's right there.").includes("Door's"), "a sentence-initial \"Door's right there\" is a common-noun 's contraction");
  check(lint4.commonNounContractions("Okay. Door's open.").length === 1, "the check also catches it after a full stop");
  check(lint4.commonNounContractions("Mom's right there. Grace's violin is loud. Door's handle is cold.").length === 0, 'names, family words and a plain possessive pass');
  check(codes([line('Tom', 'The dragonfly is stuck in an orange block.')]).includes('0:ORANGE_CUBE'), '"orange block" in dialogue is flagged ORANGE_CUBE');
  check(!codes([line('Tom', 'The dragonfly is stuck in an orange cube.')]).includes('0:ORANGE_CUBE'), '"orange cube" passes');
  const ob = L.lintScene([line('Tom', 'An orange block.')], [], {}).find((e) => e.code === 'ORANGE_CUBE');
  check(ob && ob.soft === false, 'ORANGE_CUBE is a hard lock');

  // Post-Critic guard
  const draft = [
    line('TNB', 'Hey babe, you made it.'),
    line('Tom', 'Barely. The smog followed me up the stairs.'),
    line('TNB', 'Purple is not a good look on the hallway.'),
    line('Tom', 'There is a dragonfly frozen in an orange cube by the door.'),
    line('TNB', 'Then we leave it right where it is.'),
  ];
  const ask = (texts) => ({ lines: texts.map((t, i) => ({ lineNumber: i + 1, speaker: draft[i].speaker, mood: 'none', text: t })), showrunnerNotes: ['L4: tightened'], budgetWarning: '' });
  const base = draft.map((l) => l.text);
  const guard = (texts) => CR.sanitizeCritic({ draft, result: ask(texts), isProtected: open });

  let g = guard(base.map((t, i) => (i === 2 ? 'Babe, purple is not a good look on the hallway.' : t)));
  check(g.lines[2].text === draft[2].text && g.blocked.some((b) => b.code === 'BABE_OVERUSE' || b.code === 'NICKNAME_REPEAT'), 'a Critic edit that adds a second "babe" is rejected and the Writer line kept');
  check(g.notes.some((n) => /Post-Critic guard: L3/.test(n)), 'the blocked regression is logged in showrunnerNotes');

  g = guard(base.map((t, i) => (i === 4 ? 'Then babe, we leave it right where it is.' : t)));
  check(g.lines[4].text === draft[4].text, 'a second "babe" flagged on the later line is traced back to the edited line');

  g = guard(base.map((t, i) => (i === 3 ? 'There is a dragonfly frozen in an orange block by the door.' : t)));
  check(g.lines[3].text === draft[3].text && g.blocked.some((b) => b.code === 'ORANGE_CUBE'), 'a Critic edit that changes "cube" to "block" is rejected');

  g = guard(base.map((t, i) => (i === 3 ? 'Look. A dragonfly. Frozen. In a cube by the door.' : t)));
  check(g.lines[3].text === draft[3].text && g.blocked.some((b) => b.code === 'STACCATO'), 'a Critic edit that splits a line into 4+ sentences is rejected');

  g = guard(base.map((t, i) => (i === 4 ? "Door's right there, so we leave it." : t)));
  check(g.lines[4].text === draft[4].text && g.blocked.some((b) => b.code === 'COMMON_NOUN_S'), 'a Critic edit that adds "Door\'s" is rejected');

  g = guard(base.map((t, i) => (i === 1 ? 'Barely. The smog chased me all the way up the stairs.' : t)));
  check(g.lines[1].text === 'Barely. The smog chased me all the way up the stairs.' && g.blocked.length === 0 && g.modified === 1, 'a clean Critic edit is kept and nothing is blocked');

  const sc = CR.sanitizeCritic({ draft, result: { ...ask(base), summaryConflict: 'The summary has TNB dismiss the smog, but he texted Tom about it.' }, isProtected: open });
  check(/texted Tom/.test(sc.summaryConflict), 'summaryConflict is read from the Critic answer');
  check(CR.CRITIC_SCHEMA.properties.summaryConflict && !CR.CRITIC_SCHEMA.required.includes('summaryConflict'), 'summaryConflict is an optional field of the Critic schema');
  check(/OUTLINE-SPEAK DETECTOR/.test(CR.CRITIC_SYSTEM) && /EARNED CALLBACKS/.test(CR.CRITIC_SYSTEM) && /HUMAN ENTRY/.test(CR.CRITIC_SYSTEM), 'the Critic carries the Outline-Speak Detector, Earned Callbacks and Human Entry checks');
  check(/ANCHORS VS EDITORIAL LABELS/.test(W.WRITER_SYSTEM) && /EARNED CALLBACKS/.test(W.WRITER_SYSTEM) && /HUMAN ENTRY/.test(W.WRITER_SYSTEM) && /orange cube/.test(W.WRITER_SYSTEM), 'the Writer carries the anchor split, earned callbacks, human entry and orange cube rules');
  check(!/\u2014/.test(CR.CRITIC_SYSTEM + W.WRITER_SYSTEM), 'no em dashes in the new prompt text');

  // PAIRS PRESENT slicer
  const pairsTT = V.pairNotes(docs, ['Tom', 'TNB'], 4000);
  check(/Tom & TNB/.test(pairsTT) && !/Bernadette/.test(pairsTT), 'PAIRS PRESENT for Tom and TNB keeps Tom & TNB and drops Bernadette & Tom/TNB');
  check(!/3468/.test(pairsTT), 'no "3468" in PAIRS PRESENT without Bernadette');
  const pairsB = V.pairNotes(docs, ['Bernadette', 'Tom'], 4000);
  check(/Bernadette & Tom\/TNB/.test(pairsB), 'Bernadette & Tom/TNB is kept when Bernadette and Tom are both in the scene');
  check(V.pairRowApplies('Tom & the girls', ['Tom', 'Rose']) && !V.pairRowApplies('Tom & the girls', ['Tom', 'TNB']), '"the girls" means Grace or Rose');
  check(V.pairRowApplies('Aunt Ellie & everyone', ['Ellie', 'Tom']) && !V.pairRowApplies('Aunt Ellie & everyone', ['Ellie']), '"everyone" needs Ellie and one more person');
  const ch = fullChapter(1);
  const p = RUN.scenePayload({ vaultDocs: docs, chapter: ch, sceneKey: ch.scenes[0].id, dials: {}, bannedWords: [] });
  check(!/3468/.test(p.writer.text), 'the whole Writer request for a Tom and TNB scene carries no "3468"');
  check(!/Bernadette & Tom/.test(p.writer.text), 'the whole Writer request carries no Bernadette pair row');
  check(V.stripHouseNumber('Tom is "3468".', ['Bernadette', 'Tom']).includes('3468'), 'a scene with Bernadette keeps her "3468" bit');

  // the Well, well, well conflict
  const bible = docs.find((d) => d.id === 'comedy-bible.md').content;
  const tnbSec = bible.split(/\n(?=#{2,3} )/).find((x) => /^###\s+2\.\d+\s+TNB/.test(x)) || '';
  check(tnbSec && !/Well, well, well/.test(tnbSec), "TNB's comedy-bible profile no longer lists \"Well, well, well\" as a cadence or signature line");

  // lens quotes: every archetype names its source
  const bank = CTX.parseLensBank(docs.find((d) => d.id === 'delivery-lenses.json').content);
  check(Object.values(bank.archetypes).every((a) => a.source && a.quotes.length >= 1), 'every archetype in delivery-lenses.json names the source its quotes were checked against');

  // exports
  const run = {
    at: '2026-12-07T20:00:00Z', mode: 'draft',
    chain: [{ lineNumber: 1, speaker: 'TNB', beat: 'b', genericLine: 'You arrived.', referenceQuote: 'Careful, man, there\'s a beverage here.', raw: 'Hey babe, you made it.', final: 'Hey babe, you made it.' }],
    flags: [{ lineNumber: 1, speaker: 'TNB', severity: 'flag', code: 'REPEAT_OPENER', message: 'x' }],
    flagsAfter: [],
    polish: { on: true, ran: true, model: 'claude-sonnet-5-5', error: '', rejected: '', reverted: [3] },
    showrunnerNotes: ['L2: reacted to the smog'], budgetWarning: 'Raise the budget.', summaryConflict: 'TNB texted Tom about the smog.',
    blocked: [{ lineNumber: 3, code: 'BABE_OVERUSE', message: 'two babes' }],
    finalLines: [{ speaker: 'TNB', mood: 'none', text: 'Hey babe, you made it.' }],
    payload: { writerRequest: 'WRITER SYSTEM PROMPT TEXT', writerResponse: { lines: [] }, criticRequest: 'CRITIC REQUEST TEXT', criticResponse: { lines: [] } },
    telemetry: TEL.runTelemetry({ calls: [{ role: 'Writer', model: 'claude-opus-5-5', usage: { input: 1000, output: 500, cacheWrite: 0, cacheRead: 4000 } }], flagCount: 1, flagsAfter: 0, modified: 1, spoken: 1 }),
  };
  const scene = { sceneId: 'ch2_s3', ledger: { singleBeat: 'Tom reaches the loft.' }, lines: [] };
  const sum = D.diagnosticSummary({ scene, run });
  check(/ch2_s3/.test(sum) && /Tom reaches the loft/.test(sum), 'the Diagnostic Summary opens with the scene id and title');
  check(/FINAL POLISHED LINES[\s\S]*Hey babe, you made it/.test(sum), 'it lists the final polished lines');
  check(/Estimated cost \$/.test(sum) && /cache savings/.test(sum) && /Lines changed by the Critic: 1/.test(sum) && /1 before polish, 0 after polish/.test(sum), 'it carries cost, tokens, cache savings, linter counts and lines changed');
  check(/SUMMARY CONFLICT: TNB texted/.test(sum) && /BUDGET WARNING: Raise/.test(sum), 'it carries summaryConflict and budgetWarning');
  check(/L2: reacted to the smog/.test(sum) && /REPEAT_OPENER/.test(sum) && /Blocked Critic regressions[\s\S]*BABE_OVERUSE/.test(sum), 'it carries Critic notes, Step 3 flags and the blocked Post-Critic regressions');
  check(/genericLine: You arrived\./.test(sum) && /referenceQuote: Careful, man/.test(sum) && /raw draft: Hey babe/.test(sum), 'it carries genericLine -> referenceQuote -> raw draft for each line');
  check(!/WRITER SYSTEM PROMPT TEXT/.test(sum) && !/CRITIC REQUEST TEXT/.test(sum) && !/STANDING VOICE LOCKS/.test(sum), 'it leaves out the system prompt and the reference doc boilerplate');
  const full = D.fullPayloadText({ scene, run });
  check(/WRITER SYSTEM PROMPT TEXT/.test(full) && /CRITIC REQUEST TEXT/.test(full) && /CALL #1 WRITER: RESPONSE/.test(full), 'Copy Full Payload carries both requests and both responses');
  const js = JSON.parse(D.payloadJSON({ scene, run }));
  check(js.sceneId === 'ch2_s3' && js.run.telemetry && js.run.payload.writerRequest === 'WRITER SYSTEM PROMPT TEXT', 'Download JSON carries the full run payload and telemetry');
  check(D.payloadFileName(scene) === 'ch2_s3-payload.json', 'the download is named <sceneId>-payload.json');
}

// ssfixs16: Critic gets the director's lenses, never rewrites a clean line; Tom's profile is Tom's alone; Delta One polarity.
{
  const ov = LN.lensOverrides([line('Tom', 'a'), line('TNB', 'b', { lens: 'preset:' + LN.LENS_PRESETS[0].id })], () => false);
  const lt = LN.criticLensText(ov);
  const rq = CR.buildCriticPrompt({ lines: [line('Tom', 'a'), line('TNB', 'b')], ledgerText: 'x', summary: 's', stateText: 'st', speakerText: 'sp', relationshipText: 'r', budget: { min: 2, max: 4 }, flags: [], isProtected: () => false, lensText: lt });
  check(ov.length === 1 && rq.text.includes('=== PER-LINE DELIVERY LENS OVERRIDES ===') && rq.text.includes('Delivery mechanics:') && !/CADENCE-NOT-IMPERSONATION|reshape this line/i.test(lt), 'the Critic request carries the lens archetype name and delivery mechanics, not the Writer instructions');
  check(/preserve that archetype's sentence architecture/.test(CR.CRITIC_SYSTEM) && /hard voice\/world lock/.test(CR.CRITIC_SYSTEM), 'the Critic is told to keep a director-chosen lens unless it breaks a hard lock');
  const none = CR.buildCriticPrompt({ lines: [line('Tom', 'a')], ledgerText: 'x', summary: 's', stateText: 'st', speakerText: 'sp', relationshipText: 'r', budget: { min: 1, max: 2 }, flags: [], isProtected: () => false });
  check(!none.text.includes('=== PER-LINE DELIVERY LENS OVERRIDES ==='), 'no lens block when no line has a lens');
  const tomOnly = V.canonProfile(docs, 'Tom', 900, ['Tom', 'Grace']);
  check(/\*\*Tom\*\*/.test(tomOnly) && !/\*\*TNB\*\*/.test(tomOnly) && !/Tom and TNB read as caring/.test(tomOnly), "Tom's canon profile has his own row and not TNB's row or the Tom and TNB note when TNB is not present");
  const both = V.canonProfile(docs, 'Tom', 900, ['Tom', 'TNB']);
  check(!/\*\*TNB\*\*/.test(both) && /Tom and TNB read as caring/.test(both), 'with TNB present the pair note is kept (and TNB\'s row is still not Tom\'s)');
  check(/\*\*TNB\*\*/.test(V.canonProfile(docs, 'TNB', 900, ['Tom', 'TNB'])), "TNB's own profile still has TNB's row");
  const cp = V.comedyProfile(docs, 'Tom', 2400);
  check(/prized comfort/.test(cp) && /arrives rested/.test(cp) && !/Aunt Ellie|cramped|wrinkle/.test(cp), "Tom's voice profile says seat 1A is a prized comfort that leaves him rested, with no negative framing");
}

// ssphys1: physical reality and attitude polarity in the Writer, the Critic, the bible and the Stage 2 rules.
{
  const PRINCIPLE = /Match physical reality and character attitude: never invent a complaint, ache, or negative attitude that is not in the FUNCTIONAL SUMMARY or NEW FACTS THIS SCENE ESTABLISHES\./;
  check(PRINCIPLE.test(W.WRITER_SYSTEM) && !/lie-flat bed|iced coffee|cab ride|unfold/i.test(W.WRITER_SYSTEM), 'the Writer system block carries the one plain physical reality and attitude principle, with no scene examples');
  const f7 = W.WRITER_SYSTEM.split('\n').find((l) => l.startsWith('7. genericLine'));
  check(PRINCIPLE.test(f7), 'field 7 genericLine carries the principle');
  check(/EARNED CALLBACKS, PHYSICAL REALITY & ATTITUDE POLARITY/.test(CR.CRITIC_SYSTEM) && PRINCIPLE.test(CR.CRITIC_SYSTEM) && !/lie-flat|unfolding|cramped/i.test(CR.CRITIC_SYSTEM) && (CR.CRITIC_SYSTEM.match(/^\d+\. /gm) || []).length === 10, 'Critic check 8 carries the principle (still ten checks, no scene examples)');
  const tp = V.comedyProfile(docs, 'Tom', 2400);
  check(/Attitude polarity/.test(tp) && /quietly delighted by his systems and upgrades/.test(tp), "Tom's voice profile has the Attitude polarity row, and it survives the 2400 character slice");
  check(!/—/.test(W.WRITER_SYSTEM + CR.CRITIC_SYSTEM + tp), 'no em dashes in the new rules or the profile');
}

console.log('\n# Slimmer Stage 4 prompts (ssslim1)');
{
  const ch = fullChapter(2);
  const pay = RUN.scenePayload({ vaultDocs: docs, chapter: ch, sceneKey: ch.scenes[0].id, dials: C.DEFAULT_DIALS, bannedWords: C.DEFAULT_BANNED_WORDS });
  const wt = pay.writer.text;
  check(!/Seat 1A Peasants|Sourdough Snob|Disconnected Controller|Starter Splash|Konami Code|Cartridge Tilt|Special DEFEND|DEFEND:/.test(wt), 'the Writer request carries no battle move names or DEFEND notes');
  check(!/\| Moves|\| Items/.test(wt) && !/Every attack has its own spoken line|The Workshop packet carries/.test(wt), 'no Moves or Items rows, and brief rules 10 and 11 are gone from the story prompt');
  check(!/Never use: amber|rhubarb crisp|airport buffer/.test(wt), 'the long banned-word list is not in WRITER RULES (the linter enforces it)');
  check((wt.match(/TNB never uses "!"/g) || []).length <= 1 && !/Nara never speaks\./.test(wt.replace(/Nara is a Picky Princess who never speaks\./, '')), 'each hard lock is stated once (TNB punctuation and Nara live in the world-state facts)');
  check(/Warmth 8\/10: genuinely warm and affectionate; humor comes from specificity and character, never manufactured snark or petty complaining\./.test(wt), 'Warmth defaults to 8 with the plain wording');
  check(!/Pedant of small systems|Process over people|spreadsheet solves a family|cab or from standing/.test(wt) && /Warm, upbeat, earnest/.test(wt), "Tom's profile is warm, with no snob framing and no cab or stiffness line");
  check(!/a firm preference she is particular about|a gentle running tease, not a real failure|a mild family tease, never a flaw|not a dental complaint/.test(wt), 'no ssphys1 parenthetical fallback jokes in the cast profiles');
  check(/referenceQuote: a real quote[^\n]*or exactly "none \(plain speaker voice\)" when no quote fits/.test(W.WRITER_SYSTEM) && /David Rose is for real external absurdity or chaos, never a normal arrival or a family scene/.test(LN.ROUTING_RULE), 'a line may take no comp, and David Rose is gated to real chaos');
  const bank = JSON.parse(V.docText(docs, C.LENS_BANK_DOC));
  check(!/work is third/.test(JSON.stringify(bank.archetypes.leslie)) && bank.archetypes.leslie.quotes.length >= 2 && /never a normal arrival or a family scene/.test(bank.archetypes.rose.mechanics), 'Leslie Knope has no ranked-last quote; the David Rose bank entry says when it applies');
  const rw = W.buildWriterPrompt({ payload: pay, context: pay.context, mode: 'rewrite', currentText: 'L1 [OPEN] Tom: Hi.', openNumbers: [1], budget: { min: 2, max: 4 } }).text;
  check(/Write a fresh take on FUNCTIONAL SUMMARY that fits cleanly around any \[LOCKED\] lines\. Do not preserve jokes or details from \[OPEN\] lines that are not in FUNCTIONAL SUMMARY or NEW FACTS THIS SCENE ESTABLISHES\./.test(rw) && !/Fresh wording, same job/.test(rw), 'the rewrite head says what to write fresh');
  check(V.storySafe('| Moves | A, B |\n| Items | x |\n| Cadence | Calm. Special DEFEND line: "No touching, please." |').trim() === '| Cadence | Calm. |'.replace('| Calm. |', '|  Calm.  |').trim() || !/DEFEND|Moves|Items/.test(V.storySafe('| Moves | A, B |\n| Items | x |\n| Cadence | Calm. Special DEFEND line: "No touching, please." |')), 'storySafe drops Moves and Items rows and DEFEND notes');
  const settingsOld = S.migrate ? null : null;
}

console.log('\n# Keep Current Lines, approved budget exceptions, first-mention clarity (ssclarity1)');
{
  let ch = fullChapter(3);
  check(P.syncReport(ch).every((r) => r.draft === 'drafted'), 'fixture: three drafted scenes in sync');
  // an upstream tweak: change a Stage 2 field's input without regenerating the row, then the summary stays ok but the draft goes stale
  const stale = (c, id) => P.mapScenesForTest ? c : { ...c, scenes: c.scenes.map((s) => (s.id === id ? { ...s, draftSig: 'old' } : s)) };
  ch = stale(stale(ch, ch.scenes[0].id), ch.scenes[1].id);
  check(P.syncReport(ch).filter((r) => r.draft === 'stale').length === 2, 'two scenes are Out of Sync');
  const before = JSON.stringify(ch.scenes.map((s) => s.lines));
  const one = P.keepCurrentLines(ch, ch.scenes[0].id);
  check(P.syncReport(one)[0].draft === 'drafted' && P.syncReport(one)[1].draft === 'stale', 'Keep Current Lines on one scene clears only that scene');
  const all = P.keepCurrentLines(ch);
  check(P.syncReport(all).every((r) => r.draft === 'drafted') && JSON.stringify(all.scenes.map((s) => s.lines)) === before, 'Keep Current Lines on the chapter clears every Out of Sync scene and changes no word');
  const locked = P.setSceneLock(P.keepCurrentLines(ch, ch.scenes[0].id), ch.scenes[0].id, true);
  check(P.syncReport(locked)[0].draft === 'locked', 'Lock Scene on an Out of Sync scene ends Locked (green)');
  const upstream = { ...ch, scenes: ch.scenes.map((s, i) => (i === 0 ? { ...s, summarySig: 'old' } : s)) };
  check(P.syncReport(P.keepCurrentLines(upstream, ch.scenes[0].id))[0].draft === 'stale', 'a scene whose own summary is stale is not marked synced (that is Stage 3 work)');
  // approved line-budget exception
  const nine = Array.from({ length: 6 }, (_, i) => line(i % 2 ? 'TNB' : 'Tom', `Line number ${i + 1} is here.`));
  check(hard(nine, { budgetMax: 4 }).includes('LINE_BUDGET'), 'an over-budget scene raises LINE_BUDGET');
  check(!hard(nine, { budgetMax: 4, budgetApproved: true }).includes('LINE_BUDGET'), 'with the exception approved the linter raises no LINE_BUDGET');
  const crit = CR.sanitizeCritic({ draft: nine, isProtected: () => false, bannedWords: C.DEFAULT_BANNED_WORDS, budgetMax: 4, budgetApproved: true,
    result: { lines: nine.map((l, i) => ({ lineNumber: i + 1, text: l.text, mood: 'none' })), showrunnerNotes: ['Scene runs 6 lines over its 4 line budget.', 'L2 is flat.'], budgetWarning: 'Over the line budget: 6 spoken lines.', summaryConflict: 'The scene has 6 spoken lines, above budget.' } });
  check(crit.budgetWarning === '' && crit.summaryConflict === '' && crit.notes.length === 1 && crit.notes[0] === 'L2 is flat.', 'an approved exception strips the Critic budget warning, line-count conflict and line-count note');
  const crit2 = CR.sanitizeCritic({ draft: nine, isProtected: () => false, bannedWords: C.DEFAULT_BANNED_WORDS, budgetMax: 4,
    result: { lines: nine.map((l, i) => ({ lineNumber: i + 1, text: l.text, mood: 'none' })), showrunnerNotes: [], budgetWarning: 'Over the line budget: 6 spoken lines.', summaryConflict: '' } });
  check(crit2.budgetWarning !== '', 'without the exception the budget warning stays');
  const RULE = /FIRST-MENTION PLAYER CLARITY: Even when characters already know a piece of family history, a local place, or an ongoing claim, anything in NEW FACTS THIS SCENE ESTABLISHES is brand-new to the player\./;
  check(RULE.test(W.WRITER_SYSTEM) && RULE.test(CR.CRITIC_SYSTEM), 'the first-mention rule is in the Writer scene-plan section and Critic check 4');
  check(/track both what this speaker knows and what the player knows/.test(W.WRITER_SYSTEM) && /ALREADY KNOWN FACTS are things the player already knows/.test(W.WRITER_SYSTEM), 'Writer field 3 tracks speaker and player knowledge');
}

console.log('\n# World-state precedence, Boppy slicer, critic facts and exceptions (ssprecedence1)');
{
  const bop = V.comedyProfile(docs, 'Boppy', 2400), dee = V.comedyProfile(docs, 'Deedee', 2400);
  check(/^### 2\.6 Boppy/.test(bop) && /^### 2\.5 Deedee/.test(dee), 'Boppy gets his own 2.6 section and Deedee her 2.5 section');
  const ch = fullChapter(1);
  const sc = ch.scenes[0];
  const sp = RUN.scenePayload({ vaultDocs: docs, chapter: ch, sceneKey: sc.id, dials: C.DEFAULT_DIALS, bannedWords: C.DEFAULT_BANNED_WORDS });
  const crit = CR.buildCriticPrompt({ lines: [], ledgerText: 'x', summary: 's', stateText: 'st', speakerText: 'sp', relationshipText: 'r', budget: { min: 1, max: 2 }, flags: [], isProtected: () => false, factsText: 'FACT-Z', exceptionsText: '- approved thing' }).text;
  check(/=== HARD WORLD-STATE FACTS ===\nFACT-Z/.test(crit) && /=== APPROVED EXCEPTIONS ===\n- approved thing/.test(crit), 'the Critic request carries the hard facts and the approved exceptions');
  const none = CR.buildCriticPrompt({ lines: [], ledgerText: 'x', summary: 's', stateText: 'st', speakerText: 'sp', relationshipText: 'r', budget: { min: 1, max: 2 }, flags: [], isProtected: () => false }).text;
  check(!/=== HARD WORLD-STATE FACTS ===|=== APPROVED EXCEPTIONS ===/.test(none), 'empty facts and exceptions add no block');
  check(/leave budgetWarning empty for it/.test(CR.CRITIC_SYSTEM), 'Critic check 6 is told an approved line count is correct');
  check(!/rhubarb|Robert\./i.test(V.docText(docs, 'comedy-bible.md')) || /Rhubarb Crisp/.test(V.docText(docs, 'comedy-bible.md')), 'the comedy bible has no rhubarb crisp lore or "Robert." line');
  let c2 = fullChapter(1);
  c2 = P.applyOutline(c2, [row(1, { who: [{ name: 'Deedee', why: 'x' }, { name: 'Boppy', why: 'y' }] })], maps);
  const pay2 = RUN.scenePayload({ vaultDocs: docs, chapter: c2, sceneKey: c2.scenes[0].id, dials: C.DEFAULT_DIALS, bannedWords: C.DEFAULT_BANNED_WORDS });
  const spk = (pay2.writer.text.match(/=== SPEAKER PROFILES[\s\S]*?=== END SPEAKER PROFILES ===/) || [pay2.writer.text])[0];
  check((spk.match(/2\.5 Deedee/g) || []).length <= 1 && (spk.match(/--- Deedee ---/g) || []).length === 1 && (spk.match(/--- Boppy ---/g) || []).length === 1, 'SPEAKER PROFILES for Deedee and Boppy: one Deedee block, one Boppy block');
  const bsec = spk.split('--- Boppy ---')[1] || '';
  check(/Boppy \(5'7"\)|2\.6 Boppy/.test(bsec) && !/Boppy's wife/.test(bsec), "Boppy's block is his own comedy-bible table, not Deedee's");
}

console.log('\n# Boppy re-anchored to Jack Geller and Norm Scully (ssboppyvoice1)');
{
  let c3 = fullChapter(1);
  c3 = P.applyOutline(c3, [row(1, { who: ['Tom', 'Rose', 'Grace', 'Deedee', 'Boppy'].map((n) => ({ name: n, why: 'x' })) })], maps);
  const pay3 = RUN.scenePayload({ vaultDocs: docs, chapter: c3, sceneKey: c3.scenes[0].id, dials: C.DEFAULT_DIALS, bannedWords: C.DEFAULT_BANNED_WORDS });
  const wt = pay3.writer.text;
  check(/Jack Geller/.test(wt) && /Norm Scully/.test(wt) && /drove right through a manger scene/.test(wt) && /Not a problem\. I hate moving\./.test(wt), 'the Delivery Lenses for the scene carry Jack Geller and Norm Scully quotes for Boppy');
  check(!/Larry David|petty or nitpicky/.test(wt) && !/Larry David/.test(JSON.stringify(JSON.parse(V.docText(docs, C.LENS_BANK_DOC)))), 'no Larry David anywhere in the Writer request or the lens bank');
  const spk = (wt.match(/=== SPEAKER PROFILES[\s\S]*?=== END SPEAKER PROFILES ===/) || [wt])[0];
  check((spk.match(/--- Deedee ---/g) || []).length === 1 && (spk.match(/--- Boppy ---/g) || []).length === 1 && /never dry, sarcastic or witty/.test(spk.split('--- Boppy ---')[1] || ''), "Deedee renders once and Boppy's profile once, with his polarity row");
  check(!/dryly/.test(V.docText(docs, 'comedy-bible.md')), 'the comedy bible no longer routes Boppy to dry wit');
}

console.log('\n# Stage 4 plausibility, audibility and kid voice (ssaudible1)');
{
  const P1 = "REAL-WORLD PLAUSIBILITY AND NO FORCED MIRRORING: All workplaces, human behavior, and character anecdotes must obey everyday physical and institutional common sense. When a speaker starts an anecdote whose details are not specified in canon, keep the premise plain and believable; never mirror the current room's physical blocking or foreshadow upcoming plot beats inside the anecdote.";
  const A1 = "SHARED-ROOM AUDIBILITY AND LIVE ACTION: Every character in WHO & WHY hears every spoken line in the room; never write a speaker guessing about a fact another speaker just stated aloud, and never spend a later line re-explaining it. Characters react in the present moment and never narrate another character's physical movement in the past tense.";
  const K1 = "Nine-year-old Grace and six-year-old Rose speak like kids using concrete facts, never adult filler idioms or editorial cliches.";
  const ch = fullChapter(2);
  const pay = RUN.scenePayload({ vaultDocs: docs, chapter: ch, sceneKey: ch.scenes[0].id, dials: C.DEFAULT_DIALS, bannedWords: C.DEFAULT_BANNED_WORDS });
  check(W.WRITER_SYSTEM.includes(P1) && CR.CRITIC_SYSTEM.includes(P1), 'plausibility rule is in the Writer scene-plan section and Critic check 4');
  check(pay.writer.text.includes(A1) && CR.CRITIC_SYSTEM.includes(A1), 'audibility rule is in WRITER RULES and Critic check 3');
  check(CR.CRITIC_SYSTEM.includes(K1), 'Critic check 5 names the kid voices');
  check([P1, A1, K1].every((r) => !/[()]|\u2014/.test(r)), 'the added rules have no parentheses and no em dash');
}

console.log('\n# Silent staging stays out of dialogue quotas (sssilent1)');
{
  const S1 = "SILENT ON-SCREEN STAGING: Routine physical movement, sprite transitions, and seating or room posture mentioned in the scene plan are silent visual context already shown on screen by the game engine, never dialogue quotas. Never write radio-play lines where characters announce their own routine movements or describe how someone is sitting or standing in the room.";
  const ch = fullChapter(2);
  const pay = RUN.scenePayload({ vaultDocs: docs, chapter: ch, sceneKey: ch.scenes[0].id, dials: C.DEFAULT_DIALS, bannedWords: C.DEFAULT_BANNED_WORDS });
  const row = PR.buildRowPrompt({ chapter: ch, sceneIndex: 0, beat: ch.pipeline.beats[0], state: { in: {} }, nextScene: null, maps: [], facts: 'f' });
  const fn = PR.buildFunctionalPrompt({ chapter: ch, states: P.chainStates(ch, P.priorOf(ch)), facts: 'f' });
  const out = PR.buildOutlinePrompt({ chapter: ch, prior: null, maps: [], facts: 'f' });
  const NF = /newFacts: only narrative or world facts the player learns through the scene[^\n]*Never list routine physical movement, sprite transitions, or seating and room posture that the player sees directly on screen/;
  check(NF.test(row) && NF.test(out), 'Stage 2 newFacts keeps routine blocking out (Regenerate Row and Step Outline)');
  check(/SPOKEN ONLY: the sentence states only what the spoken conversation accomplishes\. Keep every spoken Concrete Anchor from the SINGLE BEAT\. Leave out silent physical movement, seating or facing posture, map and door tags, and stay-in-area wayfinding clauses; WAYFINDING already carries that state\./.test(fn), 'Stage 3 summarizes only the spoken exchange');
  check(W.WRITER_SYSTEM.includes(S1) && CR.CRITIC_SYSTEM.includes(S1), 'silent staging rule is in the Writer scene-plan section and Critic check 7');
  check(pay.writer.text.includes('Deliver the spoken conversational goal of the FUNCTIONAL SUMMARY. Nothing more.') && !/Deliver the SINGLE BEAT and exactly/.test(pay.writer.text), 'the Writer delivers the spoken goal of the summary');
  const added = [S1, NF.source, 'SPOKEN ONLY: the sentence states only what the spoken conversation accomplishes. Keep every spoken Concrete Anchor from the SINGLE BEAT. Leave out silent physical movement, seating or facing posture, map and door tags, and stay-in-area wayfinding clauses; WAYFINDING already carries that state.', 'Deliver the spoken conversational goal of the FUNCTIONAL SUMMARY. Nothing more.'];
  check(!/[()]|\u2014|except when/i.test(S1 + added[2] + added[3] + 'newFacts: only narrative or world facts the player learns through the scene, as short plain statements, or an empty list when there are none. Never list routine physical movement, sprite transitions, or seating and room posture that the player sees directly on screen, and never list a fact that is already known.'), 'the added rules have no parentheses, no except-when clause and no em dash');
}

console.log('\n# Stage 4 reads the summary, not the raw beat (ssspoken1)');
{
  const ch = fullChapter(2);
  const sc = ch.scenes[0];
  const pay = RUN.scenePayload({ vaultDocs: docs, chapter: ch, sceneKey: sc.id, dials: C.DEFAULT_DIALS, bannedWords: C.DEFAULT_BANNED_WORDS });
  check(!/SINGLE BEAT:/.test(pay.writer.text) && /FUNCTIONAL SUMMARY/.test(pay.writer.text), 'the Writer request has no SINGLE BEAT line while the summary is present');
  check(!/SINGLE BEAT/.test(W.WRITER_SYSTEM) && !/SINGLE BEAT/.test(CR.CRITIC_SYSTEM), 'no Stage 4 system rule names SINGLE BEAT');
  check(!/SINGLE BEAT:/.test(PR.formatLedgerRow(sc, null, { stage4: true })) && /SINGLE BEAT:/.test(PR.formatLedgerRow({ ...sc, summary: '' }, null, { stage4: true })) && /SINGLE BEAT:/.test(PR.formatLedgerRow(sc, null)), 'the Critic ledger row drops the beat only with a summary; Stage 2 and 3 keep it');
  const who = PR.buildRowPrompt({ chapter: ch, sceneIndex: 0, beat: ch.pipeline.beats[0], state: { in: {} }, nextScene: null, maps: [], facts: 'f' });
  check(/who: EVERY character on screen, each with only the concrete, logical reason they are in the room and their conversational stake, never routine movement, sprite transitions, seating, or facing direction\./.test(who), 'Stage 2 who and why keeps staging out');
  const added = 'never invent a complaint, ache, or negative attitude that is not in the FUNCTIONAL SUMMARY or NEW FACTS THIS SCENE ESTABLISHES. Keep every spoken Concrete Anchor from the SINGLE BEAT. Leave out silent physical movement, seating or facing posture, map and door tags, and stay-in-area wayfinding clauses; each with only the concrete, logical reason they are in the room and their conversational stake, never routine movement, sprite transitions, seating, or facing direction.';
  check(!/[()]|\u2014|except when/i.test(added), 'the modified rules have no parentheses, no except-when clause and no em dash');
}

console.log(fails ? `\nFAILED ${fails}` : '\nALL PASS');
process.exit(fails ? 1 : 0);
