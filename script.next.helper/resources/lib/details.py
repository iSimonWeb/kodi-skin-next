# SPDX-License-Identifier: GPL-2.0-only
"""The Details buttons, the hero's and the OSDs': Kodi's own info dialog for
a library item.

Kodi opens that dialog only for the focused item of a list, and neither the
hero's list nor the player has one, so we build the item from the library
and hand it to Dialog().info()."""
import xbmc
import xbmcgui

from resources.lib import recent

VIDEO = {
    "movie": ("VideoLibrary.GetMovieDetails", "movieid", "moviedetails"),
    "episode": ("VideoLibrary.GetEpisodeDetails", "episodeid", "episodedetails"),
    "tvshow": ("VideoLibrary.GetTVShowDetails", "tvshowid", "tvshowdetails"),
}
VIDEO_PROPS = {
    "movie": ["title", "plot", "year", "genre", "rating", "runtime", "director",
              "studio", "tagline", "mpaa", "cast", "art", "file", "playcount",
              "resume", "premiered", "streamdetails"],
    "episode": ["title", "plot", "showtitle", "season", "episode", "tvshowid",
                "rating", "runtime", "director", "firstaired", "cast", "art",
                "file", "playcount", "resume", "streamdetails"],
    "tvshow": ["title", "plot", "year", "genre", "rating", "studio", "mpaa",
               "cast", "art", "file", "premiered", "episode", "watchedepisodes"],
}
ALBUM_PROPS = ["title", "artist", "year", "genre", "description", "art", "rating"]
SONG_PROPS = ["albumid", "title", "artist", "album", "year", "genre", "comment",
              "art", "file", "duration"]


def _video(kind, dbid):
    method, key, result = VIDEO[kind]
    d = recent.rpc(method, {key: dbid, "properties": VIDEO_PROPS[kind]})[result]
    path = d.get("file", "")
    if kind == "tvshow":
        # The library node, as Kodi's own lists give: from the show's folder
        # on disk the dialog loads neither its cast nor its seasons row.
        path = f"videodb://tvshows/titles/{dbid}/"
    li = xbmcgui.ListItem(d.get("title", ""), path=path, offscreen=True)
    li.setArt(recent.episode_art(d.get("art", {})) if kind == "episode" else d.get("art", {}))
    tag = li.getVideoInfoTag()
    tag.setMediaType(kind)
    tag.setDbId(dbid)
    tag.setTitle(d.get("title", ""))
    tag.setPlot(d.get("plot", ""))
    if kind == "tvshow":
        # Kodi reads a non-folder item as an episode and looks our tvshowid
        # up as an episodeid, opening whichever show owns that episode.
        li.setIsFolder(True)
        tag.setPath(path)
        tag.setTvShowTitle(d.get("title", ""))
    else:
        tag.setFilenameAndPath(path)
    if d.get("year"):
        tag.setYear(d["year"])
    if d.get("rating"):
        tag.setRating(d["rating"])
    if d.get("runtime"):
        tag.setDuration(d["runtime"])
    for name, setter in (("genre", tag.setGenres), ("director", tag.setDirectors),
                         ("studio", tag.setStudios)):
        if d.get(name):
            setter(d[name])
    if d.get("tagline"):
        tag.setTagLine(d["tagline"])
    if d.get("mpaa"):
        tag.setMpaa(d["mpaa"])
    if d.get("premiered"):
        tag.setPremiered(d["premiered"])
    if kind == "episode":
        tag.setTvShowTitle(d.get("showtitle", ""))
        tag.setSeason(d.get("season", 0))
        tag.setEpisode(d.get("episode", 0))
        if d.get("firstaired"):
            tag.setFirstAired(d["firstaired"])
    if "playcount" in d:
        tag.setPlaycount(d["playcount"])
    resume = d.get("resume") or {}
    if resume.get("position"):
        tag.setResumePoint(resume["position"], resume.get("total", 0))
    tag.setCast([xbmc.Actor(a.get("name", ""), a.get("role", ""), a.get("order", 0),
                            a.get("thumbnail", "")) for a in d.get("cast", [])])
    return li


def _album(dbid):
    d = recent.rpc("AudioLibrary.GetAlbumDetails",
                   {"albumid": dbid, "properties": ALBUM_PROPS})["albumdetails"]
    li = xbmcgui.ListItem(d.get("title", ""), path=f"musicdb://albums/{dbid}/",
                          offscreen=True)
    li.setIsFolder(True)
    li.setArt(d.get("art", {}))
    tag = li.getMusicInfoTag()
    tag.setMediaType("album")
    tag.setDbId(dbid, "album")
    tag.setTitle(d.get("title", ""))
    tag.setAlbum(d.get("title", ""))
    tag.setArtist(" / ".join(d.get("artist", [])))
    tag.setComment(d.get("description", ""))
    if d.get("year"):
        tag.setYear(d["year"])
    if d.get("genre"):
        tag.setGenres(d["genre"])
    return li


def _song(dbid, d):
    li = xbmcgui.ListItem(d.get("title", ""), path=d.get("file", ""), offscreen=True)
    li.setArt(d.get("art", {}))
    tag = li.getMusicInfoTag()
    tag.setMediaType("song")
    tag.setDbId(dbid, "song")
    tag.setTitle(d.get("title", ""))
    tag.setAlbum(d.get("album", ""))
    tag.setArtist(" / ".join(d.get("artist", [])))
    tag.setComment(d.get("comment", ""))
    if d.get("year"):
        tag.setYear(d["year"])
    if d.get("genre"):
        tag.setGenres(d["genre"])
    if d.get("duration"):
        tag.setDuration(d["duration"])
    return li


def _song_album(dbid):
    """The album of a library song: the music OSD knows only the song's id.
    A song without an album of its own (a single: albumid 0 or -1) shows
    its own information instead."""
    d = recent.rpc("AudioLibrary.GetSongDetails",
                   {"songid": dbid, "properties": SONG_PROPS})["songdetails"]
    if d.get("albumid", 0) > 0:
        return _album(d["albumid"])
    return _song(dbid, d)


def show(value):
    kind, _, dbid = value.partition(".")
    if not dbid.isascii() or not dbid.isdigit() or kind not in (*VIDEO, "album", "song"):
        xbmc.log(f"script.next.helper: bad details {value!r}", xbmc.LOGWARNING)
        return
    try:
        if kind == "album":
            li = _album(int(dbid))
        elif kind == "song":
            li = _song_album(int(dbid))
        else:
            li = _video(kind, int(dbid))
    except Exception as e:
        xbmc.log(f"script.next.helper: details {value!r}: {e}", xbmc.LOGWARNING)
        return
    xbmcgui.Dialog().info(li)
