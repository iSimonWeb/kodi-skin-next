# SPDX-License-Identifier: GPL-2.0-only
"""Kodi's cached copies of artwork. We read only what Kodi has already cached
and never download."""
import urllib.parse

import xbmc
import xbmcvfs

THUMBS = "special://thumbnails/"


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
    """Bytes of Kodi's cached copy of url, or None when it isn't cached."""
    path = cached_path(url)
    if path is None:
        return None
    f = xbmcvfs.File(path)
    try:
        return bytes(f.readBytes())
    finally:
        f.close()
