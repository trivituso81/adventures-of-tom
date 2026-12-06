// Script text parsers and export formatters.
import { ALL_MOOD_POSE_OPTIONS, QUICK_CAST, NO_MOOD_SPEAKERS } from './constants.js';
import { uid } from './util.js';

// Parse Workshop packet (W <sceneId> <n> + L1: ...) OR plain SPEAKER: text lines
export function parseWorkshopText(rawText) {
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

// Read Mode: an action line that opens a conditional branch ("If the party loses, ...") gets a badge like [IF PARTY LOSES].
export const branchLabel = (line) => {
  if (!line || line.type === 'dialogue') return null;
  const m = String(line.text || '').trim().match(/^(if|when|whenever|should|unless|otherwise|in case)\b\s*(.*?)(?:[,:;.\u2026]|$)/i);
  if (!m) return null;
  const kw = m[1].toUpperCase();
  const cond = m[2].replace(/^(the|a|an)\s+/i, '').trim();
  if (kw === 'OTHERWISE' || !cond) return kw;
  const label = `${kw} ${cond}`.toUpperCase();
  return label.length > 44 ? `${label.slice(0, 43)}\u2026` : label;
};

export function numberedScript(lines) {
  return lines
    .map((l, i) => `L${i + 1} [${l.type}] ${l.speaker}${l.mood && l.mood !== 'none' ? ` (${l.mood})` : ''}: ${l.text}`)
    .join('\n');
}

// Zero-cost deterministic JS parser for plain-text screenplay drafts (replaces the extra LLM JSON-formatter API call).
export function parsePlainDraftToLines(draftText) {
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

export function formatWorkshopScene(scene) {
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

export function formatMarkdownScene(scene) {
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

// Tab-separated export: one row per line, ready for a spreadsheet or the repo's script tools.
export function formatTsvRows(scenes) {
  const clean = (v) => String(v ?? '').replace(/[\t\r\n]+/g, ' ').trim();
  const rows = [['scene_id', 'map', 'line', 'type', 'speaker', 'mood', 'text', 'chars']];
  for (const scene of scenes) {
    (scene.lines || []).forEach((line, i) => {
      rows.push([scene.sceneId, scene.mapId || '', i + 1, line.type || 'dialogue', line.speaker || '', line.mood && line.mood !== 'none' ? line.mood : '', line.text || '', (line.text || '').length]);
    });
  }
  return rows.map((r) => r.map(clean).join('\t')).join('\n');
}
