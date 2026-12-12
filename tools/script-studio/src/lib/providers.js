// The provider adapter. Every model call of the five stages and the chapter audits goes through callModelJSON or
// callModelText. The vendor is read from the model id (claude-* is Anthropic, gpt-*, chatgpt-* and o1/o3/o4 are OpenAI,
// anything else is Gemini), the right key is taken from `api`, and each vendor is called in a way a browser on GitHub
// Pages is allowed to use. A missing key stops the call with a plain, named error BEFORE any request is made.

import { callGeminiJSON, callGeminiText } from './gemini.js';

export const PROVIDERS = {
  gemini: { id: 'gemini', label: 'Gemini', keyName: 'Gemini API Key', keyField: 'apiKey' },
  anthropic: { id: 'anthropic', label: 'Anthropic (Claude)', keyName: 'Anthropic API Key', keyField: 'anthropicKey' },
  openai: { id: 'openai', label: 'OpenAI (ChatGPT)', keyName: 'OpenAI API Key', keyField: 'openaiKey' },
};

export const ANTHROPIC_ENDPOINT = 'https://api.anthropic.com/v1/messages';
export const ANTHROPIC_VERSION = '2023-06-01';
export const OPENAI_ENDPOINT = 'https://api.openai.com/v1/chat/completions';
// Anthropic requires max_tokens. The longest answer is a whole-chapter audit report.
const ANTHROPIC_MAX_TOKENS = 8192;

export function providerOf(modelId) {
  const id = String(modelId || '').trim().toLowerCase();
  if (id.startsWith('claude')) return 'anthropic';
  if (/^(gpt-|chatgpt-|o\d)/.test(id)) return 'openai';
  return 'gemini';
}

export function keyFor(api, provider) {
  return String((api && api[PROVIDERS[provider].keyField]) || '').trim();
}

function requireKey(api, provider) {
  if (!keyFor(api, provider)) {
    throw new Error(`BLOCKED: Missing ${PROVIDERS[provider].keyName} for an AI run. Click API Settings in the top right and add the key.`);
  }
}

function requireModel(modelId, provider) {
  if (!modelId || !String(modelId).trim()) {
    throw new Error(`BLOCKED: Missing Model ID. Open API Settings and select or enter a ${PROVIDERS[provider].label} model ID.`);
  }
}

// The stages describe their answers in Gemini's schema dialect (upper-case type names). Anthropic and OpenAI take plain
// JSON Schema, so the same schema is converted, never written twice.
export function toJsonSchema(schema) {
  if (Array.isArray(schema)) return schema.map(toJsonSchema);
  if (!schema || typeof schema !== 'object') return schema;
  const out = {};
  for (const [k, v] of Object.entries(schema)) {
    if (k === 'propertyOrdering' || k === 'nullable') continue;
    if (k === 'type' && typeof v === 'string') out.type = v.toLowerCase();
    else if (k === 'properties' && v && typeof v === 'object') {
      out.properties = Object.fromEntries(Object.entries(v).map(([name, sub]) => [name, toJsonSchema(sub)]));
    } else if (k === 'items') out.items = toJsonSchema(v);
    else out[k] = v;
  }
  if (schema.nullable && out.type) out.type = [out.type, 'null'];
  return out;
}

// A prompt is a plain string, or { system: [{ text, cache? }], user } (stage4pipe1). Only Anthropic can cache: a block with
// cache:true gets cache_control ephemeral. Every other vendor gets the same words as one string, in the same order.
export function flatPrompt(prompt) {
  if (typeof prompt === 'string' || !prompt) return String(prompt || '');
  return [...(prompt.system || []).map((b) => b.text), prompt.user || ''].filter(Boolean).join('\n\n');
}

export function parseJsonLoose(rawText) {
  try {
    return JSON.parse(rawText);
  } catch {
    const stripped = String(rawText || '').replace(/^```json\s*/i, '').replace(/^```\s*/i, '').replace(/```$/i, '').trim();
    return JSON.parse(stripped);
  }
}

async function readJson(res) {
  return res.json().catch(() => null);
}

// ---------------------------------------------------------------------------
// Anthropic (direct browser access)
// ---------------------------------------------------------------------------

// Claude 5.5 and later, and the Fable and Mythos tiers, reject temperature, top_p, top_k, assistant prefill and
// thinking settings with a 400. Older Claude ids keep temperature. None of the others is ever sent.
export function anthropicSamplingAllowed(modelId) {
  const id = String(modelId || '').trim().toLowerCase();
  if (/fable|mythos/.test(id)) return false;
  const major = id.match(/(\d+)/);
  return !(major && Number(major[1]) >= 5);
}

// Structured outputs take a subset of JSON Schema: every object closed with additionalProperties:false, and no numeric,
// string-length or array-size constraints, oneOf, allOf, not or $ref. A schema outside that subset (or an object with no
// named properties, a dynamic shape) returns null and the call falls back to JSON in plain text.
const SCHEMA_DROP = new Set(['minimum', 'maximum', 'exclusiveMinimum', 'exclusiveMaximum', 'multipleOf', 'minLength', 'maxLength', 'pattern', 'format', 'minItems', 'maxItems', 'uniqueItems', 'default', 'propertyOrdering', 'nullable']);
const SCHEMA_REFUSE = ['oneOf', 'allOf', 'not', '$ref', 'patternProperties'];

export function toAnthropicSchema(schema) {
  const walk = (node) => {
    if (Array.isArray(node)) return node.map(walk);
    if (!node || typeof node !== 'object') return node;
    if (SCHEMA_REFUSE.some((k) => k in node)) throw new Error('unsupported');
    const out = {};
    for (const [k, v] of Object.entries(node)) {
      if (SCHEMA_DROP.has(k)) continue;
      if (k === 'properties' && v && typeof v === 'object') out.properties = Object.fromEntries(Object.entries(v).map(([name, sub]) => [name, walk(sub)]));
      else if (k === 'items' || k === 'anyOf') out[k] = walk(v);
      else out[k] = v;
    }
    if (out.type === 'object') {
      if (!out.properties || !Object.keys(out.properties).length) throw new Error('unsupported');
      out.additionalProperties = false;
    }
    return out;
  };
  try {
    const out = walk(toJsonSchema(schema));
    return out && out.type === 'object' ? out : null;
  } catch {
    return null;
  }
}

const JSON_ONLY = 'Reply with one valid JSON value only. No prose, no code fences.';

// The one place an Anthropic request body is made (and the one the tests read). Never a tool or a tool_choice: a forced
// tool is rejected by Claude 5.5 and Fable, so JSON comes from output_config.format, or from the prompt when the shape
// cannot be expressed as a closed schema. `effort` ('low' | 'medium' | 'high') is the only reasoning control, and is
// sent only when a caller asks for it.
export function buildAnthropicRequest({ modelId, prompt, schema = null, temperature, effort = null, json = true, maxTokens = ANTHROPIC_MAX_TOKENS }) {
  const blocks = prompt && typeof prompt === 'object' ? prompt : null;
  const body = { model: String(modelId).trim(), max_tokens: maxTokens, messages: [{ role: 'user', content: blocks ? blocks.user || '' : prompt }] };
  const sys = blocks ? (blocks.system || []).map((b) => (b.cache ? { type: 'text', text: b.text, cache_control: { type: 'ephemeral' } } : { type: 'text', text: b.text })) : [];
  if (typeof temperature === 'number' && anthropicSamplingAllowed(modelId)) body.temperature = Math.max(0, Math.min(1, temperature));
  const config = {};
  if (json) {
    const closed = schema ? toAnthropicSchema(schema) : null;
    if (closed) config.format = { type: 'json_schema', schema: closed };
    else {
      const rule = schema ? `${JSON_ONLY} It must match this JSON Schema: ${JSON.stringify(toJsonSchema(schema))}` : JSON_ONLY;
      if (blocks) sys.push({ type: 'text', text: rule });
      else body.system = rule;
    }
  }
  if (sys.length) body.system = sys;
  if (effort) config.effort = effort;
  if (Object.keys(config).length) body.output_config = config;
  return body;
}

async function anthropicRequest({ apiKey, modelId, body }) {
  const res = await fetch(ANTHROPIC_ENDPOINT, {
    method: 'POST',
    headers: {
      'content-type': 'application/json',
      'x-api-key': apiKey.trim(),
      'anthropic-version': ANTHROPIC_VERSION,
      'anthropic-dangerous-direct-browser-access': 'true',
    },
    body: JSON.stringify(body),
  });
  const data = await readJson(res);
  if (!res.ok) {
    throw new Error(`Anthropic API Error (${modelId}): ${data?.error?.message || `HTTP ${res.status} ${res.statusText}`}`);
  }
  return data;
}

// Anthropic reports uncached input, cache writes and cache reads as three separate counts.
export const anthropicUsage = (data) => ({
  input: data?.usage?.input_tokens || 0,
  output: data?.usage?.output_tokens || 0,
  cacheWrite: data?.usage?.cache_creation_input_tokens || 0,
  cacheRead: data?.usage?.cache_read_input_tokens || 0,
});

const anthropicText = (data) => (Array.isArray(data?.content) ? data.content : []).filter((b) => b.type === 'text').map((b) => b.text || '').join('').trim();

export async function callAnthropicJSON({ apiKey, modelId, prompt, schema, temperature, effort, maxTokens, onUsage }) {
  const data = await anthropicRequest({ apiKey, modelId, body: buildAnthropicRequest({ modelId, prompt, schema, temperature, effort, maxTokens }) });
  if (onUsage) onUsage(anthropicUsage(data));
  const text = anthropicText(data);
  if (!text) throw new Error(`Anthropic returned no JSON (stop_reason: ${data?.stop_reason || 'Empty response'}).`);
  try {
    return parseJsonLoose(text);
  } catch {
    throw new Error(`Anthropic returned JSON that could not be read (stop_reason: ${data?.stop_reason || 'unknown'}).`);
  }
}

export async function callAnthropicText({ apiKey, modelId, prompt, temperature, effort, maxTokens, onUsage }) {
  const data = await anthropicRequest({ apiKey, modelId, body: buildAnthropicRequest({ modelId, prompt, temperature, effort, json: false, maxTokens }) });
  if (onUsage) onUsage(anthropicUsage(data));
  const text = anthropicText(data);
  if (!text) throw new Error(`Anthropic returned no text (stop_reason: ${data?.stop_reason || 'Empty response'}).`);
  return text;
}

// ---------------------------------------------------------------------------
// OpenAI (/v1/chat/completions)
// ---------------------------------------------------------------------------

// The o-series reasoning models reject a temperature setting.
const takesTemperature = (modelId) => !/^o\d/.test(String(modelId).trim().toLowerCase());

async function openaiRequest({ apiKey, modelId, body, temperature }) {
  const payload = { model: modelId.trim(), ...body };
  if (typeof temperature === 'number' && takesTemperature(modelId)) payload.temperature = temperature;
  const res = await fetch(OPENAI_ENDPOINT, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${apiKey.trim()}` },
    body: JSON.stringify(payload),
  });
  const data = await readJson(res);
  if (!res.ok) {
    throw new Error(`OpenAI API Error (${modelId}): ${data?.error?.message || `HTTP ${res.status} ${res.statusText}`}`);
  }
  return data;
}

function openaiText(data, what) {
  const choice = data?.choices?.[0];
  const text = choice?.message?.content;
  if (!text || !String(text).trim()) {
    const reason = choice?.message?.refusal ? `refusal: ${choice.message.refusal}` : `finish_reason: ${choice?.finish_reason || 'Empty response'}`;
    throw new Error(`OpenAI returned no ${what} (${reason}).`);
  }
  return String(text);
}

const openaiUsage = (data) => {
  const cached = data?.usage?.prompt_tokens_details?.cached_tokens || 0;
  return { input: Math.max(0, (data?.usage?.prompt_tokens || 0) - cached), output: data?.usage?.completion_tokens || 0, cacheWrite: 0, cacheRead: cached };
};

export async function callOpenAIJSON({ apiKey, modelId, prompt, schema, temperature = 0.7, onUsage }) {
  prompt = flatPrompt(prompt);
  const response_format = schema
    ? { type: 'json_schema', json_schema: { name: 'studio_output', schema: toJsonSchema(schema), strict: false } }
    : { type: 'json_object' };
  // JSON mode needs the word JSON in the messages; the stage prompts already say it, the suffix covers a bare prompt.
  const content = /json/i.test(prompt) ? prompt : `${prompt}\n\nReturn JSON only.`;
  const data = await openaiRequest({ apiKey, modelId, temperature, body: { messages: [{ role: 'user', content }], response_format } });
  if (onUsage) onUsage(openaiUsage(data));
  return parseJsonLoose(openaiText(data, 'JSON text'));
}

export async function callOpenAIText({ apiKey, modelId, prompt, temperature, onUsage }) {
  const data = await openaiRequest({ apiKey, modelId, temperature, body: { messages: [{ role: 'user', content: flatPrompt(prompt) }] } });
  if (onUsage) onUsage(openaiUsage(data));
  return openaiText(data, 'text').trim();
}

// ---------------------------------------------------------------------------
// The adapter the runners and the audits call
// ---------------------------------------------------------------------------

// `onUsage({ input, output, cacheWrite, cacheRead })` is called once per request with the vendor's own token counts.
export async function callModelJSON({ api, modelId, prompt, schema, temperature, effort, maxTokens, onUsage }) {
  const provider = providerOf(modelId);
  requireKey(api, provider);
  requireModel(modelId, provider);
  const args = { apiKey: keyFor(api, provider), modelId, prompt, schema, temperature, onUsage };
  if (provider === 'anthropic') return callAnthropicJSON({ ...args, effort, maxTokens });
  if (provider === 'openai') return callOpenAIJSON(args);
  return callGeminiJSON({ ...args, prompt: flatPrompt(prompt) });
}

export async function callModelText({ api, modelId, prompt, temperature, effort, maxTokens, onUsage }) {
  const provider = providerOf(modelId);
  requireKey(api, provider);
  requireModel(modelId, provider);
  const args = { apiKey: keyFor(api, provider), modelId, prompt, temperature, onUsage };
  if (provider === 'anthropic') return callAnthropicText({ ...args, effort, maxTokens });
  if (provider === 'openai') return callOpenAIText(args);
  return callGeminiText({ ...args, prompt: flatPrompt(prompt) });
}

// ---------------------------------------------------------------------------
// Test Connection: one small structured call per provider that the two model selectors actually use.
// ---------------------------------------------------------------------------

const PING_SCHEMA = { type: 'OBJECT', properties: { ok: { type: 'BOOLEAN' }, message: { type: 'STRING' } }, required: ['ok'] };

// The distinct (provider, model) pairs in use, each with the roles it serves.
export function activeTargets(api) {
  const roles = [
    ['Writer', api.genModelId],
    ['Planner and Audit', api.auditModelId],
  ];
  if (api.polishOn && api.polishModelId) roles.push(['Checkpoint B', api.polishModelId]);
  if (api.polishOn && api.gateCModelId) roles.push(['Checkpoint C', api.gateCModelId]);
  const targets = [];
  for (const [role, modelId] of roles) {
    const provider = providerOf(modelId);
    const hit = targets.find((t) => t.provider === provider && t.modelId === modelId);
    if (hit) hit.roles.push(role);
    else targets.push({ provider, modelId, roles: [role] });
  }
  return targets;
}

// Providers (not models) whose key is missing, for the key hint and the status dot.
export function missingKeys(api) {
  const seen = new Set();
  const out = [];
  for (const t of activeTargets(api)) {
    if (!seen.has(t.provider) && !keyFor(api, t.provider)) out.push(t.provider);
    seen.add(t.provider);
  }
  return out;
}

export async function testConnections(api) {
  const targets = activeTargets(api);
  return Promise.all(
    targets.map(async (t) => {
      const base = { provider: t.provider, label: PROVIDERS[t.provider].label, modelId: t.modelId, roles: t.roles };
      const t0 = Date.now();
      try {
        await callModelJSON({ api, modelId: t.modelId, prompt: 'Return JSON {"ok": true, "message": "connected"}', schema: PING_SCHEMA, temperature: 0 });
        const ms = Date.now() - t0;
        return { ...base, ok: true, ms, message: `${PROVIDERS[t.provider].label}: connected to ${t.modelId} for ${t.roles.join(' and ')} (${ms}ms).` };
      } catch (err) {
        return { ...base, ok: false, ms: Date.now() - t0, message: `${PROVIDERS[t.provider].label} (${t.roles.join(' and ')}): ${err.message || 'Connection failed.'}` };
      }
    })
  );
}
