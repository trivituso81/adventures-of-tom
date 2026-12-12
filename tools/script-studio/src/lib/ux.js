// The system-wide BLOCKED vs WARNING (Not Blocked) contract (ssarch1). Pure functions, no React.
//
//   BLOCKED: red. Only when an operation genuinely cannot run or would break an engine or privacy rule: a missing API key
//            for an AI run, an empty Stage 0 starter, an empty required upstream list (0 beats for Stage 2, 0 scenes for
//            Stage 3, 0 summaries for Stage 4), a map id that is not in the Playable Maps table, or a hard Stage 4 text error.
//            Every message reads "BLOCKED: <exact cause>. <one-step fix>." and disables only the one button that cannot run.
//   WARNING (Not Blocked): amber. Every advisory condition. Never disables navigation, manual editing or Lock Scene.

import { BLOCKED_PREFIX, WARNING_PREFIX, BLOCKED_CODES } from './constants.js';

const tidy = (t) => String(t || '').replace(/\s+/g, ' ').trim();
const sentence = (t) => {
  const s = tidy(t);
  if (!s) return '';
  return /[.!?)]$/.test(s) ? s : `${s}.`;
};

// "BLOCKED: <cause>. <fix>."
export function blocked(cause, fix = '') {
  return [`${BLOCKED_PREFIX} ${sentence(cause)}`, sentence(fix)].filter(Boolean).join(' ');
}

// "WARNING (Not Blocked): <text>."
export function warning(text) {
  const s = tidy(text);
  if (s.startsWith(WARNING_PREFIX)) return s;
  return `${WARNING_PREFIX} ${sentence(s)}`;
}

export const isBlockedText = (t) => tidy(t).startsWith(BLOCKED_PREFIX);
export const isWarningText = (t) => tidy(t).startsWith(WARNING_PREFIX);

// Any error a run throws reaches the red banner as a BLOCKED message: "Stopped. X" becomes "BLOCKED: X", a message that
// already carries a prefix is kept, and anything else (a vendor error, a model that returned nothing usable) is the cause.
export function asBlocked(message) {
  const s = tidy(message);
  if (!s) return '';
  if (s.startsWith(BLOCKED_PREFIX) || s.startsWith(WARNING_PREFIX)) return s;
  const body = s.replace(/^Stopped\.\s*/i, '');
  return `${BLOCKED_PREFIX} ${body}`;
}

// A linter entry is BLOCKED only when its code is a hard Stage 4 error.
export const isBlockedCode = (code) => BLOCKED_CODES.includes(code);
