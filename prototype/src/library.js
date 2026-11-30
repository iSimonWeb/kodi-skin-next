// The library snapshot from tools/dev/snapshot.py, and the infolabels the skin
// would read from it. Art paths are relative to data/.

const DATA = '/data/';

export async function loadLibrary() {
  const res = await fetch(`${DATA}library.json`);
  if (!res.ok) throw new Error(`library.json: HTTP ${res.status}; run tools/dev/snapshot.py`);
  return res.json();
}

function art(item, ...keys) {
  for (const k of keys) if (item.art?.[k]) return DATA + item.art[k];
  return null;
}

const isEpisode = (item) => item.type === 'episode';

export const posterOf = (item) =>
  isEpisode(item) ? art(item, 'season.poster', 'tvshow.poster') : art(item, 'poster', 'thumb');

export const landscapeOf = (item) =>
  isEpisode(item)
    ? art(item, 'thumb', 'tvshow.landscape', 'tvshow.fanart')
    : art(item, 'landscape', 'fanart', 'thumb');

export const squareOf = (item) => art(item, 'thumb', 'icon');
export const fanartOf = (item) => art(item, 'fanart', 'tvshow.fanart');
export const clearlogoOf = (item) => art(item, 'clearlogo', 'tvshow.clearlogo');

/** ListItem.Title, as the focused card's first label line. */
export const titleOf = (item) => (isEpisode(item) ? item.showtitle : item.title) ?? item.label ?? '';

/** The second label line: season and episode, or the year. */
export function subtitleOf(item) {
  if (isEpisode(item)) return `S${item.season} E${item.episode}  ${item.title}`;
  if (item.artist) return [].concat(item.artist).join(', ');
  return item.year ? String(item.year) : '';
}

export function runtime(seconds) {
  const m = Math.round(seconds / 60);
  return m >= 60 ? `${Math.floor(m / 60)} h ${m % 60} m` : `${m} m`;
}

export function clock(seconds) {
  const s = Math.round(seconds);
  const h = Math.floor(s / 3600);
  const mm = String(Math.floor((s % 3600) / 60)).padStart(h ? 2 : 1, '0');
  const ss = String(s % 60).padStart(2, '0');
  return h ? `${h}:${mm}:${ss}` : `${mm}:${ss}`;
}

/** Resume position as 0..1, or 0 when there is none. */
export function resumeOf(item) {
  const r = item.resume;
  return r && r.total > 0 && r.position > 0 ? r.position / r.total : 0;
}

/**
 * Metadata as discrete tokens (PLAN §4.3): year, runtime, rating and media
 * flags from the stream details. Atkinson has no ★, so the rating reads "/10"
 * until we draw the star as an icon.
 */
export function metaTokens(item) {
  const out = [];
  const year = item.year || (item.firstaired || '').slice(0, 4);
  if (year) out.push(String(year));
  if (item.runtime) out.push(runtime(item.runtime));
  if (item.rating) out.push(`${item.rating.toFixed(1)}/10`);
  const video = item.streamdetails?.video?.[0];
  if (video) {
    if (video.width >= 3200) out.push('4K');
    else if (video.width >= 1800) out.push('1080p');
    else if (video.width >= 1200) out.push('720p');
    const hdr = video.hdrtype;
    if (hdr === 'dolbyvision') out.push('Dolby Vision');
    else if (hdr) out.push('HDR');
  }
  const channels = Math.max(0, ...(item.streamdetails?.audio ?? []).map((a) => a.channels || 0));
  if (channels >= 8) out.push('7.1');
  else if (channels >= 6) out.push('5.1');
  return out;
}

// Snapshot lists the player can take an item from, so a page can hand an item
// over in the URL: player.html?list=recent_movies&i=3.
const PLAYABLE = ['continue_watching', 'recent_movies', 'recent_episodes', 'tvshows'];

export function playerUrl(lib, item) {
  for (const list of PLAYABLE) {
    const i = lib[list]?.indexOf(item) ?? -1;
    if (i >= 0) return `player.html?list=${list}&i=${i}`;
  }
  return 'player.html';
}

/** The item a playerUrl points at, or null. */
export function itemFromUrl(lib, search) {
  const q = new URLSearchParams(search);
  const list = q.get('list');
  if (!PLAYABLE.includes(list)) return null;
  return lib[list]?.[Number(q.get('i'))] ?? null;
}
