#!/usr/bin/env python3
"""Checks script.next.helper's location handling on the host, without Kodi
or the network: the geocoding reply's parsing (through a stubbed urlopen) and
its labels, which location wins for each location_choice
(resources/lib/auto_mode.py), and the order a choice is stored in. Places are
public. Run:
python3 -I tools/dev/check_location.py
"""
import io
import json
import sys
import types
from pathlib import Path

for name in ("xbmc", "xbmcgui", "xbmcaddon"):
    sys.modules[name] = types.ModuleType(name)
xbmc = sys.modules["xbmc"]
xbmc.LOGDEBUG, xbmc.LOGINFO, xbmc.LOGWARNING = 0, 1, 2
xbmc.ISO_639_1 = 0
xbmc.log = lambda msg, level=0: None
xbmc.getLanguage = lambda form: "en"
xbmc.getInfoLabel = lambda label: ""
xbmc.getCondVisibility = lambda cond: False
sys.modules["xbmcgui"].Window = lambda *a: None
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "script.next.helper"))
from resources.lib import auto_mode, location  # noqa: E402

failures = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        failures.append(what)


class Addon:
    """Settings in a dict; setSetting calls recorded in order."""

    def __init__(self, **settings):
        self.settings = settings
        self.calls = []

    def getSetting(self, key):
        return self.settings.get(key, "")

    def setSetting(self, key, value):
        self.calls.append(key)
        self.settings[key] = value


def reply_with(data):
    """Stub urlopen with a reply carrying data as JSON; returns the requests."""
    requests = []

    def urlopen(request, timeout=None):
        requests.append((request, timeout))
        return io.BytesIO(json.dumps(data).encode("utf-8"))
    location.urllib.request.urlopen = urlopen
    return requests


# Geocoding: the request, the parsing and the labels.
requests = reply_with({"results": [
    {"name": "London", "latitude": 51.5085, "longitude": -0.1257,
     "admin1": "England", "country": "United Kingdom"},
    {"name": "London", "latitude": 42.9834, "longitude": -81.233,
     "admin1": "Ontario", "admin2": "Middlesex County", "country": "Canada"},
    {"name": "Springfield", "latitude": 39.8017, "longitude": -89.6437,
     "admin1": "Illinois", "admin2": "Sangamon County", "country": "United States"},
    {"name": "Springfield", "latitude": 37.2153, "longitude": -93.2982,
     "admin1": "Illinois", "admin2": "Other County", "country": "United States"},
    {"name": "No coordinates"},
    "not a dict",
    {"name": "", "latitude": 1, "longitude": 1},
]})
places = location.geocode("London")
request, timeout = requests[0]
url = request.full_url
check("name=London" in url and "count=10" in url and "language=en" in url
      and "format=json" in url and timeout == location.TIMEOUT_S,
      "the request carries the name, count, language and format, with a timeout")
check(request.get_header("User-agent") == location.USER_AGENT, "a generic User-Agent")
check([p["label"] for p in places] == [
    "London, England, United Kingdom", "London, Ontario, Canada",
    "Springfield, Sangamon County, Illinois, United States",
    "Springfield, Other County, Illinois, United States"],
    "labels: name, region, country; admin2 only where two would read the same")
check(places[0]["name"] == "London" and places[0]["latitude"] == 51.5085,
      "the pick keeps the bare name and its coordinates")
check(set(places[0]) == {"name", "latitude", "longitude", "label"}, "no raw result kept")
for data in ({}, {"results": None}, {"results": "x"}, {"results": {"a": 1}}, [], "x"):
    reply_with(data)
    check(location.geocode("x") == [], f"no places from {data!r}")
check(location._label({"name": "Oslo", "admin1": "Oslo", "country": "Norway"}) == "Oslo, Norway",
      "a region named as its city is left out")

# Which location wins.
weather = {"value": None}
auto_mode.weather_location = lambda: weather["value"]
xbmc.getInfoLabel = lambda label: "Weather place" if label == auto_mode.WEATHER_LABEL else ""


def located(**settings):
    sys.modules["xbmcaddon"].Addon = lambda *a: Addon(**settings)
    return auto_mode.located()


city = dict(location_name="London", latitude="51.5085", longitude="-0.1257")
check(auto_mode.picked_location(Addon(**city)) == (51.5085, -0.1257, "London"), "a picked city")
legacy = dict(latitude="51.5", longitude="-0.1")
check(auto_mode.picked_location(Addon(**legacy)) is None, "typed coordinates without a name are ignored")
check(auto_mode.picked_location(Addon(location_name="  ", **legacy)) is None, "a blank name counts as none")
check(auto_mode.picked_location(Addon(location_name="London")) is None, "a name without coordinates is none")
check(located() is None and auto_mode.location() is None, "nothing: no location")
check(located(**legacy) is None, "legacy coordinates alone: no location")
weather["value"] = (40.7128, -74.006)
check(located(**city) == (51.5085, -0.1257, "London"), "our city wins over the weather add-on")
check(located(**legacy) == (40.7128, -74.006, "Weather place"), "without a city, the weather add-on")
check(located(location_name="", **legacy) == (40.7128, -74.006, "Weather place"),
      "an empty name falls to the weather add-on")
check(located(location_name="Far", latitude="91", longitude="0") is None, "out of range: none")
check(located(location_choice="none", **city) is None,
      "None chosen: the default times, over a city and a readable weather add-on")
check(located(location_choice="city", **city) == (51.5085, -0.1257, "London"), "city chosen: the city")
check(located(location_choice="auto", **city) == (51.5085, -0.1257, "London"),
      "auto with a city, as an older version stored it: the city")
check(located(location_choice="auto") == (40.7128, -74.006, "Weather place"), "auto without a city: weather")
weather["value"] = None
check(located(location_choice="auto") is None, "auto with neither: the default times")

# Storing: a city's coordinates before its name, the choice last; any other
# choice clears the city, name first.
addon = Addon()
location._store(addon, "city", "London", 51.50853, -0.12574)
check(addon.calls == ["latitude", "longitude", "location_name", "location_choice"]
      and addon.settings == {"latitude": "51.5085", "longitude": "-0.1257",
                             "location_name": "London", "location_choice": "city"},
      "a pick stores the coordinates, then the name, then city")
for choice in ("auto", "none"):
    addon = Addon(location_choice="city", **city)
    location._store(addon, choice)
    check(addon.calls[0] == "location_name" and addon.calls[-1] == "location_choice"
          and addon.settings == {"location_name": "", "latitude": "", "longitude": "",
                                 "location_choice": choice},
          f"{choice} clears the city, name first, then stores {choice}")

print(f"\n{len(failures)} failed" if failures else "\nall passed")
sys.exit(1 if failures else 0)
