# SPDX-License-Identifier: GPL-2.0-only
"""Live TV's times over the seek bar's ends (skin DialogSeekBar), in the
skin's clock format. Kodi formats PVR times only in the region's 12 or 24
hours, whatever format the skin asks for, so we read its labels and write
them again as the clock (Next.Clock) is written. Reading the labels keeps the
times on the track's own ends, the programme's or the buffer's."""
import re

import xbmc
import xbmcgui

from resources.lib import reads
from resources.lib.sun_panel import CLOCK12, HOME_WINDOW_ID, hhmm

LABELS = (("Next.LiveStart", "PVR.TimeshiftProgressStartTime"),
          ("Next.LiveEnd", "PVR.TimeshiftProgressEndTime"))
LIVE = "VideoPlayer.Content(LiveTV)"
# Hours and minutes, with the separators regions use; a label with none of
# them leaves the property empty, and the skin shows Kodi's label.
TIME = re.compile(r"(\d{1,2})[:.](\d{2})")


def reformat(label, twelve, meridiem):
    """A region-formatted time ("9:50 PM", "午後9:50", "21.50") in the clock's
    format; "" when the label holds no time. meridiem is the region's
    "AM/PM", whose symbols may sit before or after the time."""
    m = TIME.search(label)
    if not m:
        return ""
    hour, minute = int(m[1]), int(m[2])
    am, _, pm = (x.strip().lower() for x in meridiem.partition("/"))
    text = label.lower()
    if pm and pm in text and hour < 12:
        hour += 12
    elif am and am in text and hour == 12:
        hour = 0
    return hhmm(hour, minute, twelve)


class LiveTimes:
    """Call tick() from the service loop: it publishes while live TV plays,
    when a label or the clock format changes or the properties were wiped,
    and clears them otherwise, a previous run's included."""

    def __init__(self):
        self.key = None
        self.written = None
        self.win = xbmcgui.Window(HOME_WINDOW_ID)
        self.clear()

    def clear(self):
        for prop, _ in LABELS:
            if reads.prop(self.win, prop):
                self.win.clearProperty(prop)
        self.key = self.written = None

    def tick(self):
        if not reads.cond(LIVE):
            self.clear()
            return
        twelve = reads.cond(CLOCK12)
        labels = tuple(reads.labels([info for _, info in LABELS]))
        key = (twelve, labels)
        shown = tuple(reads.prop(self.win, prop) for prop, _ in LABELS)
        if key == self.key and shown == self.written:
            return
        meridiem = xbmc.getRegion("meridiem")
        values = tuple(reformat(label, twelve, meridiem) for label in labels)
        for (prop, _), value in zip(LABELS, values):
            self.win.setProperty(prop, value)
        self.key, self.written = key, values
