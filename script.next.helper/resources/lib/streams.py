# SPDX-License-Identifier: GPL-2.0-only
"""The OSD's audio and subtitles menu (skin Custom_1108): the playing video's
audio and subtitle tracks, read and set through JSON-RPC, and a file browser
for a subtitle on disk.

Each track is the language's full name, with a detail line of what tells it
apart: the codec and channels for audio, the forced and SDH flags for
subtitles, and whatever words of the track's name the rest doesn't already
say ("Sub Ita Forced" adds only "Forced"). The playing one carries
Next.Current, and every track its index in Next.Index for the pick.

After a change we stamp a Home window property that the menu's content paths
read, so Kodi lists the tracks again and the mark moves."""
import re
import time

import xbmc
import xbmcaddon
import xbmcgui

from resources.lib import recent

KINDS = ("audio", "subtitles")
STAMP = "Next.Streams"
# Our strings.po: the subtitle flags.
FORCED = 32036
SDH = 32037
# Kodi's own: "Unknown" for a track without a language, "Browse for subtitles".
UNKNOWN = 13205
BROWSE_HEADING = 293
# Kodi's subtitle extensions (its advanced setting's default), for the browser.
SUBTITLE_MASK = ".srt|.ass|.ssa|.sub|.idx|.vtt|.smi|.sup|.txt|.utf|.utf8|.utf-8|.rt|.aqt|.jss|.text"

CODECS = {"ac3": "AC3", "eac3": "E-AC3", "dts": "DTS", "dca": "DTS",
          "dtshd_ma": "DTS-HD MA", "dtshd_hra": "DTS-HD HRA", "dtsx": "DTS:X",
          "truehd": "TrueHD", "aac": "AAC", "aac_lc": "AAC", "he_aac": "AAC",
          "he_aac_v2": "AAC", "aac_latm": "AAC",
          "flac": "FLAC", "mp3": "MP3", "mp2": "MP2", "opus": "Opus",
          "vorbis": "Vorbis", "pcm_s16le": "PCM", "pcm_s24le": "PCM", "alac": "ALAC"}
CHANNELS = {1: "1.0", 2: "2.0", 3: "2.1", 6: "5.1", 7: "6.1", 8: "7.1"}
# Words a track's name repeats from the rest of its line.
NOISE = {"sub", "subs", "subtitle", "subtitles", "audio", "track", "stream",
         "ch", "channels", "mono", "stereo", "surround", "dolby", "digital",
         "hd", "ma", "hra", "atmos", "dd", "ddp", "plus", "x"}
# Short words that mean something in a name, where other short ones are
# language abbreviations ("Ita", "Deu", "Esp").
SHORT_KEEP = {"sdh", "cc", "hi", "ad"}
# Codes for no language, which read as Kodi's "Unknown".
NO_LANGUAGE = {"und", "zxx", "mis", "mul"}
# Sources Kodi's browser can open as a folder; any other path (plugin://,
# pvr://, stack://, http) starts the browser at its sources instead.
BROWSABLE = {"", "file", "smb", "nfs", "special", "sftp", "ftp", "ftps",
             "upnp", "dav", "davs"}


def _player_id():
    for p in recent.rpc("Player.GetActivePlayers", {}):
        if p.get("type") == "video":
            return p["playerid"]
    return None


def _language(code):
    if not code:
        return ""
    if code.lower() in NO_LANGUAGE:
        return xbmc.getLocalizedString(UNKNOWN)
    return xbmc.convertLanguage(code, xbmc.ENGLISH_NAME) or code


def _extra_words(name, said):
    """The words of a track's name that its line doesn't already say."""
    keep = []
    for word in re.split(r"[\s\-_|/,()\[\]]+", name):
        low = word.lower()
        if not low or low in said or low in NOISE or low in CODECS:
            continue
        if re.fullmatch(r"\d+(\.\d+)?(ch)?", low):
            continue
        if len(low) <= 3 and low.isalpha() and low not in SHORT_KEEP:
            continue
        keep.append(word)
        said.add(low)
    return keep


def describe(kind, s):
    """(label, detail) of one track as JSON-RPC returns it."""
    addon = xbmcaddon.Addon()
    language = _language(s.get("language", ""))
    name = s.get("name", "")
    parts = []
    if kind == "audio":
        codec = s.get("codec", "")
        if codec:
            parts.append(CODECS.get(codec, codec.upper()))
        channels = s.get("channels", 0)
        if channels:
            parts.append(CHANNELS.get(channels, f"{channels}ch"))
    else:
        if s.get("isforced"):
            parts.append(addon.getLocalizedString(FORCED))
    if s.get("isimpaired"):
        parts.append(addon.getLocalizedString(SDH))
    said = {w.lower() for p in parts for w in p.split()}
    said.update(w.lower() for w in language.split())
    if language:
        extra = _extra_words(name, said)
        return language, " ".join(parts + extra)
    return name or xbmc.getLocalizedString(UNKNOWN), " ".join(parts)


def tracks(kind):
    """[(label, detail, index, current)] of the playing video, or []."""
    pid = _player_id()
    if pid is None:
        return []
    key, current = (("audiostreams", "currentaudiostream") if kind == "audio"
                    else ("subtitles", "currentsubtitle"))
    props = recent.rpc("Player.GetProperties", {"playerid": pid, "properties": [key, current]})
    now = (props.get(current) or {}).get("index", -1)
    return [describe(kind, s) + (s["index"], s["index"] == now)
            for s in props.get(key) or []]


def stamp():
    xbmcgui.Window(10000).setProperty(STAMP, str(time.monotonic_ns()))


def pick(value):
    """kind.index, as the menu's onclick sends it: audio.1 or subtitles.3.
    A subtitle picked while they are off turns them on."""
    kind, _, index = value.partition(".")
    if kind not in KINDS or not index.isascii() or not index.isdigit():
        xbmc.log(f"script.next.helper: bad stream {value!r}", xbmc.LOGWARNING)
        return
    try:
        pid = _player_id()
        if pid is None:
            return
        if kind == "audio":
            recent.rpc("Player.SetAudioStream", {"playerid": pid, "stream": int(index)})
        else:
            recent.rpc("Player.SetSubtitle", {"playerid": pid, "subtitle": int(index), "enable": True})
    except RuntimeError as e:
        xbmc.log(f"script.next.helper: stream pick failed: {e}", xbmc.LOGWARNING)
        return
    stamp()


def _folder(path):
    """The folder of a file path, local or on a browsable share, with its
    trailing separator; "" for anything else, and for a URL that carries a
    login, which must not reach the dialog or the log."""
    scheme, sep, rest = path.partition("://")
    if not sep:
        scheme, rest = "", path
    if scheme.lower() not in BROWSABLE:
        return ""
    if sep and "@" in rest.split("/", 1)[0]:
        return ""
    path = path.split("?", 1)[0]
    cut = max(path.rfind("/"), path.rfind("\\"))
    return path[:cut + 1] if cut >= 0 else ""


def browse():
    """Kodi's file browser on subtitle files, from the video's folder; the
    file picked becomes the subtitle."""
    player = xbmc.Player()
    try:
        start = _folder(player.getPlayingFile()) if player.isPlayingVideo() else None
    except RuntimeError:
        start = None
    if start is None:
        return
    path = xbmcgui.Dialog().browse(1, xbmc.getLocalizedString(BROWSE_HEADING), "files",
                                   SUBTITLE_MASK, False, False, start)
    if not path or path == start or not player.isPlayingVideo():
        return
    player.setSubtitles(path)
    stamp()
