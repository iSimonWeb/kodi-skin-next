#!/usr/bin/env python3
"""Checks the sun panel's span (script.next.helper's sun_panel.span) on the
host, without Kodi: the sunrise or sunset either side of a moment, which kind
each is, and None near a polar day or night. References are public places in
UTC, as in check_solar.py. Without a location, Auto's default times in local
time (auto_mode.DEFAULT_SUNRISE_H and DEFAULT_SUNSET_H) stand in. Run:
python3 -I tools/dev/check_sun_panel.py
"""
import sys
import types
from datetime import datetime, timezone
from pathlib import Path

# sun_panel imports Kodi's modules; span() uses none of them.
for name in ("xbmc", "xbmcgui", "xbmcaddon"):
    sys.modules[name] = types.ModuleType(name)
sys.modules["xbmc"].LOGDEBUG, sys.modules["xbmc"].LOGINFO, sys.modules["xbmc"].LOGWARNING = 0, 1, 2
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib import auto_mode  # noqa: E402
from resources.lib.sun_panel import span, span_of  # noqa: E402

TOLERANCE_S = 120
DAY_S = 86400

PLACES = {
    "greenwich": (51.4769, -0.0005),
    "auckland": (-36.8485, 174.7633),
    "reykjavik": (64.1466, -21.9426),
    "tromso": (69.6492, 18.9553),
}

# place, moment, (from UTC, is sunrise), (to UTC, is sunrise); None: no bar.
REFERENCE = [
    # Just past midnight: from yesterday's sunset to today's sunrise. The 20th's
    # sunset is taken as the 21st's less the half minute it moves in a day.
    ("greenwich", "2026-12-21T00:30:00", ("2026-12-20T15:52:45", False), ("2026-12-21T08:02:58", True)),
    ("greenwich", "2026-12-21T12:00:00", ("2026-12-21T08:02:58", True), ("2026-12-21T15:53:10", False)),
    # Southern summer, the local afternoon.
    ("auckland", "2026-12-31T00:00:00", ("2026-12-30T17:04:10", True), ("2026-12-31T07:43:12", False)),
    # The sunset falls after UTC midnight.
    ("reykjavik", "2026-06-21T23:30:00", ("2026-06-21T02:54:57", True), ("2026-06-22T00:04:15", False)),
    # Polar night and polar day.
    ("tromso", "2026-12-21T12:00:00", None, None),
    ("tromso", "2026-06-21T12:00:00", None, None),
]

failures = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        failures.append(what)


def utc(text):
    return datetime.fromisoformat(text).replace(tzinfo=timezone.utc).timestamp()


def hm(epoch):
    return datetime.fromtimestamp(epoch, timezone.utc).strftime("%d %H:%M")


for place, moment, start, end in REFERENCE:
    now = utc(moment)
    got = span(*PLACES[place], now)
    if start is None:
        check(got is None, f"{place} {moment}: no bar")
        continue
    if got is None:
        check(False, f"{place} {moment}: a span")
        continue
    (a, a_rise), (b, b_rise) = got
    ok = (abs(a - utc(start[0])) <= TOLERANCE_S and a_rise == start[1]
          and abs(b - utc(end[0])) <= TOLERANCE_S and b_rise == end[1]
          and a <= now < b and b - a < DAY_S)
    check(ok, f"{place} {moment}: {hm(a)} {'rise' if a_rise else 'set'} to "
              f"{hm(b)} {'rise' if b_rise else 'set'}")

# Either side of the antimeridian the same instant gives the same span.
now = utc("2026-01-15T00:00:00")
east, west = span(-17.0, 179.9, now), span(-17.0, -179.9, now)
check(east is not None and west is not None
      and all(abs(e[0] - w[0]) <= TOLERANCE_S and e[1] == w[1] for e, w in zip(east, west)),
      "±180°: the span matches across the antimeridian")

# No location: the default times, local, around a few moments of a day.
RISE_H, SET_H = auto_mode.DEFAULT_SUNRISE_H, auto_mode.DEFAULT_SUNSET_H


def local(day, hour, minute=0):
    return datetime(2026, 12, day, hour, minute).timestamp()


for hour, minute, light, start, end in [
        (RISE_H - 1, 59, False, (20, SET_H, False), (21, RISE_H, True)),
        (RISE_H, 0, True, (21, RISE_H, True), (21, SET_H, False)),
        (SET_H - 1, 59, True, (21, RISE_H, True), (21, SET_H, False)),
        (SET_H, 0, False, (21, SET_H, False), (22, RISE_H, True)),
        (23, 30, False, (21, SET_H, False), (22, RISE_H, True))]:
    now = local(21, hour, minute)
    got = span_of(auto_mode.default_events(now), now)
    want = ((local(start[0], start[1]), start[2]), (local(end[0], end[1]), end[2]))
    check(auto_mode.is_light(None, now) == light and got == want
          and auto_mode.next_change(None, now) == want[1][0],
          f"default times at {hour:02d}:{minute:02d}: {'light' if light else 'dark'}, "
          f"{start[1]:02d}:00 to {end[1]:02d}:00")

print(f"\n{len(failures)} failed" if failures else "\nall passed")
sys.exit(1 if failures else 0)
