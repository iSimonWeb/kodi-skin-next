# SPDX-License-Identifier: GPL-2.0-only
"""Home's search: Kodi's keyboard, then the results window (1107).

Skin XML can't URL-encode typed text, so we build each row's path here: an
xsp-filtered library path with a "contains" rule, as Home's rows are, so the
items stay Kodi's own. The paths go into Window(Home) properties, which 1107's
rows read. The last few queries are kept in RECENTS_FILE, newest first, for
1107's recents row and the keyboard's suggestion row (plugin info=searches).
The typed text is never logged.
"""
import json
import os
import urllib.parse

import xbmc
import xbmcgui
import xbmcvfs

from resources.lib.recent import rpc

HOME_WINDOW_ID = 10000
RESULTS = "1107"
HEADING = 137           # Kodi's "Search": the keyboard's suggestion row keys on it
PROP_QUERY = "Next.Search.Query"
# What the query pill shows: Kodi labels read [B], [COLOR] or [CR] as markup
# and have no escape for them, so the brackets are dropped there.
PROP_LABEL = "Next.Search.Label"
# Set while our keyboard is up, so its suggestion row offers the recents
# before anything is typed (Variables.xml, NextKbRecents).
PROP_ASKING = "Next.Search.Asking"
RECENTS_DIR = "special://profile/addon_data/script.next.helper/"
RECENTS_FILE = RECENTS_DIR + "searches.json"
RECENTS_KEPT = 6        # keep in step with the recent pills in Custom_1107_Search.xml
# 1107's recents row reads Next.Search.Recent.1 to .RECENTS_KEPT, each a
# query's display label (bracketless, as PROP_LABEL).
PROP_RECENT = "Next.Search.Recent.{}"
ADDON_SEARCH = "addons://search/{}"
# Kodi reads the add-on search's term as the path's last segment, raw (an
# escape stays literal), so these would cut or break it.
ADDON_UNSAFE = str.maketrans("/?#\\", "    ")
YOUTUBE = "plugin.video.youtube"
YOUTUBE_SEARCH = "plugin://plugin.video.youtube/kodion/search/query/?q={}"
# 1107's rows N = 1..7 are group 4N10, list 4N00 and loader 4N01; the page is
# grouplist 2001, the empty state group 4910 and its pill 4900.
ROW_IDS = range(41, 48)
PAGE = 2001
EMPTY_PILL = 4900
EMPTY_STATE = 4910
# The add-on pills' grouplist above the recents row, and its group: a hidden
# group's controls keep reading as visible, so we check the group.
ADDON_ROW = 4810
ADDON_GROUP = 4820
# Rows show while they load, so focus can land on one that then hides, or on
# nothing at all, and a list keeps its place when its path changes. Once the
# loaders and the shown rows (a hidden list never reloads, so reads as
# updating) hold the new items, each row goes back to its first card and
# stranded focus goes to the page, whose first visible row (or the empty
# state's pill) takes it.
LOADING = " | ".join(f"Container({n}01).IsUpdating | [Control.IsVisible({n}10) + Container({n}00).IsUpdating]"
                     for n in ROW_IDS)
STRANDED = " | ".join([f"[Control.HasFocus({n}00) + !Control.IsVisible({n}10)]" for n in ROW_IDS]
                      + [f"[Control.HasFocus({EMPTY_PILL}) + !Control.IsVisible({EMPTY_STATE})]",
                         "String.IsEmpty(System.CurrentControlID)"])
OPEN_WAIT_MS = 200     # for the window to open and its rows to start loading
SETTLE_WAIT_MS = 50
SETTLE_TRIES = 100      # for a slow library
# 1107's rows: the property suffix, the library path, the xsp type and the
# field the query must be contained in. Keep in step with 1107's rows.
ROWS = (
    ("Movies", "videodb://movies/titles/", "movies", "title"),
    ("TVShows", "videodb://tvshows/titles/", "tvshows", "title"),
    ("Episodes", "videodb://tvshows/titles/-1/-1/-1/", "episodes", "title"),
    ("MusicVideos", "videodb://musicvideos/titles/", "musicvideos", "title"),
    ("Artists", "musicdb://artists/", "artists", "artist"),
    ("Albums", "musicdb://albums/", "albums", "album"),
    ("Songs", "musicdb://songs/", "songs", "title"),
)


def row_path(base, kind, field, query):
    rules = {"and": [{"field": field, "operator": "contains", "value": [query]}]}
    xsp = json.dumps({"type": kind, "rules": rules}, separators=(",", ":"))
    return f"{base}?xsp={urllib.parse.quote(xsp, safe='')}"


def label(query):
    """What a pill shows: Kodi labels read [B], [COLOR] or [CR] as markup
    and have no escape for them, so the brackets are dropped."""
    return query.replace("[", "").replace("]", "")


def load_recents():
    """The kept queries, newest first; [] while there are none."""
    try:
        with open(xbmcvfs.translatePath(RECENTS_FILE), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return []
    if not isinstance(data, list):
        return []
    return [q for q in data if isinstance(q, str) and q][:RECENTS_KEPT]


def save_recents(queries):
    """Replaces the file in one step, so a reader finds the old list or the new."""
    xbmcvfs.mkdirs(RECENTS_DIR)
    path = xbmcvfs.translatePath(RECENTS_FILE)
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        json.dump(queries, f)
    os.replace(path + ".tmp", path)


def remember(query):
    """query first, once: an earlier entry differing only in case goes."""
    key = query.casefold()
    queries = [query] + [q for q in load_recents() if q.casefold() != key]
    queries = queries[:RECENTS_KEPT]
    try:
        save_recents(queries)
    except OSError as e:
        xbmc.log(f"script.next.helper: recent searches not saved: {type(e).__name__}",
                 xbmc.LOGWARNING)
    return queries


def publish_recents(win, queries):
    for i in range(RECENTS_KEPT):
        name = PROP_RECENT.format(i + 1)
        if i < len(queries):
            win.setProperty(name, label(queries[i]))
        else:
            win.clearProperty(name)


def run(query=None):
    """Ask for the query, prefilled with the last one when 1107 asks again;
    cancel or an empty entry changes nothing. A recent pill passes its query
    instead. From Home, opens 1107; in it, the new properties reload its rows
    in place."""
    win = xbmcgui.Window(HOME_WINDOW_ID)
    again = xbmc.getCondVisibility(f"Window.IsActive({RESULTS})")
    if query is None:
        prefill = win.getProperty(PROP_QUERY) if again else ""
        win.setProperty(PROP_ASKING, "true")
        try:
            query = xbmcgui.Dialog().input(xbmc.getLocalizedString(HEADING), prefill,
                                           xbmcgui.INPUT_ALPHANUM)
        finally:
            win.clearProperty(PROP_ASKING)
    query = " ".join(query.split())
    if not query:
        return
    publish_recents(win, remember(query))
    paths = [row_path(base, kind, field, query) for _, base, kind, field in ROWS]
    for (name, *_), path in zip(ROWS, paths):
        win.setProperty(f"Next.Search.{name}", path)
    win.setProperty(PROP_LABEL, label(query))
    win.setProperty(PROP_QUERY, query)
    if not again:
        xbmc.executebuiltin(f"ActivateWindow({RESULTS})")
    settle_focus(paths)


def run_recent(index):
    """A recent pill: its query's search, then focus on the first row, as
    the pill now holds another query."""
    queries = load_recents()
    if not (index.isdecimal() and 0 < int(index) <= len(queries)):
        return
    run(queries[int(index) - 1])
    focus_first()


def clear_recents():
    """The recents row's last pill: the list goes, and focus moves up to the
    add-on pills, or to the top of the page."""
    for path in (RECENTS_FILE, RECENTS_FILE + ".tmp"):
        try:
            xbmcvfs.delete(path)
        except OSError:
            pass
    publish_recents(xbmcgui.Window(HOME_WINDOW_ID), [])
    if xbmc.getCondVisibility(f"Control.IsVisible({ADDON_GROUP})"):
        xbmc.executebuiltin(f"SetFocus({ADDON_ROW})")
    else:
        focus_first()


def focus_first():
    """The first row with hits, or the empty state's pill."""
    for n in ROW_IDS:
        if xbmc.getCondVisibility(f"Control.IsVisible({n}10)"):
            xbmc.executebuiltin(f"SetFocus({n}00)")
            return
    xbmc.executebuiltin(f"SetFocus({EMPTY_PILL})")


def search_addons():
    """Kodi's add-on search for the query. Through JSON-RPC, as the
    ActivateWindow builtin would split the query on its commas."""
    query = xbmcgui.Window(HOME_WINDOW_ID).getProperty(PROP_QUERY)
    term = " ".join(query.translate(ADDON_UNSAFE).split())
    if term:
        _open("addonbrowser", ADDON_SEARCH.format(term))


def search_youtube():
    """YouTube's search for the query, in the videos window."""
    query = xbmcgui.Window(HOME_WINDOW_ID).getProperty(PROP_QUERY)
    if query and xbmc.getCondVisibility(f"System.HasAddon({YOUTUBE})"):
        path = YOUTUBE_SEARCH.format(urllib.parse.quote(query, safe=""))
        _open("videos", path)


def _open(window, path):
    try:
        rpc("GUI.ActivateWindow", {"window": window, "parameters": [path, "return"]})
    except Exception as e:     # its message could carry the query
        xbmc.log(f"script.next.helper: search window failed: {type(e).__name__}",
                 xbmc.LOGERROR)


def _rows_current(paths):
    """Every visible row holds the new query's items: its first card's path
    carries the row's xsp (Kodi lowers the escapes' case)."""
    for n, path in zip(ROW_IDS, paths):
        if not xbmc.getCondVisibility(f"Control.IsVisible({n}10)"):
            continue
        first = xbmc.getInfoLabel(f"Container({n}00).ListItemAbsolute(0).FolderPath")
        xsp = path.partition("?")[2]
        if urllib.parse.unquote(xsp) not in urllib.parse.unquote(first):
            return False
    return True


def settle_focus(paths):
    active = f"Window.IsActive({RESULTS})"
    xbmc.sleep(OPEN_WAIT_MS)
    for _ in range(SETTLE_TRIES):
        if not xbmc.getCondVisibility(active):
            return
        if not xbmc.getCondVisibility(LOADING) and _rows_current(paths):
            break
        xbmc.sleep(SETTLE_WAIT_MS)
    for n in ROW_IDS:
        current = xbmc.getInfoLabel(f"Container({n}00).CurrentItem")
        if current.isdigit() and int(current) > 1:
            xbmc.executebuiltin(f"Control.Move({n}00,{1 - int(current)})")
    if xbmc.getCondVisibility(f"{active} + [{STRANDED}]"):
        xbmc.executebuiltin(f"SetFocus({PAGE})")
