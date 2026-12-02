# SPDX-License-Identifier: GPL-2.0-only
"""Which channel logos and clearlogos (the hero's, the library info panel's)
are white or grey, so light mode inks them in the text colour, and which
clearlogos mix white with colour, so light mode draws a soft shadow behind them.

The verdict per logo url is kept in CACHE_FILE, so a feed measures a logo once,
and a mixed logo's shadow in SHADOW_DIR, rendered when the info panel or the
info dialog first shows it; each write of the cache sweeps out the shadows it
no longer names.
A logo Kodi hasn't cached yet gets no verdict and is measured on a later load
of the feed; we never download it ourselves.
"""
import hashlib
import json
import os
import tempfile
import time

import xbmc
import xbmcvfs

from resources.lib.logo_verdict import LIGHT, MIXED
from resources.lib.textures import cached_texture

CACHE_DIR = "special://profile/addon_data/script.next.helper/"
CACHE_FILE = CACHE_DIR + "logos.json"
SHADOW_DIR = CACHE_DIR + "shadows/"
CACHE_VERSION = 4   # 4: verdicts are light, mixed or coloured
CACHE_MAX = 2000
SHADOW_TMP_MAX_AGE_S = 60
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
        _sweep_shadows(logos)
    except Exception as e:
        log(f"logo cache write failed: {e}", xbmc.LOGWARNING)
        if tmp and os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


def shadow_path(url):
    """Where url's shadow lives; the version is in the name, so Kodi's texture
    cache never serves a shadow rendered by an older rule."""
    digest = hashlib.sha1(url.encode("utf-8")).hexdigest()[:16]
    return f"{SHADOW_DIR}{CACHE_VERSION}-{digest}.png"


def _write_shadow(url, data):
    """Renders url's shadow from its logo's bytes; True once it is on disk."""
    from resources.lib.colours import logo_shadow
    tmp = None
    try:
        png = logo_shadow(data)
        xbmcvfs.mkdirs(SHADOW_DIR)
        dst = xbmcvfs.translatePath(shadow_path(url))
        fd, tmp = tempfile.mkstemp(dir=os.path.dirname(dst), suffix=".tmp")
        with os.fdopen(fd, "wb") as f:
            f.write(png)
        os.replace(tmp, dst)
        return True
    except Exception as e:
        log(f"logo shadow failed for {url}: {e}", xbmc.LOGWARNING)
        if tmp and os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass
        return False


def _sweep_shadows(logos):
    """Deletes the shadows no mixed verdict in logos names: an older version's,
    a pruned or reset cache's, and stray tmps old enough to be abandoned."""
    keep = {os.path.basename(shadow_path(u)) for u, v in logos.items() if v == MIXED}
    folder = xbmcvfs.translatePath(SHADOW_DIR)
    try:
        names = os.listdir(folder)
    except OSError:
        return
    now = time.time()
    for name in names:
        if name in keep:
            continue
        path = os.path.join(folder, name)
        try:
            if name.endswith(".tmp") and now - os.path.getmtime(path) < SHADOW_TMP_MAX_AGE_S:
                continue    # another thread may be writing it
            os.remove(path)
        except OSError:
            pass


def _measured(urls):
    """{url: verdict} for the urls among these with a verdict, measuring the
    ones not yet known. Only Kodi-cached remote art is measured: a local icon
    would cost the cache probes on every load of the feed."""
    urls = {u for u in urls if u}
    logos = _read()
    fresh = {}
    for url in urls - logos.keys():
        if not url.startswith(MEASURED):
            continue
        data = cached_texture(url)
        if data is None:
            continue
        from resources.lib.colours import logo_verdict   # PIL only when there's work
        try:
            fresh[url] = logo_verdict(data)
        except Exception as e:
            # Kodi may still be writing it: no verdict, so a later load tries again.
            log(f"logo measure failed for {url}: {e}")
    if fresh:
        logos.update(fresh)
        if len(logos) > CACHE_MAX:   # oldest first, as dicts keep insertion order
            logos = dict(list(logos.items())[-CACHE_MAX:])
        _write(logos)
    return {u: logos[u] for u in urls if u in logos}


def verdicts(urls):
    """{url: whether its logo is light} for the urls among these with a verdict."""
    return {u: v == LIGHT for u, v in _measured(urls).items()}


def info_verdict(url):
    """(verdict, shadow path) for a clearlogo the info panel or dialog shows,
    or None while it has no verdict. The path is set only for a mixed logo
    whose shadow is on disk, rendering it the first time."""
    verdict = _measured([url]).get(url)
    if verdict is None:
        return None
    if verdict != MIXED:
        return verdict, ""
    path = shadow_path(url)
    if xbmcvfs.exists(path):
        return verdict, path
    data = cached_texture(url)
    if data is not None and _write_shadow(url, data):
        return verdict, path
    return verdict, ""
