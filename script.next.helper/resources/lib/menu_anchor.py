# SPDX-License-Identifier: GPL-2.0-only
"""Kodi's context menu, opened from our keymap's context-menu keys.

Kodi centres the menu on the whole focused container, and once it is open
the skin can no longer read the card. So we note the opener first, in
Window(Home).Property(Next.Menu.*): the focused control, its cursor's
position, row and column, the skin's name for the cell ($VAR[NextMenuCell]),
Home's focused row's place ($VAR[NextMenuRowTop]) and the skin's height on
this screen, and the card's own values. DialogContextMenu.xml places itself
beside that card and keeps it lit, and Custom_1111_MenuSpot.xml draws the
backdrop with the card again over it (a list row: an opening round it).

While the menu is up we follow it. Kodi opens a submenu (Manage...) only
after closing its menu, and closes both on Back; we count the menus the
dialog reports opening (Fresh), and when Back closes a submenu (Hold is
"back") we open the menu again on the row that led there. Hold also keeps
the backdrop up across these hops. We clear the note once no menu is open,
so a remote app's menu later keeps Kodi's place. An opener in a modal
dialog, or one the skin has no place for, gets no note, so its menu keeps
Kodi's place."""
import time

import xbmc
import xbmcgui

HOME_WINDOW_ID = 10000
PREFIX = "Next.Menu."
SKIN_WIDTH = 1920   # Kodi keeps the skin's width and fits its height to the screen
TOKEN = "Token"     # which run wrote the note, so an older run can't clear a newer one
NOTE = ("Control", "Position", "Row", "Column", "Cell", "RowTop", "Screen", TOKEN)
# The card itself, for Custom_1111_MenuSpot.xml to draw it again over its
# scrim: the skin picks the card and its values ($VAR[NextMenuCard...] in
# Includes_NextLibraryViews.xml) from the cell, so Cell is written first.
CARD = {
    "Card": "$VAR[NextMenuCard]",
    "Art": "$VAR[NextMenuCardArt]",
    "HasArt": "$VAR[NextMenuCardHasArt]",
    "Title": "$VAR[NextMenuCardTitle]",
    "Sub": "$VAR[NextMenuCardSub]",
    "Progress": "ListItem.PercentPlayed",
    "HasProgress": "$VAR[NextMenuCardHasProgress]",
    "Logo": "$VAR[NextMenuCardLogo]",
    "Glyph": "$VAR[NextMenuCardGlyph]",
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
# NextInfoShowCount and NextInfoSetCount inlined, Playing NextPlaylistWindow.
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
    "Playing": ("[Window.IsActive(musicplaylist) | Window.IsActive(videoplaylist)]"
                " + ListItem.IsPlaying"),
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
# Custom_1111_MenuSpot.xml (its outer group) and the menu's own close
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


def _note():
    """The opener, or nothing when the skin has no place for it: then the
    menu keeps Kodi's place, and no card is lit from a stale note."""
    cell = xbmc.getInfoLabel("$VAR[NextMenuCell]")
    if not cell:
        return {}
    control = xbmc.getInfoLabel("System.CurrentControlId")
    return {
        "Control": control,
        "Position": xbmc.getInfoLabel(f"Container({control}).Position"),
        "Row": xbmc.getInfoLabel(f"Container({control}).Row"),
        "Column": xbmc.getInfoLabel(f"Container({control}).Column"),
        "Cell": cell,
        "RowTop": xbmc.getInfoLabel("$VAR[NextMenuRowTop]"),
        "Screen": str(round(SKIN_WIDTH * xbmcgui.getScreenHeight() / xbmcgui.getScreenWidth())),
        TOKEN: str(time.monotonic_ns()),
    }


def _opener():
    """What the menu is for: the focused control and its item."""
    control = xbmc.getInfoLabel("System.CurrentControlId")
    return (xbmc.getInfoLabel("System.CurrentWindow"), control,
            xbmc.getInfoLabel(f"Container({control}).CurrentItem"),
            xbmc.getInfoLabel(f"Container({control}).ListItem.Label"))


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
            depth += 1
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
    would otherwise leave the backdrop up (it shows while Cell and Hold are
    set)."""
    home = xbmcgui.Window(HOME_WINDOW_ID)
    for name in NOTE + tuple(CARD) + tuple(FLAGS) + STATE:
        home.clearProperty(PREFIX + name)


def open_menu():
    note = {} if xbmc.getCondVisibility("System.HasActiveModalDialog") else _note()
    home = xbmcgui.Window(HOME_WINDOW_ID)
    if note:
        for name in STATE:
            home.clearProperty(PREFIX + name)
    for name, value in note.items():
        home.setProperty(PREFIX + name, value)
    if note:
        for name, label in CARD.items():     # in order: Card picks the rest
            home.setProperty(PREFIX + name, xbmc.getInfoLabel(label))
        for name, condition in FLAGS.items():
            home.setProperty(PREFIX + name, "1" if xbmc.getCondVisibility(condition) else "")
    opener = _opener() if note else None
    xbmc.executebuiltin("Action(ContextMenu)")
    if not note:
        return
    monitor = xbmc.Monitor()
    try:
        _follow(home, note[TOKEN], opener, monitor)
        if home.getProperty(PREFIX + TOKEN) == note[TOKEN]:
            # The backdrop goes with Hold; its opening keeps its place from
            # the note until it has faded.
            home.clearProperty(PREFIX + "Hold")
            monitor.waitForAbort(SPOT_FADE_MS / 1000)
    finally:
        if home.getProperty(PREFIX + TOKEN) == note[TOKEN]:
            for name in NOTE + tuple(CARD) + tuple(FLAGS) + STATE:
                home.clearProperty(PREFIX + name)
