# SPDX-License-Identifier: GPL-2.0-only
"""Home's Live TV and Radio rows: PVR's channels, plus the playable items at
the root of the add-ons picked on the skin settings page.

Kodi's channel windows read PVR alone, so a video add-on of live streams or a
music add-on of stations reaches Home only through us. Listing another plugin
runs that plugin, which can take seconds, or wait on a dialog of its own, so
the feed never does it: the service's Refresher lists one picked add-on at a
time on a thread of its own, keeps the result in CACHE_FILE for CACHE_TTL_S,
and bumps Next.Channels.Stamp so the rows reload. The feed reads that file and
asks PVR, which runs no plugin.

The picks are skin strings, add-on ids separated by spaces, written by
choose(); its .Label twin holds their names for the settings row.
"""
import json
import os
import re
import threading
import time

import xbmc
import xbmcgui
import xbmcvfs

from resources.lib import reads
from resources.lib.recent import FEED_LIMIT, rpc

ADDON_ID = "script.next.helper"
HOME_WINDOW_ID = 10000
PROP_STAMP = "Next.Channels.Stamp"

# kind: the skin string of its picks, the add-on content it picks from, and
# PVR's group of all its channels.
KINDS = {
    "tv": {"picks": "Next.LiveSources", "content": "video", "pvr": "alltv"},
    "radio": {"picks": "Next.RadioSources", "content": "audio", "pvr": "allradio"},
}
ADDON_ID_RE = re.compile(r"^[A-Za-z0-9._-]+$")

CACHE_DIR = "special://profile/addon_data/script.next.helper/"
CACHE_FILE = CACHE_DIR + "channels.json"
CACHE_VERSION = 1
CACHE_TTL_S = 3600      # a picked add-on's listing is refreshed after this long
RETRY_S = 300           # after a failed listing, before the next try
SLOW_S = 60             # a listing running this long gets a warning, once
TICK_S = 1.0            # least gap between the Refresher's looks
STOP_WAIT_S = 2.0       # how long shutdown waits for a listing to return
READ_RETRY_S = 0.05     # before the second read of a cache being replaced
# A listing waits while these hold, so an add-on's own progress dialog never
# pops up over playback or another dialog.
BUSY = "Player.HasMedia | System.HasActiveModalDialog"
PVR_POLL_S = 10.0       # between looks at whether PVR has started

# Our strings.po.
S_HEADING = {"tv": 32030, "radio": 32031}
S_NONE_INSTALLED = {"tv": 32032, "radio": 32033}


def log(msg, level=xbmc.LOGDEBUG):
    xbmc.log(f"script.next.helper: {msg}", level)


def picked(kind):
    """The add-on ids picked for kind, in their stored order."""
    value = reads.label(f"Skin.String({KINDS[kind]['picks']})")
    return [a for a in value.split() if ADDON_ID_RE.match(a)]


def installed(kind):
    """Enabled plugin add-ons of kind's content, by name: [{addonid, name,
    summary, thumbnail}]."""
    result = rpc("Addons.GetAddons", {
        "type": "xbmc.python.pluginsource", "content": KINDS[kind]["content"],
        "enabled": True, "properties": ["name", "summary", "thumbnail"]})
    addons = [a for a in result.get("addons", []) if a["addonid"] != ADDON_ID]
    return sorted(addons, key=lambda a: (a.get("name") or a["addonid"]).lower())


def _quoted(value):
    """A builtin parameter that keeps its commas, quotes and backslashes."""
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _store(kind, ids, names):
    name = KINDS[kind]["picks"]
    if ids:
        xbmc.executebuiltin(f"Skin.SetString({name},{' '.join(ids)})")
        xbmc.executebuiltin(f"Skin.SetString({name}.Label,{_quoted(', '.join(names))})")
    else:
        xbmc.executebuiltin(f"Skin.Reset({name})")
        xbmc.executebuiltin(f"Skin.Reset({name}.Label)")


def choose(kind):
    """The settings row's multi-select of installed add-ons of kind. Cancel
    changes nothing; picks of add-ons no longer installed are dropped on OK."""
    import xbmcaddon
    if kind not in KINDS:
        log(f"bad channel kind {kind!r}", xbmc.LOGWARNING)
        return
    addon = xbmcaddon.Addon()
    heading = addon.getLocalizedString(S_HEADING[kind])
    options = installed(kind)
    if not options:
        xbmcgui.Dialog().ok(heading, addon.getLocalizedString(S_NONE_INSTALLED[kind]))
        return
    chosen = picked(kind)
    items = []
    for a in options:
        li = xbmcgui.ListItem(a.get("name") or a["addonid"], a.get("summary") or a["addonid"],
                              offscreen=True)
        li.setArt({"icon": a.get("thumbnail", ""), "thumb": a.get("thumbnail", "")})
        items.append(li)
    preselect = [i for i, a in enumerate(options) if a["addonid"] in chosen]
    result = xbmcgui.Dialog().multiselect(heading, items, preselect=preselect,
                                          useDetails=True)
    if result is None:
        return
    result = sorted(result)
    _store(kind, [options[i]["addonid"] for i in result],
           [options[i].get("name") or options[i]["addonid"] for i in result])


def list_addon(addon_id):
    """The first FEED_LIMIT playable items at the root of an add-on:
    [{label, file, art}]. Runs the add-on, so only the Refresher's thread
    calls it."""
    result = rpc("Files.GetDirectory", {
        "directory": f"plugin://{addon_id}/", "media": "files",
        "properties": ["title", "art", "thumbnail", "customproperties"]})
    items = []
    for f in result.get("files") or []:
        props = {k.lower(): str(v).lower() for k, v in (f.get("customproperties") or {}).items()}
        if f.get("filetype") != "file" or props.get("isplayable") != "true":
            continue
        art = {k: v for k, v in (f.get("art") or {}).items() if k in ("thumb", "icon", "fanart")}
        if not art.get("thumb") and f.get("thumbnail"):
            art["thumb"] = f["thumbnail"]
        items.append({"label": f.get("label") or f.get("title", ""), "file": f["file"], "art": art})
        if len(items) >= FEED_LIMIT:
            break
    return items


def _read(path):
    """The cache's sources in the file at path, or None when it can't be read."""
    try:
        if not xbmcvfs.exists(path):
            return None
        f = xbmcvfs.File(path)
        try:
            text = f.read()
        finally:
            f.close()
        if not text:
            return None
        data = json.loads(text)
        if not isinstance(data, dict) or data.get("version") != CACHE_VERSION:
            return {}
        sources = data.get("sources")
        if not isinstance(sources, dict):
            return {}
        return {k: v for k, v in sources.items()
                if isinstance(v, dict) and isinstance(v.get("items"), list)}
    except Exception as e:
        log(f"channel cache read failed: {e}")
        return None


def read_cache():
    """{addon_id: {name, fetched, items}}, or {} when there's no usable file.
    A read that lands while write_cache replaces the file tries the tmp the
    write came from, then the file once more."""
    for i, path in enumerate((CACHE_FILE, CACHE_FILE + ".tmp", CACHE_FILE)):
        if i == 2:
            time.sleep(READ_RETRY_S)
        sources = _read(path)
        if sources is not None:
            return sources
    return {}


def write_cache(sources):
    """Replaces the file in one step (os.replace, MoveFileEx on Windows), so a
    reader finds the old file or the new one; a reader holding the file open
    can make the replace fail, so it is tried once more."""
    xbmcvfs.mkdirs(CACHE_DIR)
    tmp = CACHE_FILE + ".tmp"
    f = xbmcvfs.File(tmp, "w")
    try:
        ok = f.write(json.dumps({"version": CACHE_VERSION, "sources": sources}))
    finally:
        f.close()
    if not ok:
        xbmcvfs.delete(tmp)
        log("channel cache write failed", xbmc.LOGWARNING)
        return
    src, dst = xbmcvfs.translatePath(tmp), xbmcvfs.translatePath(CACHE_FILE)
    try:
        os.replace(src, dst)
    except OSError:
        time.sleep(READ_RETRY_S)
        try:
            os.replace(src, dst)
        except OSError as e:
            log(f"channel cache replace failed: {e}", xbmc.LOGWARNING)


def pvr_channels(kind):
    """PVR's visible channels of kind in channel order, or [] without PVR."""
    try:
        result = rpc("PVR.GetChannels", {"channelgroupid": KINDS[kind]["pvr"],
                                         "properties": ["icon", "hidden"],
                                         "limits": {"end": FEED_LIMIT}})
    except Exception as e:
        log(f"no PVR channels: {e}")
        return []
    return [c for c in result.get("channels") or [] if not c.get("hidden")]


def share(groups, limit=FEED_LIMIT):
    """Up to limit items, taken from the groups in turn so each source shows,
    and returned group by group so each keeps its own order."""
    counts = [0] * len(groups)
    total = 0
    while total < limit:
        before = total
        for i, group in enumerate(groups):
            if counts[i] < len(group) and total < limit:
                counts[i] += 1
                total += 1
        if total == before:
            break
    return [item for group, n in zip(groups, counts) for item in group[:n]]


def addon_groups(kind):
    """Each picked add-on's cached entries, ("addon", item, add-on name), one
    list per add-on with a listing in the cache, in pick order."""
    groups = []
    cache = read_cache()
    for addon_id in picked(kind):
        source = cache.get(addon_id)
        if source:
            name = source.get("name") or addon_id
            groups.append([("addon", item, name) for item in source["items"]
                           if isinstance(item, dict) and item.get("file")])
    return groups


def addon_entries(kind):
    """The channels window's add-on group: every cached item, add-on by add-on."""
    return [entry for group in addon_groups(kind) for entry in group]


def row(kind):
    """The row's entries: ("pvr", channel) or ("addon", item, add-on name), PVR
    first, then each picked add-on with a listing in the cache."""
    return share([[("pvr", c) for c in pvr_channels(kind)], *addon_groups(kind)])


class Refresher:
    """The service's side: keeps the cache current for the picked add-ons and
    tells the rows to reload. A listing runs on one worker thread at a time and
    the service's loop never waits on it: a plugin that hangs holds only that
    thread, and nothing else is listed until it returns. None starts while
    something plays or a dialog is open (BUSY)."""

    def __init__(self):
        self.sources = read_cache()
        self.lock = threading.Lock()
        self.result = None         # (addon_id, items or None), set by the worker
        self.worker = None         # (addon_id, monotonic start) while one runs
        self.thread = None
        self.aborted = False
        self.warned = False
        self.failed = {}           # addon_id: monotonic time of its last failure
        self.seen_picks = None
        self.pvr_up = False
        self.next_pvr = 0.0
        self.next_tick = 0.0

    def bump(self, why):
        xbmcgui.Window(HOME_WINDOW_ID).setProperty(PROP_STAMP, str(int(time.time() * 1000)))
        log(f"channel rows reload: {why}")

    def tick(self):
        now = time.monotonic()
        if now < self.next_tick:
            return
        self.next_tick = now + TICK_S
        self._collect(now)
        picks = {kind: picked(kind) for kind in KINDS}
        wanted = {a for ids in picks.values() for a in ids}
        if picks != self.seen_picks:
            gone = [a for a in self.sources if a not in wanted]
            for a in gone:
                del self.sources[a]
            if gone:
                self._save()
            if self.seen_picks is not None:
                self.bump("sources changed")
            self.seen_picks = picks
        if now >= self.next_pvr:
            self.next_pvr = now + PVR_POLL_S
            self._check_pvr()
        if self.worker is None and not self.aborted:
            due = self._due(wanted, now)
            if due and not xbmc.getCondVisibility(BUSY):
                self._start(due, now)
        elif not self.warned and now - self.worker[1] >= SLOW_S:
            self.warned = True
            log(f"listing {self.worker[0]} has run {SLOW_S} s; no other add-on is "
                "listed until it returns", xbmc.LOGWARNING)

    def _due(self, wanted, now):
        for addon_id in sorted(wanted):
            failed = self.failed.get(addon_id)
            if failed is not None and now - failed < RETRY_S:
                continue
            source = self.sources.get(addon_id)
            if source is None or not 0 <= time.time() - source.get("fetched", 0) < CACHE_TTL_S:
                return addon_id
        return None

    def _start(self, addon_id, now):
        self.worker = (addon_id, now)
        self.warned = False
        self.thread = threading.Thread(target=self._work, args=(addon_id,), daemon=True,
                                       name=f"next-channels-{addon_id}")
        self.thread.start()

    def stop(self, timeout=STOP_WAIT_S):
        """At shutdown: start no more listings, and give one under way a moment
        to return. Kodi stops the listed add-on too, which releases it."""
        self.aborted = True
        if self.thread is not None and self.thread.is_alive():
            self.thread.join(timeout)
            if self.thread.is_alive():
                log(f"listing {self.worker[0] if self.worker else '?'} still running at stop",
                    xbmc.LOGWARNING)

    def _work(self, addon_id):
        started = time.monotonic()
        result = (addon_id, None)
        try:
            details = rpc("Addons.GetAddonDetails", {"addonid": addon_id,
                                                      "properties": ["name", "enabled"]})["addon"]
            if not details.get("enabled"):
                raise RuntimeError("disabled")
            items = list_addon(addon_id)
            result = (addon_id, {"name": details.get("name") or addon_id,
                                 "fetched": time.time(), "items": items})
            log(f"listed {addon_id}: {len(items)} playable items, "
                f"{round((time.monotonic() - started) * 1000)} ms", xbmc.LOGINFO)
        except Exception as e:
            log(f"listing {addon_id} failed: {e}", xbmc.LOGWARNING)
        finally:
            # Set whatever happened, so the service never waits on a dead worker.
            with self.lock:
                self.result = result

    def _collect(self, now):
        with self.lock:
            result, self.result = self.result, None
        if result is None:
            return
        self.worker = None
        addon_id, source = result
        if source is None:
            self.failed[addon_id] = now
            return
        self.failed.pop(addon_id, None)
        if self.seen_picks is not None and not any(addon_id in ids for ids in self.seen_picks.values()):
            return   # unpicked while it was listed
        old = self.sources.get(addon_id)
        self.sources[addon_id] = source
        self._save()
        if old is None or old.get("items") != source["items"] or old.get("name") != source["name"]:
            self.bump(f"{addon_id} listed")

    def _check_pvr(self):
        try:
            up = bool(rpc("PVR.GetProperties", {"properties": ["available"]}).get("available"))
        except Exception:
            up = False
        if up and not self.pvr_up:
            self.bump("PVR started")
        self.pvr_up = up

    def _save(self):
        try:
            write_cache(self.sources)
        except Exception as e:
            log(f"channel cache save failed: {e}", xbmc.LOGWARNING)
