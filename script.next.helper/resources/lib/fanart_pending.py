# SPDX-License-Identifier: GPL-2.0-only
"""Whether the backdrop's fanart is still downloading. The skin's glows drift
while Next.Fanart.Pending is set (skin NextFanartPendingDrift). Kodi has no
signal for an image landing, so we look in its texture cache. The slot's
fanart is faded out meanwhile, as Kodi keeps the slot's last picture until the
new one loads."""
from resources.lib import textures

PROP_FANART_PENDING = "Next.Fanart.Pending"
PENDING_S = 1.0       # between looks for a shown fanart Kodi is still downloading
PENDING_MAX_S = 60    # a fanart that never lands stops the glows' drift


class FanartPending:
    """Flags the shown fanart while it isn't cached, and clears the flag once
    it is cached, replaced, or PENDING_MAX_S has passed. A fanart we gave up
    on isn't flagged again until another one is shown."""

    def __init__(self):
        self.url = None        # the fanart we flag
        self.since = 0.0
        self.next_look = 0.0
        self.given_up = None   # the fanart that timed out

    def shown(self, win, url, now):
        if url != self.given_up:
            self.given_up = None
        if url and url != self.given_up and not textures.cached_path(url):
            if url != self.url:
                self.since = now
            self.url = url
            self.next_look = now + PENDING_S
            win.setProperty(PROP_FANART_PENDING, "1")
        else:
            self.clear(win)

    def clear(self, win):
        if self.url is not None:
            self.url = None
            win.clearProperty(PROP_FANART_PENDING)

    def tick(self, win, now):
        """The fanart that just landed in the cache, else None."""
        if self.url is None or now < self.next_look:
            return None
        self.next_look = now + PENDING_S
        if now - self.since >= PENDING_MAX_S:
            self.given_up = self.url
            self.clear(win)
        elif textures.cached_path(self.url):
            landed = self.url
            self.clear(win)
            return landed
        return None
