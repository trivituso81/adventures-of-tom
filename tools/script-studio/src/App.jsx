import React, { useState, useEffect, useMemo, useRef } from 'react';
import {
  BookOpen,
  Clapperboard,
  ShieldCheck,
  Download,
  Upload,
  Settings,
  Plus,
  Trash2,
  Copy,
  Check,
  Lock,
  Unlock,
  Sparkles,
  RefreshCw,
  AlertTriangle,
  AlertCircle,
  CheckCircle2,
  ArrowLeft,
  ArrowRight,
  RotateCcw,
  FileText,
  Eye,
  Edit3,
  X,
  Sliders,
  History,
  Flag,
  Zap,
  Compass,
  Key,
  Loader2,
  Swords,
  MessageSquare,
  Maximize2,
  FileCode2,
  ExternalLink,
  ClipboardPaste,
  Wand2,
} from 'lucide-react';

// ============================================================================
// CONSTANTS & DEFAULTS
// ============================================================================

const STORAGE_KEY = 'aot_script_studio_state_v2';

const CORE_VAULT_DOCS = [
  { id: 'canon-and-characters.md', name: 'canon-and-characters.md', core: true },
  { id: 'comedy-bible.md', name: 'comedy-bible.md', core: true },
  { id: 'workshop-and-map-spec.md', name: 'workshop-and-map-spec.md', core: true },
  { id: 'battle-spec-v11.md', name: 'battle-spec-v11.md', core: true },
  { id: 'bestiary-v11.md', name: 'bestiary-v11.md', core: true },
  { id: 'story-thread.md', name: 'story-thread.md', core: true },
  { id: 'world-state-facts.md', name: 'world-state-facts.md', core: true },
];

// The Writer, the Blueprint check and the Checker read ONLY these docs. If one is missing, empty or unchecked, the run stops with an error.
const REQUIRED_WRITER_DOCS = ['canon-and-characters.md', 'comedy-bible.md', 'world-state-facts.md'];

// Hosted reference vault: the seven core docs live next to this page (script-studio/reference-vault/) and are fetched at
// runtime, so updating the .md files in the repo needs no rebuild. Relative to the page, so it works at any subpath.
const VAULT_BASE = './reference-vault/';

async function fetchHostedDocs() {
  const out = {};
  const failed = [];
  await Promise.all(
    CORE_VAULT_DOCS.map(async (d) => {
      try {
        const res = await fetch(`${VAULT_BASE}${encodeURIComponent(d.name)}`, { cache: 'no-cache' });
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        out[d.name] = await res.text();
      } catch {
        failed.push(d.name);
      }
    })
  );
  return { docs: out, failed };
}

// Non-destructive startup merge. Never touches a slot's `content` unless it is empty.
function mergeHostedDefaults(vaultDocs, hosted) {
  const next = [...vaultDocs];
  for (const core of CORE_VAULT_DOCS) {
    const text = hosted[core.name];
    if (!text) continue;
    const idx = next.findIndex((d) => d.name.toLowerCase() === core.name.toLowerCase());
    if (idx < 0) {
      next.push({ ...core, content: text, uploadedContent: text, inject: true });
      continue;
    }
    const doc = next[idx];
    if (!doc.content || !doc.content.trim()) {
      next[idx] = { ...doc, content: text, uploadedContent: text, inject: true };
    } else if (!doc.uploadedContent || !doc.uploadedContent.trim()) {
      next[idx] = { ...doc, uploadedContent: text };
    }
  }
  return next;
}

// Sync Hosted Defaults: reset the seven core slots to the hosted files (custom docs are left alone).
function resetCoreToHosted(vaultDocs, hosted) {
  const next = [...vaultDocs];
  for (const core of CORE_VAULT_DOCS) {
    const text = hosted[core.name];
    if (!text) continue;
    const idx = next.findIndex((d) => d.name.toLowerCase() === core.name.toLowerCase());
    if (idx < 0) next.push({ ...core, content: text, uploadedContent: text, inject: true });
    else next[idx] = { ...next[idx], content: text, uploadedContent: text, inject: true };
  }
  return next;
}

const MODEL_PRESETS = [
  { id: 'gemini-4-neon', label: 'Gemini 4 Neon (Writer Default - Fast & Sharp)' },
  { id: 'gemini-4-carbon', label: 'Gemini 4 Carbon (Macro Audit Default)' },
  { id: 'gemini-4-hydrogen', label: 'Gemini 4 Hydrogen (Fast / Budget)' },
  { id: 'gemini-2.5-flash', label: 'Gemini 2.5 Flash (Fast & Balanced)' },
  { id: 'gemini-2.5-flash-lite', label: 'Gemini 2.5 Flash-Lite (Ultra Fast)' },
  { id: 'gemini-2.0-flash', label: 'Gemini 2.0 Flash' },
  { id: 'custom', label: 'Custom Model ID...' },
];

const ITEM_TYPES = [
  { value: 'dialogue', label: 'Dialogue' },
  { value: 'action', label: 'Action' },
  { value: 'text_message', label: 'Text Msg' },
  { value: 'closeup', label: 'Close-Up' },
  { value: 'fight', label: 'Fight' },
];

const VALID_MOODS = [
  'happy',
  'loving',
  'sad',
  'angry',
  'scared',
  'surprised',
  'proud',
  'unimpressed',
];

const VALID_POSES = ['tell', 'point', 'ask', 'answer'];

const ALL_MOOD_POSE_OPTIONS = ['none', ...VALID_MOODS, ...VALID_POSES];

const NO_MOOD_SPEAKERS = ['vance', 'julian vance', 'clara', 'mr. pistachio'];

const QUICK_CAST = [
  'Tom',
  'Grace',
  'Rose',
  'TNB',
  'Deedee',
  'Boppy',
  'Nara',
  'Julian Vance',
  'Olivia',
  'Justin',
];

const FEEDBACK_FLAGS = [
  'Out of Character',
  'Nonsensical',
  'Not Funny',
  'Irrelevant to Story',
  'Continuity / Knowledge Break',
  'Too Long / Wordy',
  'Wrong Tone / Sliders',
  'Stale / Cliché Gag',
];

const DEFAULT_BANNED_WORDS = ['amber', 'rhubarb crisp', 'camera'];

const DEFAULT_SLIDERS = {
  humorDensity: 7,
  banterSpeed: 8,
  groundedVsGoofy: 6,
  sentimentWarmth: 3,
  minLines: 2,
  maxLines: 4,
  directorNotes: '',
};

// Video-game micro-scene caps (v2 rules). Default target 2 to 4 spoken lines, a standard story or boss scene tops out at 6,
// and 8 is allowed at most once per chapter, only for the scene flagged as that chapter's single major turning point.
const LINE_CAP_STANDARD = 6;
const LINE_CAP_CEILING = 8;

// The scene flagged as the chapter's turning point only counts when it is the first flagged scene of the chapter.
function isChapterTurningPoint(chapter, scene) {
  if (!scene?.turningPoint) return false;
  const first = (chapter?.scenes || []).find((x) => x.turningPoint);
  return !first || first.id === scene.id;
}

// Transit filler scenes (airplane, flight attendant, airport transit, cab ride) are never built.
const TRANSIT_SCENE_RE = /\b(airplane|aeroplane|in-?flight|flight attendant|on the plane|plane cabin|cab[- ]ride|taxi[- ]?ride|taxi ?cab|in the cab|in a cab|ride-?share)\b/i;
function isTransitScene(sc) {
  return TRANSIT_SCENE_RE.test([sc?.title, sc?.mapId, sc?.location].filter(Boolean).join(' '));
}

function uid(prefix = 'id') {
  return `${prefix}_${Date.now().toString(36)}_${Math.random().toString(36).slice(2, 7)}`;
}

function approxTokens(text) {
  if (!text) return 0;
  return Math.ceil(text.length / 4);
}

function createEmptyScene(chapterNum, sceneIndex, overrides = {}) {
  const chPrefix = chapterNum === 21 ? 'bonus' : `ch${chapterNum}`;
  return {
    id: uid('scene'),
    sceneId: overrides.sceneId || `${chPrefix}_s${sceneIndex}`,
    title: overrides.title || `Scene ${sceneIndex}`,
    mapId: overrides.mapId || '',
    location: overrides.location || '',
    comicPremise: overrides.comicPremise || '',
    requiredSpeakers: overrides.requiredSpeakers || [],
    mandatoryBeats: overrides.mandatoryBeats?.length ? overrides.mandatoryBeats : [''],
    knowledgeGate: overrides.knowledgeGate || '',
    physicalSegue: overrides.physicalSegue || '',
    triggers: {
      combatEncounter: overrides.triggers?.combatEncounter || '',
      textMessageBeat: overrides.triggers?.textMessageBeat || '',
      closeupScreen: overrides.triggers?.closeupScreen || '',
    },
    sliders: { ...DEFAULT_SLIDERS, ...(overrides.sliders || {}) },
    lines: overrides.lines || [],
    history: [],
    blueprintCheck: null,
    turningPoint: !!overrides.turningPoint,
  };
}

function createInitialChapters() {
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
    });
  }
  return chapters;
}

function createInitialState() {
  return {
    vaultDocs: CORE_VAULT_DOCS.map((d) => ({
      ...d,
      content: '',
      uploadedContent: '',
      inject: true,
    })),
    chapters: createInitialChapters(),
    activeChapterId: 'ch1',
    activeSceneId: '',
    settings: {
      apiKey: '',
      genModelPreset: 'gemini-4-neon',
      genCarbonMigrated: true,
      genNeonLeanMigrated: true,
      genCustomModel: '',
      auditModelPreset: 'gemini-4-carbon',
      auditCustomModel: '',
      bannedWords: [...DEFAULT_BANNED_WORDS],
    },
    auditReports: {
      trajectory: {},
      storyline: {},
    },
  };
}

// ============================================================================
// SAFE STORAGE, CLIPBOARD & PARSER HELPERS
// ============================================================================

function normalizeChaptersOnLoad(chapters) {
  if (!Array.isArray(chapters)) return createInitialChapters();
  return chapters.map((ch) => ({
    ...ch,
    scenes: Array.isArray(ch.scenes)
      ? ch.scenes.map((sc) => ({
          ...sc,
          comicPremise: sc.comicPremise || '',
          lines: Array.isArray(sc.lines)
            ? sc.lines.map((ln) => ({
                ...ln,
                text:
                  ln.type === 'dialogue' || ln.type === 'text_message'
                    ? String(ln.text || '')
                        .replace(/\bTA-TA\b/g, 'TATA')
                        .replace(/\bTa-Ta\b/gi, 'Tata')
                    : String(ln.text || ''),
              }))
            : [],
        }))
      : [],
  }));
}

function loadStateSafe() {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return createInitialState();
    const parsed = JSON.parse(raw);
    const base = createInitialState();
    return {
      ...base,
      ...parsed,
      chapters: normalizeChaptersOnLoad(parsed.chapters || base.chapters),
      settings: { ...base.settings, ...migrateModelSettings(parsed.settings) },
      auditReports: {
        trajectory: parsed.auditReports?.trajectory || {},
        storyline: parsed.auditReports?.storyline || {},
      },
    };
  } catch {
    return createInitialState();
  }
}

function saveStateSafe(state) {
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
    // Restricted storage in iframe; rely on JSON export/import
  }
}

async function copyTextSafe(text) {
  try {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      await navigator.clipboard.writeText(text);
      return true;
    }
  } catch {
    // Fallback below
  }
  try {
    const ta = document.createElement('textarea');
    ta.value = text;
    ta.style.position = 'fixed';
    ta.style.opacity = '0';
    document.body.appendChild(ta);
    ta.focus();
    ta.select();
    const ok = document.execCommand('copy');
    document.body.removeChild(ta);
    return ok;
  } catch {
    return false;
  }
}

function downloadFile(filename, content, mimeType = 'text/plain;charset=utf-8') {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

// Parse Workshop packet (W <sceneId> <n> + L1: ...) OR plain SPEAKER: text lines
function parseWorkshopText(rawText) {
  const rawLines = rawText
    .split(/\r?\n/)
    .map((l) => l.trim())
    .filter(Boolean);

  let detectedSceneId = '';
  const parsedLines = [];

  for (const row of rawLines) {
    const headerMatch = row.match(/^W\s+([A-Za-z0-9_-]+)(?:\s+\d+)?$/i);
    if (headerMatch) {
      detectedSceneId = headerMatch[1];
      continue;
    }

    // Strip optional L1: / L1+: prefix
    const body = row.replace(/^L\d+\+?:\s*/i, '');
    if (body === '[cut]') continue;

    // Match tagged non-dialogue lines: [ACTION] Nara: ... or [FIGHT] ...
    const tagMatch = body.match(/^\[(ACTION|TEXT_MESSAGE|TEXT|CLOSEUP|CLOSE-UP|FIGHT)\]\s*(.*)$/i);
    if (tagMatch) {
      const rawTag = tagMatch[1].toUpperCase();
      const typeMap = {
        ACTION: 'action',
        TEXT_MESSAGE: 'text_message',
        TEXT: 'text_message',
        CLOSEUP: 'closeup',
        'CLOSE-UP': 'closeup',
        FIGHT: 'fight',
      };
      const rest = tagMatch[2].trim();
      const spMatch = rest.match(/^([A-Za-z0-9 .'-]{1,24}):\s*(.+)$/);
      parsedLines.push({
        id: uid('line'),
        type: typeMap[rawTag] || 'action',
        speaker: spMatch ? spMatch[1].trim() : '',
        mood: 'none',
        text: spMatch ? spMatch[2].trim() : rest,
        locked: false,
        flags: [],
        customNote: '',
      });
      continue;
    }

    // Match SPEAKER (mood): text OR SPEAKER: text
    const dlgMatch = body.match(/^([A-Za-z0-9 .'-]{1,28})(?:\s*\(([^)]+)\))?:\s*(.+)$/);
    if (dlgMatch) {
      const sp = dlgMatch[1].trim();
      const moodRaw = (dlgMatch[2] || 'none').trim().toLowerCase();
      const txt = dlgMatch[3].trim();
      const isNara = sp.toLowerCase() === 'nara';
      parsedLines.push({
        id: uid('line'),
        type: isNara ? 'action' : 'dialogue',
        speaker: sp,
        mood: ALL_MOOD_POSE_OPTIONS.includes(moodRaw) ? moodRaw : 'none',
        text: txt,
        locked: false,
        flags: [],
        customNote: '',
      });
      continue;
    }

    // Fallback plain action line
    parsedLines.push({
      id: uid('line'),
      type: 'action',
      speaker: '',
      mood: 'none',
      text: body,
      locked: false,
      flags: [],
      customNote: '',
    });
  }

  return { sceneId: detectedSceneId, lines: parsedLines };
}

// ============================================================================
// CLIENT-SIDE DIALOGUE LINTER (INSTANT ON KEYSTROKE & GENERATION)
// ============================================================================

function lintLine(line, activeBannedWords) {
  const warnings = [];
  const text = line.text || '';
  const speaker = (line.speaker || '').trim();
  const speakerLower = speaker.toLowerCase();
  const type = line.type || 'dialogue';
  const mood = (line.mood || 'none').trim();

  // v2 rules: spoken dialogue only. No narrator lines and no action cutscene boxes (Nara's sounds are the one exception).
  if (speakerLower === 'narrator') {
    warnings.push({
      code: 'NARRATOR_BAN',
      severity: 'error',
      message: 'Narrator lines are banned (spoken dialogue only). Delete this line and let a spoken line carry the beat',
    });
  } else if (type === 'action' && speakerLower !== 'nara') {
    warnings.push({
      code: 'ACTION_BAN',
      severity: 'error',
      message: 'Action cutscene lines are banned (spoken dialogue only). Delete this line and let a spoken line carry the beat',
    });
  }

  if (type === 'dialogue') {
    if (text.length > 115) {
      warnings.push({
        code: 'LONG',
        severity: 'error',
        message: `Overflow (${text.length} ch; max 115)`,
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

  if (text.includes('—')) {
    warnings.push({
      code: 'EM_DASH',
      severity: 'error',
      message: 'Zero em dashes (—) allowed; use en dash (–) or punctuation',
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
      message: 'Nara NEVER speaks — change type to "action"',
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

// ============================================================================
// GEMINI API LAYER & PROMPT COMPILERS
// ============================================================================

function getActiveModelId(preset, custom) {
  if (preset === 'custom') return (custom || '').trim();
  return preset;
}

function compileVaultPrompt(vaultDocs) {
  const included = vaultDocs.filter((d) => d.inject && d.content.trim().length > 0);
  if (included.length === 0) {
    return '=== REFERENCE VAULT ===\n(No reference documents loaded or checked.)\n=== END REFERENCE VAULT ===';
  }
  return included
    .map(
      (d) =>
        `=== REFERENCE DOC: ${d.name} ===\n${d.content.trim()}\n=== END REFERENCE DOC: ${d.name} ===`
    )
    .join('\n\n');
}

function compileSlidersPrompt(sliders, activeBannedWords, opts = {}) {
  const s = sliders || DEFAULT_SLIDERS;
  const cap = opts.turningPoint ? LINE_CAP_CEILING : LINE_CAP_STANDARD;
  const maxL = Math.min(Number(s.maxLines) || 4, cap);
  const minL = Math.min(Number(s.minLines) || 2, maxL);
  return [
    'EXPLICIT NUMERIC CO-WRITING RULES (FOLLOW STRICTLY):',
    `- Humor Density / Joke Rate: ${s.humorDensity}/10. (${
      s.humorDensity >= 8
        ? 'Pack sharp dry wit or deadpan observational comedy into nearly every exchange (at least 70% of dialogue lines carry a punch, button, or comedic turn).'
        : s.humorDensity >= 5
        ? 'Steady sitcom rhythm: roughly 40–60% of dialogue lines land a dry joke, undercut, or wry turn.'
        : 'Restrained comedy: prioritize plot/atmosphere with occasional dry understatement (under 30% joke lines).'
    })`,
    `- Banter Speed & Tightness: ${s.banterSpeed}/10. (${
      s.banterSpeed >= 8
        ? 'Snappy, clipped volleys. Cut throat-clearing and filler. Average spoken line 45–85 chars.'
        : s.banterSpeed >= 5
        ? 'Brisk natural pacing. Average spoken line 55–100 chars.'
        : 'Unrushed conversational rhythm within the 115-char ceiling.'
    })`,
    `- Grounded vs. Goofy: ${s.groundedVsGoofy}/10. (0 = ultra-dry deadpan realism, 10 = heightened absurdist sitcom escalation.)`,
    `- Sentiment / Warmth: ${s.sentimentWarmth}/10. (${
      s.sentimentWarmth <= 3
        ? 'Keep affection understated, unsentimental, and earned through dry teasing rather than speeches.'
        : s.sentimentWarmth <= 6
        ? 'Balanced warmth with comedic deflection.'
        : 'Allow open family warmth and sincere emotional beats without melodrama.'
    })`,
    `- Target Spoken Dialogue Line Count: STRICTLY between ${minL} and ${maxL} lines of type "dialogue" for the whole scene (default target 2 to 4; ${
      opts.turningPoint
        ? 'this scene is flagged as the chapter\'s single major turning point, so up to 8 is allowed'
        : 'a scene never goes above 6'
    }). Write ZERO "action" and ZERO narrator lines: spoken dialogue only.`,
    `- Hard Engine Rules: Every "dialogue" line MUST be 115 chars or fewer. ZERO em dashes ("—"). TNB NEVER uses "!" or ALL-CAPS words. Nara NEVER has type "dialogue" (always "action"). Mood/pose MUST be a single valid value from [${ALL_MOOD_POSE_OPTIONS.join(', ')}] (Vance/Clara/Mr. Pistachio must use "none").`,
    `- Active Banned Words for This Chapter (DO NOT USE): ${
      activeBannedWords.length > 0 ? activeBannedWords.join(', ') : '(none)'
    }.`,
    s.directorNotes && s.directorNotes.trim()
      ? `- SCENE-SPECIFIC DIRECTOR NOTES (OVERRIDES REFERENCE DEFAULTS): ${s.directorNotes.trim()}`
      : '',
  ]
    .filter(Boolean)
    .join('\n');
}

function stripUiWaypoints(beatText) {
  return String(beatText || '')
    .replace(/\s*(?:[;|•\-–]\s*)?\bGoal toast\s*:.*$/i, '')
    .trim();
}

function compileBlueprintPrompt(chapter, scene, { keepWaypoints = false } = {}) {
  const beats = (scene.mandatoryBeats || [])
    .map((b) => (keepWaypoints ? String(b || '').trim() : stripUiWaypoints(b)))
    .filter(Boolean);
  const triggers = [];
  if (scene.triggers?.combatEncounter)
    triggers.push(`Combat Encounter: ${scene.triggers.combatEncounter}`);
  if (scene.triggers?.textMessageBeat)
    triggers.push(`Text Message Beat: ${scene.triggers.textMessageBeat}`);
  if (scene.triggers?.closeupScreen)
    triggers.push(`Close-Up Screen: ${scene.triggers.closeupScreen}`);

  return [
    `CHAPTER: ${chapter.label} - ${chapter.title}`,
    `CHAPTER PURPOSE / ARC GOAL: ${chapter.purpose || '(Not specified)'}`,
    `SCENE ID: ${scene.sceneId} | TITLE: ${scene.title}`,
    `MAP ID: ${scene.mapId || '(unspecified)'} | LOCATION: ${scene.location || '(unspecified)'}`,
    `REQUIRED SPEAKERS: ${(scene.requiredSpeakers || []).join(', ') || '(unspecified)'}`,
    scene.comicPremise && scene.comicPremise.trim()
      ? `COMIC PREMISE (The 1 Funny Situation): ${scene.comicPremise.trim()}`
      : '',
    `MANDATORY STORY BEATS:\n${beats.length ? beats.map((b, i) => `  ${i + 1}. ${b}`).join('\n') : '  (None specified)'}`,
    `KNOWLEDGE GATE CARRY-IN (Facts established on-screen so far):\n  ${scene.knowledgeGate || '(None specified)'}`,
    `EXACT PHYSICAL SEGUE TO NEXT SCENE: ${scene.physicalSegue || '(None specified)'}`,
    `OPTIONAL TRIGGERS: ${triggers.length ? triggers.join(' | ') : '(None)'}`,
  ]
    .filter(Boolean)
    .join('\n');
}

async function callGeminiJSON({ apiKey, modelId, prompt, schema, temperature = 0.7 }) {
  if (!apiKey || !apiKey.trim()) {
    throw new Error('Missing Gemini API Key. Click API Settings in the top right to add your key.');
  }
  if (!modelId || !modelId.trim()) {
    throw new Error('Missing Model ID. Open API Settings and select or enter a Gemini model ID.');
  }

  const endpoint = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(
    modelId.trim()
  )}:generateContent?key=${encodeURIComponent(apiKey.trim())}`;

  const body = {
    contents: [{ role: 'user', parts: [{ text: prompt }] }],
    generationConfig: {
      responseMimeType: 'application/json',
      temperature,
    },
  };

  if (schema) {
    body.generationConfig.responseSchema = schema;
  }

  const res = await fetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  });

  const data = await res.json().catch(() => null);
  if (!res.ok) {
    const apiMsg = data?.error?.message || `HTTP ${res.status} ${res.statusText}`;
    throw new Error(`Gemini API Error (${modelId}): ${apiMsg}`);
  }

  const rawText = data?.candidates?.[0]?.content?.parts?.[0]?.text;
  if (!rawText) {
    const reason = data?.candidates?.[0]?.finishReason || 'Empty response';
    throw new Error(`Gemini returned no JSON text (finishReason: ${reason}).`);
  }

  try {
    return JSON.parse(rawText);
  } catch {
    const stripped = rawText
      .replace(/^```json\s*/i, '')
      .replace(/^```\s*/i, '')
      .replace(/```$/i, '')
      .trim();
    return JSON.parse(stripped);
  }
}

// JSON Schemas
const CHAPTER_EXTRACT_SCHEMA = {
  type: 'OBJECT',
  properties: {
    chapterTitle: { type: 'STRING' },
    chapterPurpose: { type: 'STRING' },
    scenes: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          sceneId: { type: 'STRING' },
          title: { type: 'STRING' },
          mapId: { type: 'STRING' },
          location: { type: 'STRING' },
          comicPremise: { type: 'STRING' },
          requiredSpeakers: { type: 'ARRAY', items: { type: 'STRING' } },
          mandatoryBeats: { type: 'ARRAY', items: { type: 'STRING' } },
          knowledgeGate: { type: 'STRING' },
          physicalSegue: { type: 'STRING' },
          combatEncounter: { type: 'STRING' },
          textMessageBeat: { type: 'STRING' },
          closeupScreen: { type: 'STRING' },
        },
        required: [
          'sceneId',
          'title',
          'mapId',
          'location',
          'requiredSpeakers',
          'mandatoryBeats',
          'knowledgeGate',
          'physicalSegue',
        ],
      },
    },
  },
  required: ['chapterTitle', 'chapterPurpose', 'scenes'],
};

const SCENE_GEN_SCHEMA = {
  type: 'OBJECT',
  properties: {
    lines: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          type: {
            type: 'STRING',
            enum: ['dialogue', 'action', 'text_message', 'closeup', 'fight'],
          },
          speaker: { type: 'STRING' },
          mood: { type: 'STRING', enum: ALL_MOOD_POSE_OPTIONS },
          text: { type: 'STRING' },
        },
        required: ['type', 'speaker', 'mood', 'text'],
      },
    },
  },
  required: ['lines'],
};

const SURGICAL_REGEN_SCHEMA = {
  type: 'OBJECT',
  properties: {
    patches: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          lineNumber: { type: 'INTEGER' },
          type: {
            type: 'STRING',
            enum: ['dialogue', 'action', 'text_message', 'closeup', 'fight'],
          },
          speaker: { type: 'STRING' },
          mood: { type: 'STRING', enum: ALL_MOOD_POSE_OPTIONS },
          text: { type: 'STRING' },
        },
        required: ['lineNumber', 'type', 'speaker', 'mood', 'text'],
      },
    },
  },
  required: ['patches'],
};

const STATUS_ENUM = ['PASS', 'WARN', 'FAIL'];
const AUDIT_SCHEMA_VERSION = 2;

const STORYLINE_AUDIT_SCHEMA = {
  type: 'OBJECT',
  properties: {
    overallStatus: { type: 'STRING', enum: STATUS_ENUM },
    coherenceScore: { type: 'NUMBER' },
    summary: { type: 'STRING' },
    checks: {
      type: 'OBJECT',
      properties: {
        mythologyAlignment: {
          type: 'OBJECT',
          properties: { status: { type: 'STRING', enum: STATUS_ENUM }, score: { type: 'NUMBER' }, analysis: { type: 'STRING' } },
          required: ['status', 'score', 'analysis'],
        },
        causeAndEffect: {
          type: 'OBJECT',
          properties: { status: { type: 'STRING', enum: STATUS_ENUM }, score: { type: 'NUMBER' }, analysis: { type: 'STRING' } },
          required: ['status', 'score', 'analysis'],
        },
        tieInValue: {
          type: 'OBJECT',
          properties: { status: { type: 'STRING', enum: STATUS_ENUM }, score: { type: 'NUMBER' }, analysis: { type: 'STRING' } },
          required: ['status', 'score', 'analysis'],
        },
        knowledgeGate: {
          type: 'OBJECT',
          properties: { status: { type: 'STRING', enum: STATUS_ENUM }, score: { type: 'NUMBER' }, analysis: { type: 'STRING' } },
          required: ['status', 'score', 'analysis'],
        },
      },
      required: ['mythologyAlignment', 'causeAndEffect', 'tieInValue', 'knowledgeGate'],
    },
    issues: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          sceneId: { type: 'STRING' },
          lineNumber: { type: 'INTEGER' },
          check: { type: 'STRING', enum: ['Mythology', 'CauseAndEffect', 'TieIn', 'KnowledgeGate'] },
          severity: { type: 'STRING', enum: ['high', 'medium', 'low'] },
          whatFeelsBroken: { type: 'STRING' },
          concreteFix: { type: 'STRING' },
        },
        required: ['sceneId', 'lineNumber', 'check', 'severity', 'whatFeelsBroken', 'concreteFix'],
      },
    },
  },
  required: ['overallStatus', 'coherenceScore', 'summary', 'checks', 'issues'],
};

const TRAJECTORY_AUDIT_SCHEMA = {
  type: 'OBJECT',
  properties: {
    overallStatus: { type: 'STRING', enum: STATUS_ENUM },
    summary: { type: 'STRING' },
    escalationCurve: {
      type: 'OBJECT',
      properties: {
        status: { type: 'STRING', enum: STATUS_ENUM },
        analysis: { type: 'STRING' },
        chapters: {
          type: 'ARRAY',
          items: {
            type: 'OBJECT',
            properties: {
              chapterNumber: { type: 'INTEGER' },
              source: { type: 'STRING', enum: ['built', 'story-thread'] },
              objectSize: { type: 'STRING' },
              biggerThanPrevious: { type: 'BOOLEAN' },
              note: { type: 'STRING' },
            },
            required: ['chapterNumber', 'source', 'objectSize', 'biggerThanPrevious', 'note'],
          },
        },
      },
      required: ['status', 'analysis', 'chapters'],
    },
    setupPayoffLedger: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          clue: { type: 'STRING' },
          plantedIn: { type: 'STRING' },
          paidOffIn: { type: 'STRING' },
          status: { type: 'STRING', enum: ['PAID_OFF', 'OPEN', 'DANGLING', 'UNEARNED'] },
          note: { type: 'STRING' },
          fix: { type: 'STRING' },
        },
        required: ['clue', 'plantedIn', 'paidOffIn', 'status', 'note', 'fix'],
      },
    },
    contradictions: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          kind: { type: 'STRING', enum: ['Coast', 'PartyRoster', 'BossBlockRules', 'Other'] },
          chapterNumbers: { type: 'ARRAY', items: { type: 'INTEGER' } },
          sceneId: { type: 'STRING' },
          problem: { type: 'STRING' },
          fix: { type: 'STRING' },
        },
        required: ['kind', 'chapterNumbers', 'sceneId', 'problem', 'fix'],
      },
    },
  },
  required: ['overallStatus', 'summary', 'escalationCurve', 'setupPayoffLedger', 'contradictions'],
};

const STATUS_RANK = { PASS: 0, WARN: 1, FAIL: 2 };
function worstStatus(...list) {
  return list.reduce((a, b) => (STATUS_RANK[b] > STATUS_RANK[a] ? b : a), 'PASS');
}
function normStatus(s) {
  const u = String(s || '').toUpperCase();
  return STATUS_RANK[u] != null ? u : 'WARN';
}

// The badge is never kinder than the checks underneath it.
function finalizeStorylineReport(r) {
  const checks = r.checks || {};
  const statuses = Object.values(checks).map((c) => normStatus(c?.status));
  const score = Math.max(1, Math.min(10, Number(r.coherenceScore) || 0));
  const fromScore = score < 5 ? 'FAIL' : score < 8 ? 'WARN' : 'PASS';
  const highIssues = (r.issues || []).some((i) => i.severity === 'high') ? 'WARN' : 'PASS';
  return {
    ...r,
    coherenceScore: score,
    overallStatus: worstStatus(normStatus(r.overallStatus), fromScore, highIssues, ...statuses),
    schema: AUDIT_SCHEMA_VERSION,
  };
}

function finalizeTrajectoryReport(r) {
  const ledger = r.setupPayoffLedger || [];
  const bad = ledger.some((l) => l.status === 'DANGLING' || l.status === 'UNEARNED');
  const derived = worstStatus(
    normStatus(r.escalationCurve?.status),
    bad || (r.contradictions || []).length ? 'WARN' : 'PASS'
  );
  return { ...r, overallStatus: worstStatus(normStatus(r.overallStatus), derived), schema: AUDIT_SCHEMA_VERSION };
}

// Migrate legacy model presets and ensure Writer defaults to Gemini 4 Neon (saving Carbon strictly for macro audits).
function migrateModelSettings(settings) {
  const s = { ...(settings || {}) };
  if (s.genModelPreset === 'gemini-2.5-pro') s.genModelPreset = 'gemini-4-neon';
  if (!s.genNeonLeanMigrated) {
    if (!s.genModelPreset || s.genModelPreset === 'gemini-4-carbon') {
      s.genModelPreset = 'gemini-4-neon';
    }
    s.genNeonLeanMigrated = true;
  }
  if (s.auditModelPreset === 'gemini-2.5-pro') s.auditModelPreset = 'gemini-4-carbon';
  return s;
}

// ============================================================================
// EXPORT FORMATTERS
// ============================================================================

// ============================================================================
// SCENE LOOP: 1 World-State Check (Blueprint) > 2 Writer chunk (3 to 4 conversations) > 3 Fresh-context Checker. The Linter is the only mechanical gate.
// ============================================================================

// EP Note: a one-line instruction from Tom, injected at the very top of the Writer prompt for one run.
const epNoteLine = (note) =>
  note && note.trim()
    ? `TOP PRIORITY INSTRUCTION FROM THE EXECUTIVE PRODUCER (follows nothing else; overrides every default, craft rule and style note below): ${note.trim()}`
    : '';
// Read Mode: an action line that opens a conditional branch ("If the party loses, ...") gets a badge like [IF PARTY LOSES].
const branchLabel = (line) => {
  if (!line || line.type === 'dialogue') return null;
  const m = String(line.text || '').trim().match(/^(if|when|whenever|should|unless|otherwise|in case)\b\s*(.*?)(?:[,:;.\u2026]|$)/i);
  if (!m) return null;
  const kw = m[1].toUpperCase();
  const cond = m[2].replace(/^(the|a|an)\s+/i, '').trim();
  if (kw === 'OTHERWISE' || !cond) return kw;
  const label = `${kw} ${cond}`.toUpperCase();
  return label.length > 44 ? `${label.slice(0, 43)}\u2026` : label;
};
const DEPRECATED_TERMS = ['Tombo', 'Marlowe', 'Little Elsewhere', 'rhubarb crisp', 'amber', 'Tommy'];

const AI_COMEDY_CLICHES = [
  'aggressively',
  'security detail',
  'welcome committee',
  'lifesaver',
  'fan club',
  'sanctioned',
  'concerning amount',
  'side quest',
  'horror rule',
  'airport buffer',
];

// Spoken forms that must be contracted. Matched as whole phrases, case-insensitive.
const UNCONTRACTED_FORMS = [
  'do not', 'does not', 'did not', 'is not', 'are not', 'was not', 'were not', 'have not', 'has not',
  'had not', 'will not', 'would not', 'could not', 'should not', 'cannot', 'can not',
  'i am', 'you are', 'we are', 'they are', 'he is', 'she is', 'it is', 'that is', 'there is',
  'what is', "let us", 'i will', 'you will', 'we will', 'they will', 'i have', 'you have', 'we have',
  'i would', 'you would', 'we would', 'they would', 'i had', 'you had',
];

const TNB_CAPS_OK = ['TNB', 'LA'];

function escapeRegExp(s) {
  return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

// Deterministic linter for a whole generated scene. Returns [{ lineIndex (0-based), speaker, code, message }].
function lintScene(lines, activeBannedWords, opts = {}) {
  const errors = [];
  const push = (idx, line, code, message) =>
    errors.push({ lineIndex: idx, speaker: line.speaker || '', code, message });

  const banned = [...new Set([...(activeBannedWords || []), ...DEPRECATED_TERMS])]
    .map((w) => w.trim())
    .filter(Boolean);

  lines.forEach((line, idx) => {
    const text = line.text || '';
    const type = line.type || 'dialogue';
    const speakerLower = (line.speaker || '').trim().toLowerCase();

    if (text.includes('—') || (line.speaker || '').includes('—')) {
      push(idx, line, 'EM_DASH', 'Contains an em dash. Use a comma, period or en dash instead.');
    }

    // Two spoken lines in a row from the same speaker read as one block. Split them with a reply or an action.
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
      const hits = UNCONTRACTED_FORMS.filter((f) => new RegExp(`[^a-z']${escapeRegExp(f)}[^a-z']`).test(lower));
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
        push(idx, line, w.code, w.message);
      }
    }
  });

  // Hard line-count caps for the whole scene (spoken lines only).
  const spokenIdx = [];
  lines.forEach((l, i) => {
    if ((l.type || 'dialogue') === 'dialogue') spokenIdx.push(i);
  });
  const spokenCount = spokenIdx.length;
  if (spokenCount > LINE_CAP_CEILING) {
    const at = spokenIdx[LINE_CAP_CEILING];
    push(
      at,
      lines[at],
      'LINE_CAP_HARD',
      `Scene has ${spokenCount} spoken lines. The absolute ceiling is ${LINE_CAP_CEILING}. Cut it down (default 2 to 4, standard max ${LINE_CAP_STANDARD}).`
    );
  } else if (spokenCount > LINE_CAP_STANDARD && !opts.turningPoint) {
    const at = spokenIdx[LINE_CAP_STANDARD];
    push(
      at,
      lines[at],
      'LINE_CAP',
      opts.extraTurningPoint
        ? `Scene has ${spokenCount} spoken lines, but another scene in this chapter is already the single 7 to 8 line turning point. Cut to ${LINE_CAP_STANDARD} or fewer.`
        : `Scene has ${spokenCount} spoken lines. The cap is ${LINE_CAP_STANDARD} (default 2 to 4). Cut it, or flag the scene as the chapter's single major turning point (7 to 8 lines, once per chapter).`
    );
  }

  return errors;
}

// lintScene with the chapter's turning-point flag applied (only one scene per chapter may use 7 to 8 lines).
function lintSceneIn(chapter, scene, lines, activeBannedWords) {
  const tp = isChapterTurningPoint(chapter, scene);
  return lintScene(lines, activeBannedWords, { turningPoint: tp, extraTurningPoint: !!scene?.turningPoint && !tp });
}

// Pull only the dossier material for the scene's speakers out of the two reference docs.
function extractSpeakerDossiers(vaultDocs, speakers) {
  const find = (name) => vaultDocs.find((d) => d.name.toLowerCase() === name && d.content?.trim());
  const canon = find('canon-and-characters.md')?.content || '';
  const comedy = find('comedy-bible.md')?.content || '';
  const out = [];
  const seen = new Set();

  for (const sp of speakers) {
    const name = sp.trim();
    if (!name) continue;
    const first = name.split(/\s+/)[0];
    const re = new RegExp(`\\b${escapeRegExp(name)}\\b|\\*\\*${escapeRegExp(first)}\\*\\*`, 'i');
    const parts = [];

    // Comedy engine sections: "### 2.x Name ..." until the next heading.
    const sections = comedy.split(/\n(?=###? )/);
    for (const sec of sections) {
      const head = sec.split('\n', 1)[0];
      if (/^###\s+2\.\d+/.test(head) && re.test(head) && !seen.has(head)) {
        seen.add(head);
        parts.push(sec.trim());
      }
    }
    // Canon: the cast table row plus bullet lines that name the character.
    for (const ln of canon.split('\n')) {
      if (seen.has(ln)) continue;
      const isRow = /^\|\s*\*\*/.test(ln) && re.test(ln.split('|')[1] || '');
      const isBullet = /^\s*-\s/.test(ln) && re.test(ln) && ln.length < 900;
      if (isRow || isBullet) {
        seen.add(ln);
        parts.push(ln.trim());
      }
    }
    out.push(`--- DOSSIER: ${name} ---\n${parts.length ? parts.join('\n\n') : '(No dossier found in the vault for this speaker.)'}`);
  }
  return out.join('\n\n');
}

function docText(vaultDocs, name) {
  const d = vaultDocs.find((x) => x.name.toLowerCase() === name);
  return d?.content?.trim() ? d.content.trim() : '';
}

function extractGlobalComedyRules(vaultDocs) {
  const comedy = docText(vaultDocs, 'comedy-bible.md');
  return comedy ? comedy.split(/\n(?=##\s+2\.)/)[0].trim() : '';
}

function compileSceneFacts(chapter, scene) {
  const beats = (scene.mandatoryBeats || [])
    .map((b) => stripUiWaypoints(b))
    .filter(Boolean);
  const triggerNotes = [];
  if (scene.triggers?.combatEncounter?.trim()) {
    triggerNotes.push(
      `FIGHT TRIGGER: [FIGHT] ${scene.triggers.combatEncounter.trim()} (monsters speak short concrete sentences only; zero battle stats or mechanics)`
    );
  }
  if (scene.triggers?.textMessageBeat?.trim()) {
    triggerNotes.push(`TEXT MESSAGE TRIGGER: [TEXT_MESSAGE] ${scene.triggers.textMessageBeat.trim()}`);
  }
  if (scene.triggers?.closeupScreen?.trim()) {
    triggerNotes.push(`CLOSE-UP TRIGGER: [CLOSEUP] ${scene.triggers.closeupScreen.trim()}`);
  }
  return [
    `CHAPTER: ${chapter.label}${chapter.purpose ? ` (Arc Goal: ${chapter.purpose})` : ''}`,
    `SCENE: ${scene.sceneId} | ${scene.title}${scene.mapId ? ` | Map: ${scene.mapId}` : ''}${scene.location ? ` | ${scene.location}` : ''}`,
    `REQUIRED SPEAKERS: ${(scene.requiredSpeakers || []).join(', ') || '(unspecified)'}`,
    scene.comicPremise && scene.comicPremise.trim()
      ? `COMIC PREMISE (build the humor out of this exact situation, never generic sitcom filler):\n  ${scene.comicPremise.trim()}`
      : '',
    `MANDATORY BEATS (story facts that must happen; never copy their wording, dramatize them; never speak map waypoint labels aloud):\n${
      beats.length ? beats.map((b, i) => `  ${i + 1}. ${b}`).join('\n') : '  (None specified)'
    }`,
    `KNOWLEDGE GATE (what characters know entering the scene; nobody may know or reference more):\n  ${scene.knowledgeGate || '(None specified)'}`,
    scene.physicalSegue && scene.physicalSegue.trim()
      ? `PHYSICAL SEGUE OUT: ${scene.physicalSegue.trim()}`
      : '',
    triggerNotes.length ? `SCENE TRIGGERS:\n  ${triggerNotes.join('\n  ')}` : '',
    scene.sliders?.directorNotes?.trim() ? `DIRECTOR NOTES (override defaults): ${scene.sliders.directorNotes.trim()}` : '',
  ]
    .filter(Boolean)
    .join('\n');
}

function numberedScript(lines) {
  return lines
    .map((l, i) => `L${i + 1} [${l.type}] ${l.speaker}${l.mood && l.mood !== 'none' ? ` (${l.mood})` : ''}: ${l.text}`)
    .join('\n');
}

async function callGeminiText({ apiKey, modelId, prompt, temperature }) {
  if (!apiKey || !apiKey.trim()) {
    throw new Error('Missing Gemini API Key. Click API Settings in the top right to add your key.');
  }
  if (!modelId || !modelId.trim()) {
    throw new Error('Missing Model ID. Open API Settings and select or enter a Gemini model ID.');
  }
  const endpoint = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(
    modelId.trim()
  )}:generateContent?key=${encodeURIComponent(apiKey.trim())}`;
  const res = await fetch(endpoint, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      contents: [{ role: 'user', parts: [{ text: prompt }] }],
      generationConfig: { temperature },
    }),
  });
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    throw new Error(`Gemini API Error (${modelId}): ${data?.error?.message || `HTTP ${res.status} ${res.statusText}`}`);
  }
  const text = (data?.candidates?.[0]?.content?.parts || []).map((p) => p.text || '').join('').trim();
  if (!text) {
    throw new Error(`Gemini returned no text (finishReason: ${data?.candidates?.[0]?.finishReason || 'Empty response'}).`);
  }
  return text;
}

const BLUEPRINT_FIELDS = [
  ['location', 'Location'],
  ['who_is_present_and_why', 'Who is present and why'],
  ['already_known_from_prior_scene', 'Already known from prior scene'],
  ['single_new_beat', 'Single new beat'],
  ['wayfinding_target', 'Wayfinding target'],
];

const BLUEPRINT_CHECK_SCHEMA = {
  type: 'OBJECT',
  properties: {
    triggers: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          title: { type: 'STRING' },
          location: { type: 'STRING' },
          who_is_present_and_why: { type: 'STRING' },
          already_known_from_prior_scene: { type: 'STRING' },
          single_new_beat: { type: 'STRING' },
          wayfinding_target: { type: 'STRING' },
        },
        required: [
          'title',
          'location',
          'who_is_present_and_why',
          'already_known_from_prior_scene',
          'single_new_beat',
          'wayfinding_target',
        ],
      },
    },
  },
  required: ['triggers'],
};

const CHECKER_CATEGORIES = ['Physical', 'Repeat', 'NonSequitur', 'Warmth', 'Clump', 'Cutscene', 'Transit'];

const CHECKER_SCHEMA = {
  type: 'OBJECT',
  properties: {
    issues: {
      type: 'ARRAY',
      items: {
        type: 'OBJECT',
        properties: {
          lineIndex: { type: 'INTEGER' },
          speaker: { type: 'STRING' },
          category: { type: 'STRING', enum: CHECKER_CATEGORIES },
          severity: { type: 'STRING', enum: ['high', 'medium', 'low'] },
          problem: { type: 'STRING' },
          fix: { type: 'STRING' },
        },
        required: ['lineIndex', 'speaker', 'category', 'severity', 'problem', 'fix'],
      },
    },
  },
  required: ['issues'],
};

const HARD_FORMAT_RULES = (activeBannedWords) =>
  [
    'HARD RULES:',
    '- Contractions always in spoken dialogue (I\'m, it\'s, don\'t). ZERO em dashes.',
    '- Spoken dialogue only: NO narrator lines and NO "action" lines (the one exception is Nara\'s sound, written as NARA: sound). Never put quoted speech inside an "action" line.',
    `- A scene has at most ${LINE_CAP_STANDARD} spoken lines (default 2 to 4). ${LINE_CAP_CEILING} is allowed only for the chapter's single flagged turning-point scene.`,
    '- Every "dialogue" line is 115 characters or fewer.',
    '- Never two "dialogue" lines in a row from the same speaker.',
    '- TNB never uses "!" or ALL-CAPS words. Nara never speaks (her sounds are "action" lines).',
    '- On screen, the girls\' name for Tom is written "Tata" (no hyphen), never "Ta-Ta". Hyphenated "Ta-Ta" is for TTS pronunciation only.',
    `- Mood/pose is one single value from [${ALL_MOOD_POSE_OPTIONS.join(', ')}]. Julian Vance, Clara and Mr. Pistachio use "none".`,
    `- Never use: ${[...new Set([...(activeBannedWords || []), ...DEPRECATED_TERMS, ...AI_COMEDY_CLICHES])].join(', ')}. Never "Rosie" alone (only "Cozy Rosie").`,
  ].join('\n');

const WRITER_CRAFT_RULES = [
  'CRAFT RULES:',
  '- MANDATORY BEATS are plot facts only: what must happen and who learns what. They are not a script and their wording is not graded.',
  '- Invent fresh comedic dialogue for each beat, in the speaker\'s own voice. If a beat contains quoted text, that text only tells you what the moment is; NEVER thesaurus-paraphrase it (swapping synonyms on quoted beat text is flat and wrong). Write a new joke that delivers the same plot fact.',
  '- LEAN PACING: deliver plot and task information in the fewest lines possible. NEVER stretch a simple handoff or prop beat (like borrowing a pencil) into a multi-turn back-and-forth. One quick, sharp one-liner for humor is enough; then move straight on.',
  '- NATURAL SPOKEN ENGLISH ONLY: ban invented shorthand or quirky phrasing the reader must decode (for example "Knees, Tata, knees!" or "Mind the hair on takeoff"). If a line makes the reader pause to work out what it means, rewrite it plainly.',
  '- NO META-JARGON OR RECYCLED CRUTCHES: ban video-game jargon (for example "side quest"), repeated travel or aviation puns, and overusing nicknames like "Cozy Rosie" (use a nickname rarely, never as a tag on every mention). Characters never narrate the scene title or announce what the scene is about.',
  '- Character-sheet trivia (for example visitor lanyards or SkyMiles) is background for the voice, not a checklist. NEVER shoehorn it into a scene unless it fits the immediate conversation naturally.',
  '- SPOKEN DIALOGUE ONLY: write spoken "dialogue" lines ONLY. ZERO narrator lines and ZERO "action" cutscene boxes (no stage directions, no "Tom walks in" lines). This is a video-game micro-scene, not a movie script: every beat is carried by what people say.',
  `- MICRO-SCENE LENGTH: the default is 2 to 4 spoken lines per scene (most scenes). A standard story or boss scene tops out at 5 to 6. The absolute ceiling is ${LINE_CAP_CEILING} spoken lines, allowed AT MOST ONCE per chapter and only for the scene flagged as that chapter's single major turning point. Never exceed the cap in the line-count rule.`,
  '- NO IN-TRANSIT SCENES: never write airplane, flight-attendant, airport-transit or cab-ride filler. Every scene starts directly at the playable map location, and any emotional beat is folded into the active gameplay conversation.',
];

function toLineObjects(items) {
  return (items || []).map((item) => ({
    id: uid('line'),
    type: item.type || 'dialogue',
    speaker: item.speaker || '',
    mood: item.mood || 'none',
    text: item.text || '',
    locked: false,
    flags: [],
    customNote: '',
  }));
}

// The Writer, the Blueprint check and the Checker may only run when the three required docs are loaded and switched on.
function requireWriterDocs(vaultDocs) {
  const problems = [];
  for (const name of REQUIRED_WRITER_DOCS) {
    const d = (vaultDocs || []).find((x) => x.name.toLowerCase() === name);
    if (!d || !d.content || !d.content.trim()) problems.push(`${name} is missing or empty`);
    else if (!d.inject) problems.push(`${name} is switched off (Inject is unchecked)`);
  }
  if (problems.length) {
    throw new Error(
      `Required Reference Vault docs are not ready: ${problems.join('; ')}. Open Tab 1 (Vault), use Sync Hosted Defaults, and check Inject on all three.`
    );
  }
}

function buildQAContext({ vaultDocs, chapter, scene }) {
  requireWriterDocs(vaultDocs);
  return {
    comedyBible: extractGlobalComedyRules(vaultDocs),
    canon: docText(vaultDocs, 'canon-and-characters.md'),
    worldFacts: docText(vaultDocs, 'world-state-facts.md'),
    dossiers: extractSpeakerDossiers(vaultDocs, scene.requiredSpeakers || []),
    facts: compileSceneFacts(chapter, scene),
    combatDocs: '', // Never inject battle-spec-v11.md or bestiary-v11.md into scene dialogue prompts
    s: scene.sliders || DEFAULT_SLIDERS,
  };
}

function toTriggerObjects(items) {
  return (items || []).map((t) => ({
    id: uid('trg'),
    title: String(t.title || '').trim(),
    location: String(t.location || '').trim(),
    who_is_present_and_why: String(t.who_is_present_and_why || '').trim(),
    already_known_from_prior_scene: String(t.already_known_from_prior_scene || '').trim(),
    single_new_beat: String(t.single_new_beat || '').trim(),
    wayfinding_target: String(t.wayfinding_target || '').trim(),
    drafted: false,
  }));
}

function formatTrigger(t, position, total) {
  return [
    `CONVERSATION ${position} of ${total}: ${t.title || '(untitled)'}`,
    ...BLUEPRINT_FIELDS.map(([key, label]) => `  ${label.toUpperCase()}: ${t[key] || '(none)'}`),
  ].join('\n');
}

// Everything already written before this scene (last scene of the previous written chapter, then earlier scenes of this chapter).
function priorScenesText(chapters, chapter, scene, maxChars = 14000) {
  const parts = [];
  const prevChapter = [...(chapters || [])]
    .filter((c) => c.number < chapter.number && c.scenes.some((sc) => sc.lines.length > 0))
    .sort((a, b) => a.number - b.number)
    .pop();
  if (prevChapter) {
    const last = [...prevChapter.scenes].reverse().find((sc) => sc.lines.length > 0);
    if (last) parts.push(`--- PRIOR CHAPTER ${prevChapter.number}, LAST SCENE ${last.sceneId} (${last.title}) ---\n${numberedScript(last.lines)}`);
  }
  const idx = chapter.scenes.findIndex((sc) => sc.id === scene.id);
  chapter.scenes
    .slice(0, Math.max(idx, 0))
    .filter((sc) => sc.lines.length > 0)
    .forEach((sc) => parts.push(`--- EARLIER SCENE ${sc.sceneId} (${sc.title}) ---\n${numberedScript(sc.lines)}`));
  let text = parts.join('\n\n');
  if (text.length > maxChars) text = `(older text trimmed)\n${text.slice(text.length - maxChars)}`;
  return text || '(No earlier scenes are written yet.)';
}

// STEP 1: the world-state check. Zero dialogue. One entry per conversation (trigger) of the scene.
async function runBlueprintCheck({ apiKey, auditModelId, vaultDocs, chapters, chapter, scene }) {
  const ctx = buildQAContext({ vaultDocs, chapter, scene });
  const prompt = [
    'You are the continuity planner for the family comedy JRPG "The Adventures of Tom". Produce a WORLD-STATE CHECK for one scene. Write ZERO dialogue: no quotes, no jokes, no lines of speech.',
    'Split the scene into its conversations (triggers) in playing order. A conversation is one stretch of talk in one place with one purpose; start a new one when the place, the cast or the purpose changes. Use as few as the scene needs.',
    'For EVERY conversation fill exactly these fields:',
    '- title: a short plain label.',
    '- location: the exact in-game place where the player is standing for this conversation.',
    '- who_is_present_and_why: each person on screen and the concrete reason they are there. Obey the WORLD-STATE FACTS about who lives where and who owns what.',
    '- already_known_from_prior_scene: only facts the EARLIER TEXT or the knowledge gate really established. Never invent a fact here. Write "nothing yet" if there is none.',
    '- single_new_beat: exactly ONE new plot fact or turn this conversation adds. If a mandatory beat is too big, split it across conversations.',
    '- wayfinding_target: the map destination the player is sent to next and the landmark that gets them there. Write "none, the player stays here" only when they do not move.',
    'The WORLD-STATE FACTS are hard locks. If a mandatory beat would break one, plan around it and say how in who_is_present_and_why.',
    'MICRO-SCENE RULES: every scene is a video-game micro-scene of 2 to 4 spoken lines (never more than 6). Plan ONE conversation unless the place or the cast truly changes, and never more than 3. Plan every conversation as spoken dialogue only: no narrator lines and no action or cutscene beats.',
    'NO IN-TRANSIT FILLER: never plan an airplane, flight-attendant, airport-transit or cab-ride conversation. The first conversation starts directly at the playable map location where the player has control; fold any emotional beat into an active gameplay conversation.',
    '',
    `=== REFERENCE DOC: world-state-facts.md ===\n${ctx.worldFacts}\n=== END ===`,
    '',
    '=== SPEAKER DOSSIERS (from canon-and-characters.md and comedy-bible.md) ===',
    ctx.dossiers || '(No required speakers set.)',
    '=== END DOSSIERS ===',
    '',
    '=== SCENE ===',
    ctx.facts,
    '=== END SCENE ===',
    '',
    '=== EARLIER TEXT (what the player has already seen) ===',
    priorScenesText(chapters, chapter, scene),
    '=== END EARLIER TEXT ===',
    '',
    'Return strict JSON only.',
  ].join('\n');
  const r = await callGeminiJSON({ apiKey, modelId: auditModelId, prompt, schema: BLUEPRINT_CHECK_SCHEMA, temperature: 0.2 });
  const triggers = toTriggerObjects(r.triggers);
  if (!triggers.length) throw new Error('The world-state check came back with no conversations.');
  return triggers;
}

// STEP 2: draft 3 to 4 conversations at a time, strictly from the approved blueprint.
async function runChunkDraft({ apiKey, genModelId, vaultDocs, chapters, chapter, scene, triggers, activeBannedWords, epNote = '' }) {
  const ctx = buildQAContext({ vaultDocs, chapter, scene });
  const all = scene.blueprintCheck.triggers;
  const n = triggers.length;
  const tp = isChapterTurningPoint(chapter, scene);
  const sceneCap = tp ? LINE_CAP_CEILING : LINE_CAP_STANDARD;
  const baseMax = Math.min(Number(ctx.s.maxLines) || 4, sceneCap);
  const baseMin = Math.min(Number(ctx.s.minLines) || 2, baseMax);
  const spokenSoFar = scene.lines.filter((l) => (l.type || 'dialogue') === 'dialogue').length;
  const share = (v) => Math.max(1, Math.round((v * n) / Math.max(1, all.length)));
  const s = { ...ctx.s, minLines: share(baseMin) };
  s.maxLines = Math.max(share(baseMax), s.minLines);
  const blueprint = triggers
    .map((t) => formatTrigger(t, all.findIndex((x) => x.id === t.id) + 1, all.length))
    .join('\n\n');
  const soFar = scene.lines.slice(-12);
  const soFarText = soFar.length
    ? soFar
        .map((l, i) => {
          const num = scene.lines.length - soFar.length + i + 1;
          return `L${num} [${l.type}] ${l.speaker}${l.mood && l.mood !== 'none' ? ` (${l.mood})` : ''}: ${l.text}`;
        })
        .join('\n')
    : '(Nothing is written yet. This is the opening of the scene.)';
  const prompt = [
    ...(epNote && epNote.trim() ? [epNoteLine(epNote), ''] : []),
    `You are the Head Writer and Comedy Showrunner of the turn-based JRPG "The Adventures of Tom". Write ONLY the ${n} conversation${n === 1 ? '' : 's'} listed in the APPROVED BLUEPRINT below, in order, as a lean, sharp plain-text script.`,
    'Voice target: Hacks, Schitt\'s Creek, Abbott Elementary, and Early Modern Family. Build every laugh out of the scene\'s COMIC PREMISE and each character\'s specific dossier engine.',
    'CHUNK RULES:',
    '- Write the SINGLE NEW BEAT of each listed conversation and nothing else. Do not write conversations that are not listed and do not pre-empt a later beat.',
    '- Stage every conversation at its LOCATION with exactly the people in WHO IS PRESENT AND WHY.',
    '- Never repeat anything under ALREADY KNOWN or anything already said in the script so far.',
    '- Continue directly from the script so far. Your first line must not come from the speaker of its last line.',
    '- Never two "dialogue" lines in a row from the same speaker. Put another character\'s reply or an action between them.',
    '- The WORLD-STATE FACTS are hard locks. Obey every line of them.',
    'Never announce a beat, never narrate the scene title, never speak UI map waypoint labels aloud, and strictly obey the Knowledge Gate.',
    ...WRITER_CRAFT_RULES,
    '',
    compileSlidersPrompt(s, activeBannedWords, { turningPoint: tp }),
    `(The line counts above are for THIS chunk only. Spoken lines already in this scene: ${spokenSoFar}. The whole scene may never go above ${sceneCap}.)`,
    '',
    'PLAIN-TEXT OUTPUT FORMAT (one item per line, zero markdown fences, zero commentary):',
    '  (NO "ACTION:" lines, NO narrator lines, NO stage directions. Spoken dialogue lines only, plus the bracketed items below when the scene has that trigger.)',
    '  SPEAKER (mood): spoken dialogue (115 characters or fewer, contractions always, zero em dashes)',
    '  [TEXT_MESSAGE] SPEAKER: text message content (only when scene has a text message beat)',
    '  [CLOSEUP] painted close-up description (only when scene has a close-up trigger)',
    '  [FIGHT] encounter name (only when scene has a combat trigger)',
    `Allowed mood/pose tags (pick ONE or omit): ${ALL_MOOD_POSE_OPTIONS.filter((x) => x !== 'none').join(', ')}.`,
    'On screen, ALWAYS spell Tom\'s nickname "Tata" (no hyphen), never "Ta-Ta".',
    `Never use these words/phrases: ${[...new Set([...(activeBannedWords || []), ...DEPRECATED_TERMS, ...AI_COMEDY_CLICHES])].join(', ')}.`,
    '',
    `=== REFERENCE DOC: world-state-facts.md ===\n${ctx.worldFacts}\n=== END ===`,
    '',
    `=== REFERENCE DOC: comedy-bible.md (global rules) ===\n${ctx.comedyBible || '(not loaded)'}\n=== END ===`,
    '',
    '=== SPEAKER DOSSIERS (from canon-and-characters.md and comedy-bible.md) ===',
    ctx.dossiers || '(No required speakers set.)',
    '=== END DOSSIERS ===',
    '',
    '=== SCENE BACKGROUND (do not cover beats that belong to conversations not listed below) ===',
    ctx.facts,
    '=== END SCENE BACKGROUND ===',
    '',
    '=== APPROVED BLUEPRINT ===',
    blueprint,
    '=== END APPROVED BLUEPRINT ===',
    '',
    '=== SCRIPT SO FAR (this scene) ===',
    soFarText,
    '=== END SCRIPT SO FAR ===',
    '',
    'Output ONLY the script lines now.',
  ].join('\n');
  const draftText = await callGeminiText({ apiKey, modelId: genModelId, prompt, temperature: 0.75 });
  const lines = parsePlainDraftToLines(draftText);
  if (!lines.length) throw new Error('Model returned no parseable script lines.');
  return lines;
}

// STEP 3: a fresh-context audit. It sees the facts, the blueprint, the earlier text and the draft, and nothing from the Writer.
async function runFreshChecker({ apiKey, auditModelId, vaultDocs, chapters, chapter, scene }) {
  const ctx = buildQAContext({ vaultDocs, chapter, scene });
  const bp = scene.blueprintCheck?.triggers?.length
    ? scene.blueprintCheck.triggers.map((t, i, arr) => formatTrigger(t, i + 1, arr.length)).join('\n\n')
    : '(No blueprint was approved for this scene.)';
  const prompt = [
    'You are an adversarial continuity and logic auditor for the family comedy JRPG "The Adventures of Tom". You did NOT write this script and you owe it nothing. Assume it contains mistakes and find them. Be specific and unsentimental.',
    'Audit ONLY these seven things:',
    '1. Physical: any contradiction with the WORLD-STATE FACTS, the blueprint locations, or the EARLIER TEXT about where people live, who owns or looks after what, who is where, or what is physically possible (for example gear indoors, someone in two places, someone using something they do not have).',
    '2. Repeat: information that was already given, texted or established earlier in this scene or in the EARLIER TEXT and is explained again as if new.',
    '3. NonSequitur: a line that does not follow from the line before it, a reply that does not answer what was said, or a sudden jump of topic with no reason.',
    '4. Warmth: a line that is colder, more dismissive or more out of voice than the speaker and relationship allow per the dossiers and the facts. Teasing is fine only when it is buffered by care.',
    '5. Clump: two or more recruitable party-member joins in one conversation, or several new characters arriving at once.',
    `6. Cutscene: the draft reads like a movie cutscene instead of a video-game micro-scene (default 2 to 4 spoken lines, standard max ${LINE_CAP_STANDARD}): narration, stage directions, a long exposition speech, or a back-and-forth that runs as a cinematic set piece instead of a quick playable exchange. ALWAYS severity high.`,
    '7. Transit: the draft contains or leans on in-transit filler (airplane, flight attendant, airport transit, cab ride), or opens anywhere other than the playable map location. ALWAYS severity high.',
    'Do NOT report line length, em dashes, contractions, banned words, repeated speakers, mood tags, spelling of names, the exact spoken-line count, or whether a joke is funny. A separate linter handles the mechanical rules (including the line cap and narrator or action lines).',
    'For each problem give lineIndex (the L number, 1-based, in the DRAFT below), the speaker, a category (Physical, Repeat, NonSequitur, Warmth, Clump, Cutscene or Transit), a severity (high = breaks continuity or a world-state fact, or is a Cutscene or Transit problem; medium = clearly wrong, low = polish), what is wrong, and a concrete fix. Return an empty issues list only if there is truly nothing to fix.',
    '',
    `=== REFERENCE DOC: world-state-facts.md ===\n${ctx.worldFacts}\n=== END ===`,
    '',
    '=== SPEAKER DOSSIERS (from canon-and-characters.md and comedy-bible.md) ===',
    ctx.dossiers || '(No required speakers set.)',
    '=== END DOSSIERS ===',
    '',
    '=== SCENE ===',
    ctx.facts,
    '=== END SCENE ===',
    '',
    '=== APPROVED BLUEPRINT ===',
    bp,
    '=== END APPROVED BLUEPRINT ===',
    '',
    '=== EARLIER TEXT (what the player has already seen) ===',
    priorScenesText(chapters, chapter, scene),
    '=== END EARLIER TEXT ===',
    '',
    '=== DRAFT ===',
    numberedScript(scene.lines),
    '=== END DRAFT ===',
    '',
    'Return strict JSON only.',
  ].join('\n');
  const r = await callGeminiJSON({ apiKey, modelId: auditModelId, prompt, schema: CHECKER_SCHEMA, temperature: 0.2 });
  return (r.issues || []).map((i) => ({
    ...i,
    lineIndex: Number(i.lineIndex) || 0,
    severity: i.category === 'Cutscene' || i.category === 'Transit' ? 'high' : i.severity,
  }));
}

// The saved QA record for a scene. Only the Linter and a high-severity Checker finding can fail a scene.
function buildCheckerQA(linter, issues, retries = 0) {
  return {
    passed: linter.length === 0 && !issues.some((i) => i.severity === 'high'),
    score: null,
    mode: 'checker',
    retries,
    notes: [
      ...linter.map((e) => `L${e.lineIndex + 1} (${e.speaker || 'n/a'}) [${e.code}]: ${e.message}`),
      ...issues.map((i) => `L${i.lineIndex} (${i.speaker}) ${i.category} [${i.severity}]: ${i.problem}`),
    ],
    issues,
    at: new Date().toISOString(),
  };
}

// Surgical rewrite prompt. Passing lines are kept word for word; only flagged lines (and neighbours needed for logic) change.
function buildRewritePrompt({ ctx, activeBannedWords, ev }) {
  const { comedyBible, dossiers, facts, worldFacts, epNote } = ctx;
  const linterList = ev.linter.length
    ? ev.linter.map((e) => `- L${e.lineIndex + 1} (${e.speaker}) [${e.code}]: ${e.message}`).join('\n')
    : '(none)';
  const issueList = ev.issues.length
    ? ev.issues.map((i) => `- L${i.lineIndex} (${i.speaker}) [${i.category}]: ${i.problem} FIX: ${i.fix}`).join('\n')
    : '(none)';
  const flagged = [...new Set([...ev.linter.map((e) => e.lineIndex + 1), ...ev.issues.map((i) => i.lineIndex)])]
    .filter((n) => n > 0)
    .sort((a, b) => a - b);
  return [
    ...(epNote && epNote.trim() ? [epNoteLine(epNote), ''] : []),
    'You are the head writer of "The Adventures of Tom". Your draft failed its checks. Fix it SURGICALLY.',
    `FLAGGED LINES: ${flagged.length ? flagged.map((n) => `L${n}`).join(', ') : '(none by number; fix the issues listed below)'}.`,
    '- PRESERVE every UNFLAGGED line exactly as written (same words, speaker, type and mood). Do not polish, reorder or reword lines that were not flagged.',
    '- Rewrite ONLY the flagged lines, plus any adjacent lines that must change so the logic and the flow still make sense (for example a reply that no longer follows). You may split, add or delete a line only when a flagged line\'s fix requires it.',
    '- You MUST rewrite EVERY flagged line (every L number listed under FLAGGED LINES, from the linter or the Checker). Returning the same text for a flagged line is a failure. Each Checker "FIX" is a direction, not final wording: write fresh, funnier dialogue that solves the problem.',
    '- Fix the cause, not the symptom: a flat joke needs a better joke, not a synonym.',
    '- A LINE_CAP, LINE_CAP_HARD, NARRATOR_BAN or ACTION_BAN error is fixed by DELETING or merging lines (move the beat into a spoken line), never by rewording. Cut the scene to the cap even if that drops a flagged line.',
    ...WRITER_CRAFT_RULES,
    '',
    `=== REFERENCE DOC: comedy-bible.md ===\n${comedyBible || '(not loaded)'}\n=== END ===`,
    '',
    '=== SPEAKER DOSSIERS ===',
    dossiers || '(none)',
    '=== END DOSSIERS ===',
    '',
    `=== REFERENCE DOC: world-state-facts.md (hard locks, obey every line) ===\n${worldFacts || '(not loaded)'}\n=== END ===`,
    '',
    '=== SCENE ===',
    facts,
    '=== END SCENE ===',
    '',
    HARD_FORMAT_RULES(activeBannedWords),
    '',
    '=== CURRENT DRAFT ===',
    numberedScript(ev.lines),
    '=== END CURRENT DRAFT ===',
    '',
    `=== LINTER ERRORS (must all be fixed) ===\n${linterList}\n=== END ===`,
    '',
    `=== CHECKER FINDINGS ===\n${issueList}\n=== END ===`,
    '',
    'Return the full scene (kept lines plus fixed lines, in order) as JSON matching the schema.',
  ].join('\n');
}

// "Fix Linter / Saved Issues": 1 single surgical call + $0 deterministic linter (no hidden checker loop).
async function runFixPass({ apiKey, genModelId, vaultDocs, chapter, scene, activeBannedWords, setStatus }) {
  const prevQa = scene.qa || {};
  const ctx = buildQAContext({ vaultDocs, chapter, scene });
  const before = {
    lines: scene.lines,
    linter: lintSceneIn(chapter, scene, scene.lines, activeBannedWords),
    issues: prevQa.issues || [],
  };
  if (before.linter.length === 0 && before.issues.length === 0) {
    throw new Error('Zero linter errors or saved issues to fix.');
  }
  setStatus(`Fixing flagged issues in 1 pass (${genModelId})...`);
  const prompt = buildRewritePrompt({ ctx, activeBannedWords, ev: before });
  const res = await callGeminiJSON({ apiKey, modelId: genModelId, prompt, schema: SCENE_GEN_SCHEMA, temperature: 0.6 });
  const newLines = toLineObjects(res.lines);
  if (!newLines.length) throw new Error('The rewrite returned no lines.');
  const afterLinter = lintSceneIn(chapter, scene, newLines, activeBannedWords);
  const retries = (prevQa.retries || 0) + 1;
  const qa = {
    passed: afterLinter.length === 0,
    score: null,
    mode: 'lean-linter',
    retries,
    notes: afterLinter.map((e) => `L${e.lineIndex + 1} (${e.speaker || 'n/a'}) [${e.code}]: ${e.message}`),
    issues: [],
    at: new Date().toISOString(),
  };
  return { lines: newLines, qa, kept: false };
}

// Zero-cost deterministic JS parser for plain-text screenplay drafts (replaces the extra LLM JSON-formatter API call).
function parsePlainDraftToLines(draftText) {
  const cleaned = String(draftText || '')
    .replace(/^```[a-z]*\s*/i, '')
    .replace(/\s*```$/i, '')
    .trim();
  const rawRows = cleaned
    .split(/\r?\n/)
    .map((r) => r.replace(/^\s*[-*]\s+/, '').replace(/^\*\*|\*\*$/g, '').trim())
    .filter(Boolean);

  const out = [];
  for (const row of rawRows) {
    const body = row.replace(/^L\d+\+?:\s*/i, '').trim();
    if (!body || /^===/.test(body) || /^#{1,4}\s/.test(body)) continue;

    // Bracketed or prefixed non-dialogue items: ACTION:, [ACTION], [FIGHT], [TEXT_MESSAGE], [CLOSEUP]
    const actionPrefix = body.match(/^(?:ACTION|\[ACTION\])\s*:?\s*(.+)$/i);
    if (actionPrefix) {
      const actText = actionPrefix[1].trim();
      const naraLead = actText.match(/^Nara\b/i) ? 'Nara' : 'Narrator';
      out.push({
        id: uid('line'),
        type: 'action',
        speaker: naraLead,
        mood: 'none',
        text: actText,
        locked: false,
        flags: [],
        customNote: '',
      });
      continue;
    }

    const specialPrefix = body.match(
      /^(?:\[(TEXT_MESSAGE|TEXT|CLOSEUP|CLOSE-UP|FIGHT)\]|(TEXT_MESSAGE|CLOSEUP|CLOSE-UP|FIGHT))\s*:?\s*(.+)$/i
    );
    if (specialPrefix) {
      const rawTag = (specialPrefix[1] || specialPrefix[2] || 'ACTION').toUpperCase();
      const typeMap = {
        TEXT_MESSAGE: 'text_message',
        TEXT: 'text_message',
        CLOSEUP: 'closeup',
        'CLOSE-UP': 'closeup',
        FIGHT: 'fight',
      };
      const rest = specialPrefix[3].trim();
      const spMatch = rest.match(/^([A-Za-z0-9 .'-]{1,24}):\s*(.+)$/);
      out.push({
        id: uid('line'),
        type: typeMap[rawTag] || 'action',
        speaker: spMatch ? spMatch[1].trim() : '',
        mood: 'none',
        text: spMatch ? spMatch[2].trim().replace(/^["“]|["”]$/g, '') : rest,
        locked: false,
        flags: [],
        customNote: '',
      });
      continue;
    }

    // Standard dialogue: SPEAKER (mood): text  OR  SPEAKER [Text]: text
    const textMsgInline = body.match(/^([A-Za-z0-9 .'-]{1,28})\s*\[Text(?:\s*Message)?\]\s*:\s*(.+)$/i);
    if (textMsgInline) {
      out.push({
        id: uid('line'),
        type: 'text_message',
        speaker: textMsgInline[1].trim(),
        mood: 'none',
        text: textMsgInline[2].trim().replace(/^["“]|["”]$/g, ''),
        locked: false,
        flags: [],
        customNote: '',
      });
      continue;
    }

    const dlgMatch = body.match(/^([A-Za-z0-9 .'-]{1,28})(?:\s*\(([^)]+)\))?\s*:\s*(.+)$/);
    if (dlgMatch) {
      const rawSp = dlgMatch[1].trim();
      const moodRaw = (dlgMatch[2] || 'none').trim().toLowerCase();
      const cleanTxt = dlgMatch[3]
        .trim()
        .replace(/^["“]|["”]$/g, '')
        .replace(/\bTA-TA\b/g, 'TATA')
        .replace(/\bTa-Ta\b/gi, 'Tata');
      const isNara = rawSp.toLowerCase() === 'nara';
      const normalizedSpeaker =
        QUICK_CAST.find((c) => c.toLowerCase() === rawSp.toLowerCase()) ||
        (rawSp === rawSp.toUpperCase() && rawSp.length > 2
          ? rawSp.charAt(0).toUpperCase() + rawSp.slice(1).toLowerCase()
          : rawSp);
      out.push({
        id: uid('line'),
        type: isNara ? 'action' : 'dialogue',
        speaker: normalizedSpeaker,
        mood: isNara || NO_MOOD_SPEAKERS.includes(normalizedSpeaker.toLowerCase())
          ? 'none'
          : ALL_MOOD_POSE_OPTIONS.includes(moodRaw)
          ? moodRaw
          : 'none',
        text: cleanTxt,
        locked: false,
        flags: [],
        customNote: '',
      });
      continue;
    }

    // Bracketed stage direction line [Tom steps outside...]
    const bracketAction = body.match(/^\[(.+)\]$/);
    out.push({
      id: uid('line'),
      type: 'action',
      speaker: 'Narrator',
      mood: 'none',
      text: bracketAction ? bracketAction[1].trim() : body,
      locked: false,
      flags: [],
      customNote: '',
    });
  }
  return out;
}

// STEP 2 driver: drafts the next 3 to 4 undrafted conversations of the approved blueprint and returns the new scene state.
async function draftNextChunk({ apiKey, genModelId, vaultDocs, chapters, chapter, scene, size, activeBannedWords, setStatus, epNote = '' }) {
  const bp = scene.blueprintCheck;
  if (!bp || !bp.approved || !bp.triggers?.length) {
    throw new Error('Approve the World-State Check first (left panel, Scene Blueprint tab).');
  }
  const pending = bp.triggers.filter((t) => !t.drafted);
  if (pending.length === 0) throw new Error('Every conversation of this scene is already drafted. Run the Checker.');
  const batch = pending.slice(0, size === 4 ? 4 : 3);
  setStatus(`Drafting ${batch.length} of ${pending.length} remaining conversation${pending.length === 1 ? '' : 's'} on ${genModelId}...`);
  const added = await runChunkDraft({ apiKey, genModelId, vaultDocs, chapters, chapter, scene, triggers: batch, activeBannedWords, epNote });
  const lines = [...scene.lines, ...added];
  const done = new Set(batch.map((t) => t.id));
  const linter = lintSceneIn(chapter, scene, lines, activeBannedWords);
  return {
    lines,
    blueprintCheck: { ...bp, triggers: bp.triggers.map((t) => (done.has(t.id) ? { ...t, drafted: true } : t)) },
    remaining: pending.length - batch.length,
    drafted: batch.length,
    qa: {
      passed: linter.length === 0,
      score: null,
      mode: 'lean-linter',
      retries: 0,
      notes: linter.map((e) => `L${e.lineIndex + 1} (${e.speaker || 'n/a'}) [${e.code}]: ${e.message}`),
      issues: [],
      at: new Date().toISOString(),
    },
  };
}

function formatWorkshopScene(scene) {
  const header = `W ${scene.sceneId || 'scene'} ${scene.lines.length}`;
  const body = scene.lines.map((line, idx) => {
    const n = idx + 1;
    const sp = (line.speaker || '').trim();
    const moodPart = line.mood && line.mood !== 'none' ? ` (${line.mood})` : '';
    if (line.type === 'dialogue') {
      return `L${n}: ${sp || 'SPEAKER'}${moodPart}: ${line.text}`;
    }
    const tag = line.type.toUpperCase();
    return `L${n}: [${tag}]${sp ? ` ${sp}:` : ''} ${line.text}`;
  });
  return [header, ...body].join('\n');
}

function formatMarkdownScene(scene) {
  const lines = [
    `### ${scene.title} (\`${scene.sceneId}\`)`,
    scene.location || scene.mapId
      ? `*Location: ${scene.location || 'TBD'}${scene.mapId ? ` · Map: \`${scene.mapId}\`` : ''}*`
      : null,
    '',
    ...scene.lines.map((line, idx) => {
      const n = idx + 1;
      const sp = (line.speaker || '').trim();
      const moodStr = line.mood && line.mood !== 'none' ? ` *(${line.mood})*` : '';
      if (line.type === 'dialogue') {
        return `**L${n}. ${sp || 'SPEAKER'}**${moodStr}: ${line.text}`;
      }
      if (line.type === 'action') {
        return `*L${n}. [ACTION]* ${sp ? `${sp} – ` : ''}${line.text}`;
      }
      if (line.type === 'text_message') {
        return `> **L${n}. [TEXT MESSAGE · ${sp || 'PHONE'}]:** ${line.text}`;
      }
      if (line.type === 'closeup') {
        return `**L${n}. [CLOSE-UP]:** ${line.text}`;
      }
      return `**L${n}. [FIGHT]:** ${line.text}`;
    }),
  ].filter((x) => x !== null);
  return lines.join('\n');
}

// ============================================================================
// SUB-COMPONENTS
// ============================================================================

function SimpleMarkdownPreview({ content }) {
  if (!content || !content.trim()) {
    return (
      <div className="flex flex-col items-center justify-center h-64 text-slate-500 text-sm">
        <FileText className="w-8 h-8 mb-2 opacity-40" />
        <p>This document slot is empty.</p>
        <p className="text-xs text-slate-600 mt-1">
          Upload a .md/.txt file or switch to Live Edit to paste content.
        </p>
      </div>
    );
  }

  const lines = content.split('\n');
  return (
    <div className="space-y-1.5 text-sm text-slate-300 leading-relaxed">
      {lines.map((line, i) => {
        if (line.startsWith('### ')) {
          return (
            <h4 key={i} className="text-base font-semibold text-indigo-300 pt-3 pb-0.5">
              {line.slice(4)}
            </h4>
          );
        }
        if (line.startsWith('## ')) {
          return (
            <h3 key={i} className="text-lg font-bold text-slate-100 pt-4 pb-1 border-b border-slate-800">
              {line.slice(3)}
            </h3>
          );
        }
        if (line.startsWith('# ')) {
          return (
            <h2 key={i} className="text-xl font-bold text-white pt-2 pb-1">
              {line.slice(2)}
            </h2>
          );
        }
        if (/^\s*[-*]\s+/.test(line)) {
          return (
            <div key={i} className="flex gap-2 pl-3">
              <span className="text-indigo-400 select-none">•</span>
              <span>{line.replace(/^\s*[-*]\s+/, '')}</span>
            </div>
          );
        }
        if (line.trim() === '') return <div key={i} className="h-2" />;
        return (
          <p key={i} className="whitespace-pre-wrap">
            {line}
          </p>
        );
      })}
    </div>
  );
}

function StatusBadge({ status }) {
  const s = (status || '').toUpperCase();
  if (s === 'PASS') {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-500/15 text-emerald-300 border border-emerald-500/30">
        <CheckCircle2 className="w-3.5 h-3.5" /> PASS
      </span>
    );
  }
  if (s === 'WARN') {
    return (
      <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-500/15 text-amber-300 border border-amber-500/30">
        <AlertTriangle className="w-3.5 h-3.5" /> WARN
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-rose-500/15 text-rose-300 border border-rose-500/30">
      <AlertCircle className="w-3.5 h-3.5" /> FAIL
    </span>
  );
}

// ============================================================================
// MAIN APPLICATION
// ============================================================================

export default function App() {
  const [state, setState] = useState(loadStateSafe);
  const [activeTab, setActiveTab] = useState('studio'); // vault | studio | checkers | export
  const [selectedDocId, setSelectedDocId] = useState('canon-and-characters.md');
  const [docViewMode, setDocViewMode] = useState('preview'); // preview | edit
  const [showNewDocInput, setShowNewDocInput] = useState(false);
  const [newDocName, setNewDocName] = useState('');

  // Streamlined Scene Studio UI state
  const [leftPaneTab, setLeftPaneTab] = useState('blueprint'); // blueprint | tone
  const [speakerInput, setSpeakerInput] = useState('');
  const [expandedFlagLineIds, setExpandedFlagLineIds] = useState({});
  const [highlightedLineIdx, setHighlightedLineIdx] = useState(null);
  const [epNote, setEpNote] = useState('');
  const [readMode, setReadMode] = useState(false);
  const [readScope, setReadScope] = useState('scene'); // scene | chapter
  const [readQaOpen, setReadQaOpen] = useState({});
  const [dismissSetupGuide, setDismissSetupGuide] = useState(false);

  // Modals
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [showApiKey, setShowApiKey] = useState(false);
  const [newBannedWord, setNewBannedWord] = useState('');
  const [testConnState, setTestConnState] = useState({ status: 'idle', message: '' });
  const [pasteModalOpen, setPasteModalOpen] = useState(false);
  const [pasteText, setPasteText] = useState('');
  const [confirmModal, setConfirmModal] = useState(null);

  // Loading & Feedback
  const [loadingStatus, setLoadingStatus] = useState('');
  const stateRef = useRef(state);
  stateRef.current = state;
  const [chapterRun, setChapterRun] = useState(null); // { running, chapterLabel, total, passed, failed:[{id,note}], stopped, aborted }
  const chapterStopRef = useRef(false);
  const [chunkSize, setChunkSize] = useState(3); // conversations drafted per Writer call: 3 or 4
  const [errorBanner, setErrorBanner] = useState('');
  const [toast, setToast] = useState('');

  // Export tab state
  const [exportScope, setExportScope] = useState('chapter'); // scene | chapter | all
  const [exportFormat, setExportFormat] = useState('workshop'); // workshop | markdown | json
  const [copiedKey, setCopiedKey] = useState('');

  const vaultFileInputRef = useRef(null);
  const projectImportRef = useRef(null);

  useEffect(() => {
    saveStateSafe(state);
  }, [state]);

  // Auto-load the seven hosted reference docs on startup (merge keeps every local edit and upload).
  useEffect(() => {
    let cancelled = false;
    fetchHostedDocs().then(({ docs, failed }) => {
      if (cancelled) return;
      if (Object.keys(docs).length > 0) {
        setState((prev) => ({ ...prev, vaultDocs: mergeHostedDefaults(prev.vaultDocs, docs) }));
      }
      if (failed.length > 0) {
        setErrorBanner(`Could not load hosted reference file(s): ${failed.join(', ')}. Upload them in Tab 1 if needed.`);
      }
    });
    return () => {
      cancelled = true;
    };
  }, []);

  const handleSyncHostedDefaults = () => {
    setConfirmModal({
      title: 'Sync Hosted Defaults?',
      message:
        'This re-fetches the seven core reference docs from the website and replaces your current text in those seven slots (edits and uploads included). Docs you added yourself are not touched.',
      confirmLabel: 'Sync Hosted Defaults',
      onConfirm: async () => {
        setConfirmModal(null);
        setErrorBanner('');
        setLoadingStatus('Fetching hosted reference docs...');
        try {
          const { docs, failed } = await fetchHostedDocs();
          if (failed.length === CORE_VAULT_DOCS.length) {
            throw new Error('Could not reach the hosted reference files. Nothing was changed.');
          }
          setState((prev) => ({ ...prev, vaultDocs: resetCoreToHosted(prev.vaultDocs, docs) }));
          const okCount = CORE_VAULT_DOCS.length - failed.length;
          showToast(
            failed.length
              ? `Synced ${okCount} of ${CORE_VAULT_DOCS.length}; failed: ${failed.join(', ')}.`
              : `Synced all ${CORE_VAULT_DOCS.length} hosted docs.`
          );
        } catch (err) {
          setErrorBanner(err.message || 'Sync failed.');
        } finally {
          setLoadingStatus('');
        }
      },
    });
  };

  const showToast = (msg) => {
    setToast(msg);
    window.clearTimeout(window.__aotToastTimer);
    window.__aotToastTimer = window.setTimeout(() => setToast(''), 3200);
  };

  // Derived active chapter & scene
  const activeChapter = useMemo(() => {
    return state.chapters.find((c) => c.id === state.activeChapterId) || state.chapters[0];
  }, [state.chapters, state.activeChapterId]);

  const activeScene = useMemo(() => {
    if (!activeChapter || activeChapter.scenes.length === 0) return null;
    return (
      activeChapter.scenes.find((s) => s.id === state.activeSceneId) ||
      activeChapter.scenes[0]
    );
  }, [activeChapter, state.activeSceneId]);

  const selectedDoc = useMemo(() => {
    return state.vaultDocs.find((d) => d.id === selectedDocId) || state.vaultDocs[0];
  }, [state.vaultDocs, selectedDocId]);

  const vaultStats = useMemo(() => {
    const loaded = state.vaultDocs.filter((d) => d.content.trim().length > 0);
    const injected = loaded.filter((d) => d.inject);
    const totalTokens = injected.reduce((acc, d) => acc + approxTokens(d.content), 0);
    return {
      total: state.vaultDocs.length,
      loadedCount: loaded.length,
      injectedCount: injected.length,
      totalTokens,
    };
  }, [state.vaultDocs]);

  const activeBannedWords = useMemo(() => {
    const disabled = activeChapter?.disabledBannedWords || [];
    return (state.settings.bannedWords || []).filter((w) => !disabled.includes(w));
  }, [state.settings.bannedWords, activeChapter]);

  const genModelId = getActiveModelId(
    state.settings.genModelPreset,
    state.settings.genCustomModel
  );
  const auditModelId = getActiveModelId(
    state.settings.auditModelPreset,
    state.settings.auditCustomModel
  );

  // ==========================================================================
  // STATE UPDATERS
  // ==========================================================================

  const updateChapter = (chapterId, updater) => {
    setState((prev) => ({
      ...prev,
      chapters: prev.chapters.map((ch) =>
        ch.id === chapterId
          ? typeof updater === 'function'
            ? updater(ch)
            : { ...ch, ...updater }
          : ch
      ),
    }));
  };

  const updateActiveScene = (updater) => {
    if (!activeChapter || !activeScene) return;
    updateChapter(activeChapter.id, (ch) => ({
      ...ch,
      scenes: ch.scenes.map((sc) =>
        sc.id === activeScene.id
          ? typeof updater === 'function'
            ? updater(sc)
            : { ...sc, ...updater }
          : sc
      ),
    }));
  };

  const updateLine = (lineId, patch) => {
    updateActiveScene((sc) => ({
      ...sc,
      lines: sc.lines.map((l) => (l.id === lineId ? { ...l, ...patch } : l)),
    }));
  };

  // ==========================================================================
  // PROJECT IMPORT / EXPORT
  // ==========================================================================

  const handleExportProjectJSON = () => {
    const safeExport = {
      ...state,
      settings: { ...state.settings, apiKey: '' },
      exportedAt: new Date().toISOString(),
    };
    downloadFile(
      `aot-script-studio-${new Date().toISOString().slice(0, 10)}.json`,
      JSON.stringify(safeExport, null, 2),
      'application/json'
    );
    showToast('Project JSON exported (API key excluded).');
  };

  const handleImportProjectJSON = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(String(reader.result || ''));
        if (!Array.isArray(parsed.chapters) || !Array.isArray(parsed.vaultDocs)) {
          throw new Error('Invalid AoT Script Studio project file.');
        }
        setState((prev) => ({
          ...createInitialState(),
          ...parsed,
          chapters: normalizeChaptersOnLoad(parsed.chapters),
          settings: {
            ...createInitialState().settings,
            ...migrateModelSettings(parsed.settings),
            apiKey: parsed.settings?.apiKey || prev.settings.apiKey,
          },
        }));
        setErrorBanner('');
        showToast(`Imported "${file.name}".`);
      } catch (err) {
        setErrorBanner(`Import failed: ${err.message}`);
      }
    };
    reader.readAsText(file);
    e.target.value = '';
  };

  // ==========================================================================
  // VAULT HANDLERS
  // ==========================================================================

  const handleVaultUpload = async (e) => {
    const files = Array.from(e.target.files || []);
    if (files.length === 0) return;

    const readResults = await Promise.all(
      files.map(
        (file) =>
          new Promise((resolve) => {
            const r = new FileReader();
            r.onload = () => resolve({ name: file.name, text: String(r.result || '') });
            r.onerror = () => resolve({ name: file.name, text: '' });
            r.readAsText(file);
          })
      )
    );

    let lastDocId = selectedDocId;
    setState((prev) => {
      const nextDocs = [...prev.vaultDocs];
      for (const item of readResults) {
        const idx = nextDocs.findIndex(
          (d) => d.name.toLowerCase() === item.name.toLowerCase()
        );
        if (idx >= 0) {
          nextDocs[idx] = {
            ...nextDocs[idx],
            content: item.text,
            uploadedContent: item.text,
            inject: true,
          };
          lastDocId = nextDocs[idx].id;
        } else {
          const newId = uid('doc');
          nextDocs.push({
            id: newId,
            name: item.name,
            core: false,
            content: item.text,
            uploadedContent: item.text,
            inject: true,
          });
          lastDocId = newId;
        }
      }
      return { ...prev, vaultDocs: nextDocs };
    });

    setSelectedDocId(lastDocId);
    showToast(`Loaded ${readResults.length} file(s) into Reference Vault.`);
    e.target.value = '';
  };

  const handleAddNewDoc = () => {
    const trimmed = newDocName.trim();
    if (!trimmed) return;
    const finalName = /\.(md|txt)$/i.test(trimmed) ? trimmed : `${trimmed}.md`;
    const newId = uid('doc');
    setState((prev) => ({
      ...prev,
      vaultDocs: [
        ...prev.vaultDocs,
        {
          id: newId,
          name: finalName,
          core: false,
          content: '',
          uploadedContent: '',
          inject: true,
        },
      ],
    }));
    setSelectedDocId(newId);
    setDocViewMode('edit');
    setNewDocName('');
    setShowNewDocInput(false);
    showToast(`Created "${finalName}".`);
  };

  // ==========================================================================
  // SCENE MANAGEMENT & PASTE IMPORT
  // ==========================================================================

  const handleSelectChapter = (chapterId) => {
    const ch = state.chapters.find((c) => c.id === chapterId);
    if (!ch) return;
    setState((prev) => ({
      ...prev,
      activeChapterId: chapterId,
      activeSceneId: ch.scenes[0]?.id || '',
    }));
    setHighlightedLineIdx(null);
  };

  const handleAddScene = () => {
    const newSc = createEmptyScene(activeChapter.number, activeChapter.scenes.length + 1);
    updateChapter(activeChapter.id, (ch) => ({
      ...ch,
      scenes: [...ch.scenes, newSc],
    }));
    setState((prev) => ({ ...prev, activeSceneId: newSc.id }));
    showToast(`Added ${newSc.sceneId}.`);
  };

  const handleDuplicateScene = () => {
    if (!activeScene) return;
    const copy = {
      ...JSON.parse(JSON.stringify(activeScene)),
      id: uid('scene'),
      sceneId: `${activeScene.sceneId}_copy`,
      title: `${activeScene.title} (Copy)`,
      lines: activeScene.lines.map((l) => ({ ...l, id: uid('line') })),
    };
    updateChapter(activeChapter.id, (ch) => ({
      ...ch,
      scenes: [...ch.scenes, copy],
    }));
    setState((prev) => ({ ...prev, activeSceneId: copy.id }));
    showToast(`Duplicated as ${copy.sceneId}.`);
  };

  const handleReorderScene = (sceneId, direction) => {
    updateChapter(activeChapter.id, (ch) => {
      const idx = ch.scenes.findIndex((s) => s.id === sceneId);
      if (idx < 0) return ch;
      const target = idx + direction;
      if (target < 0 || target >= ch.scenes.length) return ch;
      const next = [...ch.scenes];
      const [moved] = next.splice(idx, 1);
      next.splice(target, 0, moved);
      return { ...ch, scenes: next };
    });
  };

  const handleDeleteScene = (sceneId) => {
    const target = activeChapter.scenes.find((s) => s.id === sceneId);
    setConfirmModal({
      title: 'Delete Scene?',
      message: `Remove "${target?.title || sceneId}" (${target?.lines.length || 0} lines)?`,
      confirmLabel: 'Delete Scene',
      onConfirm: () => {
        const remaining = activeChapter.scenes.filter((s) => s.id !== sceneId);
        updateChapter(activeChapter.id, (ch) => ({ ...ch, scenes: remaining }));
        if (state.activeSceneId === sceneId) {
          setState((prev) => ({ ...prev, activeSceneId: remaining[0]?.id || '' }));
        }
        setConfirmModal(null);
        showToast('Scene deleted.');
      },
    });
  };

  const handleImportPastedScript = () => {
    if (!pasteText.trim()) return;
    const { sceneId, lines } = parseWorkshopText(pasteText);
    if (lines.length === 0) {
      showToast('Could not find any lines to import.');
      return;
    }

    const speakers = Array.from(
      new Set(lines.map((l) => l.speaker.trim()).filter(Boolean))
    );

    if (activeScene && activeScene.lines.length === 0) {
      updateActiveScene((sc) => ({
        ...sc,
        sceneId: sceneId || sc.sceneId,
        requiredSpeakers: sc.requiredSpeakers.length ? sc.requiredSpeakers : speakers,
        lines,
      }));
      showToast(`Imported ${lines.length} lines into ${sceneId || activeScene.sceneId}.`);
    } else {
      const newSc = createEmptyScene(activeChapter.number, activeChapter.scenes.length + 1, {
        sceneId: sceneId || undefined,
        title: sceneId ? `Imported ${sceneId}` : `Imported Scene ${activeChapter.scenes.length + 1}`,
        requiredSpeakers: speakers,
        lines,
      });
      updateChapter(activeChapter.id, (ch) => ({
        ...ch,
        scenes: [...ch.scenes, newSc],
      }));
      setState((prev) => ({ ...prev, activeSceneId: newSc.id }));
      showToast(`Created scene ${newSc.sceneId} with ${lines.length} lines.`);
    }

    setPasteText('');
    setPasteModalOpen(false);
  };

  const handleAutoPullKnowledgeGate = () => {
    if (!activeChapter || !activeScene) return;
    const idx = activeChapter.scenes.findIndex((s) => s.id === activeScene.id);
    if (idx <= 0) {
      showToast('This is the first scene in the chapter.');
      return;
    }
    const priorScenes = activeChapter.scenes.slice(0, idx);
    const summaryParts = priorScenes.map((sc) => {
      const beats = (sc.mandatoryBeats || []).filter((b) => b.trim()).join('; ');
      return `[${sc.sceneId} – ${sc.title}]${beats ? ` Beats: ${beats}.` : ''}${
        sc.physicalSegue ? ` Segue: ${sc.physicalSegue}` : ''
      }`;
    });
    updateActiveScene({ knowledgeGate: summaryParts.join('\n') });
    showToast(`Pulled facts from ${priorScenes.length} prior scene(s).`);
  };

  // ==========================================================================
  // AI: AUTO-FILL CHAPTER FROM STORY THREAD
  // ==========================================================================

  const handleAutoFillChapterFromVault = async () => {
    if (!activeChapter) return;
    if (vaultStats.injectedCount === 0) {
      setErrorBanner(
        'Your Reference Vault is empty. Upload story-thread.md (and your canon/map specs) in Tab 1 first.'
      );
      return;
    }

    const executeFill = async () => {
      setConfirmModal(null);
      setErrorBanner('');
      setLoadingStatus(`Reading Reference Vault to build ${activeChapter.label} scenes...`);
      try {
        const vaultText = compileVaultPrompt(state.vaultDocs);
        const prompt = [
          `You are the Showrunner for "The Adventures of Tom".`,
          `Read the Reference Vault documents below (especially story-thread.md, workshop-and-map-spec.md, and canon-and-characters.md) and extract the EXACT canonical scene breakdown for ${activeChapter.label}.`,
          'STRICT RULES:',
          `- Extract ONLY what belongs to ${activeChapter.label} in the loaded Reference Vault. Do NOT invent scenes, locations, or plot beats that contradict story-thread.md.`,
          '- Use exact map IDs and scene ID conventions from workshop-and-map-spec.md (e.g. ch1_s1, ch1_s2...).',
          '- SKIP every in-transit scene: airplane, flight-attendant, airport-transit and cab-ride filler are NEVER output as scenes. This overrides "exact breakdown" above. The first scene starts directly at the playable map location where the player has control, and any emotional beat from a skipped transit scene is folded into the mandatoryBeats of the next active gameplay scene.',
          '- Every scene is a video-game micro-scene (2 to 4 spoken lines, spoken dialogue only): keep mandatoryBeats to story facts a short exchange can carry, and never describe cutscenes or narrator moments.',
          '- For each scene, populate accurate comicPremise (1-sentence concrete comic situation for that scene), requiredSpeakers, mandatoryBeats (story facts only, never UI Goal toast labels), knowledgeGate (what characters know entering that scene), physicalSegue to the next scene, and any combat/text/closeup triggers.',
          '',
          vaultText,
        ].join('\n');

        const data = await callGeminiJSON({
          apiKey: state.settings.apiKey,
          modelId: genModelId,
          prompt,
          schema: CHAPTER_EXTRACT_SCHEMA,
          temperature: 0.2,
        });

        const allScenes = data.scenes || [];
        const keptScenes = allScenes.filter((sc) => !isTransitScene(sc));
        const skippedTransit = allScenes.length - keptScenes.length;
        const builtScenes = keptScenes.map((sc, i) =>
          createEmptyScene(activeChapter.number, i + 1, {
            sceneId: sc.sceneId,
            title: sc.title,
            mapId: sc.mapId,
            location: sc.location,
            comicPremise: sc.comicPremise || '',
            requiredSpeakers: sc.requiredSpeakers || [],
            mandatoryBeats: sc.mandatoryBeats?.length ? sc.mandatoryBeats : [''],
            knowledgeGate: sc.knowledgeGate || '',
            physicalSegue: sc.physicalSegue || '',
            triggers: {
              combatEncounter: sc.combatEncounter || '',
              textMessageBeat: sc.textMessageBeat || '',
              closeupScreen: sc.closeupScreen || '',
            },
          })
        );

        if (builtScenes.length === 0) {
          throw new Error(`No scenes found for ${activeChapter.label} in the loaded Reference Vault.`);
        }

        updateChapter(activeChapter.id, {
          title: data.chapterTitle || activeChapter.title,
          purpose: data.chapterPurpose || activeChapter.purpose,
          scenes: builtScenes,
        });
        setState((prev) => ({ ...prev, activeSceneId: builtScenes[0].id }));
        showToast(
          `Loaded ${builtScenes.length} canonical scenes for ${activeChapter.label}.${skippedTransit ? ` Skipped ${skippedTransit} in-transit scene${skippedTransit === 1 ? '' : 's'}.` : ''}`
        );
      } catch (err) {
        setErrorBanner(err.message || 'Auto-fill failed.');
      } finally {
        setLoadingStatus('');
      }
    };

    if (activeChapter.scenes.length > 0) {
      setConfirmModal({
        title: `Replace ${activeChapter.label} Scenes?`,
        message: `Auto-filling from your Story Thread will replace the ${activeChapter.scenes.length} scene(s) currently in ${activeChapter.label}.`,
        confirmLabel: 'Auto-Fill Chapter',
        onConfirm: executeFill,
      });
    } else {
      executeFill();
    }
  };

  // ==========================================================================
  // API TEST CONNECTION
  // ==========================================================================

  const handleTestConnection = async () => {
    setTestConnState({ status: 'loading', message: 'Testing connection...' });
    const t0 = Date.now();
    try {
      await callGeminiJSON({
        apiKey: state.settings.apiKey,
        modelId: genModelId,
        prompt: 'Return JSON {"ok": true, "message": "connected"}',
        schema: {
          type: 'OBJECT',
          properties: { ok: { type: 'BOOLEAN' }, message: { type: 'STRING' } },
          required: ['ok'],
        },
        temperature: 0,
      });
      const ms = Date.now() - t0;
      setTestConnState({ status: 'success', message: `Connected to ${genModelId} (${ms}ms).` });
    } catch (err) {
      setTestConnState({ status: 'error', message: err.message || 'Connection failed.' });
    }
  };

  // ==========================================================================
  // AI SCENE GENERATION & SURGICAL REGENERATION
  // ==========================================================================

  const pushSceneSnapshot = (scene, label) => {
    const snap = {
      id: uid('snap'),
      timestamp: new Date().toLocaleTimeString([], {
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit',
      }),
      label,
      lines: JSON.parse(JSON.stringify(scene.lines)),
    };
    return [snap, ...(scene.history || [])].slice(0, 15);
  };

  // STEP 1: world-state check (Blueprint). Zero dialogue. The user reviews and approves it before the Writer can run.
  const handleBuildBlueprintCheck = () => {
    if (!activeChapter || !activeScene) return;
    const run = async () => {
      setErrorBanner('');
      setLoadingStatus('Building the world-state check (no dialogue)...');
      try {
        const triggers = await runBlueprintCheck({
          apiKey: state.settings.apiKey,
          auditModelId,
          vaultDocs: state.vaultDocs,
          chapters: state.chapters,
          chapter: activeChapter,
          scene: activeScene,
        });
        updateActiveScene((sc) => ({ ...sc, blueprintCheck: { approved: false, triggers, at: new Date().toISOString() } }));
        setLeftPaneTab('blueprint');
        showToast(`World-state check ready: ${triggers.length} conversation${triggers.length === 1 ? '' : 's'}. Review and approve it (left panel).`);
      } catch (err) {
        setErrorBanner(err.message || 'World-state check failed.');
      } finally {
        setLoadingStatus('');
      }
    };
    if (activeScene.blueprintCheck?.triggers?.some((t) => t.drafted)) {
      setConfirmModal({
        title: 'Rebuild the World-State Check?',
        message: 'Some conversations are already drafted. Rebuilding resets the drafted markers and the approval. The lines you have stay as they are.',
        confirmLabel: 'Rebuild',
        onConfirm: () => {
          setConfirmModal(null);
          run();
        },
      });
    } else {
      run();
    }
  };

  const updateTrigger = (triggerId, patch) => {
    updateActiveScene((sc) => ({
      ...sc,
      blueprintCheck: {
        ...sc.blueprintCheck,
        triggers: sc.blueprintCheck.triggers.map((t) => (t.id === triggerId ? { ...t, ...patch } : t)),
      },
    }));
  };

  // STEP 2: draft the next 3 to 4 conversations, strictly from the approved blueprint.
  const handleDraftChunk = async () => {
    if (!activeChapter || !activeScene) return;
    setErrorBanner('');
    setLoadingStatus('Drafting...');
    const note = epNote.trim();
    try {
      const res = await draftNextChunk({
        epNote: note,
        apiKey: state.settings.apiKey,
        genModelId,
        vaultDocs: state.vaultDocs,
        chapters: state.chapters,
        chapter: activeChapter,
        scene: activeScene,
        size: chunkSize,
        activeBannedWords,
        setStatus: setLoadingStatus,
      });
      updateActiveScene((sc) => ({
        ...sc,
        history: sc.lines.length > 0 ? pushSceneSnapshot(sc, `Before Draft Chunk (${sc.lines.length}L)`) : sc.history,
        lines: res.lines,
        blueprintCheck: res.blueprintCheck,
        qa: res.qa,
      }));
      showToast(
        `Drafted ${res.drafted} conversation${res.drafted === 1 ? '' : 's'} (${genModelId}). ${
          res.remaining > 0 ? `${res.remaining} left to draft.` : 'All drafted. Run the Checker.'
        } Linter: ${res.qa.notes.length === 0 ? 'clean' : `${res.qa.notes.length} note(s)`}.`
      );
    } catch (err) {
      setErrorBanner(err.message || 'Chunk drafting failed.');
    } finally {
      setLoadingStatus('');
      if (note) setEpNote('');
    }
  };

  // STEP 3: fresh-context Checker. Sees the facts, blueprint, earlier text and draft only.
  const handleRunChecker = async () => {
    if (!activeChapter || !activeScene || activeScene.lines.length === 0) return;
    setErrorBanner('');
    setLoadingStatus('Running the fresh-context Checker...');
    try {
      const issues = await runFreshChecker({
        apiKey: state.settings.apiKey,
        auditModelId,
        vaultDocs: state.vaultDocs,
        chapters: state.chapters,
        chapter: activeChapter,
        scene: activeScene,
      });
      const linter = lintSceneIn(activeChapter, activeScene, activeScene.lines, activeBannedWords);
      const qa = buildCheckerQA(linter, issues, activeScene.qa?.retries || 0);
      updateActiveScene((sc) => ({ ...sc, qa }));
      showToast(qa.passed ? 'Checker passed.' : `Checker found ${issues.length} issue${issues.length === 1 ? '' : 's'}.`);
    } catch (err) {
      setErrorBanner(err.message || 'Checker failed.');
    } finally {
      setLoadingStatus('');
    }
  };

  // Generate Chapter: scenes without a world-state check get one built (you approve it, then run again);
  // scenes with an approved check are drafted chunk by chunk and then checked.
  const handleGenerateChapter = async () => {
    if (!activeChapter || chapterRun?.running) return;
    const chapterId = activeChapter.id;
    const startChapter = stateRef.current.chapters.find((c) => c.id === chapterId);
    if (!startChapter) return;
    const total = startChapter.scenes.length;
    const targets = startChapter.scenes.map((sc, idx) => ({ id: sc.id, sceneId: sc.sceneId, pos: idx + 1 })).filter((t) => {
      const sc = startChapter.scenes.find((x) => x.id === t.id);
      return sc && sc.lines.length === 0;
    });
    if (!targets.length) return;
    setErrorBanner('');
    chapterStopRef.current = false;
    const run = { running: true, chapterLabel: startChapter.label, total: targets.length, passed: 0, failed: [], stopped: false, aborted: false };
    setChapterRun({ ...run });
    let consecutiveErrors = 0;
    const tick = () => new Promise((resolve) => setTimeout(resolve, 40)); // lets React commit the saved scene before it is read again
    for (const t of targets) {
      if (chapterStopRef.current) {
        run.stopped = true;
        break;
      }
      const prefix = `Scene ${t.pos}/${total}: ${t.sceneId || t.id} - `;
      try {
        const find = () => {
          const cur = stateRef.current;
          const chapter = cur.chapters.find((c) => c.id === chapterId);
          return { cur, chapter, scene: chapter?.scenes.find((x) => x.id === t.id) };
        };
        let { cur, chapter, scene } = find();
        if (!scene) continue;
        if (!scene.blueprintCheck?.triggers?.length) {
          setLoadingStatus(`${prefix}Building world-state check...`);
          const triggers = await runBlueprintCheck({
            apiKey: cur.settings.apiKey,
            auditModelId,
            vaultDocs: cur.vaultDocs,
            chapters: cur.chapters,
            chapter,
            scene,
          });
          updateChapter(chapterId, (ch) => ({
            ...ch,
            scenes: ch.scenes.map((sc) => (sc.id === t.id ? { ...sc, blueprintCheck: { approved: false, triggers, at: new Date().toISOString() } } : sc)),
          }));
          run.failed.push({ id: t.sceneId || t.id, note: 'check built, approve it' });
        } else if (!scene.blueprintCheck.approved) {
          run.failed.push({ id: t.sceneId || t.id, note: 'check not approved' });
        } else {
          for (let guard = 0; guard < 20; guard++) {
            ({ cur, chapter, scene } = find());
            if (scene.blueprintCheck.triggers.every((x) => x.drafted)) break;
            const res = await draftNextChunk({
              apiKey: cur.settings.apiKey,
              genModelId,
              vaultDocs: cur.vaultDocs,
              chapters: cur.chapters,
              chapter,
              scene,
              size: chunkSize,
              activeBannedWords,
              setStatus: (m) => setLoadingStatus(prefix + m),
            });
            updateChapter(chapterId, (ch) => ({
              ...ch,
              scenes: ch.scenes.map((sc) => (sc.id === t.id ? { ...sc, lines: res.lines, blueprintCheck: res.blueprintCheck, qa: res.qa } : sc)),
            }));
            await tick();
          }
          ({ cur, chapter, scene } = find());
          setLoadingStatus(`${prefix}Running the Checker...`);
          const issues = await runFreshChecker({
            apiKey: cur.settings.apiKey,
            auditModelId,
            vaultDocs: cur.vaultDocs,
            chapters: cur.chapters,
            chapter,
            scene,
          });
          const qa = buildCheckerQA(lintSceneIn(chapter, scene, scene.lines, activeBannedWords), issues, 0);
          updateChapter(chapterId, (ch) => ({
            ...ch,
            scenes: ch.scenes.map((sc) => (sc.id === t.id ? { ...sc, qa } : sc)),
          }));
          if (qa.passed) run.passed += 1;
          else run.failed.push({ id: t.sceneId || t.id, note: '' });
        }
        consecutiveErrors = 0;
      } catch (err) {
        consecutiveErrors += 1;
        run.failed.push({ id: t.sceneId || t.id, note: 'error' });
        if (consecutiveErrors >= 2) {
          run.aborted = true;
          setErrorBanner(`Chapter run stopped after 2 errors in a row: ${err.message || 'generation failed'}`);
          break;
        }
      }
      setChapterRun({ ...run, failed: [...run.failed] });
    }
    setChapterRun({ ...run, running: false, failed: [...run.failed] });
    setLoadingStatus('');
  };

  // QA badge: one more surgical pass on the saved Critic issues, no restart from Pass 1.
  const handleFixRemainingIssues = async () => {
    if (!activeChapter || !activeScene || !activeScene.qa) return;
    setErrorBanner('');
    setLoadingStatus('Auto-fixing issues...');
    try {
      const { lines: fixedLines, qa, kept } = await runFixPass({
        apiKey: state.settings.apiKey,
        genModelId,
        auditModelId,
        vaultDocs: state.vaultDocs,
        chapter: activeChapter,
        scene: activeScene,
        activeBannedWords,
        setStatus: setLoadingStatus,
      });
      updateActiveScene((sc) => ({
        ...sc,
        history: kept ? sc.history : pushSceneSnapshot(sc, `Before Fix Remaining Issues (${sc.lines.length}L)`),
        lines: fixedLines,
        qa,
      }));
      showToast(
        kept
          ? 'The fix pass made things worse, so the previous version was kept.'
          : 'Fix pass done. Run the Checker again to confirm.'
      );
    } catch (err) {
      setErrorBanner(err.message || 'Fix Remaining Issues failed.');
    } finally {
      setLoadingStatus('');
    }
  };

  const handleSurgicalRegenerate = async () => {
    if (!activeChapter || !activeScene || activeScene.lines.length === 0) return;

    const flaggedTargets = activeScene.lines
      .map((l, i) => ({ line: l, lineNumber: i + 1 }))
      .filter(
        ({ line }) =>
          !line.locked &&
          ((line.flags && line.flags.length > 0) ||
            (line.customNote && line.customNote.trim().length > 0))
      );

    const targets =
      flaggedTargets.length > 0
        ? flaggedTargets
        : activeScene.lines
            .map((l, i) => ({ line: l, lineNumber: i + 1 }))
            .filter(({ line }) => !line.locked);

    if (targets.length === 0) {
      showToast('All lines are locked. Unlock or flag lines to rewrite.');
      return;
    }

    setErrorBanner('');
    setLoadingStatus('Compiling lean scene dossiers & line context...');
    const note = epNote.trim();
    try {
      const lineSpeakers = Array.from(
        new Set([
          ...(activeScene.requiredSpeakers || []),
          ...activeScene.lines.map((l) => (l.speaker || '').trim()).filter(Boolean),
        ])
      );
      requireWriterDocs(state.vaultDocs);
      const globalRules = extractGlobalComedyRules(state.vaultDocs);
      const speakerDossiers = extractSpeakerDossiers(state.vaultDocs, lineSpeakers);
      const vaultText = [
        `=== REFERENCE DOC: world-state-facts.md (hard locks, obey every line) ===\n${docText(state.vaultDocs, 'world-state-facts.md')}\n=== END ===`,
        `=== GLOBAL COMEDY RULES ===\n${globalRules || '(not loaded)'}\n=== END GLOBAL RULES ===`,
        `=== SCENE SPEAKER DOSSIERS ===\n${speakerDossiers || '(none)'}\n=== END SPEAKER DOSSIERS ===`,
      ].join('\n\n');
      const blueprintText = compileBlueprintPrompt(activeChapter, activeScene);
      const slidersText = compileSlidersPrompt(activeScene.sliders, activeBannedWords, {
        turningPoint: isChapterTurningPoint(activeChapter, activeScene),
      });
      const targetNums = new Set(targets.map((t) => t.lineNumber));

      const scriptContext = activeScene.lines
        .map((l, idx) => {
          const n = idx + 1;
          const status = l.locked
            ? '[LOCKED - DO NOT CHANGE]'
            : targetNums.has(n)
            ? '[REWRITE THIS LINE]'
            : '[KEEP VERBATIM]';
          const feedback = [];
          if (l.flags?.length) feedback.push(`Flags: ${l.flags.join(', ')}`);
          if (l.customNote?.trim()) feedback.push(`Note: ${l.customNote.trim()}`);
          return `L${n} ${status} | type=${l.type} | speaker=${l.speaker} | mood=${l.mood} | text="${l.text}"${
            feedback.length ? `\n   -> FIX REQUESTED: ${feedback.join(' | ')}` : ''
          }`;
        })
        .join('\n');

      const prompt = [
        ...(note ? [epNoteLine(note), ''] : []),
        'You are performing a SURGICAL REWRITE on specific lines in a scene of "The Adventures of Tom".',
        '1. Preserve ALL [LOCKED] and [KEEP VERBATIM] lines exactly as written.',
        `2. Rewrite ONLY these exact line numbers: ${Array.from(targetNums).join(', ')}.`,
        '3. Fix every listed flag and custom note while preserving strict line-to-line flow.',
        '4. On screen, ALWAYS spell Tom\'s nickname "Tata" (no hyphen), never "Ta-Ta". Zero em dashes.',
        ...WRITER_CRAFT_RULES,
        '',
        vaultText,
        '',
        '=== SCENE BLUEPRINT ===',
        blueprintText,
        '=== END SCENE BLUEPRINT ===',
        '',
        slidersText,
        '',
        '=== CURRENT SCENE SCRIPT ===',
        scriptContext,
        '=== END CURRENT SCENE SCRIPT ===',
      ].join('\n');

      setLoadingStatus(`Rewriting ${targets.length} line(s) with ${genModelId}...`);
      const result = await callGeminiJSON({
        apiKey: state.settings.apiKey,
        modelId: genModelId,
        prompt,
        schema: SURGICAL_REGEN_SCHEMA,
        temperature: 0.7,
      });

      const patchMap = new Map();
      for (const p of result.patches || []) {
        if (targetNums.has(p.lineNumber)) patchMap.set(p.lineNumber, p);
      }

      updateActiveScene((sc) => {
        const nextLines = sc.lines.map((l, idx) => {
          const patch = patchMap.get(idx + 1);
          if (!patch) return l;
          const patchedText = String(patch.text ?? l.text)
            .replace(/\bTA-TA\b/g, 'TATA')
            .replace(/\bTa-Ta\b/gi, 'Tata');
          return {
            ...l,
            type: patch.type || l.type,
            speaker: patch.speaker ?? l.speaker,
            mood: patch.mood || l.mood,
            text: patchedText,
            flags: [],
            customNote: '',
          };
        });
        const afterLinter = lintSceneIn(activeChapter, activeScene, nextLines, activeBannedWords);
        return {
          ...sc,
          history: pushSceneSnapshot(sc, `Before Surgical Regen (${patchMap.size}L)`),
          lines: nextLines,
          qa: {
            passed: afterLinter.length === 0,
            score: null,
            mode: 'lean-linter',
            retries: sc.qa?.retries || 0,
            notes: afterLinter.map((e) => `L${e.lineIndex + 1} (${e.speaker || 'n/a'}) [${e.code}]: ${e.message}`),
            issues: [],
            at: new Date().toISOString(),
          },
        };
      });

      showToast(`Patched ${patchMap.size} line(s) in place.`);
    } catch (err) {
      setErrorBanner(err.message || 'Surgical regeneration failed.');
    } finally {
      setLoadingStatus('');
      if (note) setEpNote('');
    }
  };

  // ==========================================================================
  // DUAL NARRATIVE CHECKERS
  // ==========================================================================

  const serializeChapterForAudit = (chapter, { withScripts = true } = {}) => {
    const scenesText = chapter.scenes
      .map((sc, idx) => {
        const bp = compileBlueprintPrompt(chapter, sc);
        const script =
          sc.lines.length > 0
            ? sc.lines
                .map(
                  (l, i) =>
                    `  L${i + 1} [${l.type}] ${l.speaker}${
                      l.mood && l.mood !== 'none' ? ` (${l.mood})` : ''
                    }: ${l.text}`
                )
                .join('\n')
            : '  (No lines written yet; judge from the beats and knowledge gate)';
        return `--- SCENE ${idx + 1}: ${sc.sceneId} ---\n${bp}${withScripts ? `\nSCRIPT:\n${script}` : ''}`;
      })
      .join('\n\n');
    return `CHAPTER ${chapter.number}: ${chapter.label} | ${chapter.title}\nPURPOSE: ${
      chapter.purpose || '(None)'
    }\n\n${scenesText}`;
  };

  const auditDocs = () => {
    const get = (n) => state.vaultDocs.find((d) => d.name.toLowerCase() === n)?.content?.trim() || '';
    return { thread: get('story-thread.md'), canon: get('canon-and-characters.md') };
  };

  // CROSS-CHAPTER TIE-IN AUDIT (auditReports.trajectory.all)
  const handleRunTrajectoryAudit = async () => {
    const populated = state.chapters.filter((c) => c.scenes.length > 0);
    if (populated.length === 0) {
      setErrorBanner('Add or Auto-Fill scenes in at least one chapter before running the Cross-Chapter Tie-In Audit.');
      return;
    }
    const { thread, canon } = auditDocs();
    if (!thread) {
      setErrorBanner('story-thread.md is not loaded. Open Tab 1 > Sync Hosted Defaults first.');
      return;
    }
    setErrorBanner('');
    setLoadingStatus('Compiling every populated chapter...');
    try {
      const unbuilt = state.chapters.filter((c) => c.scenes.length === 0 && c.number <= 20).map((c) => c.number);
      const prompt = [
        'You are the Lead Story Editor of the family comedy JRPG "The Adventures of Tom" (20 chapters + 1 bonus). Run a strict CROSS-CHAPTER TIE-IN AUDIT.',
        'Sources: the BUILT CHAPTERS below are what exists. For chapters with no scenes yet, story-thread.md is the plan. canon-and-characters.md is canon. Treat story-thread.md as the authority on the mystery, the frozen object and the camera rules.',
        '',
        'CHECK 1, ESCALATION CURVE: Does the frozen object get physically bigger in every chapter through Chapter 11? Give one entry per chapter 1 to 11 with the object size in that chapter, whether it is bigger than the previous chapter, and the source (built or story-thread). Flag any chapter where it stays the same, shrinks or is not stated.',
        'CHECK 2, SETUP AND PAYOFF LEDGER: track every planted clue (at minimum: flashbulbs, gold teeth, Clara at school, Penny\'s roof hole, Tom\'s foil beats, plus any other plant you find). For each: where it is planted, where it pays off, and a status. PAID_OFF = planted and resolved. OPEN = planted, payoff is in a later chapter per the story thread. DANGLING = planted with no payoff anywhere in the plan. UNEARNED = a payoff with no plant. Give a concrete fix for DANGLING and UNEARNED.',
        'CHECK 3, CONTRADICTIONS: flag cross-chapter mismatches: wrong coast (Long Island vs Los Angeles), wrong party roster for a chapter, contradictory boss or block rules, or anything else that contradicts another chapter or canon. Use the exact scene id when you can, else an empty string.',
        'Be specific and unsentimental. Do not invent problems; an empty list is correct when there are none.',
        '',
        `=== story-thread.md ===\n${thread}\n=== END story-thread.md ===`,
        '',
        `=== canon-and-characters.md ===\n${canon || '(not loaded)'}\n=== END canon-and-characters.md ===`,
        '',
        `=== BUILT CHAPTERS (${populated.map((c) => c.number).join(', ')}) ===`,
        populated.map((c) => serializeChapterForAudit(c)).join('\n\n=========\n\n'),
        '=== END BUILT CHAPTERS ===',
        '',
        `UNBUILT CHAPTERS (use story-thread.md only): ${unbuilt.length ? unbuilt.join(', ') : 'none'}`,
        '',
        'Return strict JSON only.',
      ].join('\n');

      setLoadingStatus(`Running Cross-Chapter Tie-In Audit with ${auditModelId}...`);
      const raw = await callGeminiJSON({
        apiKey: state.settings.apiKey,
        modelId: auditModelId,
        prompt,
        schema: TRAJECTORY_AUDIT_SCHEMA,
        temperature: 0.2,
      });
      const report = finalizeTrajectoryReport(raw);
      setState((prev) => ({
        ...prev,
        auditReports: {
          ...prev.auditReports,
          trajectory: {
            ...prev.auditReports.trajectory,
            all: {
              ...report,
              ranAt: new Date().toLocaleTimeString(),
              model: auditModelId,
              chaptersAudited: populated.map((c) => c.number),
            },
          },
        },
      }));
      showToast(`Cross-Chapter Tie-In Audit complete (${report.overallStatus}).`);
    } catch (err) {
      setErrorBanner(err.message || 'Cross-Chapter Tie-In Audit failed.');
    } finally {
      setLoadingStatus('');
    }
  };

  // SINGLE-CHAPTER COHERENCE AUDIT (auditReports.storyline[chapterId])
  const handleRunStorylineAudit = async () => {
    if (!activeChapter || activeChapter.scenes.length === 0) {
      setErrorBanner('Add or Auto-Fill at least one scene in this chapter before auditing.');
      return;
    }
    const { thread, canon } = auditDocs();
    if (!thread) {
      setErrorBanner('story-thread.md is not loaded. Open Tab 1 > Sync Hosted Defaults first.');
      return;
    }
    setErrorBanner('');
    setLoadingStatus('Compiling chapter, story thread and canon...');
    try {
      const prompt = [
        `You are a harsh, precise story editor grading ONE chapter (${activeChapter.label}) of the family comedy JRPG "The Adventures of Tom" for coherence. Grade on 4 strict checks. Do not be generous; a chapter that merely avoids contradictions is not a 10.`,
        '',
        'CHECK 1, MYTHOLOGY ALIGNMENT: Does every monster, boss, orange cube, grey patch, flashbulb and coin follow the camera\'s physical rules in story-thread.md? Flag anything random or unexplained.',
        'CHECK 2, INTERNAL CAUSE AND EFFECT: Do scene transitions, character decisions and stakes make sense on their own, without outside knowledge?',
        'CHECK 3, TIE-IN VALUE: How specifically does this chapter advance the main mystery (camera, Julian, Clara) or Tom\'s foil arc? Flag filler scenes that do not earn their keep.',
        'CHECK 4, KNOWLEDGE GATE: Does anyone know too much too early, or ignore something they should already know at this point?',
        '',
        'For each check give status (PASS, WARN, FAIL), a 1 to 10 score and a short analysis. Give an overall status, a 1 to 10 coherenceScore and a summary. Then list issues using the exact Scene IDs from the chapter: whatFeelsBroken (what feels random or broken), concreteFix (a specific change), which check it belongs to, severity, and lineNumber (1-based, or 0 when it is about the whole scene). Return an empty issues list only if there is truly nothing to fix.',
        '',
        `=== story-thread.md ===\n${thread}\n=== END story-thread.md ===`,
        '',
        `=== canon-and-characters.md ===\n${canon || '(not loaded)'}\n=== END canon-and-characters.md ===`,
        '',
        '=== CHAPTER TO GRADE (scenes, beats, knowledge gates, scripts) ===',
        serializeChapterForAudit(activeChapter),
        '=== END CHAPTER ===',
        '',
        'Return strict JSON only.',
      ].join('\n');

      setLoadingStatus(`Running Chapter Coherence Audit with ${auditModelId}...`);
      const raw = await callGeminiJSON({
        apiKey: state.settings.apiKey,
        modelId: auditModelId,
        prompt,
        schema: STORYLINE_AUDIT_SCHEMA,
        temperature: 0.2,
      });
      const report = finalizeStorylineReport(raw);
      setState((prev) => ({
        ...prev,
        auditReports: {
          ...prev.auditReports,
          storyline: {
            ...prev.auditReports.storyline,
            [activeChapter.id]: {
              ...report,
              ranAt: new Date().toLocaleTimeString(),
              model: auditModelId,
            },
          },
        },
      }));
      showToast(`Chapter Coherence Audit complete (${report.overallStatus}, ${report.coherenceScore}/10).`);
    } catch (err) {
      setErrorBanner(err.message || 'Chapter Coherence Audit failed.');
    } finally {
      setLoadingStatus('');
    }
  };

  // Jump from a cross-chapter finding to a scene in any chapter.
  const handleJumpToChapterScene = (chapterNumber, sceneIdStr) => {
    const ch =
      state.chapters.find((c) => c.scenes.some((s) => s.sceneId.toLowerCase() === (sceneIdStr || '').toLowerCase())) ||
      state.chapters.find((c) => c.number === chapterNumber);
    if (!ch) return;
    const sc = ch.scenes.find((s) => s.sceneId.toLowerCase() === (sceneIdStr || '').toLowerCase()) || ch.scenes[0];
    setState((prev) => ({ ...prev, activeChapterId: ch.id, activeSceneId: sc?.id || '' }));
    setHighlightedLineIdx(null);
    setActiveTab('studio');
  };

  // Read Mode: jump back to Edit Mode and scroll to that line.
  const handleEditFromRead = (sceneInternalId, idx) => {
    setReadMode(false);
    setActiveTab('studio');
    setState((prev) => ({ ...prev, activeSceneId: sceneInternalId }));
    setHighlightedLineIdx(idx);
    window.setTimeout(() => {
      const el = document.getElementById(`line-card-${idx}`);
      if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }, 200);
  };

  const handleJumpToIssue = (sceneIdStr, lineNumber) => {
    if (!activeChapter) return;
    const match = activeChapter.scenes.find(
      (s) => s.sceneId.toLowerCase() === (sceneIdStr || '').toLowerCase()
    );
    if (match) setState((prev) => ({ ...prev, activeSceneId: match.id }));
    setActiveTab('studio');
    if (lineNumber && lineNumber > 0) {
      setHighlightedLineIdx(lineNumber - 1);
      window.setTimeout(() => {
        const el = document.getElementById(`line-card-${lineNumber - 1}`);
        if (el) el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }, 120);
    } else {
      setHighlightedLineIdx(null);
    }
  };

  // ==========================================================================
  // EXPORT OUTPUT
  // ==========================================================================

  const exportOutput = useMemo(() => {
    if (exportFormat === 'json') {
      return JSON.stringify(
        { ...state, settings: { ...state.settings, apiKey: '' } },
        null,
        2
      );
    }

    const targetScenes =
      exportScope === 'scene'
        ? activeScene
          ? [{ chapter: activeChapter, scene: activeScene }]
          : []
        : exportScope === 'chapter'
        ? (activeChapter?.scenes || []).map((scene) => ({ chapter: activeChapter, scene }))
        : state.chapters.flatMap((ch) =>
            ch.scenes
              .filter((sc) => sc.lines.length > 0)
              .map((scene) => ({ chapter: ch, scene }))
          );

    if (targetScenes.length === 0) {
      return '// No written scenes in the selected scope yet.';
    }

    if (exportFormat === 'workshop') {
      return targetScenes.map(({ scene }) => formatWorkshopScene(scene)).join('\n\n');
    }

    let lastChId = '';
    const blocks = [];
    for (const { chapter, scene } of targetScenes) {
      if (chapter.id !== lastChId) {
        blocks.push(`# ${chapter.label}: ${chapter.title}`);
        if (chapter.purpose) blocks.push(`> *Arc Goal:* ${chapter.purpose}`);
        lastChId = chapter.id;
      }
      blocks.push(formatMarkdownScene(scene));
    }
    return blocks.join('\n\n');
  }, [exportFormat, exportScope, state, activeChapter, activeScene]);

  const handleCopyExport = async () => {
    const ok = await copyTextSafe(exportOutput);
    if (ok) {
      setCopiedKey(exportFormat);
      window.setTimeout(() => setCopiedKey(''), 2000);
      showToast('Copied to clipboard.');
    } else {
      setErrorBanner('Could not copy automatically — select the preview text manually.');
    }
  };

  const handleDownloadExport = () => {
    const ext = exportFormat === 'json' ? 'json' : exportFormat === 'markdown' ? 'md' : 'txt';
    const base =
      exportScope === 'scene'
        ? activeScene?.sceneId || 'scene'
        : exportScope === 'chapter'
        ? activeChapter?.id || 'chapter'
        : 'aot-all-chapters';
    downloadFile(
      `${base}-${exportFormat}.${ext}`,
      exportOutput,
      exportFormat === 'json' ? 'application/json' : 'text/plain;charset=utf-8'
    );
    showToast(`Downloaded ${base}-${exportFormat}.${ext}`);
  };

  const flaggedCount = useMemo(() => {
    if (!activeScene) return 0;
    return activeScene.lines.filter(
      (l) => !l.locked && (l.flags.length > 0 || l.customNote.trim().length > 0)
    ).length;
  }, [activeScene]);

  const activeTrajectoryReport =
    state.auditReports.trajectory.all?.schema === AUDIT_SCHEMA_VERSION ? state.auditReports.trajectory.all : null;
  const storylineRaw = state.auditReports.storyline[activeChapter?.id];
  const activeStorylineReport = storylineRaw?.schema === AUDIT_SCHEMA_VERSION ? storylineRaw : null;
  const needsSetup = !state.settings.apiKey || vaultStats.loadedCount === 0;

  // ==========================================================================
  // RENDER
  // ==========================================================================

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 font-sans selection:bg-indigo-500/30">
      <input
        ref={vaultFileInputRef}
        type="file"
        multiple
        accept=".md,.txt,text/markdown,text/plain"
        onChange={handleVaultUpload}
        className="hidden"
      />
      <input
        ref={projectImportRef}
        type="file"
        accept=".json,application/json"
        onChange={handleImportProjectJSON}
        className="hidden"
      />

      {/* CLEAN SINGLE-ROW HEADER */}
      <header className="sticky top-0 z-30 bg-slate-950/95 backdrop-blur border-b border-slate-800/90">
        <div className="max-w-7xl mx-auto px-4 py-2.5 flex flex-wrap items-center justify-between gap-3">
          {/* Brand */}
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-indigo-500 to-violet-600 flex items-center justify-center shadow-md shadow-indigo-950">
              <Clapperboard className="w-4 h-4 text-white" />
            </div>
            <div>
              <h1 className="text-sm font-bold tracking-tight text-white leading-tight">
                AoT Script Studio
              </h1>
              <p className="text-[11px] text-slate-400">
                Vault: {vaultStats.injectedCount}/{vaultStats.total} active (~
                {vaultStats.totalTokens.toLocaleString()} tok)
              </p>
            </div>
          </div>

          {/* Edit Mode | Read Mode */}
          <div className="flex items-center bg-slate-900 p-1 rounded-xl border border-slate-800" role="group" aria-label="Edit or Read mode">
            <button
              onClick={() => setReadMode(false)}
              data-testid="mode-edit"
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition ${!readMode ? 'bg-indigo-600 text-white shadow' : 'text-slate-400 hover:text-slate-100'}`}
            >
              <Edit3 className="w-3.5 h-3.5" /> Edit Mode
            </button>
            <button
              onClick={() => { setReadMode(true); setActiveTab('studio'); }}
              data-testid="mode-read"
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold transition ${readMode ? 'bg-amber-500 text-slate-950 shadow' : 'text-slate-400 hover:text-slate-100'}`}
            >
              <Eye className="w-3.5 h-3.5" /> Read Mode
            </button>
          </div>

          {/* 4-Step Segmented Nav */}
          <nav className="flex items-center gap-1 bg-slate-900 p-1 rounded-xl border border-slate-800 overflow-x-auto">
            {[
              { id: 'vault', label: '1. Vault', icon: BookOpen, badge: `${vaultStats.loadedCount}/${vaultStats.total}` },
              { id: 'studio', label: '2. Scene Studio', icon: Clapperboard, badge: activeScene?.sceneId || '' },
              { id: 'checkers', label: '3. Checkers', icon: ShieldCheck, badge: activeTrajectoryReport?.overallStatus || '' },
              { id: 'export', label: '4. Export', icon: FileCode2, badge: '' },
            ].map((tab) => {
              const Icon = tab.icon;
              const active = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium whitespace-nowrap transition ${
                    active
                      ? 'bg-indigo-600 text-white shadow'
                      : 'text-slate-400 hover:text-slate-100 hover:bg-slate-800/70'
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  <span>{tab.label}</span>
                  {tab.badge && (
                    <span
                      className={`text-[10px] px-1.5 py-0.2 rounded font-mono ${
                        active ? 'bg-indigo-500/60 text-white' : 'bg-slate-800 text-slate-400'
                      }`}
                    >
                      {tab.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>

          {/* Header Actions */}
          <div className="flex items-center gap-1.5">
            <button
              onClick={() => projectImportRef.current?.click()}
              className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs font-medium bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-800 transition"
              title="Import Project JSON"
            >
              <Upload className="w-3.5 h-3.5" />
              <span className="hidden md:inline">Import</span>
            </button>
            <button
              onClick={handleExportProjectJSON}
              className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs font-medium bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-800 transition"
              title="Export Project JSON Backup"
            >
              <Download className="w-3.5 h-3.5" />
              <span className="hidden md:inline">Export</span>
            </button>
            <button
              onClick={() => setSettingsOpen(true)}
              className="inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs font-medium bg-slate-900 hover:bg-slate-800 text-indigo-200 border border-indigo-500/40 transition"
            >
              <span
                className={`w-2 h-2 rounded-full ${
                  state.settings.apiKey
                    ? testConnState.status === 'success'
                      ? 'bg-emerald-400'
                      : 'bg-amber-400'
                    : 'bg-rose-400'
                }`}
              />
              <Settings className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">API</span>
            </button>
          </div>
        </div>
      </header>

      {/* LOADING & ERROR BANNERS */}
      {loadingStatus && (
        <div className="bg-indigo-950/95 border-b border-indigo-500/40 px-4 py-2.5">
          <div className="max-w-7xl mx-auto flex items-center gap-2.5 text-xs sm:text-sm text-indigo-200">
            <Loader2 className="w-4 h-4 animate-spin text-indigo-400 shrink-0" />
            <span className="font-medium">{loadingStatus}</span>
          </div>
        </div>
      )}

      {errorBanner && (
        <div className="bg-rose-950/95 border-b border-rose-500/40 px-4 py-2.5">
          <div className="max-w-7xl mx-auto flex items-start justify-between gap-3 text-xs sm:text-sm text-rose-200">
            <div className="flex items-start gap-2">
              <AlertCircle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
              <span className="break-words">{errorBanner}</span>
            </div>
            <button onClick={() => setErrorBanner('')} className="text-rose-300 hover:text-white">
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}

      {/* TOAST */}
      {toast && (
        <div className="fixed bottom-5 right-5 z-50 bg-slate-900 border border-indigo-500/40 text-slate-100 px-4 py-2.5 rounded-xl shadow-2xl flex items-center gap-2 text-xs sm:text-sm">
          <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
          <span>{toast}</span>
        </div>
      )}

      {/* MAIN WORKSPACE */}
      <main className="max-w-7xl mx-auto px-4 py-5">
        {/* ================================================================ */}
        {/* TAB 1: REFERENCE VAULT                                           */}
        {/* ================================================================ */}
        {activeTab === 'vault' && (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3 bg-slate-900/70 border border-slate-800 rounded-xl p-4">
              <div>
                <h2 className="text-base font-semibold text-white">Reference Vault</h2>
                <p className="text-xs text-slate-400 mt-0.5">
                  Upload your canon, comedy bible, specs, and story thread here. Every checked doc is injected verbatim into generation and audit prompts.
                </p>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={handleSyncHostedDefaults}
                  className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition"
                  title="Reset the 7 core slots to the latest hosted files"
                >
                  <RefreshCw className="w-3.5 h-3.5 text-slate-400" />
                  Sync Hosted Defaults
                </button>
                <button
                  onClick={() => vaultFileInputRef.current?.click()}
                  className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white transition"
                >
                  <Upload className="w-3.5 h-3.5" />
                  Upload .md / .txt
                </button>
                <button
                  onClick={() => setShowNewDocInput((v) => !v)}
                  className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition"
                >
                  <Plus className="w-3.5 h-3.5" />
                  Add Doc
                </button>
              </div>
            </div>

            {showNewDocInput && (
              <div className="flex items-center gap-2 bg-slate-900 border border-indigo-500/40 rounded-xl p-3">
                <input
                  type="text"
                  value={newDocName}
                  onChange={(e) => setNewDocName(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && handleAddNewDoc()}
                  placeholder="e.g. ch5-notes.md"
                  className="flex-1 bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-sm text-white focus:outline-none focus:border-indigo-400"
                />
                <button
                  onClick={handleAddNewDoc}
                  className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white"
                >
                  Create
                </button>
                <button
                  onClick={() => setShowNewDocInput(false)}
                  className="p-1.5 text-slate-400 hover:text-white"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            )}

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
              <div className="lg:col-span-4 space-y-2">
                {state.vaultDocs.map((doc) => {
                  const isLoaded = doc.content.trim().length > 0;
                  const isSelected = selectedDoc?.id === doc.id;
                  return (
                    <div
                      key={doc.id}
                      onClick={() => setSelectedDocId(doc.id)}
                      className={`cursor-pointer rounded-xl p-3 border transition ${
                        isSelected
                          ? 'bg-slate-900 border-indigo-500/60'
                          : 'bg-slate-900/40 border-slate-800 hover:border-slate-700'
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <div className="flex items-center gap-2 min-w-0">
                          <input
                            type="checkbox"
                            checked={doc.inject}
                            onClick={(e) => e.stopPropagation()}
                            onChange={(e) => {
                              const checked = e.target.checked;
                              setState((prev) => ({
                                ...prev,
                                vaultDocs: prev.vaultDocs.map((d) =>
                                  d.id === doc.id ? { ...d, inject: checked } : d
                                ),
                              }));
                            }}
                            title="Inject into Prompts"
                            className="rounded border-slate-600 bg-slate-950 text-indigo-500"
                          />
                          <span className="text-xs sm:text-sm font-mono font-medium text-slate-100 truncate">
                            {doc.name}
                          </span>
                        </div>
                        <span
                          className={`shrink-0 text-[10px] font-semibold uppercase px-2 py-0.5 rounded-full border ${
                            isLoaded
                              ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30'
                              : 'bg-slate-800 text-slate-500 border-slate-700'
                          }`}
                        >
                          {isLoaded ? 'Loaded' : 'Empty'}
                        </span>
                      </div>

                      <div className="flex items-center justify-between mt-1.5 pl-6 text-[11px] text-slate-500">
                        <span>
                          {doc.content.length.toLocaleString()} ch · ~
                          {approxTokens(doc.content).toLocaleString()} tok
                        </span>
                        {!doc.core && (
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              setState((prev) => ({
                                ...prev,
                                vaultDocs: prev.vaultDocs.filter((d) => d.id !== doc.id),
                              }));
                            }}
                            className="text-slate-500 hover:text-rose-400"
                            title="Delete custom doc"
                          >
                            <Trash2 className="w-3.5 h-3.5" />
                          </button>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>

              <div className="lg:col-span-8 bg-slate-900/60 border border-slate-800 rounded-xl flex flex-col overflow-hidden min-h-[500px]">
                {selectedDoc && (
                  <>
                    <div className="flex flex-wrap items-center justify-between gap-2 px-4 py-2.5 border-b border-slate-800 bg-slate-900">
                      <div className="flex items-center gap-2">
                        <FileText className="w-4 h-4 text-indigo-400" />
                        <span className="font-mono text-sm font-semibold text-white">
                          {selectedDoc.name}
                        </span>
                        {selectedDoc.uploadedContent &&
                          selectedDoc.content !== selectedDoc.uploadedContent && (
                            <span className="text-[10px] px-2 py-0.5 rounded bg-amber-500/15 text-amber-300 border border-amber-500/30">
                              Edited
                            </span>
                          )}
                      </div>

                      <div className="flex items-center gap-2">
                        {selectedDoc.uploadedContent &&
                          selectedDoc.content !== selectedDoc.uploadedContent && (
                            <button
                              onClick={() => {
                                setState((prev) => ({
                                  ...prev,
                                  vaultDocs: prev.vaultDocs.map((d) =>
                                    d.id === selectedDoc.id
                                      ? { ...d, content: d.uploadedContent }
                                      : d
                                  ),
                                }));
                                showToast(`Reverted ${selectedDoc.name}.`);
                              }}
                              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-amber-300 border border-slate-700"
                            >
                              <RotateCcw className="w-3.5 h-3.5" />
                              Revert
                            </button>
                          )}

                        <div className="inline-flex rounded-lg bg-slate-950 p-0.5 border border-slate-800">
                          <button
                            onClick={() => setDocViewMode('preview')}
                            className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-medium transition ${
                              docViewMode === 'preview'
                                ? 'bg-indigo-600 text-white'
                                : 'text-slate-400 hover:text-white'
                            }`}
                          >
                            <Eye className="w-3.5 h-3.5" /> Preview
                          </button>
                          <button
                            onClick={() => setDocViewMode('edit')}
                            className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-xs font-medium transition ${
                              docViewMode === 'edit'
                                ? 'bg-indigo-600 text-white'
                                : 'text-slate-400 hover:text-white'
                            }`}
                          >
                            <Edit3 className="w-3.5 h-3.5" /> Edit
                          </button>
                        </div>
                      </div>
                    </div>

                    <div className="flex-1 p-4 overflow-y-auto">
                      {docViewMode === 'preview' ? (
                        <SimpleMarkdownPreview content={selectedDoc.content} />
                      ) : (
                        <textarea
                          value={selectedDoc.content}
                          onChange={(e) => {
                            const val = e.target.value;
                            setState((prev) => ({
                              ...prev,
                              vaultDocs: prev.vaultDocs.map((d) =>
                                d.id === selectedDoc.id ? { ...d, content: val } : d
                              ),
                            }));
                          }}
                          placeholder={`Paste or write ${selectedDoc.name} here...`}
                          className="w-full h-[450px] bg-slate-950 border border-slate-800 rounded-lg p-3.5 font-mono text-xs sm:text-sm text-slate-200 leading-relaxed focus:outline-none focus:border-indigo-500 resize-y"
                        />
                      )}
                    </div>
                  </>
                )}
              </div>
            </div>
          </div>
        )}

        {/* ================================================================ */}
        {/* TAB 2: STREAMLINED 2-PANE SCENE STUDIO                           */}
        {/* ================================================================ */}
        {activeTab === 'studio' && activeChapter && readMode && (() => {
          const readScenes = readScope === 'chapter' ? activeChapter.scenes : activeScene ? [activeScene] : [];
          const sceneIdx = activeChapter.scenes.findIndex((sc) => sc.id === activeScene?.id);
          return (
            <div className="max-w-2xl mx-auto" data-testid="read-view">
              <div className="flex items-center justify-between gap-2 mb-6 text-xs">
                <div className="inline-flex bg-slate-900 p-0.5 rounded-lg border border-slate-800">
                  {[['scene', 'Current Scene'], ['chapter', 'Full Chapter']].map(([id, label]) => (
                    <button
                      key={id}
                      onClick={() => setReadScope(id)}
                      className={`px-3 py-1 rounded-md font-medium transition ${readScope === id ? 'bg-slate-700 text-white' : 'text-slate-400 hover:text-slate-100'}`}
                    >
                      {label}
                    </button>
                  ))}
                </div>
                {readScope === 'scene' && activeChapter.scenes.length > 1 && (
                  <div className="inline-flex items-center gap-1 text-slate-400">
                    <button
                      disabled={sceneIdx <= 0}
                      onClick={() => setState((prev) => ({ ...prev, activeSceneId: activeChapter.scenes[sceneIdx - 1].id }))}
                      className="px-2 py-1 rounded hover:bg-slate-800 disabled:opacity-30"
                      aria-label="Previous scene"
                    >
                      <ArrowLeft className="w-3.5 h-3.5" />
                    </button>
                    <span className="font-mono">{sceneIdx + 1}/{activeChapter.scenes.length}</span>
                    <button
                      disabled={sceneIdx < 0 || sceneIdx >= activeChapter.scenes.length - 1}
                      onClick={() => setState((prev) => ({ ...prev, activeSceneId: activeChapter.scenes[sceneIdx + 1].id }))}
                      className="px-2 py-1 rounded hover:bg-slate-800 disabled:opacity-30"
                      aria-label="Next scene"
                    >
                      <ArrowRight className="w-3.5 h-3.5" />
                    </button>
                  </div>
                )}
              </div>
              {readScenes.length === 0 && <p className="text-slate-500 text-center py-16">No scenes in this chapter yet.</p>}
              {readScenes.map((sc) => (
                <section key={sc.id} className="mb-14" data-testid="read-scene">
                  <header className="mb-6 pb-3 border-b border-slate-800">
                    <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
                      <h2 className="text-base font-bold tracking-wide uppercase text-slate-100">{sc.title || sc.sceneId}</h2>
                      <span className="text-[11px] font-mono text-slate-500">{sc.sceneId}</span>
                      {sc.qa && (
                        <button
                          onClick={() => setReadQaOpen((o) => ({ ...o, [sc.id]: !o[sc.id] }))}
                          data-testid="read-qa-pill"
                          title="Show or hide the QA notes"
                          className={`text-[11px] font-mono px-2 py-0.5 rounded-full border ${
                            sc.qa.passed ? 'text-emerald-300 border-emerald-500/40 bg-emerald-500/10' : 'text-amber-300 border-amber-500/40 bg-amber-500/10'
                          }`}
                        >
                          {sc.qa.score == null
                            ? sc.qa.passed
                              ? 'Linter: Clean'
                              : `Linter: ${(sc.qa.notes || []).length} note(s)`
                            : `QA: ${sc.qa.score}/10`}
                        </button>
                      )}
                    </div>
                    {(sc.location || sc.mapId) && <p className="text-xs text-slate-500 mt-1">{sc.location || sc.mapId}</p>}
                    {sc.qa && readQaOpen[sc.id] && (
                      <ul className="mt-2 space-y-1 list-disc pl-5 text-xs text-slate-400" data-testid="read-qa-notes">
                        {(sc.qa.notes || []).length === 0 ? <li>No remaining notes.</li> : sc.qa.notes.map((n, i) => <li key={i}>{n}</li>)}
                      </ul>
                    )}
                  </header>
                  {sc.lines.length === 0 && <p className="text-slate-600 italic text-sm">No lines yet.</p>}
                  <div className="space-y-4 font-serif text-[17px] leading-relaxed text-slate-200">
                    {sc.lines.map((line, idx) => (
                      <div
                        key={line.id}
                        onClick={() => handleEditFromRead(sc.id, idx)}
                        data-testid="read-line"
                        title="Click to edit this line"
                        className="group relative cursor-pointer rounded-md px-3 -mx-3 py-1 hover:bg-slate-900/70 transition"
                      >
                        {line.type === 'dialogue' ? (
                          <>
                            <div className="text-center text-[13px] font-bold uppercase tracking-widest text-slate-100">
                              {line.speaker || 'Speaker'}
                              {line.mood && line.mood !== 'none' && (
                                <span className="font-normal normal-case tracking-normal text-slate-500"> ({line.mood})</span>
                              )}
                            </div>
                            <p className="text-center">{line.text}</p>
                          </>
                        ) : branchLabel(line) ? (
                          <div className="ml-6 pl-4 border-l-2 border-amber-500/50" data-testid="read-branch">
                            <span className="inline-block mb-1 text-[11px] font-sans font-bold tracking-wider text-amber-300 bg-amber-500/10 border border-amber-500/30 rounded px-1.5 py-0.5">
                              [{branchLabel(line)}]
                            </span>
                            <p className="italic text-slate-400">{line.text}</p>
                          </div>
                        ) : (
                          <p className="italic text-slate-400">{line.text}</p>
                        )}
                        <Edit3 className="w-3.5 h-3.5 absolute right-2 top-2 text-slate-500 opacity-0 group-hover:opacity-100 transition" />
                      </div>
                    ))}
                  </div>
                </section>
              ))}
            </div>
          );
        })()}

        {activeTab === 'studio' && activeChapter && !readMode && (
          <div className="space-y-4">
            {/* Compact Guided Onboarding Strip (only when API key or Vault missing) */}
            {needsSetup && !dismissSetupGuide && (
              <div className="bg-indigo-950/40 border border-indigo-500/30 rounded-xl px-4 py-2.5 flex flex-wrap items-center justify-between gap-2 text-xs">
                <div className="flex flex-wrap items-center gap-2 text-slate-200">
                  <span className="font-semibold text-indigo-300">Quick Start:</span>
                  <button
                    onClick={() => setSettingsOpen(true)}
                    className={`underline-offset-2 hover:underline ${
                      state.settings.apiKey ? 'text-emerald-400 line-through' : 'text-white font-medium'
                    }`}
                  >
                    1. Add Gemini API Key
                  </button>
                  <span className="text-slate-600">→</span>
                  <button
                    onClick={() => setActiveTab('vault')}
                    className={`underline-offset-2 hover:underline ${
                      vaultStats.loadedCount > 0 ? 'text-emerald-400 line-through' : 'text-white font-medium'
                    }`}
                  >
                    2. Load Reference Vault ({vaultStats.loadedCount}/7)
                  </button>
                  <span className="text-slate-600">→</span>
                  <span className="text-slate-300">3. Auto-Fill Chapter or Paste Script</span>
                </div>
                <button
                  onClick={() => setDismissSetupGuide(true)}
                  className="text-slate-500 hover:text-slate-300"
                >
                  <X className="w-3.5 h-3.5" />
                </button>
              </div>
            )}

            {/* COMPACT CHAPTER & SCENE HEADER BAR */}
            <div className="bg-slate-900/75 border border-slate-800 rounded-xl p-3.5 space-y-3">
              {/* Row 1: Chapter Picker + Quick Actions */}
              <div className="flex flex-wrap items-center justify-between gap-2.5">
                <div className="flex flex-wrap items-center gap-2 flex-1 min-w-[260px]">
                  <select
                    value={activeChapter.id}
                    onChange={(e) => handleSelectChapter(e.target.value)}
                    className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-sm font-semibold text-white focus:outline-none focus:border-indigo-500"
                  >
                    {state.chapters.map((ch) => (
                      <option key={ch.id} value={ch.id}>
                        {ch.label}
                        {ch.title && ch.title !== ch.label ? `: ${ch.title}` : ''} ({ch.scenes.length} sc)
                      </option>
                    ))}
                  </select>

                  <input
                    type="text"
                    value={activeChapter.purpose}
                    onChange={(e) => updateChapter(activeChapter.id, { purpose: e.target.value })}
                    placeholder="Chapter Purpose / Arc Goal (auto-filled from Story Thread or type here)..."
                    className="flex-1 min-w-[220px] bg-slate-950/70 border border-slate-800 rounded-lg px-3 py-1.5 text-xs sm:text-sm text-slate-200 placeholder:text-slate-500 focus:outline-none focus:border-indigo-500"
                  />
                </div>

                <div className="flex flex-wrap items-center gap-1.5">
                  <button
                    onClick={handleGenerateChapter}
                    disabled={Boolean(loadingStatus) || activeChapter.scenes.every((sc) => sc.lines.length > 0) || activeChapter.scenes.length === 0}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-200 border border-emerald-500/40 disabled:opacity-40 transition"
                    title="Builds a world-state check for each empty scene, then drafts and checks every scene whose check you approved"
                    data-testid="generate-chapter"
                  >
                    <Sparkles className="w-3.5 h-3.5" />
                    Generate Chapter
                  </button>
                  {chapterRun?.running && (
                    <button
                      onClick={() => { chapterStopRef.current = true; }}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-rose-600/20 hover:bg-rose-600/30 text-rose-200 border border-rose-500/40 transition"
                      data-testid="stop-chapter"
                    >
                      Stop after this scene
                    </button>
                  )}
                  <button
                    onClick={handleAutoFillChapterFromVault}
                    disabled={Boolean(loadingStatus)}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold bg-indigo-600/20 hover:bg-indigo-600/30 text-indigo-200 border border-indigo-500/40 disabled:opacity-40 transition"
                    title="Read story-thread.md and populate this chapter's real scenes"
                  >
                    <Wand2 className="w-3.5 h-3.5" />
                    Auto-Fill from Story Thread
                  </button>
                  <button
                    onClick={() => setPasteModalOpen(true)}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition"
                  >
                    <ClipboardPaste className="w-3.5 h-3.5" />
                    Paste Script
                  </button>
                </div>
              </div>

              {chapterRun && !chapterRun.running && (
                <div className="mt-2.5 pt-2.5 border-t border-slate-800/80 flex items-start justify-between gap-3 text-xs" data-testid="chapter-summary">
                  <div className="text-slate-200">
                    <span className="font-semibold">
                      {chapterRun.chapterLabel}: {chapterRun.passed} of {chapterRun.total} scene{chapterRun.total === 1 ? '' : 's'} passed the Checker
                    </span>
                    {chapterRun.stopped && <span className="text-amber-300"> (stopped early)</span>}
                    {chapterRun.aborted && <span className="text-rose-300"> (aborted after errors)</span>}
                    {chapterRun.failed.length > 0 && (
                      <div className="mt-1 text-amber-200">
                        Still failing: {chapterRun.failed.map((f) => (f.note ? `${f.id} (${f.note})` : f.id)).join(', ')}
                      </div>
                    )}
                  </div>
                  <button onClick={() => setChapterRun(null)} className="text-slate-400 hover:text-white" aria-label="Dismiss summary">x</button>
                </div>
              )}

              {/* Row 2: Scene Selector Strip (shown when scenes exist) */}
              {activeChapter.scenes.length > 0 && (
                <div className="pt-2.5 border-t border-slate-800/80 flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-1.5">
                    {activeChapter.scenes.map((sc, idx) => {
                      const isSelected = sc.id === activeScene?.id;
                      return (
                        <div
                          key={sc.id}
                          className={`inline-flex items-center rounded-lg border text-xs transition ${
                            isSelected
                              ? 'bg-indigo-600/25 border-indigo-400 text-white'
                              : 'bg-slate-950 border-slate-800 text-slate-400 hover:text-slate-200 hover:border-slate-700'
                          }`}
                        >
                          <button
                            onClick={() => {
                              setState((prev) => ({ ...prev, activeSceneId: sc.id }));
                              setHighlightedLineIdx(null);
                            }}
                            className="px-2.5 py-1 font-medium flex items-center gap-1.5"
                          >
                            <span className="font-mono text-[10px] opacity-75">{sc.sceneId}</span>
                            <span className="max-w-[140px] truncate">{sc.title}</span>
                            <span className="text-[10px] px-1 rounded bg-slate-900 text-slate-400">
                              {sc.lines.length}L
                            </span>
                          </button>
                          {isSelected && (
                            <div className="flex items-center pr-1 gap-0.5 border-l border-indigo-500/30 pl-1">
                              <button
                                onClick={() => handleReorderScene(sc.id, -1)}
                                disabled={idx === 0}
                                className="p-0.5 text-slate-300 hover:text-white disabled:opacity-25"
                                title="Move Earlier"
                              >
                                <ArrowLeft className="w-3 h-3" />
                              </button>
                              <button
                                onClick={() => handleReorderScene(sc.id, 1)}
                                disabled={idx === activeChapter.scenes.length - 1}
                                className="p-0.5 text-slate-300 hover:text-white disabled:opacity-25"
                                title="Move Later"
                              >
                                <ArrowRight className="w-3 h-3" />
                              </button>
                              <button
                                onClick={() => handleDeleteScene(sc.id)}
                                className="p-0.5 text-slate-400 hover:text-rose-400"
                                title="Delete Scene"
                              >
                                <Trash2 className="w-3 h-3" />
                              </button>
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>

                  <div className="flex items-center gap-1.5">
                    <button
                      onClick={handleAddScene}
                      className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700"
                    >
                      <Plus className="w-3.5 h-3.5" /> Scene
                    </button>
                    <button
                      onClick={handleDuplicateScene}
                      className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700"
                    >
                      <Copy className="w-3 h-3" /> Duplicate
                    </button>
                  </div>
                </div>
              )}
            </div>

            {/* EMPTY CHAPTER STATE (NO FAKE PLACEHOLDERS!) */}
            {!activeScene ? (
              <div className="bg-slate-900/50 border border-dashed border-slate-800 rounded-2xl p-10 text-center max-w-2xl mx-auto my-8 space-y-5">
                <div className="w-12 h-12 rounded-2xl bg-indigo-500/15 border border-indigo-500/30 flex items-center justify-center mx-auto">
                  <Clapperboard className="w-6 h-6 text-indigo-400" />
                </div>
                <div className="space-y-1.5">
                  <h2 className="text-lg font-bold text-white">
                    {activeChapter.label} has no scenes yet
                  </h2>
                  <p className="text-sm text-slate-400 max-w-md mx-auto">
                    Start from your real canon instead of blank placeholders. Pull this chapter’s scenes straight from your loaded Story Thread, paste an existing Workshop script, or add a scene manually.
                  </p>
                </div>

                <div className="flex flex-wrap items-center justify-center gap-2.5 pt-1">
                  <button
                    onClick={handleAutoFillChapterFromVault}
                    disabled={Boolean(loadingStatus)}
                    className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-semibold bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white shadow-lg shadow-indigo-950 transition"
                  >
                    <Wand2 className="w-4 h-4" />
                    Auto-Fill from Story Thread
                  </button>
                  <button
                    onClick={() => setPasteModalOpen(true)}
                    className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-semibold bg-slate-800 hover:bg-slate-700 text-slate-100 border border-slate-700 transition"
                  >
                    <ClipboardPaste className="w-4 h-4" />
                    Paste Workshop Script
                  </button>
                  <button
                    onClick={handleAddScene}
                    className="inline-flex items-center gap-1.5 px-4 py-2.5 rounded-xl text-sm font-medium bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-800 transition"
                  >
                    <Plus className="w-4 h-4" />
                    Blank Scene
                  </button>
                </div>
              </div>
            ) : (
              /* 2-PANE WRITERS' ROOM LAYOUT */
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
                {/* LEFT PANE: TABBED INSPECTOR (BLUEPRINT vs TONE & RULES) */}
                <aside className="lg:col-span-4 bg-slate-900/70 border border-slate-800 rounded-xl overflow-hidden lg:sticky lg:top-16">
                  <div className="grid grid-cols-2 bg-slate-900 border-b border-slate-800">
                    <button
                      onClick={() => setLeftPaneTab('blueprint')}
                      className={`py-2.5 text-xs font-semibold flex items-center justify-center gap-1.5 border-b-2 transition ${
                        leftPaneTab === 'blueprint'
                          ? 'border-indigo-400 text-white bg-slate-900/80'
                          : 'border-transparent text-slate-400 hover:text-slate-200'
                      }`}
                    >
                      <Compass className="w-3.5 h-3.5" /> Scene Blueprint
                    </button>
                    <button
                      onClick={() => setLeftPaneTab('tone')}
                      className={`py-2.5 text-xs font-semibold flex items-center justify-center gap-1.5 border-b-2 transition ${
                        leftPaneTab === 'tone'
                          ? 'border-violet-400 text-white bg-slate-900/80'
                          : 'border-transparent text-slate-400 hover:text-slate-200'
                      }`}
                    >
                      <Sliders className="w-3.5 h-3.5" /> Tone & Rules
                    </button>
                  </div>

                  {/* BLUEPRINT INSPECTOR TAB */}
                  {leftPaneTab === 'blueprint' && (
                    <div className="p-4 space-y-4 max-h-[calc(100vh-140px)] overflow-y-auto">
                      <div className="grid grid-cols-2 gap-2.5">
                        <div className="col-span-2">
                          <label className="text-[11px] font-semibold uppercase text-slate-400">
                            Scene Title
                          </label>
                          <input
                            type="text"
                            value={activeScene.title}
                            onChange={(e) => updateActiveScene({ title: e.target.value })}
                            className="mt-1 w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-sm text-white focus:outline-none focus:border-indigo-500"
                          />
                        </div>
                        <div>
                          <label className="text-[11px] font-semibold uppercase text-slate-400">
                            Scene ID
                          </label>
                          <input
                            type="text"
                            value={activeScene.sceneId}
                            onChange={(e) => updateActiveScene({ sceneId: e.target.value })}
                            placeholder="ch1_s1"
                            className="mt-1 w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs font-mono text-indigo-300 focus:outline-none focus:border-indigo-500"
                          />
                        </div>
                        <div>
                          <label className="text-[11px] font-semibold uppercase text-slate-400">
                            Map ID
                          </label>
                          <input
                            type="text"
                            value={activeScene.mapId}
                            onChange={(e) => updateActiveScene({ mapId: e.target.value })}
                            placeholder="grands"
                            className="mt-1 w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs font-mono text-slate-200 focus:outline-none focus:border-indigo-500"
                          />
                        </div>
                        <div className="col-span-2">
                          <label className="text-[11px] font-semibold uppercase text-slate-400">
                            Location
                          </label>
                          <input
                            type="text"
                            value={activeScene.location}
                            onChange={(e) => updateActiveScene({ location: e.target.value })}
                            placeholder="Exact in-game location..."
                            className="mt-1 w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs sm:text-sm text-slate-200 focus:outline-none focus:border-indigo-500"
                          />
                        </div>
                      </div>

                      {/* Required Speakers */}
                      <div>
                        <label className="text-[11px] font-semibold uppercase text-slate-400">
                          Required Speakers
                        </label>
                        <div className="mt-1.5 flex flex-wrap gap-1.5">
                          {(activeScene.requiredSpeakers || []).map((sp) => (
                            <span
                              key={sp}
                              className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs bg-indigo-500/20 text-indigo-200 border border-indigo-500/40"
                            >
                              {sp}
                              <button
                                onClick={() =>
                                  updateActiveScene({
                                    requiredSpeakers: activeScene.requiredSpeakers.filter(
                                      (x) => x !== sp
                                    ),
                                  })
                                }
                              >
                                <X className="w-3 h-3" />
                              </button>
                            </span>
                          ))}
                        </div>
                        <input
                          type="text"
                          value={speakerInput}
                          onChange={(e) => setSpeakerInput(e.target.value)}
                          onKeyDown={(e) => {
                            if (e.key === 'Enter' && speakerInput.trim()) {
                              e.preventDefault();
                              const name = speakerInput.trim();
                              if (!activeScene.requiredSpeakers.includes(name)) {
                                updateActiveScene({
                                  requiredSpeakers: [...activeScene.requiredSpeakers, name],
                                });
                              }
                              setSpeakerInput('');
                            }
                          }}
                          placeholder="+ Type speaker & press Enter"
                          className="mt-1.5 w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1 text-xs text-white focus:outline-none focus:border-indigo-500"
                        />
                        <div className="mt-1.5 flex flex-wrap gap-1">
                          {QUICK_CAST.filter(
                            (c) => !(activeScene.requiredSpeakers || []).includes(c)
                          )
                            .slice(0, 7)
                            .map((c) => (
                              <button
                                key={c}
                                onClick={() =>
                                  updateActiveScene({
                                    requiredSpeakers: [...(activeScene.requiredSpeakers || []), c],
                                  })
                                }
                                className="text-[10px] px-1.5 py-0.5 rounded bg-slate-950 hover:bg-slate-800 text-slate-400 border border-slate-800"
                              >
                                + {c}
                              </button>
                            ))}
                        </div>
                      </div>

                      {/* Comic Premise */}
                      <div className="space-y-1">
                        <label className="text-[11px] font-semibold uppercase text-amber-300">
                          Comic Premise (The 1 Funny Situation)
                        </label>
                        <textarea
                          value={activeScene.comicPremise || ''}
                          onChange={(e) => updateActiveScene({ comicPremise: e.target.value })}
                          rows={3}
                          placeholder="1-sentence comic engine for this scene (what makes this interaction funny before any dialogue is written)..."
                          className="w-full bg-slate-950 border border-amber-500/30 rounded-lg p-2 text-xs text-slate-100 placeholder:text-slate-500 focus:outline-none focus:border-amber-400"
                        />
                      </div>

                      {/* Mandatory Beats */}
                      <div className="space-y-1.5">
                        <div className="flex items-center justify-between">
                          <label className="text-[11px] font-semibold uppercase text-slate-400">
                            Mandatory Story Beats
                          </label>
                          <button
                            onClick={() =>
                              updateActiveScene({
                                mandatoryBeats: [...(activeScene.mandatoryBeats || []), ''],
                              })
                            }
                            className="text-[11px] text-indigo-400 hover:text-indigo-300"
                          >
                            + Add Beat
                          </button>
                        </div>
                        {(activeScene.mandatoryBeats || []).map((beat, idx) => (
                          <div key={idx} className="flex items-center gap-1">
                            <span className="text-[10px] font-mono text-slate-500 w-4">
                              {idx + 1}.
                            </span>
                            <input
                              type="text"
                              value={beat}
                              onChange={(e) => {
                                const next = [...activeScene.mandatoryBeats];
                                next[idx] = e.target.value;
                                updateActiveScene({ mandatoryBeats: next });
                              }}
                              placeholder="Required beat..."
                              className="flex-1 bg-slate-950 border border-slate-800 rounded-md px-2 py-1 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
                            />
                            <button
                              onClick={() => {
                                const next = activeScene.mandatoryBeats.filter((_, i) => i !== idx);
                                updateActiveScene({ mandatoryBeats: next.length ? next : [''] });
                              }}
                              className="text-slate-500 hover:text-rose-400 p-0.5"
                            >
                              <X className="w-3 h-3" />
                            </button>
                          </div>
                        ))}
                      </div>

                      {/* Knowledge Gate */}
                      <div className="space-y-1">
                        <div className="flex items-center justify-between">
                          <label className="text-[11px] font-semibold uppercase text-slate-400">
                            Knowledge Gate Carry-In
                          </label>
                          <button
                            onClick={handleAutoPullKnowledgeGate}
                            className="text-[11px] text-emerald-400 hover:text-emerald-300 inline-flex items-center gap-1"
                          >
                            <RefreshCw className="w-3 h-3" /> Pull Prior
                          </button>
                        </div>
                        <textarea
                          value={activeScene.knowledgeGate}
                          onChange={(e) => updateActiveScene({ knowledgeGate: e.target.value })}
                          rows={3}
                          placeholder="Facts witnessed on-screen so far..."
                          className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
                        />
                      </div>

                      {/* Segue & Triggers */}
                      <div className="space-y-2.5 pt-2 border-t border-slate-800/80">
                        <div>
                          <label className="text-[11px] font-semibold uppercase text-slate-400">
                            Physical Segue to Next Scene
                          </label>
                          <input
                            type="text"
                            value={activeScene.physicalSegue}
                            onChange={(e) => updateActiveScene({ physicalSegue: e.target.value })}
                            placeholder="Exact physical transition out..."
                            className="mt-1 w-full bg-slate-950 border border-slate-800 rounded-lg px-2.5 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
                          />
                        </div>
                        <div className="grid grid-cols-1 gap-2">
                          <div className="flex items-center gap-2">
                            <Swords className="w-3.5 h-3.5 text-rose-400 shrink-0" />
                            <input
                              type="text"
                              value={activeScene.triggers?.combatEncounter || ''}
                              onChange={(e) =>
                                updateActiveScene({
                                  triggers: { ...activeScene.triggers, combatEncounter: e.target.value },
                                })
                              }
                              placeholder="Optional Combat Encounter..."
                              className="flex-1 bg-slate-950 border border-slate-800 rounded-md px-2 py-1 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
                            />
                          </div>
                          <div className="flex items-center gap-2">
                            <MessageSquare className="w-3.5 h-3.5 text-sky-400 shrink-0" />
                            <input
                              type="text"
                              value={activeScene.triggers?.textMessageBeat || ''}
                              onChange={(e) =>
                                updateActiveScene({
                                  triggers: { ...activeScene.triggers, textMessageBeat: e.target.value },
                                })
                              }
                              placeholder="Optional Text Message Beat..."
                              className="flex-1 bg-slate-950 border border-slate-800 rounded-md px-2 py-1 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
                            />
                          </div>
                          <div className="flex items-center gap-2">
                            <Maximize2 className="w-3.5 h-3.5 text-amber-400 shrink-0" />
                            <input
                              type="text"
                              value={activeScene.triggers?.closeupScreen || ''}
                              onChange={(e) =>
                                updateActiveScene({
                                  triggers: { ...activeScene.triggers, closeupScreen: e.target.value },
                                })
                              }
                              placeholder="Optional Close-Up Screen..."
                              className="flex-1 bg-slate-950 border border-slate-800 rounded-md px-2 py-1 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
                            />
                          </div>
                        </div>
                      </div>

                      {/* STEP 1 OUTPUT: world-state check per conversation (trigger) */}
                      <div className="space-y-2 pt-2 border-t border-slate-800/80" data-testid="blueprint-check">
                        <div className="flex items-center justify-between gap-2">
                          <label className="text-[11px] font-semibold uppercase text-sky-300">
                            World-State Check ({activeScene.blueprintCheck?.triggers?.length || 0} conversations)
                          </label>
                          {activeScene.blueprintCheck?.triggers?.length > 0 && (
                            <button
                              onClick={() =>
                                updateActiveScene((sc) => ({
                                  ...sc,
                                  blueprintCheck: { ...sc.blueprintCheck, approved: !sc.blueprintCheck.approved },
                                }))
                              }
                              data-testid="approve-blueprint"
                              className={`text-[11px] px-2 py-1 rounded-md border font-semibold transition ${
                                activeScene.blueprintCheck.approved
                                  ? 'bg-emerald-500/20 text-emerald-200 border-emerald-500/40 hover:bg-emerald-500/30'
                                  : 'bg-sky-500/20 text-sky-100 border-sky-500/40 hover:bg-sky-500/30'
                              }`}
                            >
                              {activeScene.blueprintCheck.approved ? 'Approved (tap to unapprove)' : 'Approve for Writer'}
                            </button>
                          )}
                        </div>
                        {!activeScene.blueprintCheck?.triggers?.length ? (
                          <p className="text-[11px] text-slate-500">
                            Click <strong>1. World-State Check</strong> to build it. It lists where each conversation happens, who is there and why, what is already known, the one new beat and where the player goes next. No dialogue.
                          </p>
                        ) : (
                          activeScene.blueprintCheck.triggers.map((t, ti) => (
                            <div key={t.id} className="rounded-lg border border-slate-800 bg-slate-950/60 p-2 space-y-1.5">
                              <div className="flex items-center gap-2">
                                <span className="text-[10px] font-mono text-slate-500">{ti + 1}.</span>
                                <input
                                  type="text"
                                  value={t.title}
                                  onChange={(e) => updateTrigger(t.id, { title: e.target.value })}
                                  className="flex-1 bg-slate-950 border border-slate-800 rounded-md px-2 py-1 text-xs font-semibold text-white focus:outline-none focus:border-sky-500"
                                />
                                {t.drafted && (
                                  <span className="text-[10px] px-1.5 py-0.5 rounded bg-emerald-500/15 text-emerald-300">drafted</span>
                                )}
                              </div>
                              {BLUEPRINT_FIELDS.map(([key, label]) => (
                                <div key={key}>
                                  <label className="text-[10px] uppercase text-slate-500">{label}</label>
                                  <textarea
                                    value={t[key]}
                                    onChange={(e) => updateTrigger(t.id, { [key]: e.target.value })}
                                    rows={2}
                                    className="w-full bg-slate-950 border border-slate-800 rounded-md p-1.5 text-xs text-slate-200 focus:outline-none focus:border-sky-500"
                                  />
                                </div>
                              ))}
                            </div>
                          ))
                        )}
                      </div>
                    </div>
                  )}

                  {/* TONE & RULES INSPECTOR TAB */}
                  {leftPaneTab === 'tone' && (
                    <div className="p-4 space-y-4 max-h-[calc(100vh-140px)] overflow-y-auto">
                      {[
                        { key: 'humorDensity', label: 'Humor Density / Joke Rate', minL: 'Dry', maxL: 'Dense' },
                        { key: 'banterSpeed', label: 'Banter Speed & Tightness', minL: 'Unhurried', maxL: 'Snappy' },
                        { key: 'groundedVsGoofy', label: 'Grounded vs. Goofy', minL: 'Grounded', maxL: 'Goofy' },
                        { key: 'sentimentWarmth', label: 'Sentiment / Warmth', minL: 'Unsentimental', maxL: 'Warm' },
                      ].map((s) => (
                        <div key={s.key} className="space-y-1">
                          <div className="flex items-center justify-between">
                            <span className="text-xs font-medium text-slate-200">{s.label}</span>
                            <span className="text-xs font-mono font-bold text-indigo-300">
                              {activeScene.sliders[s.key]}/10
                            </span>
                          </div>
                          <input
                            type="range"
                            min={0}
                            max={10}
                            value={activeScene.sliders[s.key]}
                            onChange={(e) =>
                              updateActiveScene({
                                sliders: { ...activeScene.sliders, [s.key]: Number(e.target.value) },
                              })
                            }
                            className="w-full accent-indigo-500"
                          />
                          <div className="flex justify-between text-[10px] text-slate-500">
                            <span>{s.minL}</span>
                            <span>{s.maxL}</span>
                          </div>
                        </div>
                      ))}

                      <div className="pt-2 border-t border-slate-800 space-y-2">
                        <label className="text-xs font-medium text-slate-200 block">
                          Target Spoken Line Count
                        </label>
                        <div className="flex items-center gap-2">
                          <input
                            type="number"
                            min={1}
                            max={LINE_CAP_CEILING}
                            value={activeScene.sliders.minLines}
                            onChange={(e) =>
                              updateActiveScene({
                                sliders: {
                                  ...activeScene.sliders,
                                  minLines: Math.max(1, Number(e.target.value) || 1),
                                },
                              })
                            }
                            className="w-20 bg-slate-950 border border-slate-700 rounded-lg px-2 py-1 text-sm font-mono text-white text-center"
                          />
                          <span className="text-xs text-slate-500">to</span>
                          <input
                            type="number"
                            min={1}
                            max={activeScene.turningPoint ? LINE_CAP_CEILING : LINE_CAP_STANDARD}
                            value={activeScene.sliders.maxLines}
                            onChange={(e) =>
                              updateActiveScene({
                                sliders: {
                                  ...activeScene.sliders,
                                  maxLines: Math.min(
                                    activeScene.turningPoint ? LINE_CAP_CEILING : LINE_CAP_STANDARD,
                                    Math.max(activeScene.sliders.minLines, Number(e.target.value) || 1)
                                  ),
                                },
                              })
                            }
                            className="w-20 bg-slate-950 border border-slate-700 rounded-lg px-2 py-1 text-sm font-mono text-white text-center"
                          />
                        </div>
                        <label className="flex items-start gap-2 text-[11px] text-slate-400">
                          <input
                            type="checkbox"
                            data-testid="turning-point"
                            checked={!!activeScene.turningPoint}
                            disabled={
                              !activeScene.turningPoint &&
                              activeChapter.scenes.some((x) => x.turningPoint && x.id !== activeScene.id)
                            }
                            onChange={(e) =>
                              updateActiveScene({
                                turningPoint: e.target.checked,
                                sliders: {
                                  ...activeScene.sliders,
                                  maxLines: e.target.checked
                                    ? activeScene.sliders.maxLines
                                    : Math.min(activeScene.sliders.maxLines, LINE_CAP_STANDARD),
                                },
                              })
                            }
                            className="mt-0.5 accent-indigo-500"
                          />
                          <span>
                            Chapter turning point (7 to 8 lines allowed, once per chapter). Everything else is capped at 6; most
                            scenes should be 2 to 4.
                          </span>
                        </label>
                      </div>

                      <div className="space-y-1">
                        <label className="text-xs font-medium text-slate-200 block">
                          Director Notes (Overrides Reference Defaults)
                        </label>
                        <textarea
                          value={activeScene.sliders.directorNotes}
                          onChange={(e) =>
                            updateActiveScene({
                              sliders: { ...activeScene.sliders, directorNotes: e.target.value },
                            })
                          }
                          rows={3}
                          placeholder="Specific comedic direction or overrides for this scene..."
                          className="w-full bg-slate-950 border border-slate-800 rounded-lg p-2 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
                        />
                      </div>

                      <div className="pt-2 border-t border-slate-800 space-y-2">
                        <div className="flex items-center justify-between">
                          <span className="text-xs font-medium text-slate-200">
                            Chapter Banned Words
                          </span>
                          <button
                            onClick={() => setSettingsOpen(true)}
                            className="text-[11px] text-indigo-400 hover:text-indigo-300"
                          >
                            Manage
                          </button>
                        </div>
                        <div className="flex flex-wrap gap-1.5">
                          {(state.settings.bannedWords || []).map((word) => {
                            const isActive = activeBannedWords.includes(word);
                            return (
                              <button
                                key={word}
                                onClick={() => {
                                  const disabled = activeChapter.disabledBannedWords || [];
                                  const next = isActive
                                    ? [...disabled, word]
                                    : disabled.filter((w) => w !== word);
                                  updateChapter(activeChapter.id, { disabledBannedWords: next });
                                }}
                                className={`text-[11px] px-2 py-0.5 rounded-full border transition ${
                                  isActive
                                    ? 'bg-rose-500/15 text-rose-300 border-rose-500/40'
                                    : 'bg-slate-950 text-slate-500 border-slate-800 line-through'
                                }`}
                              >
                                {word}
                              </button>
                            );
                          })}
                        </div>
                      </div>
                    </div>
                  )}
                </aside>

                {/* RIGHT MAIN STAGE: CLEAN SCRIPT EDITOR */}
                <section className="lg:col-span-8 space-y-3">
                  {/* Script Action Bar */}
                  <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-3 flex flex-wrap items-center justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-2">
                      <button
                        onClick={handleBuildBlueprintCheck}
                        disabled={Boolean(loadingStatus)}
                        className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs sm:text-sm font-semibold bg-sky-600/20 hover:bg-sky-600/30 disabled:opacity-40 text-sky-200 border border-sky-500/40 transition"
                        title="Step 1: a structured world-state check for each conversation of this scene. No dialogue. You review and approve it in the left panel."
                        data-testid="step-blueprint"
                      >
                        <Compass className="w-4 h-4" />
                        1. World-State Check
                      </button>

                      <button
                        onClick={handleDraftChunk}
                        disabled={Boolean(loadingStatus) || !activeScene.blueprintCheck?.approved}
                        className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs sm:text-sm font-semibold bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white shadow transition"
                        title="Step 2: write the next conversations strictly from the approved world-state check. Needs the three required vault docs."
                        data-testid="step-draft"
                      >
                        <Sparkles className="w-4 h-4" />
                        2. Draft Next {chunkSize}
                      </button>

                      <select
                        value={chunkSize}
                        onChange={(e) => setChunkSize(Number(e.target.value))}
                        disabled={Boolean(loadingStatus)}
                        title="How many conversations the Writer drafts per call"
                        data-testid="chunk-size"
                        className="bg-slate-950 border border-slate-800 rounded-lg px-1.5 py-2 text-xs text-slate-300 focus:outline-none focus:border-indigo-500"
                      >
                        <option value={3}>3 at a time</option>
                        <option value={4}>4 at a time</option>
                      </select>

                      <button
                        onClick={handleRunChecker}
                        disabled={Boolean(loadingStatus) || activeScene.lines.length === 0}
                        className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs sm:text-sm font-semibold bg-amber-600/20 hover:bg-amber-600/30 disabled:opacity-40 text-amber-200 border border-amber-500/40 transition"
                        title="Step 3: a fresh-context auditor that has not seen the Writer's prompt. Checks physical facts, repeats, non-sequiturs, warmth and clumped joins."
                        data-testid="step-checker"
                      >
                        <ShieldCheck className="w-4 h-4" />
                        3. Run Checker
                      </button>

                      <button
                        onClick={() => setSettingsOpen(true)}
                        type="button"
                        title="Click to switch Writer model in API Settings"
                        className={`inline-flex items-center gap-1 px-2.5 py-2 rounded-lg text-[11px] font-mono font-semibold border transition ${
                          genModelId.includes('carbon')
                            ? 'bg-rose-500/15 text-rose-200 border-rose-500/40 hover:bg-rose-500/25'
                            : 'bg-emerald-500/15 text-emerald-200 border-emerald-500/40 hover:bg-emerald-500/25'
                        }`}
                      >
                        <span>Writer: {genModelId || 'unset'}</span>
                      </button>

                      <button
                        onClick={handleSurgicalRegenerate}
                        disabled={Boolean(loadingStatus) || activeScene.lines.length === 0}
                        className="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg text-xs sm:text-sm font-semibold bg-violet-600/20 hover:bg-violet-600/30 disabled:opacity-40 text-violet-200 border border-violet-500/40 transition"
                      >
                        <Zap className="w-4 h-4 text-violet-400" />
                        Rewrite {flaggedCount > 0 ? `${flaggedCount} Flagged` : 'Unlocked'}
                      </button>

                      <input
                        type="text"
                        value={epNote}
                        onChange={(e) => setEpNote(e.target.value)}
                        disabled={Boolean(loadingStatus)}
                        placeholder="EP Note (one run only)"
                        maxLength={300}
                        data-testid="ep-note"
                        title="A one-line instruction for the Writer. Used as the top-priority instruction on the next Generate Scene or Rewrite, then cleared."
                        className="w-48 sm:w-64 px-2.5 py-2 rounded-lg text-xs bg-slate-950 border border-amber-500/40 text-amber-100 placeholder-slate-500 focus:outline-none focus:border-amber-400"
                      />

                      <button
                        onClick={() =>
                          updateActiveScene((sc) => ({
                            ...sc,
                            lines: [
                              ...sc.lines,
                              {
                                id: uid('line'),
                                type: 'dialogue',
                                speaker: activeScene.requiredSpeakers?.[0] || 'Tom',
                                mood: 'none',
                                text: '',
                                locked: false,
                                flags: [],
                                customNote: '',
                              },
                            ],
                          }))
                        }
                        className="inline-flex items-center gap-1 px-2.5 py-2 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700"
                      >
                        <Plus className="w-3.5 h-3.5" /> Line
                      </button>
                    </div>

                    <div className="flex items-center gap-1.5">
                      <History className="w-3.5 h-3.5 text-slate-500" />
                      <select
                        value=""
                        onChange={(e) => {
                          const snapId = e.target.value;
                          if (!snapId) return;
                          const snap = (activeScene.history || []).find((h) => h.id === snapId);
                          if (!snap) return;
                          updateActiveScene((sc) => ({
                            ...sc,
                            history: pushSceneSnapshot(sc, 'Before Restore'),
                            lines: JSON.parse(JSON.stringify(snap.lines)),
                          }));
                          showToast(`Restored "${snap.label}".`);
                        }}
                        className="bg-slate-950 border border-slate-800 rounded-lg px-2 py-1.5 text-xs text-slate-300 focus:outline-none focus:border-indigo-500"
                      >
                        <option value="">History ({(activeScene.history || []).length})</option>
                        {(activeScene.history || []).map((h) => (
                          <option key={h.id} value={h.id}>
                            {h.timestamp} · {h.label} ({h.lines.length}L)
                          </option>
                        ))}
                      </select>
                    </div>
                  </div>

                  {/* Script Line Cards */}
                  {activeScene.lines.length === 0 ? (
                    <div className="bg-slate-900/40 border border-dashed border-slate-800 rounded-xl p-10 text-center space-y-2">
                      <p className="text-sm font-medium text-slate-300">
                        Ready to write <span className="font-mono text-indigo-300">{activeScene.sceneId}</span>
                      </p>
                      <p className="text-xs text-slate-500 max-w-md mx-auto">
                        Review the Blueprint & Tone sliders on the left, then run <strong>1. World-State Check</strong>, approve it in the left panel, and click <strong>2. Draft Next</strong>. <strong>Paste Script</strong> and <strong>+ Line</strong> still work.
                      </p>
                    </div>
                  ) : (
                    <div className="space-y-2.5">
                      {activeScene.qa && (
                        <details
                          className={`rounded-xl border px-3 py-2 text-xs ${
                            activeScene.qa.passed
                              ? 'bg-emerald-950/30 border-emerald-500/30 text-emerald-200'
                              : 'bg-amber-950/30 border-amber-500/30 text-amber-200'
                          }`}
                        >
                          <summary className="cursor-pointer select-none font-semibold flex flex-wrap items-center gap-x-3 gap-y-1">
                            <span>
                              {activeScene.qa.score == null
                                ? activeScene.qa.mode === 'checker'
                                  ? activeScene.qa.passed
                                    ? 'Checker passed'
                                    : 'Checker: needs a look'
                                  : activeScene.qa.passed
                                  ? 'Linter clean (Checker not run)'
                                  : 'Linter: needs a look'
                                : activeScene.qa.passed
                                ? 'QA passed'
                                : 'QA: needs a look'}
                            </span>
                            {activeScene.qa.score != null && (
                              <span className="font-mono">Score {activeScene.qa.score}/10</span>
                            )}
                            <span className="font-mono">{(activeScene.qa.notes || []).length} note{(activeScene.qa.notes || []).length === 1 ? '' : 's'}</span>
                          </summary>
                          <ul className="mt-2 space-y-1 list-disc pl-5 text-slate-300">
                            {(activeScene.qa.notes || []).length === 0 ? (
                              <li>No remaining notes.</li>
                            ) : (
                              activeScene.qa.notes.map((n, i) => <li key={i}>{n}</li>)
                            )}
                          </ul>
                          {activeScene.qa.passed === false && (
                            <button
                              onClick={handleFixRemainingIssues}
                              disabled={Boolean(loadingStatus)}
                              className="mt-2.5 inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-amber-500/20 hover:bg-amber-500/30 border border-amber-500/40 text-amber-100 font-semibold disabled:opacity-50 transition"
                            >
                              <Wand2 className="w-3.5 h-3.5" />
                              Fix Remaining Issues
                            </button>
                          )}
                        </details>
                      )}
                      {activeScene.lines.map((line, idx) => {
                        const warnings = lintLine(line, activeBannedWords);
                        const charLen = (line.text || '').length;
                        const isHighlighted = highlightedLineIdx === idx;
                        const flagDrawerOpen = Boolean(expandedFlagLineIds[line.id]);
                        const hasFeedback =
                          (line.flags && line.flags.length > 0) ||
                          (line.customNote && line.customNote.trim().length > 0);

                        const charBadgeColor =
                          line.type !== 'dialogue'
                            ? 'text-slate-400 bg-slate-800'
                            : charLen <= 115
                            ? 'text-emerald-300 bg-emerald-500/15'
                            : 'text-rose-300 bg-rose-500/15';

                        return (
                          <div
                            key={line.id}
                            id={`line-card-${idx}`}
                            className={`rounded-xl border p-3 transition ${
                              isHighlighted
                                ? 'bg-indigo-950/40 border-indigo-400 ring-2 ring-indigo-500/30'
                                : line.locked
                                ? 'bg-slate-900/90 border-emerald-500/35'
                                : hasFeedback
                                ? 'bg-slate-900/80 border-amber-500/40'
                                : 'bg-slate-900/55 border-slate-800/90'
                            }`}
                          >
                            {/* Clean Single-Row Card Header */}
                            <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
                              <div className="flex flex-wrap items-center gap-1.5">
                                <span className="font-mono text-[11px] font-bold px-1.5 py-0.5 rounded bg-slate-800 text-indigo-300">
                                  L{idx + 1}
                                </span>

                                <select
                                  value={line.type}
                                  onChange={(e) => updateLine(line.id, { type: e.target.value })}
                                  className="bg-slate-950 border border-slate-800 rounded-md px-1.5 py-1 text-xs text-slate-300 focus:outline-none focus:border-indigo-500"
                                >
                                  {ITEM_TYPES.map((t) => (
                                    <option key={t.value} value={t.value}>
                                      {t.label}
                                    </option>
                                  ))}
                                </select>

                                <input
                                  type="text"
                                  list="aot-cast-datalist"
                                  value={line.speaker}
                                  onChange={(e) => updateLine(line.id, { speaker: e.target.value })}
                                  placeholder="Speaker"
                                  className="w-28 bg-slate-950 border border-slate-800 rounded-md px-2 py-1 text-xs font-semibold text-white focus:outline-none focus:border-indigo-500"
                                />

                                <select
                                  value={line.mood || 'none'}
                                  onChange={(e) => updateLine(line.id, { mood: e.target.value })}
                                  className="bg-slate-950 border border-slate-800 rounded-md px-1.5 py-1 text-xs text-slate-400 focus:outline-none focus:border-indigo-500"
                                >
                                  <option value="none">none</option>
                                  <optgroup label="Moods (8)">
                                    {VALID_MOODS.map((m) => (
                                      <option key={m} value={m}>
                                        {m}
                                      </option>
                                    ))}
                                  </optgroup>
                                  <optgroup label="Poses (4)">
                                    {VALID_POSES.map((p) => (
                                      <option key={p} value={p}>
                                        {p}
                                      </option>
                                    ))}
                                  </optgroup>
                                </select>

                                <span className={`text-[11px] font-mono px-1.5 py-0.5 rounded ${charBadgeColor}`}>
                                  {charLen} ch
                                </span>
                              </div>

                              {/* Compact Right Controls */}
                              <div className="flex items-center gap-1">
                                <button
                                  onClick={() => updateLine(line.id, { locked: !line.locked })}
                                  className={`inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs font-medium border transition ${
                                    line.locked
                                      ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/40'
                                      : 'bg-slate-950 text-slate-400 border-slate-800 hover:text-slate-200'
                                  }`}
                                  title="Lock line during Surgical Regenerate"
                                >
                                  {line.locked ? <Lock className="w-3 h-3" /> : <Unlock className="w-3 h-3" />}
                                </button>

                                <button
                                  onClick={() =>
                                    setExpandedFlagLineIds((prev) => ({
                                      ...prev,
                                      [line.id]: !prev[line.id],
                                    }))
                                  }
                                  className={`inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs font-medium border transition ${
                                    hasFeedback || flagDrawerOpen
                                      ? 'bg-amber-500/15 text-amber-300 border-amber-500/40'
                                      : 'bg-slate-950 text-slate-400 border-slate-800 hover:text-slate-200'
                                  }`}
                                  title="Flag line for Surgical Regenerate"
                                >
                                  <Flag className="w-3 h-3" />
                                  <span>
                                    {line.flags.length > 0 ? `Flags (${line.flags.length})` : 'Flag'}
                                  </span>
                                </button>

                                <button
                                  onClick={() => {
                                    updateActiveScene((sc) => {
                                      const next = [...sc.lines];
                                      next.splice(idx + 1, 0, {
                                        id: uid('line'),
                                        type: 'dialogue',
                                        speaker: line.speaker || 'Tom',
                                        mood: 'none',
                                        text: '',
                                        locked: false,
                                        flags: [],
                                        customNote: '',
                                      });
                                      return { ...sc, lines: next };
                                    });
                                  }}
                                  className="p-1.5 rounded-md bg-slate-950 border border-slate-800 text-slate-400 hover:text-indigo-300"
                                  title="Insert Line Below"
                                >
                                  <Plus className="w-3 h-3" />
                                </button>

                                <button
                                  onClick={() =>
                                    updateActiveScene((sc) => ({
                                      ...sc,
                                      lines: sc.lines.filter((l) => l.id !== line.id),
                                    }))
                                  }
                                  className="p-1.5 rounded-md bg-slate-950 border border-slate-800 text-slate-400 hover:text-rose-400"
                                  title="Delete Line"
                                >
                                  <Trash2 className="w-3 h-3" />
                                </button>
                              </div>
                            </div>

                            {/* Clean Script Text Input */}
                            <textarea
                              value={line.text}
                              onChange={(e) => updateLine(line.id, { text: e.target.value })}
                              rows={2}
                              placeholder="Write dialogue or action..."
                              className="w-full bg-slate-950/90 border border-slate-800/80 rounded-lg px-3 py-2 text-sm text-slate-100 leading-relaxed focus:outline-none focus:border-indigo-500 resize-y"
                            />

                            {/* Linter Badges (only when triggered) */}
                            {warnings.length > 0 && (
                              <div className="flex flex-wrap gap-1.5 mt-2">
                                {warnings.map((w, wi) => (
                                  <span
                                    key={wi}
                                    className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-[11px] font-medium border ${
                                      w.severity === 'error'
                                        ? 'bg-rose-500/15 text-rose-300 border-rose-500/30'
                                        : 'bg-amber-500/15 text-amber-300 border-amber-500/30'
                                    }`}
                                  >
                                    <AlertTriangle className="w-3 h-3 shrink-0" />
                                    {w.message}
                                  </span>
                                ))}
                              </div>
                            )}

                            {/* Compact Feedback Summary when drawer collapsed */}
                            {!flagDrawerOpen && hasFeedback && (
                              <div
                                onClick={() =>
                                  setExpandedFlagLineIds((prev) => ({ ...prev, [line.id]: true }))
                                }
                                className="mt-2 flex flex-wrap items-center gap-1.5 text-[11px] text-amber-300/90 cursor-pointer"
                              >
                                {line.flags.map((f) => (
                                  <span
                                    key={f}
                                    className="px-2 py-0.5 rounded-full bg-amber-500/15 border border-amber-500/30"
                                  >
                                    {f}
                                  </span>
                                ))}
                                {line.customNote?.trim() && (
                                  <span className="italic text-slate-400 truncate max-w-xs">
                                    “{line.customNote}”
                                  </span>
                                )}
                              </div>
                            )}

                            {/* Expandable Feedback Drawer */}
                            {flagDrawerOpen && (
                              <div className="mt-2.5 pt-2.5 border-t border-slate-800 space-y-2">
                                <div className="flex flex-wrap gap-1.5">
                                  {FEEDBACK_FLAGS.map((flagName) => {
                                    const selected = (line.flags || []).includes(flagName);
                                    return (
                                      <button
                                        key={flagName}
                                        onClick={() => {
                                          const cur = line.flags || [];
                                          const next = selected
                                            ? cur.filter((f) => f !== flagName)
                                            : [...cur, flagName];
                                          updateLine(line.id, { flags: next });
                                        }}
                                        className={`text-[11px] px-2.5 py-0.5 rounded-full border transition ${
                                          selected
                                            ? 'bg-amber-500/20 text-amber-200 border-amber-400/50 font-medium'
                                            : 'bg-slate-950 text-slate-400 border-slate-800 hover:text-slate-200'
                                        }`}
                                      >
                                        {flagName}
                                      </button>
                                    );
                                  })}
                                </div>
                                <input
                                  type="text"
                                  value={line.customNote || ''}
                                  onChange={(e) =>
                                    updateLine(line.id, { customNote: e.target.value })
                                  }
                                  placeholder="Custom note for Surgical Regenerate (e.g. 'Make Grace drier here')..."
                                  className="w-full bg-slate-950 border border-slate-800 rounded-md px-2.5 py-1.5 text-xs text-slate-200 placeholder:text-slate-600 focus:outline-none focus:border-amber-500/50"
                                />
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  )}
                </section>
              </div>
            )}

            <datalist id="aot-cast-datalist">
              {QUICK_CAST.map((c) => (
                <option key={c} value={c} />
              ))}
            </datalist>
          </div>
        )}

        {/* ================================================================ */}
        {/* TAB 3: DUAL NARRATIVE CHECKERS                                   */}
        {/* ================================================================ */}
        {activeTab === 'checkers' && activeChapter && (
          <div className="space-y-5">
            <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4 flex flex-wrap items-center justify-between gap-4">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <h2 className="text-base font-semibold text-white">Narrative Audits</h2>
                  <span className="text-xs font-mono px-2 py-0.5 rounded bg-slate-800 text-indigo-300">
                    Audit Model: {auditModelId || 'Not set'}
                  </span>
                </div>
                <p className="text-xs text-slate-400">
                  Coherence Audit grades <strong>{activeChapter.label}</strong> ({activeChapter.scenes.length} scene
                  {activeChapter.scenes.length === 1 ? '' : 's'}); Tie-In Audit reads every populated chapter ({state.chapters.filter((c) => c.scenes.length > 0).length}). Click any card to jump to it.
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <select
                  value={activeChapter.id}
                  onChange={(e) => handleSelectChapter(e.target.value)}
                  className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-indigo-500"
                >
                  {state.chapters.map((ch) => (
                    <option key={ch.id} value={ch.id}>
                      {ch.label} ({ch.scenes.length} sc)
                    </option>
                  ))}
                </select>

                <button
                  onClick={handleRunTrajectoryAudit}
                  disabled={Boolean(loadingStatus)}
                  className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white transition"
                >
                  <ShieldCheck className="w-4 h-4" />
                  Cross-Chapter Tie-In Audit
                </button>

                <button
                  onClick={handleRunStorylineAudit}
                  disabled={Boolean(loadingStatus)}
                  className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-semibold bg-violet-600 hover:bg-violet-500 disabled:opacity-50 text-white transition"
                >
                  <Compass className="w-4 h-4" />
                  Chapter Coherence Audit
                </button>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
              {/* CROSS-CHAPTER TIE-IN REPORT (trajectory) */}
              <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4 space-y-4">
                <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                  <div>
                    <h3 className="text-sm font-bold text-white flex items-center gap-2">
                      <ShieldCheck className="w-4 h-4 text-indigo-400" />
                      Cross-Chapter Tie-In Audit
                    </h3>
                    {activeTrajectoryReport && (
                      <p className="text-[11px] text-slate-500 mt-0.5">
                        {activeTrajectoryReport.ranAt} · {activeTrajectoryReport.model} · chapters{' '}
                        {(activeTrajectoryReport.chaptersAudited || []).join(', ')}
                      </p>
                    )}
                  </div>
                  {activeTrajectoryReport && <StatusBadge status={activeTrajectoryReport.overallStatus} />}
                </div>

                {!activeTrajectoryReport ? (
                  <div className="py-12 text-center text-slate-500 text-xs">
                    Run <strong>Cross-Chapter Tie-In Audit</strong> to check the escalation curve, the setup and payoff ledger, and cross-chapter contradictions across every populated chapter.
                  </div>
                ) : (
                  <div className="space-y-4">
                    <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">{activeTrajectoryReport.summary}</p>

                    <div className="space-y-1.5">
                      <div className="flex items-center justify-between">
                        <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400">Escalation Curve</h4>
                        <StatusBadge status={activeTrajectoryReport.escalationCurve?.status} />
                      </div>
                      <p className="text-xs text-slate-300 leading-relaxed">{activeTrajectoryReport.escalationCurve?.analysis}</p>
                      {(activeTrajectoryReport.escalationCurve?.chapters || []).map((c, i) => (
                        <div key={i} className="flex items-start gap-2 bg-slate-950/70 border border-slate-800 rounded-lg p-2.5 text-xs">
                          {c.biggerThanPrevious ? (
                            <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                          ) : (
                            <AlertCircle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
                          )}
                          <div>
                            <span className="font-mono text-indigo-300 mr-1.5">Ch {c.chapterNumber}</span>
                            <span className="text-slate-200 font-medium">{c.objectSize}</span>
                            <span className="text-slate-500 ml-1.5">({c.source})</span>
                            {c.note && <p className="text-slate-400 mt-0.5">{c.note}</p>}
                          </div>
                        </div>
                      ))}
                    </div>

                    <div className="space-y-1.5">
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                        Setup & Payoff Ledger ({activeTrajectoryReport.setupPayoffLedger?.length || 0})
                      </h4>
                      {(activeTrajectoryReport.setupPayoffLedger || []).map((l, i) => {
                        const tone =
                          l.status === 'PAID_OFF'
                            ? 'text-emerald-300 bg-emerald-500/15 border-emerald-500/30'
                            : l.status === 'OPEN'
                            ? 'text-sky-300 bg-sky-500/15 border-sky-500/30'
                            : 'text-rose-300 bg-rose-500/15 border-rose-500/30';
                        return (
                          <div key={i} className="bg-slate-950/70 border border-slate-800 rounded-lg p-2.5 text-xs">
                            <div className="flex items-start justify-between gap-2">
                              <span className="text-slate-100 font-medium">{l.clue}</span>
                              <span className={`px-2 py-0.5 rounded-full border text-[10px] font-semibold shrink-0 ${tone}`}>{l.status}</span>
                            </div>
                            <p className="text-slate-400 mt-0.5">
                              Planted: {l.plantedIn || 'n/a'} · Payoff: {l.paidOffIn || 'none'}
                            </p>
                            {l.note && <p className="text-slate-300 mt-0.5">{l.note}</p>}
                            {(l.status === 'DANGLING' || l.status === 'UNEARNED') && l.fix && (
                              <p className="text-emerald-300/90 mt-0.5">Fix: {l.fix}</p>
                            )}
                          </div>
                        );
                      })}
                    </div>

                    <div className="space-y-2">
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                        Contradictions ({activeTrajectoryReport.contradictions?.length || 0})
                      </h4>
                      {(activeTrajectoryReport.contradictions || []).length === 0 && (
                        <p className="text-xs text-slate-500">None found.</p>
                      )}
                      {(activeTrajectoryReport.contradictions || []).map((c, i) => (
                        <button
                          key={i}
                          onClick={() => handleJumpToChapterScene((c.chapterNumbers || [])[0], c.sceneId)}
                          className="w-full text-left bg-slate-950 hover:bg-slate-800/80 border border-slate-800 hover:border-indigo-500/50 rounded-lg p-3 transition"
                        >
                          <div className="flex items-center justify-between gap-2 mb-1">
                            <span className="font-mono text-xs font-bold text-indigo-300">
                              {c.kind} · Ch {(c.chapterNumbers || []).join(' vs ')}
                              {c.sceneId ? ` · ${c.sceneId}` : ''}
                            </span>
                            <span className="text-[11px] text-indigo-400 inline-flex items-center gap-1">
                              Jump <ExternalLink className="w-3 h-3" />
                            </span>
                          </div>
                          <p className="text-xs text-slate-200 font-medium">{c.problem}</p>
                          <p className="text-xs text-emerald-300/90 mt-1">Fix: {c.fix}</p>
                        </button>
                      ))}
                    </div>
                  </div>
                )}
              </div>

              {/* SINGLE-CHAPTER COHERENCE REPORT CARD (storyline) */}
              <div className="bg-slate-900/70 border border-slate-800 rounded-xl p-4 space-y-4">
                <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                  <div>
                    <h3 className="text-sm font-bold text-white flex items-center gap-2">
                      <Compass className="w-4 h-4 text-violet-400" />
                      Chapter Coherence Report Card
                    </h3>
                    {activeStorylineReport && (
                      <p className="text-[11px] text-slate-500 mt-0.5">
                        {activeChapter.label} · {activeStorylineReport.ranAt} · {activeStorylineReport.model}
                      </p>
                    )}
                  </div>
                  {activeStorylineReport && (
                    <div className="flex items-center gap-2">
                      <span className="text-2xl font-bold text-violet-300">
                        {activeStorylineReport.coherenceScore}
                        <span className="text-xs text-slate-500 font-normal">/10</span>
                      </span>
                      <StatusBadge status={activeStorylineReport.overallStatus} />
                    </div>
                  )}
                </div>

                {!activeStorylineReport ? (
                  <div className="py-12 text-center text-slate-500 text-xs">
                    Run <strong>Chapter Coherence Audit</strong> to grade this chapter on mythology alignment, cause and effect, tie-in value and the knowledge gate.
                  </div>
                ) : (
                  <div className="space-y-4">
                    <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">{activeStorylineReport.summary}</p>
                    <div className="space-y-2.5">
                      {[
                        { title: 'Mythology Alignment', data: activeStorylineReport.checks?.mythologyAlignment },
                        { title: 'Internal Cause & Effect', data: activeStorylineReport.checks?.causeAndEffect },
                        { title: 'Tie-In Value', data: activeStorylineReport.checks?.tieInValue },
                        { title: 'Knowledge Gate Check', data: activeStorylineReport.checks?.knowledgeGate },
                      ].map((pillar, i) => (
                        <div key={i} className="bg-slate-950/80 border border-slate-800 rounded-lg p-3">
                          <div className="flex items-center justify-between gap-2 mb-1">
                            <span className="text-xs font-semibold text-white">
                              {pillar.title}
                              <span className="ml-2 font-mono text-slate-400">{pillar.data?.score}/10</span>
                            </span>
                            <StatusBadge status={pillar.data?.status} />
                          </div>
                          <p className="text-xs text-slate-300 leading-relaxed">{pillar.data?.analysis}</p>
                        </div>
                      ))}
                    </div>

                    <div className="space-y-2">
                      <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                        Fix List ({activeStorylineReport.issues?.length || 0})
                      </h4>
                      {(activeStorylineReport.issues || []).length === 0 && (
                        <p className="text-xs text-slate-500">Nothing to fix.</p>
                      )}
                      <ul className="space-y-2">
                        {(activeStorylineReport.issues || []).map((iss, i) => (
                          <li key={i}>
                            <button
                              onClick={() => handleJumpToIssue(iss.sceneId, iss.lineNumber)}
                              className="w-full text-left bg-slate-950 hover:bg-slate-800/80 border border-slate-800 hover:border-violet-500/50 rounded-lg p-3 transition"
                            >
                              <div className="flex items-center justify-between gap-2 mb-1">
                                <span className="font-mono text-xs font-bold text-violet-300">
                                  {iss.sceneId}
                                  {iss.lineNumber > 0 ? ` · L${iss.lineNumber}` : ''} · {iss.check}
                                </span>
                                <span className="text-[11px] text-violet-400 inline-flex items-center gap-1">
                                  Jump <ExternalLink className="w-3 h-3" />
                                </span>
                              </div>
                              <p className="text-xs text-slate-200">
                                <strong>What feels random or broken:</strong> {iss.whatFeelsBroken}
                              </p>
                              <p className="text-xs text-emerald-300/90 mt-1">
                                <strong>Concrete fix:</strong> {iss.concreteFix}
                              </p>
                            </button>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>
        )}

        {/* ================================================================ */}
        {/* TAB 4: EXPORT & WORKSHOP OUTPUT                                  */}
        {/* ================================================================ */}
        {activeTab === 'export' && (
          <div className="space-y-4">
            <div className="bg-slate-900/80 border border-slate-800 rounded-xl p-4 flex flex-wrap items-center justify-between gap-3">
              <div className="flex flex-wrap items-center gap-2">
                {[
                  { id: 'workshop', label: 'Workshop Paste-Back (W <id> <n>)' },
                  { id: 'markdown', label: 'Clean Markdown Script' },
                  { id: 'json', label: 'Full Project JSON' },
                ].map((fmt) => (
                  <button
                    key={fmt.id}
                    onClick={() => setExportFormat(fmt.id)}
                    className={`px-3.5 py-2 rounded-lg text-xs font-semibold border transition ${
                      exportFormat === fmt.id
                        ? 'bg-indigo-600 text-white border-indigo-500'
                        : 'bg-slate-950 text-slate-400 border-slate-800 hover:text-slate-200'
                    }`}
                  >
                    {fmt.label}
                  </button>
                ))}
              </div>

              <div className="flex flex-wrap items-center gap-2">
                {exportFormat !== 'json' && (
                  <select
                    value={exportScope}
                    onChange={(e) => setExportScope(e.target.value)}
                    className="bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
                  >
                    <option value="scene">Current Scene ({activeScene?.sceneId || 'none'})</option>
                    <option value="chapter">Active Chapter ({activeChapter?.label})</option>
                    <option value="all">All Written Chapters</option>
                  </select>
                )}

                <button
                  onClick={handleCopyExport}
                  className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-emerald-600 hover:bg-emerald-500 text-white transition"
                >
                  {copiedKey === exportFormat ? (
                    <>
                      <Check className="w-3.5 h-3.5" /> Copied
                    </>
                  ) : (
                    <>
                      <Copy className="w-3.5 h-3.5" /> Copy
                    </>
                  )}
                </button>

                <button
                  onClick={handleDownloadExport}
                  className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition"
                >
                  <Download className="w-3.5 h-3.5" /> Download
                </button>
              </div>
            </div>

            <div className="bg-slate-900/70 border border-slate-800 rounded-xl overflow-hidden">
              <div className="px-4 py-2.5 bg-slate-900 border-b border-slate-800 flex items-center justify-between text-xs text-slate-400">
                <span className="font-mono">
                  {exportFormat === 'workshop'
                    ? 'Workshop Paste-Back Format'
                    : exportFormat === 'markdown'
                    ? 'Markdown Script Preview'
                    : 'Project JSON Backup (API key excluded)'}
                </span>
                <span>{exportOutput.length.toLocaleString()} chars</span>
              </div>
              <pre className="p-4 text-xs sm:text-sm font-mono text-slate-200 overflow-x-auto max-h-[580px] overflow-y-auto whitespace-pre-wrap leading-relaxed">
                {exportOutput}
              </pre>
            </div>
          </div>
        )}
      </main>

      {/* ================================================================== */}
      {/* PASTE WORKSHOP SCRIPT MODAL                                        */}
      {/* ================================================================== */}
      {pasteModalOpen && (
        <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-700 rounded-2xl max-w-xl w-full shadow-2xl overflow-hidden">
            <div className="flex items-center justify-between px-5 py-4 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <ClipboardPaste className="w-4 h-4 text-indigo-400" />
                <h2 className="text-base font-bold text-white">Paste Existing Script / Workshop Packet</h2>
              </div>
              <button
                onClick={() => setPasteModalOpen(false)}
                className="text-slate-400 hover:text-white p-1"
              >
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="p-5 space-y-3">
              <p className="text-xs text-slate-400">
                Paste a Workshop block (<code className="text-indigo-300">W ch1_s1 6</code> + <code className="text-indigo-300">L1: TOM (tell): ...</code>) or plain <code className="text-indigo-300">SPEAKER: line</code> dialogue. It will parse straight into editable cards with live linting.
              </p>
              <textarea
                value={pasteText}
                onChange={(e) => setPasteText(e.target.value)}
                rows={10}
                placeholder={'W ch1_s1 4\nL1: TOM (tell): ...\nL2: GRACE (unimpressed): ...'}
                className="w-full bg-slate-950 border border-slate-700 rounded-xl p-3 font-mono text-xs text-slate-200 focus:outline-none focus:border-indigo-500"
              />
            </div>
            <div className="px-5 py-3 border-t border-slate-800 flex justify-end gap-2">
              <button
                onClick={() => setPasteModalOpen(false)}
                className="px-3.5 py-1.5 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200"
              >
                Cancel
              </button>
              <button
                onClick={handleImportPastedScript}
                className="px-4 py-1.5 rounded-lg text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white"
              >
                Import Lines
              </button>
            </div>
          </div>
        </div>
      )}

      {/* ================================================================== */}
      {/* API SETTINGS & BANNED WORDS MODAL                                  */}
      {/* ================================================================== */}
      {settingsOpen && (
        <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-700 rounded-2xl max-w-lg w-full max-h-[90vh] overflow-y-auto shadow-2xl">
            <div className="flex items-center justify-between px-5 py-4 border-b border-slate-800">
              <div className="flex items-center gap-2">
                <Key className="w-4 h-4 text-indigo-400" />
                <h2 className="text-base font-bold text-white">API & Linter Settings</h2>
              </div>
              <button
                onClick={() => setSettingsOpen(false)}
                className="text-slate-400 hover:text-white p-1"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="p-5 space-y-5">
              <div>
                <label className="text-xs font-semibold uppercase tracking-wider text-slate-400 block mb-1.5">
                  Gemini API Key (Google AI Studio)
                </label>
                <div className="flex gap-2">
                  <input
                    type={showApiKey ? 'text' : 'password'}
                    value={state.settings.apiKey}
                    onChange={(e) =>
                      setState((prev) => ({
                        ...prev,
                        settings: { ...prev.settings, apiKey: e.target.value },
                      }))
                    }
                    placeholder="AIzaSy..."
                    className="flex-1 bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm font-mono text-white focus:outline-none focus:border-indigo-500"
                  />
                  <button
                    onClick={() => setShowApiKey((v) => !v)}
                    className="px-3 py-2 rounded-lg text-xs bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700"
                  >
                    {showApiKey ? 'Hide' : 'Show'}
                  </button>
                </div>
              </div>

              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-slate-400 block">
                  Generation (Writer) Model
                </label>
                <select
                  value={state.settings.genModelPreset}
                  onChange={(e) =>
                    setState((prev) => ({
                      ...prev,
                      settings: { ...prev.settings, genModelPreset: e.target.value },
                    }))
                  }
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-indigo-500"
                >
                  {MODEL_PRESETS.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.label}
                    </option>
                  ))}
                </select>
                {state.settings.genModelPreset === 'custom' && (
                  <input
                    type="text"
                    value={state.settings.genCustomModel}
                    onChange={(e) =>
                      setState((prev) => ({
                        ...prev,
                        settings: { ...prev.settings, genCustomModel: e.target.value },
                      }))
                    }
                    placeholder="Enter exact Gemini model ID"
                    className="w-full bg-slate-950 border border-indigo-500/50 rounded-lg px-3 py-2 text-xs font-mono text-indigo-200 focus:outline-none"
                  />
                )}
              </div>

              <div className="space-y-2">
                <label className="text-xs font-semibold uppercase tracking-wider text-slate-400 block">
                  Checker / Audit Model
                </label>
                <select
                  value={state.settings.auditModelPreset}
                  onChange={(e) =>
                    setState((prev) => ({
                      ...prev,
                      settings: { ...prev.settings, auditModelPreset: e.target.value },
                    }))
                  }
                  className="w-full bg-slate-950 border border-slate-700 rounded-lg px-3 py-2 text-sm text-white focus:outline-none focus:border-indigo-500"
                >
                  {MODEL_PRESETS.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.label}
                    </option>
                  ))}
                </select>
                {state.settings.auditModelPreset === 'custom' && (
                  <input
                    type="text"
                    value={state.settings.auditCustomModel}
                    onChange={(e) =>
                      setState((prev) => ({
                        ...prev,
                        settings: { ...prev.settings, auditCustomModel: e.target.value },
                      }))
                    }
                    placeholder="Enter exact Gemini audit model ID"
                    className="w-full bg-slate-950 border border-violet-500/50 rounded-lg px-3 py-2 text-xs font-mono text-violet-200 focus:outline-none"
                  />
                )}
              </div>

              <div className="flex items-center justify-between gap-3 pt-1">
                <button
                  onClick={handleTestConnection}
                  disabled={testConnState.status === 'loading'}
                  className="inline-flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white transition"
                >
                  {testConnState.status === 'loading' ? (
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                  ) : (
                    <Zap className="w-3.5 h-3.5" />
                  )}
                  Test Connection
                </button>
                {testConnState.status !== 'idle' && (
                  <span
                    className={`text-xs flex-1 text-right ${
                      testConnState.status === 'success'
                        ? 'text-emerald-400'
                        : testConnState.status === 'error'
                        ? 'text-rose-400'
                        : 'text-slate-400'
                    }`}
                  >
                    {testConnState.message}
                  </span>
                )}
              </div>

              <div className="pt-4 border-t border-slate-800 space-y-2.5">
                <label className="text-xs font-semibold uppercase tracking-wider text-slate-400 block">
                  Global Banned Words (Toggleable Per Chapter)
                </label>
                <div className="flex flex-wrap gap-1.5">
                  {(state.settings.bannedWords || []).map((w) => (
                    <span
                      key={w}
                      className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs bg-rose-500/15 text-rose-200 border border-rose-500/30"
                    >
                      {w}
                      <button
                        onClick={() =>
                          setState((prev) => ({
                            ...prev,
                            settings: {
                              ...prev.settings,
                              bannedWords: prev.settings.bannedWords.filter((x) => x !== w),
                            },
                          }))
                        }
                      >
                        <X className="w-3 h-3" />
                      </button>
                    </span>
                  ))}
                </div>
                <div className="flex gap-2">
                  <input
                    type="text"
                    value={newBannedWord}
                    onChange={(e) => setNewBannedWord(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' && newBannedWord.trim()) {
                        const word = newBannedWord.trim().toLowerCase();
                        if (!state.settings.bannedWords.includes(word)) {
                          setState((prev) => ({
                            ...prev,
                            settings: {
                              ...prev.settings,
                              bannedWords: [...prev.settings.bannedWords, word],
                            },
                          }));
                        }
                        setNewBannedWord('');
                      }
                    }}
                    placeholder="Add banned word..."
                    className="flex-1 bg-slate-950 border border-slate-700 rounded-lg px-3 py-1.5 text-xs text-white focus:outline-none focus:border-indigo-500"
                  />
                  <button
                    onClick={() => {
                      const word = newBannedWord.trim().toLowerCase();
                      if (word && !state.settings.bannedWords.includes(word)) {
                        setState((prev) => ({
                          ...prev,
                          settings: {
                            ...prev.settings,
                            bannedWords: [...prev.settings.bannedWords, word],
                          },
                        }));
                      }
                      setNewBannedWord('');
                    }}
                    className="px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700"
                  >
                    Add
                  </button>
                </div>
              </div>
            </div>

            <div className="px-5 py-3 border-t border-slate-800 flex justify-end">
              <button
                onClick={() => setSettingsOpen(false)}
                className="px-4 py-1.5 rounded-lg text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-white"
              >
                Done
              </button>
            </div>
          </div>
        </div>
      )}

      {/* IN-PAGE CONFIRMATION MODAL */}
      {confirmModal && (
        <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-700 rounded-2xl max-w-sm w-full p-5 space-y-4 shadow-2xl">
            <h3 className="text-base font-bold text-white">{confirmModal.title}</h3>
            <p className="text-sm text-slate-300">{confirmModal.message}</p>
            <div className="flex justify-end gap-2">
              <button
                onClick={() => setConfirmModal(null)}
                className="px-3.5 py-1.5 rounded-lg text-xs font-medium bg-slate-800 hover:bg-slate-700 text-slate-200"
              >
                Cancel
              </button>
              <button
                onClick={confirmModal.onConfirm}
                className="px-3.5 py-1.5 rounded-lg text-xs font-semibold bg-indigo-600 hover:bg-indigo-500 text-white"
              >
                {confirmModal.confirmLabel || 'Confirm'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}