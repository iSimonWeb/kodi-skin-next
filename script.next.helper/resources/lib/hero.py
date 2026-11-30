# SPDX-License-Identifier: GPL-2.0-only
"""Home's hero slides: the mixed recent feed, those with fanart first.

Each slide carries what the hero draws beyond the library item: its meta
tokens, its resume time, what Play plays and what Details opens. The extra
details come from one call per slide, so only the slides pay for them."""
from concurrent.futures import ThreadPoolExecutor

import xbmc

from resources.lib import recent

HERO_SLIDES = 5
META_TOKENS = 6  # the skin's meta row has this many labels

# The details each kind of slide needs beyond the feed's own properties.
DETAILS = {
    "movie": ("VideoLibrary.GetMovieDetails", "movieid", "moviedetails",
              ["streamdetails"]),
    "episode": ("VideoLibrary.GetEpisodeDetails", "episodeid", "episodedetails",
                ["streamdetails", "rating"]),
    "show": ("VideoLibrary.GetTVShowDetails", "tvshowid", "tvshowdetails",
             ["plot", "year", "rating"]),
}


def fanart_of(kind, data):
    if kind == "show":
        return recent.episode_art(data[0].get("art", {})).get("fanart")
    if kind == "episode":
        return recent.episode_art(data.get("art", {})).get("fanart")
    if kind == "album":
        return album_art(data).get("fanart")
    return data.get("art", {}).get("fanart")


def album_art(album):
    """An album's art with the artist's fanart standing in, as recent.album_art
    does, but without its lookup, which would cost a call per album."""
    art = dict(album.get("art", {}))
    if not art.get("fanart") and art.get("artist.fanart"):
        art["fanart"] = art["artist.fanart"]
    if not art.get("clearlogo") and art.get("artist.clearlogo"):
        art["clearlogo"] = art["artist.clearlogo"]
    return art


def pick(entries):
    """Up to HERO_SLIDES entries with fanart, or the first ones when none has any."""
    with_art = [e for e in entries if fanart_of(*e)]
    return (with_art or entries)[:HERO_SLIDES]


def _details(entry):
    kind, data = entry
    if kind not in DETAILS:
        return {}
    method, key, result, props = DETAILS[kind]
    item = data[0] if kind == "show" else data
    try:
        return recent.rpc(method, {key: item[key], "properties": props})[result]
    except Exception as e:
        xbmc.log(f"script.next.helper: hero details: {e}", xbmc.LOGWARNING)
        return {}


def details(entries):
    """Each entry's extra details, fetched in parallel (round trips on MySQL)."""
    if not entries:
        return []
    with ThreadPoolExecutor(max_workers=len(entries)) as pool:
        return list(pool.map(_details, entries))


def runtime(seconds):
    m = round(seconds / 60)
    return f"{m // 60} h {m % 60} m" if m >= 60 else f"{m} m"


def clock(seconds):
    s = round(seconds)
    h, mm, ss = s // 3600, (s % 3600) // 60, s % 60
    return f"{h}:{mm:02d}:{ss:02d}" if h else f"{mm}:{ss:02d}"


def meta_tokens(item, extra):
    """The prototype's metaTokens: year, runtime, rating, then the video's
    resolution and HDR and the audio's channels from the stream details."""
    out = []
    year = item.get("year") or extra.get("year") or (item.get("firstaired") or "")[:4]
    if year:
        out.append(str(year))
    if item.get("runtime"):
        out.append(runtime(item["runtime"]))
    rating = item.get("rating") or extra.get("rating")
    if rating:
        out.append(f"{rating:.1f}/10")
    streams = extra.get("streamdetails") or {}
    video = (streams.get("video") or [{}])[0]
    width = video.get("width") or 0
    if width >= 3200:
        out.append("4K")
    elif width >= 1800:
        out.append("1080p")
    elif width >= 1200:
        out.append("720p")
    hdr = video.get("hdrtype")
    if hdr == "dolbyvision":
        out.append("Dolby Vision")
    elif hdr:
        out.append("HDR")
    channels = max([a.get("channels") or 0 for a in streams.get("audio") or []] or [0])
    if channels >= 8:
        out.append("7.1")
    elif channels >= 6:
        out.append("5.1")
    return out[:META_TOKENS]


def first_unwatched(episodes):
    """A run of new episodes plays from its earliest unwatched one."""
    ordered = sorted(episodes, key=lambda e: (e["season"], e["episode"]))
    return next((e for e in ordered if not e.get("playcount")), ordered[0])


def slide_properties(kind, data, extra):
    """The hero's own ListItem properties for one slide."""
    item = data[0] if kind == "show" else data
    props = {}
    if kind == "show":
        props["Next.Title"] = item["showtitle"]
        props["Next.Play"] = first_unwatched(data)["file"]
        props["Next.Details"] = f"tvshow.{item['tvshowid']}"
        tokens = meta_tokens({}, extra)
    elif kind == "album":
        props["Next.Title"] = data["title"]
        props["Next.Play"] = f"musicdb://albums/{data['albumid']}/"
        props["Next.PlayDir"] = "true"
        props["Next.Details"] = f"album.{data['albumid']}"
        tokens = meta_tokens({"year": data.get("year")}, {})
    else:
        props["Next.Title"] = item.get("showtitle") or item["title"]
        props["Next.Play"] = item["file"]
        props["Next.Details"] = f"{kind}.{item[kind + 'id']}"
        tokens = meta_tokens(item, extra)
        resume = item.get("resume") or {}
        if resume.get("position") and resume.get("total"):
            props["Next.Resume"] = clock(resume["position"])
    for i, token in enumerate(tokens, 1):
        props[f"Next.Meta.{i}"] = token
    return props
