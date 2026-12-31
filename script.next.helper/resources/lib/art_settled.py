# SPDX-License-Identifier: GPL-2.0-only
"""When the cards' art stops fading in. A fresh image always fades as it
lands, and Kodi makes a card's focused and resting looks apart, each the
first time it shows, so the skin fades art (NextCardSettled) only until we
name the window and folder on screen. We name them once what they show has
stopped loading, no art on screen is pending (art_pending), and SETTLE_S
more has passed for cached art to decode. A new window or folder doesn't
match the names from its first frame, so its art fades in as it lands;
cards drawn after that, as they scroll in or take focus, show theirs at
once, unless art_pending lists theirs as still landing.

The window goes by its xml file: System.CurrentWindow is empty in custom
windows such as Search, and an empty name would match before anything
settled. We read the focused window's, and the skin its own, which agree
for the cards that matter, the ones in the focused window."""
from resources.lib import reads

PROP_SETTLED = "Next.Art.Settled"            # WINDOW_KEY, as the skin reads it
PROP_SETTLED_PATH = "Next.Art.SettledPath"   # Container.FolderPath, likewise
WINDOW_KEY = "Window.Property(xmlfile)"
SETTLE_S = 0.25


class ArtSettled:
    """Names the window and folder SETTLE_S after they last changed or were
    busy, and unnames them as soon as they change."""

    def __init__(self):
        self.target = None    # the window and folder on screen
        self.since = 0.0      # when they last changed or were busy
        self.named = None     # what the properties hold

    def _name(self, win, target):
        if target is None:
            if self.named is not None:
                win.clearProperty(PROP_SETTLED)          # the window first: it gates
                win.clearProperty(PROP_SETTLED_PATH)
            self.named = None
            return
        win.setProperty(PROP_SETTLED_PATH, target[1])   # the path first: the window gates
        win.setProperty(PROP_SETTLED, target[0])
        self.named = target

    def clear(self, win):
        self._name(win, None)
        self.target = None

    def tick(self, win, now, busy):
        """busy: the window is still loading what it shows, or art on screen
        is pending. Once named, busy no longer unnames: art landing later
        fades in through art_pending's landing list."""
        key, path = reads.labels((WINDOW_KEY, "Container.FolderPath"))
        # No key, no name: Kodi stores an empty property as none, so it would
        # read as wiped by a skin reload on every tick.
        target = (key, path) if key else None
        if target != self.target:
            self.target, self.since = target, now
            self._name(win, None)
            return
        if target is None:
            return
        if busy:
            self.since = now
            return
        if self.named == target:
            if not reads.wiped(win, PROP_SETTLED):
                return
            # A skin reload wiped Home's properties and opened the window
            # afresh: wait again, as for a new one.
            self.named, self.since = None, now
            return
        if now - self.since >= SETTLE_S:
            self._name(win, target)
