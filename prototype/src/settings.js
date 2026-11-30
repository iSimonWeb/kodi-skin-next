// Skin settings (PLAN §4.1, Phase 2's skin settings): mode, accent, reduce
// motion, lite mode and the clock, in a settings list with a live preview.
// Kodi: a custom SkinSettings window. Values are Skin.String and
// Skin.HasSetting; the helper add-on validates a typed hex and works out Auto.
import { PRESETS, ROOM, accentFor } from './accent.js';
import { Backdrop } from './bias.js';
import { card, el, pill } from './cards.js';
import { clock, landscapeOf, loadLibrary, resumeOf, subtitleOf, titleOf } from './library.js';
import { Nav } from './nav.js';
import {
  CUSTOM, accentName, applyPrefs, baseAccent, loadPrefs, parseHex, savePrefs, watchAuto,
} from './prefs.js';
import { fitStage } from './stage.js';
import { PLACE, autoMode, sunTimes } from './sun.js';
import backspaceIcon from '@skin/media/icons/keyboard/backspace.png';
import spaceIcon from '@skin/media/icons/keyboard/spacebar.png';

const $ = (sel) => document.querySelector(sel);
const root = document.documentElement;
const HOME = 'home.html';
const SWATCH_COLUMNS = 7; // the presets and the custom pick, in two rows
const CLOCK_TICK_MS = 10_000;
const DAY_MS = 86_400_000;

const cssNumber = (name, node = root) => parseFloat(getComputedStyle(node).getPropertyValue(name));

const state = loadPrefs(); // shared with the other pages
const nav = new Nav();
fitStage($('#stage'));
new Backdrop($('#backdrop')); // no fanart here: the glows take the accent

let mode = 'dark'; // the mode on screen

function apply() {
  savePrefs(state);
  render();
}

function render() {
  mode = applyPrefs(state);
  renderList();
  renderSwatches();
  preview(previewing);
  renderSun();
  tick();
}

function tick() {
  $('#clock').textContent = timeOf(new Date());
}

function timeOf(date, timeZone) {
  return date.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit', hour12: !state.clock24, timeZone });
}

// ---- the settings list ----

const SETTINGS = [
  {
    id: 'mode',
    label: 'Mode',
    help: 'Dark suits a dim room and Light suits daytime viewing. Auto turns light at sunrise and dark at sunset. The player stays dark.',
    options: [['Dark', 'dark'], ['Light', 'light'], ['Auto', 'auto']],
    get: () => state.mode,
    set: (v) => { state.mode = v; },
  },
  {
    id: 'accent',
    label: 'Accent',
    help: 'Colours focus, progress and toggles. Press Right to choose one, or the last swatch to enter your own as a hex code.',
  },
  {
    id: 'reduce',
    label: 'Reduce motion',
    help: 'Removes zooms and slides, and keeps short fades.',
    toggle: true,
    get: () => state.reduce,
    set: (v) => { state.reduce = v; },
  },
  {
    id: 'lite',
    label: 'Lite mode',
    help: 'For low-power boxes: no glow behind the artwork and no colour crossfade.',
    toggle: true,
    get: () => state.lite,
    set: (v) => { state.lite = v; },
  },
  {
    id: 'clock',
    label: 'Clock',
    help: 'How the clock shows the time.',
    options: [['24-hour', true], ['12-hour', false]],
    get: () => state.clock24,
    set: (v) => { state.clock24 = v; },
  },
];

const listItems = () => [...$('#list').querySelectorAll('.list__item')];

function buildList() {
  const list = $('#list');
  for (const s of SETTINGS) {
    const item = el('div', 'list__item');
    const value = el('span', 'list__value');
    item.append(el('span', 't-item', s.label), value);
    list.append(item);
  }
  // A spinner steps through its options; a toggle flips.
  const step = (s, d) => {
    if (s.toggle) {
      s.set(!s.get());
    } else {
      const at = s.options.findIndex(([, v]) => v === s.get());
      s.set(s.options[(at + d + s.options.length) % s.options.length][1]);
    }
    apply();
  };
  const toSwatches = () => {
    const at = swatchIds().indexOf(state.accent);
    const i = Math.max(0, at);
    nav.focus(`sw-${Math.floor(i / SWATCH_COLUMNS)}`, i % SWATCH_COLUMNS);
  };
  nav.add('list', {
    el: list,
    axis: 'y',
    items: listItems,
    onFocus: (i) => {
      list.querySelector('.list__focus').style.transform = `translateY(${i * cssNumber('--list-row')}px)`;
      $('#help').textContent = SETTINGS[i].help;
      showPanel(SETTINGS[i].id === 'mode' ? 'mode' : 'accent');
    },
    onSelect: (i) => (SETTINGS[i].id === 'accent' ? toSwatches() : step(SETTINGS[i], 1)),
    onKey: (action, i) => {
      const s = SETTINGS[i];
      // Kodi: <onback>ActivateWindow(Home)</onback>, as SkinSettings closes.
      if (action === 'back') {
        location.href = HOME;
        return true;
      }
      if (s.id === 'accent' && action === 'right') {
        toSwatches();
        return true;
      }
      if (s.options && (action === 'left' || action === 'right')) {
        step(s, action === 'right' ? 1 : -1);
        return true;
      }
      return false;
    },
  });
}

function renderList() {
  listItems().forEach((item, i) => {
    const s = SETTINGS[i];
    const value = item.querySelector('.list__value');
    if (s.toggle) {
      const t = el('span', 'toggle');
      t.classList.toggle('is-on', s.get());
      value.replaceChildren(t);
    } else if (s.id === 'accent') {
      const dot = el('span', 'list__dot');
      value.replaceChildren(dot, el('span', null, accentName(state)));
    } else {
      value.textContent = s.options.find(([, v]) => v === s.get())?.[0] ?? '';
    }
  });
}

function showPanel(which) {
  $('#panel-accent').hidden = which !== 'accent';
  $('#panel-mode').hidden = which !== 'mode';
}

// ---- the accent swatches ----

const swatchIds = () => [...PRESETS.map((p) => p.id), CUSTOM];
const swatchHex = (id) => (id === CUSTOM ? parseHex(state.custom) ?? PRESETS[0].hex : PRESETS.find((p) => p.id === id).hex);
const swatchName = (id) => (id === CUSTOM ? 'Custom' : PRESETS.find((p) => p.id === id).name);

function buildSwatches() {
  const ids = swatchIds();
  const rows = [];
  for (let r = 0; r * SWATCH_COLUMNS < ids.length; r++) {
    const row = el('div', 'swatches__row');
    for (const id of ids.slice(r * SWATCH_COLUMNS, (r + 1) * SWATCH_COLUMNS)) {
      const p = el('div', 'pick swatch');
      p.dataset.id = id;
      p.append(el('div', 'swatch-pick__dot'), el('div', 'pick__sel'), el('div', 'pick__ring'));
      if (id === CUSTOM) p.append(el('div', 'swatch__hash', '#'));
      row.append(p);
    }
    rows.push(row);
  }
  $('#swatches').replaceChildren(...rows);

  rows.forEach((row, r) => {
    const items = () => [...row.children];
    nav.add(`sw-${r}`, {
      el: row,
      items,
      left: 'list',
      // Focus previews the colour; only Select stores it.
      onFocus: (i, item) => preview(item.dataset.id),
      onBlur: () => preview(null),
      onSelect: (i, item) => {
        if (item.dataset.id === CUSTOM) {
          openKeyboard();
          return;
        }
        state.accent = item.dataset.id;
        apply();
      },
      onKey: (action, i) => {
        if (action === 'back') {
          nav.focus('list');
          return true;
        }
        const to = r + (action === 'down' ? 1 : action === 'up' ? -1 : 0);
        if (to !== r && rows[to]) {
          nav.focus(`sw-${to}`, Math.min(i, rows[to].children.length - 1));
          return true;
        }
        return false;
      },
    });
  });
}

function renderSwatches() {
  for (const p of $('#swatches').querySelectorAll('.swatch')) {
    p.style.setProperty('--c', accentFor(swatchHex(p.dataset.id), mode));
    p.classList.toggle('is-selected', p.dataset.id === state.accent);
  }
}

let previewing = null; // the focused swatch's id, while one has focus

/** Show `id`'s accent on the preview, or the stored one when null. */
function preview(id) {
  previewing = id;
  const box = $('#preview');
  if (id) box.style.setProperty('--accent', accentFor(swatchHex(id), mode));
  else box.style.removeProperty('--accent');
  renderVariant(id ?? state.accent, id ? swatchHex(id) : baseAccent(state));
}

// Both modes' variants, each on its own `room`, as the text on a focused button.
function renderVariant(id, hex) {
  const name = el('div', 't-row', swatchName(id));
  const pair = el('div', 'variant__pair');
  for (const [m, label] of [['dark', 'Dark'], ['light', 'Light']]) {
    const v = accentFor(hex, m);
    const chip = el('div', 'variant__chip');
    chip.style.setProperty('--room-c', ROOM[m]);
    chip.style.setProperty('--c', v);
    chip.append(el('span', 'variant__swatch', label), el('span', 't-meta variant__hex', v));
    pair.append(chip);
  }
  const note = id === CUSTOM
    ? 'Select the last swatch to type a colour. Each mode gets a version of it that keeps text readable.'
    : 'Each mode gets a version that keeps text on it readable.';
  $('#variant').replaceChildren(name, pair, el('p', 't-meta t-dim', note));
}

// ---- the preview: a focused card and two buttons ----

function buildPreview(item) {
  const entry = item
    ? { item, art: landscapeOf(item), title: titleOf(item), sub: subtitleOf(item), progress: resumeOf(item) }
    : { item: null, art: null, title: 'Continue watching', sub: 'The library snapshot is missing' };
  const c = card('landscape', entry);
  c.classList.add('is-focused');
  $('#preview-card').replaceChildren(c);
  const resume = item && resumeOf(item) ? item.resume.position : 0;
  const play = pill(resume ? `Resume from ${clock(resume)}` : 'Play');
  play.classList.add('is-focused');
  $('#preview-pills').replaceChildren(play, pill('Details'));
}

// ---- Auto: the sun at the placeholder location ----

function renderSun() {
  const now = new Date();
  const auto = autoMode(now);
  const at = (d) => timeOf(d, PLACE.timeZone);
  const fill = $('#sun-fill');
  // The span the clock is in now: the day, or the night either side of it.
  // Next to a polar day or night, yesterday's or tomorrow's end may be missing.
  let from = null;
  let to = null;
  if (!auto.polar) {
    if (auto.mode === 'light') [from, to] = [['Sunrise', auto.rise], ['Sunset', auto.set]];
    else if (now < auto.rise) [from, to] = [['Sunset', sunTimes(new Date(now - DAY_MS)).set], ['Sunrise', auto.rise]];
    else [from, to] = [['Sunset', auto.set], ['Sunrise', sunTimes(new Date(+now + DAY_MS)).rise]];
  }
  if (!from?.[1] || !to?.[1]) {
    from = to = null;
    fill.style.width = '0%';
    for (const id of ['#sun-from-label', '#sun-from', '#sun-to-label', '#sun-to']) $(id).textContent = '';
  } else {
    $('#sun-from-label').textContent = from[0];
    $('#sun-from').textContent = at(from[1]);
    $('#sun-to-label').textContent = to[0];
    $('#sun-to').textContent = at(to[1]);
    // Kodi: a progress control at the helper's Window(Home).Property(Next.SunProgress).
    fill.style.width = `${(100 * (now - from[1])) / (to[1] - from[1])}%`;
  }
  const next = to ? `${to[0].toLowerCase()}, at ${at(to[1])}` : '';
  if (state.mode === 'auto') {
    $('#sun-title').textContent = auto.mode === 'light' ? 'Light now' : 'Dark now';
    $('#sun-body').textContent = next
      ? `Auto turns ${auto.mode === 'light' ? 'dark' : 'light'} at ${next}.`
      : `Auto stays ${auto.mode} until the sun next rises or sets.`;
  } else {
    $('#sun-title').textContent = state.mode === 'light' ? 'Light all day' : 'Dark all day';
    $('#sun-body').textContent = `Choose Auto to follow the sun: it would be ${auto.mode} now.`;
  }
  $('#sun-place').textContent =
    `Times for ${PLACE.name}, a stand-in until the skin reads the weather location.`;
}

// ---- the keyboard dialog ----

// Kodi's DialogKeyboard, ABC layout. Physical keys type into it too.
const KEY_ROWS = [
  [...'1234567890'],
  [...'ABCDEFGHIJ'],
  [...'KLMNOPQRST'],
  [...'UVWXYZ#-.,'],
];
const SPACE_ICON = [328, 36]; // px, the PNGs' own sizes
const BACKSPACE_ICON = [51, 36];
const ENTRY_MAX = 7; // '#' and six digits
const INVALID = 'That isn’t a colour. Use three or six digits from 0–9 and A–F, like #30AEE0.';

function openKeyboard() {
  const panel = el('div', 'dialog__panel keyboard');
  const heading = el('div', 't-row keyboard__heading', 'Enter a colour as a hex code');
  const field = el('div', 'keyboard__field');
  const text = el('span', 't-item');
  field.append(text, el('i', 'keyboard__cursor'));
  let value = parseHex(state.custom) ?? '#';
  const draw = () => { text.textContent = value; };
  draw();

  const rows = KEY_ROWS.map((keys) => {
    const row = el('div', 'keyboard__row');
    row.append(...keys.map((k) => {
      const key = el('div', 'pill key t-item');
      key.dataset.key = k;
      key.append(el('span', null, k));
      return key;
    }));
    return row;
  });
  const bottom = el('div', 'keyboard__row');
  // Estuary's keyboard icons, drawn at their own size, 1:1.
  const iconKey = (name, icon, span, [w, h]) => {
    const key = el('div', `pill key key--${span}`);
    key.dataset.key = name;
    key.setAttribute('aria-label', name);
    const glyph = el('i', 'key__icon');
    glyph.style.width = `${w}px`;
    glyph.style.height = `${h}px`;
    glyph.style.maskImage = glyph.style.webkitMaskImage = `url(${icon})`;
    key.append(glyph);
    return key;
  };
  const done = el('div', 'pill key key--4 t-item');
  done.dataset.key = 'done';
  done.append(el('span', null, 'Done'));
  // The space bar's glyph is tinted `dim`; DialogKeyboard.xml should tint
  // Estuary's spacebar.png the same way.
  bottom.append(iconKey('space', spaceIcon, 4, SPACE_ICON), iconKey('backspace', backspaceIcon, 2, BACKSPACE_ICON), done);
  rows.push(bottom);

  const keys = el('div', 'keyboard__keys');
  keys.append(...rows);
  panel.append(heading, field, keys);

  const type = (k) => {
    heading.textContent = 'Enter a colour as a hex code';
    heading.classList.remove('is-error');
    if (k === 'backspace') value = value.slice(0, -1);
    else if (k === 'space') value += ' ';
    else if (value.length < ENTRY_MAX) value += k;
    draw();
  };

  // Physical keys: letters, digits and '#' type, Backspace deletes. Captured
  // ahead of Nav, which would read I, C and Backspace as actions.
  const onKey = (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === 'Backspace') type('backspace');
    else if (/^[0-9a-z#\-.,]$/i.test(e.key)) type(e.key.toUpperCase());
    else return;
    e.preventDefault();
    e.stopImmediatePropagation();
  };
  window.addEventListener('keydown', onKey, true);

  openDialog(panel, (closeDialog) => {
    rows.forEach((row, r) => {
      nav.add(`kb-${r}`, {
        el: row,
        items: () => [...row.children],
        onKey: (action, i, item) => {
          const to = r + (action === 'down' ? 1 : action === 'up' ? -1 : 0);
          if (to === r || !rows[to]) return false;
          nav.focus(`kb-${to}`, nearest(rows[to], item));
          return true;
        },
        onSelect: (i, item) => {
          if (item.dataset.key !== 'done') {
            type(item.dataset.key);
            return;
          }
          const hex = parseHex(value);
          if (!hex) {
            // The helper reopens the keyboard with the reason as its heading.
            heading.textContent = INVALID;
            heading.classList.add('is-error');
            return;
          }
          state.custom = hex;
          state.accent = CUSTOM;
          closeDialog();
          apply();
        },
      });
    });
  }, 'kb-0', () => window.removeEventListener('keydown', onKey, true));
}

/** The item in `row` whose centre sits closest to `from`'s, for Up and Down. */
function nearest(row, from) {
  const mid = (n) => n.offsetLeft + n.offsetWidth / 2;
  const x = mid(from);
  let best = 0;
  [...row.children].forEach((n, i) => {
    if (Math.abs(mid(n) - x) < Math.abs(mid(row.children[best]) - x)) best = i;
  });
  return best;
}

function openDialog(panel, groups, initial, onClose) {
  const dlg = el('div', 'dialog');
  dlg.append(el('div', 'dialog__scrim'), panel);
  $('#dialogs').append(dlg);
  const close = () => {
    onClose?.();
    nav.popLayer();
    dlg.classList.add('is-closing');
    setTimeout(() => dlg.remove(), cssNumber('--t-window'));
  };
  nav.pushLayer({ onBack: close });
  groups(close);
  nav.focus(initial);
  return close;
}

// ---- start ----

async function main() {
  buildList();
  buildSwatches();
  buildPreview(null);
  apply();
  watchAuto(state, render);
  setInterval(() => { tick(); renderSun(); }, CLOCK_TICK_MS);
  nav.focus('list');
  try {
    const lib = await loadLibrary();
    buildPreview(lib.continue_watching?.[0] ?? lib.recent_movies?.[0] ?? null);
  } catch {
    // The preview keeps its blank card.
  }
}

main();
