# SPDX-License-Identifier: GPL-2.0-only
"""Kodi's context menu, opened from our keymap's context-menu keys, or by
Kodi itself: on Select over a partly watched item (Resume, Play from
beginning), and on a long press.

Kodi centres the menu on the whole focused container, and once it is open
the skin can no longer read the card. So we note the opener first, in
Window(Home).Property(Next.Menu.*): the focused control, its cursor's
position, row and column, the skin's name for the cell ($VAR[NextMenuCell]),
and Home's focused row's place ($VAR[NextMenuRowTop]), and the card's own
values. DialogContextMenu.xml places itself
beside that card and keeps it lit, and Custom_1111_MenuSpot.xml draws the
backdrop with the card again over it.

A script on Select would delay every press, and one on a long press can't know
where the finger is, so for Kodi's own menus the service keeps a note armed
while a resumable item has focus, or any item on a touched device (touch.py):
its id is in Armed rather than Control, and nothing draws a note without a
Control. A menu that
opens on the noted item moves the id over, and the service then follows it as
below; one that opens before we have noted the next item drops the note and
gets Kodi's place, never the last card's (NextMenuTakes in Includes_Next.xml).

While the menu is up we follow it. Kodi opens a submenu (Manage...) only
after closing its menu, and closes both on Back; we count the menus the
dialog reports opening (Fresh), and when Back closes a submenu (Hold is
"back") we open the menu again on the row that led there. Hold also keeps
the backdrop up across these hops. We clear the note once no menu is open,
so a remote app's menu later keeps Kodi's place. An opener in a modal
dialog other than the video info, or one the skin has no place for, gets
no note, and its menu keeps Kodi's place."""
import threading
import time

import xbmc
import xbmcgui

from resources.lib import reads
from resources.lib.touch import TOUCHED

HOME_WINDOW_ID = 10000
PREFIX = "Next.Menu."
TOKEN = "Token"     # which run wrote the note, so an older run can't clear a newer one
ARMED = "Armed"     # the control's id in a note no menu has opened on yet
NOTE = ("Control", ARMED, "Position", "Row", "Column", "Cell", "RowTop", "Shift",
        "Label", "Path", TOKEN)
# The card itself, for Custom_1111_MenuSpot.xml to draw it again over its
# scrim: the skin picks the card and its values ($VAR[NextMenuCard...] in
# Includes_NextLibraryViews.xml) from the cell, so Cell is written first.
CARD = {
    "Card": "$VAR[NextMenuCard]",
    "Art": "$VAR[NextMenuCardArt]",
    "Fallback": "$VAR[NextMenuCardFallback]",   # the row's icon, for art that fails
    "HasArt": "$VAR[NextMenuCardHasArt]",
    "Title": "$VAR[NextMenuCardTitle]",
    "Sub": "$VAR[NextMenuCardSub]",
    "Progress": "ListItem.PercentPlayed",
    "HasProgress": "$VAR[NextMenuCardHasProgress]",
    "Logo": "$VAR[NextMenuCardLogo]",
    "Glyph": "$VAR[NextMenuCardGlyph]",
    "Playing": "$VAR[NextMenuCardPlaying]",
    "TypeIcon": "$VAR[NextCardTypeIcon]",
    "Tint": "$VAR[NextCardLogoTint]",
    # A List row's columns ($VAR[NextMenuRow...] and plain item labels).
    "Lead": "$VAR[NextMenuRowLead]",
    "Year": "$VAR[NextMenuRowYear]",
    "Runtime": "$VAR[NextInfoRuntime]",
    "Rating": "$VAR[NextMenuRowRating]",
    "Percent": "$VAR[NextMenuRowPercent]",
    "Count": "$VAR[NextListCount]",
    "Artist": "$VAR[NextMenuRowArtist]",
    "Duration": "ListItem.Duration",
    "Label2": "ListItem.Label2",
}
# The rows' conditions, noted as 1 or nothing (Includes_NextLibraryViews.xml,
# the List's row includes' defaults). getCondVisibility doesn't expand $EXP,
# so the skin's expressions are spelled out: Watched is NextInfoWatched with
# NextInfoShowCount and NextInfoSetCount inlined.
_SHOW_COUNT = ("[String.IsEqual(ListItem.DBType,tvshow) | String.IsEqual(ListItem.DBType,season)]"
               " + Integer.IsGreater(ListItem.Property(TotalEpisodes),0)")
_SET_COUNT = "String.IsEqual(ListItem.DBType,set) + Integer.IsGreater(ListItem.Property(Total),0)"
FLAGS = {
    "HasRuntime": "Integer.IsGreater(ListItem.Duration(mins),0)",
    "Watched": ("[!ListItem.IsFolder + Integer.IsGreater(ListItem.Playcount,0)"
                " + !Integer.IsGreater(ListItem.PercentPlayed,0)]"
                f" | [{_SHOW_COUNT} + String.IsEqual(ListItem.Property(WatchedEpisodes),"
                "ListItem.Property(TotalEpisodes))]"
                f" | [{_SET_COUNT} + String.IsEqual(ListItem.Property(Watched),"
                "ListItem.Property(Total))]"),
    "HasPercent": "!ListItem.IsFolder + Integer.IsGreater(ListItem.PercentPlayed,0)",
    "Parent": "ListItem.IsParentFolder",
    "IconDefault": "String.StartsWith(ListItem.Icon,Default)",
}
# Set by the dialog (DialogContextMenu.xml) and by us while we follow it.
STATE = ("Fresh", "Depth", "Hold", "Clicked", "Return")

POLL_MS = 20
# If the menu doesn't open (nothing to show for the control), the note must
# not wait for a menu opened another way.
OPEN_WAIT_MS = 1000
# Fades in the skin, in ms: the backdrop's WindowClose in
# Custom_1111_MenuSpot.xml (its scrim) and the menu's own close
# (Animation_DialogPopupOpenClose, NextWindowOpenClose in Includes_Next.xml).
# Change them together.
SPOT_CLOSE_MS = 200
MENU_CLOSE_MS = 200
# How long no menu may show before we call it closed. Kodi closes a menu
# before it builds and opens the submenu a choice leads to (Hold "click"),
# so that wait covers the build on a slow box, after the menu's fade.
# Window.IsVisible counts the fade, so the plain grace is only a few polls;
# a stall there just keeps the backdrop a moment longer.
CLOSED_GRACE_MS = 100
CLICKED_GRACE_MS = MENU_CLOSE_MS + 200
HOLD_CAP_MS = 1800 * 1000   # ends a forgotten run
SPOT_FADE_MS = SPOT_CLOSE_MS + 50   # and a few frames


# The rows of the pages whose rows sit in a grouplist, in order: the list,
# its row's group and the room the row takes, its height and the
# grouplist's gap (Home.xml, Custom_1107_Search.xml, DialogVideoInfo.xml;
# build_menu_placement.py has the same tables). A grouplist places its rows
# only as it draws them, so Kodi centres the menu on a row as if those above
# it took no room.
ROW_PITCH = {2100: 417, 2200: 516, 2300: 417, 2400: 417, 2500: 442, 2600: 417, 2700: 442,
             4100: 516, 4200: 516, 4300: 417, 4400: 417, 4500: 442, 4600: 442, 4700: 442}
ROW_IDS = {str(rid) for rid in ROW_PITCH}
PAGES = (
    tuple((rid, rid + 10, pitch) for rid, pitch in ROW_PITCH.items() if rid < 4000),
    tuple((rid, rid + 10, pitch) for rid, pitch in ROW_PITCH.items() if rid >= 4000),
    # The video info: list 50 has no menu, but its row lies above 5400's.
    ((5300, 5310, 516), (50, 5320, 352), (5400, 5330, 352)),
)
# Home's and Search's page keeps a row of its own, which only the keys, the
# wheel and swipes move (NextHomeInRows in Includes_Next.xml); a pointer can
# focus any row the page shows.
PAGE_ROW = {"2": "Next.Home.Row", "4": "Next.Search.Row"}
# Modal dialogs whose rows have a place beside them ($VAR[NextMenuCell]).
PLACED_DIALOG = "Window.IsModalDialogTopMost(movieinformation)"


def _shift(control):
    """The room the visible rows above control's row take, or "" off a row."""
    if not control.isdigit():
        return ""
    for page in PAGES:
        lists = [row[0] for row in page]
        if int(control) in lists:
            above = page[:lists.index(int(control))]
            return str(sum(pitch for _, group, pitch in above
                           if reads.cond(f"Control.IsVisible({group})")))
    return ""


def _row_top(control):
    """Where the focused row's title sits: the page's own row's place, as the
    skin has it, plus the room between the two."""
    top = xbmc.getInfoLabel("$VAR[NextMenuRowTop]")
    prop = PAGE_ROW.get(control[:1]) if control in ROW_IDS else None
    if not (prop and top.isdigit()):
        return top
    page = xbmcgui.Window(HOME_WINDOW_ID).getProperty(prop)
    return str(int(top) + int(_shift(control)) - int(_shift(page) or 0))


def _note():
    """The opener, or nothing when the skin has no place for it: then the
    menu keeps Kodi's place, and no card is lit."""
    cell = xbmc.getInfoLabel("$VAR[NextMenuCell]")
    if not cell:
        return {}
    control = reads.label("System.CurrentControlId")
    return {
        "Control": control,
        "Position": reads.label(f"Container({control}).Position"),
        "Row": reads.label(f"Container({control}).Row"),
        "Column": reads.label(f"Container({control}).Column"),
        "Cell": cell,
        "RowTop": _row_top(control),
        "Shift": _shift(control),
        "Label": reads.label("System.CurrentControl"),
        "Path": reads.label("ListItem.FileNameAndPath"),
    }


def _write(home, note):
    """The note and its card, all but the id, whose property (Control, or
    Armed) puts it in use: the caller sets that last."""
    for name, value in note.items():
        home.setProperty(PREFIX + name, value)
    for name, label in CARD.items():     # in order: Card picks the rest
        home.setProperty(PREFIX + name, reads.label(label))
    for name, condition in FLAGS.items():
        home.setProperty(PREFIX + name, "1" if reads.cond(condition) else "")


def _clear(home):
    for name in NOTE + tuple(CARD) + tuple(FLAGS) + STATE:
        home.clearProperty(PREFIX + name)


def _opener(read=reads.label):
    """What the menu is for: the focused control and its item."""
    control = read("System.CurrentControlId")
    return (read("System.CurrentWindow"), control,
            read(f"Container({control}).CurrentItem"),
            read(f"Container({control}).ListItem.Label"))


def _menu_shown():
    """True while a context menu shows, its closing fade included."""
    return xbmc.getCondVisibility("Window.IsVisible(contextmenu)")


def _follow(home, token, opener, monitor):
    """Follow the menus Kodi opens for this note until none is left."""
    get = lambda name: home.getProperty(PREFIX + name)
    depth = 0
    parent_row = ""
    waited = 0      # since the last menu showed, or since we asked for one
    limit = OPEN_WAIT_MS
    for _ in range(HOLD_CAP_MS // POLL_MS):
        if monitor.waitForAbort(POLL_MS / 1000) or get(TOKEN) != token:
            return
        if get("Fresh"):
            home.clearProperty(PREFIX + "Fresh")
            # Only a choice leads to a submenu; without one the menu was closed
            # and opened again before we called it closed.
            depth = depth + 1 if get("Hold") == "click" else 1
            if depth == 2:
                parent_row = get("Clicked")
            home.setProperty(PREFIX + "Depth", str(depth))
            home.clearProperty(PREFIX + "Hold")
            home.clearProperty(PREFIX + "Return")
            waited, limit = 0, CLOSED_GRACE_MS
            continue
        if _menu_shown():
            waited = 0
            continue
        waited += POLL_MS
        hold = get("Hold")
        if hold == "click":
            limit = max(limit, CLICKED_GRACE_MS)
        if waited < limit:
            continue
        if hold != "back" or _opener() != opener:
            return      # a Back in the gap may have moved the window on
        # Back closed a submenu: its menu again, on the row that opened it.
        # Depth 0 until it opens, so a second Back meanwhile can't ask again.
        depth = 0
        home.setProperty(PREFIX + "Depth", "0")
        home.setProperty(PREFIX + "Return", parent_row)
        home.setProperty(PREFIX + "Hold", "reopen")
        xbmc.executebuiltin("Action(ContextMenu)")
        waited, limit = 0, OPEN_WAIT_MS


def clear():
    """Drop any note and state, as the service starts: a run killed mid-menu
    would otherwise leave the backdrop up (it shows while Control and Hold are
    set)."""
    _clear(xbmcgui.Window(HOME_WINDOW_ID))


def _see_through(home, token, opener, monitor):
    """Follow the note's menus, then let the backdrop fade and clear the note."""
    try:
        while True:
            _follow(home, token, opener, monitor)
            if home.getProperty(PREFIX + TOKEN) != token:
                return
            # The backdrop goes with Hold; its card keeps its place from
            # the note until it has faded.
            home.clearProperty(PREFIX + "Hold")
            if (monitor.waitForAbort(SPOT_FADE_MS / 1000)
                    or not home.getProperty(PREFIX + "Fresh")):
                return
            # A menu opened on the same card meanwhile: follow that one too.
    finally:
        if home.getProperty(PREFIX + TOKEN) == token:
            _clear(home)


# The rows' and pages' chevrons (NextRowPagers and NextPagePagers in
# Includes_Next.xml, and DialogVideoInfo.xml's own).
PAGERS = ({f"{rid}{n}" for rid in (*ROW_PITCH, 50, 5300, 5400) for n in (4, 5)}
          | {"506", "507", "2992", "2993", "4992", "4993", "5992", "5993"})


def open_pointer_menu():
    """A right-click or a long click, whose keymap can't carry where it was:
    Kodi has already focused what is there. As Kodi does, one on nothing that
    has a menu goes back."""
    control = xbmc.getInfoLabel("System.CurrentControlId")
    if control in PAGERS:
        return      # held too long, not a wish to leave
    if control and xbmc.getCondVisibility(f"Integer.IsGreater(Container({control}).NumItems,0)"):
        open_menu()
    else:
        xbmc.executebuiltin("Action(PreviousMenu)")


def open_menu():
    modal = xbmc.getCondVisibility(f"System.HasActiveModalDialog + !{PLACED_DIALOG}")
    note = {} if modal else _note()
    home = xbmcgui.Window(HOME_WINDOW_ID)
    token = str(time.monotonic_ns())
    if note:
        home.setProperty(PREFIX + TOKEN, token)     # first: the service leaves the note to us
        for name in STATE + (ARMED,):
            home.clearProperty(PREFIX + name)
        home.clearProperty(PREFIX + "Control")
        control = note.pop("Control")
        _write(home, note)
        home.setProperty(PREFIX + "Control", control)
    opener = _opener() if note else None
    xbmc.executebuiltin("Action(ContextMenu)")
    if note:
        _see_through(home, token, opener, xbmc.Monitor())


class Armed:
    """The service's side: keeps a note armed on the focused item Kodi may open
    a menu on by itself, and follows that menu. With no such item in focus a
    tick is one condition."""

    WANTED = f"[ListItem.IsResumable | {TOUCHED}] + !System.HasActiveModalDialog"
    # The note is still of the focused item, at the same place and progress.
    HOLDS = (f"String.IsEqual(System.CurrentControlId,Window(Home).Property({PREFIX}{ARMED}))"
             f" + String.IsEqual(System.CurrentControl,Window(Home).Property({PREFIX}Label))"
             f" + String.IsEqual(ListItem.FileNameAndPath,Window(Home).Property({PREFIX}Path))"
             f" + String.IsEqual(ListItem.PercentPlayed,Window(Home).Property({PREFIX}Progress))"
             f" + String.IsEqual(Container({{0}}).Position,Window(Home).Property({PREFIX}Position))"
             f" + String.IsEqual(Container({{0}}).Row,Window(Home).Property({PREFIX}Row))"
             f" + String.IsEqual(Container({{0}}).Column,Window(Home).Property({PREFIX}Column))")

    def __init__(self):
        self.opener = None      # of the note we armed
        self.holds = ""

    def tick(self, home):
        if self.opener and reads.wiped(home, PREFIX + ARMED):
            # A menu took it, the context-menu keys wrote their own note
            # over it (and follow it themselves), or a skin reload wiped it.
            opener, self.opener = self.opener, None
            if home.getProperty(PREFIX + "Control") and not home.getProperty(PREFIX + TOKEN):
                token = str(time.monotonic_ns())
                home.setProperty(PREFIX + TOKEN, token)
                threading.Thread(target=_see_through, daemon=True,
                                 args=(home, token, opener, xbmc.Monitor())).start()
                return
        wanted = reads.cond(self.WANTED)
        if wanted and self.opener and reads.cond(self.holds):
            return
        # A menu may have taken the note since the batch: the next tick follows it.
        if self.opener and not home.getProperty(PREFIX + ARMED):
            return
        self.drop(home)
        if wanted:
            self._arm(home)

    def drop(self, home):
        if self.opener:
            self.opener = None
            home.clearProperty(PREFIX + ARMED)

    def _arm(self, home):
        if home.getProperty(PREFIX + TOKEN):
            return      # a note is in effect, or still fading
        opener = _opener()      # from the batch, so no newer than what we note
        note = _note()
        if not note:
            return
        control = note.pop("Control")
        _write(home, note)
        # Focus may have moved since the batch: then the next tick notes it.
        if _opener(xbmc.getInfoLabel) == opener and not home.getProperty(PREFIX + TOKEN):
            home.setProperty(PREFIX + ARMED, control)
            self.opener = opener
            self.holds = self.HOLDS.format(control)
