// Gemini API layer.

export function getActiveModelId(preset, custom) {
  if (preset === 'custom') return (custom || '').trim();
  return preset;
}

export async function callGeminiJSON({ apiKey, modelId, prompt, schema, temperature = 0.7 }) {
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

export async function callGeminiText({ apiKey, modelId, prompt, temperature }) {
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

// Migrate legacy model presets and ensure Writer defaults to Gemini 4 Neon (saving Carbon strictly for macro audits).
export function migrateModelSettings(settings) {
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
