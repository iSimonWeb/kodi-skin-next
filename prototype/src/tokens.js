// The tokens page: colour tokens, the type scale and the focus system on real
// library data, under the Kodi-honest rules in docs/PLAN.md §3.
import { PRESETS, accentFor } from './accent.js';
import { Backdrop } from './bias.js';
import {
  clearlogoOf, clock, fanartOf, landscapeOf, loadLibrary, metaTokens, posterOf,
  resumeOf, squareOf, subtitleOf, titleOf,
} from './library.js';
import { Nav } from './nav.js';
import { STAGE_H, STAGE_W, fitStage, groupScroll, listOffset, offsetWithin } from './stage.js';

const $ = (sel) => document.querySelector(sel);
const root = document.documentElement;
const STORE = 'next.prototype.tokens';

// Layout and timing live in kodi.css; read them back rather than repeat them.
// Custom properties come back as written, so "48px" and "200ms" parse alike.
const cssNumber = (name, node = root) => parseFloat(getComputedStyle(node).getPropertyValue(name));

const state = {
  mode: 'dark',
  accent: 'kodi',
  reduce: false,
  lite: false,
  clock24: true,
  ...JSON.parse(localStorage.getItem(STORE) || '{}'),
};

const nav = new Nav();
const page = $('#page');
let scrollY = 0;
let focusedItem = null;
let pair = null;

fitStage($('#stage'));
const backdrop = new Backdrop($('#backdrop'), {
  onPair: (p) => {
    pair = p;
    renderSwatches();
  },
});

// ---- small DOM helpers ----

function el(tag, cls, text) {
  const n = document.createElement(tag);
  if (cls) n.className = cls;
  if (text != null) n.textContent = text;
  return n;
}

function pill(label) {
  const p = el('div', 'pill');
  p.append(el('span', 'pill__dot'), el('span', null, label));
  return p;
}

// The grouplist scroll: bring a section inside the safe margins.
function bringIntoView(section) {
  const top = offsetWithin(section, page);
  const safeY = cssNumber('--safe-y');
  const next = Math.max(0, groupScroll(top, top + section.offsetHeight, scrollY, safeY, STAGE_H - safeY));
  if (next !== scrollY) {
    scrollY = next;
    page.style.transform = `translateY(${-scrollY}px)`;
  }
}

// ---- state ----

function apply() {
  localStorage.setItem(STORE, JSON.stringify(state));
  root.dataset.mode = state.mode;
  root.classList.toggle('reduce-motion', state.reduce);
  root.classList.toggle('lite', state.lite);
  const preset = PRESETS.find((p) => p.id === state.accent) || PRESETS[0];
  root.style.setProperty('--accent', accentFor(preset.hex, state.mode));

  for (const p of $('#modes').children) p.classList.toggle('is-selected', p.dataset.mode === state.mode);
  for (const p of $('#accents').children) {
    p.style.setProperty('--c', accentFor(p.dataset.hex, state.mode));
    p.classList.toggle('is-selected', p.dataset.id === state.accent);
  }
  renderSettings();
  renderSwatches();
  renderSpecimen();
}

// ---- top: mode pills and accent picks ----

function buildTop() {
  for (const [mode, label] of [['dark', 'Dark'], ['light', 'Light']]) {
    const p = pill(label);
    p.dataset.mode = mode;
    $('#modes').append(p);
  }
  for (const preset of PRESETS) {
    const p = el('div', 'pick');
    p.dataset.id = preset.id;
    p.dataset.hex = preset.hex;
    p.append(el('div', 'swatch-pick__dot'), el('div', 'pick__sel'), el('div', 'pick__ring'),
      el('div', 'pick__label t-meta', preset.name));
    $('#accents').append(p);
  }

  let lastTop = 'accents';
  const top = $('#top');
  nav.add('modes', {
    el: $('#modes'),
    items: () => [...$('#modes').children],
    right: 'accents',
    down: 'posters',
    onFocus: () => { lastTop = 'modes'; bringIntoView(top); },
    onSelect: (i, item) => { state.mode = item.dataset.mode; apply(); },
  });
  nav.add('accents', {
    el: $('#accents'),
    items: () => [...$('#accents').children],
    left: 'modes',
    down: 'posters',
    index: Math.max(0, PRESETS.findIndex((p) => p.id === state.accent)),
    onFocus: () => { lastTop = 'accents'; bringIntoView(top); },
    onSelect: (i, item) => { state.accent = item.dataset.id; apply(); },
  });
  return () => lastTop;
}

// ---- swatches ----

function renderSwatches() {
  const css = getComputedStyle(root);
  const tok = (name) => css.getPropertyValue(`--${name}`).trim().toUpperCase();
  const rows = [
    ['room', tok('room')],
    ['seat', tok('seat')],
    ['screen', tok('screen')],
    ['dim', tok('dim')],
    ['line', tok('line')],
    ['accent', tok('accent')],
    ['bias', pair?.[0] ?? 'accent'],
    ['bias, second', pair?.[1] ?? 'accent'],
  ];
  $('#swatches').replaceChildren(...rows.map(([name, hex]) => {
    const s = el('div', 'swatch');
    const chip = el('div', 'swatch__chip');
    chip.style.setProperty('--c', hex.startsWith('#') ? hex : 'var(--accent)');
    const text = el('div');
    text.append(el('div', 'swatch__name', name), el('div', 't-meta t-dim', hex));
    s.append(chip, text);
    return s;
  }));
}

// ---- type specimen, filled from the focused item ----

function renderSpecimen() {
  const item = focusedItem;
  if (!item) return;
  const now = new Date();
  const time = now.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', hour12: !state.clock24 });
  const resume = resumeOf(item) && item.resume.position;
  const meta = el('div', 't-meta meta');
  meta.append(...metaTokens(item).map((t) => el('span', null, t)));
  const lines = [
    ['Clock', '120 Bricolage SemiBold', el('div', 't-clock', time)],
    ['Hero title', '88 Bricolage ExtraBold', el('div', 't-hero nowrap', titleOf(item))],
    ['Window heading', '56 Bricolage ExtraBold', el('div', 't-heading', item.type === 'episode' ? 'TV shows' : 'Movies')],
    ['Row title', '40 Bricolage SemiBold', el('div', 't-row', 'Continue watching')],
    ['List item', '32 Atkinson Regular', el('div', 't-item', resume ? `Resume from ${clock(resume)}` : 'Play from the beginning')],
    ['Body', '26 Atkinson Regular', el('div', 't-body specimen__plot', item.plot || '')],
    ['Metadata', '22 Atkinson Medium', meta],
  ];
  $('#specimen').replaceChildren(...lines.flatMap(([role, face, sample]) => {
    const label = el('div', 'specimen__label t-meta');
    label.append(el('span', null, role), el('span', 't-dim', face));
    return [label, sample];
  }));
}

// ---- cards and rows ----

function card(shape, { item, art, title, sub, progress }) {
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

function buildRow(id, shape, entries, { up, down }) {
  const strip = $(`#${id}`);
  const section = strip.closest('section');
  strip.replaceChildren(...entries.map((e) => card(shape, e)));
  // The card width comes from its shape class; the row runs from the safe
  // margin to the right edge of the stage.
  const probe = card(shape, {});
  strip.append(probe);
  const width = cssNumber('--w', probe);
  probe.remove();
  const gap = cssNumber('--gap');
  const visible = Math.floor((STAGE_W - cssNumber('--safe-x') + gap) / (width + gap));
  let offset = 0;
  nav.add(id, {
    el: strip,
    items: () => [...strip.children],
    up,
    down,
    onFocus: (i) => {
      offset = listOffset(i, offset, visible);
      strip.style.transform = `translateX(${-offset * (width + gap)}px)`;
      bringIntoView(section);
      focusItem(entries[i].item);
    },
    onSelect: (i) => entries[i].item && openInfo(entries[i].item),
    onInfo: (i) => entries[i].item && openInfo(entries[i].item),
    onContext: (i) => entries[i].item && openMenu(entries[i].item),
  });
}

function focusItem(item) {
  if (!item) {
    backdrop.focus(null);
    return;
  }
  focusedItem = item;
  backdrop.focus(fanartOf(item));
  renderSpecimen();
  renderButtons();
}

// ---- buttons ----

function buttonLabels() {
  const item = focusedItem;
  const resume = item && resumeOf(item) ? item.resume.position : 0;
  return resume
    ? [`Resume from ${clock(resume)}`, 'Play from the beginning', 'Details', 'Add to favourites']
    : ['Play', 'Details', 'Add to favourites'];
}

function renderButtons() {
  const box = $('#buttons');
  const labels = buttonLabels();
  if ([...box.children].map((b) => b.textContent).join('|') === labels.join('|')) return;
  box.replaceChildren(...labels.map(pill));
  if (nav.current?.id === 'buttons') nav.refresh();
}

// ---- settings list ----

const SETTINGS = [
  {
    label: 'Mode',
    help: 'Dark suits a dim room, Light suits daytime viewing. The player stays dark in both.',
    options: [['Dark', 'dark'], ['Light', 'light']],
    get: () => state.mode,
    set: (v) => { state.mode = v; },
  },
  {
    label: 'Accent',
    help: 'Colours focus, progress and toggles. Each colour has a light-mode version that keeps text on it readable.',
    options: PRESETS.map((p) => [p.name, p.id]),
    get: () => state.accent,
    set: (v) => { state.accent = v; },
  },
  {
    label: 'Reduce motion',
    help: 'Removes zooms and slides, and keeps short fades.',
    options: [['Off', false], ['On', true]],
    get: () => state.reduce,
    set: (v) => { state.reduce = v; },
  },
  {
    label: 'Lite mode',
    help: 'For low-power boxes: no glow behind the artwork and no colour crossfade.',
    options: [['Off', false], ['On', true]],
    get: () => state.lite,
    set: (v) => { state.lite = v; },
  },
  {
    label: 'Clock',
    help: 'How the clock shows the time.',
    options: [['24-hour', true], ['12-hour', false]],
    get: () => state.clock24,
    set: (v) => { state.clock24 = v; },
  },
];

function buildSettings() {
  const list = $('#settings');
  for (const s of SETTINGS) {
    const item = el('div', 'list__item');
    item.append(el('span', 't-item', s.label), el('span', 'list__value'));
    list.append(item);
  }
  const items = () => [...list.querySelectorAll('.list__item')];
  const step = (i, d) => {
    const s = SETTINGS[i];
    const at = s.options.findIndex(([, v]) => v === s.get());
    s.set(s.options[(at + d + s.options.length) % s.options.length][1]);
    apply();
  };
  nav.add('settings', {
    el: list,
    axis: 'y',
    items,
    up: 'buttons',
    onFocus: (i) => {
      list.querySelector('.list__focus').style.transform = `translateY(${i * cssNumber('--list-row')}px)`;
      $('#settings-help').textContent = SETTINGS[i].help;
      bringIntoView($('#controls'));
    },
    onBlur: () => { $('#settings-help').textContent = ''; },
    onSelect: (i) => step(i, 1),
    // A spinner setting: Left and Right change the value.
    onKey: (action, i) => {
      if (action === 'left' || action === 'right') {
        step(i, action === 'right' ? 1 : -1);
        return true;
      }
      return false;
    },
  });
}

function renderSettings() {
  const items = $('#settings').querySelectorAll('.list__item');
  SETTINGS.forEach((s, i) => {
    const opt = s.options.find(([, v]) => v === s.get());
    if (items[i]) items[i].querySelector('.list__value').textContent = opt?.[0] ?? '';
  });
}

// ---- dialogs ----

function openDialog(panel, groups, initial) {
  const dlg = el('div', 'dialog');
  dlg.append(el('div', 'dialog__scrim'), panel);
  $('#dialogs').append(dlg);
  const close = () => {
    nav.popLayer();
    dlg.classList.add('is-closing');
    setTimeout(() => dlg.remove(), cssNumber('--t-window'));
  };
  nav.pushLayer({ onBack: close });
  groups(close);
  nav.focus(initial);
  return close;
}

function openInfo(item) {
  const panel = el('div', 'dialog__panel info');
  const text = el('div', 'info__text');
  const logo = clearlogoOf(item);
  if (logo) {
    const img = el('img', 'info__logo');
    img.src = logo;
    img.alt = titleOf(item);
    text.append(img);
  } else {
    text.append(el('div', 't-heading', titleOf(item)));
  }
  const sub = subtitleOf(item);
  if (item.type === 'episode' && sub) text.append(el('div', 't-item', sub));
  const meta = el('div', 't-meta meta t-dim');
  meta.append(...metaTokens(item).map((t) => el('span', null, t)));
  text.append(meta, el('p', 't-body info__plot', item.plot || ''));
  const buttons = el('div', 'pills');
  const resume = resumeOf(item) ? item.resume.position : 0;
  buttons.append(pill(resume ? `Resume from ${clock(resume)}` : 'Play'), pill('Close'));
  text.append(buttons);
  panel.append(text, card('landscape', { item, art: landscapeOf(item), title: '', progress: resumeOf(item) }));
  openDialog(panel, (close) => {
    nav.add('info-buttons', {
      el: buttons,
      items: () => [...buttons.children],
      onSelect: (i) => { if (i === 1) close(); },
    });
  }, 'info-buttons');
}

function openMenu(item) {
  const panel = el('div', 'dialog__panel menu');
  const list = el('div', 'list');
  list.append(el('div', 'list__focus'));
  const resume = resumeOf(item) ? item.resume.position : 0;
  const entries = [
    resume ? `Resume from ${clock(resume)}` : 'Play',
    'Information',
    item.playcount ? 'Mark as unwatched' : 'Mark as watched',
    'Add to favourites',
  ];
  for (const label of entries) {
    const row = el('div', 'list__item');
    row.append(el('span', 't-item', label));
    list.append(row);
  }
  panel.append(list);
  openDialog(panel, (close) => {
    nav.add('menu', {
      el: list,
      axis: 'y',
      items: () => [...list.querySelectorAll('.list__item')],
      onFocus: (i) => { list.querySelector('.list__focus').style.transform = `translateY(${i * cssNumber('--list-row')}px)`; },
      onSelect: (i) => {
        close();
        if (i === 1) setTimeout(() => openInfo(item), cssNumber('--t-window'));
      },
    });
  }, 'menu');
}

// ---- start ----

async function main() {
  const lastTop = buildTop();
  buildSettings();

  let lib;
  try {
    lib = await loadLibrary();
  } catch (err) {
    $('#specimen').replaceChildren(el('p', 't-body', err.message));
    apply();
    nav.focus('accents');
    return;
  }

  const movies = lib.recent_movies.map((item) => ({
    item, art: posterOf(item), title: titleOf(item), sub: subtitleOf(item),
  }));
  const resuming = lib.continue_watching.map((item) => ({
    item, art: landscapeOf(item), title: titleOf(item), sub: subtitleOf(item), progress: resumeOf(item),
  }));
  // While the music library is empty the row shows seat cards without art.
  const albums = lib.recent_albums.length
    ? lib.recent_albums.map((item) => ({ item, art: squareOf(item), title: titleOf(item), sub: subtitleOf(item) }))
    : Array.from({ length: 8 }, () => ({
        item: null, art: null, title: 'No albums yet', sub: 'Albums appear here once the music library has some',
      }));

  buildRow('posters', 'poster', movies, { up: lastTop, down: 'landscape' });
  buildRow('landscape', 'landscape', resuming, { up: 'posters', down: 'square' });
  buildRow('square', 'square', albums, { up: 'landscape', down: 'buttons' });

  nav.add('buttons', {
    el: $('#buttons'),
    items: () => [...$('#buttons').children],
    up: 'square',
    down: 'settings',
    onFocus: () => bringIntoView($('#controls')),
    onSelect: (i, item) => {
      if (item.textContent === 'Details' && focusedItem) openInfo(focusedItem);
    },
  });

  focusedItem = movies[0]?.item ?? resuming[0]?.item ?? null;
  renderButtons();
  apply();
  nav.focus('accents');
  setInterval(renderSpecimen, 10_000);
}

main();
