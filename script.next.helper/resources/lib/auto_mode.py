# SPDX-License-Identifier: GPL-2.0-only
"""Auto light/dark: Skin.Bool(Next.Light) follows sunrise and sunset while
Skin.String(Next.Mode) is "auto".

The location is our own latitude and longitude settings, or, when the source
setting says so, the coordinates the active weather add-on keeps in its own
settings. Kodi's weather API carries only location names, so that read is
per add-on and depends on their private setting ids (WEATHER_KEYS).
"""
import json
import time

import xbmc
import xbmcaddon

from resources.lib import solar

MODE = "Skin.String(Next.Mode)"
LIGHT = "Skin.HasSetting(Next.Light)"
RECHECK_S = 600   # longest sleep between checks: bounds a clock jump or a polar day
SOURCE_WEATHER = "1"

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


def manual_location(addon):
    texts = addon.getSetting("latitude"), addon.getSetting("longitude")
    if not all(t.strip() for t in texts):
        return None
    lat, lon = (_number(t) for t in texts)
    if lat is None or lon is None:
        log("latitude or longitude is not a number", xbmc.LOGWARNING)
        return None
    return lat, lon


def located():
    """(lat, lon, from_weather) for the configured location, falling back to
    ours when the weather add-on has none we can read; None without one."""
    addon = xbmcaddon.Addon()
    found = None
    if addon.getSetting("location_source") == SOURCE_WEATHER:
        found = weather_location()
        if found is None:
            log("no coordinates from the weather add-on, using ours")
    from_weather = found is not None
    found = found or manual_location(addon)
    if not found:
        return None
    if not solar.valid_location(*found):
        log("location out of range", xbmc.LOGWARNING)
        return None
    return (*found, from_weather)


def location():
    """(lat, lon) for the configured location, or None."""
    found = located()
    return found and found[:2]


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
            log("auto mode has no location, leaving the mode as it is")
            return
        now = time.time()
        light = solar.is_light(*where, now)
        if light != xbmc.getCondVisibility(LIGHT):
            xbmc.executebuiltin("Skin.SetBool(Next.Light)" if light else "Skin.Reset(Next.Light)")
            log(f"auto mode: {'light' if light else 'dark'}", xbmc.LOGINFO)
        change = solar.next_change(*where, now)
        if change is not None:
            # A second past the event, so is_light has crossed when we look again.
            self.next_check = min(self.next_check, mono + change + 1 - now)
