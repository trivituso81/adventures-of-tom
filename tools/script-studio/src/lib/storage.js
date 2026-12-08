// Saved state: defaults, load, save, and the upgrade of older project files (nothing in an old save is dropped).
import { STORAGE_KEY, CORE_VAULT_DOCS, DEFAULT_BANNED_WORDS, DEFAULT_DIALS, STAGE4_BANNED_ADDED, DEFAULT_WRITER_MODEL, DEFAULT_PLANNER_MODEL, DEFAULT_POLISH_MODEL, DEFAULT_EFFORTS } from './constants.js';
import { migrateModelSettings } from './gemini.js';
import { ensurePipeline, emptyPipeline } from './pipeline.js';
import { uid } from './util.js';

export function createInitialChapters() {
  const chapters = [];
  for (let i = 1; i <= 21; i++) {
    const isBonus = i === 21;
    chapters.push({
      id: isBonus ? 'bonus' : `ch${i}`,
      number: i,
      label: isBonus ? 'Bonus Chapter' : `Chapter ${i}`,
      title: isBonus ? 'Bonus Chapter' : `Chapter ${i}`,
      purpose: '',
      disabledBannedWords: [],
      scenes: [],
      pipeline: emptyPipeline(),
    });
  }
  return chapters;
}

export function createInitialState() {
  return {
    vaultDocs: CORE_VAULT_DOCS.map((d) => ({ ...d, content: '', uploadedContent: '', inject: true })),
    chapters: createInitialChapters(),
    activeChapterId: 'ch1',
    activeSceneId: '',
    settings: {
      apiKey: '',
      anthropicKey: '',
      openaiKey: '',
      genModelPreset: DEFAULT_WRITER_MODEL,
      genCarbonMigrated: true,
      genNeonLeanMigrated: true,
      genCustomModel: '',
      auditModelPreset: DEFAULT_PLANNER_MODEL,
      auditCustomModel: '',
      // stage4pipe1: the Auto-Polish Pass (Critic, Call #2) is on by default, with its own model and effort.
      polishOn: true,
      polishModelPreset: DEFAULT_POLISH_MODEL,
      polishCustomModel: '',
      ...DEFAULT_EFFORTS,
      stage4Banned: true,
      bannedWords: [...DEFAULT_BANNED_WORDS],
      dials: { ...DEFAULT_DIALS },
    },
    auditReports: { trajectory: {}, storyline: {} },
  };
}

function normalizeLine(ln) {
  const spoken = ln.type === 'dialogue' || ln.type === 'text_message';
  const text = String(ln.text || '');
  return {
    flags: [],
    customNote: '',
    locked: false,
    mood: 'none',
    ...ln,
    id: ln.id || uid('line'),
    speaker: String(ln.speaker || ''),
    type: ln.type || 'dialogue',
    text: spoken ? text.replace(/\bTA-TA\b/g, 'TATA').replace(/\bTa-Ta\b/gi, 'Tata') : text,
  };
}

// Every chapter comes out with a pipeline. A chapter saved by an older Script Studio keeps all its scenes and lines:
// each old scene becomes one Beat Card and one Scene Row (see ensurePipeline).
export function normalizeChaptersOnLoad(chapters) {
  if (!Array.isArray(chapters)) return createInitialChapters();
  return chapters.map((ch) =>
    ensurePipeline({
      purpose: '',
      disabledBannedWords: [],
      ...ch,
      scenes: Array.isArray(ch.scenes)
        ? ch.scenes.map((sc) => ({ ...sc, lines: Array.isArray(sc.lines) ? sc.lines.map(normalizeLine) : [] }))
        : [],
    })
  );
}

// Turn any saved or imported project object into a current state. `keep` is the key already in this browser: the Gemini
// key as a string, or an object { apiKey, anthropicKey, openaiKey }.
export function hydrateState(parsed, keep = '') {
  const keepKeys = typeof keep === 'string' ? { apiKey: keep } : keep || {};
  const base = createInitialState();
  const settings = { ...base.settings, ...migrateModelSettings(parsed?.settings) };
  // stage4pipe1: a save made earlier carries the old two-word-or-three-word list; it gets the new global words once, and the
  // list stays editable after that.
  if (!parsed?.settings?.stage4Banned) {
    const have = new Set((settings.bannedWords || []).map((w) => String(w).toLowerCase()));
    settings.bannedWords = [...(settings.bannedWords || []), ...STAGE4_BANNED_ADDED.filter((w) => !have.has(w.toLowerCase()))];
    settings.stage4Banned = true;
  }
  settings.dials = { ...DEFAULT_DIALS, ...(parsed?.settings?.dials || {}) };
  // Warmth default went from 5 to 8 (ssslim1): a saved 5 is the old default, so it moves once.
  if (!parsed?.settings?.dialsV2) {
    if (Number(parsed?.settings?.dials?.sentimentWarmth) === 5) settings.dials.sentimentWarmth = DEFAULT_DIALS.sentimentWarmth;
    settings.dialsV2 = true;
  }
  for (const f of ['apiKey', 'anthropicKey', 'openaiKey']) {
    if (!settings[f] && keepKeys[f]) settings[f] = keepKeys[f];
  }
  const chapters = normalizeChaptersOnLoad(parsed?.chapters || base.chapters);
  return {
    ...base,
    ...parsed,
    vaultDocs: Array.isArray(parsed?.vaultDocs) && parsed.vaultDocs.length ? parsed.vaultDocs.map((d) => ({ inject: true, uploadedContent: '', ...d, content: String(d.content || '') })) : base.vaultDocs,
    chapters,
    activeChapterId: chapters.some((c) => c.id === parsed?.activeChapterId) ? parsed.activeChapterId : chapters[0]?.id || 'ch1',
    settings,
    auditReports: {
      trajectory: parsed?.auditReports?.trajectory || {},
      storyline: parsed?.auditReports?.storyline || {},
    },
  };
}

export function loadStateSafe() {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return createInitialState();
    return hydrateState(JSON.parse(raw));
  } catch {
    return createInitialState();
  }
}

export function saveStateSafe(state) {
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
    // Restricted storage (an iframe, a full disk): the project JSON export is the backup.
  }
}
