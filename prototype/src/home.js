// Home (PLAN §4.3–4.5): the top bar, the hero slideshow over full-bleed fanart,
// and rows of cards on the bias backdrop. Down from the hero hands off to the
// rows; Up from the first row, or Back, brings the hero back.
import { PRESETS, accentFor } from './accent.js';
import { Backdrop } from './bias.js';
import { card, el, pill } from './cards.js';
import {
  clearlogoOf, clock, fanartOf, landscapeOf, loadLibrary, metaTokens, playerUrl, posterOf,
  resumeOf, squareOf, subtitleOf, titleOf,
} from './library.js';
import { Nav } from './nav.js';
import { fitStage, listOffset, offsetWithin, rowFit } from './stage.js';
import searchIcon from '@skin/media/icons/search.png';
import settingsIcon from '@skin/media/icons/settings.png';

const $ = (sel) => document.querySelector(sel);
const root = document.documentElement;
const stage = $('#stage');
// Shared with the tokens page, so mode, accent and the motion settings agree.
const STORE = 'next.prototype.tokens';

const HERO_SLIDES = 5;
const HERO_SLIDE_MS = 9000; // Kodi: the hero list's <autoscroll time="9000">
const PLACEHOLDERS = 8; // seat cards in a row the library can't fill yet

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
const backdrop = new Backdrop($('#backdrop'));
fitStage(stage);

function apply() {
  localStorage.setItem(STORE, JSON.stringify(state));
  root.dataset.mode = state.mode;
  root.classList.toggle('reduce-motion', state.reduce);
  root.classList.toggle('lite', state.lite);
  const preset = PRESETS.find((p) => p.id === state.accent) || PRESETS[0];
  root.style.setProperty('--accent', accentFor(preset.hex, state.mode));
}

// D flips dark and light: a prototype shortcut for the skin's Mode setting.
window.addEventListener('keydown', (e) => {
  if (e.key !== 'd' && e.key !== 'D') return;
  state.mode = state.mode === 'dark' ? 'light' : 'dark';
  apply();
});

function tick() {
  $('#clock').textContent = new Date().toLocaleTimeString('en-GB', {
    hour: '2-digit', minute: '2-digit', hour12: !state.clock24,
  });
}

// ---- hero and rows: which one holds the screen ----

let view = 'hero';
let focusedRow = 0;

function setView(next) {
  if (next === view) return;
  view = next;
  stage.classList.toggle('is-hero', view === 'hero');
  stage.classList.toggle('is-rows', view === 'rows');
  // The handoff runs on its own timing; later row moves use the scrolltime.
  stage.classList.add('is-handoff');
  clearTimeout(setView.timer);
  setView.timer = setTimeout(() => stage.classList.remove('is-handoff'), cssNumber('--t-handoff'));
  placeRows();
  if (view === 'hero') hero?.resume();
  else hero?.pause();
}

// ---- top bar ----

const MENU = ['Home', 'Movies', 'TV shows', 'Music', 'Live TV', 'Add-ons'];
const ICONS = [['Search', searchIcon], ['Settings', settingsIcon]];

function buildBar() {
  const menu = $('#bar-menu');
  for (const label of MENU) {
    const p = pill(label);
    p.classList.add('bar__item');
    p.classList.toggle('is-current', label === 'Home');
    menu.append(p);
  }
  ICONS.forEach(([label, icon], i) => {
    const p = el('div', 'pill bar__item bar__item--icon');
    p.setAttribute('aria-label', label);
    if (i === 0) p.classList.add('bar__item--push');
    const glyph = el('i', 'bar__icon');
    glyph.style.maskImage = glyph.style.webkitMaskImage = `url(${icon})`;
    p.append(glyph);
    menu.append(p);
  });
  nav.add('bar', {
    el: menu,
    items: () => [...menu.children],
    down: 'hero',
    onFocus: () => {
      setView('hero');
      hero?.publish();
    },
  });
}

// ---- hero slideshow ----

class Hero {
  constructor(items) {
    this.items = items;
    this.index = 0;
    this.timer = 0;
    this.slots = [0, 1].map(() => {
      const img = el('img', 'hero-art__slot');
      img.alt = '';
      $('#hero-art-zoom').append(img);
      return img;
    });
    this.active = 0;
    this.shownArt = undefined;
    stage.style.setProperty('--slide-ms', `${HERO_SLIDE_MS}ms`);
    $('#hero-dots').replaceChildren(...items.map(() => {
      const d = el('div', 'hero__dot');
      d.append(el('i'));
      return d;
    }));
  }

  get item() {
    return this.items[this.index];
  }

  async show(index) {
    this.index = index;
    const item = this.item;
    this.renderInfo(item);
    this.renderButtons(item);
    [...$('#hero-dots').children].forEach((d, i) => {
      d.classList.toggle('is-current', false);
      if (i === index) {
        void d.offsetWidth; // restart the fill
        d.classList.add('is-current');
      }
    });
    this.schedule();
    if (view === 'hero') this.publish();

    // Same art as on screen (a resume, or one slide): nothing to crossfade.
    const art = fanartOf(item);
    if (art === this.shownArt) return;
    this.shownArt = art;
    const idle = this.slots[1 - this.active];
    if (art) {
      idle.src = art;
      await idle.decode().catch(() => {});
    }
    if (this.item !== item) return;
    this.slots[this.active].classList.remove('is-shown');
    if (art) idle.classList.add('is-shown');
    this.active = 1 - this.active;
  }

  renderInfo(item) {
    const title = $('#hero-title');
    const logo = clearlogoOf(item);
    if (logo) {
      const img = el('img', 'hero__logo');
      img.src = logo;
      img.alt = titleOf(item);
      const tint = el('div', 'hero__logo hero__logo--tint');
      tint.style.maskImage = tint.style.webkitMaskImage = `url(${logo})`;
      title.replaceChildren(img, tint);
    } else {
      title.replaceChildren(el('div', 't-hero hero__fallback', titleOf(item)));
    }
    $('#hero-meta').replaceChildren(...metaTokens(item).map((t) => el('span', null, t)));
    $('#hero-plot').textContent = item.plot || '';
    for (const n of [title, $('#hero-text')]) {
      n.classList.remove('is-entering');
      void n.offsetWidth;
      n.classList.add('is-entering');
    }
  }

  renderButtons(item) {
    const resume = resumeOf(item) ? item.resume.position : 0;
    const labels = [resume ? `Resume from ${clock(resume)}` : 'Play', 'Details'];
    const box = $('#hero-buttons');
    if ([...box.children].map((b) => b.textContent).join('|') === labels.join('|')) return;
    box.replaceChildren(...labels.map(pill));
    if (nav.current?.id === 'hero') nav.refresh();
  }

  schedule() {
    clearTimeout(this.timer);
    if (view !== 'hero' || this.items.length < 2) return;
    this.timer = setTimeout(() => this.show((this.index + 1) % this.items.length), HERO_SLIDE_MS);
  }

  /** The bias follows the hero while it holds the screen. */
  publish() {
    backdrop.focus(fanartOf(this.item));
  }

  pause() {
    clearTimeout(this.timer);
  }

  resume() {
    // The slide restarts its time, as Kodi's autoscroll does after focus moves.
    this.show(this.index);
  }
}

let hero;

function buildHero(items, lib) {
  hero = new Hero(items);
  nav.add('hero', {
    el: $('#hero-buttons'),
    items: () => [...$('#hero-buttons').children],
    up: 'bar',
    down: 'row-0',
    onFocus: () => setView('hero'),
    // Play or Resume opens the player on the slide's item.
    onSelect: (i) => {
      if (i === 0) location.href = playerUrl(lib, hero.item);
    },
  });
  hero.show(0);
}

// ---- rows ----

const rowsEl = $('#rows');

// The rows' group slides so the focused row's title sits under the compact bar,
// or, while the hero holds the screen, so the first row peeks in below it.
function placeRows() {
  const sections = [...rowsEl.children];
  if (!sections.length) return;
  // Without a hero the rows hold the screen whichever group has focus.
  const rows = view === 'rows' || !hero;
  const anchor = cssNumber(rows ? '--rows-focus' : '--rows-rest');
  const target = sections[rows ? focusedRow : 0];
  rowsEl.style.transform = `translateY(${anchor - offsetWithin(target, rowsEl)}px)`;
  sections.forEach((s, i) => s.classList.toggle('is-above', rows && i < focusedRow));
}

function buildRows(defs, top) {
  defs.forEach((def, r) => {
    const section = el('section', 'row');
    const strip = el('div', 'row__strip');
    const clip = el('div', 'row__clip');
    clip.append(strip);
    section.append(el('h2', 't-row row__title', def.title), clip);
    rowsEl.append(section);

    strip.append(...def.entries.map((e) => card(def.shape, e)));
    const width = cssNumber('--w', strip.firstElementChild);
    const gap = cssNumber('--gap');
    const { visible, labelWidth } = rowFit(width, gap, cssNumber('--safe-x'));
    strip.style.setProperty('--label-w', `${labelWidth}px`);
    let offset = 0;

    nav.add(`row-${r}`, {
      el: strip,
      items: () => [...strip.children],
      up: r === 0 ? top : `row-${r - 1}`,
      down: r + 1 < defs.length ? `row-${r + 1}` : null,
      onFocus: (i) => {
        focusedRow = r;
        setView('rows');
        $('#bar-section').textContent = def.section;
        offset = listOffset(i, offset, visible);
        strip.style.transform = `translateX(${-offset * (width + gap)}px)`;
        placeRows();
        const item = def.entries[i].item;
        backdrop.focus(item ? fanartOf(item) : null);
      },
      onKey: (action) => {
        if (action !== 'back') return false;
        nav.focus('hero');
        return true;
      },
    });
  });
}

const entry = (art) => (item) => ({
  item, art: art(item), title: titleOf(item), sub: subtitleOf(item), progress: resumeOf(item),
});

const placeholders = (title, sub) =>
  Array.from({ length: PLACEHOLDERS }, () => ({ item: null, art: null, title, sub }));

function rowDefs(lib) {
  const square = (items, title, sub) =>
    items.length ? items.map(entry(squareOf)) : placeholders(title, sub);
  return [
    { title: 'Continue watching', section: 'Home', shape: 'landscape', entries: lib.continue_watching.map(entry(landscapeOf)) },
    { title: 'Recently added movies', section: 'Movies', shape: 'poster', entries: lib.recent_movies.map(entry(posterOf)) },
    { title: 'Recently added episodes', section: 'TV shows', shape: 'landscape', entries: lib.recent_episodes.map(entry(landscapeOf)) },
    { title: 'TV shows', section: 'TV shows', shape: 'landscape', entries: lib.tvshows.map(entry(landscapeOf)) },
    {
      title: 'Recently added albums', section: 'Music', shape: 'square',
      entries: square(lib.recent_albums, 'No albums yet', 'Albums appear here once the music library has some'),
    },
    {
      // Kodi's radio comes from PVR, so it lives under Live TV.
      title: 'Radio', section: 'Live TV', shape: 'square',
      entries: square(lib.radio, 'No radio stations yet', 'Stations appear here once a PVR add-on provides them'),
    },
  ].filter((d) => d.entries.length);
}

/**
 * Hero slides: films and shows, alternating, preferring those with fanart. A
 * library without any fanart still gets slides; the glow falls back to the accent.
 */
function heroItems(lib) {
  const out = [];
  const withArt = (items) => items.filter(fanartOf);
  const any = withArt(lib.recent_movies).length || withArt(lib.tvshows).length;
  const a = any ? withArt(lib.recent_movies) : lib.recent_movies;
  const b = any ? withArt(lib.tvshows) : lib.tvshows;
  for (let i = 0; out.length < HERO_SLIDES && (i < a.length || i < b.length); i++) {
    if (a[i]) out.push(a[i]);
    if (b[i] && out.length < HERO_SLIDES) out.push(b[i]);
  }
  return out;
}

// ---- start ----

async function main() {
  apply();
  tick();
  setInterval(tick, 10_000);
  buildBar();

  let lib;
  try {
    lib = await loadLibrary();
  } catch (err) {
    $('#hero-plot').textContent = err.message;
    nav.focus('bar');
    return;
  }
  const slides = heroItems(lib);
  buildRows(rowDefs(lib), slides.length ? 'hero' : 'bar');
  if (slides.length) {
    buildHero(slides, lib);
    placeRows();
    nav.focus('hero');
  } else {
    // Nothing to show in the hero: it stays hidden and Home rests on the first row.
    stage.classList.add('no-hero');
    nav.group('bar').down = 'row-0';
    nav.focus('row-0');
    if (!nav.current) nav.focus('bar');
  }
}

main();
