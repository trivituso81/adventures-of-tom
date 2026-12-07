// Constants shared by every Script Studio module.

export const STORAGE_KEY = 'aot_script_studio_state_v2';

export const CORE_VAULT_DOCS = [
  { id: 'canon-and-characters.md', name: 'canon-and-characters.md', core: true },
  { id: 'comedy-bible.md', name: 'comedy-bible.md', core: true },
  { id: 'workshop-and-map-spec.md', name: 'workshop-and-map-spec.md', core: true },
  { id: 'battle-spec-v11.md', name: 'battle-spec-v11.md', core: true },
  { id: 'bestiary-v11.md', name: 'bestiary-v11.md', core: true },
  { id: 'story-thread.md', name: 'story-thread.md', core: true },
  { id: 'world-state-facts.md', name: 'world-state-facts.md', core: true },
  // The two Stage 4 reference files (stage4pipe1). Not mandatory: without them the slicer says so by name and the run goes on.
  { id: 'relationship-dynamics.md', name: 'relationship-dynamics.md', core: true },
  { id: 'delivery-lenses.json', name: 'delivery-lenses.json', core: true },
];

export const RELATIONSHIP_DOC = 'relationship-dynamics.md';
export const LENS_BANK_DOC = 'delivery-lenses.json';

// The three mandatory sources. Every pipeline stage stops with a named error when one is missing, empty or switched off.
export const MANDATORY_DOCS = [
  { name: 'canon-and-characters.md', label: 'canon-and-characters.md' },
  { name: 'comedy-bible.md', label: 'comedy-bible.md' },
  { name: 'world-state-facts.md', label: 'Hard World-State Facts (world-state-facts.md)' },
];
export const MAP_SPEC_DOC = 'workshop-and-map-spec.md';

// Hosted reference vault: the seven core docs live next to this page (script-studio/reference-vault/) and are fetched at
// runtime, so updating the .md files in the repo needs no rebuild. Relative to the page, so it works at any subpath.
export const VAULT_BASE = './reference-vault/';

export const MODEL_PRESETS = [
  { id: 'gemini-4-neon', label: 'Gemini 4 Neon (Writer Default - Fast & Sharp)' },
  { id: 'gemini-4-carbon', label: 'Gemini 4 Carbon (Macro Audit Default)' },
  { id: 'gemini-4-hydrogen', label: 'Gemini 4 Hydrogen (Fast / Budget)' },
  { id: 'gemini-2.5-flash', label: 'Gemini 2.5 Flash (Fast & Balanced)' },
  { id: 'gemini-2.5-flash-lite', label: 'Gemini 2.5 Flash-Lite (Ultra Fast)' },
  { id: 'gemini-2.0-flash', label: 'Gemini 2.0 Flash' },
  { id: 'custom', label: 'Custom Model ID...' },
];

// Other vendors. The vendor of a model is read from its id (see providerOf in providers.js).
export const ANTHROPIC_PRESETS = [
  { id: 'claude-sonnet-5-5', label: 'Claude Sonnet 5.5 (Balanced)' },
  { id: 'claude-opus-5-5', label: 'Claude Opus 5.5 (Strong)' },
  { id: 'claude-fable-5-2', label: 'Claude Fable 5.2 (Top tier)' },
  { id: 'claude-haiku-5-5', label: 'Claude Haiku 5.5 (Fast / Budget)' },
];

// stage4pipe1 defaults: the Writer is Claude Opus 5.5 at medium effort, the Planner and the Critic are Claude Sonnet 5.5 at low effort.
// Effort is sent only on Anthropic calls (output_config.effort); Gemini and OpenAI models ignore it.
export const DEFAULT_WRITER_MODEL = 'claude-opus-5-5';
export const DEFAULT_PLANNER_MODEL = 'claude-sonnet-5-5';
export const DEFAULT_POLISH_MODEL = 'claude-sonnet-5-5';
export const EFFORT_LEVELS = ['low', 'medium', 'high'];
export const DEFAULT_EFFORTS = { writerEffort: 'medium', plannerEffort: 'low', polishEffort: 'low' };

export const OPENAI_PRESETS = [
  { id: 'gpt-4o', label: 'GPT-4o' },
  { id: 'gpt-4.1', label: 'GPT-4.1' },
  { id: 'gpt-4.1-mini', label: 'GPT-4.1 mini (Fast / Budget)' },
  { id: 'o3-mini', label: 'o3-mini (Reasoning)' },
];

// The two model selectors show these groups, Gemini first; Custom Model ID stays last and ungrouped.
export const MODEL_GROUPS = [
  { label: 'Gemini', models: MODEL_PRESETS.filter((m) => m.id !== 'custom') },
  { label: 'Anthropic (Claude)', models: ANTHROPIC_PRESETS },
  { label: 'OpenAI (ChatGPT)', models: OPENAI_PRESETS },
];
export const CUSTOM_MODEL_OPTION = MODEL_PRESETS.find((m) => m.id === 'custom');

export const VALID_MOODS = [
  'happy',
  'loving',
  'sad',
  'angry',
  'scared',
  'surprised',
  'proud',
  'unimpressed',
];

export const VALID_POSES = ['tell', 'point', 'ask', 'answer'];

export const ALL_MOOD_POSE_OPTIONS = ['none', ...VALID_MOODS, ...VALID_POSES];

export const NO_MOOD_SPEAKERS = ['vance', 'julian vance', 'clara', 'mr. pistachio'];

export const QUICK_CAST = [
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

// Who can join the party (the Party Join picker of a beat card).
export const RECRUITABLE = ['TNB', 'Grace', 'Rose', 'Amy', 'Deedee', 'Boppy', 'Nara', 'Justin', 'Olivia', 'Michael', 'Lachlan', 'Isla', 'Bobby', 'Ilan'];

// Creative guardrails the user may override with Allow Exception. Engine and canon locks (over 115 characters, em dashes,
// Nara speaking, TNB "!" or ALL-CAPS) are never in this list: they stay hard errors.
export const EXCEPTIONS = {
  MULTI_JOIN: 'Multiple party joins on one card',
  LINE_BUDGET: 'Over the scene line budget',
  EXTRA_TURNING: 'More than one turning point in the chapter',
  ACTION_LINE: 'Manual action or narrator line',
};

// Stage 1 index-card format.
export const BEAT_HEADER_WORDS = 6;
export const BEAT_BULLETS_MAX = 2;
export const BEAT_BULLET_WORDS = 20;

// The global Banned Words list (stage4pipe1). `camera` only applies before Chapter 10 (CAMERA_FREE_FROM). "Rosie" without "Cozy" and
// "Ta-Ta" have their own rules in the linter. Saves made before stage4pipe1 get the new words once (see hydrateState).
export const DEFAULT_BANNED_WORDS = ['amber', 'rhubarb crisp', 'camera', 'little brother', 'homeroom', 'Robert', 'McKinsey', 'monsters', 'monster'];
export const STAGE4_BANNED_ADDED = ['little brother', 'homeroom', 'Robert', 'McKinsey', 'monsters', 'monster'];
export const CAMERA_FREE_FROM = 10;

// Global comedy dials (0 to 10). They ride along in every Stage 4 and Stage 5C payload as four short lines.
export const DEFAULT_DIALS = {
  humorDensity: 7,
  banterSpeed: 8,
  groundedVsGoofy: 6,
  sentimentWarmth: 5,
};

// Micro-scene line caps. A scene's own Line Budget decides its cap; nothing ever goes above 8, and only one scene
// per chapter may run 7 to 8 lines (the Chapter Turning Point).
export const LINE_CAP_CEILING = 8;
export const MAX_LINE_CHARS = 115;

// The four Line Budgets of the Step Outline.
export const BUDGETS = {
  short: { min: 1, max: 2, label: '1 to 2' },
  standard: { min: 2, max: 4, label: '2 to 4' },
  major: { min: 5, max: 6, label: '5 to 6' },
  turning: { min: 7, max: 8, label: '7 to 8' },
};

// The five stages, in order. Stages 1 to 3 are approved as a whole; Stage 4 is approved scene by scene (Lock Scene).
export const STAGES = [
  { id: 'break', n: 1, label: 'Story Break' },
  { id: 'outline', n: 2, label: 'Step Outline' },
  { id: 'functional', n: 3, label: 'Functional Pass' },
  { id: 'draft', n: 4, label: 'Script Draft' },
  { id: 'polish', n: 5, label: 'Polish & QA' },
];

// Target size of the Stage 4 Writer call, in approximate tokens (4 characters per token).
export const PAYLOAD_TOKEN_TARGET = 5000;

// In-transit filler (airplane, flight attendant, airport terminal, routine cab ride) is never a beat or a scene.
export const TRANSIT_RE = /\b(air ?plane|aeroplane|in-?flight|mid-?flight|flight attendants?|on the plane|plane cabin|boarding gate|airport terminal|baggage claim|cab[- ]ride|taxi[- ]?ride|taxi ?cab|in the cab|in a cab|ride-?share|uber ride)\b/i;
export function isTransitText(text) {
  return TRANSIT_RE.test(String(text || ''));
}

export const DEPRECATED_TERMS = ['Tombo', 'Marlowe', 'Little Elsewhere', 'rhubarb crisp', 'amber', 'Tommy'];

export const AI_COMEDY_CLICHES = [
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
export const UNCONTRACTED_FORMS = [
  'do not', 'does not', 'did not', 'is not', 'are not', 'was not', 'were not', 'have not', 'has not',
  'had not', 'will not', 'would not', 'could not', 'should not', 'cannot', 'can not',
  'i am', 'you are', 'we are', 'they are', 'he is', 'she is', 'it is', 'that is', 'there is',
  'what is', "let us", 'i will', 'you will', 'we will', 'they will', 'i have', 'you have', 'we have',
  'i would', 'you would', 'we would', 'they would', 'i had', 'you had',
];

export const TNB_CAPS_OK = ['TNB', 'LA'];
