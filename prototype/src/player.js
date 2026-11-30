// The video player (PLAN §4.3, §4.5). No video plays: a fanart still stands in
// for the frame and a ticking clock for playback. Keys follow Kodi's default
// FullscreenVideo keymap: Enter opens the OSD, Space pauses, Left and Right
// step-seek, Up and Down skip chapters, Back closes the OSD and then leaves.
import { el, icon, iconSizeFor } from './cards.js';
import {
  clearlogoOf, fanartOf, itemFromUrl, landscapeOf, loadLibrary, metaTokens, runtime, titleOf,
} from './library.js';
import { Nav } from './nav.js';
import { applyPrefs, loadPrefs } from './prefs.js';
import { fitStage } from './stage.js';

const $ = (sel) => document.querySelector(sel);
const stage = $('#stage');
const HOME = 'home.html';

const SEEK_STEP = 30; // s per Left/Right press: Kodi's skip steps setting
const SEEK_DELAY = 750; // ms: Kodi's seek delay, which gathers presses into one seek
const SEEK_HOLD = 2000; // ms the seek bar stays after a seek lands
const OSD_TIMEOUT = 5000; // ms without a key before the OSD closes while playing
const CHAPTER = 600; // s: stand-in chapters, since the snapshot has none
const RESTART_GRACE = 3; // s: Previous inside this restarts the previous chapter
const FALLBACK_RUNTIME = 45 * 60; // s, for an item without a runtime

const BUTTON = 72; // px: a round OSD button, as --osd-row in player.css
const PLAY_BUTTON = 88; // px: play/pause, as --osd-play in player.css

const settings = loadPrefs(); // shared with the other pages

// Always dark; the accent is the shared pick at its dark-mode variant.
function apply() {
  applyPrefs(settings, 'dark');
}

// ---- playback ----

const player = {
  pos: 0,
  total: FALLBACK_RUNTIME,
  playing: true,
  osd: false,
  pending: 0, // seconds of a step seek not yet applied
  seekTimer: 0,
  holdTimer: 0,
  osdTimer: 0,
};

/** Kodi's Player.Time: hh:mm:ss once the item runs an hour or more, else mm:ss. */
function time(seconds, long) {
  const s = Math.max(0, Math.round(seconds));
  const pad = (n) => String(n).padStart(2, '0');
  const mmss = `${pad(Math.floor((s % 3600) / 60))}:${pad(s % 60)}`;
  return long ? `${pad(Math.floor(s / 3600))}:${mmss}` : mmss;
}

/** Player.SeekOffset: whole seconds, signed unless it rounds to nothing. */
function offsetLabel(seconds) {
  const s = Math.round(Math.abs(seconds));
  const sign = s === 0 ? '' : seconds < 0 ? '−' : '+';
  return `${sign}${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`;
}

function setState() {
  stage.classList.toggle('is-osd', player.osd);
  stage.classList.toggle('is-paused', !player.playing);
  stage.classList.toggle('is-seeking', Boolean(player.pending || player.holdTimer));
  $('#seek').classList.toggle('is-pending', Boolean(player.pending));
  const play = $('#transport').children[0];
  if (play) {
    play.setAttribute('aria-label', player.playing ? 'Pause' : 'Play');
    setGlyph(play, player.playing ? 'pause' : 'play');
  }
}

let shownSecond = -1;

function render() {
  const long = player.total >= 3600;
  const share = (s) => `${((Math.min(Math.max(s, 0), player.total) / player.total) * 100).toFixed(3)}%`;
  $('#seek-fill').style.transform = `scaleX(${Math.min(player.pos / player.total, 1)})`;
  $('#seek-nub').style.left = share(player.pos);
  if (player.pending) {
    const target = player.pos + player.pending;
    $('#seek-target').style.left = share(target);
    // Centred on the target, but kept over the bar near its ends.
    const off = $('#seek-offset');
    off.textContent = offsetLabel(player.pending);
    const half = off.offsetWidth / 2, bar = $('#seek').offsetWidth;
    const x = (Math.min(Math.max(target, 0), player.total) / player.total) * bar;
    off.style.left = `${Math.min(Math.max(x, half), bar - half)}px`;
    const span = $('#seek-pending').style;
    span.left = share(Math.min(player.pos, target));
    span.width = share(Math.abs(player.pending));
  }
  const second = Math.floor(player.pos);
  if (second !== shownSecond) {
    shownSecond = second;
    $('#elapsed').textContent = time(player.pos, long);
    $('#remaining').textContent = `−${time(player.total - player.pos, long)}`;
  }
}

let last = performance.now();
function frame(now) {
  if (player.playing && !player.pending) player.pos += (now - last) / 1000;
  last = now;
  if (player.pos >= player.total) return leave(); // playback ended: back to the previous window
  render();
  requestAnimationFrame(frame);
}

function togglePause() {
  player.playing = !player.playing;
  // Paused, the OSD stays; playing again, it times out as usual.
  armOsdTimeout();
  setState();
}

/** Show the seek bar alone for a moment, as DialogSeekBar after a seek. */
function holdSeekBar() {
  clearTimeout(player.holdTimer);
  player.holdTimer = setTimeout(() => {
    player.holdTimer = 0;
    setState();
  }, SEEK_HOLD);
}

/** StepForward / StepBack: presses gather for SEEK_DELAY, then seek once. */
function stepSeek(dir) {
  const target = Math.min(Math.max(player.pos + player.pending + dir * SEEK_STEP, 0), player.total - 1);
  player.pending = target - player.pos;
  clearTimeout(player.seekTimer);
  clearTimeout(player.holdTimer);
  player.holdTimer = 0;
  // Already at the limit: nothing to seek, but the bar still answers the press.
  if (!player.pending) {
    holdSeekBar();
    setState();
    render();
    return;
  }
  player.seekTimer = setTimeout(() => {
    player.pos += player.pending;
    player.pending = 0;
    holdSeekBar();
    setState();
    render();
  }, SEEK_DELAY);
  setState();
  render();
}

/**
 * ChapterOrBigStep, and the Previous/Next buttons: chapter starts, at once.
 * Kodi's VideoPlayer turns PlayerControl(Previous/Next) into chapter skips
 * when the file has chapters, so both keys and buttons land here.
 */
function chapter(dir) {
  const starts = [];
  for (let t = 0; t < player.total; t += CHAPTER) starts.push(t);
  const current = starts.findLast((t) => t <= player.pos) ?? 0;
  let to;
  if (dir > 0) to = starts.find((t) => t > player.pos);
  else to = player.pos - current > RESTART_GRACE ? current : starts.findLast((t) => t < current) ?? 0;
  if (to == null) return;
  player.pending = 0;
  clearTimeout(player.seekTimer);
  player.pos = to;
  holdSeekBar();
  setState();
  render();
}

function leave() {
  location.href = HOME;
}

// ---- the OSD ----

const nav = new Nav();

/** Two labels on one codepoint: Bold, and Fill for the focused button. Kodi:
    each with a visible condition on Control.HasFocus. */
function setGlyph(b, name) {
  if (b.dataset.icon === name) return;
  b.dataset.icon = name;
  const size = iconSizeFor(b.classList.contains('osd-button--play') ? PLAY_BUTTON : BUTTON);
  b.replaceChildren(icon(name, { size }), icon(name, { size, fill: true }));
}

function button(name, label, onSelect, cls = '') {
  const b = el('div', `osd-button ${cls}`.trim());
  b.setAttribute('aria-label', label);
  setGlyph(b, name);
  b.onSelect = onSelect;
  return b;
}

function buildButtons() {
  $('#transport').replaceChildren(
    button('pause', 'Pause', togglePause, 'osd-button--play'),
    button('stop', 'Stop', leave),
    button('skip-back', 'Previous', () => chapter(-1)),
    button('skip-forward', 'Next', () => chapter(1)),
  );
  // Dialogs Kodi would open over the OSD; the prototype has none yet.
  $('#side').replaceChildren(
    button('closed-captioning', 'Subtitles', () => {}),
    button('bookmark-simple', 'Bookmarks', () => {}),
    button('gear', 'Settings', () => {}),
  );
}

function armOsdTimeout() {
  clearTimeout(player.osdTimer);
  if (player.osd && player.playing) player.osdTimer = setTimeout(closeOsd, OSD_TIMEOUT);
}

function openOsd() {
  if (player.osd) return;
  player.osd = true;
  nav.pushLayer({ onBack: closeOsd });
  const buttons = () => [...$('#transport').children, ...$('#side').children];
  nav.add('buttons', {
    el: $('#transport'),
    items: buttons,
    up: 'slider',
    onSelect: (i, b) => {
      if (!keyRepeat) b.onSelect();
    },
  });
  nav.add('slider', {
    el: $('#seek'),
    items: () => [$('#seek-nub')],
    down: 'buttons',
    onKey: (action) => {
      if (action !== 'left' && action !== 'right') return false;
      stepSeek(action === 'left' ? -1 : 1);
      return true;
    },
  });
  // Kodi: <defaultcontrol always="true"> on play/pause.
  nav.focus('buttons', 0);
  armOsdTimeout();
  setState();
}

function closeOsd() {
  if (!player.osd) return;
  player.osd = false;
  clearTimeout(player.osdTimer);
  nav.popLayer();
  $('#seek').classList.remove('has-focus');
  setState();
}

// The fullscreen video window itself: one group that takes every key.
function buildVideo() {
  nav.add('video', {
    el: null,
    items: () => [$('#frame')],
    onKey: (action) => {
      if (action === 'select') {
        if (!keyRepeat) openOsd();
      }
      else if (action === 'left' || action === 'right') stepSeek(action === 'left' ? -1 : 1);
      else if (action === 'up' || action === 'down') chapter(action === 'up' ? 1 : -1);
      else if (action === 'back') leave();
      return true;
    },
  });
  nav.focus('video');
}

// A held key repeats; toggles (the OSD, pause, a button) act on the first
// press only. Captured, so it is set before Nav handles the same event.
let keyRepeat = false;
window.addEventListener('keydown', (e) => { keyRepeat = e.repeat; }, { capture: true });

window.addEventListener('keydown', (e) => {
  armOsdTimeout(); // any key keeps the OSD up
  // Space is Pause in Kodi's global keymap, so it works with or without the OSD.
  if (e.key === ' ') {
    e.preventDefault();
    if (!e.repeat) togglePause();
  }
});

// ---- the item ----

/** A show stands for its next episode: the one in progress, or the newest. */
function resolve(lib, item) {
  if (item?.type !== 'tvshow') return item;
  const ofShow = (e) => e.showtitle === item.title;
  return lib.continue_watching.find(ofShow) || lib.recent_episodes.find(ofShow) || item;
}

function renderItem(item) {
  document.title = `Next: ${titleOf(item)}`;
  const art = fanartOf(item) || landscapeOf(item);
  const img = $('#frame-art');
  if (art) img.src = art;
  else img.hidden = true;

  const logo = clearlogoOf(item);
  if (logo) {
    const l = el('img', 'osd-info__logo');
    l.src = logo;
    l.alt = titleOf(item);
    $('#info-title').replaceChildren(l);
  } else {
    $('#info-title').replaceChildren(el('div', 't-heading osd-info__fallback', titleOf(item)));
  }

  // An episode's number and title; a film's year and stream flags, since the
  // remaining time already says how long it runs.
  const sub = $('#info-sub');
  if (item.type === 'episode') {
    sub.replaceChildren(el('span', 't-dim', `S${item.season} E${item.episode}`), el('span', null, item.title));
  } else if (item.type === 'movie') {
    const skip = new Set([item.runtime && runtime(item.runtime), item.rating && `${item.rating.toFixed(1)}/10`]);
    sub.replaceChildren(...metaTokens(item).filter((t) => !skip.has(t)).map((t) => el('span', null, t)));
  }
  $('#info-plot').textContent = item.plot || '';

  player.total = item.runtime || item.resume?.total || FALLBACK_RUNTIME;
  player.pos = Math.min(item.resume?.position || 0, player.total - 1);
  const marks = [];
  for (let t = CHAPTER; t < player.total; t += CHAPTER) {
    const m = el('i');
    m.style.left = `${(t / player.total) * 100}%`;
    marks.push(m);
  }
  $('#seek-marks').replaceChildren(...marks);
}

function tick() {
  $('#clock').textContent = new Date().toLocaleTimeString('en-GB', {
    hour: '2-digit', minute: '2-digit', hour12: !settings.clock24,
  });
}

async function main() {
  apply();
  fitStage(stage);
  tick();
  setInterval(tick, 1000);
  buildButtons();
  buildVideo();

  let lib;
  try {
    lib = await loadLibrary();
  } catch (err) {
    $('#info-title').replaceChildren(el('div', 't-body', err.message));
    player.osd = true;
    setState();
    return;
  }
  // Opened without an item, the player takes the first one in progress.
  const item = resolve(lib, itemFromUrl(lib, location.search)) || lib.continue_watching?.[0] || lib.recent_movies?.[0];
  if (!item) return leave();
  renderItem(item);
  setState();
  last = performance.now();
  requestAnimationFrame(frame);
}

main();
