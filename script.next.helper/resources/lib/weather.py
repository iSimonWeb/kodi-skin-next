# SPDX-License-Identifier: GPL-2.0-only
"""The weather page's columns as Window(Home) properties: each hour's and
day's glyph, family, temperatures, where they sit, and its tile of the curve
(curves.py), plus the current glyph and family, which Home's chip shows too.

The skin counts its columns as here: an hour or day without an outlook is left
out, and the days come from Daily.N, or from the older Day0-6 when the add-on
doesn't fill those.
"""
import os
import tempfile
import threading

import xbmc
import xbmcgui
import xbmcvfs

from resources.lib import curves, outlook, reads

HOME_WINDOW_ID = 10000
PREFIX = "Next.Weather."
READY = PREFIX + "Ready"     # gone after a skin reload, which clears them all
TILE_DIR = "special://profile/addon_data/script.next.helper/weather/"
CHECK_S = 1.0
RECHECK_S = 60.0     # the whole forecast, in case SIGNS missed a change
BUSY_LABEL = 503     # "Busy", which Kodi's labels read during a fetch

PROP = "Window(weather).Property(%s)"
# Read every CHECK_S; only a change here reads the rest.
SIGNS = ("Weather.Location", "Weather.FanartCode", "Weather.Temperature",
         PROP % "Hourly.1.Time", PROP % "Hourly.1.Temperature", PROP % "Hourly.2.Temperature",
         PROP % "Daily.1.HighTemperature", PROP % "Daily.2.HighTemperature",
         PROP % "Day0.HighTemp", PROP % "Day1.HighTemp")
SIGNS_22 = ("Weather.LastUpdated",)
NOW = ("Now.Glyph", "Now.Family")
# Kodi leaves focus on a strip that hides: the hours or the maps, when a fetch
# comes back without them. The days always show.
STRANDED = ("Window.IsActive(weather) + [[Control.HasFocus(15200) + String.IsEmpty(Window(weather).Property(Hourly.IsFetched))]"
            " | [Control.HasFocus(15300) + String.IsEmpty(Window(weather).Property(Map.IsFetched))]]")
DAYS_LIST = 15100
HOURS = 24
DAILY = 14
OLD_DAYS = 7
# All that read() can ask for.
FORECAST = ([PROP % f"Hourly.{n}.{field}" for n in range(1, HOURS + 1)
             for field in ("Outlook", "FanartCode", "Time", "Temperature")]
            + [PROP % f"Daily.{n}.{field}" for n in range(1, DAILY + 1)
               for field in ("Outlook", "FanartCode", "HighTemperature", "LowTemperature")]
            + [PROP % f"Day{n}.{field}" for n in range(OLD_DAYS)
               for field in ("Outlook", "FanartCode", "HighTemp", "LowTemp")]
            + [PROP % "Daily.IsFetched", "Weather.FanartCode"])


def log(msg, level=xbmc.LOGDEBUG):
    xbmc.log(f"script.next.helper: {msg}", level)


def _prop(name):
    return reads.label(PROP % name)


def read():
    """(current code, hours, days): an hour is (column, code, time, temperature)
    and a day (column, code, high, low), all as Kodi's text."""
    reads.fetch(FORECAST)
    hours = [(n, _prop(f"Hourly.{n}.FanartCode"), _prop(f"Hourly.{n}.Time"), _prop(f"Hourly.{n}.Temperature"))
             for n in range(1, HOURS + 1) if _prop(f"Hourly.{n}.Outlook")]
    if _prop("Daily.IsFetched"):
        days = [(n, _prop(f"Daily.{n}.FanartCode"), _prop(f"Daily.{n}.HighTemperature"),
                 _prop(f"Daily.{n}.LowTemperature"))
                for n in range(1, DAILY + 1) if _prop(f"Daily.{n}.Outlook")]
    else:
        days = [(n + 1, _prop(f"Day{n}.FanartCode"), _prop(f"Day{n}.HighTemp"), _prop(f"Day{n}.LowTemp"))
                for n in range(OLD_DAYS) if _prop(f"Day{n}.Outlook")]
    return reads.label("Weather.FanartCode"), hours, days


def build(data):
    """(properties, {file name: how to draw it}) for what read() returned."""
    code, hours, days = data
    props = dict(zip(NOW, (outlook.glyph(code), outlook.family(code))))
    tiles = {}

    def column(key, code):
        props[key + "Glyph"] = outlook.glyph(code)
        props[key + "Family"] = outlook.family(code)

    def line(strip, keys, name, values, curve, digest, above=True, **drawing):
        for i, (point, label) in enumerate(curves.places(strip, curve, above)):
            key = keys[i] + name
            props.update({key: curves.shown(values[i]), key + "Point": point, key + "Label": label,
                          key + "Tile": ""})
            if values[i] is not None:
                file = f"{digest}-{name.lower()}{i}.png"
                tiles[file] = (strip, curve, i, drawing)
                props[key + "Tile"] = TILE_DIR + file

    if hours:
        keys = [f"H{n}." for n, *_ in hours]
        for key, (_, code, _, _) in zip(keys, hours):
            column(key, code)
        # A first hour named "Now" rather than by its time is the current weather.
        props[keys[0] + "Now"] = "" if any(c.isdigit() for c in hours[0][2]) else "1"
        values = [curves.number(h[3]) for h in hours]
        ys, = curves.heights(curves.HOURS, values)
        line(curves.HOURS, keys, "High", values, curves.Curve(ys, curves.HOURS.width),
             curves.digest(curves.HOURS, ys))
    if days:
        keys = [f"D{n}." for n, *_ in days]
        for key, (_, code, _, _) in zip(keys, days):
            column(key, code)
        highs = [curves.number(d[2]) for d in days]
        lows = [curves.number(d[3]) for d in days]
        high_ys, low_ys = curves.heights(curves.DAYS, highs, lows)
        high = curves.Curve(high_ys, curves.DAYS.width)
        low = curves.Curve(low_ys, curves.DAYS.width)
        digest = curves.digest(curves.DAYS, high_ys, low_ys)
        line(curves.DAYS, keys, "High", highs, high, digest, floor=low)
        line(curves.DAYS, keys, "Low", lows, low, digest, above=False, fill=False)
    return props, tiles


def _write(path, data):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path), suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
    except OSError:
        try:
            os.remove(tmp)
        except OSError:
            pass    # the first error is the one to report
        raise


class Job(threading.Thread):
    """Draws the tiles that aren't on disk yet, off the service's loop, and
    deletes those neither this forecast nor the last one shows."""

    def __init__(self, props, tiles, last):
        super().__init__(daemon=True)
        self.props, self.tiles, self.last = props, tiles, last

    def run(self):
        try:
            xbmcvfs.mkdirs(TILE_DIR)
            folder = xbmcvfs.translatePath(TILE_DIR)
            have = set(os.listdir(folder))
            for file, (strip, curve, i, drawing) in self.tiles.items():
                if file not in have:
                    _write(os.path.join(folder, file), curves.tile(strip, curve, i, **drawing))
            for file in have - set(self.tiles) - self.last:
                try:
                    os.remove(os.path.join(folder, file))
                except OSError:
                    pass    # still open somewhere: the next change takes it
        except Exception as e:
            # The columns still show their temperatures, without a line.
            log(f"weather tiles failed: {e}", xbmc.LOGWARNING)
            self.props = {k: v for k, v in self.props.items() if not k.endswith("Tile")}


class Weather:
    """Call tick() from the service loop. It looks at Kodi every CHECK_S, and
    after a change reads the forecast until two reads agree, since add-ons fill
    it one property at a time."""

    def __init__(self):
        self.win = xbmcgui.Window(HOME_WINDOW_ID)
        self.next_check = 0.0
        self.next_read = 0.0
        self.signs = None
        self.data = None
        self.settled = False
        self.job = None
        self.tiles = set()
        self.published = {}
        self.new = not xbmc.getInfoLabel("System.BuildVersion").startswith("21")

    def busy(self):
        busy = xbmc.getLocalizedString(BUSY_LABEL)
        return ((bool(busy) and any(reads.label(label).startswith(busy)
                                    for label in ("Weather.Temperature", "Weather.Location")))
                or (self.new and reads.cond("Weather.IsUpdating")))

    def read_signs(self):
        return reads.labels(SIGNS + (SIGNS_22 if self.new else ()))

    def tick(self, now):
        """now: time.monotonic()."""
        if self.job is not None:
            if self.job.is_alive():
                return
            job, self.job = self.job, None
            if self.read_signs() == self.signs:
                self.publish(job.props)
                self.tiles = set(job.tiles)
            else:
                self.forget()    # it changed while we drew: read it again
                self.next_check = 0.0
        if now < self.next_check:
            return
        self.next_check = now + CHECK_S
        if reads.cond("String.IsEmpty(Weather.Plugin)"):
            self.clear()
            return
        if self.busy():
            return
        if reads.still(STRANDED):
            xbmc.executebuiltin(f"SetFocus({DAYS_LIST})")
        wiped = reads.wiped(self.win, READY)
        signs = self.read_signs()
        if signs == self.signs and self.settled and not wiped and now < self.next_read:
            return
        self.signs = signs
        self.next_read = now + RECHECK_S
        data = read()
        self.settled = data == self.data
        if self.settled and not wiped:
            return
        self.data = data
        self.job = Job(*build(data), self.tiles)
        self.job.start()

    def forget(self):
        self.signs = self.data = None
        self.settled = False

    def publish(self, props):
        if not self.win.getProperty(READY):
            self.published = {}
        for key in self.published.keys() - props.keys():
            self.win.clearProperty(PREFIX + key)
        for key, value in props.items():
            if self.published.get(key) != value:
                self.win.setProperty(PREFIX + key, value)
        self.published = props
        self.win.setProperty(READY, "1")

    def clear(self):
        """No weather add-on: nothing of the last one's stays."""
        if not self.win.getProperty(READY):
            return
        # NOW too, for what an earlier run of the service left.
        for key in {*self.published, *NOW}:
            self.win.clearProperty(PREFIX + key)
        self.win.clearProperty(READY)
        self.published = {}
        self.forget()
