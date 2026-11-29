# SPDX-License-Identifier: GPL-2.0-only
"""The mixed recently-added feed: movies, episodes and albums in one list,
newest first. Episodes of one show added in a row collapse into one item."""
import json
from concurrent.futures import ThreadPoolExecutor

import xbmc

MOVIES_FETCH = 15
EPISODES_FETCH = 100  # a season pack would otherwise fill the row on its own
ALBUMS_FETCH = 15
FEED_LIMIT = 15

MOVIE_PROPS = ["title", "year", "dateadded", "art", "file", "playcount",
               "resume", "plot", "rating", "runtime"]
EPISODE_PROPS = ["title", "showtitle", "season", "episode", "tvshowid",
                 "dateadded", "art", "file", "playcount", "resume", "plot",
                 "runtime", "firstaired"]
ALBUM_PROPS = ["title", "artist", "artistid", "year", "dateadded", "art"]


def rpc(method, params):
    reply = json.loads(xbmc.executeJSONRPC(json.dumps(
        {"jsonrpc": "2.0", "id": 1, "method": method, "params": params})))
    if "error" in reply:
        raise RuntimeError(f"{method}: {reply['error']}")
    return reply["result"]


def _source(method, props, limit, key):
    """One library's items, or [] when its call fails, so the others still show."""
    try:
        return rpc(method, {"properties": props, "limits": {"end": limit}}).get(key, [])
    except Exception as e:
        xbmc.log(f"script.next.helper: {e}", xbmc.LOGWARNING)
        return []


def fetch():
    """Newest movies, episodes and albums, each tagged with its kind."""
    # In parallel: on a remote MySQL library each call is a round trip.
    with ThreadPoolExecutor(max_workers=3) as pool:
        movies = pool.submit(_source, "VideoLibrary.GetRecentlyAddedMovies",
                             MOVIE_PROPS, MOVIES_FETCH, "movies")
        episodes = pool.submit(_source, "VideoLibrary.GetRecentlyAddedEpisodes",
                               EPISODE_PROPS, EPISODES_FETCH, "episodes")
        albums = pool.submit(_source, "AudioLibrary.GetRecentlyAddedAlbums",
                             ALBUM_PROPS, ALBUMS_FETCH, "albums")
        movies, episodes, albums = movies.result(), episodes.result(), albums.result()
    items = ([("movie", m) for m in movies]
             + [("episode", e) for e in episodes]
             + [("album", a) for a in albums])
    # dateadded is "YYYY-MM-DD HH:MM:SS", so the strings sort as dates.
    items.sort(key=lambda kv: kv[1].get("dateadded", ""), reverse=True)
    return items


def group(items):
    """Collapse runs of episodes from one show into ("show", [episodes])."""
    out = []
    for kind, item in items:
        if kind == "episode" and out and out[-1][0] in ("episode", "show") \
                and _show_id(out[-1]) == item["tvshowid"]:
            prev_kind, prev = out[-1]
            out[-1] = ("show", (prev if prev_kind == "show" else [prev]) + [item])
        else:
            out.append((kind, item))
    return out[:FEED_LIMIT]


def _show_id(entry):
    kind, item = entry
    return item[0]["tvshowid"] if kind == "show" else item["tvshowid"]


def artist_fanart(artistid):
    try:
        art = rpc("AudioLibrary.GetArtistDetails",
                  {"artistid": artistid, "properties": ["art"]})["artistdetails"]["art"]
        return art.get("fanart", "")
    except Exception:
        return ""


def episode_art(art):
    """The show's poster and fanart, the episode's own still as thumb."""
    out = {k: v for k, v in art.items() if k.startswith(("tvshow.", "season."))}
    out["poster"] = art.get("tvshow.poster") or art.get("season.poster", "")
    out["fanart"] = art.get("tvshow.fanart", "")
    out["thumb"] = art.get("thumb", "")
    for key in ("clearlogo", "landscape", "banner"):
        if f"tvshow.{key}" in art:
            out[key] = art[f"tvshow.{key}"]
    return out


def album_art(album):
    art = dict(album.get("art", {}))
    if not art.get("fanart"):
        fanart = art.get("artist.fanart")
        if not fanart and album.get("artistid"):
            fanart = artist_fanart(album["artistid"][0])
        if fanart:
            art["fanart"] = fanart
    return art
