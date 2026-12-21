# SPDX-License-Identifier: GPL-2.0-only
"""Small copies of the wide cards' art, for Kodi 21. Kodi caches 16:9 art at
1920 by 1080 and 21 draws a card straight from that, skipping most of its
pixels, which leaves edges jagged. Its image cache also keeps resized copies,
under URLs of their own, so our feeds name one in Next.Wide and the cards show
it (skin NextLandscapeArt); the item's own art stays as it was, for the
backdrop and the glows. Kodi 22 decodes art at the card's size and needs none.

The first time Kodi shows a copy it isn't done making, it draws the full
picture instead, so we have the copies made while the feed is handed over."""
import time
from concurrent.futures import ThreadPoolExecutor, wait

import xbmc
import xbmcvfs

from resources.lib import textures
from resources.lib.art_pending import LANDSCAPE_KINDS, STILL_KINDS, cacheable

PROP_WIDE = "Next.Wide"   # the skin's NextLandscapeArt reads it
WORKERS = 5               # the wide cards a row shows, so theirs are all under way first
MAKE_MAX_S = 30           # past this we leave the copies not begun to Kodi: art may be gone
ABORT_CHECK_S = 0.5


def own_art(li):
    """The art a wide card shows for li, as the skin's NextLandscapeOwnArt picks it."""
    kinds = LANDSCAPE_KINDS
    if li.getVideoInfoTag().getMediaType() == "episode":
        kinds = STILL_KINDS + kinds
    return next((url for url in map(li.getArt, kinds) if url), "")


def _make(url):
    try:
        xbmcvfs.File(url).close()   # opening an image:// URL caches it
    except Exception as e:
        xbmc.log(f"script.next.helper: wide art: {type(e).__name__}", xbmc.LOGDEBUG)


class WideArt:
    """Names the small copies on a feed's items. With ready_only an item whose
    copy isn't made yet keeps its own art this time. As a context manager around
    the hand-over, it has the missing copies made and waits for them last, up to
    MAKE_MAX_S or until Kodi quits."""

    def __init__(self, items, ready_only=False):
        self.missing = []
        self.pool = None
        self.jobs = []
        for li in items:
            url = own_art(li)
            small = textures.small_copy(url) if cacheable(url) else None
            if small is None:
                continue
            made = textures.cached_path(small)
            if not made and small not in self.missing:
                self.missing.append(small)
            if made or not ready_only:
                li.setProperty(PROP_WIDE, small)

    def __enter__(self):
        if self.missing:
            self.pool = ThreadPoolExecutor(max_workers=WORKERS)
            self.jobs = [self.pool.submit(_make, url) for url in self.missing]
        return self

    def __exit__(self, *exc):
        if not self.pool:
            return
        monitor = xbmc.Monitor()
        end = time.monotonic() + MAKE_MAX_S
        left = self.jobs
        while left and time.monotonic() < end and not monitor.abortRequested():
            left = wait(left, timeout=ABORT_CHECK_S).not_done
        for job in left:   # shutdown's cancel_futures needs Python 3.9; Kodi 21 on Windows has 3.8
            job.cancel()
        self.pool.shutdown(wait=False)
