# SPDX-License-Identifier: GPL-2.0-only
"""Home's search: Kodi's keyboard, then the results window (1107).

Skin XML can't URL-encode typed text, so we build each row's path here: an
xsp-filtered library path with a "contains" rule, as Home's rows are, so the
items stay Kodi's own. The paths go into Window(Home) properties, which 1107's
rows read. The typed text is never logged or kept beyond those properties.
"""
import json
import urllib.parse

import xbmc
import xbmcgui

HOME_WINDOW_ID = 10000
RESULTS = "1107"
HEADING = 137           # Kodi's "Search": the keyboard's suggestion row keys on it
PROP_QUERY = "Next.Search.Query"
# What the query pill shows: Kodi labels read [B], [COLOR] or [CR] as markup
# and have no escape for them, so the brackets are dropped there.
PROP_LABEL = "Next.Search.Label"
# 1107's rows N = 1..7 are group 4N10, list 4N00 and loader 4N01; the page is
# grouplist 2001, the empty state group 4910 and its pill 4900.
ROW_IDS = range(41, 48)
PAGE = 2001
EMPTY_PILL = 4900
EMPTY_STATE = 4910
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


def run():
    """Ask for the query, prefilled with the last one when 1107 asks again;
    cancel or an empty entry changes nothing. From Home, opens 1107; in it,
    the new properties reload its rows in place."""
    win = xbmcgui.Window(HOME_WINDOW_ID)
    again = xbmc.getCondVisibility(f"Window.IsActive({RESULTS})")
    prefill = win.getProperty(PROP_QUERY) if again else ""
    text = xbmcgui.Dialog().input(xbmc.getLocalizedString(HEADING), prefill,
                                  xbmcgui.INPUT_ALPHANUM)
    query = " ".join(text.split())
    if not query:
        return
    paths = [row_path(base, kind, field, query) for _, base, kind, field in ROWS]
    for (name, *_), path in zip(ROWS, paths):
        win.setProperty(f"Next.Search.{name}", path)
    win.setProperty(PROP_LABEL, query.replace("[", "").replace("]", ""))
    win.setProperty(PROP_QUERY, query)
    if not again:
        xbmc.executebuiltin(f"ActivateWindow({RESULTS})")
    settle_focus(paths)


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
