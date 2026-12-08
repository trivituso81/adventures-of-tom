// Cloud copy of the script: one JSON file on the `studio` branch of the repo (never `main`, so the game is untouched).
// Rules: pull the cloud copy when the page opens and this browser has nothing newer to lose; push edits a few seconds after they stop;
// never overwrite a cloud copy this browser has not seen. No merging: on a clash the person chooses which copy stays.
// The GitHub token lives in this browser only. Pure functions plus fetch calls (fetch is injectable for tests).

export const CLOUD = { repo: 'trivituso81/adventures-of-tom', branch: 'studio', path: 'script-studio/project.json' };
export const CLOUD_KEY = 'aot_script_studio_cloud_v1';
export const PUSH_DELAY_MS = 4000;

// What goes to the cloud: the chapters and their audits. Keys, reference docs and settings stay on the device.
export function snapshotOf(state) {
  return { schema: 1, chapters: state.chapters, auditReports: state.auditReports, activeChapterId: state.activeChapterId };
}

// Small stable hash of a string, to know whether the script changed since the last sync.
export function hashOf(str) {
  let h = 5381;
  for (let i = 0; i < str.length; i++) h = ((h << 5) + h + str.charCodeAt(i)) | 0;
  return String(h >>> 0);
}

// A snapshot with no written work (a brand-new browser): safe to replace without asking.
export function isFresh(state) {
  return !(state.chapters || []).some((c) => (c.scenes || []).length > 0 || (c.pipeline?.beats || []).length > 0 || String(c.purpose || '').trim());
}

// The GitHub token is the one the Art Library already keeps on this device (same site, same browser storage), so no new key box.
export const TOKEN_KEY = 'aot-gh-token';
export function readToken() {
  try {
    return window.localStorage.getItem(TOKEN_KEY) || '';
  } catch {
    return '';
  }
}

// Saves (or, with an empty string, clears) the GitHub token on this device. Same key the Art Library uses, so one box serves both.
// Returns true when the browser kept it.
export function writeToken(value) {
  const v = String(value || '').trim();
  try {
    if (v) window.localStorage.setItem(TOKEN_KEY, v);
    else window.localStorage.removeItem(TOKEN_KEY);
    return readToken() === v;
  } catch {
    return false;
  }
}

export function loadCloud() {
  try {
    return { base: null, syncedHash: '', changedAt: '', ...(JSON.parse(window.localStorage.getItem(CLOUD_KEY)) || {}), token: readToken() };
  } catch {
    return { base: null, syncedHash: '', changedAt: '', token: readToken() };
  }
}

export function saveCloud(patch) {
  const { token: _t, ...rest } = { ...loadCloud(), ...patch };
  const next = rest;
  try {
    window.localStorage.setItem(CLOUD_KEY, JSON.stringify(next));
  } catch {
    // Restricted storage: the sync just starts over next time.
  }
  return { ...next, token: readToken() };
}

export function deviceName() {
  const ua = typeof navigator !== 'undefined' ? navigator.userAgent || '' : '';
  const kind = /iPhone/.test(ua) ? 'iPhone' : /iPad/.test(ua) ? 'iPad' : /Android/.test(ua) ? 'Android' : /Macintosh|Mac OS/.test(ua) ? 'Mac' : /Windows/.test(ua) ? 'Windows PC' : 'Browser';
  const br = /Firefox/.test(ua) ? 'Firefox' : /Edg\//.test(ua) ? 'Edge' : /Chrome\//.test(ua) ? 'Chrome' : /Safari\//.test(ua) ? 'Safari' : '';
  return br ? `${kind} ${br}` : kind;
}

const enc = (s) => {
  const bytes = new TextEncoder().encode(s);
  let bin = '';
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(bin);
};
const dec = (b64) => {
  const bin = atob(String(b64).replace(/\s/g, ''));
  return new TextDecoder().decode(Uint8Array.from(bin, (c) => c.charCodeAt(0)));
};

const api = (cfg, p) => `https://api.github.com/repos/${cfg.repo || CLOUD.repo}/${p}`;
const headers = (token) => ({ Authorization: `Bearer ${token}`, Accept: 'application/vnd.github+json', 'Content-Type': 'application/json' });

async function fail(res, what) {
  let msg = '';
  try {
    msg = (await res.json()).message || '';
  } catch {
    // no body
  }
  const err = new Error(res.status === 401 || res.status === 403 ? `GitHub refused the token (${res.status}). Check it in API Settings.` : `${what} failed (${res.status}) ${msg}`.trim());
  err.status = res.status;
  throw err;
}

// Reads the cloud copy: null when there is none yet, else { sha, savedAt, device, project }.
// GitHub sends no content for a file over 1 MiB, so an empty `content` falls back to the blob (the repo's bigboard1 lesson).
export async function readRemote(cfg, f = fetch) {
  const url = api(cfg, `contents/${CLOUD.path}?ref=${CLOUD.branch}&t=${Date.now()}`);
  const res = await f(url, { headers: headers(cfg.token), cache: 'no-store' });
  if (res.status === 404) return null;
  if (!res.ok) await fail(res, 'Reading the cloud copy');
  const meta = await res.json();
  let text = meta.content ? dec(meta.content) : '';
  if (!text) {
    const b = await f(api(cfg, `git/blobs/${meta.sha}`), { headers: headers(cfg.token), cache: 'no-store' });
    if (!b.ok) await fail(b, 'Reading the cloud copy');
    text = dec((await b.json()).content);
  }
  const wrap = JSON.parse(text);
  return { sha: meta.sha, savedAt: wrap.savedAt || '', device: wrap.device || '', project: wrap.project };
}

async function ensureBranch(cfg, f) {
  const have = await f(api(cfg, `git/ref/heads/${CLOUD.branch}`), { headers: headers(cfg.token) });
  if (have.ok) return;
  if (have.status !== 404) await fail(have, 'Checking the studio branch');
  const main = await f(api(cfg, 'git/ref/heads/main'), { headers: headers(cfg.token) });
  if (!main.ok) await fail(main, 'Reading main');
  const sha = (await main.json()).object.sha;
  const mk = await f(api(cfg, 'git/refs'), { method: 'POST', headers: headers(cfg.token), body: JSON.stringify({ ref: `refs/heads/${CLOUD.branch}`, sha }) });
  if (!mk.ok && mk.status !== 422) await fail(mk, 'Creating the studio branch');
}

// Writes the cloud copy on top of `baseSha` (the copy this browser last saw; '' when it has seen none).
// Returns { sha, savedAt } or { conflict: true } when the cloud copy is not the one this browser last saw.
export async function writeRemote(cfg, project, baseSha, device, f = fetch) {
  await ensureBranch(cfg, f);
  const savedAt = new Date().toISOString();
  const body = { message: `script studio: saved from ${device}`, content: enc(JSON.stringify({ schema: 1, savedAt, device, project })), branch: CLOUD.branch };
  if (baseSha) body.sha = baseSha;
  const res = await f(api(cfg, `contents/${CLOUD.path}`), { method: 'PUT', headers: headers(cfg.token), body: JSON.stringify(body) });
  if (res.status === 409 || res.status === 422) return { conflict: true };
  if (!res.ok) await fail(res, 'Saving to the cloud');
  return { sha: (await res.json()).content.sha, savedAt };
}

// What to do when the page opens.
//   remote: readRemote result, base: the copy last seen here ({sha} or null), dirty: edits here not yet in the cloud, fresh: nothing written here.
export function decideOnOpen({ remote, base, dirty, fresh }) {
  if (!remote) return fresh ? 'none' : 'push';
  if (base && base.sha === remote.sha) return dirty ? 'push' : 'none';
  if (fresh || !dirty) return 'pull';
  return 'conflict';
}

// Cloud status line for the top bar.
export function statusText(s, when = '') {
  const t = when ? new Date(when).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }) : '';
  return { off: 'Cloud: no GitHub token', checking: 'Cloud: checking...', saving: 'Cloud: saving...', saved: t ? `Cloud: saved ${t}` : 'Cloud: saved', conflict: 'Cloud: needs your choice', error: 'Cloud: could not sync' }[s] || '';
}
