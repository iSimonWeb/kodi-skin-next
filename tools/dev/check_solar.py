#!/usr/bin/env python3
"""Checks script.next.helper's solar.py on the host, without Kodi.

References are public places, in UTC, from api.sunrise-sunset.org, except
Tromso in May from timeanddate.com: that API takes the sun's declination at
noon, which puts high-latitude events minutes off, while we evaluate it at
the event itself. Run:
python3 tools/dev/check_solar.py
"""
import os
import sys
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..",
                                "script.next.helper", "resources", "lib"))
import solar  # noqa: E402

TOLERANCE_S = 120

PLACES = {
    "greenwich": (51.4769, -0.0005, "Europe/London"),
    "new york": (40.7128, -74.0060, "America/New_York"),
    "sydney": (-33.8688, 151.2093, "Australia/Sydney"),
    "quito": (-0.1807, -78.4678, "America/Guayaquil"),
    "tromso": (69.6492, 18.9553, "Europe/Oslo"),
    "reykjavik": (64.1466, -21.9426, "Atlantic/Reykjavik"),
    "tokyo": (35.6762, 139.6503, "Asia/Tokyo"),
    "auckland": (-36.8485, 174.7633, "Pacific/Auckland"),
}

# place, date, sunrise UTC, sunset UTC; None for both means polar day or night.
REFERENCE = [
    ("greenwich", date(2026, 6, 21), "2026-06-21T03:42:44", "2026-06-21T20:20:55"),
    ("greenwich", date(2026, 12, 21), "2026-12-21T08:02:58", "2026-12-21T15:53:10"),
    ("greenwich", date(2026, 3, 29), "2026-03-29T05:41:39", "2026-03-29T18:27:50"),   # BST starts
    ("greenwich", date(2026, 10, 25), "2026-10-25T06:41:18", "2026-10-25T16:46:50"),  # BST ends
    ("new york", date(2026, 3, 8), "2026-03-08T11:18:24", "2026-03-08T22:55:03"),     # EDT starts
    ("new york", date(2026, 11, 1), "2026-11-01T11:26:36", "2026-11-01T21:52:35"),    # EDT ends
    ("sydney", date(2026, 4, 5), "2026-04-04T20:10:06", "2026-04-05T07:45:50"),       # AEDT ends
    ("sydney", date(2026, 10, 4), "2026-10-03T19:28:18", "2026-10-04T07:59:41"),      # AEDT starts
    ("quito", date(2026, 9, 23), "2026-09-23T11:02:45", "2026-09-23T23:09:33"),
    ("tromso", date(2026, 5, 15), "2026-05-14T23:43:00", "2026-05-15T21:48:00"),
    ("reykjavik", date(2026, 6, 21), "2026-06-21T02:54:57", "2026-06-22T00:04:15"),  # sets after UTC midnight
    ("tokyo", date(2026, 1, 15), "2026-01-14T21:50:26", "2026-01-15T07:50:53"),
    ("auckland", date(2026, 4, 5), "2026-04-04T18:37:34", "2026-04-05T06:09:58"),   # NZDT ends
    ("auckland", date(2026, 12, 31), "2026-12-30T17:04:10", "2026-12-31T07:43:12"),
    ("tromso", date(2026, 6, 21), None, None),
    ("tromso", date(2026, 12, 21), None, None),
]
POLAR = {date(2026, 6, 21): "day", date(2026, 12, 21): "night"}

# Local wall-clock times on DST change days: the UTC results land on the
# right side of each change.
LOCAL = [
    ("greenwich", date(2026, 3, 29), "06:41:39", "19:27:50"),
    ("greenwich", date(2026, 10, 25), "06:41:18", "16:46:50"),
    ("new york", date(2026, 3, 8), "07:18:24", "18:55:03"),
    ("new york", date(2026, 11, 1), "06:26:36", "16:52:35"),
    ("auckland", date(2026, 4, 5), "06:37:34", "18:09:58"),
]

failures = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        failures.append(what)


def utc(text):
    return datetime.fromisoformat(text).replace(tzinfo=timezone.utc).timestamp()


def hm(epoch, tz=timezone.utc):
    return datetime.fromtimestamp(epoch, tz).strftime("%H:%M")


for place, day, rise, sset in REFERENCE:
    lat, lon, _ = PLACES[place]
    times = solar.sun_times(lat, lon, day)
    if rise is None:
        check(times.polar == POLAR[day], f"{place} {day}: polar {times.polar}")
        continue
    dr, ds = times.rise - utc(rise), times.set - utc(sset)
    check(times.polar is None and abs(dr) <= TOLERANCE_S and abs(ds) <= TOLERANCE_S,
          f"{place} {day}: rise {hm(times.rise)} ({dr:+.0f} s), set {hm(times.set)} ({ds:+.0f} s)")

for place, day, rise, sset in LOCAL:
    lat, lon, zone = PLACES[place]
    times = solar.sun_times(lat, lon, day)
    tz = ZoneInfo(zone)
    ok = all(abs(datetime.combine(day, datetime.strptime(want, "%H:%M:%S").time())
                 - datetime.fromtimestamp(got, tz).replace(tzinfo=None)).total_seconds()
             <= TOLERANCE_S for got, want in ((times.rise, rise), (times.set, sset)))
    check(ok, f"{place} {day} local: {hm(times.rise, tz)} / {hm(times.set, tz)}")

# is_light and next_change agree with the events, either side of each one.
for place, day, rise, sset in REFERENCE:
    lat, lon, _ = PLACES[place]
    times = solar.sun_times(lat, lon, day)
    if times.polar:
        noon = datetime(day.year, day.month, day.day, 12, tzinfo=timezone.utc).timestamp()
        check(solar.is_light(lat, lon, noon) == (times.polar == "day"),
              f"{place} {day}: is_light in polar {times.polar}")
        continue
    ok = (not solar.is_light(lat, lon, times.rise - 60) and solar.is_light(lat, lon, times.rise + 60)
          and solar.is_light(lat, lon, times.set - 60) and not solar.is_light(lat, lon, times.set + 60)
          and abs(solar.next_change(lat, lon, times.rise - 60) - times.rise) < 1
          and abs(solar.next_change(lat, lon, times.rise + 60) - times.set) < 1)
    check(ok, f"{place} {day}: is_light and next_change around the events")

# Midwinter in Tromso: no event within the scan, so the caller rechecks later.
lat, lon, _ = PLACES["tromso"]
check(solar.next_change(lat, lon, utc("2026-12-21T12:00:00")) is None,
      "tromso midwinter: next_change is None")
check(solar.valid_location(51.5, -0.1) and not solar.valid_location(91, 0)
      and not solar.valid_location(0, 181), "valid_location bounds")

print(f"\n{len(failures)} failed" if failures else "\nall passed")
sys.exit(1 if failures else 0)
