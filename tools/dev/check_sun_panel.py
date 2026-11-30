#!/usr/bin/env python3
"""Checks the sun panel's span (script.next.helper's sun_panel.span) on the
host, without Kodi: the sunrise or sunset either side of a moment, which kind
each is, and None near a polar day or night. References are public places in
UTC, as in check_solar.py. Run:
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
from resources.lib.sun_panel import span  # noqa: E402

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

print(f"\n{len(failures)} failed" if failures else "\nall passed")
sys.exit(1 if failures else 0)
