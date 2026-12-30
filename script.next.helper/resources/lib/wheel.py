# SPDX-License-Identifier: GPL-2.0-only
"""The wheel over a page of rows: a row per notch, a row per trackpad scroll.

Our keymap (keymap.py) sends each wheel event here with the button that steps
the page that way (NextPageStep in Includes_Next.xml), and we focus it. Kodi
tells no event's size, only its direction, and a trackpad sends one scroll as
dozens of small ones, so we tell the two apart by how close they come: past
CROWD in WINDOW_S it is a trackpad's, and the page then waits until they
stop, the glide after the fingers lift included. The skin can't count them
itself, as it sees one only when focus moves, every few frames.

Events reach us late and in clumps when Kodi is busy, but none is lost, which
is why we count them rather than time the gaps between two."""
import threading
import time

import xbmc

from resources.lib import skin_switch

SENDER = "script.next.helper"
MESSAGE = "Other.wheel"
WINDOW_S = 0.2
CROWD = 10          # events in a window: a fast wheel gives about seven
PACE_S = 0.2        # between a wheel's steps
QUIET_S = 0.2       # without events, a scroll is over
POINTER = "Window.IsActive(10099)"
ABOUT_S = 30        # a mouse stays about this long after it moved
NEAR_WAIT_S = 0.02
FAR_WAIT_S = 0.1


class Pacer:
    """Which wheel events turn the page. Times are in seconds."""

    def __init__(self):
        self.times = []
        self.step = None        # the button of the last event
        self.stepped = 0.0
        self.gliding = False

    def turns(self, step, now):
        fresh = step != self.step or now - self.times[-1] > QUIET_S
        self.step = step
        if fresh:
            self.times, self.gliding = [now], False
        else:
            self.times = [t for t in self.times if now - t < WINDOW_S] + [now]
            self.gliding = self.gliding or len(self.times) >= CROWD
            if self.gliding or now - self.stepped < PACE_S:
                return False
        self.stepped = now
        return True


class _Monitor(xbmc.Monitor):
    def __init__(self):
        super().__init__()
        self.pacer = Pacer()
        self.last = float("-inf")

    def onNotification(self, sender, method, data):
        if sender == SENDER and method == MESSAGE and data.isdigit():
            self.last = time.monotonic()
            if self.pacer.turns(data, self.last):
                xbmc.executebuiltin(f"SetFocus({data})")


def _run():
    # Kodi calls a monitor back on the thread that made it, and only between
    # its waits, so a notch lags by as much as we wait: little while a pointer
    # is about, and otherwise seldom enough to cost a TV nothing.
    monitor = _Monitor()
    near = looked = float("-inf")
    while True:
        now = time.monotonic()
        if now - looked >= FAR_WAIT_S:
            looked = now
            if skin_switch.ours() and xbmc.getCondVisibility(POINTER):
                near = now
        # Kodi hides the pointer on a wheel we map, so its events count too.
        about = now - max(near, monitor.last) < ABOUT_S
        if monitor.waitForAbort(NEAR_WAIT_S if about else FAR_WAIT_S):
            return


def start():
    threading.Thread(target=_run, daemon=True).start()
