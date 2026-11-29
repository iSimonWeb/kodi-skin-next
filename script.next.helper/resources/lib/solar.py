# SPDX-License-Identifier: GPL-2.0-only
"""Sunrise, sunset and solar elevation, offline, after NOAA's solar calculator.

Pure Python with no Kodi imports, so tools/dev/check_solar.py runs it on the
host. Times are UTC epoch seconds throughout: comparing instants needs no time
zone, so DST and Kodi's missing tz database on some platforms don't matter.
"""
import math
from collections import namedtuple
from datetime import datetime, timedelta, timezone

# The sun's centre this far below the horizon is sunrise or sunset: its
# radius plus standard refraction.
HORIZON_DEG = -0.833
SCAN_DAYS = 2   # days past today next_change looks before giving up (polar day/night)

SunTimes = namedtuple("SunTimes", "rise set polar")   # polar: None, "day" or "night"

_EPOCH_JD = 2440587.5    # Julian day of 1970-01-01 00:00 UTC
_J2000 = 2451545.0


def _sun(jd):
    """Declination (degrees) and equation of time (minutes) at Julian day jd."""
    t = (jd - _J2000) / 36525.0
    l0 = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360.0
    m = math.radians(357.52911 + t * (35999.05029 - 0.0001537 * t))
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    c = (math.sin(m) * (1.914602 - t * (0.004817 + 0.000014 * t))
         + math.sin(2 * m) * (0.019993 - 0.000101 * t)
         + math.sin(3 * m) * 0.000289)
    omega = math.radians(125.04 - 1934.136 * t)
    apparent = math.radians(l0 + c - 0.00569 - 0.00478 * math.sin(omega))
    eps0 = 23.0 + (26.0 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60.0) / 60.0
    eps = math.radians(eps0 + 0.00256 * math.cos(omega))
    decl = math.degrees(math.asin(math.sin(eps) * math.sin(apparent)))
    y = math.tan(eps / 2) ** 2
    l0r = math.radians(l0)
    eot = 4.0 * math.degrees(
        y * math.sin(2 * l0r) - 2 * e * math.sin(m)
        + 4 * e * y * math.sin(m) * math.cos(2 * l0r)
        - 0.5 * y * y * math.sin(4 * l0r) - 1.25 * e * e * math.sin(2 * m))
    return decl, eot


def _jd(epoch):
    return epoch / 86400.0 + _EPOCH_JD


def _hour_angle(lat, decl):
    """Hour angle of sunrise in degrees; +inf in polar day, -inf in polar night."""
    phi, d = math.radians(lat), math.radians(decl)
    cos_h = ((math.sin(math.radians(HORIZON_DEG)) - math.sin(phi) * math.sin(d))
             / (math.cos(phi) * math.cos(d)))
    if cos_h < -1.0:
        return math.inf
    if cos_h > 1.0:
        return -math.inf
    return math.degrees(math.acos(cos_h))


def sun_times(lat, lon, day):
    """Sunrise and sunset of the solar day around local noon on day (a date),
    as UTC epoch seconds. A sunset can fall on the next UTC date. In polar day
    or night rise and set are None and polar says which."""
    midnight = datetime(day.year, day.month, day.day, tzinfo=timezone.utc).timestamp()
    times = []
    for sign in (-1, 1):
        # Start at noon, then evaluate the sun at the event itself, twice.
        event = midnight + (720.0 - 4.0 * lon) * 60.0
        for _ in range(3):
            decl, eot = _sun(_jd(event))
            h = _hour_angle(lat, decl)
            if math.isinf(h):
                break
            event = midnight + (720.0 - 4.0 * lon - eot + sign * 4.0 * h) * 60.0
        if math.isinf(h):
            return SunTimes(None, None, "day" if h > 0 else "night")
        times.append(event)
    return SunTimes(times[0], times[1], None)


def elevation(lat, lon, epoch):
    """The sun's elevation in degrees at epoch, without refraction."""
    decl, eot = _sun(_jd(epoch))
    minutes = (epoch % 86400.0) / 60.0
    ha = math.radians((minutes + eot + 4.0 * lon) / 4.0 - 180.0)
    phi, d = math.radians(lat), math.radians(decl)
    cos_z = math.sin(phi) * math.sin(d) + math.cos(phi) * math.cos(d) * math.cos(ha)
    return 90.0 - math.degrees(math.acos(max(-1.0, min(1.0, cos_z))))


def is_light(lat, lon, epoch):
    """True between sunrise and sunset."""
    return elevation(lat, lon, epoch) > HORIZON_DEG


def next_change(lat, lon, epoch):
    """The first sunrise or sunset after epoch, from yesterday's solar day to
    SCAN_DAYS past today's, or None in a polar day or night that lasts past
    them."""
    start = datetime.fromtimestamp(epoch, timezone.utc).date()
    events = []
    for offset in range(-1, SCAN_DAYS + 1):
        times = sun_times(lat, lon, start + timedelta(days=offset))
        events.extend(t for t in (times.rise, times.set) if t is not None and t > epoch)
    return min(events, default=None)


def valid_location(lat, lon):
    return -90.0 <= lat <= 90.0 and -180.0 <= lon <= 180.0

