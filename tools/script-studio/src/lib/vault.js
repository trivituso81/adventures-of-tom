// Reference Library (Vault): hosted docs, mandatory sources, and the small extracts the pipeline is allowed to read.
import { CORE_VAULT_DOCS, VAULT_BASE, MANDATORY_DOCS, MAP_SPEC_DOC } from './constants.js';
import { escapeRegExp } from './util.js';

export async function fetchHostedDocs() {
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

// Startup merge. It never touches a doc the user edited or uploaded. A slot that still holds an untouched hosted copy
// follows the hosted file, so a doc changed in the repo reaches the browser without a click.
const SYNC_SIGNATURE = 'Built by tools/script-studio/sync_vault.py';

export function mergeHostedDefaults(vaultDocs, hosted) {
  const next = [...vaultDocs];
  for (const core of CORE_VAULT_DOCS) {
    const text = hosted[core.name];
    if (!text) continue;
    const idx = next.findIndex((d) => d.name.toLowerCase() === core.name.toLowerCase());
    if (idx < 0) {
      next.push({ ...core, content: text, uploadedContent: text, inject: true, source: 'hosted' });
      continue;
    }
    const doc = next[idx];
    const untouched = doc.content === doc.uploadedContent;
    // Saves made before `source` existed: the two built docs carry the builder's signature, so an untouched copy is known to be hosted.
    // The five straight copies carry no signature: an untouched copy that opens with the hosted file's first line is also the hosted
    // copy (a browser that saved before `source` existed kept an old comedy bible forever, so rows added later never reached it).
    const firstLine = (t) => String(t || '').trim().split('\n', 1)[0].trim();
    const hostedCopy = doc.source === 'hosted' || (!doc.source && untouched && (String(doc.content || '').includes(SYNC_SIGNATURE) || (firstLine(doc.content) !== '' && firstLine(doc.content) === firstLine(text))));
    if (!doc.content || !doc.content.trim()) {
      next[idx] = { ...doc, content: text, uploadedContent: text, inject: true, source: 'hosted' };
    } else if (hostedCopy && untouched) {
      if (doc.content !== text || doc.source !== 'hosted') next[idx] = { ...doc, content: text, uploadedContent: text, source: 'hosted' };
    } else if (!doc.uploadedContent || !doc.uploadedContent.trim()) {
      next[idx] = { ...doc, uploadedContent: text };
    }
  }
  return next;
}

// Sync Hosted Defaults: reset the seven core slots to the hosted files (custom docs are left alone).
export function resetCoreToHosted(vaultDocs, hosted) {
  const next = [...vaultDocs];
  for (const core of CORE_VAULT_DOCS) {
    const text = hosted[core.name];
    if (!text) continue;
    const idx = next.findIndex((d) => d.name.toLowerCase() === core.name.toLowerCase());
    if (idx < 0) next.push({ ...core, content: text, uploadedContent: text, inject: true, source: 'hosted' });
    else next[idx] = { ...next[idx], content: text, uploadedContent: text, inject: true, source: 'hosted' };
  }
  return next;
}

export function docText(vaultDocs, name) {
  const d = (vaultDocs || []).find((x) => x.name.toLowerCase() === name.toLowerCase());
  return d?.content?.trim() ? d.content.trim() : '';
}

// Zero Silent Skips: every pipeline stage calls this first. A missing, empty or switched-off mandatory source stops the run
// with an error that names it.
export function requireMandatoryDocs(vaultDocs) {
  const problems = [];
  for (const m of MANDATORY_DOCS) {
    const d = (vaultDocs || []).find((x) => x.name.toLowerCase() === m.name);
    if (!d || !d.content || !d.content.trim()) problems.push(`${m.label} is missing or empty`);
    else if (!d.inject) problems.push(`${m.label} is switched off (Inject is unchecked)`);
  }
  if (problems.length) {
    throw new Error(
      `Stopped. Mandatory Reference Library source not ready: ${problems.join('; ')}. Open Reference Library, press Sync Hosted Defaults (or upload the file), and keep Inject checked.`
    );
  }
}

export function worldFacts(vaultDocs) {
  return docText(vaultDocs, 'world-state-facts.md');
}

const clip = (text, max) => {
  const t = String(text || '').trim();
  if (t.length <= max) return t;
  const cut = t.slice(0, max);
  const at = Math.max(cut.lastIndexOf('\n'), cut.lastIndexOf('. '));
  return `${cut.slice(0, at > max * 0.6 ? at + 1 : max).trim()} [trimmed]`;
};

function nameRegex(name) {
  const n = String(name || '').trim();
  const first = n.split(/\s+/)[0];
  return new RegExp(`\\b${escapeRegExp(n)}\\b|\\*\\*${escapeRegExp(first)}\\*\\*|\\b${escapeRegExp(first)}\\b`, 'i');
}

// One speaker's voice profile from comedy-bible.md: the "### 2.x Name" section, or the one-line note in "Others".
export function comedyProfile(vaultDocs, name, max = 1700) {
  const comedy = docText(vaultDocs, 'comedy-bible.md');
  if (!comedy || !String(name || '').trim()) return '';
  const re = nameRegex(name);
  const sections = comedy.split(/\n(?=#{2,3} )/);
  for (const sec of sections) {
    const head = sec.split('\n', 1)[0];
    const m = head.match(/^###\s+2\.\d+\s+([^(]*)/);
    // match the primary name only, never a parenthetical such as "(5'5", Boppy's wife)"
    if (m && re.test(m[1])) return clip(sec, max);
  }
  for (const sec of sections) {
    if (!/^###\s+2\.\d+/.test(sec)) continue;
    const row = sec.split('\n').find((ln) => /^\|/.test(ln) && re.test(ln.split('|')[1] || ''));
    if (row) return clip(row, max);
  }
  return '';
}

// One speaker's `Attitude polarity` row from the comedy bible (how they feel about their own upgrades, rituals and traits).
export function attitudePolarity(vaultDocs, name) {
  const sec = comedyProfile(vaultDocs, name, 100000);
  const row = sec.split('\n').find((ln) => /^\|\s*Attitude polarity\s*\|/i.test(ln));
  return row ? row.split('|').slice(2, -1).join('|').trim() : '';
}

// The compact block Stages 2 and 3 read so they cannot lock a falsehood Stage 4 is later forced to obey.
export function polarityBlock(vaultDocs, names) {
  const seen = new Set();
  const out = [];
  for (const n of names || []) {
    const key = String(n || '').trim().split(/\s+/)[0].toLowerCase();
    if (!key || seen.has(key)) continue;
    seen.add(key);
    const t = attitudePolarity(vaultDocs, n);
    if (t) out.push(`- ${String(n).trim()}: ${t}`);
  }
  return out.join('\n');
}

// One speaker's rows from canon-and-characters.md: the cast table row, plus the character notes that name them.
// `present` is everyone in the scene's Who & Why. Two guards keep another person's lines out of a profile:
//   - a cast table row is matched on its bold name only, never on the words in brackets ("**TNB** (Tom B)" is TNB's row, not Tom's);
//   - a note that opens with several names ("Tom and TNB read as caring...") is a pair note: it is kept only when every one of
//     those names is present. Without `present` the pair filter is off.
const NOTE_NAMES = /^\s*-\s+(?:\d{4}-\d\d-\d\d[^:]*:\s*)?(?:RUNNING GAG[^:]*:\s*)?([A-Z][A-Za-z']*(?:\s+(?:and|&)\s+[A-Z][A-Za-z']*)*)/;
const firstName = (n) => String(n || '').trim().split(/\s+/)[0].replace(/['\u2019]s$/i, '').toLowerCase();
export function canonProfile(vaultDocs, name, max = 900, present = null) {
  const canon = docText(vaultDocs, 'canon-and-characters.md');
  if (!canon || !String(name || '').trim()) return '';
  const re = nameRegex(name);
  const first = String(name).trim().split(/\s+/)[0];
  const lead = new RegExp(`^\\s*-\\s+(?:\\d{4}-\\d\\d-\\d\\d[^:]*:\\s*)?(?:RUNNING GAG[^:]*:\\s*)?${escapeRegExp(first)}\\b`, 'i');
  const here = present ? new Set(present.map(firstName)) : null;
  const rows = [];
  const notes = [];
  let inNotes = false;
  for (const ln of canon.split('\n')) {
    if (/^#{1,3}\s/.test(ln)) inNotes = /characters and tone|voice and tone/i.test(ln);
    if (/^\|\s*\*\*/.test(ln)) {
      const cell = ln.split('|')[1] || '';
      const bold = (cell.match(/\*\*([^*]+)\*\*/) || [])[1] || cell.replace(/\([^)]*\)/g, '');
      if (re.test(bold)) rows.push(clip(ln, 420));
    } else if (inNotes && /^\s*-\s/.test(ln) && lead.test(ln)) {
      const names = ((ln.match(NOTE_NAMES) || [])[1] || '').split(/\s+(?:and|&)\s+/).map(firstName).filter(Boolean);
      if (here && names.some((n) => n !== firstName(name) && !here.has(n))) continue;
      notes.push(clip(ln, 260));
    }
  }
  return clip([...rows, ...notes].join('\n'), max);
}

// The global comedy notes every Writer call carries: The Brief and The Voice Sheet (sections 1.2 and 1.3).
// Battle-only rows and sentences never reach a story prompt: the Moves and Items rows of a comedy profile, and any note about the
// DEFEND combat special (a canon table cell that opens with DEFEND, or a sentence that names it).
export function storySafe(text) {
  const sentences = (c) => c.split(/(?<=[.!?])\s+/).filter((s) => !/\bDEFEND\b/.test(s)).join(' ');
  return String(text || '')
    .split('\n')
    .filter((ln) => !/^\|\s*(?:Moves|Items)\b/i.test(ln))
    .map((ln) => {
      if (!/\bDEFEND\b/.test(ln)) return ln;
      if (!ln.startsWith('|')) return sentences(ln);
      return ln
        .split('|')
        .filter((c) => !/^\s*DEFEND\b/.test(c))
        .map((c) => (c.trim() ? ` ${sentences(c.replace(/\s*Special DEFEND line:\s*"[^"]*"\.?/g, '').trim())} ` : c))
        .join('|');
    })
    .join('\n');
}

// Brief rules about attacks and the Workshop packet are about battle and tooling, not about writing a story scene.
const NOT_FOR_STORY = /^\s*1[01]\.\s+(?:Every attack has|The Workshop packet)/;

export function globalComedyNotes(vaultDocs, max = 2100) {
  const comedy = docText(vaultDocs, 'comedy-bible.md');
  if (!comedy) return '';
  const sections = comedy.split(/\n(?=#{2,3} )/);
  const picked = sections.filter((s) => /^###\s+1\.[23]\b/.test(s)).map((s) => s.split('\n').filter((ln) => !NOT_FOR_STORY.test(ln)).join('\n'));
  if (picked.length) return clip(picked.join('\n\n'), max);
  return clip(comedy.split(/\n(?=##\s+2\.)/)[0], max);
}

// Pair rows (section 3.1) only when EVERY participant of the row is in the scene (stage4pipe2). A cell reads
// "A & B": each side joined by "&" must have someone present. "Tom/TNB" on one side means either of them; "the girls" means
// Grace or Rose; "everyone" is anyone else present. So "Bernadette & Tom/TNB" needs Bernadette AND Tom or TNB.
const PAIR_GROUPS = { 'the girls': ['grace', 'rose'], girls: ['grace', 'rose'] };
export function pairParticipants(cell) {
  return String(cell || '')
    .replace(/[`*]/g, '')
    .split('&')
    .map((side) =>
      side
        .split('/')
        .map((n) => n.trim().toLowerCase())
        .filter(Boolean)
        .flatMap((n) => PAIR_GROUPS[n] || [n === 'everyone' ? '*' : n.replace(/^aunt\s+/, '').split(/\s+/)[0]])
    )
    .filter((side) => side.length);
}
export function pairRowApplies(cell, speakers) {
  const present = new Set((speakers || []).map((n) => String(n).trim().split(/\s+/)[0].toLowerCase()).filter(Boolean));
  const sides = pairParticipants(cell);
  if (sides.length < 2) return false;
  const used = new Set();
  for (const side of sides) {
    if (side.includes('*')) continue;
    const hit = side.find((n) => present.has(n));
    if (!hit) return false;
    used.add(hit);
  }
  if (sides.some((side) => side.includes('*'))) return [...present].some((n) => !used.has(n));
  return used.size >= 2;
}

// Tom's real house number. Only Bernadette says it (her name for him); every other scene's injected text drops it.
export const HOUSE_NUMBER = '3468';
export function stripHouseNumber(text, speakers) {
  const hasBernadette = (speakers || []).some((n) => /^bernadette\b/i.test(String(n).trim()));
  if (hasBernadette) return String(text || '');
  return String(text || '')
    .replace(/["\u201c]?3468["\u201d]?\s+2nd\s+Ave/gi, '2nd Ave')
    .replace(/["\u201c]?\b3468\b["\u201d]?/g, 'his house number');
}

export function pairNotes(vaultDocs, speakers, max = 1200) {
  const comedy = docText(vaultDocs, 'comedy-bible.md');
  if (!comedy) return '';
  const sec = comedy.split(/\n(?=#{2,3} )/).find((s) => /^###\s+3\.1\b/.test(s));
  if (!sec) return '';
  const rows = sec.split('\n').filter((ln) => {
    if (!/^\|/.test(ln) || /^\|\s*(Pair|---)/.test(ln)) return false;
    return pairRowApplies(ln.split('|')[1] || '', speakers);
  });
  return stripHouseNumber(clip(rows.map((r) => clip(r, 420)).join('\n'), max), speakers);
}

// The playable map list: the "Playable maps" table of workshop-and-map-spec.md. Rows look like
//   | `tomhouse` | Tom's House | Los Angeles | 6, 12 |
export function extractPlayableMaps(vaultDocs) {
  const spec = docText(vaultDocs, MAP_SPEC_DOC);
  if (!spec) return [];
  const at = spec.search(/^##\s+Playable maps\b/im);
  if (at < 0) return [];
  const body = spec.slice(at).split(/\n(?=##\s)/)[0];
  const maps = [];
  for (const ln of body.split('\n')) {
    const m = ln.match(/^\|\s*`([A-Za-z0-9_-]+)`\s*\|([^|]*)\|([^|]*)\|([^|]*)\|/);
    if (!m) continue;
    maps.push({
      id: m[1],
      name: m[2].trim(),
      region: m[3].trim(),
      chapters: m[4].split(',').map((x) => x.trim()).filter(Boolean),
    });
  }
  return maps;
}

// A missing map list stops the Step Outline with a named error (it is a required upstream input).
export function requirePlayableMaps(vaultDocs) {
  const maps = extractPlayableMaps(vaultDocs);
  if (!maps.length) {
    throw new Error(
      `Stopped. The playable map list is missing: ${MAP_SPEC_DOC} has no "Playable maps" table. Open Reference Library and press Sync Hosted Defaults.`
    );
  }
  return maps;
}

// The lines of story-thread.md that are about one chapter (the table row and the "Chapter N." bullet). Code only, no AI.
export function storyThreadFor(vaultDocs, chapterNumber) {
  const thread = docText(vaultDocs, 'story-thread.md');
  if (!thread) return '';
  const n = Number(chapterNumber);
  const out = [];
  for (const ln of thread.split('\n')) {
    const row = ln.match(/^\|\s*(\d+)\s*\|(.*)\|\s*$/);
    if (row && Number(row[1]) === n) {
      out.push(row[2].split('|').map((c) => c.trim()).filter(Boolean).join('. '));
      continue;
    }
    const bullet = ln.match(/^\s*-\s+Chapter\s+(\d+)\b[^.]*\.\s*(.*)$/i);
    if (bullet && Number(bullet[1]) === n) out.push(bullet[2].trim());
  }
  return out.join('\n');
}
