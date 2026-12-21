# SPDX-License-Identifier: GPL-2.0-only
"""The sun panel on the skin settings page: the span the clock is in now
(sunrise to sunset, or the night around it), how far through it we are, and
what Auto does next, as Window(Home) properties, with the place's name for the
panel and the Location row. Without a location it shows Auto's default times.
It also publishes the clock as Next.Clock, since System.Time follows only the
region's 12 or 24 hours.

The sentences are the skin's strings with our values put in, so they stay
translatable in the skin's strings.po.
"""
import time
from datetime import datetime, timezone

import xbmc
import xbmcgui

from resources.lib import auto_mode, solar

HOME_WINDOW_ID = 10000
PREFIX = "Next.Sun."
CLOCK_PROP = "Next.Clock"
CHECK_S = 1.0   # longest wait to notice the clock format, the light or a skin reload
CLOCK12 = "Skin.HasSetting(Next.Clock12)"
DAY_S = 86400

# Skin string ids (skin.next strings.po).
S_SUNRISE = 31830
S_SUNSET = 31831
S_TURNS_DARK = 31836    # "... at sunset, at %s."
S_TURNS_LIGHT = 31837
S_STAYS = {"light": 31838, "dark": 31839}
S_WOULD_BE = {"light": 31840, "dark": 31841}
S_TIMES_FOR = 31842     # "Times for %s."
S_DEFAULT_TIMES = 31844   # no location: the default times
S_WEATHER_PLACE = 31845   # the weather add-on has no location name


def _text(string_id, value=None):
    text = xbmc.getLocalizedString(string_id)
    return text.replace("%s", value) if value is not None else text


def hhmm_parts(hour, minute, twelve):
    """(time, am, pm): the time without its meridiem, and the region's AM or
    PM text for whichever applies, the other empty (both on the 24 h clock)."""
    if not twelve:
        return f"{hour:02d}:{minute:02d}", "", ""
    am, _, pm = xbmc.getRegion("meridiem").partition("/")
    shown = f"{hour % 12 or 12:02d}:{minute:02d}"
    return (shown, "", pm) if hour >= 12 else (shown, am, "")


def hhmm(hour, minute, twelve):
    """An hour and minute as the skin's clock shows them."""
    shown, am, pm = hhmm_parts(hour, minute, twelve)
    return " ".join(filter(None, (shown, am or pm)))


def clock(epoch, twelve):
    """Local wall time as the skin's clock shows it."""
    t = time.localtime(epoch)
    return hhmm(t.tm_hour, t.tm_min, twelve)


def clock_parts(epoch, twelve):
    """(time, am, pm) for the skin's clock: the time without its meridiem, and
    the region's AM or PM text for whichever applies, the other empty."""
    t = time.localtime(epoch)
    return hhmm_parts(t.tm_hour, t.tm_min, twelve)


def span(lat, lon, now):
    """((from, is_rise), (to, is_rise)) around now, or None when either end is
    missing, near a polar day or night."""
    events = []
    for offset in (-2, -1, 0, 1, 2):
        day = datetime.fromtimestamp(now + offset * DAY_S, timezone.utc).date()
        times = solar.sun_times(lat, lon, day)
        events += [(t, rise) for t, rise in ((times.rise, True), (times.set, False)) if t is not None]
    return span_of(events, now)


def span_of(events, now):
    """The (epoch, is_rise) events either side of now, as span() returns them."""
    before = [e for e in events if e[0] <= now]
    after = [e for e in events if e[0] > now]
    if not before or not after:
        return None
    start, end = max(before), min(after)
    # A gap longer than a day means a polar stretch the prototype doesn't bar.
    if end[0] - start[0] > DAY_S:
        return None
    return start, end


class SunPanel:
    """Call tick() from the service loop. It looks at Kodi at most every
    CHECK_S, and publishes when the minute, the light, the clock format or the
    mode changes, after poke(), and after a skin reload clears Home's
    properties. A mode change, which tick() is handed for free, publishes at
    once."""

    def __init__(self):
        self.key = None
        self.mode = None
        self.next_check = 0.0   # time.monotonic()
        self.win = xbmcgui.Window(HOME_WINDOW_ID)

    def poke(self):
        self.key = None
        self.next_check = 0.0

    def tick(self, mode=None):
        """mode: Skin.String(Next.Mode) as the caller has just read it."""
        mono = time.monotonic()
        if mode != self.mode:
            self.mode, self.next_check = mode, 0.0
        if mono < self.next_check:
            return
        self.next_check = mono + CHECK_S
        mode = mode or "dark"
        twelve = xbmc.getCondVisibility(CLOCK12)
        light = xbmc.getCondVisibility(auto_mode.LIGHT)
        now = time.time()
        key = (mode, twelve, light, int(now // 60))
        if key == self.key and self.win.getProperty(PREFIX + "Now"):
            return
        self.key = key
        self.publish(mode, twelve, now)

    def publish(self, mode, twelve, now):
        win = self.win
        win.setProperty(CLOCK_PROP, clock(now, twelve))
        for name, value in zip(("Time", "AM", "PM"), clock_parts(now, twelve)):
            win.setProperty(CLOCK_PROP + name, value)
        props = dict.fromkeys(("From", "FromLabel", "To", "ToLabel", "Progress", "Now", "Location"), "")
        found = auto_mode.located()
        where = found and found[:2]
        sun_now = "light" if auto_mode.is_light(where, now) else "dark"
        props["Now"] = sun_now
        if where:
            ends = span(*where, now)
        else:
            ends = span_of(auto_mode.default_events(now), now)
        if ends:
            (start, start_rise), (end, end_rise) = ends
            props.update(
                From=clock(start, twelve), FromLabel=_text(S_SUNRISE if start_rise else S_SUNSET),
                To=clock(end, twelve), ToLabel=_text(S_SUNRISE if end_rise else S_SUNSET),
                Progress=str(round(100 * (now - start) / (end - start))))
        if mode != "auto":
            body = _text(S_WOULD_BE[sun_now])
        elif ends:
            body = _text(S_TURNS_LIGHT if end_rise else S_TURNS_DARK, props["To"])
        else:
            body = _text(S_STAYS[sun_now])
        if found:
            props["Location"] = found[2] or _text(S_WEATHER_PLACE)
            place = _text(S_TIMES_FOR, props["Location"])
        else:
            place = _text(S_DEFAULT_TIMES)
        props.update(Body=body, Place=place)
        for key, value in props.items():
            win.setProperty(PREFIX + key, value)
