# SPDX-License-Identifier: GPL-2.0-only
"""Colour service for the Next skin.

Watches the focused item's fanart on Home, or the hero slide's, and publishes
a colour pair as window properties. It reads only textures Kodi has already
cached and never downloads, so an uncached image is retried briefly and then
skipped.

It also bumps Next.Recent.Stamp after library changes, so Home rows whose
plugin path carries the stamp reload, switches light and dark at sunrise and
sunset in auto mode (resources/lib/auto_mode.py), keeps the skin settings'
sun panel current (resources/lib/sun_panel.py), lists the add-ons picked for
Home's channel rows in the background (resources/lib/channels.py), and runs
the script entry's actions sent with JSONRPC.NotifyAll (see run_actions).
"""
import xbmc

from resources.lib.auto_mode import AutoMode

# The first mode check runs before the slower imports below (PIL among them),
# so a mode that went stale while Kodi was off leaves Home sooner.
AUTO = AutoMode()
try:
    AUTO.tick()
except Exception as e:
    xbmc.log(f"script.next.helper: auto mode failed: {e}", xbmc.LOGWARNING)

import importlib  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402
from collections import OrderedDict  # noqa: E402

import xbmcgui  # noqa: E402
import xbmcvfs  # noqa: E402

import default  # noqa: E402
from resources.lib import accent  # noqa: E402
from resources.lib.channels import Refresher  # noqa: E402
from resources.lib.colours import pair_from_bytes  # noqa: E402
from resources.lib.live_times import LiveTimes  # noqa: E402
from resources.lib.sun_panel import SunPanel  # noqa: E402
from resources.lib.textures import cached_path, cached_texture  # noqa: E402

SKIN = "skin.next"
ADDON_ID = "script.next.helper"
HOME_WINDOW_ID = 10000
BAR_GROUPS = (9100, 9150)  # Home's top bar: the sections, then the miniplayer, search and settings
HERO_GROUP = 3100           # Home's hero buttons
# Home's rows' lists and their loaders, which decide when a row shows: keep in
# step with the list_id and loader_id params of Home.xml's rows.
ROW_LISTS = (*range(2100, 2800, 100), *range(2101, 2801, 100))
# Home opens on the hero's buttons before its feed loads. Kodi leaves focus on
# them once the feed proves empty and the hero stays hidden, so after this long
# with no slides and nothing on Home still loading we move it on: to the button
# of the hint Home shows when it has nothing at all, or else to the bar's first
# section, Movies, above the rows. The rows count too, as the hero's feed can
# prove empty before theirs and the hint shows only once every row has.
HERO_EMPTY = (f"ControlGroup({HERO_GROUP}).HasFocus"
              " + !Integer.IsGreater(Container(3001).NumItems,0)"
              " + !Container(3001).IsUpdating"
              + "".join(f" + !Container({i}).IsUpdating" for i in ROW_LISTS))
HERO_EMPTY_S = 1.0
HOME_HINT = 3210            # the hint's group, visible only when Home is empty
HINT_BUTTON = 3201          # its call to action, to add a video source
MOVIES_PILL = 9103
# Content can arrive with focus on the hint's button, which then hides with
# Kodi's focus left on it unseen; we hand focus to Movies.
HINT_STRANDED = f"Control.HasFocus({HINT_BUTTON}) + !Control.IsVisible({HOME_HINT})"
# The miniplayer hides when playback stops, and Kodi leaves focus on it unseen;
# we hand focus to search, its neighbour in the bar.
MINI_STRANDED = "Control.HasFocus(9190) + !Control.IsVisible(9189)"
SEARCH = 9151
FANART = "Container.ListItem.Art(fanart)"
# While the hero holds the screen the backdrop takes its slide's colours, so
# the glows show through hero_fade.png under the hero's own fanart.
HERO_SHOWN = (f"[ControlGroup({HERO_GROUP}).HasFocus"
              + "".join(f" | ControlGroup({g}).HasFocus" for g in BAR_GROUPS)
              + "] + Integer.IsGreater(Container(3001).NumItems,0)")
HERO_FANART = "Container(3001).ListItem.Art(fanart)"

POLL_S = 0.1
IDLE_S = 1.0          # another skin is active
AWAY_S = 0.3          # Home is not the active window
SETTLE_S = 0.15       # the fanart must hold this long before we extract
RETRY_S = 0.3         # between looks at the texture cache
RETRIES = 5
FADE_S = 0.5          # outlasts the skin's 400 ms slot crossfade and 300 ms backdrop fade; never publish sooner
SAVE_EVERY_S = 300
IDLE_SAVE_MIN_S = 5   # least gap between idle saves
CACHE_MAX = 4000
CACHE_DIR = "special://profile/addon_data/script.next.helper/"
CACHE_FILE = CACHE_DIR + "colours.json"
CACHE_VERSION = 1

PROP_SLOT = "Next.Bias.Slot"
PROP_MS = "Next.Bias.Ms"
PROP_BACKDROP = "Next.Backdrop"
PROP_FALLBACK = "Next.Fallback"
PROP_RECENT = "Next.Recent.Stamp"

# A scan sends one OnUpdate per item, so the stamp moves once they go quiet.
LIBRARY_QUIET_S = 2.0
LIBRARY_EVENTS = {
    "VideoLibrary.OnUpdate", "VideoLibrary.OnRemove", "VideoLibrary.OnScanFinished",
    "VideoLibrary.OnCleanFinished", "AudioLibrary.OnUpdate", "AudioLibrary.OnRemove",
    "AudioLibrary.OnScanFinished", "AudioLibrary.OnCleanFinished",
}


def log(msg, level=xbmc.LOGDEBUG):
    xbmc.log(f"script.next.helper: {msg}", level)


class Store:
    def __init__(self):
        self.items = OrderedDict()
        self.dirty = False
        try:
            # A crash between save's delete and rename leaves only the tmp.
            path = CACHE_FILE if xbmcvfs.exists(CACHE_FILE) else CACHE_FILE + ".tmp"
            f = xbmcvfs.File(path)
            try:
                text = f.read()
            finally:
                f.close()
            if text:
                data = json.loads(text)
                if not isinstance(data, dict) or data.get("version") != CACHE_VERSION:
                    log("cache file has another format, ignoring it", xbmc.LOGINFO)
                else:
                    items = data.get("items")
                    if isinstance(items, dict):
                        self.items.update(
                            (k, tuple(v)) for k, v in items.items()
                            if isinstance(v, (list, tuple)) and len(v) == 2
                            and all(isinstance(c, str) for c in v))
        except Exception as e:
            log(f"cache load failed: {e}", xbmc.LOGWARNING)

    def get(self, url):
        pair = self.items.get(url)
        if pair:
            self.items.move_to_end(url)
        return pair

    def put(self, url, pair):
        self.items[url] = pair
        self.items.move_to_end(url)
        while len(self.items) > CACHE_MAX:
            self.items.popitem(last=False)
        self.dirty = True

    def save(self):
        if not self.dirty:
            return
        try:
            xbmcvfs.mkdirs(CACHE_DIR)
            tmp = CACHE_FILE + ".tmp"
            f = xbmcvfs.File(tmp, "w")
            try:
                ok = f.write(json.dumps({"version": CACHE_VERSION, "items": self.items}))
            finally:
                f.close()
            if not ok:
                xbmcvfs.delete(tmp)
                log("cache write failed", xbmc.LOGWARNING)
                return
            # Kodi on Windows logs errors when rename hits an existing file.
            if xbmcvfs.exists(CACHE_FILE):
                xbmcvfs.delete(CACHE_FILE)
            if not xbmcvfs.rename(tmp, CACHE_FILE):
                log("cache rename failed", xbmc.LOGWARNING)
                return
            self.dirty = False
        except Exception as e:
            log(f"cache save failed: {e}", xbmc.LOGWARNING)


def home_focused(win):
    """True when Home's rows, hero or top bar have focus, not a dialog over them."""
    return xbmc.getCondVisibility(
        " | ".join(f"ControlGroup({g}).HasFocus" for g in (2000, HERO_GROUP, *BAR_GROUPS)))


def fanart_label():
    """The hero's slide while the hero or the bar has focus over slides, else
    the focused item, which a dialog over Home leaves in place."""
    if xbmc.getCondVisibility(HERO_SHOWN):
        return HERO_FANART
    return FANART


def show_fallback(url):
    """Estuary's backdrop under ours loads url, so Kodi caches it for a retry;
    an empty url returns it to its default."""
    win = xbmcgui.Window(HOME_WINDOW_ID)
    if home_focused(win):
        win.setProperty(PROP_FALLBACK, url)


def clear_backdrop(fallback=""):
    """Fade our backdrop out over Estuary's, which shows fallback or its default.
    The slots stay as they are, so only the backdrop's own fade runs."""
    win = xbmcgui.Window(HOME_WINDOW_ID)
    if not home_focused(win):
        return
    win.setProperty(PROP_FALLBACK, fallback)
    win.setProperty(PROP_BACKDROP, "")


def publish(pair, ms, url):
    """A visible backdrop crossfades to the idle slot. A hidden one gets the
    active slot refilled, so it fades in once, already showing the new art.
    Next.Fallback stays until ours has faded in (see main)."""
    win = xbmcgui.Window(HOME_WINDOW_ID)
    active = win.getProperty(PROP_SLOT) or "A"   # the skin shows A while it's empty
    if win.getProperty(PROP_BACKDROP):
        slot = "B" if active == "A" else "A"
    else:
        slot = active
    win.setProperty(f"Next.Bias.{slot}", pair[0])
    win.setProperty(f"Next.Bias2.{slot}", pair[1])
    win.setProperty(f"Next.Fanart.{slot}", url)
    win.setProperty(PROP_MS, ms)
    win.setProperty(PROP_BACKDROP, "1")
    win.setProperty(PROP_SLOT, slot)


class Monitor(xbmc.Monitor):
    def __init__(self, auto, sun):
        super().__init__()
        self.auto = auto
        self.sun = sun
        self.library_changed = 0.0   # monotonic time of the last library event
        self.lock = threading.Lock()  # onNotification runs on another thread
        self.actions = []

    def onSettingsChanged(self):
        self.auto.poke()
        self.sun.poke()

    def onNotification(self, sender, method, data):
        if method in LIBRARY_EVENTS:
            with self.lock:
                self.library_changed = time.monotonic()
        elif sender == ADDON_ID and method == "Other.run":
            try:
                args = json.loads(data)
            except ValueError:
                args = None
            if isinstance(args, list) and all(isinstance(a, str) for a in args):
                self.actions.append(args)


def run_actions(monitor):
    """Script actions sent as JSONRPC.NotifyAll {"sender": ADDON_ID,
    "message": "run", "data": [action, arg]}: Addons.ExecuteAddon now reaches
    the plugin entry, which runs nothing."""
    while monitor.actions:
        args = monitor.actions.pop(0)
        try:
            importlib.reload(accent)    # a sync may have changed either
            importlib.reload(default)
            default.main(["default.py", *args])
        except Exception as e:
            log(f"action {args!r} failed: {e}", xbmc.LOGWARNING)


def bump_recent(monitor):
    with monitor.lock:
        changed = monitor.library_changed
        if not changed or time.monotonic() - changed < LIBRARY_QUIET_S:
            return
        monitor.library_changed = 0.0
    xbmcgui.Window(HOME_WINDOW_ID).setProperty(PROP_RECENT, str(int(time.time() * 1000)))
    log("library changed, recent feeds reload")


def main():
    auto = AUTO
    try:
        default.refresh_accent()   # variants written by an older version, or none yet
    except Exception as e:
        log(f"accent refresh failed: {e}", xbmc.LOGWARNING)
    sun = SunPanel()
    live = LiveTimes()
    channels = Refresher()
    monitor = Monitor(auto, sun)
    store = Store()
    win = xbmcgui.Window(HOME_WINDOW_ID)
    seen = None          # the fanart URL we are tracking
    seen_at = 0.0
    tries = 0
    next_try = 0.0
    done = True
    published = None     # the URL currently shown in the active slot
    last_pub = 0.0
    last_save = time.monotonic()
    hero_empty_at = None  # when focus was first seen on an empty hero

    while True:
        try:
            auto.tick()
        except Exception as e:
            log(f"auto mode failed: {e}", xbmc.LOGWARNING)
        try:
            if xbmc.getSkinDir() == SKIN:   # the sentences are our skin's strings
                sun.tick(auto.mode)
        except Exception as e:
            log(f"sun panel failed: {e}", xbmc.LOGWARNING)
        try:
            if xbmc.getSkinDir() == SKIN:
                live.tick()
        except Exception as e:
            log(f"live times failed: {e}", xbmc.LOGWARNING)
        try:
            if xbmc.getSkinDir() == SKIN:   # the picks are our skin's strings
                channels.tick()
        except Exception as e:
            log(f"channels failed: {e}", xbmc.LOGWARNING)
        if xbmc.getSkinDir() != SKIN:
            wait = IDLE_S
        elif not xbmc.getCondVisibility("Window.IsActive(home)"):
            wait = AWAY_S
        else:
            wait = POLL_S
            now = time.monotonic()
            if xbmc.getCondVisibility(HERO_EMPTY):
                if hero_empty_at is None:
                    hero_empty_at = now
                elif now - hero_empty_at >= HERO_EMPTY_S:
                    hint = xbmc.getCondVisibility(f"Control.IsVisible({HOME_HINT})")
                    xbmc.executebuiltin(f"SetFocus({HINT_BUTTON if hint else MOVIES_PILL})")
                    hero_empty_at = None
            else:
                hero_empty_at = None
            if xbmc.getCondVisibility(MINI_STRANDED):
                xbmc.executebuiltin(f"SetFocus({SEARCH})")
            if xbmc.getCondVisibility(HINT_STRANDED):
                xbmc.executebuiltin(f"SetFocus({MOVIES_PILL})")
            url = xbmc.getInfoLabel(fanart_label())
            fallback = win.getProperty(PROP_FALLBACK)
            if url != seen:
                seen, seen_at, tries, next_try, done = url, now, 0, 0.0, False
                # With ours hidden, another item's fallback would stay on screen.
                if fallback and fallback != url and not win.getProperty(PROP_BACKDROP):
                    show_fallback("")
            elif fallback and published == url and now - last_pub >= FADE_S:
                show_fallback("")    # ours covers it now
            elif done and url and url == published and not win.getProperty(PROP_SLOT):
                done = False     # a skin reload wiped our properties
            elif (not done and now - seen_at >= SETTLE_S and now >= next_try
                  and now - last_pub >= FADE_S
                  and not xbmc.getCondVisibility("Container.Scrolling")):
                try:
                    if not url:
                        clear_backdrop()
                        published = None
                        done = True
                    else:
                        pair = store.get(url) if cached_path(url) else None
                        if pair:
                            publish(pair, "cache", url)
                            published = url
                            done = True
                        else:
                            started = time.monotonic()
                            data = cached_texture(url)
                            if data is not None:
                                pair = pair_from_bytes(data)
                                ms = round((time.monotonic() - started) * 1000)
                                store.put(url, pair)
                                publish(pair, str(ms), url)
                                published = url
                                log(f"{ms} ms {pair[0]} {pair[1]} {url[-60:]}")
                                done = True
                            else:
                                tries += 1
                                next_try = now + RETRY_S
                                done = tries >= RETRIES
                                if done:
                                    clear_backdrop(url)
                                    published = None
                                elif tries == 1:
                                    show_fallback(url)
                except Exception as e:
                    log(f"extract failed for {url[-60:]}: {e}", xbmc.LOGWARNING)
                    clear_backdrop(url)
                    published = None
                    done = True
                if done:
                    last_pub = time.monotonic()

        run_actions(monitor)
        bump_recent(monitor)
        since_save = time.monotonic() - last_save
        if (since_save >= SAVE_EVERY_S
                or (store.dirty and wait != POLL_S and since_save >= IDLE_SAVE_MIN_S)):
            store.save()
            last_save = time.monotonic()
        if monitor.waitForAbort(wait):
            break

    channels.stop()
    store.save()


if __name__ == "__main__":
    main()
