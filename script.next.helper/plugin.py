# SPDX-License-Identifier: GPL-2.0-only
"""Plugin entry for the Next skin: plugin://script.next.helper/?info=<feed>.

Feeds are read-only directories for Home rows. Items carry their library ids
through the InfoTag API (Kodi 20+), so watched state and resume work as on
library items.

info=percent&value=<0-100> is one item that is that far played: a progress
control reads only integer infolabels, and ListItem.PercentPlayed is one, where
a window property isn't. The skin settings' sun bar uses it.

info=inprogress is Home's Continue watching row: in-progress movies and
episodes and the next episode of each series being watched, the most recently
played first (resources/lib/inprogress.py).

info=hero is the same feed cut to Home's hero slides (resources/lib/hero.py),
each item carrying the hero's own Next.* properties, and Next.LogoColour once
its clearlogo is measured as coloured (see _mark_logos).

info=channels&kind=tv|radio is Home's Live TV or Radio row: PVR's channels and
the picked add-ons' items from the service's cache (resources/lib/channels.py).
It never lists another plugin itself. A PVR channel plays through
info=play_channel&id=<channelid>, as PVR hands out no path to play. With
source=addons it is the channels window's add-on group instead: every cached
add-on item, and no PVR channels or window card.

info=audio and info=subtitles are the playing video's tracks for the OSD's
audio and subtitles menu (resources/lib/streams.py); default.py sets the one
picked.

info=suggest&kind=video|music|all&q=<typed text> is the keyboard's suggestion
row, library titles of that kind matching the text (resources/lib/suggest.py).
q comes last and is read raw: Kodi passes what was typed unescaped. Picking one
runs info=suggest_pick, which types the title into the keyboard with
Input.SendText, leaving it open, and moves focus to its OK button. The text is
never logged.

info=searches is the same row before anything is typed in our search's
keyboard: the recent searches (resources/lib/search.py), picked the same way.
"""
import sys
import time
import urllib.parse

import xbmc
import xbmcaddon
import xbmcgui
import xbmcplugin

from resources.lib import (channels, hero, inprogress, logos, plots, recent, search, streams, suggest,
                           wide_art)

BASE = "plugin://script.next.helper/"


def log(msg, level=xbmc.LOGDEBUG):
    xbmc.log(f"script.next.helper: {msg}", level)


def _video_item(label, art, dbid, mediatype, data):
    li = xbmcgui.ListItem(label, offscreen=True)
    li.setArt(art)
    tag = li.getVideoInfoTag()
    tag.setMediaType(mediatype)
    tag.setDbId(dbid)
    tag.setTitle(data.get("title", label))
    tag.setPlot(data.get("plot", ""))
    tag.setDateAdded(data.get("dateadded", ""))
    if "playcount" in data:
        tag.setPlaycount(data["playcount"])
    resume = data.get("resume") or {}
    if resume.get("position"):
        tag.setResumePoint(resume["position"], resume.get("total", 0))
    if data.get("runtime"):
        tag.setDuration(data["runtime"])
    if data.get("lastplayed"):
        tag.setLastPlayed(data["lastplayed"])
    return li


def movie_item(m):
    li = _video_item(m["title"], m.get("art", {}), m["movieid"], "movie", m)
    tag = li.getVideoInfoTag()
    if m.get("year"):
        tag.setYear(m["year"])
    if m.get("rating"):
        tag.setRating(m["rating"])
    tag.setFilenameAndPath(m["file"])
    li.setProperty("IsPlayable", "true")
    return m["file"], li, False


def episode_item(e):
    label = f"{e['season']}x{e['episode']:02d}. {e['title']}"
    li = _video_item(label, recent.episode_art(e.get("art", {})),
                     e["episodeid"], "episode", e)
    tag = li.getVideoInfoTag()
    tag.setTvShowTitle(e["showtitle"])
    tag.setSeason(e["season"])
    tag.setEpisode(e["episode"])
    if e.get("firstaired"):
        tag.setFirstAired(e["firstaired"])
    tag.setFilenameAndPath(e["file"])
    li.setLabel2(e["showtitle"])
    li.setProperty("IsPlayable", "true")
    return e["file"], li, False


def show_item(episodes):
    """Several new episodes of one show: open the show."""
    first = episodes[0]
    art = recent.episode_art(first.get("art", {}))
    art["thumb"] = art["poster"]
    li = _video_item(first["showtitle"], art, first["tvshowid"], "tvshow",
                     {"title": first["showtitle"], "dateadded": first["dateadded"]})
    li.getVideoInfoTag().setTvShowTitle(first["showtitle"])
    li.setLabel2(f"{len(episodes)} {xbmc.getLocalizedString(20360)}")
    # Counted over the new episodes only, for the card's watched / total.
    watched = sum(1 for e in episodes if e.get("playcount"))
    li.setProperties({"TotalEpisodes": str(len(episodes)),
                      "WatchedEpisodes": str(watched),
                      "UnWatchedEpisodes": str(len(episodes) - watched)})
    return f"videodb://tvshows/titles/{first['tvshowid']}/", li, True


def album_item(a, art=None):
    artist = " / ".join(a.get("artist", []))
    li = xbmcgui.ListItem(a["title"], artist, offscreen=True)
    li.setArt(recent.album_art(a) if art is None else art)
    tag = li.getMusicInfoTag()
    tag.setMediaType("album")
    tag.setDbId(a["albumid"], "album")
    tag.setTitle(a["title"])
    tag.setAlbum(a["title"])
    tag.setArtist(artist)
    if a.get("year"):
        tag.setYear(a["year"])
    # The rows open folders in the videos window, so an album goes through us.
    query = urllib.parse.urlencode({"info": "open_album", "id": a["albumid"]})
    return f"{BASE}?{query}", li, False


BUILDERS = {"movie": movie_item, "episode": episode_item,
            "show": show_item, "album": album_item}


def list_recent(handle):
    started = time.monotonic()
    entries = recent.group(recent.fetch())
    fetched = time.monotonic()
    items = [BUILDERS[kind](data) for kind, data in entries]
    xbmcplugin.addDirectoryItems(handle, items, len(items))
    xbmcplugin.setContent(handle, "movies")
    xbmcplugin.endOfDirectory(handle, cacheToDisc=False)
    log(f"recent: {len(items)} items, rpc {round((fetched - started) * 1000)} ms, "
        f"total {round((time.monotonic() - started) * 1000)} ms", xbmc.LOGINFO)


def list_hero(handle):
    started = time.monotonic()
    entries = hero.pick(recent.group(recent.fetch()))
    measure = plots.Measure()
    items = []
    for (kind, data), extra in zip(entries, hero.details(entries)):
        if kind == "album":
            url, li, folder = album_item(data, hero.album_art(data))
        else:
            url, li, folder = BUILDERS[kind](data)
        if kind == "show" and extra.get("plot"):
            li.getVideoInfoTag().setPlot(extra["plot"])
        li.setProperties(hero.slide_properties(kind, data, extra))
        if kind != "album":
            li.setProperties(plots.slide(li.getVideoInfoTag().getPlot(), measure))
        items.append((url, li, folder))
    _mark_logos([(li, li.getArt("clearlogo")) for _, li, _ in items
                 if li.getArt("clearlogo")])
    xbmcplugin.addDirectoryItems(handle, items, len(items))
    xbmcplugin.setContent(handle, "movies")
    xbmcplugin.endOfDirectory(handle, cacheToDisc=False)
    log(f"hero: {len(items)} items, total {round((time.monotonic() - started) * 1000)} ms",
        xbmc.LOGINFO)


def list_inprogress(handle):
    started = time.monotonic()
    items = [BUILDERS[kind](data) for kind, data in inprogress.fetch()]
    with wide_art.WideArt(li for _, li, _ in items):
        xbmcplugin.addDirectoryItems(handle, items, len(items))
        xbmcplugin.setContent(handle, "movies")
        xbmcplugin.endOfDirectory(handle, cacheToDisc=False)
        log(f"inprogress: {len(items)} items, total {round((time.monotonic() - started) * 1000)} ms",
            xbmc.LOGINFO)


# How long open_window waits for Kodi's busy dialog to close: steps of seconds.
BUSY_WAIT_STEP = 0.1
BUSY_WAIT_STEPS = 30
BUSY_DIALOG = "Window.IsActive(busydialog) | Window.IsActive(busydialognocancel)"
# kind: the card's label string, its Phosphor glyph (the skin draws it on the
# card's seat) and the window it opens.
WINDOW_CARD = {"tv": (32034, "\ue0f2", "TVChannels"),         # broadcast
               "radio": (32035, "\ue77e", "RadioChannels")}   # radio


def _mark_logos(cards):
    """Next.LogoLight on the items whose logo is white or grey, and
    Next.LogoColour on those measured as anything else; a logo not measured yet
    gets neither. Light mode inks a channel card's logo only when it is marked
    light, and a hero clearlogo unless it is marked coloured.
    cards: (ListItem, logo url) pairs."""
    try:
        known = logos.verdicts(url for _, url in cards)
    except Exception as e:
        log(f"logo check failed: {e}", xbmc.LOGWARNING)
        return
    for li, url in cards:
        if url in known:
            li.setProperty("Next.LogoLight" if known[url] else "Next.LogoColour", "1")


def list_channels(handle, kind, addons_only=False):
    started = time.monotonic()
    items = []
    entries = channels.addon_entries(kind) if addons_only else channels.row(kind)
    with_card = any(e[0] == "pvr" for e in entries)
    if with_card:
        entries = entries[:recent.FEED_LIMIT - 1]   # room for the card within the row's limit
    for entry in entries:
        if entry[0] == "pvr":
            c = entry[1]
            li = xbmcgui.ListItem(c["label"], offscreen=True)
            icon = c.get("icon", "")
            # A playlist's logo can be a bare name, which no file answers: then
            # the card shows the row's icon, as for no logo at all.
            if "/" in icon or "\\" in icon:
                li.setArt({"thumb": icon, "icon": icon})
                li.setProperty("Next.Logo", "1")   # the card shows it whole
            li.setProperty("Next.Channel", str(c["channelid"]))   # marks the one playing
            query = urllib.parse.urlencode({"info": "play_channel", "id": c["channelid"]})
            items.append((f"{BASE}?{query}", li, False))
        else:
            _, item, name = entry
            li = xbmcgui.ListItem(item.get("label", ""), offscreen=True)
            art = item.get("art") or {}
            li.setArt(art)
            if kind == "tv" and not (art.get("landscape") or art.get("fanart")):
                li.setProperty("Next.Logo", "1")   # a lone thumb is a logo: not stretched to 16:9
            li.setProperty("IsPlayable", "true")
            li.setProperty("Next.Sub", name)
            items.append((item["file"], li, False))
    _mark_logos([(li, li.getArt("thumb")) for _, li, _ in items
                 if li.getProperty("Next.Logo")])
    if with_card:
        label = xbmcaddon.Addon().getLocalizedString(WINDOW_CARD[kind][0])
        li = xbmcgui.ListItem(label, offscreen=True)
        li.setProperty("Next.Glyph", WINDOW_CARD[kind][1])
        query = urllib.parse.urlencode({"info": "open_window", "kind": kind})
        items.append((f"{BASE}?{query}", li, False))
    # Only Home's TV row has wide cards, and not for its logos. They take copies
    # already made, as their fallback is the row's icon, for art that is gone.
    wide = [li for _, li, _ in items
            if kind == "tv" and not addons_only and not li.getProperty("Next.Logo")]
    with wide_art.WideArt(wide, ready_only=True):
        xbmcplugin.addDirectoryItems(handle, items, len(items))
        xbmcplugin.setContent(handle, "videos" if kind == "tv" else "songs")
        xbmcplugin.endOfDirectory(handle, cacheToDisc=False)
        log(f"channels {kind}{' addons' if addons_only else ''}: {len(items)} items, total "
            f"{round((time.monotonic() - started) * 1000)} ms", xbmc.LOGINFO)


def open_window(handle, window):
    # Kodi runs a clicked item as media behind a busy dialog and refuses a
    # window over a modal one: end the wait, let the dialog close, then open.
    # Without a handle (RunPlugin) there is no wait to end.
    if handle >= 0:
        xbmcplugin.setResolvedUrl(handle, False, xbmcgui.ListItem(offscreen=True))
        monitor = xbmc.Monitor()
        for _ in range(BUSY_WAIT_STEPS):
            if not xbmc.getCondVisibility(BUSY_DIALOG):
                break
            if monitor.waitForAbort(BUSY_WAIT_STEP):
                return
        else:
            log(f"open_window: busy dialog still open, {window} may be refused",
                xbmc.LOGWARNING)
    xbmc.executebuiltin(f"ActivateWindow({window})")


def play_channel(channel_id):
    recent.rpc("Player.Open", {"item": {"channelid": int(channel_id)}})


def list_streams(handle, kind):
    items = []
    for label, detail, index, current in streams.tracks(kind):
        li = xbmcgui.ListItem(label, detail, offscreen=True)
        li.setProperty("Next.Index", str(index))
        if current:
            li.setProperty("Next.Current", "1")
        # Never opened (the menu's onclick picks), but Kodi keeps the
        # focused item through a reload by its path, so each has its own.
        items.append((f"{BASE}?{urllib.parse.urlencode({'track': f'{kind}.{index}'})}", li, False))
    xbmcplugin.addDirectoryItems(handle, items, len(items))
    xbmcplugin.endOfDirectory(handle, cacheToDisc=False)


KEYBOARD_EDIT = 312     # the keyboard's text field
KEYBOARD_DONE = 300     # the keyboard's OK button
PICK_SENDS = 2
PICK_RETRY_MS = 100
# kind: the Phosphor glyph a suggestion's pill carries.
SUGGEST_GLYPH = {"movie": "\ue792", "tvshow": "\ue754",     # film-strip, television
                 "artist": "\ue340", "album": "\ue340",     # music-notes
                 "recent": "\ue19a"}                        # clock


def list_suggestions(handle, kinds, text):
    _list_picks(handle, suggest.match(text, suggest.read_cache(), kinds))


def list_searches(handle):
    _list_picks(handle, [(query, "recent") for query in search.load_recents()])


def _list_picks(handle, picks):
    items = []
    for title, kind in picks:
        li = xbmcgui.ListItem(search.label(title), offscreen=True)
        li.setProperty("Next.Glyph", SUGGEST_GLYPH[kind])
        query = urllib.parse.urlencode({"info": "suggest_pick", "title": title})
        items.append((f"{BASE}?{query}", li, False))
    xbmcplugin.addDirectoryItems(handle, items, len(items))
    xbmcplugin.endOfDirectory(handle, cacheToDisc=False)


def pick_suggestion(handle, title):
    # Kodi runs the clicked item as media: end that wait first, then type.
    if handle >= 0:
        xbmcplugin.setResolvedUrl(handle, False, xbmcgui.ListItem(offscreen=True))
    try:
        # Sent once more if the field doesn't show it, as a first send can
        # land while Kodi is still busy with the click.
        for attempt in range(PICK_SENDS):
            if attempt:
                xbmc.sleep(PICK_RETRY_MS)
            recent.rpc("Input.SendText", {"text": title, "done": False})
            if xbmc.getInfoLabel(f"Control.GetLabel({KEYBOARD_EDIT}).index(1)") == title:
                break
    except Exception as e:
        log(f"suggest pick failed: {type(e).__name__}", xbmc.LOGERROR)
    xbmc.executebuiltin(f"SetFocus({KEYBOARD_DONE})")   # the row may empty now


def list_percent(handle, value):
    value = min(int(value), 100)
    li = xbmcgui.ListItem(str(value), offscreen=True)
    li.getVideoInfoTag().setResumePoint(value, 100)
    xbmcplugin.addDirectoryItem(handle, BASE, li, False)
    xbmcplugin.endOfDirectory(handle, cacheToDisc=False)


def main(argv):
    handle = int(argv[1])
    # Typed text comes last, after &q=, and never counts as a parameter.
    query, _, typed = argv[2].lstrip("?").partition("&q=")
    params = dict(urllib.parse.parse_qsl(query))
    info = params.get("info", "")
    feeds = {"recent": list_recent, "hero": list_hero, "inprogress": list_inprogress}
    if info in feeds:
        try:
            feeds[info](handle)
        except Exception as e:
            log(f"{info} failed: {e}", xbmc.LOGERROR)
            xbmcplugin.endOfDirectory(handle, succeeded=False)
    elif info in streams.KINDS:
        try:
            list_streams(handle, info)
        except Exception as e:
            log(f"{info} failed: {e}", xbmc.LOGERROR)
            xbmcplugin.endOfDirectory(handle, succeeded=False)
    elif (info == "percent" and params.get("value", "").isascii()
          and params["value"].isdigit() and len(params["value"]) <= 3):
        list_percent(handle, params["value"])
    elif info == "channels" and params.get("kind") in channels.KINDS:
        try:
            list_channels(handle, params["kind"], params.get("source") == "addons")
        except Exception as e:
            log(f"channels failed: {e}", xbmc.LOGERROR)
            xbmcplugin.endOfDirectory(handle, succeeded=False)
    elif (info == "play_channel" and params.get("id", "").isascii()
          and params["id"].isdigit() and len(params["id"]) <= 9):
        play_channel(params["id"])
    elif info == "open_album" and params.get("id", "").isascii() and params["id"].isdigit():
        open_window(handle, f"Music,musicdb://albums/{params['id']}/,return")
    elif info == "suggest" and params.get("kind") in suggest.KINDS:
        try:
            list_suggestions(handle, suggest.KINDS[params["kind"]], typed)
        except Exception as e:
            log(f"suggest failed: {type(e).__name__}", xbmc.LOGERROR)
            xbmcplugin.endOfDirectory(handle, succeeded=False)
    elif info == "searches":
        try:
            list_searches(handle)
        except Exception as e:
            log(f"searches failed: {type(e).__name__}", xbmc.LOGERROR)
            xbmcplugin.endOfDirectory(handle, succeeded=False)
    elif info == "suggest_pick" and params.get("title"):
        pick_suggestion(handle, params["title"])
    elif info == "open_window" and params.get("kind") in channels.KINDS:
        open_window(handle, WINDOW_CARD[params["kind"]][2])
    else:
        log(f"unknown feed {info!r}", xbmc.LOGWARNING)
        xbmcplugin.endOfDirectory(handle, succeeded=False)


if __name__ == "__main__":
    main(sys.argv)
