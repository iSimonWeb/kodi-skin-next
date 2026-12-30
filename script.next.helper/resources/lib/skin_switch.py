# SPDX-License-Identifier: GPL-2.0-only
"""Keeps the service away from Kodi's windows while it switches to our skin.

Kodi reads an info label for Python without holding off its main thread, which
after Yes on "Keep this skin?" is loading Home: a read in that moment can crash
Kodi. So the service asks ours() instead of comparing xbmc.getSkinDir() itself,
and a switch reads as another skin until Home is in, which our Startup.xml
tells us (docs/decisions.md, "The service sits out a skin switch")."""
import threading
import time

import xbmc

SKIN = "skin.next"
# From Startup.xml, once Home has loaded: a NotifyAll of the skin's.
LOADED = "Other.skin_loaded"
# After that, for Home's rows to begin to load.
SETTLE_S = 2.0
# Without word from the skin: Kodi's question goes back by itself after ten
# seconds, and a slow box still has Home to load.
GIVE_UP_S = 30.0


class Switch:
    """Whether our skin is on and done loading. Thread-safe."""

    def __init__(self, log, clock=time.monotonic):
        self.log = log
        self.clock = clock
        self.lock = threading.Lock()
        self.other = False       # another skin was on when last asked
        self.quiet_until = None  # while a switch to ours goes on

    def ours(self, read):
        """read gives the skin in use, asked under the lock: an answer from before
        another thread's would start the hold again."""
        with self.lock:
            if read() != SKIN:
                self.other, self.quiet_until = True, None
                return False
            if self.other:
                self.other = False
                self.quiet_until = self.clock() + GIVE_UP_S
                self.log("switching to our skin, holding off")
            if self.quiet_until is not None and self.clock() >= self.quiet_until:
                self.quiet_until = None
                self.log("switched to our skin")
            return self.quiet_until is None

    def loaded(self):
        with self.lock:
            if self.quiet_until is not None or self.other:
                self.other = False
                self.quiet_until = self.clock() + SETTLE_S

    def holding(self):
        with self.lock:
            return self.quiet_until is not None


def _log(msg):
    xbmc.log(f"script.next.helper: {msg}", xbmc.LOGINFO)


_switch = Switch(_log)


def ours():
    """Our skin is on, and not still being switched to."""
    return _switch.ours(xbmc.getSkinDir)


def loaded():
    _switch.loaded()


def holding():
    """A switch to our skin is going on, as of the last ours()."""
    return _switch.holding()
