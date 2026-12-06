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
    throw new Error(`Missing ${PROVIDERS[provider].keyName}. Click API Settings in the top right to add your key.`);
  }
}

function requireModel(modelId, provider) {
  if (!modelId || !String(modelId).trim()) {
    throw new Error(`Missing Model ID. Open API Settings and select or enter a ${PROVIDERS[provider].label} model ID.`);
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

async function anthropicRequest({ apiKey, modelId, body }) {
  const res = await fetch(ANTHROPIC_ENDPOINT, {
    method: 'POST',
    headers: {
      'content-type': 'application/json',
      'x-api-key': apiKey.trim(),
      'anthropic-version': ANTHROPIC_VERSION,
      'anthropic-dangerous-direct-browser-access': 'true',
    },
    body: JSON.stringify({ model: modelId.trim(), max_tokens: ANTHROPIC_MAX_TOKENS, ...body }),
  });
  const data = await readJson(res);
  if (!res.ok) {
    throw new Error(`Anthropic API Error (${modelId}): ${data?.error?.message || `HTTP ${res.status} ${res.statusText}`}`);
  }
  return data;
}

const clampTemp = (t) => (typeof t === 'number' ? { temperature: Math.max(0, Math.min(1, t)) } : {});

export async function callAnthropicJSON({ apiKey, modelId, prompt, schema, temperature = 0.7 }) {
  // Structured output: the answer is forced through one tool whose input schema is the stage's schema.
  const body = { messages: [{ role: 'user', content: prompt }], ...clampTemp(temperature) };
  if (schema) {
    body.tools = [{ name: 'return_json', description: 'Return the answer as structured JSON that matches the schema.', input_schema: toJsonSchema(schema) }];
    body.tool_choice = { type: 'tool', name: 'return_json' };
  } else {
    body.system = 'Reply with one valid JSON value only. No prose, no code fences.';
  }
  const data = await anthropicRequest({ apiKey, modelId, body });
  const blocks = Array.isArray(data?.content) ? data.content : [];
  const tool = blocks.find((b) => b.type === 'tool_use' && b.input && typeof b.input === 'object');
  if (tool) return tool.input;
  const text = blocks.filter((b) => b.type === 'text').map((b) => b.text || '').join('').trim();
  if (!text) throw new Error(`Anthropic returned no JSON (stop_reason: ${data?.stop_reason || 'Empty response'}).`);
  return parseJsonLoose(text);
}

export async function callAnthropicText({ apiKey, modelId, prompt, temperature }) {
  const data = await anthropicRequest({ apiKey, modelId, body: { messages: [{ role: 'user', content: prompt }], ...clampTemp(temperature) } });
  const text = (Array.isArray(data?.content) ? data.content : []).filter((b) => b.type === 'text').map((b) => b.text || '').join('').trim();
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

export async function callOpenAIJSON({ apiKey, modelId, prompt, schema, temperature = 0.7 }) {
  const response_format = schema
    ? { type: 'json_schema', json_schema: { name: 'studio_output', schema: toJsonSchema(schema), strict: false } }
    : { type: 'json_object' };
  // JSON mode needs the word JSON in the messages; the stage prompts already say it, the suffix covers a bare prompt.
  const content = /json/i.test(prompt) ? prompt : `${prompt}\n\nReturn JSON only.`;
  const data = await openaiRequest({ apiKey, modelId, temperature, body: { messages: [{ role: 'user', content }], response_format } });
  return parseJsonLoose(openaiText(data, 'JSON text'));
}

export async function callOpenAIText({ apiKey, modelId, prompt, temperature }) {
  const data = await openaiRequest({ apiKey, modelId, temperature, body: { messages: [{ role: 'user', content: prompt }] } });
  return openaiText(data, 'text').trim();
}

// ---------------------------------------------------------------------------
// The adapter the runners and the audits call
// ---------------------------------------------------------------------------

export async function callModelJSON({ api, modelId, prompt, schema, temperature }) {
  const provider = providerOf(modelId);
  requireKey(api, provider);
  requireModel(modelId, provider);
  const args = { apiKey: keyFor(api, provider), modelId, prompt, schema, temperature };
  if (provider === 'anthropic') return callAnthropicJSON(args);
  if (provider === 'openai') return callOpenAIJSON(args);
  return callGeminiJSON(args);
}

export async function callModelText({ api, modelId, prompt, temperature }) {
  const provider = providerOf(modelId);
  requireKey(api, provider);
  requireModel(modelId, provider);
  const args = { apiKey: keyFor(api, provider), modelId, prompt, temperature };
  if (provider === 'anthropic') return callAnthropicText(args);
  if (provider === 'openai') return callOpenAIText(args);
  return callGeminiText(args);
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
