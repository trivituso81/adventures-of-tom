// Gemini API layer.

export function getActiveModelId(preset, custom) {
  if (preset === 'custom') return (custom || '').trim();
  return preset;
}

export async function callGeminiJSON({ apiKey, modelId, prompt, schema, temperature = 0.7, onUsage }) {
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

  if (onUsage && data?.usageMetadata) onUsage({ input: data.usageMetadata.promptTokenCount || 0, output: data.usageMetadata.candidatesTokenCount || 0, cacheWrite: 0, cacheRead: data.usageMetadata.cachedContentTokenCount || 0 });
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

export async function callGeminiText({ apiKey, modelId, prompt, temperature, onUsage }) {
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
  if (onUsage && data?.usageMetadata) onUsage({ input: data.usageMetadata.promptTokenCount || 0, output: data.usageMetadata.candidatesTokenCount || 0, cacheWrite: 0, cacheRead: data.usageMetadata.cachedContentTokenCount || 0 });
  const text = (data?.candidates?.[0]?.content?.parts || []).map((p) => p.text || '').join('').trim();
  if (!text) {
    throw new Error(`Gemini returned no text (finishReason: ${data?.candidates?.[0]?.finishReason || 'Empty response'}).`);
  }
  return text;
}

// Migrate legacy model presets and ensure Writer defaults to Gemini 4 Neon (saving Carbon strictly for macro audits).
export function migrateModelSettings(settings) {
  const s = { ...(settings || {}) };
  // stage4pipe1: a save with no Planner model was made when Gemini 4 Carbon was the default; it keeps it (only a brand-new
  // project starts on the Claude defaults).
  if (!s.auditModelPreset) s.auditModelPreset = 'gemini-4-carbon';
  if (s.genModelPreset === 'gemini-2.5-pro') s.genModelPreset = 'gemini-4-neon';
  if (!s.genNeonLeanMigrated) {
    if (!s.genModelPreset || s.genModelPreset === 'gemini-4-carbon') {
      s.genModelPreset = 'gemini-4-neon';
    }
    s.genNeonLeanMigrated = true;
  }
  if (s.auditModelPreset === 'gemini-2.5-pro') s.auditModelPreset = 'gemini-4-carbon';
  // An older save has no Auto-Polish model: its Critic uses the model it already uses for planning (so it needs no new key).
  if (!s.polishModelPreset) {
    s.polishModelPreset = s.auditModelPreset;
    if (s.auditModelPreset === 'custom') s.polishCustomModel = s.auditCustomModel || '';
  }
  return s;
}
