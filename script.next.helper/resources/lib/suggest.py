# SPDX-License-Identifier: GPL-2.0-only
"""The keyboard's suggestion row: library titles that match the typed text.

The service builds a list of every movie, TV show, album artist and album
title into CACHE_FILE, at start and once a library change goes quiet, on a
thread of its own (Titles). The plugin's info=suggest reads that file on each
keystroke and ranks it (match), so a keystroke never waits on the library.
The typed text reaches us only on the plugin path: it is never logged or kept.
"""
import json
import os
import re
import threading
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor

import xbmc
import xbmcvfs

from resources.lib.recent import rpc

CACHE_DIR = "special://profile/addon_data/script.next.helper/"
CACHE_FILE = CACHE_DIR + "titles.json"
CACHE_VERSION = 1
MIN_CHARS = 2           # fewer typed characters than this suggest nothing
LIMIT = 6               # the row's two lines of three pills
READ_RETRY_S = 0.05     # before the second read of a file being replaced
RETRY_S = (30, 120, 600)  # after failed builds, before the next try

# kind: the JSON-RPC call, its extra params, the result key and the name field.
SOURCES = {
    "movie": ("VideoLibrary.GetMovies", {}, "movies", "label"),
    "tvshow": ("VideoLibrary.GetTVShows", {}, "tvshows", "label"),
    "artist": ("AudioLibrary.GetArtists", {"albumartistsonly": True}, "artists", "artist"),
    "album": ("AudioLibrary.GetAlbums", {}, "albums", "label"),
}
KIND_ORDER = {kind: i for i, kind in enumerate(SOURCES)}   # a shared title shows as the first
# The plugin's kind: the library kinds it suggests.
KINDS = {"video": {"movie", "tvshow"}, "music": {"artist", "album"},
         "all": set(SOURCES)}
WORD_SPLIT = re.compile(r"[\W_]+")
# Letters that carry no accent mark for NFKD to strip.
LETTERS = str.maketrans({"ø": "o", "ł": "l", "đ": "d", "ħ": "h", "ı": "i",
                         "æ": "ae", "œ": "oe", "þ": "th", "ð": "d"})


def log(msg, level=xbmc.LOGDEBUG):
    xbmc.log(f"script.next.helper: {msg}", level)


def fold(text):
    """Lower case without accents, for matching: 'Amélie' -> 'amelie'."""
    decomposed = unicodedata.normalize("NFKD", text)
    bare = "".join(c for c in decomposed if not unicodedata.combining(c))
    return " ".join(bare.casefold().translate(LETTERS).split())


def _source(kind):
    """kind's (kind, name) pairs, or None when the call fails."""
    method, params, key, field = SOURCES[kind]
    try:
        result = rpc(method, params)
    except Exception as e:
        log(f"titles: {e}", xbmc.LOGWARNING)
        return None
    return [(kind, item.get(field) or "") for item in result.get(key, [])]


def build():
    """[[folded, title, kind]], one per folded title and kind, so an album
    named like a film still shows in music; None when any library failed, so
    a partial list never replaces a full one."""
    with ThreadPoolExecutor(max_workers=len(SOURCES)) as pool:
        lists = list(pool.map(_source, SOURCES))
    if any(entries is None for entries in lists):
        return None
    seen = set()
    titles = []
    for entries in lists:
        for kind, title in entries:
            title = title.strip()
            folded = fold(title)
            if folded and (folded, kind) not in seen:
                seen.add((folded, kind))
                titles.append([folded, title, kind])
    return titles


def write_cache(titles):
    """Replaces the file in one step, so a reader finds the old file or the
    new. Raises when it can't, so the caller backs off."""
    xbmcvfs.mkdirs(CACHE_DIR)
    tmp = CACHE_FILE + ".tmp"
    f = xbmcvfs.File(tmp, "w")
    try:
        ok = f.write(json.dumps({"version": CACHE_VERSION, "titles": titles}))
    finally:
        f.close()
    if not ok:
        xbmcvfs.delete(tmp)
        raise OSError("titles write failed")
    src, dst = xbmcvfs.translatePath(tmp), xbmcvfs.translatePath(CACHE_FILE)
    try:
        os.replace(src, dst)
    except OSError:
        time.sleep(READ_RETRY_S)
        os.replace(src, dst)


def read_cache():
    """The titles, or [] while there is no usable file."""
    for i, path in enumerate((CACHE_FILE, CACHE_FILE + ".tmp", CACHE_FILE)):
        if i == 2:
            time.sleep(READ_RETRY_S)
        try:
            with open(xbmcvfs.translatePath(path), encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and data.get("version") == CACHE_VERSION:
            return data.get("titles") or []
    return []


def match(text, titles, kinds, limit=LIMIT):
    """The best titles for text: whole-title prefix first, then a word's
    prefix, then anywhere in the title; shorter titles first within each.
    Only titles of kinds count, one per folded title, and the title already
    typed in full is left out. [(title, kind)]."""
    query = fold(text)
    if len(query) < MIN_CHARS:
        return []
    ranked = []
    for folded, title, kind in titles:
        if kind not in kinds or folded == query:
            continue
        if folded.startswith(query):
            rank = 0
        elif query not in folded:
            continue
        elif any(w.startswith(query) for w in WORD_SPLIT.split(folded)):
            rank = 1
        else:
            rank = 2
        ranked.append((rank, len(folded), folded, KIND_ORDER[kind], title, kind))
    ranked.sort()
    seen = set()
    picked = []
    for _, _, folded, _, title, kind in ranked:
        if folded not in seen:
            seen.add(folded)
            picked.append((title, kind))
            if len(picked) == limit:
                break
    return picked


class Titles:
    """The service's side: rebuilds the cache at start and when asked, on a
    worker thread, so the service's loop never waits on the library."""

    def __init__(self):
        self.thread = None
        self.pending = True    # build once at start
        self.failures = 0
        self.next_try = 0.0    # monotonic; set by the worker after a failure

    def refresh(self):
        self.pending = True

    def tick(self):
        if not self.pending or (self.thread and self.thread.is_alive()):
            return
        if time.monotonic() < self.next_try:
            return
        self.pending = False
        self.thread = threading.Thread(target=self._run, name="next-titles", daemon=True)
        self.thread.start()

    def _run(self):
        started = time.monotonic()
        try:
            titles = build()
            if titles is not None:
                write_cache(titles)
        except Exception as e:
            log(f"titles build failed: {e}", xbmc.LOGWARNING)
            titles = None
        if titles is None:
            # The old file stays; try again, later after each failure.
            self.next_try = time.monotonic() + RETRY_S[min(self.failures, len(RETRY_S) - 1)]
            self.failures += 1
            self.pending = True
            return
        self.failures = 0
        log(f"titles: {len(titles)} cached in "
            f"{round((time.monotonic() - started) * 1000)} ms", xbmc.LOGINFO)
