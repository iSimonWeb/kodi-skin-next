# SPDX-License-Identifier: GPL-2.0-only
"""Auto light/dark: Skin.Bool(Next.Light) follows sunrise and sunset while
Skin.String(Next.Mode) is "auto".

The location is the city picked on the skin settings' Location row
(resources/lib/location.py), stored as a name and its coordinates, or else the
coordinates the active weather add-on keeps in its own settings. Kodi's weather
API carries only location names, so that read is per add-on and depends on
their private setting ids (WEATHER_KEYS). With neither, or with None chosen,
Auto keeps to default times, DEFAULT_SUNRISE_H to DEFAULT_SUNSET_H local.
"""
import json
import time
from datetime import datetime, timedelta

import xbmc
import xbmcaddon

from resources.lib import solar

MODE = "Skin.String(Next.Mode)"
LIGHT = "Skin.HasSetting(Next.Light)"
RECHECK_S = 600   # longest sleep between checks: bounds a clock jump or a polar day
WEATHER_LABEL = "Weather.Location"
# location_choice: our city or else the weather add-on (auto, the default),
# the city picked last (city, read as auto), or the default times (none).
CHOICE = "location_choice"
CHOICE_AUTO, CHOICE_CITY, CHOICE_NONE = "auto", "city", "none"
# Without a location: light from this hour to that one, local time.
DEFAULT_SUNRISE_H = 6
DEFAULT_SUNSET_H = 18

# Weather add-ons whose settings hold coordinates, per location slot n.
WEATHER_KEYS = {
    "weather.openmeteo": ("loc{n}lat", "loc{n}lon"),
    "weather.multi": ("loc{n}_lat", "loc{n}_lon"),
    "weather.noaa": ("Location{n}LatLong",),   # "lat,lon"
}


def log(msg, level=xbmc.LOGDEBUG):
    xbmc.log(f"script.next.helper: {msg}", level)


def _number(text):
    """A float from text, taking a decimal comma too; None when unparseable."""
    try:
        return float(str(text).strip().replace(",", "."))
    except ValueError:
        return None


def _setting(setting):
    reply = json.loads(xbmc.executeJSONRPC(json.dumps({
        "jsonrpc": "2.0", "id": 1, "method": "Settings.GetSettingValue",
        "params": {"setting": setting}})))
    return reply.get("result", {}).get("value")


def weather_location():
    """(lat, lon) from the active weather add-on's settings, or None."""
    addon_id = _setting("weather.addon") or ""
    keys = WEATHER_KEYS.get(addon_id)
    if not keys:
        return None
    slot = _setting("weather.currentlocation") or 1
    try:
        addon = xbmcaddon.Addon(addon_id)
        values = [addon.getSetting(k.format(n=slot)) for k in keys]
    except RuntimeError:   # not installed or disabled
        return None
    if len(values) == 1:
        values = values[0].split(",")
    if len(values) != 2:
        return None
    lat, lon = (_number(v) for v in values)
    # The add-ons store 0, 0 for an empty slot.
    if lat is None or lon is None or (lat == 0 and lon == 0):
        return None
    return lat, lon


def picked_location(addon):
    """(lat, lon, name) of the city picked on the skin settings, or None.
    Coordinates without a name are an older version's typed ones: ignored."""
    name = addon.getSetting("location_name").strip()
    if not name:
        return None
    lat, lon = (_number(addon.getSetting(k)) for k in ("latitude", "longitude"))
    if lat is None or lon is None:
        log("the picked city has no coordinates", xbmc.LOGWARNING)
        return None
    return lat, lon, name


def choice(addon):
    return addon.getSetting(CHOICE) or CHOICE_AUTO


def located():
    """(lat, lon, name) for the picked city, else for the weather add-on's
    location (name is then Weather.Location, maybe empty); None without one,
    or when the choice is none."""
    addon = xbmcaddon.Addon()
    if choice(addon) == CHOICE_NONE:
        return None
    found = picked_location(addon)
    if found is None:
        weather = weather_location()
        found = weather and (*weather, xbmc.getInfoLabel(WEATHER_LABEL))
    if not found:
        return None
    if not solar.valid_location(*found[:2]):
        log("location out of range", xbmc.LOGWARNING)
        return None
    return found


def location():
    """(lat, lon) for the configured location, or None."""
    found = located()
    return found and found[:2]


def default_events(now):
    """(epoch, is_rise) for the default sunrise and sunset, local time, from
    yesterday to tomorrow."""
    today = datetime.fromtimestamp(now).date()
    events = []
    for offset in (-1, 0, 1):
        day = today + timedelta(days=offset)
        for hour, rise in ((DEFAULT_SUNRISE_H, True), (DEFAULT_SUNSET_H, False)):
            events.append((datetime(day.year, day.month, day.day, hour).timestamp(), rise))
    return sorted(events)


def is_light(where, now):
    """Light at now for where, (lat, lon), or by the default times for None."""
    if where:
        return solar.is_light(*where[:2], now)
    return max(e for e in default_events(now) if e[0] <= now)[1]


def next_change(where, now):
    """The next sunrise or sunset after now, as for is_light; None in a polar
    day or night."""
    if where:
        return solar.next_change(*where[:2], now)
    return min(t for t, _ in default_events(now) if t > now)


class AutoMode:
    """Call tick() from the service loop; it does real work only at start-up,
    at each sunrise and sunset, every RECHECK_S, and after poke(). The
    deadline is monotonic, so a wall clock set back can't stall it."""

    def __init__(self):
        self.next_check = 0.0   # time.monotonic()
        self.mode = None

    def poke(self):
        """Settings changed: check on the next tick."""
        self.next_check = 0.0

    def tick(self):
        mode = xbmc.getInfoLabel(MODE)
        mono = time.monotonic()
        if mode != self.mode:
            self.mode, self.next_check = mode, 0.0
        if mode != "auto" or mono < self.next_check:
            return
        # Set first, so a failure below backs off instead of retrying each poll.
        self.next_check = mono + RECHECK_S
        where = location()
        if where is None:
            log("auto mode has no location, using the default times")
        now = time.time()
        light = is_light(where, now)
        if light != xbmc.getCondVisibility(LIGHT):
            xbmc.executebuiltin("Skin.SetBool(Next.Light)" if light else "Skin.Reset(Next.Light)")
            log(f"auto mode: {'light' if light else 'dark'}", xbmc.LOGINFO)
        change = next_change(where, now)
        if change is not None:
            # A second past the event, so is_light has crossed when we look again.
            self.next_check = min(self.next_check, mono + change + 1 - now)
