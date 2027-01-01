# SPDX-License-Identifier: GPL-2.0-only
"""Colour service for the Next skin.

Watches the focused item's art on Home (or the hero slide's), in the video and
music libraries, the add-on browser and their info dialogs, and publishes a
colour pair as window properties: from the fanart, else the poster, cover or
thumb, else a channel's icon or logo, passing over art with no hue. With none
left it publishes an empty pair, which the skin draws as a glow in the accent.
It reads only textures Kodi has already cached and never downloads: while art
ahead of the chosen one is still uncached we retry briefly, and the backdrop
shows an uncached fanart, so Kodi caches it.

It also bumps Next.Recent.Stamp after library changes, so Home rows whose
plugin path carries the stamp reload, switches light and dark at sunrise and
sunset in auto mode (resources/lib/auto_mode.py), keeps the skin settings'
sun panel current (resources/lib/sun_panel.py), lists the add-ons picked for
Home's channel rows in the background (resources/lib/channels.py), publishes
the video info dialog's resume point (InfoResume), has the channels and guide
windows' group list switch groups as focus moves along it (GroupFollower),
keeps the library titles the keyboard suggests from (resources/lib/suggest.py),
publishes the focused favourite's details (resources/lib/favourites.py),
sets the fontset for the interface language (resources/lib/fontset.py),
and runs the script entry's actions sent with JSONRPC.NotifyAll (see run_actions).
"""
import xbmc

from resources.lib.auto_mode import AutoMode
from resources.lib.row_counts import RowCounts

# The first mode check runs before the slower imports below (PIL among them),
# so a mode that went stale while Kodi was off leaves Home sooner.
AUTO = AutoMode()
try:
    AUTO.tick()
except Exception as e:
    xbmc.log(f"script.next.helper: auto mode failed: {e}", xbmc.LOGWARNING)
# Home's row counts too, so the rows' skeletons find them as they load.
ROWS = RowCounts()
ROWS.publish()

import importlib  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402
import urllib.parse  # noqa: E402
from collections import OrderedDict  # noqa: E402

import xbmcgui  # noqa: E402
import xbmcvfs  # noqa: E402

import default  # noqa: E402
from resources.lib import accent  # noqa: E402
from resources.lib import bar  # noqa: E402
from resources.lib import bar_ui  # noqa: E402
from resources.lib.channels import Refresher  # noqa: E402
from resources.lib import fontset  # noqa: E402
from resources.lib.games import GameClients  # noqa: E402
from resources.lib import logos  # noqa: E402
from resources.lib import playing_channel  # noqa: E402
from resources.lib import logo_verdict  # noqa: E402
from resources.lib import keymap  # noqa: E402
from resources.lib import look  # noqa: E402
from resources.lib import menu_anchor  # noqa: E402
from resources.lib import recent  # noqa: E402
from resources.lib.suggest import Titles  # noqa: E402
from resources.lib.update_cover import Cover  # noqa: E402
from resources.lib.favourites import FavouriteDetails  # noqa: E402
from resources.lib.hero import clock  # noqa: E402
from resources.lib.colours import NO_HUE, pair_from_bytes  # noqa: E402
from resources.lib.live_times import LiveTimes  # noqa: E402
from resources.lib.sun_panel import SunPanel  # noqa: E402
from resources.lib.textures import cached_path, cached_texture  # noqa: E402
from resources.lib.weather import Weather  # noqa: E402
from resources.lib.glows import Glows  # noqa: E402
from resources.lib.plots import Plots  # noqa: E402
from resources.lib.fanart_pending import FanartPending, PROP_FANART_PENDING  # noqa: E402
from resources.lib.art_pending import ArtPending, PROP_ART_PENDING  # noqa: E402
from resources.lib.art_settled import ArtSettled, WINDOW_KEY  # noqa: E402
from resources.lib import reads  # noqa: E402
from resources.lib import skin_switch  # noqa: E402
from resources.lib import small_copies  # noqa: E402
from resources.lib.search_fit import SearchFit  # noqa: E402
from resources.lib.page_row import PageRow  # noqa: E402
from resources.lib import touch  # noqa: E402
from resources.lib import wheel  # noqa: E402
from resources.lib.row_counts import ANY_UPDATING as HOME_ROWS_LOADING  # noqa: E402
from resources.lib.search import LOADING as SEARCH_LOADING  # noqa: E402

SKIN = skin_switch.SKIN
SKIN_LOADED = "$VAR[NextRoom]"   # a variable of ours: empty until the skin is in
SKIN_POLL_S = 0.1
ADDON_ID = "script.next.helper"
HOME_WINDOW_ID = 10000
BAR_GROUPS = (9100, 9150)  # Home's top bar: the sections, then the miniplayer, search and settings
HERO_GROUP = 3100           # Home's hero buttons
# Home's rows' lists and their loaders, which decide when a row shows: keep in
# step with the list_id and loader_id params of Home.xml's rows.
ROW_LISTS = (*range(2100, 2800, 100), *range(2101, 2801, 100))
# Home opens on the hero's buttons before its feed loads. Kodi leaves focus on
# them once the feed proves empty and the hero stays hidden, so after this long
# with no slides and nothing on Home still loading we move it on: to the button
# of the hint Home shows when it has nothing at all, or else to the bar's first
# section above the rows (bar.first_pill). The rows count too, as the hero's feed can
# prove empty before theirs and the hint shows only once every row has.
HERO_IDLE_EMPTY = "!Integer.IsGreater(Container(3001).NumItems,0) + !Container(3001).IsUpdating"
HERO_EMPTY = (f"ControlGroup({HERO_GROUP}).HasFocus + {HERO_IDLE_EMPTY}"
              + "".join(f" + !Container({i}).IsUpdating" for i in ROW_LISTS))
HERO_EMPTY_S = 1.0
HOME_HINT = 3210            # the hint's group, visible only when Home is empty
HINT_BUTTON = 3201          # its call to action, to add a video source
# Content can arrive with focus on the hint's button, which then hides with
# Kodi's focus left on it unseen; we hand focus to the bar's first section.
HINT_STRANDED = f"Control.HasFocus({HINT_BUTTON}) + !Control.IsVisible({HOME_HINT})"
OFF_MESSAGE = 3310          # Home's message while we are disabled or missing
OFF_BUTTON = 3301           # its button, which turns us back on
# That button keeps focus once it turns us on and the message hides. We hand
# focus to the hero once it has slides, or, once Home's feeds settle without
# any, to the hint's button or the first section, as for HERO_EMPTY.
OFF_STRANDED = f"Control.HasFocus({OFF_BUTTON}) + !Control.IsVisible({OFF_MESSAGE})"
HERO_HAS_SLIDES = "Integer.IsGreater(Container(3001).NumItems,0)"
HOME_SETTLED = HERO_IDLE_EMPTY + "".join(f" + !Container({i}).IsUpdating" for i in ROW_LISTS)
# Set at our first start in a session and never cleared, so a later start (turned
# back on, or updated) knows Home's feeds may have failed or gone stale meanwhile.
PROP_STARTED = "Next.Helper.Started"
# The miniplayer hides when playback stops, and Kodi leaves focus on it unseen;
# we hand focus to search, its neighbour in Home's bar, to a library's view
# (Kodi passes focus on any of the window's view ids to the active one), to
# the channels or guide window's group list, or to a PVR list's view.
MINI_STRANDED = "Control.HasFocus(9190) + !Control.IsVisible(9189)"
SEARCH = 9151
LIBRARY_VIEW = 5100
# The add-on launcher has no backdrop, so it stays out of FOLLOWED; focus
# stranded there goes to My add-ons, the shortcut left of the miniplayer.
LAUNCHER = "Window.IsActive(1100)"
MY_ADDONS = 9103
# Pictures, Programs, Games, Favourites, the playlists, the event log and the
# two-pane windows (file manager, playlist editor) are on the library frame
# too, so their backdrop follows the focused item, in either pane.
LIBRARIES = ("Window.IsActive(videos) | Window.IsActive(music) | Window.IsActive(pictures)"
             " | Window.IsActive(programs) | Window.IsActive(games)"
             " | Window.IsActive(favouritesbrowser)"
             " | Window.IsActive(musicplaylist) | Window.IsActive(videoplaylist)"
             " | Window.IsActive(eventlog)"
             " | Window.IsActive(filemanager) | Window.IsActive(musicplaylisteditor)")
# The TV and radio channels windows: their groups column is Kodi's group list
# (11), their channels Kodi's view (50), or in the add-on group our list of the
# add-ons' channels (5300) while the skin sets Next.PVR.Addons on the window.
# The guide windows share the group list, and their epggrid is view 50 too.
PVR_CHANNELS = "Window.IsActive(tvchannels) | Window.IsActive(radiochannels)"
PVR_GUIDES = "Window.IsActive(tvguide) | Window.IsActive(radioguide)"
PVR_WINDOWS = f"{PVR_CHANNELS} | {PVR_GUIDES}"
# The recordings, timers and search windows: one list, Kodi's view (50).
PVR_LISTS = " | ".join(f"Window.IsActive({k}{a})" for a in ("recordings", "timers", "search")
                       for k in ("tv", "radio"))
GROUP_LIST = 11
CHANNEL_VIEW = 50
ADDON_CHANNELS = 5300
PROP_PVR_ADDONS = "Next.PVR.Addons"
# DialogMusicInfo serves both music windows. Their ListItem is the dialog's
# item, whatever has focus inside.
# The add-on info dialog's item is its add-on, as ListItem too.
INFO_DIALOGS = ("Window.IsActive(movieinformation) | Window.IsActive(musicinformation)"
                " | Window.IsActive(songinformation) | Window.IsActive(addoninformation)")
# The add-on browser follows its focused add-on, as a library does. Its folder
# levels carry only Kodi's Default*.png glyphs, which item_art passes over, so
# they take the accent's default glow.
ADDON_BROWSER = "Window.IsActive(addonbrowser)"
# The search results (1107) follow their focused card, as Home's rows do.
SEARCH_RESULTS = "Window.IsActive(1107)"
FOLLOWED = (f"Window.IsActive(home) | {LIBRARIES} | {ADDON_BROWSER} | {SEARCH_RESULTS}"
            f" | {PVR_WINDOWS} | {PVR_LISTS} | {INFO_DIALOGS}")
# The art we take colours from, best first: the fanart, which the backdrop
# also shows, then the item's own picture, then a channel's icon or logo. Art
# with no hue passes to the next.
ART_CHAIN = ("fanart", "poster", "landscape", "thumb", "icon", "clearlogo")
# While the hero holds the screen the backdrop takes its slide's colours, so
# the glows show through hero_fade.png under the hero's own fanart.
HERO_SHOWN = (f"[ControlGroup({HERO_GROUP}).HasFocus"
              + "".join(f" | ControlGroup({g}).HasFocus" for g in BAR_GROUPS)
              + "] + Integer.IsGreater(Container(3001).NumItems,0)")
# With no art, or none with a hue, the glows take the accent (glows.py).
DEFAULT_PAIR = NO_HUE

# What a window shows is still loading, so its art still fades (art_settled).
# Kodi's own views load before their window shows; content lists report it.
LOADING = (f"[Window.IsActive(home) + [{HOME_ROWS_LOADING}]]"
           f" | [{SEARCH_RESULTS} + [{SEARCH_LOADING}]] | Container.IsUpdating")

POLL_S = 0.1
WAIT_MIN_S = 0.02     # what a tick leaves for Kodi's notifications
IDLE_S = 1.0          # another skin is active
HOLD_S = 0.5          # a switch to our skin is going on (skin_switch.py)
AWAY_S = 0.3          # none of FOLLOWED is active
SETTLE_S = 0.15       # the fanart must hold this long before we extract
RETRY_S = 0.3         # between looks at the texture cache
RETRIES = 5
FADE_S = 0.5          # outlasts the skin's 450 ms fanart turn and 400 ms glow crossfade; never publish sooner
SAVE_EVERY_S = 300
IDLE_SAVE_MIN_S = 5   # least gap between idle saves
CACHE_MAX = 4000
CACHE_DIR = "special://profile/addon_data/script.next.helper/"
CACHE_FILE = CACHE_DIR + "colours.json"
CACHE_VERSION = 3     # 2: art with no hue gives the empty pair; 3: hues in steps

PROP_SLOT = "Next.Bias.Slot"
PROP_FANART_SLOT = "Next.Fanart.Slot"
PROP_MS = "Next.Bias.Ms"
PROP_BACKDROP = "Next.Backdrop"
# The file of the window whose item the backdrop shows, never a dialog's, which
# the skin compares with its own: the backdrop outlives a window, and Lite waits
# for the new one's instead of cutting from the old.
PROP_BACKDROP_IN = "Next.Backdrop.In"
PROP_RECENT = "Next.Recent.Stamp"
# The info panel's or info dialog's clearlogo once we have decided how to show
# it, whether light mode inks it, the shadow light mode draws behind a mixed
# one, and the height of the info panel's box for its shape. The skin holds the
# logo back until the url matches its item's.
PROP_INFO_LOGO = "Next.InfoLogo"
PROP_INFO_LOGO_INK = "Next.InfoLogo.Ink"
PROP_INFO_LOGO_SHADOW = "Next.InfoLogo.Shadow"
PROP_INFO_LOGO_SIZE = "Next.InfoLogo.Size"
# The box heights the skin knows, by the least width over height that takes
# each, widest first; a squarer logo takes LOGO_SIZE_SQUARE. The heights grow
# about as 1/sqrt(shape), so logos of every shape cover a like area.
LOGO_SIZES = ((3.15, "104"), (2.3, "128"), (1.85, "144"))
LOGO_SIZE_SQUARE = "160"
# Set while the service runs: without it the skin shows logos as they are.
PROP_RUNNING = "Next.Helper.Running"
LOGO_HOLD_S = 0.6     # with no verdict by then, the logo shows as it is
LOGO_RETRY_S = 0.2    # between looks for a logo Kodi is still downloading
LOGO_RETRIES = 50
LOGO_GONE_S = 0.5     # an item's art must read empty this long to drop its logo
# Whose item the logo is: an info dialog's while it is the topmost modal
# dialog, else a library's focused item while no modal dialog covers it. Under
# anything else, such as a context menu, we leave the logo as it stands.
INFO_ON_TOP = " | ".join(f"Window.IsModalDialogTopmost({w})"
                         for w in ("movieinformation", "musicinformation", "songinformation"))
LIBRARY_ON_TOP = f"[{LIBRARIES}] + !System.HasActiveModalDialog"
# A modal dialog over a library or Home's rows (a context menu, a select
# dialog from it) makes "Container.ListItem" read empty: we keep the art. Not
# under Kodi's busy dialogs, which cover a move between windows, so the art
# follows the move as it did.
KEEP_ART = ("System.HasActiveModalDialog + !Window.IsActive(busydialog)"
            " + !Window.IsActive(busydialognocancel)")
FOCUSED_ITEM = "Container.ListItem"
# A closing menu or its hop to a submenu leaves no modal dialog up while the
# focused item reads blank, so we keep its art this long; a real move to an
# artless item that reads the same or unlabelled shows the glow after it.
ART_GONE_S = 1.0
# The video info dialog's resume point, which no infolabel gives, with the
# path it belongs to, so the skin shows it only for that item.
PROP_INFO_RESUME = "Next.Info.Resume"
PROP_INFO_RESUME_PATH = "Next.Info.ResumePath"
RESUME_DETAILS = {
    "movie": ("VideoLibrary.GetMovieDetails", "movieid", "moviedetails"),
    "episode": ("VideoLibrary.GetEpisodeDetails", "episodeid", "episodedetails"),
    "musicvideo": ("VideoLibrary.GetMusicVideoDetails", "musicvideoid", "musicvideodetails"),
}
# A season's show cast: the encoded actors node for the show, with the season
# it is for, as no node takes a show id and a skin can't encode a title.
PROP_INFO_SHOW_CAST = "Next.Info.ShowCast"
PROP_INFO_SHOW_CAST_FOR = "Next.Info.ShowCastFor"

# Kodi switches the channel list to the group list's selected group on Right
# or a click, never as the selection moves. Once a selection holds this long
# we send Right ourselves, with Next.PVR.GroupSync set on the window, which the
# list's Right reads as switch and stay. The property is cleared after
# GROUP_SYNC_CLEAR_S in case the Right never reached the list.
PROP_GROUP_SYNC = "Next.PVR.GroupSync"
GROUP_SETTLE_S = 0.35
GROUP_SYNC_CLEAR_S = 0.5
GROUP_FOCUSED = f"[{PVR_WINDOWS}] + Control.HasFocus({GROUP_LIST}) + !System.HasActiveModalDialog"

# A scan sends one OnUpdate per item, so the stamp moves once they go quiet.
LIBRARY_QUIET_S = 2.0
LIBRARY_EVENTS = {
    "VideoLibrary.OnUpdate", "VideoLibrary.OnRemove", "VideoLibrary.OnScanFinished",
    "VideoLibrary.OnCleanFinished", "AudioLibrary.OnUpdate", "AudioLibrary.OnRemove",
    "AudioLibrary.OnScanFinished", "AudioLibrary.OnCleanFinished",
}


def changes_titles(method, data):
    """Whether a library event can change the titles the keyboard suggests:
    anything but an OnUpdate for a watched flag (it carries playcount)."""
    if not method.endswith(".OnUpdate"):
        return True
    try:
        info = json.loads(data)
    except ValueError:
        return True
    return not isinstance(info, dict) or info.get("added") or "playcount" not in info


def log(msg, level=xbmc.LOGDEBUG):
    xbmc.log(f"script.next.helper: {msg}", level)


class Store:
    def __init__(self):
        self.items = OrderedDict()
        self.dirty = False
        try:
            # A crash between save's delete and rename leaves only the tmp.
            path = CACHE_FILE if xbmcvfs.exists(CACHE_FILE) else CACHE_FILE + ".tmp"
            f = xbmcvfs.File(path)
            try:
                text = f.read()
            finally:
                f.close()
            if text:
                data = json.loads(text)
                if not isinstance(data, dict) or data.get("version") != CACHE_VERSION:
                    log("cache file has another format, ignoring it", xbmc.LOGINFO)
                else:
                    items = data.get("items")
                    if isinstance(items, dict):
                        self.items.update(
                            (k, tuple(v)) for k, v in items.items()
                            if isinstance(v, (list, tuple)) and len(v) == 2
                            and all(isinstance(c, str) for c in v))
        except Exception as e:
            log(f"cache load failed: {e}", xbmc.LOGWARNING)

    def get(self, url):
        pair = self.items.get(url)
        if pair:
            self.items.move_to_end(url)
        return pair

    def put(self, url, pair):
        self.items[url] = pair
        self.items.move_to_end(url)
        while len(self.items) > CACHE_MAX:
            self.items.popitem(last=False)
        self.dirty = True

    def save(self):
        if not self.dirty:
            return
        try:
            xbmcvfs.mkdirs(CACHE_DIR)
            tmp = CACHE_FILE + ".tmp"
            f = xbmcvfs.File(tmp, "w")
            try:
                ok = f.write(json.dumps({"version": CACHE_VERSION, "items": self.items}))
            finally:
                f.close()
            if not ok:
                xbmcvfs.delete(tmp)
                log("cache write failed", xbmc.LOGWARNING)
                return
            # Kodi on Windows logs errors when rename hits an existing file.
            if xbmcvfs.exists(CACHE_FILE):
                xbmcvfs.delete(CACHE_FILE)
            if not xbmcvfs.rename(tmp, CACHE_FILE):
                log("cache rename failed", xbmc.LOGWARNING)
                return
            self.dirty = False
        except Exception as e:
            log(f"cache save failed: {e}", xbmc.LOGWARNING)


class WindowFile:
    """The open window's xml file, whatever dialog is over it. Never newer than
    the art read after it: under a dialog, whose own the batch reads, it is what
    we found a tick ago."""

    def __init__(self):
        self.file = ""

    def read(self):
        if not reads.cond("System.HasVisibleModalDialog"):
            file = reads.label(WINDOW_KEY)
            # A dialog that closed as the batch was read still names itself.
            if not (self.file and file.startswith("Dialog")):
                self.file = file
            return self.file
        last = self.file
        self.file = xbmc.getInfoLabel(f"Window({xbmcgui.getCurrentWindowId()}).Property(xmlfile)")
        return last or self.file


def item_label():
    """The info dialog's item, else the hero's slide while the hero or the bar
    has focus over slides, the guide's selected programme, else the focused
    item. The containers named here read through a dialog over them; the
    plain focused item and the guide's programme may not under a modal
    dialog, so the caller keeps the art it has then (KEEP_ART)."""
    if reads.cond(INFO_DIALOGS):
        return "ListItem"
    if reads.cond(PVR_GUIDES):
        # The guide's Container(50).ListItem is the channel, with what airs
        # now; plain ListItem is the selected programme, wherever the focus is.
        return "ListItem"
    if reads.cond(PVR_WINDOWS):
        addons = reads.cond(f"!String.IsEmpty(Window.Property({PROP_PVR_ADDONS}))")
        return f"Container({ADDON_CHANNELS if addons else CHANNEL_VIEW}).ListItem"
    if reads.cond(PVR_LISTS):
        return f"Container({CHANNEL_VIEW}).ListItem"
    if reads.cond(f"Window.IsActive(home) + {HERO_SHOWN}"):
        return "Container(3001).ListItem"
    return FOCUSED_ITEM


def item_art(item):
    """An item's art along ART_CHAIN, without blanks, repeats or the
    skin's default icons, which Kodi never caches, and its label and database
    id. The first of the art is always the fanart, empty without one; a
    channel's stands in with its programme's picture."""
    label, dbid, event, *urls = reads.labels(
        [f"{item}.Label", f"{item}.DBID", f"{item}.EpgEventIcon",
         *(f"{item}.Art({kind})" for kind in ART_CHAIN)])
    found = []
    for kind, url in zip(ART_CHAIN, urls):
        if kind == "fanart" and not url:
            url = event
        if url and ("/" in url or "\\" in url) and url not in found:
            found.append(url)
        elif kind == "fanart":
            found.append("")
    return tuple(found), (label, dbid)


def colours_of(store, url):
    """The pair for url and how long it took ("cache" from the store), or None
    when Kodi hasn't cached it."""
    if cached_path(url):
        pair = store.get(url)
        if pair:
            return pair, "cache"
    started = time.monotonic()
    data = cached_texture(url)
    if data is None:
        return None
    pair = pair_from_bytes(data)
    ms = round((time.monotonic() - started) * 1000)
    store.put(url, pair)
    log(f"{ms} ms {pair[0]} {pair[1]} {url[-60:]}")
    return pair, str(ms)


def publish(pair, ms, url):
    """A visible backdrop crossfades to the idle slot. Before our first publish,
    or after a skin reload wipes our properties, it is hidden: we fill the
    active slot, so it fades in once, already showing the new art. The fanart
    has slots of its own: one that stays while its colours arrive, as for a
    picture still downloading, mustn't fade out and in again."""
    win = xbmcgui.Window(HOME_WINDOW_ID)
    active = win.getProperty(PROP_SLOT) or "A"   # the skin shows A while it's empty
    if win.getProperty(PROP_BACKDROP):
        slot = "B" if active == "A" else "A"
    else:
        slot = active
    win.setProperty(f"Next.Bias.{slot}", pair[0])
    win.setProperty(f"Next.Bias2.{slot}", pair[1])
    fanart_slot = win.getProperty(PROP_FANART_SLOT) or "A"
    if win.getProperty(PROP_BACKDROP) and win.getProperty(f"Next.Fanart.{fanart_slot}") != url:
        fanart_slot = "B" if fanart_slot == "A" else "A"
    win.setProperty(f"Next.Fanart.{fanart_slot}", url)
    win.setProperty(PROP_MS, ms)
    win.setProperty(PROP_BACKDROP, "1")
    win.setProperty(PROP_SLOT, slot)
    win.setProperty(PROP_FANART_SLOT, fanart_slot)


class Monitor(xbmc.Monitor):
    def __init__(self, auto, sun, copies_library):
        super().__init__()
        self.auto = auto
        self.sun = sun
        self.copies_library = copies_library
        self.channel = playing_channel.PlayingChannel()
        self.library_changed = 0.0   # monotonic time of the last library event
        self.titles_changed = False  # since the last bump, an event that can change titles
        self.lock = threading.Lock()  # onNotification runs on another thread
        self.actions = []

    def onSettingsChanged(self):
        self.auto.poke()
        self.sun.poke()

    def onNotification(self, sender, method, data):
        if method in LIBRARY_EVENTS:
            self.copies_library.set()
            with self.lock:
                self.library_changed = time.monotonic()
                if changes_titles(method, data):
                    self.titles_changed = True
        elif method in playing_channel.EVENTS:
            self.channel.note(method, data)
        elif sender == ADDON_ID and method == skin_switch.LOADED:
            skin_switch.loaded()
        elif sender == ADDON_ID and method == "Other.jump":
            self.actions.append(["jump", data])   # from the skin, whose NotifyAll can't quote a list
        elif sender == ADDON_ID and method == "Other.run":
            try:
                args = json.loads(data)
            except ValueError:
                args = None
            if isinstance(args, list) and all(isinstance(a, str) for a in args):
                self.actions.append(args)


def logo_size(shape):
    """The info panel's box height for a logo's shape, empty when unknown."""
    if not shape:
        return ""
    for least, size in LOGO_SIZES:
        if shape >= least:
            return size
    return LOGO_SIZE_SQUARE


def run_actions(monitor):
    """Script actions sent as JSONRPC.NotifyAll {"sender": ADDON_ID,
    "message": "run", "data": [action, arg]}: Addons.ExecuteAddon now reaches
    the plugin entry, which runs nothing."""
    while monitor.actions:
        args = monitor.actions.pop(0)
        try:
            importlib.reload(accent)    # a sync may have changed either
            importlib.reload(default)
            default.main(["default.py", *args])
        except Exception as e:
            log(f"action {args!r} failed: {e}", xbmc.LOGWARNING)


class InfoLogo:
    """Measures the clearlogo of the item the info panel or the info dialog
    shows, as the hero's are, and publishes its url once decided, with the
    verdict: light mode inks a light logo, draws a soft shadow behind a mixed
    one and keeps a coloured one's colours, and the info panel sizes its box
    by the logo's shape. The skin shows the logo only while the url is its
    item's, so a verdict never outlives its logo and a new logo never shows the
    old one's state. The box size is left as it stands until the shape is
    known, so the panel reflows at most once per logo. Verdicts are cached,
    so a logo seen before shows at once."""

    def __init__(self):
        self.url = None
        self.seen_at = 0.0
        self.decided = False
        self.ink = False
        self.shadow = ""
        self.size = ""
        self.tries = 0
        self.next_try = 0.0
        self.key = None
        self.gone_at = None

    def tick(self, win, now):
        if reads.cond(INFO_ON_TOP):
            item = "ListItem"
        elif reads.cond(LIBRARY_ON_TOP):
            item = "Container.ListItem"
        else:
            self.gone_at = None
            return
        label, dbid, dbtype, own, show = reads.labels(
            [f"{item}.{field}" for field in ("Label", "DBID", "DBType", "Art(clearlogo)",
                                             "Art(tvshow.clearlogo)")])
        # In Kodi's hop from a context menu to its submenu (Manage...) no modal
        # dialog is up, yet the focused item reads empty: an item without a
        # label is no item, so we leave the logo standing.
        if not label:
            self.gone_at = None
            return
        key = (label, dbid)
        url = show if dbtype in ("episode", "season") else own
        # And on the hop back the same item reads without its art for a moment:
        # its logo stands unless the art stays gone.
        if not url and self.url and key == self.key:
            if self.gone_at is None:
                self.gone_at = now
            if now - self.gone_at < LOGO_GONE_S:
                return
        self.gone_at = None
        self.key = key
        if url != self.url:
            self.url, self.seen_at, self.decided = url, now, False
            self.tries, self.next_try = 0, 0.0
            win.clearProperty(PROP_INFO_LOGO)
        if not url:
            return
        if self.decided and reads.prop(win, PROP_INFO_LOGO) != url:
            self.publish(win, self.ink, self.shadow, self.size)    # a skin reload wiped our properties
        if not url.startswith(logos.MEASURED):
            if not self.decided:           # never measured: nothing to wait for
                self.publish(win, False, "", "")
            return
        if self.tries < LOGO_RETRIES and now >= self.next_try:
            self.tries += 1
            self.next_try = now + LOGO_RETRY_S
            known = logos.info_verdict(url)
            if known is not None:
                verdict, shadow, shape = known
                size = logo_size(shape)
                if size:
                    self.tries = LOGO_RETRIES
                elif self.tries < LOGO_RETRIES:
                    size = None            # no shape yet: keep trying for it
                ink = verdict == logo_verdict.LIGHT
                if not self.decided or (ink, shadow) != (self.ink, self.shadow) or size is not None:
                    self.publish(win, ink, shadow, size)
                return
            if self.tries == LOGO_RETRIES:     # no verdict to come: settle on the default box
                self.publish(win, False, "", "")
                return
        if not self.decided and now - self.seen_at >= LOGO_HOLD_S:
            self.publish(win, False, "", None)

    def publish(self, win, ink, shadow, size):
        """The ink, shadow and size before the url: the skin reads them once
        the url matches. A size of None leaves the box as it stands."""
        if ink:
            win.setProperty(PROP_INFO_LOGO_INK, "1")
        else:
            win.clearProperty(PROP_INFO_LOGO_INK)
        if shadow:
            win.setProperty(PROP_INFO_LOGO_SHADOW, shadow)
        else:
            win.clearProperty(PROP_INFO_LOGO_SHADOW)
        if size:
            win.setProperty(PROP_INFO_LOGO_SIZE, size)
        elif size is not None:
            win.clearProperty(PROP_INFO_LOGO_SIZE)
        else:
            size = win.getProperty(PROP_INFO_LOGO_SIZE)
        win.setProperty(PROP_INFO_LOGO, self.url)
        self.decided, self.ink, self.shadow, self.size = True, ink, shadow, size


class InfoResume:
    """Publishes the video info dialog's resume point as a clock, once per
    opening: the skin's Resume pill reads it while the path matches. A new
    item clears the last one's first, and a failed lookup is retried."""

    def __init__(self):
        self.key = None
        self.next_try = 0.0

    def tick(self, win, now):
        if not reads.cond("Window.IsActive(movieinformation) + ListItem.IsResumable"):
            self.key = None
            return
        kind, dbid, path = reads.labels(("ListItem.DBType", "ListItem.DBID", "ListItem.FileNameAndPath"))
        key = (kind, dbid, path)
        if key == self.key or now < self.next_try:
            return
        win.clearProperty(PROP_INFO_RESUME)
        win.clearProperty(PROP_INFO_RESUME_PATH)
        if kind not in RESUME_DETAILS or not dbid.isdigit():
            self.key = key
            return
        method, id_key, result = RESUME_DETAILS[kind]
        self.next_try = now + RETRY_S    # until the lookup succeeds
        details = recent.rpc(method, {id_key: int(dbid), "properties": ["resume"]})[result]
        self.key = key
        position = (details.get("resume") or {}).get("position", 0)
        if position:
            win.setProperty(PROP_INFO_RESUME, clock(position))
            win.setProperty(PROP_INFO_RESUME_PATH, path)
        else:
            win.clearProperty(PROP_INFO_RESUME)
            win.clearProperty(PROP_INFO_RESUME_PATH)


def show_cast_path(title, year):
    """The actors node grouped from a query for the show by title, and by
    year when known, so a remake of the same name stays apart."""
    rules = [{"field": "title", "operator": "is", "value": [title]}]
    if year:
        rules.append({"field": "year", "operator": "is", "value": [str(year)]})
    xsp = {"type": "tvshows", "group": {"type": "actors"}, "rules": {"and": rules}}
    return "videodb://tvshows/actors/?xsp=" + urllib.parse.quote(json.dumps(xsp), safe="")


def group_key(path):
    """A channel group's path as both lists name it, so the group on show
    matches its row in the group list: decoded, without the query, the
    trailing slash or the client id (pvr://channels/tv/News@1/ is News)."""
    path = urllib.parse.unquote(path.split("?")[0]).rstrip("/")
    head, at, client = path.rpartition("@")
    return head if at and client.lstrip("-").isdigit() else path


class GroupFollower:
    """Switches the channels or guide window to the group list's selection
    once it holds (see GROUP_SETTLE_S), each selection once."""

    def __init__(self):
        self.seen = None      # the selected group's path, and since when
        self.seen_at = 0.0
        self.sent = None      # the path we last switched to
        self.sent_at = None   # while our Right's property may still be set
        self.window = None

    def tick(self, now):
        if self.sent_at is not None and now - self.sent_at >= GROUP_SYNC_CLEAR_S:
            xbmcgui.Window(self.window).clearProperty(PROP_GROUP_SYNC)
            self.sent_at = None
        if not reads.cond(GROUP_FOCUSED):
            self.seen = self.sent = None
            return
        # The guide's grid has no folder path; its items carry the group's.
        path, folder, item_path = reads.labels(
            (f"Container({GROUP_LIST}).ListItem.FolderPath", f"Container({CHANNEL_VIEW}).FolderPath",
             f"Container({CHANNEL_VIEW}).ListItem.Path"))
        shown = folder or item_path
        item, current = group_key(path), group_key(shown)
        if not item or item == current or item == self.sent:
            self.seen = None
            return
        if item != self.seen:
            self.seen, self.seen_at = item, now
            return
        if (now - self.seen_at < GROUP_SETTLE_S or self.sent_at is not None
                or reads.cond(f"Container({CHANNEL_VIEW}).IsUpdating")):
            return
        self.window = xbmcgui.getCurrentWindowId()
        xbmcgui.Window(self.window).setProperty(PROP_GROUP_SYNC, "1")
        # Focus may have left the list since the check above; a Right sent
        # then would land elsewhere, so the last look comes just before it.
        if not xbmc.getCondVisibility(GROUP_FOCUSED):
            xbmcgui.Window(self.window).clearProperty(PROP_GROUP_SYNC)
            return
        log(f"group follower: {path} over {shown}")
        xbmc.executebuiltin("Action(Right)")
        self.sent, self.sent_at = item, now


class InfoShowCast:
    """Publishes a season's show cast path while the video info dialog shows
    a season, once per season; a failed lookup is retried."""

    def __init__(self):
        self.key = None
        self.next_try = 0.0

    def tick(self, win, now):
        if not reads.cond(
                "Window.IsActive(movieinformation) + String.IsEqual(ListItem.DBType,season)"):
            self.key = None
            return
        dbid = reads.label("ListItem.DBID")
        if dbid == self.key or now < self.next_try or not dbid.isdigit():
            return
        win.clearProperty(PROP_INFO_SHOW_CAST)
        win.clearProperty(PROP_INFO_SHOW_CAST_FOR)
        self.next_try = now + RETRY_S    # until the lookup succeeds
        season = recent.rpc("VideoLibrary.GetSeasonDetails",
                            {"seasonid": int(dbid), "properties": ["tvshowid"]})["seasondetails"]
        show = recent.rpc("VideoLibrary.GetTVShowDetails",
                          {"tvshowid": season["tvshowid"], "properties": ["title", "year"]})["tvshowdetails"]
        self.key = dbid
        if show.get("title"):
            win.setProperty(PROP_INFO_SHOW_CAST, show_cast_path(show["title"], show.get("year")))
            win.setProperty(PROP_INFO_SHOW_CAST_FOR, dbid)


def first_pill():
    """The bar's first section that always shows, in our skin settings' order."""
    return bar.first_pill(bar_ui.saved())


def bump_recent(monitor):
    """Bumps the recent stamp once library events go quiet; True when one of
    them can have changed the titles the keyboard suggests."""
    with monitor.lock:
        changed = monitor.library_changed
        if not changed or time.monotonic() - changed < LIBRARY_QUIET_S:
            return False
        monitor.library_changed = 0.0
        titles = monitor.titles_changed
        monitor.titles_changed = False
    xbmcgui.Window(HOME_WINDOW_ID).setProperty(PROP_RECENT, str(int(time.time() * 1000)))
    log("library changed, recent feeds reload")
    return titles


def await_skin(monitor):
    """Until our skin is loaded, if it is the one in use. An update of both
    add-ons starts us while the old skin is gone and the new one not yet in,
    and every skin setting then reads empty: taken as the user's, that would
    write defaults over their own. False when Kodi ends first."""
    while xbmc.getSkinDir() == SKIN and not xbmc.getInfoLabel(SKIN_LOADED):
        if monitor.waitForAbort(SKIN_POLL_S):
            return False
    return True


def main():
    auto = AUTO
    menu_anchor.clear()   # a context-menu run killed mid-menu (menu_anchor.py)
    Cover().start()
    if not await_skin(xbmc.Monitor()):
        return
    try:
        default.refresh_accent()   # variants written by an older version, or none yet
    except Exception as e:
        log(f"accent refresh failed: {e}", xbmc.LOGWARNING)
    sun = SunPanel()
    live = LiveTimes()
    channels = Refresher()
    armed = menu_anchor.Armed()
    bar_order = bar_ui.Follower()
    copies = small_copies.Follower()
    copies.start()
    games = GameClients()
    weather = Weather()
    titles = Titles()
    monitor = Monitor(auto, sun, copies.library)
    store = Store()
    win = xbmcgui.Window(HOME_WINDOW_ID)
    seen = None          # the art we are tracking, from item_art
    seen_key = None      # whose art it is, as label and database id
    blank_at = None      # when the focused item first read blank (ART_GONE_S)
    seen_at = 0.0
    tries = 0
    next_try = 0.0
    done = True
    shown = None         # the pair and fanart in the active slot
    pending = FanartPending()
    glows = Glows()
    plots = Plots()
    plots_failed = False  # the last tick's did, and we said so
    art_pending = ArtPending()
    art_settled = ArtSettled()
    search_fit = SearchFit()
    page_row = PageRow()
    window_file = WindowFile()
    wheel.start()
    touch.start()
    last_pub = 0.0
    last_save = time.monotonic()
    hero_empty_at = None  # when focus was first seen on an empty hero
    info_logo = InfoLogo()
    info_resume = InfoResume()
    info_show_cast = InfoShowCast()
    favourite_details = FavouriteDetails()
    groups = GroupFollower()
    off_stranded_at = None  # when focus was first seen on the hidden message's button
    # The feeds Home asked for while we were off failed, or went stale, and only
    # a new stamp reloads them. On a later start in the session we always bump;
    # on the first, only for an idle empty hero, as a hero that is loading or
    # has slides needs nothing.
    if xbmc.getSkinDir() == SKIN:
        restarted = bool(win.getProperty(PROP_STARTED))
        if restarted or xbmc.getCondVisibility(f"Window.IsActive(home) + {HERO_IDLE_EMPTY}"):
            win.setProperty(PROP_RECENT, str(int(time.time() * 1000)))
            log("started again or on an empty hero, recent feeds reload")
    win.setProperty(PROP_STARTED, "1")
    zoom_reset = False    # Kodi's zoom is 0 since our skin came into use
    zoom_failed = False   # the reset failed, and we said so
    language_seen = None  # System.Language when fontset.follow last ran
    fontset_failed = False  # it failed, and we said so

    while True:
        # Asked again after the batch, and below before the reads that can miss it:
        # under another skin, or while ours loads, a tick reads nothing of the
        # windows.
        ours = skin_switch.ours()
        if skin_switch.holding():
            # Queued for Kodi's main thread, so even this reads nothing.
            xbmc.executebuiltin(f"SetProperty({PROP_RUNNING},1,home)")
            if monitor.waitForAbort(HOLD_S):
                break
            continue
        asking = reads.refresh() if ours else 0.0
        ours = ours and skin_switch.ours()   # the batch waits for Kodi's frames
        if ours and reads.cond(wheel.POINTER):
            wheel.pointer_shown()
        if reads.wiped(win, PROP_RUNNING):   # set here, as a skin reload wipes it
            win.setProperty(PROP_RUNNING, "1")
        try:
            # System.Language names the language Kodi has loaded: reading it is
            # cheap, and fontset.follow reads the setting only when it changes.
            if ours:
                language = reads.label("System.Language")
                if language != language_seen:
                    language_seen = language
                    fontset.follow()
                    fontset_failed = False
        except Exception as e:
            language_seen = None   # try again next tick
            if not fontset_failed:
                log(f"fontset follow failed: {e}", xbmc.LOGWARNING)
            fontset_failed = True
        try:
            if ours:
                bar_order.tick()    # the installed bar include holds the saved order
        except Exception as e:
            log(f"bar sync failed: {e}", xbmc.LOGWARNING)
        try:
            if ours:   # early in the tick: the panel waits for it
                plots.tick(win)
                plots_failed = False
        except Exception as e:
            if not plots_failed:
                log(f"plot lines failed: {e!r}", xbmc.LOGWARNING)
            plots_failed = True
        # The helper starts before the skin is chosen, so this isn't only at start.
        try:
            if not ours:
                zoom_reset = zoom_failed = False
            elif not zoom_reset:
                look.reset_zoom()
                zoom_reset = True
                zoom_failed = False
        except Exception as e:
            if not zoom_failed:
                log(f"zoom reset failed: {e}", xbmc.LOGWARNING)
            zoom_failed = True
        try:
            if ours:   # it reads our skin's settings
                auto.tick()
        except Exception as e:
            log(f"auto mode failed: {e}", xbmc.LOGWARNING)
        try:
            if ours:   # the sentences are our skin's strings
                sun.tick(auto.mode)
        except Exception as e:
            log(f"sun panel failed: {e}", xbmc.LOGWARNING)
        try:
            if ours:
                live.tick()
        except Exception as e:
            log(f"live times failed: {e}", xbmc.LOGWARNING)
        try:
            if ours:   # the picks are our skin's strings
                channels.tick()
        except Exception as e:
            log(f"channels failed: {e}", xbmc.LOGWARNING)
        try:
            if ours:
                ROWS.tick(win, time.monotonic())
                monitor.channel.tick(win)
        except Exception as e:
            log(f"row counts failed: {e}", xbmc.LOGWARNING)
        try:
            if ours:
                games.tick()
        except Exception as e:
            log(f"game clients failed: {e}", xbmc.LOGWARNING)
        try:
            if ours:
                weather.tick(time.monotonic())
        except Exception as e:
            log(f"weather failed: {e}", xbmc.LOGWARNING)
        try:
            if ours:
                armed.tick(win)     # the card of a menu Kodi opens (menu_anchor.py)
        except Exception as e:
            log(f"armed menu note failed: {e}", xbmc.LOGWARNING)
        try:
            if ours:
                keymap.install()
            else:
                keymap.remove()
        except Exception as e:
            log(f"keymap failed: {e}", xbmc.LOGWARNING)
        ours = ours and skin_switch.ours()
        if not ours:
            wait = IDLE_S
            art_pending.clear(win)
        elif not reads.cond(FOLLOWED):
            wait = AWAY_S
            art_pending.clear(win)
            if reads.still(f"{LAUNCHER} + {MINI_STRANDED}"):
                xbmc.executebuiltin(f"SetFocus({MY_ADDONS})")
        else:
            wait = POLL_S
            now = time.monotonic()
            home = reads.cond("Window.IsActive(home)")
            page_row.tick(win)
            if home and reads.cond(HERO_EMPTY):
                if hero_empty_at is None:
                    hero_empty_at = now
                elif now - hero_empty_at >= HERO_EMPTY_S and reads.still(HERO_EMPTY):
                    hint = xbmc.getCondVisibility(f"Control.IsVisible({HOME_HINT})")
                    xbmc.executebuiltin(f"SetFocus({HINT_BUTTON if hint else first_pill()})")
                    hero_empty_at = None
            else:
                hero_empty_at = None
            if reads.still(MINI_STRANDED):
                if reads.cond(PVR_WINDOWS):
                    view = GROUP_LIST
                elif reads.cond(PVR_LISTS):
                    view = CHANNEL_VIEW
                else:
                    view = LIBRARY_VIEW
                xbmc.executebuiltin(f"SetFocus({SEARCH if home else view})")
            if home and reads.still(HINT_STRANDED):
                xbmc.executebuiltin(f"SetFocus({first_pill()})")
            if home and reads.still(OFF_STRANDED):
                if reads.cond(HERO_HAS_SLIDES):
                    xbmc.executebuiltin(f"SetFocus({HERO_GROUP})")
                    off_stranded_at = None
                elif not reads.cond(HOME_SETTLED):
                    off_stranded_at = None
                elif off_stranded_at is None:
                    off_stranded_at = now
                elif now - off_stranded_at >= HERO_EMPTY_S:
                    hint = xbmc.getCondVisibility(f"Control.IsVisible({HOME_HINT})")
                    xbmc.executebuiltin(f"SetFocus({HINT_BUTTON if hint else first_pill()})")
                    off_stranded_at = None
            else:
                off_stranded_at = None
            try:
                info_logo.tick(win, now)
            except Exception as e:
                log(f"info logo failed: {e}", xbmc.LOGWARNING)
            try:
                info_resume.tick(win, now)
            except Exception as e:
                log(f"info resume failed: {e}", xbmc.LOGWARNING)
            try:
                info_show_cast.tick(win, now)
            except Exception as e:
                log(f"info show cast failed: {e}", xbmc.LOGWARNING)
            try:
                favourite_details.tick(win)
            except Exception as e:
                log(f"favourite details failed: {e}", xbmc.LOGWARNING)
            try:
                groups.tick(now)
            except Exception as e:
                log(f"group follower failed: {e}", xbmc.LOGWARNING)
            try:
                art_pending.tick(win, now)
            except Exception as e:
                log(f"art pending failed: {e}", xbmc.LOGWARNING)
            try:
                search_fit.tick(win)
            except Exception as e:
                log(f"search fit failed: {e}", xbmc.LOGWARNING)
            # The focused item reads empty under a modal dialog (KEEP_ART), and
            # the guide's plain ListItem can read a dialog's own list, so the
            # backdrop keeps the item it shows; the other reads in
            # item_label() name their container and still read.
            item = item_label()
            focused = item == FOCUSED_ITEM
            window = window_file.read()
            held = False     # the item can't be read, and we keep the last one's art
            key = None
            if (seen is not None
                    and (focused or reads.cond(PVR_GUIDES))
                    and reads.cond(KEEP_ART)):
                art = seen
                held = True
            else:
                art, key = item_art(item)
                if not focused:
                    key = None
            if key is not None and any(art):
                seen_key = key     # on every read: siblings can share one art tuple
                blank_at = None
            elif (key is not None and seen is not None and any(seen)
                    and (not key[0] or key == seen_key)):
                if blank_at is None:
                    blank_at = now
                if now - blank_at < ART_GONE_S:
                    art = seen
                    held = True
            else:
                blank_at = None
            if art != seen:
                seen, seen_at, tries, next_try, done = art, now, 0, 0.0, False
            elif done and shown is not None and reads.wiped(win, PROP_SLOT):
                done = False     # a skin reload wiped our properties
                shown = None
            elif (not done and now - seen_at >= SETTLE_S and now >= next_try
                  and now - last_pub >= FADE_S
                  and not reads.cond("Container.Scrolling")):
                # The first cached art with a hue gives the colours; the store
                # keeps hueless results too, so none is measured twice. While
                # art ahead of it is uncached we publish the best pair so far
                # and look again: the backdrop shows an uncached fanart, which
                # makes Kodi cache it, and the views load the rest.
                fanart = art[0]
                found = None
                waiting = False
                for url in art:
                    if not url:
                        continue
                    try:
                        found = colours_of(store, url)
                        waiting = waiting or found is None
                    except Exception as e:
                        log(f"extract failed for {url[-60:]}: {e}", xbmc.LOGWARNING)
                        found = None
                    if found and found[0] != NO_HUE:
                        break
                    found = None     # uncached, failed or no hue: try the next
                tries += 1
                done = not waiting or tries >= RETRIES
                if not done:
                    next_try = now + RETRY_S
                pair, ms = found or (DEFAULT_PAIR, "default")
                if (pair, fanart) != shown:
                    # The flag first: it fades the slot's fanart out, so the
                    # flip never shows the slot's last picture.
                    pending.shown(win, fanart, time.monotonic())
                    glows.show(win, pair)
                    publish(pair, ms, fanart)
                    shown = (pair, fanart)
                    last_pub = time.monotonic()
            if shown is not None:
                glows.tick(win, shown[0])
            # After the publish, so the skin never shows the last window's fanart.
            if (not held and shown is not None and shown[1] == art[0]
                    and reads.prop(win, PROP_BACKDROP_IN) != window):
                win.setProperty(PROP_BACKDROP_IN, window)

        try:
            if ours:
                loading = reads.cond(LOADING)    # each time, so it stays in the batch
                busy = art_pending.flagged or art_pending.unsure or loading
                art_settled.tick(win, time.monotonic(), busy)
            else:
                art_settled.clear(win)
        except Exception as e:
            log(f"art settled failed: {e}", xbmc.LOGWARNING)
        try:
            if ours:
                landed = pending.tick(win, time.monotonic())
                # A fanart that landed after our retries was never measured:
                # look again, so the glows take its colours.
                if (landed and done and shown is not None
                        and seen and seen[0] == landed):
                    tries, next_try, done = 0, 0.0, False
            else:
                pending.clear(win)   # another skin: nothing drifts, and nothing to look for
        except Exception as e:
            log(f"fanart pending failed: {e}", xbmc.LOGWARNING)
        reads.direct()   # for the actions, and what Kodi calls while we wait
        run_actions(monitor)
        if bump_recent(monitor):
            titles.refresh()
        try:
            titles.tick()
        except Exception as e:
            log(f"titles failed: {e}", xbmc.LOGWARNING)
        since_save = time.monotonic() - last_save
        if (since_save >= SAVE_EVERY_S
                or (store.dirty and wait != POLL_S and since_save >= IDLE_SAVE_MIN_S)):
            store.save()
            last_save = time.monotonic()
        pause = max(wait - asking, WAIT_MIN_S)   # so ticks keep their pace
        if not ours:
            if monitor.waitForAbort(pause):
                break
        elif reads.rest(monitor, pause, lambda: (monitor.actions or art_pending.flagged
                                                 or art_pending.unsure
                                                 or (wait == POLL_S and not done))):
            break

    try:
        keymap.remove()   # the helper is off, or being removed
    except Exception as e:
        log(f"keymap removal failed: {e}", xbmc.LOGWARNING)
    channels.stop()
    store.save()


def run():
    win = xbmcgui.Window(HOME_WINDOW_ID)
    try:
        main()
    finally:
        for prop in (PROP_RUNNING, PROP_FANART_PENDING, PROP_ART_PENDING,
                     PROP_INFO_LOGO, PROP_INFO_LOGO_INK, PROP_INFO_LOGO_SHADOW,
                     PROP_INFO_LOGO_SIZE, playing_channel.PROP):
            win.clearProperty(prop)


if __name__ == "__main__":
    run()
