# SPDX-License-Identifier: GPL-2.0-only
"""The continue-watching feed: in-progress movies and episodes in one list,
the most recently played first."""
from concurrent.futures import ThreadPoolExecutor

import xbmc

from resources.lib.recent import EPISODE_PROPS, FEED_LIMIT, MOVIE_PROPS, rpc


IN_PROGRESS = {"field": "inprogress", "operator": "true", "value": ""}
BY_LASTPLAYED = {"method": "lastplayed", "order": "descending"}


def _source(method, props, key):
    """One library's in-progress items, or [] when its call fails."""
    try:
        return rpc(method, {"properties": props + ["lastplayed"],
                            "filter": IN_PROGRESS, "sort": BY_LASTPLAYED,
                            "limits": {"end": FEED_LIMIT}}).get(key, [])
    except Exception as e:
        xbmc.log(f"script.next.helper: {e}", xbmc.LOGWARNING)
        return []


def fetch():
    """Up to FEED_LIMIT ("movie" | "episode", item) pairs, newest played first."""
    # In parallel: on a remote MySQL library each call is a round trip.
    with ThreadPoolExecutor(max_workers=2) as pool:
        movies = pool.submit(_source, "VideoLibrary.GetMovies", MOVIE_PROPS, "movies")
        episodes = pool.submit(_source, "VideoLibrary.GetEpisodes", EPISODE_PROPS, "episodes")
        movies, episodes = movies.result(), episodes.result()
    items = [("movie", m) for m in movies] + [("episode", e) for e in episodes]
    # lastplayed is "YYYY-MM-DD HH:MM:SS", so the strings sort as dates.
    items.sort(key=lambda kv: kv[1].get("lastplayed", ""), reverse=True)
    return items[:FEED_LIMIT]
