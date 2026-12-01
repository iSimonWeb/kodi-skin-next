// DOM builders shared by the prototype pages: the Kodi controls they stand for
// are described in kodi.css.

export function el(tag, cls, text) {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text != null) n.textContent = text;
  return n;
}

/** Phosphor codepoints, as tools/brand/icons.txt lists them (a test keeps the two in step). */
export const ICONS = {
  play: 0xe3d0,
  pause: 0xe39e,
  stop: 0xe46c,
  'skip-back': 0xe5a4,
  'skip-forward': 0xe5a6,
  'closed-captioning': 0xe1a4,
  'speaker-high': 0xe44a,
  'bookmark-simple': 0xe0ea,
  gear: 0xe270,
  'dots-three-outline-vertical': 0xe206,
  'magnifying-glass': 0xe30c,
  star: 0xe46a,
  'caret-left': 0xe138,
  'caret-right': 0xe13a,
  info: 0xe2ce,
  check: 0xe182,
  x: 0xe4f6,
  house: 0xe2c2,
  'film-strip': 0xe792,
  television: 0xe754,
  'music-notes': 0xe340,
  broadcast: 0xe0f2,
  'puzzle-piece': 0xe596,
};

/** The sizes Font.xml defines as next_icon{size} and next_icon_fill{size}. */
export const ICON_SIZES = [26, 32, 40, 56, 88];

/** The allowed size nearest half a container's diameter; a tie goes to the smaller. */
export function iconSizeFor(diameter) {
  const half = diameter / 2;
  return ICON_SIZES.reduce((best, s) => (Math.abs(s - half) < Math.abs(best - half) ? s : best));
}

/** An icon label: one codepoint in next_icon{size}, or next_icon_fill{size} when filled. */
export function icon(name, { fill = false, size = 32 } = {}) {
  if (!Object.hasOwn(ICONS, name)) throw new Error(`no icon ${name}`);
  const code = ICONS[name];
  if (!ICON_SIZES.includes(size)) throw new Error(`no icon font at ${size}`);
  const i = el('i', `icon icon--${size}${fill ? ' icon--fill' : ''}`, String.fromCodePoint(code));
  i.setAttribute('aria-hidden', 'true');
  return i;
}

export function pill(label) {
  const p = el('div', 'pill');
  p.append(el('span', 'pill__dot'), el('span', null, label));
  return p;
}

/** A card: art through its shape's mask, an optional resume line, the ring and the label. */
export function card(shape, { item, art, title, sub, progress }) {
  const c = el('div', `card card--${shape}`);
  const zoom = el('div', 'card__zoom');
  if (art) {
    const img = el('img', 'card__art');
    img.src = art;
    img.alt = '';
    img.loading = 'lazy';
    zoom.append(img);
  } else {
    // A real item without art carries its title; a placeholder stays blank.
    zoom.append(el('div', 'card__art card__art--empty t-body', item ? title : null));
  }
  if (progress) {
    const bar = el('div', 'card__progress');
    const fill = el('i');
    fill.style.width = `${(progress * 100).toFixed(1)}%`;
    bar.append(fill);
    zoom.append(bar);
  }
  zoom.append(el('div', 'card__ring'));
  const label = el('div', 'card__label');
  label.append(el('div', 'card__title nowrap', title));
  if (sub) label.append(el('div', 'card__sub nowrap', sub));
  c.append(zoom, label);
  return c;
}
