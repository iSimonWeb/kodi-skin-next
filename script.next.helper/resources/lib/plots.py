# SPDX-License-Identifier: GPL-2.0-only
"""The skin's plots, broken into lines.

A plot too long for its box melts away over its last line and a half, in slices
that each draw the text again (Includes_NextPlot.xml). Kodi wraps a textbox's
text for every copy, which froze a TV as focus reached a title
(docs/decisions.md, "What Home costs at rest"). A label only breaks at [CR], so
we find the lines once, as Kodi would: with the widths in the skin's own font,
each rounded to a whole pixel of what Kodi draws.

Each place that shows a plot has a slot, the properties Next.Plot.<slot>.*, so
that a page and the dialog over it don't share one. The skin shows a slot's
lines while its Of is what its item says (the first of the place's keys with a
value), and the plot as it is, cut off flat, when Kind says it can't be
measured. Home's slides carry theirs as their own properties (slide())."""
import re
import struct
from collections import namedtuple

import xbmc
import xbmcgui
import xbmcvfs

from resources.lib import canvas, reads

FONT = "special://skin/fonts/AtkinsonHyperlegibleNext-Regular.ttf"
SIZE = 26                 # next_body26 in the skin's Font.xml
BOLD = 24                 # Kodi widens a bold letter by the size over this (GLYPH_STRENGTH_BOLD)
MELTING = 2               # the last lines, which the slices draw
# How wide the library's panels are, by the canvas (NextGridPanelPlace and
# NextListPanelPlace).
GRID_ROOM = {1920: 516, 2040: 636, 2160: 756, 2338: 670, 2560: 628}
LIST_ROOM = {1920: 516, 2040: 636, 2160: 756, 2338: 860, 2560: 860}
# The details under the TV guide (NextPVRGuideDetails): the canvas less both sides.
GUIDE_SIDES = 1106
GUIDE_ROOM = {across: across - GUIDE_SIDES for across in LIST_ROOM}
PLOT = ("ListItem.Plot", "ListItem.FolderPath")
# What $VAR[NextInfoPlot] falls back to without a plot, so that we see it change.
OTHERS = ("ListItem.Property(Album_Description)", "ListItem.Property(Artist_Description)",
          "Container.ShowPlot", "ListItem.PlotOutline", "ListItem.AddonDescription")
# slot; when it's on show or soon will be; the labels that tell its text from
# another's, the first with a value being Of; the variable with the text, for when
# the first has none, or always; the width, by the canvas or not; the most lines.
# A view that is out still says its boxes are visible, hence both ids.
Place = namedtuple("Place", "slot when keys source always room most")


def _panel(view, box, room, most):
    return Place("Panel", f"Control.IsVisible({view}) + Control.IsVisible({box})", PLOT,
                 "$VAR[NextInfoPlot]", False, room, most)


PLACES = (
    _panel(5100, 5191, GRID_ROOM, 10), _panel(5100, 5192, GRID_ROOM, 3),     # a song's has three
    _panel(5200, 5193, LIST_ROOM, 10), _panel(5200, 5194, LIST_ROOM, 3),
    # From the focused item on, so that an info page opens with its lines ready.
    Place("Info", "!String.IsEmpty(ListItem.Label)", PLOT, "$VAR[NextInfoPlot]", False, 780, 4),
    Place("Album", "String.IsEqual(ListItem.DBType,album) | String.IsEqual(ListItem.DBType,song)"
          " | Window.IsVisible(musicinformation) | Window.IsVisible(songinformation)",
          PLOT, "$VAR[NextInfoPlot]", False, 600, 4),
    Place("Addon", "Window.IsActive(addonbrowser) | Window.IsVisible(addoninformation)",
          ("ListItem.AddonDescription", "ListItem.AddonSummary"), "$VAR[NextAddonInfoPlot]", True, 780, 4),
    Place("Player", "Player.HasVideo", ("VideoPlayer.Plot",), None, False, 760, 3),
    Place("Channel", "Control.IsVisible(5291)", ("Container(50).ListItem.Plot",), None, False, LIST_ROOM, 6),
    Place("AddonChannel", "Control.IsVisible(5292)", ("Container(5300).ListItem.Plot",), None, False,
          LIST_ROOM, 6),
    Place("Guide", "Window.IsActive(tvguide) | Window.IsActive(radioguide)", ("ListItem.Plot",), None, False,
          GUIDE_ROOM, 3),
    Place("Favourite", "Window.IsActive(favouritesbrowser)", ("Window(Home).Property(Next.Fav.Plot)",), None, False,
          516, 4),
)
SLIDE_ROOM, SLIDE_MOST = 700, 2     # Home's hero
OUR_FONTS = "String.IsEqual(Skin.Font,Default)"     # NextPlotFades
FITS, CUT, PLAIN = "fits", "cut", "plain"
BREAK = re.compile(r"\[CR\]|\r\n|\r|\n")
STYLED = re.compile(r"\[/?(B|I|LIGHT|COLOR|UPPERCASE|LOWERCASE|CAPITALIZE|TABS)\b")
BOLD_LINE = re.compile(r"\[B\](.*)\[/B\]")


def font_widths(data):
    """A TrueType font's advance for each codepoint it has, in ems."""
    tables = {}
    for i in range(struct.unpack_from(">H", data, 4)[0]):
        tag, _, offset, _ = struct.unpack_from(">4sLLL", data, 12 + 16 * i)
        tables[tag] = offset
    em = struct.unpack_from(">H", data, tables[b"head"] + 18)[0]
    metrics = struct.unpack_from(">H", data, tables[b"hhea"] + 34)[0]

    def advance(glyph):
        return struct.unpack_from(">H", data, tables[b"hmtx"] + 4 * min(glyph, metrics - 1))[0] / em

    cmap = tables[b"cmap"]
    for i in range(struct.unpack_from(">H", data, cmap + 2)[0]):
        at = cmap + struct.unpack_from(">L", data, cmap + 8 + 8 * i)[0]
        if struct.unpack_from(">H", data, at)[0] == 4:
            break
    else:
        raise ValueError("no format 4 cmap")
    double = struct.unpack_from(">H", data, at + 6)[0]      # twice the segments
    row = f">{double // 2}H"
    ends = struct.unpack_from(row, data, at + 14)
    starts = struct.unpack_from(row, data, at + 16 + double)
    deltas = struct.unpack_from(row, data, at + 16 + 2 * double)
    ranges_at = at + 16 + 3 * double
    ranges = struct.unpack_from(row, data, ranges_at)
    widths = {}
    for i, (start, end, delta, far) in enumerate(zip(starts, ends, deltas, ranges)):
        for code in range(start, min(end, 0xFFFE) + 1):
            glyph = code
            if far:
                glyph = struct.unpack_from(">H", data, ranges_at + 2 * i + far + 2 * (code - start))[0]
            if glyph or not far:
                glyph = (glyph + delta) & 0xFFFF
            if glyph:
                widths[chr(code)] = advance(glyph)
    return widths


def on_screen(ems, scale):
    """Those widths at SIZE, plain and bold, rounded as Kodi does when it draws
    scale times the canvas."""
    size = SIZE * scale
    plain = {char: int(em * size + 0.5) / scale for char, em in ems.items()}
    bold = {char: int(em * size + (size / BOLD if char.strip() else 0) + 0.5) / scale
            for char, em in ems.items()}
    return plain, bold


def _fill(paragraph, widths, room):
    """One paragraph in lines no wider than room. KeyError for a character the
    font lacks."""
    lines, line, used = [], [], 0.0
    space = widths[" "]
    for word in paragraph.split(" "):
        wide = sum([widths[char] for char in word])
        while wide > room:          # a word wider than the box, cut where it ends
            if line:
                lines.append(" ".join(line))
                line, used = [], 0.0
            fits, taken = 0.0, 0
            while taken < len(word) and fits + widths[word[taken]] <= room:
                fits += widths[word[taken]]
                taken += 1
            taken = max(taken, 1)
            lines.append(word[:taken])
            word = word[taken:]
            wide = sum([widths[char] for char in word])
        if line and used + space + wide > room:
            lines.append(" ".join(line))
            line, used = [], 0.0
        used += wide + (space if line else 0.0)
        line.append(word)
    return lines + [" ".join(line)]


def wrap(text, widths, room, most):
    """text in lines no wider than room, and no more of them than one past most.
    None when it has characters or styles we can't measure: bold we can, over a
    whole paragraph."""
    plain, bold = widths
    lines = []
    for paragraph in BREAK.split(text.strip()):
        strong = BOLD_LINE.fullmatch(paragraph)
        if strong:
            paragraph = strong[1]
        if STYLED.search(paragraph):
            return None
        try:
            found = _fill(paragraph, bold if strong else plain, room)
        except KeyError:
            return None
        lines += [f"[B]{line}[/B]" for line in found] if strong else found
        if len(lines) > most:
            return lines[:most + 1]
    return lines


def parts(lines, most):
    """The kind, the lines drawn plain, the ones that melt, and a blank text as
    tall as the whole, which gives the box its height."""
    cut = len(lines) > most
    shown = lines[:most]
    body, end = (shown[:-MELTING], shown[-MELTING:]) if cut else (shown, [])
    return (CUT if cut else FITS, "[CR]".join(body), "[CR]".join(end),
            "[CR]".join("\u00a0" * len(shown)))


class Measure:
    """The font's widths, read once."""

    def __init__(self):
        self.ems = None
        self.widths = {}       # by scale
        self.failed = False    # measuring did, and we said so

    def parts(self, text, room, most):
        """parts() of text, with the kind PLAIN and the rest empty when it can't
        be measured: the plot then shows as it is, rather than not at all."""
        try:
            if self.ems is None:
                with open(xbmcvfs.translatePath(FONT), "rb") as font:
                    self.ems = font_widths(font.read())
            # What Kodi draws at: System.ScreenHeight is the screen's, and a 4K
            # TV's Kodi often draws at 1080p.
            scale = xbmcgui.getScreenHeight() / canvas.size()[1]
            if scale not in self.widths:
                self.widths = {scale: on_screen(self.ems, scale)}
            lines = wrap(text, self.widths[scale], room, most)
        except Exception as e:
            lines = None
            if not self.failed:
                xbmc.log(f"script.next.helper: plot lines failed: {e!r}", xbmc.LOGWARNING)
            self.failed = True
        return parts(lines, most) if lines else (PLAIN, "", "", "")


def slide(text, measure):
    """The properties of a slide of Home's hero with this plot; none when the
    skin should show it as it is. Whatever the fontset, as the slides outlive a
    change of it and the skin asks itself."""
    if not text:
        return {}
    kind, body, end, _ = measure.parts(text, SLIDE_ROOM, SLIDE_MOST)
    if kind == PLAIN:
        return {}
    return {"Next.Plot.Kind": kind, "Next.Plot.Body": body, "Next.Plot.End": end}


class Plots:
    """Keeps each slot's lines on what its place shows."""

    def __init__(self):
        self.measure = Measure()
        self.shown = {}        # by slot, what the lines were made from

    def tick(self, win):
        if not reads.cond(OUR_FONTS):
            return
        size = (xbmcgui.getScreenHeight(), canvas.size())
        for place in PLACES:
            if reads.cond(place.when):
                self._follow(win, place, size)

    def _follow(self, win, place, size):
        prefix = f"Next.Plot.{place.slot}."
        asked = place.keys + (OTHERS if place.keys == PLOT else ())
        found = reads.labels(asked)
        values = found[:len(place.keys)]
        of = next(filter(None, values), "")
        if not of:
            return
        text = "" if place.always else values[0]
        now = (text or tuple(found), place, size)
        if now == self.shown.get(place.slot) and not reads.wiped(win, prefix + "Kind"):
            return
        if not text and place.source:
            text = xbmc.getInfoLabel(place.source)
            if [xbmc.getInfoLabel(key) for key in place.keys] != values:
                return     # focus moved on, and the next tick follows it
        room = place.room if isinstance(place.room, int) else place.room[size[1][0]]
        # No text clears the last one's, which would keep its room.
        kind, body, end, shape = self.measure.parts(text, room, place.most) if text else (FITS, "", "", "")
        for name, value in (("Body", body), ("End", end), ("Shape", shape), ("Kind", kind),
                            ("Of", of)):     # last: it shows the rest
            win.setProperty(prefix + name, value)
        self.shown[place.slot] = now
