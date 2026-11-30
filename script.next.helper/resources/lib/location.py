# SPDX-License-Identifier: GPL-2.0-only
"""The skin settings' Location row: Auto's place, picked by city name.

choose() offers the weather add-on's location, when we can read its
coordinates, None (Auto's default times) and a city search; search() looks the
name up with Open-Meteo's geocoding API and stores the pick as location_name,
latitude and longitude in our settings. location_choice records which of the
three applies, for auto_mode. A location is personal, so nothing
here logs a name or coordinates.
"""
import http.client
import json
import time
import urllib.parse
import urllib.request

import xbmc
import xbmcaddon
import xbmcgui

from resources.lib import auto_mode, solar
from resources.lib.sun_panel import CLOCK12, clock

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
RESULTS = 10
TIMEOUT_S = 10
USER_AGENT = "Kodi add-on"   # generic on purpose: nothing that identifies us
SETTINGS = ("location_name", "latitude", "longitude")

# Our strings.po.
S_LOCATION = 32020
S_SAME_AS_WEATHER = 32021      # "Same as weather (%s)"
S_SAME_AS_WEATHER_BARE = 32022
S_SEARCH = 32023
S_SEARCH_HEADING = 32024
S_NOTHING_FOUND = 32025
S_CHOOSE_CITY = 32026
S_NETWORK = 32027
S_NONE = 32029                 # "None (%s to %s)"


def log(msg, level=xbmc.LOGDEBUG):
    xbmc.log(f"script.next.helper: {msg}", level)


def _store(addon, choice, name="", lat=None, lon=None):
    """choice is auto_mode's CHOICE_*. A city's coordinates go before its name,
    which is what makes them count, and the choice goes last. Any other choice
    clears the city, name first."""
    if choice == auto_mode.CHOICE_CITY:
        addon.setSetting("latitude", f"{lat:.4f}")
        addon.setSetting("longitude", f"{lon:.4f}")
        addon.setSetting("location_name", name)
    else:
        for key in SETTINGS:
            addon.setSetting(key, "")
    addon.setSetting(auto_mode.CHOICE, choice)


def _label(result, keys=("name", "admin1", "country")):
    """'name, region, country', without empty or repeated parts."""
    parts = []
    for key in keys:
        part = str(result.get(key) or "").strip()
        if part and part not in parts:
            parts.append(part)
    return ", ".join(parts)


def _places(data):
    """The usable results of a geocoding reply. Two that would read the same
    also name their district (admin2)."""
    results = data.get("results") if isinstance(data, dict) else None
    if not isinstance(results, list):
        return []
    places = []
    for result in results:
        if not isinstance(result, dict):
            continue
        lat = auto_mode._number(result.get("latitude"))
        lon = auto_mode._number(result.get("longitude"))
        name = str(result.get("name") or "").strip()
        if name and lat is not None and lon is not None and solar.valid_location(lat, lon):
            places.append({"name": name, "latitude": lat, "longitude": lon,
                           "label": _label(result), "result": result})
    labels = [p["label"] for p in places]
    for place in places:
        if labels.count(place["label"]) > 1:
            place["label"] = _label(place["result"], ("name", "admin2", "admin1", "country"))
        del place["result"]
    return places


def geocode(query):
    """Places matching query as dicts with name, latitude, longitude and the
    label to list them by. Raises OSError, ValueError or HTTPException when
    the lookup fails."""
    params = {"name": query, "count": RESULTS, "format": "json"}
    language = xbmc.getLanguage(xbmc.ISO_639_1)
    if language:
        params["language"] = language
    request = urllib.request.Request(
        f"{GEOCODING_URL}?{urllib.parse.urlencode(params)}",
        headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=TIMEOUT_S) as reply:
        return _places(json.loads(reply.read().decode("utf-8")))


def search():
    """Kodi's keyboard, then the matches to pick from. No matches reopen the
    keyboard with that as the heading; a network failure is a notification;
    cancelling either dialog changes nothing."""
    addon = xbmcaddon.Addon()
    dialog = xbmcgui.Dialog()
    heading = addon.getLocalizedString(S_SEARCH_HEADING)
    query = ""
    while True:
        query = dialog.input(heading, query, xbmcgui.INPUT_ALPHANUM).strip()
        if not query:
            return
        try:
            places = geocode(query)
        except (OSError, ValueError, http.client.HTTPException) as e:
            log(f"city search failed: {type(e).__name__}", xbmc.LOGWARNING)
            dialog.notification(addon.getLocalizedString(S_LOCATION),
                                addon.getLocalizedString(S_NETWORK),
                                xbmcgui.NOTIFICATION_WARNING)
            return
        if places:
            break
        heading = addon.getLocalizedString(S_NOTHING_FOUND)
    picked = dialog.select(addon.getLocalizedString(S_CHOOSE_CITY), [p["label"] for p in places])
    if picked < 0:
        return
    place = places[picked]
    _store(addon, auto_mode.CHOICE_CITY, place["name"], place["latitude"], place["longitude"])
    log("location set from the city search", xbmc.LOGINFO)


def _none_label(addon):
    """'None (sunrise to sunset)' at the default hours, in the clock format the
    skin shows."""
    twelve = xbmc.getCondVisibility(CLOCK12)
    today = time.localtime()[:3]
    hours = (time.mktime((*today, h, 0, 0, 0, 0, -1))
             for h in (auto_mode.DEFAULT_SUNRISE_H, auto_mode.DEFAULT_SUNSET_H))
    label = addon.getLocalizedString(S_NONE)
    for text in (clock(t, twelve) for t in hours):
        label = label.replace("%s", text, 1)
    return label


def choose():
    """The Location row's Select: the weather add-on's location, shown only
    when it has coordinates we can read, None for Auto's default times, or a
    city search. The current choice is preselected."""
    addon = xbmcaddon.Addon()
    options = []   # (choice, label); a search stands for the city
    if auto_mode.weather_location() is not None:
        weather = xbmc.getInfoLabel(auto_mode.WEATHER_LABEL)
        options.append((auto_mode.CHOICE_AUTO, (
            addon.getLocalizedString(S_SAME_AS_WEATHER).replace("%s", weather) if weather
            else addon.getLocalizedString(S_SAME_AS_WEATHER_BARE))))
    options.append((auto_mode.CHOICE_NONE, _none_label(addon)))
    options.append((auto_mode.CHOICE_CITY, addon.getLocalizedString(S_SEARCH)))
    current = auto_mode.choice(addon)
    if current != auto_mode.CHOICE_NONE and auto_mode.picked_location(addon):
        current = auto_mode.CHOICE_CITY
    choices = [c for c, _ in options]
    picked = xbmcgui.Dialog().select(
        addon.getLocalizedString(S_LOCATION), [label for _, label in options],
        preselect=choices.index(current) if current in choices else 0)
    if picked < 0:
        return
    picked = choices[picked]
    if picked == auto_mode.CHOICE_CITY:
        search()
        return
    # Either also drops an older version's typed coordinates.
    _store(addon, picked)
    log(f"location choice: {picked}", xbmc.LOGINFO)
