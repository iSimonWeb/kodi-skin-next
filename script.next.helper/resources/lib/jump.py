# SPDX-License-Identifier: GPL-2.0-only
"""The library's jump bar (NextJumpBar in Includes_NextJumpBar.xml): letters
when the list is sorted by a name, years when it is sorted by year.

Right at the views' edge, or its tab, asks for it. We read the list on show,
so its order, its filters and its ".." are already in the numbers, publish
each entry with the place of its first item, and focus the entry of the item
in focus. Any other sort, or a list that fits its page, opens nothing."""
import unicodedata

import xbmc
import xbmcgui

HOME_WINDOW_ID = 10000
VIEWS = ("5100", "5200")
FIRST_BUTTON = 5611         # the bar's first entry
SLOTS = 64                  # its entries, room for two alphabets: as many as the include has
YEARS_MOST = 27             # as many as "#" to Z; past them, decades
PROP = "Next.Jump."         # + 1..SLOTS, and the same + ".Index"
OTHER = "#"
LAST_GREEK = "\u03ff"

# Kodi's sort methods (xbmc/utils/SortUtils.h), the same on 21 and 22. The
# sorts by a name: label, file, title, artist, artist then year, album, TV
# show, sort title, original title.
NAME_SORTS = (1, 4, 7, 10, 11, 12, 28, 29, 57)
YEAR_SORT = 16

SHOWN_TRIES = 20
SHOWN_WAIT_MS = 15


def letter(char):
    """The entry an item sorted under char belongs to, or OTHER for digits,
    signs and nothing. Accents fold in Latin and Greek, so É is under E, and
    not past them, where Й is a letter of its own."""
    base = unicodedata.normalize("NFKD", char)[:1]
    if not base.isalpha():
        return OTHER
    return (base if base <= LAST_GREEK else char).upper()


def letters(chars):
    """(entry, index) for the sort letters of a list, in its order. A letter
    that comes back later is one its language sorts on its own, as Å after Z
    in Swedish, and stands for itself. One with no accent starts a second
    alphabet, as files after folders, and has no entry but the first."""
    found = {}
    last = None
    for index, char in enumerate(chars):
        if char is None:
            continue
        key = letter(char)
        if key == last:
            continue
        last = key
        if key in found:
            key = char.upper() if key != OTHER else key
        found.setdefault(key, index)
    return list(found.items())


def years(values):
    """The same for a list's years; the decades when the years are too many. A
    list keeps its order, so a decade opens on its first year in it."""
    def first(keys):
        found = {}
        for index, key in enumerate(keys):
            if key:
                found.setdefault(key, index)
        return list(found.items())

    known = [v if v and v.isdigit() and int(v) else None for v in values]
    found = first(known)
    if len(found) > YEARS_MOST:
        found = first(v and v[:-1] + "0" for v in known)
    return found


def thinned(entries):
    """Scripts with more first letters than we have slots, as Chinese, keep
    every nth, which still steps through the list."""
    step = -(-len(entries) // SLOTS)
    return entries[::step] if step > 1 else entries


def entry_of(entries, index, names):
    """Which entry the item at index is under: the first of its names that has
    one, or else the last entry that starts before it."""
    at = {name: n for n, (name, _) in enumerate(entries)}
    for name in names:
        if name in at:
            return at[name]
    at = 0
    for n, (_, start) in enumerate(entries):
        if start <= index and start >= entries[at][1]:
            at = n
    return at


def _read(view, field):
    """field of each item of the view, None for "..". """
    count = int(xbmc.getInfoLabel(f"Container({view}).NumAllItems") or 0)
    item = f"Container({view}).ListItemAbsolute"
    parent = count and xbmc.getCondVisibility(f"{item}(0).IsParentFolder")
    return [None if parent and i == 0 else xbmc.getInfoLabel(f"{item}({i}).{field}")
            for i in range(count)]


def _entries(view):
    """The bar's entries, and the names the focused item can have there."""
    if xbmc.getCondVisibility(f"Container.SortMethod({YEAR_SORT})"):
        year = xbmc.getInfoLabel(f"Container({view}).ListItem.Year")
        return years(_read(view, "Year")), (year, year[:-1] + "0")
    if xbmc.getCondVisibility(" | ".join(f"Container.SortMethod({s})" for s in NAME_SORTS)):
        char = xbmc.getInfoLabel(f"Container({view}).ListItem.SortLetter")
        return letters(_read(view, "SortLetter")), (char.upper(), letter(char))
    return [], ()


def open_bar(clicked=False):
    """clicked: by the tab, which a finger leaves without focus, so the view on
    show will do; otherwise the view has focus, and keeps it if it moves on."""
    asked = "Control.IsVisible({})" if clicked else "Control.HasFocus({})"
    view = next((v for v in VIEWS if xbmc.getCondVisibility(asked.format(v))), None)
    if view is None or not xbmc.getCondVisibility(
            f"Integer.IsGreater(Container({view}).NumPages,1)"):
        return
    entries, names = _entries(view)
    entries = thinned(entries)
    if not entries:
        return
    win = xbmcgui.Window(HOME_WINDOW_ID)
    for n in range(SLOTS):
        name, index = entries[n] if n < len(entries) else ("", "")
        win.setProperty(f"{PROP}{n + 1}", name)
        win.setProperty(f"{PROP}{n + 1}.Index", str(index))
    # Kodi's CurrentItem counts from 1 and leaves ".." out.
    parent = xbmc.getCondVisibility(f"Container({view}).ListItemAbsolute(0).IsParentFolder")
    current = int(xbmc.getInfoLabel(f"Container({view}).CurrentItem") or 1)
    button = FIRST_BUTTON + entry_of(entries, current if parent else current - 1, names)
    # A button takes focus only once Kodi has drawn it with its new entry.
    for _ in range(SHOWN_TRIES):
        if xbmc.getCondVisibility(f"Control.IsVisible({button})"):
            break
        xbmc.sleep(SHOWN_WAIT_MS)
    if xbmc.getCondVisibility(f"{asked.format(view)} + !System.HasActiveModalDialog"):
        xbmc.executebuiltin(f"SetFocus({button})")
