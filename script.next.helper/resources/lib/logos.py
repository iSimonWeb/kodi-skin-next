# SPDX-License-Identifier: GPL-2.0-only
"""Which channel logos and clearlogos (the hero's, the library info panel's)
are white or grey, so light mode inks them in the text colour.

The verdict per logo url is kept in CACHE_FILE, so a feed measures a logo once.
A logo Kodi hasn't cached yet gets no verdict and is measured on a later load
of the feed; we never download it ourselves.
"""
import json
import os
import tempfile

import xbmc
import xbmcvfs

from resources.lib.textures import cached_texture

CACHE_DIR = "special://profile/addon_data/script.next.helper/"
CACHE_FILE = CACHE_DIR + "logos.json"
CACHE_VERSION = 3   # 3: coloured or opaque logos no longer count as light
CACHE_MAX = 2000
MEASURED = ("image://", "http://", "https://")


def log(msg, level=xbmc.LOGDEBUG):
    xbmc.log(f"script.next.helper: {msg}", level)


def _read():
    try:
        if not xbmcvfs.exists(CACHE_FILE):
            return {}
        f = xbmcvfs.File(CACHE_FILE)
        try:
            data = json.loads(f.read() or "{}")
        finally:
            f.close()
        if data.get("version") != CACHE_VERSION or not isinstance(data.get("logos"), dict):
            return {}
        return data["logos"]
    except Exception as e:
        log(f"logo cache read failed: {e}")
        return {}


def _write(logos):
    """Replaces the file in one step. The TV and radio rows can load at once in
    one Kodi process, so each write takes a tmp of its own."""
    tmp = None
    try:
        xbmcvfs.mkdirs(CACHE_DIR)
        dst = xbmcvfs.translatePath(CACHE_FILE)
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(dst), suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"version": CACHE_VERSION, "logos": logos}, f)
        os.replace(tmp, dst)
    except Exception as e:
        log(f"logo cache write failed: {e}", xbmc.LOGWARNING)
        if tmp and os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


def verdicts(urls):
    """{url: whether its logo is light} for the urls among these with a verdict,
    measuring the ones not yet known. Only Kodi-cached remote art is measured: a
    local icon would cost the cache probes on every load of the feed."""
    urls = {u for u in urls if u}
    logos = _read()
    fresh = {}
    for url in urls - logos.keys():
        if not url.startswith(MEASURED):
            continue
        data = cached_texture(url)
        if data is None:
            continue
        from resources.lib.colours import light_logo   # PIL only when there's work
        try:
            fresh[url] = light_logo(data)
        except Exception as e:
            # Kodi may still be writing it: no verdict, so a later load tries again.
            log(f"logo measure failed for {url}: {e}")
    if fresh:
        logos.update(fresh)
        if len(logos) > CACHE_MAX:   # oldest first, as dicts keep insertion order
            logos = dict(list(logos.items())[-CACHE_MAX:])
        _write(logos)
    return {u: logos[u] for u in urls if u in logos}
