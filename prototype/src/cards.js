// DOM builders shared by the prototype pages: the Kodi controls they stand for
// are described in kodi.css.

export function el(tag, cls, text) {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text != null) n.textContent = text;
  return n;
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
