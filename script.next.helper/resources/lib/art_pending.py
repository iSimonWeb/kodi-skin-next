# SPDX-License-Identifier: GPL-2.0-only
"""Whether a card on screen is still waiting for its art. A sweep runs under
the art of every card while Next.Art.Pending is set (skin NextCard), and the
art covers it once it lands. Kodi has no signal for an image landing, so we
look in its texture cache for the art each visible card of the focused
container shows, as the skin picks it (NextPosterArt and its siblings). The
flag also holds back naming the window settled (art_settled)."""
import xbmc

from resources.lib import textures

PROP_ART_PENDING = "Next.Art.Pending"
PENDING_S = 1.0        # between looks while art is pending
PENDING_MAX_S = 60     # art that never lands stops being waited for
BLANK_S = 1.0          # how long a card with no art may still be getting it
KNOWN_MAX = 2000       # cached and given-up URLs we remember before starting over

# What each card shape shows, as the skin's variables pick it: poster,
# landscape and square are Home's (Includes_Next.xml), grid_* the library
# grid's (Includes_NextLibraryViews.xml), thumb and icon its other cards.
POSTER, GRID_POSTER = "poster", "grid_poster"
LANDSCAPE, GRID_LANDSCAPE = "landscape", "grid_landscape"
SQUARE, THUMB, ICON = "square", "thumb", "icon"

# Kodi draws, and so loads art for, only the items on screen; we look at as
# many from the first one shown as fit, a partly shown one included. Home's
# rows: the list's width over the row's item width, rounded up.
HOME_ROW_WIDTH = 1824
HOME_ROWS = {2100: (LANDSCAPE, 448), 2200: (POSTER, 264), 2300: (LANDSCAPE, 448),
             2400: (LANDSCAPE, 448), 2500: (SQUARE, 298), 2600: (LANDSCAPE, 448),
             2700: (SQUARE, 298)}
# The library grid (NextGridView): its columns times its rows, the last
# partly shown. Its layouts in the skin's order, the first that holds wins:
# condition, shape, the card the skin draws, and the cell's size.
GRID = 5100
GRID_WIDTH, GRID_HEIGHT = 1080, 928
GRID_PICTURES = "Window.IsActive(pictures) + Container.Content(images)"
GRID_GAMES = "Window.IsActive(games) + Container.Content(games)"
GRID_MUSIC = "Container.Content(artists) | Container.Content(albums) | Container.Content(songs)"
GRID_LANDSCAPE_SHOWN = ("Container.Content(episodes) | Container.Content(videos)"
                        " | [Container.Content(musicvideos) + !Skin.HasSetting(show_musicvideoposter)]")
GRID_LAYOUTS = (
    (GRID_PICTURES, THUMB, "NextPictureCard", (448, 345)),
    ("Window.IsActive(favouritesbrowser)", ICON, "NextAddonCard", (264, 360)),
    (GRID_GAMES, ICON, "NextAddonCard", (264, 360)),
    ("Container.Content(addons)", ICON, "NextAddonCard", (264, 360)),
    (GRID_MUSIC, THUMB, "NextMusicCard", (264, 360)),
    (f"![{GRID_LANDSCAPE_SHOWN}]", GRID_POSTER, "NextPosterCard", (264, 444)),
    (GRID_LANDSCAPE_SHOWN, GRID_LANDSCAPE, "NextLandscapeCard", (448, 345)),
)
SPOILERS = "System.Setting(hideunwatchedepisodethumbs)"


def _ceil_div(a, b):
    return -(-a // b)


def followed():
    """The focused container's id, its shape and how many items it shows, or
    None when it isn't one we follow. On Home with focus above the rows, the
    first row shown."""
    cid = xbmc.getInfoLabel("System.CurrentControlId")
    try:
        cid = int(cid)
    except ValueError:
        return None
    home = xbmc.getCondVisibility("Window.IsActive(home)")
    if home and cid not in HOME_ROWS:
        # Focus above the rows (the hero, the bar): the first row shown sits
        # on screen beneath it (its group is the list's id + 10).
        cid = next((r for r in HOME_ROWS if xbmc.getCondVisibility(f"Control.IsVisible({r + 10})")),
                   None)
        if cid is None:
            return None
    if cid in HOME_ROWS and home:
        shape, width = HOME_ROWS[cid]
        return cid, shape, _ceil_div(HOME_ROW_WIDTH, width)
    if cid != GRID:
        return None
    for condition, shape, _card, (w, h) in GRID_LAYOUTS:
        if xbmc.getCondVisibility(condition):
            return cid, shape, (GRID_WIDTH // w) * _ceil_div(GRID_HEIGHT, h)
    return None


def _first(item, kinds):
    for kind in kinds:
        url = xbmc.getInfoLabel(f"{item}.Art({kind})")
        if url:
            return url
    return ""


def card_art(item, shape, spoilers=False):
    """The art the card for item (an info label prefix) shows, "" for none,
    or None for a glyph card, which shows no art."""
    if (xbmc.getCondVisibility(f"{item}.IsParentFolder")
            or xbmc.getInfoLabel(f"{item}.Property(Next.Glyph)")
            or xbmc.getInfoLabel(f"{item}.Property(node.type)") == "target_folder"):
        return None
    if shape in (THUMB, ICON):
        return xbmc.getInfoLabel(f"{item}.Icon" if shape == ICON else f"{item}.Art(thumb)")
    if shape == SQUARE:
        return xbmc.getInfoLabel(f"{item}.Art(thumb)") or xbmc.getInfoLabel(f"{item}.Icon")
    episode = xbmc.getInfoLabel(f"{item}.DBType") == "episode"
    if shape == POSTER:
        if episode:
            return _first(item, ("season.poster",)) or _first(item, ("tvshow.poster",))
        return _first(item, ("poster", "thumb"))
    if shape == GRID_POSTER:
        return _first(item, ("poster", "tvshow.poster", "thumb"))
    # An unwatched episode's Playcount reads empty, which the skin's
    # Integer.IsEqual(ListItem.Playcount,0) takes as 0.
    if (shape == GRID_LANDSCAPE and episode and spoilers
            and xbmc.getInfoLabel(f"{item}.Playcount") in ("", "0")):
        return _first(item, ("tvshow.fanart", "fanart"))   # else the skin's spoiler image
    url = ""
    if episode:
        url = _first(item, ("thumb", "tvshow.landscape", "tvshow.fanart"))
    return url or _first(item, ("landscape", "fanart", "thumb"))


def cacheable(url):
    """Whether Kodi caches url: not the skin's own images, which are plain
    names, nor those it reads in place."""
    return (bool(url) and ("/" in url or "\\" in url)
            and not url.startswith(("special://skin/", "resource://", "special://thumbnails/")))


class ArtPending:
    """Flags the focused container while art on screen isn't cached, looking
    each PENDING_S, and clears the flag once it all is. Art waited for
    PENDING_MAX_S is given up. With nothing pending we look again only when
    the container, its items or its scroll change."""

    def __init__(self):
        self.flagged = False
        self.unsure = False     # a card read no art, which may still be coming
        self.blank_since = None
        self.seen = None        # what the last look saw, to skip looks
        self.next_look = 0.0
        self.since = {}         # pending URL: when we first saw it uncached
        self.cached = set()
        self.given_up = set()

    def _set(self, win, on):
        # Set again when missing: a skin reload wipes Home's properties.
        if on and (not self.flagged or not win.getProperty(PROP_ART_PENDING)):
            win.setProperty(PROP_ART_PENDING, "1")
        elif not on and self.flagged:
            win.clearProperty(PROP_ART_PENDING)
        self.flagged = on

    def clear(self, win):
        self._set(win, False)
        self.seen = None
        self.since = {}
        self.unsure = False
        self.blank_since = None

    def tick(self, win, now):
        """Looks while the flag is set each PENDING_S; with it clear, only
        when the container, its item count or its first shown item changes,
        so art that goes uncached later for the same items waits for that."""
        found = followed()
        if found is None:
            self.clear(win)
            return
        cid, shape, shown = found
        container = f"Container({cid})"
        if xbmc.getCondVisibility(f"{container}.Scrolling"):
            return
        at = f"{container}.ListItemPosition("
        first = f"{at}0)"
        seen = (cid, shape, xbmc.getInfoLabel(f"{container}.NumItems"),
                xbmc.getInfoLabel(f"{first}.Label"), xbmc.getInfoLabel(f"{first}.DBID"))
        if seen == self.seen and (not self.flagged or now < self.next_look):
            return
        self.seen = seen
        self.next_look = now + PENDING_S
        spoilers = shape == GRID_LANDSCAPE and xbmc.getCondVisibility(SPOILERS)
        if len(self.cached) + len(self.given_up) > KNOWN_MAX:
            self.cached.clear()
            self.given_up.clear()
        waiting = {}
        blank = False
        for n in range(shown):
            item = f"{at}{n})"
            if not xbmc.getInfoLabel(f"{item}.Label") and not xbmc.getInfoLabel(f"{item}.Icon"):
                # Past the last item, or a window still opening, whose
                # items don't read yet.
                blank = blank or (n == 0 and seen[2] not in ("", "0"))
                break
            url = card_art(item, shape, spoilers)
            blank = blank or url == ""
            if not cacheable(url) or url in self.cached or url in self.given_up:
                continue
            if textures.cached_path(url):
                self.cached.add(url)
                continue
            started = self.since.get(url, now)
            if now - started >= PENDING_MAX_S:
                self.given_up.add(url)
            else:
                waiting[url] = started
        self.since = waiting
        # A library fills its cards' art after its window shows (Kodi's thumb
        # loader): while a card reads none, for up to BLANK_S, we look again
        # each tick, or its art would never be waited for.
        if not blank or self.blank_since is None or self.blank_since[0] != seen:
            self.blank_since = (seen, now) if blank else None
        self.unsure = blank and now - self.blank_since[1] < BLANK_S
        if self.unsure:
            self.seen = None
        self._set(win, bool(waiting))
