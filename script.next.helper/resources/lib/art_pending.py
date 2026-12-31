# SPDX-License-Identifier: GPL-2.0-only
"""Whether a card on screen is still waiting for its art. While
Next.Art.Pending is set, a sweep runs under the art of each card the landing
slots name (skin NextCard), and the art covers it once it lands. Kodi has no
signal for an image landing, so we look in its texture cache for the art each
visible card of the focused container shows, as the skin picks it
(NextPosterArt and its siblings). The flag also holds back naming the window
settled (art_settled).

Next.Art.Landing.1 to LANDING_SLOTS hold the paths of the cards whose art is
pending, then of those whose art landed within LANDED_HOLD_S: such a card
fades its art in even once the window has settled (NextCardLanding), so art
downloaded later doesn't pop in beside cards whose art was cached. One path
a slot, as the skin can only match a path whole: one can begin another."""
from resources.lib import canvas, reads, small_copies, textures
from resources.lib.small_copies import first_art as _first
from resources.lib.textures import cacheable

PROP_ART_PENDING = "Next.Art.Pending"
PROP_LANDING = "Next.Art.Landing.{}"
LANDING_SLOTS = 18     # the most cards a followed container shows; NextCardLanding's
LANDED_HOLD_S = 0.6    # past the skin's art fade, so a landed card doesn't jump
PENDING_S = 1.0        # between looks while art is pending
PENDING_MAX_S = 60     # art that never lands stops being waited for
# Art that had this long on screen, over all its visits, isn't waited for again
# once its card leaves: a dead link's card would sweep under its icon each time.
RETURN_MAX_S = 5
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
ROW_LEFT = 96     # a row's list runs from here to the canvas's edge
HOME_ROWS = {2100: (LANDSCAPE, 448), 2200: (POSTER, 264), 2300: (LANDSCAPE, 448),
             2400: (LANDSCAPE, 448), 2500: (SQUARE, 298), 2600: (LANDSCAPE, 448),
             2700: (SQUARE, 298)}
# Search's rows (Custom_1107_Search.xml) take Home's cards at Home's width.
SEARCH = "Window.IsActive(1107)"
SEARCH_ROWS = {4100: (POSTER, 264), 4200: (POSTER, 264), 4300: (LANDSCAPE, 448),
               4400: (LANDSCAPE, 448), 4500: (SQUARE, 298), 4600: (SQUARE, 298),
               4700: (SQUARE, 298)}
# The library grid (NextGridView): its columns times its rows, the last
# partly shown. Its layouts in the skin's order, the first that holds wins:
# condition, shape, the card the skin draws, and the cell's size.
GRID = 5100
# On a wider canvas it takes the whole posters more that fit; down, it runs to
# the canvas's bottom.
GRID_WIDTH, GRID_PITCH, GRID_TOP = 1080, 264, 152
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
# The art a wide card tries in turn, an episode's still and its show's first.
STILL_KINDS = ("thumb", "tvshow.landscape", "tvshow.fanart")
LANDSCAPE_KINDS = ("landscape", "fanart", "thumb")
SPOILERS = "System.Setting(hideunwatchedepisodethumbs)"
# What card_art reads of an item, beside its art, and what ArtPending does.
CARD_LABELS = ("Label", "Icon", "FolderPath", "DBType", "DBID", "Playcount", "Property(Next.Glyph)",
               "Property(node.type)", "Property(Next.Wide)")
CARD_ART = {
    THUMB: ("thumb",), ICON: (), SQUARE: ("thumb",),
    POSTER: ("season.poster", "tvshow.poster", "poster", "thumb"),
    GRID_POSTER: ("poster", "tvshow.poster", "thumb"),
    LANDSCAPE: STILL_KINDS + LANDSCAPE_KINDS[:2],
    GRID_LANDSCAPE: STILL_KINDS + LANDSCAPE_KINDS[:2],
}
IN_PLUGIN = "String.StartsWith(Container.FolderPath,plugin://)"


def _ceil_div(a, b):
    return -(-a // b)


def grid_count(size, w, h):
    """How many w by h cells the library grid shows on a canvas of size."""
    width = GRID_WIDTH + (size[0] - canvas.BASE[0]) // GRID_PITCH * GRID_PITCH
    return (width // w) * _ceil_div(size[1] - GRID_TOP, h)


def followed():
    """The focused container's id, its shape and how many items it shows, or
    None when it isn't one we follow. On Home or Search with focus above the
    rows, the first row shown."""
    cid = reads.label("System.CurrentControlId")
    try:
        cid = int(cid)
    except ValueError:
        return None
    rows = (HOME_ROWS if reads.cond("Window.IsActive(home)")
            else SEARCH_ROWS if reads.cond(SEARCH) else None)
    if rows is not None and cid not in rows:
        # Focus above the rows (the hero, the bar, the query): the first row
        # shown sits on screen beneath it (its group is the list's id + 10).
        cid = next((r for r in rows if reads.cond(f"Control.IsVisible({r + 10})")),
                   None)
        if cid is None:
            return None
    if rows is not None:
        shape, width = rows[cid]
        return cid, shape, _ceil_div(canvas.size()[0] - ROW_LEFT, width)
    if cid != GRID:
        return None
    for condition, shape, _card, (w, h) in GRID_LAYOUTS:
        if reads.cond(condition):
            return cid, shape, grid_count(canvas.size(), w, h)
    return None


def card_art(item, shape, spoilers=False):
    """The art the card for item (an info label prefix) shows, "" for none,
    or None for a glyph card, which shows no art."""
    if (reads.cond(f"{item}.IsParentFolder")
            or reads.label(f"{item}.Property(Next.Glyph)")
            or reads.label(f"{item}.Property(node.type)") == "target_folder"):
        return None
    if shape in (THUMB, ICON):
        return reads.label(f"{item}.Icon" if shape == ICON else f"{item}.Art(thumb)")
    if shape == SQUARE:
        return reads.label(f"{item}.Art(thumb)") or reads.label(f"{item}.Icon")
    dbtype = reads.label(f"{item}.DBType")
    episode = dbtype == "episode"
    if shape == POSTER:
        if episode:
            return _first(item, ("season.poster",)) or _first(item, ("tvshow.poster",))
        return _first(item, ("poster", "thumb"))
    if shape == GRID_POSTER:
        return _first(item, ("poster", "tvshow.poster", "thumb"))
    # An unwatched episode's Playcount reads empty, which the skin's
    # Integer.IsEqual(ListItem.Playcount,0) takes as 0.
    if (shape == GRID_LANDSCAPE and episode and spoilers
            and reads.label(f"{item}.Playcount") in ("", "0")):
        return _first(item, ("tvshow.fanart", "fanart"))   # else the skin's spoiler image
    small = reads.label(f"{item}.Property(Next.Wide)")   # wide_art
    if small:
        return small
    kinds = small_copies.KINDS.get(dbtype)
    if kinds and not (shape == GRID_LANDSCAPE and reads.cond(IN_PLUGIN)):
        dbid = reads.label(f"{item}.DBID")
        if dbid and small_copies.listed(_first(item, kinds), reads.label(small_copies.READY)):
            return small_copies.copy_path(dbtype, dbid)
    return _first(item, STILL_KINDS + LANDSCAPE_KINDS if episode else LANDSCAPE_KINDS)


class ArtPending:
    """Flags the focused container while art on screen isn't cached, looking
    each PENDING_S, and clears the flag once it all is. Art waited for
    PENDING_MAX_S is given up, as is art that leaves the screen after
    RETURN_MAX_S on it, over all its visits. With nothing pending we look again only when
    the container, its items or its scroll change."""

    def __init__(self):
        self.flagged = False
        self.unsure = False     # a card read no art, which may still be coming
        self.blank_since = None
        self.seen = None        # what the last look saw, to skip looks
        self.next_look = 0.0
        self.since = {}         # pending URL: when its wait began, less earlier visits
        self.waited = {}        # URL that left pending: how long it has waited
        self.looked = 0.0       # the last look: a scroll is no time on screen
        self.cached = set()
        self.given_up = set()
        self.paths = {}         # pending URL: the paths of the cards showing it
        self.landed = {}        # card path: until when it stays in the landing slots
        self.landing = []       # what the slots hold

    def _set(self, win, on):
        # Set again when missing: a skin reload wipes Home's properties.
        if on and (not self.flagged or reads.wiped(win, PROP_ART_PENDING)):
            win.setProperty(PROP_ART_PENDING, "1")
        elif not on and self.flagged:
            win.clearProperty(PROP_ART_PENDING)
        self.flagged = on

    def _publish(self, win, now, landing=None):
        """The landing slots: pending cards, then those landed within the hold."""
        if landing is None:
            self.landed = {path: until for path, until in self.landed.items() if until > now}
            paths = [p for ps in self.paths.values() for p in ps] + list(self.landed)
            landing = list(dict.fromkeys(paths))[:LANDING_SLOTS]
        # Set again when missing: a skin reload wipes Home's properties.
        if landing == self.landing and (not landing or not reads.wiped(win, PROP_LANDING.format(1))):
            return
        for n in range(max(len(landing), len(self.landing))):
            if n < len(landing):
                win.setProperty(PROP_LANDING.format(n + 1), landing[n])
            else:
                win.clearProperty(PROP_LANDING.format(n + 1))
        self.landing = landing

    def _leave(self, still=()):
        """Banks the wait of the art that is no longer on screen."""
        for url, started in self.since.items():
            if url in still or url in self.cached or url in self.given_up:
                continue
            waited = self.looked - started
            if waited >= RETURN_MAX_S:
                self.given_up.add(url)
                self.waited.pop(url, None)
            else:
                self.waited[url] = waited

    def clear(self, win):
        self._leave()
        self._set(win, False)
        self.paths = {}
        self.landed = {}
        self._publish(win, 0.0, [])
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
        if reads.cond(f"{container}.Scrolling"):
            return
        at = f"{container}.ListItemPosition("
        first = f"{at}0)"
        seen = (cid, shape, *reads.labels(
            (f"{container}.NumItems", f"{first}.Label", f"{first}.DBID")))
        if seen == self.seen and (not (self.flagged or self.landed) or now < self.next_look):
            return
        self.seen = seen
        self.next_look = now + PENDING_S
        spoilers = shape == GRID_LANDSCAPE and reads.cond(SPOILERS)
        if len(self.cached) + len(self.given_up) > KNOWN_MAX:
            self.cached.clear()
            self.given_up.clear()
            self.waited.clear()
        waiting = {}
        paths = {}
        blank = False
        fields = CARD_LABELS + tuple(f"Art({kind})" for kind in CARD_ART[shape])
        reads.fetch([f"{at}{n}).{field}" for n in range(shown) for field in fields],
                    [f"{at}{n}).IsParentFolder" for n in range(shown)])
        for n in range(shown):
            item = f"{at}{n})"
            if not reads.label(f"{item}.Label") and not reads.label(f"{item}.Icon"):
                # Past the last item, or a window still opening, whose
                # items don't read yet.
                blank = blank or (n == 0 and seen[2] not in ("", "0"))
                break
            url = card_art(item, shape, spoilers)
            blank = blank or url == ""
            if not cacheable(url) or url in self.cached or url in self.given_up:
                continue
            path = reads.label(f"{item}.FolderPath")
            if textures.cached_path(url):
                self.cached.add(url)
                if url in self.paths:     # landed since the last look
                    for landed in self.paths[url] | ({path} if path else set()):
                        self.landed[landed] = now + LANDED_HOLD_S
                continue
            started = self.since.get(url, now - self.waited.get(url, 0.0))
            if now - started >= PENDING_MAX_S:
                self.given_up.add(url)
            else:
                waiting[url] = started
                if path:
                    paths.setdefault(url, set()).add(path)
        self._leave(waiting)
        self.looked = now
        self.since = waiting
        self.paths = paths
        if self.landed and not waiting:
            self.next_look = now + LANDED_HOLD_S
        # A library fills its cards' art after its window shows (Kodi's thumb
        # loader): while a card reads none, for up to BLANK_S, we look again
        # each tick, or its art would never be waited for.
        if not blank or self.blank_since is None or self.blank_since[0] != seen:
            self.blank_since = (seen, now) if blank else None
        self.unsure = blank and now - self.blank_since[1] < BLANK_S
        if self.unsure:
            self.seen = None
        self._set(win, bool(waiting))
        self._publish(win, now)
