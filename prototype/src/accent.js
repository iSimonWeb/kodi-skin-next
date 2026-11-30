// Accent presets and the contrast rule behind each mode's variant.

// Adapted from Estuary's colour themes (each theme's button_focus), with Kodi
// blue as the default in place of Estuary's teal-blue. Charcoal is left out: a
// grey accent reads as `dim`. The helper's resources/lib/accent.py keeps a copy
// of these and of accentFor.
export const PRESETS = [
  { id: 'kodi', name: 'Kodi blue', hex: '#30AEE0' },
  { id: 'teal', name: 'Teal', hex: '#009688' },
  { id: 'green', name: 'Green', hex: '#24CA7A' },
  { id: 'chartreuse', name: 'Chartreuse', hex: '#4FAF00' },
  { id: 'gold', name: 'Gold', hex: '#CFA700' },
  { id: 'orange', name: 'Orange', hex: '#FF9800' },
  { id: 'brown', name: 'Brown', hex: '#83513F' },
  { id: 'maroon', name: 'Maroon', hex: '#C40300' },
  { id: 'rose', name: 'Rose', hex: '#FF8EC4' },
  { id: 'pink', name: 'Pink', hex: '#E91E63' },
  { id: 'violet', name: 'Violet', hex: '#C050FF' },
  { id: 'midnight', name: 'Midnight', hex: '#2866A4' },
  { id: 'concrete', name: 'Concrete', hex: '#607D8B' },
];

// `room` in each mode; keep in step with kodi.css.
export const ROOM = { dark: '#14151B', light: '#EDEFF3' };
// Focused buttons draw `room` text on the accent, so the accent holds this
// against `room` in both modes.
export const MIN_CONTRAST = 4.5;
const STEP = 0.005; // lightness step while searching

/**
 * The accent for a mode: in light mode darkened until it holds MIN_CONTRAST on
 * `room`, in dark mode lightened the same way, keeping hue and saturation.
 */
export function accentFor(hex, mode) {
  const room = ROOM[mode];
  let [h, s, l] = rgbToHsl(parse(hex));
  const dir = mode === 'light' ? -1 : 1;
  while (contrast(toHex(hslToRgb(h, s, l)), room) < MIN_CONTRAST && (dir > 0 ? l < 1 : l > 0)) {
    l = Math.max(0, Math.min(1, l + dir * STEP));
  }
  return toHex(hslToRgb(h, s, l));
}

export function contrast(a, b) {
  const la = luminance(parse(a));
  const lb = luminance(parse(b));
  return (Math.max(la, lb) + 0.05) / (Math.min(la, lb) + 0.05);
}

function luminance(rgb) {
  const [r, g, b] = rgb.map((c) => {
    c /= 255;
    return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function parse(hex) {
  const n = parseInt(hex.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}

function toHex(rgb) {
  return '#' + rgb.map((c) => Math.round(c).toString(16).padStart(2, '0')).join('').toUpperCase();
}

function rgbToHsl([r, g, b]) {
  r /= 255;
  g /= 255;
  b /= 255;
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  const l = (max + min) / 2;
  if (max === min) return [0, 0, l];
  const d = max - min;
  const s = l > 0.5 ? d / (2 - max - min) : d / (max + min);
  let h;
  if (max === r) h = (g - b) / d + (g < b ? 6 : 0);
  else if (max === g) h = (b - r) / d + 2;
  else h = (r - g) / d + 4;
  return [h / 6, s, l];
}

function hslToRgb(h, s, l) {
  if (s === 0) return [l * 255, l * 255, l * 255];
  const q = l < 0.5 ? l * (1 + s) : l + s - l * s;
  const p = 2 * l - q;
  const f = (t) => {
    t = ((t % 1) + 1) % 1;
    if (t < 1 / 6) return p + (q - p) * 6 * t;
    if (t < 1 / 2) return q;
    if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6;
    return p;
  };
  return [f(h + 1 / 3) * 255, f(h) * 255, f(h - 1 / 3) * 255];
}
