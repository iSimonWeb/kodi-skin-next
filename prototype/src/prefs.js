// The skin settings every prototype page shares, kept in localStorage the way
// the skin keeps them in Skin.String and Skin.HasSetting.
import { PRESETS, accentFor } from './accent.js';
import { autoMode } from './sun.js';

export const STORE = 'next.prototype.tokens';
export const CUSTOM = 'custom'; // the accent id for a hex entered by hand
// How often a page in Auto mode checks the sun; the helper's service polls too.
export const AUTO_CHECK_MS = 60_000;

const DEFAULTS = {
  mode: 'dark', // 'dark' | 'light' | 'auto'
  accent: PRESETS[0].id,
  custom: PRESETS[0].hex,
  reduce: false,
  lite: false,
  clock24: true,
};

const MODES = ['dark', 'light', 'auto'];
const FLAGS = ['reduce', 'lite', 'clock24'];

/** The stored settings, with anything missing or malformed back at its default. */
export function loadPrefs() {
  let stored;
  try {
    stored = JSON.parse(localStorage.getItem(STORE) || '{}');
  } catch {
    stored = {};
  }
  const prefs = { ...DEFAULTS, ...(stored && typeof stored === 'object' ? stored : {}) };
  if (!MODES.includes(prefs.mode)) prefs.mode = DEFAULTS.mode;
  if (typeof prefs.custom !== 'string') prefs.custom = DEFAULTS.custom;
  if (prefs.accent !== CUSTOM && !PRESETS.some((p) => p.id === prefs.accent)) prefs.accent = DEFAULTS.accent;
  for (const f of FLAGS) if (typeof prefs[f] !== 'boolean') prefs[f] = DEFAULTS[f];
  return prefs;
}

export function savePrefs(prefs) {
  localStorage.setItem(STORE, JSON.stringify(prefs));
}

/** '#RRGGBB' from three or six hex digits, with or without '#'; null otherwise. */
export function parseHex(text) {
  const m = /^#?([0-9a-f]{3}|[0-9a-f]{6})$/i.exec(text.trim());
  if (!m) return null;
  const d = m[1].length === 3 ? [...m[1]].map((c) => c + c).join('') : m[1];
  return `#${d.toUpperCase()}`;
}

/** The picked accent before its per-mode variant. */
export function baseAccent(prefs) {
  if (prefs.accent === CUSTOM) return parseHex(prefs.custom) ?? PRESETS[0].hex;
  return (PRESETS.find((p) => p.id === prefs.accent) || PRESETS[0]).hex;
}

export function accentName(prefs) {
  if (prefs.accent === CUSTOM) return 'Custom';
  return (PRESETS.find((p) => p.id === prefs.accent) || PRESETS[0]).name;
}

/** The mode on screen now: Auto resolves through the sun. */
export function modeOf(prefs, now = new Date()) {
  return prefs.mode === 'auto' ? autoMode(now).mode : prefs.mode;
}

/**
 * Put the settings on the page. `mode` overrides the resolved one, for the
 * player, which is always dark. Returns the mode applied.
 */
export function applyPrefs(prefs, mode = modeOf(prefs)) {
  const root = document.documentElement;
  root.dataset.mode = mode;
  root.classList.toggle('reduce-motion', prefs.reduce);
  root.classList.toggle('lite', prefs.lite);
  root.style.setProperty('--accent', accentFor(baseAccent(prefs), mode));
  return mode;
}

/**
 * While Auto is on, call `render` when sunrise or sunset changes the mode, so
 * the page flips. `render` redraws without saving: nothing was chosen.
 */
export function watchAuto(prefs, render) {
  return setInterval(() => {
    if (prefs.mode === 'auto' && modeOf(prefs) !== document.documentElement.dataset.mode) render();
  }, AUTO_CHECK_MS);
}
