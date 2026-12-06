# SPDX-License-Identifier: GPL-2.0-only
"""The Favourites panel's details (skin MyFavourites.xml).

Kodi's favourite items are bare: a label, art and a favourites:// path that
carries the favourite's action, such as PlayMedia("smb://...mkv") or
ActivateWindow(10025,"videodb://tvshows/titles/1/",return). We decode the
focused one's action, look its target up over JSON-RPC, and publish what the
panel shows by its type: a heading, up to META_MAX meta tokens and a plot.
Lookups run on a worker thread, off the service's loop, and read only the
library, never the file's own share. The path the details belong to goes out
last, and the skin shows them only while it matches the focused item's, so a
stale value never shows."""
import re
import threading
import urllib.parse

import xbmc

from resources.lib.recent import rpc

ACTIVE = "Window.IsActive(favouritesbrowser)"
# The window's views (Includes_NextLibraryViews.xml), whose focused item we
# read. Under a dialog, such as the context menu, infolabels answer for the
# dialog, so the details stand as they are until it closes.
VIEWS = (5100, 5200)
COVERED = "System.HasActiveModalDialog"
PREFIX = "favourites://"
PROP_PATH = "Next.Fav.Path"
PROP_HEADING = "Next.Fav.Heading"
PROP_PLOT = "Next.Fav.Plot"
PROP_META = "Next.Fav.Meta"     # Meta1 .. Meta<META_MAX>
META_MAX = 4

S_OPENS = 31928          # "Opens %s"
S_SEASONS = (31930, 31929)   # "1 season", "%s seasons"
S_EPISODES = (31932, 31931)  # "1 episode", "%s episodes"

MOVIE_PROPS = ["title", "year", "runtime", "genre", "rating", "plot"]
EPISODE_PROPS = ["title", "plot", "showtitle", "season", "episode"]
MUSIC_PROPS = ["title", "artist", "year", "genre"]
ADDON_PROPS = ["name", "summary", "description"]

# Windows a favourite may open, by the names ActivateWindow takes. Kodi's
# string for each of these ids is the window's name.
WINDOW_IDS = {
    "home": 10000, "programs": 10001, "pictures": 10002, "filemanager": 10003,
    "settings": 10004, "systeminfo": 10007, "systemsettings": 10016,
    "servicesettings": 10018, "pvrsettings": 10021, "gamesettings": 10022,
    "videos": 10025, "playersettings": 10030, "mediasettings": 10031,
    "profiles": 10034, "skinsettings": 10035, "addonbrowser": 10040,
    "eventlog": 10050, "favouritesbrowser": 10060, "music": 10502,
    "tvchannels": 10700, "tvrecordings": 10701, "tvguide": 10702,
    "tvtimers": 10703, "tvsearch": 10704, "radiochannels": 10705,
    "radiorecordings": 10706, "radioguide": 10707, "radiotimers": 10708,
    "radiosearch": 10709, "tvtimerrules": 10710, "radiotimerrules": 10711,
    "weather": 12600,
}
WINDOW_NAMED = set(WINDOW_IDS.values())
# Windows that open on a path: with one we can't place, the favourite is a
# folder or source we know nothing of, and shows title and art only.
MEDIA_WINDOWS = {10001, 10002, 10003, 10025, 10040, 10502}

# A show or album itself: a season's or a filtered node's path doesn't match,
# and shows title and art only.
TVSHOW = re.compile(r"videodb://tvshows/titles/(\d+)/")
MOVIE = re.compile(r"videodb://movies/titles/(\d+)")
ALBUM = re.compile(r"musicdb://albums/(\d+)/")
ADDON_IN_PATH = re.compile(r"addons/([^/]+)/")


def action(path):
    """A favourite's path as its builtin's name, lowercased, and arguments,
    unquoted; None for a path that holds no builtin."""
    body = urllib.parse.unquote(path[len(PREFIX):])
    if body.endswith("/"):
        body = body[:-1]
    m = re.fullmatch(r"\s*(\w+)\((.*)\)\s*", body, re.S)
    if not m:
        return None
    args, cur, quoted = [], "", False
    for ch in m[2]:
        if ch == '"':
            quoted = not quoted
        elif ch == "," and not quoted:
            args.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip() or args:
        args.append(cur.strip())
    return m[1].lower(), args


def _count(n, strings):
    one, many = strings
    return xbmc.getLocalizedString(one) if n == 1 else \
        xbmc.getLocalizedString(many).replace("%s", str(n))


def _runtime(seconds):
    """Hours and minutes, or minutes alone under an hour, as the library's
    panel shows them (NextInfoRuntime)."""
    mins = int(seconds) // 60
    if mins <= 0:
        return ""
    return f"{mins // 60} h {mins % 60} m" if mins >= 60 else f"{mins} m"


def _genre(d):
    return (d.get("genre") or [""])[0]


def _year(d):
    return str(d["year"]) if d.get("year", 0) > 0 else ""


def _movie(d):
    rating = f"{d['rating']:.1f}/10" if d.get("rating") else ""
    return {"meta": [_year(d), _runtime(d.get("runtime", 0)), _genre(d), rating],
            "plot": d.get("plot", "")}


def _episode(d):
    se = ""
    if d.get("season", -1) >= 0 and d.get("episode", -1) >= 0:
        se = f"S{d['season']} E{d['episode']}"
    return {"heading": d.get("showtitle", ""), "meta": [se],
            "plot": d.get("plot", "")}


def _music(d):
    return {"heading": " / ".join(d.get("artist", [])), "meta": [_year(d), _genre(d)],
            "plot": d.get("description", "")}


def _tvshow(dbid):
    d = rpc("VideoLibrary.GetTVShowDetails",
            {"tvshowid": dbid, "properties": ["year", "genre", "plot", "season", "episode"]}
            )["tvshowdetails"]
    years = _year(d)
    last = rpc("VideoLibrary.GetEpisodes",
               {"tvshowid": dbid, "properties": ["firstaired"], "limits": {"end": 1},
                "sort": {"method": "year", "order": "descending"}}).get("episodes", [])
    end = (last[0].get("firstaired") or "")[:4] if last else ""
    if years and end.isdigit() and int(end) > int(years):
        years = f"{years}–{end}"
    seasons = _count(d["season"], S_SEASONS) if d.get("season") else ""
    episodes = _count(d["episode"], S_EPISODES) if d.get("episode") else ""
    return {"meta": [years, seasons, episodes, _genre(d)], "plot": d.get("plot", "")}


def _album(dbid):
    d = rpc("AudioLibrary.GetAlbumDetails",
            {"albumid": dbid, "properties": [*MUSIC_PROPS, "description"]})["albumdetails"]
    return _music(d)


def _addon(addon_id):
    try:
        d = rpc("Addons.GetAddonDetails",
                {"addonid": addon_id, "properties": ADDON_PROPS})["addon"]
    except RuntimeError as e:   # uninstalled since: an expected miss
        xbmc.log(f"script.next.helper: favourite add-on: {e}", xbmc.LOGDEBUG)
        return {}
    return {"heading": d.get("summary", ""), "plot": d.get("description", "")}


def _plugin(path):
    return _addon(urllib.parse.urlparse(path).netloc)


def _by_file(method, key, props, target):
    """The library item whose file is target, or None. Filtered by its file
    name in the database, so a share that is slow or away is never touched."""
    name = re.split(r"[/\\]", target)[-1]
    items = rpc(method, {"properties": ["file", *props],
                         "filter": {"field": "filename", "operator": "is", "value": name}}
                ).get(key, [])
    return next((d for d in items if d.get("file") == target), None)


def _media(target):
    """What PlayMedia plays: a library movie, episode or song by its file."""
    if target.startswith("plugin://"):
        return _plugin(target)
    m = MOVIE.match(target)
    if m:
        return _movie(rpc("VideoLibrary.GetMovieDetails",
                          {"movieid": int(m[1]), "properties": MOVIE_PROPS})["moviedetails"])
    d = _by_file("VideoLibrary.GetMovies", "movies", MOVIE_PROPS, target)
    if d:
        return _movie(d)
    d = _by_file("VideoLibrary.GetEpisodes", "episodes", EPISODE_PROPS, target)
    if d:
        return _episode(d)
    d = _by_file("AudioLibrary.GetSongs", "songs", MUSIC_PROPS, target)
    return _music(d) if d else {}


def _window(win, target):
    """What ActivateWindow opens: a show, album, movie or add-on on its
    path, else, for a window that isn't a place for media, its name."""
    if target.startswith("plugin://"):
        return _plugin(target)
    for pattern, lookup in ((TVSHOW, _tvshow), (ALBUM, _album)):
        m = pattern.fullmatch(target)
        if m:
            return lookup(int(m[1]))
    if MOVIE.match(target):
        return _media(target)
    win = win.lower()
    wid = int(win) if win.isdigit() else WINDOW_IDS.get(win)
    if wid not in WINDOW_NAMED or (target and wid in MEDIA_WINDOWS):
        return {}
    name = xbmc.getLocalizedString(wid)
    return {"heading": xbmc.getLocalizedString(S_OPENS).replace("%s", name)} if name else {}


def resolve(path):
    """The details a favourite's path leads to; {} when we can't place it."""
    parsed = action(path)
    if not parsed or not parsed[1]:
        return {}
    name, args = parsed
    if name == "playmedia":
        return _media(args[0])
    if name == "activatewindow":
        return _window(args[0], args[1] if len(args) > 1 else "")
    if name == "runplugin":
        return _plugin(args[0])
    if name in ("runaddon", "runscript"):
        arg = args[0].replace("\\", "/")
        m = ADDON_IN_PATH.search(arg)
        if m:
            return _addon(m[1])
        if "/" in arg:   # a bare script outside any add-on: nothing to look up
            return {}
        return _addon(arg)
    return {}


def focused_path():
    for view in VIEWS:
        if xbmc.getCondVisibility(f"Control.IsVisible({view})"):
            return xbmc.getInfoLabel(f"Container({view}).ListItem.FolderPath")
    return ""


class FavouriteDetails:
    """Call tick() from the service loop. Details are looked up once per
    favourite path while the window stays open, one lookup at a time on a
    worker thread, and dropped on leaving it, so an edited favourite or
    library is read afresh next time. A lookup that ends after focus has
    moved on is cached but not shown."""

    def __init__(self):
        self.path = None
        self.shown = False
        self.cache = {}
        self.generation = 0     # bumped on leaving, so a late lookup is dropped
        self.worker = None
        self.lock = threading.Lock()

    def clear(self, win):
        for prop in (PROP_PATH, PROP_HEADING, PROP_PLOT,
                     *(f"{PROP_META}{i}" for i in range(1, META_MAX + 1))):
            win.clearProperty(prop)
        self.shown = False

    def lookup(self, path, generation):
        try:
            details = resolve(path)
        except Exception as e:
            xbmc.log(f"script.next.helper: favourite details: {e}", xbmc.LOGWARNING)
            details = {}
        with self.lock:
            if generation == self.generation:
                self.cache[path] = details

    def publish(self, win, details):
        win.setProperty(PROP_HEADING, details.get("heading", ""))
        win.setProperty(PROP_PLOT, details.get("plot", ""))
        meta = [m for m in details.get("meta", []) if m][:META_MAX]
        for i, token in enumerate(meta, 1):
            win.setProperty(f"{PROP_META}{i}", token)
        win.setProperty(PROP_PATH, self.path)
        self.shown = True

    def tick(self, win):
        if not xbmc.getCondVisibility(ACTIVE):
            if self.path is not None:
                self.clear(win)
                self.path = None
                with self.lock:
                    self.cache = {}
                    self.generation += 1
            return
        if xbmc.getCondVisibility(COVERED):
            return
        path = focused_path()
        if path != self.path:
            self.clear(win)
            self.path = path
        elif self.shown and not win.getProperty(PROP_PATH):
            self.shown = False      # a skin reload wiped what we set
        if self.shown or not path.startswith(PREFIX):
            return
        with self.lock:
            details = self.cache.get(path)
            generation = self.generation
        if details is not None:
            if details:
                self.publish(win, details)
            else:
                self.shown = True   # nothing to show; don't look again
            return
        if self.worker is None or not self.worker.is_alive():
            self.worker = threading.Thread(target=self.lookup, args=(path, generation),
                                           daemon=True)
            self.worker.start()
