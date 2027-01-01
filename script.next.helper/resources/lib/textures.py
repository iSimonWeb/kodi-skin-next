# SPDX-License-Identifier: GPL-2.0-only
"""Kodi's cached copies of artwork. We read only what Kodi has already cached
and never download."""
import urllib.parse

import xbmc
import xbmcgui
import xbmcvfs

THUMBS = "special://thumbnails/"
# A copy's box, a focused wide card's own pixels: on an interface of up to
# BASE_HEIGHT lines, and on a taller one. Copies any larger look crisp at the
# edges on the cards at rest, as Kodi skips pixels there too.
SMALL_BOX, TALL_BOX = (432, 243), (864, 486)
BASE_HEIGHT = 1080
DECODES_TO_SIZE = 22   # the first Kodi that decodes art at the size it is drawn
_major = 0             # this Kodi's major version, once it tells us
_box = None            # this interface's copy box, likewise
# What CURL::Encode leaves as it is. We encode as Kodi does, to the letter: it
# keys an image on its URL's text, and opening one through its VFS rewrites it.
PLAIN = frozenset(b"0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_.!()")


def _encode(path):
    return "".join(chr(b) if b in PLAIN else f"%{b:02x}" for b in path.encode("utf-8"))


def shrinks_badly():
    """Whether this Kodi draws small art from the full picture."""
    global _major
    if not _major:
        version = xbmc.getInfoLabel("System.BuildVersion").partition(".")[0]
        _major = int(version) if version.isdigit() else 0
    return 0 < _major < DECODES_TO_SIZE


def small_box():
    """The width and height a copy is made to fit. Asked of Kodi once, as a
    playing video can change the screen's size for a while."""
    global _box
    if _box is None:
        # What Kodi draws at: System.ScreenHeight is the screen's, and a 4K
        # TV's Kodi often draws at 1080p.
        height = xbmcgui.getScreenHeight()
        if height <= 0:
            return TALL_BOX
        _box = SMALL_BOX if height <= BASE_HEIGHT else TALL_BOX
    return _box


def cacheable(url):
    """Whether Kodi caches url: not the skin's own images, which are plain
    names, nor those it reads in place."""
    return (bool(url) and ("/" in url or "\\" in url)
            and not url.startswith(("special://skin/", "resource://", "special://thumbnails/")))


def image_url(url):
    """Kodi's image:// URL for url, as it is when it has options already."""
    owner = ""
    if url.startswith("image://"):
        if "?" in url:
            return url
        owner, at, rest = url[len("image://"):].rpartition("@")   # an encoded path holds no plain @
        owner += at
        url = urllib.parse.unquote(rest.rstrip("/"))
    return f"image://{owner}{_encode(url)}/"


def small_copy(url):
    """Kodi's URL for a copy of url made to fit a wide card, or None when this
    Kodi has no use for one or url names a transform already."""
    if not url or not shrinks_badly():
        return None
    url = image_url(url)
    if "?" in url:
        return None
    width, height = small_box()
    return f"{url}transform?width={width}&height={height}"


def cached_path(url):
    """Path of Kodi's cached copy of url, or None when it isn't cached."""
    raw = url.replace("image://", "")
    unquoted = urllib.parse.unquote(raw).rstrip("/")
    for source in (unquoted, url):
        name = xbmc.getCacheThumbName(source)
        stem = name.rsplit(".", 1)[0]
        for path in (f"{THUMBS}{name[0]}/{stem}.jpg", f"{THUMBS}{name[0]}/{stem}.png"):
            if xbmcvfs.exists(path):
                return path
    return None


def cached_texture(url):
    """Bytes of Kodi's cached copy of url, the small one when a wide card is all
    that showed it, or None when neither is cached."""
    path = cached_path(url)
    if path is None:
        small = small_copy(url)
        path = small and cached_path(small)
    if path is None:
        return None
    f = xbmcvfs.File(path)
    try:
        return bytes(f.readBytes())
    finally:
        f.close()
