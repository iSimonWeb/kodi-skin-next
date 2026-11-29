// The bias pair, ported from script.next.helper/resources/lib/colours.py: the
// same constants and the same algorithm, over a canvas sample of the art in
// place of Pillow's thumbnail. Keep the two in step.

const SAMPLE_SIZE = 64; // longest side after thumbnailing
const HUE_BINS = 36;
const MIN_SATURATION = 0.2; // below this a pixel is grey and says nothing about hue
const MIN_VALUE = 0.15; // too dark
const MAX_VALUE = 0.95; // too bright
const NEUTRAL_MIN_WEIGHT = 0.02; // mean S*V per pixel under which the art counts as neutral
const SECONDARY_MIN_DEGREES = 40;
const SECONDARY_MIN_SHARE = 0.15; // of the primary bin's weight, so noise doesn't win
const SECONDARY_SHIFT_DEGREES = 25;

const PRIMARY_LIGHTNESS = 0.4;
const PRIMARY_SATURATION = 0.6;
const SECONDARY_LIGHTNESS = 0.28;
const SECONDARY_SATURATION = 0.55;

const NEUTRAL_HUE = 215;
const NEUTRAL_PRIMARY = [NEUTRAL_HUE, 0.34, 0.12]; // hue, lightness, saturation
const NEUTRAL_SECONDARY = [NEUTRAL_HUE + 20, 0.22, 0.1];

const mod1 = (x) => ((x % 1) + 1) % 1;

// colorsys.hls_to_rgb
function hlsToRgb(h, l, s) {
  if (s === 0) return [l, l, l];
  const m2 = l <= 0.5 ? l * (1 + s) : l + s - l * s;
  const m1 = 2 * l - m2;
  const v = (hue) => {
    hue = mod1(hue);
    if (hue < 1 / 6) return m1 + (m2 - m1) * hue * 6;
    if (hue < 0.5) return m2;
    if (hue < 2 / 3) return m1 + (m2 - m1) * (2 / 3 - hue) * 6;
    return m1;
  };
  return [v(h + 1 / 3), v(h), v(h - 1 / 3)];
}

function hex(hueDegrees, lightness, saturation) {
  const rgb = hlsToRgb((((hueDegrees % 360) + 360) % 360) / 360, lightness, saturation);
  return '#' + rgb.map((c) => Math.round(c * 255).toString(16).padStart(2, '0')).join('').toUpperCase();
}

function hueDistance(a, b) {
  const d = Math.abs(a - b) % 360;
  return Math.min(d, 360 - d);
}

function meanHue(bins, indices) {
  let x = 0;
  let y = 0;
  for (const i of indices) {
    x += bins[i][1];
    y += bins[i][2];
  }
  return (((Math.atan2(y, x) * 180) / Math.PI) % 360 + 360) % 360;
}

// Pillow's RGB→HSV conversion, bytes in and bytes out (it truncates).
function hsvBytes(r, g, b) {
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  if (max === min) return [0, 0, max];
  const cr = max - min;
  const rc = (max - r) / cr;
  const gc = (max - g) / cr;
  const bc = (max - b) / cr;
  let h;
  if (r === max) h = bc - gc;
  else if (g === max) h = 2 + rc - bc;
  else h = 4 + gc - rc;
  h = (h / 6 + 1) % 1;
  return [Math.trunc(h * 255), Math.trunc((cr / max) * 255), max];
}

// Draw `src` (an image or canvas) into a new w x h canvas.
function draw(src, w, h) {
  const canvas = document.createElement('canvas');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  ctx.imageSmoothingQuality = 'high';
  ctx.drawImage(src, 0, 0, w, h);
  return canvas;
}

/**
 * Shrink to SAMPLE_SIZE on the longest side. Pillow's draft and thumbnail
 * reduce by whole factors before a final filtered resize; halving in steps
 * keeps the browser close to that, where one big drawImage would skip pixels.
 */
function thumbnail(img) {
  let w = img.naturalWidth;
  let h = img.naturalHeight;
  const scale = Math.min(1, SAMPLE_SIZE / Math.max(w, h));
  const tw = Math.max(1, Math.round(w * scale));
  const th = Math.max(1, Math.round(h * scale));
  let src = img;
  while (w / 2 >= tw && h / 2 >= th) {
    w = Math.round(w / 2);
    h = Math.round(h / 2);
    src = draw(src, w, h);
  }
  return draw(src, tw, th);
}

/** Return [primary, secondary] as "#RRGGBB" for a loaded image. */
export function pairFromImage(img) {
  const canvas = thumbnail(img);
  const w = canvas.width;
  const h = canvas.height;
  const ctx = canvas.getContext('2d', { willReadFrequently: true });
  const px = ctx.getImageData(0, 0, w, h).data;
  const count = w * h;

  // Each bin: [weight, weighted cos, weighted sin].
  const bins = Array.from({ length: HUE_BINS }, () => [0, 0, 0]);
  let total = 0;
  for (let p = 0; p < px.length; p += 4) {
    const [hb, sb, vb] = hsvBytes(px[p], px[p + 1], px[p + 2]);
    const s = sb / 255;
    const v = vb / 255;
    if (s < MIN_SATURATION || v < MIN_VALUE || v > MAX_VALUE) continue;
    const wt = s * v;
    const angle = (hb / 255) * 2 * Math.PI;
    // The hue byte spans the circle as 0-255; the bin index divides by 256.
    const bin = bins[Math.trunc((hb / 256) * HUE_BINS)];
    bin[0] += wt;
    bin[1] += wt * Math.cos(angle);
    bin[2] += wt * Math.sin(angle);
    total += wt;
  }

  if (!count || total / count < NEUTRAL_MIN_WEIGHT) {
    return [hex(...NEUTRAL_PRIMARY), hex(...NEUTRAL_SECONDARY)];
  }

  let top = 0;
  for (let i = 1; i < HUE_BINS; i++) if (bins[i][0] > bins[top][0]) top = i;
  const primary = meanHue(bins, [-1, 0, 1].map((d) => (top + d + HUE_BINS) % HUE_BINS));

  let secondary = (primary + SECONDARY_SHIFT_DEGREES) % 360;
  let far = -1;
  for (let i = 0; i < HUE_BINS; i++) {
    if (bins[i][0] < bins[top][0] * SECONDARY_MIN_SHARE) continue;
    if (hueDistance(meanHue(bins, [i]), primary) < SECONDARY_MIN_DEGREES) continue;
    if (far < 0 || bins[i][0] > bins[far][0]) far = i;
  }
  if (far >= 0) secondary = meanHue(bins, [far]);

  return [hex(primary, PRIMARY_LIGHTNESS, PRIMARY_SATURATION), hex(secondary, SECONDARY_LIGHTNESS, SECONDARY_SATURATION)];
}

// One pair per image, as the service caches them.
const cache = new Map();

export function pairFromUrl(url) {
  if (!cache.has(url)) {
    cache.set(
      url,
      loadImage(url).then(pairFromImage, () => null),
    );
  }
  return cache.get(url);
}

function loadImage(url) {
  const img = new Image();
  img.src = url;
  return img.decode().then(() => img);
}

// How long focus must hold before the backdrop follows it (the service's wait).
export const HOLD_MS = 150;
// The slot crossfade; matches --t-bias-flip in kodi.css. This single 400 ms
// crossfade, as the spike measured it, stands in for PLAN §4.5's glow fading
// out and back in over 120 + 360 ms.
export const FLIP_MS = 400;

/**
 * The bias backdrop behind the page: two slots, each an opaque base, a glow from the
 * top-right corner, a glow from the bottom-left corner and the fanart at 30%.
 * A new item fills the idle slot, waits for its fanart to load, then the slots
 * swap. Without fanart a slot's glows fall back to the accent.
 */
export class Backdrop {
  constructor(el, { onPair } = {}) {
    this.onPair = onPair;
    this.slots = [0, 1].map(() => {
      const slot = document.createElement('div');
      slot.className = 'bias-slot';
      slot.innerHTML =
        '<div class="bias-base"></div><div class="bias-glow bias-glow--tr"></div>' +
        '<div class="bias-glow bias-glow--bl"></div><img class="bias-fanart" alt="" hidden>';
      slot.classList.add('is-fallback');
      el.append(slot);
      return slot;
    });
    this.active = 0;
    this.shown = undefined;
    this.wanted = undefined;
    this.timer = 0;
    this.flippedAt = 0;
    this.slots[0].classList.add('is-active');
  }

  /** Focus landed on an item with this fanart (or null). */
  focus(fanart) {
    this.wanted = fanart;
    clearTimeout(this.timer);
    this.timer = setTimeout(() => this.publish(fanart), HOLD_MS);
  }

  async publish(fanart) {
    if (fanart === this.shown) return;
    const pair = fanart ? await pairFromUrl(fanart) : null;
    // Wait out a running crossfade, as the service does.
    const wait = this.flippedAt + FLIP_MS - performance.now();
    if (wait > 0) await new Promise((r) => setTimeout(r, wait));
    if (fanart !== this.wanted || fanart === this.shown) return;

    const idle = this.slots[1 - this.active];
    const img = idle.querySelector('.bias-fanart');
    idle.style.setProperty('--bias-1', pair?.[0] ?? 'var(--accent)');
    idle.style.setProperty('--bias-2', pair?.[1] ?? 'var(--accent)');
    if (fanart) {
      img.src = fanart;
      await img.decode().catch(() => {});
    } else {
      img.removeAttribute('src');
    }
    img.hidden = !fanart;
    idle.classList.toggle('is-fallback', !pair);
    if (fanart !== this.wanted) return;

    this.slots[this.active].classList.remove('is-active');
    idle.classList.add('is-active');
    this.active = 1 - this.active;
    this.shown = fanart;
    this.flippedAt = performance.now();
    this.onPair?.(pair);
  }
}
