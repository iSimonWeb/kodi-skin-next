# SPDX-License-Identifier: GPL-2.0-only
"""The continue-watching feed: in-progress movies and episodes, and the next
episode of each series being watched, in one list, the most recently played
first."""
from concurrent.futures import ThreadPoolExecutor

import xbmc

from resources.lib.recent import EPISODE_PROPS, FEED_LIMIT, MOVIE_PROPS, rpc


IN_PROGRESS = {"field": "inprogress", "operator": "true", "value": ""}
BY_LASTPLAYED = {"method": "lastplayed", "order": "descending"}
# What next_episode reads of a show's episodes.
NEXT_PROPS = ["season", "episode", "playcount", "lastplayed", "resume"]
SHOW_WORKERS = 4


def _source(method, props, key):
    """One library's in-progress items, or [] when its call fails."""
    try:
        return rpc(method, {"properties": props + ["lastplayed"],
                            "filter": IN_PROGRESS, "sort": BY_LASTPLAYED,
                            "limits": {"end": FEED_LIMIT}}).get(key, [])
    except Exception as e:
        xbmc.log(f"script.next.helper: {e}", xbmc.LOGWARNING)
        return []


def next_episode(episodes):
    """Which of a show's episodes comes next: the first unwatched one from the
    last played on, or with none after it, the first skipped before it. None
    when that one stopped halfway, as the feed has it already. Specials count
    only in a show that has nothing else."""
    regular = [e for e in episodes if e["season"] > 0] or episodes
    regular = sorted(regular, key=lambda e: (e["season"], e["episode"]))
    # Episodes marked as watched together share a date, and a watched state
    # brought in from elsewhere has none: the latest watched one leads.
    last = max(range(len(regular)), default=None,
               key=lambda i: (regular[i].get("lastplayed", ""), bool(regular[i].get("playcount")), i))
    if last is None or _halfway(regular[last]):
        return None
    unwatched = [e for e in regular[last:] + regular[:last] if not e.get("playcount")]
    if not unwatched or _halfway(unwatched[0]):
        return None
    return unwatched[0]


def _halfway(episode):
    return bool((episode.get("resume") or {}).get("position"))


def _next_of(show):
    """A show's next episode as a feed item, or None. It takes the show's last
    played date, so it sits where that show was last watched."""
    try:
        found = next_episode(rpc("VideoLibrary.GetEpisodes", {
            "tvshowid": show["tvshowid"], "properties": NEXT_PROPS}).get("episodes", []))
        if found is None:
            return None
        item = rpc("VideoLibrary.GetEpisodeDetails", {
            "episodeid": found["episodeid"], "properties": EPISODE_PROPS})["episodedetails"]
    except Exception as e:
        xbmc.log(f"script.next.helper: {e}", xbmc.LOGWARNING)
        return None
    item["lastplayed"] = show.get("lastplayed", "")
    return item


def _shows():
    """The shows watched in part, or [] when the call fails."""
    try:
        return rpc("VideoLibrary.GetInProgressTVShows", {
            "properties": ["lastplayed"], "sort": BY_LASTPLAYED,
            "limits": {"end": FEED_LIMIT}}).get("tvshows", [])
    except Exception as e:
        xbmc.log(f"script.next.helper: {e}", xbmc.LOGWARNING)
        return []


def _played(entry):
    # "YYYY-MM-DD HH:MM:SS", so the strings sort as dates.
    return entry[1].get("lastplayed", "")


def fetch():
    """Up to FEED_LIMIT ("movie" | "episode", item) pairs, newest played first."""
    # In parallel: on a remote MySQL library each call is a round trip.
    with ThreadPoolExecutor(max_workers=3) as pool:
        movies = pool.submit(_source, "VideoLibrary.GetMovies", MOVIE_PROPS, "movies")
        episodes = pool.submit(_source, "VideoLibrary.GetEpisodes", EPISODE_PROPS, "episodes")
        shows = pool.submit(_shows)
        movies, episodes, shows = movies.result(), episodes.result(), shows.result()
    items = [("movie", m) for m in movies] + [("episode", e) for e in episodes]
    items.sort(key=_played, reverse=True)
    # A show older than a full row's last item wouldn't make it: not asked for.
    oldest = _played(items[FEED_LIMIT - 1]) if len(items) >= FEED_LIMIT else ""
    shows = [show for show in shows if show.get("lastplayed", "") >= oldest]
    with ThreadPoolExecutor(max_workers=SHOW_WORKERS) as pool:
        items += [("episode", e) for e in pool.map(_next_of, shows) if e]
    items.sort(key=_played, reverse=True)
    return items[:FEED_LIMIT]
