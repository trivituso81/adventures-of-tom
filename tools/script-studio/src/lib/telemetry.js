// Run Telemetry of the Stage 4 pipeline: tokens (input, cached, output), estimated cost, linter flag count and how many lines
// the Critic changed, so the model tiers can be stripped down later on data. Pure functions.
//
// Prices are US dollars per million tokens, from Anthropic's published table: [input, 5-minute cache write, cache read, output].
// A model that is not in the table (Gemini, OpenAI, or a Claude id the table does not know) is "unpriced": its tokens are
// counted, its cost is not, and the summary says so instead of guessing.

export const PRICES = [
  [/fable[-\s]?5[-.]?2|mythos[-\s]?5[-.]?2/i, [8, 10, 0.2, 40]],
  [/fable[-\s]?5[-.]?1|mythos[-\s]?5[-.]?1/i, [10, 12.5, 0.25, 50]],
  [/fable|mythos/i, [10, 12.5, 1, 50]],
  [/opus[-\s]?5[-.]?5/i, [4, 5, 0.2, 20]],
  [/opus[-\s]?(4[-.]?[5-9]|5)/i, [5, 6.25, 0.5, 25]],
  [/sonnet[-\s]?5[-.]?5/i, [2, 2.5, 0.1, 10]],
  [/sonnet[-\s]?5/i, [2, 2.5, 0.2, 10]],
  [/sonnet[-\s]?4/i, [3, 3.75, 0.3, 15]],
  [/haiku[-\s]?5/i, [0.1, 0.125, 0.01, 0.5]],
  [/haiku[-\s]?4/i, [1, 1.25, 0.1, 5]],
];

export function priceOf(modelId) {
  const id = String(modelId || '');
  const hit = PRICES.find(([re]) => re.test(id));
  return hit ? { input: hit[1][0], cacheWrite: hit[1][1], cacheRead: hit[1][2], output: hit[1][3] } : null;
}

const n = (v) => (Number.isFinite(Number(v)) ? Number(v) : 0);

// One call's counts, always the same four numbers.
export function normUsage(u) {
  return { input: n(u?.input), output: n(u?.output), cacheWrite: n(u?.cacheWrite), cacheRead: n(u?.cacheRead) };
}

// Estimated dollars for one call, or null when the model is unpriced.
export function costOf(usage, modelId) {
  const p = priceOf(modelId);
  if (!p) return null;
  const u = normUsage(usage);
  return (u.input * p.input + u.cacheWrite * p.cacheWrite + u.cacheRead * p.cacheRead + u.output * p.output) / 1e6;
}

// What the same call would have cost with no cache at all (every input token at the base rate), to show what caching saved.
export function costWithoutCache(usage, modelId) {
  const p = priceOf(modelId);
  if (!p) return null;
  const u = normUsage(usage);
  return ((u.input + u.cacheWrite + u.cacheRead) * p.input + u.output * p.output) / 1e6;
}

// Adds the usage reports of every request of one call (a call may make a retry).
export function sumUsage(list) {
  return (list || []).reduce((t, u) => {
    const x = normUsage(u);
    return { input: t.input + x.input, output: t.output + x.output, cacheWrite: t.cacheWrite + x.cacheWrite, cacheRead: t.cacheRead + x.cacheRead };
  }, { input: 0, output: 0, cacheWrite: 0, cacheRead: 0 });
}

// calls: [{ role: 'Writer' | 'Critic', model, usage }]. Returns the whole summary the drawer prints.
export function runTelemetry({ calls = [], flagCount = 0, flagsAfter = null, modified = 0, spoken = 0 }) {
  const rows = calls.map((c) => {
    const usage = normUsage(c.usage);
    return { role: c.role, model: c.model, usage, cost: costOf(usage, c.model), full: costWithoutCache(usage, c.model), priced: Boolean(priceOf(c.model)) };
  });
  const total = sumUsage(rows.map((r) => r.usage));
  const priced = rows.filter((r) => r.priced);
  const cost = priced.length ? priced.reduce((t, r) => t + r.cost, 0) : null;
  const saved = priced.length ? priced.reduce((t, r) => t + (r.full - r.cost), 0) : null;
  return { calls: rows, total, cost, saved, unpriced: rows.filter((r) => !r.priced).map((r) => r.model), flagCount, flagsAfter, modified, spoken };
}

export const money = (v) => (v === null || v === undefined ? 'n/a' : v < 0.01 ? `$${v.toFixed(4)}` : `$${v.toFixed(2)}`);
